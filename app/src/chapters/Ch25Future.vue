<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'

const ACCENT = getPartColor(25)
const mapSvgRef   = ref<SVGSVGElement>()
const selectedNode = ref<string | null>(null)

interface ResearchNode {
  id: string
  label: string
  sublabel: string
  color: string
  description: string
  questions: string[]
  size: number
}

interface ResearchEdge {
  source: string
  target: string
  strength: number
}

const NODES: ResearchNode[] = [
  {
    id: 'episodes',
    label: 'Historical\nEpisodes',
    sublabel: 'Book §25.1',
    color: '#C15F3C',
    size: 22,
    description: 'Cochrane\'s first item: a comprehensive, quantitative fiscal-theory account of the 1970s inflation and the 1980s disinflation, plus cross-country episodes and the monetary and fiscal history of Latin America.',
    questions: [
      'What fiscal news drove the 1970s inflation, and what fiscal reform ended it?',
      'Why did the 1970s deficits cause inflation when the larger 2008–2020 deficits did not?',
      'What do Latin American monetary-fiscal histories teach?',
    ],
  },
  {
    id: 'fiscal_monetary',
    label: 'Fiscal-Monetary\nInteraction',
    sublabel: 'Core',
    color: ACCENT,
    size: 28,
    description: 'How central bank and treasury policies interact in a unified framework. What happens when the central bank loses independence or when the treasury dominates?',
    questions: [
      'When does monetary dominance break down?',
      'How should joint optimal policy be designed?',
      'What are the welfare costs of fiscal dominance?',
    ],
  },
  {
    id: 'heterogeneous',
    label: 'Heterogeneous\nAgents',
    sublabel: 'HA-FTPL',
    color: '#26c6da',
    size: 22,
    description: 'Extending FTPL to economies with rich household heterogeneity (HANK models). How do distributional effects of fiscal shocks feed back into price-level determination?',
    questions: [
      'Who gains/loses from fiscal inflation?',
      'Do MPC differences matter for FTPL?',
      'Fiscal multipliers vs. price-level effects?',
    ],
  },
  {
    id: 'open_economy',
    label: 'Open Economy\nFTPL',
    sublabel: 'International',
    color: '#4caf50',
    size: 22,
    description: 'FTPL in an open economy: exchange rates, international fiscal coordination, currency crises as fiscal phenomena, and sovereign debt valuation.',
    questions: [
      'Currency crises as fiscal crises?',
      'Fiscal roots of exchange rate volatility?',
      'Optimal international fiscal rules?',
    ],
  },
  {
    id: 'computational',
    label: 'Computational\nMethods',
    sublabel: 'Numerical',
    color: '#f3df31',
    size: 18,
    description: 'Solving FTPL models with occasionally binding constraints, regime switches, and non-linearities. Global solution methods for large-scale fiscal-monetary models.',
    questions: [
      'Global vs. local solutions at ZLB?',
      'Regime-switching DSGE with FTPL?',
      'Machine learning for policy functions?',
    ],
  },
  {
    id: 'empirical_id',
    label: 'Empirical\nIdentification',
    sublabel: 'Econometrics',
    color: '#C15F3C',
    size: 22,
    description: 'Distinguishing FTPL from alternative theories using data. Narrative identification of fiscal regime changes, natural experiments, and high-frequency fiscal news.',
    questions: [
      'Can we identify fiscal vs. monetary shocks?',
      'Regime changes: structural breaks or smooth?',
      'High-frequency fiscal news identification?',
    ],
  },
  {
    id: 'political_economy',
    label: 'Political\nEconomy',
    sublabel: 'Institutions',
    color: '#ab47bc',
    size: 18,
    description: 'Inflation is a choice among inflating, defaulting, distorting taxes and spending cuts (book §25.2). Why do governments choose as they do? Institutions such as fiscal precommitments and central-bank independence communicate off-equilibrium commitments.',
    questions: [
      'Electoral cycles and fiscal regimes?',
      'Central bank independence under fiscal pressure?',
      'Constitutional debt limits and FTPL?',
    ],
  },
  {
    id: 'climate',
    label: 'Climate &\nGreen Fiscal',
    sublabel: 'New Frontiers',
    color: '#4caf50',
    size: 16,
    description: 'Fiscal implications of climate transition: green bonds, carbon pricing, stranded-asset risk, and central bank green mandates through the FTPL lens.',
    questions: [
      'Green public investment and inflation?',
      'Central bank climate mandates and price stability?',
      'Stranded assets as fiscal shocks?',
    ],
  },
  {
    id: 'digital',
    label: 'Digital Money\n& CBDC',
    sublabel: 'Technology',
    color: '#26c6da',
    size: 16,
    description: 'Central bank digital currencies and the fiscal theory: seigniorage, programmable money, and whether CBDC changes the fiscal-monetary nexus fundamentally.',
    questions: [
      'CBDC and seigniorage revenue?',
      'Programmable fiscal transfers via CBDC?',
      'Does CBDC strengthen FTPL or weaken it?',
    ],
  },
]

const EDGES: ResearchEdge[] = [
  { source: 'fiscal_monetary', target: 'episodes',        strength: 0.85 },
  { source: 'episodes',        target: 'empirical_id',    strength: 0.7 },
  { source: 'episodes',        target: 'political_economy', strength: 0.6 },
  { source: 'fiscal_monetary', target: 'heterogeneous',   strength: 0.9 },
  { source: 'fiscal_monetary', target: 'open_economy',    strength: 0.85 },
  { source: 'fiscal_monetary', target: 'empirical_id',    strength: 0.9 },
  { source: 'fiscal_monetary', target: 'political_economy', strength: 0.8 },
  { source: 'fiscal_monetary', target: 'computational',   strength: 0.7 },
  { source: 'heterogeneous',   target: 'empirical_id',    strength: 0.7 },
  { source: 'heterogeneous',   target: 'computational',   strength: 0.75 },
  { source: 'open_economy',    target: 'empirical_id',    strength: 0.65 },
  { source: 'open_economy',    target: 'political_economy', strength: 0.6 },
  { source: 'computational',   target: 'empirical_id',    strength: 0.6 },
  { source: 'political_economy', target: 'climate',       strength: 0.5 },
  { source: 'fiscal_monetary', target: 'climate',         strength: 0.6 },
  { source: 'fiscal_monetary', target: 'digital',         strength: 0.65 },
  { source: 'computational',   target: 'digital',         strength: 0.5 },
  { source: 'heterogeneous',   target: 'digital',         strength: 0.45 },
]

type ForceNode = ResearchNode & d3.SimulationNodeDatum

function drawMap() {
  const el = mapSvgRef.value
  if (!el) return
  const W = el.clientWidth || 800
  const H = 540

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const defs = svg.append('defs')
  defs.append('marker').attr('id', 'arr25').attr('viewBox', '0 -4 8 8')
    .attr('refX', 20).attr('refY', 0).attr('markerWidth', 5).attr('markerHeight', 5).attr('orient', 'auto')
    .append('path').attr('d', 'M0,-3L8,0L0,3').attr('fill', '#555')

  const g = svg.append('g')
  svg.call(d3.zoom<SVGSVGElement, unknown>().scaleExtent([0.4, 3])
    .on('zoom', ev => g.attr('transform', ev.transform)))

  const nodeMap = new Map(NODES.map(n => [n.id, { ...n } as ForceNode]))
  const simNodes = Array.from(nodeMap.values())
  const simLinks = EDGES.map(e => ({
    source: nodeMap.get(e.source)!,
    target: nodeMap.get(e.target)!,
    strength: e.strength,
  }))

  const linkSel = g.append('g').selectAll('line').data(simLinks).join('line')
    .attr('stroke', '#444').attr('stroke-opacity', 0.45)
    .attr('stroke-width', d => d.strength * 2)
    .attr('marker-end', 'url(#arr25)')

  const nodeSel = g.append('g').selectAll<SVGGElement, ForceNode>('g')
    .data(simNodes).join('g')
    .attr('cursor', 'pointer')
    .on('click', (_, d) => {
      selectedNode.value = selectedNode.value === d.id ? null : d.id
    })
    .call(
      d3.drag<SVGGElement, ForceNode>()
        .on('start', (ev, d) => { if (!ev.active) sim.alphaTarget(0.3).restart(); d.fx = d.x; d.fy = d.y })
        .on('drag',  (ev, d) => { d.fx = ev.x; d.fy = ev.y })
        .on('end',   (ev, d) => { if (!ev.active) sim.alphaTarget(0); d.fx = undefined; d.fy = undefined })
    )

  nodeSel.append('circle')
    .attr('class', 'node-circle')
    .attr('r', d => d.size)
    .attr('fill', d => d.color)
    .attr('fill-opacity', d => selectedNode.value === null || selectedNode.value === d.id ? 0.82 : 0.3)
    .attr('stroke', 'var(--surface)').attr('stroke-width', 1.8)

  // Labels are wider than the smaller circles, so white-on-circle text spilled onto the
  // light background and vanished. Use theme text with a background-colored halo instead.
  nodeSel.each(function(d) {
    const gEl = d3.select(this)
    const lines = d.label.split('\n')
    lines.forEach((line, i) => {
      gEl.append('text')
        .text(line)
        .attr('text-anchor', 'middle')
        .attr('dy', `${(i - (lines.length - 1) / 2) * 13}px`)
        .attr('font-size', 9.5)
        .attr('font-weight', '700')
        .attr('fill', 'var(--text-primary)')
        .attr('stroke', 'var(--surface)').attr('stroke-width', 3).attr('stroke-linejoin', 'round')
        .attr('paint-order', 'stroke')
        .attr('pointer-events', 'none')
    })
  })

  const sim = d3.forceSimulation<ForceNode>(simNodes)
    .force('link', d3.forceLink(simLinks).id((d: any) => d.id).distance(120).strength(d => d.strength * 0.5))
    .force('charge', d3.forceManyBody().strength(-400))
    .force('center', d3.forceCenter(W / 2, H / 2))
    .force('collide', d3.forceCollide<ForceNode>().radius(d => d.size + 18))
    .on('tick', () => {
      // keep every node (and its label) inside the visible map
      simNodes.forEach(d => {
        const pad = d.size + 30
        d.x = Math.max(pad, Math.min(W - pad, d.x ?? W / 2))
        d.y = Math.max(d.size + 8, Math.min(H - d.size - 8, d.y ?? H / 2))
      })
      linkSel
        .attr('x1', (d: any) => d.source.x).attr('y1', (d: any) => d.source.y)
        .attr('x2', (d: any) => d.target.x).attr('y2', (d: any) => d.target.y)
      nodeSel.attr('transform', d => `translate(${d.x},${d.y})`)
    })
}

onMounted(drawMap)
// Dim unselected nodes when one is selected (previously only applied at first draw).
watch(selectedNode, sel => {
  if (!mapSvgRef.value) return
  d3.select(mapSvgRef.value).selectAll<SVGCircleElement, ForceNode>('circle.node-circle')
    .attr('fill-opacity', d => sel === null || sel === d.id ? 0.82 : 0.3)
})
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 25</span>
      <h1 class="chapter-title">The Future</h1>
      <p class="chapter-subtitle">
        Open questions, research frontiers, and the intellectual agenda for the fiscal theory
        in the decades to come: heterogeneous agents, open economy, climate, digital money,
        and the ever-present challenge of empirical identification.
      </p>
      <ChapterKeyIntuitions :items="[
        'Episodes (§25.1): the rise of inflation in the 1970s and its end in the 1980s still need a quantitative, model-based fiscal-theory narrative, not just storytelling; cross-country and Latin American monetary-fiscal histories are a large untapped source.',
        'Theory (§25.2): inflation is always a choice among inflating, defaulting, raising distorting taxes or cutting spending, so the fiscal theory belongs inside dynamic public finance, sovereign-debt analysis and political economy.',
        'Institutions such as fiscal precommitments and the separation of central bank and treasury are ways of communicating off-equilibrium commitments, and need deeper study.',
        'Integrating fiscal theory into standard DSGE models, and removing the restrictions those models impose to measure regimes, is described as easy and fertile. The heterogeneous-agent, climate and digital-money nodes in the map below are this app\'s additions, not topics of the book\'s chapter.',
      ]" />
    </header>

    <!-- Research frontier map -->
    <section class="viz-section">
      <h2 class="viz-title">Research Frontier Map</h2>
      <p class="prose">
        A concept map of open research questions in the fiscal theory, drawn for this companion: the
        historical-episodes, fiscal-monetary, political-economy and empirical nodes follow Cochrane's
        Chapter 25; the others are broader frontiers of the field. Nodes represent research programs;
        edges indicate intellectual connections. Click a node to expand its description and open
        questions. Drag to rearrange; scroll to zoom. The map is a schematic, not a model.
      </p>
      <VizEquation :latex="'\\dfrac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} \\quad \\xrightarrow{?} \\quad \\text{episodes, public finance, institutions, DSGE models, open economy}'" label="Open Frontiers" />
      <div class="viz-chart map-chart">
        <svg ref="mapSvgRef" style="width:100%; height:auto;"></svg>
      </div>

      <!-- Detail panel -->
      <transition name="slide">
        <div v-if="selectedNode" class="node-detail">
          <template v-for="node in NODES" :key="node.id">
            <div v-if="node.id === selectedNode" class="node-detail-inner" :style="{ borderColor: node.color }">
              <div class="node-detail-header">
                <h3 :style="{ color: node.color }">{{ node.label.replace('\n', ' ') }}</h3>
                <span class="node-sublabel">{{ node.sublabel }}</span>
              </div>
              <p class="node-desc">{{ node.description }}</p>
              <div class="node-questions">
                <strong>Open questions:</strong>
                <ul>
                  <li v-for="q in node.questions" :key="q">{{ q }}</li>
                </ul>
              </div>
            </div>
          </template>
        </div>
      </transition>
    </section>

    <!-- Prose: future directions -->
    <section class="prose-section">
      <h2 class="section-heading">Heterogeneous Agents and FTPL</h2>
      <p class="prose">
        The baseline FTPL model assumes a representative agent. But fiscal transfers have strongly
        heterogeneous incidence — stimulus checks matter more for liquidity-constrained households.
        Embedding FTPL in a HANK (Heterogeneous Agent New-Keynesian) framework would allow precise
        analysis of who bears the inflationary cost of fiscal expansions and whether distributional
        concerns alter the optimal fiscal-monetary mix.
      </p>
    </section>

    <section class="prose-section">
      <h2 class="section-heading">Open Economy Extensions</h2>
      <p class="prose">
        In an open economy, government debt is partly held by foreigners and exchange rates become
        part of the fiscal valuation mechanism. Currency crises can be interpreted as fiscal crises —
        a sudden reassessment of the present value of surpluses collapses the real value of
        government liabilities denominated in domestic currency. International fiscal coordination
        and the global fiscal stance become important determinants of inflation in each country.
      </p>
    </section>

    <section class="prose-section">
      <h2 class="section-heading">Empirical Identification: The Core Challenge</h2>
      <p class="prose">
        The central challenge for FTPL empirics is identification: can we distinguish a fiscal regime
        (where surpluses determine the price level) from a monetary regime (where the central bank
        does)? Regime changes are rare and data is limited. High-frequency fiscal news — bond markets'
        reaction to budget announcements — offers a promising identification strategy. Narrative
        approaches (identifying fiscal regime changes from historical records) provide another avenue.
        Machine learning methods for detecting structural breaks may help, though the fundamental
        observational equivalence problem remains challenging.
      </p>
    </section>

    <section class="prose-section">
      <h2 class="section-heading">Digital Money and Climate Finance</h2>
      <p class="prose">
        Two emerging frontiers: (i) Central bank digital currencies (CBDCs) may change the seigniorage
        calculus and open new channels for direct fiscal transfers, blurring the boundary between
        monetary and fiscal policy. (ii) The fiscal costs of climate transition — stranded fossil-fuel
        assets, green investment, carbon tax revenue — represent large fiscal shocks whose inflationary
        consequences require FTPL analysis. Green government bonds and central bank green mandates
        interact with price-level determination in ways still to be explored.
      </p>
    </section>

    <section class="key-equations">
      <h2>Looking Forward: Structural Questions</h2>
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} \\quad \\text{— the unifying identity}'"
        description="The valuation identity remains the unifying foundation. Future research extends the objects: heterogeneous agents, multiple countries, stochastic surpluses, climate risks."
        :highlighted="true"
        purpose="Restates the core FTPL identity as the foundation on which all future extensions must build."
        intuition="Every frontier of fiscal theory research — heterogeneous agents, open economy, climate, digital money — must ultimately connect back to this valuation equation. The equation is deceptively simple: all the complexity lies in what determines the surplus process s_{t+j} and how the discount factor beta is priced. Future work enriches each of these objects while preserving the fundamental identity."
        notation="B_{t-1} — nominal government debt; P_t — price level; beta — discount factor; s_{t+j} — real primary surplus; E_t — conditional expectation"
      />
      <EquationCard
        :latex="'\\text{HA-FTPL: } \\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} + \\text{distribution effects}'"
        description="Schematic, not an equation from the book: heterogeneous agents modify the valuation equation through MPC heterogeneity and distributional feedback."
        purpose="Extends the valuation equation to economies with heterogeneous households, where the wealth distribution affects price-level determination."
        intuition="In a HANK framework, households differ in their marginal propensities to consume (MPC). A fiscal transfer to high-MPC households generates more aggregate demand — and more inflation — than the same transfer to wealthy savers. The 'distribution effects' term captures how the composition of who holds government debt and who receives fiscal transfers alters the price-level response beyond what the representative-agent valuation equation predicts."
        notation="B_{t-1}/P_t — real value of government debt; s_{t+j} — aggregate primary surplus; distribution effects — additional terms from MPC heterogeneity and wealth inequality"
      />
      <EquationCard
        :latex="'\\frac{B_{t-1} + e_t B^*_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}, \\qquad \\frac{e_t B^*_{t-1}}{P_t} \\overset{PPP}{=} \\frac{B^*_{t-1}}{P^*_t}'"
        description="Open economy FTPL: the valuation must hold jointly across domestic and foreign-currency debt, linking exchange rates to fiscal fundamentals."
        purpose="Extends the fiscal valuation equation to an open economy where the government issues debt in both domestic and foreign currency."
        intuition="When a government borrows in foreign currency, the exchange rate becomes part of the fiscal equilibrium. A decline in expected surpluses must be absorbed by inflation and depreciation (P_t and e_t rising together), which devalue only the domestic-currency debt B_{t-1}, or by default. Foreign-currency debt cannot be inflated away: under PPP its real value e_t B*_{t-1}/P_t = B*_{t-1}/P*_t does not fall when the currency depreciates, so the more debt is in foreign currency, the larger the depreciation needed, and the likelier default becomes. Currency crises can thus be understood as fiscal crises — a sudden reassessment of the present value of surpluses collapses the exchange rate. This links sovereign debt sustainability directly to exchange rate dynamics."
        notation="e_t — nominal exchange rate (domestic per foreign); B*_{t-1} — foreign-currency denominated debt; P*_t — foreign price level; B_{t-1} — domestic-currency debt; P_t — domestic price level; s_{t+j} — total real primary surpluses"
      />
    </section>

    <AppendixNotes :chapter="25" />
    <PracticeQuestions :chapter="25" />
    <EquationDrawer :chapter="25" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.map-chart { overflow: hidden; }
.node-detail { margin-top: 16px; }
.node-detail-inner { border-left: 4px solid; border-radius: 0 8px 8px 0; padding: 16px 20px; background: var(--surface); }
.node-detail-header { display: flex; align-items: center; gap: 12px; margin-bottom: 8px; flex-wrap: wrap; }
.node-detail-header h3 { margin: 0; font-size: 1.05rem; font-weight: 800; }
.node-sublabel { font-size: 0.75rem; padding: 2px 8px; border-radius: 4px; background: var(--border); color: var(--text-tertiary); font-weight: 600; }
.node-desc { font-size: 0.9rem; color: var(--text-secondary); line-height: 1.6; margin: 0 0 10px; }
.node-questions { font-size: 0.88rem; color: var(--text-secondary); }
.node-questions strong { color: var(--text-primary); }
.node-questions ul { margin: 6px 0 0 18px; padding: 0; }
.node-questions li { margin: 4px 0; }
.slide-enter-active, .slide-leave-active { transition: all 0.25s ease; }
.slide-enter-from, .slide-leave-to { opacity: 0; transform: translateY(-8px); }
.prose-section { margin: 36px 0; }
.section-heading { font-size: 1.1rem; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.7; margin: 0 0 12px; }
</style>
