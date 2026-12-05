<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import * as d3 from 'd3'
import katex from 'katex'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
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
// Passive money (θ_iπ < 1) is required for a bounded fiscal-theory equilibrium in this
// model; Cochrane (2023, §5.5.3) uses θ_iπ = 0.8 "to easily generate a stationary
// passive-money model". With θ_iπ ≥ 1 both NK roots are unstable and no bounded
// response to a surplus shock exists.
const phiPi = ref(0.8)      // interest-rate-rule coefficient θ_iπ (passive: < 1)
const etaS = ref(0.7)       // persistence η_s of the surplus shock (book notation, cf. 5.70)

const PERIODS = 20

/**
 * Exact IRFs to an AR(1) surplus shock s̃_t = η_s^t (hitting at t = 0) in the
 * sticky-price fiscal-theory model of Cochrane (2023, §5.1.2), one-period debt:
 *   x_t = E_t x_{t+1} − σ(i_t − E_t π_{t+1})     (IS, book 5.1)
 *   π_t = β E_t π_{t+1} + κ x_t                  (NKPC, book 5.2)
 *   i_t = θ_iπ π_t                               (rule, book 5.53 with θ_ix = u_i = 0)
 *   β v_{t+1} = v_t + i_t − π_{t+1} − s̃_{t+1}    (debt flow, book 5.16 with ρ = β)
 *
 * After the shock the path is deterministic. With θ_iπ < 1 there is exactly one
 * stable root λ ∈ (θ_iπ, 1) of βλ² − (1+β+σκ)λ + (1+σκθ_iπ) = 0, so
 *   π_t = π_0 λ^t,  x_t = (1 − βλ) π_t / κ.
 * The fiscal valuation equation (debt flow solved forward, v_{−1} = i_{−1} = 0)
 * pins π_0 (book 5.13 with ρ = β):
 *   π_0 = −ε_Σ + Σ_{j≥1} β^j (i_{j−1} − π_j)  ⇒  π_0 = −ε_Σ (1 − βλ)/(1 − βθ_iπ),
 * with ε_Σ = Σ_j β^j η_s^j = 1/(1 − βη_s). (Check: θ_iπ = 0, κ = 0.25, σ = 1,
 * η_s = 0, β = 1/1.01 gives |π_0| ≈ 0.39, the "0.4%" impact response of book Fig. 5.3.)
 */
function computeIRFs(κ: number, σ: number, β: number, φπ: number, η: number) {
  const a = 1 + β + σ * κ
  const disc = a * a - 4 * β * (1 + σ * κ * φπ)
  const lam = disc >= 0 ? (a - Math.sqrt(disc)) / (2 * β) : NaN
  const periods = Array.from({ length: PERIODS }, (_, t) => t)
  const s = periods.map(t => Math.pow(η, t))
  if (!isFinite(lam) || lam >= 1 || φπ * β >= 1) {
    const zeros = periods.map(() => 0)
    return { lam: NaN, pi: zeros, x: zeros, i: zeros, r: zeros, s, b: zeros }
  }

  const epsSigma = 1 / (1 - β * η)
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

const irfs = computed(() => computeIRFs(kappa.value, sigma.value, beta.value, phiPi.value, etaS.value))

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
  desc: string        // prose; inline math between $...$
  eqLabel: string
  equation: string
  values: { pi: number; x: number; i: number; s: number; b: number }
}

// Prose with $...$ segments → HTML (step descriptions)
const esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
function proseHtml(t: string) {
  return t.split(/(\$[^$]+\$)/g)
    .map(part => part.length > 2 && part.startsWith('$') && part.endsWith('$')
      ? katex.renderToString(part.slice(1, -1), { throwOnError: false, displayMode: false })
      : esc(part))
    .join('')
}

// Step values are read off the solved model above (impact responses at t = 0,
// and the t = PERIODS−1 values for the final step), so the bars always agree with
// the IRF panel. Steps 1–4 unpack one simultaneous t = 0 equilibrium; they are not
// separate periods. A positive surplus shock is disinflationary in the fiscal theory.
const STEPS = computed<PropagationStep[]>(() => {
  const d = irfs.value
  const T = PERIODS - 1
  const f2 = (v: number) => (isFinite(v) ? v.toFixed(2) : '—')
  const epsSig = 1 / (1 - beta.value * etaS.value)
  return [
    {
      title: '1. Fiscal Surplus Shock',
      desc: `An unexpected, persistent rise in primary surpluses: $\\varepsilon_{s,0} = 1$, then $\\tilde s_t = \\eta_s^t$. Its present value is $\\varepsilon_\\Sigma = 1/(1 - \\beta\\eta_s) = ${f2(epsSig)}$.`,
      eqLabel: 'Surplus process (AR(1), as 5.70)',
      equation: '\\tilde{s}_t = \\eta_s\\, \\tilde{s}_{t-1} + \\varepsilon_{s,t}, \\quad \\varepsilon_{s,0} = 1 \\;\\Rightarrow\\; \\varepsilon_\\Sigma = \\sum_{j \\ge 0} \\beta^j \\eta_s^j = \\frac{1}{1 - \\beta\\eta_s}',
      values: { pi: 0, x: 0, i: 0, s: d.s[0], b: 0 },
    },
    {
      title: '2. Fiscal Revaluation: Prices Fall',
      desc: `Nominal debt $B_{-1}$ is given, so higher surpluses must raise its real value: the price level falls, $\\pi_0 = ${f2(d.pi[0])}$. With sticky prices only part of $\\varepsilon_\\Sigma$ comes through on impact. Deflation continues, and each period the nominal rate falls by less than the next period's deflation ($i_{j-1} = \\theta_{i\\pi}\\pi_{j-1}$ vs. $\\pi_j = \\lambda\\pi_{j-1}$, with $\\theta_{i\\pi} < \\lambda$), so bondholders also earn positive real returns $i_{j-1} - \\pi_j$ later. The debt bar is end-of-period debt after the period-0 surplus, $\\beta v_0 = -\\pi_0 - \\tilde s_0$.`,
      eqLabel: 'Inflation identity (5.13) with ρ = β, at t = 0',
      equation: '\\pi_0 = -\\varepsilon_\\Sigma + \\sum_{j \\geq 1} \\beta^j \\left(i_{j-1} - \\pi_j\\right) = -\\varepsilon_\\Sigma\\, \\frac{1 - \\beta\\lambda}{1 - \\beta\\theta_{i\\pi}} < 0',
      values: { pi: d.pi[0], x: 0, i: 0, s: d.s[0], b: d.b[0] },
    },
    {
      title: '3. Phillips Curve: Output Falls',
      desc: 'Inflation is below expected future inflation ($\\pi_0 < E_0\\pi_1 = \\lambda\\pi_0$: the deflation is dying out), and the forward-looking Phillips curve then requires a negative output gap.',
      eqLabel: 'Phillips curve (5.2) along the decaying path',
      equation: '\\pi_t = \\beta E_t \\pi_{t+1} + \\kappa x_t \\;\\Rightarrow\\; x_t = \\frac{1-\\beta\\lambda}{\\kappa}\\,\\pi_t < 0',
      values: { pi: d.pi[0], x: d.x[0], i: 0, s: d.s[0], b: d.b[0] },
    },
    {
      title: '4. Monetary Policy Reaction',
      desc: 'The central bank follows a passive interest-rate rule, $i_t = \\theta_{i\\pi}\\pi_t$ with $\\theta_{i\\pi} < 1$: lower inflation means a lower nominal rate, by less than one-for-one.',
      eqLabel: 'Interest-rate rule (5.53), no output term, no monetary shock',
      equation: 'i_t = \\theta_{i\\pi} \\pi_t \\;\\Rightarrow\\; i_t \\downarrow',
      values: { pi: d.pi[0], x: d.x[0], i: d.i[0], s: d.s[0], b: d.b[0] },
    },
    {
      title: '5. Gradual Return',
      desc: `Inflation, output and the interest rate decay at the stable root $\\lambda = ${f2(d.lam)}$; the surplus decays at $\\eta_s$. The shock is transitory, so all variables, including the real value of debt, head back to steady state (slowly when $\\lambda$ is near 1). Bars show $t = ${T}$.`,
      eqLabel: 'Decay toward steady state',
      equation: '\\pi_t = \\pi_0 \\lambda^t \\to 0, \\; x_t \\to 0, \\; i_t \\to 0, \\; \\tilde s_t = \\eta_s^t \\to 0, \\; v_t \\to 0',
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

watch([kappa, sigma, beta, phiPi, etaS], () => { drawIRFs(); drawPropagation() })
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
        'NK-FTPL combines the Phillips curve, IS equation, interest-rate rule, and the government debt flow / valuation equation into a complete, fully determined system — fiscal and monetary policy jointly set the price level.',
        'A fiscal shock (surprise change in the present value of surpluses) moves inflation even with no change in monetary policy — but with sticky prices the response is drawn out over time rather than a one-period price-level jump, and part of the revaluation comes through lower real returns on the debt.',
        'Long-term debt changes the response to interest-rate rises: with sticky prices, a surprise permanent rate rise brings a drawn-out temporary disinflation and output decline before inflation rises (Fig. 5.4). It leaves the response to a fiscal shock unaltered when interest rates do not move.',
        'FTPL provides unique equilibrium selection in the NK model — even when the interest-rate rule alone (θ_iπ < 1) would leave the model indeterminate.',
      ]" />
    </header>

    <!-- Viz 1: IRF Panel -->
    <section class="viz-section">
      <h2>NK-FTPL Impulse Responses to a Surplus Shock</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          A positive fiscal surplus shock (ε<sub>s,0</sub> = 1) propagates through the NK-FTPL system.
          The surplus decays at rate η<sub>s</sub>; inflation, output and interest rates decay at the stable
          root λ of the NK system, with impact π<sub>0</sub> pinned by the debt valuation equation.
          A positive surplus shock is disinflationary. Monetary policy must be passive
          (θ<sub>iπ</sub> &lt; 1) for a bounded fiscal-theory solution in this model.
        </span>
      </p>
      <VizEquation label="NK-FTPL model simulated below" :latex="'\\begin{aligned} x_t &= E_t x_{t+1} - \\sigma\\,(i_t - E_t \\pi_{t+1}) && \\text{IS curve (5.1)} \\\\ \\pi_t &= \\beta\\, E_t \\pi_{t+1} + \\kappa\\, x_t && \\text{Phillips curve (5.2)} \\\\ i_t &= \\theta_{i\\pi}\\, \\pi_t && \\text{interest-rate rule (5.53), } \\theta_{ix} = 0 \\\\ \\beta\\, v_{t+1} &= v_t + i_t - \\pi_{t+1} - \\tilde s_{t+1} && \\text{debt flow (5.16), } \\rho = \\beta;\\ v_{-1} = i_{-1} = 0 \\\\ \\tilde s_t &= \\eta_s\\, \\tilde s_{t-1} + \\varepsilon_{s,t}, \\;\\; \\varepsilon_{s,0} = 1 && \\text{surplus shock (AR(1), as 5.70)} \\\\ \\pi_0 &= -\\varepsilon_\\Sigma + \\textstyle\\sum_{j \\ge 1} \\beta^j \\left(i_{j-1} - \\pi_j\\right), \\;\\; \\varepsilon_\\Sigma = \\textstyle\\sum_{j \\ge 0} \\beta^j \\tilde s_j = \\dfrac{1}{1-\\beta\\eta_s} && \\text{valuation (5.13): flow solved forward} \\end{aligned}'" />
      <VizEquation label="Its solution, plotted in the panels" :latex="'\\begin{aligned} 0 &= \\beta\\lambda^2 - (1+\\beta+\\sigma\\kappa)\\,\\lambda + 1 + \\sigma\\kappa\\,\\theta_{i\\pi}, \\;\\; \\lambda \\in (\\theta_{i\\pi}, 1) && \\text{stable root} \\\\ \\pi_t &= \\pi_0\\, \\lambda^t, \\quad x_t = \\dfrac{1-\\beta\\lambda}{\\kappa}\\, \\pi_t, && \\text{paths plotted} \\\\ i_t &= \\theta_{i\\pi}\\, \\pi_t, \\quad i_t - E_t\\pi_{t+1} = (\\theta_{i\\pi} - \\lambda)\\, \\pi_t && \\text{rates} \\\\ \\pi_0 &= -\\varepsilon_\\Sigma\\, \\dfrac{1-\\beta\\lambda}{1-\\beta\\theta_{i\\pi}} && \\text{impact, by (5.13)} \\end{aligned}'" />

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
          <SliderControl v-model="etaS" :min="0" :max="0.99" :step="0.01"
            label="$\eta_s$ (surplus persistence)" style="flex:1; min-width:150px;" />
        </div>
        <ParamHints :items="[
          { sym: '\\kappa', name: 'Phillips-curve slope', eq: '\\pi_t = \\beta E_t\\pi_{t+1} + \\kappa x_t',
            text: 'How strongly inflation responds to the output gap. Higher $\\kappa$ means more flexible prices: the stable root $\\lambda$ falls toward $\\theta_{i\\pi}$, so the deflation is larger on impact but dies out faster, and output moves less per unit of inflation.' },
          { sym: '\\sigma', name: 'IS elasticity', eq: 'x_t = E_t x_{t+1} - \\sigma(i_t - E_t\\pi_{t+1})',
            text: 'How much demand responds to the real interest rate $i_t - E_t\\pi_{t+1}$. In this model $\\sigma$ and $\\kappa$ enter only as the product $\\sigma\\kappa$, so raising $\\sigma$ works like raising $\\kappa$: a sharper, shorter disinflation.' },
          { sym: '\\beta', name: 'Discount factor', eq: '\\beta v_{t+1} = v_t + i_t - \\pi_{t+1} - \\tilde s_{t+1}',
            text: 'Discounts expected inflation in the Phillips curve and future surpluses in the debt flow (the book’s linearization constant $\\rho$ is set to $\\beta$). Higher $\\beta$ raises the present value $1/(1-\\beta\\eta_s)$ of the surplus shock and slightly lowers $\\lambda$; over this narrow range inflation barely changes and the output gap $x_t = (1-\\beta\\lambda)\\pi_t/\\kappa$ shrinks a little.' },
          { sym: '\\theta_{i\\pi}', name: 'Interest-rate rule (passive)', eq: 'i_t = \\theta_{i\\pi}\\,\\pi_t',
            text: 'How much the central bank moves the nominal rate with inflation (Taylor-type rule; Cochrane writes $\\theta_{i\\pi}$), so the nominal-rate panel is $\\theta_{i\\pi}$ times the inflation panel. Higher $\\theta_{i\\pi}$ makes the disinflation deeper and more persistent ($\\lambda \\to 1$). At $\\theta_{i\\pi} \\ge 1$ this model has no bounded fiscal-theory equilibrium, so the slider stops at 0.95; Chapter 16 takes up active rules.' },
          { sym: '\\eta_s', name: 'Surplus persistence', eq: '\\tilde s_t = \\eta_s\\,\\tilde s_{t-1} + \\varepsilon_{s,t}',
            text: 'How slowly the surplus shock decays (Cochrane writes $\\eta_s$). Higher $\\eta_s$ raises the present value of the extra surpluses, so inflation, output and the interest rates scale up in proportion; they decay at $\\lambda$, not $\\eta_s$, so their shapes stay the same.' },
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
          Walk through how a fiscal surplus shock travels through the NK-FTPL model above,
          from the initial revaluation of the debt to the return to steady state. Steps 1–4 unpack
          a single period-0 equilibrium in logical order (everything happens at once); step 5 jumps
          to t = 19. The bars are the solved model's values and follow the sliders above.
        </span>
      </p>
      <VizEquation label="Solution of the model above, plotted in the bars" :latex="'\\begin{aligned} \\pi_t &= \\pi_0\\, \\lambda^t, \\quad x_t = \\frac{1-\\beta\\lambda}{\\kappa}\\, \\pi_t, \\quad i_t = \\theta_{i\\pi}\\, \\pi_t && \\text{path; (5.2), rule} \\\\ 0 &= \\beta\\lambda^2 - (1+\\beta+\\sigma\\kappa)\\lambda + 1 + \\sigma\\kappa\\theta_{i\\pi} && \\text{stable root } \\lambda \\in (\\theta_{i\\pi}, 1) \\\\ \\pi_0 &= -\\varepsilon_\\Sigma\\, \\frac{1-\\beta\\lambda}{1-\\beta\\theta_{i\\pi}}, \\quad \\varepsilon_\\Sigma = \\frac{1}{1-\\beta\\eta_s} && \\text{valuation (5.13), } \\rho = \\beta \\\\ \\beta\\, v_t &= v_{t-1} + i_{t-1} - \\pi_t - \\tilde s_t, \\quad \\tilde s_t = \\eta_s^t && \\text{debt flow (5.16)} \\end{aligned}'" />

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
            <span v-html="proseHtml(step.desc)" />
          </div>
        </div>

        <!-- Equation for this step -->
        <EquationCard :latex="step.equation" :label="step.eqLabel" :highlighted="true" />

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
        :latex="'i_t = \\theta_{i\\pi} \\pi_t + \\theta_{ix} x_t + u_{i,t}'"
        tag="5.53"
        description="Interest-rate rule: the central bank sets the nominal rate in response to inflation and the output gap, plus a monetary-policy disturbance. The simulation above uses i_t = θ_iπ π_t (no output response, no monetary shock)."
        purpose="Specifies the central bank's interest rate rule, closing the NK model by linking monetary policy to macroeconomic conditions."
        intuition="The central bank raises the nominal rate when inflation rises. The simulation uses a passive rule, θ_iπ < 1 (rates move less than one-for-one with inflation), which keeps the model stationary; the fiscal valuation equation then pins down unexpected inflation. The rule shapes the dynamics after a fiscal shock but does not by itself determine the equilibrium. Cochrane later reinterprets θ_iπ > 1 as an equilibrium-selection device (Chapter 16)."
        notation="i_t — nominal interest rate set by the central bank; θ_iπ — rule coefficient on inflation (passive: θ_iπ < 1); θ_ix — rule coefficient on the output gap; u_i,t — monetary-policy disturbance; pi_t — inflation; x_t — output gap"
      />
      <EquationCard
        :latex="'\\Delta E_{t+1} \\pi_{t+1} = \\Delta E_{t+1} \\sum_{j=1}^{\\infty} \\rho^j \\left( i_{t+j} - \\pi_{t+1+j} \\right) - \\varepsilon_{\\Sigma,t+1}'"
        tag="5.13"
        description="Linearized fiscal valuation (unexpected-inflation identity): surprise inflation equals minus the news in the present value of surpluses, plus news about future real returns on the debt. It is the debt flow (5.16) solved forward; it pins the impact response π_0 in the charts above (with ρ = β)."
        purpose="Provides the fiscal anchor that selects a unique equilibrium in the sticky-price model: with a passive rule, unexpected inflation is determined by fiscal news through the government valuation equation."
        intuition="With flexible prices and constant real rates, a surplus surprise is absorbed entirely by a one-period price-level jump. With sticky prices, expected real returns on the debt move too, so part of the revaluation comes through lower (deficit shock) or higher (surplus shock) real returns on the debt in later periods, and the impact jump is smaller. Here the rule is passive (θ_iπ < 1); with an active rule the NK model has one bounded equilibrium but many explosive ones, and Cochrane later reinterprets θ_iπ > 1 via equilibrium selection (Chapter 16)."
        notation="ΔE_{t+1} — news, E_{t+1} − E_t; pi — inflation; i — nominal interest rate (one-period debt, so it is the nominal return on the debt); rho — linearization constant (set to beta in the charts); ε_Σ,t+1 — news in the present value of surpluses, Σ_j ρ^j ΔE_{t+1} s̃_{t+1+j} (5.12)"
      />
    </section>

    <AppendixNotes :chapter="5" />
    <PracticeQuestions :chapter="5" />
    <EquationDrawer :chapter="5" />
  </div>
</template>
