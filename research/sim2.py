"""Fast numpy Monte Carlo for Proximity Drop opening strategies (no Reveal).

Model:
- window width W uniform 400..600, placed uniformly inside 1..1000
- secret uniform in window
- exactly one of hints 1..4 lies (inverts direction); gap word always true
- gap word present with prob 0.5: 'by a bit' if |s-g|<=50 else 'by a lot'
- player: 4 hypothesis masks over s (j = which hint lied). Guess = weighted median
  (weight = number of live lines covering s). Final guess minimises E[floor(|g-s|/6)].
- tier = floor(|g-s|/6); exact hit on any guess -> tier 0
"""
import random, sys, time
import numpy as np

def make_window(rng):
    W = rng.randint(400, 600)
    L = rng.randint(1, 1001 - W)
    return L, L + W - 1

def play(rng, opening, tier_div=6):
    L, R = make_window(rng)
    W = R - L + 1
    s = rng.randint(L, R)
    liar = rng.randrange(4)

    idx = np.arange(W)
    rows = np.ones((4, W), dtype=bool)

    def apply_hint(g):
        nonlocal rows
        gidx = g - L
        d = abs(s - g)
        true_dir = 1 if s > g else -1
        dir_code = -true_dir if cur_hint == liar else true_dir
        if rng.random() < 0.5:
            gap = 0 if d <= 50 else 1
        else:
            gap = 2
        if gap == 0:
            gmask = (idx >= gidx - 50) & (idx <= gidx + 50)
        elif gap == 1:
            gmask = (idx <= gidx - 51) | (idx >= gidx + 51)
        else:
            gmask = np.ones(W, dtype=bool)
        truth_dir = (idx > gidx) if dir_code > 0 else (idx < gidx)
        lie_dir = (idx < gidx) if dir_code > 0 else (idx > gidx)
        for j in range(4):
            dm = lie_dir if j == cur_hint else truth_dir
            rows[j] &= dm & gmask

    guesses = []
    for cur_hint in range(4):
        if cur_hint < len(opening):
            g = opening[cur_hint](L, R)
        else:
            w = rows.sum(axis=0)
            tot = int(w.sum())
            if tot == 0:
                g = (L + R) // 2
            else:
                cum = np.cumsum(w)
                gidx = int(np.argmax(cum * 2 >= tot))
                g = L + gidx
        g = max(L, min(R, g))
        if g == s:
            return 0
        apply_hint(g)
        guesses.append(g)

    w = rows.sum(axis=0).astype(np.int64)
    if w.sum() == 0:
        g5 = (L + R) // 2
    else:
        D = np.abs(np.arange(W)[:, None] - np.arange(W)[None, :]) // tier_div
        cost = D @ w
        g5 = L + int(np.argmin(cost))
    return abs(g5 - s) // tier_div


def middle(L, R):
    return (L + R) // 2

def third1(L, R):
    W = R - L + 1
    return L + W // 3

def third2(L, R):
    W = R - L + 1
    return L + 2 * W // 3

def low_edge(L, R):
    return L

def high_edge(L, R):
    return R

def twin1(L, R):
    return (L + R) // 2

def twin2(L, R):
    return (L + R) // 2 + 1

strategies = {
    "middle-first": [middle],
    "thirds": [third1, third2],
    "twin": [twin1, twin2],
    "edge (low)": [low_edge],
    "both edges": [low_edge, high_edge],
}

def run(n=5000):
    rng = random.Random(20261226)
    t0 = time.time()
    for name, op in strategies.items():
        total = 0
        tiers = [0] * 12
        for _ in range(n):
            t = play(rng, op)
            total += t
            tiers[min(t, 11)] += 1
        print(f"{name:12s}  avg tier = {total / n:.3f}   p(tier<=3) = {sum(tiers[:4]) / n:.3f}   "
              f"p(tier==0) = {tiers[0] / n:.3f}", flush=True)
    print(f"elapsed {time.time() - t0:.1f}s")

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    run(n)
