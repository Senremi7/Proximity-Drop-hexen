# Proximity Drop — Phainon Orb Website

A browser toolkit + research repo for **Proximity Drop** (Hexen bot game), focused on the **Phainon orb**. The **website** is what gets published to GitHub Pages; the Android Studio project is local-only.

## What’s in this repo

| Path | What it is |
|---|---|
| `docs/` | **The website** (GitHub Pages ready): `index.html`, `helper.html`, `bot.html`, `guide.html` |
| `research/` | Deep strategy notes, Python simulations, generated practice games and their answers |
| `tools/` | Local helpers: `live_bot.py` (chat/notebook opponent) and `livebot.ipynb` |
| `tests/` | Node tests that verify the website logic against the Python simulator |
| `app/`, `gradle/`, `*.gradle.kts`, `gradlew*` | Android Studio project — **local only**, ignored by Git (not pushed) |

### The website (`docs/`)

- **`helper.html`** — live notepad for a Phainon game: enter the window and each hint; it tracks all four “which hint lied?” branches and suggests the next guess. At hint 4 it gives a Reveal suggestion (Smart EV / Any ambiguity / Tier-0: never pay).
- **`bot.html`** — practice opponent/generator with the real rules: random window, one direction lie in hints 1–4, truthful gap words, Reveal cost, Phainon 6th attempt if G5 is within 100. Seeded — same seed = same game.
- **`guide.html`** — short strategy guide with the measured numbers.
- **`index.html`** — landing page linking everything.

All pages are single-file, offline-friendly and use only relative links, so they work from `file://` or GitHub Pages.

## Run the website locally

Double-click `docs/index.html` — no server needed. (If you prefer a server: `python -m http.server 8000 --directory docs`, then open `http://localhost:8000`.)

## Put it on GitHub

The local Git repo is already initialized and the first commit is made. You only need to create the GitHub repo and push.

1. On GitHub: **New repository** → name it e.g. `hexen-proximity` → **Public** (required for free GitHub Pages) → **Create repository** without adding a README/.gitignore.
2. In this folder, point it at your new repo and push:

```powershell
git remote add origin https://github.com/<YOUR_USERNAME>/hexen-proximity.git
git push -u origin main
```

If the remote already exists, replace the URL with:

```powershell
git remote set-url origin https://github.com/<YOUR_USERNAME>/hexen-proximity.git
```

What gets pushed: `docs/`, `research/`, `tools/`, `tests/`, `README.md`, `.gitignore`. The Android Studio project (`app/`, `gradle/`, `build.gradle.kts`, `settings.gradle.kts`, `gradlew*`, `local.properties`, `.idea/`, `.gradle/`) is ignored by `.gitignore` and stays on your machine only.

## Publish the website with GitHub Pages

1. On the repository page → **Settings** → **Pages**.
2. Under **Build and deployment**: Source = **Deploy from a branch**; Branch = **main**, folder = **/docs** → **Save**.
3. Wait ~1 minute; the site will be at:

```
https://<YOUR_USERNAME>.github.io/hexen-proximity/
```

Every later change: `git add .`, `git commit -m "..."`, `git push` — Pages redeploys automatically.

## Android Studio

The Android project is for your phone only and is not part of the published GitHub repo. Open the root folder in Android Studio as usual. If you later want the app to work offline, copy `docs/` into `app/src/main/assets/` and load it from a WebView — that step is not done yet.

## Tests

From the repo root (Node.js required for the JS tests):

```powershell
node tests/test_helper.js
node tests/test_bot_page.js
node tests/test_practice.js
node tests/test_random.js
node tests/test_advice.js
```

Python simulations live in `research/` and use `numpy`; run them from inside `research/` because they import each other, e.g.:

```powershell
cd research
python phainon_sim.py
```

## Research notes

`research/proximity-drop-notes.md` is the full knowledge base: game rules, the notepad model, opening comparisons, Reveal analysis, Phainon orb simulations, validation against real transcripts, and practice-game answers.
