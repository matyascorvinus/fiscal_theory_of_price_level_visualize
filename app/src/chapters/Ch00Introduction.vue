<script setup lang="ts">
import { ref, onMounted, watch, computed } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import { chapters, partColors, getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'
import { useSeededRNG } from '../composables/useSeededRNG'

// ── Book Map ─────────────────────────────────────────────────────────────────
const mapSvgRef = ref<SVGSVGElement>()

// ── FTPL Core Identity Explorer ──────────────────────────────────────────────
const barSvgRef = ref<SVGSVGElement>()
const debtB    = ref(3.0)
const surplusS = ref(0.5)
const betaDisc = ref(0.95)
const periodsT = ref(20)

const surplusStream = computed(() => {
  const arr: { j: number; pv: number; cumPV: number }[] = []
  let cum = 0
  for (let j = 0; j < periodsT.value; j++) {
    const pv = Math.pow(betaDisc.value, j) * surplusS.value
    cum += pv
    arr.push({ j, pv, cumPV: cum })
  }
  return arr
})

const presentValue = computed(() =>
  surplusS.value / (1 - betaDisc.value) * (1 - Math.pow(betaDisc.value, periodsT.value))
)

const impliedP = computed(() =>
  presentValue.value > 0 ? debtB.value / presentValue.value : Infinity
)

// ── Draw Book Map ────────────────────────────────────────────────────────────
function drawMap() {
  const el = mapSvgRef.value
  if (!el) return
  const W = 860
  const H = 520

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  // Arrowhead marker
  svg.append('defs').append('marker')
    .attr('id', 'arrow')
    .attr('viewBox', '0 -4 8 8')
    .attr('refX', 18).attr('refY', 0)
    .attr('markerWidth', 5).attr('markerHeight', 5)
    .attr('orient', 'auto')
    .append('path').attr('d', 'M0,-3L8,0L0,3').attr('fill', '#6a6158')

  // Edges: the suggested prerequisites in theme/anthropic.ts (one source for map and metadata)
  const edges: [number, number][] = chapters.flatMap(ch => ch.prereqs.map(p => [p, ch.id] as [number, number]))

  type NodeDatum = d3.SimulationNodeDatum & { id: number; part: string }
  const rng = useSeededRNG(7)   // same layout on every visit
  const nodes: NodeDatum[] = chapters.filter(ch => ch.id <= 25).map(ch => ({
    id: ch.id,
    part: ch.part,
    x: W / 2 + (rng.next() - 0.5) * 100,
    y: H / 2 + (rng.next() - 0.5) * 100,
  }))
  // Keep every node (and its label) inside the viewBox; the legend occupies the top-left corner.
  const PAD = 20
  const clampNode = (d: NodeDatum) => {
    d.x = Math.max(PAD, Math.min(W - PAD, d.x ?? W / 2))
    d.y = Math.max(PAD, Math.min(H - PAD, d.y ?? H / 2))
    if (d.x < 120 && d.y < 110) d.x = 120   // stay clear of the part legend
  }

  const nodeById = new Map(nodes.map(n => [n.id, n]))
  const links = edges
    .filter(([s, t]) => nodeById.has(s) && nodeById.has(t))
    .map(([s, t]) => ({ source: nodeById.get(s)!, target: nodeById.get(t)! }))

  const g = svg.append('g')

  // Pan + zoom
  svg.call(
    d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.4, 3])
      .on('zoom', (ev) => g.attr('transform', ev.transform))
  )

  // Links
  const linkSel = g.append('g').selectAll('line')
    .data(links).join('line')
    .attr('stroke', '#3a352b').attr('stroke-opacity', 0.7)
    .attr('stroke-width', 1)
    .attr('marker-end', 'url(#arrow)')

  // Nodes
  const nodeSel = g.append('g').selectAll<SVGGElement, NodeDatum>('g')
    .data(nodes).join('g')
    .attr('cursor', 'grab')
    .call(
      d3.drag<SVGGElement, NodeDatum>()
        .on('start', (ev, d) => { if (!ev.active) sim.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y })
        .on('drag',  (ev, d) => { d.fx = ev.x; d.fy = ev.y })
        .on('end',   (ev, d) => { if (!ev.active) sim.alphaTarget(0); d.fx = undefined; d.fy = undefined })
    )

  nodeSel.append('circle')
    .attr('r', d => d.id === 0 ? 16 : 12)
    .attr('fill', d => partColors[d.part] || '#9a9389')
    .attr('fill-opacity', 0.9)
    .attr('stroke', '#1a1815').attr('stroke-width', 2)

  nodeSel.append('text')
    .text(d => d.id)
    .attr('text-anchor', 'middle').attr('dy', '0.35em')
    .attr('font-size', d => d.id === 0 ? 10 : 9)
    .attr('fill', '#fff').attr('font-weight', '700')
    .attr('font-family', 'var(--font-mono)')
    .attr('pointer-events', 'none')

  // Tooltip
  const tip = g.append('g').attr('opacity', 0)
  const tipBg = tip.append('rect').attr('rx', 4).attr('fill', '#201d18').attr('stroke', '#3a352b')
  const tipText = tip.append('text').attr('fill', '#e8e6e3').attr('font-size', 11).attr('dy', '0.35em')

  nodeSel
    .on('mouseover', (_ev, d) => {
      const ch = chapters.find(c => c.id === d.id)
      const label = `Ch.${d.id}: ${ch?.title || ''}`
      tipText.text(label)
      const bbox = (tipText.node() as SVGTextElement).getBBox()
      tipBg.attr('x', bbox.x - 6).attr('y', bbox.y - 4).attr('width', bbox.width + 12).attr('height', bbox.height + 8)
      tip.attr('transform', `translate(${(d.x || 0) + 18},${d.y || 0})`).attr('opacity', 1)
    })
    .on('mouseout', () => tip.attr('opacity', 0))

  // Legend
  const parts = Object.entries(partColors)
  const leg = svg.append('g').attr('transform', 'translate(14,14)')
  parts.forEach(([name, color], i) => {
    const row = leg.append('g').attr('transform', `translate(0,${i * 18})`)
    row.append('rect').attr('width', 10).attr('height', 10).attr('rx', 2).attr('fill', color)
    row.append('text').text(name).attr('x', 15).attr('y', 9)
      .attr('font-size', 10).attr('fill', '#9a9389')
  })

  // Force simulation
  const sim = d3.forceSimulation<NodeDatum>(nodes)
    .force('link', d3.forceLink(links).id((d: any) => d.id).distance(65).strength(0.8))
    .force('charge', d3.forceManyBody().strength(-180))
    .force('center', d3.forceCenter(W / 2, H / 2))
    .force('collide', d3.forceCollide(20))
    .force('x', d3.forceX(W / 2).strength(0.05))
    .force('y', d3.forceY(H / 2).strength(0.05))
    .on('tick', () => {
      nodes.forEach(clampNode)
      linkSel
        .attr('x1', d => (d.source as any).x).attr('y1', d => (d.source as any).y)
        .attr('x2', d => (d.target as any).x).attr('y2', d => (d.target as any).y)
      nodeSel.attr('transform', d => `translate(${d.x},${d.y})`)
    })
}

// ── Draw Surplus Bar Chart ───────────────────────────────────────────────────
function drawBars() {
  const el = barSvgRef.value
  if (!el) return
  const W = 580, H = 280
  const margin = { top: 16, right: 58, bottom: 44, left: 52 }
  const iW = W - margin.left - margin.right
  const iH = H - margin.top - margin.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const data = surplusStream.value
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const x = d3.scaleBand().domain(data.map(d => String(d.j))).range([0, iW]).padding(0.15)
  const yMax = Math.max(...data.map(d => d.pv)) * 1.15
  const y = d3.scaleLinear().domain([0, yMax]).range([iH, 0])

  // Axes
  const tickFilter = data.filter(d => d.j % Math.max(1, Math.floor(periodsT.value / 8)) === 0).map(d => String(d.j))
  g.append('g').attr('transform', `translate(0,${iH})`)
    .call(d3.axisBottom(x).tickValues(tickFilter))
    .selectAll('text').attr('fill', '#6a6158').attr('font-size', 9)
  g.append('g').call(d3.axisLeft(y).ticks(5))
    .selectAll('text').attr('fill', '#6a6158').attr('font-size', 9)

  // Axis labels
  g.append('text').attr('x', iW / 2).attr('y', iH + 36)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', '#9a9389').text('Period j')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -40)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', '#9a9389').text('β^j · s')

  // Bars
  g.selectAll('rect').data(data).join('rect')
    .attr('x', d => x(String(d.j))!)
    .attr('y', d => y(d.pv))
    .attr('width', x.bandwidth())
    .attr('height', d => iH - y(d.pv))
    .attr('fill', '#C15F3C').attr('opacity', 0.85)
    .attr('rx', 1)

  // Cumulative PV line
  const y2 = d3.scaleLinear().domain([0, presentValue.value * 1.08]).range([iH, 0])
  g.append('g').attr('transform', `translate(${iW},0)`).call(d3.axisRight(y2).ticks(5))
    .selectAll('text').attr('fill', '#26c6da').attr('font-size', 9)
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', iW + 50)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', '#26c6da').text('Cumulative PV')
  g.append('path').datum(data)
    .attr('d', d3.line<{ j: number; cumPV: number }>()
      .x(d => x(String(d.j))! + x.bandwidth() / 2)
      .y(d => y2(d.cumPV))
    )
    .attr('fill', 'none').attr('stroke', '#26c6da').attr('stroke-width', 1.5)

  g.append('text').attr('x', iW - 4).attr('y', y2(presentValue.value) - 6)
    .attr('text-anchor', 'end').attr('font-size', 10)
    .attr('fill', '#26c6da').attr('font-family', 'var(--font-mono)')
    .text(`PV = ${presentValue.value.toFixed(2)}`)
}

onMounted(() => { drawMap(); drawBars() })
watch([debtB, surplusS, betaDisc, periodsT], drawBars)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <div class="part-badge" :style="{ color: getPartColor(0) }">Introduction</div>
      <h1 class="chapter-title">The Fiscal Theory of the Price Level</h1>
      <p class="chapter-subtitle">
        A guided tour of Cochrane's framework: the core government valuation identity,
        the book's architecture, and how fiscal surpluses determine the price level.
      </p>
      <ChapterKeyIntuitions :items="[
        'The price level is set by the valuation of government debt, not by the central bank\'s money supply alone — nominal debt is like equity, a claim on future fiscal surpluses. The valuation equation is an equilibrium condition, not a budget constraint.',
        'FTPL core identity: B_{t−1}/P_t = E_t Σ β^j s_{t+j}. The real value of government debt equals the present value of all future primary surpluses.',
        'Two regimes: active fiscal / passive monetary (FTPL determines P) vs. passive fiscal / active monetary (Taylor rule determines P). Which regime holds is a policy choice.',
        'The book\'s architecture: Part I builds the core theory, from the two-period model through sticky prices, fiscal constraints and long-term debt; Parts II–V apply it to assets and rules, monetary doctrines and history, new-Keynesian models, and evidence.',
      ]" />
    </header>

    <!-- Viz 1: Book Map -->
    <section class="viz-section">
      <h2>Book Map — Chapter Dependencies</h2>
      <p class="prose">
        Each node is a chapter colored by part. Drag nodes to rearrange, scroll to zoom.
        Arrows show suggested prerequisite chapters — this companion's reading guide, not a map
        printed in the book.
      </p>
      <div class="map-wrap">
        <svg ref="mapSvgRef"></svg>
      </div>
    </section>

    <!-- Viz 2: FTPL Core Identity -->
    <section class="viz-section">
      <h2>FTPL Core Identity Explorer</h2>
      <p class="prose">
        The central equation: the real value of government debt equals the present value
        of future primary surpluses. The explorer holds the surplus constant at <em>s</em> every
        period and sums the first <em>T</em> terms, then solves for the price level.
      </p>
      <VizEquation label="Model computed below" :latex="'\\begin{aligned} \\frac{B_{t-1}}{P_t} &= E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} && \\text{valuation equation (2.7)} \\\\ s_{t+j} &= s \\;\\; \\text{for all } j && \\text{constant surplus (illustration)} \\\\ P_t &= \\frac{B_{t-1}}{\\sum_{j=0}^{T-1} \\beta^j s} = \\frac{B_{t-1}\\,(1-\\beta)}{s\\,(1-\\beta^T)} && \\text{as computed: sum truncated at } T \\end{aligned}'" />

      <div class="identity-layout">
        <div class="param-box">
          <SliderControl v-model="debtB"    :min="0.5"  :max="10"   :step="0.1"   label="$B_{t-1}$ (nominal debt)" :decimals="1" />
          <SliderControl v-model="surplusS" :min="0.05" :max="2"    :step="0.05"  label="$s$ (constant surplus, every period)" />
          <SliderControl v-model="betaDisc" :min="0.80" :max="0.999" :step="0.005" label="$\beta$ (discount factor)" />
          <SliderControl v-model="periodsT" :min="5"    :max="60"   :step="1"     label="$T$ (periods summed)" :decimals="0" />

          <div class="readout">
            <div class="readout-row">
              <span class="readout-label">PV(surpluses)</span>
              <span class="readout-val mono">{{ presentValue.toFixed(3) }}</span>
            </div>
            <div class="readout-row accent-row">
              <span class="readout-label">Price Level P = B / PV(s)</span>
              <span class="readout-val accent mono">{{ impliedP.toFixed(3) }}</span>
            </div>
            <div class="readout-row">
              <span class="readout-label">Real Debt B/P</span>
              <span class="readout-val mono">{{ (debtB / impliedP).toFixed(3) }}</span>
            </div>
          </div>
        </div>

        <div class="chart-wrap">
          <svg ref="barSvgRef"></svg>
          <p class="caption">
            Bars: discounted surplus β<sup>j</sup>·s per period.
            Cyan line: cumulative present value (right axis).
            The chart truncates the infinite sum at T periods; the omitted tail is
            β<sup>T</sup>·s/(1−β) for a constant surplus, small when β<sup>T</sup> is small.
          </p>
        </div>
      </div>
      <ParamHints :items="[
        { sym: 'B_{t-1}', name: 'Nominal debt', eq: '\\frac{B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}',
          text: 'Dollars of government debt coming due at $t$. Surpluses are real, so doubling $B_{t-1}$ with the same surplus stream doubles the price level $P_t$; the bars do not move.' },
        { sym: 's', name: 'Surplus per period', eq: 's_{t+j} = s',
          text: 'The real primary surplus, held constant every period (a simplification for the illustration). A higher $s$ raises every bar and the present value, so $P_t = B_{t-1}/\\mathrm{PV}$ falls in proportion.' },
        { sym: '\\beta', name: 'Discount factor', eq: '\\frac{B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}',
          text: 'How much a unit of surplus next period is worth today ($\\beta = 1/R$). A higher $\\beta$ makes later bars taller and raises the present value, lowering $P_t$; a lower $\\beta$ (higher real rate) is inflationary.' },
        { sym: 'T', name: 'Horizon shown (display control)', eq: 'P_t = \\frac{B_{t-1}}{\\sum_{j=0}^{T-1} \\beta^j s}',
          text: 'Not a model parameter: the number of terms the chart sums. The theory uses the infinite sum; a short $T$ leaves out the tail $\\beta^T s/(1-\\beta)$ and overstates $P_t$, and near $\\beta = 1$ many periods are needed to approach the full value.' },
      ]" />
    </section>

    <!-- Key Equations -->
    <section class="key-equations">
      <h3>Key Equations</h3>
      <div class="eq-grid">
        <EquationCard
          :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
          description="Government valuation identity: real debt equals expected PV of surpluses."
          :highlighted="true"
          purpose="The master equation of the fiscal theory: the price level adjusts so that the real value of nominal government debt equals the expected present value of all future primary surpluses."
          intuition="Government bonds are claims on future tax revenues net of spending. Just as a stock price equals the present value of dividends, the price level P adjusts to make the real value of debt B/P equal to the stream of surpluses the government will generate. More debt or lower expected surpluses means a higher price level."
          notation="B_{t-1} — nominal government debt outstanding from last period; P_t — price level at time t; E_t — expectations operator conditional on time-t information; beta — discount factor; s_{t+j} — real primary surplus in period t+j"
        />
        <EquationCard
          :latex="'P_t = \\frac{B_{t-1}}{\\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}}'"
          description="Price level determination: surpluses anchor P just as dividends anchor stock prices."
          purpose="Solves the valuation identity explicitly for the price level, showing that P is uniquely determined by the ratio of nominal debt to expected discounted surpluses."
          intuition="This is the FTPL in its clearest form: the price level is an endogenous variable that clears the government's intertemporal budget. Higher nominal debt in the numerator raises P; higher expected surpluses in the denominator lower P. The analogy to stock pricing is exact -- P is the 'share price' of a unit of currency."
          notation="P_t — price level (the variable being determined); B_{t-1} — inherited nominal debt; beta — discount factor; s_{t+j} — future real primary surplus"
        />
      </div>
    </section>

    <AppendixNotes :chapter="0" />
    <PracticeQuestions :chapter="0" />
    <EquationDrawer :chapter="0" />
  </div>
</template>

<style scoped>
.map-wrap {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  overflow: hidden;
}
.map-wrap svg {
  display: block;
  width: 100%;
  height: auto;
}

.identity-layout {
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 20px;
  align-items: start;
}

.param-box {
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 14px;
}

.readout {
  margin-top: 12px;
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 10px;
}
.readout-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding: 5px 0;
  border-bottom: 1px solid var(--border);
}
.readout-row:last-child { border-bottom: none; }
.accent-row {
  background: color-mix(in srgb, var(--accent) 8%, transparent);
  border-radius: 3px;
  padding: 5px 4px;
  margin: 2px -4px;
}
.readout-label { font-size: 11px; color: var(--muted); }
.readout-val { font-size: 13px; font-weight: 700; color: var(--text); }
.readout-val.accent { color: var(--accent); font-size: 15px; }

.chart-wrap {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 12px;
}
.chart-wrap svg {
  display: block;
  width: 100%;
  height: auto;
}
.caption {
  font-size: 11px;
  color: var(--dim);
  text-align: center;
  margin-top: 6px;
}

/* Stack controls above the chart when the content column is too narrow (e.g. iPad with sidebar) */
@media (max-width: 1000px) {
  .identity-layout { grid-template-columns: 1fr; }
}
</style>
