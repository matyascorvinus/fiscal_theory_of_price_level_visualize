<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import StepAnimator from '../components/StepAnimator.vue'
import { useAnimation } from '../composables/useAnimation'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const accentColor = getPartColor(5)

// ─── Viz 1: NK-FTPL Impulse Responses ────────────────────────────────────────

const svg1Ref = ref<SVGSVGElement>()
const kappa = ref(0.1)      // slope of Phillips curve
const sigma = ref(1.0)      // IS elasticity
const beta = ref(0.99)      // discount factor
// Passive money (φ_π < 1) is required for a bounded fiscal-theory equilibrium in this
// model; Cochrane (2023, §5.5.3) uses θ_iπ = 0.8 "to easily generate a stationary
// passive-money model". With φ_π ≥ 1 both NK roots are unstable and no bounded
// response to a surplus shock exists.
const phiPi = ref(0.8)      // Taylor coefficient (passive: < 1)
const rho = ref(0.7)        // persistence of surplus shock

const PERIODS = 20

/**
 * Exact IRFs to an AR(1) surplus shock s̃_t = ρ^t (hitting at t = 0) in the
 * sticky-price fiscal-theory model of Cochrane (2023, §5.1.2), one-period debt:
 *   x_t = E_t x_{t+1} − σ(i_t − E_t π_{t+1})     (IS, book 5.1)
 *   π_t = β E_t π_{t+1} + κ x_t                  (NKPC, book 5.2)
 *   i_t = φ_π π_t                                (Taylor rule, deviations)
 *   β v_{t+1} = v_t + i_t − π_{t+1} − s̃_{t+1}    (linearized debt flow, ρ_book = β)
 *
 * After the shock the path is deterministic. With φ_π < 1 there is exactly one
 * stable root λ ∈ (0,1) of βλ² − (1+β+σκ)λ + (1+σκφ_π) = 0, so
 *   π_t = π_0 λ^t,  x_t = (1 − βλ) π_t / κ.
 * The fiscal valuation equation (debt flow solved forward, v_{−1} = 0) pins π_0:
 *   π_0 = −ε_Σ + Σ_{j≥1} β^j (i_{j−1} − π_j)  ⇒  π_0 = −ε_Σ (1 − βλ)/(1 − βφ_π),
 * with ε_Σ = Σ_j β^j ρ^j = 1/(1 − βρ). (Check: φ_π = 0, κ = 0.25, σ = 1, ρ = 0
 * gives |π_0| ≈ 0.39, the "0.4%" impact response of book Fig. 5.3.)
 */
function computeIRFs(κ: number, σ: number, β: number, φπ: number, ρ: number) {
  const a = 1 + β + σ * κ
  const disc = a * a - 4 * β * (1 + σ * κ * φπ)
  const lam = disc >= 0 ? (a - Math.sqrt(disc)) / (2 * β) : NaN
  const periods = Array.from({ length: PERIODS }, (_, t) => t)
  const s = periods.map(t => Math.pow(ρ, t))
  if (!isFinite(lam) || lam >= 1 || φπ * β >= 1) {
    const zeros = periods.map(() => 0)
    return { lam: NaN, pi: zeros, x: zeros, i: zeros, r: zeros, s, b: zeros }
  }

  const epsSigma = 1 / (1 - β * ρ)
  const p0 = -epsSigma * (1 - β * lam) / (1 - β * φπ)

  const pi = periods.map(t => p0 * Math.pow(lam, t))
  const x = pi.map(p => (1 - β * lam) * p / κ)
  const i = pi.map(p => φπ * p)
  const r = pi.map(p => (φπ - lam) * p)          // ex-ante real rate i_t − E_t π_{t+1}
  // Real value of debt (end of period) from the linearized flow condition, v_{−1} = 0
  const b: number[] = [(-pi[0] - s[0]) / β]
  for (let t = 0; t < PERIODS - 1; t++) {
    b.push((b[t] + i[t] - pi[t + 1] - s[t + 1]) / β)
  }
  return { lam, pi, x, i, r, s, b }
}

const irfs = computed(() => computeIRFs(kappa.value, sigma.value, beta.value, phiPi.value, rho.value))

const panelLabels = [
  { key: 'pi', label: 'Inflation π', unit: '%' },
  { key: 'x',  label: 'Output gap x', unit: '%' },
  { key: 'i',  label: 'Nominal rate i', unit: '%' },
  { key: 'r',  label: 'Real rate i − Eπ', unit: '%' },
  { key: 's',  label: 'Surplus s̃', unit: '' },
  { key: 'b',  label: 'Real debt value v', unit: '' },
] as const

function drawIRFs() {
  const el = svg1Ref.value
  if (!el) return

  const irfData = irfs.value
  // Three panels per row on wide screens; two on narrow ones so tick labels stay legible
  const narrow = (el.parentElement?.clientWidth ?? 800) < 640
  const COLS = narrow ? 2 : 3, ROWS = narrow ? 3 : 2
  const PW = 200, PH = 130
  const PM = { top: 28, right: 16, bottom: 32, left: 40 }
  const GAP = 20
  const W = COLS * PW + (COLS - 1) * GAP + 24
  const H = ROWS * PH + (ROWS - 1) * GAP + 16

  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el)
    .attr('viewBox', `0 0 ${W} ${H}`)
    .attr('preserveAspectRatio', 'xMidYMid meet')


  panelLabels.forEach(({ key, label }, idx) => {
    const col = idx % COLS
    const row = Math.floor(idx / COLS)
    const tx = col * (PW + GAP) + 12
    const ty = row * (PH + GAP)

    const vals = irfData[key]
    const g = svg.append('g').attr('transform', `translate(${tx},${ty})`)

    const iW = PW - PM.left - PM.right
    const iH = PH - PM.top - PM.bottom

    // Panel background
    g.append('rect').attr('width', PW).attr('height', PH)
      .attr('fill', '#1c1e2a').attr('rx', 6)
      .attr('stroke', '#2a2d3e').attr('stroke-width', 1)

    const innerG = g.append('g').attr('transform', `translate(${PM.left},${PM.top})`)

    const xScale = d3.scaleLinear().domain([0, PERIODS - 1]).range([0, iW])
    // Impulse responses are read against zero, so the domain always includes 0
    // (this also keeps the shaded area, filled to y = 0, inside the panel).
    const lo = Math.min(0, d3.min(vals) ?? 0)
    const hi = Math.max(0, d3.max(vals) ?? 0)
    const span = hi - lo
    const yPad = span > 1e-9 ? span * 0.12 : 0.1
    const yScale = d3.scaleLinear().domain([lo - (lo < 0 ? yPad : 0), hi + (hi > 0 ? yPad : 0)])
      .range([iH, 0]).nice(3)
    const [yLo, yHi] = yScale.domain()

    // Grid
    innerG.append('g')
      .call(d3.axisLeft(yScale).ticks(3).tickSize(-iW).tickFormat(() => ''))
      .selectAll('line').attr('stroke', '#2a2d3e').attr('stroke-dasharray', '2,2')
    innerG.select('.domain').remove()

    // Zero line
    if (yLo < 0 && yHi > 0) {
      innerG.append('line').attr('x1', 0).attr('x2', iW)
        .attr('y1', yScale(0)).attr('y2', yScale(0))
        .attr('stroke', '#4a4d5e').attr('stroke-width', 1)
    }

    // Shaded area
    const area = d3.area<number>()
      .x((_, t) => xScale(t))
      .y0(yScale(0))
      .y1(d => yScale(d))
      .curve(d3.curveCatmullRom)

    innerG.append('path').datum(vals)
      .attr('fill', accentColor).attr('opacity', 0.15)
      .attr('d', area)

    // Line
    const line = d3.line<number>()
      .x((_, t) => xScale(t))
      .y(d => yScale(d))
      .curve(d3.curveCatmullRom)

    innerG.append('path').datum(vals)
      .attr('fill', 'none').attr('stroke', accentColor).attr('stroke-width', 2)
      .attr('d', line)

    // Dots
    innerG.selectAll('circle').data(vals).join('circle')
      .attr('cx', (_, t) => xScale(t))
      .attr('cy', d => yScale(d))
      .attr('r', 2).attr('fill', accentColor)

    // Axes
    innerG.append('g').attr('transform', `translate(0,${iH})`)
      .call(d3.axisBottom(xScale).ticks(4).tickFormat(d3.format('d')))
      .selectAll('text').attr('fill', '#6b6774').attr('font-size', '9px')

    innerG.append('g')
      // Precision follows the tick step (a fixed '.1f' printed 0.1 / 0.1 / 0.1 on small ranges)
      .call(d3.axisLeft(yScale).ticks(3).tickFormat(yScale.tickFormat(3)))
      .selectAll('text').attr('fill', '#6b6774').attr('font-size', '9px')

    // Panel title
    g.append('text').attr('x', PW / 2).attr('y', 16)
      .attr('text-anchor', 'middle').attr('fill', '#e8e6e3').attr('font-size', '11px').attr('font-weight', '600')
      .text(label)
  })
}

// ─── Viz 2: Surplus Shock Propagation (Step Animator) ────────────────────────

const svg2Ref = ref<SVGSVGElement>()
const currentStep = ref(0)
const animPlaying = ref(false)
const { playing: _animPlaying } = useAnimation(() => {})

interface PropagationStep {
  title: string
  desc: string
  equation: string
  values: { pi: number; x: number; i: number; s: number; b: number }
}

// Step values are read off the solved model above (impact responses at t = 0,
// and the t = PERIODS−1 values for the final step), so the bars always agree with
// the IRF panel. A positive surplus shock is disinflationary in the fiscal theory.
const STEPS = computed<PropagationStep[]>(() => {
  const d = irfs.value
  const T = PERIODS - 1
  const lamTxt = isFinite(d.lam) ? d.lam.toFixed(2) : '—'
  return [
    {
      title: '1. Fiscal Surplus Shock',
      desc: `An unexpected, persistent rise in primary surpluses, s̃_t = ρ^t. Its present value is ε_Σ = 1/(1 − βρ) = ${(1 / (1 - beta.value * rho.value)).toFixed(2)}.`,
      equation: '\\tilde{s}_t = \\rho\\, \\tilde{s}_{t-1} + \\varepsilon_t^s, \\quad \\varepsilon_0^s = 1 > 0',
      values: { pi: 0, x: 0, i: 0, s: d.s[0], b: 0 },
    },
    {
      title: '2. Fiscal Revaluation: Prices Fall',
      desc: 'The present value of surpluses rises while nominal debt B_{t−1} is given, so the real value B_{t−1}/P_t must rise: the price level falls. With sticky prices only part of the adjustment comes on impact\; the rest comes from deflation spread over time and from higher real returns on the debt.',
      equation: '\\frac{B_{t-1}}{P_t} = E_t \\sum_{j \\geq 0} \\beta^j s_{t+j} \\uparrow \\;\\Rightarrow\\; P_t \\downarrow,\\ \\pi_0 < 0',
      values: { pi: d.pi[0], x: 0, i: 0, s: d.s[0], b: d.b[0] },
    },
    {
      title: '3. Phillips Curve: Output Falls',
      desc: 'Inflation is below expected future inflation (deflation is dying out), and the forward-looking Phillips curve then requires a negative output gap.',
      equation: '\\pi_t = \\beta E_t \\pi_{t+1} + \\kappa x_t \\;\\Rightarrow\\; x_t = \\frac{1-\\beta\\lambda}{\\kappa}\\,\\pi_t < 0',
      values: { pi: d.pi[0], x: d.x[0], i: 0, s: d.s[0], b: d.b[0] },
    },
    {
      title: '4. Monetary Policy Reaction',
      desc: 'The central bank follows a passive interest-rate rule, i_t = θ_iπ π_t with θ_iπ < 1: lower inflation means a lower nominal rate, by less than one-for-one.',
      equation: 'i_t = \\theta_{i\\pi} \\pi_t \\;\\Rightarrow\\; i_t \\downarrow',
      values: { pi: d.pi[0], x: d.x[0], i: d.i[0], s: d.s[0], b: d.b[0] },
    },
    {
      title: '5. Gradual Return',
      desc: `Inflation, output and the interest rate decay at the stable root λ = ${lamTxt}\; the surplus decays at ρ. The shock is transitory, so all variables, including the real value of debt, return to steady state. Bars show t = ${T}.`,
      equation: '\\pi_t = \\pi_0 \\lambda^t \\to 0, \\; x_t \\to 0, \\; v_t \\to 0',
      values: { pi: d.pi[T], x: d.x[T], i: d.i[T], s: d.s[T], b: d.b[T] },
    },
  ]
})

const step = computed(() => STEPS.value[currentStep.value])

let stepTimer: ReturnType<typeof setInterval> | null = null

function startAnim() {
  animPlaying.value = true
  stepTimer = setInterval(() => {
    if (currentStep.value < STEPS.value.length - 1) {
      currentStep.value++
    } else {
      stopAnim()
    }
  }, 1800)
}

function stopAnim() {
  animPlaying.value = false
  if (stepTimer) clearInterval(stepTimer)
  stepTimer = null
}

function resetAnim() {
  stopAnim()
  currentStep.value = 0
}

function manualStep() {
  if (currentStep.value < STEPS.value.length - 1) currentStep.value++
}

watch(animPlaying, v => { v ? startAnim() : stopAnim() })

function drawPropagation() {
  const el = svg2Ref.value
  if (!el) return

  // Match the viewBox to the container (within limits) so text is not shrunk on narrow screens
  const W = Math.max(420, Math.min(680, el.parentElement?.clientWidth ?? 680)), H = 260
  const M = { top: 20, right: 20, bottom: 40, left: 50 }
  const iW = W - M.left - M.right
  const iH = H - M.top - M.bottom

  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el).attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet')
  const g = svg.append('g').attr('transform', `translate(${M.left},${M.top})`)

  const vars = ['s', 'b', 'pi', 'x', 'i'] as const
  const varLabels = { s: 'Surplus', b: 'Real debt v', pi: 'Inflation', x: 'Output gap', i: 'Nom. rate' }
  const varColors = { s: '#4caf50', b: '#26c6da', pi: accentColor, x: '#f3df31', i: '#ab47bc' }

  const currentVals = step.value.values as Record<string, number>
  const xScale = d3.scaleBand().domain(vars).range([0, iW]).padding(0.3)
  let maxAbs = 1e-6
  for (const st of STEPS.value) {
    for (const v of vars) maxAbs = Math.max(maxAbs, Math.abs(st.values[v]))
  }
  const yScale = d3.scaleLinear().domain([-1.3 * maxAbs, 1.3 * maxAbs]).range([iH, 0])

  // Zero line
  g.append('line').attr('x1', 0).attr('x2', iW)
    .attr('y1', yScale(0)).attr('y2', yScale(0))
    .attr('stroke', '#4a4d5e').attr('stroke-width', 1.5)

  // Bars
  vars.forEach(v => {
    const val = currentVals[v] ?? 0
    const bx = xScale(v)!
    const bw = xScale.bandwidth()
    const by = val >= 0 ? yScale(val) : yScale(0)
    const bh = Math.abs(yScale(val) - yScale(0))

    g.append('rect')
      .attr('x', bx).attr('y', by)
      .attr('width', bw).attr('height', Math.max(bh, 1))
      .attr('fill', varColors[v]).attr('rx', 4)
      .attr('opacity', 0.85)
      .attr('filter', val !== 0 ? 'url(#glow)' : '')

    g.append('text')
      // label just above a positive bar, just below the bottom of a negative bar
      .attr('x', bx + bw / 2).attr('y', val >= 0 ? yScale(val) - 5 : yScale(val) + 14)
      .attr('text-anchor', 'middle').attr('fill', varColors[v])
      .attr('font-size', '11px').attr('font-weight', '600')
      .text(val.toFixed(2))
  })

  // Glow filter
  const defs = svg.append('defs')
  const filter = defs.append('filter').attr('id', 'glow')
  filter.append('feGaussianBlur').attr('stdDeviation', '3').attr('result', 'blur')
  const feMerge = filter.append('feMerge')
  feMerge.append('feMergeNode').attr('in', 'blur')
  feMerge.append('feMergeNode').attr('in', 'SourceGraphic')

  // Axes
  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(xScale).tickFormat(v => varLabels[v as keyof typeof varLabels]))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  g.append('g')
    .call(d3.axisLeft(yScale).ticks(5).tickFormat(yScale.tickFormat(5)))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  g.append('text')
    .attr('transform', `translate(${-38},${iH / 2}) rotate(-90)`)
    .attr('text-anchor', 'middle').attr('fill', '#6b6774').attr('font-size', '10px')
    .text('deviation from steady state')
}

watch([kappa, sigma, beta, phiPi, rho], () => { drawIRFs(); drawPropagation() })
watch(currentStep, drawPropagation)
onMounted(() => { drawIRFs(); drawPropagation() })

let ro: ResizeObserver | null = null
onMounted(() => {
  ro = new ResizeObserver(() => { drawIRFs(); drawPropagation() })
  if (svg1Ref.value?.parentElement) ro.observe(svg1Ref.value.parentElement)
})
onUnmounted(() => { ro?.disconnect(); stopAnim() })
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <div class="chapter-number" :style="{ color: accentColor }">Chapter 5</div>
      <h1 class="chapter-title">Sticky Price Models</h1>
      <p class="chapter-subtitle">
        The New Keynesian model with fiscal theory (NK-FTPL) combines the New Keynesian
        Phillips curve, the IS equation, a Taylor rule, and the government's intertemporal
        budget constraint. The model here uses a passive interest-rate rule (θ<sub>iπ</sub> &lt; 1),
        and inflation is determined by fiscal news; Cochrane later reinterprets θ<sub>iπ</sub> &gt; 1
        as an equilibrium-selection device (Chapter 16).
      </p>
      <ChapterKeyIntuitions :items="[
        'NK-FTPL combines the Phillips curve, IS equation, Taylor rule, and government valuation equation into a complete, fully-determined system — fiscal and monetary policy jointly set P.',
        'A fiscal shock (surprise change in the present value of surpluses) moves inflation even with no change in monetary policy — but with sticky prices the response is drawn out over time rather than a one-period price-level jump, and part of the revaluation comes through lower real returns on the debt.',
        'Long-term debt slows the inflation response: fiscal surprises hit bond prices first, with inflation passing through gradually over the bond maturity horizon.',
        'FTPL provides unique equilibrium selection in the NK model — even when the interest-rate rule alone (θ_iπ < 1) would leave the model indeterminate.',
      ]" />
    </header>

    <!-- Viz 1: IRF Panel -->
    <section class="viz-section">
      <h2>NK-FTPL Impulse Responses to a Surplus Shock</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          A positive fiscal surplus shock (ε<sup>s</sup> = 1) propagates through the NK-FTPL system.
          The surplus decays at rate ρ; inflation, output and interest rates decay at the stable
          root λ of the NK system, with impact π<sub>0</sub> pinned by the debt valuation equation.
          A positive surplus shock is disinflationary. Monetary policy must be passive
          (θ<sub>iπ</sub> &lt; 1) for a bounded fiscal-theory solution in this model.
        </span>
      </p>
      <VizEquation label="Model simulated below" :latex="'\\begin{aligned} x_t &= E_t x_{t+1} - \\sigma\\,(i_t - E_t \\pi_{t+1}) && \\text{IS curve (5.1)} \\\\ \\pi_t &= \\beta\\, E_t \\pi_{t+1} + \\kappa\\, x_t && \\text{Phillips curve (5.2)} \\\\ i_t &= \\theta_{i\\pi}\\, \\pi_t && \\text{interest-rate rule} \\\\ \\beta\\, v_{t+1} &= v_t + i_t - \\pi_{t+1} - \\tilde s_{t+1} && \\text{debt flow (linearized, } v_{-1}=0) \\\\ \\tilde s_t &= \\rho\\, \\tilde s_{t-1} + \\varepsilon_{s,t}, \\;\\; \\varepsilon_{s,0} = 1 && \\text{surplus shock} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="kappa" :min="0.01" :max="0.5" :step="0.01"
            label="$\kappa$ (Phillips slope)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="sigma" :min="0.5" :max="2" :step="0.05"
            label="$\sigma$ (IS elasticity)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="beta" :min="0.95" :max="0.999" :step="0.001"
            label="$\beta$ (discount factor)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="phiPi" :min="0" :max="0.95" :step="0.05"
            label="$\theta_{i\pi}$ (interest-rate rule)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="rho" :min="0" :max="0.99" :step="0.01"
            label="$\rho$ (surplus persistence)" style="flex:1; min-width:150px;" />
        </div>
        <ParamHints :items="[
          { sym: '\\kappa', name: 'Phillips-curve slope', eq: '\\pi_t = \\beta E_t\\pi_{t+1} + \\kappa x_t',
            text: 'How strongly inflation responds to the output gap. Higher $\\kappa$ means more flexible prices: the stable root $\\lambda$ falls toward $\\theta_{i\\pi}$, so the deflation is larger on impact but dies out faster, and output moves less per unit of inflation.' },
          { sym: '\\sigma', name: 'IS elasticity', eq: 'x_t = E_t x_{t+1} - \\sigma(i_t - E_t\\pi_{t+1})',
            text: 'How much demand responds to the real interest rate $i_t - E_t\\pi_{t+1}$. In this model $\\sigma$ and $\\kappa$ enter only as the product $\\sigma\\kappa$, so raising $\\sigma$ works like raising $\\kappa$: a sharper, shorter disinflation.' },
          { sym: '\\beta', name: 'Discount factor', eq: '\\beta v_{t+1} = v_t + i_t - \\pi_{t+1} - \\tilde s_{t+1}',
            text: 'Discounts expected inflation in the Phillips curve and future surpluses in the debt flow (the book linearizes around $\\rho = \\beta$). Higher $\\beta$ raises the present value $1/(1-\\beta\\rho)$ of the surplus shock but also slows the decay; over this narrow range the panels change only slightly.' },
          { sym: '\\theta_{i\\pi}', name: 'Interest-rate rule (passive)', eq: 'i_t = \\theta_{i\\pi}\\,\\pi_t',
            text: 'How much the central bank moves the nominal rate with inflation (Taylor-type rule; Cochrane writes $\\theta_{i\\pi}$), so the nominal-rate panel is $\\theta_{i\\pi}$ times the inflation panel. Higher $\\theta_{i\\pi}$ makes the disinflation deeper and more persistent ($\\lambda \\to 1$). At $\\theta_{i\\pi} \\ge 1$ this model has no bounded fiscal-theory equilibrium, so the slider stops at 0.95; Chapter 16 takes up active rules.' },
          { sym: '\\rho', name: 'Surplus persistence', eq: '\\tilde s_t = \\rho\\,\\tilde s_{t-1} + \\varepsilon_{s,t}',
            text: 'How slowly the surplus shock decays. Higher $\\rho$ raises the present value of the extra surpluses, so inflation, output and the interest rates scale up in proportion; they decay at $\\lambda$, not $\\rho$, so their shapes stay the same.' },
        ]" />
        <div class="viz-chart">
          <svg ref="svg1Ref" style="width:100%; height:auto;"></svg>
        </div>
        <div style="padding:8px 0; font-size:0.78rem; color:var(--text-tertiary); text-align:center;">
          Horizontal axis: quarters. Vertical: deviation from steady state (normalised to unit shock).
        </div>
      </div>
    </section>

    <!-- Viz 2: Step Animator -->
    <section class="viz-section">
      <h2>Surplus Shock Propagation — Step by Step</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          Walk through how a fiscal surplus shock travels through the NK-FTPL model,
          from the initial balance-sheet revaluation to the new equilibrium.
        </span>
      </p>
      <VizEquation :latex="'\\tilde s_t = \\rho\\, \\tilde s_{t-1} + \\varepsilon_{s,t}'" label="Surplus Process" />

      <div class="viz-container">
        <!-- Step progress indicator -->
        <div style="display:flex; gap:8px; margin-bottom:20px; padding:0 4px;">
          <button
            v-for="(_s, i) in STEPS" :key="i"
            @click="currentStep = i; stopAnim()"
            style="flex:1; padding:8px 4px; border-radius:6px; border:1px solid; font-size:0.75rem; font-weight:600; cursor:pointer; transition:all 0.2s;"
            :style="{
              background: i === currentStep ? accentColor : 'var(--surface)',
              borderColor: i === currentStep ? accentColor : 'var(--border)',
              color: i === currentStep ? 'white' : 'var(--text-secondary)',
            }"
          >Step {{ i + 1 }}</button>
        </div>

        <!-- Step description -->
        <div style="background:var(--bg); border-radius:8px; padding:16px; margin-bottom:16px; border-left:3px solid;"
          :style="{ borderColor: accentColor }">
          <div style="font-size:0.95rem; font-weight:700; color:var(--text-primary); margin-bottom:6px;">
            {{ step.title }}
          </div>
          <div style="font-size:0.875rem; color:var(--text-secondary); line-height:1.6;">
            {{ step.desc }}
          </div>
        </div>

        <!-- Equation for this step -->
        <EquationCard :latex="step.equation" :highlighted="true" />

        <!-- Bar chart -->
        <div class="viz-chart" style="margin-top:16px;">
          <svg ref="svg2Ref" style="width:100%; height:auto;"></svg>
        </div>

        <!-- Controls -->
        <div style="display:flex; align-items:center; gap:16px; margin-top:16px; padding-top:12px; border-top:1px solid var(--border);">
          <StepAnimator
            :playing="animPlaying"
            @update:playing="animPlaying = $event"
            @step="manualStep"
            @reset="resetAnim"
          />
          <span style="font-size:0.8rem; color:var(--text-tertiary);">
            Step {{ currentStep + 1 }} of {{ STEPS.length }}
          </span>
        </div>
      </div>
    </section>

    <!-- Key Equations -->
    <section class="key-equations">
      <h3>Key Equations</h3>
      <EquationCard
        :latex="'\\pi_t = \\beta \\, E_t \\pi_{t+1} + \\kappa x_t'"
        tag="5.2"
        description="New Keynesian Phillips Curve: current inflation equals discounted expected future inflation plus κ times the output gap."
        :highlighted="true"
        purpose="The New Keynesian Phillips Curve relates current inflation to expected future inflation and real activity, providing the supply side of the NK-FTPL model."
        intuition="Firms set prices based on marginal costs, which are tied to the output gap. When the output gap is positive (economy overheating), firms raise prices, generating inflation. But firms also look forward -- expected future inflation feeds into today's pricing decisions because of staggered price setting (Calvo contracts). The slope kappa measures how responsive inflation is to real activity."
        notation="pi_t — inflation rate; beta — discount factor; E_t pi_{t+1} — expected future inflation; kappa — Phillips curve slope (price flexibility); x_t — output gap"
      />
      <EquationCard
        :latex="'x_t = E_t x_{t+1} - \\sigma \\left( i_t - E_t \\pi_{t+1} \\right)'"
        tag="5.1"
        description="Dynamic IS curve: output gap equals expected future output gap minus σ times the real interest rate."
        purpose="The forward-looking IS curve provides the demand side of the NK model: higher real interest rates reduce current output by inducing households to save rather than consume."
        intuition="Households smooth consumption over time. When the real interest rate (i minus expected inflation) is above its steady-state value, households postpone spending, reducing the output gap today. The parameter sigma governs the interest elasticity of demand. Because the equation is forward-looking, expected future output gaps also matter -- anticipated booms raise current demand."
        notation="x_t — output gap; E_t x_{t+1} — expected future output gap; sigma — intertemporal elasticity of substitution; i_t — nominal interest rate; E_t pi_{t+1} — expected inflation (all variables are deviations from steady state)"
      />
      <EquationCard
        :latex="'i_t = \\theta_{i\\pi} \\pi_t + u_{i,t}'"
        description="Interest-rate rule: the central bank sets the nominal rate in response to inflation."
        purpose="Specifies the central bank's interest rate rule, closing the NK model by linking monetary policy to macroeconomic conditions."
        intuition="The central bank raises the nominal rate when inflation rises. The simulation uses a passive rule, phi_pi < 1 (rates move less than one-for-one with inflation), which keeps the model stationary; the fiscal valuation equation then pins down unexpected inflation. The rule shapes the dynamics after a fiscal shock but does not by itself determine the equilibrium. Cochrane later reinterprets phi_pi > 1 as an equilibrium-selection device (Chapter 16)."
        notation="i_t — nominal interest rate set by the central bank; r* — steady-state real interest rate; phi_pi — rule coefficient on inflation (passive: phi_pi < 1); pi_t — inflation"
      />
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        description="FTPL valuation equation: with a passive interest-rate rule (θ_iπ < 1), it selects the unique price level consistent with government solvency."
        purpose="Provides the fiscal anchor that selects a unique equilibrium in the sticky-price model: with a passive rule, inflation is determined by fiscal news through the government valuation equation."
        intuition="With an active rule the NK model has one bounded equilibrium but many explosive ones; standard NK rules those out by assumption, while the fiscal theory selects the equilibrium via the valuation equation. Here the rule is passive (phi_pi < 1), and the initial price level P_t is determined by fiscal fundamentals; the NK equations then govern dynamics around that fiscally determined starting point. Cochrane later reinterprets phi_pi > 1 via equilibrium selection (Chapter 16)."
        notation="B_{t-1} — nominal government debt; P_t — price level; E_t — expectations operator; beta — discount factor; s_{t+j} — real primary surplus at t+j"
      />
    </section>

    <EquationDrawer :chapter="5" />
  </div>
</template>
