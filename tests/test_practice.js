const fs = require('fs');
const path = require('path');
const Module = require('module');

const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'helper.html'), 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>/);
const mod = new Module('helper');
mod._compile(m[1], 'helper.js');
const H = mod.exports;

const games = [
  { name: 'A1', opener: 'center', L: 28, R: 609, reveal: 'LIE',
    guesses: [318, 221, 110, 109, 84, 96],
    hints: [['L', ''], ['L', 'lot'], ['L', 'bit'], ['H', ''], ['H', '']] },
  { name: 'A2', opener: 'center', L: 290, R: 793, reveal: null,
    guesses: [541, 424, 474, 356, 322, 305],
    hints: [['L', 'lot'], ['H', ''], ['L', 'lot'], ['L', ''], ['L', 'bit']] },
  { name: 'A3', opener: 'center', L: 529, R: 977, reveal: null,
    guesses: [753, 861, 655, 917, 755],
    hints: [['H', 'lot'], ['L', 'lot'], ['H', ''], ['L', ''], ['H', '']] },
  { name: 'B1', opener: 'twin', L: 28, R: 609, reveal: 'LIE',
    guesses: [318, 319, 148, 97, 62, 79],
    hints: [['L', ''], ['L', 'lot'], ['L', 'lot'], ['H', ''], ['H', '']] },
  { name: 'B2', opener: 'twin', L: 290, R: 793, reveal: null,
    guesses: [541, 542, 592, 390, 339, 314],
    hints: [['L', 'lot'], ['H', ''], ['L', 'lot'], ['L', ''], ['L', 'bit']] },
];

function suggest(H, masks, k, L, R, opener) {
  if (k === 1) return Math.floor((L + R) / 2);
  if (k === 2 && opener === 'twin') return Math.floor((L + R) / 2) + 1;
  const w = H.weights(masks);
  const med = H.medianGuess(w);
  if (k === 5) return H.expGuess(w, med);
  if (k === 6) return H.finalGuess(w, med);
  return med;
}

function alive(mask) {
  for (let s = 1; s <= 1000; s++) if (mask[s]) return true;
  return false;
}

let fails = 0;
for (const g of games) {
  const masks = H.makeMasks(g.L, g.R);
  const got = [];
  let condAt4 = null;
  for (let k = 1; k <= 5; k++) {
    const sug = suggest(H, masks, k, g.L, g.R, g.opener);
    got.push(sug);
    if (sug !== g.guesses[k - 1]) {
      console.log(`${g.name} G${k}: expected ${g.guesses[k - 1]} got ${sug}`);
      fails++;
    }
    H.applyHint(masks, k, sug, g.hints[k - 1][0], g.hints[k - 1][1]);
    if (k === 4) {
      const can = alive(masks[3]) && (alive(masks[0]) || alive(masks[1]) || alive(masks[2]));
      condAt4 = can;
      const expectedCan = g.reveal !== null;
      if (can !== expectedCan) {
        console.log(`${g.name}: conditional reveal expected ${expectedCan} got ${can}`);
        fails++;
      }
      if (can) H.applyReveal(masks, g.reveal === 'LIE' ? 'lie' : 'truth');
    }
  }
  if (g.guesses.length === 6) {
    const w = H.weights(masks);
    const g6 = H.finalGuess(w, H.medianGuess(w));
    got.push(g6);
    if (g6 !== g.guesses[5]) {
      console.log(`${g.name} G6: expected ${g.guesses[5]} got ${g6}`);
      fails++;
    }
  }
  console.log(`${g.name}: guesses ${got.join(' ')} - condReveal=${condAt4} -> ${
    JSON.stringify(got) === JSON.stringify(g.guesses) ? 'OK' : 'MISMATCH'}`);
}
console.log(fails === 0 ? 'ALL PRACTICE CHECKS PASSED' : `${fails} PRACTICE CHECK(S) FAILED`);
process.exit(fails === 0 ? 0 : 1);
