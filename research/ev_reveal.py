"""EV-optimal reveal at hint 4: reveal iff expected future tier is lower with the reveal."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import backtest_all as B
import phainon_sim as P

T0 = B.T0[0.75]


def sim(opening, N=10000, seed=20261226):
    Ws, Ls, Ss, lies, gap_u = B.pregen(N, seed)
    tiers = np.empty(N, dtype=np.int32)
    trigs = np.zeros(N, dtype=bool)
    rev = np.zeros(N, dtype=bool)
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
                    w1 = masks.sum(axis=0)[1:].astype(np.float32)
                    m3 = masks[3, 1:].astype(np.float32)
                    tot = float(w1.sum())
                    if tot > 0:
                        skip = float((T0 @ w1).min()) / tot
                        b_lie = float((T0 @ m3).min()) if m3.any() else 0.0
                        rest = w1 - m3
                        b_truth = float((T0 @ rest).min()) if rest.any() else 0.0
                        rev_ev = 1.0 + (b_lie + b_truth) / tot
                        if rev_ev < skip - 1e-6:
                            rev[t] = True
                            if lie == 4:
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
    return opening, tiers, trigs, rev


def show(res):
    opening, tiers, trigs, rev = res
    n = len(tiers)
    print(f"{opening:6s} EV    mean={tiers.mean():.3f} P(t0)={(tiers==0).mean()*100:.1f}% "
          f"P(t1)={(tiers==1).mean()*100:.1f}% P(<=1)={(tiers<=1).mean()*100:.1f}% "
          f"P(<=3)={(tiers<=3).mean()*100:.1f}% P(>=8)={(tiers>=8).mean()*100:.1f}% "
          f"trig={trigs.mean()*100:.1f}% reveal={rev.mean()*100:.1f}%", flush=True)


if __name__ == '__main__':
    jobs = [('center',), ('twin',)]
    with ProcessPoolExecutor(max_workers=2) as ex:
        futs = [ex.submit(sim, *j) for j in jobs]
        for f in futs:
            show(f.result())
