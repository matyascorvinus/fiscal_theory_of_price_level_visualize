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

const ACCENT = getPartColor(17)

// ── Viz 1: Old-K vs New-K IRF Comparison ────────────────────────────────────
const irfSvgRef   = ref<SVGSVGElement>()
const persistence = ref(0.7)
const policyAgg   = ref(1.5)

function simulateIRF(rho: number, phi: number) {
  const T = 24
  // Monetary policy disturbance (Cochrane §17.4.3): i_t = φπ_t + u_{i,t},
  // u_{i,t} = η u_{i,t-1} + ε_{i,t}, with a 1% innovation ε_{i,0} = 0.01 (rho here = book's η). All series are
  // deviations from steady state (no zero-bound clamp on deviations).
  const shock = 0.01
  const sigma = 1, kappa = 0.15, beta = 0.99
  const sk = sigma * kappa
  const u = Array.from({ length: T }, (_, t) => shock * Math.pow(rho, t))

  // Old-Keynesian (Cochrane 17.3–17.4 with adaptive π^e_t = π_{t-1}):
  //   x_t = -σ(i_t - π_{t-1}),  π_t = π_{t-1} + κ x_t,  i_t = φπ_t + u_t
  //   ⇒ π_t = [(1+σκ)π_{t-1} - σκ u_t] / (1+σκφ)   (stable iff φ > 1)
  const oldPi: number[] = new Array(T).fill(0)
  const oldX: number[]  = new Array(T).fill(0)
  const oldI: number[]  = new Array(T).fill(0)
  const oldP: number[]  = new Array(T).fill(0)
  for (let t = 0; t < T; t++) {
    const piLag = t === 0 ? 0 : oldPi[t - 1]
    oldPi[t] = ((1 + sk) * piLag - sk * u[t]) / (1 + sk * phi)
    oldX[t]  = (oldPi[t] - piLag) / kappa
    oldI[t]  = phi * oldPi[t] + u[t]
    oldP[t]  = (t === 0 ? 0 : oldP[t - 1]) + oldPi[t]
  }

  // New-Keynesian (Cochrane 17.15–17.17, no IS/PC disturbances): x_t = E_t x_{t+1} - σ(i_t - E_tπ_{t+1}),
  // π_t = βE_tπ_{t+1} + κx_t, i_t = φπ_t + u_t. Bounded (MSV) solution π_t = a u_t,
  // x_t = b u_t:  a = -1 / [φ - ρ + (1-βρ)(1-ρ)/(σκ)],  b = a(1-βρ)/κ.
  // Inflation responds most on impact; i_t = (φa + 1)u_t can fall (Cochrane eq. A1.87).
  let D = phi - rho + (1 - beta * rho) * (1 - rho) / sk
  if (Math.abs(D) < 1e-6) D = D < 0 ? -1e-6 : 1e-6
  const a = -1 / D
  const b = a * (1 - beta * rho) / kappa
  const newPi: number[] = new Array(T).fill(0)
  const newX: number[]  = new Array(T).fill(0)
  const newI: number[]  = new Array(T).fill(0)
  const newP: number[]  = new Array(T).fill(0)
  for (let t = 0; t < T; t++) {
    newPi[t] = a * u[t]
    newX[t]  = b * u[t]
    newI[t]  = phi * newPi[t] + u[t]
    newP[t]  = (t === 0 ? 0 : newP[t - 1]) + newPi[t]
  }

  return { oldPi, oldX, oldI, oldP, newPi, newX, newI, newP }
}

function drawIRF() {
  const el = irfSvgRef.value
  if (!el) return
  const W  = el.clientWidth || 740
  const H  = 480
  const nRows = 2, nCols = 2
  const m  = { top: 14, right: 10, bottom: 32, left: 44 }
  const pH = (H - 24) / nRows
  const pW = W / nCols

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const { oldPi, oldX, oldI, oldP, newPi, newX, newI, newP } =
    simulateIRF(persistence.value, policyAgg.value)

  const panels = [
    { label: 'Inflation π', old: oldPi, nw: newPi },
    { label: 'Output gap x', old: oldX, nw: newX },
    { label: 'Interest rate i', old: oldI, nw: newI },
    { label: 'Log price level p', old: oldP, nw: newP },
  ]

  const T = oldPi.length

  panels.forEach((panel, idx) => {
    const col = idx % nCols
    const row = Math.floor(idx / nCols)
    const ox = col * pW + m.left
    const oy = 24 + row * pH + m.top            // 24px band for the shared legend
    const iW = pW - m.left - m.right
    const iH = pH - m.top - m.bottom

    const g = svg.append('g').attr('transform', `translate(${ox},${oy})`)

    // Clamp the y-axis at ±5× the 1% shock: for φ < ρ the MSV denominator
    // φ − ρ + (1−βρ)(1−ρ)/(σκ) nears zero and π_0 can reach tens of times the shock.
    const Y_CAP = 0.05
    const cap  = (v: number) => Math.max(-Y_CAP, Math.min(Y_CAP, v))
    const all  = [...panel.old, ...panel.nw].map(cap)
    const yExt = d3.extent(all) as [number, number]
    const pad  = Math.max(Math.abs(yExt[1] - yExt[0]) * 0.15, 0.002)

    const xSc = d3.scaleLinear().domain([0, T - 1]).range([0, iW])
    const ySc = d3.scaleLinear().domain([yExt[0] - pad, yExt[1] + pad]).range([iH, 0])

    g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6).tickSize(3))
    g.append('g').call(d3.axisLeft(ySc).ticks(4).tickFormat(pctFormat(ySc, 4)))
    if ([...panel.old, ...panel.nw].some(v => Math.abs(v) > Y_CAP)) {
      g.append('text').attr('x', iW - 2).attr('y', 10).attr('text-anchor', 'end')
        .attr('font-size', 9).attr('fill', '#e57373').text('off scale: clipped at ±5%')
    }
    g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc(0)).attr('y2', ySc(0))
      .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

    const line = d3.line<number>().x((_, i) => xSc(i)).y(d => ySc(cap(d)))

    // Old-K (dashed orange)
    g.append('path').datum(panel.old).attr('d', line)
      .attr('fill', 'none').attr('stroke', '#C15F3C').attr('stroke-width', 2).attr('stroke-dasharray', '5,3')
    // New-K (solid accent)
    g.append('path').datum(panel.nw).attr('d', line)
      .attr('fill', 'none').attr('stroke', ACCENT).attr('stroke-width', 2)

    g.append('text').attr('x', iW / 2).attr('y', -6)
      .attr('text-anchor', 'middle').attr('font-size', 11).attr('font-weight', '600')
      .attr('fill', 'var(--text-primary)').text(panel.label)
  })

  // Global legend
  svg.append('text').attr('x', W / 2).attr('y', H - 3).attr('text-anchor', 'middle')
    .attr('font-size', 10).attr('fill', 'var(--text-tertiary)')
    .text('Periods after a 1% innovation ε_i,0 (deviations from steady state)')

  const leg = svg.append('g').attr('transform', `translate(${W / 2 - 160}, 8)`)
  leg.append('line').attr('x1', 0).attr('x2', 20).attr('y1', 6).attr('y2', 6)
    .attr('stroke', '#C15F3C').attr('stroke-width', 2).attr('stroke-dasharray', '5,3')
  leg.append('text').attr('x', 24).attr('y', 10).attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('Old-Keynesian (backward)')
  leg.append('line').attr('x1', 180).attr('x2', 200).attr('y1', 6).attr('y2', 6)
    .attr('stroke', ACCENT).attr('stroke-width', 2)
  leg.append('text').attr('x', 204).attr('y', 10).attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('New-Keynesian (forward)')
}

// ── Viz 2: Optimal Policy Determinacy Boundary ─────────────────────────────
const detSvgRef = ref<SVGSVGElement>()
const betaParam = ref(0.99)
const kappaParam = ref(0.10)

function drawDeterminacy() {
  const el = detSvgRef.value
  if (!el) return
  const W = el.clientWidth || 520
  const H = 420
  const m = { top: 30, right: 30, bottom: 52, left: 56 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const beta  = betaParam.value
  const kappa = kappaParam.value

  // Determinacy of x_t = E_t x_{t+1} - σ(i_t - E_tπ_{t+1}), π_t = βE_tπ_{t+1} + κx_t,
  // i_t = φ_π π_t + φ_x x_t (Woodford 2003 Prop. 4.3; Bullard–Mitra 2002), φ's ≥ 0:
  //   κ(φ_π - 1) + (1-β)φ_x > 0   ⇔   φ_π > 1 - ((1-β)/κ) φ_x    (independent of σ)
  const phiXRange  = d3.range(0, 2.05, 0.05)

  const xSc = d3.scaleLinear().domain([0, 3]).range([0, iW])
  const ySc = d3.scaleLinear().domain([0, 2]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  svg.append('defs').append('clipPath').attr('id', 'ch17-det-clip')
    .append('rect').attr('width', iW).attr('height', iH)
  const plot = g.append('g').attr('clip-path', 'url(#ch17-det-clip)')

  // Determinate region as one polygon (a grid of translucent cells left seams and a
  // staircase edge). Points left of φ_π = 0 are removed by the clip path.
  const c = (1 - beta) / kappa
  const boundaryData: [number, number][] = phiXRange.map((fx): [number, number] => [1 - c * fx, fx])
  const region: [number, number][] = [...boundaryData, [3.2, 2.05], [3.2, 0]]
  plot.append('path')
    .datum(region)
    .attr('d', d3.line<[number, number]>().x(d => xSc(d[0])).y(d => ySc(d[1]))(region) + 'Z')
    .attr('fill', ACCENT).attr('opacity', 0.18)

  plot.append('path')
    .datum(boundaryData)
    .attr('d', d3.line<[number, number]>().x(d => xSc(d[0])).y(d => ySc(d[1])))
    .attr('fill', 'none').attr('stroke', ACCENT).attr('stroke-width', 2.2)

  // Taylor principle line (phi_pi = 1)
  g.append('line').attr('x1', xSc(1)).attr('x2', xSc(1)).attr('y1', 0).attr('y2', iH)
    .attr('stroke', '#888').attr('stroke-width', 1.2).attr('stroke-dasharray', '5,3')
  g.append('text').attr('x', xSc(1) + 4).attr('y', 16)
    .attr('font-size', 9.5).attr('fill', '#888').text('φ_π = 1')

  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6))
  g.append('g').call(d3.axisLeft(ySc).ticks(5))
  g.append('text').attr('x', iW / 2).attr('y', iH + 40)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('φ_π (inflation response)')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -44)
    .attr('text-anchor', 'middle').attr('font-size', 12).attr('fill', 'var(--text-secondary)').text('φ_x (output gap response)')

  // Labels
  g.append('text').attr('x', xSc(2.2)).attr('y', ySc(1.5))
    .attr('font-size', 11).attr('fill', ACCENT).attr('font-weight', '600')
    .attr('text-anchor', 'middle').text('DETERMINATE')
  // Place the label inside the indeterminate region (it shrinks to nothing for small κ / β)
  const bnd = 1 - ((1 - beta) / kappa) * 0.08
  if (bnd > 0.45) {
    g.append('text').attr('x', xSc(bnd / 2)).attr('y', ySc(0.08) - 4)
      .attr('font-size', 11).attr('fill', '#888').attr('font-weight', '600')
      .attr('text-anchor', 'middle').text('INDETERMINATE')
  }

  g.append('text').attr('x', iW / 2).attr('y', -12)
    .attr('text-anchor', 'middle').attr('font-size', 11.5).attr('font-weight', '700')
    .attr('fill', 'var(--text-primary)').text(`β = ${beta.toFixed(3)},  κ = ${kappa.toFixed(2)}`)
}

onMounted(() => { drawIRF(); drawDeterminacy() })
watch([persistence, policyAgg], drawIRF)
watch([betaParam, kappaParam], drawDeterminacy)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 17</span>
      <h1 class="chapter-title">Keynesian Sticky Prices</h1>
      <p class="chapter-subtitle">
        Old vs. New Keynesian impulse responses to monetary shocks, and the
        determinacy boundary in policy-coefficient space.
      </p>
      <ChapterKeyIntuitions :items="[
        'Old-Keynesian (adaptive expectations, π^e_t = π_{t−1}): a peg is unstable but determinate, and a rule with φ > 1 stabilizes it. Higher rates lower inflation by lowering demand (§17.1, 17.3).',
        'New-Keynesian (rational expectations, π^e_t = E_tπ_{t+1}): a peg is stable but indeterminate, and φ > 1 deliberately destabilizes the economy so that a rule against explosions selects one equilibrium. One moved subscript flips stability and determinacy.',
        'In the full NK model the response to a monetary disturbance depends on its persistence η: persistent disturbances give Fisherian co-movement of rates and inflation; only transitory ones give the textbook rate-up, inflation-down response (§17.4.3).',
        'Determinacy is a property of the whole system’s eigenvalues, not just φ: an output-gap response φ_x widens the determinate region a little. Outside it, active fiscal policy can select the equilibrium instead (§17.5.2).',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">Old vs. New Keynesian IRF Comparison</h2>
      <p class="prose">
        A 1% monetary-policy disturbance u<sub>i,t</sub> in i<sub>t</sub> = φπ<sub>t</sub> + u<sub>i,t</sub> produces starkly
        different impulse responses depending on whether expectations are backward-looking (Old-K: the book's
        simple adaptive model with a static IS curve, §17.1–17.3) or forward-looking (New-K: the full
        three-equation model, §17.4). In New-K, inflation falls immediately; with persistent η the equilibrium
        rate i<sub>t</sub> may barely move or even fall (§17.4.3). With φ &lt; 1 Old-K explodes, and
        New-K is indeterminate (the bounded minimum-state-variable solution is shown). The vertical axes are clipped
        at ±5× the shock (±0.05): where the New-K denominator below nears zero (φ a little below η) the
        responses grow without bound, so paths that leave the range are drawn flat at the edge.
      </p>
      <VizEquation label="Models simulated below (σ = 1, κ = 0.15, β = 0.99)" :latex="'\\begin{aligned} i_t &= \\phi\\, \\pi_t + u_{i,t} && \\text{rule, both models} \\\\ u_{i,t} &= \\eta\\, u_{i,t-1} + \\varepsilon_{i,t},\\ \\ \\varepsilon_{i,0} = 1\\% && \\text{disturbance (§17.4.3)} \\\\ x_t &= -\\sigma\\,(i_t - \\pi_{t-1}) && \\text{old-K IS (17.3), } \\pi^e_t = \\pi_{t-1} \\\\ \\pi_t &= \\pi_{t-1} + \\kappa\\, x_t && \\text{old-K Phillips (17.4)} \\\\ \\Rightarrow \\pi_t &= \\tfrac{1+\\sigma\\kappa}{1+\\sigma\\kappa\\phi}\\, \\pi_{t-1} - \\tfrac{\\sigma\\kappa}{1+\\sigma\\kappa\\phi}\\, u_{i,t} && \\text{old-K (17.10), dashed} \\\\ x_t &= E_t x_{t+1} - \\sigma\\,(i_t - E_t \\pi_{t+1}) && \\text{new-K IS (5.1)} \\\\ \\pi_t &= \\beta\\, E_t \\pi_{t+1} + \\kappa\\, x_t && \\text{new-K Phillips (5.2)} \\\\ \\Rightarrow \\pi_t &= \\tfrac{-u_{i,t}}{\\phi - \\eta + (1-\\beta\\eta)(1-\\eta)/(\\sigma\\kappa)},\\ \\ x_t = \\tfrac{1-\\beta\\eta}{\\kappa}\\, \\pi_t && \\text{new-K bounded solution, solid} \\\\ p_t &= p_{t-1} + \\pi_t && \\text{log price level} \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="persistence" :min="0.1" :max="0.99" :step="0.01" label="$\eta$ (disturbance persistence)" />
          <SliderControl v-model="policyAgg"   :min="0.5" :max="3.0"  :step="0.05" label="$\phi$ (response to inflation)" />
          <div class="info-box">
            <strong>Old-K (dashed):</strong> Backward-looking IS and Phillips curves. Inflation responds sluggishly.<br><br>
            <strong>New-K (solid):</strong> Forward-looking IS and Phillips curves. Inflation jumps down on impact and then follows the disturbance.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="irfSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <ParamHints :items="[
          { sym: '\\eta', name: 'Disturbance persistence', eq: 'u_{i,t} = \\eta\\, u_{i,t-1} + \\varepsilon_{i,t}',
            text: 'How long the policy disturbance $u_{i,t}$ lasts (the book writes $\\eta$). In the New-Keynesian model a persistent disturbance makes inflation and the interest rate fall together (Fisherian); only fairly transitory ones give the textbook rate-up, inflation-down response. In the old-Keynesian model more persistence just drags inflation down for longer.' },
          { sym: '\\phi', name: 'Response to inflation', eq: 'i_t = \\phi\\, \\pi_t + u_{i,t}',
            text: 'Reaction of the rate to inflation. In the old-Keynesian model $\\phi \\gt 1$ makes the coefficient on $\\pi_{t-1}$ in (17.10) less than 1 and stops the disinflation from spiraling ($\\phi \\lt 1$ explodes, clipped). In the New-Keynesian model it sets the impact jump $-u_{i,0}/[\\phi - \\eta + (1-\\beta\\eta)(1-\\eta)/(\\sigma\\kappa)]$, which blows up where the denominator hits zero.' },
        ]" />
      </div>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Determinacy Boundary in Policy-Coefficient Space</h2>
      <p class="prose">
        Add an output-gap response to the rule. The shaded region shows the coefficients (φ<sub>π</sub>, φ<sub>x</sub>)
        for which the full New-Keynesian model has two explosive eigenvalues, so that, with passive fiscal
        policy and a rule against explosive paths, it has a unique locally bounded equilibrium (§17.5.2).
        Outside it, inflation is stable but indeterminate, and active fiscal policy can select the equilibrium.
        The boundary shifts with β and κ; σ drops out. (With φ<sub>x</sub> = 0, φ<sub>π</sub> is the φ of the chart above.)
      </p>
      <VizEquation label="Model and condition drawn below" :latex="'\\begin{aligned} x_t &= E_t x_{t+1} - \\sigma\\,(i_t - E_t \\pi_{t+1}) && \\text{IS curve (5.1)} \\\\ \\pi_t &= \\beta\\, E_t \\pi_{t+1} + \\kappa\\, x_t && \\text{Phillips curve (5.2)} \\\\ i_t &= \\phi_\\pi\\, \\pi_t + \\phi_x\\, x_t && \\text{rule, as (18.1) without disturbance} \\\\ \\kappa\\,(\\phi_\\pi - 1) + (1 - \\beta)\\,\\phi_x &\\gt 0 && \\text{determinacy (shaded); boundary } \\phi_\\pi = 1 - \\tfrac{1-\\beta}{\\kappa}\\phi_x \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="betaParam"  :min="0.90" :max="0.999" :step="0.005" label="$\beta$ (discount factor)" />
          <SliderControl v-model="kappaParam" :min="0.01" :max="0.50"  :step="0.01"  label="$\kappa$ (Phillips slope)" />
          <div class="info-box">
            With φ<sub>x</sub> ≥ 0 the Taylor principle (φ<sub>π</sub> &gt; 1) is sufficient but not necessary:
            a positive φ<sub>x</sub> admits some φ<sub>π</sub> &lt; 1, since the condition is
            κ(φ<sub>π</sub> − 1) + (1 − β)φ<sub>x</sub> &gt; 0. Because 1 − β is small the effect is small;
            a steeper Phillips curve (larger κ) or larger β shrinks it further.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="detSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <ParamHints :items="[
          { sym: '\\beta', name: 'Discount factor', eq: '\\kappa(\\phi_\\pi - 1) + (1-\\beta)\\phi_x \\gt 0',
            text: 'Weight on expected future inflation in the Phillips curve. The boundary is $\\phi_\\pi = 1 - (1-\\beta)\\phi_x/\\kappa$, so as $\\beta \\to 1$ the output-gap response stops helping and the boundary becomes the vertical line $\\phi_\\pi = 1$.' },
          { sym: '\\kappa', name: 'Phillips-curve slope', eq: '\\kappa(\\phi_\\pi - 1) + (1-\\beta)\\phi_x \\gt 0',
            text: 'Price flexibility. A flatter curve (small $\\kappa$) makes the output-gap response count for more, tilting the boundary so a large $\\phi_x$ can deliver determinacy with $\\phi_\\pi \\lt 1$.' },
        ]" />
      </div>
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'x_t = E_t x_{t+1} - \\sigma(i_t - \\pi_t^e)'"
        tag="17.1"
        description="IS curve with expected inflation pi^e_t: rational expectations set pi^e_t = E_t pi_{t+1} (new-Keynesian); adaptive expectations set pi^e_t = pi_{t-1} (old-Keynesian)."
        :highlighted="true"
        purpose="Lets one set of equations represent both the new- and the old-Keynesian model."
        intuition="A higher real rate i_t − pi^e_t lowers output today relative to expected future output. The simplified versions in §17.1 drop E_t x_{t+1}, giving the static IS curve (17.3) used by the old-Keynesian lines in the chart."
        notation="x_t — output gap; sigma — intertemporal substitution elasticity; i_t — nominal rate; pi^e_t — expected inflation"
      />
      <EquationCard
        :latex="'\\pi_t = \\pi_t^e + \\kappa x_t'"
        tag="17.2"
        description="Phillips curve with expected inflation pi^e_t. With pi^e_t = pi_{t-1} it is the accelerationist old-Keynesian curve pi_t = pi_{t-1} + kappa x_t used in the chart."
        purpose="Captures sticky prices: inflation exceeds expected inflation when output is above potential."
        intuition="Moving one subscript, from pi_{t-1} to E_t pi_{t+1}, flips the model's dynamics: under adaptive expectations a peg is unstable but determinate; under rational expectations it is stable but indeterminate (§17.1). (The full new-Keynesian model of the chart uses beta E_t pi_{t+1}, as in Section 5.1.)"
        notation="pi_t — inflation; pi^e_t — expected inflation; kappa — Phillips curve slope; x_t — output gap"
      />
      <EquationCard
        :latex="'\\pi_t = \\frac{1+\\sigma\\kappa}{1+\\sigma\\kappa\\phi}\\,\\pi_{t-1} - \\frac{\\sigma\\kappa}{1+\\sigma\\kappa\\phi}\\,u_{i,t}'"
        tag="17.10"
        description="Old-Keynesian equilibrium with the rule i_t = phi pi_t + u_{i,t}: phi > 1 makes the coefficient on lagged inflation less than one."
        purpose="Shows how the Taylor principle stabilizes an otherwise unstable but determinate adaptive-expectations economy."
        intuition="With phi < 1 the coefficient exceeds one and inflation spirals; with phi > 1 shocks die out because the central bank raises the real rate when inflation rises. This is the dashed path in the chart."
        notation="phi — response of the rate to inflation; u_{i,t} — monetary policy disturbance; sigma, kappa — IS and Phillips slopes"
      />
      <EquationCard
        :latex="'E_t \\pi_{t+1} = \\frac{1+\\sigma\\kappa\\phi}{1+\\sigma\\kappa}\\,\\pi_t + \\frac{\\sigma\\kappa}{1+\\sigma\\kappa}\\,u_{i,t}'"
        tag="17.11"
        description="Rational-expectations counterpart: phi > 1 makes the coefficient greater than one."
        purpose="Shows that under rational expectations the Taylor principle destabilizes a stable economy in order to make it determinate."
        intuition="With phi < 1 inflation is stable but any unexpected inflation is possible. With phi > 1 all but one path explode; ruling those out selects one equilibrium. The same rule plays opposite roles in the two models."
        notation="E_t pi_{t+1} — expected inflation; phi — response of the rate to inflation; u_{i,t} — monetary policy disturbance"
      />
      <EquationCard
        :latex="'\\kappa(\\phi_\\pi - 1) + (1-\\beta)\\,\\phi_x > 0'"
        description="Determinacy condition (for phi_pi, phi_x >= 0) of the three-equation model with i_t = phi_pi pi_t + phi_x x_t (Woodford 2003; Bullard and Mitra 2002) — the shaded region above. Not an equation numbered in the book."
        purpose="Defines the boundary in policy-coefficient space between determinate and indeterminate new-Keynesian equilibria."
        intuition="Determinacy needs two explosive eigenvalues, which is a property of the whole system, not of phi alone (§17.5.2). An output-gap response widens the determinate region, but only a little, because 1 − beta is small."
        notation="beta — discount factor; phi_pi — rule's inflation coefficient; phi_x — rule's output-gap coefficient; kappa — Phillips curve slope"
      />
    </section>

    <AppendixNotes :chapter="17" />
    <PracticeQuestions :chapter="17" />
    <EquationDrawer :chapter="17" />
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
