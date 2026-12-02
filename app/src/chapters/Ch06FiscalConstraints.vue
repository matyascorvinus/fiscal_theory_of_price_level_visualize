<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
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

const accentColor = getPartColor(6)

// ─── Viz 1: Present-Value Laffer Curve ───────────────────────────────────────

const svg1Ref = ref<SVGSVGElement>()
const epsilon = ref(0.5)    // output elasticity to taxes
const betaL = ref(0.97)     // discount factor
const Y0 = ref(5.0)         // baseline output
const G = ref(1.0)          // government spending
const currentDebt = ref(8)  // current debt level (shown as horizontal line)

/**
 * Stylized static Laffer curve scaled to present value (not the book's growth-based PV Laffer curve):
 *   y(τ) = y₀ (1−τ)^ε,  s(τ) = τ y(τ) − G,  PV(τ) = Σ_{j≥0} β^j s(τ) = s(τ)/(1−β)
 * The surplus is held constant forever, so argmax PV = argmax revenue = τ* = 1/(1+ε).
 */
function laffCurveData(eps: number, beta: number, y0: number, g: number) {
  const taus = d3.range(0, 1.001, 0.005)
  return taus.map(tau => {
    const Y = y0 * Math.pow(Math.max(1 - tau, 0), eps)
    const revenue = tau * Y
    const surplus = revenue - g
    // PV of a constant surplus forever (deficits too): PV = s / (1 − β)
    const pv = surplus / (1 - beta)
    return { tau, revenue, surplus, pv, Y }
  })
}

const laffData = computed(() =>
  laffCurveData(epsilon.value, betaL.value, Y0.value, G.value)
)

const optimalTau = computed(() => {
  const data = laffData.value
  const maxPV = d3.max(data, d => d.pv) ?? 0
  return data.find(d => d.pv === maxPV)?.tau ?? 0
})

function drawLaffer() {
  const el = svg1Ref.value
  if (!el) return

  const data = laffData.value
  const W = 680, H = 340
  const M = { top: 28, right: 20, bottom: 48, left: 64 }
  const iW = W - M.left - M.right
  const iH = H - M.top - M.bottom

  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el).attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet')
  const g = svg.append('g').attr('transform', `translate(${M.left},${M.top})`)

  const xScale = d3.scaleLinear().domain([0, 1]).range([0, iW])
  const pvVals = data.map(d => d.pv)
  const yMax = Math.max(d3.max(pvVals) ?? 0, currentDebt.value) * 1.1
  const yMin = Math.min(d3.min(pvVals) ?? 0, 0) * 1.1
  const yScale = d3.scaleLinear().domain([yMin, yMax]).range([iH, 0])

  // Gridlines
  g.append('g').attr('class', 'grid')
    .call(d3.axisLeft(yScale).ticks(6).tickSize(-iW).tickFormat(() => ''))
    .selectAll('line').attr('stroke', '#2a2d3e').attr('stroke-dasharray', '3,3')
  g.select('.grid .domain').remove()

  // Zero line
  g.append('line').attr('x1', 0).attr('x2', iW)
    .attr('y1', yScale(0)).attr('y2', yScale(0))
    .attr('stroke', '#4a4d5e').attr('stroke-width', 1)

  // Shaded: sustainable region (PV > debt)
  const debtY = yScale(currentDebt.value)
  const sustainTaus = data.filter(d => d.pv >= currentDebt.value)
  if (sustainTaus.length > 1) {
    const area = d3.area<typeof data[0]>()
      .x(d => xScale(d.tau))
      .y0(debtY)
      .y1(d => yScale(d.pv))
    g.append('path').datum(sustainTaus)
      .attr('d', area)
      .attr('fill', '#4caf50').attr('opacity', 0.08)
  }

  // PV Laffer curve
  const line = d3.line<typeof data[0]>()
    .x(d => xScale(d.tau))
    .y(d => yScale(d.pv))
    .curve(d3.curveCatmullRom)

  g.append('path').datum(data)
    .attr('fill', 'none').attr('stroke', accentColor).attr('stroke-width', 2.5)
    .attr('d', line)

  // Revenue curve (secondary)
  const revLine = d3.line<typeof data[0]>()
    .x(d => xScale(d.tau))
    .y(d => yScale(d.revenue))
    .curve(d3.curveCatmullRom)

  g.append('path').datum(data)
    .attr('fill', 'none').attr('stroke', '#26c6da').attr('stroke-width', 1.5)
    .attr('stroke-dasharray', '5,3')
    .attr('d', revLine)

  // Horizontal debt line
  g.append('line').attr('x1', 0).attr('x2', iW)
    .attr('y1', debtY).attr('y2', debtY)
    .attr('stroke', '#e05252').attr('stroke-width', 2).attr('stroke-dasharray', '6,3')

  g.append('text').attr('x', iW - 4).attr('y', debtY - 6)
    .attr('text-anchor', 'end').attr('fill', '#e05252').attr('font-size', '11px').attr('font-weight', '600')
    .text(`Debt = ${currentDebt.value.toFixed(1)}`)

  // Optimal tau marker
  const optX = xScale(optimalTau.value)
  g.append('line').attr('x1', optX).attr('x2', optX)
    .attr('y1', 0).attr('y2', iH)
    .attr('stroke', '#f3df31').attr('stroke-width', 1.5).attr('stroke-dasharray', '4,3')

  g.append('text').attr('x', optX + 4).attr('y', 40)
    .attr('fill', '#f3df31').attr('font-size', '10px')
    .text(`τ* = ${(optimalTau.value * 100).toFixed(0)}%`)

  // Sustainability label
  const pvAtOpt = d3.max(data, d => d.pv) ?? 0
  const label = pvAtOpt >= currentDebt.value ? 'SUSTAINABLE' : 'UNSUSTAINABLE'
  const labelColor = pvAtOpt >= currentDebt.value ? '#4caf50' : '#e05252'
  g.append('text').attr('x', iW / 2).attr('y', 20)
    .attr('text-anchor', 'middle').attr('fill', labelColor)
    .attr('font-size', '13px').attr('font-weight', '700')
    .text(label)

  // Axes
  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(xScale).ticks(10).tickFormat(d => `${(+d * 100).toFixed(0)}%`))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  g.append('g')
    .call(d3.axisLeft(yScale).ticks(6))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  g.append('text').attr('transform', 'rotate(-90)')
    .attr('y', -52).attr('x', -iH / 2)
    .attr('text-anchor', 'middle').attr('fill', '#9b97a0').attr('font-size', '12px')
    .text('PV of Surplus Stream')

  g.append('text').attr('x', iW / 2).attr('y', iH + 38)
    .attr('text-anchor', 'middle').attr('fill', '#9b97a0').attr('font-size', '12px')
    .text('Tax Rate τ')

  // Legend
  const leg = g.append('g').attr('transform', `translate(${iW - 240}, ${iH - 55})`)
  leg.append('rect').attr('x', -6).attr('y', -2).attr('width', 120).attr('height', 56)
    .attr('rx', 4).attr('fill', '#1c1e2a').attr('opacity', 0.85)
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 8).attr('y2', 8)
    .attr('stroke', accentColor).attr('stroke-width', 2.5)
  leg.append('text').attr('x', 26).attr('y', 12).attr('fill', '#e8e6e3').attr('font-size', '10px').text('PV Surplus')
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 26).attr('y2', 26)
    .attr('stroke', '#26c6da').attr('stroke-width', 1.5).attr('stroke-dasharray', '5,3')
  leg.append('text').attr('x', 26).attr('y', 30).attr('fill', '#e8e6e3').attr('font-size', '10px').text('Revenue τ·y(τ)')
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 44).attr('y2', 44)
    .attr('stroke', '#e05252').attr('stroke-width', 2).attr('stroke-dasharray', '6,3')
  leg.append('text').attr('x', 26).attr('y', 48).attr('fill', '#e8e6e3').attr('font-size', '10px').text('Current debt')
}

// ─── Viz 2: r < g Sustainability Explorer ────────────────────────────────────

const svg2Ref = ref<SVGSVGElement>()
const b0 = ref(0.9)        // initial debt/GDP
const rRate = ref(0.03)    // real interest rate
const gRate = ref(0.025)   // growth rate
const surplus = ref(0.01)  // primary surplus/GDP

const YEARS = 50

// Scenarios: baseline + two alternatives
const scenarios = computed(() => {
  function trajectory(b0v: number, rv: number, gv: number, sv: number) {
    const arr = [b0v]
    for (let t = 1; t <= YEARS; t++) {
      arr.push(((1 + rv) / (1 + gv)) * arr[t - 1] - sv)
    }
    return arr
  }

  // The alternatives shift r − g down / up relative to the baseline; label each with the
  // regime it actually lands in (a fixed 'r < g' tag was wrong when r − g ≥ 2.5pp, etc.).
  const regime = (rv: number, gv: number) => (rv < gv ? 'r < g' : rv > gv ? 'r > g' : 'r = g')
  const fmt = (rv: number, gv: number) =>
    regime(rv, gv) + ' (r=' + (rv * 100).toFixed(1) + '%, g=' + (gv * 100).toFixed(1) + '%)'
  const rLo = Math.max(0, rRate.value - 0.015), gHi = gRate.value + 0.01
  const rHi = rRate.value + 0.02, gLo = Math.max(0, gRate.value - 0.01)
  return [
    {
      label: 'Baseline ' + fmt(rRate.value, gRate.value),
      color: accentColor,
      data: trajectory(b0.value, rRate.value, gRate.value, surplus.value),
    },
    {
      label: 'Lower r − g: ' + fmt(rLo, gHi),
      color: '#4caf50',
      data: trajectory(b0.value, rLo, gHi, surplus.value),
    },
    {
      label: 'Higher r − g: ' + fmt(rHi, gLo),
      color: '#e05252',
      data: trajectory(b0.value, rHi, gLo, surplus.value),
    },
  ]
})

function drawRgExplorer() {
  const el = svg2Ref.value
  if (!el) return

  const scens = scenarios.value
  const W = 680, H = 380
  // bottom margin holds the three-row legend below the x-axis, clear of the paths
  const M = { top: 28, right: 52, bottom: 108, left: 64 }
  const iW = W - M.left - M.right
  const iH = H - M.top - M.bottom

  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el).attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet')
  const g = svg.append('g').attr('transform', `translate(${M.left},${M.top})`)

  const allVals = scens.flatMap(s => s.data)
  const yExt = d3.extent(allVals) as [number, number]
  const yPad = Math.abs(yExt[1] - yExt[0]) * 0.1
  const xScale = d3.scaleLinear().domain([0, YEARS]).range([0, iW])
  const yScale = d3.scaleLinear().domain([Math.min(0, yExt[0] - yPad), yExt[1] + yPad]).range([iH, 0])

  // r < g shaded region
  g.append('rect')
    .attr('x', 0).attr('y', 0).attr('width', iW).attr('height', iH)
    .attr('fill', rRate.value < gRate.value ? '#4caf50' : '#e05252')
    .attr('opacity', 0.04)

  const regimeLabel = rRate.value < gRate.value ? 'r < g regime' : rRate.value > gRate.value ? 'r > g regime' : 'r = g regime'
  g.append('text')
    .attr('x', iW - 8).attr('y', iH - 10)
    .attr('text-anchor', 'end').attr('fill', rRate.value < gRate.value ? '#4caf50' : rRate.value > gRate.value ? '#e05252' : '#9b97a0')
    .attr('font-size', '12px').attr('font-weight', '700')
    .text(regimeLabel)

  // Gridlines
  g.append('g').attr('class', 'grid')
    .call(d3.axisLeft(yScale).ticks(5).tickSize(-iW).tickFormat(() => ''))
    .selectAll('line').attr('stroke', '#2a2d3e').attr('stroke-dasharray', '3,3')
  g.select('.grid .domain').remove()

  // Zero line
  if (yExt[0] < 0) {
    g.append('line').attr('x1', 0).attr('x2', iW)
      .attr('y1', yScale(0)).attr('y2', yScale(0))
      .attr('stroke', '#4a4d5e').attr('stroke-width', 1.5)
  }

  // Plot scenarios
  const line = d3.line<number>()
    .x((_, i) => xScale(i))
    .y(d => yScale(d))
    .curve(d3.curveCatmullRom)

  const endLabels: { y: number; text: string; color: string }[] = []
  scens.forEach((sc, si) => {
    g.append('path').datum(sc.data)
      .attr('fill', 'none').attr('stroke', sc.color)
      .attr('stroke-width', si === 0 ? 2.5 : 1.8)
      .attr('stroke-dasharray', si === 0 ? 'none' : si === 1 ? '6,3' : '3,3')
      .attr('d', line)

    // End label (debt/GDP after YEARS, in % of GDP), nudged apart so the three never overlap
    endLabels.push({ y: yScale(sc.data[YEARS]), text: `${(sc.data[YEARS] * 100).toFixed(0)}%`, color: sc.color })
  })
  endLabels.sort((a, b) => a.y - b.y)
  for (let i = 1; i < endLabels.length; i++) {
    endLabels[i].y = Math.max(endLabels[i].y, endLabels[i - 1].y + 11)
  }
  endLabels.forEach(l => {
    g.append('text')
      .attr('x', iW + 4).attr('y', Math.min(l.y, iH))
      .attr('dominant-baseline', 'middle').attr('fill', l.color)
      .attr('font-size', '9px')
      .text(l.text)
  })

  // Axes
  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(xScale).ticks(10).tickFormat(d => `${d}`))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  g.append('g')
    .call(d3.axisLeft(yScale).ticks(5).tickFormat(yScale.tickFormat(5, '%')))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  g.append('text').attr('transform', 'rotate(-90)')
    .attr('y', -52).attr('x', -iH / 2)
    .attr('text-anchor', 'middle').attr('fill', '#9b97a0').attr('font-size', '12px')
    .text('Debt / GDP')

  g.append('text').attr('x', iW / 2).attr('y', iH + 38)
    .attr('text-anchor', 'middle').attr('fill', '#9b97a0').attr('font-size', '12px')
    .text('Years')

  // Legend
  scens.forEach((sc, si) => {
    const ly = iH + 56 + si * 17
    g.append('line').attr('x1', 0).attr('x2', 22).attr('y1', ly).attr('y2', ly)
      .attr('stroke', sc.color).attr('stroke-width', si === 0 ? 2.5 : 1.8)
      .attr('stroke-dasharray', si === 0 ? 'none' : si === 1 ? '6,3' : '3,3')
    g.append('text').attr('x', 28).attr('y', ly + 4).attr('fill', '#9b97a0').attr('font-size', '10px')
      .text(sc.label)
  })
}

watch([epsilon, betaL, Y0, G, currentDebt], drawLaffer)
watch([b0, rRate, gRate, surplus], drawRgExplorer)

onMounted(() => { drawLaffer(); drawRgExplorer() })

let ro: ResizeObserver | null = null
onMounted(() => {
  ro = new ResizeObserver(() => { drawLaffer(); drawRgExplorer() })
  if (svg1Ref.value?.parentElement) ro.observe(svg1Ref.value.parentElement)
})
onUnmounted(() => ro?.disconnect())
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <div class="chapter-number" :style="{ color: accentColor }">Chapter 6</div>
      <h1 class="chapter-title">Fiscal Constraints</h1>
      <p class="chapter-subtitle">
        How much debt can a government sustain? The present-value Laffer curve defines a
        maximum sustainable debt level. The relationship between the real interest rate and
        growth (r vs g) determines whether debt dynamics are explosive or self-correcting.
      </p>
      <ChapterKeyIntuitions :items="[
        'The present-value Laffer curve: B/P ≤ E_t Σ β^j s_max defines the maximum sustainable debt. Beyond this ceiling, only default or hyperinflation can restore equilibrium.',
        'R < G makes debt dynamics locally self-correcting — a perpetually growing economy dilutes the real debt burden even without running primary surpluses.',
        '\'Fiscal crash\': when expected surpluses collapse suddenly, the price level must jump discretely upward to re-equate the real value of debt to fiscal capacity.',
        'Crashes and breakouts (§6.3): below the fiscal limit, deficits are repaid and higher interest rates lower inflation; once surpluses hit their maximum, deficits flow straight into inflation and rate hikes only raise future inflation.',
      ]" />
    </header>

    <!-- Viz 1: Laffer Curve -->
    <section class="viz-section">
      <h2>Static Laffer Curve, Scaled to Present Value</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          Revenue is τ·y(τ) where output responds to taxation: y(τ) = y<sub>0</sub>(1−τ)<sup>ε</sup>.
          The chart takes this static (one-period) Laffer curve, subtracts spending G, and values the
          surplus as a constant perpetuity, PV = s/(1−β), so its peak sits exactly at the static
          τ* = 1/(1+ε). This is a stylized illustration, not a model from the book. The red line is current
          debt — if it lies above the peak, debt is <em style="color:#e05252">unsustainable</em>
          at any tax rate. Cochrane's point is that taxes also lower growth, so the true
          present-value Laffer limit binds at lower tax rates than this static peak.
        </span>
      </p>
      <VizEquation label="Model plotted below (stylized)" :latex="'\\begin{aligned} y(\\tau) &= y_0\\,(1-\\tau)^{\\varepsilon} && \\text{tax base shrinks with } \\tau \\\\ s(\\tau) &= \\tau\\, y(\\tau) - G && \\text{surplus} \\\\ PV(\\tau) &= \\textstyle\\sum_{j=0}^{\\infty} \\beta^j s(\\tau) = \\dfrac{s(\\tau)}{1-\\beta} && \\text{constant surplus as a perpetuity} \\\\ \\dfrac{B_{t-1}}{P_t} &\\le \\max_{\\tau} PV(\\tau) = PV(\\tau^*),\\;\\; \\tau^* = \\dfrac{1}{1+\\varepsilon} && \\text{fiscal limit} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="epsilon" :min="0.1" :max="2" :step="0.05"
            label="$\varepsilon$ (output-tax elasticity)" style="flex:1; min-width:160px;" />
          <SliderControl v-model="betaL" :min="0.9" :max="0.99" :step="0.005"
            label="$\beta$ (discount factor)" style="flex:1; min-width:160px;" />
          <SliderControl v-model="Y0" :min="1" :max="10" :step="0.5"
            label="$y_0$ (untaxed output)" style="flex:1; min-width:160px;" />
          <SliderControl v-model="G" :min="0.1" :max="3" :step="0.1"
            label="$G$ (government spending)" style="flex:1; min-width:160px;" />
          <SliderControl v-model="currentDebt" :min="0" :max="30" :step="0.5"
            label="$B_{t-1}/P_t$ (real debt to back)" style="flex:1; min-width:160px;" />
        </div>
        <ParamHints :items="[
          { sym: '\\varepsilon', name: 'Output-tax elasticity', eq: 'y(\\tau) = y_0\\,(1-\\tau)^{\\varepsilon}',
            text: 'How fast output shrinks as the tax rate rises. Higher $\\varepsilon$ moves the revenue peak $\\tau^* = 1/(1+\\varepsilon)$ to the left and lowers the whole PV curve, so less debt is sustainable.' },
          { sym: '\\beta', name: 'Discount factor', eq: 'PV(\\tau) = s(\\tau)/(1-\\beta)',
            text: 'Converts the per-period surplus into a present value. Raising $\\beta$ toward 0.99 stretches the PV curve up (and deficits down), so the same tax system can back far more debt; $\\tau^*$ does not move.' },
          { sym: 'y_0', name: 'Untaxed output', eq: 'y(\\tau) = y_0\\,(1-\\tau)^{\\varepsilon}',
            text: 'Size of the tax base before any tax distortion. Revenue $\\tau\\, y(\\tau)$ scales one for one with $y_0$, so the curves rise but the peak $\\tau^*$ does not move.' },
          { sym: 'G', name: 'Government spending', eq: 's(\\tau) = \\tau\\, y(\\tau) - G',
            text: 'Spending subtracted from revenue to get the primary surplus $s$. More spending shifts the PV curve down by $G/(1-\\beta)$ and shrinks the green sustainable zone; the dashed revenue curve does not move.' },
          { sym: 'B_{t-1}/P_t', name: 'Real debt to back', eq: 'B_{t-1}/P_t \\le \\max_{\\tau} PV(\\tau)',
            text: 'Real value of debt the surpluses must back (red dashed line). If it sits above the peak of the PV curve, no tax rate can repay it and the chart reports UNSUSTAINABLE.' },
        ]" />
        <div class="viz-chart">
          <svg ref="svg1Ref" style="width:100%; height:auto;"></svg>
        </div>
        <div style="padding:8px 4px; font-size:0.8rem; color:var(--text-tertiary);">
          Yellow dashed line: revenue-maximising tax rate τ* = {{ (optimalTau * 100).toFixed(1) }}%.
          Green shading: tax rates where PV surplus exceeds current debt (sustainable zone).
        </div>
      </div>
    </section>

    <!-- Viz 2: r vs g Explorer -->
    <section class="viz-section">
      <h2>r vs g Debt Sustainability Explorer</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          The debt-to-GDP accumulation equation b<sub>t+1</sub> = (1+r)/(1+g)·b<sub>t</sub> − s (a discrete-time
          version of the book's (6.4), with b the debt/GDP ratio and s the surplus/GDP ratio) shows
          that when r &lt; g, even a government running small deficits can achieve a stable debt ratio.
          Three paths start from the same b<sub>0</sub> with the same s: the baseline, a favourable lower-(r − g)
          path and an adverse higher-(r − g) path. This is perfect-foresight arithmetic; §6.4 explains why
          measured r &lt; g need not make debt a free lunch.
        </span>
      </p>
      <VizEquation label="Model plotted below" :latex="'\\begin{aligned} b_{t+1} &= \\dfrac{1+r}{1+g}\\, b_t - s, \\quad b_0 \\text{ given} && \\text{debt/GDP, discrete (6.4)} \\\\ (r, g) &\\to (\\max(0,\\, r - 0.015),\\ g + 0.01) && \\text{lower-}(r-g)\\text{ path} \\\\ (r, g) &\\to (r + 0.02,\\ \\max(0,\\, g - 0.01)) && \\text{higher-}(r-g)\\text{ path} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="b0" :min="0.1" :max="2" :step="0.05"
            label="$b_0$ (initial debt/GDP)" unit="" style="flex:1; min-width:160px;" />
          <SliderControl v-model="rRate" :min="0" :max="0.08" :step="0.005"
            label="$r$ (real interest rate)" unit="" style="flex:1; min-width:160px;" />
          <SliderControl v-model="gRate" :min="0" :max="0.06" :step="0.005"
            label="$g$ (growth rate)" unit="" style="flex:1; min-width:160px;" />
          <SliderControl v-model="surplus" :min="-0.05" :max="0.05" :step="0.005"
            label="$s$ (primary surplus/GDP)" unit="" style="flex:1; min-width:160px;" />
        </div>
        <ParamHints :items="[
          { sym: 'b_0', name: 'Initial debt/GDP', eq: 'b_{t+1} = \\tfrac{1+r}{1+g}\\, b_t - s',
            text: 'Starting debt ratio for all three paths (0.9 = 90% of GDP). A larger $b_0$ magnifies the effect of $r - g$, which acts on the stock of debt.' },
          { sym: 'r', name: 'Real interest rate', eq: 'b_{t+1} = \\tfrac{1+r}{1+g}\\, b_t - s',
            text: 'Real rate paid on debt in the baseline path (the other two paths shift it by $-1.5$ and $+2$ points). With $r > g$ the debt ratio snowballs unless the surplus covers $\\tfrac{r-g}{1+g}\\, b_t$.' },
          { sym: 'g', name: 'Growth rate', eq: 'b_{t+1} = \\tfrac{1+r}{1+g}\\, b_t - s',
            text: 'Real GDP growth in the baseline path (the other two paths shift it by $+1$ and $-1$ point). With $g > r$ the ratio converges on its own, the $r < g$ case of §6.4.' },
          { sym: 's', name: 'Primary surplus/GDP', eq: 'b_{t+1} = \\tfrac{1+r}{1+g}\\, b_t - s',
            text: 'Constant primary surplus as a share of GDP, the same in all three paths; negative values are deficits. A surplus pulls every path down; a deficit pushes them up, even when $r < g$ (the ratio then settles at $-s(1+g)/(g-r)$).' },
        ]" />
        <div style="padding:4px 4px 12px; font-size:0.82rem; font-weight:600;"
          :style="{ color: rRate < gRate ? '#4caf50' : '#e05252' }">
          Current regime: {{ rRate < gRate ? 'r < g (self-stabilising)' : rRate === gRate ? 'r = g (neutral)' : 'r > g (unstable unless surpluses cover interest net of growth)' }}
          &nbsp;|&nbsp; r − g = {{ ((rRate - gRate) * 100).toFixed(2) }}pp
        </div>
        <div class="viz-chart">
          <svg ref="svg2Ref" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </section>

    <!-- Key Equations -->
    <section class="key-equations">
      <h3>Key Equations</h3>
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t\\, y_t} \\leq \\sum_{j=0}^{\\infty} \\left(\\prod_{k=1}^{j} \\frac{1+g_{t+k}}{1+r_{t+k}}\\right) \\frac{s^{\\max}_{t+j}}{y_{t+j}}'"
        description="Fiscal sustainability constraint: real debt must not exceed the present value of maximum feasible surpluses."
        :highlighted="true"
        purpose="Defines the fiscal limit: the maximum debt a government can sustain equals the present value of maximum feasible surpluses, beyond which no price level can restore solvency."
        intuition="There is an upper bound on how much surplus a government can extract -- the tax base has a Laffer curve peak. If accumulated debt exceeds the present value of this maximum surplus stream, no price level adjustment can make the government solvent. This is the fiscal theory's analogue of a sovereign debt crisis: not a choice to default, but an impossibility of generating enough surpluses."
        notation="B_{t-1} — nominal debt coming due at t; P_t — price level; y_t — real GDP; g_{t+k} — output growth rate; r_{t+k} — real interest rate; s^{max}_{t+j}/y_{t+j} — maximum feasible surplus-to-GDP ratio (perfect-foresight form; with risk, discount with the stochastic discount factor, not r − g — book §6.4.7)"
      />
      <EquationCard
        :latex="'b_{t+1} = \\frac{1+r}{1+g} \\, b_t - s_t'"
        description="Debt-to-GDP accumulation: when r > g, the debt ratio grows without bound absent sufficient surpluses."
        purpose="Describes the law of motion for the debt-to-GDP ratio, showing how the r-minus-g differential determines whether debt dynamics are stable or explosive."
        intuition="Each period, the debt ratio grows by the factor (1+r)/(1+g) -- interest costs net of GDP growth -- and is reduced by the primary surplus. When r > g, this factor exceeds 1 and debt snowballs unless surpluses are large enough to offset it. When r < g, even zero surpluses can stabilize debt because growth dilutes the ratio. This is the central equation in all fiscal sustainability analysis."
        notation="b_{t+1} — next-period debt-to-GDP ratio; r — real interest rate; g — output growth rate; b_t — current debt-to-GDP ratio; s_t — primary surplus-to-GDP ratio"
      />
      <EquationCard
        :latex="'R(\\tau) = \\tau \\cdot Y_0 (1-\\tau)^{\\varepsilon}, \\quad \\tau^* = \\frac{1}{1+\\varepsilon}'"
        description="Revenue function with output-tax elasticity ε. The revenue-maximising tax rate is τ* = 1/(1+ε)."
        purpose="Defines the Laffer curve for tax revenue, establishing that there is a maximum feasible revenue and hence a maximum feasible surplus for the fiscal limit calculation."
        intuition="Higher tax rates raise revenue per unit of output but shrink the tax base because output falls with taxation (elasticity epsilon). The revenue-maximising rate tau* balances these two effects. Beyond tau*, raising rates actually reduces revenue. The present value of revenue at tau* defines the absolute fiscal limit -- the highest debt level that can ever be sustained."
        notation="R(tau) — tax revenue as a function of the tax rate; tau — tax rate; Y_0 — baseline output level; epsilon — elasticity of output to taxation; tau* — revenue-maximising tax rate"
      />
    </section>

    <AppendixNotes :chapter="6" />
    <PracticeQuestions :chapter="6" />
    <EquationDrawer :chapter="6" />
  </div>
</template>
