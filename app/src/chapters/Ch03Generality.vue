<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import PhasePortrait from '../components/PhasePortrait.vue'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'

// ── Viz 1: Long-Term Debt Valuation Surface ──────────────────────────────────
const heatSvgRef = ref<SVGSVGElement>()
const yieldLevel = ref(0.04)   // base yield curve level r
const termSlope  = ref(0.002)  // term premium per year of maturity
const contourOn  = ref(true)

// Bond price: Q(j) = (1 + r + slope*j)^(-j)
function bondPrice(j: number, r: number, slope: number): number {
  const effectiveR = Math.max(0.001, r + slope * j)
  return Math.pow(1 + effectiveR, -j)
}

function drawHeatmap() {
  const el = heatSvgRef.value
  if (!el) return
  const W = el.clientWidth || 680
  const H = 380
  const margin = { top: 30, right: 80, bottom: 55, left: 65 }
  const iW = W - margin.left - margin.right
  const iH = H - margin.top - margin.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  // Grid: maturity j 1..30, yield r 0..0.1
  const maturities = d3.range(1, 31)           // 1..30
  const yields = d3.range(0, 0.105, 0.005)     // 0..0.10 step 0.005

  const x = d3.scaleBand().domain(maturities.map(String)).range([0, iW]).padding(0)
  const y = d3.scaleBand().domain(yields.map(d => d.toFixed(3))).range([iH, 0]).padding(0)

  // Build data grid
  const cells: { j: number; r: number; q: number }[] = []
  for (const j of maturities) {
    for (const r of yields) {
      cells.push({ j, r, q: bondPrice(j, r, termSlope.value) })
    }
  }

  const colorScale = d3.scaleSequential(d3.interpolateViridis).domain([0, 1])

  // Draw cells
  g.selectAll('rect.cell').data(cells).join('rect').attr('class', 'cell')
    .attr('x', d => x(String(d.j))!)
    .attr('y', d => y(d.r.toFixed(3))!)
    .attr('width', x.bandwidth())
    .attr('height', y.bandwidth())
    .attr('fill', d => colorScale(d.q))
    .append('title').text(d => `Maturity ${d.j}, Yield ${(d.r * 100).toFixed(1)}%: Q = ${d.q.toFixed(3)}`)

  // Highlight current yield level
  const closestY = yields.reduce((a, b) => Math.abs(b - yieldLevel.value) < Math.abs(a - yieldLevel.value) ? b : a)
  const hy = y(closestY.toFixed(3))!
  g.append('rect')
    .attr('x', 0).attr('y', hy)
    .attr('width', iW).attr('height', y.bandwidth())
    .attr('fill', 'none').attr('stroke', '#f3df31').attr('stroke-width', 2)

  // Contour overlay (simplified: draw iso-price lines as text annotations)
  if (contourOn.value) {
    [0.9, 0.7, 0.5, 0.3, 0.1].forEach(qTarget => {
      // Find approximate (j, r) pairs where Q ≈ qTarget
      const lineData: { j: number; r: number }[] = []
      for (const j of maturities) {
        // Solve: qTarget = (1 + r + slope*j)^(-j)  →  r = qTarget^(-1/j) - 1 - slope*j
        const rSol = Math.pow(qTarget, -1 / j) - 1 - termSlope.value * j
        if (rSol >= 0 && rSol <= 0.1) {
          lineData.push({ j, r: rSol })
        }
      }
      if (lineData.length < 2) return
      const xC = (d: { j: number }) => x(String(d.j))! + x.bandwidth() / 2
      const yC = (d: { r: number }) => y(
        yields.reduce((a, b) => Math.abs(b - d.r) < Math.abs(a - d.r) ? b : a).toFixed(3)
      )! + y.bandwidth() / 2

      g.append('path').datum(lineData)
        .attr('d', d3.line<{ j: number; r: number }>().x(xC).y(yC as any))
        .attr('fill', 'none').attr('stroke', 'rgba(255,255,255,0.55)').attr('stroke-width', 1.2)
        .attr('stroke-dasharray', '4,3')

      const last = lineData.at(-1)
      if (last) {
        g.append('text').attr('x', xC(last) + 4).attr('y', (yC(last) as number) + 3)
          .attr('font-size', 9).attr('fill', 'rgba(255,255,255,0.8)').text(`Q=${qTarget}`)
      }
    })
  }

  // Axes
  const tickMat = maturities.filter(j => j % 5 === 0)
  g.append('g').attr('transform', `translate(0,${iH})`).call(
    d3.axisBottom(x).tickValues(tickMat.map(String))
  )
  g.append('g').call(
    d3.axisLeft(y).tickValues(yields.filter((_, i) => i % 4 === 0).map(d => d.toFixed(3)))
      .tickFormat(d => `${(+d * 100).toFixed(0)}%`)
  )

  // Axis labels
  g.append('text').attr('x', iW / 2).attr('y', iH + 42)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Maturity j (years)')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -50)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Yield Level r')

  // Color legend bar
  const legendW = 12
  const legendH = iH
  const legendX = iW + 20
  const defs = svg.append('defs')
  const grad = defs.append('linearGradient').attr('id', 'heatGrad').attr('x1', '0').attr('x2', '0').attr('y1', '0').attr('y2', '1')
  d3.range(0, 1.05, 0.1).forEach(t => {
    grad.append('stop').attr('offset', `${t * 100}%`).attr('stop-color', colorScale(1 - t))
  })
  g.append('rect').attr('x', legendX).attr('y', 0).attr('width', legendW).attr('height', legendH)
    .attr('fill', 'url(#heatGrad)').attr('rx', 2)
  g.append('g').attr('transform', `translate(${legendX + legendW}, 0)`)
    .call(d3.axisRight(d3.scaleLinear().domain([1, 0]).range([0, legendH])).ticks(5).tickFormat(d3.format('.1f')))
  g.append('text').attr('x', legendX + legendW / 2).attr('y', -8)
    .attr('text-anchor', 'middle').attr('font-size', 9).attr('fill', 'var(--text-secondary)').text('Q(j)')

  // Current yield annotation
  g.append('text').attr('x', iW / 2).attr('y', -10)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('font-weight', '700').attr('fill', '#f3df31')
    .text(`Current yield level: r = ${(yieldLevel.value * 100).toFixed(1)}%  |  Term slope: ${(termSlope.value * 100).toFixed(2)}%/yr`)
}

// ── Viz 2: Continuous-Time FTPL Phase Portrait ───────────────────────────────
const rRate   = ref(0.04)   // real interest rate
const gRate   = ref(0.02)   // growth rate
const phi     = ref(0.3)    // fiscal rule: ṡ = -φ(b - b*)
const bStar   = ref(2.0)    // debt target b*

// ODE: ḃ = (r-g)b - s,   ṡ = φ(b - b*)  (surpluses rise when debt exceeds target)
// Nullclines:
//   ḃ=0: s = (r-g)b  → upward sloping line in (b,s) plane
//   ṡ=0: b = b*       → vertical line at b*
// Steady state: b=b*, s=(r-g)*b*
// Jacobian [[r-g, -1], [φ, 0]]: trace = r-g, det = φ.
// Asymptotically stable iff trace < 0 and det > 0, i.e. φ > 0 and r < g.
const isStable = computed(() => phi.value > 0 && rRate.value - gRate.value < 0)

const steadyState = computed(() => [{
  x: bStar.value,
  y: (rRate.value - gRate.value) * bStar.value,
  stable: isStable.value,
}])

const bNullcline = computed(() => {
  const rg = rRate.value - gRate.value
  return [{ x: 0, y: 0 }, { x: 5, y: rg * 5 }]
})

const sNullcline = computed(() => [
  { x: bStar.value, y: -0.5 },
  { x: bStar.value, y: 0.8 },
])

// Generate trajectories from different (b, s) starting points
const trajectories = computed(() => {
  const rg = rRate.value - gRate.value
  const dt = 0.02
  const N  = 400
  const starts = [
    { b: 1.2, s: 0.1 }, { b: 3.2, s: 0.15 }, { b: 1.5, s: 0.2 }, { b: 2.8, s: 0.02 },
  ]
  return starts.map(({ b: b0, s: s0 }) => {
    const pts: { x: number; y: number }[] = []
    let b = b0, s = s0
    for (let i = 0; i < N; i++) {
      if (b < -0.5 || b > 6 || s < -0.5 || s > 0.8) break
      pts.push({ x: b, y: s })
      const db = rg * b - s
      const ds = phi.value * (b - bStar.value)
      b += dt * db
      s += dt * ds
    }
    return pts
  })
})

onMounted(() => {
  drawHeatmap()
})

watch([yieldLevel, termSlope, contourOn], drawHeatmap)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number">Chapter 3</span>
      <h1 class="chapter-title">A Bit of Generality</h1>
      <p class="chapter-subtitle">
        Extending the basic framework to long-term debt, multiple maturities, and continuous-time
        dynamics. Bond prices encode fiscal sustainability; phase portraits reveal stability regimes.
      </p>
      <ChapterKeyIntuitions :items="[
        'Long-term bonds introduce bond price Q^(n): a fiscal shock first moves bond prices, then gradually passes through to inflation — speed depends on debt maturity.',
        'Linearized valuation identity: unexpected inflation = news about future surpluses + discount rates + growth, paralleling the Campbell-Shiller decomposition for stocks.',
        'Continuous-time dynamics enable phase portrait analysis — stable manifolds correspond to sustainable fiscal paths, unstable ones to hyperinflation or default.',
        'The FTPL framework works for any debt maturity structure; maturity only shapes the speed and path of fiscal-to-inflation transmission, not the long-run result.',
      ]" />
    </header>

    <!-- Visualization 1: Long-Term Debt Valuation Surface -->
    <section class="viz-section">
      <h2 class="viz-title">Long-Term Debt Valuation Surface — Q(j, r)</h2>
      <p class="prose">
        The heatmap shows bond price Q(j) = (1 + r + κj)^{−j} across maturities j (x-axis) and
        short-end yield levels r (y-axis), where κ is the term-premium slope (with κ = 0 this is
        (1 + r)^{−j}). Dashed contour lines trace iso-price curves.
        The yellow highlight marks the current yield level.
      </p>
      <VizEquation :latex="'Q^{(j)} = \\dfrac{1}{(1+r+\\kappa j)^{j}}'" label="Bond Price" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="yieldLevel" :min="0.001" :max="0.12"  :step="0.005" label="Yield Level r" />
          <SliderControl v-model="termSlope"  :min="0"     :max="0.015" :step="0.001" label="Term Premium Slope κ" unit="/yr" />

          <label class="toggle-row">
            <input type="checkbox" v-model="contourOn" />
            <span>Show iso-price contours</span>
          </label>

          <div class="bond-table">
            <div class="bt-header">Bond Prices at r = {{ (yieldLevel * 100).toFixed(1) }}%</div>
            <div v-for="j in [1, 5, 10, 20, 30]" :key="j" class="bt-row">
              <span class="bt-mat">{{ j }}-yr</span>
              <span class="bt-price">{{ bondPrice(j, yieldLevel, termSlope).toFixed(4) }}</span>
              <div class="bt-bar" :style="{ width: bondPrice(j, yieldLevel, termSlope) * 100 + '%' }"></div>
            </div>
          </div>

          <div class="intuition-box">
            <strong>Key insight:</strong> Long-term bonds are more price-sensitive to yield changes.
            Under FTPL, the <em>market value</em> of the entire bond portfolio constrains the price level —
            not just the face value.
          </div>
        </div>

        <div class="viz-chart">
          <svg ref="heatSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </section>

    <!-- Visualization 2: Continuous-Time Phase Portrait -->
    <section class="viz-section">
      <h2 class="viz-title">Continuous-Time FTPL: Phase Portrait of (b, s)</h2>
      <p class="prose">
        The two-dimensional ODE system: real debt b evolves as ḃ = (r−g)b − s (fiscal equation),
        and surpluses adjust via a fiscal rule ṡ = φ(b − b*) (surpluses rise when debt is above target).
        The steady state is stable only if φ &gt; 0 and r &lt; g; with r &gt; g this rule overshoots and spirals outward.
        Nullclines divide the plane into four quadrants; trajectories show convergence or divergence.
      </p>
      <VizEquation :latex="'\\dot{b}_t = (r - g)\\, b_t - s_t, \\quad \\dot{s}_t = \\phi\\,(b_t - b^*)'" label="Debt ODE" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="rRate"  :min="0.01" :max="0.10" :step="0.005" label="Real Interest Rate r" />
          <SliderControl v-model="gRate"  :min="0.00" :max="0.05" :step="0.005" label="Growth Rate g" />
          <SliderControl v-model="phi"    :min="0.0"  :max="1.0"  :step="0.05"  label="Fiscal Rule φ" />
          <SliderControl v-model="bStar"  :min="0.5"  :max="4.0"  :step="0.1"   label="Debt Target b*" />

          <div class="result-card">
            <div class="result-row">
              <span class="rl">r − g</span>
              <span class="rv">{{ (rRate - gRate).toFixed(3) }}</span>
            </div>
            <div class="result-row">
              <span class="rl">Steady-state s* = (r−g)·b*</span>
              <span class="rv">{{ ((rRate - gRate) * bStar).toFixed(3) }}</span>
            </div>
            <div class="result-row">
              <span class="rl">Stability (φ &gt; 0 and r &lt; g)</span>
              <span class="rv" :style="{ color: isStable ? '#4caf50' : '#e57373' }">
                {{ isStable ? 'Stable' : 'Unstable' }}
              </span>
            </div>
          </div>

          <div class="legend-list">
            <div class="leg-item">
              <span class="leg-line red-dashed"></span> ḃ = 0 nullcline: s = (r−g)b
            </div>
            <div class="leg-item">
              <span class="leg-line blue-dashed"></span> ṡ = 0 nullcline: b = b*
            </div>
            <div class="leg-item">
              <span class="leg-dot green"></span> Steady state (b*, s*)
            </div>
          </div>
        </div>

        <div class="viz-chart">
          <PhasePortrait
            :width="480" :height="400"
            xLabel="Real Debt b"
            yLabel="Primary Surplus s"
            :nullclines="[bNullcline, sNullcline]"
            :trajectories="trajectories"
            :steady-states="steadyState"
            :xDomain="[0, 5]"
            :yDomain="[-0.1, 0.6]"
          />
          <p class="chart-caption">
            Orange trajectories from four initial conditions.
            Red dashed: ḃ=0 nullcline. Blue dashed: ṡ=0 nullcline.
            With only this integral rule the system is stable only if r &lt; g; when r &gt; g debt
            explodes, which is why surpluses must respond to the level of debt strongly enough
            (in Cochrane's terms, for the valuation equation to hold without a price-level adjustment).
          </p>
        </div>
      </div>
    </section>

    <!-- Key Equations -->
    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'v_t = \\mathbb{E}_t \\sum_{j=1}^{\\infty} \\rho^{j-1} \\tilde{s}_{t+j} + \\mathbb{E}_t \\sum_{j=1}^{\\infty} \\rho^{j-1} g_{t+j} - \\mathbb{E}_t \\sum_{j=1}^{\\infty} \\rho^{j-1} \\left(r^n_{t+j} - \\pi_{t+j}\\right)'"
        tag="3.19"
        description="Linearized valuation identity: log debt-to-GDP equals the present value of scaled surpluses plus GDP growth, discounted at the real return on government debt."
        :highlighted="true"
        purpose="Provides the linearized form of the government debt valuation equation, decomposing the value of debt into surplus, growth, and real discount-rate (nominal return less inflation) channels."
        intuition="Iterate the flow identity rho v_{t+1} = v_t + r^n_{t+1} - pi_{t+1} - g_{t+1} - s_tilde_{t+1} (3.17) forward: the value of debt today is high when future surpluses are expected to be high, when future GDP growth is high, and when future real returns (discount rates) are low. Linearizing adds rather than multiplies these effects, so any unexpected change in the value of debt (and hence the price level) can be traced to surplus, growth, or discount-rate news -- Cochrane's workhorse for empirical analysis."
        notation="v_t — log debt-to-GDP ratio; rho — constant of linearization; r^n_{t+j} — log nominal return on the government bond portfolio; pi_{t+j} — inflation rate; g_{t+j} — log GDP growth; s_tilde_{t+j} — surplus-to-GDP ratio scaled by steady-state debt-to-GDP"
      />
      <EquationCard
        :latex="'Q^{(t+j)}_t = \\mathbb{E}_t\\!\\left(\\beta^j \\frac{P_t}{P_{t+j}}\\right)'"
        tag="3.1"
        description="Price at t of a nominal zero-coupon government bond due at t+j: the discounted expected real value of the $1 it pays."
        purpose="Defines the price of a j-period nominal zero-coupon government bond, connecting long-term bond prices to expected future inflation."
        intuition="A bond paying $1 at t+j delivers 1/P_{t+j} goods; discounted at beta^j and expressed in today's dollars, its price is E_t(beta^j P_t/P_{t+j}). Higher expected future inflation lowers long-term bond prices -- which is why, with long-term debt, a fiscal shock can be met by lower bond prices (future inflation) instead of a higher P_t. The market value of the bond portfolio -- not its face value -- enters the debt valuation equation."
        notation="Q^{(t+j)}_t — price at time t of a nominal zero-coupon bond due at t+j; beta — discount factor; P_t — price level; E_t — expectations operator"
      />
      <EquationCard
        :latex="'\\dot{b} = (r - g)\\,b - s, \\quad \\dot{s} = \\phi(b - b^*)'"
        description="Continuous-time ODE system: debt accumulation and fiscal adjustment rule. Steady state at b*, s* = (r−g)b*."
        purpose="Characterizes the joint dynamics of debt and surpluses in continuous time, showing how fiscal rules determine whether the system converges to a stable steady state."
        intuition="Debt grows at rate (r-g) and is paid down by surpluses s. The fiscal rule says the government raises surpluses when debt exceeds its target b*. The Jacobian has trace r-g and determinant phi, so with phi > 0 (passive fiscal policy) the system spirals toward the steady state only when r < g; when r > g this purely cumulative rule overshoots and the spiral explodes. If phi = 0, debt follows an explosive path unless r < g. The phase portrait reveals whether fiscal policy is stabilizing or not."
        notation="b_dot — time derivative of debt-to-GDP ratio; r — real interest rate; g — output growth rate; s — primary surplus-to-GDP ratio; phi — fiscal rule responsiveness; b* — debt target"
      />
    </section>

    <EquationDrawer :chapter="3" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-section { margin: 40px 0; }
.viz-title { font-size: 1.2rem; font-weight: 700; margin: 0 0 8px; color: var(--text-primary); }
.viz-container { display: grid; grid-template-columns: 290px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 10px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }

.toggle-row { display: flex; align-items: center; gap: 8px; font-size: 0.85rem; color: var(--text-secondary); cursor: pointer; }

.bond-table { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 10px; }
.bt-header { font-size: 0.78rem; font-weight: 700; color: var(--text-secondary); margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.04em; }
.bt-row { display: grid; grid-template-columns: 36px 60px 1fr; align-items: center; gap: 8px; margin: 5px 0; }
.bt-mat { font-size: 0.78rem; color: var(--text-tertiary); }
.bt-price { font-family: 'JetBrains Mono', monospace; font-size: 0.82rem; font-weight: 700; color: var(--text-primary); }
.bt-bar { height: 6px; background: linear-gradient(90deg, #C15F3C, #f3df31); border-radius: 3px; transition: width 0.3s; max-width: 100%; }

.intuition-box { background: var(--surface); border-left: 3px solid #26c6da; border-radius: 0 8px 8px 0; padding: 10px 14px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.5; }

.result-card { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; }
.result-row { display: flex; justify-content: space-between; padding: 5px 0; border-bottom: 1px solid var(--border); }
.result-row:last-child { border-bottom: none; }
.rl { font-size: 0.8rem; color: var(--text-secondary); }
.rv { font-family: 'JetBrains Mono', monospace; font-weight: 700; color: var(--text-primary); }

.legend-list { display: flex; flex-direction: column; gap: 6px; }
.leg-item { display: flex; align-items: center; gap: 8px; font-size: 0.8rem; color: var(--text-secondary); }
.leg-line { display: inline-block; width: 28px; height: 2px; border-radius: 1px; flex-shrink: 0; }
.red-dashed { background: repeating-linear-gradient(90deg, #e57373 0, #e57373 4px, transparent 4px, transparent 8px); }
.blue-dashed { background: repeating-linear-gradient(90deg, #64b5f6 0, #64b5f6 4px, transparent 4px, transparent 8px); }
.leg-dot { width: 10px; height: 10px; border-radius: 50%; border: 2px solid #fff; flex-shrink: 0; }
.green { background: #4caf50; }

.chart-caption { font-size: 0.78rem; color: var(--text-tertiary); margin: 6px 0 0; text-align: center; }

.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; }

@media (max-width: 700px) {
  .viz-container { grid-template-columns: 1fr; }
}
</style>
