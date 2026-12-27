"""Monte Carlo check of the Proximity Drop guide's opening scores (bitmask version).

Model (working assumptions):
- window [L, R] width W uniform 400..600, L uniform so window inside 1..1000
- secret uniform in window
- exactly one of hints 1..4 lies (direction inverted); gap word always true
- gap word shown with prob 0.5: 'bit' if dist<=50 else 'lot'
- player keeps posterior over (liar index j, secret s): 4 bitmasks of possible s
- opening guesses are fixed; afterwards guess = weighted median of posterior
  (weight = number of live lie-lines covering s); final guess minimises E[floor(|g-s|/6)]
- tier = floor(|g-s|/6); an exact hit ends the game with tier 0
"""
import random, sys, time

def make_window(rng):
    W = rng.randint(400, 600)
    L = rng.randint(1, 1001 - W)
    return L, L + W - 1

def play(rng, opening, W_gap=0):
    L, R = make_window(rng)
    W = R - L + 1
    full = (1 << W) - 1
    s = rng.randint(L, R)
    sbit = 1 << (s - L)
    liar = rng.randrange(4)

    rows = [full, full, full, full]

    def apply_hint(g, hint_idx):
        gidx = g - L
        d = abs(s - g)
        true_dir = 1 if s > g else -1
        dir_code = -true_dir if hint_idx == liar else true_dir
        if rng.random() < 0.5:
            gap = 0 if d <= 50 else 1
        else:
            gap = 2
        # direction masks: s > g -> bits gidx+1..W-1 ; s < g -> bits 0..gidx-1
        hi_mask = full & ~((1 << (gidx + 1)) - 1)
        lo_mask = (1 << gidx) - 1
        # gap masks
        if gap == 0:
            a = max(0, gidx - 50); b = min(W - 1, gidx + 50)
            gap_mask = ((1 << (b - a + 1)) - 1) << a
        elif gap == 1:
            a = max(0, gidx - 50); b = min(W - 1, gidx + 50)
            gap_mask = full & ~(((1 << (b - a + 1)) - 1) << a)
        else:
            gap_mask = full
        for j in range(4):
            dir_mask = hi_mask if dir_code > 0 else lo_mask
            if j == hint_idx:
                dir_mask = lo_mask if dir_code > 0 else hi_mask
            rows[j] &= dir_mask & gap_mask

    def median_guess():
        tot = sum(r.bit_count() for r in rows)
        if tot == 0:
            return (L + R) // 2
        # binary search smallest gidx with cumulative weight >= tot/2
        lo_i, hi_i = 0, W - 1
        while lo_i < hi_i:
            mid = (lo_i + hi_i) // 2
            cum = 0
            mask = (1 << (mid + 1)) - 1
            for r in rows:
                cum += (r & mask).bit_count()
            if cum * 2 >= tot:
                hi_i = mid
            else:
                lo_i = mid + 1
        return L + lo_i

    def w_array():
        w = [0] * W
        for idx in range(W):
            bit = 1 << idx
            c = 0
            for r in rows:
                if r & bit:
                    c += 1
            w[idx] = c
        return w

    def final_guess():
        w = w_array()
        if not any(w):
            return (L + R) // 2
        pre_w = [[0] * (W + 1) for _ in range(6)]
        pre_iw = [[0] * (W + 1) for _ in range(6)]
        for r in range(6):
            pw = pre_w[r]; pi = pre_iw[r]
            cw = ci = 0
            for i in range(W):
                if i % 6 == r:
                    cw += w[i]; ci += w[i] * i
                pw[i + 1] = cw; pi[i + 1] = ci
        tot_w = [pre_w[r][W] for r in range(6)]
        tot_iw = [pre_iw[r][W] for r in range(6)]
        best_g, best_c = 0, None
        for gidx in range(W):
            c = 0
            for r in range(6):
                sw = pre_w[r][gidx + 1]; siw = pre_iw[r][gidx + 1]
                if sw:
                    mod = (gidx - r) % 6
                    c += (gidx * sw - siw - mod * sw) // 6
                sw = tot_w[r] - sw; siw = tot_iw[r] - siw
                if sw:
                    mod = (r - gidx) % 6
                    c += (siw - gidx * sw - mod * sw) // 6
            if best_c is None or c < best_c:
                best_c, best_g = c, gidx
        return L + best_g

    for i in range(4):
        if i < len(opening):
            g = opening[i](L, R)
        else:
            g = median_guess()
        g = max(L, min(R, g))
        if g == s:
            return 0
        apply_hint(g, i)
    g5 = final_guess()
    return abs(g5 - s) // 6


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

def run(n=10000):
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
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
    run(n)
