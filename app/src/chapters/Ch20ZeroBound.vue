<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const ACCENT = getPartColor(20)

// ── Viz 1: ZLB — Neo-Fisherian vs. Deflation Spiral ─────────────────────────
const nkSvgRef  = ref<SVGSVGElement>()
const nfSvgRef  = ref<SVGSVGElement>()
const zlbDur    = ref(10)
const natRate   = ref(-0.02)
const fiscalStance = ref(0.5)   // 0 = passive, 1 = active fiscal

function simNKatZLB(zlbT: number, rStar: number, fiscal: number) {
  const T = 40
  const beta = 0.99, kappa = 0.1

  const pi: number[]   = new Array(T).fill(0)
  const xg: number[]   = new Array(T).fill(0)
  const nom: number[]  = new Array(T).fill(0)

  // Post-ZLB: recovery
  for (let t = zlbT; t < T; t++) {
    const decay = Math.exp(-(t - zlbT) * 0.3)
    pi[t]  = (rStar < 0 ? -rStar : 0) * 0.5 * decay * fiscal
    xg[t]  = pi[t] * 0.8
    nom[t] = Math.max(0, rStar + 1.5 * pi[t])
  }

  // ZLB region: deflationary spiral
  const deflate = rStar < 0 ? Math.abs(rStar) * 15 * (1 - fiscal) : 0
  for (let t = zlbT - 1; t >= 0; t--) {
    const w = (zlbT - t) / zlbT
    xg[t]  = -deflate * w
    pi[t]  = kappa * xg[t] + beta * pi[t + 1]
    nom[t] = 0
  }
  return { pi, xg, nom }
}

function simNeoFisherian(zlbT: number, rStar: number) {
  // Neo-Fisherian: i pegged at zero → expected inflation falls to match Fisher eq.
  // π = i - r* → if i=0, π = -r* (long-run)
  const T = 40
  const pi: number[]  = new Array(T).fill(0)
  const xg: number[]  = new Array(T).fill(0)
  const nom: number[] = new Array(T).fill(0)

  const longRunPi = -rStar  // Fisher relation at ZLB
  for (let t = 0; t < T; t++) {
    if (t < zlbT) {
      // Gradual convergence to low-inflation steady state
      const frac = t / zlbT
      pi[t]  = longRunPi * (0.3 + 0.7 * frac) // converges to low π
      xg[t]  = 0 // stable output (neo-Fisherian view)
      nom[t] = 0
    } else {
      // Continue smoothly from the end-of-ZLB value toward the Fisher long-run value -r*
      // (previously restarted from 0, producing a spurious drop at t = zlbT)
      const decay = Math.exp(-(t - zlbT) * 0.25)
      const piEnd = zlbT > 0 ? pi[zlbT - 1] : 0
      pi[t]  = longRunPi + (piEnd - longRunPi) * decay
      xg[t]  = 0
      nom[t] = Math.max(0, rStar + pi[t])
    }
  }
  return { pi, xg, nom }
}

function drawZLBPanel(
  el: SVGSVGElement,
  data: { pi: number[]; xg: number[]; nom: number[] },
  title: string,
  zlbT: number,
) {
  const W = el.clientWidth || 340
  const H = 280
  const m = { top: 28, right: 12, bottom: 42, left: 58 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const T    = data.pi.length
  const all  = [...data.pi, ...data.xg, ...data.nom]
  const yExt = d3.extent(all) as [number, number]
  const pad  = Math.max(Math.abs(yExt[1] - yExt[0]) * 0.15, 0.005)

  const xSc = d3.scaleLinear().domain([0, T - 1]).range([0, iW])
  const ySc = d3.scaleLinear().domain([yExt[0] - pad, yExt[1] + pad]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)

  g.append('rect').attr('x', 0).attr('y', 0).attr('width', xSc(zlbT)).attr('height', iH)
    .attr('fill', '#f3df31').attr('opacity', 0.12)
  g.append('text').attr('x', xSc(zlbT / 2)).attr('y', 10)
    .attr('text-anchor', 'middle').attr('font-size', 8.5).attr('fill', '#9a7c00').text('ZLB')

  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6).tickSize(3))
  g.append('g').call(d3.axisLeft(ySc).ticks(5).tickFormat(ySc.tickFormat(5, '%')))
  g.append('text').attr('x', iW / 2).attr('y', iH + 32)
    .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('Period t')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -46)
    .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('Rate / gap (per period)')
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc(0)).attr('y2', ySc(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

  const lineF = (arr: number[]) =>
    d3.line<number>().x((_, i) => xSc(i)).y(d => ySc(d))(arr)!

  const series = [
    { data: data.pi,  color: ACCENT,    dash: '' },
    { data: data.xg,  color: '#26c6da', dash: '' },
    { data: data.nom, color: '#ab47bc', dash: '4,3' },
  ]
  series.forEach(s => {
    g.append('path').attr('d', lineF(s.data))
      .attr('fill', 'none').attr('stroke', s.color).attr('stroke-width', 2).attr('stroke-dasharray', s.dash)
  })

  svg.append('text').attr('x', W / 2).attr('y', 18)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('font-weight', '700')
    .attr('fill', 'var(--text-primary)').text(title)
}

// ── Viz 2: Fiscal Resolution of Liquidity Trap ──────────────────────────────
const fiscSvgRef    = ref<SVGSVGElement>()
const stimulusSize  = ref(0.03)

function simFiscalResolution(stim: number) {
  const T = 40
  const stimStart = 5, stimEnd = 15

  const pi: number[]    = new Array(T).fill(0)
  const xg: number[]    = new Array(T).fill(0)
  const nom: number[]   = new Array(T).fill(0)
  const fisc: number[]  = new Array(T).fill(0)

  // Fiscal stimulus during ZLB
  for (let t = stimStart; t < stimEnd; t++) fisc[t] = stim
  // After stimulus, deficit gradually reduced
  for (let t = stimEnd; t < T; t++) fisc[t] = stim * Math.exp(-(t - stimEnd) * 0.3)

  // Forward-looking inflation response to fiscal expansion
  for (let t = 0; t < T; t++) {
    const fiscEffect = fisc[t] * 8  // fiscal multiplier on inflation expectations
    const decay = t < stimStart ? 0 : Math.exp(-(t - stimStart) * 0.2)
    pi[t] = Math.max(-0.01, fiscEffect * decay - 0.008 * Math.max(0, stimStart - t))
    xg[t] = pi[t] * 1.2
    nom[t] = 0  // nominal rate stays at the zero bound throughout (see prose)
  }

  return { pi, xg, nom, fisc }
}

function drawFiscalResolution() {
  const el = fiscSvgRef.value
  if (!el) return
  const W = el.clientWidth || 680
  const H = 340
  const m = { top: 24, right: 70, bottom: 44, left: 56 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const { pi, xg, nom, fisc } = simFiscalResolution(stimulusSize.value)
  const T = pi.length

  const xSc  = d3.scaleLinear().domain([0, T - 1]).range([0, iW])
  const all1  = [...pi, ...xg, ...nom]
  const yExt1 = d3.extent(all1) as [number, number]
  const pad1  = Math.max(Math.abs(yExt1[1] - yExt1[0]) * 0.15, 0.005)
  const ySc1  = d3.scaleLinear().domain([yExt1[0] - pad1, yExt1[1] + pad1]).range([iH, 0])
  const ySc2  = d3.scaleLinear().domain([0, Math.max(0.001, d3.max(fisc)! * 1.3)]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)

  // Shade fiscal stimulus period
  g.append('rect').attr('x', xSc(5)).attr('y', 0).attr('width', xSc(15) - xSc(5)).attr('height', iH)
    .attr('fill', '#4caf50').attr('opacity', 0.08)
  g.append('text').attr('x', xSc(10)).attr('y', 12)
    .attr('text-anchor', 'middle').attr('font-size', 9).attr('fill', '#2e7d32').text('Fiscal stimulus')

  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(8))
  g.append('g').call(d3.axisLeft(ySc1).ticks(5).tickFormat(ySc1.tickFormat(5, '%')))
  g.append('g').attr('transform', `translate(${iW},0)`).call(d3.axisRight(ySc2).ticks(4).tickFormat(ySc2.tickFormat(4, '%')))
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -46)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('π, x, i')
  g.append('text').attr('transform', 'rotate(90)').attr('x', iH / 2).attr('y', -(iW + 56))
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', '#2e7d32').text('Deficit (% of GDP)')
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc1(0)).attr('y2', ySc1(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

  g.append('text').attr('x', iW / 2).attr('y', iH + 36)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Period t')

  const lineF = (arr: number[], sc: d3.ScaleLinear<number, number>) =>
    d3.line<number>().x((_, i) => xSc(i)).y(d => sc(d))(arr)!

  // Fiscal deficit area
  g.append('path').datum(fisc).attr('d',
    d3.area<number>().x((_, i) => xSc(i)).y0(ySc2(0)).y1(d => ySc2(d))(fisc)!)
    .attr('fill', '#4caf50').attr('opacity', 0.18)

  const series1 = [
    { data: pi,  color: ACCENT,    dash: '',    label: 'Inflation π' },
    { data: xg,  color: '#26c6da', dash: '',    label: 'Output gap x' },
    { data: nom, color: '#ab47bc', dash: '4,3', label: 'Nominal rate i' },
  ]
  series1.forEach(s => {
    g.append('path').attr('d', lineF(s.data, ySc1))
      .attr('fill', 'none').attr('stroke', s.color).attr('stroke-width', 2).attr('stroke-dasharray', s.dash)
  })

  const leg = svg.append('g').attr('transform', `translate(${m.left + iW - 124},${m.top + 4})`)
  const allSeries = [
    ...series1,
    { data: fisc, color: '#4caf50', dash: '', label: 'Fiscal deficit (right)' },
  ]
  allSeries.forEach((s, i) => {
    leg.append('line').attr('x1', 0).attr('x2', 16).attr('y1', i * 14 + 4).attr('y2', i * 14 + 4)
      .attr('stroke', s.color).attr('stroke-width', i === 3 ? 8 : 2).attr('opacity', i === 3 ? 0.4 : 1)
      .attr('stroke-dasharray', s.dash)
    leg.append('text').attr('x', 20).attr('y', i * 14 + 8).attr('font-size', 9).attr('fill', 'var(--text-secondary)').text(s.label)
  })
}

onMounted(() => {
  drawZLBPanel(nkSvgRef.value!, simNKatZLB(zlbDur.value, natRate.value, fiscalStance.value), 'Standard NK: Deflation Jump', zlbDur.value)
  drawZLBPanel(nfSvgRef.value!, simNeoFisherian(zlbDur.value, natRate.value), 'Neo-Fisherian: Stable Low Inflation', zlbDur.value)
  drawFiscalResolution()
})

watch([zlbDur, natRate, fiscalStance], () => {
  if (nkSvgRef.value) drawZLBPanel(nkSvgRef.value, simNKatZLB(zlbDur.value, natRate.value, fiscalStance.value), 'Standard NK: Deflation Jump', zlbDur.value)
  if (nfSvgRef.value) drawZLBPanel(nfSvgRef.value, simNeoFisherian(zlbDur.value, natRate.value), 'Neo-Fisherian: Stable Low Inflation', zlbDur.value)
})
watch([stimulusSize], drawFiscalResolution)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 20</span>
      <h1 class="chapter-title">The Zero Bound</h1>
      <p class="chapter-subtitle">
        Deflation spirals, the Neo-Fisherian paradox, and how fiscal backing provides
        a coherent resolution of the zero lower bound puzzle.
      </p>
      <ChapterKeyIntuitions :items="[
        'ZLB trap: old-Keynesian models predict a deflation spiral; standard new-Keynesian models predict sunspot volatility or, with the usual equilibrium selection, a deflation jump. Neither happened — inflation was quiet at the zero bound.',
        'Neo-Fisherian paradox: raising nominal rates permanently raises inflation in the long run — the Fisher equation (i = r + π) dominates over the short-run liquidity effect.',
        'Fiscal resolution: a fiscal expansion that is NOT backed by higher future surpluses raises the price level via the valuation equation, ending deflation at the ZLB without requiring interest rate increases.',
        'Deflation spiral vs. fiscal exit: which path prevails depends entirely on the fiscal-monetary regime — FTPL provides the theoretical foundation for fiscal stimulus at the ZLB.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">ZLB Experiment: Neo-Fisherian vs. NK Deflation Jump</h2>
      <p class="prose">
        Two radically different predictions for the same policy (pegging i = 0). Standard NK
        (left) predicts a deflation jump and output slump when r* is negative, which then steadily
        improves (Cochrane §20.2.2; the unstable 'spiral' is the old-Keynesian prediction). The Neo-Fisherian view (right)
        predicts stable, low inflation because Fisher equation governs expectations.
        Fiscal backing (slider) resolves the NK spiral without changing the interest rate.
        Both panels are a stylized illustration of these qualitative predictions, not a numerical
        solution of the equations shown.
      </p>
      <VizEquation :latex="'i_t = r_t + \\mathbb{E}_t\\pi_{t+1} \\quad (\\text{Fisher equation: higher }i \\Rightarrow \\text{higher }\\pi\\text{ long-run})'" label="Fisher Equation" />
      <div class="viz-controls-row">
        <SliderControl v-model="natRate"       :min="-0.05" :max="0.05" :step="0.005" label="Natural rate r*" />
        <SliderControl v-model="zlbDur"        :min="2"     :max="20"   :step="1"     label="ZLB duration" />
        <SliderControl v-model="fiscalStance"  :min="0"     :max="1"    :step="0.05"  label="Fiscal backing (0=passive, 1=active)" />
      </div>
      <ParamHints :items="[
        { sym: 'r^*', name: 'Natural rate', text: 'Real rate the economy needs during the trap. Negative values open the zero-bound problem: the left panel shows a deflation jump and output slump, the right panel inflation settling near −r*. At r* ≥ 0 the NK panel stays flat.' },
        { sym: 'T', name: 'ZLB duration', text: 'Number of periods the nominal rate is stuck at zero (yellow band). A longer trap deepens the NK slump, since deflation builds up backward from the end date, and stretches the neo-Fisherian adjustment.' },
        { sym: 'f', name: 'Fiscal backing', text: 'How far fiscal policy refuses to back a deflation (0 = passive, 1 = active). Higher values shrink the NK deflation jump and add a post-trap inflation bump; the neo-Fisherian panel does not depend on it.' },
      ]" />
      <div class="dual-chart">
        <div class="viz-chart">
          <svg ref="nkSvgRef" style="width:100%; height:auto;"></svg>
          <div class="legend-row">
            <span class="leg-item" style="color:v-bind(ACCENT)">— Inflation</span>
            <span class="leg-item" style="color:#26c6da">— Output gap</span>
            <span class="leg-item" style="color:#ab47bc">--- Nominal rate</span>
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="nfSvgRef" style="width:100%; height:auto;"></svg>
          <div class="legend-row">
            <span class="leg-item" style="color:v-bind(ACCENT)">— Inflation</span>
            <span class="leg-item" style="color:#26c6da">— Output gap</span>
            <span class="leg-item" style="color:#ab47bc">--- Nominal rate</span>
          </div>
        </div>
      </div>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Fiscal Resolution of the Liquidity Trap</h2>
      <p class="prose">
        A fiscal expansion (green shading) raises inflation expectations at the zero lower bound,
        escaping the deflationary trap. The nominal rate remains zero; it is the fiscal commitment
        that anchors expectations. The escape is gradual — inflation rises, output recovers.
        The paths are a stylized illustration of the qualitative prediction, not a numerical
        solution of the equation shown.
      </p>
      <VizEquation :latex="'\\dfrac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} \\quad (\\text{fiscal expansion lowers }\\mathbb{E}[s] \\Rightarrow P_t\\text{ rises})'" label="Fiscal ZLB Exit" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="stimulusSize" :min="0.005" :max="0.08" :step="0.005" label="Fiscal stimulus size" />
          <div class="info-box">
            Green shaded region: fiscal stimulus active. Green area chart: deficit path.
            FTPL: lower expected future surpluses raise the price level immediately via the valuation equation.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="fiscSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
      <ParamHints :items="[
        { sym: 's', name: 'Fiscal stimulus size', text: 'Deficit per period (share of GDP) during periods 5–15, unbacked by future surpluses. A larger stimulus scales up the jump in inflation and the output gap at the start of the stimulus.' },
      ]" />
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'i_t = r^* + \\mathbb{E}_t[\\pi_{t+1}] \\quad \\text{(Fisher equation)}'"
        tag="20.1"
        description="Fisher equation: nominal rate = real rate + expected inflation. At ZLB: i=0 → E[π] = -r*."
        :highlighted="true"
        purpose="Links nominal interest rates, real rates, and expected inflation -- the key equilibrium relation that drives zero-bound paradoxes."
        intuition="The Fisher equation is an equilibrium condition, not a causal mechanism. At the zero lower bound (i=0), it implies expected inflation must equal minus the natural real rate. If r* is negative, this means positive inflation -- the Neo-Fisherian result. The standard NK view and the Neo-Fisherian view agree on this equation but disagree on the adjustment dynamics."
        notation="i_t — nominal interest rate; r* — natural real interest rate; E_t[pi_{t+1}] — expected inflation"
      />
      <EquationCard
        :latex="'i_t = 0 \\Rightarrow \\mathbb{E}_t[\\pi_{t+1}] = -r^*_t'"
        tag="20.2"
        description="Neo-Fisherian implication: pegging i=0 anchors inflation at -r*. If r*<0, inflation is positive."
        purpose="Derives the long-run inflation outcome when the nominal rate is pegged at zero, yielding the Neo-Fisherian prediction."
        intuition="If the central bank pegs i=0 permanently, the Fisher equation pins down long-run expected inflation at -r*. With a negative natural rate, this implies positive inflation, not deflation. This contradicts the standard NK prediction of a deflationary spiral. The resolution depends on fiscal policy: without fiscal backing, the NK model has multiple equilibria at the ZLB; with it, the fiscal theory selects one."
        notation="i_t — nominal interest rate (pegged at zero); E_t[pi_{t+1}] — expected inflation; r*_t — natural real interest rate"
      />
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        tag="20.3"
        description="Fiscal resolution: a decrease in expected surpluses raises P_t, generating the inflation needed to escape the trap."
        purpose="Shows how fiscal policy resolves the zero-bound puzzle by directly determining the price level through the government debt valuation equation."
        intuition="At the ZLB, monetary policy is stuck. But the fiscal valuation equation still operates: a fiscal expansion that lowers expected future surpluses raises P_t, generating inflation without any change in the nominal rate. This is the fiscal theory's resolution of the liquidity trap -- the escape comes from fiscal commitments, not forward guidance about future interest rates."
        notation="B_{t-1} — nominal government debt; P_t — price level; s_{t+j} — real primary surplus in future period t+j; beta — discount factor"
      />
    </section>

    <EquationDrawer :chapter="20" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-controls-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin: 12px 0; }
.dual-chart { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 12px; }
.viz-container { display: grid; grid-template-columns: 260px 1fr; gap: 24px; align-items: start; margin-top: 16px; }
.viz-controls { display: flex; flex-direction: column; gap: 4px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.dual-chart .viz-chart { flex-direction: column; }
.legend-row { display: flex; gap: 12px; flex-wrap: wrap; font-size: 0.8rem; margin-top: 6px; }
.leg-item { font-size: 0.8rem; }
.info-box { background: var(--surface); border: 1px solid var(--border); border-radius: 6px; padding: 10px 12px; margin-top: 12px; font-size: 0.82rem; color: var(--text-secondary); line-height: 1.55; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.65; margin: 0 0 8px; }
/* content column is ~300px narrower than the viewport (sidebar) */
@media (max-width: 900px) { .viz-container { grid-template-columns: 1fr; } }
@media (max-width: 700px) { .viz-controls-row { grid-template-columns: 1fr; } .dual-chart { grid-template-columns: 1fr; } }
</style>
