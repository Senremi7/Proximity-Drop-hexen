"""Replay the 10 random games to hint 4 and print the EV reveal suggestion (Python side)."""
import json

import numpy as np

import backtest_all as B

T0 = B.T0[0.75]
data = json.load(open('random_practice_games.json', encoding='utf-8'))
S = np.arange(1, 1001)
for g in data['games']:
    L, R = g['L'], g['R']
    masks = np.zeros((4, 1001), dtype=bool)
    masks[:, L:R + 1] = True
    for k, (d, gap) in enumerate(g['hints'], start=1):
        if k > 4:
            break
        guess = g['guesses'][k - 1]
        for j in range(4):
            m = masks[j]
            truth = ('L' if d == 'H' else 'H') if (j + 1) == k else d
            idx = np.flatnonzero(m)
            keep = (idx > guess) if truth == 'H' else (idx < guess)
            if gap == 'bit':
                keep &= np.abs(idx - guess) <= 50
            elif gap == 'lot':
                keep &= np.abs(idx - guess) >= 51
            new = np.zeros(1001, dtype=bool)
            new[idx[keep]] = True
            masks[j] = new
    w = masks.sum(axis=0)[1:].astype(np.float32)
    m3 = masks[3, 1:].astype(np.float32)
    rest = w - m3
    tot = w.sum()
    skip = float((T0 @ w).min()) / tot
    b_lie = float((T0 @ m3).min()) if m3.any() else 0.0
    b_truth = float((T0 @ rest).min()) if rest.any() else 0.0
    rev = 1 + (b_lie + b_truth) / tot
    sug = (m3.any() and rest.any() and rev < skip - 1e-6)
    print(f"{g['label']}: {'REVEAL' if sug else 'skip  '} skip={skip:.2f} rev={rev:.2f} pLie={(m3.sum()/tot*100):.0f}%")
