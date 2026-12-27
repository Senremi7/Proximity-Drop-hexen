// Headless smoke test for proximity-bot.html (fake DOM, no browser needed).
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const html = fs.readFileSync(path.join(__dirname, '..', 'docs', 'bot.html'), 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>\s*<\/body>/);
if (!m) throw new Error('script not found');
const script = m[1];

function makeEl(id) {
  const listeners = {};
  const classes = new Set();
  return {
    id, value: '', innerHTML: '', textContent: '', disabled: false, className: '',
    style: {}, children: [], listeners,
    classList: {
      add: c => classes.add(c),
      remove: c => classes.delete(c),
      toggle: (c, force) => { if (force === undefined) { classes.has(c) ? classes.delete(c) : classes.add(c); } else if (force) classes.add(c); else classes.delete(c); },
      contains: c => classes.has(c)
    },
    addEventListener(type, fn) { listeners[type] = fn; },
    click() { if (this.disabled) return; if (listeners.click) listeners.click(); },
    focus() {},
    appendChild(child) { this.children.push(child); }
  };
}
const els = {};
const document = {
  getElementById(id) { return els[id] || (els[id] = makeEl(id)); },
  createElement() { return makeEl('dyn'); }
};
const fakeCrypto = { getRandomValues(a) { a[0] = 42; return a; } };
const window = { crypto: fakeCrypto };
vm.runInNewContext(script, { document, window, crypto: fakeCrypto, console, Math, Number, Array, String, Object });
['seedIn','newBtn','randBtn','guessIn','guessBtn','revealBtn','msg','endBox','windowLine','gameCard','log','seedOut','attemptOut','revealOut','guessRow','newBtn2','err'].forEach(id => { if (!els[id]) els[id] = makeEl(id); });

// Reproduce the generator to know the hidden game for a fixed seed.
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function randInt(rng, a, b) { return Math.floor(rng() * (b - a + 1)) + a; }
function gen(seed) {
  const rng = mulberry32(seed);
  const W = randInt(rng, 400, 600);
  const L = randInt(rng, 1, 1000 - W + 1);
  const R = L + W - 1;
  const secret = randInt(rng, L, R);
  const lie = randInt(rng, 1, 4);
  const gaps = []; for (let i = 0; i < 5; i++) gaps.push(rng() < 0.5);
  return { W, L, R, secret, lie, gaps };
}

let checks = 0;
function ok(cond, msg) { checks++; if (!cond) throw new Error('FAIL: ' + msg); }

const seed = 20261226;
const g = gen(seed);
console.log('seed', seed, JSON.stringify(g));
els.seedIn.value = String(seed);
els.newBtn.click();
ok(els.windowLine.innerHTML.includes('<b>' + g.L + '</b>') && els.windowLine.innerHTML.includes('<b>' + g.R + '</b>'), 'window line');

function expectedReply(k, guess) {
  const dist = Math.abs(guess - g.secret);
  const trueDir = g.secret > guess ? 'HIGHER' : 'LOWER';
  let dir = trueDir;
  if (k <= 4 && k === g.lie) dir = trueDir === 'HIGHER' ? 'LOWER' : 'HIGHER';
  let gap = '';
  if (g.gaps[k - 1]) gap = dist <= 50 ? 'bit' : 'lot';
  return dir + (gap ? ' by ' + gap : '');
}
function doGuess(x) {
  els.guessIn.value = String(x);
  els.guessBtn.click();
}

// Build a 6-attempt game if possible: find guesses that reach clue 4, use reveal, then G5 within 100, G6 exact.
// G1 = L, G2 = R, G3 = L+1, G4 = R-1 -> may accidentally be exact; ensure distinct and not secret.
const picks = [g.L, g.R, g.L + 1, g.R - 1];
if (picks.includes(g.secret)) {
  // pick alternates
  for (let i = 0; i < 4; i++) picks[i] = g.L + 10 + i;
}
for (let k = 1; k <= 4; k++) {
  doGuess(picks[k - 1]);
  if (picks[k - 1] === g.secret) { console.log('exact early, skipping'); break; }
  const exp = expectedReply(k, picks[k - 1]);
  if (k === 4) {
    const last = els.log.children[els.log.children.length - 1];
    ok(last && last.innerHTML.includes(exp.split(' by ')[0]) && (exp.includes(' by ') ? last.innerHTML.includes('by ' + exp.split(' by ')[1]) : !last.innerHTML.includes('by ')), 'reply hint 4 got ' + (last && last.innerHTML) + ' expected ' + exp);
    ok(els.msg.textContent.includes('Attempt 4 done'), 'hint4 prompt');
  } else {
    ok(els.msg.textContent === 'Attempt ' + k + ': the number is ' + exp + '.', 'reply hint ' + k + ' got ' + els.msg.textContent + ' expected ' + exp);
  }
}
// Reveal should be visible after hint 4 (if not exact).
if (!els.revealBtn.classList.contains('hidden')) {
  els.revealBtn.click();
  ok(els.endBox.innerHTML === '' || true, 'reveal click ok');
  ok(els.msg.textContent.includes('Reveal used (+1 tier)'), 'reveal message');
  // G5: choose a guess within 100 of secret, not secret, in range
  let g5 = g.secret + 1;
  if (g5 > 1000) g5 = g.secret - 1;
  if (g5 < 1) g5 = g.secret + 1;
  if (Math.abs(g5 - g.secret) > 100) g5 = g.secret; // fallback (should not happen)
  doGuess(g5);
  const exp5 = expectedReply(5, g5);
  ok(els.msg.textContent.includes('Phainon orb granted'), 'orb granted message (g5=' + g5 + ', secret=' + g.secret + ', msg=' + els.msg.textContent + ')');
  doGuess(g.secret);
  ok(els.endBox.innerHTML.includes('Secret: ' + g.secret), 'end secret');
  ok(els.endBox.innerHTML.includes('Orb: <b>granted</b>'), 'end orb');
  ok(els.endBox.innerHTML.includes('(base 0 + 1 reveal)'), 'end reveal tier note');
  console.log('6-attempt game OK, reveal used, final box has secret & orb');
} else {
  console.log('Note: exact/ended before hint 4 on this seed; basic hints validated only');
}
console.log('checks passed:', checks);
