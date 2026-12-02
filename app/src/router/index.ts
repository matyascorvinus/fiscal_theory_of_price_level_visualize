import { createRouter, createWebHashHistory, type RouteRecordRaw } from 'vue-router'
import { chapters } from '../theme/anthropic'

const chapterModules = import.meta.glob('../chapters/*.vue')

const componentMap: Record<string, string> = {
  0: 'Ch00Introduction', 1: 'Ch01TwoPeriod', 2: 'Ch02Intertemporal',
  3: 'Ch03Generality', 4: 'Ch04DebtDeficits', 5: 'Ch05StickyPrice',
  6: 'Ch06FiscalConstraints', 7: 'Ch07LongTermDebt', 8: 'Ch08AssetsChoices',
  9: 'Ch09BetterRules', 10: 'Ch10BalanceSheets', 11: 'Ch11MonetaryPolicies',
  12: 'Ch12InterestRates', 13: 'Ch13MonetaryInstitutions', 14: 'Ch14StoriesHistories',
  15: 'Ch15Esthetics', 16: 'Ch16NewKeynesian', 17: 'Ch17KeynesianSticky',
  18: 'Ch18HistoryImplications', 19: 'Ch19Monetarism', 20: 'Ch20ZeroBound',
  21: 'Ch21CovidInflation', 22: 'Ch22ObservationalEquiv', 23: 'Ch23PastPresent',
  24: 'Ch24TestsModels', 25: 'Ch25Future', 26: 'AppOnlineAppendix',
}

const routes: RouteRecordRaw[] = [
  { path: '/', redirect: '/ch/introduction' },
  ...chapters.map(ch => ({
    path: `/ch/${ch.slug}`,
    name: componentMap[ch.id],
    component: chapterModules[`../chapters/${componentMap[ch.id]}.vue`],
    meta: { chapter: ch.id, title: ch.title },
  })),
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

export default router
