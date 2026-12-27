"""Generate practice games (with answers) for the web helper."""
import sys

import numpy as np

import phainon_sim as P
import backtest_all as B

T0 = B.T0[0.75]


def choose_guess(opening, k, L, R, W, masks, prev_dir=None, prev_gap=None, prev_g=None):
    w = masks.sum(axis=0)
    med = P.median_guess(w)
    if k == 1:
        return B.opening_guess(opening, L, R, W)
    if k == 2 and opening == 'twin':
        return (L + R) // 2 + 1
    if k == 5:
        return B.exp_guess(w, med, T0)
    if k == 6:
        return P.final_guess(w, med)
    return med


def play(opening, L, R, s, lie, gaps, reveal='cond'):
    W = R - L + 1
    masks = np.zeros((4, 1001), dtype=bool)
    masks[:, L:R + 1] = True
    extra = 0
    recs = []
    orb = False
    tier = None
    k = 1
    while k <= 6:
        g = choose_guess(opening, k, L, R, W, masks)
        if k == 6:
            dist = abs(g - s)
            tier = dist // 6
            recs.append(dict(k=6, guess=g, final=True, dist=dist))
            break
        if g == s:
            recs.append(dict(k=k, guess=g, exact=True, dist=0))
            tier = 0
            break
        dist = abs(g - s)
        true_dir = 'H' if s > g else 'L'
        if k <= 4:
            obs = ('L' if true_dir == 'H' else 'H') if k == lie else true_dir
            gap = ('bit' if dist <= 50 else 'lot') if gaps[k - 1] < 0.5 else ''
            P.update_masks(masks, k, g, obs, gap)
            rev = None
            if k == 4:
                do = reveal == 'always' or (reveal == 'cond' and masks[3].any() and masks[:3].any())
                if do:
                    if lie == 4:
                        masks[:3] = False
                    else:
                        masks[3] = False
                    extra += 1
                    rev = 'LIE' if lie == 4 else 'TRUTH'
            recs.append(dict(k=k, guess=g, dir=obs, gap=gap, dist=dist, dist_ok=True,
                             lie=(k == lie), reveal=rev))
        else:  # k == 5
            gap = ('bit' if dist <= 50 else 'lot') if gaps[4] < 0.5 else ''
            P.update_masks(masks, 5, g, true_dir, gap)
            trig = dist <= 100
            orb = trig
            recs.append(dict(k=5, guess=g, dir=true_dir, gap=gap, dist=dist, dist_ok=True,
                             lie=False, trig=trig))
            if trig:
                k = 6
                continue
            tier = dist // 6
            break
        k += 1
    used_reveal = any(r.get('reveal') for r in recs)
    total_tier = None if tier is None else tier + extra
    return dict(opening=opening, L=L, R=R, W=W, s=s, lie=lie, gaps=list(gaps[:6]),
                recs=recs, extra=extra, tier=total_tier, orb=orb, used_reveal=used_reveal)


def find_games(policy, N=4000, seed=20261227, want=3):
    Ws, Ls, Ss, lies, gap_u = B.pregen(N, seed)
    buckets = {}
    for t in range(N):
        W = int(Ws[t]); L = int(Ls[t]); R = L + W - 1; s = int(Ss[t]); lie = int(lies[t])
        gaps = gap_u[t]
        r = play(policy, L, R, s, lie, gaps)
        if r['tier'] is None:
            continue
        if any(x.get('exact') for x in r['recs']):
            continue
        key = (r['used_reveal'], r['orb'])
        if key not in buckets:
            buckets[key] = r
        if len(buckets) >= 4:
            break
    order = [(True, True), (True, False), (False, True), (False, False)]
    out = [buckets[k] for k in order if k in buckets][:want]
    return out


def fmt_game(r, label, policy_name):
    lines = []
    lines.append(f"### {label} — Window {r['L']}–{r['R']} (W={r['W']}) — {policy_name}")
    gapmap = []
    for rec in r['recs']:
        k = rec['k']
        g = rec['guess']
        if rec.get('final'):
            lines.append(f"{k}) **{g}** — final guess (no hint; game ends here)")
            continue
        if rec.get('exact'):
            lines.append(f"{k}) **{g}** — EXACT HIT")
            gapmap.append(f"{k} exact")
            continue
        gap = rec.get('gap', '')
        gap_txt = {'bit': ' by a bit', 'lot': ' by a lot', '': ''}[gap]
        lines.append(f"{k}) **{g}** → {'HIGHER' if rec['dir'] == 'H' else 'LOWER'}{gap_txt}")
        if k == 4 and rec.get('reveal'):
            lines.append(f"   - Reveal used after hint 4 → bot says hint 4 was **{rec['reveal']}** (+1 tier)")
        if k == 5 and rec.get('trig'):
            lines.append("   - Phainon orb: **GRANTED** (attempt 6)")
        elif k == 5 and not rec.get('trig'):
            lines.append("   - Phainon orb: **NOT granted** (game over at attempt 5)")
        gapmap.append(f"{k} " + ({'bit': '"by a bit"', 'lot': '"by a lot"', '': 'none'}[gap]))
    lines.append("")
    base = r['tier'] - r['extra']
    lines.append(f"**Answer: secret {r['s']} · lie was hint {r['lie']} · tier {r['tier']}** "
                 f"(base {base}" + (f" + {r['extra']} reveal" if r['extra'] else "") +
                 f", orb {'yes' if r['orb'] else 'no'})")
    lines.append("Gap words: " + " · ".join(gapmap))
    return "\n".join(lines)


def main():
    policy = sys.argv[1] if len(sys.argv) > 1 else 'both'
    out = []
    if policy in ('center', 'both'):
        games = find_games('center', want=3)
        out.append("## Set A — Center opener + conditional Reveal (helper default)\n")
        for i, g in enumerate(games, 1):
            out.append(fmt_game(g, f"Game A{i}", "center opener"))
            out.append("")
    if policy in ('twin', 'both'):
        games = find_games('twin', want=3)
        out.append("## Set B — Twin opener (M, M+1) + conditional Reveal\n")
        for i, g in enumerate(games, 1):
            out.append(fmt_game(g, f"Game B{i}", "twin opener"))
            out.append("")
    print("\n".join(out))


if __name__ == '__main__':
    main()
