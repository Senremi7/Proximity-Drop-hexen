import numpy as np, time, sys

# ---------------- Game dataset (windowed games from user logs) ----------------
# hint = (direction 'H'/'L', gap '' | 'bit' | 'lot')
# orb True => 6 attempts were observed (Phainon); secret None => unknown
GAMES = [
    dict(name='P1',  L=225, R=793, secret=434, orb=True,
         guesses=[510, 510, 367, 367, 367, 464],
         hints=[('L', ''), ('L', ''), ('H', ''), ('L', 'lot'), ('H', 'lot'), ('L', 'bit')]),
    dict(name='P2',  L=208, R=799, secret=694, orb=True,
         guesses=[504, 504, 504, 652, 678, 691],
         hints=[('H', ''), ('L', ''), ('H', ''), ('H', 'bit'), ('H', 'bit'), ('H', 'bit')]),
    dict(name='P3',  L=116, R=615, secret=271, orb=True,
         guesses=[211, 720, 350, 315, 312, 311],
         hints=[('H', 'lot'), ('H', ''), ('L', ''), ('L', 'bit'), ('L', ''), ('L', '')]),
    dict(name='P4',  L=455, R=670, secret=632, orb=True,
         guesses=[414, 976, 760, 520, 634, 623],
         hints=[('H', 'lot'), ('H', 'lot'), ('L', 'lot'), ('H', 'lot'), ('L', ''), ('H', '')]),
    dict(name='P5',  L=641, R=834, secret=797, orb=True,
         guesses=[600, 700, 850, 900, 800, 763],
         hints=[('H', ''), ('H', 'lot'), ('H', ''), ('L', 'lot'), ('L', ''), ('H', '')]),
    dict(name='P6',  L=303, R=800, secret=489, orb=True,
         guesses=[500, 530, 470, 450, 481, 482],
         hints=[('L', 'bit'), ('L', ''), ('L', 'bit'), ('H', 'bit'), ('H', ''), ('H', '')]),
    dict(name='P7',  L=22,  R=470, secret=187, orb=True,
         guesses=[246, 245, 108, 64, 154, 174],
         hints=[('L', 'lot'), ('L', 'lot'), ('L', ''), ('H', 'lot'), ('H', 'bit'), ('H', '')]),
    dict(name='P8',  L=163, R=630, secret=591, orb=True,
         guesses=[396, 397, 514, 514, 597, 581],
         hints=[('H', ''), ('H', ''), ('L', 'lot'), ('H', 'lot'), ('L', 'bit'), ('H', 'bit')]),
    dict(name='P9',  L=306, R=726, secret=319, orb=True,
         guesses=[516, 517, 517, 386, 346, 325],
         hints=[('H', ''), ('L', 'lot'), ('L', 'lot'), ('L', ''), ('L', ''), ('L', 'bit')]),
    dict(name='P10', L=69,  R=622, secret=214, orb=True,
         guesses=[345, 344, 345, 181, 206, 219],
         hints=[('L', ''), ('H', ''), ('L', 'lot'), ('H', 'bit'), ('H', 'bit'), ('L', '')]),
    dict(name='P11', L=295, R=830, secret=634, orb=True,
         guesses=[563, 564, 563, 697, 605, 626],
         hints=[('H', ''), ('L', ''), ('H', ''), ('L', 'lot'), ('H', ''), ('H', '')]),
    dict(name='N1',  L=98,  R=501, secret=216, orb=False,
         guesses=[299, 350, 330, 150, 225],
         hints=[('H', ''), ('L', ''), ('L', ''), ('H', ''), ('L', '')]),
    dict(name='N2',  L=292, R=741, secret=733, orb=False, reveal='truth',
         guesses=[500, 378, 415, 550, 654],
         hints=[('L', ''), ('H', ''), ('H', 'lot'), ('H', 'lot'), ('H', '')]),
    dict(name='N3',  L=128, R=641, secret=None, orb=True, reveal='truth',
         guesses=[384, 385, 513, 578, 449, 392],
         hints=[('H', ''), ('H', ''), ('H', ''), ('L', ''), ('L', 'lot'), ('L', 'bit')]),
]


def validate():
    ok_all = True
    print('VALIDATION')
    for gm in GAMES:
        name, L, R = gm['name'], gm['L'], gm['R']
        gs, hs, s = gm['guesses'], gm['hints'], gm.get('secret')
        if s is None:
            print(f'{name}: secret unknown, skipped (orb={len(gs) == 6})')
            continue
        mism = []
        gapok = True
        for k, (g, (d, gap)) in enumerate(zip(gs, hs), start=1):
            if s == g:
                true = '='
            else:
                true = 'H' if s > g else 'L'
            if true != '=' and d != true:
                mism.append(k)
            if gap:
                dist = abs(s - g)
                want = 'bit' if dist <= 50 else 'lot'
                if gap != want:
                    gapok = False
                    print(f'   {name} gap mismatch k={k} dist={dist}')
        lie = mism[0] if len(mism) == 1 else None
        ok_lie = (len(mism) == 1 and mism[0] <= 4)
        ok_win = L <= s <= R
        orb = len(gs) == 6
        ok_orb = (not orb) or abs(gs[4] - s) <= 100
        rev = gm.get('reveal')
        ok_rev = True
        if rev and lie is not None:
            ok_rev = (rev == 'lie') == (lie == 4)
        flag = 'OK' if (ok_lie and gapok and ok_win and ok_orb and ok_rev) else 'BAD'
        print(f'{name:3s} lie={lie} mism={mism} gap={"OK" if gapok else "BAD"} '
              f'orb={"OK" if ok_orb else "BAD"} win={"OK" if ok_win else "BAD"} '
              f'rev={"OK" if ok_rev else "BAD"}  s={s} [{L},{R}]  {flag}')
        ok_all &= (ok_lie and gapok and ok_win and ok_orb and ok_rev)
    print('ALL VALID' if ok_all else 'SOME INVALID')
    print()


# ---------------- Simulation ----------------
S = np.arange(1, 1001)  # s index 0..999 corresponds to number 1..1000
ABS = np.abs(S[:, None] - S[None, :])
A_F = (ABS <= 100).astype(np.float32)          # trigger mass
C_F = (ABS // 6).astype(np.float32)            # tier cost


def update_masks(masks, k, g, obs_dir, gap):
    """k = attempt number (1..5); obs_dir = 'H'/'L'; gap = ''/'bit'/'lot'.
       Direction lies exactly once among k=1..4; a lying hint is a flipped direction.
       Gap word always true. Strict sides: a continued game also tells us s != g."""
    gt = S > g                # true if number higher than guess
    lt = S < g                # true if number lower than guess
    spoken = gt if obs_dir == 'H' else lt       # consistent with the word
    opposite = lt if obs_dir == 'H' else gt     # the lie: opposite strict side
    bit = np.abs(S - g) <= 50
    for j in range(4):
        if k <= 4 and (j + 1) == k:
            m = opposite
        else:
            m = spoken
        if gap == 'bit':
            m = m & bit
        elif gap == 'lot':
            m = m & ~bit
        masks[j, 1:] &= m
    return masks


def median_guess(w):
    c = np.cumsum(w[1:])
    total = c[-1]
    if total <= 0:
        return 500
    idx = np.searchsorted(c, total * 0.5)
    return int(idx + 1)


def trigger_guess(w, med):
    wf = w[1:].astype(np.float32)
    if wf.sum() <= 0:
        return med
    scores = A_F @ wf
    mx = scores.max()
    idx = np.flatnonzero(scores >= mx - 1e-6)
    return int(idx[np.argmin(np.abs((idx + 1) - med))] + 1)


def final_guess(w, med):
    wf = w[1:].astype(np.float32)
    if wf.sum() <= 0:
        return med
    costs = C_F @ wf
    mn = costs.min()
    idx = np.flatnonzero(costs <= mn + 1e-6)
    return int(idx[np.argmin(np.abs((idx + 1) - med))] + 1)


def simulate(strategy, N, reveal='never', seed=20261226):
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
            med = median_guess(w)
            if k == 6:
                g = final_guess(w, med)
            elif k == 5:
                g = trigger_guess(w, med)
            elif k == 1:
                if strategy.startswith('frac'):
                    f = int(strategy[4:]) / 100.0
                    g = L + int(f * W)
                elif strategy in ('center', 'twin', 'lot_ladder'):
                    g = (L + R) // 2
                elif strategy == 'thirds':
                    g = L + W // 3
                elif strategy == 'edge_low':
                    g = L
                elif strategy == 'edge_high':
                    g = R
                else:
                    g = med
            elif k == 2 and strategy == 'twin':
                g = (L + R) // 2 + 1
            elif k == 2 and strategy == 'thirds':
                g = L + (2 * W) // 3
            elif strategy == 'lot_ladder' and k >= 2 and prev_gap == 'lot':
                g = prev_g + (51 if prev_dir == 'H' else -51)
                g = min(1000, max(1, g))
            else:
                g = med
            if g == s:
                tier = 0
                break
            dist = abs(g - s)
            true_dir = 'H' if s > g else 'L'
            if k <= 4:
                obs_dir = ('L' if true_dir == 'H' else 'H') if k == lie else true_dir
                if rng.random() < 0.5:
                    gap = 'bit' if dist <= 50 else 'lot'
                else:
                    gap = ''
                update_masks(masks, k, g, obs_dir, gap)
                prev_dir, prev_gap, prev_g = obs_dir, gap, g
                if k == 4 and reveal == 'always':
                    if lie == 4:
                        masks[:3] = False
                    else:
                        masks[3] = False
                    extra = 1
            elif k == 5:
                if rng.random() < 0.5:
                    gap = 'bit' if dist <= 50 else 'lot'
                else:
                    gap = ''
                update_masks(masks, 5, g, true_dir, gap)
                if dist <= 100:
                    trigs[t] = True
                    continue
                else:
                    tier = dist // 6
                    break
            else:  # k == 6 (guaranteed trigger path)
                tier = dist // 6
                break
        if tier is None:
            tier = 0
        tiers[t] = tier + extra
    return tiers, trigs


def report(name, tiers, trigs):
    n = len(tiers)
    return dict(name=name, n=n, mean=float(tiers.mean()),
                p0=float((tiers == 0).mean()), p1=float((tiers <= 1).mean()),
                p2=float((tiers <= 2).mean()), p3=float((tiers <= 3).mean()),
                p4plus=float((tiers >= 4).mean()), trig=float(trigs.mean()))


if __name__ == '__main__':
    validate()
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    mode = sys.argv[2] if len(sys.argv) > 2 else 'main'
    if mode == 'frac':
        strategies = ['frac35', 'frac40', 'frac45', 'frac50', 'frac55', 'frac60', 'frac65']
        reveals = ('never',)
    else:
        strategies = ['center', 'twin', 'thirds', 'edge_low', 'lot_ladder']
        reveals = ('never', 'always')
    print(f'SIMULATION Phainon 6-guess game, N={N}, seed=20261226, '
          f'tier=floor(|g_last-s|/6)')
    header = 'strategy      reveal  mean   p0    p<=1  p<=2  p<=3  p>=4  trigger'
    print(header)
    results = []
    t0 = time.time()
    for reveal in reveals:
        for st in strategies:
            tiers, trigs = simulate(st, N, reveal=reveal)
            r = report(st, tiers, trigs)
            results.append((reveal, r))
            print(f"{st:13s} {reveal:6s} {r['mean']:5.3f} {r['p0']:5.3f} {r['p1']:5.3f} "
                  f"{r['p2']:5.3f} {r['p3']:5.3f} {r['p4plus']:5.3f} {r['trig']:5.3f}")
            if reveal == 'never':
                hist = np.bincount(np.clip(tiers, 0, 12), minlength=13)[:13]
                print('   tier hist 0..12:', ' '.join(f'{x / len(tiers):.3f}' for x in hist))
    print(f'elapsed {time.time()-t0:.1f}s')
    # winners
    print()
    for reveal in reveals:
        rs = sorted([r for rv, r in results if rv == reveal], key=lambda x: x['mean'])
        print(reveal, 'best mean:', rs[0]['name'], f"{rs[0]['mean']:.3f}",
              '| best p0:', max([r for rv, r in results if rv == reveal], key=lambda x: x['p0'])['name'],
              max([r['p0'] for rv, r in results if rv == reveal]))
