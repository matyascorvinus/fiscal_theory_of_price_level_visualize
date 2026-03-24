# FTPL Visualize

Interactive textbook companion for **Cochrane (2023) — *The Fiscal Theory of the Price Level***.

All 25 chapters rendered as interactive visualizations: animated algorithms, live parameter sliders, KaTeX-typeset equations, and a full equation browser drawn from the textbook catalog (908 equations decoded).

---

## Features

### Interactive Visualizations
Each chapter has at least two interactive sections with real-time parameter controls:

| Chapter range | Key visualizations |
|---|---|
| Intro | Book Map dependency graph (pan + zoom), FTPL core identity explorer |
| Ch. 1 | Two-period government budget constraint, price level determination P = B/s |
| Ch. 2 | Intertemporal present-value identity, surplus discount factor explorer, equilibrium formation animation |
| Ch. 3 | Long-term debt valuation, GDP-ratio linearization, continuous-time FTPL dynamics |
| Ch. 4 | U.S. surplus/debt time series explorer, VAR surplus process IRFs, inflation decomposition (discount rate vs. surplus vs. growth) |
| Ch. 5 | NK Phillips curve + FTPL, sticky-price impulse responses, long-term debt pass-through, surplus shock propagation |
| Ch. 6 | Present-value Laffer curve, r < g debt sustainability explorer, fiscal crash/breakout dynamics |
| Ch. 7 | Forward guidance bond price targeting, maturity structure explorer, QE balance sheet animation |
| Ch. 8 | Indexed vs. nominal debt regimes, currency peg stability, government "corporate finance" Modigliani-Miller |
| Ch. 9 | Inflation target feedback rule, fiscal rule simulator, spread-targeting explorer, CPI-indexed debt price-level anchor |
| Ch. 10 | Three pots of assets (money, bonds, fiscal), central bank balance sheet, backing vs. unbacked money |
| Ch. 11 | Open market operations neutrality, elastic currency, real bills doctrine |
| Ch. 12 | Interest rate peg dynamics, Taylor rule explorer (active vs. passive) |
| Ch. 13 | Inside money creation, financial innovation timeline, Friedman rule optimality |
| Ch. 14 | Hyperinflation episodes dashboard, stabilization timelines, war-parity episodes (US Civil War, WWI, WWII) |
| Ch. 15 | Fiscal vs. monetarist esthetics comparison |
| Ch. 16 | NK model: equilibrium selection, sunspot indeterminacy, inflation target as selection device, lower-bound dynamics |
| Ch. 17 | Old vs. New Keynesian IRFs, rational expectations responses, optimal policy determinacy |
| Ch. 18 | New/Old Keynesian confusion visualizer, adaptive vs. rational expectations |
| Ch. 19 | MIU money demand, cash-in-advance equilibria, seigniorage Laffer curve, unpleasant monetarist arithmetic |
| Ch. 20 | Zero lower bound experiment, Neo-Fisherian dynamics, deflation spiral vs. fiscal resolution |
| Ch. 21 | COVID-19 fiscal shock timeline, M2 surge, inflation decomposition 2020–2023 |
| Ch. 22 | Observational equivalence: active-fiscal/passive-monetary vs. passive-fiscal/active-monetary regime comparison |
| Ch. 23–24 | Fiscal theory intellectual history, VAR test results, exchange rate models |
| Ch. 25 | Future research directions summary |

### Equation Browser
Every chapter includes a collapsible **"All equations from the textbook"** drawer:
- **908 equations** parsed from the Cochrane equation catalog
- Lazy-loaded on first open (no bundle cost until needed)
- Paginated display (30 at a time) with KaTeX rendering
- Filter toggle: tagged equations only vs. all plausible
- Grouped by textbook section

### Curated Equation Panels
~199 tagged key equations displayed inline alongside each visualization — the government budget constraint, present-value identities, NK Phillips curves, surplus processes, linearized debt dynamics, and other anchors a reader needs while interacting with the charts.

---

## Stack

| Layer | Library |
|---|---|
| Framework | Vue 3 (Composition API, `<script setup>`) |
| Language | TypeScript (strict) |
| Build | Vite 5 |
| Charts | D3 v7 |
| Math | KaTeX 0.16 |
| Animation | GSAP 3, `requestAnimationFrame` composables |
| Routing | Vue Router 4 |

---

## Project Structure

```
src/
├── chapters/          # 27 Vue components (Ch00Introduction.vue … Ch25Future.vue)
├── components/
│   ├── EquationCard.vue      # Single KaTeX equation display
│   ├── EquationDrawer.vue    # Collapsible full-catalog equation browser
│   ├── SliderControl.vue     # Labeled parameter slider
│   ├── StepAnimator.vue      # Play/pause/step animation controller
│   ├── ConvergenceMonitor.vue
│   ├── ChartSVG.vue          # Reusable SVG chart container
│   ├── PhasePortrait.vue     # Phase diagram component
│   └── MatrixDisplay.vue     # Matrix/table display
├── composables/
│   ├── useAnimation.ts       # rAF-based animation loop
│   ├── useMath.ts            # KaTeX renderMath helper
│   ├── useSimulation.ts      # Simulation stepping logic
│   └── useSeededRNG.ts       # Deterministic random number generator
├── workers/
│   ├── surplus.worker.ts     # Surplus process VAR computation
│   ├── nk.worker.ts          # New-Keynesian model solver
│   └── montecarlo.worker.ts  # Monte Carlo simulations
├── data/
│   └── equations.json        # 908 equations parsed from textbook catalog
├── theme/
│   └── anthropic.ts          # Color palette, chapter metadata, part structure
├── router/index.ts
├── App.vue                   # Shell: collapsible sidebar + RouterView
└── style.css                 # Global tokens and layout
```

---

## Chapter Components

| File | Chapter | Flagship Viz | Second Viz |
|---|---|---|---|
| `Ch00Introduction.vue` | Introduction | Book Map dependency graph (D3 force) | FTPL identity explorer |
| `Ch01TwoPeriod.vue` | 1: A Two-Period Model | Price level determination: P = B/s | Active vs. passive policy phase diagram |
| `Ch02Intertemporal.vue` | 2: An Intertemporal Model | Present-value surplus identity with term structure | Equilibrium formation: surplus → price path animation |
| `Ch03Generality.vue` | 3: A Bit of Generality | Long-term debt valuation surface | Continuous-time FTPL ODE phase portrait |
| `Ch04DebtDeficits.vue` | 4: Debt, Deficits, Discount Rates | U.S. debt/surplus time series (1947–2023) | Inflation decomposition: Δs vs. Δr vs. Δg bar chart |
| `Ch05StickyPrice.vue` | 5: Sticky Price Models | NK-FTPL impulse responses (flagship, 6-panel) | Surplus process shock propagation animation |
| `Ch06FiscalConstraints.vue` | 6: Fiscal Constraints | Present-value Laffer curve | r < g sustainability explorer with debt trajectory |
| `Ch07LongTermDebt.vue` | 7: Long-Term Debt Dynamics | Maturity structure & bond price target explorer | QE/balance sheet expansion animation |
| `Ch08AssetsChoices.vue` | 8: Assets and Choices | Regime comparison: nominal vs. indexed vs. foreign debt | Currency peg stability diagram |
| `Ch09BetterRules.vue` | 9: Better Rules | Inflation target feedback simulator | Spread-targeting rule explorer |
| `Ch10BalanceSheets.vue` | 10: Balance Sheets | Three pots of assets Sankey diagram | Central bank balance sheet interactive |
| `Ch11MonetaryPolicies.vue` | 11: Monetary Policies | Open market operations neutrality demo | Real bills doctrine explorer |
| `Ch12InterestRates.vue` | 12: Interest Rate Targets | Taylor rule explorer (φ_π slider, stability regions) | Interest rate peg impulse responses |
| `Ch13MonetaryInstitutions.vue` | 13: Monetary Institutions | Inside money multiplier animation | Friedman rule optimality diagram |
| `Ch14StoriesHistories.vue` | 14: Stories and Histories | Hyperinflation episodes dashboard (6 countries) | War-parity timeline (Civil War, WWI, WWII greenback/gold) |
| `Ch15Esthetics.vue` | 15: Esthetics and Philosophy | Fiscal vs. monetarist worldview comparison | (text-heavy, single viz) |
| `Ch16NewKeynesian.vue` | 16: The New-Keynesian Model | Equilibrium selection: sunspot vs. fiscal determination | Lower bound dynamics explorer |
| `Ch17KeynesianSticky.vue` | 17: Keynesian Sticky Prices | Old vs. New Keynesian IRF comparison (4-panel) | Optimal policy determinacy boundary |
| `Ch18HistoryImplications.vue` | 18: History and Implications | Adaptive vs. rational expectations convergence | NK/Old-K confusion diagram |
| `Ch19Monetarism.vue` | 19: Monetarism | MIU money demand & seigniorage Laffer curve | Unpleasant monetarist arithmetic (Sargent-Wallace) |
| `Ch20ZeroBound.vue` | 20: The Zero Bound | ZLB experiment: Neo-Fisherian vs. deflation spiral | Fiscal resolution of the liquidity trap |
| `Ch21CovidInflation.vue` | 21: COVID-19 Inflation | Fiscal shock + M2 surge timeline (2020–2023) | Inflation decomposition: fiscal vs. monetary vs. supply |
| `Ch22ObservationalEquiv.vue` | 22: Observational Equivalence | Active/passive regime toggle: same data, two stories | Regime test visualization |
| `Ch23PastPresent.vue` | 23: Past and Present | Intellectual history timeline | (text-heavy, single viz) |
| `Ch24TestsModels.vue` | 24: Tests, Models, Applications | VAR surplus test results dashboard | Exchange rate fiscal model |
| `Ch25Future.vue` | 25: The Future | Research frontier map | (text-heavy, single viz) |

---

## Part Structure & Color Coding

| Part | Chapters | Color | Theme |
|---|---|---|---|
| Part I: The Fiscal Theory | Intro, Ch. 1–7 | `accent` (#C15F3C) | Core FTPL identity, debt valuation, sticky prices |
| Part II: Assets, Rules, Institutions | Ch. 8–10 | `cyan` (#26c6da) | Policy design, balance sheets, anchoring |
| Part III: Monetary Doctrines & Histories | Ch. 11–15 | `yellow` (#f3df31) | Monetary operations, episodes, philosophy |
| Part IV: Money, Interest Rates, Regimes | Ch. 16–21 | `green` (#4caf50) | NK models, monetarism, zero bound, COVID |
| Part V: Past, Present, and Future | Ch. 22–25 | `magenta` (#ab47bc) | Equivalence, testing, outlook |

---

## Data Pipeline

The equation catalog is already extracted:
- `equations/` — 26 chapter markdown files with decoded LaTeX
- `equations/00_MASTER_INDEX.md` — 908 equations, 199 tagged
- `decode_results/` — raw JSON from vision decoding
- `equations/compile_equations.py` — compiles to `equations.json` for the app

Build step: `python equations/compile_equations.py` → `src/data/equations.json`

---

## Key Equations to Feature Inline

### The Core Identity (Ch. 1–2)
$$\frac{B_{t-1}}{P_t} = E_t \sum_{j=0}^{\infty} \beta^j s_{t+j}$$

### Linearized Debt Dynamics (Ch. 3)
$$\hat{v}_t = E_t \sum_{j=1}^{\infty} \rho^j (r_{n,t+j} - \pi_{t+j} - g_{t+j} + \tilde{s}_{t+j})$$

### NK Phillips Curve + FTPL (Ch. 5)
$$\pi_t = \beta E_t \pi_{t+1} + \kappa x_t$$
$$x_t = E_t x_{t+1} - \sigma(i_t - E_t \pi_{t+1} - r^n_t)$$

### Seigniorage Laffer Curve (Ch. 19)
$$\text{seigniorage} = \frac{\mu}{1+\mu} \cdot m(\mu)$$

### Present-Value Laffer Curve (Ch. 6)
$$\frac{B_{t-1}}{P_t} \leq E_t \sum_{j=0}^{\infty} \beta^j s^{\max}_{t+j}$$

---

## Implementation Order

### Phase 1: Scaffold & Core Components
1. Vite + Vue 3 + TypeScript project setup
2. Port shared components from recursive-macro-viz (EquationCard, SliderControl, StepAnimator, EquationDrawer, ChartSVG, PhasePortrait)
3. Theme file with FTPL chapter metadata and part colors
4. Router with all 27 routes
5. App shell with collapsible sidebar
6. Compile equations.json from decoded catalog

### Phase 2: Part I — The Fiscal Theory (Flagship chapters)
7. Ch00 Introduction — Book Map + identity explorer
8. Ch01 Two-Period Model — P = B/s explorer
9. Ch02 Intertemporal — present-value identity, equilibrium formation
10. Ch03 Generality — long-term debt, continuous-time ODE
11. Ch04 Debt & Deficits — U.S. data explorer, inflation decomposition
12. Ch05 Sticky Prices — NK-FTPL IRFs (most complex chapter, ~213 equations)
13. Ch06 Fiscal Constraints — Laffer curve, r < g explorer
14. Ch07 Long-Term Debt — maturity structure, QE animation

### Phase 3: Parts II–III — Policy & History
15. Ch08–Ch10 — regime comparison, rules, balance sheets
16. Ch11–Ch15 — monetary operations, episodes dashboard, philosophy

### Phase 4: Parts IV–V — Models & Evidence
17. Ch16–Ch18 — NK equilibrium selection, sticky price comparison
18. Ch19–Ch21 — monetarism, zero bound, COVID inflation
19. Ch22–Ch25 — observational equivalence, tests, future

### Phase 5: Polish
20. Cross-chapter linking and prerequisite highlighting
21. Mobile responsive layout
22. Performance optimization (lazy loading, web workers)
23. Final equation audit against catalog
