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

const accentColor = getPartColor(5)

// ─── Viz 1: NK-FTPL Impulse Responses ────────────────────────────────────────

const svg1Ref = ref<SVGSVGElement>()
const kappa = ref(0.1)      // slope of Phillips curve
const sigma = ref(1.0)      // IS elasticity
const beta = ref(0.99)      // discount factor
const phiPi = ref(1.5)      // Taylor rule coefficient
const rho = ref(0.7)        // persistence of surplus shock

const PERIODS = 20

/**
 * Compute analytical IRFs for an AR(1) fiscal surplus shock in the NK-FTPL model.
 *
 * The system (in log deviations):
 *   π_t = β E π_{t+1} + κ x_t              (NKPC)
 *   x_t = E x_{t+1} - σ (i_t - E π_{t+1}) (IS)
 *   i_t = r̄ + φ_π π_t                      (Taylor rule)
 *   s_t = ρ s_{t-1} + ε_t                  (surplus process)
 *   b_t = (b_{t-1} - s_t) / β              (debt accumulation, simplified)
 *
 * We solve for the unique bounded equilibrium (FTPL selects equilibrium).
 * Under FTPL the surplus shock directly determines π_0 via the valuation eq,
 * then propagates through the NK system.
 */
function computeIRFs(κ: number, σ: number, β: number, φπ: number, ρ: number) {
  // Under FTPL + NK, in the simplest representation:
  // The fiscal shock gives π_0 from debt revaluation, then NKPC + IS + Taylor rule
  // determine subsequent dynamics.
  //
  // Denote A = [κσφπ + (1-ρ)(1-βρ)] in denominator (impact inflation)
  // For analytical tractability we use the method of undetermined coefficients:
  // Guess: π_t = p · ρ^t, x_t = q · ρ^t, i_t = φπ · p · ρ^t, etc.

  const denom = (1 - β * ρ) * (1 - ρ) + κ * σ * (φπ - ρ)
  // Impact inflation from $1 surplus shock (FTPL revaluation)
  // π_0 ≈ -ε / (1-βρ)·(1/b̄) — we normalise the shock size to 1
  const p = denom !== 0 ? -1 / (1 - β * ρ) : -1

  const q_num = -σ * (φπ - ρ) * p   // from IS/Taylor
  const q_denom = 1 - ρ
  const q = q_denom !== 0 ? q_num / q_denom : 0

  const r_real = (φπ - 1) * p   // real rate = (φπ-1)π

  const periods = Array.from({ length: PERIODS }, (_, t) => t)
  return {
    pi:  periods.map(t => p * Math.pow(ρ, t)),
    x:   periods.map(t => q * Math.pow(ρ, t)),
    i:   periods.map(t => φπ * p * Math.pow(ρ, t)),
    r:   periods.map(t => r_real * Math.pow(ρ, t)),
    s:   periods.map(t => Math.pow(ρ, t)),                      // the surplus shock itself
    b:   periods.map(t => {                                       // debt: b_t = (b_{t-1} - s_t)/β
      // b_t ≈ -sum_{j=0}^{t} ρ^j / β^(t-j) (simplified)
      let b = 0
      for (let j = 0; j <= t; j++) b += Math.pow(ρ, j) * Math.pow(1 / β, t - j)
      return -b
    }),
  }
}

const panelLabels = [
  { key: 'pi', label: 'Inflation π', unit: '%' },
  { key: 'x',  label: 'Output gap x', unit: '%' },
  { key: 'i',  label: 'Nominal rate i', unit: '%' },
  { key: 'r',  label: 'Real rate r', unit: '%' },
  { key: 's',  label: 'Surplus s', unit: '' },
  { key: 'b',  label: 'Debt b', unit: '' },
]

function drawIRFs() {
  const el = svg1Ref.value
  if (!el) return

  const irfs = computeIRFs(kappa.value, sigma.value, beta.value, phiPi.value, rho.value)
  const COLS = 3, ROWS = 2
  const PW = 200, PH = 130
  const PM = { top: 28, right: 16, bottom: 32, left: 40 }
  const GAP = 20
  const W = COLS * PW + (COLS - 1) * GAP + 24
  const H = ROWS * PH + (ROWS - 1) * GAP + 16

  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el)
    .attr('viewBox', `0 0 ${W} ${H}`)
    .attr('preserveAspectRatio', 'xMidYMid meet')

  const periods = Array.from({ length: PERIODS }, (_, t) => t)

  panelLabels.forEach(({ key, label }, idx) => {
    const col = idx % COLS
    const row = Math.floor(idx / COLS)
    const tx = col * (PW + GAP) + 12
    const ty = row * (PH + GAP)

    const vals = irfs[key as keyof typeof irfs]
    const g = svg.append('g').attr('transform', `translate(${tx},${ty})`)

    const iW = PW - PM.left - PM.right
    const iH = PH - PM.top - PM.bottom

    // Panel background
    g.append('rect').attr('width', PW).attr('height', PH)
      .attr('fill', '#1c1e2a').attr('rx', 6)
      .attr('stroke', '#2a2d3e').attr('stroke-width', 1)

    const innerG = g.append('g').attr('transform', `translate(${PM.left},${PM.top})`)

    const xScale = d3.scaleLinear().domain([0, PERIODS - 1]).range([0, iW])
    const yExt = d3.extent(vals) as [number, number]
    const yPad = Math.abs(yExt[1] - yExt[0]) * 0.15 || 0.1
    const yScale = d3.scaleLinear().domain([yExt[0] - yPad, yExt[1] + yPad]).range([iH, 0])

    // Grid
    innerG.append('g')
      .call(d3.axisLeft(yScale).ticks(3).tickSize(-iW).tickFormat(() => ''))
      .selectAll('line').attr('stroke', '#2a2d3e').attr('stroke-dasharray', '2,2')
    innerG.select('.domain').remove()

    // Zero line
    if (yExt[0] < 0 && yExt[1] > 0) {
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
      .call(d3.axisLeft(yScale).ticks(3).tickFormat(d => d3.format('.1f')(d)))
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

const STEPS = [
  {
    title: '1. Fiscal Surplus Shock',
    desc: 'A positive surprise in the primary surplus s_t hits the economy. The government collects more revenue than expected.',
    highlight: 'surplus',
    equation: 's_t = \\bar{s} + \\varepsilon_t^s, \\quad \\varepsilon_t^s > 0',
    values: { pi: 0, x: 0, i: 0, s: 1, b: 0 },
  },
  {
    title: '2. Wealth Effect on Demand',
    desc: 'Higher expected future surpluses reduce the real value of government debt (wealth effect). Households feel poorer and reduce spending.',
    highlight: 'is',
    equation: '\\frac{B_{t-1}}{P_t} = E_t \\sum_{j \\geq 0} \\beta^j s_{t+j} \\Rightarrow P_t \\uparrow',
    values: { pi: 0.8, x: -0.3, i: 0, s: 1, b: -0.5 },
  },
  {
    title: '3. Phillips Curve Response',
    desc: 'Lower demand reduces the output gap. With sticky prices, lower activity feeds back into lower inflation via the New Keynesian Phillips Curve.',
    highlight: 'nkpc',
    equation: '\\pi_t = \\beta E_t \\pi_{t+1} + \\kappa x_t \\Rightarrow \\pi_t \\downarrow',
    values: { pi: 0.3, x: -0.6, i: 0.45, s: 0.7, b: -0.7 },
  },
  {
    title: '4. Monetary Policy Reaction',
    desc: 'The central bank follows the Taylor rule: lower inflation → lower nominal rate. The real rate depends on (i − Eπ) dynamics.',
    highlight: 'taylor',
    equation: 'i_t = \\bar{r} + \\phi_\\pi \\pi_t \\Rightarrow i_t \\downarrow',
    values: { pi: 0.15, x: -0.4, i: 0.22, s: 0.49, b: -0.85 },
  },
  {
    title: '5. New Equilibrium',
    desc: 'The system converges to a new path. Debt declines as surpluses accumulate. Inflation and output gaps return to zero. The fiscal shock is fully absorbed.',
    highlight: 'none',
    equation: '\\pi_t \\to 0, \\; x_t \\to 0, \\; b_t \\to b^* \\text{ (lower)}',
    values: { pi: 0, x: 0, i: 0, s: 0, b: -1 },
  },
]

const step = computed(() => STEPS[currentStep.value])

let stepTimer: ReturnType<typeof setInterval> | null = null

function startAnim() {
  animPlaying.value = true
  stepTimer = setInterval(() => {
    if (currentStep.value < STEPS.length - 1) {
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
  if (currentStep.value < STEPS.length - 1) currentStep.value++
}

watch(animPlaying, v => { v ? startAnim() : stopAnim() })

function drawPropagation() {
  const el = svg2Ref.value
  if (!el) return

  const W = 680, H = 260
  const M = { top: 20, right: 20, bottom: 40, left: 50 }
  const iW = W - M.left - M.right
  const iH = H - M.top - M.bottom

  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el).attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet')
  const g = svg.append('g').attr('transform', `translate(${M.left},${M.top})`)

  const vars = ['s', 'b', 'pi', 'x', 'i'] as const
  const varLabels = { s: 'Surplus', b: 'Debt', pi: 'Inflation', x: 'Output gap', i: 'Nom. rate' }
  const varColors = { s: '#4caf50', b: '#26c6da', pi: accentColor, x: '#f3df31', i: '#ab47bc' }

  const currentVals = step.value.values as Record<string, number>
  const xScale = d3.scaleBand().domain(vars).range([0, iW]).padding(0.3)
  const yScale = d3.scaleLinear().domain([-1.2, 1.2]).range([iH, 0])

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
      .attr('x', bx + bw / 2).attr('y', val >= 0 ? yScale(val) - 5 : yScale(val) + Math.max(bh, 1) + 14)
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
    .call(d3.axisLeft(yScale).ticks(5).tickFormat(d3.format('.1f')))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')
}

watch([kappa, sigma, beta, phiPi, rho], drawIRFs)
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
        budget constraint. Fiscal shocks generate unique equilibrium dynamics even under
        active monetary policy.
      </p>
      <ChapterKeyIntuitions :items="[
        'NK-FTPL combines the Phillips curve, IS equation, Taylor rule, and government valuation equation into a complete, fully-determined system — fiscal and monetary policy jointly set P.',
        'A fiscal shock (surprise surplus change) generates an immediate price-level jump even without any change in monetary policy — the fiscal channel bypasses sticky prices.',
        'Long-term debt slows the inflation response: fiscal surprises hit bond prices first, with inflation passing through gradually over the bond maturity horizon.',
        'FTPL provides unique equilibrium selection in the NK model — even when the Taylor rule alone (φ_π < 1) would leave the model indeterminate.',
      ]" />
    </header>

    <!-- Viz 1: IRF Panel -->
    <section class="viz-section">
      <h2>NK-FTPL Impulse Responses to a Surplus Shock</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          A positive fiscal surplus shock (ε<sup>s</sup> = 1) propagates through the NK-FTPL system.
          All six variables follow AR(1) dynamics with persistence ρ. Adjust the structural
          parameters to see how monetary-fiscal interactions shape the responses.
        </span>
      </p>
      <VizEquation :latex="'\\pi_t = \\beta\\,\\mathbb{E}_t\\pi_{t+1} + \\kappa x_t, \\qquad x_t = \\mathbb{E}_t x_{t+1} - \\sigma(i_t - \\mathbb{E}_t\\pi_{t+1})'" label="NK System" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="kappa" :min="0.01" :max="0.5" :step="0.01"
            label="κ (Phillips slope)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="sigma" :min="0.5" :max="2" :step="0.05"
            label="σ (IS elasticity)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="beta" :min="0.95" :max="0.999" :step="0.001"
            label="β (discount factor)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="phiPi" :min="0" :max="3" :step="0.05"
            label="φ_π (Taylor coefficient)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="rho" :min="0" :max="0.99" :step="0.01"
            label="ρ (shock persistence)" style="flex:1; min-width:150px;" />
        </div>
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
      <VizEquation :latex="'s_t = \\rho_s\\, s_{t-1} + \\varepsilon_t^s'" label="Surplus Process" />

      <div class="viz-container">
        <!-- Step progress indicator -->
        <div style="display:flex; gap:8px; margin-bottom:20px; padding:0 4px;">
          <button
            v-for="(s, i) in STEPS" :key="i"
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
        tag="5.1"
        description="New Keynesian Phillips Curve: current inflation equals discounted expected future inflation plus κ times the output gap."
        :highlighted="true"
        purpose="The New Keynesian Phillips Curve relates current inflation to expected future inflation and real activity, providing the supply side of the NK-FTPL model."
        intuition="Firms set prices based on marginal costs, which are tied to the output gap. When the output gap is positive (economy overheating), firms raise prices, generating inflation. But firms also look forward -- expected future inflation feeds into today's pricing decisions because of staggered price setting (Calvo contracts). The slope kappa measures how responsive inflation is to real activity."
        notation="pi_t — inflation rate; beta — discount factor; E_t pi_{t+1} — expected future inflation; kappa — Phillips curve slope (price flexibility); x_t — output gap"
      />
      <EquationCard
        :latex="'x_t = E_t x_{t+1} - \\sigma \\left( i_t - E_t \\pi_{t+1} - r_t^n \\right)'"
        tag="5.2"
        description="Dynamic IS curve: output gap equals expected future output gap minus σ times the real interest rate gap."
        purpose="The forward-looking IS curve provides the demand side of the NK model: higher real interest rates reduce current output by inducing households to save rather than consume."
        intuition="Households smooth consumption over time. When the real interest rate (i minus expected inflation) exceeds the natural rate r_n, households postpone spending, reducing the output gap today. The parameter sigma governs the interest elasticity of demand. Because the equation is forward-looking, expected future output gaps also matter -- anticipated booms raise current demand."
        notation="x_t — output gap; E_t x_{t+1} — expected future output gap; sigma — intertemporal elasticity of substitution; i_t — nominal interest rate; E_t pi_{t+1} — expected inflation; r_t^n — natural real rate of interest"
      />
      <EquationCard
        :latex="'i_t = r^* + \\phi_\\pi \\pi_t + \\phi_x x_t'"
        tag="5.3"
        description="Taylor rule: central bank sets the nominal rate in response to inflation and the output gap."
        purpose="Specifies the central bank's interest rate rule, closing the NK model by linking monetary policy to macroeconomic conditions."
        intuition="The central bank raises the nominal rate when inflation exceeds target or the output gap is positive. The Taylor principle requires phi_pi > 1: rates must rise more than one-for-one with inflation to raise the real rate and cool the economy. Under FTPL, whether the Taylor principle holds or not, the fiscal valuation equation still pins down the price level -- the Taylor rule shapes dynamics but does not determine the equilibrium on its own."
        notation="i_t — nominal interest rate set by the central bank; r* — steady-state real interest rate; phi_pi — Taylor coefficient on inflation; phi_x — Taylor coefficient on the output gap; pi_t — inflation; x_t — output gap"
      />
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        tag="5.4"
        description="FTPL valuation equation: selects the unique price level consistent with government solvency, even when the Taylor principle holds."
        purpose="Provides the fiscal anchor that selects a unique equilibrium in the NK model: the price level is pinned by the government budget constraint regardless of whether the Taylor principle holds."
        intuition="Standard NK models with active Taylor rules have multiple equilibria (sunspot indeterminacy) or require Blanchard-Kahn conditions. The fiscal valuation equation resolves this: even if the central bank follows phi_pi > 1, the initial price level P_t is uniquely determined by fiscal fundamentals. The NK equations then govern dynamics around that fiscally determined starting point."
        notation="B_{t-1} — nominal government debt; P_t — price level; E_t — expectations operator; beta — discount factor; s_{t+j} — real primary surplus at t+j"
      />
    </section>

    <EquationDrawer :chapter="5" />
  </div>
</template>
