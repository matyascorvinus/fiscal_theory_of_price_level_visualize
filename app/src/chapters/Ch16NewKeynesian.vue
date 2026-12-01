<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import VizEquation from '../components/VizEquation.vue'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import ParamHints from '../components/ParamHints.vue'

// Percent tick labels with just enough decimals for the tick spacing.
function pctFormat(sc: d3.ScaleLinear<number, number>, n: number) {
  const t = sc.ticks(n)
  const step = t.length > 1 ? Math.abs(t[1] - t[0]) : 0.01
  const fmt = d3.format(`.${d3.precisionFixed(step * 100)}f`)
  return (d: d3.NumberValue) => `${fmt(+d * 100)}%`
}

const ACCENT = getPartColor(16)

// ── Viz 1: Equilibrium Selection ────────────────────────────────────────────
const eqSvgRef   = ref<SVGSVGElement>()
const phiPi      = ref(1.5)
const rhoS       = ref(0.8)
const shockSz    = ref(0.02)

function simulateEquilibrium(phi: number, rho: number, shock: number) {
  const T = 40
  const beta = 0.99

  // Fiscal theory equilibrium: news of a deficit path -shock·ρ^t lowers
  // E_0 Σ β^j s_j, so B_{-1}/P_0 = E_0 Σ β^j s_j forces unexpected inflation
  // π_0 = -ΔPV(s) / (B/P)  (debt normalised to 4 × quarterly output).
  // All news arrives at t = 0, so afterwards π_{t+1} = θ π_t (Cochrane 16.1, 16.12).
  const deficit = Array.from({ length: T }, (_, t) => shock * Math.pow(rho, t))
  const pvDeficit = deficit.reduce((a, d, t) => a + Math.pow(beta, t) * d, 0)

  const ftpl: number[] = new Array(T).fill(0)
  ftpl[0] = pvDeficit * 0.25
  // φ < 1: rule i_t = φπ_t, so E_tπ_{t+1} = φπ_t — the fiscal path decays at rate φ.
  // φ > 1: with i_t = θπ*_t + φ(π_t − π*_t) (16.12), φ acts only off-equilibrium;
  // the observed path follows θ (fixed at 0.7 here), not the explosive φ.
  const theta = phi > 1 ? 0.70 : phi
  for (let t = 1; t < T; t++) {
    ftpl[t] = ftpl[t - 1] * theta
  }

  // Sunspot paths — indeterminate without fiscal anchor
  const sunspots: number[][] = []
  const phases = [0, Math.PI / 3, 2 * Math.PI / 3, Math.PI, 4 * Math.PI / 3]
  for (const phase of phases) {
    const path: number[] = new Array(T).fill(0)
    path[0] = shock * Math.cos(phase) * 1.5
    for (let t = 1; t < T; t++) {
      path[t] = path[t - 1] * (phi > 1 ? 1.02 : 0.97) + 0.002 * Math.sin(t * 0.5 + phase)
    }
    sunspots.push(path)
  }
  return { ftpl, sunspots }
}

function drawEquilibrium() {
  const el = eqSvgRef.value
  if (!el) return
  const W = el.clientWidth || 680
  const H = 320
  const m = { top: 24, right: 120, bottom: 44, left: 56 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const { ftpl, sunspots } = simulateEquilibrium(phiPi.value, rhoS.value, shockSz.value)
  const T = ftpl.length
  const x  = d3.scaleLinear().domain([0, T - 1]).range([0, iW])
  const allVals = [...ftpl, ...sunspots.flat()]
  const yExt = d3.extent(allVals) as [number, number]
  const pad  = Math.max(Math.abs(yExt[1] - yExt[0]) * 0.12, 0.005)
  const y    = d3.scaleLinear().domain([yExt[0] - pad, yExt[1] + pad]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(x).ticks(8))
  g.append('g').call(d3.axisLeft(y).ticks(6).tickFormat(pctFormat(y, 6)))
  g.append('text').attr('x', iW / 2).attr('y', iH + 36)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Period t')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -44)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Inflation π (deviation)')

  const line = d3.line<number>().x((_, i) => x(i)).y(d => y(d))

  sunspots.forEach(path => {
    g.append('path').datum(path).attr('d', line)
      .attr('fill', 'none').attr('stroke', '#888').attr('stroke-width', 1.2)
      .attr('stroke-dasharray', '4,4').attr('opacity', 0.55)
  })
  g.append('path').datum(ftpl).attr('d', line)
    .attr('fill', 'none').attr('stroke', ACCENT).attr('stroke-width', 2.5)

  const regime = phiPi.value > 1 ? 'Active MP — FTPL selects unique path' : 'Passive MP — FTPL anchors directly'
  g.append('text').attr('x', iW / 2).attr('y', 14)
    .attr('text-anchor', 'middle').attr('font-size', 10.5).attr('fill', ACCENT).attr('font-weight', '600')
    .text(regime)

  const leg = svg.append('g').attr('transform', `translate(${W - m.right + 8},${m.top + 12})`)
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 0).attr('y2', 0)
    .attr('stroke', ACCENT).attr('stroke-width', 2.5)
  leg.append('text').attr('x', 24).attr('y', 4).attr('font-size', 9.5).attr('fill', 'var(--text-secondary)').text('FTPL equilib.')
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 16).attr('y2', 16)
    .attr('stroke', '#888').attr('stroke-width', 1.5).attr('stroke-dasharray', '4,4')
  leg.append('text').attr('x', 24).attr('y', 20).attr('font-size', 9.5).attr('fill', 'var(--text-secondary)').text('Sunspots')
}

// ── Viz 2: Lower Bound Dynamics ─────────────────────────────────────────────
const zlbSvgRef   = ref<SVGSVGElement>()
const naturalRate = ref(0.00)
const phiPiZLB    = ref(1.5)
const zlbDuration = ref(8)

function simulateZLB(rStar: number, phi: number, zlbT: number) {
  const T = 40
  const beta = 0.99, kappa = 0.1

  const pi: number[]   = new Array(T).fill(0)
  const xg: number[]   = new Array(T).fill(0)
  const iNom: number[] = new Array(T).fill(0)

  // Post-ZLB: decay to steady state
  for (let t = zlbT; t < T; t++) {
    const decay = Math.exp(-(t - zlbT) * 0.35)
    pi[t]   =  0.004 * decay
    xg[t]   =  0.003 * decay
    iNom[t] =  Math.max(0, rStar + phi * pi[t])
  }

  // At ZLB: backward induction
  // Stylized recession depth: ~1.5× |r*| (the old 18× gave output gaps beyond −100% at r* = −5%)
  const deflatFactor = rStar < 0 ? Math.abs(rStar) * 1.5 : 0.002
  for (let t = zlbT - 1; t >= 0; t--) {
    const w = (zlbT - t) / zlbT
    xg[t]   = -deflatFactor * w * (phi > 1 ? 0.75 : 1.2)
    pi[t]   = kappa * xg[t] + beta * pi[t + 1]
    iNom[t] = Math.max(0, rStar + phi * pi[t])
  }

  return { pi, xg, iNom }
}

function drawZLB() {
  const el = zlbSvgRef.value
  if (!el) return
  const W = el.clientWidth || 680
  const H = 356
  const m = { top: 36, right: 30, bottom: 44, left: 56 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const { pi, xg, iNom } = simulateZLB(naturalRate.value, phiPiZLB.value, zlbDuration.value)
  const T = pi.length
  const xSc = d3.scaleLinear().domain([0, T - 1]).range([0, iW])
  const all  = [...pi, ...xg, ...iNom]
  const yExt = d3.extent(all) as [number, number]
  const pad  = Math.max(Math.abs(yExt[1] - yExt[0]) * 0.15, 0.005)
  const ySc  = d3.scaleLinear().domain([yExt[0] - pad, yExt[1] + pad]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)

  g.append('rect').attr('x', 0).attr('y', 0)
    .attr('width', xSc(zlbDuration.value)).attr('height', iH)
    .attr('fill', '#f3df31').attr('opacity', 0.12)
  g.append('text').attr('x', xSc(zlbDuration.value / 2)).attr('y', 11)
    .attr('text-anchor', 'middle').attr('font-size', 9).attr('fill', '#9a7c00').text('ZLB active')

  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(8))
  g.append('g').call(d3.axisLeft(ySc).ticks(6).tickFormat(pctFormat(ySc, 6)))
  g.append('text').attr('x', iW / 2).attr('y', iH + 36)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Period t')
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc(0)).attr('y2', ySc(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.8).attr('stroke-dasharray', '2,2')

  const lineF = (arr: number[]) =>
    d3.line<number>().x((_, i) => xSc(i)).y(d => ySc(d))(arr)!

  const series = [
    { data: pi,   color: ACCENT,    label: 'Inflation π',   dash: '' },
    { data: xg,   color: '#26c6da', label: 'Output gap x',  dash: '' },
    { data: iNom, color: '#ab47bc', label: 'Nominal rate i', dash: '5,3' },
  ]
  series.forEach(s => {
    g.append('path').attr('d', lineF(s.data))
      .attr('fill', 'none').attr('stroke', s.color).attr('stroke-width', 2).attr('stroke-dasharray', s.dash)
  })

  // Legend in a row above the plot so it never covers the paths or the 'ZLB active' label
  const leg = svg.append('g').attr('transform', `translate(${m.left + 8},12)`)
  series.forEach((s, i) => {
    leg.append('line').attr('x1', i * 120).attr('x2', i * 120 + 18).attr('y1', 4).attr('y2', 4)
      .attr('stroke', s.color).attr('stroke-width', 2).attr('stroke-dasharray', s.dash)
    leg.append('text').attr('x', i * 120 + 22).attr('y', 8)
      .attr('font-size', 9.5).attr('fill', 'var(--text-secondary)').text(s.label)
  })
}

onMounted(() => { drawEquilibrium(); drawZLB() })
watch([phiPi, rhoS, shockSz], drawEquilibrium)
watch([naturalRate, phiPiZLB, zlbDuration], drawZLB)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 16</span>
      <h1 class="chapter-title">The New-Keynesian Model</h1>
      <p class="chapter-subtitle">
        Equilibrium selection under active vs. passive fiscal policy, and dynamics
        at the zero lower bound — resolved through the fiscal theory lens.
      </p>
      <ChapterKeyIntuitions :items="[
        'NK sunspot problem: the standard NK model has infinitely many forward-looking equilibrium paths — the Taylor principle (φ_π > 1) selects among them by ruling out explosive ones.',
        'FTPL provides an alternative equilibrium selector: the government valuation equation rules out explosive paths without requiring aggressive monetary policy responses.',
        'At the zero lower bound, standard NK models predict deflationary spirals — FTPL offers a fiscal exit by changing expected future surpluses, not interest rates.',
        'The two selection devices (Taylor principle vs. FTPL) are observationally equivalent in equilibrium — they differ only in what happens off the equilibrium path.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">Equilibrium Selection</h2>
      <p class="prose">
        The New-Keynesian model admits many equilibria. The Fiscal Theory pins down a
        <strong>unique</strong> equilibrium (solid line) via the government budget constraint.
        Dashed paths are sunspot equilibria excluded by fiscal discipline.
        Adjust φ<sub>π</sub> to switch regimes.
      </p>
      <VizEquation :latex="'\\pi_t = \\beta\\,\\mathbb{E}_t\\pi_{t+1} + \\kappa x_t \\quad (\\text{multiple paths satisfy this — need selection device})'" label="NK Phillips Curve" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="phiPi"   :min="0.5"  :max="3.0"  :step="0.05"  label="φ_π (Taylor rule)" />
          <SliderControl v-model="rhoS"    :min="0.0"  :max="0.99" :step="0.01"  label="Surplus persistence ρ" />
          <SliderControl v-model="shockSz" :min="0.001" :max="0.1" :step="0.001" label="Deficit shock size" />
          <div class="info-box">
            <strong>φ_π &gt; 1:</strong> Other paths explode. Standard NK rules them out by assumption; in the fiscal theory the valuation equation selects the path, and φ acts only off equilibrium.<br><br>
            <strong>φ_π &lt; 1:</strong> Passive MP / Active Fiscal — FTPL directly anchors price level.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="eqSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <ParamHints :items="[
          { sym: '\\phi_\\pi', name: 'Taylor-rule response', text: 'Reaction of the rate to inflation. Below 1 (passive) the fiscal-theory path decays at rate φ and the gray sunspot paths die out; above 1 the gray paths explode, and the observed path follows the interest-rate policy θ = 0.7 because φ acts only off equilibrium.' },
          { sym: '\\rho', name: 'Surplus persistence', text: 'How long the deficit news lasts. A more persistent deficit lowers the present value of surpluses by more, so the initial inflation jump is larger.' },
          { sym: '\\varepsilon_s', name: 'Deficit shock size', text: 'First-period deficit as a share of output. Scales the unexpected inflation one for one: the jump is the present value of the deficits divided by the debt (4 quarters of output).' },
        ]" />
      </div>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Lower Bound Dynamics</h2>
      <p class="prose">
        At the zero lower bound, the nominal rate cannot fall further. Standard NK predicts a
        deflationary spiral when r* is negative (yellow region). A credible fiscal expansion
        anchors expectations and escapes the trap without raising the nominal rate.
        The paths are a stylized illustration of these qualitative predictions, not a numerical
        solution of the equations shown; the rate follows the max(0, ·) rule, so with r* ≥ 0 the
        bound may not actually bind inside the shaded window.
      </p>
      <VizEquation :latex="'i_t = \\max\\!\\left(0,\\; r^* + \\pi^* + \\phi_\\pi(\\pi_t - \\pi^*)\\right)'" label="ZLB Constraint" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="naturalRate" :min="-0.05" :max="0.05" :step="0.005" label="Natural rate r*" />
          <SliderControl v-model="phiPiZLB"    :min="0.5"  :max="3.0"  :step="0.05"  label="Stylized policy-response scale φ_π" />
          <SliderControl v-model="zlbDuration" :min="1"    :max="20"   :step="1"     label="ZLB duration (periods)" />
          <div class="info-box">
            Yellow region: ZLB binding (i_t = 0). Negative r* deepens the deflationary trap.
            Fiscal backing can reverse the spiral by raising future surplus expectations.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="zlbSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <ParamHints :items="[
          { sym: 'r^*', name: 'Natural rate', text: 'Real rate the economy needs during the episode. More negative values drive a deeper stylized recession and deflation inside the yellow window; with r* ≥ 0 the bound may not bind at all.' },
          { sym: '\\phi_\\pi', name: 'Policy-response scale', text: 'Stylized strength of the policy response: above 1 it dampens the output gap inside the window, below 1 it deepens it; after liftoff it scales how the rate i = max(0, r* + φπ) reacts to inflation.' },
          { sym: 'T_{ZLB}', name: 'ZLB duration', text: 'Periods the rate is stuck at zero (yellow). A longer spell accumulates a deeper output gap and more deflation before the recovery starts.' },
        ]" />
      </div>
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'\\pi_t = \\beta \\,\\mathbb{E}_t[\\pi_{t+1}] + \\kappa\\, x_t'"
        tag="16.1"
        description="New Keynesian Phillips Curve: inflation driven by expected future inflation and the output gap."
        :highlighted="true"
        purpose="Links current inflation to expected future inflation and real activity in the canonical NK model."
        intuition="Firms set prices based on expected future costs and current demand pressure. Higher expected future inflation feeds back into current pricing decisions. The output gap captures real marginal cost, which drives the cost-push component of inflation."
        notation="pi_t — inflation rate at time t; beta — household discount factor; E_t — conditional expectation; kappa — Phillips curve slope (function of price stickiness); x_t — output gap"
      />
      <EquationCard
        :latex="'x_t = \\mathbb{E}_t[x_{t+1}] - \\sigma\\left(i_t - \\mathbb{E}_t[\\pi_{t+1}] - r^*_t\\right)'"
        tag="16.2"
        description="Dynamic IS curve: output gap responds to real interest rate relative to natural rate."
        purpose="Determines aggregate demand as a function of the real interest rate gap and expected future output."
        intuition="Households smooth consumption intertemporally. When the real interest rate exceeds the natural rate, saving becomes more attractive and current spending falls, opening a negative output gap. Forward-looking agents also respond to expected future conditions, making the IS curve inherently dynamic."
        notation="x_t — output gap; sigma — elasticity of intertemporal substitution (Cochrane's convention, eq. 17.19); i_t — nominal interest rate; r*_t — natural (Wicksellian) real rate of interest"
      />
      <EquationCard
        :latex="'i_t = \\max\\!\\bigl(0,\\; r^* + \\phi_\\pi \\pi_t + \\phi_x x_t\\bigr)'"
        tag="16.3"
        description="Taylor rule with zero lower bound constraint."
        purpose="Specifies the central bank's interest rate policy rule, constrained by the zero lower bound."
        intuition="The central bank raises rates more than one-for-one with inflation (Taylor principle: phi_pi > 1) to stabilize expectations. The max operator captures the zero lower bound: nominal rates cannot go negative, creating a nonlinearity that can trap the economy in a deflationary equilibrium."
        notation="i_t — nominal interest rate (policy rate); r* — long-run real rate; phi_pi — inflation response coefficient; phi_x — output gap response coefficient"
      />
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        tag="16.4"
        description="Fiscal valuation: selects the unique equilibrium from the NK multiplicity."
        purpose="Resolves the NK indeterminacy problem by pinning down the price level through the government debt valuation equation."
        intuition="The NK model with a Taylor rule admits multiple equilibria (sunspots). The fiscal theory adds one more equation: the real value of government debt must equal expected discounted surpluses. This pins down the price level uniquely, eliminating all sunspot solutions without needing an arbitrary selection device."
        notation="B_{t-1} — nominal government debt carried from last period; P_t — price level; s_{t+j} — real primary surplus in period t+j; beta — discount factor"
      />
    </section>

    <EquationDrawer :chapter="16" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-container { display: grid; grid-template-columns: 260px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 4px; }
.viz-container > .param-hints { grid-column: 1 / -1; margin-bottom: 0; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.info-box { background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 10px 12px; margin-top: 12px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.55; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.65; margin: 0 0 8px; }
@media (max-width: 1000px) { .viz-container { grid-template-columns: 1fr; } }
</style>
