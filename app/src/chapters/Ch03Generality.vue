<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount, watch } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import ParamHints from '../components/ParamHints.vue'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'

// ── Viz 1: Long-Term Debt Valuation Surface ──────────────────────────────────
const heatSvgRef = ref<SVGSVGElement>()
const yieldLevel = ref(0.04)   // yield-curve level ȳ
const termSlope  = ref(0.002)  // yield-curve slope ξ (extra yield per year of maturity)
const contourOn  = ref(true)

// Stylized (illustrative) yield curve y(j) = ȳ + ξ·j and zero-coupon price Q(j) = (1 + y(j))^(-j).
// With ξ = 0 this is the book's constant-rate case of (3.1): Q(j) = (β/(1+π))^j, 1 + ȳ = (1+π)/β.
function bondPrice(j: number, r: number, slope: number): number {
  const effectiveR = Math.max(0, r + slope * j)
  return Math.pow(1 + effectiveR, -j)
}

// Grid shared by the heatmap and the yield slider (0% .. 12% in 0.5% steps)
const Y_STEP = 0.005
const yields = d3.range(0, 25).map(i => +(i * Y_STEP).toFixed(3))
const maturities = d3.range(1, 31)           // 1..30 years

function drawHeatmap() {
  const el = heatSvgRef.value
  if (!el) return
  // Keep a readable minimum geometry; the viewBox scales it down on narrow screens.
  const W = Math.max(el.clientWidth || 680, 520)
  const H = 380
  const margin = { top: 30, right: 70, bottom: 50, left: 62 }
  const iW = W - margin.left - margin.right
  const iH = H - margin.top - margin.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const x = d3.scaleBand().domain(maturities.map(String)).range([0, iW]).padding(0)
  const y = d3.scaleBand().domain(yields.map(d => d.toFixed(3))).range([iH, 0]).padding(0)
  // Continuous pixel position of a yield (cell k is centred on k * Y_STEP)
  const yPix = (r: number) => iH - (r / Y_STEP + 0.5) * y.bandwidth()
  const xMid = (j: number) => x(String(j))! + x.bandwidth() / 2

  const cells: { j: number; r: number; q: number }[] = []
  for (const j of maturities) {
    for (const r of yields) cells.push({ j, r, q: bondPrice(j, r, termSlope.value) })
  }

  const colorScale = d3.scaleSequential(d3.interpolateViridis).domain([0, 1])

  g.selectAll('rect.cell').data(cells).join('rect').attr('class', 'cell')
    .attr('x', d => x(String(d.j))!)
    .attr('y', d => y(d.r.toFixed(3))!)
    .attr('width', x.bandwidth())
    .attr('height', y.bandwidth())
    .attr('fill', d => colorScale(d.q))
    .append('title').text(d => `Maturity ${d.j} yr, level ȳ = ${(d.r * 100).toFixed(1)}%: Q = ${d.q.toFixed(3)}`)

  // Highlight the current yield level (slider moves on the same 0.5% grid)
  const closestY = yields.reduce((a, b) => Math.abs(b - yieldLevel.value) < Math.abs(a - yieldLevel.value) ? b : a)
  g.append('rect')
    .attr('x', 0).attr('y', y(closestY.toFixed(3))!)
    .attr('width', iW).attr('height', y.bandwidth())
    .attr('fill', 'none').attr('stroke', '#f3df31').attr('stroke-width', 2)

  // Iso-price contours: solve q = (1 + ȳ + ξj)^(-j) for ȳ at each maturity
  if (contourOn.value) {
    const rMax = yields[yields.length - 1]
    ;[0.9, 0.7, 0.5, 0.3, 0.1].forEach(qTarget => {
      const lineData: { j: number; r: number }[] = []
      for (const j of maturities) {
        const rSol = Math.pow(qTarget, -1 / j) - 1 - termSlope.value * j
        if (rSol >= 0 && rSol <= rMax) lineData.push({ j, r: rSol })
      }
      if (lineData.length < 2) return
      g.append('path').datum(lineData)
        .attr('d', d3.line<{ j: number; r: number }>().x(d => xMid(d.j)).y(d => yPix(d.r)))
        .attr('fill', 'none').attr('stroke', 'rgba(255,255,255,0.6)').attr('stroke-width', 1.2)
        .attr('stroke-dasharray', '4,3')
      // Label at the middle of the contour, with a dark halo so it reads on any cell colour
      const mid = lineData[Math.floor(lineData.length / 2)]
      g.append('text').attr('x', xMid(mid.j) + 4).attr('y', yPix(mid.r) - 4)
        .attr('font-size', 10).attr('fill', '#fff')
        .attr('stroke', 'rgba(0,0,0,0.65)').attr('stroke-width', 3).attr('paint-order', 'stroke')
        .text(`Q = ${qTarget}`)
    })
  }

  // Axes
  g.append('g').attr('transform', `translate(0,${iH})`).call(
    d3.axisBottom(x).tickValues(['1', ...maturities.filter(j => j % 5 === 0).map(String)])
  )
  g.append('g').call(
    d3.axisLeft(y).tickValues(yields.filter((_, i) => i % 4 === 0).map(d => d.toFixed(3)))
      .tickFormat(d => `${(+d * 100).toFixed(0)}%`)
  )

  g.append('text').attr('x', iW / 2).attr('y', iH + 40)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Maturity j (years)')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -46)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Yield-curve level ȳ')

  // Colour legend
  const legendW = 12
  const legendX = iW + 16
  const defs = svg.append('defs')
  const grad = defs.append('linearGradient').attr('id', 'ch3HeatGrad').attr('x1', '0').attr('x2', '0').attr('y1', '0').attr('y2', '1')
  d3.range(0, 1.05, 0.1).forEach(t => {
    grad.append('stop').attr('offset', `${t * 100}%`).attr('stop-color', colorScale(1 - t))
  })
  g.append('rect').attr('x', legendX).attr('y', 0).attr('width', legendW).attr('height', iH)
    .attr('fill', 'url(#ch3HeatGrad)').attr('rx', 2)
  g.append('g').attr('transform', `translate(${legendX + legendW}, 0)`)
    .call(d3.axisRight(d3.scaleLinear().domain([1, 0]).range([0, iH])).ticks(5).tickFormat(d3.format('.1f')))
  g.append('text').attr('x', legendX + legendW / 2).attr('y', -8)
    .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('Q(j)')

  g.append('text').attr('x', iW / 2).attr('y', -12)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('font-weight', '700').attr('fill', '#f3df31')
    .text(`ȳ = ${(yieldLevel.value * 100).toFixed(1)}%  ·  slope ξ = ${(termSlope.value * 100).toFixed(2)} pp per year of maturity`)
}

// ── Viz 2: Continuous-Time FTPL Phase Portrait ───────────────────────────────
const phaseSvgRef = ref<SVGSVGElement>()
const rRate   = ref(0.04)   // real interest rate
const gRate   = ref(0.02)   // growth rate
const thetaSb     = ref(0.3)    // surplus-adjustment rule ṡ = θ_sb (b − b*) (illustrative)
const bStar   = ref(2.0)    // debt target b*

// ODE: ḃ = (r-g)b - s  (book (5.43) db/dt = r b − s̃, with GDP growth g),
//      ṡ = θ_sb (b - b*)  (illustrative integral rule: surpluses keep rising while debt exceeds target)
// Nullclines:
//   ḃ=0: s = (r-g)b  → line through the origin in the (b,s) plane
//   ṡ=0: b = b*       → vertical line at b*
// Steady state: b=b*, s=(r-g)*b*
// Jacobian [[r-g, -1], [θ_sb, 0]]: trace = r-g, det = θ_sb.
// Asymptotically stable iff trace < 0 and det > 0, i.e. θ_sb > 0 and r < g.
const isStable = computed(() => thetaSb.value > 0 && rRate.value - gRate.value < 0)

const X_DOM: [number, number] = [0, 5]
const TRAJ_COLORS = ['#e8925c', '#4caf50', '#ab47bc', '#26c6da']
const STARTS = [
  { b: 1.2, s: 0.1 }, { b: 3.2, s: 0.15 }, { b: 1.5, s: 0.2 }, { b: 2.8, s: 0.02 },
]

// Integrate with RK4 (explicit Euler would spuriously inflate the oscillation).
// Horizon: up to 150 years, but at most 3 cycles so fast spirals stay legible.
const trajectories = computed(() => {
  const rg = rRate.value - gRate.value
  const f = thetaSb.value
  const bs = bStar.value
  const disc = f - (rg * rg) / 4
  const T = disc > 0 ? Math.min(150, 3 * (2 * Math.PI) / Math.sqrt(disc)) : 150
  const dt = 0.05
  const N = Math.ceil(T / dt)
  const deriv = (b: number, s: number) => [rg * b - s, f * (b - bs)]
  return STARTS.map(({ b: b0, s: s0 }) => {
    const pts: { x: number; y: number }[] = [{ x: b0, y: s0 }]
    let b = b0, s = s0
    for (let i = 0; i < N; i++) {
      const [k1b, k1s] = deriv(b, s)
      const [k2b, k2s] = deriv(b + dt / 2 * k1b, s + dt / 2 * k1s)
      const [k3b, k3s] = deriv(b + dt / 2 * k2b, s + dt / 2 * k2s)
      const [k4b, k4s] = deriv(b + dt * k3b, s + dt * k3s)
      b += dt / 6 * (k1b + 2 * k2b + 2 * k3b + k4b)
      s += dt / 6 * (k1s + 2 * k2s + 2 * k3s + k4s)
      if (i % 4 === 3) pts.push({ x: b, y: s })
      // stop well outside the plotted window (the clip path hides the overshoot)
      if (b < -3 || b > 8 || s < -1.5 || s > 2) break
    }
    return pts
  })
})

function drawPhase() {
  const el = phaseSvgRef.value
  if (!el) return
  const W = Math.max(el.clientWidth || 520, 440)
  const H = 400
  const margin = { top: 26, right: 20, bottom: 48, left: 58 }
  const iW = W - margin.left - margin.right
  const iH = H - margin.top - margin.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()
  const defs = svg.append('defs')
  defs.append('clipPath').attr('id', 'ch3PhaseClip')
    .append('rect').attr('width', iW).attr('height', iH)
  TRAJ_COLORS.forEach((c, i) => {
    defs.append('marker').attr('id', `ch3Arrow${i}`).attr('viewBox', '0 0 10 10')
      .attr('refX', 8).attr('refY', 5).attr('markerWidth', 7).attr('markerHeight', 7)
      .attr('orient', 'auto-start-reverse')
      .append('path').attr('d', 'M0,0 L10,5 L0,10 z').attr('fill', c)
  })

  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)
  // Surplus axis adapts to the orbits (which scale with √θ_sb), within [-1.5, 1.5]
  const visible = trajectories.value.flat().filter(p => p.x >= X_DOM[0] && p.x <= X_DOM[1])
  const sLo = Math.max(-1.5, Math.min(-0.2, d3.min(visible, p => p.y) ?? 0))
  const sHi = Math.min(1.5, Math.max(0.6, d3.max(visible, p => p.y) ?? 0))
  const x = d3.scaleLinear().domain(X_DOM).range([0, iW])
  const y = d3.scaleLinear().domain([sLo, sHi]).range([iH, 0]).nice()
  const yDom = y.domain()

  // Grid + axes
  g.append('g').attr('stroke', 'var(--border)').attr('stroke-opacity', 0.5)
    .selectAll('line').data(y.ticks(8)).join('line')
    .attr('x1', 0).attr('x2', iW).attr('y1', d => y(d)).attr('y2', d => y(d))
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', y(0)).attr('y2', y(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 1)
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(x).ticks(6))
  g.append('g').call(d3.axisLeft(y).ticks(8).tickFormat(d3.format('.1f')))
  g.append('text').attr('x', iW / 2).attr('y', iH + 40).attr('text-anchor', 'middle')
    .attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Real debt b (ratio to GDP)')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -44)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)')
    .text('Primary surplus s (ratio to GDP)')

  const plot = g.append('g').attr('clip-path', 'url(#ch3PhaseClip)')
  const rg = rRate.value - gRate.value
  const sStar = rg * bStar.value

  // Nullclines
  plot.append('line')
    .attr('x1', x(X_DOM[0])).attr('y1', y(rg * X_DOM[0])).attr('x2', x(X_DOM[1])).attr('y2', y(rg * X_DOM[1]))
    .attr('stroke', '#e57373').attr('stroke-width', 2).attr('stroke-dasharray', '6,4')
  plot.append('line')
    .attr('x1', x(bStar.value)).attr('x2', x(bStar.value)).attr('y1', 0).attr('y2', iH)
    .attr('stroke', '#64b5f6').attr('stroke-width', 2).attr('stroke-dasharray', '6,4')
  // Nullcline labels (kept inside the plot)
  const sAtRight = rg * X_DOM[1]
  const lblY = Math.min(Math.max(y(sAtRight) - 6, 12), iH - 6)
  const halo = (t: d3.Selection<SVGTextElement, unknown, null, undefined>) =>
    t.attr('stroke', 'var(--surface)').attr('stroke-width', 3).attr('paint-order', 'stroke')
  plot.append('text').attr('x', iW - 4).attr('y', lblY).attr('text-anchor', 'end')
    .attr('font-size', 11).attr('fill', '#e57373').text('ḃ = 0').call(halo)
  const nearRight = x(bStar.value) > iW - 50
  plot.append('text').attr('x', x(bStar.value) + (nearRight ? -5 : 5)).attr('y', 14)
    .attr('text-anchor', nearRight ? 'end' : 'start')
    .attr('font-size', 11).attr('fill', '#64b5f6').text('ṡ = 0').call(halo)

  // Trajectories with start dots and direction arrows
  const line = d3.line<{ x: number; y: number }>().x(d => x(d.x)).y(d => y(d.y))
  trajectories.value.forEach((traj, i) => {
    const c = TRAJ_COLORS[i % TRAJ_COLORS.length]
    plot.append('path').datum(traj).attr('d', line)
      .attr('fill', 'none').attr('stroke', c).attr('stroke-width', 1.6).attr('opacity', 0.9)
      .attr('marker-end', `url(#ch3Arrow${i})`)
    plot.append('circle').attr('cx', x(traj[0].x)).attr('cy', y(traj[0].y)).attr('r', 3.5)
      .attr('fill', 'var(--surface)').attr('stroke', c).attr('stroke-width', 1.6)
  })

  // Steady state (clamped into view with a note if it lies outside the window)
  const ssInside = sStar >= yDom[0] && sStar <= yDom[1]
  if (ssInside) {
    g.append('circle').attr('cx', x(bStar.value)).attr('cy', y(sStar)).attr('r', 6)
      .attr('fill', isStable.value ? '#4caf50' : '#e57373').attr('stroke', '#fff').attr('stroke-width', 2)
  }

  // Regime note
  const note = thetaSb.value === 0
    ? 'No surplus response: s stays put, debt drifts along ḃ = (r−g)b − s'
    : isStable.value
      ? 'Stable: paths spiral into (b*, s*)'
      : Math.abs(rg) < 1e-9
        ? 'r = g: closed orbits around (b*, s*), no convergence'
        : 'Unstable (r > g): paths spiral away from (b*, s*)'
  g.append('text').attr('x', 0).attr('y', -9).attr('font-size', 11).attr('font-weight', 600)
    .attr('fill', isStable.value ? '#4caf50' : '#e57373')
    .text(note + (ssInside ? '' : `  (s* = ${sStar.toFixed(2)} is off-chart)`))
}

let resizeObs: ResizeObserver | null = null
onMounted(() => {
  drawHeatmap()
  drawPhase()
  resizeObs = new ResizeObserver(() => { drawHeatmap(); drawPhase() })
  const hp = heatSvgRef.value?.parentElement
  const pp = phaseSvgRef.value?.parentElement
  if (hp) resizeObs.observe(hp)
  if (pp) resizeObs.observe(pp)
})
onBeforeUnmount(() => resizeObs?.disconnect())

watch([yieldLevel, termSlope, contourOn], drawHeatmap)
watch([rRate, gRate, thetaSb, bStar], drawPhase)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number">Chapter 3</span>
      <h1 class="chapter-title">A Bit of Generality</h1>
      <p class="chapter-subtitle">
        Extending the basic framework to long-term debt, ratios to GDP, risk and discounting, money,
        linearized identities, and continuous time. With long-term debt, bond prices can absorb fiscal news,
        so inflation can be drawn out rather than a one-time price-level jump.
      </p>
      <ChapterKeyIntuitions :items="[
        'With long-term debt the real market value of debt, with bond prices set by expected future inflation (3.1), equals the present value of surpluses (3.3): a fiscal shock can be met by lower bond prices, i.e. expected future inflation, instead of a jump in the current price level.',
        'Linearized valuation identity (3.19)–(3.20): unexpected inflation reflects news about future surpluses, GDP growth and real discount rates (returns on government debt), paralleling the Campbell–Shiller decomposition for stocks.',
        'The theory works for any maturity structure; maturity shapes the timing of inflation. With geometric maturity ω, a surplus shock pins down a maturity-weighted sum of current and future inflation (3.23), not just inflation today.',
        'Continuous time (§3.6) gives the same valuation and flow identities (e.g. the debt flow (3.39)) and shifts attention from instantaneous price jumps to drawn-out inflation.',
      ]" />
    </header>

    <!-- Visualization 1: Long-Term Debt Valuation Surface -->
    <section class="viz-section">
      <h2 class="viz-title">Long-Term Debt Valuation Surface — Q(j, ȳ)</h2>
      <p class="prose">
        The heatmap shows the price Q<sup>(j)</sup> of a zero-coupon bond paying $1 in j years, across
        maturities j (x-axis) and yield-curve levels ȳ (y-axis), on an illustrative straight-line yield curve
        y<sup>(j)</sup> = ȳ + ξj with slope ξ. With ξ = 0 the curve is flat, which is the book's
        constant-rate case of (3.1). These are the prices that mark long-term debt to market in the valuation
        equation (3.3). Dashed lines are iso-price contours; the yellow band marks the current level ȳ.
      </p>
      <VizEquation label="Stylized bond prices computed below (illustrative yield curve)" :latex="'\\begin{aligned} Q^{(j)} &= \\big(1 + y^{(j)}\\big)^{-j} && \\text{zero-coupon bond, pays \\$1 at } j \\\\ y^{(j)} &= \\bar y + \\xi\\, j && \\text{stylized yield curve} \\\\ \\xi = 0:\\;\\; Q^{(j)} &= \\Big(\\tfrac{\\beta}{1+\\pi}\\Big)^{j} && \\text{flat: book (3.1), } 1 + \\bar y = \\tfrac{1+\\pi}{\\beta} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="yieldLevel" :min="0" :max="0.12"  :step="0.005" label="$\bar y$ (yield-curve level)" />
          <SliderControl v-model="termSlope"  :min="0" :max="0.015" :step="0.001" label="$\xi$ (yield-curve slope)" unit="/yr" />

          <label class="toggle-row">
            <input type="checkbox" v-model="contourOn" />
            <span>Show iso-price contours</span>
          </label>

          <div class="bond-table">
            <div class="bt-header">Bond Prices at <span style="text-transform:none">ȳ</span> = {{ (yieldLevel * 100).toFixed(1) }}%</div>
            <div v-for="j in [1, 5, 10, 20, 30]" :key="j" class="bt-row">
              <span class="bt-mat">{{ j }}-yr</span>
              <span class="bt-price">{{ bondPrice(j, yieldLevel, termSlope).toFixed(4) }}</span>
              <div class="bt-bar" :style="{ width: bondPrice(j, yieldLevel, termSlope) * 100 + '%' }"></div>
            </div>
          </div>

          <div class="intuition-box">
            <strong>Key insight:</strong> Long-term bonds are more price-sensitive to yield changes.
            In the valuation equation (3.3) the <em>market value</em> Σ<sub>j</sub> Q<sup>(t+j)</sup>B<sup>(t+j)</sup>
            of the whole bond portfolio, not its face value, is set against the present value of surpluses.
          </div>
        </div>

        <div class="viz-chart">
          <svg ref="heatSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <ParamHints class="hints-span" :items="[
          { sym: '\\bar y', name: 'Yield-curve level', eq: 'y^{(j)} = \\bar y + \\xi\\, j',
            text: 'The yield common to every maturity before the slope is added (a nominal yield; in the flat case $1+\\bar y = (1+\\pi)/\\beta$). Raising $\\bar y$ moves the yellow band up and lowers every bond price; long maturities fall most in percentage terms, because the yield compounds $j$ times in $Q^{(j)} = (1+y^{(j)})^{-j}$.' },
          { sym: '\\xi', name: 'Yield-curve slope (illustrative)', eq: 'y^{(j)} = \\bar y + \\xi\\, j',
            text: 'Extra yield per year of maturity, so a $j$-year bond is discounted at $\\bar y + \\xi j$. A stylized index, not a book parameter. A steeper slope makes long bonds much cheaper while the 1-year bond barely moves, pulling the iso-price contours toward shorter maturities. $\\xi = 0$ is the flat curve of (3.1).' },
        ]" />
      </div>
    </section>

    <!-- Visualization 2: Continuous-Time Phase Portrait -->
    <section class="viz-section">
      <h2 class="viz-title">Continuous-Time FTPL: Phase Portrait of (b, s)</h2>
      <p class="prose">
        A two-dimensional ODE in the debt-to-GDP ratio b and the surplus-to-GDP ratio s. Debt follows the
        book's continuous-time flow condition (5.43), db/dt = rb − s̃, written as a ratio to GDP growing
        at rate g. Surpluses follow an <em>illustrative</em> integral rule (not the book's): they keep rising at
        rate θ<sub>sb</sub>(b − b*) while debt is above the target b*. The steady state is stable only if
        θ<sub>sb</sub> &gt; 0 and r &lt; g; with r &gt; g this rule overshoots and paths spiral outward.
        The nullclines split the plane into four regions; trajectories show convergence or divergence.
      </p>
      <VizEquation label="Model simulated below (surplus rule illustrative)" :latex="'\\begin{aligned} \\dot b_t &= (r - g)\\, b_t - s_t && \\text{debt/GDP flow: (5.43) with growth, } r \\to r - g \\\\ \\dot s_t &= \\theta_{sb}\\,(b_t - b^*) && \\text{surplus rule (illustrative, integral)} \\\\ s^* &= (r - g)\\, b^* && \\text{steady state } (b^*, s^*) \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="rRate"  :min="0.01" :max="0.10" :step="0.005" label="$r$ (real interest rate)" />
          <SliderControl v-model="gRate"  :min="0.00" :max="0.05" :step="0.005" label="$g$ (GDP growth rate)" />
          <SliderControl v-model="thetaSb" :min="0.0"  :max="1.0"  :step="0.05"  label="$\theta_{sb}$ (surplus response)" />
          <SliderControl v-model="bStar"  :min="0.5"  :max="4.0"  :step="0.1"   label="$b^*$ (debt target)" />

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
              <span class="rl">Stability (θ<sub>sb</sub> &gt; 0 and r &lt; g)</span>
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
          <svg ref="phaseSvgRef" style="width:100%; height:auto;"></svg>
          <p class="chart-caption">
            Four paths start at the hollow dots; arrows show the direction of motion (up to 150 years,
            at most three cycles). Red dashed: ḃ = 0 nullcline. Blue dashed: ṡ = 0 nullcline.
            With only this integral rule the system is stable only if r &lt; g; when r &gt; g debt
            explodes. The book's passive rule instead ties the <em>level</em> of surpluses to debt,
            s̃<sub>t</sub> = s<sub>0,t</sub> + γb<sub>t</sub> (5.45): any γ &gt; 0 makes debt grow more slowly
            than the discount rate, so the valuation equation holds, and γ &ge; r − g keeps the ratio bounded.
          </p>
        </div>
        <ParamHints class="hints-span" :items="[
          { sym: 'r', name: 'Real interest rate', eq: '\\dot b_t = (r - g)\\, b_t - s_t',
            text: 'Rate at which existing debt compounds. Pushing $r$ above $g$ makes debt feed on itself: the trace $r-g$ of the system turns positive, the steady state becomes unstable and paths spiral outward. It also raises the steady-state surplus $s^* = (r-g)b^*$.' },
          { sym: 'g', name: 'GDP growth rate', eq: '\\dot b_t = (r - g)\\, b_t - s_t',
            text: 'Growth erodes the debt-to-GDP ratio. With $g > r$ the term $(r-g)b_t$ pulls debt back, and with $\\theta_{sb} > 0$ paths spiral into the steady state; at $r = g$ they circle it forever.' },
          { sym: '\\theta_{sb}', name: 'Surplus response (illustrative rule)', eq: '\\dot s_t = \\theta_{sb}\\,(b_t - b^*)',
            text: 'How fast surpluses rise while debt is above target. Larger $\\theta_{sb}$ makes the cycles faster (period about $2\\pi/\\theta_{sb}^{1/2}$ years) and the orbits taller; $\\theta_{sb} = 0$ means surpluses never respond. On its own this integral rule cannot stabilize debt when $r > g$.' },
          { sym: 'b^*', name: 'Debt target', eq: '\\dot s_t = \\theta_{sb}\\,(b_t - b^*)',
            text: 'The debt-to-GDP level the rule aims for. It moves the vertical $\\dot s = 0$ line and slides the steady state $(b^*, s^*)$ along the $\\dot b = 0$ line $s = (r-g)b$.' },
        ]" />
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
        :latex="'\\dot{b} = (r - g)\\,b - s, \\quad \\dot{s} = \\theta_{sb}(b - b^*)'"
        description="Continuous-time ODE system used in the phase portrait: the debt-to-GDP flow (the book's (5.43) with GDP growth) and an illustrative integral surplus rule. Steady state at b*, s* = (r−g)b*."
        purpose="Characterizes the joint dynamics of debt and surpluses in continuous time, showing how fiscal rules determine whether the system converges to a stable steady state."
        intuition="Debt grows at rate (r-g) and is paid down by surpluses s. The illustrative rule says the government keeps raising surpluses while debt exceeds its target b*. The Jacobian has trace r-g and determinant theta_sb, so with theta_sb > 0 the system spirals toward the steady state only when r < g; when r > g this purely cumulative rule overshoots and the spiral explodes. If theta_sb = 0, debt follows an explosive path unless r < g. The book's passive rule (5.45) instead makes the level of surpluses respond to debt, s = s_0 + gamma b, which works for any gamma > 0."
        notation="b_dot — time derivative of debt-to-GDP ratio; r — real interest rate; g — output growth rate; s — primary surplus-to-GDP ratio; theta_sb — speed at which surpluses respond to the debt gap (illustrative rule); b* — debt target"
      />
    </section>

    <AppendixNotes :chapter="3" />
    <PracticeQuestions :chapter="3" />
    <EquationDrawer :chapter="3" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-section { margin: 40px 0; }
.viz-title { font-size: 1.2rem; font-weight: 700; margin: 0 0 8px; color: var(--text-primary); }
.viz-container { display: grid; grid-template-columns: 290px minmax(0, 1fr); gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 10px; }
.hints-span { grid-column: 1 / -1; margin: 0; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; display: block; min-width: 0; }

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

@media (max-width: 1100px) {
  .viz-container { grid-template-columns: minmax(0, 1fr); }
}
@media (max-width: 700px) {
  .chapter-page { padding: 24px 16px 48px; }
}
</style>
