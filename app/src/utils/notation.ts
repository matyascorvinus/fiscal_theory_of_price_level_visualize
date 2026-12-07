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
  Γ: 'gamma', Δ: 'delta', Θ: 'theta', Λ: 'lambda', Ξ: 'xi', Π: 'pi', Σ: 'sigma', Φ: 'phi', Ψ: 'psi', Ω: 'omega',
}
const COMBINING: Record<string, string> = { '̃': ' tilde', '̄': ' bar', '̂': ' hat', '̇': ' dot' }
const FILLER = new Set([
  'what', 'whats', 'is', 'are', 'the', 'a', 'an', 'does', 'do', 'mean', 'means', 'meaning', 'of', 'symbol', 'stand',
  'stands', 'for', 'in', 'this', 'chapter', 'notation', 'define', 'definition', 'explain', 'please', 'tell', 'me', 'about',
  'variable', 'parameter', 'letter', 'greek', 'here', 'on', 'page', 'and', 'or', 'to', 'use', 'used', 'with', 'how',
  'mathrm', 'text', 'left', 'right', 'operatorname', 'mathbb', 'boldsymbol', 'bm', 'displaystyle',
])

/** Lowercase word tokens from free text, Unicode Greek, or LaTeX. */
export function tokens(s: string): string[] {
  let t = s.normalize('NFD')
  for (const [k, v] of Object.entries(COMBINING)) t = t.split(k).join(v)
  t = t.replace(/[̀-ͯ]/g, '')
  t = [...t].map(c => (GREEK[c] ? ` ${GREEK[c]} ` : c)).join('')
  t = t
    .replace(/\\(var)?(epsilon|phi|theta|rho|pi|sigma)/g, ' $2 ')
    .replace(/\\([a-zA-Z]+)/g, ' $1 ')
    .replace(/[_^{}()[\],.;:!?'"`*/|=+<>~\\-]/g, ' ')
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
        const next = src[i + f.length] ?? ''
        if (!/[a-zA-Z]/.test(next) || /[_^]$/.test(f)) return true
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
