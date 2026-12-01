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

const ACCENT = getPartColor(17)

// ── Viz 1: Old-K vs New-K IRF Comparison ────────────────────────────────────
const irfSvgRef   = ref<SVGSVGElement>()
const persistence = ref(0.7)
const policyAgg   = ref(1.5)

function simulateIRF(rho: number, phi: number) {
  const T = 24
  // Monetary policy disturbance (Cochrane §17.4.3): i_t = φπ_t + u_t,
  // u_t = ρ u_{t-1} + ε_t, with a 1% innovation ε_0 = 0.01. All series are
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

  // New-Keynesian (Cochrane 17.15–17.17): x_t = E_t x_{t+1} - σ(i_t - E_tπ_{t+1}),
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
    { label: 'Price level P', old: oldP, nw: newP },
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
    .text('Periods after a 1% disturbance u₀ (deviations from steady state)')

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
  const phiPiRange = d3.range(0, 3.05, 0.05)
  const phiXRange  = d3.range(0, 2.05, 0.05)

  const xSc = d3.scaleLinear().domain([0, 3]).range([0, iW])
  const ySc = d3.scaleLinear().domain([0, 2]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  svg.append('defs').append('clipPath').attr('id', 'ch17-det-clip')
    .append('rect').attr('width', iW).attr('height', iH)
  const plot = g.append('g').attr('clip-path', 'url(#ch17-det-clip)')

  // Build determinacy grid
  const cellW = iW / phiPiRange.length
  const cellH = iH / phiXRange.length

  phiPiRange.forEach((phi_pi) => {
    phiXRange.forEach((phi_x) => {
      const determinate = kappa * (phi_pi - 1) + (1 - beta) * phi_x > 0
      if (determinate) {
        plot.append('rect')
          .attr('x', xSc(phi_pi) - cellW / 2)
          .attr('y', ySc(phi_x) - cellH / 2)
          .attr('width', cellW + 1)
          .attr('height', cellH + 1)
          .attr('fill', ACCENT).attr('opacity', 0.18)
      }
    })
  })

  // Boundary line: phi_pi = 1 - ((1-beta)/kappa) * phi_x
  const boundaryData: [number, number][] = phiXRange
    .map((fx): [number, number] => [Math.max(0, 1 - ((1 - beta) / kappa) * fx), fx])
    .filter(([pi]) => pi >= 0 && pi <= 3)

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
        'Old Keynesian (IS-LM) has backward-looking adaptive expectations — monetary shocks have persistent real effects and inflation adjusts gradually through wage-price dynamics.',
        'New Keynesian (Calvo pricing) has rational forward-looking expectations — monetary policy works through expectation management, with current inflation tied to expected future paths.',
        'Determinacy boundary in (φ_π, φ_y) space separates regions where monetary policy alone anchors inflation from regions requiring fiscal backing to pin the equilibrium.',
        'Sticky prices create the Phillips curve trade-off — but FTPL shows fiscal policy can achieve price stability even with sticky prices, without aggressive monetary tightening.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">Old vs. New Keynesian IRF Comparison</h2>
      <p class="prose">
        A 1% monetary-policy disturbance u<sub>t</sub> in i<sub>t</sub> = φπ<sub>t</sub> + u<sub>t</sub> produces starkly
        different impulse responses depending on whether expectations are backward-looking (Old-K) or
        forward-looking (New-K). In New-K, inflation falls immediately; with persistent ρ the equilibrium
        rate i<sub>t</sub> may barely move or even fall (Cochrane §17.4.3). With φ &lt; 1 Old-K explodes, and
        New-K is indeterminate (the bounded MSV solution is shown). The vertical axes are clipped
        at ±5× the shock (±0.05): for φ near or below ρ the MSV solution is near-singular and its
        responses grow without bound, so paths that leave the range are drawn flat at the edge.
      </p>
      <VizEquation :latex="'\\underbrace{\\pi_t = \\pi_{t-1} + \\kappa x_t}_{\\text{Old Keynesian (adaptive)}} \\qquad \\text{vs} \\qquad \\underbrace{\\pi_t = \\beta\\,\\mathbb{E}_t\\pi_{t+1} + \\kappa x_t}_{\\text{New Keynesian (rational)}} \\qquad i_t = \\phi\\pi_t + u_t,\\; u_t = \\rho\\, u_{t-1} + \\varepsilon_t'" label="Phillips Curve Comparison" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="persistence" :min="0.1" :max="0.99" :step="0.01" label="Shock persistence ρ" />
          <SliderControl v-model="policyAgg"   :min="0.5" :max="3.0"  :step="0.05" label="Policy aggressiveness φ" />
          <div class="info-box">
            <strong>Old-K (dashed):</strong> Backward-looking IS and Phillips curves. Inflation responds sluggishly.<br><br>
            <strong>New-K (solid):</strong> Forward-looking agents. Immediate disinflationary impact — price puzzle resolved.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="irfSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <ParamHints :items="[
          { sym: '\\rho', name: 'Disturbance persistence', text: 'How long the policy disturbance uₜ lasts. In the New-Keynesian model a persistent disturbance makes inflation and the interest rate fall together (Fisherian); only fairly transitory ones give the textbook rate-up, inflation-down response.' },
          { sym: '\\phi', name: 'Taylor-rule response', text: 'Reaction of the rate to inflation. In the old-Keynesian model φ > 1 stops the disinflation from spiraling (φ < 1 explodes, clipped); in the New-Keynesian model it scales the impact jump, −u/(φ − ρ + …), which blows up as φ nears ρ.' },
        ]" />
      </div>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Optimal Policy Determinacy Boundary</h2>
      <p class="prose">
        The shaded region shows parameter combinations (φ<sub>π</sub>, φ<sub>x</sub>) that yield
        a determinate (unique) equilibrium in the New-Keynesian model. The boundary shifts with
        structural parameters β and κ.
      </p>
      <VizEquation :latex="'\\phi_\\pi > 1 \\iff \\text{Taylor principle} \\implies \\text{unique determinate equilibrium}'" label="Determinacy Condition" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="betaParam"  :min="0.90" :max="0.999" :step="0.005" label="Discount factor β" />
          <SliderControl v-model="kappaParam" :min="0.01" :max="0.50"  :step="0.01"  label="Slope κ (Phillips)" />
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
          { sym: '\\beta', name: 'Discount factor', text: 'Weight on expected future inflation in the Phillips curve. The boundary is φ_π = 1 − (1−β)φ_x/κ, so as β → 1 the output-gap response stops helping and the boundary becomes the vertical line φ_π = 1.' },
          { sym: '\\kappa', name: 'Phillips-curve slope', text: 'Price flexibility. A flatter curve (small κ) makes the output-gap response count for more, tilting the boundary so a large φ_x can deliver determinacy with φ_π < 1.' },
        ]" />
      </div>
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'\\pi_t = \\beta \\mathbb{E}_t[\\pi_{t+1}] + \\kappa x_t \\quad \\text{(New-K)}'"
        tag="17.1"
        description="Forward-looking NKPC: current inflation depends on expected future inflation."
        :highlighted="true"
        purpose="Describes inflation dynamics under rational, forward-looking price setting in the New-Keynesian tradition."
        intuition="In the NK model, firms that can reset prices look ahead to expected future inflation and marginal costs. A monetary tightening that credibly lowers future inflation immediately reduces current inflation through the expectations channel. This forward-looking structure is what distinguishes NK from Old-Keynesian dynamics and resolves the 'price puzzle' in IRFs."
        notation="pi_t — inflation; beta — discount factor; E_t[pi_{t+1}] — expected future inflation; kappa — Phillips curve slope; x_t — output gap"
      />
      <EquationCard
        :latex="'\\pi_t = \\pi_{t-1} + \\kappa x_t \\quad \\text{(Old-K)}'"
        tag="17.2"
        description="Backward-looking Phillips curve: inflation depends on lagged inflation (adaptive expectations)."
        purpose="Captures the Old-Keynesian view where inflation has intrinsic inertia due to backward-looking expectations."
        intuition="Under adaptive expectations, agents extrapolate from past inflation rather than forming model-consistent forecasts. This makes inflation sluggish: a monetary tightening reduces output first, and inflation falls only gradually as past inflation fades. The resulting IRFs show the classic pattern where output leads inflation, producing the 'price puzzle' in VARs."
        notation="pi_t — current inflation; pi_{t-1} — last period's inflation (adaptive expectation pi^e_t = pi_{t-1}, Cochrane 17.1); kappa — slope of Phillips curve; x_t — output gap"
      />
      <EquationCard
        :latex="'\\text{Determinacy: } \\kappa(\\phi_\\pi - 1) + (1-\\beta)\\,\\phi_x > 0'"
        tag="17.3"
        description="Necessary and sufficient condition (for φ_π, φ_x ≥ 0) for a locally unique bounded equilibrium (Woodford, 2003; Bullard and Mitra, 2002)."
        purpose="Defines the boundary in policy-coefficient space that separates determinate from indeterminate NK equilibria."
        intuition="For the Taylor rule to pin down a unique equilibrium, the central bank must raise the real interest rate when inflation rises. The generalized Taylor principle requires phi_pi > 1 (respond more than one-for-one to inflation), but a sufficiently aggressive output gap response phi_x can compensate for a weaker inflation response. The boundary tilts with structural parameters beta and kappa."
        notation="beta — discount factor; phi_pi — Taylor rule inflation coefficient; phi_x — Taylor rule output gap coefficient; kappa — Phillips curve slope"
      />
      <EquationCard
        :latex="'i_t = \\phi_\\pi \\pi_t + \\phi_x x_t + v_t'"
        tag="17.4"
        description="Generalized Taylor rule with inflation and output gap targeting, plus exogenous shock v_t."
        purpose="Describes the central bank's systematic policy reaction function with an exogenous monetary policy shock."
        intuition="The Taylor rule decomposes monetary policy into a systematic component (reacting to inflation and output) and a surprise component v_t. Monetary policy shocks (v_t) identify the causal effect of rate changes on the economy in structural VARs. The coefficients phi_pi and phi_x determine whether the equilibrium is determinate."
        notation="i_t — nominal interest rate; phi_pi — inflation response coefficient; pi_t — inflation; phi_x — output gap response coefficient; x_t — output gap; v_t — exogenous monetary policy shock"
      />
    </section>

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
@media (max-width: 700px) { .viz-container { grid-template-columns: 1fr; } }
</style>
