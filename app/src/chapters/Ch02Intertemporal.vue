<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import StepAnimator from '../components/StepAnimator.vue'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

// ── Viz 1: Present-Value Surplus Identity ────────────────────────────────────
const pvSvgRef = ref<SVGSVGElement>()
const beta    = ref(0.96)
const periods = ref(20)
const debtB   = ref(3.0)

// Editable surplus values (per period), initialized lazily
const customSurplus = ref<number[]>([])

function ensureSurplus() {
  const T = periods.value
  while (customSurplus.value.length < T) {
    const j = customSurplus.value.length
    customSurplus.value.push(0.5 + 0.02 * j) // slight upward drift
  }
  if (customSurplus.value.length > T) customSurplus.value.length = T
}

const surplusStream = computed(() => {
  ensureSurplus()
  let cum = 0
  return Array.from({ length: periods.value }, (_, j) => {
    const weight = Math.pow(beta.value, j)
    const s = customSurplus.value[j] ?? 0.5
    const pv = weight * s
    cum += pv
    return { j, s, pv, cumPV: cum }
  })
})

const totalPV = computed(() => surplusStream.value.at(-1)?.cumPV ?? 0)
const impliedP = computed(() => totalPV.value > 0 ? debtB.value / totalPV.value : Infinity)

function clickBar(j: number) {
  ensureSurplus()
  // Toggle between low/high surplus values on click
  const current = customSurplus.value[j] ?? 0.5
  customSurplus.value[j] = current > 0.75 ? 0.2 : current + 0.3
}

function drawPV() {
  const el = pvSvgRef.value
  if (!el) return
  const W = el.clientWidth || 680
  const H = 340
  const margin = { top: 24, right: 64, bottom: 55, left: 65 }
  const iW = W - margin.left - margin.right
  const iH = H - margin.top - margin.bottom

  const data = surplusStream.value

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const x = d3.scaleBand().domain(data.map(d => String(d.j))).range([0, iW]).padding(0.12)
  const yMax = Math.max(...data.map(d => d.pv), 0.01) * 1.15
  const y = d3.scaleLinear().domain([0, yMax]).range([iH, 0])
  const y2 = d3.scaleLinear().domain([0, totalPV.value * 1.05]).range([iH, 0])

  const tickStep = Math.max(1, Math.floor(periods.value / 10))
  g.append('g').attr('transform', `translate(0,${iH})`).call(
    d3.axisBottom(x).tickValues(data.filter(d => d.j % tickStep === 0).map(d => String(d.j)))
  )
  g.append('g').call(d3.axisLeft(y).ticks(5).tickFormat(y.tickFormat(5)))
  g.append('g').attr('transform', `translate(${iW},0)`).call(
    d3.axisRight(y2).ticks(5).tickFormat(y2.tickFormat(5))
  )

  // Axis labels
  g.append('text').attr('x', iW / 2).attr('y', iH + 42)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Period j')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -50)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', '#C15F3C').text('β^j · s_j (PV per period)')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', iW + 56)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', '#26c6da').text('Cumulative PV')

  // Bars colored by magnitude: larger discounted surplus = deeper orange
  const colorScale = d3.scaleSequential((t: number) => d3.interpolateOranges(0.35 + 0.6 * t)).domain([0, yMax])

  g.selectAll('rect.bar').data(data).join('rect').attr('class', 'bar')
    .attr('x', d => x(String(d.j))!)
    .attr('y', d => y(d.pv))
    .attr('width', x.bandwidth())
    .attr('height', d => iH - y(d.pv))
    .attr('fill', d => colorScale(d.pv))
    .attr('stroke', 'var(--border)').attr('stroke-width', 0.5)
    .attr('rx', 2)
    .attr('cursor', 'pointer')
    .on('click', (_, d) => { clickBar(d.j); drawPV() })
    .append('title').text(d => `Period ${d.j}: s=${d.s.toFixed(2)}, PV=${d.pv.toFixed(3)} — click to edit`)

  // Cumulative PV line (right axis)
  g.append('path').datum(data)
    .attr('d', d3.line<typeof data[0]>()
      .x(d => x(String(d.j))! + x.bandwidth() / 2)
      .y(d => y2(d.cumPV))
    )
    .attr('fill', 'none').attr('stroke', '#26c6da').attr('stroke-width', 2.5)

  // PV annotation
  g.append('circle')
    .attr('cx', x(String(data.length - 1))! + x.bandwidth() / 2)
    .attr('cy', y2(totalPV.value)).attr('r', 5)
    .attr('fill', '#26c6da').attr('stroke', '#fff').attr('stroke-width', 2)

  // P annotation on chart
  g.append('text').attr('x', iW / 2).attr('y', 14)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('font-weight', '700')
    .attr('fill', '#f3df31')
    .text(`P = B/PV = ${debtB.value.toFixed(2)} / ${totalPV.value.toFixed(2)} = ${impliedP.value.toFixed(3)}`)

  // Grid
  g.append('g').call(d3.axisLeft(y).ticks(5).tickSize(-iW).tickFormat(() => ''))
    .call(s => s.select('.domain').remove())
    .call(s => s.selectAll('line').attr('stroke', 'var(--border)').attr('opacity', 0.4))
}

// ── Viz 2: Equilibrium Formation Animation ───────────────────────────────────
const animSvgRef = ref<SVGSVGElement>()
const animStep  = ref(0)
const animPlay  = ref(false)
const shockT    = ref(5)   // which period the shock hits
const shockSize = ref(0.5) // size of surprise surplus revision

const ANIM_STEPS = 4
const stepLabels = computed(() => [
  'Step 1: Initial State — stable debt B and baseline surplus path s',
  `Step 2: Surprise fiscal news — surpluses from period k = ${shockT.value} onward revised up by Δs`,
  'Step 3: Present value recalculated — PV(s) jumps up',
  'Step 4: Price level jumps down — P = B / PV(s) falls immediately',
])

let animTimer: ReturnType<typeof setTimeout> | null = null

function advanceStep() {
  animStep.value = (animStep.value + 1) % ANIM_STEPS
  drawAnim()
}

function resetAnim() {
  animPlay.value = false
  animStep.value = 0
  if (animTimer) clearTimeout(animTimer)
  drawAnim()
}

function onPlayPause(val: boolean) {
  animPlay.value = val
  if (val) scheduleNext()
  else if (animTimer) clearTimeout(animTimer)
}

function scheduleNext() {
  animTimer = setTimeout(() => {
    if (!animPlay.value) return
    advanceStep()
    if (animStep.value !== 0) scheduleNext()
    else animPlay.value = false
  }, 1400)
}

function drawAnim() {
  const el = animSvgRef.value
  if (!el) return
  const W = el.clientWidth || 680
  const H = 300
  const margin = { top: 30, right: 40, bottom: 50, left: 60 }
  const iW = W - margin.left - margin.right
  const iH = H - margin.top - margin.bottom

  const T = 20
  const baseS = 0.5
  const B = debtB.value

  // Compute streams depending on step
  const step = animStep.value
  const stream0 = Array.from({ length: T }, (_, j) => ({ j, s: baseS }))
  const stream1 = Array.from({ length: T }, (_, j) => ({
    j, s: step >= 1 && j >= shockT.value ? baseS + shockSize.value : baseS
  }))

  const pvOf = (arr: { j: number; s: number }[]) =>
    arr.reduce((sum, { j, s }) => sum + Math.pow(beta.value, j) * s, 0)

  const pv0 = pvOf(stream0)
  const pv1 = pvOf(stream1)
  const p0 = B / pv0
  const p1 = B / pv1

  const data = step >= 2 ? stream1 : stream0

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()
  svg.append('defs').append('marker')
    .attr('id', 'arrow-anim').attr('viewBox', '0 -4 8 8')
    .attr('refX', 6).attr('refY', 0).attr('markerWidth', 6).attr('markerHeight', 6)
    .attr('orient', 'auto')
    .append('path').attr('d', 'M0,-3L8,0L0,3').attr('fill', '#4caf50')
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const x = d3.scaleBand().domain(data.map(d => String(d.j))).range([0, iW]).padding(0.1)
  const yMax = Math.max(baseS + shockSize.value, 1) * 1.3
  const y = d3.scaleLinear().domain([0, yMax]).range([iH, 0])

  g.append('g').attr('transform', `translate(0,${iH})`).call(
    d3.axisBottom(x).tickValues(data.filter(d => d.j % 4 === 0).map(d => String(d.j)))
  )
  g.append('g').call(d3.axisLeft(y).ticks(4))

  g.append('text').attr('x', iW / 2).attr('y', iH + 40)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Period')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -46)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Surplus s')

  // Bars
  g.selectAll('rect').data(data).join('rect')
    .attr('x', d => x(String(d.j))!)
    .attr('y', d => y(d.s))
    .attr('width', x.bandwidth())
    .attr('height', d => iH - y(d.s))
    .attr('fill', d => (step >= 1 && d.j >= shockT.value) ? '#4caf50' : '#C15F3C')
    .attr('opacity', 0.8).attr('rx', 2)

  // PV annotation
  const pvLabel = step >= 2 ? pv1 : pv0
  const pLabel  = step >= 3 ? p1  : p0
  const pvColor = step >= 2 ? '#4caf50' : '#C15F3C'

  g.append('text').attr('x', iW - 4).attr('y', 14)
    .attr('text-anchor', 'end').attr('font-size', 11).attr('font-weight', '700').attr('fill', pvColor)
    .text(`PV(s) = ${pvLabel.toFixed(3)}`)

  const pColor = step >= 3 ? '#26c6da' : '#f3df31'
  g.append('text').attr('x', iW - 4).attr('y', 30)
    .attr('text-anchor', 'end').attr('font-size', 12).attr('font-weight', '700').attr('fill', pColor)
    .text(`P = ${pLabel.toFixed(3)}`)

  // Shock arrow
  if (step >= 1) {
    const shockX = x(String(shockT.value))! + x.bandwidth() / 2
    g.append('line')
      .attr('x1', shockX).attr('x2', shockX)
      .attr('y1', y(baseS + shockSize.value) - 14).attr('y2', y(baseS + shockSize.value) - 4)
      .attr('stroke', '#4caf50').attr('stroke-width', 2)
      .attr('marker-end', 'url(#arrow-anim)')

    g.append('text').attr('x', shockX).attr('y', y(baseS + shockSize.value) - 18)
      .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', '#4caf50')
      .text(`+Δs=${shockSize.value.toFixed(1)}`)
  }
}

onMounted(() => {
  drawPV()
  drawAnim()
})

watch([beta, periods, debtB, customSurplus], drawPV, { deep: true })
watch([animStep, shockT, shockSize, debtB, beta], drawAnim)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number">Chapter 2</span>
      <h1 class="chapter-title">An Intertemporal Model</h1>
      <p class="chapter-subtitle">
        Extending the two-period model to infinite horizons: the government valuation equation,
        present-value surplus streams, and how surprise fiscal news instantly moves the price level.
      </p>
      <ChapterKeyIntuitions :items="[
        'Infinite-horizon government valuation: B_{t−1}/P_t = E_t Σ β^j s_{t+j}. Real outstanding debt equals the expected present value of all future primary surpluses.',
        'Surprise fiscal news (an unexpected revision to future surpluses) causes an immediate jump in the price level — just as dividend news moves stock prices instantly.',
        'Unlike the quantity theory, causality here runs from fiscal expectations to prices, not from money supply to prices. Monetary policy (the interest-rate target) sets expected inflation; fiscal news sets unexpected inflation.',
        'Transversality condition rules out bubble solutions: the only valid equilibrium is the one backed by fiscal fundamentals, giving FTPL uniqueness.',
      ]" />
    </header>

    <!-- Visualization 1: Present-Value Surplus Identity -->
    <section class="viz-section">
      <h2 class="viz-title">Present-Value Surplus Identity</h2>
      <p class="prose">
        Adjust the discount factor β and horizon T. Each bar is one period's discounted surplus
        β<sup>j</sup>·s<sub>t+j</sub>. The cyan line shows the cumulative present value.
        <strong>Click any bar to raise that period's surplus by 0.3</strong> (above 0.75 it cycles
        back to 0.2) — watch the price level update instantaneously.
        The chart truncates the infinite sum at T periods; the omitted tail is
        β<sup>T</sup>·s/(1−β) for a constant surplus, small when β<sup>T</sup> is small.
      </p>
      <VizEquation label="Model computed below" :latex="'\\begin{aligned} \\frac{B_{t-1}}{P_t} &= E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} && \\text{valuation equation (2.7)} \\\\ P_t &= \\frac{B_{t-1}}{\\sum_{j=0}^{T-1} \\beta^j s_{t+j}} && \\text{as computed: sum truncated at } T,\\; s_{t+j} \\text{ set by clicking bars} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="debtB"   :min="0.5" :max="8"    :step="0.1"   label="$B_{t-1}$ (nominal debt)" />
          <SliderControl v-model="beta"    :min="0.9" :max="0.999" :step="0.005" label="$\beta$ (discount factor)" />
          <SliderControl v-model="periods" :min="5"   :max="50"   :step="1"     label="$T$ (periods summed)" :decimals="0" />
          <ParamHints :items="[
            { sym: 'B_{t-1}', name: 'Nominal debt', eq: '\\frac{B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}',
              text: 'Dollars of maturing government debt. The surplus bars are real, so they do not move; the price level $P_t = B_{t-1}/\\mathrm{PV}$ rises in proportion to $B_{t-1}$.' },
            { sym: '\\beta', name: 'Discount factor', eq: '\\frac{B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}',
              text: 'Equal to $1/R$, the inverse gross real interest rate (2.3). A higher $\\beta$ shrinks discounting, lifts the later bars and the cumulative PV, and lowers $P_t$. A higher real rate (lower $\\beta$) devalues the surplus stream and raises $P_t$.' },
            { sym: 'T', name: 'Horizon shown (display control)', eq: 'P_t = \\frac{B_{t-1}}{\\sum_{j=0}^{T-1} \\beta^j s_{t+j}}',
              text: 'Not a model parameter: the number of terms the chart sums. The model sums to infinity; a short $T$ leaves out the tail and overstates $P_t$, especially when $\\beta$ is near one.' },
          ]" />

          <div class="result-card">
            <div class="result-row">
              <span class="rl">Total PV(s)</span>
              <span class="rv">{{ totalPV.toFixed(3) }}</span>
            </div>
            <div class="result-row highlight-r">
              <span class="rl">Price Level P = B / PV</span>
              <span class="rv accent-r">{{ impliedP.toFixed(3) }}</span>
            </div>
          </div>

          <p class="hint">💡 Click bars on the chart to edit individual surplus values.</p>
        </div>

        <div class="viz-chart">
          <svg ref="pvSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </section>

    <!-- Visualization 2: Equilibrium Formation Animation -->
    <section class="viz-section">
      <h2 class="viz-title">Equilibrium Formation: Surplus Shock Propagation</h2>
      <p class="prose">
        Watch step-by-step how an unexpected improvement in the fiscal surplus instantly
        re-prices the government's debt — and determines a new, lower price level.
        The animation uses a fixed 20-period horizon, truncating the infinite sum; the omitted
        tail is β<sup>20</sup>·s/(1−β) for a constant surplus, small when β<sup>20</sup> is small.
      </p>
      <VizEquation label="Model computed below" :latex="'\\begin{aligned} s_{t+j} &= \\bar s = 0.5 && \\text{expected surplus path before the news} \\\\ s^{\\text{new}}_{t+j} &= \\bar s + \\Delta s \\cdot \\mathbf{1}\\{ j \\ge k \\} && \\text{news at } t\\text{: surpluses from period } k \\text{ on revised up} \\\\ P_t &= \\frac{B_{t-1}}{\\sum_{j=0}^{19} \\beta^j s_{t+j}} \\;\\to\\; P_t^{\\text{new}} = \\frac{B_{t-1}}{\\sum_{j=0}^{19} \\beta^j s^{\\text{new}}_{t+j}} && \\text{valuation equation (2.7), 20 terms} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="shockT"    :min="1"   :max="15"  :step="1"    label="$k$ (first revised period)" :decimals="0" />
          <SliderControl v-model="shockSize" :min="0.1" :max="1.5"  :step="0.1"  label="$\Delta s$ (size of the revision)" :decimals="1" />
          <SliderControl v-model="debtB"     :min="0.5" :max="8"   :step="0.1"  label="$B_{t-1}$ (nominal debt)" />
          <SliderControl v-model="beta"      :min="0.9" :max="0.999" :step="0.005" label="$\beta$ (discount factor)" />
          <ParamHints :items="[
            { sym: 'k', name: 'Revision start', eq: 's^{\\text{new}}_{t+j} = \\bar s + \\Delta s \\cdot \\mathbf{1}\\{ j \\ge k \\}',
              text: 'First period whose surplus is revised up. News about distant surpluses is discounted by $\\beta^j$, so a later start moves the price level less, but it still moves $P_t$ today, not when the surpluses arrive.' },
            { sym: '\\Delta s', name: 'Size of the news', eq: 's^{\\text{new}}_{t+j} = \\bar s + \\Delta s \\cdot \\mathbf{1}\\{ j \\ge k \\}',
              text: 'How much each surplus from period $k$ on is raised. A bigger revision raises the present value more and makes the price level jump down further at the moment of the announcement.' },
            { sym: 'B_{t-1}', name: 'Nominal debt', eq: 'P_t = \\frac{B_{t-1}}{\\sum_{j=0}^{19} \\beta^j s_{t+j}}',
              text: 'Maturing debt; it scales both the old and the new price level, leaving the percentage jump $P_t^{\\text{new}}/P_t - 1$ unchanged.' },
            { sym: '\\beta', name: 'Discount factor', eq: 'P_t = \\frac{B_{t-1}}{\\sum_{j=0}^{19} \\beta^j s_{t+j}}',
              text: 'Sets how much the future revision is worth today. With $\\beta$ near one, news about far-off surpluses moves $P_t$ almost as much as news about the near term.' },
          ]" />

          <div class="step-label-box">
            <div class="step-number">Step {{ animStep + 1 }} / {{ ANIM_STEPS }}</div>
            <p class="step-text">{{ stepLabels[animStep] }}</p>
          </div>

          <StepAnimator
            :playing="animPlay"
            @update:playing="onPlayPause"
            @step="advanceStep"
            @reset="resetAnim"
          />
        </div>

        <div class="viz-chart">
          <svg ref="animSvgRef" style="width:100%; height:auto;"></svg>
          <div class="step-dots">
            <span
              v-for="i in ANIM_STEPS" :key="i"
              class="step-dot"
              :class="{ active: animStep === i - 1 }"
              @click="animStep = i - 1; drawAnim()"
            ></span>
          </div>
        </div>
      </div>
    </section>

    <!-- Key Equations -->
    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        tag="2.7"
        description="The infinite-horizon government valuation identity: real debt equals PV of all future primary surpluses."
        :highlighted="true"
        purpose="Extends the two-period valuation equation to an infinite horizon, establishing that the price level is anchored by the entire expected future path of government surpluses."
        intuition="Government debt is a perpetual claim on future fiscal resources. The price level at any date t must adjust so that the real value of outstanding debt exactly equals what the government is expected to repay over all future periods, discounted by beta. This is the infinite-horizon heart of the fiscal theory."
        notation="B_{t-1} — nominal government debt from last period; P_t — price level; E_t — conditional expectations operator; beta — discount factor; s_{t+j} — real primary surplus in period t+j"
      />
      <EquationCard
        :latex="'\\hat{v}_t = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j \\tilde{s}_{t+j}'"
        description="Linearized version: proportional deviation of real debt value equals the discounted sum of surplus deviations scaled by steady-state debt (Cochrane's tilde notation, cf. eq. 2.17)."
        purpose="Provides the log-linearized version of the valuation identity, expressing percentage deviations from steady state for easier analytical manipulation."
        intuition="Around steady state, a 1% increase in the present value of surpluses corresponds to a 1% increase in the real value of debt (equivalently, a 1% decrease in the price level). This linearized form is the workhorse for deriving impulse responses and variance decompositions in the fiscal theory."
        notation="v_hat_t — proportional deviation of real debt value B_{t-1}/P_t from steady state; s_tilde_{t+j} — surplus deviation divided by steady-state debt value; beta — discount factor"
      />
      <EquationCard
        :latex="'\\Delta P_t \\approx -\\frac{P_t^2}{B_{t-1}} \\cdot \\Delta \\mathbb{E}_t\\!\\left[\\sum_{j=0}^\\infty \\beta^j s_{t+j}\\right]'"
        description="Instantaneous price jump formula: a surprise increase in expected surpluses lowers the price level proportionally."
        purpose="Shows how surprise revisions to expected fiscal surpluses translate into immediate jumps in the price level -- the fiscal theory's analogue of an asset-price jump on news."
        intuition="Because markets are forward-looking, any new information about future surpluses is immediately capitalized into the price level. Good fiscal news (higher expected surpluses) strengthens the currency and lowers P; bad fiscal news raises P. There is no gradual adjustment -- the price level jumps instantly, just as a stock price jumps on earnings news."
        notation="Delta P_t — change in price level; B_{t-1} — nominal debt; P_t — price level; Delta E_t — revision in expectations (innovation); s_{t+j} — future surplus; beta — discount factor"
      />
    </section>

    <AppendixNotes :chapter="2" />
    <PracticeQuestions :chapter="2" />
    <EquationDrawer :chapter="2" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-section { margin: 40px 0; }
.viz-title { font-size: 1.2rem; font-weight: 700; margin: 0 0 8px; color: var(--text-primary); }
.viz-container { display: grid; grid-template-columns: 290px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 8px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; flex-direction: column; align-items: stretch; }

.result-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 12px; margin-top: 4px; }
.result-row { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 1px solid var(--border); }
.result-row:last-child { border-bottom: none; }
.result-row.highlight-r { background: rgba(193,95,60,0.07); border-radius: 4px; padding: 5px 4px; }
.rl { font-size: 0.8rem; color: var(--text-secondary); }
.rv { font-family: 'JetBrains Mono', monospace; font-weight: 700; }
.rv.accent-r { color: #C15F3C; font-size: 1.1rem; }

.hint { font-size: 0.78rem; color: var(--text-tertiary); margin: 4px 0; }

.step-label-box { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 12px; }
.step-number { font-size: 0.75rem; font-weight: 700; color: var(--accent, #C15F3C); margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.05em; }
.step-text { font-size: 0.83rem; color: var(--text-secondary); margin: 0; line-height: 1.4; }

.step-dots { display: flex; justify-content: center; gap: 8px; margin-top: 8px; }
.step-dot { width: 10px; height: 10px; border-radius: 50%; background: var(--border); cursor: pointer; transition: background 0.2s; }
.step-dot.active { background: #C15F3C; }

.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; }

/* Stack controls above charts when the content column is too narrow (e.g. iPad with sidebar) */
@media (max-width: 1000px) {
  .viz-container { grid-template-columns: 1fr; }
}
</style>
