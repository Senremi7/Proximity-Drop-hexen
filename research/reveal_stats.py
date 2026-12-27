"""How often does the conditional Reveal fire, and what does it do to tier 0/1?"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import backtest_all as B
import phainon_sim as P
from phainon_v2 import gap_guess

T0 = B.T0[0.75]


def sim(opening, reveal, N=10000, seed=20261226):
    Ws, Ls, Ss, lies, gap_u = B.pregen(N, seed)
    tiers = np.empty(N, dtype=np.int32)
    trigs = np.zeros(N, dtype=bool)
    rev = np.zeros(N, dtype=bool)
    rev_lie = np.zeros(N, dtype=bool)
    for t in range(N):
        W = int(Ws[t]); L = int(Ls[t]); R = L + W - 1
        s = int(Ss[t]); lie = int(lies[t])
        masks = np.zeros((4, 1001), dtype=bool)
        masks[:, L:R + 1] = True
        extra = 0
        for k in range(1, 7):
            w = masks.sum(axis=0)
            med = P.median_guess(w)
            if k == 6:
                g = P.final_guess(w, med)
            elif k == 5:
                g = B.exp_guess(w, med, T0)
            elif k == 1:
                g = B.opening_guess(opening, L, R, W)
            elif k == 2 and opening == 'twin':
                g = (L + R) // 2 + 1
            else:
                g = med
            if g == s:
                tiers[t] = extra
                break
            dist = abs(g - s)
            true_dir = 'H' if s > g else 'L'
            if k <= 4:
                obs_dir = ('L' if true_dir == 'H' else 'H') if k == lie else true_dir
                gap = ('bit' if dist <= 50 else 'lot') if gap_u[t, k - 1] < 0.5 else ''
                P.update_masks(masks, k, g, obs_dir, gap)
                if k == 4:
                    do = reveal == 'always' or (reveal == 'cond' and masks[3].any() and masks[:3].any())
                    if do:
                        rev[t] = True
                        if lie == 4:
                            rev_lie[t] = True
                            masks[:3] = False
                        else:
                            masks[3] = False
                        extra = 1
            elif k == 5:
                gap = ('bit' if dist <= 50 else 'lot') if gap_u[t, 4] < 0.5 else ''
                P.update_masks(masks, 5, g, true_dir, gap)
                if dist <= 100:
                    trigs[t] = True
                    continue
                tiers[t] = dist // 6 + extra
                break
            else:
                tiers[t] = dist // 6 + extra
                break
        else:
            tiers[t] = extra
    return opening, reveal, tiers, trigs, rev, rev_lie


def show(res):
    opening, reveal, tiers, trigs, rev, rev_lie = res
    n = len(tiers)
    m = tiers == 0
    m1 = tiers == 1
    line = (f"{opening:6s} {reveal:5s} mean={tiers.mean():.3f} "
            f"P(t0)={m.mean()*100:.1f}% P(t1)={m1.mean()*100:.1f}% P(t<=1)={((tiers<=1).mean())*100:.1f}% "
            f"P(t<=3)={((tiers<=3).mean())*100:.1f}% trig={trigs.mean()*100:.1f}% "
            f"reveal={rev.mean()*100:.1f}%")
    print(line, flush=True)
    if rev.any():
        print(f"       among {rev.sum()} reveals: P(t0)={m[rev].mean()*100:.1f}% "
              f"P(t1)={m1[rev].mean()*100:.1f}% mean={tiers[rev].mean():.2f} "
              f"lie4={rev_lie.sum()} ({rev_lie.mean()*100:.1f}% of all games)", flush=True)
        print(f"       no reveal: P(t0)={m[~rev].mean()*100:.1f}% P(t1)={m1[~rev].mean()*100:.1f}% "
              f"mean={tiers[~rev].mean():.2f}", flush=True)


if __name__ == '__main__':
    jobs = [('center', 'cond'), ('twin', 'cond'), ('center', 'never'), ('twin', 'never')]
    with ProcessPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(sim, o, r) for o, r in jobs]
        for f in futs:
            show(f.result())
