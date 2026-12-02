/** Anthropic warm dark palette — single source of truth for JS/TS */
export const colors = {
  bg:          '#1a1815',
  panel:       '#201d18',
  card:        '#2a251d',
  highlight:   '#252118',
  border:      '#3a352b',
  text:        '#e8e6e3',
  muted:       '#9a9389',
  dim:         '#6a6158',
  accent:      '#C15F3C',
  accentDark:  '#A14A2F',
  accentLight: '#D4795A',
  red:         '#ff6b6b',
  green:       '#4caf50',
  yellow:      '#f3df31',
  blue:        '#42a5f5',
  magenta:     '#ab47bc',
  cyan:        '#26c6da',
} as const

export type Color = keyof typeof colors

/** Part color coding */
export const partColors: Record<string, string> = {
  'Part I':   colors.accent,
  'Part II':  colors.cyan,
  'Part III': colors.yellow,
  'Part IV':  colors.green,
  'Part V':   colors.magenta,
  'Part VI':  colors.blue,
}

export interface ChapterMeta {
  id: number
  slug: string
  title: string
  part: string
  route: string
  prereqs: number[]
}

export const chapters: ChapterMeta[] = [
  { id: 0,  slug: 'introduction',       title: 'Introduction',                   part: 'Part I',   route: '/ch/introduction',       prereqs: [] },
  { id: 1,  slug: 'two-period',         title: 'A Two-Period Model',             part: 'Part I',   route: '/ch/two-period',         prereqs: [0] },
  { id: 2,  slug: 'intertemporal',      title: 'An Intertemporal Model',         part: 'Part I',   route: '/ch/intertemporal',      prereqs: [1] },
  { id: 3,  slug: 'generality',         title: 'A Bit of Generality',            part: 'Part I',   route: '/ch/generality',         prereqs: [2] },
  { id: 4,  slug: 'debt-deficits',      title: 'Debt, Deficits, Discount Rates', part: 'Part I',   route: '/ch/debt-deficits',      prereqs: [3] },
  { id: 5,  slug: 'sticky-price',       title: 'Sticky Price Models',            part: 'Part I',   route: '/ch/sticky-price',       prereqs: [3] },
  { id: 6,  slug: 'fiscal-constraints', title: 'Fiscal Constraints',             part: 'Part I',   route: '/ch/fiscal-constraints', prereqs: [3] },
  { id: 7,  slug: 'long-term-debt',     title: 'Long-Term Debt Dynamics',        part: 'Part I',   route: '/ch/long-term-debt',     prereqs: [3] },
  { id: 8,  slug: 'assets-choices',     title: 'Assets and Choices',             part: 'Part II',  route: '/ch/assets-choices',     prereqs: [7] },
  { id: 9,  slug: 'better-rules',       title: 'Better Rules',                   part: 'Part II',  route: '/ch/better-rules',       prereqs: [8] },
  { id: 10, slug: 'balance-sheets',     title: 'Balance Sheets',                 part: 'Part II',  route: '/ch/balance-sheets',     prereqs: [8] },
  { id: 11, slug: 'monetary-policies',  title: 'Monetary Policies',              part: 'Part III', route: '/ch/monetary-policies',  prereqs: [10] },
  { id: 12, slug: 'interest-rates',     title: 'Interest Rate Targets',          part: 'Part III', route: '/ch/interest-rates',     prereqs: [11] },
  { id: 13, slug: 'monetary-institutions', title: 'Monetary Institutions',       part: 'Part III', route: '/ch/monetary-institutions', prereqs: [11] },
  { id: 14, slug: 'stories-histories',  title: 'Stories and Histories',          part: 'Part III', route: '/ch/stories-histories',  prereqs: [11] },
  { id: 15, slug: 'esthetics',          title: 'Esthetics and Philosophy',       part: 'Part III', route: '/ch/esthetics',          prereqs: [14] },
  { id: 16, slug: 'new-keynesian',      title: 'The New-Keynesian Model',        part: 'Part IV',  route: '/ch/new-keynesian',      prereqs: [5] },
  { id: 17, slug: 'keynesian-sticky',   title: 'Keynesian Sticky Prices',        part: 'Part IV',  route: '/ch/keynesian-sticky',   prereqs: [16] },
  { id: 18, slug: 'history-implications', title: 'History and Implications',     part: 'Part IV',  route: '/ch/history-implications', prereqs: [16, 17] },
  { id: 19, slug: 'monetarism',         title: 'Monetarism',                     part: 'Part IV',  route: '/ch/monetarism',         prereqs: [3] },
  { id: 20, slug: 'zero-bound',         title: 'The Zero Bound',                 part: 'Part IV',  route: '/ch/zero-bound',         prereqs: [16, 19] },
  { id: 21, slug: 'covid-inflation',    title: 'COVID-19 Inflation',             part: 'Part IV',  route: '/ch/covid-inflation',    prereqs: [4, 20] },
  { id: 22, slug: 'observational-equiv', title: 'Observational Equivalence',     part: 'Part V',   route: '/ch/observational-equiv', prereqs: [16] },
  { id: 23, slug: 'past-present',       title: 'Past and Present',               part: 'Part V',   route: '/ch/past-present',       prereqs: [] },
  { id: 24, slug: 'tests-models',       title: 'Tests, Models, Applications',    part: 'Part V',   route: '/ch/tests-models',       prereqs: [4, 22] },
  { id: 25, slug: 'future',             title: 'The Future',                     part: 'Part V',   route: '/ch/future',             prereqs: [] },
  // Not a book chapter: companion page for Cochrane's Online Appendix (our own derivations + link)
  { id: 26, slug: 'online-appendix',    title: 'Online Appendix',                part: 'Part VI',  route: '/ch/online-appendix',    prereqs: [] },
]

export function getPartForChapter(chId: number): string {
  const ch = chapters.find(c => c.id === chId)
  return ch?.part || 'Part I'
}

export function getPartColor(chId: number): string {
  const part = getPartForChapter(chId)
  return partColors[part] || colors.accent
}
