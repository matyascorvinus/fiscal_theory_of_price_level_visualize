// Prose with inline math → HTML.
//   $...$    inline KaTeX
//   $$...$$  display KaTeX (own line)
//   blank line → new paragraph (only when `paragraphs` is true)
// Everything outside math is HTML-escaped, so data files cannot inject markup.
import katex from 'katex'

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

function renderMath(src: string, display: boolean): string {
  return katex.renderToString(src, { throwOnError: false, displayMode: display, strict: 'ignore' })
}

function inline(s: string): string {
  return s
    .split(/(\$\$[\s\S]+?\$\$|\$[^$]+\$)/g)
    .map(part => {
      if (part.length > 4 && part.startsWith('$$') && part.endsWith('$$')) return renderMath(part.slice(2, -2), true)
      if (part.length > 2 && part.startsWith('$') && part.endsWith('$')) return renderMath(part.slice(1, -1), false)
      return esc(part)
    })
    .join('')
}

export function proseHtml(s: string, paragraphs = false): string {
  if (!paragraphs) return inline(s)
  return s
    .split(/\n\s*\n/)
    .map(p => p.trim())
    .filter(Boolean)
    .map(p => `<p>${inline(p)}</p>`)
    .join('')
}

/** Every math segment in a prose string, for build-time validation. */
export function mathSegments(s: string): { src: string; display: boolean }[] {
  const out: { src: string; display: boolean }[] = []
  for (const m of s.matchAll(/\$\$([\s\S]+?)\$\$|\$([^$]+)\$/g)) {
    out.push(m[1] !== undefined ? { src: m[1], display: true } : { src: m[2], display: false })
  }
  return out
}
