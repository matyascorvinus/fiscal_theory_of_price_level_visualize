<script setup lang="ts">
import { ref, onMounted, watch, computed } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import { CHAPTERS, PARTS } from '../theme/anthropic'

// ── Book Map state ──────────────────────────────────────────────────────────
const mapSvgRef = ref<SVGSVGElement>()

// ── FTPL Core Identity Explorer state ───────────────────────────────────────
const barSvgRef = ref<SVGSVGElement>()
const debtB    = ref(3.0)   // nominal debt
const surplusS = ref(0.5)   // initial surplus
const betaDisc = ref(0.95)  // discount factor
const periodsT = ref(20)    // number of periods

// Derived: discounted surplus stream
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

// ── Draw Book Map (force-directed) ──────────────────────────────────────────
function drawMap() {
  const el = mapSvgRef.value
  if (!el) return
  const W = el.clientWidth || 700
  const H = 480

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  // Defs: arrowhead
  const defs = svg.append('defs')
  defs.append('marker')
    .attr('id', 'arrow')
    .attr('viewBox', '0 -4 8 8')
    .attr('refX', 16).attr('refY', 0)
    .attr('markerWidth', 6).attr('markerHeight', 6)
    .attr('orient', 'auto')
    .append('path').attr('d', 'M0,-4L8,0L0,4').attr('fill', '#888')

  // Chapter dependency edges
  const edges: [number, number][] = [
    [1,2],[2,3],[3,5],[3,4],[5,16],[16,17],[5,6],[6,7],
    [8,9],[9,10],[11,12],[12,13],[13,14],[14,15],
    [2,8],[5,11],[17,18],[18,19],[19,20],[20,21],
    [22,23],[23,24],[24,25],[17,22],
  ]

  // Nodes: chapters 0-25 (exclude 0 from force, treat separately)
  type NodeDatum = { id: number; part: number; x: number; y: number; vx: number; vy: number; fx?: number; fy?: number }
  const nodes: NodeDatum[] = CHAPTERS.map(ch => ({
    id: ch.id,
    part: ch.part,
    x: W / 2 + (Math.random() - 0.5) * 200,
    y: H / 2 + (Math.random() - 0.5) * 200,
    vx: 0,
    vy: 0,
  }))

  const nodeById = new Map(nodes.map(n => [n.id, n]))

  const links = edges
    .filter(([s, t]) => nodeById.has(s) && nodeById.has(t))
    .map(([s, t]) => ({ source: nodeById.get(s)!, target: nodeById.get(t)! }))

  const g = svg.append('g')

  // Zoom
  svg.call(
    d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.3, 3])
      .on('zoom', (ev) => g.attr('transform', ev.transform))
  )

  const linkSel = g.append('g').selectAll('line')
    .data(links).join('line')
    .attr('stroke', '#555').attr('stroke-opacity', 0.6)
    .attr('stroke-width', 1.2)
    .attr('marker-end', 'url(#arrow)')

  const partColors = new Map(PARTS.map(p => [p.id, p.color]))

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
    .attr('r', d => d.id === 0 ? 18 : 13)
    .attr('fill', d => partColors.get(d.part) || '#888')
    .attr('fill-opacity', 0.85)
    .attr('stroke', '#fff').attr('stroke-width', 1.5)

  nodeSel.append('text')
    .text(d => d.id)
    .attr('text-anchor', 'middle').attr('dy', '0.35em')
    .attr('font-size', d => d.id === 0 ? 11 : 9)
    .attr('fill', '#fff').attr('font-weight', '700')
    .attr('pointer-events', 'none')

  // Tooltip
  const tip = g.append('text').attr('fill', 'var(--text-primary)')
    .attr('font-size', 11).attr('pointer-events', 'none').attr('opacity', 0)

  nodeSel
    .on('mouseover', (_ev, d) => {
      const ch = CHAPTERS.find(c => c.id === d.id)
      tip.text(`Ch ${d.id}: ${ch?.title || ''}`)
        .attr('x', d.x + 16).attr('y', d.y - 8).attr('opacity', 1)
    })
    .on('mouseout', () => tip.attr('opacity', 0))

  // Legend
  const leg = svg.append('g').attr('transform', 'translate(12,12)')
  PARTS.forEach((p, i) => {
    const row = leg.append('g').attr('transform', `translate(0,${i * 18})`)
    row.append('rect').attr('width', 12).attr('height', 12).attr('rx', 3).attr('fill', p.color)
    row.append('text').text(p.title).attr('x', 16).attr('y', 10)
      .attr('font-size', 10).attr('fill', 'var(--text-secondary)')
  })

  const sim = d3.forceSimulation<NodeDatum>(nodes)
    .force('link', d3.forceLink(links).id((d: any) => d.id).distance(80).strength(1))
    .force('charge', d3.forceManyBody().strength(-220))
    .force('center', d3.forceCenter(W / 2, H / 2))
    .force('collide', d3.forceCollide(22))
    .on('tick', () => {
      linkSel
        .attr('x1', d => d.source.x).attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x).attr('y2', d => d.target.y)
      nodeSel.attr('transform', d => `translate(${d.x},${d.y})`)
      tip.attr('x', parseFloat(tip.attr('x'))).attr('y', parseFloat(tip.attr('y')))
    })
}

// ── Draw Surplus Bar Chart ───────────────────────────────────────────────────
function drawBars() {
  const el = barSvgRef.value
  if (!el) return
  const W = el.clientWidth || 640
  const H = 300
  const margin = { top: 20, right: 30, bottom: 50, left: 60 }
  const iW = W - margin.left - margin.right
  const iH = H - margin.top - margin.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const data = surplusStream.value
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const x = d3.scaleBand().domain(data.map(d => String(d.j))).range([0, iW]).padding(0.15)
  const yMax = Math.max(...data.map(d => d.pv)) * 1.1
  const y = d3.scaleLinear().domain([0, yMax]).range([iH, 0])

  // Axes
  g.append('g').attr('transform', `translate(0,${iH})`).call(
    d3.axisBottom(x).tickValues(
      data.filter(d => d.j % Math.max(1, Math.floor(periodsT.value / 8)) === 0).map(d => String(d.j))
    )
  )
  g.append('g').call(d3.axisLeft(y).ticks(5))

  // Axis labels
  g.append('text').attr('x', iW / 2).attr('y', iH + 38)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)')
    .text('Period j')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -46)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)')
    .text('β^j · s')

  // Bars
  g.selectAll('rect').data(data).join('rect')
    .attr('x', d => x(String(d.j))!)
    .attr('y', d => y(d.pv))
    .attr('width', x.bandwidth())
    .attr('height', d => iH - y(d.pv))
    .attr('fill', '#C15F3C').attr('opacity', 0.8)
    .attr('rx', 2)

  // Cumulative PV line
  const y2 = d3.scaleLinear().domain([0, presentValue.value * 1.05]).range([iH, 0])
  g.append('path').datum(data)
    .attr('d', d3.line<{ j: number; cumPV: number }>()
      .x(d => x(String(d.j))! + x.bandwidth() / 2)
      .y(d => y2(d.cumPV))
    )
    .attr('fill', 'none').attr('stroke', '#26c6da').attr('stroke-width', 2)

  // PV label
  g.append('text').attr('x', iW).attr('y', y2(presentValue.value))
    .attr('text-anchor', 'end').attr('dy', -4).attr('font-size', 11)
    .attr('fill', '#26c6da').text(`PV = ${presentValue.value.toFixed(2)}`)
}

onMounted(() => {
  drawMap()
  drawBars()
})

watch([debtB, surplusS, betaDisc, periodsT], drawBars)
</script>

<template>
  <div class="chapter-page">
    <!-- Header -->
    <header class="chapter-header">
      <span class="chapter-number">Chapter 0</span>
      <h1 class="chapter-title">Introduction</h1>
      <p class="chapter-subtitle">
        A guided tour of the Fiscal Theory of the Price Level: core ideas, the book's architecture,
        and the central government valuation identity.
      </p>
    </header>

    <!-- Visualization 1: Book Map -->
    <section class="viz-section">
      <h2 class="viz-title">Book Map — Chapter Dependencies</h2>
      <p class="prose">
        Each node is a chapter colored by part. Drag nodes, scroll to zoom.
        Arrows show prerequisite relationships through the textbook.
      </p>
      <div class="viz-container map-container">
        <svg ref="mapSvgRef" class="map-svg" style="width:100%;height:480px;"></svg>
      </div>
    </section>

    <!-- Visualization 2: FTPL Core Identity Explorer -->
    <section class="viz-section">
      <h2 class="viz-title">FTPL Core Identity Explorer</h2>
      <p class="prose">
        The central equation of the fiscal theory: the real value of government debt equals
        the present value of future primary surpluses.
        Adjust the parameters to see how the price level <em>P</em> is determined.
      </p>

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="debtB"    :min="0.5"  :max="10"   :step="0.1"   label="Nominal Debt B" />
          <SliderControl v-model="surplusS" :min="0.05" :max="2"    :step="0.05"  label="Initial Surplus s" />
          <SliderControl v-model="betaDisc" :min="0.80" :max="0.999" :step="0.005" label="Discount Factor β" />
          <SliderControl v-model="periodsT" :min="5"    :max="60"   :step="1"     label="Periods T" />

          <div class="identity-readout">
            <div class="readout-row">
              <span class="readout-label">Present Value of Surpluses</span>
              <span class="readout-value">{{ presentValue.toFixed(3) }}</span>
            </div>
            <div class="readout-row highlight-row">
              <span class="readout-label">Implied Price Level  P = B / PV(s)</span>
              <span class="readout-value accent">{{ impliedP.toFixed(3) }}</span>
            </div>
            <div class="readout-row">
              <span class="readout-label">Real Value of Debt  B / P</span>
              <span class="readout-value">{{ (debtB / impliedP).toFixed(3) }}</span>
            </div>
          </div>
        </div>

        <div class="viz-chart">
          <svg ref="barSvgRef" style="width:100%;height:300px;"></svg>
          <p class="chart-caption">
            Bars: discounted surplus β<sup>j</sup>·s at each period.
            Cyan line: cumulative present value (right scale).
          </p>
        </div>
      </div>
    </section>

    <!-- Key Equations -->
    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        latex="\frac{B_{t-1}}{P_t} = \mathbb{E}_t \sum_{j=0}^{\infty} \beta^j s_{t+j}"
        tag="0.1"
        description="The government valuation identity: real value of nominal debt equals expected present value of primary surpluses."
        :highlighted="true"
      />
      <EquationCard
        latex="P_t = \frac{B_{t-1}}{\mathbb{E}_t \sum_{j=0}^{\infty} \beta^j s_{t+j}}"
        tag="0.2"
        description="Solving for the price level: fiscal surpluses anchor the price level just as dividends anchor stock prices."
      />
      <EquationCard
        latex="\text{PV}(s) = s \cdot \frac{1 - \beta^T}{1 - \beta}"
        description="Finite-horizon present value of a constant surplus stream s over T periods."
      />
    </section>

    <EquationDrawer :chapter="0" />
  </div>
</template>

<style scoped>
.chapter-page { max-width: 1100px; margin: 0 auto; padding: 0 24px 64px; }
.viz-title { font-size: 1.2rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.map-container { padding: 0; overflow: hidden; }
.map-svg { display: block; background: var(--surface); border-radius: 8px; border: 1px solid var(--border); }
.viz-container { display: grid; grid-template-columns: 280px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 4px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.identity-readout { margin-top: 16px; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 12px; }
.readout-row { display: flex; justify-content: space-between; align-items: baseline; padding: 6px 0; border-bottom: 1px solid var(--border); }
.readout-row:last-child { border-bottom: none; }
.highlight-row { background: var(--surface-highlight, rgba(193,95,60,0.07)); border-radius: 4px; padding: 6px 4px; }
.readout-label { font-size: 0.8rem; color: var(--text-secondary); }
.readout-value { font-family: 'JetBrains Mono', monospace; font-size: 1rem; font-weight: 700; color: var(--text-primary); }
.readout-value.accent { color: #C15F3C; font-size: 1.2rem; }
.chart-caption { font-size: 0.78rem; color: var(--text-tertiary); margin: 6px 0 0; text-align: center; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
@media (max-width: 700px) {
  .viz-container { grid-template-columns: 1fr; }
}
</style>
