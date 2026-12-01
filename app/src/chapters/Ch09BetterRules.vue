<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const color = getPartColor(9)

// --- Section 1: Inflation Target Feedback Simulator ---
const gamma = ref(0.30)        // fiscal response to debt
const bStar = ref(0.60)        // debt target
const rho = ref(0.70)          // shock persistence
const T = 40
const R_REAL = 0.03            // real interest rate on debt
const B_EXPLODE = 3            // debt/GDP above 300%: treat the path as explosive and stop plotting it

function simFiscalRule() {
  const g = gamma.value
  const bT = bStar.value
  const r = rho.value
  const shockMag = 0.04

  const pi: number[] = []
  const surplus: number[] = []
  const debt: number[] = []
  let b = bT, piT = 0.02
  let shock = shockMag

  let explodedAt: number | null = null
  for (let t = 0; t < T; t++) {
    // Surplus rule: s = s_bar + gamma*(b - b*)
    const sBar = 0.01
    const sT = sBar + g * (b - bT)
    // Inflation: via fiscal valuation, surprise in surplus → price jump
    // pi_t = r*b - s_t (simplified)
    const r_real = R_REAL
    piT = r_real * b - sT + shock // shock decays at rate rho each period
    b = (1 + r_real) * b - sT
    shock *= r
    // With gamma < r (and especially gamma < 0) debt grows geometrically; values like
    // -12,000,000% swamp the axis. Stop at the first period debt leaves a sane range.
    if (!isFinite(b) || Math.abs(b) > B_EXPLODE) { explodedAt = t; break }
    pi.push(Math.max(-0.1, Math.min(0.3, piT)))
    surplus.push(sT)
    debt.push(b)
  }
  return { pi, surplus, debt, explodedAt }
}

const sim = computed(() => simFiscalRule())

const infSvgRef = ref<SVGSVGElement>()
const W1 = 560, H1 = 320
const m1 = { top: 20, right: 110, bottom: 50, left: 60 }

function drawInflationChart() {
  if (!infSvgRef.value) return
  const svg = d3.select(infSvgRef.value)
  svg.attr('viewBox', `0 0 ${W1} ${H1}`)
  svg.selectAll('*').remove()
  const w = W1 - m1.left - m1.right
  const h = H1 - m1.top - m1.bottom
  const g = svg.append('g').attr('transform', `translate(${m1.left},${m1.top})`)

  const xSc = d3.scaleLinear().domain([0, T - 1]).range([0, w])

  const allVals = [0, ...sim.value.pi, ...sim.value.surplus, ...sim.value.debt.map(d => d * 0.05)]
  const yMin = d3.min(allVals)!
  const yMax = d3.max(allVals)!
  const pad = Math.max(yMax - yMin, 0.01) * 0.08
  const ySc = d3.scaleLinear().domain([yMin - pad, yMax + pad]).nice().range([h, 0])

  g.append('g').attr('transform', `translate(0,${h})`).call(d3.axisBottom(xSc).ticks(8))
    .append('text').attr('x', w / 2).attr('y', 38).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text('Periods')
  g.append('g').call(d3.axisLeft(ySc).ticks(6).tickFormat(ySc.tickFormat(6, '%')))
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -50)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text('Rate (%)')

  // Zero line
  g.append('line').attr('x1', 0).attr('x2', w).attr('y1', ySc(0)).attr('y2', ySc(0))
    .attr('stroke', 'var(--border)').attr('stroke-dasharray', '4,4')

  const lineGen = d3.line<number>().x((_, i) => xSc(i)).y(d => ySc(d)).curve(d3.curveCatmullRom)

  const series = [
    { data: sim.value.pi, color: '#C15F3C', label: 'Inflation π' },
    { data: sim.value.surplus, color: '#26c6da', label: 'Surplus s' },
    { data: sim.value.debt.map(d => d * 0.05), color: '#f3df31', label: 'Debt/GDP × 0.05' },
  ]

  series.forEach(s => {
    g.append('path').datum(s.data).attr('d', lineGen)
      .attr('fill', 'none').attr('stroke', s.color).attr('stroke-width', 2)
  })

  // Explosive path: say so instead of drawing an unreadable axis
  const ex = sim.value.explodedAt
  if (ex !== null) {
    const xe = xSc(Math.max(ex - 0.5, 0))
    g.append('line').attr('x1', xe).attr('x2', xe).attr('y1', 0).attr('y2', h)
      .attr('stroke', '#e57373').attr('stroke-dasharray', '4,3')
    g.append('rect').attr('x', w / 2 - 150).attr('y', h / 2 - 26).attr('width', 300).attr('height', 52)
      .attr('rx', 6).attr('fill', '#3a1a1a').attr('stroke', '#e57373')
    g.append('text').attr('x', w / 2).attr('y', h / 2 - 6).attr('text-anchor', 'middle')
      .attr('fill', '#e57373').attr('font-size', 12).attr('font-weight', 700)
      .text('Explosive: no bounded equilibrium')
    g.append('text').attr('x', w / 2).attr('y', h / 2 + 13).attr('text-anchor', 'middle')
      .attr('fill', '#e57373').attr('font-size', 10)
      .text(`Debt passes ${B_EXPLODE * 100}% of GDP in period ${ex}; path cut there`)
  }

  // Legend
  const leg = g.append('g').attr('transform', `translate(${w + 8},10)`)
  series.forEach((s, i) => {
    const lg = leg.append('g').attr('transform', `translate(0,${i * 22})`)
    lg.append('line').attr('x1', 0).attr('x2', 18).attr('y1', 7).attr('y2', 7)
      .attr('stroke', s.color).attr('stroke-width', 2)
    lg.append('text').attr('x', 22).attr('y', 11).attr('fill', 'var(--text-secondary)').attr('font-size', 10).text(s.label)
  })
}

watch(sim, drawInflationChart)
onMounted(drawInflationChart)

// --- Section 2: Spread-Targeting Rule ---
const debtGDP = ref(0.65)
const surplusCommit = ref(0.02)
const spreadSvgRef = ref<SVGSVGElement>()
const W2 = 520, H2 = 300
const m2 = { top: 20, right: 30, bottom: 50, left: 65 }

function spreadFn(b: number, s: number): number {
  // Spread = alpha * (b - b_safe) - beta * s
  const bSafe = 0.40
  const alpha = 0.08
  const betaS = 1.2
  return Math.max(0, alpha * (b - bSafe) - betaS * s)
}

function drawSpreadChart() {
  if (!spreadSvgRef.value) return
  const svg = d3.select(spreadSvgRef.value)
  svg.attr('viewBox', `0 0 ${W2} ${H2}`)
  svg.selectAll('*').remove()
  const w = W2 - m2.left - m2.right
  const h = H2 - m2.top - m2.bottom
  const g = svg.append('g').attr('transform', `translate(${m2.left},${m2.top})`)

  const bRange = d3.range(0.20, 1.50, 0.01)
  const xSc = d3.scaleLinear().domain([0.20, 1.50]).range([0, w])
  const yMax = 0.12
  const ySc = d3.scaleLinear().domain([0, yMax]).range([h, 0])

  g.append('g').attr('transform', `translate(0,${h})`).call(d3.axisBottom(xSc).ticks(6)
    .tickFormat(d => `${(+d * 100).toFixed(0)}%`))
    .append('text').attr('x', w / 2).attr('y', 38).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text('Debt / GDP')
  g.append('g').call(d3.axisLeft(ySc).ticks(5).tickFormat(d => `${(+d * 100).toFixed(1)}%`))
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -52)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text('Bond Spread')

  // Spread curve for current surplus
  const lineGen = d3.line<number>().x(b => xSc(b)).y(b => ySc(spreadFn(b, surplusCommit.value)))
  g.append('path').datum(bRange).attr('d', lineGen)
    .attr('fill', 'none').attr('stroke', '#C15F3C').attr('stroke-width', 2.5)

  // Reference: low surplus
  const lineGenLow = d3.line<number>().x(b => xSc(b)).y(b => ySc(spreadFn(b, 0.005)))
  g.append('path').datum(bRange).attr('d', lineGenLow)
    .attr('fill', 'none').attr('stroke', '#e57373').attr('stroke-width', 1.5).attr('stroke-dasharray', '5,3')

  // Current point
  const cx = xSc(debtGDP.value)
  const cy = ySc(spreadFn(debtGDP.value, surplusCommit.value))
  g.append('circle').attr('cx', cx).attr('cy', cy).attr('r', 7)
    .attr('fill', '#26c6da').attr('stroke', '#fff').attr('stroke-width', 2)
  g.append('text').attr('x', cx + 10).attr('y', cy - 6).attr('fill', '#26c6da').attr('font-size', 11)
    .text(`${(spreadFn(debtGDP.value, surplusCommit.value) * 100).toFixed(2)}%`)

  // Legend
  g.append('line').attr('x1', 10).attr('x2', 30).attr('y1', 16).attr('y2', 16)
    .attr('stroke', '#C15F3C').attr('stroke-width', 2.5)
  g.append('text').attr('x', 34).attr('y', 20).attr('fill', 'var(--text-secondary)').attr('font-size', 10).text('Current surplus rule')
  g.append('line').attr('x1', 10).attr('x2', 30).attr('y1', 32).attr('y2', 32)
    .attr('stroke', '#e57373').attr('stroke-width', 1.5).attr('stroke-dasharray', '5,3')
  g.append('text').attr('x', 34).attr('y', 36).attr('fill', 'var(--text-secondary)').attr('font-size', 10).text('Weak surplus (s=0.5%)')
}

watch([debtGDP, surplusCommit], drawSpreadChart)
onMounted(drawSpreadChart)

const currentSpread = computed(() => spreadFn(debtGDP.value, surplusCommit.value))
</script>

<template>
  <div class="chapter-page">
    <div class="chapter-header">
      <div class="chapter-number" :style="{ color }">Chapter 9</div>
      <h1 class="chapter-title">Better Rules</h1>
      <p class="chapter-subtitle">
        If fiscal policy determines the price level, what rules should fiscal authorities follow?
        Cochrane explores inflation-targeting feedback rules where the surplus responds to
        departures of debt from a target, and spread-targeting rules that anchor bond markets.
      </p>
      <ChapterKeyIntuitions :items="[
        'Cochrane\'s inflation-target rule (§9.2): s_t = s_0,t + α V*_t, where V*_t = B_t/P*_t is debt valued at the target price level. Surpluses repay past deficits but ignore off-target inflation — so the rule is not passive/Ricardian, and fiscal theory still pins P_t = P*_t.',
        'Spread-targeting rule: government adjusts debt issuance to target bond spreads, giving markets a direct mechanism to signal fiscal sustainability concerns.',
        'Optimal FTPL fiscal rules are analogous to Taylor rules in monetary policy — both provide stabilizing feedback that prevents explosive dynamics.',
        'Without a credible fiscal rule, the price level is indeterminate even with a perfect Taylor rule — monetary and fiscal rules are complements, not substitutes.',
      ]" />
    </div>

    <!-- Section 1: Inflation Target Feedback -->
    <div class="viz-section">
      <h2>Inflation Target Feedback Simulator (stylized)</h2>
      <div class="prose">
        <p>
          The surplus rule <strong>s<sub>t</sub> = s̄ + γ(b<sub>t</sub> − b*)</strong> acts as
          a fiscal Taylor rule. When γ &gt; r (the real rate), debt is mean-reverting and
          inflation stabilizes. When γ ≤ r, surpluses do not cover the interest on extra debt and the
          fiscal theory implies sustained inflation.
        </p>
        <p>
          This chart is a stylized debt-feedback illustration, not Cochrane's model. In Cochrane's
          §9.2 rule, surpluses respond to debt valued at the target price level, so the price level
          equals its target exactly.
        </p>
        <p>
          Adjust γ below: values above r stabilize debt and anchor inflation; values at or below r
          de-stabilize. The shock persistence ρ controls how long the initial impulse lingers.
        </p>
      </div>
      <VizEquation :latex="'s_t = \\bar{s} + \\gamma(b_t - b^*)'" label="Fiscal Feedback Rule" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="gamma" :min="-0.50" :max="1.00" :step="0.05" label="γ — fiscal response to debt" unit="" />
          <SliderControl v-model="bStar" :min="0.20" :max="1.20" :step="0.05" label="Debt target b*" unit="" />
          <SliderControl v-model="rho" :min="0.10" :max="0.99" :step="0.05" label="Shock persistence ρ" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\gamma', name: 'Fiscal response to debt', text: 'How much the surplus rises per unit of debt above target. Above r = 3% debt mean-reverts and inflation settles; below r debt drifts up, and with γ < 0 it explodes, so the chart stops the path and flags it.' },
          { sym: 'b^*', name: 'Debt target', text: 'Debt/GDP level the rule steers toward; the simulation also starts there. A higher target means more interest to pay (r·b), so with a weak response debt and inflation drift up faster.' },
          { sym: '\\rho', name: 'Shock persistence', text: 'How slowly the initial 4-point inflation impulse decays each period. Near 1 the impulse lingers for many periods; near 0.1 it is gone almost at once.' },
        ]" />

        <div
          v-if="gamma <= R_REAL"
          style="background:#3a1a1a;border:1px solid #e57373;border-radius:6px;padding:10px 14px;margin-bottom:12px;font-size:0.85rem;color:#e57373;"
        >
          Warning: γ ≤ r = {{ R_REAL }} — surplus does not cover interest on rising debt. Debt explodes and inflation is unanchored.
        </div>
        <div
          v-else
          style="background:#1a2e1a;border:1px solid #4caf50;border-radius:6px;padding:10px 14px;margin-bottom:12px;font-size:0.85rem;color:#4caf50;"
        >
          γ = {{ gamma.toFixed(2) }} &gt; r = {{ R_REAL }} — surpluses repay debt. Debt is mean-reverting and inflation stabilizes.
        </div>

        <div class="viz-chart">
          <svg ref="infSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Section 2: Spread-Targeting -->
    <div class="viz-section">
      <h2>Default-Spread Illustration</h2>
      <div class="prose">
        <p>
          Government bond spreads summarize market beliefs about fiscal sustainability. A
          spread-targeting rule commits the fiscal authority to adjusting surpluses until spreads
          return to a desired level — functionally similar to an exchange-rate peg but in bond space.
          The chart shows how spreads vary with debt/GDP at different surplus commitment levels.
        </p>
        <p>
          This is a stylized sovereign default-spread illustration. Cochrane's spread target (§9.4) is
          instead the nominal-minus-indexed yield spread, i<sub>t</sub> − r<sub>t</sub> = expected inflation.
        </p>
      </div>
      <VizEquation :latex="'\\text{spread}_t = \\alpha(b_t - b_{\\text{safe}}) - \\beta s_t'" label="Default-Spread Illustration" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="debtGDP" :min="0.20" :max="1.40" :step="0.05" label="Current Debt / GDP" unit="" />
          <SliderControl v-model="surplusCommit" :min="0.00" :max="0.08" :step="0.005" label="Surplus commitment (s)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: 'b', name: 'Current debt/GDP', text: 'Moves the blue dot along the spread curve. Above the 40% safe level each extra point of debt adds 0.08 points of spread.' },
          { sym: 's', name: 'Surplus commitment', text: 'Committed primary surplus; each point lowers the spread by 1.2 points, shifting the solid curve right of the dashed weak-surplus (0.5%) curve. Enough surplus drives the spread to zero.' },
        ]" />

        <div style="display:flex;gap:20px;margin-bottom:12px;flex-wrap:wrap;">
          <div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:10px 16px;font-size:0.85rem;">
            <span style="color:var(--text-secondary);">Current spread: </span>
            <span :style="{ color: currentSpread > 0.05 ? '#e57373' : currentSpread > 0.02 ? '#f3df31' : '#4caf50', fontWeight:'700' }">
              {{ (currentSpread * 100).toFixed(2) }}%
            </span>
          </div>
          <div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:10px 16px;font-size:0.85rem;">
            <span style="color:var(--text-secondary);">Required surplus to zero spread: </span>
            <span style="color:#26c6da;font-weight:700;">{{ (Math.max(0, 0.08 * (debtGDP - 0.40) / 1.2) * 100).toFixed(2) }}%</span>
          </div>
        </div>

        <div class="viz-chart">
          <svg ref="spreadSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 9</h3>
      <EquationCard
        :latex="'s_t = \\bar{s} + \\gamma (b_t - b^*)'"
        tag="RULE"
        description="Fiscal surplus rule: surplus rises above its target when debt exceeds the target. γ > 0 is the stabilizing coefficient."
        :highlighted="true"
        purpose="Defines a systematic fiscal feedback rule where the government adjusts its surplus in response to deviations of debt from a target level."
        intuition="This is the fiscal analogue of a Taylor rule for monetary policy. When debt drifts above the target b*, the government raises surpluses to bring it back. The parameter gamma controls how aggressively the government responds: large gamma means strong debt stabilization, while gamma near zero or negative means surpluses ignore rising debt, leaving inflation unanchored under fiscal theory."
        notation="s_t — real primary surplus at time t; s-bar — baseline surplus level; gamma — fiscal response coefficient; b_t — debt-to-GDP ratio; b* — debt target"
      />
      <EquationCard
        :latex="'\\pi_t = r b_t - s_t \\quad \\Rightarrow \\quad \\pi_t = (r - \\gamma) b_t + \\gamma b^* - \\bar{s}'"
        tag="PI"
        description="Stylized (not Cochrane's model): substituting the surplus rule, inflation falls when debt rises if γ > r. Debt is mean-reverting."
        purpose="Reveals how the surplus rule transforms the relationship between debt and inflation, and identifies the critical condition for fiscal stabilization."
        intuition="By substituting the surplus rule into the flow budget identity, we see that inflation depends on (r - gamma) times debt. When gamma exceeds the real interest rate r, the coefficient on debt is negative: higher debt triggers enough surplus response to actually reduce inflation pressure. When gamma < r, surpluses respond too weakly, debt grows explosively, and inflation follows."
        notation="pi_t — inflation rate; r — real interest rate; b_t — debt-to-GDP ratio; s_t — surplus (substituted from the rule); gamma — fiscal response; b* — debt target; s-bar — baseline surplus"
      />
      <EquationCard
        :latex="'\\text{spread}_t = \\alpha(b_t - b_{\\text{safe}}) - \\beta s_t'"
        tag="SPR"
        description="Stylized default-spread illustration (not Cochrane's §9.4 nominal-minus-indexed spread target): bond spread is increasing in debt and decreasing in committed surplus."
        purpose="Models the government bond spread as a function of fiscal fundamentals, providing the basis for a spread-targeting policy rule."
        intuition="Bond spreads reflect the market's assessment of fiscal risk. Debt above a safe threshold pushes spreads up because default or inflation risk rises. Committed surpluses push spreads down because they signal the government's ability to service debt. A spread-targeting rule works like a currency peg for bond markets: the government commits to adjusting surpluses until spreads reach a target, anchoring fiscal credibility."
        notation="spread_t — yield spread over risk-free rate; alpha — sensitivity of spread to debt; b_t — current debt-to-GDP; b_safe — debt threshold below which spread is zero; beta — sensitivity of spread to surplus; s_t — committed surplus"
      />
      <EquationCard
        :latex="'\\gamma > r \\iff \\text{debt stabilized}'"
        tag="FTP"
        description="Analogous to the monetary Taylor principle: the fiscal response must exceed the real interest rate for debt to be mean-reverting."
        purpose="States the fiscal Taylor principle: the surplus response coefficient must exceed the real interest rate for debt dynamics to be stable."
        intuition="When gamma > r, each unit of excess debt generates more than enough surplus to cover the interest cost, so debt shrinks back toward target. When gamma < r, the surplus response is too weak -- interest compounds faster than the government repays, debt spirals upward, and the fiscal theory predicts explosive inflation. This mirrors the monetary Taylor principle where the central bank must raise nominal rates more than one-for-one with inflation."
        notation="gamma — fiscal surplus response to debt deviations; r — real interest rate on government debt"
      />
    </div>

    <EquationDrawer :chapter="9" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
