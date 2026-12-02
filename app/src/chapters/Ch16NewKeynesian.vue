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
const etaS       = ref(0.8)
const shockSz    = ref(0.02)

const THETA_ACTIVE = 0.70   // interest-rate policy i*_t = θπ*_t used when φ > 1
const DEBT_Y = 4            // debt / quarterly output

function simulateEquilibrium(phi: number, etaS: number, shock: number) {
  const T = 40
  const beta = 0.99

  // Frictionless model of §16.1–16.2: Fisher i_t = E_t π_{t+1} (16.1), rule
  // i_t = i*_t + φ(π_t − π*_t) (16.12) with interest-rate policy i*_t = θπ*_t.
  // Fiscal shock: surpluses s̃_t = −ε_s η_s^t, so ε_Σ,0 = Σ β^j s̃_j / b = −ε_s / (b(1 − βη_s))
  // and unexpected inflation ΔE_0π_0 = −ε_Σ,0 (16.3).
  const pvDeficit = shock / (1 - beta * etaS)
  const pi0 = pvDeficit / DEBT_Y

  // φ < 1: θ = φ, so the rule is just i_t = φπ_t and E_tπ_{t+1} = φπ_t (16.4).
  // φ > 1: the target π*_t is the fiscal-theory path, which follows θ; φ multiplies
  // π_t − π*_t = 0 in equilibrium and acts only off equilibrium.
  const theta = phi > 1 + 1e-9 ? THETA_ACTIVE : phi
  const ftpl: number[] = Array.from({ length: T }, (_, t) => pi0 * Math.pow(theta, t))

  // Alternative equilibria: the same model without the fiscal anchor allows any
  // π_0, and deviations from the selected path obey E_t(π_{t+1} − π*_{t+1}) = φ(π_t − π*_t),
  // so π_t = π*_t + φ^t δ_0 (no later sunspot shocks drawn).
  const deltas = [-1.0, -0.5, 0.5, 1.0].map(k => k * pi0)
  const sunspots = deltas.map(d => ftpl.map((p, t) => p + d * Math.pow(phi, t)))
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

  const { ftpl, sunspots } = simulateEquilibrium(phiPi.value, etaS.value, shockSz.value)
  const T = ftpl.length
  const x  = d3.scaleLinear().domain([0, T - 1]).range([0, iW])
  // Scale to the selected path; explosive alternative paths run off the chart (clipped).
  const top = Math.max(ftpl[0], 0.001)
  const y    = d3.scaleLinear().domain([-1.4 * top, 2.4 * top]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  svg.append('defs').append('clipPath').attr('id', 'ch16-eq-clip')
    .append('rect').attr('width', iW).attr('height', iH)
  const plot = g.append('g').attr('clip-path', 'url(#ch16-eq-clip)')
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(x).ticks(8))
  g.append('g').call(d3.axisLeft(y).ticks(6).tickFormat(pctFormat(y, 6)))
  g.append('text').attr('x', iW / 2).attr('y', iH + 36)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Period t')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -44)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Inflation π (deviation)')

  const line = d3.line<number>().x((_, i) => x(i)).y(d => y(d))

  plot.append('line').attr('x1', 0).attr('x2', iW).attr('y1', y(0)).attr('y2', y(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')
  sunspots.forEach(path => {
    plot.append('path').datum(path).attr('d', line)
      .attr('fill', 'none').attr('stroke', '#888').attr('stroke-width', 1.2)
      .attr('stroke-dasharray', '4,4').attr('opacity', 0.55)
  })
  plot.append('path').datum(ftpl).attr('d', line)
    .attr('fill', 'none').attr('stroke', ACCENT).attr('stroke-width', 2.5)

  const regime = phiPi.value > 1 + 1e-9
    ? 'φ > 1: alternative paths explode; observed path follows θ = 0.7'
    : phiPi.value < 1 - 1e-9
      ? 'φ < 1: alternative paths converge (indeterminate); fiscal shock selects'
      : 'φ = 1: alternative paths stay parallel (indeterminate); fiscal shock selects'
  g.append('text').attr('x', iW / 2).attr('y', 14)
    .attr('text-anchor', 'middle').attr('font-size', 10.5).attr('fill', ACCENT).attr('font-weight', '600')
    .text(regime)

  const leg = svg.append('g').attr('transform', `translate(${W - m.right + 8},${m.top + 12})`)
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 0).attr('y2', 0)
    .attr('stroke', ACCENT).attr('stroke-width', 2.5)
  leg.append('text').attr('x', 24).attr('y', 4).attr('font-size', 9.5).attr('fill', 'var(--text-secondary)').text('Fiscal-theory path')
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 16).attr('y2', 16)
    .attr('stroke', '#888').attr('stroke-width', 1.5).attr('stroke-dasharray', '4,4')
  leg.append('text').attr('x', 24).attr('y', 20).attr('font-size', 9.5).attr('fill', 'var(--text-secondary)').text('Other equilibria')
}

// ── Viz 2: Lower Bound Dynamics ─────────────────────────────────────────────
const zlbSvgRef   = ref<SVGSVGElement>()
const naturalRate = ref(-0.02)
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
    xg[t]   = -deflatFactor * w * (phi > 1 + 1e-9 ? 0.75 : 1.2)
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
watch([phiPi, etaS, shockSz], drawEquilibrium)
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
        'Same equations, different selection: the simplest NK model (i_t = E_tπ_{t+1}, i_t = φπ_t + u_t) has many equilibria indexed by unexpected inflation. With φ > 1 all but one explode, and NK modelers add a rule against explosive paths to pick it (§16.1).',
        'The fiscal theory selects instead through the government debt valuation equation: news about surpluses sets unexpected inflation, with no need for an explosive central-bank threat. Nominal explosions, unlike real ones, are not ruled out by any transversality condition (§16.3).',
        'At the zero bound the full nonlinear model has a second, low-inflation steady state with multiple locally bounded equilibria, so the bound makes the NK selection problem worse, not better (§16.8).',
        'The two selection devices are observationally equivalent in equilibrium: φ multiplies π_t − π*_t = 0 and is not identified; they differ only in what happens off the equilibrium path (§16.5–16.6).',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">Equilibrium Selection</h2>
      <p class="prose">
        The simplest new-Keynesian model of §16.1–16.2 (flexible prices, constant real rate) admits
        many equilibria, indexed by initial inflation. A deficit shock lowers the present value of
        surpluses, and the debt valuation equation picks the one equilibrium with that much
        unexpected inflation (solid line). Dashed paths are the other equilibria of the same Fisher
        equation and rule: with φ &lt; 1 they converge (stable but indeterminate), with φ &gt; 1
        they explode, which is how the new-Keynesian approach rules them out.
      </p>
      <VizEquation label="Model simulated below (β = 0.99)" :latex="'\\begin{aligned} i_t &= E_t \\pi_{t+1} && \\text{Fisher equation (16.1)} \\\\ i_t &= i^*_t + \\phi\\,(\\pi_t - \\pi^*_t), \\quad i^*_t = \\theta\\, \\pi^*_t && \\text{policy rule (16.12): } \\theta = \\phi \\text{ if } \\phi \\le 1,\\ \\theta = 0.7 \\text{ if } \\phi \\gt 1 \\\\ \\tilde s_t &= -\\varepsilon_s\\, \\eta_s^t && \\text{deficit news at } t = 0 \\\\ \\Delta E_0 \\pi_0 &= -\\varepsilon_{\\Sigma,0} = \\frac{1}{b} \\sum_{j \\ge 0} \\beta^j \\varepsilon_s \\eta_s^j = \\frac{\\varepsilon_s}{b\\,(1 - \\beta\\eta_s)}, \\;\\; b = 4 && \\text{fiscal selection (16.3); debt } b = 4 \\times \\text{quarterly output} \\\\ \\pi^*_t &= \\theta^t\\, \\pi_0, \\qquad \\pi_t = \\pi^*_t + \\phi^t \\delta_0 && \\text{solid path; dashed: other equilibria, } \\delta_0 = \\pm\\tfrac12 \\pi_0, \\pm \\pi_0 \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="phiPi"   :min="0.5"  :max="3.0"  :step="0.05"  label="$\phi$ (response to inflation)" />
          <SliderControl v-model="etaS"    :min="0.0"  :max="0.99" :step="0.01"  label="$\eta_s$ (deficit persistence)" />
          <SliderControl v-model="shockSz" :min="0.001" :max="0.1" :step="0.001" label="$\varepsilon_s$ (deficit shock size)" />
          <div class="info-box">
            <strong>φ &gt; 1:</strong> Other paths explode. Standard NK rules them out by assumption; here the valuation equation selects the path, the central bank's target π*<sub>t</sub> is that path, and φ acts only off equilibrium.<br><br>
            <strong>φ &lt; 1:</strong> Passive money, active fiscal: other paths converge, and the fiscal shock selects the equilibrium; inflation then decays at rate φ.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="eqSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <ParamHints :items="[
          { sym: '\\phi', name: 'Response to inflation', eq: 'i_t = i^*_t + \\phi\\,(\\pi_t - \\pi^*_t)',
            text: 'How the rate reacts to inflation away from the target (the book writes $\\phi$ in this chapter). Below 1 (passive) the rule is $i_t = \\phi\\pi_t$, so the fiscal-theory path decays at rate $\\phi$ and the dashed alternatives converge to it. Above 1 the dashed paths explode ($\\phi^t\\delta_0$), and the observed path follows the interest-rate policy $\\theta = 0.7$, because $\\phi$ multiplies $\\pi_t - \\pi^*_t = 0$ in equilibrium.' },
          { sym: '\\eta_s', name: 'Deficit persistence', eq: '\\tilde s_t = -\\varepsilon_s\\, \\eta_s^t',
            text: 'How long the deficit news lasts. A more persistent deficit lowers the present value of surpluses by more, $1/(1-\\beta\\eta_s)$, so the inflation jump $\\pi_0$ is larger; the decay rate afterwards is set by policy ($\\phi$ or $\\theta$), not by $\\eta_s$.' },
          { sym: '\\varepsilon_s', name: 'Deficit shock size', eq: '\\Delta E_0\\pi_0 = \\varepsilon_s / [b(1 - \\beta\\eta_s)]',
            text: 'First-period deficit as a share of quarterly output. Scales the unexpected inflation one for one: the jump is the present value of the deficits divided by the debt ($b = 4$ quarters of output).' },
        ]" />
      </div>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Lower Bound Dynamics</h2>
      <p class="prose">
        At the zero lower bound the nominal rate cannot fall further. In standard new-Keynesian
        analyses, a spell of negative natural rate r* with the rate stuck at zero brings a recession
        and deflation while the bound binds (yellow window); old-Keynesian adaptive-expectations models
        predict an outright deflation spiral, which did not happen (§12.1). The bound also adds a second,
        low-inflation steady state with multiple equilibria near it (§16.8), which the fiscal theory can
        select among. The paths below are a stylized illustration built from the equations shown, not a
        solution of the full model, and they include no fiscal policy. The rate follows the max(0, ·) rule,
        so with r* ≥ 0 the bound may not actually bind inside the window.
      </p>
      <VizEquation label="Stylized paths drawn below (β = 0.99, κ = 0.1)" :latex="'\\begin{aligned} x_t &= -d\\, \\tfrac{T_{ZLB} - t}{T_{ZLB}}\\, g && \\text{stylized recession, } t \\lt T_{ZLB} \\\\ d &= 1.5\\,\\lvert r^* \\rvert \\ (r^* \\lt 0),\\ \\ 0.2\\% \\ (r^* \\ge 0) && \\text{depth} \\\\ g &= 0.75 \\ (\\phi \\gt 1),\\ \\ 1.2 \\ (\\phi \\le 1) && \\text{stylized policy scale} \\\\ \\pi_t &= \\beta\\, \\pi_{t+1} + \\kappa\\, x_t && \\text{Phillips curve, solved back from liftoff} \\\\ \\pi_t &= 0.4\\%\\, e^{-0.35(t - T_{ZLB})},\\ \\ x_t = 0.3\\%\\, e^{-0.35(t - T_{ZLB})} && \\text{stylized recovery, } t \\ge T_{ZLB} \\\\ i_t &= \\max(0,\\ r^* + \\phi\\, \\pi_t) && \\text{rate rule with the lower bound} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="naturalRate" :min="-0.05" :max="0.05" :step="0.005" label="$r^*$ (natural rate)" />
          <SliderControl v-model="phiPiZLB"    :min="0.5"  :max="3.0"  :step="0.05"  label="$\phi$ (stylized policy response)" />
          <SliderControl v-model="zlbDuration" :min="1"    :max="20"   :step="1"     label="$T_{ZLB}$ (zero-bound spell, periods)" />
          <div class="info-box">
            Yellow region: the zero-bound spell. A more negative r* deepens the stylized recession
            and deflation. In the fiscal theory, inflation could instead be raised by lower expected
            surpluses (fiscal stimulus not matched by future surpluses); that channel is not simulated here.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="zlbSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <ParamHints :items="[
          { sym: 'r^*', name: 'Natural rate', eq: 'x_t = -d\\,\\tfrac{T_{ZLB}-t}{T_{ZLB}}\\,g,\\ \\ i_t = \\max(0, r^* + \\phi\\pi_t)',
            text: 'Real rate the economy needs during the episode. Below zero it sets the depth $d = 1.5\\lvert r^*\\rvert$ of the stylized recession and deflation inside the yellow window. It also enters the rate rule in every period, so with $r^* \\lt 0$ the rate can stay at zero after the window too; with $r^* \\ge 0$ the bound may not bind at all.' },
          { sym: '\\phi', name: 'Policy response (stylized)', eq: 'x_t = -d\\,\\tfrac{T_{ZLB}-t}{T_{ZLB}}\\,g,\\ \\ i_t = \\max(0, r^* + \\phi\\pi_t)',
            text: 'A stylized switch, not a solved model: above 1 the recession is scaled by $g = 0.75$, at or below 1 by $g = 1.2$; within each side the value of $\\phi$ only matters through the rate rule $i_t = \\max(0, r^* + \\phi\\pi_t)$.' },
          { sym: 'T_{ZLB}', name: 'Zero-bound spell', eq: 'x_t = -d\\,\\tfrac{T_{ZLB}-t}{T_{ZLB}}\\,g',
            text: 'Periods of the stylized zero-bound spell (yellow). The recession is deepest at $t = 0$ and shrinks linearly to liftoff; a longer spell gives the Phillips curve more periods of negative output gap to cumulate, so deflation is deeper before the recovery starts.' },
        ]" />
      </div>
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'i_t = E_t \\pi_{t+1}'"
        tag="16.1"
        description="Fisher equation with a constant real rate: the simplest model's private-sector equilibrium condition."
        :highlighted="true"
        purpose="Ties the nominal rate set by the central bank to expected inflation."
        intuition="With flexible prices and a constant real rate, setting the nominal rate sets expected inflation. It says nothing about unexpected inflation, which is where equilibrium selection comes in."
        notation="i_t — nominal interest rate (deviation); E_t pi_{t+1} — expected inflation"
      />
      <EquationCard
        :latex="'i_t = \\phi \\pi_t + u_t'"
        tag="16.2"
        description="Interest-rate policy rule of the simplest new-Keynesian model."
        purpose="Specifies how the central bank moves the rate with inflation, plus a policy disturbance."
        intuition="Combined with (16.1) it gives E_t pi_{t+1} = phi pi_t + u_t (16.4). With phi > 1 all but one solution explode, and the new-Keynesian model selects the non-explosive one; with phi < 1 inflation is stable but indeterminate."
        notation="phi — response of the rate to inflation; u_t — monetary policy disturbance"
      />
      <EquationCard
        :latex="'\\Delta E_{t+1} \\pi_{t+1} = -\\varepsilon_{\\Sigma,t+1}'"
        tag="16.3"
        description="Unexpected inflation equals minus the news about the present value of surpluses."
        purpose="The fiscal-theory equation that new-Keynesian models relegate to a footnote under passive fiscal policy."
        intuition="If fiscal policy is passive, surpluses adjust to whatever unexpected inflation occurs and this equation drops out. If fiscal policy is active, it determines unexpected inflation and so selects the equilibrium — the solid line in the chart above."
        notation="Delta E_{t+1} — news, E_{t+1} − E_t; epsilon_Sigma — news about the present value of surpluses, scaled by the value of debt"
      />
      <EquationCard
        :latex="'i_t = i_t^* + \\phi\\, (\\pi_t - \\pi_t^*)'"
        tag="16.12"
        description="King (2000) form of the rule: interest-rate policy i*_t plus equilibrium-selection policy phi(pi_t − pi*_t)."
        purpose="Separates the observed path of rates from the off-equilibrium threat that selects equilibria."
        intuition="In equilibrium pi_t = pi*_t, so phi never shows up in observed data; it only describes how the central bank would react to a different equilibrium. Interest-rate policy i*_t = E_t pi*_{t+1} sets expected inflation in both new-Keynesian and fiscal-theory readings."
        notation="i*_t — interest-rate target; pi*_t — inflation target; phi — equilibrium-selection response"
      />
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = \\sum_{j=0}^{\\infty} \\beta^j E_t (s_{t+j})'"
        tag="16.26"
        description="Government debt valuation equation in the full nonlinear model of §16.8."
        purpose="With active fiscal policy, pins down the price level and so selects among the model's many equilibria."
        intuition="The Fisher equation and this valuation equation are the only two equilibrium conditions of the full model. New-Keynesian analysis assumes surpluses adjust so it holds at any price level; the fiscal theory takes surpluses as given and lets it determine the price level."
        notation="B_{t-1} — nominal government debt carried from last period; P_t — price level; s_{t+j} — real primary surplus in period t+j; beta — discount factor"
      />
    </section>

    <AppendixNotes :chapter="16" />
    <PracticeQuestions :chapter="16" />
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
