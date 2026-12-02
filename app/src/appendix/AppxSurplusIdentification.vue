<script setup lang="ts">
// Appendix A2.1.3–A2.1.4 and A2.4: an s-shaped surplus process (transitory AR(1) plus an
// opposite-sign persistent AR(1)), as in our notes data/appendix/5.json #5 (process, c from β_s),
// 23.json #0 and 4.json #0 (non-invertibility, Wold flip, debt in the VAR). Population results
// (infinite samples), no simulation.
//   a_j = (η_T^j − c η_P^j)/(1 − c),  a(L) = (1 − θL) b(L),  b(L) = 1/[(1 − η_T L)(1 − η_P L)]
//   θ = (η_P − c η_T)/(1 − c) = [1 − β_s(1 − ρη_T)(1 − ρη_P)]/ρ
//   surplus-only (Wold): θ* = min(θ, 1/θ), σ_w = max(θ, 1) σ_ε, a*(ρ) = (1 − θ*ρ) b(ρ)
//   VAR in (s̃, v): A = M diag(η_P, η_T) M^{-1}; its impulse response reproduces a_j and a(ρ) = β_s.
// Checks (Node): ρ=0.99, η_T=0.5, η_P=0.9, β_s=0 → c=0.216, a_j = 1, .39, .10, −.04, −.10, −.12;
// a*(ρ) = (1−ρ²) b(ρ) = 0.362; VAR a(ρ) = 0 to 1e-15. ρ = η_P = 0.95, η_T = 0.7 → a*_j = 0.7^j.
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import * as d3 from 'd3'
import SliderControl from '../components/SliderControl.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'
import { proseHtml } from '../utils/prose'

const etaT = ref(0.5)   // transitory persistence η_T
const etaP = ref(0.9)   // persistent-component persistence η_P
const rho = ref(0.99)   // linearization constant ρ
const betaS = ref(0)    // share of a surplus shock inflated away, β_s = a(ρ)

const J = 60            // horizon shown (display only)
const C_TRUE = '#D4795A'
const C_STAR = '#4f97d9'
const C_VAR = '#a8932c'

type Mat = [[number, number], [number, number]]
const mul = (X: Mat, Y: Mat): Mat => [
  [X[0][0] * Y[0][0] + X[0][1] * Y[1][0], X[0][0] * Y[0][1] + X[0][1] * Y[1][1]],
  [X[1][0] * Y[0][0] + X[1][1] * Y[1][0], X[1][0] * Y[0][1] + X[1][1] * Y[1][1]],
]
const inv = (X: Mat): Mat => {
  const d = X[0][0] * X[1][1] - X[0][1] * X[1][0]
  return [[X[1][1] / d, -X[0][1] / d], [-X[1][0] / d, X[0][0] / d]]
}
const app = (X: Mat, y: [number, number]): [number, number] =>
  [X[0][0] * y[0] + X[0][1] * y[1], X[1][0] * y[0] + X[1][1] * y[1]]

function model(eT: number, eP: number, r: number, bs: number) {
  const c = ((1 - bs * (1 - r * eT)) * (1 - r * eP)) / ((1 - bs * (1 - r * eP)) * (1 - r * eT))
  const theta = (1 - bs * (1 - r * eT) * (1 - r * eP)) / r
  const invertible = theta <= 1
  const thStar = invertible ? theta : 1 / theta
  const bj = (j: number) => (Math.pow(eP, j + 1) - Math.pow(eT, j + 1)) / (eP - eT)
  const a = d3.range(J).map(j => (Math.pow(eT, j) - c * Math.pow(eP, j)) / (1 - c))
  const aStar = d3.range(J).map(j => bj(j) - (j > 0 ? thStar * bj(j - 1) : 0))
  const bRho = 1 / ((1 - r * eT) * (1 - r * eP))
  const aRho = (1 - theta * r) * bRho
  const aStarRho = (1 - thStar * r) * bRho
  const sdRatio = invertible ? 1 : theta

  // VAR with debt: Y_t = (s̃_t, v_t) = M x_t, x_t = (s^P_t, s^T_t)
  const M: Mat = [[1, 1], [eP / (1 - r * eP), eT / (1 - r * eT)]]
  const A = mul(mul(M, [[eP, 0], [0, eT]]), inv(M))
  const e0: [number, number] = [-c / (1 - c), 1 / (1 - c)]     // (ε_P, ε_T) per unit surplus innovation
  let Y = app(M, e0)
  const aVar: number[] = [], vVar: number[] = []
  for (let j = 0; j < J; j++) { aVar.push(Y[0]); vVar.push(Y[1]); Y = app(A, Y) }
  const IA = inv([[1 - r * A[0][0], -r * A[0][1]], [-r * A[1][0], 1 - r * A[1][1]]])
  const aRhoVar = app(IA, app(M, e0))[0]

  const pv = (xs: number[]) => { let s = 0; return xs.map((x, j) => (s += Math.pow(r, j) * x)) }
  const flip = a.findIndex(x => x < 0)
  return { c, theta, thStar, invertible, a, aStar, aRho, aStarRho, sdRatio, A, aVar, vVar, aRhoVar,
    pvTrue: pv(a), pvStar: pv(aStar), pvVar: pv(aVar), flip, thresh: (1 - r) * bRho }
}

const m = computed(() => model(etaT.value, etaP.value, rho.value, betaS.value))
const readouts = computed(() => {
  const v = m.value
  return [
    { label: String.raw`Repayment $c$`, val: f(v.c) },
    { label: String.raw`MA root $\theta$`, val: f(v.theta, 4), sub: v.invertible ? 'invertible' : 'non-invertible' },
    { label: String.raw`True $a(\rho) = \beta_s$`, val: f(v.aRho) },
    { label: String.raw`VAR with debt: $a(\rho)$`, val: f(v.aRhoVar) },
    { label: String.raw`Surplus-only: $a^*(\rho)$`, val: f(v.aStarRho) },
    { label: String.raw`$\sigma_w/\sigma_\varepsilon$`, val: f(v.sdRatio, 4) },
    { label: String.raw`First negative $a_j$`, val: v.flip < 0 ? 'none' : `j = ${v.flip}` },
    { label: String.raw`Invertible when $\beta_s \ge$`, val: f(v.thresh) },
  ]
})
function f(x: number, d = 3) { return (Math.abs(x) < 0.5 * Math.pow(10, -d) ? 0 : x).toFixed(d) }

const SYSTEM = String.raw`\begin{aligned}
\tilde s_t &= s^T_t + s^P_t, \quad s^T_t = \eta_T\, s^T_{t-1} + \varepsilon_{T,t}, \quad s^P_t = \eta_P\, s^P_{t-1} - c\,\varepsilon_{T,t} && \text{surplus process (A2.4)} \\
c &= \frac{[1-\beta_s(1-\rho\eta_T)](1-\rho\eta_P)}{[1-\beta_s(1-\rho\eta_P)](1-\rho\eta_T)} && \text{so that } a(\rho) = \beta_s \\
a(L) &= \frac{1-\theta L}{(1-\eta_T L)(1-\eta_P L)}, \quad a_j = \frac{\eta_T^j - c\,\eta_P^j}{1-c}, \quad \theta = \frac{1-\beta_s(1-\rho\eta_T)(1-\rho\eta_P)}{\rho} && \text{true moving average, } a_0 = 1 \\
a^*(L) &= \frac{1-\theta^* L}{(1-\eta_T L)(1-\eta_P L)}, \quad \theta^* = \min(\theta, 1/\theta), \quad \sigma_w = \max(\theta, 1)\,\sigma_\varepsilon && \text{surplus-only forecaster (Wold)} \\
v_t &= E_t\sum_{j\ge0}\rho^j\tilde s_{t+1+j} = \frac{\eta_P}{1-\rho\eta_P}\,s^P_t + \frac{\eta_T}{1-\rho\eta_T}\,s^T_t && \text{value of debt} \\
\begin{bmatrix}\tilde s_t \\ v_t\end{bmatrix} &= A\begin{bmatrix}\tilde s_{t-1} \\ v_{t-1}\end{bmatrix} + M\begin{bmatrix}\varepsilon_{P,t} \\ \varepsilon_{T,t}\end{bmatrix}, \quad M = \begin{bmatrix}1 & 1 \\ \frac{\eta_P}{1-\rho\eta_P} & \frac{\eta_T}{1-\rho\eta_T}\end{bmatrix}, \quad A = M\begin{bmatrix}\eta_P & 0 \\ 0 & \eta_T\end{bmatrix}M^{-1} && \text{VAR with debt} \\
a(\rho) &= \textstyle\sum_j \rho^j a_j = (1-\theta\rho)\,b(\rho), \quad a^*(\rho) = (1-\theta^*\rho)\,b(\rho), \quad b(\rho) = \frac{1}{(1-\rho\eta_T)(1-\rho\eta_P)} && \text{present values, } \Delta E_t\pi_t = -a(\rho)\,\varepsilon_{s,t}
\end{aligned}`

const LEAD = String.raw`A deficit that the government promises to repay with persistently higher surpluses later: a transitory AR(1) shock $\varepsilon_{T}$ with an opposite-sign persistent component. The parameter $\beta_s = a(\rho)$ is the share of a surplus shock that is not repaid and so shows up as unexpected inflation. When $\beta_s$ is small the moving average has a root $\theta > 1$ and cannot be recovered from past surpluses: a forecaster who uses surpluses alone finds the invertible "flip" $a^*(L)$ and a present value $a^*(\rho)$ well above the truth. A VAR that adds the value of debt $v_t$ recovers the true shocks, the true response and $a(\rho)$ exactly. All curves are population (infinite-sample) results.`
const CAPTION = String.raw`Left: response of the surplus to a unit surplus innovation. The forecaster's curve is the response to a unit regression shock $w_t$, whose standard deviation is $\sigma_w = \max(\theta,1)\,\sigma_\varepsilon$. Right: running present value $\sum_{k\le j}\rho^k a_k$; dashed horizontal lines are the limits $a(\rho)$ and $a^*(\rho)$. Horizon fixed at 60 periods (display only).`

const HINTS = [
  { sym: String.raw`\eta_T`, name: 'Transitory persistence', eq: String.raw`s^T_t = \eta_T\, s^T_{t-1} + \varepsilon_{T,t}`,
    text: String.raw`How long the deficit itself lasts (a war or recession). Higher $\eta_T$ means a longer run of deficits before the persistent surpluses take over, so the response changes sign later.` },
  { sym: String.raw`\eta_P`, name: 'Persistent-component persistence', eq: String.raw`s^P_t = \eta_P\, s^P_{t-1} - c\,\varepsilon_{T,t}`,
    text: String.raw`How slowly the repayment surpluses (tax or entitlement policy) die out; always above $\eta_T$ here. Setting $\eta_P = \rho$ makes the surplus-only forecaster's $a^*(L)$ a plain AR(1) with coefficient $\eta_T$ when $\beta_s = 0$: the repayment disappears from its view entirely.` },
  { sym: String.raw`\rho`, name: 'Linearization constant (discount factor)', eq: String.raw`a(\rho) = \textstyle\sum_j \rho^j a_j = (1-\theta\rho)\,b(\rho)`,
    text: String.raw`Discounts future surpluses in the present value. With full repayment the true MA root is $\theta = 1/\rho$; the forecaster recovers $\rho$ instead and gets $a^*(\rho) = (1-\rho^2)\,b(\rho)$.` },
  { sym: String.raw`\beta_s`, name: 'Share inflated away', eq: String.raw`c = \frac{[1-\beta_s(1-\rho\eta_T)](1-\rho\eta_P)}{[1-\beta_s(1-\rho\eta_P)](1-\rho\eta_T)}`,
    text: String.raw`Sets the repayment $c$ so that $a(\rho) = \beta_s$. $\beta_s = 0$: every deficit is repaid, no unexpected inflation. The process is non-invertible while $\beta_s < (1-\rho)\,b(\rho)$; above that threshold $\theta \le 1$ and past surpluses alone recover the truth.` },
]

// ─── chart ───────────────────────────────────────────────────────────────────
const svgRef = ref<SVGSVGElement>()
const tip = ref<{ x: number; y: number; html: string } | null>(null)

const SERIES = [
  { key: 'true', label: 'True aⱼ (structural)', color: C_TRUE, dash: '' },
  { key: 'var', label: 'VAR with debt (s̃, v)', color: C_VAR, dash: '' },
  { key: 'star', label: 'Surplus-only forecaster a*ⱼ', color: C_STAR, dash: '6,4' },
] as const

function draw() {
  const el = svgRef.value
  if (!el) return
  const mm = m.value
  const narrow = (el.parentElement?.clientWidth ?? 800) < 640
  const PW = narrow ? 380 : 350, PH = narrow ? 250 : 270, GAP = narrow ? 14 : 20
  const W = narrow ? PW : 2 * PW + GAP
  const H = narrow ? 2 * PH + GAP : PH
  const Mg = { top: 30, right: 14, bottom: 38, left: 48 }
  const iH = PH - Mg.top - Mg.bottom

  const svg = d3.select(el)
  svg.selectAll('*').remove()
  svg.attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet')

  const panels = [
    { title: 'Moving-average weights', yLabel: 'surplus response', tr: mm.a, vr: mm.aVar, st: mm.aStar, lim: null as null | [number, number] },
    { title: 'Running present value', yLabel: 'Σ ρᵏ aₖ up to j', tr: mm.pvTrue, vr: mm.pvVar, st: mm.pvStar, lim: [mm.aRho, mm.aStarRho] as [number, number] },
  ]

  panels.forEach((p, k) => {
    const ox = narrow ? 0 : k * (PW + GAP), oy = narrow ? k * (PH + GAP) : 0
    const g = svg.append('g').attr('transform', `translate(${ox},${oy})`)
    g.append('rect').attr('width', PW).attr('height', PH).attr('rx', 6).attr('fill', '#201d18').attr('stroke', '#3a352b')
    g.append('text').attr('x', PW / 2).attr('y', 18).attr('text-anchor', 'middle')
      .attr('fill', '#e8e6e3').attr('font-size', 11.5).attr('font-weight', 600).text(p.title)
    const inner = g.append('g').attr('transform', `translate(${Mg.left},${Mg.top})`)
    // the present-value panel keeps a right gutter for the limit labels
    const iW = PW - Mg.left - (p.lim ? 56 : Mg.right)

    const all = [...p.tr, ...p.st, ...p.vr, ...(p.lim ?? [])]
    let lo = Math.min(0, d3.min(all) ?? 0), hi = Math.max(0, d3.max(all) ?? 0)
    if (hi - lo < 1e-9) { lo = -0.1; hi = 1 }
    const x = d3.scaleLinear().domain([0, J - 1]).range([0, iW])
    const y = d3.scaleLinear().domain([lo - 0.05 * (hi - lo), hi + 0.05 * (hi - lo)]).range([iH, 0]).nice(5)

    inner.append('g').call(d3.axisLeft(y).ticks(5).tickSize(-iW).tickFormat(() => ''))
      .call(s => s.select('.domain').remove())
      .selectAll('line').attr('stroke', '#3a352b').attr('stroke-dasharray', '2,3')
    const [y0, y1] = y.domain()
    if (y0 < 0 && y1 > 0) inner.append('line').attr('x1', 0).attr('x2', iW).attr('y1', y(0)).attr('y2', y(0)).attr('stroke', '#6a6158')
    inner.append('g').attr('transform', `translate(0,${iH})`)
      .call(d3.axisBottom(x).ticks(6).tickFormat(d3.format('d')))
      .call(s => s.selectAll('text').attr('fill', '#9a9389').attr('font-size', 10))
      .call(s => s.selectAll('line,path').attr('stroke', '#6a6158'))
    inner.append('g').call(d3.axisLeft(y).ticks(5).tickFormat(y.tickFormat(5)))
      .call(s => s.selectAll('text').attr('fill', '#9a9389').attr('font-size', 10))
      .call(s => s.selectAll('line,path').attr('stroke', '#6a6158'))
    inner.append('text').attr('x', iW / 2).attr('y', iH + 31).attr('text-anchor', 'middle')
      .attr('fill', '#9a9389').attr('font-size', 10).text('j (periods after the shock)')
    inner.append('text').attr('transform', `translate(${-36},${iH / 2}) rotate(-90)`).attr('text-anchor', 'middle')
      .attr('fill', '#9a9389').attr('font-size', 10).text(p.yLabel)

    if (p.lim) {
      const labels: [number, string, string][] = [[p.lim[0], C_TRUE, `a(ρ) = ${f(p.lim[0])}`], [p.lim[1], C_STAR, `a*(ρ) = ${f(p.lim[1])}`]]
      // label centres at the limits' heights, pushed apart so the two-line labels never overlap
      const ys = labels.map(([v]) => y(v))
      const order = ys[0] <= ys[1] ? [0, 1] : [1, 0]
      const gap = 26
      if (ys[order[1]] - ys[order[0]] < gap) {
        const mid = (ys[0] + ys[1]) / 2
        ys[order[0]] = mid - gap / 2; ys[order[1]] = mid + gap / 2
      }
      labels.forEach(([v, col, txt], q) => {
        inner.append('line').attr('x1', 0).attr('x2', iW).attr('y1', y(v)).attr('y2', y(v))
          .attr('stroke', col).attr('stroke-opacity', 0.55).attr('stroke-dasharray', '2,4')
        const yc = Math.max(4, Math.min(iH + 6, ys[q]))
        const [name, val] = txt.split(' = ')
        const t = inner.append('text').attr('x', iW + 6).attr('y', yc - 2).attr('fill', '#e8e6e3').attr('font-size', 9.5)
        t.append('tspan').attr('x', iW + 6).text(name)
        t.append('tspan').attr('x', iW + 6).attr('dy', 11).text('= ' + val)
      })
    }

    const line = d3.line<number>().x((_, j) => x(j)).y(d => y(d))
    inner.append('path').datum(p.tr).attr('fill', 'none').attr('stroke', C_TRUE).attr('stroke-width', 2).attr('d', line)
    inner.append('path').datum(p.st).attr('fill', 'none').attr('stroke', C_STAR).attr('stroke-width', 2)
      .attr('stroke-dasharray', '6,4').attr('d', line)
    inner.selectAll('circle.var').data(p.vr.filter((_, j) => j % 3 === 0)).join('circle').attr('class', 'var')
      .attr('cx', (_, q) => x(3 * q)).attr('cy', d => y(d)).attr('r', 4)
      .attr('fill', 'none').attr('stroke', C_VAR).attr('stroke-width', 1.8)

    const focus = inner.append('line').attr('y1', 0).attr('y2', iH).attr('stroke', '#e8e6e3')
      .attr('stroke-opacity', 0.6).style('display', 'none')
    inner.append('rect').attr('width', iW).attr('height', iH).attr('fill', 'transparent')
      .on('mousemove', (ev: MouseEvent) => {
        const [mx] = d3.pointer(ev)
        const j = Math.max(0, Math.min(J - 1, Math.round(x.invert(mx))))
        focus.attr('x1', x(j)).attr('x2', x(j)).style('display', null)
        const wrap = el.parentElement!.getBoundingClientRect()
        const vals = [p.tr[j], p.vr[j], p.st[j]]
        tip.value = {
          x: ev.clientX - wrap.left + 12, y: ev.clientY - wrap.top + 12,
          html: `<b>j = ${j}</b><br>` + SERIES.map((s, q) =>
            `<span style="color:${s.color}">■</span> ${s.label}: ${f(vals[q])}`).join('<br>'),
        }
      })
      .on('mouseleave', () => { focus.style('display', 'none'); tip.value = null })
  })
}

watch([etaT, etaP, rho, betaS], draw)
let ro: ResizeObserver | null = null
onMounted(() => {
  draw()
  ro = new ResizeObserver(() => draw())
  if (svgRef.value?.parentElement) ro.observe(svgRef.value.parentElement)
})
onUnmounted(() => ro?.disconnect())
</script>

<template>
  <div>
    <p class="prose appx-lead" v-html="proseHtml(LEAD)" />
    <VizEquation label="Model computed below" :latex="SYSTEM" />
    <div class="viz-container">
      <div class="viz-controls">
        <SliderControl v-model="etaT" :min="0" :max="0.85" :step="0.01" :decimals="2"
          label="$\eta_T$ (transitory persistence)" style="flex:1; min-width:150px;" />
        <SliderControl v-model="etaP" :min="0.86" :max="0.99" :step="0.01" :decimals="2"
          label="$\eta_P$ (persistent component)" style="flex:1; min-width:150px;" />
        <SliderControl v-model="rho" :min="0.9" :max="0.99" :step="0.01" :decimals="2"
          label="$\rho$ (discount factor)" style="flex:1; min-width:150px;" />
        <SliderControl v-model="betaS" :min="0" :max="1" :step="0.01" :decimals="2"
          label="$\beta_s$ (share inflated away)" style="flex:1; min-width:150px;" />
      </div>
      <ParamHints :items="HINTS" />
      <div class="legend" aria-label="Legend">
        <span v-for="s in SERIES" :key="s.key" class="leg">
          <span v-if="s.key === 'var'" class="ring" :style="{ borderColor: s.color }" />
          <span v-else class="sw" :style="{ borderTopColor: s.color, borderTopStyle: s.dash === '' ? 'solid' : 'dashed' }" />{{ s.label }}
        </span>
      </div>
      <div class="viz-chart chart-box">
        <svg ref="svgRef" role="img" aria-label="True and recovered surplus moving-average weights and present values" />
        <div v-if="tip" class="tip" :style="{ left: tip.x + 'px', top: tip.y + 'px' }" v-html="tip.html" />
      </div>
      <div class="readouts">
        <div v-for="r in readouts" :key="r.label" class="ro">
          <span class="ro-label" v-html="proseHtml(r.label)" />
          <span class="ro-val mono">{{ r.val }}</span>
          <span v-if="r.sub" class="ro-sub">{{ r.sub }}</span>
        </div>
      </div>
      <p class="caption" v-html="proseHtml(CAPTION)" />
    </div>
  </div>
</template>

<style scoped>
.appx-lead { color: var(--text-secondary); font-size: 13.5px; margin-bottom: 8px; }
.legend { display: flex; flex-wrap: wrap; gap: 6px 18px; margin: 4px 0 8px; font-size: 12px; color: var(--text-secondary); }
.leg { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
.sw { display: inline-block; width: 24px; height: 0; border-top-width: 2px; }
.ring { display: inline-block; width: 8px; height: 8px; border: 1.8px solid; border-radius: 50%; margin: 0 8px; }
.chart-box { position: relative; }
.tip {
  position: absolute; pointer-events: none; z-index: 5; padding: 6px 9px; border-radius: 6px;
  background: rgba(26, 24, 21, 0.95); border: 1px solid var(--border); color: var(--text);
  font-size: 11.5px; line-height: 1.5; white-space: nowrap;
}
.readouts { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 8px; margin-top: 10px; }
.ro { background: var(--panel); border: 1px solid var(--border); border-radius: var(--radius); padding: 7px 10px; display: flex; flex-direction: column; gap: 2px; }
.ro-label { font-size: 11px; color: var(--text-secondary); }
.ro-val { font-size: 14px; font-weight: 700; color: var(--text); }
.ro-sub { font-size: 11px; color: var(--text-tertiary); }
.caption { font-size: 12px; color: var(--text-tertiary); margin-top: 10px; line-height: 1.5; }
</style>
