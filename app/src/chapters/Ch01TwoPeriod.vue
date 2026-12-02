<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import PhasePortrait from '../components/PhasePortrait.vue'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

// ── Viz 1: Price Level Determination ────────────────────────────────────────
const eq1SvgRef = ref<SVGSVGElement>()
const debtB0   = ref(2.0)   // nominal debt B₀
const surplusS1 = ref(1.0)  // surplus s₁

const impliedP1 = computed(() => debtB0.value / surplusS1.value)

function drawEq1() {
  const el = eq1SvgRef.value
  if (!el) return
  const W = el.clientWidth || 600
  const H = 360
  const margin = { top: 30, right: 40, bottom: 55, left: 65 }
  const iW = W - margin.left - margin.right
  const iH = H - margin.top - margin.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  // Fixed axes so slider moves are visible: the surplus line shifts and the debt hyperbola
  // B0/P stretches. When P* = B0/s1 exceeds the axis, an edge marker reports it.
  const Pmax = 10
  const yMax = 3.5
  const x = d3.scaleLinear().domain([0, Pmax]).range([0, iW])
  const y = d3.scaleLinear().domain([0, yMax]).range([iH, 0])
  const fmt = (sc: d3.ScaleLinear<number, number>) => sc.tickFormat(6)

  // Grid (drawn first so curves sit on top)
  g.append('g').attr('class', 'grid')
    .call(d3.axisLeft(y).ticks(5).tickSize(-iW).tickFormat(() => ''))
    .call(s => s.select('.domain').remove())
    .call(s => s.selectAll('line').attr('stroke', 'var(--border)').attr('opacity', 0.5))

  // Axes
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(x).ticks(6).tickFormat(fmt(x)))
  g.append('g').call(d3.axisLeft(y).ticks(5).tickFormat(fmt(y)))

  // Axis labels
  g.append('text').attr('x', iW / 2).attr('y', iH + 42)
    .attr('text-anchor', 'middle').attr('font-size', 13).attr('fill', 'var(--text-secondary)')
    .text('Price level P₁')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -50)
    .attr('text-anchor', 'middle').attr('font-size', 13).attr('fill', 'var(--text-secondary)')
    .text('Real value (goods)')

  // Debt real-value curve: B₀/P (hyperbola), drawn where it fits the plot
  const Pmin = debtB0.value / yMax
  const Prange = d3.range(Pmin, Pmax, (Pmax - Pmin) / 300).concat([Pmax])
  const debtLine = d3.line<number>()
    .x(P => x(P))
    .y(P => y(debtB0.value / P))

  g.append('path').datum(Prange)
    .attr('d', debtLine)
    .attr('fill', 'none').attr('stroke', '#C15F3C').attr('stroke-width', 2.5)

  const Plab = 6
  g.append('text').attr('x', x(Plab)).attr('y', y(debtB0.value / Plab) - 8)
    .attr('text-anchor', 'middle')
    .attr('font-size', 11).attr('fill', '#C15F3C').text('B₀/P  (real value of debt)')

  // Surplus line: horizontal at s₁
  g.append('line')
    .attr('x1', 0).attr('x2', iW)
    .attr('y1', y(surplusS1.value)).attr('y2', y(surplusS1.value))
    .attr('stroke', '#26c6da').attr('stroke-width', 2.5).attr('stroke-dasharray', '8,4')

  g.append('text').attr('x', iW - 4).attr('y', y(surplusS1.value) - 7)
    .attr('text-anchor', 'end').attr('font-size', 11).attr('fill', '#26c6da').text('s₁  (real surplus)')

  // Equilibrium point
  const Peq = impliedP1.value
  if (Peq > Pmax) {
    // Off the axis: arrow at the right edge on the surplus line
    const yy = y(surplusS1.value)
    g.append('path').attr('d', `M${iW - 12},${yy - 7}L${iW},${yy}L${iW - 12},${yy + 7}Z`).attr('fill', '#f3df31')
    g.append('text').attr('x', iW - 16).attr('y', yy + 20)
      .attr('text-anchor', 'end').attr('font-size', 12).attr('font-weight', '700').attr('fill', '#f3df31')
      .text(`P* = ${Peq.toFixed(1)} (off scale)`)
  } else {
    // Vertical dashed line
    g.append('line')
      .attr('x1', x(Peq)).attr('x2', x(Peq))
      .attr('y1', y(0)).attr('y2', y(surplusS1.value))
      .attr('stroke', '#f3df31').attr('stroke-width', 1.5).attr('stroke-dasharray', '4,3')

    // Intersection marker
    g.append('circle')
      .attr('cx', x(Peq)).attr('cy', y(surplusS1.value))
      .attr('r', 7).attr('fill', '#f3df31').attr('stroke', '#fff').attr('stroke-width', 2)

    // Label (flip to the left side near the right edge)
    const flip = x(Peq) > iW - 90
    g.append('text').attr('x', x(Peq) + (flip ? -10 : 10)).attr('y', y(surplusS1.value) + (flip ? 22 : -10))
      .attr('text-anchor', flip ? 'end' : 'start')
      .attr('font-size', 12).attr('font-weight', '700').attr('fill', '#f3df31')
      .text(`P* = ${Peq.toFixed(2)}`)
  }

}

// ── Viz 2: Active vs Passive Policy Phase Diagram ───────────────────────────
const fiscalActive  = ref(0.3)   // fiscal activeness: surplus response to debt
const monetaryActive = ref(0.7)  // monetary activeness: interest rate response to inflation

// Build phase portrait data for the 2×2 policy-regime plane
const policyPoint = computed<{ x: number; y: number }[]>(() => [
  { x: fiscalActive.value, y: monetaryActive.value }
])

// The nullclines in the policy space: threshold lines at (0.5, 0.5)
const policyNullclines = computed(() => [
  // Vertical threshold: fiscal threshold
  [{ x: 0.5, y: 0.0 }, { x: 0.5, y: 1.0 }],
  // Horizontal threshold: monetary threshold
  [{ x: 0.0, y: 0.5 }, { x: 1.0, y: 0.5 }],
])

const policyRegime = computed(() => {
  const fa = fiscalActive.value > 0.5
  const ma = monetaryActive.value > 0.5
  if (fa && ma) return { label: 'Active Fiscal / Active Monetary', color: '#e57373', desc: 'Overdetermined: both policies try to pin the price level — in general no equilibrium exists.' }
  if (fa && !ma) return { label: 'Active Fiscal / Passive Monetary', color: '#C15F3C', desc: 'FTPL region: the valuation equation determines the price level. Monetary policy still sets the interest-rate target and hence expected inflation.' }
  if (!fa && ma) return { label: 'Passive Fiscal / Active Monetary', color: '#26c6da', desc: 'Standard New Keynesian: the φ > 1 rule selects the equilibrium, and surpluses adjust (γ > 0) to whatever price level results.' }
  return { label: 'Passive Fiscal / Passive Monetary', color: '#aaa', desc: 'Indeterminate: neither policy pins the price level (or unexpected inflation) uniquely.' }
})

onMounted(() => {
  drawEq1()
})

watch([debtB0, surplusS1], drawEq1)
</script>

<template>
  <div class="chapter-page">
    <!-- Header -->
    <header class="chapter-header">
      <span class="chapter-number">Chapter 1</span>
      <h1 class="chapter-title">A Two-Period Model</h1>
      <p class="chapter-subtitle">
        The simplest version of the fiscal theory: in a two-period economy, the price level is
        determined by the ratio of nominal debt to the primary surplus.
      </p>
      <ChapterKeyIntuitions :items="[
        'Simplest FTPL case: P = B₀/s₁. The price level equals nominal debt divided by the primary surplus — just as a stock price adjusts so that the value of a given number of shares equals the present value of dividends.',
        'Causality runs from fiscal expectations to prices: a credible promise of higher future surplus lowers the price level today, not tomorrow.',
        '\'Active\' fiscal policy means surpluses do not adjust to validate any price level. That choice — not the money supply — uniquely pins the equilibrium P. (\'Passive\' fiscal policy, s₁ = B₀/P₁ for any P₁, is also a choice, not a budget constraint; Sec. 1.8.)',
        'Higher debt → higher prices; higher surplus → lower prices. The debt valuation equation (an equilibrium condition, not a budget constraint) is the \'exchange rate\' between paper claims and real goods.',
      ]" />
    </header>

    <!-- Visualization 1: P = B/s -->
    <section class="viz-section">
      <h2 class="viz-title">Price Level Determination: P = B₀ / s₁</h2>
      <p class="prose">
        The equilibrium (debt valuation) condition in the final period requires that the real value of
        outstanding debt equals the primary surplus. Cochrane stresses this is not a government budget
        constraint: it holds only at the equilibrium price level (Sec. 1.8). Shift the sliders to move the hyperbolic
        debt curve and the horizontal surplus line; their intersection pins the equilibrium price.
      </p>
      <VizEquation label="Model computed below" :latex="'\\begin{aligned} \\frac{B_0}{P_1} &= s_1 && \\text{valuation equation (1.1)} \\\\ \\Longrightarrow\\;\\; P_1 &= \\frac{B_0}{s_1} && \\text{equilibrium price level (intersection)} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="debtB0"    :min="0.5" :max="5"  :step="0.1"  label="$B_0$ (nominal debt)" />
          <SliderControl v-model="surplusS1" :min="0.1" :max="3"  :step="0.05" label="$s_1$ (real primary surplus)" />
          <ParamHints :items="[
            { sym: 'B_0', name: 'Nominal debt', eq: '\\frac{B_0}{P_1} = s_1',
              text: 'Dollars of one-period bonds coming due on the last day. The government prints $B_0$ dollars to pay them, so more debt with the same surplus raises $P_1$ in proportion: the hyperbola $B_0/P_1$ stretches out.' },
            { sym: 's_1', name: 'Real primary surplus', eq: '\\frac{B_0}{P_1} = s_1',
              text: 'Taxes net of transfers, in goods, that soak up the dollars. A higher $s_1$ moves the dashed line up and slides the intersection left: the price level $P_1 = B_0/s_1$ falls.' },
          ]" />

          <div class="result-card">
            <div class="result-row">
              <span class="result-label">B₀</span>
              <span class="result-val">{{ debtB0.toFixed(2) }}</span>
            </div>
            <div class="result-row">
              <span class="result-label">s₁</span>
              <span class="result-val">{{ surplusS1.toFixed(2) }}</span>
            </div>
            <div class="result-row highlight">
              <span class="result-label">P* = B₀ / s₁</span>
              <span class="result-val accent">{{ impliedP1.toFixed(3) }}</span>
            </div>
            <div class="result-row">
              <span class="result-label">B₀ / P* (real debt)</span>
              <span class="result-val">{{ surplusS1.toFixed(3) }}</span>
            </div>
          </div>

          <div class="intuition-box">
            <strong>Intuition:</strong>
            Higher debt → higher prices (B↑ → P↑).
            Higher surplus → lower prices (s↑ → P↓).
            Price level is the "exchange rate" between paper claims and real goods.
          </div>
        </div>

        <div class="viz-chart">
          <svg ref="eq1SvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </section>

    <!-- Visualization 2: Policy Phase Diagram -->
    <section class="viz-section">
      <h2 class="viz-title">Active vs. Passive Policy Phase Diagram</h2>
      <p class="prose">
        The four-quadrant policy space (Leeper's labels, Sec. 1.9). This is a conceptual map, not a
        simulation: the two sliders are stylized 0–1 indexes, and each side of 0.5 stands for one
        case of the policy rules below. Fiscal policy is passive when surpluses validate
        any change in the real value of debt, including one caused by an arbitrary price level
        (<em>γ</em> = 1 here); it is active when they ignore that part (<em>γ</em> = 0). Monetary policy
        is active when the interest-rate rule satisfies the Taylor principle (<em>φ</em> &gt; 1).
      </p>
      <VizEquation label="Policy rules mapped" :latex="'\\begin{aligned} s_1 &= \\alpha\\,\\frac{B_0}{P_1^*} + \\gamma \\left( \\frac{B_0}{P_1} - \\frac{B_0}{P_1^*} \\right) && \\text{fiscal rule (Sec. 1.9): } \\gamma = 0 \\text{ active (1.13), } \\gamma = 1 \\text{ passive (1.16)} \\\\ i_t &= i_t^* + \\phi\\,(\\pi_t - \\pi_t^*) && \\text{interest-rate rule (Ch. 5, 16): } \\phi > 1 \\text{ active, } \\phi < 1 \\text{ passive} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="fiscalActive"   :min="0" :max="1" :step="0.01"
            label="Fiscal activeness index (stylized; > 0.5 ⇔ $\gamma = 0$)" />
          <SliderControl v-model="monetaryActive" :min="0" :max="1" :step="0.01"
            label="Monetary activeness index (stylized; > 0.5 ⇔ $\phi > 1$)" />
          <ParamHints :items="[
            { sym: '\\gamma', name: 'Fiscal activeness (stylized index)', eq: 's_1 = \\alpha\\,\\frac{B_0}{P_1^*} + \\gamma \\left( \\frac{B_0}{P_1} - \\frac{B_0}{P_1^*} \\right)',
              text: 'A 0–1 position on the map, not a value of $\\gamma$. Above 0.5 means $\\gamma = 0$ (active): surpluses repay debt $B_0$ but ignore value changes from an arbitrary price level, so $B_0/P_1 = s_1$ has one solution. Below 0.5 means passive: $\\gamma = 1$ here, $s_1 = B_0/P_1$ for any $P_1$ (any $\\gamma > 0$ in the intertemporal model of Ch. 5), which leaves $P_1$ undetermined.' },
            { sym: '\\phi', name: 'Monetary activeness (stylized index)', eq: 'i_t = i_t^* + \\phi\\,(\\pi_t - \\pi_t^*)',
              text: 'A 0–1 position on the map, not a value of $\\phi$. Above 0.5 stands for $\\phi > 1$ (Taylor principle: rates move more than one for one with inflation off the target, an active rule); below 0.5 stands for $\\phi < 1$, including an interest-rate peg (passive).' },
          ]" />

          <div class="regime-card" :style="{ borderColor: policyRegime.color }">
            <div class="regime-badge" :style="{ background: policyRegime.color }">
              {{ policyRegime.label }}
            </div>
            <p class="regime-desc">{{ policyRegime.desc }}</p>
          </div>

          <div class="quadrant-legend">
            <div class="quad-item" style="border-color:#C15F3C;">
              <span class="quad-dot" style="background:#C15F3C;"></span>
              <span>AF/PM — FTPL</span>
            </div>
            <div class="quad-item" style="border-color:#26c6da;">
              <span class="quad-dot" style="background:#26c6da;"></span>
              <span>PF/AM — New Keynesian</span>
            </div>
            <div class="quad-item" style="border-color:#e57373;">
              <span class="quad-dot" style="background:#e57373;"></span>
              <span>AF/AM — No equilibrium</span>
            </div>
            <div class="quad-item" style="border-color:#aaa;">
              <span class="quad-dot" style="background:#aaa;"></span>
              <span>PF/PM — Indeterminate</span>
            </div>
          </div>
        </div>

        <div class="viz-chart phase-chart">
          <PhasePortrait
            :width="460" :height="380"
            xLabel="Fiscal activeness index (active: γ = 0 →)"
            yLabel="Monetary activeness index (active: φ > 1 ↑)"
            :nullclines="policyNullclines"
            :trajectories="[policyPoint]"
            :steady-states="[{ x: fiscalActive, y: monetaryActive, stable: policyRegime.color === '#C15F3C' }]"
            :xDomain="[0, 1]"
            :yDomain="[0, 1]"
          >
            <!-- Quadrant labels, laid over the plot area by PhasePortrait's slot -->
            <div class="quadrant-labels">
              <div class="ql top-left" style="color:#26c6da;">NK Standard<br><small>PF / AM</small></div>
              <div class="ql top-right" style="color:#e57373;">Overdetermined<br><small>AF / AM</small></div>
              <div class="ql bot-left" style="color:#aaa;">Indeterminate<br><small>PF / PM</small></div>
              <div class="ql bot-right" style="color:#C15F3C;">FTPL<br><small>AF / PM</small></div>
            </div>
          </PhasePortrait>
        </div>
      </div>
    </section>

    <!-- Key Equations -->
    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'\\frac{B_0}{P_1} = s_1'"
        tag="1.1"
        description="The last-day debt valuation equation: real value of debt equals the surplus. An equilibrium condition, not a budget constraint (Sec. 1.8)."
        :highlighted="true"
        purpose="Determines the price level in a one-period economy: P adjusts so the real value of nominal debt equals the government surplus."
        intuition="Debt B_0 is predetermined and promises dollars; people do not want to hold money after the last day, so the money printed to redeem B_0 must be soaked up by real surpluses s_1. The price level P_1 adjusts to make B_0/P_1 = s_1. More debt or less surplus means higher prices."
        notation="B_0 — nominal government debt; P_1 — price level; s_1 — real primary surplus"
      />
      <EquationCard
        :latex="'\\frac{B_{-1}}{P_0} = s_0 + \\beta\\, \\mathbb{E}_0(s_1)'"
        tag="1.5"
        description="The time-0 valuation equation: debt is backed by current and discounted future surpluses."
        purpose="Extends the one-period identity to two periods: the real value of inherited debt equals the current surplus plus the discounted expected future surplus."
        intuition="Bondholders hold claims on the government that span two periods. The price level at time 0 must adjust so that the real value of those claims equals the total fiscal backing -- today's surplus plus the discounted value of tomorrow's expected surplus. This is the first multi-period version of the FTPL equation."
        notation="B_{-1} — nominal debt inherited from the past; P_0 — current price level; s_0 — current real surplus; beta — discount factor; E_0(s_1) — expected future surplus"
      />
      <EquationCard
        :latex="'\\frac{1}{1+i_0} = \\beta\\, \\mathbb{E}_0\\!\\left(\\frac{P_0}{P_1}\\right)'"
        tag="1.9"
        description="Fisher equation / bond pricing: nominal return equals real return times expected inflation."
        purpose="Links the nominal interest rate to the discount factor and expected inflation, establishing how bond prices reflect expected future price-level changes."
        intuition="A bond that costs 1/(1+i) today pays 1 unit of currency tomorrow. In real terms, that unit buys 1/P_1 goods. Equilibrium requires that this discounted real payoff matches the bond price. Higher expected inflation (higher P_1/P_0) means lower real returns, so nominal rates must rise to compensate -- the Fisher effect."
        notation="i_0 — nominal interest rate; beta — household discount factor (time preference); P_0 — current price level; P_1 — future price level"
      />
    </section>

    <AppendixNotes :chapter="1" />
    <PracticeQuestions :chapter="1" />
    <EquationDrawer :chapter="1" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-section { margin: 40px 0; }
.viz-title { font-size: 1.2rem; font-weight: 700; margin: 0 0 8px; color: var(--text-primary); }
.viz-container { display: grid; grid-template-columns: 300px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 8px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; flex-direction: column; }

.result-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 12px; margin-top: 8px; }
.result-row { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 1px solid var(--border); }
.result-row:last-child { border-bottom: none; }
.result-row.highlight { background: rgba(193,95,60,0.07); border-radius: 4px; padding: 5px 4px; }
.result-label { font-size: 0.8rem; color: var(--text-secondary); }
.result-val { font-family: 'JetBrains Mono', monospace; font-weight: 700; color: var(--text-primary); }
.result-val.accent { color: #C15F3C; font-size: 1.1rem; }

.intuition-box { background: var(--surface); border-left: 3px solid #C15F3C; border-radius: 0 8px 8px 0; padding: 10px 14px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.5; }

.regime-card { border: 2px solid; border-radius: 8px; padding: 12px; margin-top: 8px; transition: border-color 0.3s; }
.regime-badge { color: #fff; border-radius: 4px; padding: 4px 8px; font-size: 0.8rem; font-weight: 700; margin-bottom: 8px; display: inline-block; }
.regime-desc { font-size: 0.82rem; color: var(--text-secondary); margin: 0; line-height: 1.4; }

.quadrant-legend { display: flex; flex-direction: column; gap: 6px; margin-top: 8px; }
.quad-item { display: flex; align-items: center; gap: 8px; border: 1px solid; border-radius: 6px; padding: 5px 8px; font-size: 0.78rem; color: var(--text-secondary); }
.quad-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }

.phase-chart { position: relative; }
.quadrant-labels { display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; height: 100%; }
.ql { font-size: 0.72rem; font-weight: 600; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; opacity: 0.7; }
.top-left { grid-column: 1; grid-row: 1; }
.top-right { grid-column: 2; grid-row: 1; }
.bot-left { grid-column: 1; grid-row: 2; }
.bot-right { grid-column: 2; grid-row: 2; }

.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; }

/* Stack controls above charts when the content column is too narrow (e.g. iPad with sidebar) */
@media (max-width: 1000px) {
  .viz-container { grid-template-columns: 1fr; }
}
@media (max-width: 520px) {
  .quadrant-labels { display: none; }
}
</style>
