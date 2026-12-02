<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import StepAnimator from '../components/StepAnimator.vue'
import ConvergenceMonitor from '../components/ConvergenceMonitor.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const color = getPartColor(13)

// --- Section 1: Inside Money Multiplier ---
const reserveRatio = ref(0.10)
const currentStep = ref(0)
const isPlaying = ref(false)
let stepInterval: ReturnType<typeof setInterval> | null = null

// Relative error after N rounds is exactly (1 − rr)^N. With rr_min = 0.01,
// 0.99^200 ≈ 0.134 < CONV_TOL, so every slider value reaches "converged".
const MAX_ROUNDS = 200
const CONV_TOL = 0.15

// Each round: deposit = initial * (1 - rr)^round
const initialDeposit = 1.0

const rounds = computed(() => {
  const rr = reserveRatio.value
  const arr: { round: number; deposit: number; loan: number; reserve: number; cumDeposit: number }[] = []
  let cumDep = initialDeposit
  for (let i = 0; i < MAX_ROUNDS; i++) {
    const dep = initialDeposit * Math.pow(1 - rr, i)
    const loan = dep * (1 - rr)
    const res = dep * rr
    arr.push({ round: i, deposit: dep, loan, reserve: res, cumDeposit: cumDep })
    cumDep += loan
  }
  return arr
})

const multiplier = computed(() => 1 / reserveRatio.value)
const visibleRounds = computed(() => rounds.value.slice(0, Math.max(1, currentStep.value + 1)))

const convError = computed(() => {
  const actual = visibleRounds.value.reduce((s, r) => s + r.deposit, 0)
  return Math.abs(actual - multiplier.value) / multiplier.value // relative error
})

const converged = computed(() => convError.value < CONV_TOL)

function stepForward() {
  if (currentStep.value < MAX_ROUNDS - 1) currentStep.value++
}

function resetSim() {
  stopPlay()
  currentStep.value = 0
}

function startPlay() {
  if (isPlaying.value) return
  isPlaying.value = true
  stepInterval = setInterval(() => {
    if (currentStep.value >= MAX_ROUNDS - 1 || converged.value) {
      stopPlay()
    } else {
      currentStep.value++
    }
  }, 600)
}

function stopPlay() {
  isPlaying.value = false
  if (stepInterval) { clearInterval(stepInterval); stepInterval = null }
}

function handlePlayToggle(val: boolean) {
  val ? startPlay() : stopPlay()
}

watch(reserveRatio, () => { resetSim() })

const multSvgRef = ref<SVGSVGElement>()
const MW = 560, MH = 300
const mm = { top: 34, right: 30, bottom: 50, left: 65 }

function drawMultiplier() {
  if (!multSvgRef.value) return
  const svg = d3.select(multSvgRef.value)
  svg.attr('viewBox', `0 0 ${MW} ${MH}`)
  svg.selectAll('*').remove()
  const w = MW - mm.left - mm.right
  const h = MH - mm.top - mm.bottom
  const g = svg.append('g').attr('transform', `translate(${mm.left},${mm.top})`)

  const vis = visibleRounds.value
  // Reserve at least 16 slots so the first rounds are not drawn as one huge bar
  const nSlots = Math.max(16, vis.length)
  const xSc = d3.scaleBand().domain(d3.range(nSlots).map(String)).range([0, w]).padding(0.3)
  const ySc = d3.scaleLinear().domain([0, initialDeposit * 1.05]).range([h, 0])

  // With up to 200 rounds on screen, label only ~12 evenly spaced rounds so labels don't collide
  const every = Math.max(1, Math.ceil(nSlots / 12))
  const tickRounds = d3.range(nSlots).filter(r => r % every === 0).map(String)
  g.append('g').attr('transform', `translate(0,${h})`)
    .call(d3.axisBottom(xSc).tickValues(tickRounds).tickFormat(d => `R${+d}`))
    .append('text').attr('x', w / 2).attr('y', 38).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text('Deposit Round')
  g.append('g').call(d3.axisLeft(ySc).ticks(6).tickFormat(d => `${(+d).toFixed(2)}`))
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -50)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text('Deposit Created')

  vis.forEach(r => {
    const bw = xSc.bandwidth()
    const bx = xSc(String(r.round))!

    // Loan (dark)
    g.append('rect').attr('x', bx).attr('y', ySc(r.deposit)).attr('width', bw).attr('height', h - ySc(r.deposit))
      .attr('fill', '#C15F3C').attr('opacity', 0.8).attr('rx', 3)

    // Reserve overlay
    g.append('rect').attr('x', bx).attr('y', ySc(r.reserve)).attr('width', bw).attr('height', h - ySc(r.reserve))
      .attr('fill', '#26c6da').attr('opacity', 0.5).attr('rx', 3)

    if (bw > 20) {
      g.append('text').attr('x', bx + bw / 2).attr('y', ySc(r.deposit) - 3)
        .attr('fill', 'var(--text-secondary)').attr('font-size', 9).attr('text-anchor', 'middle')
        .text(r.deposit.toFixed(2))
    }
  })

  // Theoretical multiplier line
  const cumSoFar = vis.reduce((s, r) => s + r.deposit, 0)
  g.append('text').attr('x', w - 4).attr('y', -14).attr('fill', '#f3df31').attr('font-size', 11)
    .attr('text-anchor', 'end').attr('font-weight', '700')
    .text(`Cumulative deposits: ${cumSoFar.toFixed(2)} → limit 1/rr = ${multiplier.value.toFixed(2)}`)
}

watch([visibleRounds, reserveRatio], drawMultiplier)
onMounted(drawMultiplier)

// --- Section 2: Friedman Rule ---
const moneyElasticity = ref(0.5)
const friedSvgRef = ref<SVGSVGElement>()
const FW = 520, FH = 320
const fm = { top: 30, right: 30, bottom: 55, left: 65 }

function welfareShoeLeather(i: number, eta: number): number {
  // Welfare loss = 0.5 * eta * i^2 (quadratic approximation)
  return 0.5 * eta * i * i
}

function drawFriedman() {
  if (!friedSvgRef.value) return
  const svg = d3.select(friedSvgRef.value)
  svg.attr('viewBox', `0 0 ${FW} ${FH}`)
  svg.selectAll('*').remove()
  const w = FW - fm.left - fm.right
  const h = FH - fm.top - fm.bottom
  const g = svg.append('g').attr('transform', `translate(${fm.left},${fm.top})`)

  const iRange = d3.range(0, 0.152, 0.001)
  const eta = moneyElasticity.value
  const xSc = d3.scaleLinear().domain([0, 0.15]).range([0, w])
  // Fixed vertical scale (largest η on the slider), so changing η visibly steepens or flattens the curve
  const ySc = d3.scaleLinear().domain([0, welfareShoeLeather(0.15, 2.0) * 1.15]).range([h, 0])

  // Grid
  g.append('g').selectAll('line').data(ySc.ticks(5)).enter().append('line')
    .attr('x1', 0).attr('x2', w).attr('y1', d => ySc(+d)).attr('y2', d => ySc(+d))
    .attr('stroke', 'var(--border)').attr('opacity', 0.4)

  g.append('g').attr('transform', `translate(0,${h})`).call(d3.axisBottom(xSc).ticks(8).tickFormat(d => `${(+d * 100).toFixed(0)}%`))
    .append('text').attr('x', w / 2).attr('y', 42).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text('Nominal Interest Rate i')
  const yTicks = ySc.ticks(5)
  const yFmt = d3.format(`.${d3.precisionFixed(yTicks[1] - yTicks[0])}f`)
  g.append('g').call(d3.axisLeft(ySc).ticks(5).tickFormat(d => yFmt(+d)))
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -52)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text('Welfare Loss (shoe-leather cost)')

  // Welfare loss curve
  const welfData = iRange.map(i => ({ i, w: welfareShoeLeather(i, eta) }))
  const welfLine = d3.line<{ i: number; w: number }>().x(d => xSc(d.i)).y(d => ySc(d.w))
  g.append('path').datum(welfData).attr('d', welfLine)
    .attr('fill', 'none').attr('stroke', '#C15F3C').attr('stroke-width', 2.5)

  // Friedman optimum at i=0
  g.append('circle').attr('cx', xSc(0)).attr('cy', ySc(0)).attr('r', 8)
    .attr('fill', '#4caf50').attr('stroke', '#fff').attr('stroke-width', 2)
  g.append('text').attr('x', xSc(0) + 6).attr('y', ySc(0) - 44)
    .attr('fill', '#4caf50').attr('font-size', 11).attr('font-weight', '700').text('Friedman Rule: i = 0')

  // Current policy marker (e.g., i = 4%)
  const iPol = 0.04
  const wPol = welfareShoeLeather(iPol, eta)
  g.append('circle').attr('cx', xSc(iPol)).attr('cy', ySc(wPol)).attr('r', 6)
    .attr('fill', '#f3df31').attr('stroke', '#fff').attr('stroke-width', 2)

  // Deadweight triangle
  const triData = [
    { i: 0, w: 0 },
    { i: iPol, w: 0 },
    { i: iPol, w: wPol },
  ]
  g.append('polygon')
    .attr('points', triData.map(d => `${xSc(d.i)},${ySc(d.w)}`).join(' '))
    .attr('fill', '#e57373').attr('opacity', 0.20)

  // the triangle is only a few pixels tall at small η, so label the loss above the marker
  g.append('text').attr('x', xSc(iPol)).attr('y', ySc(wPol) - 12)
    .attr('fill', '#e57373').attr('font-size', 10).attr('text-anchor', 'middle').text('DWL at i = 4%')

  // Annotation
  g.append('text').attr('x', w).attr('y', 14).attr('text-anchor', 'end')
    .attr('fill', 'var(--text-secondary)').attr('font-size', 10)
    .text(`η = ${eta.toFixed(2)} | Loss at i=4%: ${welfareShoeLeather(0.04, eta).toFixed(4)}`)
}

watch([moneyElasticity], drawFriedman)
onMounted(drawFriedman)
</script>

<template>
  <div class="chapter-page">
    <div class="chapter-header">
      <div class="chapter-number" :style="{ color }">Chapter 13</div>
      <h1 class="chapter-title">Monetary Institutions</h1>
      <p class="chapter-subtitle">
        Banks create inside money through the deposit multiplier. The Friedman rule
        prescribes a zero nominal interest rate to eliminate the shoe-leather cost of
        holding money. Both insights interact with fiscal theory: inside money is backed
        by loans (private credit), outside money by government fiscal capacity.
      </p>
      <ChapterKeyIntuitions :items="[
        'Inside money (bank deposits) is backed by private credit; outside money (reserves/cash) is backed by government fiscal capacity — two distinct backing mechanisms.',
        'Inside money (§13.1): classic doctrine needs reserve requirements to cap the multiplier, or the price level is indeterminate. In fiscal theory the price level is determinate with arbitrary inside money, since surpluses back only government liabilities; reserve requirements remain useful for financial stability, not price control.',
        'Friedman rule (§13.3): a zero nominal rate (or money paying the bond rate) is optimal — it satiates money demand at no social cost. That breaks MV = Py price determination but not the fiscal theory, so the Friedman optimum becomes attainable.',
        'Financial innovation (§13.2): new payment technologies raise and destabilize velocity, which undermines MV = Py. The fiscal theory values all nominal government debt, money and bonds, by surpluses, so the price level stays determined whatever the transactions technology.',
      ]" />
    </div>

    <!-- Section 1: Inside Money Multiplier -->
    <div class="viz-section">
      <h2>Inside Money Multiplier: Step-Through Visualization</h2>
      <div class="prose">
        <p>
          Starting with $1 of base money deposited in a bank, each round the bank lends out
          a fraction (1 − rr) and retains rr as required reserves. That loan becomes a deposit
          at another bank, which again lends (1 − rr) of it. The total deposit creation
          converges to 1/rr — the money multiplier. This is the classic-doctrine mechanism that reserve
          requirements were meant to cap (§13.1); in the fiscal theory the price level is determined
          however much inside money banks create, so the cap is not needed for price control.
        </p>
      </div>
      <VizEquation label="Textbook multiplier simulated below (illustrative, not a model in the book)" :latex="'\\begin{aligned} D_n &= (1 - \\text{rr})^n\\, \\Delta H, \\quad \\Delta H = 1 && \\text{deposit created in round } n \\text{ (bars)} \\\\ R_n &= \\text{rr}\\, D_n, \\quad D_{n+1} = (1 - \\text{rr})\\, D_n && \\text{reserve kept (blue); the rest is lent and redeposited} \\\\ \\sum_{n=0}^{N} D_n &\\to \\frac{\\Delta H}{\\text{rr}} && \\text{money multiplier } 1/\\text{rr} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="reserveRatio" :min="0.01" :max="0.50" :step="0.01" label="$\text{rr}$ (reserve ratio)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\text{rr}', name: 'Reserve ratio', eq: 'D_n = (1 - \\text{rr})^n \\Delta H \\;\\Rightarrow\\; \\textstyle\\sum_n D_n \\to \\Delta H/\\text{rr}',
            text: 'Share of each deposit a bank keeps as reserves (blue); the rest is lent and redeposited. A lower ratio means slower-shrinking rounds and a larger multiplier $1/\\text{rr}$, so it takes more rounds to converge (the gap after $N$ rounds is $(1-\\text{rr})^{N+1}$ of the limit). In fiscal theory this inside-money creation need not be controlled to pin down the price level.' },
        ]" />

        <div style="display:flex;gap:16px;align-items:center;margin-bottom:14px;flex-wrap:wrap;">
          <StepAnimator
            :playing="isPlaying"
            @update:playing="handlePlayToggle"
            @step="stepForward"
            @reset="resetSim"
          />
          <div style="font-size:0.88rem;color:var(--text-secondary);">
            Round {{ currentStep }} / {{ MAX_ROUNDS - 1 }}
          </div>
          <ConvergenceMonitor
            :iterations="currentStep"
            :error="convError"
            :threshold="CONV_TOL"
            :converged="converged"
          />
        </div>

        <div style="display:flex;gap:20px;margin-bottom:14px;flex-wrap:wrap;">
          <div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:10px 16px;font-size:0.85rem;">
            <span style="color:var(--text-secondary);">Reserve ratio: </span>
            <span style="color:#26c6da;font-weight:700;">{{ (reserveRatio * 100).toFixed(0) }}%</span>
          </div>
          <div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:10px 16px;font-size:0.85rem;">
            <span style="color:var(--text-secondary);">Multiplier 1/rr: </span>
            <span style="color:#C15F3C;font-weight:700;">{{ multiplier.toFixed(2) }}×</span>
          </div>
          <div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:10px 16px;font-size:0.85rem;">
            <span style="color:var(--text-secondary);">Deposits so far: </span>
            <span style="color:#4caf50;font-weight:700;">{{ visibleRounds.reduce((s, r) => s + r.deposit, 0).toFixed(2) }}</span>
          </div>
        </div>

        <div class="viz-chart">
          <svg ref="multSvgRef" style="width:100%; height:auto;"></svg>
        </div>

        <div style="display:flex;gap:12px;margin-top:10px;font-size:0.8rem;color:var(--text-secondary);flex-wrap:wrap;">
          <span><span style="display:inline-block;width:14px;height:10px;background:#C15F3C;border-radius:2px;vertical-align:middle;margin-right:4px;"></span>New deposit created</span>
          <span><span style="display:inline-block;width:14px;height:10px;background:#26c6da;border-radius:2px;vertical-align:middle;margin-right:4px;opacity:0.7;"></span>Held as reserve</span>
        </div>
      </div>
    </div>

    <!-- Section 2: Friedman Rule -->
    <div class="viz-section">
      <h2>Friedman Rule: The Optimal Nominal Interest Rate</h2>
      <div class="prose">
        <p>
          Milton Friedman argued that the optimal nominal interest rate is zero (or equivalently,
          deflation at the real rate). Any positive nominal rate creates a wedge between the private
          cost of holding money (the opportunity cost i) and the social cost of producing it
          (essentially zero), generating a deadweight loss — the "shoe-leather cost."
        </p>
        <p>
          The welfare loss is approximately ½ × η × i², where η is the interest elasticity of
          money demand. The Friedman rule (i = 0) eliminates this deadweight triangle.
        </p>
      </div>
      <VizEquation label="Curve drawn below (stylized quadratic loss)" :latex="'\\begin{aligned} W(i) &= \\tfrac{1}{2}\\, \\eta\\, i^2 && \\text{shoe-leather loss; triangle and dot at } i = 4\\% \\\\ i &= r + \\pi = 0 \\iff \\pi = -r && \\text{Friedman rule (Fisher relation): green dot} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="moneyElasticity" :min="0.10" :max="2.00" :step="0.05" label="$\eta$ (money-demand elasticity)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\eta', name: 'Interest elasticity of money demand', eq: 'W(i) = \\tfrac{1}{2}\\eta\\, i^2',
            text: 'How strongly people economize on money when the interest rate rises. The loss $\\tfrac12 \\eta i^2$ grows with $\\eta$, so a larger $\\eta$ steepens the curve and enlarges the triangle at $i = 4\\%$; $i = 0$ is optimal for every $\\eta$.' },
        ]" />
        <div class="viz-chart">
          <svg ref="friedSvgRef" style="width:100%; height:auto;"></svg>
        </div>

        <div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px 18px;margin-top:12px;font-size:0.85rem;color:var(--text-secondary);line-height:1.6;">
          <strong style="color:var(--text-primary);">Fiscal Theory view (Cochrane §13.3):</strong> In classic
          doctrine, at i = 0 (or when money pays the same interest as bonds) money and bonds are perfect
          substitutes, MV = Py no longer determines P, so the Friedman optimum cannot be had. In the fiscal
          theory the price level is still pinned down by (B<sub>t</sub> + M<sub>t</sub>)/P<sub>t</sub> =
          E<sub>t</sub>Σβ<sup>j</sup>s<sub>t+j</sub>, so we can have the Friedman-optimal quantity of money
          and liquidity satiation.
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 13</h3>
      <EquationCard
        :latex="'\\frac{1}{rr} \\quad ; \\quad \\Delta D = \\frac{1}{rr} \\cdot \\Delta H'"
        description="Money multiplier: total deposit expansion from $1 of base money (H) equals 1/rr where rr is the reserve ratio."
        :highlighted="true"
        purpose="Quantifies the total inside money created from a given injection of base money through the banking system."
        intuition="Each dollar of base money deposited in a bank leads to a cascade of lending and re-depositing. The bank keeps a fraction rr as reserves and lends the rest, which becomes a new deposit elsewhere. The geometric series converges to 1/rr. Under fiscal theory, inside money creation does not threaten price stability because each new deposit is backed by a private loan — an asset that offsets the liability."
        notation="rr — required reserve ratio; Delta D — change in total deposits (inside money); Delta H — change in base money (outside money); 1/rr — money multiplier"
      />
      <EquationCard
        :latex="'W(i) = \\frac{1}{2} \\eta \\cdot i^2 + O(i^3)'"
        description="Welfare (shoe-leather) loss as a function of the nominal rate i. Minimized at i = 0 (Friedman Rule)."
        purpose="Measures the deadweight welfare loss from holding non-interest-bearing money at a positive nominal rate."
        intuition="A positive nominal interest rate creates a wedge between the private opportunity cost of holding money (the forgone interest i) and the social cost of producing it (essentially zero). This wedge generates a Harberger triangle of deadweight loss proportional to i squared. The Friedman rule eliminates this loss by setting i = 0, satiating the economy with liquidity."
        notation="W(i) — welfare (shoe-leather) cost; eta — interest elasticity of money demand; i — nominal interest rate; O(i^3) — higher-order terms"
      />
      <EquationCard
        :latex="'i^* = 0 \\iff \\pi^* = -r \\quad (\\text{deflation at real rate})'"
        description="Friedman Rule: set inflation equal to minus the real interest rate so nominal rate equals zero. Satiate economy with money."
        purpose="States the optimal monetary policy prescription that eliminates the opportunity cost of holding money."
        intuition="From the Fisher equation i = r + pi, setting i = 0 requires deflation at the real interest rate. This satiates the economy with liquidity — money and bonds become perfect substitutes. That breaks MV = Py price determination, but not the fiscal theory: (B + M)/P = E Σ β^j s still determines the price level, so the Friedman optimum is attainable (Cochrane §13.3)."
        notation="i* — optimal nominal interest rate; pi* — optimal inflation rate; r — real interest rate"
      />
    </div>

    <AppendixNotes :chapter="13" />
    <PracticeQuestions :chapter="13" />
    <EquationDrawer :chapter="13" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
