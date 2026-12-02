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

const ACCENT = getPartColor(24)

// ── Viz 1: VAR Surplus/Debt/Inflation Dashboard ──────────────────────────────
const varSvgRef   = ref<SVGSVGElement>()
const varLags     = ref(4)
const idScheme    = ref<'cholesky' | 'sign'>('cholesky')

// Synthetic VAR impulse responses: surplus shock → debt, inflation, and feedback
function computeVARirf(lags: number, scheme: string) {
  const H = 20
  // Impulse: positive 1% surplus shock
  const surplus: { irf: number[]; lo: number[]; hi: number[] } = { irf: [], lo: [], hi: [] }
  const debt:    { irf: number[]; lo: number[]; hi: number[] } = { irf: [], lo: [], hi: [] }
  const infl:    { irf: number[]; lo: number[]; hi: number[] } = { irf: [], lo: [], hi: [] }

  const signFactor = scheme === 'sign' ? 0.85 : 1.0
  const widthFactor = lags > 4 ? 1.4 : 1.0

  for (let h = 0; h < H; h++) {
    const w = Math.exp(-h * 0.3 * (1 + 0.1 * lags)) * signFactor
    const band = 0.004 * (1 + h * 0.08) * widthFactor

    surplus.irf.push(0.01 * w)
    surplus.lo.push(0.01 * w - band)
    surplus.hi.push(0.01 * w + band)

    debt.irf.push(-0.025 * w * (1 - Math.exp(-h * 0.15)))
    debt.lo.push(-0.025 * w * (1 - Math.exp(-h * 0.15)) - band * 2)
    debt.hi.push(-0.025 * w * (1 - Math.exp(-h * 0.15)) + band * 2)

    // Inflation: negative on impact (higher surplus → lower inflation under FTPL)
    const inflBase = -0.012 * Math.exp(-h * 0.22) * signFactor
    infl.irf.push(inflBase)
    infl.lo.push(inflBase - band * 1.5)
    infl.hi.push(inflBase + band * 1.5)
  }

  return { surplus, debt, infl }
}

function drawVAR() {
  const el = varSvgRef.value
  if (!el) return
  const W = el.clientWidth || 740
  const H = 360
  const nCols = 3
  const pW = W / nCols
  // top margin leaves a separate row for the header so it does not collide with panel titles
  const m  = { top: 48, right: 10, bottom: 36, left: 50 }
  const pH = H

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const { surplus, debt, infl } = computeVARirf(varLags.value, idScheme.value)
  const panels = [
    { label: 'Surplus response', data: surplus, color: '#26c6da' },
    { label: 'Debt response', data: debt, color: '#ab47bc' },
    { label: 'Inflation response', data: infl, color: ACCENT },
  ]

  const H2 = pH - m.top - m.bottom

  panels.forEach((panel, idx) => {
    const ox = idx * pW + m.left
    const oy = m.top
    const iW = pW - m.left - m.right

    const g = svg.append('g').attr('transform', `translate(${ox},${oy})`)

    const all  = [...panel.data.lo, ...panel.data.hi]
    const yExt = d3.extent(all) as [number, number]
    const pad  = Math.max(Math.abs(yExt[1] - yExt[0]) * 0.15, 0.003)

    const xSc = d3.scaleLinear().domain([0, panel.data.irf.length - 1]).range([0, iW])
    const ySc = d3.scaleLinear().domain([yExt[0] - pad, yExt[1] + pad]).range([H2, 0])

    g.append('g').attr('transform', `translate(0,${H2})`).call(d3.axisBottom(xSc).ticks(5).tickSize(3))
    g.append('g').call(d3.axisLeft(ySc).ticks(4).tickFormat(ySc.tickFormat(4, '%')))
    g.append('text').attr('x', iW / 2).attr('y', H2 + 28)
      .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('Horizon h')

    g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc(0)).attr('y2', ySc(0))
      .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

    // Confidence band
    const area = d3.area<number>()
      .x((_, i) => xSc(i)).y0((_, i) => ySc(panel.data.lo[i])).y1((_, i) => ySc(panel.data.hi[i]))
    g.append('path').datum(panel.data.irf)
      .attr('d', area).attr('fill', panel.color).attr('opacity', 0.18)

    // IRF line
    g.append('path').datum(panel.data.irf)
      .attr('d', d3.line<number>().x((_, i) => xSc(i)).y(d => ySc(d)))
      .attr('fill', 'none').attr('stroke', panel.color).attr('stroke-width', 2.2)

    g.append('text').attr('x', iW / 2).attr('y', -10)
      .attr('text-anchor', 'middle').attr('font-size', 10.5).attr('font-weight', '600')
      .attr('fill', 'var(--text-primary)').text(panel.label)
  })

  // Header
  const schemeLabel = idScheme.value === 'cholesky' ? 'Cholesky identification' : 'Sign restrictions'
  svg.append('text').attr('x', W / 2).attr('y', 16)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)')
    .text(`Stylized VAR(${varLags.value}), ${schemeLabel} — response to +1% surplus shock`)
}

// ── Viz 2: Exchange Rate Fiscal Model ──────────────────────────────────────
const fxSvgRef     = ref<SVGSVGElement>()
const samplePeriod = ref(1)  // 0=full, 1=post-2000, 2=post-2010

interface FXPoint { country: string; surplus: number; fx: number; region: 'advanced' | 'emerging' }

function generateFXData(period: number, seed = 42): FXPoint[] {
  let rng = seed
  function rand() { rng = (rng * 1664525 + 1013904223) & 0xffffffff; return ((rng >>> 0) / 0xffffffff) * 2 - 1 }

  const countries = [
    { c: 'US', r: 'advanced' as const },   { c: 'DE', r: 'advanced' as const },
    { c: 'JP', r: 'advanced' as const },   { c: 'GB', r: 'advanced' as const },
    { c: 'CA', r: 'advanced' as const },   { c: 'FR', r: 'advanced' as const },
    { c: 'IT', r: 'advanced' as const },   { c: 'ES', r: 'advanced' as const },
    { c: 'BR', r: 'emerging' as const },   { c: 'MX', r: 'emerging' as const },
    { c: 'IN', r: 'emerging' as const },   { c: 'ZA', r: 'emerging' as const },
    { c: 'TR', r: 'emerging' as const },   { c: 'AR', r: 'emerging' as const },
    { c: 'PL', r: 'emerging' as const },   { c: 'KR', r: 'advanced' as const },
    { c: 'AU', r: 'advanced' as const },   { c: 'NZ', r: 'advanced' as const },
    { c: 'SE', r: 'advanced' as const },   { c: 'NO', r: 'advanced' as const },
  ]

  // True slope: fiscal surplus news → appreciates exchange rate (FTPL cross-country)
  const slope = period === 2 ? 1.8 : period === 1 ? 1.4 : 1.1
  const noise  = period === 2 ? 0.008 : period === 1 ? 0.012 : 0.018

  return countries.map(({ c, r }) => {
    const surplus = (rand() * 0.04 + (r === 'advanced' ? 0.005 : -0.01))
    const fx = slope * surplus + rand() * noise
    return { country: c, surplus, fx, region: r }
  })
}

function drawFX() {
  const el = fxSvgRef.value
  if (!el) return
  const W = el.clientWidth || 520
  const H = 380
  const m = { top: 30, right: 30, bottom: 52, left: 60 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const data = generateFXData(samplePeriod.value)

  const xExt = d3.extent(data, d => d.surplus) as [number, number]
  const yExt = d3.extent(data, d => d.fx) as [number, number]
  const xPad = (xExt[1] - xExt[0]) * 0.12
  const yPad = (yExt[1] - yExt[0]) * 0.12

  const xSc = d3.scaleLinear().domain([xExt[0] - xPad, xExt[1] + xPad]).range([0, iW])
  const ySc = d3.scaleLinear().domain([yExt[0] - yPad, yExt[1] + yPad]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6).tickFormat(d3.format('.1%')))
  g.append('g').call(d3.axisLeft(ySc).ticks(6).tickFormat(ySc.tickFormat(6, '%')))
  g.append('text').attr('x', iW / 2).attr('y', iH + 40)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Fiscal Surplus News (%GDP)')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -48)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Currency appreciation (%)')
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc(0)).attr('y2', ySc(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')
  g.append('line').attr('x1', xSc(0)).attr('x2', xSc(0)).attr('y1', 0).attr('y2', iH)
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

  // Scatter
  g.selectAll('circle').data(data).join('circle')
    .attr('cx', d => xSc(d.surplus)).attr('cy', d => ySc(d.fx)).attr('r', 5)
    .attr('fill', d => d.region === 'advanced' ? ACCENT : '#26c6da').attr('opacity', 0.75)
  g.selectAll('text.label').data(data).join('text')
    .attr('class', 'label').attr('x', d => xSc(d.surplus) + 6).attr('y', d => ySc(d.fx) + 4)
    .attr('font-size', 8.5).attr('fill', 'var(--text-tertiary)').text(d => d.country)

  // OLS regression + confidence band
  const xm = d3.mean(data, d => d.surplus)!
  const ym = d3.mean(data, d => d.fx)!
  const slope = d3.sum(data.map(d => (d.surplus - xm) * (d.fx - ym))) /
                d3.sum(data.map(d => (d.surplus - xm) ** 2))
  const inter = ym - slope * xm

  const xMin = xExt[0] - xPad
  const xMax = xExt[1] + xPad
  // ±1 standard-error band of the fitted mean: s·sqrt(1/n + (x − x̄)²/Sxx)
  const n    = data.length
  const sxx  = d3.sum(data.map(d => (d.surplus - xm) ** 2))
  const sRes = Math.sqrt(d3.sum(data.map(d => (d.fx - inter - slope * d.surplus) ** 2)) / (n - 2))
  const seAt = (x: number) => sRes * Math.sqrt(1 / n + (x - xm) ** 2 / sxx)
  const bandData = d3.range(xMin, xMax + 1e-12, (xMax - xMin) / 40).map(x => ({ x, yHat: inter + slope * x }))
  g.append('path').datum(bandData).attr('d',
    d3.area<{ x: number; yHat: number }>()
      .x(d => xSc(d.x)).y0(d => ySc(d.yHat - seAt(d.x))).y1(d => ySc(d.yHat + seAt(d.x))))
    .attr('fill', ACCENT).attr('opacity', 0.12)

  g.append('line')
    .attr('x1', xSc(xMin)).attr('y1', ySc(inter + slope * xMin))
    .attr('x2', xSc(xMax)).attr('y2', ySc(inter + slope * xMax))
    .attr('stroke', ACCENT).attr('stroke-width', 2)

  const sampleLabels = ['Full sample', 'Post-2000', 'Post-2010']
  svg.append('text').attr('x', W / 2).attr('y', 20)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('font-weight', '700').attr('fill', 'var(--text-primary)')
    .text(`Fiscal Fundamentals → Exchange Rates (${sampleLabels[samplePeriod.value]})`)
  svg.append('text').attr('x', W / 2).attr('y', H - 6)
    .attr('text-anchor', 'middle').attr('font-size', 9.5).attr('fill', ACCENT)
    .text(`OLS slope = ${slope.toFixed(2)} (synthetic data, assumed slope ${samplePeriod.value === 2 ? '1.8' : samplePeriod.value === 1 ? '1.4' : '1.1'})`)

  // Legend
  const leg = g.append('g').attr('transform', 'translate(4,4)')
  leg.append('circle').attr('cx', 5).attr('cy', 5).attr('r', 4).attr('fill', ACCENT).attr('opacity', 0.75)
  leg.append('text').attr('x', 12).attr('y', 9).attr('font-size', 9).attr('fill', 'var(--text-secondary)').text('Advanced')
  leg.append('circle').attr('cx', 80).attr('cy', 5).attr('r', 4).attr('fill', '#26c6da').attr('opacity', 0.75)
  leg.append('text').attr('x', 87).attr('y', 9).attr('font-size', 9).attr('fill', 'var(--text-secondary)').text('Emerging')
}

onMounted(() => { drawVAR(); drawFX() })
watch([varLags, idScheme], drawVAR)
watch([samplePeriod], drawFX)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 24</span>
      <h1 class="chapter-title">Tests, Models, Applications</h1>
      <p class="chapter-subtitle">
        VAR evidence on surplus-debt-inflation dynamics, and fiscal fundamentals
        as a driver of exchange rate movements across countries.
      </p>
      <ChapterKeyIntuitions :items="[
        'VAR evidence on surplus-debt-inflation comovement is broadly consistent with FTPL but hard to distinguish from Ricardian alternatives — identification is the core challenge.',
        'Model building: most fiscal-theory work estimates DSGE models with switching regimes, tying policy rules to equilibrium selection (θ = φ, α = γ). Cochrane argues this forces active-fiscal regimes to fit badly; writing policy as (24.1)-(24.2) lets fiscal theory describe the whole sample.',
        'Exchange rates: under PPP the exchange rate is the ratio of two price levels, so it reflects relative fiscal backing; exchange rates are better measured and less sticky than price indices, a natural place to apply the theory (§24.3).',
        'Beyond formal tests: observational equivalence means regime tests rest on identifying assumptions; episodes, institutions and the plausibility of each story (e.g. the zero bound, COVID) carry much of the evidence.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">VAR Surplus Test Dashboard</h2>
      <p class="prose">
        Stylized impulse responses of a three-variable VAR (surplus, debt, inflation): the shapes
        are generated in the code to illustrate the FTPL predictions, not estimated from data.
        A positive surplus shock should reduce debt and lower inflation under FTPL.
        Bands widen above four lags. The Cholesky / sign-restriction toggle only rescales all three
        responses by 0.85 here. As Cochrane stresses (§24.1, §22.3), surplus
        innovations that lower debt and inflation are consistent with both active- and passive-fiscal
        readings, so such a VAR cannot by itself test the fiscal theory.
      </p>
      <VizEquation label="VAR being mimicked, and the stylized responses actually plotted" :latex="'\\begin{aligned} \\mathbf{x}_t &= A_1 \\mathbf{x}_{t-1} + \\cdots + A_p \\mathbf{x}_{t-p} + \\boldsymbol{\\varepsilon}_t, \\quad \\mathbf{x}_t = (s_t,\\, b_t,\\, \\pi_t)^{\\prime} && \\text{VAR}(p)\\text{ (not estimated here)} \\\\ w_h &= c\\, e^{-0.3(1 + 0.1 p)\\, h}, \\quad c = 1 \\text{ (Cholesky)},\\; 0.85 \\text{ (sign)} && \\text{stylized decay} \\\\ s_h &= 1\\%\\, w_h, \\quad b_h = -2.5\\%\\, w_h\\,(1 - e^{-0.15 h}) && \\text{responses to a +1\\% surplus shock} \\\\ \\pi_h &= -1.2\\%\\, c\\, e^{-0.22 h} && \\text{(inflation response ignores } p) \\\\ \\text{band}_h &= \\pm 0.4\\%\\,(1 + 0.08 h)\\,k\\,(1.4 \\text{ if } p > 4), \\;\\; k = 1,\\ 2,\\ 1.5 && \\text{illustrative bands for } s,\\ b,\\ \\pi \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="varLags" :min="1" :max="8" :step="1" label="$p$ (VAR lag length, stylized)" />
          <div class="id-toggle">
            <label class="form-label">Identification</label>
            <div class="id-btns">
              <button :class="['id-btn', idScheme === 'cholesky' ? 'active' : '']" @click="idScheme = 'cholesky'">Cholesky</button>
              <button :class="['id-btn', idScheme === 'sign' ? 'active' : '']" @click="idScheme = 'sign'">Sign restrictions</button>
            </div>
          </div>
          <div class="info-box">
            Shaded bands: illustrative, not estimated; they widen with the horizon and by 40% above four lags.
            The identification toggle stands in for Cholesky versus sign restrictions; here it only scales the responses.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="varSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
      <ParamHints :items="[
        { sym: 'p', name: 'VAR lag length (stylized index)', eq: 'w_h = c\\, e^{-0.3(1 + 0.1 p)\\, h}',
          text: 'Nominally the number of lags in the VAR; nothing is estimated. In this stylized dashboard a larger $p$ makes the surplus and debt responses die out faster, and above $p = 4$ the bands widen by 40%, mimicking the cost of estimating more parameters. The inflation response does not depend on $p$.' },
      ]" />
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Exchange Rate Fiscal Model</h2>
      <p class="prose">
        Cross-country scatter of fiscal surplus news vs. exchange rate changes. Under the
        fiscal theory, countries with unexpectedly better fiscal positions should see their
        currencies appreciate (higher present value of surpluses → higher real value of
        government liabilities). Regression line with confidence band shown.
      </p>
      <VizEquation label="Fiscal exchange rate, and the synthetic data plotted" :latex="'\\begin{aligned} \\mathcal{E}_t &= \\dfrac{P_t}{P_t^*} = \\dfrac{B_{t-1}}{B_{t-1}^*} \\cdot \\dfrac{\\mathbb{E}_t \\sum \\beta^{*j} s_{t+j}^*}{\\mathbb{E}_t \\sum \\beta^j s_{t+j}} && \\text{PPP + two valuation equations (home currency per foreign)} \\\\ \\Delta e_i &= b\\, n_i + u_i, \\quad b = 1.1,\\ 1.4,\\ 1.8 \\text{ (full, post-2000, post-2010)} && \\text{synthetic: slope and noise assumed, 20 countries} \\\\ \\Delta e_i &= \\hat a + \\hat b\\, n_i \\pm \\text{SE} && \\text{OLS line and }\\pm 1\\text{ SE band of the fitted mean} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <div class="form-label">Sample period</div>
          <div class="period-btns">
            <button :class="['period-btn', samplePeriod === 0 ? 'active' : '']" @click="samplePeriod = 0">Full</button>
            <button :class="['period-btn', samplePeriod === 1 ? 'active' : '']" @click="samplePeriod = 1">Post-2000</button>
            <button :class="['period-btn', samplePeriod === 2 ? 'active' : '']" @click="samplePeriod = 2">Post-2010</button>
          </div>
          <div class="info-box" style="margin-top:12px;">
            Purple: advanced economies. Cyan: emerging markets.
            Regression line and ±1 SE band of the fitted line, computed from the plotted points.
            Synthetic illustration: the surplus news n<sub>i</sub>, the slope and the noise for each sample period are assumed in the code, not data.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="fxSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'i_t = \\theta\\, \\pi_t^* + \\phi\\,(\\pi_t - \\pi_t^*) + u_{i,t}'"
        tag="24.1"
        description="Cochrane's generalized monetary policy description: theta is the on-equilibrium response of the rate to inflation, phi the off-equilibrium equilibrium-selection response."
        purpose="Separates monetary policy as observed in equilibrium (theta) from equilibrium-selection policy (phi), so that the whole sample can be described with fiscal theory."
        intuition="Estimated models in this literature typically tie the two together (theta = phi), so that measuring the rule's response to inflation measures the regime. Cochrane argues that is an identifying restriction, not a fact: theta is measurable, phi is not, and only phi decides the regime."
        notation="i_t — nominal rate; theta — on-equilibrium response to inflation; pi*_t — equilibrium inflation; phi — off-equilibrium response; u_{i,t} — monetary disturbance"
      />
      <EquationCard
        :latex="'\\tilde s_{t+1} = \\alpha\\, v_t^* + \\gamma\\,(v_t - v_t^*) + u_{s,t+1}'"
        tag="24.2"
        description="Generalized surplus description: alpha is the observable response of surpluses to the value of debt, gamma the off-equilibrium (regime) response."
        purpose="Lets an active-fiscal regime (gamma = 0) still have surpluses that repay debt (alpha > 0), the s-shaped surplus response the data need."
        intuition="Regime-switching DSGE models usually impose alpha = gamma, so an active-fiscal regime can never repay debt and must fit the data badly. Allowing alpha > 0 with gamma = 0 lets fiscal theory fit the whole sample, at the price of giving up tests of regimes from equilibrium time series: a feature, not a bug, in Cochrane's view."
        notation="tilde s_{t+1} — scaled primary surplus; alpha — on-equilibrium response to the value of debt; v*_t — equilibrium value of debt; gamma — off-equilibrium response; u_{s,t+1} — fiscal disturbance"
      />
      <EquationCard
        :latex="'\\begin{pmatrix} s_t \\\\ b_t \\\\ \\pi_t \\end{pmatrix} = A_1 \\begin{pmatrix} s_{t-1} \\\\ b_{t-1} \\\\ \\pi_{t-1} \\end{pmatrix} + \\cdots + \\varepsilon_t'"
        description="VAR(p) system for surplus, debt, and inflation. Impulse responses reveal dynamic fiscal-inflation linkages."
        :highlighted="true"
        purpose="Specifies the VAR system used to empirically test FTPL predictions about surplus-debt-inflation dynamics."
        intuition="By estimating a vector autoregression with surplus, debt, and inflation, we can trace out how a fiscal shock propagates through the economy. Under FTPL, a positive surplus shock should lower inflation (higher present value of surpluses raises the real value of debt, requiring deflation). The VAR coefficients in A_1 capture the persistence and cross-variable feedback that the valuation equation implies."
        notation="s_t — primary surplus-to-GDP; b_t — debt-to-GDP; pi_t — inflation rate; A_1 — VAR coefficient matrix at lag 1; varepsilon_t — vector of structural shocks"
      />
      <EquationCard
        :latex="'\\Delta e_t = a + b\\, \\Delta \\mathbb{E}_t\\!\\left[\\sum_{j=0}^\\infty \\beta^j s_{t+j}\\right] + u_t'"
        description="Exchange rate fiscal model: exchange rate change regressed on revision to expected surplus present value."
        purpose="Tests the FTPL prediction that exchange rates reflect revisions in expected fiscal fundamentals across countries."
        intuition="In an open economy, the exchange rate reflects the relative real value of two governments' liabilities. When a country receives good fiscal news — an upward revision in the present value of future surpluses — its currency should appreciate because the real backing of its debt has increased. This regression tests whether cross-country exchange rate movements line up with fiscal surplus innovations."
        notation="Delta e_t — exchange rate change (appreciation positive); a, b — regression intercept and slope; Delta E_t — revision in expectations (news); s_{t+j} — future primary surpluses; beta — discount factor; u_t — residual"
      />
      <EquationCard
        :latex="'\\hat{b}_{OLS} > 0 \\Rightarrow \\text{Fiscal surpluses appreciate the currency}'"
        description="FTPL exchange rate prediction: better fiscal position → higher real value of government debt → currency appreciation."
        purpose="Summarizes the key empirical prediction of the open-economy fiscal theory for exchange rates."
        intuition="If FTPL is correct, countries with unexpectedly higher surpluses should see their currencies strengthen. A positive OLS slope b confirms this channel: fiscal fundamentals drive exchange rates, not just interest rate differentials or monetary policy. In the synthetic data above, the assumed slope is larger in later samples; that is an assumption of the illustration, not a finding."
        notation="b_hat_OLS — estimated regression coefficient of exchange rate on surplus news; > 0 — fiscal improvement appreciates the currency"
      />
    </section>

    <AppendixNotes :chapter="24" />
    <PracticeQuestions :chapter="24" />
    <EquationDrawer :chapter="24" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-container { display: grid; grid-template-columns: 240px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 6px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.form-label { font-size: 0.85rem; font-weight: 600; color: var(--text-primary); margin-bottom: 6px; display: block; }
.id-toggle { margin-top: 10px; }
.id-btns, .period-btns { display: flex; gap: 6px; flex-wrap: wrap; }
.id-btn, .period-btn { flex: 1; padding: 6px 4px; border: 1px solid var(--border); border-radius: 5px; background: var(--surface); color: var(--text-secondary); font-size: 0.8rem; font-weight: 600; cursor: pointer; white-space: nowrap; }
.id-btn.active, .period-btn.active { background: v-bind(ACCENT); color: #fff; border-color: v-bind(ACCENT); }
.info-box { background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 10px 12px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.55; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.65; margin: 0 0 8px; }
/* content column is ~300px narrower than the viewport (sidebar) */
@media (max-width: 900px) { .viz-container { grid-template-columns: 1fr; } }
</style>
