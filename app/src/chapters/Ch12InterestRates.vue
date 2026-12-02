<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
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

// Percent tick labels with just enough decimals for the tick spacing (avoids '1.2%, 1.2%').
function pctFormat(sc: d3.ScaleLinear<number, number>, n: number) {
  const t = sc.ticks(n)
  const step = t.length > 1 ? Math.abs(t[1] - t[0]) : 0.01
  const fmt = d3.format(`.${d3.precisionFixed(step * 100)}f`)
  return (d: d3.NumberValue) => `${fmt(+d * 100)}%`
}

const color = getPartColor(12)

// --- Section 1: Taylor Rule Explorer ---
const phiPi = ref(1.50)   // inflation coefficient
const phiX  = ref(0.50)   // output gap coefficient
const rStar = ref(0.02)   // natural rate
const piStar = ref(0.02)  // inflation target

const taylorSvgRef = ref<SVGSVGElement>()
const TW = 560, TH = 360
const tm = { top: 30, right: 30, bottom: 60, left: 65 }

function taylorRate(pi: number, x = 0): number {
  return rStar.value + piStar.value + phiPi.value * (pi - piStar.value) + phiX.value * x
}

function drawTaylor() {
  if (!taylorSvgRef.value) return
  const svg = d3.select(taylorSvgRef.value)
  svg.attr('viewBox', `0 0 ${TW} ${TH}`)
  svg.selectAll('*').remove()
  const w = TW - tm.left - tm.right
  const h = TH - tm.top - tm.bottom
  const g = svg.append('g').attr('transform', `translate(${tm.left},${tm.top})`)
  svg.append('defs').append('clipPath').attr('id', 'ch12-taylor-clip')
    .append('rect').attr('width', w).attr('height', h)
  const plot = g.append('g').attr('clip-path', 'url(#ch12-taylor-clip)')

  const piRange = d3.range(-0.02, 0.1205, 0.001)
  const xSc = d3.scaleLinear().domain([-0.02, 0.12]).range([0, w])
  const ySc = d3.scaleLinear().domain([-0.02, 0.16]).range([h, 0])

  // Grid
  g.append('g').attr('class', 'grid')
    .selectAll('line').data(ySc.ticks(6)).enter().append('line')
    .attr('x1', 0).attr('x2', w).attr('y1', d => ySc(+d)).attr('y2', d => ySc(+d))
    .attr('stroke', 'var(--border)').attr('stroke-opacity', 0.5)

  // Axes
  g.append('g').attr('transform', `translate(0,${h})`).call(d3.axisBottom(xSc).ticks(7).tickFormat(d => `${(+d * 100).toFixed(0)}%`))
    .append('text').attr('x', w / 2).attr('y', 48).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text('Inflation π')
  g.append('g').call(d3.axisLeft(ySc).ticks(6).tickFormat(d => `${(+d * 100).toFixed(0)}%`))
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -52)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text('Nominal Rate i')

  // 45-degree line (Fisher line: i = π + r*)
  const fisher = piRange.map(pi => ({ pi, i: pi + rStar.value }))
  const fisherLine = d3.line<{ pi: number; i: number }>().x(d => xSc(d.pi)).y(d => ySc(d.i))
  plot.append('path').datum(fisher).attr('d', fisherLine)
    .attr('fill', 'none').attr('stroke', 'var(--border)').attr('stroke-width', 1.5)
    .attr('stroke-dasharray', '8,4')
  g.append('text').attr('x', xSc(0.10)).attr('y', ySc(0.10 + rStar.value) - 6)
    .attr('fill', 'var(--text-tertiary)').attr('font-size', 10).text('i = π + r* (Fisher)')

  // Taylor rule line
  const taylorData = piRange.map(pi => ({ pi, i: taylorRate(pi) }))
  const taylorLine = d3.line<{ pi: number; i: number }>().x(d => xSc(d.pi)).y(d => ySc(d.i))
  const ruleColor = phiPi.value > 1 ? '#4caf50' : '#e57373'
  plot.append('path').datum(taylorData).attr('d', taylorLine)
    .attr('fill', 'none').attr('stroke', ruleColor).attr('stroke-width', 2.5)

  // Same rule in a recession (output gap x = -2%): shifted down by phi_x * 2%
  const recData = piRange.map(pi => ({ pi, i: taylorRate(pi, -0.02) }))
  if (phiX.value > 0) {
    plot.append('path').datum(recData).attr('d', taylorLine)
      .attr('fill', 'none').attr('stroke', ruleColor).attr('stroke-width', 1.5)
      .attr('stroke-dasharray', '3,3').attr('opacity', 0.7)
  }

  // Stability region shading
  // Determinacy is a property of the rule's slope, not a region of the (pi, i) plane
  if (phiPi.value > 1) {
    g.append('text').attr('x', xSc(0.03)).attr('y', ySc(0.13))
      .attr('fill', '#4caf50').attr('font-size', 10).attr('font-weight', '700').text('ACTIVE RULE — φ_π > 1')
  } else {
    g.append('text').attr('x', xSc(0.03)).attr('y', ySc(0.05))
      .attr('fill', '#e57373').attr('font-size', 10).attr('font-weight', '700').text('PASSIVE RULE — φ_π < 1')
  }

  // Equilibrium point
  const eqPi = piStar.value
  const eqI = taylorRate(eqPi)
  g.append('circle').attr('cx', xSc(eqPi)).attr('cy', ySc(eqI)).attr('r', 7)
    .attr('fill', ruleColor).attr('stroke', '#fff').attr('stroke-width', 2)
  // label up-left of the dot: both lines rise to the right, so that corner is clear
  g.append('text').attr('x', xSc(eqPi) - 10).attr('y', ySc(eqI) - 10).attr('text-anchor', 'end')
    .attr('fill', ruleColor).attr('font-size', 11).attr('font-weight', '700')
    .text(`(π*=${(piStar.value*100).toFixed(1)}%, i=${(eqI*100).toFixed(1)}%)`)

  // Legend (bottom-right, below the lines)
  const ly = h - 34
  g.append('line').attr('x1', w - 160).attr('x2', w - 144).attr('y1', ly + 8).attr('y2', ly + 8)
    .attr('stroke', ruleColor).attr('stroke-width', 2.5)
  g.append('text').attr('x', w - 140).attr('y', ly + 12).attr('fill', 'var(--text-secondary)').attr('font-size', 10)
    .text(`Taylor rule (φ_π=${phiPi.value.toFixed(2)})`)
  if (phiX.value > 0) {
    g.append('line').attr('x1', w - 160).attr('x2', w - 144).attr('y1', ly + 24).attr('y2', ly + 24)
      .attr('stroke', ruleColor).attr('stroke-width', 1.5).attr('stroke-dasharray', '3,3')
    g.append('text').attr('x', w - 140).attr('y', ly + 28).attr('fill', 'var(--text-secondary)').attr('font-size', 10)
      .text('same rule, output gap −2%')
  }
}

watch([phiPi, phiX, rStar, piStar], drawTaylor)
onMounted(drawTaylor)

const isActive = computed(() => phiPi.value > 1)

// --- Section 2: Interest Rate Peg IRFs ---
const pegLevel = ref(0.04)
const surplusPersist = ref(0.70)
const T = 20

function computeIRFs() {
  const iBar = pegLevel.value
  const rhoS = surplusPersist.value
  const beta = 0.97, kappa = 0.15, sigma = 1.0
  const rNat = 1 / beta - 1      // steady-state real rate
  const eps = 0.01               // surplus shortfall at t = 0 (share of debt value)

  // NK model in deviations with i_t fixed at the peg:
  //   x_t = E_t x_{t+1} + sigma E_t pi_{t+1},  pi_t = beta E_t pi_{t+1} + kappa x_t
  // Bounded solution decays at the stable root of beta*l^2 - (1+beta+kappa*sigma)*l + 1 = 0.
  const a = 1 + beta + kappa * sigma
  const lambda = (a - Math.sqrt(a * a - 4 * beta)) / (2 * beta)
  // Unexpected inflation from the linearized valuation equation with i fixed:
  //   pi_0 = -sum beta^j s_j - sum_{j>=1} beta^j pi_j  =>  pi_0 = (1 - beta*lambda) * eps / (1 - beta*rhoS)
  const pi0 = (1 - beta * lambda) * eps / (1 - beta * rhoS)

  const pi: number[] = [], y: number[] = [], rate: number[] = [], s: number[] = []
  for (let t = 0; t < T; t++) {
    const piDev = pi0 * Math.pow(lambda, t)
    pi.push(iBar - rNat + piDev)                     // Fisher: inflation settles at i - r
    y.push(sigma * lambda / (1 - lambda) * piDev)    // output gap
    rate.push(iBar)
    s.push(-eps * Math.pow(rhoS, t))                 // surplus deviation (shortfall), persistence eta_s
  }
  return { pi, y, rate, s }
}

const irfs = computed(() => computeIRFs())
const irfSvgRef = ref<SVGSVGElement>()
const IW = 560, IH = 400
const im2 = { top: 26, right: 20, bottom: 40, left: 55 }
const colGap = 60, rowGap = 46   // room for the right column's y labels / next row's title

function drawIRF() {
  if (!irfSvgRef.value) return
  const svg = d3.select(irfSvgRef.value)
  svg.attr('viewBox', `0 0 ${IW} ${IH}`)
  svg.selectAll('*').remove()

  const { pi, y, rate, s } = irfs.value
  const panels = [
    { data: pi, label: 'Inflation π', color: '#C15F3C' },
    { data: y, label: 'Output gap x', color: '#26c6da' },
    { data: rate, label: 'Nominal rate i', color: '#4caf50' },
    { data: s, label: 'Surplus s̃ (deviation)', color: '#f3df31' },
  ]

  const panelW = (IW - im2.left - im2.right - colGap) / 2
  const panelH = (IH - im2.top - im2.bottom - rowGap) / 2

  panels.forEach((panel, idx) => {
    const col = idx % 2, row = Math.floor(idx / 2)
    const px = im2.left + col * (panelW + colGap)
    const py = im2.top + row * (panelH + rowGap)
    const g = svg.append('g').attr('transform', `translate(${px},${py})`)

    const xSc = d3.scaleLinear().domain([0, T - 1]).range([0, panelW])
    const ext = d3.extent(panel.data) as [number, number]
    const pad = (ext[1] - ext[0]) * 0.2 || 0.005
    const ySc = d3.scaleLinear().domain([ext[0] - pad, ext[1] + pad]).range([panelH, 0])

    g.append('g').attr('transform', `translate(0,${panelH})`)
      .call(d3.axisBottom(xSc).ticks(5).tickFormat(d => String(+d)))
    g.append('g').call(d3.axisLeft(ySc).ticks(4).tickFormat(pctFormat(ySc, 4)))

    // Zero line
    if (ext[0] < 0 && ext[1] > 0) {
      g.append('line').attr('x1', 0).attr('x2', panelW).attr('y1', ySc(0)).attr('y2', ySc(0))
        .attr('stroke', 'var(--border)').attr('stroke-dasharray', '4,3')
    }

    const lineGen = d3.line<number>().x((_, i) => xSc(i)).y(d => ySc(d)).curve(d3.curveCatmullRom)
    g.append('path').datum(panel.data).attr('d', lineGen)
      .attr('fill', 'none').attr('stroke', panel.color).attr('stroke-width', 2.2)

    g.append('text').attr('x', panelW / 2).attr('y', -6)
      .attr('fill', panel.color).attr('font-size', 11).attr('font-weight', '700')
      .attr('text-anchor', 'middle').text(panel.label)
  })

  // Peg annotation
  svg.append('text').attr('x', IW / 2).attr('y', IH - 2)
    .attr('fill', 'var(--text-tertiary)').attr('font-size', 10).attr('text-anchor', 'middle')
    .text(`Periods after a 1% surplus shortfall · peg ī = ${(pegLevel.value * 100).toFixed(1)}% · price level determined by fiscal theory`)
}

watch([irfs], drawIRF)
onMounted(drawIRF)
</script>

<template>
  <div class="chapter-page">
    <div class="chapter-header">
      <div class="chapter-number" :style="{ color }">Chapter 12</div>
      <h1 class="chapter-title">Interest Rate Targets</h1>
      <p class="chapter-subtitle">
        The Taylor principle — φ<sub>π</sub> &gt; 1 — is the cornerstone of monetary
        determinacy in New Keynesian models. But the fiscal theory offers a different
        perspective: even with a passive monetary rule (φ<sub>π</sub> &lt; 1), the price
        level can be determined if fiscal policy is "active" (non-Ricardian).
      </p>
      <ChapterKeyIntuitions :items="[
        'Taylor principle (φ_π > 1): in NK models it selects a unique locally bounded equilibrium by making all other paths explode — and it works as the sole anchor only with passive (Ricardian) fiscal policy.',
        'Interest rate pegs cause NK indeterminacy in standard models — FTPL provides unique price-level determination via the fiscal valuation equation without requiring φ_π > 1.',
        'Two determinate regimes: active monetary / passive fiscal (Taylor principle selects equilibrium) vs. passive monetary / active fiscal (FTPL selects equilibrium). Both work.',
        'Fisherian result: in rational-expectations models a permanently higher nominal rate eventually raises inflation (i = r + π in the long run). That stability comes from the rational-expectations part of the model, not from fiscal theory per se (§12.1).',
      ]" />
    </div>

    <!-- Section 1: Taylor Rule Explorer -->
    <div class="viz-section">
      <h2>Taylor Rule Explorer: Active vs. Passive Policy</h2>
      <div class="prose">
        <p>
          The rule sets the nominal rate as i<sub>t</sub> = r* + π* + φ<sub>π</sub>(π<sub>t</sub> − π*)
          + φ<sub>x</sub> x<sub>t</sub> (the book's simplest model writes i<sub>t</sub> = φπ<sub>t</sub>; Chapter 18 writes
          φ<sub>π</sub>, φ<sub>x</sub>). In a steady state the Fisher relation i = r* + π must also hold, so the rule
          crosses the Fisher line at π = π*. When φ<sub>π</sub> &gt; 1 (active) the rule is steeper than the Fisher
          line: with passive fiscal policy and a rule against explosive paths, the new-Keynesian model has a unique
          locally bounded equilibrium. When φ<sub>π</sub> &lt; 1 (passive) that model is stable but indeterminate,
          and an active fiscal policy can pin down the price level (§12.2). With an output-gap response the exact
          new-Keynesian cutoff is κ(φ<sub>π</sub> − 1) + (1 − β)φ<sub>x</sub> &gt; 0 (Chapter 17), a little below
          φ<sub>π</sub> = 1. The chart only draws the two lines; it does not solve a model.
        </p>
      </div>
      <VizEquation label="Lines drawn below" :latex="'\\begin{aligned} i_t &= r^* + \\pi^* + \\phi_\\pi(\\pi_t - \\pi^*) + \\phi_x x_t && \\text{Taylor-type rule: solid } x_t = 0,\\ \\text{dashed } x_t = -2\\% \\\\ i &= r^* + \\pi && \\text{steady-state Fisher relation (grey dashed)} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="phiPi" :min="0.00" :max="3.00" :step="0.05" label="$\phi_\pi$ (inflation coefficient)" unit="" />
          <SliderControl v-model="phiX"  :min="0.00" :max="1.50" :step="0.05" label="$\phi_x$ (output-gap coefficient)" unit="" />
          <SliderControl v-model="rStar" :min="0.00" :max="0.06" :step="0.005" label="$r^*$ (natural real rate)" unit="" />
          <SliderControl v-model="piStar" :min="0.00" :max="0.05" :step="0.005" label="$\pi^*$ (inflation target)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\phi_\\pi', name: 'Inflation coefficient', eq: 'i_t = r^* + \\pi^* + \\phi_\\pi(\\pi_t - \\pi^*) + \\phi_x x_t',
            text: 'Slope of the rule: how many points the rate rises per point of inflation. Above 1 the line is steeper than the Fisher line (green, active: determinate in the new-Keynesian model with passive fiscal policy); below 1 it is flatter (red, passive) and an active fiscal policy can select the price level.' },
          { sym: '\\phi_x', name: 'Output-gap coefficient', eq: 'i_t = r^* + \\pi^* + \\phi_\\pi(\\pi_t - \\pi^*) + \\phi_x x_t',
            text: 'How much the rate responds to the output gap $x_t$. The solid line holds $x_t = 0$; the dashed line shows the same rule in a recession ($x_t = -2\\%$), shifted down by $2\\phi_x$ points.' },
          { sym: 'r^*', name: 'Natural real rate', eq: 'i = r^* + \\pi',
            text: 'Real rate consistent with a zero output gap. It enters both lines, so raising it shifts the Fisher line and the rule up one for one, and the crossing stays at $\\pi = \\pi^*$.' },
          { sym: '\\pi^*', name: 'Inflation target', eq: 'i_t = r^* + \\pi^* + \\phi_\\pi(\\pi_t - \\pi^*) + \\phi_x x_t',
            text: 'Inflation at which the rule crosses the Fisher line (the dot). Moving it slides the crossing point along the Fisher line.' },
        ]" />

        <div
          :style="{
            background: isActive ? '#1a2e1a' : '#3a1a1a',
            border: `1px solid ${isActive ? '#4caf50' : '#e57373'}`,
            borderRadius: '6px', padding: '10px 16px', marginBottom: '12px',
            fontSize: '0.88rem', color: isActive ? '#4caf50' : '#e57373',
          }"
        >
          φ_π = {{ phiPi.toFixed(2) }} →
          {{ isActive ? 'ACTIVE (Taylor principle satisfied): with passive fiscal policy and explosive paths ruled out, the new-Keynesian model has a unique locally bounded equilibrium.' : 'PASSIVE (Taylor principle violated): the new-Keynesian model alone is indeterminate; with active fiscal policy the fiscal theory determines inflation.' }}
        </div>

        <div class="viz-chart">
          <svg ref="taylorSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Section 2: Interest Rate Peg IRFs -->
    <div class="viz-section">
      <h2>Interest Rate Peg: Impulse Responses</h2>
      <div class="prose">
        <p>
          Under a fixed nominal interest rate (i<sub>t</sub> = ī), the Taylor principle is
          absent. Here, the fiscal theory provides equilibrium selection: a surprise in fiscal
          surplus commitment shifts the price level. The four panels show the dynamic responses
          of inflation, output, the nominal rate, and the surplus to a 1% surplus shortfall at t = 0.
          Unexpected inflation decays at a rate set by price stickiness, and inflation settles at
          ī − r (Fisher) — a peg at zero simply yields slight deflation (§12.1).
        </p>
      </div>
      <VizEquation label="Model simulated below (β = 0.97, κ = 0.15, σ = 1)" :latex="'\\begin{aligned} i_t &= \\bar\\imath && \\text{peg} \\\\ x_t &= E_t x_{t+1} - \\sigma\\,(i_t - E_t \\pi_{t+1} - r) && \\text{IS (5.1), } r = 1/\\beta - 1 \\\\ \\pi_t - \\bar\\pi &= \\beta\\, E_t (\\pi_{t+1} - \\bar\\pi) + \\kappa\\, x_t && \\text{Phillips (5.2), } \\bar\\pi = \\bar\\imath - r \\\\ \\tilde s_t &= \\eta_s\\, \\tilde s_{t-1},\\ \\ \\tilde s_0 = -1\\% && \\text{surplus shortfall} \\\\ \\textstyle\\sum_{j \\ge 0} \\beta^j (\\pi_j - \\bar\\pi) &= -\\textstyle\\sum_{j \\ge 0} \\beta^j \\tilde s_j && \\text{debt valuation, } i \\text{ pegged} \\\\ \\pi_t - \\bar\\pi &= \\pi_0\\, \\lambda^t, \\ \\ \\pi_0 = \\tfrac{1-\\beta\\lambda}{1-\\beta\\eta_s}\\, 1\\% && \\text{solution} \\\\ x_t &= \\tfrac{\\sigma\\lambda}{1-\\lambda}\\, (\\pi_t - \\bar\\pi) && \\text{output gap} \\\\ \\beta\\lambda^2 - (1+\\beta+\\sigma\\kappa)\\lambda + 1 &= 0,\\ \\ \\lambda \\lt 1 && \\text{stable root} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="pegLevel" :min="0.00" :max="0.10" :step="0.005" label="$\bar\imath$ (peg level)" unit="" />
          <SliderControl v-model="surplusPersist" :min="0.10" :max="0.99" :step="0.05" label="$\eta_s$ (surplus persistence)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\bar\\imath', name: 'Interest-rate peg', eq: 'i_t = \\bar\\imath,\\quad \\bar\\pi = \\bar\\imath - r',
            text: 'Fixed nominal rate. Inflation settles at $\\bar\\imath - r$, the peg minus the real rate $r = 1/\\beta - 1 \\approx 3.1\\%$ (the Fisher relation), so a higher peg means higher long-run inflation, not lower. The peg only shifts the level; the shape of the response does not depend on it.' },
          { sym: '\\eta_s', name: 'Surplus persistence', eq: '\\tilde s_t = \\eta_s\\,\\tilde s_{t-1}',
            text: 'How slowly the 1% surplus shortfall dies out (Cochrane writes $\\eta$ for an AR(1) surplus). A more persistent shortfall lowers the present value of surpluses by more, $1/(1-\\beta\\eta_s)$, so the inflation jump $\\pi_0$ and the output boom are larger; they still decay at $\\lambda$.' },
        ]" />
        <div class="viz-chart">
          <svg ref="irfSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 12</h3>
      <EquationCard
        :latex="'i_t = r^* + \\pi^* + \\phi_\\pi (\\pi_t - \\pi^*) + \\phi_x x_t'"
        description="Taylor rule. φ_π > 1 is the Taylor principle — monetary policy must respond more than one-for-one with inflation."
        :highlighted="true"
        purpose="Prescribes how the central bank should set the nominal interest rate in response to inflation and the output gap."
        intuition="In old-Keynesian, adaptive-expectations thinking, a more than one-for-one response (phi_pi > 1) raises the real rate when inflation rises and restrains demand, while a weaker response lets inflation spiral. In new-Keynesian rational-expectations models the issue is determinacy instead: phi_pi > 1 makes all but one path explode, and with phi_pi < 1 inflation is stable but indeterminate. The fiscal theory says a passive rule, even a peg, can leave inflation stable and determinate when fiscal policy is active (§12.1–12.2)."
        notation="i_t — nominal interest rate; r* — natural (equilibrium) real rate; phi_pi — inflation response coefficient; pi_t — current inflation; pi* — inflation target; phi_x — output gap response coefficient; x_t — output gap"
      />
      <EquationCard
        :latex="'\\phi_\\pi > 1 \\text{ + passive fiscal} \\Rightarrow \\text{determinate (AM/PF)} \\quad ; \\quad \\phi_\\pi < 1 \\text{ + active fiscal} \\Rightarrow \\text{fiscal theory determines } P_t'"
        description="Taylor principle divides active monetary / passive fiscal (AMPF) from passive monetary / active fiscal (PMAF) regimes."
        purpose="Classifies monetary-fiscal regime coordination by the inflation response coefficient."
        intuition="Active monetary policy (phi_pi > 1) pins down inflation only if fiscal policy passively adjusts surpluses to satisfy the government budget constraint at any price level. If fiscal policy is active — surpluses do not adjust — then monetary policy must be passive (phi_pi < 1), and the fiscal valuation equation determines the price level instead."
        notation="phi_pi — Taylor rule inflation coefficient; AM/PF — active monetary / passive fiscal regime; P_t — price level"
      />
      <EquationCard
        :latex="'i_t = \\bar{\\imath} \\implies P_t = \\frac{B_{t-1}}{E_t \\sum_{j} \\beta^j s_{t+j}}'"
        description="Under a peg, fiscal theory uniquely determines the price level from government debt and expected surpluses."
        purpose="Demonstrates that an interest rate peg is stable and determinate under fiscal theory."
        intuition="Classic monetarist doctrine holds that pegging the interest rate leads to unstable or indeterminate inflation. Fiscal theory overturns this: even with a fixed nominal rate, the price level is uniquely determined by the ratio of inherited government debt to the present value of expected surpluses. The Fisher equation pins expected inflation; fiscal policy pins the level."
        notation="i_t — nominal interest rate; i-bar — pegged rate; P_t — price level; B_{t-1} — inherited nominal government debt; s_{t+j} — real primary surplus in period t+j; beta — discount factor"
      />
    </div>

    <AppendixNotes :chapter="12" />
    <PracticeQuestions :chapter="12" />
    <EquationDrawer :chapter="12" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
