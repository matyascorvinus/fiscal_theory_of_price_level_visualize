<script setup lang="ts">
// Online Appendix A4: CES money-in-utility in continuous time.
//   Panel A — money demand m/c = α^ξ (i − i^m)^{−ξ}  (A4.8), against the discrete-time timing
//             α (m/c)^{−θ} = i/(1+i) of Chapter 19 (19.16), which has a floor α^ξ (appendix A3.2.1).
//   Panels B, C — how a change in the spread i − i^m moves consumption through the nonseparable
//             Euler equation (A4.3) at a constant real rate r = δ (appendix A4.1.2):
//             u_c = c^{−γ} (1+k)^{(θ−γ)/(1−θ)}, k = (m/c)(i − i^m), constant along the path, so
//             ln(c_t/c_0) = (θ−γ)/(γ(1−θ)) [ln(1+k_t) − ln(1+k_0)]   (exact)
//             x_t ≈ −(σ − ξ)(m/c)_0 (s_t − s_0)                      (linearized, cf. A4.13)
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import * as d3 from 'd3'
import VizEquation from '../components/VizEquation.vue'
import SliderControl from '../components/SliderControl.vue'
import ParamHints from '../components/ParamHints.vue'
import { colors } from '../theme/anthropic'

const theta = ref(4)       // CES curvature θ (interest elasticity ξ = 1/θ)
const gamma = ref(1)       // curvature γ (intertemporal elasticity σ = 1/γ)
const alpha = ref(0.01)    // weight α on money
const s0Pct = ref(2)       // spread i − i^m before the change, % per year
const s1Pct = ref(5)       // spread after the change, % per year

const T_END = 10, RAMP_A = 3, RAMP_B = 5
const C_MAIN = colors.accentLight
const C_ALT = colors.blue
const C_MARK = colors.yellow

const xi = computed(() => 1 / theta.value)
const sigma = computed(() => 1 / gamma.value)

/** Money demand per unit of consumption, continuous time (A4.8). */
const mdCont = (s: number) => Math.pow(alpha.value, xi.value) * Math.pow(s, -xi.value)
/** Discrete-time timing, i^m = 0: α (m/c)^{−θ} = s/(1+s). */
const mdDisc = (s: number) => Math.pow(alpha.value, xi.value) * Math.pow(s / (1 + s), -xi.value)
/** Interest-cost share k = (m/c) s. */
const kOf = (s: number) => mdCont(s) * s

/** ln(c_t/c_0) at constant u_c (real rate r = δ), exact closed form. */
function xExact(s: number, s0: number): number {
  const th = theta.value, g = gamma.value
  if (Math.abs(1 - th) < 1e-6) {
    // θ → 1 limit: (σ − 1) α/(1+α) ln(s0/s)
    const a = alpha.value
    return (1 / g - 1) * (a / (1 + a)) * Math.log(s0 / s)
  }
  return (th - g) / (g * (1 - th)) * (Math.log(1 + kOf(s)) - Math.log(1 + kOf(s0)))
}

/** Spread path: s0 until t = 3, smooth (cosine) ramp to s1 by t = 5, then s1. */
function spreadAt(t: number, s0: number, s1: number): number {
  if (t <= RAMP_A) return s0
  if (t >= RAMP_B) return s1
  const u = (t - RAMP_A) / (RAMP_B - RAMP_A)
  return s0 + (s1 - s0) * (1 - Math.cos(Math.PI * u)) / 2
}

const model = computed(() => {
  const s0 = s0Pct.value / 100, s1 = s1Pct.value / 100
  const mc0 = mdCont(s0)
  const coef = (sigma.value - xi.value) * mc0
  const ts = d3.range(0, T_END + 1e-9, 0.05)
  const path = ts.map(t => {
    const s = spreadAt(t, s0, s1)
    return { t, s, x: xExact(s, s0), xLin: -coef * (s - s0) }
  })
  const last = path[path.length - 1]
  return { s0, s1, mc0, mc1: mdCont(s1), k0: kOf(s0), coef, path, dxExact: last.x, dxLin: last.xLin }
})

const relation = computed(() => {
  const d = theta.value - gamma.value
  if (Math.abs(d) < 1e-9) return { sign: '= 0', name: 'separable' }
  return d > 0 ? { sign: '> 0', name: 'complements' } : { sign: '< 0', name: 'substitutes' }
})

const fmtPct = (v: number, digits = 2) => (v * 100).toFixed(digits) + '%'

// ─── Drawing ──────────────────────────────────────────────────────────────────
const svgRef = ref<SVGSVGElement>()
const PANEL_BG = '#1c1e2a', PANEL_STROKE = '#2a2d3e', TICK = '#8b8794', GRID = '#2a2d3e'

type G = d3.Selection<SVGGElement, unknown, null, undefined>

function panel(svg: d3.Selection<SVGSVGElement, unknown, null, undefined>, x: number, y: number, w: number, h: number, title: string): G {
  const g = svg.append('g').attr('transform', `translate(${x},${y})`)
  g.append('rect').attr('width', w).attr('height', h).attr('rx', 6)
    .attr('fill', PANEL_BG).attr('stroke', PANEL_STROKE)
  g.append('text').attr('x', w / 2).attr('y', 17).attr('text-anchor', 'middle')
    .attr('fill', '#e8e6e3').attr('font-size', 11.5).attr('font-weight', 600).text(title)
  return g
}

function styleAxis(sel: d3.Selection<SVGGElement, unknown, null, undefined>) {
  sel.selectAll('text').attr('fill', TICK).attr('font-size', 10)
  sel.selectAll('line').attr('stroke', '#4a4d5e')
  sel.select('.domain').attr('stroke', '#4a4d5e')
}

/** Log-scale ticks: 1-2-5 per decade when the span is small, powers of ten otherwise. */
function logTicks(lo: number, hi: number): number[] {
  const dLo = Math.floor(Math.log10(lo)), dHi = Math.ceil(Math.log10(hi))
  const span = dHi - dLo
  const mult = span <= 2 ? [1, 2, 5] : [1]
  const step = span > 8 ? 2 : 1
  const out: number[] = []
  for (let d = dLo; d <= dHi; d += step) for (const m of mult) {
    const v = m * Math.pow(10, d)
    if (v >= lo * 0.999 && v <= hi * 1.001) out.push(v)
  }
  return out
}
const fmtNum = (v: number) => {
  if (v >= 1e4 || v < 1e-3) return d3.format('.0e')(v).replace('e+', 'e')
  return d3.format('~g')(v)
}
const fmtPctTick = (v: number) => {
  const p = v * 100
  return (p >= 1 ? d3.format('~g')(p) : d3.format('~g')(+p.toPrecision(2))) + '%'
}

function drawDemand(g: G, w: number, h: number) {
  const M = { top: 28, right: 24, bottom: 40, left: 50 }
  const iw = w - M.left - M.right, ih = h - M.top - M.bottom
  const inner = g.append('g').attr('transform', `translate(${M.left},${M.top})`)
  const sGrid = d3.range(-3, 1.0001, 0.02).map(e => Math.pow(10, e))   // 0.1% … 1000%
  const cont = sGrid.map(s => ({ s, v: mdCont(s) }))
  const disc = sGrid.map(s => ({ s, v: mdDisc(s) }))
  const all = cont.concat(disc).map(d => d.v)
  const lo = d3.min(all)!, hi = d3.max(all)!
  const x = d3.scaleLog().domain([1e-3, 10]).range([0, iw])
  const y = d3.scaleLog().domain([lo / 1.25, hi * 1.25]).range([ih, 0])
  const yt = logTicks(y.domain()[0], y.domain()[1])

  inner.append('g').call(d3.axisLeft(y).tickValues(yt).tickSize(-iw).tickFormat(() => ''))
    .call(s => { s.selectAll('line').attr('stroke', GRID).attr('stroke-dasharray', '2,2'); s.select('.domain').remove() })
  const ax = inner.append('g').attr('transform', `translate(0,${ih})`)
    .call(d3.axisBottom(x).tickValues([1e-3, 1e-2, 1e-1, 1, 10]).tickFormat(v => fmtPctTick(+v)))
  styleAxis(ax)
  const ay = inner.append('g').call(d3.axisLeft(y).tickValues(yt).tickFormat(v => fmtNum(+v)))
  styleAxis(ay)
  inner.append('text').attr('x', iw / 2).attr('y', ih + 32).attr('text-anchor', 'middle')
    .attr('fill', TICK).attr('font-size', 10).text('spread i − iᵐ (log scale)')
  inner.append('text').attr('transform', `translate(${-38},${ih / 2}) rotate(-90)`).attr('text-anchor', 'middle')
    .attr('fill', TICK).attr('font-size', 10).text('m / c (log scale)')

  // floor of the discrete-time demand
  const floor = Math.pow(alpha.value, xi.value)
  inner.append('line').attr('x1', 0).attr('x2', iw).attr('y1', y(floor)).attr('y2', y(floor))
    .attr('stroke', C_ALT).attr('stroke-opacity', 0.45).attr('stroke-dasharray', '1,3')

  const line = d3.line<{ s: number; v: number }>().x(d => x(d.s)).y(d => y(d.v))
  inner.append('path').datum(disc).attr('d', line).attr('fill', 'none')
    .attr('stroke', C_ALT).attr('stroke-width', 1.8).attr('stroke-dasharray', '6,4')
  inner.append('path').datum(cont).attr('d', line).attr('fill', 'none')
    .attr('stroke', C_MAIN).attr('stroke-width', 2.2)

  const m = model.value
  ;[{ s: m.s0, lab: 's̄₀' }, { s: m.s1, lab: 's̄₁' }].forEach(({ s, lab }, i) => {
    const cx = x(s), cy = y(mdCont(s))
    inner.append('circle').attr('cx', cx).attr('cy', cy).attr('r', 4).attr('fill', C_MARK)
    inner.append('text').attr('x', cx + (i === 0 ? -6 : 6)).attr('y', cy - 7)
      .attr('text-anchor', i === 0 ? 'end' : 'start').attr('fill', C_MARK).attr('font-size', 10).text(lab)
  })

  // legend (top right, where both curves are low)
  const lg = inner.append('g').attr('transform', `translate(${iw - 150},${4})`)
  lg.append('rect').attr('x', -6).attr('y', -10).attr('width', 154).attr('height', 44).attr('rx', 4)
    .attr('fill', PANEL_BG).attr('fill-opacity', 0.85)
  lg.append('line').attr('x1', 0).attr('x2', 18).attr('y1', 0).attr('y2', 0).attr('stroke', C_MAIN).attr('stroke-width', 2.2)
  lg.append('text').attr('x', 24).attr('y', 3.5).attr('fill', '#d6d3cf').attr('font-size', 10).text('continuous: cost i − iᵐ')
  lg.append('line').attr('x1', 0).attr('x2', 18).attr('y1', 15).attr('y2', 15).attr('stroke', C_ALT).attr('stroke-width', 1.8).attr('stroke-dasharray', '6,4')
  lg.append('text').attr('x', 24).attr('y', 18.5).attr('fill', '#d6d3cf').attr('font-size', 10).text('discrete: cost i/(1+i)')
  lg.append('line').attr('x1', 0).attr('x2', 18).attr('y1', 29).attr('y2', 29).attr('stroke', C_ALT).attr('stroke-opacity', 0.6).attr('stroke-dasharray', '1,3')
  const ft = lg.append('text').attr('x', 24).attr('y', 32.5).attr('fill', '#d6d3cf').attr('font-size', 10)
  ft.append('tspan').text('floor α')
  ft.append('tspan').attr('baseline-shift', 'super').attr('font-size', 8).text('ξ')
  ft.append('tspan').text(' (discrete)')
}

function drawTime(g: G, w: number, h: number, which: 'spread' | 'cons') {
  const M = { top: 28, right: 14, bottom: 34, left: 50 }
  const iw = w - M.left - M.right, ih = h - M.top - M.bottom
  const inner = g.append('g').attr('transform', `translate(${M.left},${M.top})`)
  const P = model.value.path
  const x = d3.scaleLinear().domain([0, T_END]).range([0, iw])
  const series = which === 'spread'
    ? [P.map(p => p.s * 100)]
    : [P.map(p => p.x * 100), P.map(p => p.xLin * 100)]
  const vals = series.flat()
  let lo = Math.min(...vals), hi = Math.max(...vals)
  if (which === 'cons') { lo = Math.min(lo, 0); hi = Math.max(hi, 0) }
  const span = hi - lo
  const pad = span > 1e-9 ? span * 0.15 : (which === 'cons' ? 0.1 : Math.max(0.5, Math.abs(hi) * 0.2))
  const y = d3.scaleLinear().domain([lo - pad, hi + pad]).range([ih, 0]).nice(4)

  inner.append('g').call(d3.axisLeft(y).ticks(4).tickSize(-iw).tickFormat(() => ''))
    .call(s => { s.selectAll('line').attr('stroke', GRID).attr('stroke-dasharray', '2,2'); s.select('.domain').remove() })
  const [y0, y1] = y.domain()
  if (y0 < 0 && y1 > 0) inner.append('line').attr('x1', 0).attr('x2', iw).attr('y1', y(0)).attr('y2', y(0)).attr('stroke', '#5a5d6e')
  // shade the ramp window
  inner.append('rect').attr('x', x(RAMP_A)).attr('width', x(RAMP_B) - x(RAMP_A)).attr('y', 0).attr('height', ih)
    .attr('fill', '#ffffff').attr('opacity', 0.04)

  const ax = inner.append('g').attr('transform', `translate(0,${ih})`).call(d3.axisBottom(x).ticks(5).tickFormat(d3.format('d')))
  styleAxis(ax)
  const ay = inner.append('g').call(d3.axisLeft(y).ticks(4).tickFormat(y.tickFormat(4)))
  styleAxis(ay)
  inner.append('text').attr('x', iw / 2).attr('y', ih + 28).attr('text-anchor', 'middle')
    .attr('fill', TICK).attr('font-size', 10).text('years')
  inner.append('text').attr('transform', `translate(${-38},${ih / 2}) rotate(-90)`).attr('text-anchor', 'middle')
    .attr('fill', TICK).attr('font-size', 10).text(which === 'spread' ? '% per year' : '% of c₀')

  const line = d3.line<number>().x((_, i) => x(P[i].t)).y(v => y(v))
  if (which === 'spread') {
    inner.append('path').datum(series[0]).attr('d', line).attr('fill', 'none').attr('stroke', C_MARK).attr('stroke-width', 2)
  } else {
    inner.append('path').datum(series[1]).attr('d', line).attr('fill', 'none')
      .attr('stroke', C_ALT).attr('stroke-width', 1.8).attr('stroke-dasharray', '6,4')
    inner.append('path').datum(series[0]).attr('d', line).attr('fill', 'none').attr('stroke', C_MAIN).attr('stroke-width', 2.2)
    const lg = inner.append('g').attr('transform', `translate(${8},${ih - 26})`)
    lg.append('line').attr('x1', 0).attr('x2', 16).attr('y1', 0).attr('y2', 0).attr('stroke', C_MAIN).attr('stroke-width', 2.2)
    lg.append('text').attr('x', 21).attr('y', 3.5).attr('fill', '#d6d3cf').attr('font-size', 10).text('exact (constant u_c)')
    lg.append('line').attr('x1', 0).attr('x2', 16).attr('y1', 14).attr('y2', 14).attr('stroke', C_ALT).attr('stroke-width', 1.8).attr('stroke-dasharray', '6,4')
    lg.append('text').attr('x', 21).attr('y', 17.5).attr('fill', '#d6d3cf').attr('font-size', 10).text('linearized (A4.13)')
  }
}

function draw() {
  const el = svgRef.value
  if (!el) return
  const narrow = (el.parentElement?.clientWidth ?? 800) < 640
  d3.select(el).selectAll('*').remove()
  const svg = d3.select(el)
  if (narrow) {
    const W = 420, GAP = 12, HA = 300, HB = 160, HC = 190
    svg.attr('viewBox', `0 0 ${W} ${HA + HB + HC + 2 * GAP}`).attr('preserveAspectRatio', 'xMidYMid meet')
    drawDemand(panel(svg, 0, 0, W, HA, 'A. Money demand (A4.8) vs discrete timing'), W, HA)
    drawTime(panel(svg, 0, HA + GAP, W, HB, 'B. Spread path i − iᵐ'), W, HB, 'spread')
    drawTime(panel(svg, 0, HA + HB + 2 * GAP, W, HC, 'C. Consumption at constant real rate r = δ'), W, HC, 'cons')
  } else {
    const W = 780, GAP = 14, WA = 400, HA = 340
    const WB = W - WA - GAP, HB = (HA - GAP) / 2
    svg.attr('viewBox', `0 0 ${W} ${HA}`).attr('preserveAspectRatio', 'xMidYMid meet')
    drawDemand(panel(svg, 0, 0, WA, HA, 'A. Money demand (A4.8) vs discrete timing'), WA, HA)
    drawTime(panel(svg, WA + GAP, 0, WB, HB, 'B. Spread path i − iᵐ'), WB, HB, 'spread')
    drawTime(panel(svg, WA + GAP, HB + GAP, WB, HB, 'C. Consumption at constant real rate r = δ'), WB, HB, 'cons')
  }
}

watch([theta, gamma, alpha, s0Pct, s1Pct], draw)
let ro: ResizeObserver | null = null
onMounted(() => {
  draw()
  ro = new ResizeObserver(() => draw())
  if (svgRef.value?.parentElement) ro.observe(svgRef.value.parentElement)
})
onUnmounted(() => ro?.disconnect())

const systemTex = '\\begin{aligned}'
  + ' u(c,m) &= \\tfrac{1}{1-\\gamma}\\big[c^{1-\\theta} + \\alpha\\, m^{1-\\theta}\\big]^{\\frac{1-\\gamma}{1-\\theta}},\\ \\ \\sigma = \\tfrac{1}{\\gamma},\\ \\xi = \\tfrac{1}{\\theta} && \\text{CES utility (A4.1)} \\\\'
  + ' \\frac{u_m}{u_c} = \\alpha\\Big(\\frac{m_t}{c_t}\\Big)^{-\\theta} &= i_t - i^m_t && \\text{money demand (A4.7)} \\\\'
  + ' \\Rightarrow\\ \\frac{m_t}{c_t} &= \\alpha^{\\xi}\\,(i_t - i^m_t)^{-\\xi} && \\text{(A4.8); A solid line} \\\\'
  + ' \\alpha\\Big(\\frac{m_t}{c_t}\\Big)^{-\\theta} &= \\frac{i_t}{1+i_t}, \\quad i^m_t = 0 && \\text{discrete (19.16); A dashed} \\\\'
  + ' u_c(c_t, m_t) &= c_t^{-\\gamma}\\,(1+k_t)^{\\frac{\\theta-\\gamma}{1-\\theta}}, \\quad k_t = \\frac{m_t}{c_t}(i_t - i^m_t) && \\text{marginal utility} \\\\'
  + ' e^{-\\delta t}\\,u_c(c_t, m_t) &= \\lambda\\, e^{-\\int_0^t r_s ds}, \\ r_t = \\delta,\\ x_t = \\ln\\tfrac{c_t}{c_0} && \\text{Euler (A4.3); C solid} \\\\'
  + ' \\frac{dx_t}{dt} + (\\sigma - \\xi)\\frac{m}{c}\\,\\frac{d(i_t - i^m_t)}{dt} &= \\sigma(r_t - \\delta) = 0 && \\text{linearized (A4.13)} \\\\'
  + ' i_t - i^m_t &= \\bar s_0 + (\\bar s_1 - \\bar s_0)\\,\\tfrac{1}{2}\\big[1 - \\cos \\tfrac{\\pi(t-3)}{2}\\big],\\ 3 \\le t \\le 5 && \\text{spread (B)}'
  + ' \\end{aligned}'
</script>

<template>
  <div class="appx-ces">
    <p class="prose intro">
      Continuous-time money in the utility function with CES utility (appendix A4.1). Panel A plots money
      demand against the spread on log scales, next to the discrete-time timing of Chapter 19, whose money demand
      flattens at a positive floor (A3.2.1). Panels B–C show the A4.1.2 point: when utility is nonseparable, a change
      in the spread moves the marginal utility of consumption, so consumption shifts even though the real rate is
      held at δ. With θ = γ (separable) panel C is flat.
    </p>
    <VizEquation label="Model computed below" :latex="systemTex" />

    <div class="viz-container">
      <div class="viz-controls">
        <SliderControl v-model="theta" :min="0.25" :max="5" :step="0.05" :decimals="2"
          label="$\theta$ (CES curvature, $\xi = 1/\theta$)" style="flex:1; min-width:170px;" />
        <SliderControl v-model="gamma" :min="0.5" :max="5" :step="0.1" :decimals="1"
          label="$\gamma$ (curvature, $\sigma = 1/\gamma$)" style="flex:1; min-width:170px;" />
        <SliderControl v-model="alpha" :min="0.001" :max="0.05" :step="0.001" :decimals="3"
          label="$\alpha$ (weight on money)" style="flex:1; min-width:170px;" />
        <SliderControl v-model="s0Pct" :min="0.5" :max="15" :step="0.5" :decimals="1" unit="%"
          label="$\bar s_0$ (spread $i - i^m$ before)" style="flex:1; min-width:170px;" />
        <SliderControl v-model="s1Pct" :min="0.5" :max="15" :step="0.5" :decimals="1" unit="%"
          label="$\bar s_1$ (spread $i - i^m$ after)" style="flex:1; min-width:170px;" />
      </div>
      <ParamHints :items="[
        { sym: '\\theta', name: 'CES curvature', eq: '\\frac{m_t}{c_t} = \\alpha^{\\xi}(i_t - i^m_t)^{-\\xi}',
          text: 'Inverse elasticity of substitution between $c$ and $m$; $\\xi = 1/\\theta$ is the interest elasticity of money demand, the slope of the solid line in panel A. Large $\\theta$ is the near-Leontief, constant-velocity case. $\\theta$ versus $\\gamma$ decides whether money and consumption are complements ($\\theta > \\gamma$) or substitutes ($\\theta < \\gamma$).' },
        { sym: '\\gamma', name: 'Curvature over the aggregate', eq: 'u_c = c_t^{-\\gamma}(1+k_t)^{\\frac{\\theta-\\gamma}{1-\\theta}}',
          text: 'Sets the intertemporal elasticity $\\sigma = 1/\\gamma$. It does not affect money demand (panel A), only how strongly money moves $u_c$: at $\\gamma = \\theta$ utility is separable and panel C is flat.' },
        { sym: '\\alpha', name: 'Weight on money', eq: '\\frac{u_m}{u_c} = \\alpha\\big(\\frac{m_t}{c_t}\\big)^{-\\theta} = i_t - i^m_t',
          text: 'Scales the level of money demand ($m/c$ is proportional to $\\alpha^{\\xi}$) and hence the interest-cost share $k = (m/c)(i - i^m)$. A larger $\\alpha$ makes the consumption effect in panel C bigger, roughly in proportion to $m/c$. It is also the discrete-time floor $\\alpha^{\\xi}$ in panel A.' },
        { sym: '\\bar s_0', name: 'Spread before', eq: 'i_t - i^m_t = \\bar s_0 + (\\bar s_1 - \\bar s_0)\\,\\tfrac{1}{2}[1 - \\cos(\\cdot)]',
          text: 'The opportunity cost of money $i - i^m$ until year 3. It sets the starting money holdings $m/c$ (left marker in panel A), which multiply the slope $(\\sigma - \\xi)\\,m/c$ of the linearized Euler equation.' },
        { sym: '\\bar s_1', name: 'Spread after', eq: 'i_t - i^m_t = \\bar s_0 + (\\bar s_1 - \\bar s_0)\\,\\tfrac{1}{2}[1 - \\cos(\\cdot)]',
          text: 'The spread from year 5 on (right marker in panel A). With complements, a higher spread means less money and lower consumption at a constant real rate; with substitutes, higher consumption. Large moves show where the linearized (A4.13) line departs from the exact one.' },
      ]" />
      <div class="readouts">
        <span>ξ = 1/θ <b class="mono">{{ xi.toFixed(3) }}</b></span>
        <span>σ = 1/γ <b class="mono">{{ sigma.toFixed(3) }}</b></span>
        <span>u<sub>cm</sub> {{ relation.sign }}: <b>{{ relation.name }}</b></span>
        <span>m/c at s̄₀ <b class="mono">{{ model.mc0.toPrecision(3) }}</b></span>
        <span>k₀ = (m/c)(i − i<sup>m</sup>) <b class="mono">{{ model.k0.toPrecision(3) }}</b></span>
        <span>(σ − ξ)·m/c <b class="mono">{{ model.coef.toPrecision(3) }}</b></span>
        <span>Δ ln c exact <b class="mono">{{ fmtPct(model.dxExact, 3) }}</b></span>
        <span>linearized <b class="mono">{{ fmtPct(model.dxLin, 3) }}</b></span>
      </div>
      <div class="viz-chart">
        <svg ref="svgRef" style="width:100%; height:auto;"></svg>
      </div>
      <p class="caption">
        m/c is in years of consumption when the spread is per year; the linearized line holds m/c at its value at s̄₀ and drops k. Panel C is the household's choice at a constant
        real rate (partial equilibrium). In an endowment economy c cannot move, and the real rate moves instead
        by (σ − ξ)/σ · (m/c)/(1+k) · d(i − i<sup>m</sup>)/dt during the ramp (shaded).
      </p>
    </div>
  </div>
</template>

<style scoped>
.intro { color: var(--text-secondary); margin-bottom: 4px; }
.readouts {
  display: flex; flex-wrap: wrap; gap: 6px 16px; margin: 2px 0 10px; font-size: 12.5px; color: var(--text-secondary);
}
.readouts b { color: var(--text); font-weight: 600; }
.readouts .mono { font-family: var(--font-mono); color: var(--accent); }
.caption { font-size: 0.78rem; color: var(--text-tertiary); text-align: center; padding: 8px 0 0; line-height: 1.5; }
</style>
