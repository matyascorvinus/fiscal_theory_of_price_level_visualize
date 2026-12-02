<script setup lang="ts">
// Appendix A1.3.1: price-level jump when the nominal rate rises permanently (now, or announced for
// date T), with a geometric maturity structure B_{-1}^{(j)} = ω^j B_{-1}. Flexible prices, constant
// real rate r, unchanged surpluses. The formulas are the ones derived in our notes
// data/appendix/3.json #2 (immediate rise) and 7.json #0 (forward guidance):
//   exact        P0/P_{-1} = 1 − (βω)^T (βω − γ)/(1 − γ),   β = 1/(1+r), γ = ω/(1+i)
//   first order  ln(P0/P_{-1}) ≈ −(βω)^{T+1} β Δi / (1 − βω)
//   linearized   ΔE0 π0 = −ω^{T+1} Δi / (1 − ω)   (ω-weighted identity (3.23); T = 0 is (3.28))
// Checks (run in Node): ω=0.8, r=3%, Δi=1, T=0 → exact −3.24% (log −3.29), linearized −4.00;
// ω=0.8, r=2%, Δi=1, T=3 → log −1.66, first order −1.72, linearized −2.05; the closed form
// matches a brute-force sum of bond values Σ ω^j Q_0^{(j)}.
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import * as d3 from 'd3'
import SliderControl from '../components/SliderControl.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'
import { proseHtml } from '../utils/prose'

const omega = ref(0.8)   // geometric maturity ω
const rPct = ref(2)      // real rate r, percent per period
const diPct = ref(1)     // rate rise Δi = i − r, percentage points
const T = ref(0)         // announcement horizon (periods until the rise)

const W_MAX = 0.98
const T_MAX = 20

const C_EXACT = '#D4795A'
const C_LIN = '#4f97d9'
const C_FO = '#a8932c'

/** All three responses in log points (100 × ln), plus the exact level change in percent. */
function jump(w: number, rp: number, dp: number, t: number) {
  const r = rp / 100, di = dp / 100, i = r + di
  const beta = 1 / (1 + r)
  const bw = beta * w
  const gam = w / (1 + i)
  const ratio = 1 - Math.pow(bw, t) * (bw - gam) / (1 - gam)
  return {
    level: 100 * (ratio - 1),
    exact: 100 * Math.log(ratio),
    firstOrder: -100 * Math.pow(bw, t + 1) / (1 - bw) * beta * di,
    linear: -100 * Math.pow(w, t + 1) / (1 - w) * di,
  }
}

const now = computed(() => jump(omega.value, rPct.value, diPct.value, T.value))
const fmt = (x: number, d = 2) => (Math.abs(x) < 0.5 * Math.pow(10, -d) ? 0 : x).toFixed(d)

const SYSTEM = String.raw`\begin{aligned}
B_{-1}^{(j)} &= \omega^j B_{-1}, \qquad i_t = r \ (t < T), \quad i_t = i = r + \Delta i \ (t \ge T) && \text{debt and announced rate path} \\
Q_0^{(j)} &= (1+r)^{-\min(j,T)}\,(1+i)^{-\max(j-T,\,0)} && \text{bond prices, Fisher relation} \\
\frac{P_0}{P_{-1}} &= \frac{\sum_j \omega^j Q_0^{(j)}}{\sum_j \omega^j (1+r)^{-j}} = 1 - (\beta\omega)^T\,\frac{\beta\omega-\gamma}{1-\gamma}, \quad \beta = \tfrac{1}{1+r},\ \gamma = \tfrac{\omega}{1+i} && \text{exact, valuation (3.3)} \\
\ln\frac{P_0}{P_{-1}} &\approx -\frac{(\beta\omega)^{T+1}}{1-\beta\omega}\,\beta\,\Delta i && \text{first order} \\
\Delta E_0\pi_0 &= -\frac{\omega^{T+1}}{1-\omega}\,\Delta i \quad \big(T = 0:\ -\tfrac{\omega}{1-\omega}\Delta i\big) && \text{linearized identity (3.23), (3.28)}
\end{aligned}`

const LEAD = String.raw`A surprise, permanent rise in the nominal rate with flexible prices and unchanged surpluses. With one-period debt the price level does not move on impact. With long-term debt, bond prices fall while the surpluses backing them do not, so the price level jumps down. The chart compares the exact jump with the linearized formula the book uses, across maturity structures and, for forward guidance, across announcement horizons $T$ (notes under A1.3.1 above). Periods are years; $r$ and $\Delta i$ are per period.`
const CAPTION = String.raw`Left: the response at every maturity structure for the chosen horizon. Right: the response at every horizon for the chosen maturity. Dots mark the slider values; hover a panel to read values. After the jump the price level stays flat until date $T$ and then rises by about $\Delta i$ per period (Fisher relation).`

const HINTS = [
  { sym: String.raw`\omega`, name: 'Maturity structure', eq: String.raw`B_{-1}^{(j)} = \omega^j B_{-1}`,
    text: String.raw`Debt due in $j$ periods is $\omega^j$ times debt due now: $\omega = 0$ is one-period debt, $\omega \to 1$ a perpetuity, and the average maturity is about $1/(1-\omega)$. With $\omega = 0$ nothing is repriced and the price level does not jump. The linearized response $\omega/(1-\omega)$ explodes as $\omega \to 1$; the exact one stays below 100%.` },
  { sym: 'r', name: 'Real rate (= initial nominal rate)', eq: String.raw`Q_0^{(j)} = (1+r)^{-\min(j,T)}\,(1+i)^{-\max(j-T,\,0)}`,
    text: String.raw`Constant real rate, so $\beta = 1/(1+r)$; before the news the nominal rate is $r$ and inflation is zero. A higher $r$ discounts distant bonds more, so it shrinks the exact and first-order responses. The linearized identity ignores $r$ (it sets $\beta = 1$).` },
  { sym: String.raw`\Delta i`, name: 'Size of the rate rise', eq: String.raw`i_t = i = r + \Delta i \ (t \ge T)`,
    text: String.raw`The permanent rise in the nominal rate. The linearized and first-order responses are proportional to $\Delta i$; the exact response grows less than proportionally, so the gap widens for large rises.` },
  { sym: 'T', name: 'Announcement horizon', eq: String.raw`\Delta E_0\pi_0 = -\frac{\omega^{T+1}}{1-\omega}\,\Delta i`,
    text: String.raw`Periods between the announcement (date 0) and the rise. $T = 0$ is an immediate surprise rise. Bonds maturing by $T$ are not repriced, and longer ones fall less, so the jump is $(\beta\omega)^T$ times the immediate one (exactly, for $P_0/P_{-1} - 1$).` },
]

// ─── chart ───────────────────────────────────────────────────────────────────
const svgRef = ref<SVGSVGElement>()
const tip = ref<{ x: number; y: number; html: string } | null>(null)

type Key = 'exact' | 'firstOrder' | 'linear'
const SERIES: { key: Key; label: string; color: string; dash: string }[] = [
  { key: 'exact', label: 'Exact', color: C_EXACT, dash: '' },
  { key: 'firstOrder', label: 'First order (βω weights)', color: C_FO, dash: '2,3' },
  { key: 'linear', label: 'Linearized (ω weights)', color: C_LIN, dash: '6,4' },
]

function draw() {
  const el = svgRef.value
  if (!el) return
  const narrow = (el.parentElement?.clientWidth ?? 800) < 640
  const PW = narrow ? 380 : 350, PH = narrow ? 250 : 270, GAP = narrow ? 14 : 20
  const W = narrow ? PW : 2 * PW + GAP
  const H = narrow ? 2 * PH + GAP : PH
  const M = { top: 30, right: 14, bottom: 38, left: 48 }
  const iW = PW - M.left - M.right, iH = PH - M.top - M.bottom

  const svg = d3.select(el)
  svg.selectAll('*').remove()
  svg.attr('viewBox', `0 0 ${W} ${H}`).attr('preserveAspectRatio', 'xMidYMid meet')

  const ws = d3.range(0, W_MAX + 1e-9, 0.005)
  const ts = d3.range(0, T_MAX + 1)
  const panels = [
    { title: `Response vs maturity ω (T = ${T.value})`, xs: ws, xLabel: 'ω (geometric maturity)',
      vals: ws.map(w => jump(w, rPct.value, diPct.value, T.value)), cur: omega.value, discrete: false,
      xFmt: (x: number) => `ω = ${x.toFixed(2)}` },
    { title: `Response vs horizon T (ω = ${omega.value.toFixed(2)})`, xs: ts, xLabel: 'T (periods until the rise)',
      vals: ts.map(t => jump(omega.value, rPct.value, diPct.value, t)), cur: T.value, discrete: true,
      xFmt: (x: number) => `T = ${x}` },
  ]

  panels.forEach((p, k) => {
    const ox = narrow ? 0 : k * (PW + GAP), oy = narrow ? k * (PH + GAP) : 0
    const g = svg.append('g').attr('transform', `translate(${ox},${oy})`)
    g.append('rect').attr('width', PW).attr('height', PH).attr('rx', 6)
      .attr('fill', '#201d18').attr('stroke', '#3a352b')
    g.append('text').attr('x', PW / 2).attr('y', 18).attr('text-anchor', 'middle')
      .attr('fill', '#e8e6e3').attr('font-size', 11.5).attr('font-weight', 600).text(p.title)
    const inner = g.append('g').attr('transform', `translate(${M.left},${M.top})`)

    const all = p.vals.flatMap(v => [v.exact, v.firstOrder, v.linear])
    let lo = Math.min(0, d3.min(all) ?? 0), hi = Math.max(0, d3.max(all) ?? 0)
    if (hi - lo < 1e-9) { lo = -1; hi = 0.2 }
    const x = d3.scaleLinear().domain([p.xs[0], p.xs[p.xs.length - 1]]).range([0, iW])
    const y = d3.scaleLinear().domain([lo - 0.06 * (hi - lo), hi > 0 ? hi + 0.04 * (hi - lo) : 0]).range([iH, 0]).nice(5)

    inner.append('g').call(d3.axisLeft(y).ticks(5).tickSize(-iW).tickFormat(() => ''))
      .call(s => s.select('.domain').remove())
      .selectAll('line').attr('stroke', '#3a352b').attr('stroke-dasharray', '2,3')
    const [y0, y1] = y.domain()
    if (y0 < 0 && y1 > 0) {
      inner.append('line').attr('x1', 0).attr('x2', iW).attr('y1', y(0)).attr('y2', y(0)).attr('stroke', '#6a6158')
    }
    inner.append('g').attr('transform', `translate(0,${iH})`)
      .call(d3.axisBottom(x).ticks(5).tickFormat(p.discrete ? d3.format('d') : x.tickFormat(5)))
      .call(s => s.selectAll('text').attr('fill', '#9a9389').attr('font-size', 10))
      .call(s => s.selectAll('line,path').attr('stroke', '#6a6158'))
    inner.append('g').call(d3.axisLeft(y).ticks(5).tickFormat(y.tickFormat(5)))
      .call(s => s.selectAll('text').attr('fill', '#9a9389').attr('font-size', 10))
      .call(s => s.selectAll('line,path').attr('stroke', '#6a6158'))
    inner.append('text').attr('x', iW / 2).attr('y', iH + 31).attr('text-anchor', 'middle')
      .attr('fill', '#9a9389').attr('font-size', 10).text(p.xLabel)
    inner.append('text').attr('transform', `translate(${-36},${iH / 2}) rotate(-90)`).attr('text-anchor', 'middle')
      .attr('fill', '#9a9389').attr('font-size', 10).text('price level, log points (%)')

    for (const s of SERIES) {
      const line = d3.line<number>().x((_, j) => x(p.xs[j])).y(d => y(d))
      inner.append('path').datum(p.vals.map(v => v[s.key]))
        .attr('fill', 'none').attr('stroke', s.color).attr('stroke-width', 2)
        .attr('stroke-dasharray', s.dash || null).attr('d', line)
    }
    // current slider value
    const cv = now.value
    inner.append('line').attr('x1', x(p.cur)).attr('x2', x(p.cur)).attr('y1', 0).attr('y2', iH)
      .attr('stroke', '#e8e6e3').attr('stroke-opacity', 0.35).attr('stroke-dasharray', '3,3')
    for (const s of [...SERIES].reverse()) {   // exact dot on top
      inner.append('circle').attr('cx', x(p.cur)).attr('cy', y(cv[s.key])).attr('r', 4)
        .attr('fill', s.color).attr('stroke', '#201d18').attr('stroke-width', 2)
    }

    // hover: nearest grid point, crosshair + tooltip
    const focus = inner.append('line').attr('y1', 0).attr('y2', iH).attr('stroke', '#e8e6e3')
      .attr('stroke-opacity', 0.6).style('display', 'none')
    inner.append('rect').attr('width', iW).attr('height', iH).attr('fill', 'transparent')
      .on('mousemove', (ev: MouseEvent) => {
        const [mx] = d3.pointer(ev)
        const xv = x.invert(mx)
        const j = d3.minIndex(p.xs, v => Math.abs(v - xv))
        const v = p.vals[j]
        focus.attr('x1', x(p.xs[j])).attr('x2', x(p.xs[j])).style('display', null)
        const wrap = el.parentElement!.getBoundingClientRect()
        tip.value = {
          x: ev.clientX - wrap.left + 12, y: ev.clientY - wrap.top + 12,
          html: `<b>${p.xFmt(p.xs[j])}</b><br>` + SERIES.map(s =>
            `<span style="color:${s.color}">■</span> ${s.label}: ${fmt(v[s.key])}`).join('<br>') +
            `<br><span style="opacity:.7">exact level change: ${fmt(v.level)}%</span>`,
        }
      })
      .on('mouseleave', () => { focus.style('display', 'none'); tip.value = null })
  })
}

watch([omega, rPct, diPct, T], draw)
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
        <SliderControl v-model="omega" :min="0" :max="W_MAX" :step="0.01" :decimals="2"
          label="$\omega$ (maturity structure)" style="flex:1; min-width:150px;" />
        <SliderControl v-model="rPct" :min="0.5" :max="5" :step="0.25" :decimals="2" unit="%"
          label="$r$ (real rate)" style="flex:1; min-width:150px;" />
        <SliderControl v-model="diPct" :min="0.25" :max="3" :step="0.25" :decimals="2" unit="pp"
          label="$\Delta i$ (rate rise)" style="flex:1; min-width:150px;" />
        <SliderControl v-model="T" :min="0" :max="T_MAX" :step="1" :decimals="0"
          label="$T$ (announcement horizon)" style="flex:1; min-width:150px;" />
      </div>
      <ParamHints :items="HINTS" />
      <div class="legend" aria-label="Legend">
        <span v-for="s in SERIES" :key="s.key" class="leg">
          <span class="sw" :style="{ borderTopColor: s.color, borderTopStyle: s.dash === '' ? 'solid' : s.dash === '2,3' ? 'dotted' : 'dashed' }" />{{ s.label }}
        </span>
      </div>
      <div class="viz-chart chart-box">
        <svg ref="svgRef" role="img" aria-label="Price-level jump against maturity and against announcement horizon" />
        <div v-if="tip" class="tip" :style="{ left: tip.x + 'px', top: tip.y + 'px' }" v-html="tip.html" />
      </div>
      <div class="readouts">
        <div class="ro"><span class="ro-label" v-html="proseHtml('Exact $P_0/P_{-1}-1$')" /><span class="ro-val mono">{{ fmt(now.level) }}%</span></div>
        <div class="ro"><span class="ro-label">Exact, log points</span><span class="ro-val mono">{{ fmt(now.exact) }}</span></div>
        <div class="ro"><span class="ro-label">First order</span><span class="ro-val mono">{{ fmt(now.firstOrder) }}</span></div>
        <div class="ro"><span class="ro-label">Linearized</span><span class="ro-val mono">{{ fmt(now.linear) }}</span></div>
        <div class="ro"><span class="ro-label">Linearized ÷ exact</span><span class="ro-val mono">{{ Math.abs(now.exact) > 1e-9 ? (now.linear / now.exact).toFixed(2) : '–' }}</span></div>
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
.caption { font-size: 12px; color: var(--text-tertiary); margin-top: 10px; line-height: 1.5; }
</style>
