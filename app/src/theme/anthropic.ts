export interface ChapterMeta {
  id: number
  slug: string
  title: string
  component: string
  part: number
}

export interface PartMeta {
  id: number
  title: string
  color: string
  chapters: number[]
}

export const PARTS: PartMeta[] = [
  { id: 1, title: 'Part I: The Fiscal Theory', color: '#C15F3C', chapters: [0,1,2,3,4,5,6,7] },
  { id: 2, title: 'Part II: Assets, Rules, and Institutions', color: '#26c6da', chapters: [8,9,10] },
  { id: 3, title: 'Part III: Monetary Doctrines & Histories', color: '#f3df31', chapters: [11,12,13,14,15] },
  { id: 4, title: 'Part IV: Money, Interest Rates, Regimes', color: '#4caf50', chapters: [16,17,18,19,20,21] },
  { id: 5, title: 'Part V: Past, Present, and Future', color: '#ab47bc', chapters: [22,23,24,25] },
]

export const CHAPTERS: ChapterMeta[] = [
  { id: 0, slug: 'introduction', title: 'Introduction', component: 'Ch00Introduction', part: 1 },
  { id: 1, slug: 'two-period', title: 'A Two-Period Model', component: 'Ch01TwoPeriod', part: 1 },
  { id: 2, slug: 'intertemporal', title: 'An Intertemporal Model', component: 'Ch02Intertemporal', part: 1 },
  { id: 3, slug: 'generality', title: 'A Bit of Generality', component: 'Ch03Generality', part: 1 },
  { id: 4, slug: 'debt-deficits', title: 'Debt, Deficits, Discount Rates', component: 'Ch04DebtDeficits', part: 1 },
  { id: 5, slug: 'sticky-price', title: 'Sticky Price Models', component: 'Ch05StickyPrice', part: 1 },
  { id: 6, slug: 'fiscal-constraints', title: 'Fiscal Constraints', component: 'Ch06FiscalConstraints', part: 1 },
  { id: 7, slug: 'long-term-debt', title: 'Long-Term Debt Dynamics', component: 'Ch07LongTermDebt', part: 1 },
  { id: 8, slug: 'assets-choices', title: 'Assets and Choices', component: 'Ch08AssetsChoices', part: 2 },
  { id: 9, slug: 'better-rules', title: 'Better Rules', component: 'Ch09BetterRules', part: 2 },
  { id: 10, slug: 'balance-sheets', title: 'Balance Sheets', component: 'Ch10BalanceSheets', part: 2 },
  { id: 11, slug: 'monetary-policies', title: 'Monetary Policies', component: 'Ch11MonetaryPolicies', part: 3 },
  { id: 12, slug: 'interest-rates', title: 'Interest Rate Targets', component: 'Ch12InterestRates', part: 3 },
  { id: 13, slug: 'monetary-institutions', title: 'Monetary Institutions', component: 'Ch13MonetaryInstitutions', part: 3 },
  { id: 14, slug: 'stories-histories', title: 'Stories and Histories', component: 'Ch14StoriesHistories', part: 3 },
  { id: 15, slug: 'esthetics', title: 'Esthetics and Philosophy', component: 'Ch15Esthetics', part: 3 },
  { id: 16, slug: 'new-keynesian', title: 'The New-Keynesian Model', component: 'Ch16NewKeynesian', part: 4 },
  { id: 17, slug: 'keynesian-sticky', title: 'Keynesian Sticky Prices', component: 'Ch17KeynesianSticky', part: 4 },
  { id: 18, slug: 'history-implications', title: 'History and Implications', component: 'Ch18HistoryImplications', part: 4 },
  { id: 19, slug: 'monetarism', title: 'Monetarism', component: 'Ch19Monetarism', part: 4 },
  { id: 20, slug: 'zero-bound', title: 'The Zero Bound', component: 'Ch20ZeroBound', part: 4 },
  { id: 21, slug: 'covid-inflation', title: 'COVID-19 Inflation', component: 'Ch21CovidInflation', part: 4 },
  { id: 22, slug: 'observational-equiv', title: 'Observational Equivalence', component: 'Ch22ObservationalEquiv', part: 5 },
  { id: 23, slug: 'past-present', title: 'Past and Present', component: 'Ch23PastPresent', part: 5 },
  { id: 24, slug: 'tests-models', title: 'Tests, Models, Applications', component: 'Ch24TestsModels', part: 5 },
  { id: 25, slug: 'future', title: 'The Future', component: 'Ch25Future', part: 5 },
]

export function getPartForChapter(chId: number): PartMeta {
  return PARTS.find(p => p.chapters.includes(chId)) || PARTS[0]
}

export function getPartColor(chId: number): string {
  return getPartForChapter(chId).color
}
