// Matching for the notation helper (components/NotationHelper.vue).
// Glossary: src/data/notation.json — our own definitions, written for this site.

export interface NotationNote { chapters: number[]; text: string }
export interface NotationEntry {
  id: string
  tex: string
  texForms?: string[]
  name: string
  aliases: string[]
  category: string
  meaning: string
  eq?: string
  eqRef?: string
  chapters: number[]
  notes?: NotationNote[]
  related?: string[]
}

const GREEK: Record<string, string> = {
  α: 'alpha', β: 'beta', γ: 'gamma', δ: 'delta', ε: 'epsilon', ϵ: 'epsilon', ζ: 'zeta', η: 'eta', θ: 'theta',
  ι: 'iota', κ: 'kappa', λ: 'lambda', μ: 'mu', ν: 'nu', ξ: 'xi', π: 'pi', ρ: 'rho', σ: 'sigma', τ: 'tau',
  υ: 'upsilon', φ: 'phi', ϕ: 'phi', χ: 'chi', ψ: 'psi', ω: 'omega',
  // capitals are different symbols in the book (Λ = discount factor, λ = root), so keep them apart
  Γ: 'big gamma', Δ: 'big delta', Θ: 'big theta', Λ: 'big lambda', Ξ: 'big xi', Π: 'big pi', Σ: 'big sigma',
  Φ: 'big phi', Ψ: 'big psi', Ω: 'big omega',
}
const COMBINING: Record<string, string> = { '̃': ' tilde', '̄': ' bar', '̂': ' hat', '̇': ' dot' }
const FILLER = new Set([
  'what', 'whats', 'is', 'are', 'the', 'an', 'does', 'do', 'mean', 'means', 'meaning', 'of', 'symbol', 'stand',
  'stands', 'for', 'in', 'this', 'chapter', 'notation', 'define', 'definition', 'explain', 'please', 'tell', 'me', 'about',
  'variable', 'parameter', 'letter', 'greek', 'here', 'on', 'page', 'and', 'or', 'to', 'use', 'used', 'with', 'how',
  'mathrm', 'text', 'left', 'right', 'operatorname', 'mathbb', 'boldsymbol', 'bm', 'displaystyle',
])

/** Lowercase word tokens from free text, Unicode Greek, or LaTeX. */
export function tokens(s: string): string[] {
  // English article "a" (followed by a space and a word) is filler; "a(\\rho)", "a(L)", "a_x" are symbols
  let t = s.replace(/(^|\s)a\s+(?=(?!(?:alpha|beta|gamma|delta|theta|kappa|lambda|sigma|omega|epsilon|varepsilon)\b)[a-zA-Z]{4,})/g, '$1').normalize('NFD')
  for (const [k, v] of Object.entries(COMBINING)) t = t.split(k).join(v)
  t = t.replace(/[̀-ͯ]/g, '')
  t = [...t].map(c => (GREEK[c] ? ` ${GREEK[c]} ` : c)).join('')
  t = t
    .replace(/\\(var)?(epsilon|phi|theta|rho|pi|sigma)(?![a-zA-Z])/g, ' $2 ')
    .replace(/\\(Gamma|Delta|Theta|Lambda|Xi|Pi|Sigma|Phi|Psi|Omega)(?![a-zA-Z])/g, ' big $1 ')
    .replace(/\b(Gamma|Delta|Theta|Lambda|Xi|Sigma|Phi|Psi|Omega)\b/g, ' big $1 ')
    .replace(/\\([a-zA-Z]+)/g, ' $1 ')
    .replace(/\*/g, ' star ')                                   // r^* vs r
    .replace(/[_^{}()[\],.;:!?'"`/|=+<>~\\-]/g, ' ')
    .replace(/([a-z])([0-9])/gi, '$1 $2')
    .toLowerCase()
  return t.split(/\s+/).filter(w => w && !FILLER.has(w))
}

const key = (s: string) => tokens(s).join(' ')

export interface Match { entry: NotationEntry; score: number }

/** Rank glossary entries for a question. */
export function search(query: string, entries: NotationEntry[], chapter?: number): Match[] {
  const q = tokens(query)
  if (!q.length) return []
  const qk = q.join(' ')
  const rawLead = (query.trim().match(/^[A-Za-z]/) ?? [''])[0]
  const out: Match[] = []
  for (const e of entries) {
    const symKeys = [e.tex, ...(e.texForms ?? []), e.id.replace(/_/g, ' '), ...e.aliases].map(key).filter(Boolean)
    const nameKey = key(e.name)
    let score = 0
    if (symKeys.includes(qk)) score = 100
    else if (nameKey === qk) score = 95
    else {
      // every query token found among the entry's words → strong; partial overlap → weaker
      const words = new Set([...symKeys.join(' ').split(' '), ...nameKey.split(' ')])
      const hit = q.filter(w => words.has(w) || [...words].some(x => x.length > 3 && w.length > 3 && (x.startsWith(w) || w.startsWith(x))))
      if (hit.length) {
        const frac = hit.length / q.length
        score = 60 * frac * frac + (symKeys.some(k => k.startsWith(qk) || qk.startsWith(k)) ? 15 : 0)
        if (q.length === 1 && symKeys.some(k => k.split(' ')[0] === q[0])) score += 10  // "theta" → θ-family
      }
    }
    if (score > 0 && chapter !== undefined && e.chapters.includes(chapter)) score += 4
    // Short symbol-like queries: capitals are different symbols in the book (R vs r, R* vs r*)
    if (score > 0 && rawLead && query.trim().length <= 4) {
      const lead = (e.tex.match(/^[A-Za-z]/) ?? [''])[0]
      if (lead && lead !== rawLead && lead.toLowerCase() === rawLead.toLowerCase()) score -= 10
    }
    if (score > 0) out.push({ entry: e, score })
  }
  return out.sort((a, b) => b.score - a.score)
}

const squash = (s: string) => s.replace(/\s+/g, '').replace(/\\[,;:! ]/g, '').replace(/\{([a-zA-Z0-9])\}/g, '$1')

/** Glossary entries whose LaTeX appears in the page's rendered math (KaTeX keeps the source in annotations). */
export function symbolsOnPage(root: ParentNode, entries: NotationEntry[]): NotationEntry[] {
  const src = squash([...root.querySelectorAll('annotation[encoding="application/x-tex"]')].map(a => a.textContent ?? '').join(' '))
  if (!src) return []
  const found: NotationEntry[] = []
  for (const e of entries) {
    const forms = [e.tex, ...(e.texForms ?? [])].map(squash).filter(f => f.length >= 2 && /[\\_^]/.test(f))
    const hit = forms.some(f => {
      let i = src.indexOf(f)
      while (i >= 0) {
        const prev = src[i - 1] ?? ''
        const next = src[i + f.length] ?? ''
        // a form starting with a letter must not continue a word or command: i_t inside \pi_t is not i_t
        const startOk = /^\\/.test(f) || !/[a-zA-Z\\]/.test(prev)
        const endOk = !/[a-zA-Z]/.test(next) || /[_^]$/.test(f)
        if (startOk && endOk) return true
        i = src.indexOf(f, i + 1)
      }
      return false
    })
    if (hit) found.push(e)
  }
  return found
}

/** Note that applies to a given chapter, if any. */
export function noteFor(e: NotationEntry, chapter?: number): NotationNote | undefined {
  if (chapter === undefined) return undefined
  return e.notes?.find(n => n.chapters.includes(chapter))
}
