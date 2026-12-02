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

const ACCENT = getPartColor(22)

// ── Viz 1: Active/Passive Regime Toggle ─────────────────────────────────────
const irfSvgRef = ref<SVGSVGElement>()
const regime    = ref<'AF' | 'PF'>('AF')  // Active Fiscal or Passive Fiscal

// Same underlying IRF data — interpreted differently under each regime
function computeIRF() {
  const T = 20
  const pi:   number[] = new Array(T).fill(0)
  const surp: number[] = new Array(T).fill(0)
  const debt: number[] = new Array(T).fill(0)
  const nom:  number[] = new Array(T).fill(0)

  // Base IRF: a deficit shock. Surpluses fall on impact, then turn positive (s-shaped),
  // so the extra debt is eventually repaid: debt accumulates from the flow constraint
  // b_t = (1+r) b_{t-1} - s_{t-1}. (A permanent debt rise with never-positive surpluses
  // would violate the valuation equation / transversality in either regime.)
  const r = 0.01
  for (let t = 0; t < T; t++) {
    const decay = Math.exp(-t * 0.25)
    pi[t]   = 0.015 * decay
    surp[t] = -0.01 * Math.exp(-0.3 * t) + 0.005 * (1 - Math.exp(-0.3 * t)) * Math.exp(-0.07 * t)
    debt[t] = t === 0 ? 0 : (1 + r) * debt[t - 1] - surp[t - 1]
    nom[t]  = 0.008 * decay
  }
  return { pi, surp, debt, nom }
}

function drawIRF() {
  const el = irfSvgRef.value
  if (!el) return
  const W = el.clientWidth || 740
  const H = 440
  const nRows = 2, nCols = 2
  // Layout: 44px header, two rows of panels, 18px footer. Within each row slot the panel title
  // sits at the top and the caption under the x-axis, so row-2 titles no longer collide with
  // row-1 captions.
  const headerH = 44, footerH = 18
  const pH = (H - headerH - footerH) / nRows
  const pW = W / nCols
  const m  = { top: 20, right: 10, bottom: 34, left: 46 }

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const { pi, surp, debt, nom } = computeIRF()

  const panels = [
    { label: 'Inflation π', data: pi },
    { label: 'Primary Surplus s', data: surp },
    { label: 'Debt b', data: debt },
    { label: 'Nominal Rate i', data: nom },
  ]

  const isAF = regime.value === 'AF'
  const colorAF = ACCENT
  const colorPF = '#26c6da'
  const mainColor = isAF ? colorAF : colorPF

  const captions = {
    AF: ['Fiscal shock → inflation', 'Surplus falls, then recovers', 'Debt temporarily rises', 'CB accommodates: rate follows'],
    PF: ['CB lets its target π* rise', 'Fiscal adjusts passively', 'Debt rises, then is repaid', 'Rate = i*; φ > 1 acts only off-path'],
  }

  const T = pi.length

  panels.forEach((panel, idx) => {
    const col = idx % nCols
    const row = Math.floor(idx / nCols)
    const ox = col * pW + m.left
    const oy = headerH + row * pH + m.top
    const iW = pW - m.left - m.right
    const iH = pH - m.top - m.bottom

    const g = svg.append('g').attr('transform', `translate(${ox},${oy})`)

    const yExt = d3.extent(panel.data) as [number, number]
    const pad  = Math.max(Math.abs(yExt[1] - yExt[0]) * 0.2, 0.003)
    const xSc  = d3.scaleLinear().domain([0, T - 1]).range([0, iW])
    const ySc  = d3.scaleLinear().domain([yExt[0] - pad, yExt[1] + pad]).range([iH, 0])

    g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(5).tickSize(3))
    g.append('g').call(d3.axisLeft(ySc).ticks(4).tickFormat(ySc.tickFormat(4)))
    g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc(0)).attr('y2', ySc(0))
      .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

    g.append('path').datum(panel.data)
      .attr('d', d3.line<number>().x((_, i) => xSc(i)).y(d => ySc(d)))
      .attr('fill', 'none').attr('stroke', mainColor).attr('stroke-width', 2.2)

    g.append('text').attr('x', iW / 2).attr('y', -8)
      .attr('text-anchor', 'middle').attr('font-size', 10.5).attr('font-weight', '600')
      .attr('fill', 'var(--text-primary)').text(panel.label)

    // Caption changes by regime
    const cap = isAF ? captions.AF[idx] : captions.PF[idx]
    g.append('text').attr('x', iW / 2).attr('y', iH + 26)
      .attr('text-anchor', 'middle').attr('font-size', 9).attr('fill', mainColor)
      .text(cap)
  })

  // Header
  // Two short lines instead of one long one, which was clipped on narrow screens.
  const headerText = isAF ? 'Active Fiscal / Passive Monetary' : 'Passive Fiscal / Active Monetary'
  const subText = isAF ? 'Fiscal shocks drive inflation; the central bank accommodates'
    : 'Monetary policy determines inflation; fiscal policy adjusts'
  svg.append('text').attr('x', W / 2).attr('y', 16)
    .attr('text-anchor', 'middle').attr('font-size', 11.5).attr('font-weight', '700')
    .attr('fill', mainColor).text(headerText)
  svg.append('text').attr('x', W / 2).attr('y', 31)
    .attr('text-anchor', 'middle').attr('font-size', 9.5)
    .attr('fill', 'var(--text-secondary)').text(subText)

  svg.append('text').attr('x', W / 2).attr('y', H - 4)
    .attr('text-anchor', 'middle').attr('font-size', 9.5).attr('fill', 'var(--text-tertiary)')
    .text('Identical (stylized) paths in both regimes: only the interpretation changes.')
}

// ── Viz 2: Regime Test (Bohn Test) ──────────────────────────────────────────
const bohnSvgRef   = ref<SVGSVGElement>()
const dataLength   = ref(40)
const noiseLevel   = ref(0.02)

function generateBohnData(T: number, noise: number, seed = 99) {
  // Bohn test: regress s_t on b_{t-1} to check if surplus responds positively to debt
  // Under active fiscal: slope ≈ 0 (surplus does not respond)
  // Under passive fiscal: slope > 0 (surplus increases with debt → stable)
  let rng = seed
  function rand() { rng = (rng * 1664525 + 1013904223) & 0xffffffff; return ((rng >>> 0) / 0xffffffff) * 2 - 1 }

  const b: number[] = [0.4]
  const s: number[] = []
  for (let t = 0; t < T; t++) {
    const bi = b[t]
    // True data generation: mild positive response + noise. The intercept makes debt
    // mean-revert to b = 0.5 (b' = 1.02 b - s = 0.99 b + 0.005); with a positive intercept
    // debt drifted to the b = 0 floor and long samples piled up there.
    const st = 0.03 * bi - 0.005 + rand() * noise
    s.push(st)
    b.push(Math.max(0, bi * 1.02 - st + rand() * 0.02))
  }
  return { b: b.slice(0, T), s }
}

function drawBohnTest() {
  const el = bohnSvgRef.value
  if (!el) return
  const W = el.clientWidth || 520
  const H = 392
  const m = { top: 30, right: 30, bottom: 66, left: 60 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const { b, s } = generateBohnData(dataLength.value, noiseLevel.value)

  const xExt = d3.extent(b) as [number, number]
  const yExt = d3.extent(s) as [number, number]
  const xPad = (xExt[1] - xExt[0]) * 0.1 || 0.05
  const yPad = (yExt[1] - yExt[0]) * 0.1 || 0.01

  const xSc = d3.scaleLinear().domain([xExt[0] - xPad, xExt[1] + xPad]).range([0, iW])
  const ySc = d3.scaleLinear().domain([yExt[0] - yPad, yExt[1] + yPad]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6).tickFormat(xSc.tickFormat(6)))
  g.append('g').call(d3.axisLeft(ySc).ticks(6).tickFormat(ySc.tickFormat(6)))
  g.append('text').attr('x', iW / 2).attr('y', iH + 42)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Lagged debt / GDP, b(t−1)')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -48)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('Primary surplus / GDP, s(t)')

  // Scatter points
  g.selectAll('circle').data(b.map((bi, i) => ({ b: bi, s: s[i] }))).join('circle')
    .attr('cx', d => xSc(d.b)).attr('cy', d => ySc(d.s))
    .attr('r', 3.5).attr('fill', ACCENT).attr('opacity', 0.65)

  // OLS regression line
  const bMean = d3.mean(b)!
  const sMean = d3.mean(s)!
  const slope = d3.sum(b.map((bi, i) => (bi - bMean) * (s[i] - sMean))) /
                d3.sum(b.map(bi => (bi - bMean) ** 2))
  const inter = sMean - slope * bMean

  const xMin = xExt[0] - xPad
  const xMax = xExt[1] + xPad
  g.append('line')
    .attr('x1', xSc(xMin)).attr('y1', ySc(inter + slope * xMin))
    .attr('x2', xSc(xMax)).attr('y2', ySc(inter + slope * xMax))
    .attr('stroke', '#26c6da').attr('stroke-width', 2)

  // Slope annotation
  // Cochrane §22.3: a positive surplus-on-debt slope arises in active-fiscal equilibria too,
  // so the slope does not identify the regime (it measures α, not the selection parameter γ).
  const slopeText = slope > 0.01
    ? `Bohn slope = ${slope.toFixed(3)} > 0 — consistent with passive OR active fiscal`
    : slope < -0.01
    ? `Bohn slope = ${slope.toFixed(3)} < 0`
    : `Bohn slope ≈ 0 (T=${dataLength.value})`

  svg.append('text').attr('x', W / 2).attr('y', 20)
    .attr('text-anchor', 'middle').attr('font-size', 10.5).attr('fill', '#26c6da').attr('font-weight', '600')
    .text(slopeText)
  svg.append('text').attr('x', W / 2).attr('y', H - 4)
    .attr('text-anchor', 'middle').attr('font-size', 9.5).attr('fill', 'var(--text-tertiary)')
    .text(`T=${dataLength.value} observations, noise σ=${noiseLevel.value.toFixed(3)}. Identification is difficult in practice.`)
}

onMounted(() => { drawIRF(); drawBohnTest() })
watch([regime], drawIRF)
watch([dataLength, noiseLevel], drawBohnTest)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 22</span>
      <h1 class="chapter-title">Observational Equivalence</h1>
      <p class="chapter-subtitle">
        The same data can be interpreted under Active Fiscal / Passive Monetary or
        Passive Fiscal / Active Monetary regimes. Statistical tests struggle to distinguish them.
      </p>
      <ChapterKeyIntuitions :items="[
        'Active Fiscal / Passive Monetary (FTPL) and Passive Fiscal / Active Monetary (standard) regimes produce identical data in equilibrium — regimes are not directly observable.',
        'Regimes differ only in off-equilibrium commitments: what the government promises to do if debt or inflation deviates. These promises are unverifiable from equilibrium data alone.',
        'VAR tests, Granger causality, and standard econometric methods cannot reliably identify which regime is operating — the identification problem is fundamental, not just empirical.',
        'Distinguishing regimes requires either natural experiments (regime changes) or structural models with strong theoretical priors — data fitting alone is insufficient.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">Active / Passive Regime Toggle</h2>
      <p class="prose">
        These four panels show one set of equilibrium paths after a deficit shock. Toggle the regime:
        the paths do not change, only the story told about them. In Cochrane's description of policy
        (22.1) each authority has an equilibrium plan (starred values) and a reaction to departures
        from it. In equilibrium π<sub>t</sub> = π*<sub>t</sub> and v<sub>t</sub> = v*<sub>t</sub>, so
        the reaction coefficients φ and γ, which define the regime, never show up in the data.
        The paths are stylized formulas, not solved from the rules.
      </p>
      <VizEquation label="Policy description (22.1) and the stylized paths plotted below" :latex="'\\begin{aligned} i_t &= i^*_t + \\phi\\,(\\pi_t - \\pi^*_t) + u_{it} && \\text{monetary policy (22.1)} \\\\ \\tilde s_{t+1} &= \\alpha\\, v^*_t + \\gamma\\,(v_t - v^*_t) + u_{s,t+1} && \\text{fiscal policy (22.1)} \\\\ \\text{AF/PM: } \\phi &< 1,\\; \\gamma = 0 \\qquad \\text{PF/AM: } \\phi > 1,\\; \\gamma > 0 && \\text{regimes (differ off equilibrium only)} \\\\ \\pi_t &= \\pi^*_t = 1.5\\%\\, e^{-0.25 t}, \\quad i_t = i^*_t = 0.8\\%\\, e^{-0.25 t} && \\text{stylized equilibrium paths} \\\\ s_t &= -1\\%\\, e^{-0.3 t} + 0.5\\%\\,(1 - e^{-0.3 t})\\, e^{-0.07 t} && \\text{s-shaped surplus} \\\\ b_t &= 1.01\\, b_{t-1} - s_{t-1}, \\;\\; b_0 = 0 && \\text{debt (stylized flow, } r = 1\\%) \\end{aligned}'" />
      <div class="regime-toggle">
        <button :class="['regime-btn', regime === 'AF' ? 'active' : '']" @click="regime = 'AF'">
          Active Fiscal / Passive Monetary
        </button>
        <button :class="['regime-btn', regime === 'PF' ? 'active' : '']" @click="regime = 'PF'">
          Passive Fiscal / Active Monetary
        </button>
      </div>
      <div class="regime-description" :style="{ borderColor: regime === 'AF' ? ACCENT : '#26c6da' }">
        <template v-if="regime === 'AF'">
          <strong :style="{ color: ACCENT }">Active Fiscal / Passive Monetary:</strong>
          The government runs a deficit, raising household wealth. Inflation rises to restore the
          fiscal valuation equation. The central bank accommodates — it does not fight inflation.
          Fiscal shocks are the primitive cause of price-level changes.
        </template>
        <template v-else>
          <strong style="color:#26c6da">Passive Fiscal / Active Monetary:</strong>
          The central bank chose the higher inflation path π* and would raise rates more than
          one-for-one (φ &gt; 1) if inflation strayed from it; on the equilibrium path the rate is just
          i*. The fiscal authority passively supplies the surpluses that path needs. The paths are the
          same as under the other regime because φ and γ only describe reactions to departures from
          equilibrium, which the data never contain.
        </template>
      </div>
      <div class="viz-chart" style="margin-top:16px;">
        <svg ref="irfSvgRef" style="width:100%; height:auto;"></svg>
      </div>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Regime Identification: The Bohn Test</h2>
      <p class="prose">
        Bohn's (1998) regression of primary surpluses on lagged debt finds a positive slope, and it is
        tempting to read that as passive (stabilizing) fiscal policy. But a positive slope also arises in
        an active-fiscal equilibrium: surpluses that repay past borrowing respond to debt there too
        (Cochrane §22.3). Noise and short samples make the estimate imprecise, but even a precise slope
        does not identify the regime.
      </p>
      <VizEquation label="Simulated data and regression (stylized)" :latex="'\\begin{aligned} s_t &= -0.005 + 0.03\\, b_{t-1} + \\sigma\\, e_t, \\;\\; e_t \\sim U(-1, 1) && \\text{surplus responds to debt (plays the role of } \\alpha) \\\\ b_t &= \\max\\big(0,\\; 1.02\\, b_{t-1} - s_t + 0.02\\, e^{b}_t\\big), \\;\\; b_0 = 0.4 && \\text{debt / GDP} \\\\ s_t &= a + \\hat\\alpha\\, b_{t-1} + \\text{error}, \\;\\; t = 1, \\dots, T && \\text{Bohn regression (OLS line); } \\gamma \\text{ never enters} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="dataLength" :min="10" :max="150" :step="5" label="$T$ (sample length)" />
          <SliderControl v-model="noiseLevel" :min="0.001" :max="0.08" :step="0.002" label="$\sigma$ (surplus noise)" />
          <div class="info-box">
            Blue regression line: OLS estimate of the surplus-debt relationship.
            High noise or short samples blur the slope estimate; more fundamentally, the regime parameter γ is not identified from equilibrium data at any sample size.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="bohnSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
      <ParamHints :items="[
        { sym: 'T', name: 'Sample length', eq: 's_t = a + \\hat\\alpha\\, b_{t-1} + \\text{error},\\; t = 1, \\dots, T',
          text: 'Number of simulated years of surplus and debt data. Longer samples pin the OLS slope $\\hat\\alpha$ down near the true response of 0.03, but the slope still says nothing about the regime parameter $\\gamma$.' },
        { sym: '\\sigma', name: 'Surplus noise', eq: 's_t = -0.005 + 0.03\\, b_{t-1} + \\sigma\\, e_t',
          text: 'Size of the yearly surplus shock (uniform on $\\pm\\sigma$). More noise scatters the points vertically and makes the estimated slope jump around, especially in short samples.' },
      ]" />
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'\\begin{aligned} i_t &= i^*_t + \\phi\\,(\\pi_t - \\pi^*_t) + u_{it} \\\\ \\tilde s_{t+1} &= \\alpha\\, v^*_t + \\gamma\\,(v_t - v^*_t) + u_{s,t+1} \\end{aligned}'"
        tag="22.1"
        description="Policy described as an equilibrium plan (starred values) plus reactions phi and gamma to departures from it. Active fiscal / passive money: phi < 1, gamma = 0. Active money / passive fiscal: phi > 1, gamma > 0."
        :highlighted="true"
        purpose="States the observational-equivalence result in the simplest frictionless model: the parameters that separate regimes multiply terms that are zero in equilibrium."
        intuition="In equilibrium inflation equals its planned value and debt equals its planned value, so the terms multiplied by phi and gamma vanish. Any time series generated by one regime can be generated by the other; phi and gamma are not identified without further assumptions. The regimes differ only in how the authorities would behave away from equilibrium."
        notation="i_t — nominal rate; i*_t, pi*_t, v*_t — equilibrium (planned) values; phi — reaction of the rate to inflation off equilibrium; tilde s — scaled primary surplus; alpha — on-equilibrium surplus response to debt; gamma — off-equilibrium response (regime parameter); u — policy disturbances"
      />
      <EquationCard
        :latex="'\\rho\\, v_{t+1} = v_t + i_t - \\pi_{t+1} - \\tilde s_{t+1}'"
        tag="22.2"
        description="Linearized debt flow. Iterated forward with the transversality condition it gives the government debt valuation equation."
        purpose="Closes the frictionless model together with the Fisher equation i_t = E_t pi_{t+1} and the policy rules (22.1)."
        intuition="The real value of debt grows with the real return and falls with surpluses. Under an active-fiscal regime (gamma = 0) a departure of inflation from equilibrium would make debt explode, which rules it out; under passive fiscal policy (gamma > 0) surpluses would pay for any such departure, and the phi > 1 rule rules it out instead."
        notation="v_t — log real value of debt; rho — linearization constant; i_t — nominal rate; pi_{t+1} — inflation; tilde s_{t+1} — scaled primary surplus"
      />
      <EquationCard
        :latex="'s_{t+1} = \\alpha\\, v_t^* + \\gamma\\,(v_t - v_t^*) + u_{s,t+1} \\;\\Rightarrow\\; \\hat{\\gamma}_{OLS} \\xrightarrow{T\\to\\infty} \\alpha, \\text{ not } \\gamma'"
        description="Nonidentification: in equilibrium v_t = v_t^*, so a surplus-on-debt regression measures alpha, not the regime parameter gamma."
        purpose="Highlights the fundamental difficulty of testing whether fiscal policy is active or passive."
        intuition="Bohn (1998) regresses surpluses on lagged debt and finds a positive slope. But the response to debt from past borrowing (alpha) and the off-equilibrium response that validates arbitrary inflation or deflation (gamma) are different parameters. In equilibrium the two debt values coincide, so the regression only measures alpha. A positive slope arises in an active-fiscal equilibrium too (Cochrane 22.3; Leeper and Li 2017). Small samples add noise, but the problem is identification, not sample size."
        notation="alpha — surplus response to the equilibrium value of debt; gamma — off-equilibrium response (regime parameter); v_t^* — equilibrium value of debt; T — sample size"
      />
    </section>

    <AppendixNotes :chapter="22" />
    <PracticeQuestions :chapter="22" />
    <EquationDrawer :chapter="22" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.regime-toggle { display: flex; gap: 12px; margin: 16px 0 12px; flex-wrap: wrap; }
.regime-btn { padding: 9px 18px; border: 1.5px solid var(--border); border-radius: 7px; background: var(--surface); color: var(--text-secondary); font-size: 0.88rem; font-weight: 600; cursor: pointer; transition: all 0.18s; }
.regime-btn.active { background: var(--accent); color: #fff; border-color: var(--accent); }
.regime-description { padding: 12px 16px; border-left: 3px solid; border-radius: 0 6px 6px 0; background: var(--surface); font-size: 0.88rem; color: var(--text-secondary); line-height: 1.6; margin-bottom: 4px; }
.viz-container { display: grid; grid-template-columns: 260px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 4px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.info-box { background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 10px 12px; margin-top: 12px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.55; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.65; margin: 0 0 8px; }
/* content column is ~300px narrower than the viewport (sidebar) */
@media (max-width: 900px) { .viz-container { grid-template-columns: 1fr; } }
@media (max-width: 700px) { .regime-toggle { flex-direction: column; } }
</style>
