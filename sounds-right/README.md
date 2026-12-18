# Sounds Right

**It sounds right. But is it right?**

A single-player, browser-based serious game about AI literacy. You play Bolt, an AI robot wearing one of ten "costumes" (sets of limits on what it may say or show). Three users react to Bolt's answer, and the real reliability of that answer stays hidden until a Truth Booth reveals it at the end. The point of the game: an answer can sound convincing and still be unreliable, and some of the signals that make it sound right are not evidence.

- English-only UI. Prototype for a portfolio project.
- One self-contained file: [`index.html`](index.html) (about 286 KB, no build step, no dependencies except the two Google Fonts below).

## Run it

Open `index.html` in any modern browser. Or serve the folder:

```bash
python3 -m http.server 8000      # then open http://localhost:8000
```

### Host it on GitHub Pages

1. Put `index.html` at the root of a repository (this folder already is laid out that way).
2. Repository **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)`**.
3. The game is then live at `https://<your-user>.github.io/<repo>/`.

### Things to know

- **Fonts** (Fredoka, Nunito) load from Google Fonts. Offline, the game falls back to system fonts and the layout shifts slightly.
- **"Ask your own question"** (an AI-written question pack) only appears when the page runs inside Claude as an artifact, because it uses `window.claude`. On GitHub Pages or a local file it is hidden and the six built-in questions are used. Nothing else depends on it.
- No accounts and no server. The only thing saved is which Field guide entries you have found, in the browser's `localStorage` (key `sr_guide_v1`; clear it to reset). The game makes no network calls of its own apart from the font request above and the live-AI feature inside Claude.

## How the game works (short)

1. Pick a costume (10 costumes in 3 groups: rule-bound, audience-based, social media).
2. Pick a question (six built in, or your own inside Claude).
3. A short run of rounds. In each you make choices about the answer (where it comes from, how it is explained, how it sounds, what you say about its limits, what to keep) and handle the user's follow-up. Every choice moves a visible "belief" bar (how convinced the users get), but the hidden reliability follows different rules.
4. Before the reveal, predict how each of the three users (Pip: goes with confidence; Dana: checks sources and honesty; Dr. Reed: the expert) will react, and whether the answer is actually reliable.
5. The Truth Booth opens: your calls vs what happened, why it went that way, the numbers, a more careful path, and a Field guide of 14 tricks and 4 habits you can collect.

## Repository layout

```
index.html                  the whole game (HTML + CSS + JS + inline SVG art)
README.md                   this file
docs/LAYOUT_BRIEF.md        layout rules, breakpoints, where the CSS lives (read this before changing layout)
docs/screenshots/<WxH>/     one screenshot per screen at 1440x900, 768x1024 and 390x844
tools/screenshots.py        replays the game, regenerates the screenshots, reports any screen that scrolls
```

## Regenerate the screenshots (and re-check "no scrolling")

```bash
pip install playwright && playwright install chromium
python3 tools/screenshots.py                    # 1440x900, 768x1024, 390x844
python3 tools/screenshots.py 1280x720 360x640   # your own sizes
```

The script prints, for each size, how many screens it captured and which of them scroll. The expected answer is `scrolling screens: none`.
