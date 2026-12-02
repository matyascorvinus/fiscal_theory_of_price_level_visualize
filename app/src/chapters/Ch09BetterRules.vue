<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const color = getPartColor(9)

// --- Section 1: Inflation Target Feedback Simulator ---
// Stylized debt-feedback model (not Cochrane's §9.2 model; symbols follow the book where they can):
//   s_t = s_0 + α (b_t − b*),  b_{t+1} = (1+r) b_t − s_t,  π_t = r b_t − s_t + u_t,  u_t = η u_{t−1}, u_0 = 0.04
const alpha = ref(0.30)        // α: surplus response to debt (book's α in s_t = s_{0,t} + α V*_t)
const bStar = ref(0.60)        // b*: debt target (also the starting debt)
const eta = ref(0.70)          // η: persistence of the inflation impulse u_t (book's η in u_t = η u_{t−1} + ε_t)
const T = 40
const R_REAL = 0.03            // real interest rate on debt
const B_EXPLODE = 3            // debt/GDP above 300%: treat the path as explosive and stop plotting it

function simFiscalRule() {
  const g = alpha.value
  const bT = bStar.value
  const r = eta.value
  const shockMag = 0.04

  const pi: number[] = []
  const surplus: number[] = []
  const debt: number[] = []
  let b = bT, piT = 0.02
  let shock = shockMag

  let explodedAt: number | null = null
  for (let t = 0; t < T; t++) {
    // Surplus rule: s_t = s_0 + α (b_t − b*)
    const sBar = 0.01
    const sT = sBar + g * (b - bT)
    // Inflation: via fiscal valuation, surprise in surplus → price jump
    // pi_t = r*b - s_t (simplified)
    const r_real = R_REAL
    piT = r_real * b - sT + shock // impulse u_t decays at rate η each period
    b = (1 + r_real) * b - sT
    shock *= r
    // With α < r (and especially α < 0) debt grows geometrically; values like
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
        Cochrane explores inflation-targeting fiscal rules where the surplus responds to
        debt valued at the target price level, and a central-bank target for the spread between
        nominal and indexed debt that pins down expected inflation directly.
      </p>
      <ChapterKeyIntuitions :items="[
        'Cochrane\'s inflation-target rule (§9.2): s_t = s_0,t + α V*_t, where V*_t = B_t/P*_t is debt valued at the target price level. Surpluses repay past deficits but ignore off-target inflation — so the rule is not passive/Ricardian, and fiscal theory still pins P_t = P*_t.',
        'Spread target (§9.4): the central bank targets the spread between nominal and indexed debt, i_t − r_t = E_t π_t+1, which pins down expected inflation directly and leaves the level of interest rates to markets; actual inflation still depends on fiscal policy.',
        'Optimal FTPL fiscal rules are analogous to Taylor rules in monetary policy — both provide stabilizing feedback that prevents explosive dynamics.',
        'Without a credible fiscal rule, the price level is indeterminate even with a perfect Taylor rule — monetary and fiscal rules are complements, not substitutes.',
      ]" />
    </div>

    <!-- Section 1: Inflation Target Feedback -->
    <div class="viz-section">
      <h2>Inflation Target Feedback Simulator (stylized)</h2>
      <div class="prose">
        <p>
          The surplus rule <strong>s<sub>t</sub> = s<sub>0</sub> + α(b<sub>t</sub> − b*)</strong> acts as
          a fiscal Taylor rule. When α &gt; r (the real rate), debt is mean-reverting and
          inflation pressure dies out. When α ≤ r, surpluses do not cover the interest on extra debt,
          debt never returns, and inflation pressure keeps building.
        </p>
        <p>
          This chart is a stylized debt-feedback illustration, not Cochrane's model: "inflation" here is
          simply the deficit including interest plus a decaying impulse. In Cochrane's §9.2 rule
          (9.4), surpluses respond to debt valued at the target price level, so the price level
          equals its target exactly.
        </p>
        <p>
          Adjust α below: values above r stabilize debt and anchor inflation; values at or below r
          de-stabilize. The persistence η controls how long the initial inflation impulse lingers.
        </p>
      </div>
      <VizEquation label="Model simulated below (stylized)" :latex="'\\begin{aligned} s_t &= s_0 + \\alpha\\,(b_t - b^*), \\quad s_0 = 0.01 && \\text{surplus rule (cf. 9.4)} \\\\ b_{t+1} &= (1+r)\\, b_t - s_t, \\quad r = 0.03,\\ b_0 = b^* && \\text{debt/GDP} \\\\ \\pi_t &= r\\, b_t - s_t + u_t && \\text{stylized inflation} \\\\ u_t &= \\eta\\, u_{t-1}, \\quad u_0 = 0.04 && \\text{impulse} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="alpha" :min="-0.50" :max="1.00" :step="0.05" label="$\alpha$ (surplus response to debt)" unit="" />
          <SliderControl v-model="bStar" :min="0.20" :max="1.20" :step="0.05" label="$b^*$ (debt target)" unit="" />
          <SliderControl v-model="eta" :min="0.10" :max="0.99" :step="0.05" label="$\eta$ (impulse persistence)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\alpha', name: 'Surplus response to debt', eq: 's_t = s_0 + \\alpha\\,(b_t - b^*)',
            text: 'How much the surplus rises per unit of debt above target. The gap between debt and its steady state is multiplied by $1 + r - \\alpha$ each period: with $\\alpha > r = 0.03$ it shrinks and inflation settles at zero; with $\\alpha < r$ it grows (slowly near $r$, fast for $\\alpha < 0$), and the chart cuts the path once debt passes 300% of GDP.' },
          { sym: 'b^*', name: 'Debt target', eq: 's_t = s_0 + \\alpha\\,(b_t - b^*)',
            text: 'Debt/GDP level the rule responds to; the simulation starts there. Because $s_0 = 0.01$ need not cover the interest bill $r b^*$, a stable path settles at $(\\alpha b^* - s_0)/(\\alpha - r)$ rather than exactly at $b^*$. A higher target means more interest to pay, so with a weak response debt and inflation drift up faster.' },
          { sym: '\\eta', name: 'Impulse persistence', eq: 'u_t = \\eta\\, u_{t-1}',
            text: 'How slowly the initial 4-point inflation impulse $u_t$ decays. It moves only the inflation line, not debt or surpluses. Near 1 it lingers for many periods; near 0.1 it is gone almost at once.' },
        ]" />

        <div
          v-if="alpha <= R_REAL"
          style="background:#3a1a1a;border:1px solid #e57373;border-radius:6px;padding:10px 14px;margin-bottom:12px;font-size:0.85rem;color:#e57373;"
        >
          Warning: α ≤ r = {{ R_REAL }} — surplus does not cover interest on rising debt. Debt never returns (it drifts up, or explodes) and inflation is unanchored.
        </div>
        <div
          v-else
          style="background:#1a2e1a;border:1px solid #4caf50;border-radius:6px;padding:10px 14px;margin-bottom:12px;font-size:0.85rem;color:#4caf50;"
        >
          α = {{ alpha.toFixed(2) }} &gt; r = {{ R_REAL }} — surpluses repay debt. Debt is mean-reverting and inflation stabilizes.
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
          Sovereign default spreads summarize market beliefs about fiscal sustainability. The chart
          shows how such a spread might vary with debt/GDP at two surplus commitment levels, using a
          made-up linear rule.
        </p>
        <p>
          This is a stylized sovereign default-spread illustration. Cochrane's spread target (§9.4) is
          instead the nominal-minus-indexed yield spread, i<sub>t</sub> − r<sub>t</sub> = expected inflation.
        </p>
      </div>
      <VizEquation label="Curve plotted below (stylized)" :latex="'\\begin{aligned} \\text{spread}(b, s) &= \\max\\{0,\\ 0.08\\,(b - 0.40) - 1.2\\, s\\} && \\text{solid: slider } s\\text{; dashed: } s = 0.005 \\\\ s_{\\text{zero spread}} &= 0.08\\,(b - 0.40)/1.2 && \\text{zero-spread surplus} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="debtGDP" :min="0.20" :max="1.40" :step="0.05" label="$b$ (current debt / GDP)" unit="" />
          <SliderControl v-model="surplusCommit" :min="0.00" :max="0.08" :step="0.005" label="$s$ (surplus commitment)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: 'b', name: 'Current debt/GDP', eq: '\\text{spread} = \\max\\{0,\\ 0.08\\,(b - 0.40) - 1.2\\, s\\}',
            text: 'Moves the blue dot along the spread curve. Above the 40% safe level each extra point of debt adds 0.08 points of spread.' },
          { sym: 's', name: 'Surplus commitment', eq: '\\text{spread} = \\max\\{0,\\ 0.08\\,(b - 0.40) - 1.2\\, s\\}',
            text: 'Committed primary surplus; each point lowers the spread by 1.2 points. Above $s = 0.005$ the solid curve lies right of (below) the dashed weak-surplus curve. Enough surplus drives the spread to zero.' },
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
        :latex="'s_t = s_{0,t} + \\alpha V_t^*, \\qquad V_t^* = \\frac{B_t}{P_t^*}'"
        tag="9.4"
        description="Cochrane's inflation-target fiscal rule (§9.2): surpluses respond to debt valued at the target price level P*, so they repay past deficits but not off-target inflation; the valuation equation then delivers P_t = P*_t."
        :highlighted="true"
      />
      <EquationCard
        :latex="'s_t = s_0 + \\alpha (b_t - b^*)'"
        description="Stylized surplus rule used in the simulator above: the surplus rises above its baseline when debt exceeds the target. α > 0 is the stabilizing coefficient."
        purpose="Defines a systematic fiscal feedback rule where the government adjusts its surplus in response to deviations of debt from a target level."
        intuition="This is the fiscal analogue of a Taylor rule for monetary policy. When debt drifts above the target b*, the government raises surpluses to bring it back. The parameter alpha controls how aggressively the government responds: large alpha means strong debt stabilization, while alpha near zero or negative means surpluses ignore rising debt, leaving inflation unanchored under fiscal theory."
        notation="s_t — real primary surplus at time t; s_0 — baseline surplus level; alpha — fiscal response coefficient; b_t — debt-to-GDP ratio; b* — debt target"
      />
      <EquationCard
        :latex="'\\pi_t = r b_t - s_t + u_t \\quad \\Rightarrow \\quad \\pi_t = (r - \\alpha) b_t + \\alpha b^* - s_0 + u_t'"
        description="Stylized (not Cochrane's model): substituting the surplus rule, inflation falls when debt rises if α > r. Debt is mean-reverting."
        purpose="Reveals how the surplus rule transforms the relationship between debt and inflation, and identifies the critical condition for fiscal stabilization."
        intuition="By substituting the surplus rule into the flow budget identity, we see that inflation depends on (r - alpha) times debt. When alpha exceeds the real interest rate r, the coefficient on debt is negative: higher debt triggers enough surplus response to actually reduce inflation pressure. When alpha < r, surpluses respond too weakly, debt grows explosively, and inflation follows."
        notation="pi_t — inflation rate; r — real interest rate; b_t — debt-to-GDP ratio; s_t — surplus (substituted from the rule); alpha — fiscal response; b* — debt target; s_0 — baseline surplus; u_t — decaying inflation impulse"
      />
      <EquationCard
        :latex="'\\text{spread}_t = \\max\\{0,\\ a\\,(b_t - b_{\\text{safe}}) - c\\, s_t\\}'"
        description="Stylized default-spread illustration (not Cochrane's §9.4 nominal-minus-indexed spread target): bond spread is increasing in debt and decreasing in committed surplus."
        purpose="Models the government bond spread as a function of fiscal fundamentals, providing the basis for a spread-targeting policy rule."
        intuition="Bond spreads reflect the market's assessment of fiscal risk. Debt above a safe threshold pushes spreads up because default or inflation risk rises. Committed surpluses push spreads down because they signal the government's ability to service debt. This is a generic default-risk illustration; Cochrane's spread target (§9.4) is a different object, a central-bank target for the nominal-minus-indexed spread that pins down expected inflation."
        notation="spread_t — yield spread over risk-free rate; a — sensitivity of spread to debt (0.08 in the chart); b_t — current debt-to-GDP; b_safe — debt threshold below which spread is zero (0.40); c — sensitivity of spread to surplus (1.2); s_t — committed surplus"
      />
      <EquationCard
        :latex="'\\alpha > r \\iff \\text{debt stabilized}'"
        description="In the stylized simulator, analogous to the monetary Taylor principle: the fiscal response must exceed the real interest rate for debt to be mean-reverting."
        purpose="States the fiscal Taylor principle: the surplus response coefficient must exceed the real interest rate for debt dynamics to be stable."
        intuition="When alpha > r, each unit of excess debt generates more than enough surplus to cover the interest cost, so debt shrinks back toward target. When alpha < r, the surplus response is too weak -- interest compounds faster than the government repays, debt spirals upward, and the fiscal theory predicts explosive inflation. This mirrors the monetary Taylor principle where the central bank must raise nominal rates more than one-for-one with inflation."
        notation="alpha — fiscal surplus response to debt deviations; r — real interest rate on government debt"
      />
    </div>

    <AppendixNotes :chapter="9" />
    <PracticeQuestions :chapter="9" />
    <EquationDrawer :chapter="9" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
