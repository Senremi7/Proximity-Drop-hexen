# Random Phainon practice games

- Seed: `1685543174` · N = 10 · unfiltered random draws (no cherry-picking)
- Policy: **Center opener**, weighted-median G2–G4, expected-cost G5, expected-tier G6, **conditional Reveal** at hint 4 (only when hint 4 could be the lie and another lie line is alive).
- Guesses shown are the policy's own guesses; the helper should reproduce them.
- In each game: enter the window, keep opener = Center, enter each bot reply; if the game says Reveal was used, the helper pauses at hint 4 — pick the stated result.

## Summary

| Game | Window | Secret | Lie | Tier | Orb | Reveal |
|---|---|---|---|---|---|---|
| Game 1 | 278–694 | 298 | hint 3 | 2 | yes | TRUTH |
| Game 2 | 40–491 | 215 | hint 1 | 0 | yes | — |
| Game 3 | 121–650 | 210 | hint 3 | 2 | yes | TRUTH |
| Game 4 | 160–600 | 450 | hint 3 | 0 | yes | — |
| Game 5 | 491–953 | 872 | hint 2 | 1 | yes | — |
| Game 6 | 255–733 | 674 | hint 2 | 1 | yes | — |
| Game 7 | 405–968 | 922 | hint 3 | 3 | yes | TRUTH |
| Game 8 | 451–881 | 876 | hint 1 | 4 | yes | TRUTH |
| Game 9 | 391–978 | 545 | hint 2 | 3 | yes | — |
| Game 10 | 109–556 | 286 | hint 1 | 1 | yes | — |

### Game 1 — Window 278–694 (W=417) — center opener + conditional reveal
1) **486** → LOWER by a lot
2) **383** → LOWER
3) **343** → HIGHER by a bit
4) **342** → LOWER by a bit
   - Reveal used after hint 4 → bot says hint 4 was **TRUTH** (+1 tier)
5) **317** → LOWER by a bit
   - Phainon orb: **GRANTED** (attempt 6)
6) **304** — final guess (no hint; game ends here)

**Answer: secret 298 · lie was hint 3 · tier 2** (base 1 + 1 reveal, orb yes)
Gap words: 1 "by a lot" · 2 none · 3 "by a bit" · 4 "by a bit" · 5 "by a bit"

### Game 2 — Window 40–491 (W=452) — center opener + conditional reveal
1) **265** → HIGHER by a bit
2) **282** → LOWER by a lot
3) **223** → LOWER
4) **218** → LOWER by a bit
5) **216** → LOWER
   - Phainon orb: **GRANTED** (attempt 6)
6) **215** — final guess (no hint; game ends here)

**Answer: secret 215 · lie was hint 1 · tier 0** (base 0, orb yes)
Gap words: 1 "by a bit" · 2 "by a lot" · 3 none · 4 "by a bit" · 5 none

### Game 3 — Window 121–650 (W=530) — center opener + conditional reveal
1) **385** → LOWER by a lot
2) **263** → LOWER by a lot
3) **172** → LOWER by a bit
4) **166** → HIGHER by a bit
   - Reveal used after hint 4 → bot says hint 4 was **TRUTH** (+1 tier)
5) **192** → HIGHER by a bit
   - Phainon orb: **GRANTED** (attempt 6)
6) **202** — final guess (no hint; game ends here)

**Answer: secret 210 · lie was hint 3 · tier 2** (base 1 + 1 reveal, orb yes)
Gap words: 1 "by a lot" · 2 "by a lot" · 3 "by a bit" · 4 "by a bit" · 5 "by a bit"

### Game 4 — Window 160–600 (W=441) — center opener + conditional reveal
1) **380** → HIGHER by a lot
2) **487** → LOWER by a bit
3) **474** → HIGHER
4) **488** → LOWER
5) **455** → LOWER
   - Phainon orb: **GRANTED** (attempt 6)
6) **445** — final guess (no hint; game ends here)

**Answer: secret 450 · lie was hint 3 · tier 0** (base 0, orb yes)
Gap words: 1 "by a lot" · 2 "by a bit" · 3 none · 4 none · 5 none

### Game 5 — Window 491–953 (W=463) — center opener + conditional reveal
1) **722** → HIGHER
2) **799** → LOWER by a lot
3) **684** → HIGHER by a lot
4) **894** → LOWER
5) **871** → HIGHER
   - Phainon orb: **GRANTED** (attempt 6)
6) **882** — final guess (no hint; game ends here)

**Answer: secret 872 · lie was hint 2 · tier 1** (base 1, orb yes)
Gap words: 1 none · 2 "by a lot" · 3 "by a lot" · 4 none · 5 none

### Game 6 — Window 255–733 (W=479) — center opener + conditional reveal
1) **494** → HIGHER by a lot
2) **607** → LOWER by a lot
3) **399** → HIGHER by a lot
4) **689** → LOWER
5) **673** → HIGHER
   - Phainon orb: **GRANTED** (attempt 6)
6) **681** — final guess (no hint; game ends here)

**Answer: secret 674 · lie was hint 2 · tier 1** (base 1, orb yes)
Gap words: 1 "by a lot" · 2 "by a lot" · 3 "by a lot" · 4 none · 5 none

### Game 7 — Window 405–968 (W=564) — center opener + conditional reveal
1) **686** → HIGHER
2) **781** → HIGHER
3) **851** → LOWER
4) **827** → HIGHER
   - Reveal used after hint 4 → bot says hint 4 was **TRUTH** (+1 tier)
5) **910** → HIGHER
   - Phainon orb: **GRANTED** (attempt 6)
6) **939** — final guess (no hint; game ends here)

**Answer: secret 922 · lie was hint 3 · tier 3** (base 2 + 1 reveal, orb yes)
Gap words: 1 none · 2 none · 3 none · 4 none · 5 none

### Game 8 — Window 451–881 (W=431) — center opener + conditional reveal
1) **666** → LOWER by a lot
2) **560** → HIGHER
3) **602** → HIGHER
4) **772** → HIGHER
   - Reveal used after hint 4 → bot says hint 4 was **TRUTH** (+1 tier)
5) **827** → HIGHER
   - Phainon orb: **GRANTED** (attempt 6)
6) **854** — final guess (no hint; game ends here)

**Answer: secret 876 · lie was hint 1 · tier 4** (base 3 + 1 reveal, orb yes)
Gap words: 1 "by a lot" · 2 none · 3 none · 4 none · 5 none

### Game 9 — Window 391–978 (W=588) — center opener + conditional reveal
1) **684** → LOWER
2) **586** → HIGHER
3) **660** → LOWER by a lot
4) **499** → HIGHER
5) **542** → HIGHER by a bit
   - Phainon orb: **GRANTED** (attempt 6)
6) **564** — final guess (no hint; game ends here)

**Answer: secret 545 · lie was hint 2 · tier 3** (base 3, orb yes)
Gap words: 1 none · 2 none · 3 "by a lot" · 4 none · 5 "by a bit"

### Game 10 — Window 109–556 (W=448) — center opener + conditional reveal
1) **332** → HIGHER
2) **407** → LOWER by a lot
3) **293** → LOWER by a bit
4) **273** → HIGHER
5) **288** → LOWER by a bit
   - Phainon orb: **GRANTED** (attempt 6)
6) **280** — final guess (no hint; game ends here)

**Answer: secret 286 · lie was hint 1 · tier 1** (base 1, orb yes)
Gap words: 1 none · 2 "by a lot" · 3 "by a bit" · 4 none · 5 "by a bit"
