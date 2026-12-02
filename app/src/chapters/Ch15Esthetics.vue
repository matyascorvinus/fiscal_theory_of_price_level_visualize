<script setup lang="ts">
import { ref } from 'vue'
import VizEquation from '../components/VizEquation.vue'
import EquationCard from '../components/EquationCard.vue'
import EquationDrawer from '../components/EquationDrawer.vue'
import AppendixNotes from '../components/AppendixNotes.vue'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import { getPartColor } from '../theme/anthropic'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'

const color = getPartColor(15)

type View = 'monetarist' | 'fiscal'
const activeView = ref<View | 'both'>('both')

interface Dimension {
  label: string
  monetarist: string
  fiscal: string
}

const dimensions: Dimension[] = [
  {
    label: 'What determines the price level?',
    monetarist: 'The money supply M, via MV = Py. Velocity V is stable; P is proportional to M.',
    fiscal: 'The present value of government surpluses. P = B / PV(s). Money supply is endogenous.',
  },
  {
    label: 'What is money?',
    monetarist: 'A unique asset with special liquidity properties. Its supply is exogenously controlled by the central bank.',
    fiscal: 'Just another government liability, like a bond of zero maturity that usually pays less interest. At a zero rate, or when money pays the bond rate, money and bonds are the same thing. The line between M and B is fuzzy.',
  },
  {
    label: 'Role of fiscal policy',
    monetarist: 'Largely irrelevant to inflation. The government budget constraint is always satisfied by future taxes (Ricardian). Fiscal policy affects real output, not prices.',
    fiscal: 'Central. The price level is the "deflator" that equilibrates the real value of government debt with its fiscal backing. Fiscal policy determines inflation jointly with monetary.',
  },
  {
    label: 'What causes inflation?',
    monetarist: 'Excessive money creation. "Inflation is always and everywhere a monetary phenomenon" (Friedman). Central bank must control M growth.',
    fiscal: 'Insufficient fiscal surpluses — current or expected future. Even without money printing, a fiscal crisis inflates. The 2021–22 inflation fits: large deficit spending, not just QE.',
  },
  {
    label: 'Taylor principle and interest rates',
    monetarist: 'The Taylor principle (φ_π > 1) is necessary for determinacy. Raising rates aggressively is the primary tool for fighting inflation.',
    fiscal: 'The Taylor principle delivers determinacy only if fiscal policy is "passive" (Ricardian). If fiscal is active, the price level is determined by fiscal, and raising rates may actually raise inflation (Fisher effect).',
  },
  {
    label: 'Quantitative Easing (QE)',
    monetarist: 'Expanding the monetary base should be inflationary, but in practice QE swapped interest-bearing reserves for bonds — velocity fell and inflation didn\'t spike.',
    fiscal: 'QE swaps bonds for money — both government liabilities. Total nominal liabilities unchanged; no inflationary pressure unless accompanied by a fiscal deficit.',
  },
  {
    label: 'Hyperinflation',
    monetarist: 'Always caused by money printing. Central banks that lose independence and monetize deficits generate hyperinflation.',
    fiscal: 'Fundamentally a fiscal collapse. Money printing is the mechanism, but the underlying cause is the collapse of expected future surpluses. Stabilization requires fiscal reform, not just monetary reform.',
  },
  {
    label: 'Zero lower bound',
    monetarist: 'A trap: can\'t cut rates below zero, so conventional monetary policy loses traction. Requires QE and forward guidance.',
    fiscal: 'Not a trap if fiscal policy is active. The price level is still determined by the fiscal valuation equation even when i = 0. Fiscal stimulus directly raises P through the balance-sheet channel.',
  },
]

const viewColors = {
  monetarist: '#26c6da',
  fiscal: '#C15F3C',
}
</script>

<template>
  <div class="chapter-page">
    <div class="chapter-header">
      <div class="chapter-number" :style="{ color }">Chapter 15</div>
      <h1 class="chapter-title">Esthetics and Philosophy</h1>
      <p class="chapter-subtitle">
        Beyond the technical apparatus, Cochrane's fiscal theory represents a different
        worldview about the nature of money, the role of government, and the proper way
        to think about inflation. This chapter compares the fiscal and monetarist
        perspectives across the dimensions that matter most for policy and research.
      </p>
      <ChapterKeyIntuitions :items="[
        'Simple and elegant: fiscal theory builds the price level on a frictionless supply-and-demand foundation and adds frictions only as needed, as the rest of economics does. Simpler theories are often correct; epicycles seldom survive.',
        'More Chicago than Chicago: monetarism needs a big friction separating money from bonds and cannot survive fully liquid bonds or interest-paying money. Fiscal theory allows free financial innovation, liquidity satiation and the Friedman-optimal quantity of money.',
        'Theories also prosper by being useful: Keynesianism, monetarism and new-Keynesian models each served the debates and the central bankers of their day. A useful monetary theory today must speak to interest-rate targets.',
        'Fiscal theory need not replace new-Keynesian models: it can fix their equilibrium-selection foundations while keeping their structure. Esthetics are secondary; the primary case is logic, institutions and facts such as the quiet zero-bound decade.',
      ]" />
    </div>

    <!-- Substantial prose sections -->
    <div class="viz-section">
      <div class="prose" style="max-width:none;">
        <h2 style="font-size:1.2rem;font-weight:600;margin-bottom:16px;">Two Worldviews</h2>
        <p>
          The monetarist worldview, crystallized in Milton Friedman's dictum that "inflation is
          always and everywhere a monetary phenomenon," treats the price level as a mechanical
          consequence of money supply relative to money demand. The central bank controls money;
          inflation is its direct responsibility. Fiscal policy is largely a sideshow — it affects
          the distribution of resources and perhaps real output, but the government's budget
          constraint is always met by future taxes, leaving the price level to monetary forces alone.
        </p>
        <p>
          The fiscal theory inverts this. Money is just another government liability — distinguished
          from bonds only by maturity and (at positive interest rates) by its non-interest-bearing
          character. The real value of all government liabilities is determined by the present value
          of future fiscal surpluses, exactly as a firm's equity value is determined by the present
          value of its future profits. The price level is the "exchange rate" between nominal
          government liabilities and real goods — and it is set by the fiscal backing, not by
          arbitrary central bank decisions about money supply.
        </p>
        <p>
          This is not merely a technical disagreement. It reflects different conceptions of
          what money <em>is</em>. For monetarists, money has a special, almost primitive character —
          the unique liquid asset that measures all other values. For fiscal theorists, money is
          a creature of the state, backed by the taxing power of government, with no more special
          claim to value than any other government promise.
        </p>

        <h3 style="font-size:1rem;font-weight:600;margin:24px 0 12px;color:var(--text-secondary);">
          The Elegance Argument
        </h3>
        <p>
          Cochrane argues that the fiscal theory is, in a deep sense, more elegant. The monetarist
          account requires a special theory of money demand — why do people hold non-interest-bearing
          currency? It requires a theory of velocity — why is V stable (or at least predictable)?
          And it requires explaining why the fiscal constraint is always met by taxes rather than
          inflation, when historically governments have regularly used inflation to reduce their
          real debt burden.
        </p>
        <p>
          The fiscal theory, by contrast, requires no special theory of money demand. Money is held
          because it is useful for transactions — just like bonds are held for savings — and its
          value is ultimately determined by the government's fiscal capacity, just as any asset's
          value is determined by its cash flows. The price level equation P<sub>t</sub> = B<sub>t-1</sub> / PV(s)
          has the same form as valuing a stock — price per share equals the present value of dividends
          per share — a formula every economist understands for firms, applied to the government.
        </p>

        <h3 style="font-size:1rem;font-weight:600;margin:24px 0 12px;color:var(--text-secondary);">
          Implications for the 2021–2022 Inflation
        </h3>
        <p>
          The post-COVID inflation episode illustrates the stakes. The monetarist explanation
          focuses on QE: the Fed expanded its balance sheet from $4 trillion to $9 trillion
          between 2020 and 2022. But QE swapped government bonds for reserves — both government
          liabilities — and didn't obviously change the money supply in the traditional sense.
          The fiscal explanation is more direct: the US ran deficits of 15% of GDP in 2020 and
          10% in 2021, with no clear commitment to future surpluses to pay them back. The fiscal
          theory reads this as large deficits without expected fiscal backing producing inflation
          (Part V of the book takes up this episode).
        </p>
        <p>
          The distinction matters enormously for policy. If inflation is monetary, the cure is
          to raise interest rates — the Fed's tool. If inflation is fiscal, raising rates without
          addressing the deficit may be ineffective or even counterproductive (the "neo-Fisherian"
          concern: higher rates eventually raise inflation via the Fisher effect).
        </p>
      </div>
    </div>

    <!-- Comparison Table Visualization -->
    <div class="viz-section">
      <h2>Fiscal vs. Monetarist: Side-by-Side Comparison</h2>

      <VizEquation :latex="'\\underbrace{MV = Py}_{\\text{Monetarist}} \\qquad \\text{vs} \\qquad \\underbrace{\\dfrac{B_{t-1}}{P_t} = \\mathbb{E}_t\\!\\sum \\beta^j s_{t+j}}_{\\text{Fiscal Theory}}'" label="Two Worldviews" />

      <div style="display:flex;gap:10px;margin-bottom:20px;flex-wrap:wrap;">
        <button
          v-for="v in ['both', 'monetarist', 'fiscal'] as const"
          :key="v"
          @click="activeView = v"
          :style="{
            background: activeView === v
              ? (v === 'both' ? 'var(--accent)' : viewColors[v as 'monetarist' | 'fiscal'])
              : 'var(--surface)',
            color: activeView === v ? '#fff' : 'var(--text-secondary)',
            border: `2px solid ${v === 'both' ? 'var(--accent)' : viewColors[v as 'monetarist' | 'fiscal'] || 'var(--border)'}`,
            borderRadius: '8px', padding: '7px 18px', cursor: 'pointer',
            fontWeight: '600', fontSize: '0.88rem',
          }"
        >{{ v === 'both' ? 'Show Both' : v === 'monetarist' ? 'Monetarist Only' : 'Fiscal Only' }}</button>
      </div>

      <!-- Column headers -->
      <div
        v-if="activeView === 'both'"
        style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin-bottom:8px;"
      >
        <div style="font-size:0.8rem;font-weight:700;color:var(--text-tertiary);padding-left:4px;">DIMENSION</div>
        <div
          style="font-size:0.85rem;font-weight:700;padding:6px 12px;border-radius:6px;text-align:center;"
          :style="{ background: viewColors.monetarist + '22', color: viewColors.monetarist }"
        >MONETARIST VIEW</div>
        <div
          style="font-size:0.85rem;font-weight:700;padding:6px 12px;border-radius:6px;text-align:center;"
          :style="{ background: viewColors.fiscal + '22', color: viewColors.fiscal }"
        >FISCAL THEORY VIEW</div>
      </div>

      <div style="display:flex;flex-direction:column;gap:10px;">
        <div
          v-for="(dim, i) in dimensions"
          :key="i"
          style="border:1px solid var(--border);border-radius:10px;overflow:hidden;"
        >
          <!-- Dimension label row -->
          <div style="background:var(--surface);padding:10px 16px;font-size:0.88rem;font-weight:700;color:var(--text-primary);border-bottom:1px solid var(--border);">
            {{ dim.label }}
          </div>

          <!-- Content row -->
          <div
            :style="{
              display: 'grid',
              gridTemplateColumns: activeView === 'both' ? '1fr 1fr' : '1fr',
              gap: '0',
            }"
          >
            <!-- Monetarist -->
            <div
              v-if="activeView === 'both' || activeView === 'monetarist'"
              style="padding:12px 16px;font-size:0.85rem;line-height:1.6;"
              :style="{
                background: viewColors.monetarist + '0a',
                borderRight: activeView === 'both' ? '1px solid var(--border)' : 'none',
                color: 'var(--text-secondary)',
              }"
            >
              <div v-if="activeView === 'both'" style="font-size:0.72rem;font-weight:700;margin-bottom:6px;" :style="{ color: viewColors.monetarist }">MONETARIST</div>
              {{ dim.monetarist }}
            </div>
            <!-- Fiscal -->
            <div
              v-if="activeView === 'both' || activeView === 'fiscal'"
              style="padding:12px 16px;font-size:0.85rem;line-height:1.6;"
              :style="{
                background: viewColors.fiscal + '0a',
                color: 'var(--text-secondary)',
              }"
            >
              <div v-if="activeView === 'both'" style="font-size:0.72rem;font-weight:700;margin-bottom:6px;" :style="{ color: viewColors.fiscal }">FISCAL THEORY</div>
              {{ dim.fiscal }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- More Prose -->
    <div class="viz-section">
      <div class="prose" style="max-width:none;">
        <h2 style="font-size:1.2rem;font-weight:600;margin-bottom:16px;">What Makes a Theory Beautiful?</h2>
        <p>
          Cochrane explicitly invokes "esthetics" — the beauty of a theory — as a criterion for
          evaluation. A beautiful economic theory is one that uses the minimum number of special
          assumptions to explain the maximum range of phenomena. By this criterion, the fiscal
          theory scores well: it requires no special theory of money, no arbitrary liquidity
          premium, no assumption about velocity stability.
        </p>
        <p>
          The monetarist framework requires a sharp distinction between "money" and "near-money"
          (bonds, bank deposits, money market funds) that is increasingly hard to maintain in
          modern financial systems. In the fiscal theory, this distinction is irrelevant —
          all government liabilities are jointly backed by fiscal capacity.
        </p>

        <h3 style="font-size:1rem;font-weight:600;margin:24px 0 12px;color:var(--text-secondary);">
          Challenges and Open Questions
        </h3>
        <p>
          Intellectual honesty requires acknowledging the challenges. The fiscal theory requires
          that people's expectations about government surpluses far in the future — perhaps 50
          or 100 years out — influence today's price level. This seems to require an implausibly
          sophisticated degree of forward-looking behavior. The monetarist alternative —
          people care about today's money supply relative to today's output — feels more cognitively
          plausible.
        </p>
        <p>
          Moreover, empirical tests are difficult because of observational equivalence (§16.6): the same
          equilibrium time series of inflation, interest rates and surpluses can be produced by an
          active-money/passive-fiscal regime or by a passive-money/active-fiscal one. The two differ in
          off-equilibrium commitments, which the data do not reveal, so distinguishing them needs
          identifying assumptions and careful study of episodes.
        </p>
        <p>
          Despite these challenges, Cochrane argues the fiscal theory can repair the foundations of
          the standard new-Keynesian models, keeping their structure while selecting equilibria in a
          different way. Cochrane's project is to show that taking fiscal
          theory seriously changes how we think about almost everything in macroeconomics — from
          the zero lower bound, to the role of central bank independence, to the design of fiscal
          institutions for an era of high government debt. Whether one ultimately accepts the
          fiscal theory or not, engaging with it rigorously sharpens one's understanding of
          why prices are what they are.
        </p>
      </div>
    </div>

    <!-- Key Equations -->
    <div class="key-equations">
      <h3>Key Equations — Chapter 15</h3>
      <EquationCard
        :latex="'MV = Py \\quad \\text{(Quantity Theory)} \\qquad \\text{vs.} \\qquad \\frac{B_{t-1}}{P_t} = E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j} \\text{ (Fiscal Theory)}'"
        description="The two competing theories of the price level. Quantity theory: P proportional to M. Fiscal theory: P determined by ratio of debt to fiscal backing."
        :highlighted="true"
        purpose="Places the two competing paradigms side by side as the central intellectual choice in monetary economics."
        intuition="The quantity theory requires a special theory of money demand, stable velocity, and a sharp distinction between money and near-money. The fiscal theory requires none of these — it treats money as just another government liability whose real value is determined by fiscal backing, exactly as equity value is determined by future dividends. The 2020-22 inflation episode sharpens the choice: QE swapped bonds for reserves without changing total liabilities, yet large fiscal deficits without surplus commitments drove inflation."
        notation="M — money supply; V — velocity of money; P — price level; y — real output; B_{t-1} — nominal government debt outstanding at the start of t; s_{t+j} — real primary surplus; beta — discount factor"
      />
      <EquationCard
        :latex="'P_t = \\frac{\\text{Nominal government liabilities}}{\\text{PV of fiscal surpluses}} = \\frac{B_{t-1}}{E_t \\sum_{j=0}^{\\infty} \\beta^j s_{t+j}}'"
        description="Government valuation equation — identical in form to the dividend discount model for equities. Inflation is a fiscal phenomenon."
        purpose="Expresses the fiscal theory's core insight as an asset-pricing equation for government debt."
        intuition="Just as a firm's share price times shares outstanding equals the present value of its future dividends, the real value of government debt equals the present value of future fiscal surpluses. The price level is the 'exchange rate' between nominal government liabilities and real goods. This framing requires no special theory of money demand, no velocity assumption, and no sharp distinction between money and bonds."
        notation="P_t — price level; B_{t-1} — total nominal government liabilities outstanding at the start of t; E_t sum beta^j s_{t+j} — present value of current and future real primary surpluses"
      />
      <EquationCard
        :latex="'\\max_{\\text{theory}} \\; \\frac{\\text{phenomena explained}}{\\text{special assumptions made}} \\quad \\text{(a heuristic, not an equation in the book)}'"
        description="A heuristic summary of the esthetic criterion: a theory is beautiful if it explains many phenomena with few special assumptions. Fiscal theory requires no special theory of money or velocity."
        purpose="Formalizes Cochrane's meta-criterion for evaluating competing macroeconomic theories."
        intuition="A beautiful theory maximizes explanatory power per assumption. The monetarist framework requires special assumptions: a unique 'money' asset, a stable velocity, an interest-elastic money demand function, and a sharp money/near-money boundary that modern financial innovation has blurred. The fiscal theory dispenses with all of these, using only the government budget constraint and standard asset pricing — tools every economist already accepts for firms."
        notation="assumptions — special modeling postulates required by the theory; phenomena explained — range of macroeconomic observations the theory accounts for"
      />
    </div>

    <AppendixNotes :chapter="15" />
    <PracticeQuestions :chapter="15" />
    <EquationDrawer :chapter="15" />
  </div>
</template>

<style scoped>
.chapter-subtitle { color: var(--text-secondary); font-size: 0.95rem; margin-top: 8px; max-width: 720px; line-height: 1.6; }
</style>
