<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import * as d3 from 'd3'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import SliderControl from '../components/SliderControl.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import VizEquation from '../components/VizEquation.vue'
import ParamHints from '../components/ParamHints.vue'

const color = getPartColor(10)

// --- Section 1: Three Pots Sankey-style ---
const moneyCreation = ref(0.30)
const bondIssuance = ref(0.50)
const taxRevenue = ref(0.40)

const sankeySvgRef = ref<SVGSVGElement>()
const SW = 580, SH = 330
const sm = { top: 30, right: 20, bottom: 20, left: 20 }

function drawSankey() {
  if (!sankeySvgRef.value) return
  const svg = d3.select(sankeySvgRef.value)
  svg.attr('viewBox', `0 0 ${SW} ${SH}`)
  svg.selectAll('*').remove()

  const mc = moneyCreation.value
  const bi = bondIssuance.value
  const tr = taxRevenue.value
  const total = mc + bi + tr

  // Node positions (three pools)
  const nodes = [
    { id: 'money', label: 'Money Pool', x: 80, y: 40, w: 100, h: 80, color: '#C15F3C', value: mc },
    { id: 'bonds', label: 'Bond Pool', x: 80, y: 190, w: 100, h: 80, color: '#26c6da', value: bi },
    { id: 'fiscal', label: 'Fiscal Backing', x: 390, y: 115, w: 110, h: 90, color: '#4caf50', value: tr },
    { id: 'govt', label: 'Gov. Spending', x: 230, y: 115, w: 110, h: 80, color: '#f3df31', value: total },
  ]

  const g = svg.append('g').attr('transform', `translate(${sm.left},${sm.top})`)

  // Flow links (simplified arcs)
  type FlowLink = { x1: number; y1: number; x2: number; y2: number; width: number; color: string; label: string }
  const flows: FlowLink[] = [
    { x1: 180, y1: 80, x2: 230, y2: 155, width: mc * 30, color: '#C15F3C', label: `MC=${(mc*100).toFixed(0)}` },
    { x1: 180, y1: 230, x2: 230, y2: 175, width: bi * 30, color: '#26c6da', label: `BI=${(bi*100).toFixed(0)}` },
    { x1: 340, y1: 155, x2: 390, y2: 155, width: tr * 25, color: '#4caf50', label: `TR=${(tr*100).toFixed(0)}` },
  ]

  flows.forEach(fl => {
    // Draw thick path
    const path = d3.path()
    path.moveTo(fl.x1, fl.y1)
    path.bezierCurveTo(
      (fl.x1 + fl.x2) / 2, fl.y1,
      (fl.x1 + fl.x2) / 2, fl.y2,
      fl.x2, fl.y2
    )
    g.append('path').attr('d', path.toString())
      .attr('fill', 'none').attr('stroke', fl.color)
      .attr('stroke-width', Math.max(3, fl.width))
      .attr('opacity', 0.6)

    // Arrow
    const mx = (fl.x1 + fl.x2) / 2, my = (fl.y1 + fl.y2) / 2
    g.append('text').attr('x', mx).attr('y', my - 6)
      .attr('fill', fl.color).attr('font-size', 10).attr('text-anchor', 'middle')
      .attr('font-weight', '600').text(fl.label)
  })

  // Draw nodes
  nodes.forEach(n => {
    const ng = g.append('g')
    ng.append('rect')
      .attr('x', n.x).attr('y', n.y).attr('width', n.w).attr('height', n.h)
      .attr('rx', 8).attr('fill', n.color).attr('opacity', 0.2)
      .attr('stroke', n.color).attr('stroke-width', 2)

    ng.append('text').attr('x', n.x + n.w / 2).attr('y', n.y + n.h / 2 - 8)
      .attr('fill', n.color).attr('font-size', 11).attr('font-weight', '700')
      .attr('text-anchor', 'middle').text(n.label)

    ng.append('text').attr('x', n.x + n.w / 2).attr('y', n.y + n.h / 2 + 10)
      .attr('fill', 'var(--text-secondary)').attr('font-size', 10)
      .attr('text-anchor', 'middle').text(`${(n.value * 100).toFixed(0)} units`)
  })

  // Title annotations
  g.append('text').attr('x', (SW - sm.left - sm.right) / 2).attr('y', SH - sm.top - sm.bottom + 8)
    .attr('fill', 'var(--text-tertiary)').attr('font-size', 10).attr('text-anchor', 'middle')
    .text('Financing identity: money creation + bond issuance + tax revenue = spending + debt service')
}

watch([moneyCreation, bondIssuance, taxRevenue], drawSankey)
onMounted(drawSankey)

// --- Section 2: Central Bank T-Account ---
const govBonds = ref(0.40)
const foreignRes = ref(0.15)
const loans = ref(0.10)
const currency = ref(0.30)
const reserveDeposits = ref(0.25)

// Auto-balance equity
const totalAssets = computed(() => govBonds.value + foreignRes.value + loans.value)
const totalLiabFixed = computed(() => currency.value + reserveDeposits.value)
const equity = computed(() => totalAssets.value - totalLiabFixed.value)

const tbSvgRef = ref<SVGSVGElement>()
const TW = 560, TH = 340
const tm = { top: 40, right: 20, bottom: 30, left: 20 }

function drawTAccount() {
  if (!tbSvgRef.value) return
  const svg = d3.select(tbSvgRef.value)
  svg.attr('viewBox', `0 0 ${TW} ${TH}`)
  svg.selectAll('*').remove()

  const w = TW - tm.left - tm.right
  const h = TH - tm.top - tm.bottom
  const g = svg.append('g').attr('transform', `translate(${tm.left},${tm.top})`)
  const halfW = w / 2 - 10

  // Header
  g.append('text').attr('x', w / 2).attr('y', -20)
    .attr('fill', 'var(--text-primary)').attr('font-size', 14).attr('font-weight', '700')
    .attr('text-anchor', 'middle').text('Central Bank Balance Sheet')

  // T divider
  g.append('line').attr('x1', halfW + 10).attr('x2', halfW + 10).attr('y1', 0).attr('y2', h)
    .attr('stroke', 'var(--border)').attr('stroke-width', 2)
  g.append('line').attr('x1', 0).attr('x2', w).attr('y1', 28).attr('y2', 28)
    .attr('stroke', 'var(--border)').attr('stroke-width', 1.5)

  g.append('text').attr('x', halfW / 2).attr('y', 18)
    .attr('fill', '#26c6da').attr('font-size', 12).attr('font-weight', '700')
    .attr('text-anchor', 'middle').text('ASSETS')
  g.append('text').attr('x', halfW + 10 + halfW / 2).attr('y', 18)
    .attr('fill', '#C15F3C').attr('font-size', 12).attr('font-weight', '700')
    .attr('text-anchor', 'middle').text('LIABILITIES + EQUITY')

  const maxBar = 0.7
  const barScale = halfW * 0.7 / maxBar
  const assetItems = [
    { label: 'Gov. Bonds', value: govBonds.value, color: '#26c6da' },
    { label: 'Foreign Res.', value: foreignRes.value, color: '#4caf50' },
    { label: 'Loans', value: loans.value, color: '#ab47bc' },
  ]
  const liabItems = [
    { label: 'Currency', value: currency.value, color: '#C15F3C' },
    { label: 'Reserves', value: reserveDeposits.value, color: '#f3df31' },
    { label: equity.value >= 0 ? 'Equity' : 'Equity (negative)', value: equity.value, color: equity.value >= 0 ? '#4caf50' : '#e57373' },
  ]

  let ay = 44
  assetItems.forEach(item => {
    g.append('rect').attr('x', 8).attr('y', ay).attr('width', item.value * barScale).attr('height', 26)
      .attr('fill', item.color).attr('opacity', 0.7).attr('rx', 4)
    g.append('text').attr('x', 14).attr('y', ay + 16)
      .attr('fill', 'var(--text-primary)').attr('font-size', 11).attr('font-weight', '600')
      .text(item.label)
    g.append('text').attr('x', halfW - 8).attr('y', ay + 16)
      .attr('fill', item.color).attr('font-size', 11).attr('font-weight', '700')
      .attr('text-anchor', 'end').text(item.value.toFixed(2))
    ay += 34
  })

  // Total assets
  g.append('line').attr('x1', 4).attr('x2', halfW - 4).attr('y1', ay).attr('y2', ay)
    .attr('stroke', 'var(--border)').attr('stroke-width', 1)
  ay += 14
  g.append('text').attr('x', halfW - 8).attr('y', ay)
    .attr('fill', '#26c6da').attr('font-size', 12).attr('font-weight', '700')
    .attr('text-anchor', 'end').text(`Total: ${totalAssets.value.toFixed(2)}`)

  let ly = 44
  const lx = halfW + 20
  liabItems.forEach(item => {
    // cap the bar so a large equity value cannot run past the right edge of the chart
    g.append('rect').attr('x', lx).attr('y', ly).attr('width', Math.min(Math.abs(item.value) * barScale, w - lx)).attr('height', 26)
      .attr('fill', item.color).attr('opacity', 0.7).attr('rx', 4)
    g.append('text').attr('x', lx + 6).attr('y', ly + 16)
      .attr('fill', 'var(--text-primary)').attr('font-size', 11).attr('font-weight', '600')
      .text(item.label)
    g.append('text').attr('x', w - 4).attr('y', ly + 16)
      .attr('fill', item.color).attr('font-size', 11).attr('font-weight', '700')
      .attr('text-anchor', 'end').text(item.value.toFixed(2))
    ly += 34
  })

  // Balance check
  g.append('text').attr('x', w).attr('y', h).attr('text-anchor', 'end')
    .attr('font-size', 10)
    .attr('fill', equity.value >= 0 ? '#4caf50' : '#e57373')
    .text(`Equity = assets − liabilities = ${equity.value.toFixed(3)}`)
}

watch([govBonds, foreignRes, loans, currency, reserveDeposits], drawTAccount)
onMounted(drawTAccount)
</script>

<template>
  <div class="chapter-page">
    <div class="chapter-header">
      <div class="chapter-number" :style="{ color }">Chapter 10</div>
      <h1 class="chapter-title">Balance Sheets</h1>
      <p class="chapter-subtitle">
        Government and central bank balance sheets as the foundation of fiscal theory.
        Money and bonds are both government liabilities; their real value is backed by the
        present value of fiscal surpluses — or, more generally, by a pot of real assets.
      </p>
      <ChapterKeyIntuitions :items="[
        'Consolidated government balance sheet: money and bonds are both liabilities backed by the present value of future fiscal surpluses — not by gold, not by GDP directly.',
        'Three pots of assets (§10.1): money can be backed by a pot of real financial assets — nominal debt against real assets, a right to trade real assets, or shares as money. Backing must be real, and the backing stream need not be government surpluses.',
        'Central bank profits (seigniorage, interest on reserves) are fiscal transfers between government pockets — they do not represent independent monetary financing.',
        'Backing vs. quantity: money\'s value comes from its fiscal backing, not just its scarcity. Unbacked money — promises with no future tax revenue behind them — is worthless.',
      ]" />
    </div>

    <!-- Section 1: Three Pots -->
    <div class="viz-section">
      <h2>Sources of Government Financing: Flow Diagram</h2>
      <div class="prose">
        <p>
          The government's consolidated balance sheet has three sources of financing: money creation
          (seigniorage), bond issuance, and tax revenue. All three flow into government spending and
          debt service. In the fiscal theory, money and bonds are (to first order) interchangeable
          nominal claims: only their total real value is pinned down by the surplus backing.
        </p>
      </div>
      <VizEquation :latex="'\\dfrac{M_{t-1} + B_{t-1}}{P_t} = \\mathbb{E}_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}'" label="Consolidated Balance Sheet" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="moneyCreation" :min="0.00" :max="0.80" :step="0.05" label="Money creation rate" unit="" />
          <SliderControl v-model="bondIssuance" :min="0.00" :max="1.00" :step="0.05" label="Bond issuance" unit="" />
          <SliderControl v-model="taxRevenue" :min="0.10" :max="0.80" :step="0.05" label="Tax revenue" unit="" />
        </div>
        <ParamHints :items="[
          { sym: '\\Delta M', name: 'Money creation rate', text: 'Seigniorage: spending financed by issuing new money. Widens the orange flow into spending; in fiscal theory it is just another nominal liability that must ultimately be backed by surpluses.' },
          { sym: '\\Delta B', name: 'Bond issuance', text: 'Spending financed by selling new government bonds. Widens the blue flow; bonds and money together are the nominal debt whose real value the surplus backs.' },
          { sym: 's', name: 'Tax revenue', text: 'Primary surpluses that back all nominal liabilities. Widens the green fiscal-backing flow; higher surpluses support a higher real value of money plus bonds, i.e. a lower price level.' },
        ]" />
        <div class="viz-chart">
          <svg ref="sankeySvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Section 2: CB Balance Sheet -->
    <div class="viz-section">
      <h2>Central Bank Balance Sheet: Interactive T-Account</h2>
      <div class="prose">
        <p>
          The central bank holds government bonds, foreign reserves, and loans on the asset side.
          Its liabilities are currency in circulation and bank reserve deposits. The residual is
          equity (net worth). Open market operations move items between assets and liabilities
          without changing net wealth — a key insight for understanding QE and monetary neutrality.
        </p>
      </div>
      <VizEquation :latex="'\\underbrace{\\text{Bonds} + \\text{FX} + \\text{Loans}}_{\\text{Assets}_{\\text{CB}}} = \\underbrace{\\text{Currency} + \\text{Reserves}}_{\\text{Liabilities}_{\\text{CB}}} + \\text{Equity}'" label="CB T-Account Identity" />
      <div class="viz-container">
        <div class="viz-controls">
          <SliderControl v-model="govBonds" :min="0.00" :max="0.80" :step="0.02" label="Gov. bonds (asset)" unit="" />
          <SliderControl v-model="foreignRes" :min="0.00" :max="0.50" :step="0.02" label="Foreign reserves (asset)" unit="" />
          <SliderControl v-model="loans" :min="0.00" :max="0.40" :step="0.02" label="Loans to banks (asset)" unit="" />
          <SliderControl v-model="currency" :min="0.05" :max="0.60" :step="0.02" label="Currency in circulation (liab.)" unit="" />
          <SliderControl v-model="reserveDeposits" :min="0.00" :max="0.60" :step="0.02" label="Reserve deposits (liab.)" unit="" />
        </div>
        <ParamHints :items="[
          { sym: 'B^{CB}', name: 'Government bonds held', text: 'Treasury securities on the central bank asset side. Raising it (QE) adds to assets and, with liabilities fixed, to equity.' },
          { sym: 'R^*', name: 'Foreign reserves', text: 'Foreign-currency assets. Real assets like these are the kind of backing that can pin down the value of central bank money on their own.' },
          { sym: 'L', name: 'Loans to banks', text: 'Lending to commercial banks (discount window, repo). Adds to assets; a riskier asset whose losses would hit equity.' },
          { sym: 'M', name: 'Currency in circulation', text: 'Notes held by the public, a central bank liability. Raising it with assets unchanged lowers equity.' },
          { sym: '\\text{Res}', name: 'Reserve deposits', text: 'Bank deposits at the central bank, the other monetary liability. When liabilities exceed assets, equity turns negative (red) and the bank would need a fiscal recapitalization.' },
        ]" />

        <div
          :style="{
            background: equity >= 0 ? '#1a2e1a' : '#3a1a1a',
            border: `1px solid ${equity >= 0 ? '#4caf50' : '#e57373'}`,
            borderRadius: '6px', padding: '8px 14px', marginBottom: '12px', fontSize: '0.85rem',
            color: equity >= 0 ? '#4caf50' : '#e57373',
          }"
        >
          CB Equity: {{ equity.toFixed(3) }} —
          {{ equity >= 0 ? 'Solvent: assets exceed liabilities.' : 'Negative equity: fiscal recapitalization may be needed.' }}
        </div>

        <div class="viz-chart">
          <svg ref="tbSvgRef" style="width:100%; height:auto;"></svg>
        </div>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 10</h3>
      <EquationCard
        :latex="'A_{CB} = L_{CB} + E_{CB} \\quad \\Leftrightarrow \\quad B^{gov} + R^* + Loans = M + Res + Eq'"
        tag="BS"
        description="Central bank balance sheet identity. Assets (bonds, reserves, loans) equal liabilities (money, bank reserves) plus equity."
        purpose="Defines the central bank's balance sheet identity, showing how its asset holdings are financed by monetary liabilities and residual equity."
        intuition="The central bank holds government bonds, foreign reserves, and loans on its asset side, financed by issuing currency and accepting bank reserve deposits. Equity is the residual. When the central bank buys bonds via QE, both assets and liabilities expand equally -- but the composition of government liabilities held by the public shifts from bonds to money, which matters for liquidity but not for the consolidated fiscal position."
        notation="A_CB — total central bank assets; L_CB — total liabilities (money + reserves); E_CB — central bank equity (net worth); B^gov — government bond holdings; R* — foreign exchange reserves; M — currency in circulation; Res — bank reserve deposits; Eq — equity"
      />
      <EquationCard
        :latex="'\\frac{M_{t-1} + B_{t-1}}{P_t} = E_t \\sum_{j=0}^\\infty \\beta^j s_{t+j}'"
        tag="FV"
        description="Consolidated government: total nominal liabilities (money + bonds) deflated by price level equals PV of surpluses."
        :highlighted="true"
        purpose="Extends the fiscal valuation equation to the consolidated government, showing that all nominal liabilities -- money and bonds together -- are backed by the same stream of fiscal surpluses."
        intuition="Money and bonds are both IOUs of the government. When treasury and central bank balance sheets are consolidated, the distinction between money and bonds disappears: both are nominal claims whose real value must be backed by future surpluses. Whether the government finances itself via seigniorage, bond issuance, or taxation, the total real value of its liabilities is pinned down by the surplus stream."
        notation="M_{t-1} — nominal money (currency + reserves) outstanding at the start of t; B_{t-1} — nominal government bonds held by the public; P_t — price level; beta — discount factor; s_{t+j} — real primary surplus at t+j"
      />
      <EquationCard
        :latex="'\\Delta B^{CB} = \\Delta M = -\\Delta B^{\\text{public}} \\quad (\\text{OMO: swap bonds for money})'"
        tag="OMO"
        description="Open market operation: CB buys bonds, issues money. Total net wealth unchanged. See Ch. 11 for neutrality."
        purpose="Shows that an open market operation merely swaps one government liability (bonds) for another (money), leaving the consolidated government's net position unchanged."
        intuition="When the central bank buys government bonds and pays with newly created reserves, the public holds less bonds but more money. From the consolidated government's perspective, nothing fundamental has changed -- total nominal liabilities are the same, and the fiscal backing behind them is unchanged. This is why open market operations are neutral in fiscal theory: they reshuffle the composition of government debt but do not alter the surplus stream that ultimately determines the price level."
        notation="Delta B^CB — change in central bank bond holdings (positive = purchase); Delta M — change in money supply (rises one-for-one with a purchase); Delta B^public — change in bonds held by the public (falls by the same amount)"
      />
    </div>

    <EquationDrawer :chapter="10" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
