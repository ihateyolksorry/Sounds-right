# Layout brief

Context for anyone (human or AI) working on the layout of `index.html`. Line numbers are for the current file and will drift; search for the comment banners instead.

## The one rule

**No screen may be taller than the viewport.** No page scroll and no inner scrolling panels. Dense content is split into tabs, pages or fold-outs instead. Every screen root is `100dvh` with `overflow: hidden`:

| Screen | Root element | Notes |
|---|---|---|
| Intro | `.introscreen` | scene fills the viewport, intro card overlays it |
| Choose costume | `.pickscreen` | 10 tiles + detail panel; on narrow screens the detail becomes an overlay opened by tapping a tile (`.detback`, `.detclose`) |
| Choose question | `.pad.withsky.fit.qpage` | 6 cards + "Surprise me" (+ an "Ask your own question" card when live AI is available) in `.qgrid`; grid rows share the height |
| Play (the rounds) | `.game` | scene on top, "sheet" with step tabs + choices below, "Your answer" ticket on the side |
| Predict | `.pad.withsky.fit` | four rows of buttons in one card |
| Result | `.rpage` | three columns on wide screens; on narrow screens split into pages Result / Details / Learn (`.rnav`) |
| Field guide | `.pad.withsky.fit.gpage` | master/detail: name chips on the left, detail panel on the right (`.gwrap`, `.gt`, `.gdet`) |

Deliberate overlays (not page length): the Limits popover, the phone version of the "Your answer" ticket, the costume detail on phones.

## What was done to meet the rule

- **Result page**: wide layout has the left column (hero, outcome, owl, tricks, buttons), a tabbed middle column (Your calls / Why / Numbers / Careful path) and a right column (What was actually true + Habits). Below 1180px wide or 640px tall it switches to three pages with a tab bar (`.rnav`), and the "Learn" page has its own two tabs (`.ltabs`).
- **"Your answer" ticket** (play screens): a one-line bar that expands. The folded sections are native `<details class="tsec">`; the open/close toggle is a CSS checkbox hack (`#tkopen`, `.tkchk`, `.tkbar`). On phones it docks to the bottom and opens over the sheet.
- **Costume picker on phones**: tapping a tile opens the detail overlay; hover/focus on desktop just updates the side panel.
- **Field guide**: was a long list of cards; now a master/detail pair.

## Breakpoints that matter

The code uses two kinds of "narrow":

- Play / pick / questions / guide: `@media (max-width: 860px), (max-aspect-ratio: 1/1)` (phones and portrait tablets).
- Result page: paged mode when `(max-width: 1179px), (max-height: 639px)`; the three-column layout needs at least 1180 x 640.

Other queries refine spacing at short heights (`max-height: 720px`, `660px`, `800px`, `960px`) and at large sizes (`(min-width: 1180px) and (min-height: 900px)`). `isNarrow()` in the script mirrors the first query so JS and CSS agree.

Gotchas already hit:
- Inside `@media`, a comma-separated list cannot be wrapped in an extra pair of parentheses; write `A and B, C and B`.
- Later rules override earlier ones at the same specificity. Several fixes were order problems, not value problems.
- New one-screen CSS should go in the "one-screen rule" blocks, before the final `.hudbar.limopen { z-index: 60; }` line.

## Where things are in `index.html`

| Search for | What |
|---|---|
| `:root {` | design tokens: `--ink #2b2a33`, `--paper`, `--bg #f1e7d2`, `--rose`, `--teal`, `--ochre`, `--sage`, `--slate`, `--mauve`; fonts `--display` (Fredoka) and `--body` (Nunito) |
| `refinement layer` | surfaces, "sticker" cards (2.5px ink border + hard shadow), buttons |
| `motion` | entrance animations, idle motion; respects `prefers-reduced-motion` |
| `one-screen rule: the result page` | result page responsive rules |
| `one-screen rule: the play screens` | play screens, ticket, small-phone squeeze |
| `one-screen rule: pick, questions, predict, field guide` | the rest |
| `content` (script) | costumes (`IDENT`), questions, users, field guide data |
| `art` (script) | `robot()` draws Bolt and each costume in SVG; `pip()`, `dana()`, `reed()`, `owl()` draw the characters |
| `screens` (script) | `viewIntro`, `viewPick`, `viewQuestion`, `viewPlay`, `viewRound`, `viewPredict`, `viewResult`, `viewGuide` |
| `render + events` (script) | `render()`, `softRender()`, one delegated click handler using `data-act` attributes |

Rendering is plain string-building into `innerHTML`; state lives in one object `S`. No framework.

## Visual language (keep when changing layout)

Warm paper background with a faint dot grain, chunky dark-ink outlines, hard offset shadows ("stickers"), rounded corners, flat colour fills with light sheen on the characters. Costume colours: Philosopher teal, Historian brown, University Professor purple, Middle-School Teacher salmon, Primary-School Teacher ochre, Short-Video Creator green, Illustrated-Notes Blogger pink, Q&A Answerer olive, News Anchor blue, Three-Sentence Summarizer lavender.

## Known limits

- Very short landscape phones (height under about 500px, for example 844 x 390) do not fit the play screen in one view.
- The ticket overlay and the costume-detail overlay can scroll inside themselves only if their content exceeds roughly 62 to 86 percent of the viewport height.
- The game has been checked at 1440x900, 1920x1080, 1366x657, 1280x720, 1024x768, 768x1024, 390x844, 375x667 and 360x640 with every costume at the extremes of the choices. A new layout change should be re-checked at those sizes (`tools/screenshots.py`).

## Screenshots

`docs/screenshots/1440x900`, `768x1024`, `390x844`: numbered in play order (intro, costume picker, question picker, round screens, predict, result and its tabs/pages, Field guide).
