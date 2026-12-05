<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import katex from 'katex'

const props = defineProps<{
  latex: string
  label?: string
}>()

const el = ref<HTMLElement>()

const STACK_COLOR = '#9b97a0'

/**
 * Narrow-screen variant of a labelled system: in a top-level `\begin{aligned}`, every row
 * "lhs &= rhs && \text{label}" becomes two rows, the equation and then the label on its own small
 * grey line, so the label column no longer has to fit beside the equations.
 */
function stacked(latex: string): string | null {
  const open = '\\begin{aligned}', close = '\\end{aligned}'
  const a = latex.indexOf(open), b = latex.lastIndexOf(close)
  if (a < 0 || b < a) return null
  const body = latex.slice(a + open.length, b)
  // split at top level (outside braces and nested environments)
  const rows: string[] = []
  let depth = 0, cur = ''
  for (let i = 0; i < body.length; i++) {
    const ch = body[i]
    if (body.startsWith('\\begin{', i)) depth++
    if (body.startsWith('\\end{', i)) depth--
    if (ch === '{') depth++
    if (ch === '}') depth--
    if (depth === 0 && body.startsWith('\\\\', i)) { rows.push(cur); cur = ''; i++; continue }
    if (ch === '\\' && i + 1 < body.length) { cur += ch + body[i + 1]; i++; continue }
    cur += ch
  }
  rows.push(cur)
  let changed = false
  const out = rows.map(row => {
    // first top-level "&&"
    let d = 0
    for (let i = 0; i < row.length - 1; i++) {
      if (row.startsWith('\\begin{', i)) d++
      if (row.startsWith('\\end{', i)) d--
      if (row[i] === '{') d++
      if (row[i] === '}') d--
      if (row[i] === '\\') { i++; continue }
      if (d === 0 && row[i] === '&' && row[i + 1] === '&') {
        const label = row.slice(i + 2).trim()
        if (!label) return row
        changed = true
        return `${row.slice(0, i)} \\\\ & \\quad {\\small\\color{${STACK_COLOR}} ${label}}`
      }
    }
    return row
  })
  return changed ? latex.slice(0, a) + open + out.join(' \\\\ ') + close + latex.slice(b + close.length) : null
}

function renderInto(box: HTMLElement, latex: string) {
  try {
    box.innerHTML = katex.renderToString(latex, { displayMode: true, throwOnError: false, trust: true })
  } catch {
    box.textContent = latex
  }
}

function render() {
  if (!el.value) return
  renderInto(el.value, props.latex)
  nextTick(fit)
}

// Width the rendered math needs relative to the box (1 = fits exactly), measured from the visible
// glyphs: KaTeX's box metrics under-report aligned systems, and its hidden MathML copy must be ignored.
function need(box: HTMLElement): number {
  const k = box.querySelector<HTMLElement>('.katex')
  const html = box.querySelector<HTMLElement>('.katex-html')
  if (!k || !html || box.clientWidth <= 0) return 1
  k.style.fontSize = ''
  let lo = Infinity, hi = -Infinity
  const walker = document.createTreeWalker(html, NodeFilter.SHOW_TEXT)
  const range = document.createRange()
  while (walker.nextNode()) {
    const t = walker.currentNode
    if (!t.textContent?.trim()) continue
    range.selectNodeContents(t)
    for (const r of range.getClientRects()) {
      if (r.width === 0) continue
      lo = Math.min(lo, r.left); hi = Math.max(hi, r.right)
    }
  }
  if (!isFinite(lo)) return 1
  return (hi - lo) / (box.clientWidth - 8)
}

// Fit a too-wide equation to its box. A labelled system that would have to shrink below 85% is
// re-laid out with each label under its equation; then shrink (down to 70%); beyond that it scrolls.
function fit() {
  const box = el.value
  if (!box) return
  renderInto(box, props.latex)
  let ratio = need(box)
  if (ratio > 1 / 0.85) {
    const alt = stacked(props.latex)
    if (alt) {
      renderInto(box, alt)
      ratio = need(box)
    }
  }
  const k = box.querySelector<HTMLElement>('.katex')
  if (k && ratio > 1) {
    const base = parseFloat(getComputedStyle(k).fontSize)
    k.style.fontSize = `${Math.max(0.7, 1 / ratio) * base}px`
  }
}

let ro: ResizeObserver | null = null
// Re-fit once web fonts (KaTeX's math fonts) have loaded: measuring with fallback fonts under-estimates widths.
const onFonts = () => fit()
onMounted(() => {
  render()
  document.fonts?.ready.then(onFonts)
  document.fonts?.addEventListener?.('loadingdone', onFonts)
  let lastW = 0
  ro = new ResizeObserver(entries => {
    const w = Math.round(entries[0]?.contentRect.width ?? 0)
    if (w !== lastW) { lastW = w; fit() }   // re-layout only when the width changes
  })
  if (el.value) ro.observe(el.value)
})
onUnmounted(() => { ro?.disconnect(); document.fonts?.removeEventListener?.('loadingdone', onFonts) })
watch(() => props.latex, render)
</script>

<template>
  <div class="viz-eq-wrap">
    <span v-if="label" class="viz-eq-label">{{ label }}</span>
    <div ref="el" class="viz-eq-body" />
  </div>
</template>

<style scoped>
.viz-eq-wrap {
  display: flex;
  align-items: center;
  gap: 10px;
  margin: 10px 0 16px;
  padding: 10px 18px;
  background: rgba(193, 95, 60, 0.06);
  border-left: 3px solid #C15F3C;
  border-radius: 0 6px 6px 0;
  overflow-x: auto;
}
.viz-eq-label {
  flex-shrink: 0;
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #C15F3C;
  opacity: 0.8;
}
.viz-eq-body {
  flex: 1;
  min-width: 0;
  text-align: center;
  color: var(--text, #e5e7eb);
}
/* Narrow content column (iPad with sidebar): label on its own line, slightly smaller math so most
   equations fit; anything still wider scrolls sideways inside the box. */
@media (max-width: 1100px) {
  .viz-eq-wrap { flex-wrap: wrap; padding: 8px 12px; }
  .viz-eq-label { flex-basis: 100%; }
  .viz-eq-body { overflow-x: auto; }
  .viz-eq-body :deep(.katex) { font-size: 1.02em; }
}
</style>
