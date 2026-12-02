<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'

const color = getPartColor(14)

// --- Section 1: Hyperinflation Episodes ---

interface Episode {
  id: string
  label: string
  color: string
  startYear: number
  // Monthly price index data (normalized to 1.0 at start)
  data: number[]
  active: boolean
}

// Monthly price level indices starting at 1.0. Only Germany is calibrated to data
// (Sargent 1982, the 1920s episode Cochrane covers); the other paths are
// ILLUSTRATIVE magnitudes, not data.
function generateGermany1923(): number[] {
  // 36 months, Jan 1921 – Dec 1923. Wholesale prices (1913 = 1, Sargent 1982,
  // as in Cochrane Fig. 14.2): ≈14 (Jan 1921) → ≈35 (Dec 1921) → ≈1,475 (Dec 1922)
  // → ≈1.26×10^12 (Nov/Dec 1923), i.e. ≈10^11 relative to the start; flat after
  // the November 1923 stabilization.
  const n = 36
  const g1 = Math.log(2.4) / 12, g2 = Math.log(42) / 12, g3 = Math.log(8.5e8) / 11
  return Array.from({ length: n }, (_, i) => {
    if (i < 12) return Math.exp(i * g1)
    if (i < 24) return Math.exp(12 * g1 + (i - 12) * g2)
    return Math.exp(12 * g1 + 12 * g2 + Math.min(i - 24, 11) * g3)
  })
}

function generateHungary1946(): number[] {
  // ~18 months to July 1946. Illustrative only: the plotted path ends at
  // e^47 ≈ 10^20 (the actual episode was larger still).
  return Array.from({ length: 18 }, (_, i) => {
    if (i < 10) return Math.exp(i * 0.5)
    return Math.exp(10 * 0.5 + (i - 10) * 6.0)
  })
}

function generateZimbabwe2008(): number[] {
  // ~24 months to Nov 2008. Illustrative only: plotted path ends at e^29.4 ≈ 10^13.
  return Array.from({ length: 24 }, (_, i) => {
    if (i < 14) return Math.exp(i * 0.3)
    return Math.exp(14 * 0.3 + (i - 14) * 2.8)
  })
}

function generateVenezuela2018(): number[] {
  // ~30 months. Illustrative only: plotted path ends at e^17.7 ≈ 10^8.
  return Array.from({ length: 30 }, (_, i) => {
    if (i < 12) return Math.exp(i * 0.2)
    return Math.exp(12 * 0.2 + (i - 12) * 0.9)
  })
}

function generateArgentina(): number[] {
  // 36 months, 2022–2024. CPI Dec/Dec ≈ 95% (2022), 211% (2023), 118% (2024):
  // 1.95 × 3.11 × 2.18 ≈ 13.2× cumulative, reached at the last month (i = 35).
  const g = Math.log(13.2) / 35
  return Array.from({ length: 36 }, (_, i) => Math.exp(i * g))
}

function generateYugoslavia1994(): number[] {
  // ~15 months, second worst ever. Illustrative only: plotted path ends at
  // e^27.2 ≈ 10^12 (the actual episode was far larger).
  return Array.from({ length: 15 }, (_, i) => {
    if (i < 8) return Math.exp(i * 0.4)
    return Math.exp(8 * 0.4 + (i - 8) * 4.0)
  })
}

const episodes = ref<Episode[]>([
  { id: 'germany', label: 'Germany 1923', color: '#C15F3C', startYear: 1921, data: generateGermany1923(), active: true },
  { id: 'hungary', label: 'Hungary 1946', color: '#26c6da', startYear: 1945, data: generateHungary1946(), active: true },
  { id: 'zimbabwe', label: 'Zimbabwe 2008', color: '#4caf50', startYear: 2007, data: generateZimbabwe2008(), active: true },
  { id: 'venezuela', label: 'Venezuela 2018', color: '#f3df31', startYear: 2017, data: generateVenezuela2018(), active: false },
  { id: 'argentina', label: 'Argentina 2022+', color: '#ab47bc', startYear: 2022, data: generateArgentina(), active: false },
  { id: 'yugoslavia', label: 'Yugoslavia 1994', color: '#e57373', startYear: 1993, data: generateYugoslavia1994(), active: false },
])

function toggleEpisode(id: string) {
  const ep = episodes.value.find(e => e.id === id)
  if (ep) ep.active = !ep.active
}

const hypSvgRef = ref<SVGSVGElement>()
const HW = 620, HH = 380
const hm = { top: 20, right: 130, bottom: 55, left: 70 }

function drawHyper() {
  if (!hypSvgRef.value) return
  const svg = d3.select(hypSvgRef.value)
  svg.attr('viewBox', `0 0 ${HW} ${HH}`)
  svg.selectAll('*').remove()
  const w = HW - hm.left - hm.right
  const h = HH - hm.top - hm.bottom
  const g = svg.append('g').attr('transform', `translate(${hm.left},${hm.top})`)

  const active = episodes.value.filter(e => e.active)
  if (active.length === 0) {
    g.append('text').attr('x', w / 2).attr('y', h / 2).attr('text-anchor', 'middle')
      .attr('fill', 'var(--text-tertiary)').attr('font-size', 13).text('Select at least one episode above')
    return
  }

  // Max months across active episodes
  const maxM = d3.max(active, e => e.data.length) || 1
  const xSc = d3.scaleLinear().domain([0, maxM - 1]).range([0, w])

  // Log scale for price index
  const allVals = active.flatMap(e => e.data.map(v => Math.log10(Math.max(1, v))))
  const yMax = d3.max(allVals)! * 1.05 || 1
  const ySc = d3.scaleLinear().domain([0, yMax]).range([h, 0])

  g.append('g').attr('transform', `translate(0,${h})`)
    .call(d3.axisBottom(xSc).ticks(8).tickFormat(d => `M${+d}`))
    .append('text').attr('x', w / 2).attr('y', 42).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text('Months from episode start')

  // Log axis: whole powers of ten when the range spans several decades (no repeated
  // '10^0' labels); otherwise label the actual index level (1, 2, 5, 10...).
  const sup = (n: number) => String(n).split('').map(c => '⁰¹²³⁴⁵⁶⁷⁸⁹'[+c] ?? c).join('')
  const intTicks = ySc.ticks(6).filter(t => Number.isInteger(t))
  const yAxis = yMax >= 3
    ? d3.axisLeft(ySc).tickValues(intTicks).tickFormat(d => (+d === 0 ? '1' : `10${sup(+d)}`))
    : d3.axisLeft(ySc).ticks(6).tickFormat(d => d3.format('.2~r')(Math.pow(10, +d)))
  g.append('g').call(yAxis)
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -58)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text('Price Index (log₁₀ scale)')

  // Grid
  g.append('g').selectAll('line').data(yMax >= 3 ? intTicks : ySc.ticks(6)).enter().append('line')
    .attr('x1', 0).attr('x2', w).attr('y1', d => ySc(+d)).attr('y2', d => ySc(+d))
    .attr('stroke', 'var(--border)').attr('opacity', 0.5)

  const lineGen = d3.line<number>()
    .x((_, i) => xSc(i))
    .y(v => ySc(Math.log10(Math.max(1, v))))
    .curve(d3.curveCatmullRom)

  active.forEach(ep => {
    g.append('path').datum(ep.data).attr('d', lineGen)
      .attr('fill', 'none').attr('stroke', ep.color).attr('stroke-width', 2.2).attr('opacity', 0.9)
    // End label
    const lastVal = ep.data[ep.data.length - 1]
    const lastM = ep.data.length - 1
    g.append('circle').attr('cx', xSc(lastM)).attr('cy', ySc(Math.log10(Math.max(1, lastVal)))).attr('r', 4)
      .attr('fill', ep.color)
  })

  // Legend
  const leg = g.append('g').attr('transform', `translate(${w + 8},0)`)
  episodes.value.forEach((ep, i) => {
    const lg = leg.append('g').attr('transform', `translate(0,${i * 22})`)
    lg.append('line').attr('x1', 0).attr('x2', 16).attr('y1', 7).attr('y2', 7)
      .attr('stroke', ep.color).attr('stroke-width', ep.active ? 2.5 : 1).attr('opacity', ep.active ? 1 : 0.3)
    lg.append('text').attr('x', 20).attr('y', 11).attr('font-size', 10)
      .attr('fill', ep.active ? 'var(--text-primary)' : 'var(--text-tertiary)').text(ep.label)
  })
}

watch(episodes, drawHyper, { deep: true })
onMounted(drawHyper)

// --- Section 2: War-Parity Timeline ---
const warSvgRef = ref<SVGSVGElement>()
const WW = 700, WH = 400
const wm = { top: 50, right: 30, bottom: 44, left: 60 }

interface WarEvent {
  year: number
  label: string
  type: 'key' | 'end' | 'parity'
}

interface WarLane {
  name: string
  color: string
  startYear: number
  endYear: number
  priceData: { year: number; p: number }[]
  events: WarEvent[]
}

const warLanes: WarLane[] = [
  {
    name: 'US Civil War',
    color: '#C15F3C',
    startYear: 1861, endYear: 1879,
    priceData: [
      { year: 1861, p: 1.0 }, { year: 1862, p: 1.25 }, { year: 1863, p: 1.6 },
      { year: 1864, p: 2.1 }, { year: 1865, p: 1.9 }, { year: 1866, p: 1.7 },
      { year: 1870, p: 1.35 }, { year: 1875, p: 1.1 }, { year: 1879, p: 1.0 },
    ],
    events: [
      { year: 1862, label: 'Legal Tender Act', type: 'key' },
      { year: 1865, label: 'War ends', type: 'end' },
      { year: 1875, label: 'Resumption Act', type: 'key' },
      { year: 1879, label: 'Gold parity restored', type: 'parity' },
    ],
  },
  {
    name: 'WWI (US)',
    color: '#26c6da',
    startYear: 1914, endYear: 1922,
    priceData: [
      { year: 1914, p: 1.0 }, { year: 1915, p: 1.02 }, { year: 1916, p: 1.10 },
      { year: 1917, p: 1.45 }, { year: 1918, p: 1.75 }, { year: 1919, p: 2.05 },
      { year: 1920, p: 2.15 }, { year: 1921, p: 1.55 }, { year: 1922, p: 1.45 },
    ],
    events: [
      { year: 1917, label: 'US enters war', type: 'key' },
      { year: 1918, label: 'Armistice', type: 'end' },
      { year: 1920, label: 'Fed tightens', type: 'key' },
      { year: 1922, label: 'Prices stabilize', type: 'parity' },
    ],
  },
  {
    name: 'WWII (US)',
    color: '#4caf50',
    startYear: 1939, endYear: 1952,
    priceData: [
      { year: 1939, p: 1.0 }, { year: 1941, p: 1.05 }, { year: 1942, p: 1.25 },
      { year: 1943, p: 1.35 }, { year: 1944, p: 1.38 }, { year: 1945, p: 1.4 },
      { year: 1946, p: 1.65 }, { year: 1948, p: 1.90 }, { year: 1952, p: 2.0 },
    ],
    events: [
      { year: 1941, label: 'US enters war', type: 'key' },
      { year: 1945, label: 'War ends', type: 'end' },
      { year: 1946, label: 'Price controls lifted', type: 'key' },
      { year: 1951, label: 'Fed-Treasury Accord', type: 'parity' },
    ],
  },
]

function drawWar() {
  if (!warSvgRef.value) return
  const svg = d3.select(warSvgRef.value)
  svg.attr('viewBox', `0 0 ${WW} ${WH}`)
  svg.selectAll('*').remove()

  const w = WW - wm.left - wm.right
  const h = WH - wm.top - wm.bottom
  const laneGap = 24                        // room for each lane's year axis
  const laneH = (h - 2 * laneGap) / 3
  const g = svg.append('g').attr('transform', `translate(${wm.left},${wm.top})`)

  // Title
  svg.append('text').attr('x', WW / 2).attr('y', 22).attr('text-anchor', 'middle')
    .attr('fill', 'var(--text-secondary)').attr('font-size', 12).attr('font-weight', '700')
    .text('War episodes: price level (start year = 1) and the return to parity')

  warLanes.forEach((lane, laneIdx) => {
    const ly = laneIdx * (laneH + laneGap)
    const lg = g.append('g').attr('transform', `translate(0,${ly})`)

    const xSc = d3.scaleLinear().domain([lane.startYear, lane.endYear]).range([0, w])
    const pVals = lane.priceData.map(d => d.p)
    const pMax = d3.max(pVals)! * 1.15
    const ySc = d3.scaleLinear().domain([0.8, pMax]).range([laneH, 0])

    // Lane background
    lg.append('rect').attr('x', 0).attr('y', 0).attr('width', w).attr('height', laneH)
      .attr('fill', lane.color).attr('opacity', 0.04).attr('rx', 6)

    // Axes
    lg.append('g').attr('transform', `translate(0,${laneH})`)
      .call(d3.axisBottom(xSc).ticks(5).tickFormat(d => String(+d)))
      .selectAll('text').attr('fill', 'var(--text-tertiary)').attr('font-size', 10)
    lg.append('g').call(d3.axisLeft(ySc).ticks(3).tickFormat(d => `${(+d).toFixed(1)}`))
      .selectAll('text').attr('fill', 'var(--text-tertiary)').attr('font-size', 10)

    // Parity line at P=1
    lg.append('line').attr('x1', 0).attr('x2', w).attr('y1', ySc(1.0)).attr('y2', ySc(1.0))
      .attr('stroke', lane.color).attr('stroke-dasharray', '6,4').attr('opacity', 0.4).attr('stroke-width', 1)

    // Price path
    const lineGen = d3.line<{ year: number; p: number }>().x(d => xSc(d.year)).y(d => ySc(d.p)).curve(d3.curveCatmullRom)
    lg.append('path').datum(lane.priceData).attr('d', lineGen)
      .attr('fill', 'none').attr('stroke', lane.color).attr('stroke-width', 2.2)

    // Area fill
    const area = d3.area<{ year: number; p: number }>()
      .x(d => xSc(d.year)).y0(ySc(1.0)).y1(d => ySc(d.p)).curve(d3.curveCatmullRom)
    lg.append('path').datum(lane.priceData).attr('d', area)
      .attr('fill', lane.color).attr('opacity', 0.12)

    // Lane label
    lg.append('text').attr('x', -36).attr('y', laneH / 2)
      .attr('fill', lane.color).attr('font-size', 10).attr('font-weight', '700')
      .attr('text-anchor', 'middle').attr('transform', `rotate(-90,-36,${laneH / 2})`)
      .text(lane.name)

    // Events
    lane.events.forEach((ev, evIdx) => {
      const ex = xSc(ev.year)
      const evColor = ev.type === 'parity' ? '#4caf50' : ev.type === 'end' ? '#f3df31' : lane.color
      lg.append('line').attr('x1', ex).attr('x2', ex).attr('y1', 0).attr('y2', laneH)
        .attr('stroke', evColor).attr('stroke-dasharray', '3,3').attr('opacity', 0.7).attr('stroke-width', 1.2)
      lg.append('circle').attr('cx', ex).attr('cy', 6).attr('r', 4)
        .attr('fill', evColor).attr('stroke', 'var(--bg)').attr('stroke-width', 1)
      // Tooltip-style label
      // stagger labels vertically; anchor labels near the right edge to end at the marker
      const labelY = 20 + (evIdx % 2) * 12
      const nearEnd = ex > w * 0.7
      lg.append('text').attr('x', nearEnd ? ex - 4 : ex + 3).attr('y', labelY)
        .attr('text-anchor', nearEnd ? 'end' : 'start')
        .attr('paint-order', 'stroke').attr('stroke', 'var(--card)').attr('stroke-width', 3)
        .attr('fill', evColor).attr('font-size', 10).attr('font-weight', '600')
        .text(ev.label)
    })
  })

  // Legend for event types
  const legY = h + 24
  const legItems = [
    { label: 'Key event', color: '#C15F3C' },
    { label: 'War ends', color: '#f3df31' },
    { label: 'Parity / stabilization', color: '#4caf50' },
  ]
  legItems.forEach((li, i) => {
    g.append('circle').attr('cx', i * 160 + 8).attr('cy', legY + 6).attr('r', 4)
      .attr('fill', li.color)
    g.append('text').attr('x', i * 160 + 16).attr('y', legY + 10)
      .attr('fill', 'var(--text-tertiary)').attr('font-size', 9).text(li.label)
  })
}

onMounted(drawWar)
</script>

<template>
  <div class="chapter-page">
    <div class="chapter-header">
      <div class="chapter-number" :style="{ color }">Chapter 14</div>
      <h1 class="chapter-title">Stories and Histories</h1>
      <p class="chapter-subtitle">
        Historical episodes of hyperinflation and war finance provide the most dramatic
        illustrations of fiscal theory. Inflations ended when fiscal backing was
        restored — not when monetary policy tightened alone. The 1920s hyperinflations and the Civil War
        return to parity fit the fiscal narrative; Zimbabwe's ended only when its currency was abandoned.
      </p>
      <ChapterKeyIntuitions :items="[
        'Historical pattern: price level stabilizations follow fiscal consolidations, not merely monetary tightenings — credible future surpluses, not money supply cuts, end hyperinflations.',
        'German (1923) and Hungarian (1946) hyperinflations ended when fiscal backing was credibly restored — printing stopped because governments could tax again. Zimbabwe’s ended differently: in 2009 the Zimbabwe dollar was abandoned for a multi-currency (dollarized) system, alongside a cash-budget fiscal rule.',
        'War and parity (§14.4): in the Civil War, greenbacks lost value against gold with Union defeats and gained with victories, and recovered fully when the US committed to repay at par (resumption in 1879) — the market valued the government\'s ability to repay, not the quantity of paper.',
        'Ends of inflations (§14.3): Sargent\'s 1920s stabilizations came with joint fiscal and monetary reforms — and money growth often rose afterwards, as real money demand recovered. Monetary tightening alone, or temporary fiscal measures, have often failed.',
      ]" />
    </div>

    <!-- Section 1: Hyperinflation Dashboard -->
    <div class="viz-section">
      <h2>Hyperinflation Episodes: Comparative Dashboard</h2>
      <div class="prose">
        <p>
          Each line shows the price index (log scale) for a historical hyperinflation episode,
          indexed to 1 at the start. Toggle episodes on and off. Note that the lines bend upward even
          on a log scale: inflation itself accelerates as confidence in future surpluses collapses.
          The 1920s stabilizations came through credible fiscal reform, not just monetary contraction; Zimbabwe ended by abandoning its currency.
        </p>
        <p>
          Only the Germany path (a 1920s episode the book covers) is calibrated to data (Sargent's wholesale prices,
          roughly a 10<sup>11</sup> rise from January 1921 to November 1923), and Argentina is scaled to
          its roughly 13&times; CPI rise over 2022&ndash;2024. The Hungary, Zimbabwe, Venezuela, and
          Yugoslavia paths are illustrative magnitudes, not data.
        </p>
      </div>
      <VizEquation label="Interpretation (the chart shows data and illustrative paths, not this equation)" :latex="'P_t = \\dfrac{B_{t-1}}{E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}} \\to \\infty \\;\\text{ as }\\; E_t \\textstyle\\sum_j \\beta^j s_{t+j} \\to 0'" />
      <div class="viz-container">
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;">
          <button
            v-for="ep in episodes"
            :key="ep.id"
            @click="toggleEpisode(ep.id)"
            :style="{
              background: ep.active ? ep.color : 'var(--surface)',
              color: ep.active ? '#fff' : 'var(--text-secondary)',
              border: `2px solid ${ep.color}`,
              borderRadius: '6px', padding: '5px 14px', cursor: 'pointer',
              fontWeight: ep.active ? '700' : '400', fontSize: '0.82rem',
              opacity: ep.active ? 1 : 0.6,
            }"
          >{{ ep.label }}</button>
        </div>
        <div class="viz-chart">
          <svg ref="hypSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:12px 16px;margin-top:12px;font-size:0.85rem;color:var(--text-secondary);line-height:1.6;">
          <strong style="color:var(--text-primary);">Fiscal Theory interpretation:</strong>
          Hyperinflations are fiscal phenomena. The price level explodes because markets lose
          confidence in future surpluses (PV(s) → 0). Stabilization requires a credible,
          structural fiscal adjustment — monetary reform alone is insufficient without the backing.
        </div>
      </div>
    </div>

    <!-- Section 2: War-Parity Timeline -->
    <div class="viz-section">
      <h2>War-Parity Timeline: Fiscal Backing and Price Stabilization</h2>
      <div class="prose">
        <p>
          War finance inflates prices as governments spend beyond tax revenues. Whether prices
          return to pre-war "parity" depends on whether the government repays its currency and debt
          with future surpluses rather than inflating them away. The shaded area shows the price
          level relative to the start year (P = 1). Key events are annotated.
        </p>
        <p>
          The paths are approximate annual US price indices, rounded for illustration; they are not
          the book's figures. Only the Civil War is a return to parity in the sense of §14.4: the
          Resumption Act of 1875 and gold convertibility in 1879 repaid greenbacks in full, and prices
          fell back to their pre-war level. After WWI US prices fell back only partway (the 1920–21
          deflation), and after WWII they never returned: the wartime debt was partly inflated away.
        </p>
      </div>
      <VizEquation label="Interpretation (the chart shows approximate data, not this equation)" :latex="'\\frac{M_{t-1} + B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} \\quad \\text{(post-war surpluses back the war-time currency and debt)}'" />
      <div class="viz-container">
        <div class="viz-chart">
          <svg ref="warSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 14</h3>
      <EquationCard
        :latex="'P_t = \\frac{B_{t-1}}{E_t \\sum_{j=0}^\\infty \\beta^j s_{t+j}}'"
        description="Hyperinflation: PV(surpluses) → 0 drives P_t → ∞. Stabilization requires credible commitment to positive future surpluses."
        :highlighted="true"
        purpose="Explains why hyperinflations are fundamentally fiscal phenomena, not monetary ones."
        intuition="As markets lose confidence in the government's ability to run future surpluses, PV(s) collapses toward zero, driving the price level to infinity. Governments print money in hyperinflations, but a central bank that refused to print would not stop a fiscal hyperinflation — people would still try to unload government debt by buying real goods. Stabilization requires credible, structural fiscal adjustment."
        notation="P_t — price level; B_{t-1} — inherited nominal government debt; s_{t+j} — real primary surplus in period t+j; beta — discount factor; E_t — expectation conditional on time-t information"
      />
      <EquationCard
        :latex="'\\Delta \\ln P_t < 0 \\iff \\Delta E_t[PV(s)] > 0'"
        description="Prices fall when the market updates upward its expectation of future surpluses — fiscal credibility, not just monetary tightening."
        purpose="Identifies the mechanism by which hyperinflations are stabilized: an upward revision in expected fiscal surpluses."
        intuition="Disinflation occurs when the market revises upward its forecast of future government surpluses. This is why every successful hyperinflation stabilization — Germany 1923, Hungary 1946, Bolivia 1985 — involved a structural fiscal reform (balanced budgets, tax reform, spending cuts) that restored confidence, not merely a monetary contraction."
        notation="Delta ln P_t — change in log price level (inflation); Delta E_t[PV(s)] — revision in expected present value of future surpluses"
      />
      <EquationCard
        :latex="'G_t - T_t = \\Delta B_t + \\Delta M_t \\implies s_{t+j} \\uparrow \\; \\text{or} \\; P_t \\uparrow'"
        description="War deficits must be repaid with future surpluses or inflated away. The path of prices reveals market expectations of future fiscal adjustment."
        purpose="Captures the intertemporal tradeoff in war finance: deficit spending must be resolved by future surpluses or current inflation."
        intuition="Wartime governments spend far beyond tax revenue, financing the gap by issuing money and bonds. The fiscal valuation equation says this debt must be repaid with future surpluses, or the price level must rise to reduce its real value. Civil War greenbacks are the book's example: they fell against gold during the war and returned to par only when the government committed to repay at the pre-war parity."
        notation="G_t — government spending; T_t — tax revenue; Delta B_t — change in bond issuance; Delta M_t — change in money issuance; s_{t+j} — future primary surplus; P_t — price level"
      />
    </div>

    <AppendixNotes :chapter="14" />
    <PracticeQuestions :chapter="14" />
    <EquationDrawer :chapter="14" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
