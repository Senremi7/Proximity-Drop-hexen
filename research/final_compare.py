"""Final twin-vs-center conditional-reveal comparison with tier histograms and reward EV."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import backtest_all as B

CONFIGS = [
    ('center_cond', dict(opening='center', mid='med', g5='exp', c0=0.75, reveal='cond')),
    ('twin_cond',   dict(opening='twin',   mid='med', g5='exp', c0=0.75, reveal='cond')),
]

# guide's "chance all 3 cards stay 5*" by tier, 0..6; 7+ forced 4* -> 0
CHANCE = np.array([1.00, 0.81, 0.64, 0.52, 0.41, 0.32, 0.26] + [0.0] * 60, dtype=float)


def _run(item):
    name, kw, N = item
    tiers, trigs, _ = B.simulate(N=N, **kw)
    return name, tiers, trigs


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    with ProcessPoolExecutor(max_workers=2) as ex:
        res = dict((n, (t, tr)) for n, t, tr in ex.map(_run, [(n, kw, N) for n, kw in CONFIGS]))
    base = res['center_cond'][0]
    print(f'=== FINAL COMPARE | N={N} | seed=20261226 ===')
    for name, _ in CONFIGS:
        t, tr = res[name]
        r = B.report(t, tr, base if name != 'center_cond' else None)
        ev = float(CHANCE[np.minimum(t, 70)].mean())
        print(f"\n{name}: mean={r['mean']:.4f} se={r['se']:.4f} p0={r['p0']:.4f} "
              f"p<=1={r['p1']:.4f} p<=3={r['p3']:.4f} p>=4={r['p4']:.4f} p>=8={r['p8']:.4f} trig={r['trig']:.4f}")
        print(f"EV(all3 5*)={ev:.4f}")
        if 'dmean' in r:
            print(f"paired diff vs center_cond: {r['dmean']:+.4f} (SE {r['dse']:.4f})")
        hist = np.bincount(np.minimum(t, 20), minlength=21)
        print('tier hist (%):', ' '.join(f'{i}:{100*hist[i]/N:.2f}' for i in range(0, 11)),
              f'11+:{100*hist[11:].sum()/N:.2f}')
    for a, b in [('twin_cond', 'center_cond')]:
        d = res[a][0].astype(float) - res[b][0].astype(float)
        print(f"\nPAIRED tier {a} - {b}: {d.mean():+.4f} (SE {d.std(ddof=1)/np.sqrt(N):.4f})")
        ev_a = CHANCE[np.minimum(res[a][0], 70)]
        ev_b = CHANCE[np.minimum(res[b][0], 70)]
        dd = ev_a - ev_b
        print(f"PAIRED EV {a} - {b}: {dd.mean():+.4f} (SE {dd.std(ddof=1)/np.sqrt(N):.4f})")


if __name__ == '__main__':
    main()
