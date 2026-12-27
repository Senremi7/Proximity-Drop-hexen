"""Backtest many policies on the Phainon (or no-orb) Proximity Drop game.

STRICTLY CAUSAL: the policy at step k only sees
  - window L, R
  - the hints already revealed for steps 1..k-1 (encoded in `masks`)
  - (at G6) that the orb was granted, i.e. |s - G5| <= 100
It never sees the secret, the lie position, or future hints.  The engine keeps
the secret/lie only to generate each reply AFTER a guess is chosen, to decide
the orb trigger, and to score the final guess.

All strategies face the same pre-drawn games (same seed), so the comparison is
paired.
"""

import sys
import time
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import phainon_sim as P

# reuse gap_guess from phainon_v2
from phainon_v2 import gap_guess

S = P.S
CF = P.C_F
T0 = {
    c: np.where(P.ABS <= 100, c, CF).astype(np.float32)
    for c in (0.50, 0.75, 1.00, 1.50, 2.00)
}


def exp_guess(w, med, t0):
    """G5 for Phainon: minimise E[ t0 if |g-s|<=100 else floor(|g-s|/6) ]."""
    wf = w[1:].astype(np.float32)
    if wf.sum() <= 0:
        return med
    costs = t0 @ wf
    mn = costs.min()
    idx = np.flatnonzero(costs <= mn + 1e-6)
    return int(idx[np.argmin(np.abs((idx + 1) - med))] + 1)


def opening_guess(opening, L, R, W):
    if opening.startswith('frac'):
        f = int(opening[4:]) / 100.0
        return L + int(f * W)
    if opening in ('center', 'twin', 'lot_ladder'):
        return (L + R) // 2
    if opening == 'thirds':
        return L + W // 3
    if opening == 'edge_low':
        return L
    if opening == 'edge_high':
        return R
    return (L + R) // 2


def pregen(N, seed=20261226):
    rng = np.random.default_rng(seed)
    Ws = rng.integers(400, 601, N)
    Ls = np.array([rng.integers(1, 1001 - w + 1) for w in Ws], dtype=np.int32)
    Ss = np.array([rng.integers(l, l + w) for l, w in zip(Ls, Ws)], dtype=np.int32)
    lies = rng.integers(1, 5, N)
    gap_u = rng.random((N, 6))  # gap word appears iff gap_u < 0.5
    return Ws, Ls, Ss, lies, gap_u


def simulate(opening, mid='med', g5='exp', c0=0.75, g6='cost', crop=False,
             reveal='never', orb=True, N=8000, seed=20261226):
    Ws, Ls, Ss, lies, gap_u = pregen(N, seed)
    tiers = np.empty(N, dtype=np.int32)
    trigs = np.zeros(N, dtype=bool)
    guesses_used = np.zeros(N, dtype=np.int8)
    for t in range(N):
        W, L, R, s, lie = int(Ws[t]), int(Ls[t]), int(Ls[t] + Ws[t] - 1), int(Ss[t]), int(lies[t])
        masks = np.zeros((4, 1001), dtype=bool)
        masks[:, L:R + 1] = True
        extra = 0
        prev_dir, prev_gap, prev_g = None, None, None
        tier = None
        kmax = 6 if orb else 5
        for k in range(1, kmax + 1):
            w = masks.sum(axis=0)
            med = P.median_guess(w)

            if k == 6:
                g = P.final_guess(w, med) if g6 == 'cost' else med
            elif k == 5:
                if g5 == 'exp':
                    g = exp_guess(w, med, T0[c0])
                elif g5 == 'trig':
                    g = P.trigger_guess(w, med)
                elif g5 == 'cost':
                    g = P.final_guess(w, med)
                else:
                    g = med
            elif k == 1:
                g = opening_guess(opening, L, R, W)
            elif k == 2 and opening == 'twin':
                g = (L + R) // 2 + 1
            elif k == 2 and opening == 'thirds':
                g = L + (2 * W) // 3
            elif opening == 'lot_ladder' and k >= 2 and prev_gap == 'lot':
                g = prev_g + (51 if prev_dir == 'H' else -51)
                g = min(1000, max(1, g))
            else:
                g = gap_guess(w, med) if mid == 'gap' else med

            guesses_used[t] = k
            if g == s:
                tier = 0
                break
            dist = abs(g - s)
            true_dir = 'H' if s > g else 'L'
            if k <= 4:
                obs_dir = ('L' if true_dir == 'H' else 'H') if k == lie else true_dir
                gap = ('bit' if dist <= 50 else 'lot') if gap_u[t, k - 1] < 0.5 else ''
                P.update_masks(masks, k, g, obs_dir, gap)
                prev_dir, prev_gap, prev_g = obs_dir, gap, g
                if k == 4 and reveal in ('always', 'cond'):
                    do_reveal = reveal == 'always' or (masks[3].any() and masks[:3].any())
                    if do_reveal:
                        if lie == 4:
                            masks[:3] = False
                        else:
                            masks[3] = False
                        extra = 1
            elif k == 5:
                gap = ('bit' if dist <= 50 else 'lot') if gap_u[t, 4] < 0.5 else ''
                P.update_masks(masks, 5, g, true_dir, gap)
                if orb and dist <= 100:
                    trigs[t] = True
                    if crop:
                        masks[:, 1:] &= (np.abs(S - g) <= 100)
                    continue
                tier = dist // 6
                break
            else:  # k == 6
                tier = dist // 6
                break
        if tier is None:
            tier = 0
        tiers[t] = tier + extra
    return tiers, trigs, guesses_used


def report(tiers, trigs, base=None):
    n = len(tiers)
    out = dict(
        mean=float(tiers.mean()),
        se=float(tiers.std(ddof=1) / np.sqrt(n)),
        p0=float((tiers == 0).mean()),
        p1=float((tiers <= 1).mean()),
        p3=float((tiers <= 3).mean()),
        p4=float((tiers >= 4).mean()),
        p8=float((tiers >= 8).mean()),
        trig=float(trigs.mean()),
        mean_t=float(tiers[trigs].mean()) if trigs.any() else float('nan'),
        mean_nt=float(tiers[~trigs].mean()) if (~trigs).any() else float('nan'),
    )
    if base is not None:
        d = tiers.astype(float) - base.astype(float)
        out['dmean'] = float(d.mean())
        out['dse'] = float(d.std(ddof=1) / np.sqrt(n))
    return out


MAIN = [
    ('center_med_exp',     dict(opening='center', mid='med', g5='exp', c0=0.75, crop=False)),
    ('center_med_exp_crop', dict(opening='center', mid='med', g5='exp', c0=0.75, crop=True)),
    ('center_med_exp_c05', dict(opening='center', mid='med', g5='exp', c0=0.50)),
    ('center_med_exp_c10', dict(opening='center', mid='med', g5='exp', c0=1.00)),
    ('center_med_exp_c15', dict(opening='center', mid='med', g5='exp', c0=1.50)),
    ('center_med_exp_c20', dict(opening='center', mid='med', g5='exp', c0=2.00)),
    ('center_med_trig',    dict(opening='center', mid='med', g5='trig')),
    ('center_gap_exp',     dict(opening='center', mid='gap', g5='exp', c0=0.75)),
    ('twin_med_exp',       dict(opening='twin', mid='med', g5='exp', c0=0.75)),
    ('twin_med_exp_crop',  dict(opening='twin', mid='med', g5='exp', c0=0.75, crop=True)),
    ('thirds_med_exp',     dict(opening='thirds', mid='med', g5='exp', c0=0.75)),
    ('ladder_med_exp',     dict(opening='lot_ladder', mid='med', g5='exp', c0=0.75)),
    ('edge_low_med_exp',   dict(opening='edge_low', mid='med', g5='exp', c0=0.75)),
    ('frac40_med_exp',     dict(opening='frac40', mid='med', g5='exp', c0=0.75)),
    ('frac45_med_exp',     dict(opening='frac45', mid='med', g5='exp', c0=0.75)),
    ('frac55_med_exp',     dict(opening='frac55', mid='med', g5='exp', c0=0.75)),
    ('frac60_med_exp',     dict(opening='frac60', mid='med', g5='exp', c0=0.75)),
    ('center_med_cost',    dict(opening='center', mid='med', g5='cost')),
    ('center_med_exp_medg6', dict(opening='center', mid='med', g5='exp', c0=0.75, g6='med')),
    ('center_med_exp_reveal', dict(opening='center', mid='med', g5='exp', c0=0.75, reveal='always')),
]

NOORB = [
    ('no_orb_center_med_cost', dict(opening='center', mid='med', g5='cost', orb=False)),
    ('no_orb_center_med_med',  dict(opening='center', mid='med', g5='med', orb=False)),
    ('no_orb_twin_med_cost',   dict(opening='twin', mid='med', g5='cost', orb=False)),
    ('no_orb_thirds_med_cost', dict(opening='thirds', mid='med', g5='cost', orb=False)),
    ('no_orb_ladder_med_cost', dict(opening='lot_ladder', mid='med', g5='cost', orb=False)),
    ('no_orb_edge_low_med_cost', dict(opening='edge_low', mid='med', g5='cost', orb=False)),
    ('no_orb_frac50_med_cost', dict(opening='frac50', mid='med', g5='cost', orb=False)),
]

REVEAL = [
    ('center_med_exp',             dict(opening='center', mid='med', g5='exp', c0=0.75)),
    ('center_med_exp_reveal',      dict(opening='center', mid='med', g5='exp', c0=0.75, reveal='always')),
    ('center_med_exp_reveal_cond', dict(opening='center', mid='med', g5='exp', c0=0.75, reveal='cond')),
    ('twin_med_exp',               dict(opening='twin', mid='med', g5='exp', c0=0.75)),
    ('twin_med_exp_reveal',        dict(opening='twin', mid='med', g5='exp', c0=0.75, reveal='always')),
    ('twin_med_exp_reveal_cond',   dict(opening='twin', mid='med', g5='exp', c0=0.75, reveal='cond')),
    ('thirds_med_exp',             dict(opening='thirds', mid='med', g5='exp', c0=0.75)),
    ('thirds_med_exp_reveal',      dict(opening='thirds', mid='med', g5='exp', c0=0.75, reveal='always')),
]

NOORB_REVEAL = [
    ('no_orb_center_med_cost',             dict(opening='center', mid='med', g5='cost', orb=False)),
    ('no_orb_center_med_cost_reveal',      dict(opening='center', mid='med', g5='cost', orb=False, reveal='always')),
    ('no_orb_center_med_cost_reveal_cond', dict(opening='center', mid='med', g5='cost', orb=False, reveal='cond')),
    ('no_orb_twin_med_cost',               dict(opening='twin', mid='med', g5='cost', orb=False)),
    ('no_orb_twin_med_cost_reveal',        dict(opening='twin', mid='med', g5='cost', orb=False, reveal='always')),
    ('no_orb_twin_med_cost_reveal_cond',   dict(opening='twin', mid='med', g5='cost', orb=False, reveal='cond')),
    ('no_orb_thirds_med_cost',             dict(opening='thirds', mid='med', g5='cost', orb=False)),
    ('no_orb_thirds_med_cost_reveal',      dict(opening='thirds', mid='med', g5='cost', orb=False, reveal='always')),
]


def _run_one(args):
    name, kw, N = args
    tiers, trigs, _ = simulate(N=N, **kw)
    return name, tiers, trigs


def run(configs, N, title, show_diff=True):
    print(f'\n=== {title} | N={N} | seed=20261226 ===')
    hdr = ('strategy'.ljust(26) + 'mean    se     p0    p<=1   p<=3   p>=4   p>=8   '
           'trig   mean|T mean|NT  dMean(SE)')
    print(hdr)
    workers = min(len(configs), os.cpu_count() or 1)
    results = {}
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for name, tiers, trigs in ex.map(_run_one, [(n, kw, N) for n, kw in configs]):
            results[name] = (tiers, trigs)
    base_name = configs[0][0]
    base = results[base_name][0]
    rows = []
    for name, kw in configs:
        tiers, trigs = results[name]
        r = report(tiers, trigs, base if (show_diff and name != base_name) else None)
        rows.append((name, r))
        d = ''
        if 'dmean' in r:
            d = f"{r['dmean']:+.3f}({r['dse']:.3f})"
        print(f"{name:26s} {r['mean']:5.3f} {r['se']:.3f} {r['p0']:.3f} {r['p1']:.3f} "
              f"{r['p3']:.3f} {r['p4']:.3f} {r['p8']:.3f} {r['trig']:.3f} "
              f"{r['mean_t']:5.2f} {r['mean_nt']:6.2f}  {d}")
    print(f'elapsed {time.time()-t0:.1f}s')
    return rows


if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    mode = sys.argv[2] if len(sys.argv) > 2 else 'main'
    if mode in ('main', 'both'):
        rows = run(MAIN, N, 'PHAINON ORB (6 attempts)')
        print('\nRANK by mean tier:')
        for n, r in sorted(rows, key=lambda x: x[1]['mean'])[:8]:
            print(f"  {n:26s} mean={r['mean']:.3f}  p0={r['p0']:.3f}  p<=1={r['p1']:.3f}  p<=3={r['p3']:.3f}  p>=4={r['p4']:.3f}")
        print('BEST p0:', max(rows, key=lambda x: x[1]['p0'])[0])
        print('BEST p<=1:', max(rows, key=lambda x: x[1]['p1'])[0])
        print('LOWEST p>=4:', min(rows, key=lambda x: x[1]['p4'])[0])
    if mode in ('no', 'both'):
        run(NOORB, N, 'NO ORB (5 attempts)', show_diff=False)
    if mode == 'reveal':
        run(REVEAL, N, 'REVEAL at hint 4 (Phainon orb)')
        run(NOORB_REVEAL, N, 'REVEAL at hint 4 (no orb)')
