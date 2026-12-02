<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import VizEquation from '../components/VizEquation.vue'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import ParamHints from '../components/ParamHints.vue'

const ACCENT = getPartColor(19)

// ── Viz 1: MIU Money Demand & Seigniorage Laffer Curve ─────────────────────
const demandSvgRef  = ref<SVGSVGElement>()
const laffSvgRef    = ref<SVGSVGElement>()
const elasticity    = ref(0.5)   // money demand elasticity
const realRateM     = ref(0.02)  // real interest rate
type DemandForm = 'constElast' | 'cagan'
const demandForm    = ref<DemandForm>('constElast')
const FORM_LABEL: Record<DemandForm, string> = { constElast: 'Constant elasticity', cagan: 'Cagan' }

function moneyDemand(i: number, eps: number, form: DemandForm): number {
  // m(i) = money demand as function of nominal rate i
  if (i <= 0) return 10
  switch (form) {
    case 'constElast': return Math.pow(Math.max(i, 0.001), -eps)  // m = i^{-eps}
    case 'cagan':      return Math.exp(-eps * Math.max(i, 0.001))
  }
}

function drawDemand() {
  const el = demandSvgRef.value
  if (!el) return
  const W = el.clientWidth || 320
  const H = 300
  const m = { top: 20, right: 16, bottom: 48, left: 56 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const iRange = d3.range(0.005, 0.5, 0.005)
  const mVals  = iRange.map(i => ({ i, m: moneyDemand(i, elasticity.value, demandForm.value) }))
  const mClip  = mVals.map(d => ({ ...d, m: Math.min(d.m, 15) }))

  const xSc = d3.scaleLinear().domain([0, 0.5]).range([0, iW])
  const ySc = d3.scaleLinear().domain([0, Math.min(15, d3.max(mClip, d => d.m)! * 1.1)]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6).tickFormat(d3.format('.2f')))
  g.append('g').call(d3.axisLeft(ySc).ticks(5).tickFormat(ySc.tickFormat(5)))
  g.append('text').attr('x', iW / 2).attr('y', iH + 38)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Nominal rate i')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -44)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Money demand m(i)')

  g.append('path')
    .datum(mClip)
    .attr('d', d3.line<{ i: number; m: number }>().x(d => xSc(d.i)).y(d => ySc(d.m)))
    .attr('fill', 'none').attr('stroke', ACCENT).attr('stroke-width', 2.4)

  svg.append('text').attr('x', W / 2).attr('y', 14)
    .attr('text-anchor', 'middle').attr('font-size', 10.5).attr('font-weight', '600')
    .attr('fill', 'var(--text-primary)').text(`Money Demand — ${FORM_LABEL[demandForm.value]} (ε=${elasticity.value.toFixed(2)})`)
}

function drawLaffer() {
  const el = laffSvgRef.value
  if (!el) return
  const W = el.clientWidth || 320
  const H = 300
  const m = { top: 20, right: 16, bottom: 48, left: 56 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  // Seigniorage = mu / (1+mu) * m(mu + r)
  const muRange = d3.range(0.001, 1.0, 0.01)
  const r = realRateM.value
  const SEIG_CAP = 5
  const seignData = muRange.map(mu => {
    const nom  = mu + r
    const md   = moneyDemand(nom, elasticity.value, demandForm.value)
    const seig = (mu / (1 + mu)) * md
    return { mu, seig: Math.min(seig, SEIG_CAP), raw: seig }
  })
  // With m = i^{-ε}, ε > 1 and r ≈ 0, money demand explodes as i → 0, so revenue
  // is unbounded near μ = 0 and the "peak" is an artifact of the cap.
  const offScale = seignData.some(d => d.raw > SEIG_CAP)

  const peakIdx = seignData.reduce((best, d, i) => d.raw > seignData[best].raw ? i : best, 0)
  const peak    = seignData[peakIdx]
  const noInteriorPeak = peakIdx === seignData.length - 1

  const xSc = d3.scaleLinear().domain([0, 1]).range([0, iW])
  const ySc = d3.scaleLinear().domain([0, Math.max(0.1, d3.max(seignData, d => d.seig)! * 1.15)]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6).tickFormat(d3.format('.1f')))
  g.append('g').call(d3.axisLeft(ySc).ticks(5).tickFormat(ySc.tickFormat(5)))
  g.append('text').attr('x', iW / 2).attr('y', iH + 38)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Money growth μ')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -44)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Seigniorage (real, per unit output)')

  // Fill area under curve
  g.append('path')
    .datum(seignData)
    .attr('d', d3.area<{ mu: number; seig: number }>()
      .x(d => xSc(d.mu)).y0(iH).y1(d => ySc(d.seig)))
    .attr('fill', ACCENT).attr('opacity', 0.12)

  g.append('path')
    .datum(seignData)
    .attr('d', d3.line<{ mu: number; seig: number }>().x(d => xSc(d.mu)).y(d => ySc(d.seig)))
    .attr('fill', 'none').attr('stroke', ACCENT).attr('stroke-width', 2.4)

  // Peak marker (suppressed when revenue is off-scale: then there is no meaningful peak)
  if (offScale) {
    g.append('text').attr('x', iW).attr('y', 12)
      .attr('text-anchor', 'end').attr('font-size', 9.5).attr('fill', ACCENT)
      .text('revenue unbounded as μ + r → 0 (curve capped)')
  } else {
    const rightSide = xSc(peak.mu) > iW * 0.6
    g.append('circle').attr('cx', xSc(peak.mu)).attr('cy', ySc(peak.seig)).attr('r', 5)
      .attr('fill', 'var(--surface)').attr('stroke', ACCENT).attr('stroke-width', 2)
    g.append('text').attr('x', xSc(peak.mu) + (rightSide ? -8 : 8)).attr('y', ySc(peak.seig) - 8)
      .attr('font-size', 9.5).attr('fill', ACCENT)
      .attr('text-anchor', rightSide ? 'end' : 'start')
      .text(noInteriorPeak ? 'no interior peak on μ ≤ 1 (demand too inelastic)' : `peak μ* = ${peak.mu.toFixed(2)}`)
  }

  svg.append('text').attr('x', W / 2).attr('y', 14)
    .attr('text-anchor', 'middle').attr('font-size', 10.5).attr('font-weight', '600')
    .attr('fill', 'var(--text-primary)').text('Seigniorage Laffer Curve')
}

// ── Viz 2: Unpleasant Monetarist Arithmetic ─────────────────────────────────
const swSvgRef      = ref<SVGSVGElement>()
const initDeficit   = ref(0.03)
const moneyGrowth   = ref(0.05)
const seignElast    = ref(0.3)
const scenario      = ref<'A' | 'B'>('A')

function simulateSargentWallace(deficit: number, mu: number, eps: number, scen: 'A' | 'B') {
  const T = 40
  const r = 0.03

  const pi:     number[] = new Array(T).fill(0)
  const debt:   number[] = new Array(T).fill(0)
  const muPath: number[] = new Array(T).fill(mu)

  debt[0] = 0.5  // initial debt/GDP

  if (scen === 'A') {
    // Scenario A: accommodate — monetize deficit directly
    for (let t = 0; t < T; t++) {
      const seig = muPath[t] / (1 + muPath[t]) * Math.exp(-eps * (muPath[t] + r))
      pi[t] = muPath[t] // inflation ≈ money growth in steady state
      if (t > 0) {
        // Real (indexed) debt as in Sargent-Wallace (Cochrane §19.6): b_t = (1+r) b_{t-1} + d - seig.
        // Anticipated inflation does not erode real debt; inflation finances the deficit only via seigniorage.
        debt[t] = debt[t - 1] * (1 + r) + deficit - seig
        debt[t] = Math.max(0, debt[t])
        muPath[t] = mu  // constant money growth
      }
    }
  } else {
    // Scenario B: tight money today — debt builds up, eventually forces more money growth
    const switchT = Math.floor(T * 0.5)
    for (let t = 0; t < T; t++) {
      if (t < switchT) {
        muPath[t] = mu * 0.4  // tight money
        pi[t] = muPath[t]
      } else {
        // Eventually must monetize accumulated debt
        // Use last period's debt: debt[t] has not been computed yet at this point in the loop
        const excessDebt = Math.max(0, debt[t - 1] - 0.5)
        muPath[t] = mu * 0.4 + excessDebt * 0.8
        pi[t] = muPath[t]
      }
      if (t > 0) {
        const seig = muPath[t] / (1 + muPath[t]) * Math.exp(-eps * (muPath[t] + r))
        debt[t] = debt[t - 1] * (1 + r) + deficit - seig
        debt[t] = Math.max(0, Math.min(debt[t], 5))
      }
    }
  }
  return { pi, debt, muPath }
}

function drawSargentWallace() {
  const el = swSvgRef.value
  if (!el) return
  const W = el.clientWidth || 680
  const H = 340
  const m = { top: 24, right: 70, bottom: 44, left: 56 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const { pi, debt } = simulateSargentWallace(
    initDeficit.value, moneyGrowth.value, seignElast.value, scenario.value
  )
  const T = pi.length

  const xSc  = d3.scaleLinear().domain([0, T - 1]).range([0, iW])
  const piMax = Math.max(0.1, d3.max(pi)!)
  const ySc1  = d3.scaleLinear().domain([0, piMax * 1.2]).range([iH, 0])
  const ySc2  = d3.scaleLinear().domain([0, Math.max(1, d3.max(debt)! * 1.2)]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)

  if (scenario.value === 'B') {
    const switchT = Math.floor(T * 0.5)
    g.append('rect').attr('x', xSc(switchT)).attr('y', 0)
      .attr('width', iW - xSc(switchT)).attr('height', iH)
      .attr('fill', ACCENT).attr('opacity', 0.08)
    g.append('text').attr('x', xSc(switchT + (T - switchT) / 2)).attr('y', 12)
      .attr('text-anchor', 'middle').attr('font-size', 9).attr('fill', ACCENT)
      .text('Forced monetization')
  }

  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(8))
  g.append('g').call(d3.axisLeft(ySc1).ticks(5).tickFormat(ySc1.tickFormat(5, '%')))
  g.append('g').attr('transform', `translate(${iW},0)`)
    .call(d3.axisRight(ySc2).ticks(5).tickFormat(ySc2.tickFormat(5, '%')))
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -44)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', ACCENT).text('Inflation π')
  g.append('text').attr('transform', 'rotate(90)').attr('x', iH / 2).attr('y', -(iW + 52))
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', '#26c6da').text('Real debt / GDP')

  g.append('text').attr('x', iW / 2).attr('y', iH + 36)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Period t')

  const lineF = (arr: number[], sc: d3.ScaleLinear<number, number>) =>
    d3.line<number>().x((_, i) => xSc(i)).y(d => sc(d))(arr)!

  g.append('path').attr('d', lineF(pi, ySc1))
    .attr('fill', 'none').attr('stroke', ACCENT).attr('stroke-width', 2.2)
  g.append('path').attr('d', lineF(debt, ySc2))
    .attr('fill', 'none').attr('stroke', '#26c6da').attr('stroke-width', 2.2).attr('stroke-dasharray', '5,3')

  // Labels
  const leg = svg.append('g').attr('transform', `translate(${m.left + 8},${m.top + 4})`)
  leg.append('line').attr('x1', 0).attr('x2', 18).attr('y1', 4).attr('y2', 4).attr('stroke', ACCENT).attr('stroke-width', 2.2)
  leg.append('text').attr('x', 22).attr('y', 8).attr('font-size', 9.5).attr('fill', 'var(--text-secondary)').text('Inflation π (left)')
  leg.append('line').attr('x1', 0).attr('x2', 18).attr('y1', 18).attr('y2', 18)
    .attr('stroke', '#26c6da').attr('stroke-width', 2.2).attr('stroke-dasharray', '5,3')
  leg.append('text').attr('x', 22).attr('y', 22).attr('font-size', 9.5).attr('fill', 'var(--text-secondary)').text('Debt/GDP (right)')

  const title = scenario.value === 'A' ? 'Scenario A: Accommodate' : 'Scenario B: Fight Inflation → Higher Inflation Later'
  svg.append('text').attr('x', W / 2).attr('y', 16)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('font-weight', '700').attr('fill', 'var(--text-primary)')
    .text(title)
}

onMounted(() => { drawDemand(); drawLaffer(); drawSargentWallace() })
watch([elasticity, realRateM, demandForm], () => { drawDemand(); drawLaffer() })
watch([initDeficit, moneyGrowth, seignElast, scenario], drawSargentWallace)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 19</span>
      <h1 class="chapter-title">Monetarism</h1>
      <p class="chapter-subtitle">
        Money-in-utility demand, the seigniorage Laffer curve, and Sargent-Wallace's
        unpleasant monetarist arithmetic — tight money today can mean more inflation tomorrow.
      </p>
      <ChapterKeyIntuitions :items="[
        'Money-in-utility (MIU): households value real money balances directly — this generates a standard money demand curve with velocity endogenously determined by nominal rates.',
        'Seigniorage Laffer curve: revenue from money creation peaks at moderate inflation. Trying to finance too much spending via money printing puts the economy on the wrong side.',
        'Unpleasant monetarist arithmetic (Sargent-Wallace): tight money today means more bonds issued, which means more money printed later — future inflation can be higher, not lower.',
        'FTPL vs. monetarism: both imply fiscal backing matters, but FTPL makes it the primary determinant of the price level rather than a supporting constraint on monetary policy.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">MIU Money Demand & Seigniorage Laffer Curve</h2>
      <p class="prose">
        Left: money demand m(i) falls with the nominal interest rate. Right: steady-state seigniorage
        revenue μ/(1+μ)·m(r+μ), the inflation tax rate times its base. When money demand is elastic
        enough the curve has a peak, the Laffer limit of inflation finance (Cochrane §19.7):
        beyond it, faster money growth raises less real revenue. With the constant-elasticity form
        and ε ≤ 1 the base never shrinks fast enough, so there is no interior peak.
        Both curves are stylized functional forms for the book's interest-elastic money demand MV(i) = Py.
      </p>
      <VizEquation label="Model plotted below (stylized money demand)" :latex="'\\begin{aligned} m(i) &= i^{-\\varepsilon} \\;\\text{ or }\\; e^{-\\varepsilon i} && \\text{money demand } M/(Py)\\text{, cf. } MV(i) = Py \\text{ (19.41)} \\\\ i &= r + \\mu && \\text{Fisher, steady state } \\pi = \\mu \\\\ -s &= \\frac{\\mu}{1+\\mu}\\, m(r + \\mu) && \\text{seigniorage } (M_t - M_{t-1})/(P_t y) \\end{aligned}'" />
      <div class="viz-container-3col">
        <div class="viz-controls">
          <SliderControl v-model="elasticity" :min="0.1" :max="2.0" :step="0.05" label="$\varepsilon$ (money-demand elasticity)" />
          <SliderControl v-model="realRateM"  :min="0.0" :max="0.1" :step="0.005" label="$r$ (real interest rate)" />
          <div class="form-select">
            <label class="form-label">Functional form</label>
            <select v-model="demandForm" class="select-input">
              <option value="constElast">Constant elasticity (m = i^{-ε})</option>
              <option value="cagan">Cagan (m = e^{-εi})</option>
            </select>
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="demandSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <div class="viz-chart">
          <svg ref="laffSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
      <ParamHints :items="[
        { sym: '\\varepsilon', name: 'Money-demand elasticity', eq: 'm(i) = i^{-\\varepsilon} \\text{ or } e^{-\\varepsilon i}',
          text: 'How strongly real money holdings $m = M/(Py)$ fall as the nominal rate rises: the elasticity in the constant-elasticity form, the semi-elasticity in the Cagan form. Higher $\\varepsilon$ makes the demand curve steeper and moves the seigniorage peak to lower money growth $\\mu$. With the constant-elasticity form and $\\varepsilon \\le 1$ revenue rises all the way to $\\mu = 1$ (no interior peak).' },
        { sym: 'r', name: 'Real interest rate', eq: 'i = r + \\mu',
          text: 'Sets the nominal rate $i = r + \\mu$ at which money growth $\\mu$ is taxed. A higher $r$ lowers money demand at every $\\mu$, shrinking seigniorage; with $r$ near 0 and $\\varepsilon > 1$ (constant elasticity) revenue explodes as $\\mu \\to 0$ and the right panel is capped.' },
      ]" />
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Unpleasant Monetarist Arithmetic (Sargent-Wallace)</h2>
      <p class="prose">
        The paradox (Sargent and Wallace 1981; Cochrane §19.6): with real (indexed) debt and a deficit
        that is not reduced, tighter money today means more inflation tomorrow. Scenario A holds money
        growth at μ from the start; Scenario B runs tight money (0.4μ) for 20 periods while debt
        accumulates, then must monetize the extra debt, and inflation overshoots A's.
        The switch date and the monetization rule in B are stylized choices of this illustration.
      </p>
      <VizEquation label="Model simulated below (monetization rule stylized)" :latex="'\\begin{aligned} b_t &= (1+r)\\, b_{t-1} + d - T^{\\text{seig}}_t, \\;\\; b_0 = 0.5,\\; r = 3\\% && \\text{real debt flow, cf. (19.40)} \\\\ T^{\\text{seig}}_t &= \\frac{\\mu_t}{1+\\mu_t}\\, e^{-\\alpha\\,(\\mu_t + r)} && \\text{seigniorage, Cagan money demand} \\\\ \\pi_t &= \\mu_t && MV = Py\\text{ (19.39), steady state} \\\\ \\text{A: } \\mu_t &= \\mu && \\text{accommodate} \\\\ \\text{B: } \\mu_t &= \\begin{cases} 0.4\\,\\mu, & t < 20 \\\\ 0.4\\,\\mu + 0.8 \\max(0,\\, b_{t-1} - 0.5), & t \\ge 20 \\end{cases} && \\text{tight money, then forced monetization} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="initDeficit" :min="0.005" :max="0.10" :step="0.005" label="$d$ (primary deficit)" />
          <SliderControl v-model="moneyGrowth" :min="0.01"  :max="0.2"  :step="0.01"  label="$\mu$ (money growth)" />
          <SliderControl v-model="seignElast"  :min="0.0"   :max="1.0"  :step="0.05"  label="$\alpha$ (money-demand semi-elasticity)" />
          <div class="toggle-row">
            <button :class="['scenario-btn', scenario === 'A' ? 'active' : '']" @click="scenario = 'A'">Scenario A</button>
            <button :class="['scenario-btn', scenario === 'B' ? 'active' : '']" @click="scenario = 'B'">Scenario B</button>
          </div>
          <div class="info-box">
            <strong>A:</strong> Accommodate: money growth μ from the start; steady, moderate inflation.<br>
            <strong>B:</strong> Fight: 0.4μ for 20 periods, debt grows, then forced monetization pushes inflation above A's.<br>
            Debt is floored at 0 (and capped at 5 in B).
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="swSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
      <ParamHints :items="[
        { sym: 'd', name: 'Primary deficit', eq: 'b_t = (1+r)\\, b_{t-1} + d - T^{\\text{seig}}_t',
          text: 'Deficit per period ($d = -s$, share of GDP) that real (indexed) debt must finance at $r = 3\\%$. A larger $d$ makes debt pile up faster during B\'s tight-money phase, so the monetization that starts at $t = 20$ is bigger; with a small $d$ debt barely rises and B never overshoots.' },
        { sym: '\\mu', name: 'Money growth', eq: '\\pi_t = \\mu_t,\\;\\; \\mu_t = \\mu \\text{ (A)},\\; 0.4\\mu \\text{ (B, } t<20)',
          text: 'Money growth, and hence inflation, in Scenario A; Scenario B runs at $0.4\\mu$ until $t = 20$, then adds $0.8$ times the debt above $0.5$. Higher $\\mu$ raises seigniorage $T^{\\text{seig}}$, slowing debt growth, up to the Laffer peak.' },
        { sym: '\\alpha', name: 'Money-demand semi-elasticity', eq: 'T^{\\text{seig}}_t = \\frac{\\mu_t}{1+\\mu_t}\\, e^{-\\alpha(\\mu_t + r)}',
          text: 'How fast real money demand shrinks as the nominal rate $\\mu_t + r$ rises (Cagan form). Higher $\\alpha$ shrinks the base of the inflation tax, so printing raises less revenue and debt grows faster; at $\\alpha = 0$ demand is fixed and seigniorage is just $\\mu_t/(1+\\mu_t)$.' },
      ]" />
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'m(i) = i^{-\\varepsilon} \\quad \\text{(constant elasticity)}'"
        description="Money demand decreasing in the nominal interest rate (opportunity cost of holding money)."
        :highlighted="true"
        purpose="Specifies how real money balances respond to the nominal interest rate under the money-in-utility framework."
        intuition="Holding money provides liquidity services but forgoes the nominal interest rate on bonds. As the nominal rate rises, agents economize on money holdings. The elasticity epsilon governs how sensitive money demand is to interest rates. This functional form determines the shape of the seigniorage Laffer curve and whether there are one or two stationary inflation equilibria."
        notation="m(i) — real money demand; i — nominal interest rate (opportunity cost of money); epsilon — interest elasticity of money demand"
      />
      <EquationCard
        :latex="'T^{seig} = \\frac{\\mu}{1+\\mu} \\cdot m(\\mu + r)'"
        description="Seigniorage revenue as money growth times real money balances. Has a Laffer curve peak."
        purpose="Computes the government's inflation tax revenue as a function of money growth, revealing the seigniorage Laffer curve."
        intuition="Seigniorage is the inflation tax: the government prints money at rate mu, diluting existing real balances. But faster money growth raises the nominal rate (via Fisher equation), shrinking money demand m(mu+r). Revenue is the product of the tax rate and the tax base. Beyond the Laffer peak, further money growth reduces the base faster than it raises the rate, lowering total seigniorage."
        notation="T^{seig} — seigniorage (inflation tax) revenue; mu — money growth rate; r — real interest rate; m(.) — real money demand function"
      />
      <EquationCard
        :latex="'b_{t+1} = (1+r)\\,b_t + d_t - T^{seig}_t'"
        description="Government budget constraint for real (indexed) debt: debt grows unless covered by primary surpluses or seigniorage. Iterated forward, it is the Sargent-Wallace valuation equation (19.40) below."
        purpose="Describes the evolution of government debt as a function of interest costs, primary deficits, and seigniorage revenue."
        intuition="Real (indexed) government debt, as in Sargent-Wallace, grows at the real interest rate r. It grows with the primary deficit d_t and is reduced by seigniorage from money creation. If the primary deficit plus interest exceeds seigniorage, debt accumulates, eventually forcing either fiscal adjustment or higher money growth. This is the accounting identity that drives the Sargent-Wallace unpleasant arithmetic."
        notation="b_{t+1} — next-period real (indexed) government debt; r — real interest rate; b_t — current debt; d_t — primary deficit (= -s_t); T^{seig}_t — seigniorage revenue"
      />
      <EquationCard
        :latex="'b_{t-1} = \\sum_{j=0}^{\\infty} E_t \\left[ \\beta^j \\left( s_{t+j} + \\frac{M_{t+j} - M_{t+j-1}}{P_{t+j}} \\right) \\right]'"
        tag="19.40"
        description="Sargent-Wallace in Cochrane's notation: real (indexed) debt equals the present value of primary surpluses plus seigniorage."
        purpose="The government debt valuation equation of unpleasant monetarist arithmetic, with real debt on the left-hand side."
        intuition="Because the debt is real, the price level cannot revalue it. If surpluses do not change, the present value of seigniorage is fixed: less money creation today must be made up by more money creation later. That is the arithmetic behind Scenario B above. Fiscal theory replaces b with nominal debt over the price level, B/P, so a fall in surpluses can raise P even with no seigniorage at all."
        notation="b_{t-1} — real (indexed) government debt; s_{t+j} — real primary surplus; (M_{t+j} - M_{t+j-1})/P_{t+j} — real seigniorage; beta — discount factor"
      />
      <EquationCard
        :latex="'\\mu^*_t \\uparrow \\Longleftrightarrow B_t \\text{ unsustainable under low } \\mu'"
        description="Sargent-Wallace: fiscal pressure eventually forces money growth higher, even if CB resists today."
        purpose="Summarizes the core Sargent-Wallace unpleasant monetarist arithmetic result: tight money today can mean more inflation tomorrow."
        intuition="If the central bank keeps money growth low while the fiscal authority runs persistent deficits, debt accumulates at the real interest rate. Eventually debt becomes unsustainable, forcing the central bank to monetize. The longer tight money is maintained, the larger the accumulated debt and the greater the eventual monetization required. Paradoxically, fighting inflation today produces worse inflation later."
        notation="mu^*_t — required money growth rate for debt sustainability; B_t — government debt; mu — current money growth rate"
      />
    </section>

    <AppendixNotes :chapter="19" />
    <PracticeQuestions :chapter="19" />
    <EquationDrawer :chapter="19" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-container { display: grid; grid-template-columns: 260px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-container-3col { display: grid; grid-template-columns: 220px 1fr 1fr; gap: 16px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 4px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.form-select { margin-top: 10px; }
.form-label { font-size: 0.85rem; font-weight: 600; color: var(--text-primary); display: block; margin-bottom: 4px; }
.select-input { width: 100%; padding: 6px 8px; border: 1px solid var(--border); border-radius: 5px; background: var(--surface); color: var(--text-primary); font-size: 0.82rem; cursor: pointer; }
.toggle-row { display: flex; gap: 8px; margin-top: 14px; }
.scenario-btn { flex: 1; padding: 7px 0; border: 1px solid var(--border); border-radius: 6px; background: var(--surface); color: var(--text-secondary); font-size: 0.85rem; font-weight: 600; cursor: pointer; }
.scenario-btn.active { background: v-bind(ACCENT); color: #fff; border-color: v-bind(ACCENT); }
.info-box { background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 10px 12px; margin-top: 8px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.55; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.65; margin: 0 0 8px; }
/* The app sidebar takes ~300px, so the content column is much narrower than the viewport:
   stack controls above the charts well before the viewport itself gets small. */
@media (max-width: 1100px) { .viz-container-3col { grid-template-columns: 1fr 1fr; } .viz-container-3col > .viz-controls { grid-column: 1 / -1; } }
@media (max-width: 900px) { .viz-container-3col { grid-template-columns: 1fr; } .viz-container { grid-template-columns: 1fr; } }
</style>
