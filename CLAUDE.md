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
│   ├── data/equations.json  # 908 equations from textbook (lazy-loaded by EquationDrawer)
│   ├── theme/anthropic.ts   # Color palette, chapter metadata by Part
│   ├── router/index.ts
│   ├── style.css            # Global tokens, KaTeX overrides, layout utilities
│   ├── App.vue              # Shell: collapsible sidebar + RouterView
│   └── main.ts
├── package.json
└── vite.config.ts
equations/                   # 26 chapter markdown files with decoded LaTeX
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

Note: `npm run build` runs `vue-tsc` type checking which may show unused-variable warnings — the Vite build still succeeds via `npx vite build`.

## Textbook Structure

| Part | Chapters | Theme |
|------|----------|-------|
| I    | 1–7      | Fiscal backbone (two-period → long-term debt) |
| II   | 8–10     | Assets, better rules, balance sheets |
| III  | 11–15    | Monetary policy, institutions, stories, philosophy |
| IV   | 16–21    | New Keynesian, sticky prices, monetarism, zero bound, COVID |
| V    | 22–25    | Equivalence, identification, empirical, future |
