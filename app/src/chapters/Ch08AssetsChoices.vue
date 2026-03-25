<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import ChartSVG from '../components/ChartSVG.vue'
import PhasePortrait from '../components/PhasePortrait.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'

const color = getPartColor(8)

// --- Regime Comparison ---
type Regime = 'nominal' | 'indexed' | 'foreign'
const regime = ref<Regime>('nominal')
const shockSize = ref(0.10)
const debtLevel = ref(0.60)
const indexFraction = ref(0.50)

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
    description: 'A surplus shortfall inflates away real debt. Price level absorbs the full shock.',
    formula: '\\Delta \\ln P_t = -\\frac{\\Delta s}{b^n / P_t}',
  },
  indexed: {
    label: 'Indexed Debt',
    color: '#26c6da',
    description: 'Real debt is fixed; inflation cannot erode it. Fiscal adjustment is required instead.',
    formula: '\\Delta s_t = r \\cdot \\Delta b^{real}',
  },
  foreign: {
    label: 'Foreign-Currency Debt',
    color: '#f3df31',
    description: 'Exchange rate absorbs the shock. Price level rises via import prices.',
    formula: '\\Delta e_t = -\\frac{\\Delta s}{b^* / e_t}',
  },
}

// Simulate 30-period price-level response to a surplus shock
const T = 30
const periods = Array.from({ length: T }, (_, i) => i)

function simRegime(r: Regime): { t: number; p: number }[] {
  const shock = shockSize.value
  const b = debtLevel.value
  const alpha = indexFraction.value // fraction nominal for mixed
  const rho = 0.6 // shock persistence

  return periods.map(t => {
    const shockT = shock * Math.pow(rho, t)
    let dp = 0
    if (r === 'nominal') dp = shockT / b
    else if (r === 'indexed') dp = shockT * 0.15 // small residual via import prices
    else if (r === 'foreign') dp = shockT / b * 0.6
    // cumulate
    return { t, p: 0 } // placeholder; compute cumulatively below
  }).reduce<{ t: number; p: number }[]>((acc, _, t) => {
    const shockT = shock * Math.pow(rho, t)
    let dp = 0
    if (r === 'nominal') dp = shockT / b
    else if (r === 'indexed') dp = shockT * (1 - alpha) * 0.12
    else dp = shockT / b * 0.55
    const prev = acc[t - 1]?.p ?? 0
    acc.push({ t, p: prev + dp })
    return acc
  }, [])
}

const nominalSim = computed(() => simRegime('nominal'))
const indexedSim = computed(() => simRegime('indexed'))
const foreignSim = computed(() => simRegime('foreign'))

const regimeSvgRef = ref<SVGSVGElement>()
const W = 560, H = 300
const margin = { top: 20, right: 100, bottom: 50, left: 60 }

function drawRegimeChart() {
  if (!regimeSvgRef.value) return
  const svg = d3.select(regimeSvgRef.value)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()
  const w = W - margin.left - margin.right
  const h = H - margin.top - margin.bottom
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  const allP = [...nominalSim.value, ...indexedSim.value, ...foreignSim.value].map(d => d.p)
  const xSc = d3.scaleLinear().domain([0, T - 1]).range([0, w])
  const ySc = d3.scaleLinear().domain([0, d3.max(allP)! * 1.1]).range([h, 0])

  g.append('g').attr('transform', `translate(0,${h})`).call(d3.axisBottom(xSc).ticks(6))
    .append('text').attr('x', w / 2).attr('y', 38).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text('Periods after shock')
  g.append('g').call(d3.axisLeft(ySc).ticks(5))
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -48)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text('ΔP / P (cumulative)')

  const line = d3.line<{ t: number; p: number }>().x(d => xSc(d.t)).y(d => ySc(d.p)).curve(d3.curveCatmullRom)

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
  Object.entries(regimes).forEach(([r, info], i) => {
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

const pegTrajectories = computed(() => {
  const s = fiscalSurplus.value
  const R0 = reservesLevel.value
  // Simple model: dR/dt = s - delta*e, de/dt = (R_critical - R)*kappa
  // Simulate two trajectories: stable (high s) and unstable (low s)
  const dt = 0.05
  const N = 120
  const traj1: { x: number; y: number }[] = []
  const traj2: { x: number; y: number }[] = []
  let r1 = R0, e1 = 1.0
  let r2 = R0 * 0.5, e2 = 1.0
  for (let i = 0; i < N; i++) {
    traj1.push({ x: r1, y: e1 })
    traj2.push({ x: r2, y: e2 })
    const dr1 = s - 0.08 * e1 - 0.02
    const de1 = Math.max(0, 0.10 - r1) * 1.5
    r1 = Math.max(0, r1 + dr1 * dt)
    e1 = e1 + de1 * dt

    const dr2 = s * 0.3 - 0.08 * e2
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
  // dR/dt = 0: s = delta*e => e = s/delta
  const s = fiscalSurplus.value
  const eNull = s / 0.08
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
        'Government corporate finance: nominal vs. indexed vs. foreign-currency debt changes who bears inflation risk, but does not change total fiscal capacity or sustainability.',
        'Modigliani-Miller applies to government: absent frictions, the composition of debt does not affect fiscal sustainability — only total promised surpluses matter.',
        'Currency pegs transfer price-level determination to the anchor country — domestic fiscal credibility must come from elsewhere, typically an external commitment mechanism.',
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
          through inflation; indexed debt demands explicit fiscal adjustment; foreign-currency debt
          forces an exchange-rate depreciation.
        </p>
      </div>
      <VizEquation :latex="'\\dfrac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}\\quad (\\text{nominal: }P_t\\text{ adjusts; indexed: }s_t\\text{ adjusts})'" label="Regime Identity" />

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
          <SliderControl v-model="shockSize" :min="0.01" :max="0.30" :step="0.01" label="Surplus shock size" unit="" />
          <SliderControl v-model="debtLevel" :min="0.20" :max="1.50" :step="0.05" label="Debt / GDP (b)" unit="" />
          <SliderControl v-model="indexFraction" :min="0" :max="1" :step="0.05" label="Indexation fraction" unit="" />
        </div>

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
        </p>
      </div>
      <VizEquation :latex="'e_t = \\bar{e} \\implies P_t = e_t P_t^* \\quad (\\text{price level imported from peg anchor})'" label="Currency Peg" />

      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="fiscalSurplus" :min="0.00" :max="0.10" :step="0.005" label="Fiscal surplus commitment (s)" unit="" />
          <SliderControl v-model="reservesLevel" :min="0.05" :max="0.50" :step="0.01" label="Initial reserves (R₀)" unit="" />
        </div>

        <div class="viz-chart">
          <PhasePortrait
            :width="480" :height="380"
            xLabel="Foreign Reserves (R)"
            yLabel="Exchange Rate (e)"
            :trajectories="pegTrajectories"
            :nullclines="pegNullclines"
            :steadyStates="[{ x: fiscalSurplus/0.08, y: 1.0, stable: fiscalSurplus > 0.04 }]"
            :xDomain="[0, 0.55]"
            :yDomain="[0.8, 3.2]"
          />
        </div>

        <div style="display:flex;gap:16px;flex-wrap:wrap;margin-top:12px;font-size:0.82rem;color:var(--text-secondary);">
          <span><span style="display:inline-block;width:24px;height:3px;background:#C15F3C;vertical-align:middle;margin-right:4px;"></span>Stable trajectory (high surplus)</span>
          <span><span style="display:inline-block;width:24px;height:3px;background:#26c6da;vertical-align:middle;margin-right:4px;"></span>Unstable / collapsing trajectory</span>
          <span><span style="display:inline-block;width:24px;height:3px;background:#e57373;vertical-align:middle;margin-right:4px;border-top:2px dashed #e57373;"></span>Attack threshold (R*)</span>
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 8</h3>
      <EquationCard
        :latex="'\\frac{B_t}{P_t} = \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        tag="FV"
        description="Fiscal valuation: real value of nominal debt equals expected present value of surpluses."
        purpose="Determines the price level by equating the real value of outstanding nominal government debt to the discounted stream of future primary surpluses."
        intuition="Government debt is like equity in a firm: its real value equals the present value of the 'dividends' the government will pay, namely future surpluses. If expected surpluses fall, the price level P must rise to reduce the real burden of nominal debt, just as a stock price falls when expected dividends decline."
        notation="B_t — nominal government debt outstanding at t; P_t — price level; beta — discount factor; s_{t+j} — real primary surplus at t+j"
      />
      <EquationCard
        :latex="'\\Delta \\ln P_t \\approx -\\frac{\\Delta \\mathbb{E}_t[PV(s)]}{B_t / P_t}'"
        tag="NOM"
        description="Surprise surplus shortfall raises the price level proportionally. Debt is real-value-stabilized through inflation."
        :highlighted="regime === 'nominal'"
        purpose="Shows how unexpected changes in the present value of surpluses translate into unexpected inflation when debt is nominal."
        intuition="With nominal debt, the price level acts as a shock absorber. A negative surprise to expected surpluses forces P upward so that the real value of debt B/P shrinks to match the now-lower surplus stream. The larger the outstanding debt, the smaller the percentage price change needed for a given surplus shortfall -- debt acts as a buffer."
        notation="Delta ln P_t — log change in price level (inflation surprise); Delta E_t[PV(s)] — revision to expected present value of surpluses; B_t/P_t — real value of nominal debt"
      />
      <EquationCard
        :latex="'\\Delta b_t^{\\text{real}} = 0 \\implies \\Delta s_t = r \\cdot b^{\\text{real}}'"
        tag="IDX"
        description="Real debt is pre-fixed; fiscal policy must adjust. No inflation channel available."
        :highlighted="regime === 'indexed'"
        purpose="Shows that with indexed (real) debt, fiscal shocks cannot be absorbed by inflation and must be met with explicit surplus adjustments."
        intuition="Indexed debt is denominated in real terms, so inflation cannot erode its value. When a fiscal shortfall occurs, the government has no escape valve through price-level adjustment -- it must raise taxes or cut spending to cover the gap. This eliminates the fiscal theory's automatic stabilizer but also removes the risk of surprise inflation for bondholders."
        notation="Delta b^real_t — change in real debt (zero by construction for indexed bonds); Delta s_t — required change in real surplus; r — real interest rate; b^real — outstanding real (indexed) debt"
      />
      <EquationCard
        :latex="'V_{\\text{govt}} = PV(\\text{taxes}) - PV(\\text{spending})'"
        tag="MM"
        description="Government 'Modigliani–Miller': the composition of nominal vs. indexed debt doesn't change net wealth, only who bears inflation risk."
        purpose="Establishes that the government's net fiscal position depends only on the present value of surpluses, not on how debt is divided between nominal, indexed, or foreign-currency instruments."
        intuition="Just as Modigliani-Miller says a firm's value depends on its cash flows, not its capital structure, the government's real fiscal capacity is determined by the present value of taxes minus spending. Issuing nominal vs. indexed debt only changes who bears inflation risk -- bondholders or taxpayers -- not the total fiscal pie. This is the corporate finance of government borrowing."
        notation="V_govt — net fiscal value of the government; PV(taxes) — present value of future tax revenue; PV(spending) — present value of future government expenditure"
      />
    </div>

    <EquationDrawer :chapter="8" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
