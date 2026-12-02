<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import PhasePortrait from '../components/PhasePortrait.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const color = getPartColor(8)

// --- Regime Comparison ---
type Regime = 'nominal' | 'indexed' | 'foreign'
const regime = ref<Regime>('nominal')
const shockSize = ref(0.10)
const debtLevel = ref(0.60)
const indexFraction = ref(0) // α: indexed share of total debt (0 = all nominal)

interface RegimeInfo {
  label: string
  color: string
  description: string
  formula: string
}

const regimes: Record<Regime, RegimeInfo> = {
  nominal: {
    label: 'Nominal Debt',
    color: '#C15F3C',
    description: 'The price level jumps on impact so that B/P falls by the PV of the surplus shortfall. With a share α of debt indexed, the smaller nominal "equity" cushion absorbs the whole shock — more indexation means more inflation per shock (§8.3).',
    formula: '\\Delta \\ln P_t = -\\frac{\\Delta E_t \\sum_j \\beta^j s_{t+j}}{(1-\\alpha)\\, v}',
  },
  indexed: {
    label: 'Indexed Debt',
    color: '#26c6da',
    description: 'Real debt is fixed; the price level drops out of the valuation equation. Surpluses must rise later to offset the shortfall, or the government defaults (§8.1).',
    formula: 'b_{t-1} = \\sum_j \\beta^j s_{t+j} \\implies \\Delta E_t \\sum_j \\beta^j s_{t+j} = 0',
  },
  foreign: {
    label: 'Foreign-Currency Debt',
    color: '#f3df31',
    description: 'Debt is a claim in foreign currency: like indexed debt, it is a constraint on surpluses — repay or default. The domestic price level need not adjust (§8.1, eq. 8.2).',
    formula: '\\frac{B^*_{t-1}}{P^*_t} = \\sum_j \\beta^j s_{t+j}',
  },
}

// Price-level response to a surplus shortfall s_t = -shock·η_s^t announced at t = 0.
// Frictionless one-period-debt model: the full PV of the shortfall, Σ β^j shock η_s^j,
// hits the price level on impact (Cochrane eq. 8.1 / Ch. 2); indexed and foreign-currency
// debt cannot be inflated away, so P does not move (§8.1).
const T = 30
const BETA = 0.97
const periods = Array.from({ length: T + 2 }, (_, i) => i - 2) // two pre-shock periods

function simRegime(r: Regime): { t: number; p: number }[] {
  const shock = shockSize.value
  const b = debtLevel.value
  const nominalShare = 1 - indexFraction.value // α = indexed share of debt
  const etaS = 0.6 // η_s: surplus-shock persistence (book's notation)
  const pvShortfall = shock / (1 - BETA * etaS)

  return periods.map(t => {
    if (t < 0 || r !== 'nominal') return { t, p: 0 }
    return { t, p: pvShortfall / (nominalShare * b) }
  })
}

const nominalSim = computed(() => simRegime('nominal'))
const indexedSim = computed(() => simRegime('indexed'))
const foreignSim = computed(() => simRegime('foreign'))

const regimeSvgRef = ref<SVGSVGElement>()
const W = 600, H = 300
// right margin holds the legend; 'Foreign-Currency Debt' needs ~120px
const margin = { top: 20, right: 140, bottom: 50, left: 60 }

function drawRegimeChart() {
  if (!regimeSvgRef.value) return
  const svg = d3.select(regimeSvgRef.value)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()
  const w = W - margin.left - margin.right
  const h = H - margin.top - margin.bottom
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const allP = [...nominalSim.value, ...indexedSim.value, ...foreignSim.value].map(d => d.p)
  const xSc = d3.scaleLinear().domain([-2, T - 1]).range([0, w])
  const ySc = d3.scaleLinear().domain([0, d3.max(allP)! * 1.1]).range([h, 0])

  g.append('g').attr('transform', `translate(0,${h})`).call(d3.axisBottom(xSc).ticks(6))
    .append('text').attr('x', w / 2).attr('y', 38).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text('Periods after shock')
  g.append('g').call(d3.axisLeft(ySc).ticks(5).tickFormat(ySc.tickFormat(5, '%')))
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -48)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text('Δ ln P vs. pre-shock (log %)')

  const line = d3.line<{ t: number; p: number }>().x(d => xSc(d.t)).y(d => ySc(d.p)).curve(d3.curveStepAfter)

  const series: [{ t: number; p: number }[], Regime][] = [
    [nominalSim.value, 'nominal'],
    [indexedSim.value, 'indexed'],
    [foreignSim.value, 'foreign'],
  ]

  series.forEach(([data, r]) => {
    const info = regimes[r]
    const active = regime.value === r
    g.append('path').datum(data).attr('d', line)
      .attr('fill', 'none').attr('stroke', info.color)
      .attr('stroke-width', active ? 3 : 1.5)
      .attr('opacity', active ? 1 : 0.35)
      .attr('stroke-dasharray', r === 'indexed' ? '6,3' : r === 'foreign' ? '2,3' : 'none')
  })

  // Legend
  const legend = g.append('g').attr('transform', `translate(${w + 8}, 0)`)
  Object.entries(regimes).forEach(([, info], i) => {
    const lg = legend.append('g').attr('transform', `translate(0,${i * 22})`)
    lg.append('line').attr('x1', 0).attr('x2', 16).attr('y1', 7).attr('y2', 7)
      .attr('stroke', info.color).attr('stroke-width', 2)
    lg.append('text').attr('x', 20).attr('y', 11).attr('fill', 'var(--text-secondary)')
      .attr('font-size', 10).text(info.label)
  })
}

watch([nominalSim, indexedSim, foreignSim, regime], drawRegimeChart)
onMounted(drawRegimeChart)

// --- Currency Peg Phase Diagram ---
const fiscalSurplus = ref(0.03)
const reservesLevel = ref(0.20)
const PEG_DELTA = 0.04 // reserve drain per unit exchange rate

const pegTrajectories = computed(() => {
  const s = fiscalSurplus.value
  const R0 = reservesLevel.value
  // Simple model: dR/dt = s - delta*e, de/dt = (R_critical - R)*kappa
  // Trajectory 1: full surplus commitment s; trajectory 2: weak commitment (0.3 s, half the reserves).
  // The peg e = 1 is sustainable iff s > delta (reserves then accumulate).
  const dt = 0.05
  const N = 120
  const traj1: { x: number; y: number }[] = []
  const traj2: { x: number; y: number }[] = []
  let r1 = R0, e1 = 1.0
  let r2 = R0 * 0.5, e2 = 1.0
  for (let i = 0; i < N; i++) {
    traj1.push({ x: r1, y: e1 })
    traj2.push({ x: r2, y: e2 })
    const dr1 = s - PEG_DELTA * e1
    const de1 = Math.max(0, 0.10 - r1) * 1.5
    r1 = Math.max(0, r1 + dr1 * dt)
    e1 = e1 + de1 * dt

    const dr2 = s * 0.3 - PEG_DELTA * e2
    const de2 = Math.max(0, 0.10 - r2) * 3
    r2 = Math.max(0, r2 + dr2 * dt)
    e2 = e2 + de2 * dt
  }
  return [traj1, traj2]
})

const attackThreshold = computed(() => {
  // Threshold reserves below which attack succeeds
  return 0.10
})

const pegNullclines = computed(() => {
  // dR/dt = 0 (full-commitment trajectory): s = delta*e => e = s/delta
  const s = fiscalSurplus.value
  const eNull = s / PEG_DELTA
  return [
    [{ x: 0, y: eNull }, { x: 0.5, y: eNull }], // horizontal nullcline for e
    [{ x: attackThreshold.value, y: 0 }, { x: attackThreshold.value, y: 3 }], // attack threshold
  ]
})
</script>

<template>
  <div class="chapter-page">
    <div class="chapter-header">
      <div class="chapter-number" :style="{ color }">Chapter 8</div>
      <h1 class="chapter-title">Assets and Choices</h1>
      <p class="chapter-subtitle">
        Debt composition, currency regimes, and the "corporate finance" of government borrowing.
        Like Modigliani–Miller for firms, fiscal theory asks whether nominal vs. real vs.
        foreign-currency debt truly changes the government's budget constraint.
      </p>
      <ChapterKeyIntuitions :items="[
        'Nominal debt acts like equity, indexed and foreign-currency debt like debt (§8.1): a surplus shortfall can be absorbed by a higher price level only on the nominal part; real debt must be repaid by higher surpluses or defaulted on.',
        'Corporate finance of government debt (§8.3): like more corporate leverage, more real and less nominal debt makes inflation more volatile per fiscal shock and raises the chance of explicit default — but real debt is also a precommitment to repay.',
        'Currency pegs and the gold standard are fiscal commitments, not alternatives to fiscal theory: the government must run the surpluses that back the conversion promise; reserves matter only to second order (§8.2).',
        'Indexed debt removes the inflation-tax escape valve: useful for commitment (governments cannot inflate away real debt), but costly when large fiscal shocks hit.',
      ]" />
    </div>

    <!-- Section 1: Regime Comparison -->
    <div class="viz-section">
      <h2>Debt Regime Comparison: How Surplus Shocks Propagate</h2>
      <div class="prose">
        <p>
          When a government unexpectedly cuts its promised surplus, the fiscal theory predicts a
          price-level jump to re-equilibrate the real value of debt. But <em>how</em> that
          adjustment occurs depends critically on the debt regime. Nominal debt absorbs the shock
          through an immediate price-level jump; indexed and foreign-currency debt cannot be
          inflated away, so surpluses must rise later or the government defaults (§8.1).
          The chart uses the book's frictionless one-period-debt model: the whole present value of the
          surplus cut moves the price level on impact and it stays there. The bars plot the first-order
          jump, PV of the cut ÷ nominal debt. The exact jump, −ln(1 − PV ÷ nominal debt), is always larger
          (about 0.51 instead of 0.40 at the default settings) and unbounded once the cut reaches the nominal
          debt, so for large shocks or high indexed shares the chart understates it.
        </p>
      </div>
      <VizEquation label="Model plotted below" :latex="'\\begin{aligned} \\dfrac{B_{t-1}}{P_t} + b_{t-1} &= E_t \\textstyle\\sum_{j=0}^{\\infty} \\beta^j s_{t+j} && \\text{valuation (8.3)} \\\\ \\dfrac{B_{-1}}{P_{-1}} = (1-\\alpha)\\, v, \\quad b_{-1} &= \\alpha\\, v && \\text{debt split} \\\\ \\Delta E_0\\, s_j &= -\\Delta s\\, \\eta_s^{j}, \\quad \\eta_s = 0.6,\\ \\beta = 0.97 && \\text{surplus cut at } t=0 \\\\ \\Delta \\ln P_0 &= \\dfrac{\\Delta s/(1-\\beta\\eta_s)}{(1-\\alpha)\\, v} && \\text{nominal debt (log-linear)} \\\\ \\Delta \\ln P &= 0 && \\text{indexed (8.1), foreign (8.2)} \\end{aligned}'" />

      <div class="viz-container">
        <!-- Regime Toggle -->
        <div style="display:flex; gap:10px; margin-bottom:16px; flex-wrap:wrap;">
          <button
            v-for="(info, r) in regimes"
            :key="r"
            @click="regime = r as Regime"
            :style="{
              background: regime === r ? info.color : 'var(--surface)',
              color: regime === r ? '#fff' : 'var(--text-secondary)',
              border: `2px solid ${info.color}`,
              borderRadius: '6px', padding: '6px 16px', cursor: 'pointer',
              fontWeight: regime === r ? '700' : '400', fontSize: '0.85rem',
            }"
          >{{ info.label }}</button>
        </div>

        <div style="background:var(--bg);border:1px solid var(--border);border-radius:8px;padding:12px 16px;margin-bottom:16px;">
          <p style="font-size:0.88rem;color:var(--text-secondary);margin:0;">
            <strong :style="{ color: regimes[regime].color }">{{ regimes[regime].label }}:</strong>
            {{ regimes[regime].description }}
          </p>
        </div>

        <div class="viz-controls">
          <SliderControl v-model="shockSize" :min="0.01" :max="0.30" :step="0.01" label="$\Delta s$ (surplus cut on impact)" unit="" />
          <SliderControl v-model="debtLevel" :min="0.20" :max="1.50" :step="0.05" label="$v$ (total debt / GDP)" unit="" />
          <SliderControl v-model="indexFraction" :min="0" :max="0.6" :step="0.05" label="$\alpha$ (indexed share, nominal case)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\Delta s', name: 'Surplus cut on impact', eq: '\\Delta E_0\\, s_j = -\\Delta s\\, \\eta_s^{j}',
            text: 'Cut in the surplus at the shock date, decaying with persistence $\\eta_s = 0.6$, so its present value $\\Delta s/(1-\\beta\\eta_s)$ is about 2.4 times the slider. A bigger cut raises the nominal-debt price jump proportionally; indexed and foreign debt stay flat at zero.' },
          { sym: 'v', name: 'Total debt / GDP', eq: '\\Delta \\ln P_0 = \\dfrac{\\Delta s/(1-\\beta\\eta_s)}{(1-\\alpha)\\, v}',
            text: 'Size of outstanding debt relative to GDP. More debt means a given surplus shortfall is a smaller fraction of debt, so the price level jumps less: debt acts as a cushion.' },
          { sym: '\\alpha', name: 'Indexed share of debt', eq: '\\Delta \\ln P_0 = \\dfrac{\\Delta s/(1-\\beta\\eta_s)}{(1-\\alpha)\\, v}',
            text: 'Fraction of debt that is real (indexed), $b_{-1} = \\alpha v$. Only the nominal part $(1-\\alpha)v$ can be inflated away, so raising $\\alpha$ shrinks the equity-like cushion and raises the nominal-case price jump as $1/(1-\\alpha)$.' },
        ]" />

        <div class="viz-chart">
          <svg ref="regimeSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Section 2: Currency Peg Phase Diagram -->
    <div class="viz-section">
      <h2>Currency Peg Stability: Fiscal Backing and Speculative Attacks</h2>
      <div class="prose">
        <p>
          A currency peg is sustainable only if backed by sufficient fiscal resources. The phase
          diagram shows reserves R on the x-axis and the exchange rate e on the y-axis. The
          dashed vertical line marks the critical reserve threshold below which a speculative attack
          succeeds. High fiscal surplus keeps reserves above this threshold; weak fiscal commitment
          drains reserves until the peg collapses.
          This reserves diagram is a toy with made-up dynamics, not a model from the book: Cochrane
          argues reserves are, to first order, irrelevant — the peg is backed by fiscal surpluses (§8.2).
        </p>
      </div>
      <VizEquation label="Toy dynamics plotted below" :latex="'\\begin{aligned} \\dot R &= s - \\delta\\, e, \\quad \\delta = 0.04 && \\text{reserves (toy)} \\\\ \\dot e &= \\lambda \\max(0,\\, R^* - R), \\quad R^* = 0.10 && \\text{attack below } R^* \\\\ e(0) &= 1,\\quad R(0) = R_0,\\quad \\lambda = 1.5 && \\text{full commitment} \\\\ s &\\to 0.3\\, s,\\quad R_0 \\to R_0/2,\\quad \\lambda = 3 && \\text{weak commitment} \\end{aligned}'" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="fiscalSurplus" :min="0.00" :max="0.10" :step="0.005" label="$s$ (fiscal surplus backing the peg)" unit="" />
          <SliderControl v-model="reservesLevel" :min="0.05" :max="0.50" :step="0.01" label="$R_0$ (initial reserves)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: 's', name: 'Fiscal surplus commitment', eq: '\\dot R = s - \\delta\\, e',
            text: 'Surplus devoted to backing the peg. At the peg $e = 1$ reserves change by $s - \\delta$: with $s > \\delta = 0.04$ (and $R_0 > R^*$) they accumulate and the peg holds; below it they drain toward the attack threshold $R^*$. The weak path uses only $0.3\\,s$.' },
          { sym: 'R_0', name: 'Initial reserves', eq: 'R(0) = R_0',
            text: 'Starting stock of foreign reserves for the full-commitment path (the weak path starts with half). More reserves only delay the attack when the surplus is too small, which is the point that backing is fiscal.' },
        ]" />

        <div class="viz-chart">
          <PhasePortrait
            :width="480" :height="380"
            xLabel="Foreign Reserves (R)"
            yLabel="Exchange Rate (e)"
            :trajectories="pegTrajectories"
            :nullclines="pegNullclines"
            :steadyStates="[{ x: attackThreshold, y: 1.0, stable: fiscalSurplus > PEG_DELTA }]"
            :xDomain="[0, 0.55]"
            :yDomain="[Math.max(0, Math.min(0.8, pegNullclines[0][0].y - 0.1)), 3.2]"
          />
        </div>

        <div style="display:flex;gap:16px;flex-wrap:wrap;margin-top:12px;font-size:0.82rem;color:var(--text-secondary);">
          <span><span style="display:inline-block;width:24px;height:3px;background:#C15F3C;vertical-align:middle;margin-right:4px;"></span>Full surplus commitment s (peg holds when s &gt; δ = {{ PEG_DELTA }} and R₀ &gt; R*)</span>
          <span><span style="display:inline-block;width:24px;height:3px;background:#4caf50;vertical-align:middle;margin-right:4px;"></span>Weak commitment (0.3·s, half the reserves)</span>
          <span><span style="display:inline-block;width:24px;height:0;vertical-align:middle;margin-right:4px;border-top:2px dashed #64b5f6;"></span>Attack threshold R* = 0.10</span>
          <span><span style="display:inline-block;width:24px;height:0;vertical-align:middle;margin-right:4px;border-top:2px dashed #e57373;"></span>Reserves constant (Ṙ = 0): e = s/δ</span>
          <span><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:#4caf50;vertical-align:middle;margin-right:4px;"></span>Peg at R*: green if s &gt; δ, red otherwise</span>
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 8</h3>
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        description="Fiscal valuation: real value of nominal debt equals expected present value of surpluses."
        purpose="Determines the price level by equating the real value of outstanding nominal government debt to the discounted stream of future primary surpluses."
        intuition="Government debt is like equity in a firm: its real value equals the present value of the 'dividends' the government will pay, namely future surpluses. If expected surpluses fall, the price level P must rise to reduce the real burden of nominal debt, just as a stock price falls when expected dividends decline."
        notation="B_{t-1} — nominal government debt outstanding at the start of t; P_t — price level; beta — discount factor; s_{t+j} — real primary surplus at t+j"
      />
      <EquationCard
        :latex="'\\Delta \\ln P_t \\approx -\\frac{\\Delta \\mathbb{E}_t[PV(s)]}{B_{t-1} / P_t}'"
        description="Surprise surplus shortfall raises the price level proportionally. Debt is real-value-stabilized through inflation."
        :highlighted="regime === 'nominal'"
        purpose="Shows how unexpected changes in the present value of surpluses translate into unexpected inflation when debt is nominal."
        intuition="With nominal debt, the price level acts as a shock absorber. A negative surprise to expected surpluses forces P upward so that the real value of debt B/P shrinks to match the now-lower surplus stream. The larger the outstanding debt, the smaller the percentage price change needed for a given surplus shortfall -- debt acts as a buffer."
        notation="Delta ln P_t — log change in price level (inflation surprise); Delta E_t[PV(s)] — revision to expected present value of surpluses; B_{t-1}/P_t — real value of nominal debt"
      />
      <EquationCard
        :latex="'b_{t-1} = \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} \\implies \\Delta E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} = 0'"
        tag="8.1"
        description="Indexed debt (8.1): real debt must be paid by surpluses — fiscal policy must adjust, or the government defaults. No inflation channel available."
        :highlighted="regime === 'indexed'"
        purpose="Shows that with indexed (real) debt, fiscal shocks cannot be absorbed by inflation and must be met with explicit surplus adjustments."
        intuition="Indexed debt is denominated in real terms, so inflation cannot erode its value. When a fiscal shortfall occurs, the government has no escape valve through price-level adjustment -- it must raise taxes or cut spending to cover the gap. This eliminates the fiscal theory's automatic stabilizer but also removes the risk of surprise inflation for bondholders."
        notation="b_{t-1} — real (indexed) debt outstanding at the start of t; beta — discount factor; s_{t+j} — real primary surplus; Delta E_t — revision in expectations (any surplus shortfall must be offset by later surpluses, or default)"
      />
      <EquationCard
        :latex="'V_{\\text{govt}} = PV(\\text{taxes}) - PV(\\text{spending})'"
        description="A government balance sheet: the present value of surpluses backs all debt. The nominal/indexed split doesn't change this total, but (§8.3) it changes how shocks are absorbed: inflation on nominal debt, higher surpluses or default on real debt."
        purpose="Establishes that the government's net fiscal position depends only on the present value of surpluses, not on how debt is divided between nominal, indexed, or foreign-currency instruments."
        intuition="Just as Modigliani-Miller says a firm's value depends on its cash flows, not its capital structure, the government's real fiscal capacity is determined by the present value of taxes minus spending. Issuing nominal vs. indexed debt only changes who bears inflation risk -- bondholders or taxpayers -- not the total fiscal pie. This is the corporate finance of government borrowing."
        notation="V_govt — net fiscal value of the government; PV(taxes) — present value of future tax revenue; PV(spending) — present value of future government expenditure"
      />
    </div>

    <AppendixNotes :chapter="8" />
    <PracticeQuestions :chapter="8" />
    <EquationDrawer :chapter="8" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
