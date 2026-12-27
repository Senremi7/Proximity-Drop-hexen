const fs = require('fs');
const path = require('path');
const Module = require('module');

const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'helper.html'), 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>/);
const mod = new Module('helper');
mod._compile(m[1], 'helper.js');
const H = mod.exports;
const data = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'research', 'random_practice_games.json'), 'utf8'));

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
for (const g of data.games) {
  const masks = H.makeMasks(g.L, g.R);
  const got = [];
  let revealSeen = null;
  let revealMismatch = false;
  for (let k = 1; k <= g.guesses.length; k++) {
    const sug = suggest(H, masks, k, g.L, g.R, g.opener);
    got.push(sug);
    if (sug !== g.guesses[k - 1]) {
      console.log(`${g.label} G${k}: expected ${g.guesses[k - 1]} got ${sug}`);
      fails++;
    }
    if (k <= g.hints.length) {
      H.applyHint(masks, k, sug, g.hints[k - 1][0], g.hints[k - 1][1]);
      if (k === 4) {
        const can = alive(masks[3]) && (alive(masks[0]) || alive(masks[1]) || alive(masks[2]));
        const expected = g.reveal !== null;
        if (can !== expected) {
          console.log(`${g.label}: reveal expected ${expected} got ${can}`);
          fails++;
          revealMismatch = true;
        }
        if (can) {
          revealSeen = g.reveal;
          H.applyReveal(masks, g.reveal === 'LIE' ? 'lie' : 'truth');
        }
      }
    }
  }
  const ok = JSON.stringify(got) === JSON.stringify(g.guesses) && !revealMismatch;
  console.log(`${g.label}: ${got.join(' ')} - reveal=${revealSeen || '-'} -> ${ok ? 'OK' : 'MISMATCH'}`);
}
console.log(fails === 0 ? 'ALL 10 RANDOM GAMES MATCH THE HELPER' : `${fails} CHECK(S) FAILED`);
process.exit(fails === 0 ? 0 : 1);
