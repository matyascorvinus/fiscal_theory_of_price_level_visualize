<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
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

const ACCENT = getPartColor(21)

// ── Synthetic monthly data 2019-01 to 2023-12 ───────────────────────────────
// Realistic but synthetic — captures the broad contours of the COVID episode.
const MONTHS = (() => {
  const arr: { date: Date; transfers: number; m2Growth: number; cpi: number }[] = []
  const start = new Date(2019, 0, 1)
  let cumTransfers = 0

  for (let i = 0; i < 60; i++) {
    const d = new Date(start)
    d.setMonth(start.getMonth() + i)
    const t = i  // 0-59

    // Fiscal transfers: spikes at CARES (Mar 2020 = t 14), Dec 2020 (t 23), ARP (Mar 2021 = t 26)
    // (t = 0 is Jan 2019, so month index = 12*(year-2019) + month0)
    let monthlyTransfer = 0
    if (t === 14) monthlyTransfer = 2.2   // CARES Act
    else if (t === 15) monthlyTransfer = 0.3
    else if (t === 16 || t === 17) monthlyTransfer = 0.15
    else if (t === 23) monthlyTransfer = 0.9   // Dec 2020 stimulus ($900B, matches annotation)
    else if (t === 26) monthlyTransfer = 1.9   // ARP
    else if (t >= 13 && t <= 30) monthlyTransfer = 0.12
    else monthlyTransfer = 0.02

    cumTransfers += monthlyTransfer

    // M2 growth rate (annualized %)
    let m2GrowthRate = 6  // pre-COVID baseline
    if (t >= 15 && t <= 25) m2GrowthRate = 18 + Math.max(0, 10 - (t - 15) * 1.5)
    else if (t > 25 && t <= 35) m2GrowthRate = 12 - (t - 25) * 1.0
    // 2022–23 contraction: M2 YoY turned negative, bottoming near −4% in early 2023
    else if (t > 35 && t <= 51) m2GrowthRate = 5 - (t - 35) * 0.5625   // → −4% at Apr 2023
    else if (t > 51) m2GrowthRate = -4 + (t - 51) * 0.25               // → −2% by Dec 2023

    // CPI (YoY %, scaled for realism)
    let yoyCpi = 2.0
    if (t >= 27 && t <= 40) yoyCpi = 2.0 + (t - 27) * 0.45
    else if (t > 40 && t <= 50) yoyCpi = 8.5 - (t - 40) * 0.55
    else if (t > 50) yoyCpi = 3.5 - (t - 50) * 0.3

    arr.push({ date: d, transfers: cumTransfers, m2Growth: m2GrowthRate, cpi: Math.max(0, yoyCpi) })
  }
  return arr
})()

// Events
const EVENTS = [
  { date: new Date(2020, 2, 1), label: 'CARES Act\n$2.2T', short: 'CARES' },
  { date: new Date(2020, 11, 1), label: 'Dec Stimulus\n$900B', short: 'Dec\'20' },
  { date: new Date(2021, 2, 1), label: 'ARP\n$1.9T', short: 'ARP' },
  { date: new Date(2021, 2, 1), label: 'Fed taper\nsignal', short: 'Taper' },
  { date: new Date(2022, 2, 1), label: 'Fed hikes\nbegin', short: 'Hike' },
]

const timelineSvgRef = ref<SVGSVGElement>()

function drawTimeline() {
  const el = timelineSvgRef.value
  if (!el) return
  const W = el.clientWidth || 760
  const H = 380
  const m = { top: 50, right: 70, bottom: 60, left: 66 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const xSc  = d3.scaleTime().domain(d3.extent(MONTHS, d => d.date) as [Date, Date]).range([0, iW])
  const ySc1 = d3.scaleLinear().domain([0, d3.max(MONTHS, d => d.transfers)! * 1.1]).range([iH, 0])
  const ySc2 = d3.scaleLinear()
    .domain([Math.min(0, d3.min(MONTHS, d => d.m2Growth)! * 1.15), d3.max(MONTHS, d => d.m2Growth)! * 1.15])
    .range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)

  // Fiscal transfers: area chart (left axis)
  const areaFn = d3.area<typeof MONTHS[0]>()
    .x(d => xSc(d.date)).y0(iH).y1(d => ySc1(d.transfers))
  g.append('path').datum(MONTHS).attr('d', areaFn)
    .attr('fill', ACCENT).attr('opacity', 0.25)
  g.append('path').datum(MONTHS)
    .attr('d', d3.line<typeof MONTHS[0]>().x(d => xSc(d.date)).y(d => ySc1(d.transfers)))
    .attr('fill', 'none').attr('stroke', ACCENT).attr('stroke-width', 2)

  // M2 growth: line (right axis)
  g.append('path').datum(MONTHS)
    .attr('d', d3.line<typeof MONTHS[0]>().x(d => xSc(d.date)).y(d => ySc2(d.m2Growth)))
    .attr('fill', 'none').attr('stroke', '#26c6da').attr('stroke-width', 2).attr('stroke-dasharray', '5,3')

  // Event annotations
  // Each event gets its own label tier: Dec 2020 and Mar 2021 are only 3 months apart,
  // and on narrow screens same-height labels ran into each other.
  EVENTS.slice(0, 3).forEach((ev, k) => {
    const xPos = xSc(ev.date)
    g.append('line').attr('x1', xPos).attr('x2', xPos).attr('y1', 0).attr('y2', iH)
      .attr('stroke', '#888').attr('stroke-width', 0.9).attr('stroke-dasharray', '3,3')
    ev.label.split('\n').forEach((line, i) => {
      g.append('text').attr('x', xPos + 3).attr('y', 10 + k * 28 + i * 11)
        .attr('font-size', 9).attr('fill', 'var(--text-tertiary)').text(line)
    })
  })

  // Axes
  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(xSc).ticks(d3.timeMonth.every(6)).tickFormat(d3.timeFormat('%b\'%y') as any))
  g.append('g').call(d3.axisLeft(ySc1).ticks(5).tickFormat(d => `$${d}T`))
  g.append('g').attr('transform', `translate(${iW},0)`)
    .call(d3.axisRight(ySc2).ticks(5).tickFormat(d => `${d}%`))

  // Axis labels
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -56)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', ACCENT).text('Cumulative Transfers ($T)')
  g.append('text').attr('transform', 'rotate(90)').attr('x', iH / 2).attr('y', -(iW + 56))
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', '#26c6da').text('M2 Growth (%, ann.)')

  // Legend
  const leg = svg.append('g').attr('transform', `translate(${m.left + 10},12)`)
  leg.append('rect').attr('width', 18).attr('height', 10).attr('y', -2).attr('fill', ACCENT).attr('opacity', 0.5)
  leg.append('text').attr('x', 22).attr('y', 8).attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('Cumul. transfers (left)')
  leg.append('line').attr('x1', 150).attr('x2', 168).attr('y1', 4).attr('y2', 4)
    .attr('stroke', '#26c6da').attr('stroke-width', 2).attr('stroke-dasharray', '5,3')
  leg.append('text').attr('x', 172).attr('y', 8).attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('M2 growth, ann. (right)')
}

// ── Viz 2: Inflation Decomposition ──────────────────────────────────────────
const decompSvgRef   = ref<SVGSVGElement>()
const fiscalWeight   = ref(0.55)
const monetaryWeight = ref(0.25)
const supplyWeight   = ref(0.20)

// U.S. CPI-U YoY % — quarterly averages of monthly YoY rates
const CPI_QUARTERLY = [
  { q: 'Q1\'19', cpi: 1.6 }, { q: 'Q2\'19', cpi: 1.8 }, { q: 'Q3\'19', cpi: 1.8 }, { q: 'Q4\'19', cpi: 2.0 },
  { q: 'Q1\'20', cpi: 2.1 }, { q: 'Q2\'20', cpi: 0.3 }, { q: 'Q3\'20', cpi: 1.2 }, { q: 'Q4\'20', cpi: 1.2 },
  { q: 'Q1\'21', cpi: 1.9 }, { q: 'Q2\'21', cpi: 4.8 }, { q: 'Q3\'21', cpi: 5.4 }, { q: 'Q4\'21', cpi: 6.7 },
  { q: 'Q1\'22', cpi: 8.0 }, { q: 'Q2\'22', cpi: 8.6 }, { q: 'Q3\'22', cpi: 8.3 }, { q: 'Q4\'22', cpi: 7.1 },
  { q: 'Q1\'23', cpi: 5.8 }, { q: 'Q2\'23', cpi: 4.0 }, { q: 'Q3\'23', cpi: 3.5 }, { q: 'Q4\'23', cpi: 3.2 },
]

function drawDecomposition() {
  const el = decompSvgRef.value
  if (!el) return
  const W = el.clientWidth || 760
  const H = 360
  const m = { top: 52, right: 30, bottom: 60, left: 56 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  // All three weights at zero would divide by zero: fall back to an equal split.
  const allZero = fiscalWeight.value + monetaryWeight.value + supplyWeight.value <= 0
  const fw = allZero ? 1 : fiscalWeight.value
  const mw = allZero ? 1 : monetaryWeight.value
  const sw = allZero ? 1 : supplyWeight.value
  const total = fw + mw + sw

  const data = CPI_QUARTERLY.map(d => ({
    q: d.q,
    fiscal:   (fw / total) * d.cpi,
    monetary: (mw / total) * d.cpi,
    supply:   (sw / total) * d.cpi,
    total:    d.cpi,
  }))

  const xSc = d3.scaleBand().domain(data.map(d => d.q)).range([0, iW]).padding(0.1)
  const yMax = d3.max(data, d => d.total)! * 1.12
  const ySc  = d3.scaleLinear().domain([0, yMax]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)

  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(xSc))
    .selectAll('text').attr('transform', 'rotate(-40)').attr('text-anchor', 'end').attr('font-size', 9)
  g.append('g').call(d3.axisLeft(ySc).ticks(6).tickFormat(d => `${d}%`))
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -40)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('CPI inflation, YoY %')

  const colors = [ACCENT, '#26c6da', '#f3df31']
  const keys   = ['fiscal', 'monetary', 'supply'] as const

  // Stacked bars
  data.forEach(d => {
    let yAcc = 0
    keys.forEach((k, ki) => {
      const val = d[k]
      g.append('rect')
        .attr('x', xSc(d.q)!).attr('y', ySc(yAcc + val))
        .attr('width', xSc.bandwidth()).attr('height', Math.max(0, iH - ySc(val)))
        .attr('fill', colors[ki]).attr('opacity', 0.85)
      yAcc += val
    })
  })

  // Total CPI line
  g.append('path')
    .datum(data)
    .attr('d', d3.line<typeof data[0]>()
      .x(d => xSc(d.q)! + xSc.bandwidth() / 2)
      .y(d => ySc(d.total)))
    .attr('fill', 'none').attr('stroke', 'var(--text-primary)').attr('stroke-width', 1.5).attr('stroke-dasharray', '3,2').attr('opacity', 0.7)

  svg.append('text').attr('x', W / 2).attr('y', 16)
    .attr('text-anchor', 'middle').attr('font-size', 11.5).attr('font-weight', '700')
    .attr('fill', 'var(--text-primary)')
    .text(allZero ? 'Illustrative attribution (all weights 0: equal split shown)' : 'Illustrative attribution of actual CPI inflation')

  // Legend (own row below the title so the two never overlap)
  const step = Math.min(150, (W - m.left - 10) / 3)
  const leg = svg.append('g').attr('transform', `translate(${m.left + 4},28)`)
  const labels = [`Fiscal (${(fw * 100 / total).toFixed(0)}%)`, `Monetary (${(mw * 100 / total).toFixed(0)}%)`, `Supply (${(sw * 100 / total).toFixed(0)}%)`]
  labels.forEach((label, i) => {
    leg.append('rect').attr('x', i * step).attr('y', 0).attr('width', 14).attr('height', 10).attr('fill', colors[i]).attr('opacity', 0.85)
    leg.append('text').attr('x', i * step + 18).attr('y', 9).attr('font-size', 10).attr('fill', 'var(--text-secondary)').text(label)
  })
}

onMounted(() => { drawTimeline(); drawDecomposition() })
watch([fiscalWeight, monetaryWeight, supplyWeight], drawDecomposition)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 21</span>
      <h1 class="chapter-title">COVID-19 Inflation</h1>
      <p class="chapter-subtitle">
        The 2020–2023 inflation episode through the fiscal theory lens: massive transfers,
        M2 surge, and attribution of inflation across fiscal, monetary, and supply channels.
      </p>
      <ChapterKeyIntuitions :items="[
        'COVID fiscal shock (2020): approximately $5T in transfers created a massive, immediate surge in household net worth — a textbook active-fiscal shock in the FTPL framework.',
        'FTPL prediction: the price level must rise to devalue the real stock of outstanding debt and absorb the excess purchasing power created by unfunded fiscal transfers.',
        'Supply shocks versus inflation: in Cochrane\'s reading, supply-chain problems and demand shifts change relative prices; inflation, a rise of all prices and wages together, is a fall in the value of government debt. The decomposition chart below lets you choose a split; it does not estimate one.',
        'Will it continue? The book (finished in late 2021) argues that a one-time fiscal shock can still produce several years of inflation with sticky prices and a flat interest rate (Figs. 5.6–5.7), and that more depends on whether people expect future debts to be repaid. The 2022–2023 disinflation came after the book was written.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">Fiscal Shock + M2 Surge Timeline (2019–2023)</h2>
      <p class="prose">
        Cumulative fiscal transfers (area, left axis) vs. annualized M2 growth (dashed, right axis).
        Key policy events — CARES Act, December 2020 stimulus, American Rescue Plan — annotated.
        In the fiscal-theory reading the transfers came first and the money followed: about $3 trillion
        of the new debt was bought by the Fed and became reserves, and M2 rose about $5.5 trillion while
        federal debt held by the public rose about 30% (Cochrane Table 21.1). Both series are stylized
        monthly paths that trace the broad contours of the episode, not official data, and the equation
        is the lens for reading them, not something the chart computes.
      </p>
      <VizEquation :latex="'\\Delta \\ln P_t \\approx \\Delta \\ln B_{t-1} - \\Delta \\ln \\!\\left(\\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}\\right)'" label="FTPL lens (logs of the valuation equation; not computed by the chart)" />
      <div class="viz-chart wide">
        <svg ref="timelineSvgRef" style="width:100%; height:auto;"></svg>
      </div>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Inflation Decomposition: Fiscal vs. Monetary vs. Supply</h2>
      <p class="prose">
        Bar heights are actual CPI inflation (YoY %, quarterly averages); the split into three channels
        is set entirely by the weights you choose, so it illustrates an attribution rather than estimating one.
        A fiscal-theory reading puts most weight on the fiscal channel; the chart does not test that.
      </p>
      <VizEquation label="Attribution plotted below (illustrative, weights chosen by you)" :latex="'\\begin{aligned} \\pi_t &= \\pi^{\\text{fiscal}}_t + \\pi^{\\text{monetary}}_t + \\pi^{\\text{supply}}_t && \\pi_t = \\text{actual CPI inflation, YoY \\%, quarterly average} \\\\ \\pi^{k}_t &= \\frac{w_k}{w_f + w_m + w_s}\\, \\pi_t, \\quad k \\in \\{f, m, s\\} && \\text{same shares in every quarter} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="fiscalWeight"   :min="0.0" :max="1.0" :step="0.05" label="$w_f$ (fiscal weight)" />
          <SliderControl v-model="monetaryWeight" :min="0.0" :max="1.0" :step="0.05" label="$w_m$ (monetary weight)" />
          <SliderControl v-model="supplyWeight"   :min="0.0" :max="1.0" :step="0.05" label="$w_s$ (supply weight)" />
          <div class="info-box">
            Weights are relative — they are automatically normalized to sum to 1.
            Under FTPL, transfers directly raise household wealth → demand → inflation.
            Monetary expansion accommodates but is not the primary cause.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="decompSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
      <ParamHints :items="[
        { sym: 'w_f', name: 'Fiscal weight', eq: '\\pi^{k}_t = \\frac{w_k}{w_f + w_m + w_s}\\, \\pi_t',
          text: 'Relative share of each quarter\'s inflation $\\pi_t$ assigned to fiscal transfers and deficits. Raising it enlarges the bottom (fiscal) segment of every bar; the bar heights (actual CPI) never change. A display choice, not an estimate.' },
        { sym: 'w_m', name: 'Monetary weight', eq: '\\pi^{k}_t = \\frac{w_k}{w_f + w_m + w_s}\\, \\pi_t',
          text: 'Relative share assigned to monetary accommodation (low rates, M2 growth). Weights are normalized by their sum, so raising this one shrinks the other two segments.' },
        { sym: 'w_s', name: 'Supply weight', eq: '\\pi^{k}_t = \\frac{w_k}{w_f + w_m + w_s}\\, \\pi_t',
          text: 'Relative share assigned to supply-chain and energy cost shocks (yellow segment). If all three weights are zero, the chart falls back to an equal split.' },
      ]" />
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        description="FTPL: COVID transfers reduced expected future surpluses → price level rose immediately."
        :highlighted="true"
        purpose="Applies the fiscal valuation equation to the COVID episode: massive transfers reduced expected surpluses, causing the 2021-2022 inflation."
        intuition="The CARES Act, December 2020 stimulus, and American Rescue Plan together transferred roughly $5 trillion to households, financed by new debt. Under FTPL, agents recognized that these transfers reduced expected future surpluses. The price level P_t had to rise to revalue nominal debt B_{t-1} downward in real terms until it matched the now-lower surplus stream. The inflation was fiscal, not monetary."
        notation="B_{t-1} — pre-COVID nominal government debt; P_t — price level (rose to revalue debt); s_{t+j} — expected future real primary surpluses (fell due to transfers); beta — discount factor"
      />
      <EquationCard
        :latex="'\\Delta E_t \\ln P_t \\approx -\\Delta E_t \\ln\\!\\left(\\sum_{j=0}^{\\infty} \\beta^j s_{t+j}\\right), \\quad \\Delta E_t \\equiv E_t - E_{t-1}'"
        description="Unexpected inflation equals the surprise decrease in expected future surpluses — fiscal news channel."
        purpose="Expresses inflation as the log-change in the price level driven by fiscal news -- surprises to expected future surpluses."
        intuition="Taking logs and the expectation revision of the valuation equation (B_{t-1} is predetermined) shows that unexpected inflation is driven by bad fiscal news: a downward revision in expected surpluses. Each COVID stimulus announcement was a negative surplus shock. In the book's reading the cumulative surprise across CARES, December 2020, and ARP (debt up about 30%) accounts for the inflation that began in February 2021. One puzzle the simple models leave open: inflation started about a year after the first stimulus, whereas in the models it starts right away."
        notation="Delta E_t ln P_t — unexpected inflation (surprise log price level change); Delta E_t — revision in expectations E_t - E_{t-1} (fiscal news); s_{t+j} — future real primary surpluses; beta — discount factor"
      />
      <EquationCard
        :latex="'\\pi \\approx \\pi^{fiscal} + \\pi^{monetary} + \\pi^{supply}'"
        description="Decomposition: COVID inflation attributed to fiscal transfers, monetary accommodation, and supply disruptions."
        purpose="Decomposes observed COVID-era inflation into three competing causal channels for empirical attribution."
        intuition="The 2021-2022 inflation had three plausible drivers: fiscal transfers raising household wealth and demand, monetary expansion (M2 surge) lowering the cost of borrowing, and supply-chain disruptions raising costs. Under FTPL, the fiscal channel dominates because transfers directly reduce expected surpluses. M2 growth was an endogenous response to fiscal deficits, not an independent cause. Supply disruptions contributed to relative price changes but not the sustained aggregate price level increase."
        notation="pi — total observed inflation; pi^{fiscal} — component from fiscal transfers and deficit spending; pi^{monetary} — component from M2 expansion and monetary accommodation; pi^{supply} — component from supply-chain disruptions and cost shocks"
      />
    </section>

    <AppendixNotes :chapter="21" />
    <PracticeQuestions :chapter="21" />
    <EquationDrawer :chapter="21" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-container { display: grid; grid-template-columns: 260px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 4px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.viz-chart.wide { margin-top: 16px; }
.info-box { background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 10px 12px; margin-top: 12px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.55; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.65; margin: 0 0 8px; }
/* content column is ~300px narrower than the viewport (sidebar) */
@media (max-width: 900px) { .viz-container { grid-template-columns: 1fr; } }
</style>
