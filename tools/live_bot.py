"""Tiny live Proximity Drop bot (Phainon orb) for manual play.

Usage:
  python live_bot.py start
  python live_bot.py guess 500
  python live_bot.py reveal
  python live_bot.py answer
  python live_bot.py status

The secret, lie position and gap coin flips are kept in live_game.json; the
outputs only ever show the hints (the secret is printed when a game ends).
"""
import json
import os
import random
import secrets
import sys

try:
    STATE_DIR = os.path.dirname(os.path.abspath(__file__))
except NameError:
    STATE_DIR = os.getcwd()
STATE = os.path.join(STATE_DIR, 'live_game.json')


def load():
    with open(STATE, encoding='utf-8') as f:
        return json.load(f)


def save(st):
    with open(STATE, 'w', encoding='utf-8') as f:
        json.dump(st, f, indent=2)


def flip(direction):
    return 'LOWER' if direction == 'HIGHER' else 'HIGHER'


def start():
    seed = secrets.randbits(31)
    rng = random.Random(seed)
    W = rng.randint(400, 600)
    L = rng.randint(1, 1000 - W + 1)
    R = L + W - 1
    secret = rng.randint(L, R)
    lie = rng.randint(1, 4)
    gaps = [rng.random() < 0.5 for _ in range(5)]
    st = dict(seed=seed, L=L, R=R, secret=secret, lie=lie, gaps=gaps,
              attempt=1, phase='guessing', guesses=[], history=[],
              extra=0, reveal_used=False, reveal_result=None,
              orb=None, tier=None, exact=False)
    save(st)
    print('Proximity Drop - Phainon orb')
    print(f'I am thinking of a number between {L} and {R}.')
    print('You have 5 tries and 3 minutes. Fortune: 100%.')
    print('Phainon orb: a 6th try is granted only if your 5th guess is within 100.')
    print('Send your first guess.')


def guess(x):
    st = load()
    if st['phase'] == 'over':
        print('This game is already over. Run: python live_bot.py start')
        return
    if st['phase'] == 'awaiting_orb':
        k = 6
    elif st['phase'] in ('guessing', 'awaiting_reveal'):
        k = st['attempt']
    else:
        print('Unexpected state:', st['phase'])
        return
    if k > 6:
        print('No guesses left.')
        return
    if not (1 <= x <= 1000):
        print('Guess must be between 1 and 1000.')
        return
    L, R, s, lie = st['L'], st['R'], st['secret'], st['lie']
    st['guesses'].append(x)
    if x == s:
        st['exact'] = True
        st['phase'] = 'over'
        st['tier'] = st['extra']
        save(st)
        print(f'Attempt {k}: You guessed {x}. EXACT HIT! Game over.')
        print(f'The secret was {s}. Tier {st["tier"]} (base 0 + {st["extra"]} reveal).')
        return
    dist = abs(x - s)
    true_dir = 'HIGHER' if s > x else 'LOWER'
    if k <= 4:
        obs = flip(true_dir) if k == lie else true_dir
        gap = ''
        if st['gaps'][k - 1]:
            gap = ' by a bit' if dist <= 50 else ' by a lot'
        st['history'].append(dict(k=k, guess=x, dir=obs, gap=gap, dist=dist))
        print(f'Attempt {k}: You guessed {x}. The number is {obs}{gap}.')
        if k == 4:
            st['phase'] = 'awaiting_reveal'
            st['attempt'] = 5
            print('(Hint 4 received. Type "reveal" to spend 10% Fortune and learn whether hint 4 was the lie, or send your 5th guess to skip it.)')
        else:
            st['phase'] = 'guessing'
            st['attempt'] = k + 1
    elif k == 5:
        gap = ''
        if st['gaps'][4]:
            gap = ' by a bit' if dist <= 50 else ' by a lot'
        st['history'].append(dict(k=5, guess=x, dir=true_dir, gap=gap, dist=dist, orb=dist <= 100))
        print(f'Attempt 5: You guessed {x}. The number is {true_dir}{gap}.')
        if dist <= 100:
            st['orb'] = True
            st['phase'] = 'awaiting_orb'
            st['attempt'] = 6
            print('Phainon orb: attempt 6 is GRANTED! Send your 6th and final guess.')
        else:
            st['orb'] = False
            st['phase'] = 'over'
            st['tier'] = dist // 6 + st['extra']
            print('No 6th attempt - game over. Your 5th guess is scored.')
            print(f'The secret was {s}. Tier {st["tier"]} (base {dist // 6} + {st["extra"]} reveal).')
    else:  # k == 6
        st['tier'] = dist // 6 + st['extra']
        st['phase'] = 'over'
        st['orb'] = True
        print(f'Final guess {k}: {x}. Game over.')
        print(f'The secret was {s}. Tier {st["tier"]} (base {dist // 6} + {st["extra"]} reveal).')
    save(st)


def reveal():
    st = load()
    if st['phase'] != 'awaiting_reveal':
        print('Reveal is only available right after hint 4 (and only once).')
        return
    res = 'LIE' if st['lie'] == 4 else 'TRUTH'
    st['reveal_used'] = True
    st['reveal_result'] = res
    st['extra'] = 1
    st['phase'] = 'guessing'
    st['attempt'] = 5
    save(st)
    if res == 'LIE':
        print('Reveal: hint 4 was the LIE (+1 tier added). Send your 5th guess.')
    else:
        print('Reveal: hint 4 was TRUTHFUL, so the lie was in hints 1-3 (+1 tier added). Send your 5th guess.')


def answer():
    st = load()
    lie_txt = ' / '.join(f'{h["k"]}:{h["dir"]}{h["gap"]}' for h in st['history'])
    print(f'Window {st["L"]}-{st["R"]} | secret {st["secret"]} | lie was hint {st["lie"]}')
    print('Hints so far: ' + (lie_txt or '(none)'))
    print(f'Reveal used: {st["reveal_used"]} ({st["reveal_result"]}) | extra tier: {st["extra"]} | phase: {st["phase"]} | tier: {st["tier"]}')


def status():
    st = load()
    lie_txt = ' / '.join(f'{h["k"]}:{h["dir"]}{h["gap"]}' for h in st['history'])
    print(f'Window {st["L"]}-{st["R"]} | attempt {st["attempt"]} | phase {st["phase"]}')
    print('Guesses: ' + ' '.join(str(g) for g in st['guesses']))
    print('Hints: ' + (lie_txt or '(none)'))
    print(f'Reveal used: {st["reveal_used"]} | orb: {st["orb"]}')


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == 'start':
        start()
    elif cmd == 'guess':
        guess(int(sys.argv[2]))
    elif cmd == 'reveal':
        reveal()
    elif cmd == 'answer':
        answer()
    elif cmd == 'status':
        status()
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
