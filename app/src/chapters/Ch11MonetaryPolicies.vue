<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import SliderControl from '../components/SliderControl.vue'
import { useAnimation } from '../composables/useAnimation'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const color = getPartColor(11)

// --- Section 1: OMO Neutrality ---
const omoSize = ref(0.20)          // size of open market operation (bonds → money)
const animProgress = ref(0)        // 0 = before, 1 = after
const { playing, toggle, pause } = useAnimation((dt) => {
  animProgress.value = Math.min(1, animProgress.value + dt * 0.8)
  if (animProgress.value >= 1) pause()
})

function resetAnim() {
  pause()
  animProgress.value = 0
}

// Balance sheets (fraction of GDP)
const initPrivate = { bonds: 0.60, money: 0.20, other: 0.20 }
const initCB = { bonds: 0.30, money: 0.20 }

// After OMO: CB buys 'omoSize' bonds from private sector, issues money
const after = computed(() => {
  const o = omoSize.value
  return {
    private: { bonds: initPrivate.bonds - o, money: initPrivate.money + o, other: initPrivate.other },
    cb: { bonds: initCB.bonds + o, money: initCB.money + o },
  }
})

const before = { private: initPrivate, cb: initCB }

const omoSvgRef = ref<SVGSVGElement>()
const OW = 600, OH = 320
const om = { top: 40, right: 20, bottom: 30, left: 20 }

function lerp(a: number, b: number, t: number) { return a + (b - a) * t }

function drawOMO() {
  if (!omoSvgRef.value) return
  const svg = d3.select(omoSvgRef.value)
  svg.attr('viewBox', `0 0 ${OW} ${OH}`)
  svg.selectAll('*').remove()
  const t = animProgress.value
  const g = svg.append('g').attr('transform', `translate(${om.left},${om.top})`)

  const colW = (OW - om.left - om.right) / 2 - 20
  const maxH = OH - om.top - om.bottom

  // Interpolated values
  const pvt = {
    bonds: lerp(before.private.bonds, after.value.private.bonds, t),
    money: lerp(before.private.money, after.value.private.money, t),
    other: before.private.other,
  }
  const cb = {
    bonds: lerp(before.cb.bonds, after.value.cb.bonds, t),
    money: lerp(before.cb.money, after.value.cb.money, t),
  }

  function drawStack(x: number, items: { label: string; value: number; color: string }[], title: string, width = colW) {
    g.append('text').attr('x', x + width / 2).attr('y', -10)
      .attr('fill', 'var(--text-secondary)').attr('font-size', 12).attr('font-weight', '700')
      .attr('text-anchor', 'middle').text(title)
    let yOff = 0
    items.forEach(item => {
      const h = (item.value / 1.2) * maxH
      g.append('rect').attr('x', x).attr('y', maxH - yOff - h).attr('width', width).attr('height', h)
        .attr('fill', item.color).attr('opacity', 0.75).attr('rx', 4)
      if (h > 18) {
        g.append('text').attr('x', x + width / 2).attr('y', maxH - yOff - h / 2 + 4)
          .attr('fill', '#fff').attr('font-size', 11).attr('font-weight', '600')
          .attr('text-anchor', 'middle').text(`${item.label}: ${item.value.toFixed(2)}`)
      }
      yOff += h + 2
    })
  }

  drawStack(0, [
    { label: 'Bonds', value: pvt.bonds, color: '#26c6da' },
    { label: 'Money', value: pvt.money, color: '#C15F3C' },
    { label: 'Other', value: pvt.other, color: '#6b6774' },
  ], 'Private Sector')

  // Central bank: assets and liabilities side by side (stacking them would add an
  // asset to a liability, and at large OMOs overflowed the top of the chart)
  const halfW = colW / 2 - 5
  drawStack(colW + 40, [
    { label: 'Bonds', value: cb.bonds, color: '#26c6da' },
  ], 'CB assets', halfW)
  drawStack(colW + 40 + halfW + 10, [
    { label: 'Money', value: cb.money, color: '#C15F3C' },
  ], 'CB liabilities', halfW)

  // Total wealth arrow
  const pvtTotal = pvt.bonds + pvt.money + pvt.other
  g.append('text').attr('x', colW / 2).attr('y', maxH + 20)
    .attr('fill', '#4caf50').attr('font-size', 11).attr('text-anchor', 'middle')
    .text(`Net wealth: ${pvtTotal.toFixed(2)} (unchanged)`)

  // Stage label
  g.append('text').attr('x', (OW - om.left - om.right) / 2).attr('y', -26)
    .attr('fill', 'var(--accent)').attr('font-size', 13).attr('font-weight', '700')
    .attr('text-anchor', 'middle')
    .text(t < 0.05 ? 'Before OMO' : t > 0.95 ? 'After OMO' : 'Transitioning…')
}

watch([animProgress, omoSize], drawOMO)
onMounted(drawOMO)

// --- Section 2: Real Bills vs Quantity Theory ---
type Framework = 'realBills' | 'quantityTheory'
const framework = ref<Framework>('realBills')

const frameworkInfo = {
  realBills: {
    label: 'Real Bills Doctrine',
    color: '#26c6da',
    tagline: 'Money is endogenous: banks issue money against productive real assets.',
    mechanism: [
      'Banks lend against short-term, self-liquidating commercial bills.',
      'Money supply automatically matches the needs of trade.',
      'No inflationary pressure if money is "backed" by real output.',
      'Price level determined by the productivity of backed assets.',
    ],
    critique: 'Classic critique: with M endogenous, M chases Py, so the price level is uncontrolled. Fiscal theory reply (§11.5): new M is matched by real-bill assets on the other side of the valuation equation, so a real bills policy is consistent with a determinate price level.',
    equation: 'M_t = k \\cdot P_t y_t \\quad (\\text{endogenous } M)',
  },
  quantityTheory: {
    label: 'Quantity Theory',
    color: '#C15F3C',
    tagline: 'Money supply exogenous; price level proportional to M (MV = Py).',
    mechanism: [
      'Central bank controls money supply M independently of output.',
      'Velocity V is stable in the long run.',
      'Price level P = MV/y proportional to money supply.',
      'Inflation is always and everywhere a monetary phenomenon.',
    ],
    critique: 'Critique: Velocity is not stable. The distinction between money and near-money is fuzzy. Fiscal theory shows that M can change without changing P if backed by fiscal surplus change.',
    equation: 'MV = Py \\implies P = \\frac{MV}{y}',
  },
}
</script>

<template>
  <div class="chapter-page">
    <div class="chapter-header">
      <div class="chapter-number" :style="{ color }">Chapter 11</div>
      <h1 class="chapter-title">Monetary Policies</h1>
      <p class="chapter-subtitle">
        Do open market operations matter? The fiscal theory says swapping bonds for money
        leaves government net worth unchanged — OMOs are neutral. The real bills doctrine
        and quantity theory offer contrasting views on what backs money's value.
      </p>
      <ChapterKeyIntuitions :items="[
        'Open market operations (OMOs): swapping bonds for reserves does not change consolidated government net worth — under FTPL, OMOs are neutral with respect to the price level.',
        'Real bills doctrine: money backed by short-term real assets retains its value. The key is backing, not quantity — a principle that FTPL extends to all government liabilities.',
        'The quantity theory (MV = Py) needs controlled M and passive fiscal policy that adjusts surpluses to whatever P money sets. Fiscal theory reverses the roles: active fiscal policy, with the M/B split passively meeting money demand (§11.1).',
        'Helicopter money (permanent money creation with no future tax backing) does raise the price level — because it changes fiscal expectations, not just money supply.',
      ]" />
    </div>

    <!-- Section 1: OMO Neutrality -->
    <div class="viz-section">
      <h2>Open Market Operations: Balance Sheet Neutrality</h2>
      <div class="prose">
        <p>
          When the central bank buys government bonds and issues money, private-sector portfolios
          shift from bonds to money — but total net wealth is unchanged. In the fiscal theory,
          what matters for the price level is the <em>total</em> nominal government liability
          (money + bonds) relative to fiscal backing, not its composition.
        </p>
      </div>
      <VizEquation label="Balance sheets animated below (shares of GDP)" :latex="'\\begin{aligned} \\Delta B^{CB} = \\Delta M &= -\\Delta B^{\\text{pub}} && \\text{open market purchase (slider)} \\\\ B^{\\text{pub}} + M + \\text{other} &= \\text{unchanged} && \\text{private-sector wealth} \\\\ \\frac{M_{t-1} + B^{\\text{pub}}_{t-1}}{P_t} &= E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} && \\text{valuation: only the total } M + B \\text{ matters ((11.1) with } i^m = i) \\end{aligned}'" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="omoSize" :min="0.01" :max="0.50" :step="0.01" label="$\Delta M = -\Delta B^{\text{pub}}$ (OMO size)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\Delta M', name: 'Open market purchase size', eq: '\\Delta B^{CB} = \\Delta M = -\\Delta B^{\\text{pub}}',
            text: 'Bonds (share of GDP) the central bank buys from the public, paying with newly created money. Press Animate: private bonds $B^{\\text{pub}}$ shrink and money $M$ grows by the same amount, so private net wealth and the total $M + B^{\\text{pub}}$ in the valuation equation (and hence the price level) are unchanged, with surpluses unchanged.' },
        ]" />

        <div style="display:flex;gap:10px;align-items:center;margin-bottom:14px;">
          <button
            @click="resetAnim"
            style="background:var(--surface);border:1px solid var(--border);border-radius:6px;padding:7px 14px;cursor:pointer;color:var(--text-primary);"
          >⟲ Reset</button>
          <button
            @click="toggle"
            :style="{
              background: playing ? 'var(--accent)' : 'var(--surface)',
              border: '1px solid var(--border)', borderRadius: '6px',
              padding: '7px 14px', cursor: 'pointer',
              color: playing ? '#fff' : 'var(--text-primary)',
            }"
          >{{ playing ? '⏸ Pause' : '▶ Animate OMO' }}</button>
          <span style="font-size:0.82rem;color:var(--text-secondary);">
            Progress: {{ (animProgress * 100).toFixed(0) }}%
          </span>
        </div>

        <div class="viz-chart">
          <svg ref="omoSvgRef" style="width:100%; height:auto;"></svg>
        </div>

        <div style="background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:12px 16px;margin-top:12px;font-size:0.85rem;color:var(--text-secondary);">
          Key insight: After the OMO, private sector holds more money and fewer bonds —
          but <strong style="color:var(--text-primary);">total net wealth is identical</strong>.
          This is why QE alone (without fiscal backing) cannot create sustained inflation.
        </div>
      </div>
    </div>

    <!-- Section 2: Real Bills vs QT -->
    <div class="viz-section">
      <h2>Real Bills Doctrine vs. Quantity Theory</h2>
      <div class="prose">
        <p>
          Two competing frameworks for understanding money creation. Toggle between them to see
          how each interprets the link between money, credit, and the price level.
          The fiscal theory provides a synthesis: money's value derives from its backing — surpluses
          plus any assets the central bank acquires — so a real bills policy, which adds assets as it
          adds money, is consistent with a determinate price level (§11.5).
        </p>
      </div>
      <VizEquation :latex="'\\Delta M_t = \\Delta A^{\\text{bills}}_t \\implies \\dfrac{M_{t-1} + B_{t-1} - A^{\\text{bills}}_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} \\text{ unchanged}'" label="Real Bills Doctrine" />
      <div class="viz-container">
        <div style="display:flex;gap:10px;margin-bottom:20px;">
          <button
            v-for="(info, fw) in frameworkInfo"
            :key="fw"
            @click="framework = fw as Framework"
            :style="{
              background: framework === fw ? info.color : 'var(--surface)',
              color: framework === fw ? '#fff' : 'var(--text-secondary)',
              border: `2px solid ${info.color}`, borderRadius: '8px',
              padding: '8px 20px', cursor: 'pointer', fontWeight: '600', fontSize: '0.9rem',
            }"
          >{{ info.label }}</button>
        </div>

        <div :style="{ borderLeft: `4px solid ${frameworkInfo[framework].color}`, paddingLeft: '16px', marginBottom: '20px' }">
          <p style="font-size:0.95rem;font-weight:600;margin-bottom:8px;" :style="{ color: frameworkInfo[framework].color }">
            {{ frameworkInfo[framework].tagline }}
          </p>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:20px;">
          <div class="chapter-page">
            <h4 style="font-size:0.85rem;font-weight:700;color:var(--text-secondary);margin-bottom:10px;">MECHANISM</h4>
            <ul style="list-style:none;padding:0;">
              <li
                v-for="(step, i) in frameworkInfo[framework].mechanism"
                :key="i"
                style="display:flex;gap:10px;margin-bottom:8px;font-size:0.85rem;color:var(--text-secondary);line-height:1.5;"
              >
                <span :style="{ color: frameworkInfo[framework].color, fontWeight: '700', flexShrink: 0 }">{{ i+1 }}.</span>
                {{ step }}
              </li>
            </ul>
          </div>
          <div class="chapter-page">
            <h4 style="font-size:0.85rem;font-weight:700;color:var(--text-secondary);margin-bottom:10px;">CRITIQUE</h4>
            <p style="font-size:0.85rem;color:var(--text-secondary);line-height:1.6;">
              {{ frameworkInfo[framework].critique }}
            </p>
          </div>
        </div>

        <EquationCard
          :latex="frameworkInfo[framework].equation"
          :description="`Core equation of the ${frameworkInfo[framework].label}`"
          :highlighted="true"
          :purpose="framework === 'realBills' ? 'Characterizes endogenous money supply under the real bills doctrine.' : 'States that the price level is proportional to the money supply for given velocity and output.'"
          :intuition="framework === 'realBills' ? 'Banks issue money against productive real assets, so the money supply automatically matches the needs of trade. The price level is determined by the productivity of backed assets, not by an exogenous quantity of money.' : 'With fixed velocity V and real output y, doubling the money supply M doubles the price level P. The central bank controls inflation by controlling the money supply.'"
          :notation="framework === 'realBills' ? 'M_t — endogenous money supply; k — money demand parameter; P_t — price level; y_t — real output' : 'M — money supply; V — velocity of money; P — price level; y — real output'"
        />

        <div style="background:var(--surface-highlight);border:1px solid var(--accent);border-radius:8px;padding:14px 18px;margin-top:16px;">
          <p style="font-size:0.88rem;color:var(--text-secondary);margin:0;line-height:1.6;">
            <strong style="color:var(--accent);">Fiscal Theory View:</strong>
            The quantity theory misses the fiscal constraint. Money's value is backed by the
            present value of government surpluses plus central bank assets — not by a velocity constant.
            Real bills fit inside fiscal theory: money issued against real bills is backed by those bills.
            OMOs that don't change fiscal backing don't change the price level.
          </p>
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 11</h3>
      <EquationCard
        :latex="'\\frac{B_{t-1} + M_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j \\left( s_{t+j} + \\frac{i_{t+j} - i^m_{t+j}}{1 + i_{t+j}} \\frac{M_{t+j}}{P_{t+j}} \\right)'"
        tag="11.1"
        description="Total nominal government liabilities (money + bonds) equal the present value of surpluses plus the interest saved by issuing money that pays i^m below the bond rate i. When money pays the bond rate (i^m = i) the second term vanishes and only M + B matters, so an OMO that swaps M for B leaves the price level unchanged."
        purpose="Shows that the price level depends on total government liabilities, not on the money-bond split."
        intuition="Money and bonds are both government liabilities. Think of money as green M&Ms and bonds as red M&Ms — swapping colors does not change your diet. What matters for the price level is the total nominal claim relative to the fiscal backing that supports it."
        notation="M_{t-1} — money (cash + reserves) at the start of t; B_{t-1} — nominal government bonds at the start of t; P_t — price level; s_{t+j} — real primary surplus in period t+j; i — bond interest rate; i^m — interest paid on money; beta — discount factor"
      />
      <EquationCard
        :latex="'\\Delta M_t = \\Delta B_t^{CB} = -\\Delta B_t^{\\text{public}} \\quad \\Rightarrow \\quad \\Delta P_t = 0'"
        description="Open market operation: money rises, CB bond holdings rise equally. No change in government net worth → price level unchanged."
        :highlighted="true"
        purpose="Establishes the neutrality of open market operations in fiscal theory."
        intuition="When the central bank buys bonds and issues money, it merely changes the composition of outstanding government liabilities, not their total. Since the fiscal valuation equation depends on M + B, not on M or B separately, the price level is unaffected. This is why QE alone cannot create sustained inflation."
        notation="Delta M_t — change in money supply; Delta B_t^{CB} — change in central bank bond holdings; Delta B_t^public — change in bonds held by the public; Delta P_t — change in price level"
      />
      <EquationCard
        :latex="'M_t V(i_t - i^m_t, \\cdot) = P_t y_t \\quad \\text{vs.} \\quad \\frac{M_{t-1} + B_{t-1}}{P_t} = PV(s)'"
        description="Quantity theory pins P via M and V. Fiscal theory pins P via total liabilities M + B and fiscal backing. Under FTPL, M can grow without inflation if accompanied by surplus growth."
        purpose="Contrasts the two competing theories of price level determination."
        intuition="The quantity theory requires a special theory of money demand and stable velocity. The fiscal theory treats money and bonds symmetrically as government liabilities, pinning the price level through fiscal backing. Under FTPL, money supply growth is inflationary only if it is not matched by greater fiscal backing."
        notation="M — money supply; V — velocity, a function of the interest spread i − i^m (11.2); P — price level; y — real output; M_{t-1} + B_{t-1} — total nominal government liabilities; PV(s) — present value of future surpluses"
      />
    </div>

    <AppendixNotes :chapter="11" />
    <PracticeQuestions :chapter="11" />
    <EquationDrawer :chapter="11" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
