<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as d3 from 'd3'
import VizEquation from '../components/VizEquation.vue'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import StepAnimator from '../components/StepAnimator.vue'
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

const ACCENT = getPartColor(18)

// ── Viz 1: Adaptive vs. Rational Expectations ───────────────────────────────
const adaptSvgRef   = ref<SVGSVGElement>()
const reSvgRef      = ref<SVGSVGElement>()
const learningGain  = ref(0.05)
const animStep    = ref(0)
const isPlaying   = ref(false)
const MAX_STEPS   = 60

function runAdaptiveLearning(gain: number, steps: number) {
  // Adaptive expectations: π^e_t = π^e_{t-1} + gain * (π_{t-1} - π^e_{t-1})
  // True process: π_t = 0.3 * π^e_t + ε_t  (with RE equilibrium π* = 0)
  // RE benchmark: π^e_t = E_{t-1}π_t = 0.3 π^e_t ⇒ π^e_t = 0, so π_t = ε_t.
  // (ε is i.i.d., so no rational forecast can contain the current shock.)
  // Adaptive dynamics: π^e_t = (1 - 0.7g) π^e_{t-1} + g ε_{t-1} — E-stable for 0 < g < 2/0.7.
  const piTrue: number[]  = new Array(steps).fill(0)
  const piExp: number[]   = new Array(steps).fill(0)
  const piRE: number[]    = new Array(steps).fill(0)
  const piREActual: number[] = new Array(steps).fill(0)

  // Seed: initial mismatch
  piExp[0]  = 0.05
  piTrue[0] = 0.3 * piExp[0] + 0.01
  piREActual[0] = 0.01

  const seed = 42
  let rng = seed
  function rand() { rng = (rng * 1664525 + 1013904223) & 0xffffffff; return (rng >>> 0) / 0xffffffff - 0.5 }

  for (let t = 1; t < steps; t++) {
    const eps = rand() * 0.008
    piExp[t]  = piExp[t - 1] + gain * (piTrue[t - 1] - piExp[t - 1])
    piTrue[t] = 0.3 * piExp[t] + eps
    piRE[t] = 0
    piREActual[t] = eps
  }

  return { piTrue, piExp, piRE, piREActual }
}

function drawPanel(
  svgEl: SVGSVGElement,
  truePath: number[],
  expPath: number[],
  title: string,
  steps: number,
  color: string,
  expLabel: string,
) {
  const W = svgEl.clientWidth || 340
  const H = 284
  const m = { top: 58, right: 14, bottom: 40, left: 48 }
  const iW = W - m.left - m.right
  const iH = H - m.top - m.bottom

  const svg = d3.select(svgEl)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const display = steps > 0 ? truePath.slice(0, steps) : truePath
  const expDisp = steps > 0 ? expPath.slice(0, steps) : expPath

  const all  = [...display, ...expDisp]
  const yExt = d3.extent(all) as [number, number]
  const pad  = Math.max(Math.abs(yExt[1] - yExt[0]) * 0.2, 0.005)

  const xSc = d3.scaleLinear().domain([0, truePath.length - 1]).range([0, iW])
  const ySc = d3.scaleLinear().domain([yExt[0] - pad, yExt[1] + pad]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)
  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6).tickSize(3))
  g.append('g').call(d3.axisLeft(ySc).ticks(5).tickFormat(pctFormat(ySc, 5)))
  g.append('text').attr('x', iW / 2).attr('y', iH + 32).attr('text-anchor', 'middle')
    .attr('font-size', 10).attr('fill', 'var(--text-tertiary)').text('Period t')
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc(0)).attr('y2', ySc(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

  const line = d3.line<number>().x((_, i) => xSc(i)).y(d => ySc(d))
  g.append('path').datum(display).attr('d', line)
    .attr('fill', 'none').attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 1.5)
  g.append('path').datum(expDisp).attr('d', line)
    .attr('fill', 'none').attr('stroke', color).attr('stroke-width', 2.2)

  // Legend above the plot (inside the plot it covered the adaptive path's 5% start);
  // one row when wide, two rows when the panel is narrow (tablet widths)
  const narrow = iW < 200
  const ly1 = narrow ? -32 : -16
  g.append('line').attr('x1', 4).attr('x2', 20).attr('y1', ly1).attr('y2', ly1)
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 1.5)
  g.append('text').attr('x', 24).attr('y', ly1 + 4).attr('font-size', 9).attr('fill', 'var(--text-secondary)').text('Actual π')
  // second entry wraps under the first when the panel is narrow (tablet widths)
  const lx2 = narrow ? 4 : 84, ly2 = -16
  g.append('line').attr('x1', lx2).attr('x2', lx2 + 16).attr('y1', ly2).attr('y2', ly2)
    .attr('stroke', color).attr('stroke-width', 2.2)
  g.append('text').attr('x', lx2 + 20).attr('y', ly2 + 4).attr('font-size', 9).attr('fill', 'var(--text-secondary)').text(expLabel)

  svg.append('text').attr('x', W / 2).attr('y', 18)
    .attr('text-anchor', 'middle').attr('font-size', 11.5).attr('font-weight', '700')
    .attr('fill', 'var(--text-primary)').text(title)
}

function drawAdaptive() {
  const el = adaptSvgRef.value
  if (!el) return
  const { piTrue, piExp } = runAdaptiveLearning(learningGain.value, MAX_STEPS)
  drawPanel(el, piTrue, piExp, 'Adaptive Expectations', animStep.value, ACCENT, 'Forecast πᵉ')
}

function drawRE() {
  const el = reSvgRef.value
  if (!el) return
  const { piREActual, piRE } = runAdaptiveLearning(learningGain.value, MAX_STEPS)
  drawPanel(el, piREActual, piRE, 'Rational Expectations', animStep.value, '#26c6da', 'Forecast πᵉ')
}

// ── Viz 2: NK/Old-K Confusion Diagram ───────────────────────────────────────
const confSvgRef   = ref<SVGSVGElement>()
const highlighted  = ref<'nk' | 'oldk' | null>(null)

function drawConfusion() {
  const el = confSvgRef.value
  if (!el) return
  const W = el.clientWidth || 700
  const H = 340
  const svg = d3.select(el)
  svg.attr('viewBox', `0 0 ${W} ${H}`)
  svg.selectAll('*').remove()

  const boxes = [
    { id: 'data', x: W / 2 - 70, y: H - 100, w: 140, h: 60, label: 'Same equations\n(one subscript apart)', color: '#888', hover: null as null },
    { id: 'nk',   x: W * 0.12,   y: H * 0.1,    w: 160, h: 70, label: 'New-Keynesian\n(forward-looking)', color: ACCENT, hover: 'nk' as 'nk' },
    { id: 'oldk', x: W - 0.12 * W - 160, y: H * 0.1, w: 160, h: 70, label: 'Old-Keynesian\n(backward-looking)', color: '#C15F3C', hover: 'oldk' as 'oldk' },
  ]

  // Arrows from data to each model
  const arrowData = [
    // from the shared-equations box (bottom) up to each model's list of properties
    { x1: W / 2 - 20, y1: H - 100, x2: boxes[1].x + 80, y2: boxes[1].y + boxes[1].h + 62 },
    { x1: W / 2 + 20, y1: H - 100, x2: boxes[2].x + 80, y2: boxes[2].y + boxes[2].h + 62 },
  ]

  const defs = svg.append('defs')
  defs.append('marker').attr('id', 'arr18').attr('viewBox', '0 -4 8 8')
    .attr('refX', 8).attr('refY', 0).attr('markerWidth', 6).attr('markerHeight', 6).attr('orient', 'auto')
    .append('path').attr('d', 'M0,-4L8,0L0,4').attr('fill', '#888')

  arrowData.forEach(a => {
    svg.append('line').attr('x1', a.x1).attr('y1', a.y1).attr('x2', a.x2).attr('y2', a.y2)
      .attr('stroke', '#888').attr('stroke-width', 1.5).attr('marker-end', 'url(#arr18)')
  })

  boxes.forEach(b => {
    const isHl = highlighted.value === null || highlighted.value === b.hover || b.hover === null
    const g = svg.append('g')
      .attr('cursor', b.hover ? 'pointer' : 'default')
      .on('click', () => {
        if (!b.hover) return
        highlighted.value = highlighted.value === b.hover ? null : b.hover
        drawConfusion()
      })
    g.append('rect').attr('x', b.x).attr('y', b.y).attr('width', b.w).attr('height', b.h)
      .attr('rx', 8).attr('fill', b.color).attr('fill-opacity', isHl ? 0.18 : 0.06)
      .attr('stroke', b.color).attr('stroke-width', isHl ? 2.2 : 1)

    b.label.split('\n').forEach((line, i) => {
      g.append('text').attr('x', b.x + b.w / 2).attr('y', b.y + b.h / 2 - 8 + i * 16)
        .attr('text-anchor', 'middle').attr('font-size', 11).attr('font-weight', '600')
        .attr('fill', isHl ? b.color : 'var(--text-tertiary)').text(line)
    })
  })

  // Difference callouts
  // Cochrane §17.1: under a peg, adaptive (old-K) inflation is unstable but determinate;
  // rational-expectations (NK) inflation is stable but indeterminate.
  const nkDiffs  = ['Expectations: πᵉ = Eₜπₜ₊₁', 'Peg: stable, indeterminate (FTPL selects)', 'φ > 1: destabilizes to select']
  const oldDiffs = ['Expectations: πᵉ = πₜ₋₁', 'Peg: unstable, but determinate', 'φ > 1: stabilizes']
  const hlNK  = highlighted.value === 'nk' || highlighted.value === null
  const hlOld = highlighted.value === 'oldk' || highlighted.value === null

  nkDiffs.forEach((txt, i) => {
    svg.append('text').attr('x', boxes[1].x + 80).attr('y', boxes[1].y + boxes[1].h + 20 + i * 16)
      .attr('text-anchor', 'middle').attr('font-size', 9.5)
      .attr('fill', hlNK ? ACCENT : 'var(--text-tertiary)').text(txt)
  })
  oldDiffs.forEach((txt, i) => {
    svg.append('text').attr('x', boxes[2].x + 80).attr('y', boxes[2].y + boxes[2].h + 20 + i * 16)
      .attr('text-anchor', 'middle').attr('font-size', 9.5)
      .attr('fill', hlOld ? '#C15F3C' : 'var(--text-tertiary)').text(txt)
  })

  svg.append('text').attr('x', W / 2).attr('y', H - 12)
    .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', 'var(--text-tertiary)')
    .text('Click a model box to highlight its structural differences.')
}

let playInterval: ReturnType<typeof setInterval> | null = null
watch(isPlaying, val => {
  if (val) {
    playInterval = setInterval(() => {
      animStep.value = animStep.value >= MAX_STEPS ? 0 : animStep.value + 1
    }, 150)
  } else {
    if (playInterval) { clearInterval(playInterval); playInterval = null }
  }
})

onMounted(() => { drawAdaptive(); drawRE(); drawConfusion() })
onUnmounted(() => { if (playInterval) clearInterval(playInterval) })
watch([learningGain, animStep], () => { drawAdaptive(); drawRE() })
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 18</span>
      <h1 class="chapter-title">History and Implications</h1>
      <p class="chapter-subtitle">
        How adaptive and rational expectations differ, and why New-Keynesian and Old-Keynesian
        models — whose equations look alike — have opposite dynamics, a confusion that kept the
        new-Keynesian equilibrium-selection problem hidden for decades.
      </p>
      <ChapterKeyIntuitions :items="[
        'New- vs old-Keynesian confusion (§18.1): in old-Keynesian models the Taylor principle stabilizes an unstable, determinate economy; in new-Keynesian models it destabilizes a stable, indeterminate one to select an equilibrium. Same rule, opposite role.',
        'The NK model does not deliver the standard 1970s–80s story: it is Fisherian, so persistently low rates should, if anything, lower inflation; it gives a negative inflation response only for transitory rate movements.',
        'Why not return to adaptive expectations (§18.2)? It predicts deflation spirals at the zero bound, which did not happen in the US, Europe or Japan, and it is not Lucas-critique proof.',
        'Summary (§18.3): active interest-rate rules with passive fiscal policy are not a complete theory of inflation. Replacing the equilibrium-selection threat φ(π_t − π*_t) with the government debt valuation equation keeps the NK structure and fixes it.',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">Adaptive vs. Rational Expectations Convergence</h2>
      <p class="prose">
        Under adaptive learning agents update their inflation forecast by a fraction g of their
        recent forecast error (g = 1 is the π<sup>e</sup><sub>t</sub> = π<sub>t−1</sub> of the old-Keynesian model);
        rational-expectations agents know the model-consistent forecast from the start. The economy
        is a stylized one-equation illustration, not a model from the book. Use the step animator to
        watch the time evolution side by side.
      </p>
      <VizEquation label="Stylized model simulated below (illustrative)" :latex="'\\begin{aligned} \\pi_t &= 0.3\\, \\pi^e_t + \\varepsilon_t, \\quad \\varepsilon_0 = 1\\%,\\ \\varepsilon_t \\sim \\text{i.i.d. uniform} \\pm 0.4\\% && \\text{economy (grey: actual } \\pi_t) \\\\ \\pi^e_t &= \\pi^e_{t-1} + g\\,(\\pi_{t-1} - \\pi^e_{t-1}), \\quad \\pi^e_0 = 5\\% && \\text{adaptive forecast (left)} \\\\ \\pi^e_t &= E_{t-1} \\pi_t = 0 \\;\\Rightarrow\\; \\pi_t = \\varepsilon_t && \\text{rational forecast (right)} \\\\ \\Rightarrow \\pi^e_t &= (1 - 0.7g)\\, \\pi^e_{t-1} + g\\, \\varepsilon_{t-1} && \\text{adaptive forecast converges at rate } 1 - 0.7g \\end{aligned}'" />
      <div class="viz-controls-row">
        <SliderControl v-model="learningGain" :min="0.01" :max="0.5" :step="0.01" label="$g$ (learning gain)" />
      </div>
      <ParamHints :items="[
        { sym: 'g', name: 'Learning gain', eq: '\\pi^e_t = \\pi^e_{t-1} + g\\,(\\pi_{t-1} - \\pi^e_{t-1})',
          text: 'Fraction of last period\'s forecast error by which adaptive agents revise their inflation forecast. A higher $g$ pulls the adaptive forecast (left) from its 5% start toward the rational value 0 faster (rate $1 - 0.7g$), but makes it chase the noise more; the rational panel does not depend on $g$.' },
      ]" />
      <div class="anim-controls">
        <StepAnimator
          :playing="isPlaying"
          @update:playing="isPlaying = $event"
          @step="animStep = Math.min(animStep + 1, MAX_STEPS)"
          @reset="animStep = 0"
        />
        <span class="step-label">Step: {{ animStep }} / {{ MAX_STEPS }}</span>
      </div>
      <div class="dual-chart">
        <div class="viz-chart">
          <svg ref="adaptSvgRef" style="width:100%; height:auto;"></svg>
        </div>
        <div class="viz-chart">
          <svg ref="reSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
      <p class="chart-caption">
        Grey: actual inflation. Colored: expected inflation. Adaptive learning (left) converges to the
        RE equilibrium (π<sup>e</sup> = 0) at rate 1 − 0.7g: slowly for small g, faster but noisier for large g.
        Rational expectations (right) sit at the model solution from the start.
      </p>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">New- vs Old-Keynesian Confusion</h2>
      <p class="prose">
        The two models share the same IS curve, Phillips curve and policy rule, apart from one
        subscript in expected inflation — yet their stability and determinacy properties are exactly
        opposite (§18.1). Writing new-Keynesian equations with old-Keynesian intuition is the source of
        much confusion. (The observational-equivalence problem in the book is a different one: between
        new-Keynesian and fiscal-theory readings of the same equilibrium, §16.6.) Click a model box to
        highlight its properties.
      </p>
      <VizEquation label="Same equations, one subscript apart (book's simple model, §17.1–17.3)" :latex="'\\begin{aligned} x_t &= -\\sigma\\,(i_t - \\pi^e_t), \\quad \\pi_t = \\pi^e_t + \\kappa\\, x_t, \\quad i_t = \\phi\\, \\pi_t + u_{i,t} && \\text{(17.3), (17.4), rule} \\\\ \\pi^e_t = \\pi_{t-1}:\\quad \\pi_t &= \\tfrac{1+\\sigma\\kappa}{1+\\sigma\\kappa\\phi}\\, \\pi_{t-1} - \\tfrac{\\sigma\\kappa}{1+\\sigma\\kappa\\phi}\\, u_{i,t} && \\text{old-K (17.10)} \\\\ \\pi^e_t = E_t\\pi_{t+1}:\\quad E_t \\pi_{t+1} &= \\tfrac{1+\\sigma\\kappa\\phi}{1+\\sigma\\kappa}\\, \\pi_t + \\tfrac{\\sigma\\kappa}{1+\\sigma\\kappa}\\, u_{i,t} && \\text{new-K (17.11)} \\end{aligned}'" />
      <div class="viz-chart wide-chart">
        <svg ref="confSvgRef" style="width:100%; height:auto;"></svg>
      </div>
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'\\pi^e_t = \\pi^e_{t-1} + g\\bigl(\\pi_{t-1} - \\pi^e_{t-1}\\bigr)'"
        description="Adaptive expectations update: agents revise forecast by fraction g of recent forecast error."
        :highlighted="true"
        purpose="Specifies how agents form inflation expectations under adaptive (backward-looking) learning."
        intuition="Agents do not know the true model and instead update their beliefs by correcting a fraction g of their most recent forecast error. Small g means slow learning with long memory; large g means rapid adjustment but susceptibility to noise. With g = 1 the forecast is last period's inflation, the pi^e_t = pi_{t-1} of the old-Keynesian model in Chapter 17."
        notation="pi^e_t — expected inflation at time t; pi_{t-1} — realized inflation last period; g — learning gain (adaptation speed)"
      />
      <EquationCard
        :latex="'\\pi^e_t = \\mathbb{E}_{t-1}[\\pi_t] \\text{ (model-consistent)}'"
        description="Rational expectations: expectations equal the mathematical expectation conditional on the model."
        purpose="Defines the rational expectations benchmark where subjective forecasts coincide with model-implied conditional expectations."
        intuition="Under rational expectations, agents know the model structure and form forecasts that are correct on average. There is no systematic forecast error to exploit. This assumption gives the NK model its sharp forward-looking properties but raises the question of whether observed data can distinguish RE from sufficiently well-calibrated adaptive learning."
        notation="pi^e_t — expected inflation; E_{t-1}[pi_t] — mathematical expectation of pi_t conditional on time t-1 information and the true model"
      />
      <EquationCard
        :latex="'g \\to 0 \\Rightarrow \\text{slow convergence};\\quad g \\to 1 \\Rightarrow \\text{naive updating}'"
        description="Learning gain governs the speed of belief updating. Small g = long memory, large g = myopic."
        purpose="Characterizes the two extremes of adaptive learning behavior and their implications for convergence."
        intuition="The learning gain g controls the trade-off between stability and responsiveness. With g near zero, agents average over a long history and converge slowly but reliably to the RE equilibrium. With g near one, agents essentially use only last period's inflation as their forecast, making beliefs volatile and potentially destabilizing if the economy has multiple equilibria."
        notation="g — learning gain (weight on most recent forecast error)"
      />
    </section>

    <AppendixNotes :chapter="18" />
    <PracticeQuestions :chapter="18" />
    <EquationDrawer :chapter="18" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-controls-row { max-width: 340px; margin: 12px 0; }
.dual-chart { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-top: 16px; }
.viz-chart { background: var(--surface); border-radius: 8px; border: 1px solid var(--border); padding: 12px; }
.wide-chart { margin-top: 16px; }
.chart-caption { font-size: 0.8rem; color: var(--text-tertiary); margin-top: 8px; text-align: center; }
.key-equations { margin: 40px 0 24px; }
.key-equations h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 12px; color: var(--text-primary); }
.prose { color: var(--text-secondary); font-size: 0.92rem; line-height: 1.65; margin: 0 0 8px; }
.anim-controls { display: flex; align-items: center; gap: 12px; margin: 10px 0; }
.step-label { font-size: 0.85rem; color: var(--text-secondary); font-family: 'JetBrains Mono', monospace; }
@media (max-width: 700px) { .dual-chart { grid-template-columns: 1fr; } }
</style>
