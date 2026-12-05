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

const ACCENT = getPartColor(20)

// ── Viz 1: ZLB — new-Keynesian vs. fiscal equilibrium selection ────────────
// Continuous-time model of Cochrane (2023, §20.2.2; from Werning 2012):
//   dx/dt = σ(i_t − π_t − u_{r,t})   (20.5)
//   dπ/dt = ρπ_t − κ x_t             (20.6, g_t = 0)
// Natural rate u_r = r* < 0 for 0 ≤ t < T, then r̄ = 1%; i_t = 0 while t < T, then i_t = u_{r,t}.
// Eliminating x: π̈ − ρπ̇ − σκπ = −σκ(i − u_r), roots λ^f > 0 (explosive) and −λ^s < 0.
// Ruling out forward explosions leaves one free constant, which an equilibrium-selection
// criterion pins down: new-Keynesian π_T = 0, or fiscal π_0 = (1 − f)·π_0^{NK}.
const nkSvgRef  = ref<SVGSVGElement>()
const nfSvgRef  = ref<SVGSVGElement>()
const zlbDur    = ref(5)        // T, years at the zero bound
const natRate   = ref(-0.02)    // r*, natural rate during the trap
const kappaZ    = ref(0.1)      // κ, Phillips-curve slope (book uses κ = 1)
const fiscalStance = ref(1)     // f, share of the NK time-0 fiscal contraction that does not happen
const SIGMA_Z = 1, RHO_Z = 0.05, RBAR = 0.01

interface ZLBPath { t: number[]; pi: number[]; xg: number[]; nom: number[] }

function solveZLB(rStar: number, T: number, kappa: number, sel: 'NK' | number): ZLBPath {
  const sq = Math.sqrt(RHO_Z * RHO_Z + 4 * kappa * SIGMA_Z)
  const lf = (sq + RHO_Z) / 2, ls = (sq - RHO_Z) / 2
  const pp = -rStar                       // particular solution in the trap: π = i − u_r = −r*
  const a = -ls * pp / (lf + ls)          // coefficient on e^{λ^f (t−T)} (fixed by smooth pasting at T)
  const bOf = (A: number) => A - pp * lf / (lf + ls)  // coefficient on e^{−λ^s (t−T)}; A = π_T
  const pi0Of = (A: number) => pp + a * Math.exp(-lf * T) + bOf(A) * Math.exp(ls * T)
  const pi0NK = pi0Of(0)
  const pi0 = sel === 'NK' ? pi0NK : sel * pi0NK
  const A = (pi0 - pp - a * Math.exp(-lf * T)) / Math.exp(ls * T) + pp * lf / (lf + ls)
  const b = bOf(A)
  const H = T + 8, dt = 0.05
  const out: ZLBPath = { t: [], pi: [], xg: [], nom: [] }
  for (let k = 0; k * dt <= H + 1e-9; k++) {
    const t = k * dt
    let pi: number, dpi: number
    if (t < T) {
      const tau = t - T
      pi = pp + a * Math.exp(lf * tau) + b * Math.exp(-ls * tau)
      dpi = lf * a * Math.exp(lf * tau) - ls * b * Math.exp(-ls * tau)
    } else {
      pi = A * Math.exp(-ls * (t - T))
      dpi = -ls * pi
    }
    out.t.push(t); out.pi.push(pi)
    out.xg.push((RHO_Z * pi - dpi) / kappa)     // from (20.6)
    out.nom.push(t < T ? 0 : RBAR)
  }
  return out
}

function drawZLBPanel(
  el: SVGSVGElement,
  data: ZLBPath,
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

  const tEnd = data.t[data.t.length - 1]
  const all  = [...data.pi, ...data.xg, ...data.nom]
  const yExt = d3.extent(all) as [number, number]
  const pad  = Math.max(Math.abs(yExt[1] - yExt[0]) * 0.15, 0.005)

  const xSc = d3.scaleLinear().domain([0, tEnd]).range([0, iW])
  const ySc = d3.scaleLinear().domain([yExt[0] - pad, yExt[1] + pad]).range([iH, 0])

  const g = svg.append('g').attr('transform', `translate(${m.left},${m.top})`)

  g.append('rect').attr('x', 0).attr('y', 0).attr('width', xSc(zlbT)).attr('height', iH)
    .attr('fill', '#f3df31').attr('opacity', 0.12)
  g.append('text').attr('x', xSc(zlbT / 2)).attr('y', 10)
    .attr('text-anchor', 'middle').attr('font-size', 8.5).attr('fill', '#9a7c00').text('ZLB')

  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(6).tickSize(3))
  g.append('g').call(d3.axisLeft(ySc).ticks(5).tickFormat(ySc.tickFormat(5, '%')))
  g.append('text').attr('x', iW / 2).attr('y', iH + 32)
    .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('Years t')
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -46)
    .attr('text-anchor', 'middle').attr('font-size', 10).attr('fill', 'var(--text-secondary)').text('π, x, i (annual)')
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc(0)).attr('y2', ySc(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

  const lineF = (arr: number[]) =>
    d3.line<number>().x((_, i) => xSc(data.t[i])).y(d => ySc(d))(arr)!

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
const stimulusSize  = ref(0.01)   // S, size of the unbacked deficit

// Sticky-price fiscal-theory model of Cochrane (2023, §5.1–5.2) with the nominal rate pegged at
// zero (θ_iπ = 0): a deficit path d_t = −s̃_t announced at t = 0, not backed by later surpluses.
//   x_t = E_t x_{t+1} − σ(i_t − E_t π_{t+1}),  π_t = β E_t π_{t+1} + κ x_t,  i_t = 0,
//   β v_{t+1} = v_t + i_t − π_{t+1} − s̃_{t+1},  v_{−1} = 0.
// After the announcement the path is deterministic: π_t = π_0 λ^t with λ the stable root of
// βλ² − (1+β+σκ)λ + 1 = 0, x_t = (1 − βλ)π_t/κ, and the valuation equation gives
// π_0 = (1 − βλ) Σ_t β^t d_t   (Ch. 5 formula π_0 = −ε_Σ(1 − βλ)/(1 − βθ_iπ) with θ_iπ = 0).
const BETA_F = 0.99, KAPPA_F = 0.1, SIGMA_F = 1
const STIM_START = 5, STIM_END = 15

function simFiscalResolution(S: number) {
  const T = 40
  const fisc = Array.from({ length: T }, (_, t) =>
    t < STIM_START ? 0 : t < STIM_END ? S : S * Math.exp(-0.3 * (t - STIM_END)))
  const a = 1 + BETA_F + SIGMA_F * KAPPA_F
  const lam = (a - Math.sqrt(a * a - 4 * BETA_F)) / (2 * BETA_F)
  // present value of the deficits, including the geometric tail beyond the plotted window
  let pv = 0
  for (let t = 0; t < 400; t++) {
    const d = t < STIM_START ? 0 : t < STIM_END ? S : S * Math.exp(-0.3 * (t - STIM_END))
    pv += Math.pow(BETA_F, t) * d
  }
  const pi0 = (1 - BETA_F * lam) * pv
  const pi  = fisc.map((_, t) => pi0 * Math.pow(lam, t))
  const xg  = pi.map(p => (1 - BETA_F * lam) * p / KAPPA_F)
  const nom = pi.map(() => 0)
  return { pi, xg, nom, fisc, lam }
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
  g.append('rect').attr('x', xSc(STIM_START)).attr('y', 0).attr('width', xSc(STIM_END) - xSc(STIM_START)).attr('height', iH)
    .attr('fill', '#4caf50').attr('opacity', 0.08)
  g.append('text').attr('x', xSc((STIM_START + STIM_END) / 2)).attr('y', 12)
    .attr('text-anchor', 'middle').attr('font-size', 9).attr('fill', '#2e7d32').text('Deficits (announced at t = 0)')

  g.append('g').attr('transform', `translate(0,${iH})`).call(d3.axisBottom(xSc).ticks(8))
  g.append('g').call(d3.axisLeft(ySc1).ticks(5).tickFormat(ySc1.tickFormat(5, '%')))
  g.append('g').attr('transform', `translate(${iW},0)`).call(d3.axisRight(ySc2).ticks(4).tickFormat(ySc2.tickFormat(4, '%')))
  g.append('text').attr('transform', 'rotate(-90)').attr('x', -iH / 2).attr('y', -46)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('π, x, i')
  g.append('text').attr('transform', 'rotate(90)').attr('x', iH / 2).attr('y', -(iW + 56))
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', '#2e7d32').text('Deficit d')
  g.append('line').attr('x1', 0).attr('x2', iW).attr('y1', ySc1(0)).attr('y2', ySc1(0))
    .attr('stroke', 'var(--text-tertiary)').attr('stroke-width', 0.7).attr('stroke-dasharray', '2,2')

  g.append('text').attr('x', iW / 2).attr('y', iH + 36)
    .attr('text-anchor', 'middle').attr('font-size', 11).attr('fill', 'var(--text-secondary)').text('Quarter t')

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
    { data: fisc, color: '#4caf50', dash: '', label: 'Deficit d (right)' },
  ]
  allSeries.forEach((s, i) => {
    leg.append('line').attr('x1', 0).attr('x2', 16).attr('y1', i * 14 + 4).attr('y2', i * 14 + 4)
      .attr('stroke', s.color).attr('stroke-width', i === 3 ? 8 : 2).attr('opacity', i === 3 ? 0.4 : 1)
      .attr('stroke-dasharray', s.dash)
    leg.append('text').attr('x', 20).attr('y', i * 14 + 8).attr('font-size', 9).attr('fill', 'var(--text-secondary)').text(s.label)
  })
}

function drawZLB() {
  if (nkSvgRef.value) drawZLBPanel(nkSvgRef.value, solveZLB(natRate.value, zlbDur.value, kappaZ.value, 'NK'),
    'NK selection: π = 0 at t = T', zlbDur.value)
  if (nfSvgRef.value) drawZLBPanel(nfSvgRef.value, solveZLB(natRate.value, zlbDur.value, kappaZ.value, 1 - fiscalStance.value),
    fiscalStance.value >= 1 ? 'Fiscal selection: π₀ = 0'
      : `Fiscal: π₀ = ${(1 - fiscalStance.value).toFixed(2)} × NK jump`, zlbDur.value)
}

onMounted(() => { drawZLB(); drawFiscalResolution() })

watch([zlbDur, natRate, kappaZ, fiscalStance], drawZLB)
watch([stimulusSize], drawFiscalResolution)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Chapter 20</span>
      <h1 class="chapter-title">The Zero Bound</h1>
      <p class="chapter-subtitle">
        Deflation spirals, new-Keynesian deflation jumps, and how choosing the equilibrium by
        fiscal policy at the start of the trap resolves the zero lower bound puzzles.
      </p>
      <ChapterKeyIntuitions :items="[
        'ZLB trap: old-Keynesian models predict a deflation spiral; standard new-Keynesian models predict sunspot volatility or, with the usual equilibrium selection, a deflation jump. Neither happened — inflation was quiet at the zero bound.',
        'Equilibrium selection: the new-Keynesian approach picks the zero-bound equilibrium by inflation when the trap ends (π_T = 0), which implies a big deflation jump at the start; fiscal theory picks it by inflation at the start, and with no fiscal contraction there is no jump (§20.2.2).',
        'Fiscal resolution: a fiscal expansion that is NOT backed by higher future surpluses raises the price level via the valuation equation, ending deflation at the ZLB without requiring interest rate increases.',
        'The puzzles of the new-Keynesian selection (deflation that worsens without limit as prices get more flexible or the trap gets longer, magical forward-guidance and multiplier effects) disappear once the time-0 fiscal contraction is bounded (§20.2.3–20.2.5).',
      ]" />
    </header>

    <section class="viz-section">
      <h2 class="viz-title">ZLB Experiment: New-Keynesian vs. Fiscal Equilibrium Selection</h2>
      <p class="prose">
        One model, one interest-rate path, two equilibria (Cochrane §20.2.2, Figs. 20.4–20.5). A negative
        natural rate r* lasts T years and the nominal rate is stuck at zero. Ruling out forward explosions
        leaves a whole family of equilibria indexed by one free constant. The new-Keynesian choice (left)
        picks zero inflation on the date the trap ends, π<sub>T</sub> = 0: that gives a large deflation jump
        at t = 0 and an output slump that then steadily improves, not an unstable spiral. A deflation jump
        pays bondholders a windfall, so it needs a fiscal contraction. The fiscal-theory choice (right)
        picks the equilibrium by time-0 inflation: with full fiscal backing (f = 1) there is no jump,
        π<sub>0</sub> = 0, and inflation rises slightly during the trap, so the stuck nominal rate still
        delivers the lower real rate. Panels have separate vertical scales.
      </p>
      <VizEquation label="Model solved below (exact, continuous time)" :latex="'\\begin{aligned} \\dot x_t &= \\sigma\\,(i_t - \\pi_t - u_{r,t}) && \\text{IS curve (20.5)} \\\\ \\dot \\pi_t &= \\rho\\,\\pi_t - \\kappa\\, x_t && \\text{Phillips curve (20.6), } g_t = 0 \\\\ u_{r,t} &= r^* \\;(0 \\le t < T), \\quad \\bar r = 1\\% \\;(t \\ge T) && \\text{natural-rate shock} \\\\ i_t &= 0 \\;(t < T), \\quad i_t = u_{r,t} \\;(t \\ge T) && \\text{zero bound, then the rate follows } u_r \\\\ \\lambda^f, \\lambda^s &= \\tfrac12\\left(\\sqrt{\\rho^2 + 4\\sigma\\kappa} \\pm \\rho\\right) && \\text{roots: } \\lambda^f \\text{ explosive, } -\\lambda^s \\text{ stable} \\\\ \\pi_t &= -r^* + \\tfrac{\\lambda^s r^*}{\\lambda^f + \\lambda^s}\\, e^{\\lambda^f (t-T)} + \\left(\\pi_T + \\tfrac{\\lambda^f r^*}{\\lambda^f + \\lambda^s}\\right) e^{-\\lambda^s (t-T)} && \\text{bounded solution, } t < T \\\\ \\pi_t &= \\pi_T\\, e^{-\\lambda^s (t-T)} && t \\ge T\\text{, smooth at } T \\\\ \\kappa\\, x_t &= \\rho\\,\\pi_t - \\dot\\pi_t && \\text{output gap, from (20.6)} \\\\ \\text{left: } \\pi_T &= 0; \\quad \\text{right: } \\pi_0 = (1-f)\\,\\pi_0^{NK} && \\text{selects among forward-stable equilibria} \\end{aligned}'" />
      <p class="prose" style="font-size:0.82rem;">
        Fixed at the book's values σ = 1, ρ = 0.05 (ρ is the discount rate here). Inflation, output gap and
        rates in annual terms; x<sub>t</sub> = (ρπ<sub>t</sub> − π̇<sub>t</sub>)/κ from (20.6).
      </p>
      <div class="viz-controls-row">
        <SliderControl v-model="natRate"       :min="-0.05" :max="-0.005" :step="0.005" label="$r^*$ (natural rate in the trap)" />
        <SliderControl v-model="zlbDur"        :min="1"     :max="8"   :step="0.5"     label="$T$ (years at the zero bound)" />
        <SliderControl v-model="kappaZ"        :min="0.02"  :max="1"   :step="0.02"    label="$\kappa$ (Phillips slope)" />
        <SliderControl v-model="fiscalStance"  :min="0"     :max="1"   :step="0.05"    label="$f$ (fiscal backing, right panel)" />
      </div>
      <ParamHints :items="[
        { sym: 'r^*', name: 'Natural rate in the trap', eq: 'u_{r,t} = r^* \\;(0 \\le t < T)',
          text: 'The real rate the economy needs while the nominal rate is stuck at zero. Inside the trap inflation is pulled toward $-r^*$ (the Fisher value $i - u_r$). Every path scales in proportion to $r^*$: a deeper shock means a bigger new-Keynesian deflation jump and a bigger slight inflation in the fiscal equilibrium.' },
        { sym: 'T', name: 'Trap length', eq: 'i_t = 0 \\;(t < T)',
          text: 'Years with $i_t = 0$ (yellow band). The equilibria are stable forward and so unstable backward: the new-Keynesian deflation at $t = 0$ grows roughly like $e^{\\lambda^s T}$ as $T$ lengthens, while the fiscal $\\pi_0 = 0$ equilibrium barely changes.' },
        { sym: '\\kappa', name: 'Phillips-curve slope', eq: '\\dot \\pi_t = \\rho\\,\\pi_t - \\kappa\\, x_t',
          text: 'Price flexibility. In the new-Keynesian equilibrium the deflation and slump get worse without limit as $\\kappa$ rises (the book uses $\\kappa = 1$, which gives about $-130\\%$ at $T = 5$); in the fiscal equilibrium they get smaller, a smooth frictionless limit (§20.2.3).' },
        { sym: 'f', name: 'Fiscal backing', eq: '\\pi_0 = (1-f)\\,\\pi_0^{NK}',
          text: 'Share of the time-0 fiscal contraction required by the new-Keynesian equilibrium that does not happen. $f = 1$ is the book\'s no-jump equilibrium $\\pi_0 = 0$; $f = 0$ reproduces the left panel. Affects the right panel only.' },
      ]" />
      <div class="dual-chart">
        <div class="viz-chart">
          <svg ref="nkSvgRef" style="width:100%; height:auto;"></svg>
          <div class="legend-row">
            <span class="leg-item" :style="{ color: ACCENT }">— Inflation</span>
            <span class="leg-item" style="color:#26c6da">— Output gap</span>
            <span class="leg-item" style="color:#ab47bc">--- Nominal rate</span>
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="nfSvgRef" style="width:100%; height:auto;"></svg>
          <div class="legend-row">
            <span class="leg-item" :style="{ color: ACCENT }">— Inflation</span>
            <span class="leg-item" style="color:#26c6da">— Output gap</span>
            <span class="leg-item" style="color:#ab47bc">--- Nominal rate</span>
          </div>
        </div>
      </div>
    </section>

    <section class="viz-section">
      <h2 class="viz-title">Fiscal Resolution of the Liquidity Trap</h2>
      <p class="prose">
        With the nominal rate stuck at zero, the government announces at t = 0 a path of deficits
        (green) in quarters 5–15, tapering afterwards, that will not be repaid by later surpluses.
        In the sticky-price fiscal-theory model of Chapter 5 the news raises inflation at once, before
        any deficit is run, and inflation and the output gap then decay at the stable root λ.
        The nominal rate never moves; the fiscal news alone moves inflation.
      </p>
      <VizEquation label="Model simulated below" :latex="'\\begin{aligned} x_t &= E_t x_{t+1} - \\sigma\\,(i_t - E_t \\pi_{t+1}) && \\text{IS curve (5.1)} \\\\ \\pi_t &= \\beta\\, E_t \\pi_{t+1} + \\kappa\\, x_t && \\text{Phillips curve (5.2)} \\\\ i_t &= 0 && \\text{rate stuck at the zero bound } (\\theta_{i\\pi} = 0) \\\\ \\beta\\, v_{t+1} &= v_t + i_t - \\pi_{t+1} - \\tilde s_{t+1}, \\;\\; v_{-1} = 0 && \\text{debt flow (linearized)} \\\\ d_t = -\\tilde s_t &= S \\;(5 \\le t < 15), \\quad S\\, e^{-0.3(t-15)} \\;(t \\ge 15) && \\text{unbacked deficits, announced at } t = 0 \\\\ \\Rightarrow\\; \\pi_t &= \\pi_0 \\lambda^t, \\;\\; \\pi_0 = (1-\\beta\\lambda) \\textstyle\\sum_{t \\ge 0} \\beta^t d_t, \\;\\; x_t = \\tfrac{1-\\beta\\lambda}{\\kappa}\\, \\pi_t && \\text{solution; } \\beta = 0.99,\\ \\kappa = 0.1,\\ \\sigma = 1 \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="stimulusSize" :min="0.002" :max="0.04" :step="0.002" label="$S$ (deficit size)" />
          <div class="info-box">
            Green band: quarters with deficits; green area: the deficit path d<sub>t</sub> (right axis).
            λ ≈ 0.73 is the stable root of βλ² − (1+β+σκ)λ + 1 = 0.
            The fiscal news, not the deficits themselves, moves inflation: π jumps at t = 0.
          </div>
        </div>
        <div class="viz-chart">
          <svg ref="fiscSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
      <ParamHints :items="[
        { sym: 'S', name: 'Deficit size', eq: 'd_t = -\\tilde s_t = S \\;(5 \\le t < 15)',
          text: 'Deficit per quarter, in units of the linearized surplus $\\tilde s$, during quarters 5–15 (then tapering), not backed by later surpluses. The model is linear, so inflation $\\pi_0 = (1-\\beta\\lambda)\\sum_t \\beta^t d_t$ and the output gap scale in proportion to $S$; their shapes do not change.' },
      ]" />
    </section>

    <section class="key-equations">
      <h2>Key Equations</h2>
      <EquationCard
        :latex="'\\frac{dx_t}{dt} = \\sigma(i_t - \\pi_t - u_{r,t})'"
        tag="20.5"
        description="Continuous-time IS curve: output grows when the real rate exceeds the natural rate u_r."
        purpose="Demand side of the continuous-time new-Keynesian model used for the zero-bound experiment in the first chart."
        intuition="With the nominal rate stuck at zero and a negative natural rate, the real rate i − π is too high unless inflation rises. Output then has to be low today and grow toward the future; that is how the IS curve produces a slump at the start of the trap."
        notation="x_t — output gap; sigma — intertemporal substitution elasticity; i_t — nominal rate; pi_t — inflation; u_{r,t} — natural-rate disturbance"
      />
      <EquationCard
        :latex="'\\frac{d\\pi_t}{dt} = \\rho\\pi_t - \\kappa(x_t + g_t)'"
        tag="20.6"
        description="Continuous-time Phillips curve; rho is the discount rate and g_t a Phillips-curve disturbance (zero in the chart)."
        purpose="Supply side of the continuous-time model; together with (20.5) it gives one second-order equation for inflation with one explosive and one stable root."
        intuition="Inflation is high today relative to the future when output is high. Because both roots are real, ruling out forward explosions leaves one free constant: a family of equilibria that some selection criterion, new-Keynesian (pi_T = 0) or fiscal (pi_0 = 0), must pin down."
        notation="pi_t — inflation; rho — discount rate; kappa — Phillips-curve slope; x_t — output gap; g_t — Phillips-curve disturbance"
      />
      <EquationCard
        :latex="'i_t = r^* + \\mathbb{E}_t[\\pi_{t+1}] \\quad \\text{(Fisher equation)}'"
        description="Fisher equation: nominal rate = real rate + expected inflation. At ZLB: i=0 → E[π] = -r*."
        :highlighted="true"
        purpose="Links nominal interest rates, real rates, and expected inflation -- the key equilibrium relation that drives zero-bound paradoxes."
        intuition="The Fisher equation is an equilibrium condition, not a causal mechanism. At the zero lower bound (i=0), it implies expected inflation must equal minus the natural real rate. If r* is negative, this means positive inflation -- the Neo-Fisherian result. The standard NK view and the Neo-Fisherian view agree on this equation but disagree on the adjustment dynamics."
        notation="i_t — nominal interest rate; r* — natural real interest rate; E_t[pi_{t+1}] — expected inflation"
      />
      <EquationCard
        :latex="'i_t = 0 \\Rightarrow \\mathbb{E}_t[\\pi_{t+1}] = -r^*_t'"
        description="Neo-Fisherian implication: pegging i=0 anchors inflation at -r*. If r*<0, inflation is positive."
        purpose="Derives the long-run inflation outcome when the nominal rate is pegged at zero, yielding the Neo-Fisherian prediction."
        intuition="If the central bank pegs i=0 permanently, the Fisher equation pins down long-run expected inflation at -r*. With a negative natural rate, this implies positive inflation, not deflation. This contradicts the standard NK prediction of a deflationary spiral. The resolution depends on fiscal policy: without fiscal backing, the NK model has multiple equilibria at the ZLB; with it, the fiscal theory selects one."
        notation="i_t — nominal interest rate (pegged at zero); E_t[pi_{t+1}] — expected inflation; r*_t — natural real interest rate"
      />
      <EquationCard
        :latex="'\\frac{B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'"
        description="Fiscal resolution: a decrease in expected surpluses raises P_t, generating the inflation needed to escape the trap."
        purpose="Shows how fiscal policy resolves the zero-bound puzzle by directly determining the price level through the government debt valuation equation."
        intuition="At the ZLB, monetary policy is stuck. But the fiscal valuation equation still operates: a fiscal expansion that lowers expected future surpluses raises P_t, generating inflation without any change in the nominal rate. This is the fiscal theory's resolution of the liquidity trap -- the escape comes from fiscal commitments, not forward guidance about future interest rates."
        notation="B_{t-1} — nominal government debt; P_t — price level; s_{t+j} — real primary surplus in future period t+j; beta — discount factor"
      />
    </section>

    <AppendixNotes :chapter="20" />
    <PracticeQuestions :chapter="20" />
    <EquationDrawer :chapter="20" />
  </div>
</template>

<style scoped>
.chapter-page { padding: 32px 40px 60px; }
.viz-title { font-size: 1.15rem; font-weight: 700; color: var(--text-primary); margin: 0 0 8px; }
.viz-section { margin: 40px 0; }
.viz-controls-row { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; margin: 12px 0; }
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
