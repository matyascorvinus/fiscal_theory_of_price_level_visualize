import katex from 'katex'

export function useMath() {
  function renderMath(latex: string, displayMode = true): string {
    try {
      return katex.renderToString(latex, { displayMode, throwOnError: false, trust: true })
    } catch {
      return latex
    }
  }

  function renderInline(latex: string): string {
    return renderMath(latex, false)
  }

  return { renderMath, renderInline }
}
