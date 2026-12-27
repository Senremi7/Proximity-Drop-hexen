const fs = require('fs');
const path = require('path');
const Module = require('module');
const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'helper.html'), 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>/);
const mod = new Module('helper');
mod._compile(m[1], 'helper.js');
const H = mod.exports;
const data = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'research', 'random_practice_games.json'), 'utf8'));
for (const g of data.games) {
  const masks = H.makeMasks(g.L, g.R);
  for (let k = 1; k <= 4 && k <= g.hints.length; k++) {
    H.applyHint(masks, k, g.guesses[k - 1], g.hints[k - 1][0], g.hints[k - 1][1]);
  }
  const adv = H.revealAdvice(masks, 'ev');
  console.log(`${g.label}: ${adv.suggest ? 'REVEAL' : 'skip  '} skip=${adv.skipEv.toFixed(2)} rev=${adv.revEv.toFixed(2)} pLie=${Math.round(adv.pLie * 100)}%`);
}
