"""Sweep the first-guess position (fraction of window) with adaptive weighted-median play."""
import random, sys, time
sys.path.insert(0, ".")
from sim2 import play

def make_open(f):
    def g1(L, R):
        W = R - L + 1
        return L + int(round(f * (W - 1)))
    return [g1]

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    rng = random.Random(777)
    for f in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
        tot = 0
        for _ in range(n):
            tot += play(rng, make_open(f))
        print(f"g1 fraction {f:.1f}  avg tier = {tot / n:.3f}", flush=True)
