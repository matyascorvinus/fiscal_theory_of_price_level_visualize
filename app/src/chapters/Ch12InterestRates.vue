<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'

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
  return rStar.value + phiPi.value * (pi - piStar.value) + phiX.value * x
}

function drawTaylor() {
  if (!taylorSvgRef.value) return
  const svg = d3.select(taylorSvgRef.value)
  svg.attr('viewBox', `0 0 ${TW} ${TH}`)
  svg.selectAll('*').remove()
  const w = TW - tm.left - tm.right
  const h = TH - tm.top - tm.bottom
  const g = svg.append('g').attr('transform', `translate(${tm.left},${tm.top})`)

  const piRange = d3.range(-0.02, 0.12, 0.001)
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
  g.append('path').datum(fisher).attr('d', fisherLine)
    .attr('fill', 'none').attr('stroke', 'var(--border)').attr('stroke-width', 1.5)
    .attr('stroke-dasharray', '8,4')
  g.append('text').attr('x', xSc(0.10)).attr('y', ySc(0.10 + rStar.value) - 6)
    .attr('fill', 'var(--text-tertiary)').attr('font-size', 10).text('i = π + r* (Fisher)')

  // Taylor rule line
  const taylorData = piRange.map(pi => ({ pi, i: taylorRate(pi) }))
  const taylorLine = d3.line<{ pi: number; i: number }>().x(d => xSc(d.pi)).y(d => ySc(d.i))
  const ruleColor = phiPi.value > 1 ? '#4caf50' : '#e57373'
  g.append('path').datum(taylorData).attr('d', taylorLine)
    .attr('fill', 'none').attr('stroke', ruleColor).attr('stroke-width', 2.5)

  // Stability region shading
  if (phiPi.value > 1) {
    // Shade above Taylor rule (determinate region)
    g.append('text').attr('x', xSc(0.06)).attr('y', ySc(0.13))
      .attr('fill', '#4caf50').attr('font-size', 10).attr('font-weight', '700').text('DETERMINATE')
    g.append('text').attr('x', xSc(-0.01)).attr('y', ySc(0.01))
      .attr('fill', '#e57373').attr('font-size', 10).attr('font-weight', '700').text('INDETERMINATE')
  } else {
    g.append('text').attr('x', xSc(0.03)).attr('y', ySc(0.05))
      .attr('fill', '#e57373').attr('font-size', 10).attr('font-weight', '700').text('PASSIVE RULE — φ_π < 1')
  }

  // Equilibrium point
  const eqPi = piStar.value
  const eqI = taylorRate(eqPi)
  g.append('circle').attr('cx', xSc(eqPi)).attr('cy', ySc(eqI)).attr('r', 7)
    .attr('fill', ruleColor).attr('stroke', '#fff').attr('stroke-width', 2)
  g.append('text').attr('x', xSc(eqPi) + 10).attr('y', ySc(eqI) - 4)
    .attr('fill', ruleColor).attr('font-size', 11).attr('font-weight', '700')
    .text(`(π*=${(piStar.value*100).toFixed(0)}%, i=${(eqI*100).toFixed(1)}%)`)

  // Legend
  g.append('line').attr('x1', w - 160).attr('x2', w - 144).attr('y1', 8).attr('y2', 8)
    .attr('stroke', ruleColor).attr('stroke-width', 2.5)
  g.append('text').attr('x', w - 140).attr('y', 12).attr('fill', 'var(--text-secondary)').attr('font-size', 10)
    .text(`Taylor rule (φ_π=${phiPi.value.toFixed(2)})`)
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
  const rho = surplusPersist.value
  const piInit = 0.05  // initial shock

  const pi: number[] = [], y: number[] = [], rate: number[] = [], s: number[] = []
  let piT = piInit, yT = 0, sT = 0.01
  const beta = 0.97, kappa = 0.15, sigma = 1.0

  for (let t = 0; t < T; t++) {
    const surplusShock = sT
    // Under peg: i fixed at iBar
    // IS: y_t = E[y_{t+1}] - sigma*(i - E[pi_{t+1}])
    const EpiNext = piT * rho
    const EyNext = yT * 0.8
    const yNew = EyNext - sigma * (iBar - EpiNext)
    // PC: pi_t = beta*E[pi_{t+1}] + kappa*y_t
    const piNew = beta * EpiNext + kappa * yT - surplusShock * 0.3
    sT *= rho
    pi.push(piT)
    y.push(yT)
    rate.push(iBar)
    s.push(surplusShock)
    piT = piNew
    yT = yNew
  }
  return { pi, y, rate, s }
}

const irfs = computed(() => computeIRFs())
const irfSvgRef = ref<SVGSVGElement>()
const IW = 560, IH = 360
const im2 = { top: 20, right: 20, bottom: 40, left: 55 }

function drawIRF() {
  if (!irfSvgRef.value) return
  const svg = d3.select(irfSvgRef.value)
  svg.attr('viewBox', `0 0 ${IW} ${IH}`)
  svg.selectAll('*').remove()

  const { pi, y, rate, s } = irfs.value
  const periods = Array.from({ length: T }, (_, i) => i)
  const panels = [
    { data: pi, label: 'Inflation π', color: '#C15F3C' },
    { data: y, label: 'Output gap y', color: '#26c6da' },
    { data: rate, label: 'Nominal rate i', color: '#4caf50' },
    { data: s, label: 'Surplus s', color: '#f3df31' },
  ]

  const panelW = (IW - im2.left - im2.right) / 2 - 10
  const panelH = (IH - im2.top - im2.bottom) / 2 - 10

  panels.forEach((panel, idx) => {
    const col = idx % 2, row = Math.floor(idx / 2)
    const px = im2.left + col * (panelW + 20)
    const py = im2.top + row * (panelH + 30)
    const g = svg.append('g').attr('transform', `translate(${px},${py})`)

    const xSc = d3.scaleLinear().domain([0, T - 1]).range([0, panelW])
    const ext = d3.extent(panel.data) as [number, number]
    const pad = (ext[1] - ext[0]) * 0.2 || 0.005
    const ySc = d3.scaleLinear().domain([ext[0] - pad, ext[1] + pad]).range([panelH, 0])

    g.append('g').attr('transform', `translate(0,${panelH})`)
      .call(d3.axisBottom(xSc).ticks(5).tickFormat(d => String(+d)))
    g.append('g').call(d3.axisLeft(ySc).ticks(4).tickFormat(d => `${(+d * 100).toFixed(1)}%`))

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
    .text(`Interest rate peg ī = ${(pegLevel.value * 100).toFixed(1)}% — price level determined by fiscal theory`)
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
        'Taylor principle (φ_π > 1): aggressive response to inflation stabilizes prices in NK models — but requires passive (Ricardian) fiscal policy to work as the sole anchor.',
        'Interest rate pegs cause NK indeterminacy in standard models — FTPL provides unique price-level determination via the fiscal valuation equation without requiring φ_π > 1.',
        'Two determinate regimes: active monetary / passive fiscal (Taylor principle selects equilibrium) vs. passive monetary / active fiscal (FTPL selects equilibrium). Both work.',
        'Neo-Fisherian result: higher permanent nominal rates eventually raise inflation (the Fisher equation i = r + π holds in the long run, regardless of short-run dynamics).',
      ]" />
    </div>

    <!-- Section 1: Taylor Rule Explorer -->
    <div class="viz-section">
      <h2>Taylor Rule Explorer: Active vs. Passive Policy</h2>
      <div class="prose">
        <p>
          The Taylor rule sets the nominal rate as i<sub>t</sub> = r* + φ<sub>π</sub>(π<sub>t</sub> − π*)
          + φ<sub>x</sub> x<sub>t</sub>. When φ<sub>π</sub> &gt; 1 (active monetary policy),
          the rule crosses the Fisher line from below — each point has a unique stable equilibrium.
          When φ<sub>π</sub> &lt; 1 (passive), multiple equilibria exist and fiscal policy must
          pin down the price level.
        </p>
      </div>
      <VizEquation :latex="'i_t = r^* + \\phi_\\pi(\\pi_t - \\pi^*) + \\phi_y x_t \\quad (\\phi_\\pi > 1 \\Rightarrow \\text{determinacy})'" label="Taylor Rule" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="phiPi" :min="0.00" :max="3.00" :step="0.05" label="φ_π — inflation coefficient" unit="" />
          <SliderControl v-model="phiX"  :min="0.00" :max="1.50" :step="0.05" label="φ_x — output gap coefficient" unit="" />
          <SliderControl v-model="rStar" :min="0.00" :max="0.06" :step="0.005" label="r* — natural rate" unit="" />
          <SliderControl v-model="piStar" :min="0.00" :max="0.05" :step="0.005" label="π* — inflation target" unit="" />
        </div>

        <div
          :style="{
            background: isActive ? '#1a2e1a' : '#3a1a1a',
            border: `1px solid ${isActive ? '#4caf50' : '#e57373'}`,
            borderRadius: '6px', padding: '10px 16px', marginBottom: '12px',
            fontSize: '0.88rem', color: isActive ? '#4caf50' : '#e57373',
          }"
        >
          φ_π = {{ phiPi.toFixed(2) }} →
          {{ isActive ? 'ACTIVE (Taylor principle satisfied): unique equilibrium. Monetary policy determines inflation.' : 'PASSIVE (Taylor principle violated): indeterminate. Fiscal theory must determine price level.' }}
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
          of inflation, output, the nominal rate, and the surplus to an initial shock.
        </p>
      </div>
      <VizEquation :latex="'i_t = \\bar{\\imath} \\implies \\pi_t \\text{ indeterminate (NK) or } P_t = B_{t-1}/\\mathbb{E}\\sum \\beta^j s_{t+j} \\text{ (FTPL)}'" label="Interest Rate Peg" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="pegLevel" :min="0.00" :max="0.10" :step="0.005" label="Peg level ī" unit="" />
          <SliderControl v-model="surplusPersist" :min="0.10" :max="0.99" :step="0.05" label="Surplus persistence ρ" unit="" />
        </div>
        <div class="viz-chart">
          <svg ref="irfSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 12</h3>
      <EquationCard
        :latex="'i_t = r^* + \\phi_\\pi (\\pi_t - \\pi^*) + \\phi_x x_t'"
        tag="TR"
        description="Taylor rule. φ_π > 1 is the Taylor principle — monetary policy must respond more than one-for-one with inflation."
        :highlighted="true"
        purpose="Prescribes how the central bank should set the nominal interest rate in response to inflation and the output gap."
        intuition="When inflation rises above target, the central bank raises the nominal rate more than one-for-one (phi_pi > 1), increasing the real interest rate and restraining demand. If it responds less than one-for-one, the real rate falls with inflation, creating a destabilizing feedback loop that requires fiscal theory to pin down the price level."
        notation="i_t — nominal interest rate; r* — natural (equilibrium) real rate; phi_pi — inflation response coefficient; pi_t — current inflation; pi* — inflation target; phi_x — output gap response coefficient; x_t — output gap"
      />
      <EquationCard
        :latex="'\\phi_\\pi > 1 \\iff \\text{determinate (AM/PF)} \\quad ; \\quad \\phi_\\pi < 1 \\iff \\text{fiscal theory determines } P_t'"
        tag="TP"
        description="Taylor principle divides active monetary / passive fiscal (AMPF) from passive monetary / active fiscal (PMAF) regimes."
        purpose="Classifies monetary-fiscal regime coordination by the inflation response coefficient."
        intuition="Active monetary policy (phi_pi > 1) pins down inflation only if fiscal policy passively adjusts surpluses to satisfy the government budget constraint at any price level. If fiscal policy is active — surpluses do not adjust — then monetary policy must be passive (phi_pi < 1), and the fiscal valuation equation determines the price level instead."
        notation="phi_pi — Taylor rule inflation coefficient; AM/PF — active monetary / passive fiscal regime; P_t — price level"
      />
      <EquationCard
        :latex="'i_t = \\bar{\\imath} \\implies P_t = \\frac{B_{t-1}}{E_t \\sum_{j} \\beta^j s_{t+j}}'"
        tag="PEG"
        description="Under a peg, fiscal theory uniquely determines the price level from government debt and expected surpluses."
        purpose="Demonstrates that an interest rate peg is stable and determinate under fiscal theory."
        intuition="Classic monetarist doctrine holds that pegging the interest rate leads to unstable or indeterminate inflation. Fiscal theory overturns this: even with a fixed nominal rate, the price level is uniquely determined by the ratio of inherited government debt to the present value of expected surpluses. The Fisher equation pins expected inflation; fiscal policy pins the level."
        notation="i_t — nominal interest rate; i-bar — pegged rate; P_t — price level; B_{t-1} — inherited nominal government debt; s_{t+j} — real primary surplus in period t+j; beta — discount factor"
      />
    </div>

    <EquationDrawer :chapter="12" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
