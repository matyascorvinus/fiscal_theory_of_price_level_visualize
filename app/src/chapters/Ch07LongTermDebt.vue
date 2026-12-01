<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import StepAnimator from '../components/StepAnimator.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const accentColor = getPartColor(7)

// ─── Viz 1: Yield Curve & Bond Price Explorer ────────────────────────────────

const svg1Ref = ref<SVGSVGElement>()

// Nelson-Siegel parameters
const r1 = ref(0.03)       // short rate (β₀ + β₁)
const r30 = ref(0.05)      // long rate (β₀)
const tau_ns = ref(2.0)    // decay parameter
const curvature = ref(0.01) // hump parameter (β₂)

// Portfolio maturity weights
const shortWeight = ref(0.3)   // 1-5y weight
const midWeight = ref(0.4)     // 5-15y weight
// Long-weight is 1 - short - mid

const MATURITIES = d3.range(1, 31)  // 1 to 30 years

/**
 * Nelson-Siegel yield curve (illustrative finance tool, not in the book), written on the page as
 *   y(j) = y_∞ + (y_0 − y_∞)·(1−e^{−j/τ})/(j/τ) + h·[(1−e^{−j/τ})/(j/τ) − e^{−j/τ}]
 * i.e. the usual β₀ = y_∞ (r30), β₁ = y_0 − y_∞ (r1 − r30), β₂ = h (curvature).
 */
const nsParams = computed(() => ({
  beta0: r30.value,
  beta1: r1.value - r30.value,
  beta2: curvature.value,
  tau: tau_ns.value,
}))

function nsYield(j: number, p: { beta0: number; beta1: number; beta2: number; tau: number }) {
  if (j <= 0) return p.beta0 + p.beta1
  const x = j / p.tau
  const factor1 = (1 - Math.exp(-x)) / x
  const factor2 = factor1 - Math.exp(-x)
  return p.beta0 + p.beta1 * factor1 + p.beta2 * factor2
}

// Bond price: Q(j) = (1+y(j))^(-j) for zero-coupon bond
function bondPrice(j: number, y: number) {
  return Math.pow(1 + y, -j)
}

// Duration: Σ t·CF_t·v^t / Σ CF_t·v^t for a coupon bond with coupon = yield
function macaulayDuration(j: number, y: number) {
  if (j <= 0 || y <= -1) return 0
  const v = 1 / (1 + y)
  const c = Math.max(y, 0)  // par coupon = yield; floored at 0 (zero yield → zero-coupon, D = j)
  let num = 0, den = 0
  for (let t = 1; t <= j; t++) {
    const cashflow = t < j ? c : 1 + c
    const pv = cashflow * Math.pow(v, t)
    num += t * pv
    den += pv
  }
  return den > 0 ? num / den : 0
}

const yieldCurveData = computed(() => {
  const p = nsParams.value
  return MATURITIES.map(j => {
    const y = nsYield(j, p)
    return { j, yield: y, price: bondPrice(j, y), duration: macaulayDuration(j, y) }
  })
})

const portfolioStats = computed(() => {
  const data = yieldCurveData.value
  const lw = Math.max(0, 1 - shortWeight.value - midWeight.value)
  const weights = data.map(d => {
    if (d.j <= 5) return shortWeight.value / 5
    if (d.j <= 15) return midWeight.value / 10
    return lw / 15
  })
  const totalW = weights.reduce((a, b) => a + b, 0)
  const normW = weights.map(w => w / totalW)

  const avgMaturity = data.reduce((s, d, i) => s + d.j * normW[i], 0)
  const avgDuration = data.reduce((s, d, i) => s + d.duration * normW[i], 0)
  const avgYield = data.reduce((s, d, i) => s + d.yield * normW[i], 0)

  return { avgMaturity, avgDuration, avgYield, weights: normW }
})

function drawYieldChart() {
  const el = svg1Ref.value
  if (!el) return

  const data = yieldCurveData.value
  const W = 700, H = 380
  const M = { top: 36, right: 80, bottom: 48, left: 64 }
  const iW = W - M.left - M.right
  const iH = H - M.top - M.bottom

  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el).attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet')
  const g = svg.append('g').attr('transform', `translate(${M.left},${M.top})`)

  const xScale = d3.scaleLinear().domain([1, 30]).range([0, iW])
  // Yields can be zero or negative (r1 = r30 = 0, negative hump): keep a non-degenerate domain that includes them.
  const yHi = Math.max(d3.max(data, d => d.yield) ?? 0, r30.value, 0.005) * 1.2
  const yLo = Math.min(d3.min(data, d => d.yield) ?? 0, 0) * 1.2
  const yYield = d3.scaleLinear().domain([yLo, yHi]).nice().range([iH, 0])
  // Negative yields push zero-coupon prices above 1
  const yPrice = d3.scaleLinear().domain([0, Math.max(1.05, (d3.max(data, d => d.price) ?? 1) * 1.05)]).range([iH, 0])

  // Portfolio weight shading
  const ps = portfolioStats.value
  const sections = [
    { x1: 1, x2: 5, label: `Short ${(shortWeight.value * 100).toFixed(0)}%`, color: '#26c6da' },
    { x1: 5, x2: 15, label: `Mid ${(midWeight.value * 100).toFixed(0)}%`, color: '#f3df31' },
    { x1: 15, x2: 30, label: `Long ${(Math.max(0, 1 - shortWeight.value - midWeight.value) * 100).toFixed(0)}%`, color: '#ab47bc' },
  ]
  sections.forEach(sec => {
    g.append('rect')
      .attr('x', xScale(sec.x1)).attr('y', 0)
      .attr('width', xScale(sec.x2) - xScale(sec.x1)).attr('height', iH)
      .attr('fill', sec.color).attr('opacity', 0.06)
    g.append('text')
      .attr('x', (xScale(sec.x1) + xScale(sec.x2)) / 2)
      .attr('y', -8)
      .attr('text-anchor', 'middle').attr('fill', sec.color)
      .attr('font-size', '10px').attr('font-weight', '600')
      .text(sec.label)
  })

  // Grid
  g.append('g').attr('class', 'grid')
    .call(d3.axisLeft(yYield).ticks(6).tickSize(-iW).tickFormat(() => ''))
    .selectAll('line').attr('stroke', '#2a2d3e').attr('stroke-dasharray', '3,3')
  g.select('.grid .domain').remove()

  // Bond price line (right axis)
  const priceLine = d3.line<typeof data[0]>()
    .x(d => xScale(d.j))
    .y(d => yPrice(d.price))
    .curve(d3.curveCatmullRom)

  g.append('path').datum(data)
    .attr('fill', 'none').attr('stroke', '#26c6da').attr('stroke-width', 2)
    .attr('stroke-dasharray', '6,3').attr('d', priceLine)

  // Yield curve (left axis)
  const yieldLine = d3.line<typeof data[0]>()
    .x(d => xScale(d.j))
    .y(d => yYield(d.yield))
    .curve(d3.curveCatmullRom)

  g.append('path').datum(data)
    .attr('fill', 'none').attr('stroke', accentColor).attr('stroke-width', 2.5)
    .attr('d', yieldLine)

  // Duration markers
  data.forEach(d => {
    const dur = d.duration
    if (d.j % 5 === 0) {
      g.append('circle').attr('cx', xScale(d.j)).attr('cy', yYield(d.yield))
        .attr('r', 4).attr('fill', accentColor).attr('opacity', 0.8)
      g.append('text').attr('x', xScale(d.j)).attr('y', yYield(d.yield) - 10)
        .attr('text-anchor', 'middle').attr('fill', accentColor).attr('font-size', '9px')
        .text(`D_par=${dur.toFixed(1)}`)
    }
  })

  // Average maturity / duration lines
  const avgM = ps.avgMaturity
  g.append('line').attr('x1', xScale(avgM)).attr('x2', xScale(avgM))
    .attr('y1', 0).attr('y2', iH)
    .attr('stroke', '#f3df31').attr('stroke-width', 1.5).attr('stroke-dasharray', '4,3')
  // bottom of the plot, clear of the legend in the top-left corner
  g.append('text').attr('x', xScale(avgM) + 4).attr('y', iH - 8)
    .attr('fill', '#f3df31').attr('font-size', '10px')
    .text(`Avg M=${avgM.toFixed(1)}y`)

  // Right axis (price)
  g.append('g').attr('transform', `translate(${iW},0)`)
    .call(d3.axisRight(yPrice).ticks(6).tickFormat(d3.format('.2f')))
    .selectAll('text').attr('fill', '#26c6da').attr('font-size', '10px')

  // Left axis (yield)
  g.append('g')
    .call(d3.axisLeft(yYield).ticks(6).tickFormat(yYield.tickFormat(6, '%')))
    .selectAll('text').attr('fill', accentColor).attr('font-size', '10px')

  // Bottom axis (maturity)
  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(xScale).ticks(10).tickFormat(d => `${d}y`))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  // Axis labels
  g.append('text').attr('transform', 'rotate(-90)')
    .attr('y', -52).attr('x', -iH / 2)
    .attr('text-anchor', 'middle').attr('fill', accentColor).attr('font-size', '12px')
    .text('Yield y(j)')

  g.append('text').attr('transform', 'rotate(-90)')
    .attr('y', iW + 72).attr('x', -iH / 2)
    .attr('text-anchor', 'middle').attr('fill', '#26c6da').attr('font-size', '12px')
    .text('Bond Price Q(j)')

  g.append('text').attr('x', iW / 2).attr('y', iH + 38)
    .attr('text-anchor', 'middle').attr('fill', '#9b97a0').attr('font-size', '12px')
    .text('Maturity (years)')

  // Legend
  const leg = g.append('g').attr('transform', `translate(10,10)`)
  // backing panel keeps the legend readable when the curves pass through this corner
  leg.append('rect').attr('x', -6).attr('y', -4).attr('width', 160).attr('height', 60)
    .attr('rx', 4).attr('fill', '#1c1e2a').attr('opacity', 0.85)
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 8).attr('y2', 8).attr('stroke', accentColor).attr('stroke-width', 2.5)
  leg.append('text').attr('x', 26).attr('y', 12).attr('fill', '#e8e6e3').attr('font-size', '10px').text('Yield curve')
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 26).attr('y2', 26).attr('stroke', '#26c6da').attr('stroke-width', 2).attr('stroke-dasharray', '6,3')
  leg.append('text').attr('x', 26).attr('y', 30).attr('fill', '#e8e6e3').attr('font-size', '10px').text('Bond price')
  leg.append('circle').attr('cx', 10).attr('cy', 44).attr('r', 4).attr('fill', accentColor).attr('opacity', 0.8)
  leg.append('text').attr('x', 26).attr('y', 48).attr('fill', '#e8e6e3').attr('font-size', '10px').text('D_par: par-bond duration')
}

// ─── Viz 2: QE Balance Sheet Animation ───────────────────────────────────────

const svg2Ref = ref<SVGSVGElement>()
const qeAmount = ref(0.3)       // QE as fraction of total bonds (0-1)
const qeStep = ref(0)           // 0=before, 1=after
const animPlaying = ref(false)

let stepTimer: ReturnType<typeof setInterval> | null = null

function startQEAnim() {
  animPlaying.value = true
  stepTimer = setInterval(() => {
    qeStep.value = qeStep.value === 0 ? 1 : 0
  }, 1400)
}

function stopQEAnim() {
  animPlaying.value = false
  if (stepTimer) clearInterval(stepTimer)
  stepTimer = null
}

function resetQE() {
  stopQEAnim()
  qeStep.value = 0
}

watch(animPlaying, v => { v ? startQEAnim() : stopQEAnim() })

function drawQE() {
  const el = svg2Ref.value
  if (!el) return

  const W = 700, H = 280
  const M = { top: 32, right: 20, bottom: 40, left: 20 }
  const iW = W - M.left - M.right
  const iH = H - M.top - M.bottom

  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el).attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet')
  const g = svg.append('g').attr('transform', `translate(${M.left},${M.top})`)

  const qe = qeAmount.value
  const step = qeStep.value

  // Two balance sheet panels: CB (left) and Private Sector (right)
  const panelW = iW / 2 - 20
  const panelH = iH - 20
  const panels = [
    { label: 'Central Bank', x: 0, color: accentColor },
    { label: 'Private Sector', x: panelW + 40, color: '#26c6da' },
  ]

  panels.forEach(panel => {
    g.append('rect').attr('x', panel.x).attr('y', 20)
      .attr('width', panelW).attr('height', panelH)
      .attr('fill', '#1c1e2a').attr('rx', 8)
      .attr('stroke', panel.color).attr('stroke-width', 1)

    g.append('text').attr('x', panel.x + panelW / 2).attr('y', 14)
      .attr('text-anchor', 'middle').attr('fill', panel.color)
      .attr('font-size', '12px').attr('font-weight', '700')
      .text(panel.label)

    // Left half of panel = Assets, right half = Liabilities
    const pw2 = panelW / 2
    g.append('text').attr('x', panel.x + pw2 / 2).attr('y', 38)
      .attr('text-anchor', 'middle').attr('fill', '#6b6774').attr('font-size', '10px').text('ASSETS')
    g.append('text').attr('x', panel.x + pw2 + pw2 / 2).attr('y', 38)
      .attr('text-anchor', 'middle').attr('fill', '#6b6774').attr('font-size', '10px').text('LIABILITIES')
    g.append('line').attr('x1', panel.x + pw2).attr('x2', panel.x + pw2)
      .attr('y1', 28).attr('y2', 20 + panelH)
      .attr('stroke', '#2a2d3e').attr('stroke-width', 1)
  })

  // qe is a fraction of the private sector's bond holdings (slider label); bought at market value
  const PRIV_BONDS0 = 0.8
  const bought = qe * PRIV_BONDS0

  // CB Assets: Bonds (step=0: 0, step=1: bought) + other assets
  const cbBonds = step === 0 ? 0 : bought
  const cbOther = 0.4  // so assets = liabilities (currency 0.3 + reserves 0.1) before QE

  // CB Liabilities: Currency + Reserves (step=1: reserves increase by the purchase)
  const cbCurrency = 0.3
  const cbReserveLiab = step === 0 ? 0.1 : 0.1 + bought

  // Private Assets: Bonds fall by the purchase, Reserves rise by the same amount
  const privBonds = step === 0 ? PRIV_BONDS0 : PRIV_BONDS0 - bought
  const privReserves = step === 0 ? 0.05 : 0.05 + bought

  // Private Liabilities: Equity (constant)
  const privEquity = 0.85

  const maxHeight = panelH - 48

  function drawBar(panel: typeof panels[0], side: 'asset' | 'liab', items: { label: string; val: number; color: string }[]) {
    const pw2 = panelW / 2
    const startX = side === 'asset' ? panel.x + 4 : panel.x + pw2 + 4
    const barW = pw2 - 8
    const total = items.reduce((s, i) => s + i.val, 0)
    let yOff = 20 + panelH - 8

    items.forEach(item => {
      const bh = total > 0 ? (item.val / total) * maxHeight : 0
      yOff -= bh
      if (bh > 2) {
        g.append('rect').attr('x', startX).attr('y', yOff)
          .attr('width', barW).attr('height', bh)
          .attr('fill', item.color).attr('opacity', 0.8).attr('rx', 3)
        if (bh > 16) {
          g.append('text').attr('x', startX + barW / 2).attr('y', yOff + bh / 2)
            .attr('text-anchor', 'middle').attr('dominant-baseline', 'middle')
            .attr('fill', 'white').attr('font-size', '9px').attr('font-weight', '600')
            .text(`${item.label} ${(item.val * 100).toFixed(0)}`)
        }
      }
    })
  }

  // CB Assets
  drawBar(panels[0], 'asset', [
    { label: 'Bonds', val: cbBonds, color: accentColor },
    { label: 'Other', val: cbOther, color: '#4a4d5e' },
  ])
  // CB Liabilities
  drawBar(panels[0], 'liab', [
    { label: 'Currency', val: cbCurrency, color: '#f3df31' },
    { label: 'Reserves', val: cbReserveLiab, color: '#4caf50' },
  ])

  // Private Assets
  drawBar(panels[1], 'asset', [
    { label: 'Bonds', val: privBonds, color: accentColor },
    { label: 'Reserves', val: privReserves, color: '#4caf50' },
    { label: 'Other', val: 0.1, color: '#4a4d5e' },
  ])
  // Private Liabilities
  drawBar(panels[1], 'liab', [
    { label: 'Equity', val: privEquity, color: '#26c6da' },
    { label: 'Other', val: 0.1, color: '#4a4d5e' },
  ])

  // Flow arrow if QE in progress
  if (step === 1 && qe > 0) {
    const arrowY1 = 20 + panelH / 2 - 12
    const arrowY2 = 20 + panelH / 2 + 12
    const midX = panelW + 20

    // Bonds arrow: private → CB
    g.append('path')
      .attr('d', `M${panelW - 4},${arrowY1} L${midX + 4},${arrowY1}`)
      .attr('stroke', accentColor).attr('stroke-width', 2).attr('marker-end', 'url(#arrow-bond)')
    g.append('text').attr('x', midX - 16).attr('y', arrowY1 - 5)
      .attr('text-anchor', 'middle').attr('fill', accentColor).attr('font-size', '9px').text('Bonds')

    // Reserves arrow: CB → private
    g.append('path')
      .attr('d', `M${midX + 4},${arrowY2} L${panelW - 4},${arrowY2}`)
      .attr('stroke', '#4caf50').attr('stroke-width', 2).attr('marker-end', 'url(#arrow-res)')
    g.append('text').attr('x', midX - 16).attr('y', arrowY2 + 14)
      .attr('text-anchor', 'middle').attr('fill', '#4caf50').attr('font-size', '9px').text('Reserves')

    // Arrowhead markers
    const defs = svg.append('defs')
    const mkBond = defs.append('marker').attr('id', 'arrow-bond').attr('markerWidth', 8).attr('markerHeight', 8)
      .attr('refX', 6).attr('refY', 3).attr('orient', 'auto')
    mkBond.append('path').attr('d', 'M0,0 L0,6 L8,3 z').attr('fill', accentColor)
    const mkRes = defs.append('marker').attr('id', 'arrow-res').attr('markerWidth', 8).attr('markerHeight', 8)
      .attr('refX', 6).attr('refY', 3).attr('orient', 'auto')
    mkRes.append('path').attr('d', 'M0,0 L0,6 L8,3 z').attr('fill', '#4caf50')
  }

  // Step label
  g.append('text').attr('x', iW / 2).attr('y', iH + 28)
    .attr('text-anchor', 'middle').attr('fill', '#9b97a0').attr('font-size', '11px')
    .text(step === 0 ? 'Before QE — CB holds minimal bonds; private sector holds bonds' :
      `After QE — CB purchases ${(qe * 100).toFixed(0)}% of bonds; issues reserves`)
}

watch([r1, r30, tau_ns, curvature, shortWeight, midWeight], drawYieldChart)
watch([qeAmount, qeStep], drawQE)

onMounted(() => { drawYieldChart(); drawQE() })

let ro: ResizeObserver | null = null
onMounted(() => {
  ro = new ResizeObserver(() => { drawYieldChart(); drawQE() })
  if (svg1Ref.value?.parentElement) ro.observe(svg1Ref.value.parentElement)
})
onUnmounted(() => { ro?.disconnect(); stopQEAnim() })
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <div class="chapter-number" :style="{ color: accentColor }">Chapter 7</div>
      <h1 class="chapter-title">Long-Term Debt Dynamics</h1>
      <p class="chapter-subtitle">
        Long-term government bonds introduce rich dynamics absent from one-period models.
        The maturity structure determines how quickly fiscal shocks pass through to inflation,
        while central bank bond purchases (QE) alter the composition without changing fiscal
        fundamentals under FTPL.
      </p>
      <ChapterKeyIntuitions :items="[
        'Bond price Q^(n) is more sensitive to discount rate changes for longer maturities — the duration effect applies directly to government debt valuation under FTPL.',
        'A central bank targeting long-term bond prices pins the fiscal discount rate and thereby anchors inflation — bond price targeting is an alternative to interest-rate targeting.',
        'QE (buying long bonds, issuing reserves) leaves surpluses unchanged, yet with outstanding long-term debt it can raise the price level now and lower long rates — it shifts inflation over time rather than being neutral (Cochrane §7.3.2, §7.6).',
        'Forward guidance in FTPL: long-term yields reflect all expected future surpluses, giving bond markets a direct information role about fiscal sustainability.',
      ]" />
    </header>

    <!-- Viz 1: Yield Curve & Portfolio -->
    <section class="viz-section">
      <h2>Maturity Structure &amp; Bond Price Explorer</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          An illustrative Nelson–Siegel yield curve (a standard curve-fitting form, not a model from
          the book) with adjustable shape. Zero-coupon bond prices Q<sup>(j)</sup> = (1+y(j))<sup>−j</sup>
          fall with maturity j; these are the prices that value each maturity's debt in the valuation
          equation (3.3). Colour bands show the portfolio maturity weights. Par-bond duration
          annotations (Macaulay duration of a bond whose coupon equals its yield) show how
          long-maturity bonds amplify price sensitivity to yield changes. A zero-coupon bond
          (the book's case, priced by Q<sup>(j)</sup>) has duration exactly j.
        </span>
      </p>
      <VizEquation label="Curves plotted below (illustrative)" :latex="'\\begin{aligned} y(j) &= y_\\infty + (y_0 - y_\\infty)\\,\\frac{1-e^{-j/\\tau}}{j/\\tau} + h\\left(\\frac{1-e^{-j/\\tau}}{j/\\tau} - e^{-j/\\tau}\\right) && \\text{Nelson--Siegel yield curve, } j = 1,\\dots,30 \\\\ Q^{(j)} &= (1+y(j))^{-j} && \\text{zero-coupon bond price} \\\\ D_{\\text{par}}(j) &= \\frac{\\sum_{k=1}^{j} k\\, C_k\\,(1+y(j))^{-k}}{\\sum_{k=1}^{j} C_k\\,(1+y(j))^{-k}},\\;\\; C_{k<j} = c,\\ C_j = 1 + c,\\ c = \\max(y(j), 0) && \\text{par-bond (Macaulay) duration} \\\\ w_j &\\propto \\tfrac{w_S}{5}\\ (j \\le 5),\\;\\; \\tfrac{w_M}{10}\\ (5 < j \\le 15),\\;\\; \\tfrac{1-w_S-w_M}{15}\\ (j > 15) && \\text{maturity weights, normalized to } \\textstyle\\sum_j w_j = 1 \\\\ \\bar M &= \\textstyle\\sum_j w_j\\, j,\\quad \\bar D = \\sum_j w_j D_{\\text{par}}(j),\\quad \\bar y = \\sum_j w_j\\, y(j) && \\text{portfolio averages (tiles below)} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="r1" :min="0" :max="0.12" :step="0.005"
            label="$y_0$ (short-end yield)" unit="" style="flex:1; min-width:150px;" />
          <SliderControl v-model="r30" :min="0" :max="0.15" :step="0.005"
            label="$y_\infty$ (long-run yield)" unit="" style="flex:1; min-width:150px;" />
          <SliderControl v-model="tau_ns" :min="0.5" :max="8" :step="0.1"
            label="$\tau$ (decay scale, years)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="curvature" :min="-0.05" :max="0.05" :step="0.005"
            label="$h$ (hump / curvature)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="shortWeight" :min="0" :max="0.8" :step="0.05"
            label="$w_S$ (weight on 1–5y)" style="flex:1; min-width:150px;" />
          <SliderControl v-model="midWeight" :min="0" :max="0.8" :step="0.05"
            label="$w_M$ (weight on 6–15y)" style="flex:1; min-width:150px;" />
        </div>
        <ParamHints :items="[
          { sym: 'y_0', name: 'Short-end yield', eq: 'y(j) = y_\\infty + (y_0 - y_\\infty)\\,\\tfrac{1-e^{-j/\\tau}}{j/\\tau} + \\dots',
            text: 'Yield the curve starts from at the very short end. Raising $y_0$ lifts short yields, and above $y_\\infty$ inverts the curve; the effect fades with maturity on the scale $\\tau$, so long yields move little.' },
          { sym: 'y_\\infty', name: 'Long-run yield', eq: 'y(j) = y_\\infty + (y_0 - y_\\infty)\\,\\tfrac{1-e^{-j/\\tau}}{j/\\tau} + \\dots',
            text: 'Yield that long maturities approach. Raising it lifts the long end and pushes 20–30 year prices $Q^{(j)} = (1+y(j))^{-j}$ down sharply: the duration effect that makes long debt a fiscal buffer.' },
          { sym: '\\tau', name: 'Decay scale', eq: 'y(j) = y_\\infty + (y_0 - y_\\infty)\\,\\tfrac{1-e^{-j/\\tau}}{j/\\tau} + \\dots',
            text: 'Maturity scale (years) over which the curve moves from $y_0$ to $y_\\infty$. Small $\\tau$: the curve reaches its long level within a few years; large $\\tau$: the transition is slow.' },
          { sym: 'h', name: 'Hump / curvature', eq: 'y(j) = \\dots + h\\left(\\tfrac{1-e^{-j/\\tau}}{j/\\tau} - e^{-j/\\tau}\\right)',
            text: 'Adds a hump ($h > 0$) or a dip ($h < 0$) peaking near $j \\approx 1.8\\,\\tau$, while leaving the two ends of the curve in place.' },
          { sym: 'w_S', name: 'Short-end weight', eq: 'w_j \\propto w_S/5 \\;\\; (j \\le 5)',
            text: 'Share of the debt portfolio maturing in 1–5 years, spread evenly over those maturities. More short debt lowers average maturity $\\bar M$ and duration $\\bar D$: more rollover, more exposure to runs (§7.2.2).' },
          { sym: 'w_M', name: 'Mid-end weight', eq: 'w_j \\propto w_M/10 \\;\\; (5 < j \\le 15)',
            text: 'Share maturing in 6–15 years; the long share $1 - w_S - w_M$ (16–30 years) is whatever is left. If $w_S + w_M > 1$ the long share is zero and the two are rescaled to sum to one. More weight at the long end raises $\\bar M$, $\\bar D$ and the buffer against surplus shocks.' },
        ]" />

        <div class="viz-chart">
          <svg ref="svg1Ref" style="width:100%; height:auto;"></svg>
        </div>

        <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; padding:12px 0 0; font-size:0.82rem;">
          <div style="background:var(--bg); border-radius:6px; padding:10px; text-align:center;">
            <div style="color:var(--text-tertiary); font-size:0.75rem;">Avg. Maturity</div>
            <div style="color:var(--accent); font-weight:700; font-size:1.1rem;">{{ portfolioStats.avgMaturity.toFixed(1) }}y</div>
          </div>
          <div style="background:var(--bg); border-radius:6px; padding:10px; text-align:center;">
            <div style="color:var(--text-tertiary); font-size:0.75rem;">Avg. Par-Bond Duration</div>
            <div style="color:#26c6da; font-weight:700; font-size:1.1rem;">{{ portfolioStats.avgDuration.toFixed(1) }}y</div>
          </div>
          <div style="background:var(--bg); border-radius:6px; padding:10px; text-align:center;">
            <div style="color:var(--text-tertiary); font-size:0.75rem;">Portfolio Yield</div>
            <div style="color:#4caf50; font-weight:700; font-size:1.1rem;">{{ (portfolioStats.avgYield * 100).toFixed(2) }}%</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Viz 2: QE Balance Sheet -->
    <section class="viz-section">
      <h2>QE Balance Sheet Animation</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          Quantitative easing (QE) is a portfolio swap: the central bank exchanges reserves for
          government bonds. With surpluses unchanged, the real value of all government debt still
          equals the present value of surpluses. But when long-term debt is outstanding, buying it
          back is the mirror image of a dilutive long-term bond sale: a time-0 purchase raises the price level
          P<sub>0</sub> and lowers long-term rates, shifting inflation over time (Cochrane §7.3.2, §7.6).
          The animation below shows only the balance-sheet accounting of the swap at given prices, with
          illustrative sizes; it does not compute that price-level response.
        </span>
      </p>
      <VizEquation label="Accounting shown below" :latex="'\\begin{aligned} -\\textstyle\\sum_j Q^{(j)} \\tilde B^{(j)} &= \\phi \\textstyle\\sum_j Q^{(j)} B^{(j)} && \\text{central bank buys share } \\phi \\text{ of private bonds (}\\tilde B < 0\\text{), at market value} \\\\ \\Delta M &= -\\textstyle\\sum_j Q^{(j)} \\tilde B^{(j)} && \\text{paid for with newly created reserves} \\\\ \\dfrac{M + \\sum_j Q^{(j)} \\big(B^{(j)} + \\tilde B^{(j)}\\big)}{P} &= E \\textstyle\\sum_{j} \\beta^j s_{j} && \\text{valuation: numerator and surpluses unchanged at given prices} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="qeAmount" :min="0" :max="0.8" :step="0.05"
            label="$\phi$ (share of private bonds bought)" style="flex:1; min-width:220px;" />
        </div>
        <ParamHints :items="[
          { sym: '\\phi', name: 'QE amount', eq: '-\\textstyle\\sum_j Q^{(j)} \\tilde B^{(j)} = \\phi \\textstyle\\sum_j Q^{(j)} B^{(j)} = \\Delta M',
            text: 'Fraction of privately held bonds the central bank buys, paying with newly created reserves $M$ (stylized sizes: private bonds start at 80). Raising $\\phi$ grows the central bank\'s bond and reserve bars by the same amount and swaps bonds for reserves in the private sector; surpluses, and so the total value of government debt, are unchanged.' },
        ]" />

        <div class="viz-chart" style="margin-top:8px;">
          <svg ref="svg2Ref" style="width:100%; height:auto;"></svg>
        </div>

        <div style="display:flex; align-items:center; gap:16px; margin-top:16px; padding-top:12px; border-top:1px solid var(--border);">
          <StepAnimator
            :playing="animPlaying"
            @update:playing="animPlaying = $event"
            @step="qeStep = qeStep === 0 ? 1 : 0"
            @reset="resetQE"
          />
          <span style="font-size:0.82rem; color:var(--text-secondary);">
            {{ qeStep === 0 ? 'Pre-QE: private sector holds bonds' : 'Post-QE: central bank holds bonds, private sector holds reserves' }}
          </span>
        </div>

        <div style="margin-top:16px; padding:12px; background:var(--bg); border-radius:8px; font-size:0.82rem; color:var(--text-secondary); line-height:1.6;">
          <strong style="color:var(--text-primary);">FTPL insight:</strong> QE swaps bonds (interest-bearing) for reserves (also interest-bearing at the policy rate)
          and leaves surpluses unchanged. Given the price-level path, the maturity structure is irrelevant — only the total market value of debt matters.
          But the maturity structure outstanding when QE happens matters for the price-level jump: with outstanding long-term debt, a QE purchase
          stimulates inflation at time 0 and lowers long-term rates, at the cost of lower future inflation. If QE also changed expected surpluses, its effect would be larger.
        </div>
      </div>
    </section>

    <!-- Key Equations -->
    <section class="key-equations">
      <h3>Key Equations</h3>
      <EquationCard
        :latex="'Q^{(j)}_t = E_t \\prod_{k=0}^{j-1} \\frac{1}{1 + i_{t+k}}'"
        description="Zero-coupon bond price Q(j) equals the expectation of the product of one-period discount factors i_t, …, i_{t+j-1} (risk-neutral / expectations-hypothesis form; generally Q_t^{(t+j)} = E_t[β^j P_t/P_{t+j}])."
        :highlighted="true"
        purpose="Prices a j-period zero-coupon government bond as the expected product of one-period nominal discount factors, connecting the term structure of interest rates to the FTPL."
        intuition="A long-term bond is a chain of one-period bets on future short rates. Its price today reflects the market's expectations of all future short rates between now and maturity. Under FTPL, these bond prices matter directly: the market value of the government's entire bond portfolio -- not the face value -- enters the debt valuation equation. Changes in expected fiscal policy thus ripple through the entire yield curve."
        notation="Q^{(j)}_t — price of a j-period zero-coupon bond at time t; i_{t+k} — nominal short rate at time t+k; E_t — expectations operator"
      />
      <EquationCard
        :latex="'y(j) = y_\\infty + (y_0 - y_\\infty) \\frac{1-e^{-j/\\tau}}{j/\\tau} + h \\left(\\frac{1-e^{-j/\\tau}}{j/\\tau} - e^{-j/\\tau}\\right)'"
        description="Nelson–Siegel yield curve (the curve-fitting form used in the chart above, not from the book): y∞ is the long-run level, y0 − y∞ the slope, h the hump, τ the decay scale. Often written with β₀ = y∞, β₁ = y0 − y∞, β₂ = h."
      />
      <EquationCard
        :latex="'D = \\frac{\\sum_{t=1}^{T} t \\cdot C_t \\cdot v^t}{\\sum_{t=1}^{T} C_t \\cdot v^t}, \\quad v = \\frac{1}{1+y}'"
        description="Macaulay duration: cash-flow-weighted average maturity. A 1pp yield rise reduces bond price by approximately D/(1+y) percent."
      />
      <EquationCard
        :latex="'\\rho\\, v_{t+1} = v_t + r^n_{t+1} - \\pi_{t+1} - \\tilde{s}_{t+1}, \\qquad r^n_{t+1} = \\omega q_{t+1} - q_t'"
        description="Linearized flow condition with geometric maturity ω (Cochrane eqs. 5.19, 5.21): the real value of debt v falls with inflation π and with bond-price losses (q falls) in the nominal return r^n. The maturity structure ω determines the split between them."
      />
    </section>

    <EquationDrawer :chapter="7" />
  </div>
</template>
