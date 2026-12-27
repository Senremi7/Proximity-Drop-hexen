const fs = require('fs');
const path = require('path');
const Module = require('module');

const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'helper.html'), 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) throw new Error('script not found');
const mod = new Module('helper');
mod._compile(m[1], 'helper.js');
const H = mod.exports;

// expected guesses are the ones produced by the Python simulator in test_games.py
const games = [
  { name: 'G1', L: 364, R: 867, guesses: [615, 531, 650, 742, 805, 830],
    hints: [['L', ''], ['H', 'lot'], ['H', ''], ['H', ''], ['H', 'bit']] },
  { name: 'G2', L: 255, R: 701, guesses: [478, 403, 390, 377, 370, 361],
    hints: [['L', ''], ['L', 'bit'], ['L', ''], ['H', ''], ['L', '']] },
  { name: 'G3', L: 442, R: 966, guesses: [704, 687, 746, 741, 743],
    hints: [['L', 'bit'], ['H', 'lot'], ['L', 'bit'], ['H', '']] },
  { name: 'G4', L: 408, R: 821, guesses: [614, 717, 514, 769, 765, 795],
    hints: [['H', 'lot'], ['L', 'lot'], ['H', ''], ['H', ''], ['H', '']] },
  { name: 'G5', L: 123, R: 653, guesses: [388, 477, 410, 557, 582, 595],
    hints: [['H', ''], ['L', ''], ['H', 'lot'], ['H', 'bit'], ['H', 'bit']] },
  { name: 'G6', L: 53, R: 650, guesses: [351, 251, 326, 200, 225, 238],
    hints: [['L', ''], ['H', ''], ['L', ''], ['H', 'bit'], ['H', 'bit']] },
];

let fails = 0;

function suggest(H, masks, k, L, R) {
  if (k === 1) return Math.floor((L + R) / 2);
  const w = H.weights(masks);
  const med = H.medianGuess(w);
  if (k === 5) return H.expGuess(w, med);
  if (k === 6) return H.finalGuess(w, med);
  return med;
}

for (const g of games) {
  const masks = H.makeMasks(g.L, g.R);
  const got = [];
  for (let k = 1; k <= 5; k++) {
    const sug = suggest(H, masks, k, g.L, g.R);
    got.push(sug);
    if (sug !== g.guesses[k - 1]) {
      console.log(`${g.name} G${k}: expected ${g.guesses[k - 1]} got ${sug}`);
      fails++;
    }
    if (k - 1 < g.hints.length) {
      H.applyHint(masks, k, sug, g.hints[k - 1][0], g.hints[k - 1][1]);
    } else {
      break; // exact hit at that guess, no further hint
    }
  }
  if (g.hints.length === 5 && g.guesses.length === 6) {
    const w = H.weights(masks);
    const g6 = H.finalGuess(w, H.medianGuess(w));
    got.push(g6);
    if (g6 !== g.guesses[5]) {
      console.log(`${g.name} G6: expected ${g.guesses[5]} got ${g6}`);
      fails++;
    }
  }
  console.log(`${g.name}: guesses ${got.join(' ')} -> ${JSON.stringify(got) === JSON.stringify(g.guesses) ? 'OK' : 'MISMATCH'}`);
}

// Reveal checks: G2 has lie at hint 4. "Reveal LIE" should keep only the hint-4 row alive;
// "Reveal TRUTH" should kill the hint-4 row.
{
  const masks = H.makeMasks(255, 701);
  for (let k = 1; k <= 4; k++) {
    H.applyHint(masks, k, games[1].guesses[k - 1], games[1].hints[k - 1][0], games[1].hints[k - 1][1]);
  }
  const cnt = (ms) => [0, 1, 2, 3].map(j => H.intervalsOf(ms[j]).reduce((a, p) => a + p[1] - p[0] + 1, 0));
  const before = cnt(masks);
  const lieMasks = H.cloneMasks(masks);
  H.applyReveal(lieMasks, 'lie');
  const afterLie = cnt(lieMasks);
  const truthMasks = H.cloneMasks(masks);
  H.applyReveal(truthMasks, 'truth');
  const afterTruth = cnt(truthMasks);
  console.log('G2 rows before reveal:', before, '| reveal LIE:', afterLie, '| reveal TRUTH:', afterTruth);
  if (!(afterLie[3] > 0 && afterLie[0] === 0 && afterLie[1] === 0 && afterLie[2] === 0)) { console.log('REVEAL LIE check failed'); fails++; }
  if (!(afterTruth[3] === 0 && (afterTruth[0] + afterTruth[1] + afterTruth[2]) > 0)) { console.log('REVEAL TRUTH check failed'); fails++; }
}

console.log(fails === 0 ? 'ALL HELPER CHECKS PASSED' : `${fails} CHECK(S) FAILED`);
process.exit(fails === 0 ? 0 : 1);
