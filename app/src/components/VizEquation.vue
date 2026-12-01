<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import katex from 'katex'

const props = defineProps<{
  latex: string
  label?: string
}>()

const el = ref<HTMLElement>()

function render() {
  if (!el.value) return
  try {
    el.value.innerHTML = katex.renderToString(props.latex, {
      displayMode: true,
      throwOnError: false,
      trust: true,
    })
  } catch {
    el.value.textContent = props.latex
  }
  nextTick(fit)
}

// Shrink a too-wide equation to fit its box (down to 70%); beyond that it scrolls sideways.
function fit() {
  const box = el.value
  const k = box?.querySelector<HTMLElement>('.katex')
  if (!box || !k) return
  k.style.fontSize = ''
  const avail = box.clientWidth
  const need = k.scrollWidth
  if (avail > 0 && need > avail) {
    const base = parseFloat(getComputedStyle(k).fontSize)
    k.style.fontSize = `${Math.max(0.7, (avail - 4) / need) * base}px`
  }
}

let ro: ResizeObserver | null = null
onMounted(() => {
  render()
  ro = new ResizeObserver(() => fit())
  if (el.value) ro.observe(el.value)
})
onUnmounted(() => ro?.disconnect())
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
