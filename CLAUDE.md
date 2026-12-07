# FTPL Visualize

Interactive textbook companion for Cochrane (2023) *The Fiscal Theory of the Price Level*. 25 chapters rendered as animated visualizations with live parameter sliders, KaTeX-typeset equations, and a full equation browser (908 equations decoded from the textbook).

## Tech Stack

- **Framework:** Vue 3 (Composition API, `<script setup>`)
- **Language:** TypeScript (strict)
- **Build:** Vite 5
- **Charts:** D3 v7
- **Math:** KaTeX 0.16
- **Animation:** GSAP 3 + requestAnimationFrame
- **Routing:** Vue Router 4 (hash mode)

## Project Structure

```
app/
├── src/
│   ├── chapters/            # Ch00Introduction.vue – Ch25Future.vue (27 components)
│   ├── components/          # EquationCard, EquationDrawer, SliderControl, StepAnimator, ChartSVG, PhasePortrait, MatrixDisplay
│   ├── composables/         # useAnimation, useMath, useSimulation, useSeededRNG
│   ├── workers/             # surplus.worker.ts, nk.worker.ts, montecarlo.worker.ts
│   ├── data/equations.json  # GENERATED equation catalog (lazy-loaded by EquationDrawer) — do not hand-edit
│   ├── theme/anthropic.ts   # Color palette, chapter metadata by Part
│   ├── router/index.ts
│   ├── style.css            # Global tokens, KaTeX overrides, layout utilities
│   ├── App.vue              # Shell: collapsible sidebar + RouterView
│   └── main.ts
├── scripts/build_equations.mjs  # base + patches → src/data/equations.json, KaTeX-validates
├── package.json
└── vite.config.ts
equations/                   # 26 chapter markdown files with decoded LaTeX (original decode) +
  equations_base.json        #   frozen catalog, 898 equations (page = book page)
  patches/<ch>.json          #   corrections + per-equation plain-English explanations (edit these)
decode_results/              # Raw JSON from vision decoding pipeline
FTPL_Visualize_plan.md       # Implementation roadmap
```

## Key Conventions

- **Chapter naming:** `Ch{NN}{PascalName}.vue` (e.g., `Ch08AssetsChoices.vue`)
- **Parts:** 5 parts with distinct accent colors defined in `theme/anthropic.ts`
- **EquationCard LaTeX:** Use `:latex="'\\frac{...}'"` (bound JS string) so `\\` resolves to `\` for KaTeX. Do NOT use static `latex="\\frac{...}"` — Vue templates don't process backslash escapes, causing double backslashes.
- **KaTeX CSS:** Imported at the top of `style.css` (must be before all rules per CSS spec)
- **Heavy computation:** Offload to Web Workers (`workers/` directory)
- **No Python dependencies:** Everything runs client-side in the browser

## Build & Dev

```bash
cd app
npm install
npm run dev      # Vite dev server
npm run build    # Production build to dist/
```

`npm run build` first rebuilds the equation catalog, then type-checks (strict: unused locals are errors
and fail the GitHub Pages deploy), then builds. Pushing to `main` deploys to GitHub Pages
(`.github/workflows/deploy-pages.yml`).

## Equation catalog

- Fix a drawer equation or add its explanation in `equations/patches/<ch>.json`, keyed by the 0-based
  index into that chapter's array in `equations/equations_base.json`; include `orig` (first ~25 chars of
  the base LaTeX) so index drift is caught. Never edit `app/src/data/equations.json` directly.
  A patch can also set `tag`, `section`, `page`, or `hide: true` (junk/duplicate rows);
  `"add": [{after, tag, latex, page, section, explanation}]` inserts equations missing from the base.
- `cd app && node scripts/build_equations.mjs --check` validates patches and prints per-chapter status.
- Each row gets `status` ok/partial/broken at build time; the drawer flags non-ok rows.

## Charts: show the model you simulate

- Every interactive chart displays (usually in a `VizEquation` with an `aligned` system right above it) **every
  equation its code solves**, in the form the code uses, each labelled with its role and book number. Stylized or
  illustrative calculations say so in the label or caption.
- Every slider's symbol appears in that displayed system. Display-only sliders (time window, periods) say so.
- Every slider group is followed by `<ParamHints :items="[{ sym, name, eq, text }]" />`
  (`components/ParamHints.vue`): one card per slider; `eq` is the displayed equation the parameter enters
  (shown as "ENTERS …"); `text` uses `$...$` for inline math.
- Slider labels accept inline math: `label="$\kappa$ (Phillips slope)"` (static attribute: single backslash).
- Use the book's notation (e.g. θ_{iπ} for the interest-rate-rule coefficient, η for shock persistence, ρ for the linearization constant), one symbol per parameter
  across chart, cards, sliders and prose.

## Practice questions and Online Appendix notes

- `src/data/practice/<ch>.json` → `PracticeQuestions` (kinds `try` / `derive` / `think`, each with `answer`,
  optional `hint`). Written for this site — the book has no exercises. Numbers in `try` answers must match what
  the chapter's charts compute.
- `src/data/appendix/<ch>.json` → `AppendixNotes`: one worked derivation per result the book defers to
  Cochrane's Online Appendix (`section`, `title`, `bookRef`, `derivation`). Our own derivations — never copy
  Cochrane's appendix; the component links to his official one.
- Prose fields use `$...$` / `$$...$$` math and blank-line paragraphs (`utils/prose.ts`). Generate the JSON
  with Python raw strings + `json.dump`; `node scripts/check_study.mjs` (part of `npm run build`)
  KaTeX-validates every segment and rejects control characters from lost backslashes.

- **Online Appendix page** (`chapters/AppOnlineAppendix.vue`, id 26, Part VI, route `/ch/online-appendix`): follows
  the appendix outline in `src/data/appendix/toc.json` (sections, our titles/summaries, `notes` refs into the
  chapter note files). Appendix-only notes live in `src/data/appendix/a*.json` with `section` = a toc id.
  Interactive models are `src/appendix/*.vue`, registered by part in `src/appendix/index.ts`; practice questions are
  `src/data/practice/26.json`. Same rule: our own derivations and models, never Cochrane's text.

## Notation helper

- `components/NotationHelper.vue` (mounted once in `App.vue`): chat-style panel, bottom-right, answering
  "what is θ_iπ?" from `src/data/notation.json` and listing glossary symbols found in the page's KaTeX.
  Matching lives in `utils/notation.ts` (Unicode / LaTeX / plain words; capital Greek and letter case matter).
  Browser-only — no AI service. Add a symbol by adding an entry (`tex` = the exact LaTeX used on the site,
  `texForms` for other spellings, chapter-specific meanings in `notes`); `check_study.mjs` validates it.

## Textbook Structure

| Part | Chapters | Theme |
|------|----------|-------|
| I    | 1–7      | Fiscal backbone (two-period → long-term debt) |
| II   | 8–10     | Assets, better rules, balance sheets |
| III  | 11–15    | Monetary policy, institutions, stories, philosophy |
| IV   | 16–21    | New Keynesian, sticky prices, monetarism, zero bound, COVID |
| V    | 22–25    | Equivalence, identification, empirical, future |
| VI   | App.     | Online Appendix companion (not a book chapter) |
