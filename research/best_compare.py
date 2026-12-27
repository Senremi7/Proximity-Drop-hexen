"""Paired comparison around the best policies: conditional Reveal at hint 4."""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import backtest_all as B

CONFIGS = [
    ('center_med_exp',                  dict(opening='center', mid='med', g5='exp', c0=0.75)),
    ('center_cond',                     dict(opening='center', mid='med', g5='exp', c0=0.75, reveal='cond')),
    ('center_cond_crop',                dict(opening='center', mid='med', g5='exp', c0=0.75, reveal='cond', crop=True)),
    ('twin_med_exp',                    dict(opening='twin',   mid='med', g5='exp', c0=0.75)),
    ('twin_cond',                       dict(opening='twin',   mid='med', g5='exp', c0=0.75, reveal='cond')),
    ('twin_cond_crop',                  dict(opening='twin',   mid='med', g5='exp', c0=0.75, reveal='cond', crop=True)),
    ('twin_cond_trig',                  dict(opening='twin',   mid='med', g5='trig', c0=0.75, reveal='cond')),
    ('thirds_cond',                     dict(opening='thirds', mid='med', g5='exp', c0=0.75, reveal='cond')),
    ('ladder_cond',                     dict(opening='lot_ladder', mid='med', g5='exp', c0=0.75, reveal='cond')),
]


def _run(item):
    name, kw, N = item
    tiers, trigs, _ = B.simulate(N=N, **kw)
    return name, tiers, trigs


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    with ProcessPoolExecutor(max_workers=min(len(CONFIGS), os.cpu_count() or 1)) as ex:
        res = dict((n, (t, tr)) for n, t, tr in ex.map(_run, [(n, kw, N) for n, kw in CONFIGS]))
    base = res['center_med_exp'][0]
    print(f'=== BEST-POLICY COMPARE | N={N} | seed=20261226 ===')
    for name, _ in CONFIGS:
        t, tr = res[name]
        r = B.report(t, tr, base if name != 'center_med_exp' else None)
        d = f"{r['dmean']:+.3f}({r['dse']:.3f})" if 'dmean' in r else ''
        print(f"{name:20s} mean={r['mean']:.3f} se={r['se']:.3f} p0={r['p0']:.3f} "
              f"p<=1={r['p1']:.3f} p<=3={r['p3']:.3f} p>=4={r['p4']:.3f} "
              f"p>=8={r['p8']:.3f} trig={r['trig']:.3f}  vs_base {d}")
    for a, b in [('twin_cond', 'center_cond'), ('center_cond', 'center_med_exp'),
                 ('twin_cond', 'twin_med_exp'), ('twin_cond_crop', 'twin_cond'),
                 ('center_cond_crop', 'center_cond'), ('twin_cond_trig', 'twin_cond')]:
        d = res[a][0].astype(float) - res[b][0].astype(float)
        print(f"PAIRED {a} - {b}: {d.mean():+.3f} (SE {d.std(ddof=1)/np.sqrt(N):.3f})")


if __name__ == '__main__':
    main()
