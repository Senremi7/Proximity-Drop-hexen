"""Generate N purely random practice games for the Phainon helper (center + cond reveal)."""
import json
import os
import secrets
import sys

import backtest_all as B
import make_practice as MP


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else secrets.randbits(31)
    Ws, Ls, Ss, lies, gap_u = B.pregen(n, seed)
    games = []
    out = []
    out.append("# Random Phainon practice games")
    out.append("")
    out.append(f"- Seed: `{seed}` · N = {n} · unfiltered random draws (no cherry-picking)")
    out.append("- Policy: **Center opener**, weighted-median G2–G4, expected-cost G5, "
               "expected-tier G6, **conditional Reveal** at hint 4 (only when hint 4 could be "
               "the lie and another lie line is alive).")
    out.append("- Guesses shown are the policy's own guesses; the helper should reproduce them.")
    out.append("- In each game: enter the window, keep opener = Center, enter each bot reply; "
               "if the game says Reveal was used, the helper pauses at hint 4 — pick the stated result.")
    out.append("")
    out.append("## Summary")
    out.append("")
    out.append("| Game | Window | Secret | Lie | Tier | Orb | Reveal |")
    out.append("|---|---|---|---|---|---|---|")
    for t in range(n):
        W = int(Ws[t]); L = int(Ls[t]); R = L + W - 1; s = int(Ss[t]); lie = int(lies[t])
        gaps = gap_u[t]
        r = MP.play('center', L, R, s, lie, gaps)
        label = f"Game {t + 1}"
        gs = [rec['guess'] for rec in r['recs']]
        hints = []
        rev = None
        exact_at = None
        for rec in r['recs']:
            if rec.get('exact'):
                exact_at = rec['k']
                continue
            if rec.get('final'):
                continue
            hints.append([rec['dir'], rec.get('gap', '')])
            if rec.get('reveal'):
                rev = rec['reveal']
        games.append(dict(label=label, L=L, R=R, opener='center', guesses=gs,
                          hints=hints, reveal=rev, exact_at=exact_at, orb=r['orb']))
        out.append(f"| {label} | {L}–{R} | {s} | hint {lie} | {r['tier']} | "
                   f"{'yes' if r['orb'] else 'no'} | {rev or '—'} |")
    out.append("")
    # regenerate detailed transcripts (cheap; keeps game data in sync)
    for t in range(n):
        W = int(Ws[t]); L = int(Ls[t]); R = L + W - 1; s = int(Ss[t]); lie = int(lies[t])
        r = MP.play('center', L, R, s, lie, gap_u[t])
        out.append(MP.fmt_game(r, f"Game {t + 1}", "center opener + conditional reveal"))
        out.append("")
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, 'random_practice_games.md'), 'w', encoding='utf-8') as f:
        f.write("\n".join(out))
    with open(os.path.join(here, 'random_practice_games.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(seed=seed, games=games), f, indent=2)
    print(f"seed={seed} games={n} written random_practice_games.md / .json")


if __name__ == '__main__':
    main()
