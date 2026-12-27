import numpy as np
import phainon_sim as P

S = P.S
rng = np.random.default_rng(12345)
n_cases = 0
show = 12
for t in range(4000):
    W = int(rng.integers(400, 601))
    L = int(rng.integers(1, 1001 - W + 1))
    R = L + W - 1
    s = int(rng.integers(L, R + 1))
    lie = int(rng.integers(1, 5))
    masks = np.zeros((4, 1001), dtype=bool)
    masks[:, L:R + 1] = True
    tier = None
    log = []
    for k in range(1, 7):
        w = masks.sum(axis=0)
        med = P.median_guess(w)
        if k == 1:
            g = (L + R) // 2
        elif k == 5:
            g = P.trigger_guess(w, med)
        elif k == 6:
            g = P.final_guess(w, med)
        else:
            g = med
        if g == s:
            tier = 0
            log.append((k, g, 'EXACT', ''))
            break
        dist = abs(g - s)
        true_dir = 'H' if s > g else 'L'
        if k <= 4:
            obs_dir = ('L' if true_dir == 'H' else 'H') if k == lie else true_dir
            gap = ('bit' if dist <= 50 else 'lot') if rng.random() < 0.5 else ''
            P.update_masks(masks, k, g, obs_dir, gap)
            log.append((k, g, obs_dir, gap))
        elif k == 5:
            gap = ('bit' if dist <= 50 else 'lot') if rng.random() < 0.5 else ''
            P.update_masks(masks, 5, g, true_dir, gap)
            log.append((k, g, true_dir, gap))
            if dist <= 100:
                continue
            tier = dist // 6
            break
        else:
            tier = dist // 6
            log.append((k, g, 'final', ''))
            break
    if tier is not None and tier >= 10:
        n_cases += 1
        if n_cases <= show:
            print(f'case tier={tier} W=[{L},{R}] s={s} lie={lie}')
            for k, g, d, gap in log:
                print(f'   k={k} g={g} {d} {gap}')
            w = masks.sum(axis=0)
            nz = np.flatnonzero(w[1:]) + 1
            print('   posterior support:', nz.min(), nz.max(), 'mass', nz.size,
                  'median', P.median_guess(w), 'final', P.final_guess(w, P.median_guess(w)))
print('cases tier>=10:', n_cases, '/4000')
