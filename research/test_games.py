import numpy as np
import phainon_sim as P
from phainon_v2 import exp_guess


def play(rng, opening='center', midrule='med', g5rule='exp'):
    W = int(rng.integers(400, 601))
    L = int(rng.integers(1, 1001 - W + 1))
    R = L + W - 1
    s = int(rng.integers(L, R + 1))
    lie = int(rng.integers(1, 5))
    masks = np.zeros((4, 1001), dtype=bool)
    masks[:, L:R + 1] = True
    rec = {'L': L, 'R': R, 'W': W, 's': s, 'lie': lie, 'hints': [], 'tier': None, 'orb': False}
    for k in range(1, 7):
        w = masks.sum(axis=0)
        med = P.median_guess(w)
        if k == 6:
            g = P.final_guess(w, med)
        elif k == 5:
            g = exp_guess(w, med) if g5rule == 'exp' else P.trigger_guess(w, med)
        elif k == 1:
            g = (L + R) // 2
        else:
            g = med
        if g == s:
            rec['hints'].append(dict(k=k, g=g, d=0, true_dir=None, obs_dir=None, gap=None,
                                     lie_flag=False, gap_ok=True))
            rec['tier'] = 0
            rec['exact'] = True
            break
        dist = abs(g - s)
        true_dir = 'H' if s > g else 'L'
        if k <= 4:
            if k == lie:
                obs_dir = 'L' if true_dir == 'H' else 'H'
            else:
                obs_dir = true_dir
            gap = ('bit' if dist <= 50 else 'lot') if rng.random() < 0.5 else ''
            lie_flag = (k == lie)
        elif k == 5:
            obs_dir = true_dir
            gap = ('bit' if dist <= 50 else 'lot') if rng.random() < 0.5 else ''
            lie_flag = False
        else:
            obs_dir = true_dir
            gap = ('bit' if dist <= 50 else 'lot') if rng.random() < 0.5 else ''
            lie_flag = False
        gap_ok = (gap == '') or (gap == 'bit' and dist <= 50) or (gap == 'lot' and dist >= 51)
        rec['hints'].append(dict(k=k, g=g, d=dist, true_dir=true_dir, obs_dir=obs_dir,
                                 gap=gap, lie_flag=lie_flag, gap_ok=gap_ok))
        if k <= 4:
            P.update_masks(masks, k, g, obs_dir, gap)
        elif k == 5:
            P.update_masks(masks, 5, g, true_dir, gap)
            if dist <= 100:
                rec['orb'] = True
                continue
            else:
                rec['tier'] = dist // 6
                break
        else:
            rec['tier'] = dist // 6
            break
    if rec['tier'] is None:
        rec['tier'] = 0
    return rec


def fmt(rec):
    out = []
    out.append(f"W {rec['L']}-{rec['R']} (W={rec['W']}) | secret {rec['s']} | lie hint {rec['lie']} | orb={'YES' if rec['orb'] else 'NO'} | tier={rec['tier']}")
    for h in rec['hints']:
        k = h['k']
        if h['d'] == 0 and h['true_dir'] is None:
            out.append(f"  G{k} {h['g']} -> EXACT secret {rec['s']} (tier 0)")
            continue
        word = {'H': 'HIGHER', 'L': 'LOWER'}[h['obs_dir']]
        gapw = {'': '', 'bit': ' by a bit', 'lot': ' by a lot'}[h['gap']]
        extra = ''
        if k <= 4:
            extra = ' [LIE: truth is ' + {'H': 'HIGHER', 'L': 'LOWER'}[h['true_dir']] + ']' if h['lie_flag'] else ' [true]'
        elif k == 5:
            extra = ' [true, hint 5]'
        else:
            extra = ' [hint 6, truth]'
        out.append(f"  G{k} {h['g']} -> {word}{gapw} | dist={h['d']}{extra} gap_ok={h['gap_ok']}")
        if k == 5 and rec['orb'] and h['d'] <= 100:
            out.append("     -> |G5-s| <= 100: Phainon grants attempt 6")
        if k == 5 and not rec['orb']:
            out.append(f"     -> |G5-s|={h['d']} > 100: no attempt 6; tier = {h['d']}//6 = {rec['tier']}")
        if k == 6:
            out.append(f"     -> final tier = {h['d']}//6 = {rec['tier']}")
    return '\n'.join(out)


def independent_validate(rec):
    """Brute-force the lie position from the transcript alone (no generator state)."""
    L, R, s = rec['L'], rec['R'], rec['s']
    hints = rec['hints']
    good = []
    for j in range(1, 5):
        ok = L <= s <= R
        for h in hints:
            k = h['k']
            if k > 4:
                if h['obs_dir'] is not None and h['obs_dir'] != h['true_dir']:
                    ok = False
                continue
            truth_dir = 'H' if s > h['g'] else 'L'
            expect = ('L' if truth_dir == 'H' else 'H') if k == j else truth_dir
            if expect != h['obs_dir']:
                ok = False
            if h['gap'] == 'bit' and abs(h['g'] - s) > 50:
                ok = False
            if h['gap'] == 'lot' and abs(h['g'] - s) < 51:
                ok = False
        if ok:
            good.append(j)
    last = hints[-1]
    tier_ok = rec['tier'] == (0 if last.get('true_dir') is None else abs(last['g'] - s) // 6)
    orb_ok = rec['orb'] == (len(hints) >= 6)
    return len(good) == 1 and good[0] == rec['lie'] and tier_ok and orb_ok, good


if __name__ == '__main__':
    rng = np.random.default_rng(20261227)
    print('RANDOM TEST GAMES — recommended policy (center, median, expected-cost G5, median G6), no reveal')
    print('Verify per game: (a) gap word matches real distance, (b) exactly one LIE among hints 1-4,')
    print('(c) every other direction truthful, (d) hint 5 truthful, (e) orb rule, (f) final tier.')
    print()
    for i in range(6):
        rec = play(rng)
        print(f"--- GAME {i+1} ---")
        print(fmt(rec))
        ok, good = independent_validate(rec)
        print(f"  independent validator: {'OK' if ok else 'FAIL'} (consistent lie positions: {good})")
        print()
