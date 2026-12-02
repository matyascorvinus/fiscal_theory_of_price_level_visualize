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
import { useSeededRNG } from '../composables/useSeededRNG'

const accentColor = getPartColor(4)

// ─── Viz 1: US Debt & Surplus Time Series ───────────────────────────────────

const svg1Ref = ref<SVGSVGElement>()
const yearRange = ref<[number, number]>([1947, 2023])
const MIN_SPAN = 3
function setStartYear(v: number) {
  const end = Math.max(yearRange.value[1], Math.min(2023, v + MIN_SPAN))
  yearRange.value = [Math.min(v, end - MIN_SPAN), end]
}
function setEndYear(v: number) {
  const start = Math.min(yearRange.value[0], Math.max(1947, v - MIN_SPAN))
  yearRange.value = [start, Math.max(v, start + MIN_SPAN)]
}

// Synthetic data matching broad US fiscal patterns
function generateFiscalData() {
  const data: { year: number; debt: number; surplus: number }[] = []

  // Debt/GDP: ~110% post-WWII, falls to ~30% by 1980, rises to ~60% by 2000,
  // drops slightly then rises sharply to ~120% by 2023
  const debtPath = (y: number) => {
    if (y <= 1947) return 110
    if (y <= 1974) return 110 - (110 - 32) * ((y - 1947) / 27)
    if (y <= 1980) return 32 + (35 - 32) * ((y - 1974) / 6)
    if (y <= 1994) return 35 + (65 - 35) * ((y - 1980) / 14)
    if (y <= 2001) return 65 - (65 - 56) * ((y - 1994) / 7)
    if (y <= 2009) return 56 + (82 - 56) * ((y - 2001) / 8)
    if (y <= 2020) return 82 + (107 - 82) * ((y - 2009) / 11)
    return 107 + (120 - 107) * ((y - 2020) / 3)
  }

  // Surplus/GDP: mostly deficits, brief surpluses 1998-2001
  const surplusPath = (y: number) => {
    if (y <= 1960) return -0.5 + Math.sin((y - 1947) * 0.8) * 0.8
    if (y <= 1969) return -0.8 + (y - 1960) * 0.15
    if (y <= 1975) return -0.2 - (y - 1969) * 0.5
    if (y <= 1979) return -3.2 + (y - 1975) * 0.5
    if (y <= 1983) return -1.2 - (y - 1979) * 0.7
    if (y <= 1989) return -4.0 + (y - 1983) * 0.55
    if (y <= 1992) return -0.7 - (y - 1989) * 1.0
    if (y <= 1998) return -3.7 + (y - 1992) * 0.75
    if (y <= 2000) return 0.8 + (y - 1998) * 0.3
    if (y <= 2001) return 1.4
    if (y <= 2004) return 1.4 - (y - 2001) * 1.7
    if (y <= 2007) return -3.7 + (y - 2004) * 1.0
    if (y <= 2009) return -0.7 - (y - 2007) * 4.5
    if (y <= 2015) return -9.7 + (y - 2009) * 1.3
    if (y <= 2019) return -1.9 - (y - 2015) * 0.15
    if (y <= 2020) return -2.5 - 12
    if (y <= 2022) return -14.5 + (y - 2020) * 6
    return -2.5
  }

  const rng = useSeededRNG(1947)   // same noise on every visit
  for (let y = 1947; y <= 2023; y++) {
    data.push({
      year: y,
      debt: Math.max(0, debtPath(y) + (rng.next() - 0.5) * 1.5),
      surplus: surplusPath(y) + (rng.next() - 0.5) * 0.3,
    })
  }
  return data
}

const fiscalData = generateFiscalData()

const filteredData = computed(() =>
  fiscalData.filter(d => d.year >= yearRange.value[0] && d.year <= yearRange.value[1])
)

function drawChart1() {
  const el = svg1Ref.value
  if (!el) return
  const data = filteredData.value
  if (!data.length) return

  const W = 720, H = 360
  const M = { top: 28, right: 72, bottom: 48, left: 64 }
  const iW = W - M.left - M.right
  const iH = H - M.top - M.bottom

  d3.select(el).selectAll('*').remove()

  const svg = d3.select(el)
    .attr('viewBox', `0 0 ${W} ${H}`)
    .attr('preserveAspectRatio', 'xMidYMid meet')

  const g = svg.append('g').attr('transform', `translate(${M.left},${M.top})`)

  const y0 = data[0].year, y1 = data[data.length - 1].year
  const xScale = d3.scaleLinear()
    .domain([y0 - 0.5, y1 + 0.5])
    .range([0, iW])
  // Whole years only: a short window would otherwise get 2020.5 etc., printed as repeated years
  const yearTicks = d3.ticks(y0, y1, Math.min(8, y1 - y0 + 1)).filter(Number.isInteger)

  const debtExtent = d3.extent(data, d => d.debt) as [number, number]
  const yDebt = d3.scaleLinear().domain([0, Math.ceil(debtExtent[1] / 10) * 10 + 10]).range([iH, 0])

  const surplusExtent = d3.extent(data, d => d.surplus) as [number, number]
  const surplusAbsMax = Math.max(Math.abs(surplusExtent[0]), Math.abs(surplusExtent[1])) + 1
  const ySurplus = d3.scaleLinear().domain([-surplusAbsMax, surplusAbsMax]).range([iH, 0])

  // Gridlines
  g.append('g').attr('class', 'grid')
    .call(d3.axisLeft(yDebt).ticks(6).tickSize(-iW).tickFormat(() => ''))
    .selectAll('line').attr('stroke', '#2a2d3e').attr('stroke-dasharray', '3,3')
  g.select('.grid .domain').remove()

  // Bar chart for surplus (right axis)
  const barW = Math.max(1, (iW / (data.length + 1)) * 0.9)
  const zero = ySurplus(0)

  g.selectAll('.surplus-bar')
    .data(data)
    .join('rect')
    .attr('class', 'surplus-bar')
    .attr('x', d => xScale(d.year) - barW / 2)
    .attr('y', d => d.surplus >= 0 ? ySurplus(d.surplus) : zero)
    .attr('width', barW)
    .attr('height', d => Math.abs(ySurplus(d.surplus) - zero))
    .attr('fill', d => d.surplus >= 0 ? '#4caf50' : '#e05252')
    .attr('opacity', 0.65)

  // Debt line
  const line = d3.line<{ year: number; debt: number }>()
    .x(d => xScale(d.year))
    .y(d => yDebt(d.debt))
    .curve(d3.curveCatmullRom)

  g.append('path')
    .datum(data)
    .attr('fill', 'none')
    .attr('stroke', accentColor)
    .attr('stroke-width', 2.5)
    .attr('d', line)

  // X Axis
  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(xScale).tickValues(yearTicks).tickFormat(d3.format('d')))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')
  g.select('.domain').attr('stroke', '#2a2d3e')

  // Left axis (debt)
  g.append('g')
    .call(d3.axisLeft(yDebt).ticks(6).tickFormat(d => `${d}%`))
    .selectAll('text').attr('fill', accentColor).attr('font-size', '11px')

  // Right axis (surplus)
  g.append('g').attr('transform', `translate(${iW},0)`)
    .call(d3.axisRight(ySurplus).ticks(6).tickFormat(d => `${d}%`))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  // Axis labels
  g.append('text').attr('transform', 'rotate(-90)')
    .attr('y', -54).attr('x', -iH / 2)
    .attr('text-anchor', 'middle').attr('fill', accentColor).attr('font-size', '12px')
    .text('Debt / GDP (%)')

  g.append('text').attr('transform', 'rotate(-90)')
    .attr('y', iW + 60).attr('x', -iH / 2)
    .attr('text-anchor', 'middle').attr('fill', '#9b97a0').attr('font-size', '12px')
    .text('Surplus / GDP (%)')

  // Legend
  const leg = g.append('g').attr('transform', `translate(${iW - 220}, -20)`)
  leg.append('line').attr('x1', 0).attr('x2', 22).attr('y1', 5).attr('y2', 5)
    .attr('stroke', accentColor).attr('stroke-width', 2.5)
  leg.append('text').attr('x', 28).attr('y', 9).attr('fill', '#e8e6e3').attr('font-size', '11px').text('Debt/GDP')
  leg.append('rect').attr('x', 90).attr('y', 0).attr('width', 12).attr('height', 10).attr('fill', '#4caf50').attr('opacity', 0.8)
  leg.append('text').attr('x', 106).attr('y', 9).attr('fill', '#e8e6e3').attr('font-size', '11px').text('Surplus')
  leg.append('rect').attr('x', 160).attr('y', 0).attr('width', 12).attr('height', 10).attr('fill', '#e05252').attr('opacity', 0.8)
  leg.append('text').attr('x', 176).attr('y', 9).attr('fill', '#e8e6e3').attr('font-size', '11px').text('Deficit')
}

// ─── Viz 2: Inflation Decomposition ─────────────────────────────────────────

const svg2Ref = ref<SVGSVGElement>()
const surplusShare = ref(0.5)
const discountShare = ref(0.3)
const growthShare = ref(0.2)

// Normalize so components sum to 1
const normalized = computed(() => {
  const total = surplusShare.value + discountShare.value + growthShare.value
  if (total === 0) return { s: 0.33, r: 0.33, g: 0.34 }
  return {
    s: surplusShare.value / total,
    r: discountShare.value / total,
    g: growthShare.value / total,
  }
})

const periods = [
  '1970s', '1980s', '1990s', '2000s', '2008-09', '2020-22'
]

// Synthetic unexpected inflation magnitudes (percentage points)
const baseInflation = [4.5, 3.2, -1.8, 0.9, -2.1, 6.8]

function drawChart2() {
  const el = svg2Ref.value
  if (!el) return

  const W = 720, H = 320
  const M = { top: 28, right: 140, bottom: 48, left: 64 }
  const iW = W - M.left - M.right
  const iH = H - M.top - M.bottom

  d3.select(el).selectAll('*').remove()

  const svg = d3.select(el)
    .attr('viewBox', `0 0 ${W} ${H}`)
    .attr('preserveAspectRatio', 'xMidYMid meet')

  const g = svg.append('g').attr('transform', `translate(${M.left},${M.top})`)

  const n = normalized.value

  // For each period, decompose into 3 components based on shares
  // π ≈ (−Δs) + (+Δr) + (−Δg): each bar is that term's CONTRIBUTION to unexpected inflation,
  // so the three bars sum to the net. (The underlying news has the opposite sign for s and g:
  // e.g. a +4.5pp inflation with 50% surplus share means surplus news Δs = −2.25.)
  const decomposed = baseInflation.map(total => ({
    surplus: total * n.s,     // −Δs contribution (bad surplus news → higher inflation)
    discount: total * n.r,    // +Δr contribution (higher discount rates → higher inflation)
    growth: total * n.g,      // −Δg contribution (lower growth → higher inflation)
    net: total,
  }))

  const xScale = d3.scaleBand().domain(periods).range([0, iW]).padding(0.25)
  const allVals = decomposed.flatMap(d => [d.surplus, d.discount, d.growth, d.net])
  const absMax = Math.max(Math.abs(d3.min(allVals) ?? 0), Math.abs(d3.max(allVals) ?? 0)) + 1
  const yScale = d3.scaleLinear().domain([-absMax, absMax]).range([iH, 0])

  // Gridlines
  g.append('g').attr('class', 'grid')
    .call(d3.axisLeft(yScale).ticks(6).tickSize(-iW).tickFormat(() => ''))
    .selectAll('line').attr('stroke', '#2a2d3e').attr('stroke-dasharray', '3,3')
  g.select('.grid .domain').remove()

  // Zero line
  g.append('line').attr('x1', 0).attr('x2', iW)
    .attr('y1', yScale(0)).attr('y2', yScale(0))
    .attr('stroke', '#4a4d5e').attr('stroke-width', 1.5)

  const bw = xScale.bandwidth() / 3
  const colors = { surplus: '#26c6da', discount: '#e05252', growth: '#f3df31' }

  decomposed.forEach((d, i) => {
    const cx = xScale(periods[i])! + xScale.bandwidth() / 2

    // Surplus bar
    const sy = d.surplus >= 0 ? yScale(d.surplus) : yScale(0)
    const sh = Math.abs(yScale(d.surplus) - yScale(0))
    g.append('rect').attr('x', cx - bw * 1.5).attr('y', sy).attr('width', bw - 2).attr('height', sh)
      .attr('fill', colors.surplus).attr('opacity', 0.8)

    // Discount bar
    const dy = d.discount >= 0 ? yScale(d.discount) : yScale(0)
    const dh = Math.abs(yScale(d.discount) - yScale(0))
    g.append('rect').attr('x', cx - bw * 0.5).attr('y', dy).attr('width', bw - 2).attr('height', dh)
      .attr('fill', colors.discount).attr('opacity', 0.8)

    // Growth bar
    const gy = d.growth >= 0 ? yScale(d.growth) : yScale(0)
    const gh = Math.abs(yScale(d.growth) - yScale(0))
    g.append('rect').attr('x', cx + bw * 0.5).attr('y', gy).attr('width', bw - 2).attr('height', gh)
      .attr('fill', colors.growth).attr('opacity', 0.8)

    // Net marker
    g.append('line')
      .attr('x1', xScale(periods[i])!).attr('x2', xScale(periods[i])! + xScale.bandwidth())
      .attr('y1', yScale(d.net)).attr('y2', yScale(d.net))
      .attr('stroke', '#e8e6e3').attr('stroke-width', 2).attr('stroke-dasharray', '4,2')
  })

  // Axes
  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(xScale))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  g.append('g')
    .call(d3.axisLeft(yScale).ticks(6).tickFormat(d => `${d}pp`))
    .selectAll('text').attr('fill', '#9b97a0').attr('font-size', '11px')

  g.append('text').attr('transform', 'rotate(-90)')
    .attr('y', -52).attr('x', -iH / 2)
    .attr('text-anchor', 'middle').attr('fill', '#9b97a0').attr('font-size', '12px')
    .text('Unexpected inflation (pp)')
  g.append('text').attr('x', 0).attr('y', -12)
    .attr('fill', '#9b97a0').attr('font-size', '11px').attr('font-style', 'italic')
    .text('Illustrative magnitudes, not estimates')

  // Legend
  const legX = iW + 16
  const legItems = [
    { label: '−Δsurplus', color: colors.surplus },
    { label: '+Δdisc. rate', color: colors.discount },
    { label: '−Δgrowth', color: colors.growth },
    { label: 'Net', color: '#e8e6e3', dash: true },
  ]
  legItems.forEach((item, i) => {
    if (item.dash) {
      g.append('line').attr('x1', legX).attr('x2', legX + 18).attr('y1', i * 22 + 10).attr('y2', i * 22 + 10)
        .attr('stroke', item.color).attr('stroke-width', 2).attr('stroke-dasharray', '4,2')
    } else {
      g.append('rect').attr('x', legX).attr('y', i * 22).attr('width', 14).attr('height', 14)
        .attr('fill', item.color).attr('opacity', 0.85).attr('rx', 2)
    }
    g.append('text').attr('x', legX + 22).attr('y', i * 22 + 10)
      .attr('fill', '#9b97a0').attr('font-size', '11px').attr('dominant-baseline', 'middle')
      .text(item.label)
  })
}

watch(filteredData, drawChart1)
watch([surplusShare, discountShare, growthShare], drawChart2)

onMounted(() => {
  drawChart1()
  drawChart2()
})

let resizeObs: ResizeObserver | null = null
onMounted(() => {
  resizeObs = new ResizeObserver(() => { drawChart1(); drawChart2() })
  if (svg1Ref.value?.parentElement) resizeObs.observe(svg1Ref.value.parentElement)
})
onUnmounted(() => resizeObs?.disconnect())
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <div class="chapter-number" :style="{ color: accentColor }">Chapter 4</div>
      <h1 class="chapter-title">Debt, Deficits, Discount Rates, and Inflation</h1>
      <p class="chapter-subtitle">
        The fiscal theory connects government debt valuation to the price level through the
        intertemporal budget constraint. Unexpected inflation can be decomposed into news about
        future surpluses, real discount rates, and growth — paralleling the dividend-discount
        model for stocks.
      </p>
      <ChapterKeyIntuitions :items="[
        'Campbell-Shiller for government: surprise inflation = unexpected news about future surpluses + real discount rates + growth — identical structure to stock return decomposition.',
        'U.S. data: in response to an inflation shock, surplus-to-GDP responses are s-shaped and sum to nearly zero, so discount-rate news (~1%) and growth news (~0.5%) — not surplus news — account for the decline in the present value of surpluses.',
        'R vs G debate: when the real interest rate exceeds economic growth, debt dynamics require sustained primary surpluses to avoid an explosive path.',
        'Fiscal present value accounting: implicit liabilities (pensions, healthcare) matter for price stability — credible long-run fiscal adjustment is necessary, not just current surpluses.',
      ]" />
    </header>

    <!-- Viz 1: US Fiscal Time Series -->
    <section class="viz-section">
      <h2>U.S. Debt &amp; Surplus History (1947–2023)</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          Stylized synthetic series (hand-built to mimic broad U.S. patterns, with small fixed noise — not actual data).
          The orange line tracks the federal debt-to-GDP ratio; bars show the total surplus (green)
          or deficit (red), including interest costs. Post-WWII debt reduction, the Reagan-era rise, the 1990s surpluses, and
          the post-2008 and COVID-era surges are all visible. The accounting below says how the two
          series are linked in real data; the stylized series are drawn by hand, not generated from it.
          The book's valuation equation wants the <em>primary</em> surplus s<sub>t</sub>, before interest
          (Sec. 4.1).
        </span>
      </p>
      <VizEquation label="Accounting (series are stylized)" :latex="'\\begin{aligned} b_t &= \\frac{1+i_{t-1}}{(1+\\pi_t)(1+g_t)}\\, b_{t-1} - s_t, \\;\\; b_t = \\frac{B_t}{P_t Y_t} && \\text{debt-to-GDP flow, one-period debt; } s_t = \\text{primary surplus/GDP} \\\\ \\text{surplus}_t &= s_t - \\frac{i_{t-1}\\, b_{t-1}}{(1+\\pi_t)(1+g_t)} && \\text{bars: total surplus, after interest} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls" style="flex-direction:column; gap:8px;">
          <div style="display:flex; align-items:center; gap:16px; flex-wrap:wrap;">
            <span style="font-size:0.85rem; font-weight:600; color:var(--text-secondary);">Time Window</span>
            <div style="display:flex; align-items:center; gap:8px; flex:1; min-width:200px;">
              <span style="font-size:0.75rem; color:var(--text-tertiary);">Start</span>
              <input type="range" min="1947" max="2020" step="1" :value="yearRange[0]"
                @input="setStartYear(parseInt(($event.target as HTMLInputElement).value))"
                style="flex:1; accent-color:var(--accent);" />
              <span style="font-size:0.8rem; font-family:monospace; color:var(--accent); min-width:36px;">{{ yearRange[0] }}</span>
            </div>
            <div style="display:flex; align-items:center; gap:8px; flex:1; min-width:200px;">
              <span style="font-size:0.75rem; color:var(--text-tertiary);">End</span>
              <input type="range" min="1950" max="2023" step="1" :value="yearRange[1]"
                @input="setEndYear(parseInt(($event.target as HTMLInputElement).value))"
                style="flex:1; accent-color:var(--accent);" />
              <span style="font-size:0.8rem; font-family:monospace; color:var(--accent); min-width:36px;">{{ yearRange[1] }}</span>
            </div>
          </div>
          <ParamHints :items="[
            { sym: 't_0', name: 'Window start (display control)', text: 'Not a model parameter: the first year plotted. Starting after 1975 hides the long postwar paydown of WWII debt, which steady primary surpluses (with inflation and growth, the $\\pi_t$ and $g_t$ terms) helped achieve.' },
            { sym: 't_1', name: 'Window end (display control)', text: 'Not a model parameter: the last year plotted. Narrow windows zoom in on single episodes, such as the 1990s surpluses that pushed $b_t$ down or the 2008 and 2020 deficits that pushed it up.' },
          ]" />
        </div>
        <div class="viz-chart">
          <svg ref="svg1Ref" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </section>

    <!-- Viz 2: Inflation Decomposition -->
    <section class="viz-section">
      <h2>Inflation Decomposition</h2>
      <p class="prose" style="margin-bottom:16px;">
        <span style="color:var(--text-secondary)">
          Unexpected inflation equals news about future surplus-to-GDP ratios, GDP growth and real
          discount rates — identity (4.14), shown here with one-period debt (ω = 0).
          Each bar is that term's contribution to unexpected inflation, so the bars sum to the dashed total.
          The episode totals Π<sub>e</sub> are illustrative numbers, not estimates; the sliders only
          set the weights w that split each total among the three sources. Cochrane's VAR (Table 4.2) finds that a 1% inflation shock
          comes with roughly 1% discount-rate news and 0.5% growth news, and almost no news about
          the surplus-to-GDP ratio.
        </span>
      </p>
      <VizEquation label="Identity and illustrative split" :latex="'\\begin{aligned} \\Delta E_t \\pi_t &= \\underbrace{-\\sum_{j=0}^{\\infty} \\Delta E_t \\tilde s_{t+j}}_{\\text{surplus news}} \\; \\underbrace{- \\sum_{j=0}^{\\infty} \\Delta E_t g_{t+j}}_{\\text{growth news}} \\; + \\underbrace{\\sum_{j=1}^{\\infty} \\Delta E_t r_{t+j}}_{\\text{discount-rate news}} && \\text{(4.14) with } \\omega = 0 \\\\ \\text{bar}_x &= \\frac{w_x}{w_{\\tilde s} + w_g + w_r}\\, \\Pi_e, \\quad x \\in \\{\\tilde s, g, r\\} && \\text{illustrative: episode total } \\Pi_e \\text{ split by normalized weights} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="surplusShare" :min="0" :max="1" :step="0.05"
            label="$w_{\tilde s}$ (surplus-news weight)" style="flex:1; min-width:180px;" />
          <SliderControl v-model="discountShare" :min="0" :max="1" :step="0.05"
            label="$w_r$ (discount-rate-news weight)" style="flex:1; min-width:180px;" />
          <SliderControl v-model="growthShare" :min="0" :max="1" :step="0.05"
            label="$w_g$ (growth-news weight)" style="flex:1; min-width:180px;" />
          <ParamHints :items="[
            { sym: 'w_{\\tilde s}', name: 'Surplus-news weight (illustrative)', eq: '\\text{bar}_{\\tilde s} = \\frac{w_{\\tilde s}}{w_{\\tilde s} + w_g + w_r}\\, \\Pi_e',
              text: 'Share of each episode total assigned to the term $-\\sum_j \\Delta E_t \\tilde s_{t+j}$: news of lower future surplus-to-GDP ratios lowers the present value backing the debt and raises inflation (cyan bars).' },
            { sym: 'w_r', name: 'Discount-rate-news weight (illustrative)', eq: '\\text{bar}_r = \\frac{w_r}{w_{\\tilde s} + w_g + w_r}\\, \\Pi_e',
              text: 'Share assigned to $\\sum_{j \\ge 1} \\Delta E_t r_{t+j}$: news of higher expected real returns on government debt lowers the value of the same surpluses, an inflationary force (red bars). In Cochrane\'s VAR this term does most of the work.' },
            { sym: 'w_g', name: 'Growth-news weight (illustrative)', eq: '\\text{bar}_g = \\frac{w_g}{w_{\\tilde s} + w_g + w_r}\\, \\Pi_e',
              text: 'Share assigned to $-\\sum_j \\Delta E_t g_{t+j}$: lower growth shrinks future surpluses for a given surplus-to-GDP ratio $\\tilde s$ and raises inflation (yellow bars). The three weights are normalized to sum to one.' },
          ]" />
        </div>
        <div style="font-size:0.8rem; color:var(--text-tertiary); padding:0 16px 12px;">
          Normalized weights: surplus {{ (normalized.s * 100).toFixed(0) }}%,
          discount rate {{ (normalized.r * 100).toFixed(0) }}%,
          growth {{ (normalized.g * 100).toFixed(0) }}%.
          Dashed line = total unexpected inflation.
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
        :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j \\, s_{t+j}'"
        description="Real value of outstanding nominal debt equals the present value of future real primary surpluses — the government debt valuation equation (an equilibrium condition, not a budget constraint; Sec. 1.8)."
        purpose="Restates the core FTPL valuation identity in the context of debt and deficit analysis, serving as the departure point for decomposing inflation into its fiscal sources."
        intuition="This equation is the debt valuation (equilibrium) condition read as a price-level determination equation -- Cochrane stresses it is not a budget constraint that holds at any price level. Whatever the path of debt and deficits, the price level must always adjust to make this equation hold. Large accumulated debt (high B) relative to expected surpluses must be resolved by a higher price level -- there is no free lunch from deficit spending."
        notation="B_{t-1} — nominal government debt; P_t — price level; beta — discount factor; s_{t+j} — real primary surplus at t+j"
      />
      <EquationCard
        :latex="'\\pi_t^u \\approx -\\sum_{j=0}^{\\infty} \\rho^j \\Delta^e \\tilde{s}_{t+j} + \\sum_{j=1}^{\\infty} \\rho^j \\Delta^e r_{t+j} - \\sum_{j=0}^{\\infty} \\rho^j \\Delta^e g_{t+j}'"
        description="Unexpected inflation is driven by news about future surpluses (negative), real discount rates (positive), and output growth (negative) — identical in structure to stock price revisions."
        :highlighted="true"
        purpose="Decomposes unexpected inflation into three orthogonal news components -- surplus news, discount rate news, and growth news -- providing a structural variance decomposition for empirical analysis."
        intuition="Just as unexpected stock returns can be decomposed into cashflow news and discount rate news (Campbell-Shiller), unexpected inflation decomposes into fiscal news. Bad news about future surpluses raises inflation. Higher expected discount rates raise inflation by reducing the present value of future surpluses. Higher expected growth lowers inflation by expanding the tax base. This decomposition maps directly to the data."
        notation="pi_t^u — unexpected inflation; Delta^e s_tilde_{t+j} — revision in expected (scaled) surplus; Delta^e r_{t+j} — revision in expected real discount rate; Delta^e g_{t+j} — revision in expected output growth; rho — constant of linearization (one-period debt, cf. eq. 3.22)"
      />
      <EquationCard
        :latex="'b_t = E_t \\sum_{j=0}^{\\infty} \\left(\\prod_{k=1}^{j} \\frac{1+g_{t+k}}{1+r_{t+k}}\\right) s_{t+j}'"
        description="Debt-to-GDP ratio equals present value of surplus-to-GDP ratios, with growth-adjusted discount factors."
        purpose="Expresses the valuation identity in ratio-to-GDP form with growth-adjusted discount factors, making it directly comparable to observed debt-to-GDP and surplus-to-GDP data."
        intuition="When the economy grows, the same surplus becomes a smaller fraction of GDP. The effective discount factor is (1+g)/(1+r) rather than just 1/(1+r). When g > r, even modest surpluses can support large debt ratios because growth dilutes debt faster than interest accumulates. This is why the r vs g comparison is central to fiscal sustainability debates."
        notation="b_t — debt-to-GDP ratio; E_t — expectations operator; g_{t+k} — output growth rate; r_{t+k} — real interest rate; s_{t+j} — primary surplus-to-GDP ratio"
      />
    </section>

    <AppendixNotes :chapter="4" />
    <PracticeQuestions :chapter="4" />
    <EquationDrawer :chapter="4" />
  </div>
</template>

