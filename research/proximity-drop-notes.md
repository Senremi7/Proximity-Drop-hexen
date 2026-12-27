# Proximity Drop — Knowledge Base (Phase 1)

> Notes written 2026-12-26. Sources tagged:
> **[BOT]** = stated in the Hexen game description, **[GUIDE]** = community strategy guide the user
> pasted (simulation-based claims, not independently verified yet), **[MINE]** = my own derived
> reasoning, **[VERIFY]** = needs checking against the real bot, **[?]** = open question to ask.

---

## 1. Rules (from the bot)

- **5 tries**, **3:00 timer**.
- **Secret number:** inside a random **window** of **400–600 numbers** picked inside **1–1000**.
  The window is **announced** at start, e.g. `number between 22 and 470` -> L=22, R=470, width
  W = R - L + 1 = 449. (W in [400, 600].) Secret supposed uniform in the window. **[VERIFY]**
  uniform?
- **Hints** after guesses 1..4:
  - `HIGHER` (secret > guess) / `LOWER` (secret < guess).
  - ~50% of replies append a **gap word**, ALWAYS TRUE, never a lie:
    - **by a bit** -> |guess - secret| <= 50
    - **by a lot** -> |guess - secret| >= 51
  - **Only HIGHER / LOWER can lie**, and only **once, in hints 1–4**.
  - **[VERIFY]** Is the lie guaranteed to happen exactly once in hints 1–4? Working assumption
    (matches the guide's notepad lines "hint 1 lied" / "hint 2 lied" / "hint 3 lied" / "lie comes
    later") is **exactly one of the 4 direction hints is false**. Alternative: sometimes no lie.
  - **[VERIFY]** What happens if guess == secret (exact)? Immediate win or a unique hint?
- **Reward:** **only the LAST (5th) guess counts.** Distance d = |guess5 - secret| decides cards.
  ~6 numbers off = 1 **tier**.
- **Fortune:** 10% Fortune = 1 tier penalty. **Reveal** = spend Fortune for something, cost by
  timing: after hint 1 = 40% (4 tiers), after hint 2 = 30% (3 tiers), after hint 3 = 20% (2 tiers),
  after hint 4 = 10% (1 tier, cheapest).
  - **[?] What exactly does Reveal reveal?** (truth of the last hint? which hint lied? the next
    hint?) Needed to model Reveal correctly.

### Tier cost of final distance **[GUIDE]**
(500-wide window; "chance all 3 cards stay 5★")

| Tier | Numbers off | All-3-5★ chance |
|---|---|---|
| 0 | 0–5 | 100% |
| 1 | 6–11 | 81% |
| 2 | 12–17 | 64% |
| 3 | 18–23 | 52% |
| 4 | 24–29 | 41% |
| 5 | 30–35 | 32% |
| 6 | 36–41 | 26% |
| 7 | 42–47 | forced 4★ |
| 8+ | 48+ | forced 4★ |

Implication: **tier = floor(d / 6)**, and a Reveal after hint 4 costs ~1 tier. Goal: minimize
expected tier (especially maximize chance of tier <= 3).

### Buffs
- **Tighnari** — Reveal after hint 1 costs **10% Fortune instead of 40%** (1 tier instead of 4).
- **Phainon** — if final guess is **within 100**, get **one more cycle** (extra round/retry **[? exact]**).
- **Cyno** — window **300–500** instead of 400–600 (narrower -> easier).
- **Eula** — distance tiers **wider: 8 numbers per tier** (tier = floor(d/8)) -> better rewards.

---

## 2. Community guide summary **[GUIDE]**

Average tier (lower better), 500-wide baseline, no buffs:

| Opening | Avg (no Reveal) | Avg (with Reveal) |
|---|---|---|
| **Middle-first + notepad** (baseline) | **3.6** | **2.6** |
| Edge probe (guess the low edge) | 4.7 | 3.6 |
| **Thirds** (two guesses, a third apart) | 3.8 | 2.6 |
| **Twin guess** (two adjacent numbers) | 4.4 | 2.5 |
| Edge + thirds | 6.0 | — |
| Both edges | 9.1 | — |
| 4 fixed guesses | 5.9 | — |

Rule of thumb: *a probe must also halve the window to be worth it.*
Recommendations: **best average = middle-first + notepad**; simple = thirds; most certain =
twin guess + Reveal at hint 4.

### Playbook loop
1. Guess the middle of the window.
2. Read hint: direction may lie, gap word always true.
3. **Notepad:** track lie lines `hint1 lied, hint2 lied, hint3 lied, lie comes later (hint4)`;
   cross off impossible ones.
4. Next guess = middle of what's left; **zones fitting more lines count extra** (weighted median).
5. Only ONE line left -> lie found, trust all other hints and halve fast.
6. **Reveal at 10%: PAY only if "hint 4 lied" is alive AND you are far away; else SKIP.**
   Early Reveals cost 4/3/2 tiers -> too expensive.
7. Guess 5 = middle of best zone (~80% of games end <= tier 3 per guide).

### Worked example (guide) — window 251–750, secret 590, lie = hint 2
- G1 500 -> `HIGHER by a lot` -> right zone counts triple -> next 617
- G2 617 -> `HIGHER` (the lie) -> two zones left -> balance 667
- G3 667 -> `LOWER by a lot` -> clashes with hint 2 -> next 600
- G4 600 -> `LOWER` -> only ONE line left: lie was hint 2; all other hints true
- G5 575 (mid of 551–599), secret 590 -> off 15 -> **tier 2**.

I re-derived this example from the formal model and it matches exactly (see §3).

---

## 3. Formal model **[MINE]**

State = (s, j): secret s in [L,R], liar index j in {1,2,3,4} (exactly one lie, working assumption).
Prior: s uniform in window, j uniform in {1,2,3,4}.

For each hint i (guess g_i, stated direction, gap word q):
- Gap constraint (ALWAYS applies): q=bit -> |s-g_i| <= 50; q=lot -> |s-g_i| >= 51.
- Direction constraint: true if i != j, inverted if i == j.
- Intersect with [L,R] -> interval for hypothesis j; empty -> eliminate line j.

Posterior after hints = weighted set of (j, interval). Weight(s) = number of live lines covering s.
- The guide's "zones fitting more lines count extra" = exactly this weighting.
- Each guess (including final) should be the **weighted median** of the posterior (minimizes
  E|guess - s|; with tier payoff it also maximizes expected reward for symmetric/unimodal
  posteriors). With several guesses left, exact optimum is a DP; greedy weighted-median is a
  near-optimal heuristic and matches the guide's numbers.

Analytic check of middle-first **[MINE]**:
- Window [L,R], width W, H = W/2. Guess m = center. After hint HIGHER, no gap word:
  3 lines (j=2,3,4) on (m,R] each with weight 1 -> mass 3H; 1 line (j=1) on [L,m) -> mass H.
  Total mass 4H; half = 2H; from m upward need 2H of 3H -> median = m + (2/3)H = m + W/3.
  For L=251,R=750 (m=500.5, W=500): median ~667 — matches guide's 667.
- "by a lot" trims the band near m, pushes median slightly further; "by a bit" trims the far part,
  pulls median close to m.
- So the guide's "balance point" = weighted median; I can compute it exactly.

Why other openings are worse **[MINE]** (to sanity-check the guide's ranking; verify by sim):
- Edge probe (guess L): HIGHER is always true (s >= L) -> no info about s (only says lie is later);
  LOWER must be a lie (j=1) -> also no info about s. Expected info ~0 -> avg tier ~4.7. Matches.
- Twin guess (a, a+1): both same direction => both truthful (s above a+1 or below a) and lie is in
  hints 3–4; disagreement => one of them is the lie (cut at a/a+1). Costs 2 guesses for a clean
  cut, leaving 3 guesses. avg 4.4.
- Thirds (g1,g2): HIGHER/HIGHER -> top third, HIGHER/LOWER -> middle third, LOWER/LOWER ->
  bottom third. Guide says LOWER, HIGHER "impossible (lie caught, hints 3–4 true)" — **I think
  that's wrong**: LOWER at g1 then HIGHER at g2 is consistent with s < g1 and hint 2 being the lie
  (j=2), which the "exactly one lie" model allows. Need simulation/real data to settle.
  avg 3.8.
- Combos backfire (edge+thirds 6.0, both edges 9.1, 4 fixed guesses 5.9) because probes consume
  guesses without halving the window (guide's rule of thumb).

**Preliminary best start (to be verified in Phase 2):** guess the window center (middle-first).
For window [L,R]: g1 = round((L+R)/2). Then use the weighted-median notepad strategy. That is also
the guide's "best average". Alternative if we want simpler/certain: thirds / twin.

---

## 3b. Simulation results — Phase 1 (my own, no Reveal) **[MINE]**

Script `sim2.py` (numpy, adaptive weighted-median notepad, no Reveal), N=4000 per opening, RNG
seed 20261226. Window width uniform 400–600, secret uniform, exactly-one-lie model, gap word 50%
of hints. Tier = floor(|g5 - s|/6). Exact hit on any guess = tier 0.

| Opening | My sim avg tier | Guide avg (no Reveal) |
|---|---|---|
| middle-first + notepad | **3.535** | 3.6 |
| thirds | **3.847** | 3.8 |
| twin guess | **4.325** | 4.4 |
| edge (low) | **4.691** | 4.7 |
| both edges | **9.332** | 9.1 |

-> My model reproduces the guide's numbers within ~0.1–0.2 tiers, so the model (exactly-one-lie,
gap always true, weighted-median notepad, tier = floor(d/6)) fits the guide's simulation.
Middle-first is clearly the best average opening. p(tier<=3) for middle-first ~0.70 (guide claims
~0.8; may involve Reveal). Reveal is NOT modelled (semantics unknown).

### First-guess position sweep (N=1200, seed 777, adaptive weighted median)
```
g1 fraction 0.1  -> 4.156
g1 fraction 0.2  -> 3.759
g1 fraction 0.3  -> 3.757
g1 fraction 0.4  -> 3.692
g1 fraction 0.5  -> 3.530   <-- best (tied with 0.6)
g1 fraction 0.6  -> 3.530
g1 fraction 0.7  -> 3.779
g1 fraction 0.8  -> 3.978
g1 fraction 0.9  -> 4.243
```
=> **First guess = center of the window** is confirmed best.

### Best start (Phase-1 recommendation) **[MINE]**
Window [L,R], W = R-L+1, m = (L+R)//2.
1. **G1 = m.**
2. Read hint (D = higher/lower, gap = none/bit/lot). Build notepad lines j=1..4 (which hint lied):
   - After hint 1: 1 line with s on the opposite side of m (weight 1), 3 lines with s on the
     stated side (weight 3). Gap applies to all lines (bit: |s-m|<=50, lot: |s-m|>=51).
3. **G2 = weighted median of the posterior** (cumulative weight of lines). Quick formulas for
   no-gap HIGHER (symmetric for LOWER):
   - no gap:  g2 ~ m + W/3 (e.g. W=500 -> center + ~167 = L + 5W/6)
   - by a lot: g2 ~ m + 51 + W/6 - 17 (for W=500, ~m+117 -> 617 in guide example)
   - by a bit: g2 ~ m + 17 (roughly; window effectively m-50..m+50)
   Then keep the same loop: update lines, drop empty ones, guess weighted median, and final
   G5 = argmin E[floor(|g5-s|/6)].
4. Reveal (if worth it): unknown semantics; guide says pay 10% only after hint 4 when
   "hint 4 lied" is alive and you are far from the posterior center. Need user answer.

This yields ~3.53 avg tier and ~70% of games at tier <= 3, before Reveal/buffs.

---

## 4. Open questions for the user **[?]**

1. **Reveal semantics**: what exactly does a Reveal tell you, and can it be used multiple times?
   (Guide's "pay 10% if hint 4 lied is alive and you're far away" implies it resolves/checks that
   hint.)
2. **Lie guarantee**: is exactly one of hints 1–4 always a lie, or can all 4 be true? Can hint 5
   ever lie (probably not, no hint after it)?
3. **Exact guesses**: what happens when guess == secret (early guess correct)? Immediate win?
4. **Secret distribution**: uniform in window? Window uniform width 400–600?
5. **"One more cycle" (Phainon)**: what is it exactly?
6. **Do you have logs of real plays** (window + attempt + hint + result) I can use to validate the
   guide's numbers and my simulation? Sample format:
   `window 22-470 | G1 246 -> HIGHER by a lot | G2 ... | final guess ... | secret ... | cards`.
7. **Do the buffs change the notepad math?** E.g. Eula tier floor(d/8), Cyno window width 300–500
   (classic 1-500 case), Tighnari makes early Reveal cost 1 tier (so may change Reveal timing).

---

## 5. Real windowed logs — validation (answered Q1–Q4, Q6)

14 real games were collected with their window line (`W 225-793 | ... | S 434 | F 100 | orb`).
`phainon_sim.py: validate()` brute-forces which lie position 1–4 makes every hint/gap/trigger/reveal
consistent. **Result: ALL VALID** (13 games with known secret; 1 game N3 has an unknown secret).

- Lie positions: P1=4, P2=2, P3=2, P4=2, P5=3, P6=3, P7=3, P8=3, P9=1, P10=2, P11=2, N1=1, N2=1.
- Reveal reply seen: *"For your last guess, the bot was telling the TRUTH!"* → **Reveal asks whether
  the hint right before it was the lie**; used at hint 4 it costs 10% = 1 tier.
- Exactly one lie in hints 1–4, gap word always true, hint 5 truthful, and Phainon's 6th attempt
  only appearing when |g5 − s| ≤ 100 were all confirmed by reconstruction. No 6th attempt = orb
  not active for that player.

## 6. Phainon-orb simulation results (new)

Model: 5 turns, Phainon → 6 allowed iff |g5 − s| ≤ 100; hint 5 truthful; gap word 50% chance,
always true; lie is a FLIP at a uniform position 1–4; window width uniform 400–600; tier =
floor(|g − s|/6). N up to 3000 per row, seed 20261226. (mean / p0 / p≤1 / p≤3)

*Update: `update_masks` was fixed to use strict sides (the game continuing also proves s ≠ g, so a
"lie" line uses the strict opposite side). The numbers below are after that fix; they moved only a
little (e.g. center never 1.673 → 1.639). The earlier fraction sweep was not re-run and is still
from the old inclusive-boundary code — treat its mean values as directional only.*

| Opening (never Reveal) | Mean tier | P(tier 0) | P(≤1) | P(≤3) |
|---|---|---|---|---|
| center + median + trigger g5 | 1.639 | .477 | .739 | .930 |
| twin guess | 1.853 | .398 | .676 | .909 |
| thirds | 1.812 | .452 | .708 | .927 |
| edge low | 2.954 | .425 | .661 | .854 |
| by-a-lot ladder | 1.599 | .425 | .708 | .911 |

- **Reveal at hint 4 always costs +1 tier and is a trap in sim**: center never 1.639 / p0 .477 vs
  always 1.826 / p0 .025. Skip it unless you only need ≤2 tiers.
- First-guess fraction sweep (N=2500, old boundary code): frac 35→1.663, 40→1.725, 45→1.664,
  **50→1.738 (p0 .472, best)**, 55→1.518, 60→1.573, 65→1.788. Mean is noisy (2–3% of games at
  tier ≥12 dominate); **p0 peaks at the center (frac 50)**. 55% is not reliably better.
- Refined rules (N=3000, strict code): expected-cost g5 (`exp_guess`) improved center from 1.627 to
  **1.518** and cut mean tier when the trigger misses from 8.97 to 7.04. Gap-aware mid guess was
  worse (1.898) → rejected. Ladder still strong on tail: 1.630 with p≥12 .022; twin_gap 1.931,
  thirds_gap 1.822.

## 7. Updated best start — Phainon orb **[MINE, current]**

Let L,R = window, W = R−L+1, m = (L+R)//2.
1. **G1 = m** (exact center of the window).
2. **G2–G4 = weighted median of the 4-line notepad** after updating with each hint. Do NOT use
   gap-aware mode splitting (tested worse). Weights are the probability a line's lie position is
   still alive; under a line, the secret sits on the stated side except for the lie line which is
   on the opposite side. Gap word filters distance in every line.
3. **G5 = expected-cost guess** (Phainon): choose g minimizing
   `E[ 0.75 if |g−s| ≤ 100 else floor(|g−s|/6) ]` over the posterior (trigger bonus + avoid huge
   non-trigger penalty). This is `phainon_v2.py: exp_guess`. Pure "maximize trigger mass" is what
   causes the ~2.7% tier ≥12 tail.
4. **G6 = weighted median of the posterior after the (truthful) hint 5**.
5. **Never Reveal at hint 4** — it costs a full tier (10%) and ruins tier 0/1. Only free/cheaper
   reveals (e.g. Tighnari first hint) are candidates, not modelled here.

Expected: mean ≈ 1.6 tiers, ~47% exact (tier 0), ~73% tier ≤1, ~93% tier ≤3. Remaining risk is
the bimodal-posterior catastrophe: when support splits into two distant clusters and the bigger
cluster is not the true one, G5 misses the trigger and the game ends at a huge tier.

Scripts for the notebook: `phainon_sim.py` (dataset + validate + main/frac sim), `phainon_v2.py`
(gap-aware / expected-cost g5 rules), `phainon_debug.py` (catastrophe example).

## 8. Case study — "bonus attempt made it worse" (tier 3, secret 317)

Real Phainon game (window not in the log; support below is window-independent as long as it
contains 311–360). Attempts/hints:
`487 → LOWER`, `411 → LOWER by a lot`, `316 → HIGHER by a bit`, `312 → LOWER by a bit`,
`310 → HIGHER`, `338 → LOWER by a bit`; secret **317**; Fortune 100% (no reveal).

- All gap words are true (distances 94, 1, 5, 7, 21). **The lie is hint 4** (312 is below 317 but
  the bot said LOWER); every other direction is true.
- G5 = 310 was 7 off → Phainon granted attempt 6 (|310−317| ≤ 100). Had the game stopped at G5
  the tier would have been `7//6 = 1`.
- Notepad after hint 5 (truthful HIGHER at 310): lie-3 line leaves only **{311}** (hint 4 says
  <312 and hint 5 says >310); lie-4 line leaves **317–360** (hint 3 gives 317–366, "by a lot" from
  411 gives ≤360, hint 5 gives >310). Alive support = {311} ∪ [317,360] = 45 numbers.
- Weighted median (per-number equal weight, which is what the helper/sim do) = **338**; the helper
  confirms G6 = 338. The true 317 sits at the very bottom of the 44-number block, so the final
  guess is 21 off → `21//6 = 3` tiers.
- The 6th guess was not a bug: under that posterior, 338 had mean tier ≈ 0.8, while repeating 310
  would have had mean tier ≈ 4.2. It was an unlucky draw (~9% chance of tier ≥3 from there). But
  it illustrates that **the bonus replaces the G5 score and can make the result worse** (tier 1 →
  tier 3 here) because only the last guess counts.
- Open refinement: the grant of attempt 6 itself proves `|s − G5| ≤ 100`; the sim/helper do not
  yet crop the posterior by that interval before hint 5/G6 (it would not change this game, where
  all 45 candidates are within 50 of 310). Adding it should only help.

### 8b. Case study — tier 4, secret 335 (helper policy, edge again)

Guesses/hints: `543 → H`, `629 → L`, `564 → L`, `456 → L by a lot`, `387 → L by a lot`,
`311 → H`; secret **335**; Fortune 100%. Window line was not pasted; from G1=543 (center) and the
final median the window was about **287–799** (W=513).

- **The lie is hint 1** (335 < 543, bot said HIGHER). Hints 2–6 are truthful; all gap words true
  (distances 294, 229, 121, 52, 24; both "by a lot" distances ≥51).
- The guess sequence matches the helper policy almost exactly: with W=287–799, helper gives
  G2=628 (actual 629), G3=563 (actual 564), G4=456, G5=387 (expected-cost), G6=311. So this was
  **not the twin opener**: 543 and 629 are 86 apart; twin would be 543 + 544.
- After hint 5, only the lie-1 hypothesis is alive and the lie-1 support is **[287,336]**
  (50 numbers; lower bound comes from the window, upper from "LOWER by a lot" at 387 → s ≤ 336;
  the other 3 lie lines are already dead). Median = 311. True 335 is at the very top of the
  support → 24 off → tier 4. P(tier ≥ 4) from this state ≈ 6% (s = 287, 335, 336); expected tier
  ≈ 1.7.
- G5=387 was 52 off → tier 8 if it had ended there. The bonus G6 (311) improved it to tier 4.
- Takeaway: 543/629/564/456/387/311 is the helper's center→median→expected-cost policy, and
  tier 4 is a genuine unlucky edge draw (~6% tail), not a failure of the policy. The "twin guess
  is always ≤ tier 1" memory is wrong: sim says twin ≈ 68% within tier 1, so ~1 in 3 games is
  tier ≥2.

## 9. Big backtest — all strategies (N=10000, paired, strictly causal)

Script: `backtest_all.py` (output `backtest_all_output.txt`). All 10000 games pre-drawn once
(window W uniform 400–600, L uniform, secret uniform, lie uniform 1–4; gap-word coin flip per
game/step) and shared by every strategy → paired. The policy sees only L,R + past hints (+ at G6
that the orb was granted, i.e. |s−G5| ≤ 100). It never sees s, the lie position, or future hints.

Phainon orb, mean tier (SE ≈ .03–.05), p0, p≤1, p≤3, p≥4, trigger, mean tier if triggered:

| Strategy | mean | p0 | p≤1 | p≤3 | p≥4 | trig | mean|T |
|---|---|---|---|---|---|---|---|
| center_med_exp_crop | **1.461** | .469 | .728 | .933 | .067 | .927 | 1.06 |
| center_med_exp (helper) | 1.473 | .468 | .727 | .932 | .068 | .927 | 1.07 |
| center_med_exp_medg6 | 1.476 | .468 | .726 | .931 | .069 | .927 | 1.07 |
| frac55_med_exp | 1.494 | .464 | .723 | .931 | .069 | .929 | 1.08 |
| frac45_med_exp | 1.509 | .459 | .720 | .931 | .069 | .929 | 1.09 |
| frac60_med_exp | 1.526 | .456 | .723 | .931 | .069 | .933 | 1.08 |
| ladder_med_exp | 1.529 | .439 | .692 | .912 | .088 | .938 | 1.23 |
| frac40_med_exp | 1.618 | .452 | .714 | .926 | .074 | .929 | 1.13 |
| center_med_trig (max trigger mass) | 1.644 | .470 | .731 | .933 | .067 | .926 | 1.10 |
| center_med_exp_reveal (always reveal) | 1.725 | .027 | .606 | .940 | .060 | .929 | 1.65 |
| thirds_med_exp | 1.752 | .451 | .711 | .916 | .084 | .922 | 1.14 |
| center_gap_exp | 1.781 | .382 | .644 | .913 | .087 | .939 | 1.34 |
| twin_med_exp_crop | 1.786 | .391 | .660 | .919 | .081 | .930 | 1.21 |
| twin_med_exp | 1.815 | .392 | .660 | .909 | .091 | .930 | 1.24 |
| center_med_cost (G5 ignores orb) | 2.170 | .466 | .720 | .911 | .089 | .901 | 1.10 |
| edge_low_med_exp | 2.689 | .422 | .658 | .859 | .141 | .904 | 1.42 |

- `c0` sweep (.5/.75/1/1.5/2.0) gave identical results — the expected-cost G5 choice is
  insensitive to the assumed post-trigger cost.
- Paired Δ vs helper: crop −.013(±.004), ladder +.056(±.034), frac55 +.021(±.036), frac45
  +.036(±.037), frac60 +.053(±.042) → all within noise except crop; thirds +.278(±.047), twin
  +.342(±.046), reveal +.251(±.029), trig +.171(±.022) → significantly worse on mean.
- center_med_trig has the best p0/p≤1 (.470/.731) but a heavier tail, so worse mean. Exp is the
  best mean; trig is the best "chance of tier ≤1".
- Reveal at hint 4 is still a trap: mean 1.725 and p0 collapses to .027.
- Crop rule: after the orb is granted, restrict the notepad to [G5−100, G5+100] (this is
  information the player actually has). Tiny but real improvement. Helper does not have it yet.

No orb (5 attempts, N=10000): center_med_cost **3.623** (p0 .257, p≤1 .439, p≤3 .690, p≥4 .310),
center_med_med 3.628, thirds 3.844, ladder 3.878, twin 4.341, edge_low 4.821, frac50 3.625.
→ Phainon cuts the mean by ~2.15 tiers and raises p≤1 from .44 to .73; without the orb, center
is clearly better than twin (the guide's twin number 4.4 matches our twin 4.34).

## 10. Conditional Reveal at hint 4 — the correct use of 10% Fortune

Section 9's "reveal always" test was the wrong policy. The guide's "with Reveal" numbers only
make sense if you reveal **conditionally**:

> After hint 4, Reveal only if the "hint 4 was the lie" row is still alive **and** at least one
> of the other three lie rows is still alive. If the lie is already pinned down (or hint 4
> cannot be the lie), skip — revealing would just pay +1 tier for no information.
> Reveal output: TRUTH kills row 4; LIE keeps only row 4. Cost +1 tier either way.

N=10,000 (`reveal_output.txt`, `best_compare_output.txt`, `backtest_all.py reveal`):

| Policy | never reveal | always reveal | conditional reveal |
|---|---|---|---|
| Phainon center | 1.473 | 1.725 | **1.312** |
| Phainon twin | 1.815 | 1.798 | **1.278** |
| Phainon thirds | 1.752 | 1.856 | 1.361 |
| No-orb center | 3.623 | 3.083 | **2.670** |
| No-orb twin | 4.341 | 3.118 | **2.598** |

Twin gains far more from conditional reveal (−.537 mean) than center (−.161), because twin leaves
more ambiguous states where the reveal is genuinely informative. The no-orb numbers then match
the guide's "with Reveal" figures (~2.6).

N=20,000 head-to-head (`final_compare_output.txt`):

| Metric | center + cond | twin + cond |
|---|---|---|
| mean tier | 1.3208 (SE .0140) | **1.2700 (SE .0080)** |
| P(tier 0) | .2492 | **.2792** |
| P(tier ≤1) | **.7107** | .6459 |
| P(tier ≤3) | **.9573** | .9556 |
| P(tier ≥4) | **.0428** | .0444 |
| P(tier ≥8) | .0080 | **.0001** |
| trigger | .9372 | **.9570** |
| card EV (guide's "all 3 stay 5★" table) | **.7865** | .7802 |

Paired differences (twin − center): mean tier −0.0508 (SE .0152) → **twin lower mean**;
card EV −0.0063 (SE .0016) → **center slightly better card EV** (center puts much more mass at
tier 1). So: twin for lowest average tier / almost no catastrophe tail; center for best chance of
tier ≤1 and best value on the guide's reward table. Both need the conditional reveal.

Helper updated (`phainon-orb-helper.html`): opener toggle (Center default / Twin), and hint 4 now
pauses to show the reveal decision with advice and TRUTH / LIE / Skip buttons. Verified with
`test_helper.js` (old 6 center games) and `test_practice.js` (practice games) — both pass.

### Practice games without spending drops
`practice_games.md` (generated by `make_practice.py`, seed 20261227): 5 full games with window,
every guess + bot reply (gap words shown), reveal outcome when used, orb result, secret, lie
position, and final tier. Set A = center opener (A1–A3), Set B = twin opener (B1–B2). A1/B1
exercise the conditional reveal (hint 4 was the lie); A3 is a tier-26 no-orb tail example
(window 529–977, secret 915, lie 2, G5 755 → 160 off → 26). Helper guesses match Python on all
five (`test_practice.js`).

Follow-up: those 5 games were generated by the policy, but the draw was hand-picked for
reveal/orb variety. For purely random draws use `random_practice.py N [seed]` →
`random_practice_games.md` + `.json`. First run: N=10, seed `1685543174`, unfiltered; center +
conditional reveal; all 10 conversations verified against the helper JS by `test_random.js`
("ALL 10 RANDOM GAMES MATCH THE HELPER"). Results (window, secret, lie, tier, reveal):
G1 278–694, 298, lie3, tier2, TRUTH; G2 40–491, 215, lie1, 0; G3 121–650, 210, lie3, 2, TRUTH;
G4 160–600, 450, lie3, 0; G5 491–953, 872, lie2, 1; G6 255–733, 674, lie2, 1;
G7 405–968, 922, lie3, 3, TRUTH; G8 451–881, 876, lie1, 4, TRUTH; G9 391–978, 545, lie2, 3;
G10 109–556, 286, lie1, 1. (All 10 happened to grant the orb.)

### Reveal trigger rate and tier-0/1 rates (N=10,000, seed 20261226, `reveal_stats.py`)

"Trigger a Fortune" = pressing Reveal at hint 4 (costs 10% = +1 tier). The bot never spends it
for you. Conditional rule: reveal iff after the hint-4 reply, the "hint 4 was the lie" line is
alive **and** at least one other lie line is alive. If the lie is already pinned down (or hint 4
cannot be the lie), skip — the reveal would only confirm what you know.

| Policy | mean | P(tier 0) | P(tier 1) | P(≤1) | Reveal used |
|---|---|---|---|---|---|
| center + cond reveal | 1.312 | 25.4% | 46.0% | 71.4% | 56.0% |
| twin + cond reveal | 1.278 | 27.6% | 36.9% | 64.5% | 46.0% |
| center, never reveal | 1.473 | **46.8%** | 25.9% | 72.7% | 0% |
| twin, never reveal | 1.815 | 39.2% | 26.8% | 66.0% | 0% |

Conditional reveal detail (center): 56.0% of games reveal; 5,605 reveals in 10k → all got +1 tier
so P(t0 | reveal) = 0%; P(t1 | reveal) 62.7%, mean 1.52. Hint 4 really was the lie in 20.2% of
all games. No-reveal games: P(t0) 57.8%, P(t1) 24.5%, mean 1.04.

**Key trade-off for a tier-0 goal:** ANY reveal makes tier 0 impossible (+1 tier). Conditional
reveal is optimized for expected tier / tail protection, not for P(tier 0). If tier 0 is the strict
top priority, "never reveal" (center: P0 46.8%, P≤1 72.7%) beats conditional reveal (P0 25.4%,
P≤1 71.4%) at the cost of a worse mean (1.47 vs 1.31) and tail. A "tier-0-first / Fortune only
when it's really bad" rule (reveal only if expected tier without reveal > threshold) is the
middle ground — not simulated yet.

In the 10-game sample (seed 1685543174): 4/10 revealed (G1, G3, G7, G8, all TRUTH; expected
rate 56% ≈ 5.6/10, so 4 is normal noise); tiers were 2,0,2,0,1,1,3,4,3,1 → t0 2/10 (20%),
t1 3/10 (30%), mean 1.7.

### Smart EV reveal — the better default (N=10,000, seed 20261226, `ev_reveal.py`)

At hint 4 compute, from the notepad:
- `skip_ev` = min over g of E[expCost(g, s)] using the current combined weights
- `rev_ev` = 1 + P(lie=4)·min_g E[expCost | lie=4] + P(lie≠4)·min_g E[expCost | lie≠4]
- suggest **Reveal iff rev_ev < skip_ev**. (Info value must beat the +1 tier cost.)

| Center policy | mean | P(t0) | P(t1) | P(≤1) | reveal rate |
|---|---|---|---|---|---|
| never reveal | 1.473 | 46.8% | 25.9% | 72.7% | 0% |
| cond reveal (old) | 1.312 | 25.4% | 46.0% | 71.4% | 56.0% |
| **Smart EV reveal** | **1.171** | **45.4%** | 27.8% | **73.2%** | **7.6%** |

Twin: Smart EV mean 1.237, P0 36.9%, P1 28.9%, P≤1 65.9%, reveal 14.2% (vs never 1.815/39.2%,
cond 1.278/27.6%). Smart EV nearly keeps never-reveal's tier-0 rate while beating both on mean.

Helper updated again: setup has a **Reveal advice** select — `Smart: pay only when worth it`
(default, EV), `Any ambiguity (old rule)` (cond), `Tier-0: never pay`. At hint 4 the helper always
pauses and shows **SUGGESTED: REVEAL / SKIP**, the expected tier if skip vs reveal, and
P(hint 4 was the lie); buttons still let the player record TRUTH / LIE / Skip. Python and JS EV
advice agree on all 10 random games (`advice_check.py`, `test_advice.js`): only Game 8 suggests
Reveal (skip 3.68 vs reveal 1.75); G1/G3/G7 (revealed under old rule) now suggest skip (0.75 vs
1.75). The old practice MD files were generated with the old cond rule — select "Any ambiguity
(old rule)" to replay them exactly.

### Interactive bot / generator (`proximity-bot.html`)

- `proximity-bot.html` is a single-file offline **Phainon bot generator** (no helper strategy
  inside): enter/keep a seed, the page picks W∈[400,600], L, secret, lie position 1–4 and five
  gap coin flips, then replies to guesses with HIGHER/LOWER + by a bit / by a lot.
- Flow: hint 4 pauses and offers **Reveal** (10% Fortune = +1 tier); 5th guess is truthful; if
  |G5−secret| ≤ 100 the Phainon orb grants attempt 6; at the end it reveals the secret, lie
  position, guesses, gap flips, whether the orb was granted and the final tier.
- Same seed reproduces the same game. Seed 20261226 → L=108, R=702, secret=256, lie=2,
  gaps=[no,yes,no,yes,no]; verified by `test_bot_page.js` (fake-DOM smoke test, 12 checks pass).
- `live_bot.py` is the chat/notebook equivalent (start / guess X / reveal / answer / status;
  state in `live_game.json`). The displayed generator is for practising the drop without burning
  a real Proximity Drop.
