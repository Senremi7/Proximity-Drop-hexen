import numpy as np, sys, time
import phainon_sim as P

S = P.S
A_F = P.A_F
C_F = P.C_F
# approximate expected final tier if we trigger, used by the 'exp' g5 rule
T0_F = np.where(P.ABS <= 100, 0.75, C_F).astype(np.float32)


def gap_guess(w, med, min_gap=15):
    """If the posterior support has disconnected components, guess the midpoint of the
    mass-balanced wide gap; else the weighted median."""
    sup = w[1:] > 0
    if not sup.any():
        return med
    d = np.diff(np.concatenate(([0], sup.astype(np.int8), [0])))
    starts = np.flatnonzero(d == 1)
    ends = np.flatnonzero(d == -1) - 1
    if len(starts) <= 1:
        return med
    masses = np.array([w[1 + starts[i]:1 + ends[i] + 1].sum() for i in range(len(starts))], dtype=float)
    total = masses.sum()
    cum = np.cumsum(masses)
    best = None
    for i in range(len(starts) - 1):
        lo = ends[i] + 1          # number of last element of component i
        hi = starts[i + 1] + 1    # number of first element of component i+1
        if hi - lo < min_gap:
            continue
        balance = abs(cum[i] - total / 2.0)
        if best is None or balance < best[0]:
            best = (balance, lo, hi)
    if best is None:
        return med
    _, lo, hi = best
    return (lo + hi) // 2


def exp_guess(w, med):
    wf = w[1:].astype(np.float32)
    if wf.sum() <= 0:
        return med
    costs = T0_F @ wf
    mn = costs.min()
    idx = np.flatnonzero(costs <= mn + 1e-6)
    return int(idx[np.argmin(np.abs((idx + 1) - med))] + 1)


def simulate2(opening, midrule='med', g5rule='trig', N=3000, seed=20261226, reveal='never'):
    rng = np.random.default_rng(seed)
    tiers = np.empty(N, dtype=np.int32)
    trigs = np.zeros(N, dtype=bool)
    for t in range(N):
        W = int(rng.integers(400, 601))
        L = int(rng.integers(1, 1001 - W + 1))
        R = L + W - 1
        s = int(rng.integers(L, R + 1))
        lie = int(rng.integers(1, 5))
        masks = np.zeros((4, 1001), dtype=bool)
        masks[:, L:R + 1] = True
        extra = 0
        prev_dir, prev_gap, prev_g = None, None, None
        tier = None
        for k in range(1, 7):
            w = masks.sum(axis=0)
            med = P.median_guess(w)
            if k == 6:
                g = P.final_guess(w, med)
            elif k == 5:
                if g5rule == 'exp':
                    g = exp_guess(w, med)
                else:
                    g = P.trigger_guess(w, med)
            elif k == 1:
                if opening.startswith('frac'):
                    f = int(opening[4:]) / 100.0
                    g = L + int(f * W)
                elif opening in ('center', 'twin', 'lot_ladder'):
                    g = (L + R) // 2
                elif opening == 'thirds':
                    g = L + W // 3
                elif opening == 'edge_low':
                    g = L
                elif opening == 'edge_high':
                    g = R
                else:
                    g = med
            elif k == 2 and opening == 'twin':
                g = (L + R) // 2 + 1
            elif k == 2 and opening == 'thirds':
                g = L + (2 * W) // 3
            elif opening == 'lot_ladder' and k >= 2 and prev_gap == 'lot':
                g = prev_g + (51 if prev_dir == 'H' else -51)
                g = min(1000, max(1, g))
            else:
                if midrule == 'gap':
                    g = gap_guess(w, med)
                else:
                    g = med
            if g == s:
                tier = 0
                break
            dist = abs(g - s)
            true_dir = 'H' if s > g else 'L'
            if k <= 4:
                obs_dir = ('L' if true_dir == 'H' else 'H') if k == lie else true_dir
                gap = ('bit' if dist <= 50 else 'lot') if rng.random() < 0.5 else ''
                P.update_masks(masks, k, g, obs_dir, gap)
                prev_dir, prev_gap, prev_g = obs_dir, gap, g
                if k == 4 and reveal == 'always':
                    if lie == 4:
                        masks[:3] = False
                    else:
                        masks[3] = False
                    extra = 1
            elif k == 5:
                gap = ('bit' if dist <= 50 else 'lot') if rng.random() < 0.5 else ''
                P.update_masks(masks, 5, g, true_dir, gap)
                if dist <= 100:
                    trigs[t] = True
                    continue
                else:
                    tier = dist // 6
                    break
            else:
                tier = dist // 6
                break
        if tier is None:
            tier = 0
        tiers[t] = tier + extra
    return tiers, trigs


def show(name, tiers, trigs):
    n = len(tiers)
    mt = tiers[trigs].mean() if trigs.any() else float('nan')
    mn = tiers[~trigs].mean() if (~trigs).any() else float('nan')
    print(f"{name:26s} mean={tiers.mean():5.3f} p0={(tiers==0).mean():5.3f} "
          f"p<=1={(tiers<=1).mean():5.3f} p<=3={(tiers<=3).mean():5.3f} "
          f"trig={trigs.mean():5.3f} mean|trig={mt:5.2f} mean|notrig={mn:6.2f} "
          f"p>=12={(tiers>=12).mean():5.3f}")


if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    print(f'v2 sim N={N} seed=20261226')
    configs = [
        ('center_med_trig', 'center', 'med', 'trig'),
        ('center_gap_trig', 'center', 'gap', 'trig'),
        ('center_gap_exp', 'center', 'gap', 'exp'),
        ('center_med_exp', 'center', 'med', 'exp'),
        ('twin_gap_trig', 'twin', 'gap', 'trig'),
        ('thirds_gap_trig', 'thirds', 'gap', 'trig'),
        ('ladder_gap_trig', 'lot_ladder', 'gap', 'trig'),
    ]
    t0 = time.time()
    for name, opening, midrule, g5rule in configs:
        tiers, trigs = simulate2(opening, midrule, g5rule, N=N)
        show(name, tiers, trigs)
    print(f'elapsed {time.time()-t0:.1f}s')
