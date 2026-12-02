<script setup lang="ts">
import { ref, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'

const ACCENT = getPartColor(23)
const timelineSvgRef = ref<SVGSVGElement>()
const selectedNode   = ref<string | null>(null)

interface Milestone {
  id: string
  year: number
  author: string
  title: string
  description: string
  color: string
  type: 'foundational' | 'empirical' | 'critique' | 'application'
}

const MILESTONES: Milestone[] = [
  {
    id: 'fisher1911', year: 1911, author: 'Fisher', title: 'Quantity Theory',
    description: 'Irving Fisher formalizes MV=PY. Establishes the monetarist baseline that FTPL later challenges and extends.',
    color: '#888', type: 'foundational',
  },
  {
    id: 'keynes1930', year: 1930, author: 'Keynes', title: 'Treatise on Money',
    description: 'Keynes develops non-quantity-theoretic views of money, emphasizing credit channels and policy transmission.',
    color: '#888', type: 'foundational',
  },
  {
    id: 'friedman1963', year: 1963, author: 'Friedman & Schwartz', title: 'Monetary History',
    description: '"Inflation is always and everywhere a monetary phenomenon." The foundation that FTPL will later challenge.',
    color: '#888', type: 'foundational',
  },
  {
    id: 'sargent1981', year: 1981, author: 'Sargent & Wallace', title: 'Unpleasant Monetarist Arithmetic',
    description: 'Shows fiscal deficits constrain monetary policy. Tight money today can mean more inflation tomorrow. Key predecessor to FTPL.',
    color: ACCENT, type: 'foundational',
  },
  {
    id: 'leeper1991', year: 1991, author: 'Leeper', title: 'Equilibria Under Active/Passive Policies',
    description: 'Formalizes the Active Fiscal / Passive Monetary and Passive Fiscal / Active Monetary regimes. Cornerstone of the modern FTPL framework.',
    color: ACCENT, type: 'foundational',
  },
  {
    id: 'sims1994', year: 1994, author: 'Sims', title: '"A Simple Model for Study of the Price Level"',
    description: 'Full nonlinear model: controlling money might not determine the price level; an interest rate peg can be stable and determinate under fiscal theory. (The term "fiscal theory of the price level" first appears in Woodford 1995, per Cochrane §23.1.)',
    color: ACCENT, type: 'foundational',
  },
  {
    id: 'woodford1995', year: 1995, author: 'Woodford', title: '"Price-Level Determinacy Without Control of a Monetary Aggregate"',
    description: 'Shows that fiscal theory can deliver a determinate price level with a passive money supply, and first uses the term "fiscal theory of the price level" (Cochrane §23.1). Woodford (2001) extends determinacy to an interest-rate peg.',
    color: ACCENT, type: 'foundational',
  },
  {
    id: 'cochrane1998', year: 1998, author: 'Cochrane', title: '"A Frictionless View of US Inflation"',
    description: 'States the observational-equivalence theorem in terms of on- versus off-equilibrium responses, shows that an AR(1) surplus cannot fit the data, and uses a two-component model that produces an s-shaped surplus response. Cochrane later says it should have been titled "A Fiscal View" (§23.1).',
    color: ACCENT, type: 'empirical',
  },
  {
    id: 'buiter2002', year: 2002, author: 'Buiter', title: 'Critique of FTPL',
    description: '"The Fiscal Theory of the Price Level: A Critique." Argues FTPL imposes incorrect restrictions; triggers important theoretical debate.',
    color: '#f3df31', type: 'critique',
  },
  {
    id: 'woodford2003', year: 2003, author: 'Woodford', title: 'Interest and Prices',
    description: 'Comprehensive New-Keynesian framework and the standard graduate reference for a decade. Despite Woodford\'s role in founding fiscal theory, the book abandons it, relying exclusively on explosive-inflation threats (the Taylor principle) to select equilibria (Cochrane §23.1).',
    color: ACCENT, type: 'foundational',
  },
  {
    id: 'bianchi2013', year: 2013, author: 'Bianchi', title: 'Regime Switches',
    description: 'Markov-switching models of fiscal/monetary regimes. Estimates historical episodes of AF vs. PF regimes in US data.',
    color: '#26c6da', type: 'empirical',
  },
  {
    id: 'cochrane2018', year: 2018, author: 'Cochrane', title: '"Michelson-Morley, Fisher, and Occam"',
    description: 'Revisits the ZLB debate. Argues Neo-Fisherian predictions follow from FTPL and empirical evidence supports FTPL over standard NK.',
    color: ACCENT, type: 'application',
  },
  {
    id: 'cochrane2023', year: 2023, author: 'Cochrane', title: 'The Fiscal Theory of the Price Level (book)',
    description: 'Comprehensive treatise synthesizing 30 years of FTPL research. This interactive visualization accompanies the book.',
    color: ACCENT, type: 'foundational',
  },
]

function drawTimeline() {
  const el = timelineSvgRef.value
  if (!el) return
  const W = el.clientWidth || 960
  const H = 440
  const m = { top: 60, right: 40, bottom: 50, left: 40 }
  const iW = W - m.left - m.right

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const yearExt = [1905, 2027]
  const xSc = d3.scaleLinear().domain(yearExt).range([0, iW])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)

  // Timeline spine
  const spineY = H / 2 - m.top
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', spineY).attr('y2', spineY)
    .attr('stroke', 'var(--border)').attr('stroke-width', 2)

  // Decade ticks
  d3.range(1910, 2030, 10).forEach(decade => {
    g.append('line').attr('x1', xSc(decade)).attr('x2', xSc(decade))
      .attr('y1', spineY - 6).attr('y2', spineY + 6)
      .attr('stroke', 'var(--border)').attr('stroke-width', 1)
    g.append('text').attr('x', xSc(decade)).attr('y', spineY + 18)
      .attr('text-anchor', 'middle').attr('font-size', 9).attr('fill', 'var(--text-tertiary)')
      .text(String(decade))
  })

  // Nodes: greedy lane assignment so that author labels never overlap. Lanes alternate
  // above/below the spine at increasing distance; each node takes the first lane whose
  // previous label ends to its left (fixed ±90/110 offsets overlapped, e.g. Sims 1994 / Cochrane 1998).
  const LANES = [-75, 75, -112, 112, -150, 150]
  const laneRight = LANES.map(() => -Infinity)
  const laneOf = MILESTONES.map((ms, idx) => {
    const cx = xSc(ms.year)
    const half = Math.max(ms.author.length * 6 + 10, 32) / 2
    const order = idx % 2 === 0 ? [0, 1, 2, 3, 4, 5] : [1, 0, 3, 2, 5, 4]
    let lane = order.find(k => cx - half > laneRight[k] + 4)
    if (lane === undefined) lane = order.reduce((a, k) => laneRight[k] < laneRight[a] ? k : a, order[0])
    laneRight[lane] = cx + half
    return lane
  })

  MILESTONES.forEach((ms, idx) => {
    const above = LANES[laneOf[idx]] < 0
    const cx = xSc(ms.year)
    const cy = spineY
    const ry = spineY + LANES[laneOf[idx]]
    const isSelected = selectedNode.value === ms.id

    // Connector line
    g.append('line').attr('x1', cx).attr('x2', cx).attr('y1', cy).attr('y2', ry)
      .attr('stroke', ms.color).attr('stroke-width', isSelected ? 2 : 1).attr('opacity', 0.6)

    // Circle
    const circle = g.append('circle').attr('cx', cx).attr('cy', ry).attr('r', isSelected ? 9 : 6)
      .attr('fill', ms.color).attr('fill-opacity', isSelected ? 0.9 : 0.7)
      .attr('stroke', 'var(--surface)').attr('stroke-width', 1.5).attr('cursor', 'pointer')

    // Label
    g.append('text').attr('x', cx).attr('y', above ? ry - 12 : ry + 18)
      .attr('text-anchor', 'middle').attr('font-size', 9).attr('fill', 'var(--text-secondary)')
      .attr('pointer-events', 'none').text(`${ms.year}`)
    g.append('text').attr('x', cx).attr('y', above ? ry - 22 : ry + 28)
      .attr('text-anchor', 'middle').attr('font-size', 9.5).attr('font-weight', isSelected ? '700' : '400')
      .attr('fill', isSelected ? ms.color : 'var(--text-secondary)')
      .attr('pointer-events', 'none').text(ms.author)

    circle.on('click', () => {
      selectedNode.value = selectedNode.value === ms.id ? null : ms.id
      drawTimeline()
    })
  })

  // Type legend
  const types = [
    { label: 'Foundational', color: ACCENT },
    { label: 'Empirical', color: '#26c6da' },
    { label: 'Critique', color: '#f3df31' },
    { label: 'Pre-FTPL', color: '#888' },
  ]
  const step = Math.min(130, (W - m.left - 60) / types.length)
  const leg = svg.append('g').attr('transform', `translate(${m.left},12)`)
  types.forEach((t, i) => {
    leg.append('circle').attr('cx', i * step).attr('cy', 7).attr('r', 5).attr('fill', t.color).attr('opacity', 0.8)
    leg.append('text').attr('x', i * step + 9).attr('y', 11).attr('font-size', 9.5).attr('fill', 'var(--text-secondary)').text(t.label)
  })
}

onMounted(drawTimeline)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 23</span>
      <h1 class="chapter-title">Past and Present</h1>
      <p class="chapter-subtitle">
        A century of intellectual history: from Fisher's quantity theory through
        Friedman's monetarism to Leeper, Sims, Woodford, and the modern fiscal theory.
      </p>
      <ChapterKeyIntuitions :items="[
        'Intellectual lineage: Fisher quantity theory (1911) → Hicks IS-LM (1937) → Friedman monetarism (1960s) → Lucas rational expectations (1972) → Sargent-Wallace unpleasant arithmetic (1981) → FTPL (Leeper 1991, Sims 1994, Woodford 1995).',
        'FTPL is not a radical break: it uses the same New Keynesian models but changes the equilibrium selection mechanism from the Taylor principle to the fiscal valuation equation.',
        'Disputes: critics such as Buiter (1999, 2002) called the fiscal theory a fallacy that lets the government violate its budget constraint; Cochrane\'s answer (\'Money as Stock\', 2005) is that the valuation equation is an equilibrium condition, not a budget constraint (§23.3).',
        'Leeper\'s regimes in the simplest model (23.1)–(23.4): active money and passive fiscal policy (φ > 1, γ > 0) or active fiscal and passive money (φ < 1, γ = 0) both pin down unexpected inflation; Leeper\'s contribution was to point out the second.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">Intellectual History Timeline</h2>
      <p class="prose">
        Key milestones in the development of monetary and fiscal theory, 1911–2023.
        Click any node to expand its description. Nodes alternate above and below the timeline spine.
        Colored by contribution type: purple = FTPL foundational, cyan = empirical, yellow = critique, grey = pre-FTPL.
      </p>
      <VizEquation :latex="'\\underbrace{MV = PY}_{\\text{Fisher 1911}} \\;\\longrightarrow\\; \\underbrace{\\text{IS-LM}}_{\\text{Hicks 1937}} \\;\\longrightarrow\\; \\underbrace{\\dfrac{B_{t-1}}{P_t} = \\mathbb{E}_t\\!\\sum \\beta^j s_{t+j}}_{\\text{FTPL 1991}}'" label="Intellectual Lineage" />
      <div class="viz-chart timeline-chart">
        <!-- min-width keeps the 1981–2003 cluster legible on narrow screens; the card scrolls horizontally -->
        <svg ref="timelineSvgRef" style="width:100%; min-width:720px; height:auto;"></svg>
      </div>

      <!-- Detail panel -->
      <transition name="slide">
        <div v-if="selectedNode" class="detail-panel">
          <template v-for="ms in MILESTONES" :key="ms.id">
            <div v-if="ms.id === selectedNode" class="detail-content" :style="{ borderColor: ms.color }">
              <div class="detail-header">
                <span class="detail-year" :style="{ color: ms.color }">{{ ms.year }}</span>
                <span class="detail-author">{{ ms.author }}</span>
                <span class="detail-type">{{ ms.type }}</span>
              </div>
              <h3 class="detail-title">{{ ms.title }}</h3>
              <p class="detail-desc">{{ ms.description }}</p>
            </div>
          </template>
        </div>
      </transition>
    </section>

    <!-- Prose sections -->
    <section class="prose-section">
      <h2 class="section-heading">From Quantity Theory to Fiscal Theory</h2>
      <p class="prose">
        For most of the twentieth century, monetary economists accepted that "inflation is always
        and everywhere a monetary phenomenon" (Friedman, 1963). The central bank controlled the
        money supply, and through some variant of MV = PY, the price level followed. Fiscal policy
        was either irrelevant to inflation (Ricardian equivalence) or a source of seigniorage
        pressure on the central bank.
      </p>
      <p class="prose">
        The intellectual seeds of FTPL were planted by Sargent and Wallace (1981), who showed that
        a central bank facing a persistent fiscal deficit could not simultaneously control inflation
        and remain solvent. The question was not whether fiscal dominance was possible — it clearly
        was — but whether it was the <em>normal</em> state of affairs.
      </p>
    </section>

    <section class="prose-section">
      <h2 class="section-heading">The 1990s Synthesis</h2>
      <p class="prose">
        Eric Leeper (1991) gave the modern framework its structure: active vs. passive monetary
        policy, active vs. passive fiscal policy, and the resulting regimes of price-level
        determination. Sims (1994) wrote a full nonlinear model showing that an interest rate peg can
        be stable and determinate. Woodford (1994, 1995, 2001) provided rigorous foundations, and his
        1995 paper first used the term "fiscal theory of the price level." His 2003 <em>Interest and
        Prices</em>, however, built the New-Keynesian model on the Taylor principle alone, leaving fiscal
        theory out.
      </p>
    </section>

    <section class="prose-section">
      <h2 class="section-heading">Debate and Consolidation (2000s–2020s)</h2>
      <p class="prose">
        Buiter (2002) and others challenged the internal consistency of FTPL, arguing the
        government budget constraint is always just a constraint, never an equilibrium condition.
        Cochrane (2005) and Woodford responded, clarifying the off-equilibrium transversality
        conditions at issue. By the 2010s, the theory was well-established in academic research
        if not yet in central-bank practice.
      </p>
      <p class="prose">
        The COVID-19 inflation episode (2021–2023) brought FTPL to wider attention. Massive
        fiscal transfers, unprecedented deficits, and subsequent inflation fit the FTPL narrative.
        M2 did surge (about $5.5T), but it came as deficit-financed transfers, helicopter money
        rather than open-market purchases, while the large post-2008 QE (swapping reserves for
        Treasuries) produced no inflation (Cochrane Ch. 21). Cochrane's 2023 book synthesizes three decades of development into a unified
        framework.
      </p>
    </section>

    <section class="key-equations">
      <h2>Key Equations of the History</h2>
      <EquationCard
        :latex="'MV = PY \\quad \\text{(Fisher, 1911)}'"
        description="Quantity theory: price level determined by money supply. The baseline FTPL challenges."
        purpose="States the classical quantity theory equation that dominated monetary economics for a century before FTPL."
        intuition="In the quantity theory, the price level P is mechanically tied to the money supply M. Double the money, double the price level. Velocity V and real output Y are treated as roughly constant or exogenous. FTPL challenges this by showing the price level can be determined entirely by fiscal fundamentals, with money supply passively adjusting via the central bank providing whatever money people demand."
        notation="M — money supply; V — velocity of money; P — price level; Y — real output"
      />
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} \\quad \\text{(Sims/Woodford, 1994)}'"
        description="Fiscal theory valuation equation: the cornerstone identity developed in the 1990s."
        :highlighted="true"
        purpose="The central equation of FTPL: the price level is determined by the present value of expected future government surpluses."
        intuition="Government debt is like equity in the government. Just as a stock price equals the present value of expected dividends, the real value of government debt B/P equals the present value of expected primary surpluses. If surpluses fall unexpectedly, the price level must rise to reduce the real value of outstanding debt — this is the fiscal mechanism of inflation. The equation is an equilibrium condition, not a budget constraint."
        notation="B_{t-1} — nominal government debt outstanding; P_t — price level; beta — discount factor; s_{t+j} — real primary surplus at time t+j; E_t — expectation conditional on time-t information"
      />
      <EquationCard
        :latex="'i_t = \\phi\\, \\pi_t + u_{i,t}'"
        tag="23.2"
        description="Interest-rate rule in the simple model Leeper (1991) analyzes: active money if phi > 1, passive if phi < 1."
        purpose="Together with the Fisher equation i_t = E_t pi_{t+1} (23.1), the surplus rule (23.3) and the debt flow (23.4), it forms the simplest model in which Leeper's regimes can be stated."
        intuition="With phi > 1 any inflation different from the equilibrium path would grow without bound, which (with passive fiscal policy) selects the equilibrium. With phi < 1, including an interest-rate peg phi = 0, the rule alone leaves unexpected inflation undetermined, and active fiscal policy pins it down. Leeper's singular contribution was to point out that second possibility."
        notation="i_t — nominal interest rate; phi — response of the rate to inflation (> 1 active, < 1 passive); pi_t — inflation; u_{i,t} — monetary policy disturbance"
      />
      <EquationCard
        :latex="'\\tilde s_{t+1} = \\gamma\\, v_t + u_{s,t+1}'"
        tag="23.3"
        description="Surplus rule: passive fiscal policy if gamma > 0 (surpluses respond to the value of debt), active if gamma = 0."
        purpose="Completes Leeper's taxonomy on the fiscal side."
        intuition="Substituting the rules into the debt flow rho v_{t+1} = v_t + i_t - pi_{t+1} - tilde s_{t+1} (23.4) shows the logic: if gamma > 0 the value of debt grows more slowly than the interest rate, so any unexpected inflation is consistent with the transversality condition; if gamma = 0, only one value of unexpected inflation keeps debt from exploding."
        notation="tilde s_{t+1} — scaled primary surplus; gamma — response of surpluses to the value of debt; v_t — log real value of debt; u_{s,t+1} — fiscal disturbance"
      />
    </section>

    <AppendixNotes :chapter="23" />
    <PracticeQuestions :chapter="23" />
    <EquationDrawer :chapter="23" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.timeline-chart { overflow-x: auto; justify-content: flex-start; }
.detail-panel { margin-top: 16px; }
.detail-content { border-left: 4px solid; border-radius: 0 8px 8px 0; padding: 16px 20px; background: var(--surface); }
.detail-header { display: flex; align-items: center; gap: 12px; margin-bottom: 6px; flex-wrap: wrap; }
.detail-year { font-size: 1.3rem; font-weight: 800; font-family: 'JetBrains Mono', monospace; }
.detail-author { font-size: 1rem; font-weight: 700; color: var(--text-primary); }
.detail-type { font-size: 0.75rem; padding: 2px 8px; border-radius: 4px; background: var(--border); color: var(--text-tertiary); font-weight: 600; text-transform: uppercase; }
.detail-title { font-size: 1rem; font-weight: 700; color: var(--text-primary); margin: 4px 0 8px; }
.detail-desc { font-size: 0.88rem; color: var(--text-secondary); line-height: 1.6; margin: 0; }
.slide-enter-active, .slide-leave-active { transition: all 0.25s ease; }
.slide-enter-from, .slide-leave-to { opacity: 0; transform: translateY(-8px); }
.prose-section { margin: 36px 0; }
.section-heading { font-size: 1.1rem; font-weight: 700; color: var(--text-primary); margin: 0 0 10px; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.7; margin: 0 0 12px; }
</style>
