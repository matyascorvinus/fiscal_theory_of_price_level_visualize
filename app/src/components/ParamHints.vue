<script setup lang="ts">
// Plain-English cards explaining what each slider's parameter means.
// Place directly under the sliders it describes:
//   <ParamHints :items="[{ sym: '\\kappa', name: 'Phillips-curve slope',
//       eq: '\\pi_t = \\beta E_t\\pi_{t+1} + \\kappa x_t',
//       text: 'How strongly inflation $\\pi_t$ responds to the output gap $x_t$ ...' }]" />
// `sym` and `eq` are LaTeX; `text` is prose with inline math between $...$ (bound JS strings,
// so write '\\kappa' in templates). `eq` names the model equation the parameter enters, and must
// be one of the equations displayed above the chart.
import katex from 'katex'

defineProps<{
  items: { sym: string; name: string; text: string; eq?: string }[]
}>()

const tex = (s: string) => katex.renderToString(s, { throwOnError: false, displayMode: false })
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

// Prose with $...$ math segments → HTML
function prose(s: string) {
  return s.split(/(\$[^$]+\$)/g)
    .map(part => part.startsWith('$') && part.endsWith('$') && part.length > 2 ? tex(part.slice(1, -1)) : esc(part))
    .join('')
}
</script>

<template>
  <div class="param-hints">
    <div v-for="it in items" :key="it.sym + it.name" class="hint">
      <span class="hint-sym" v-html="tex(it.sym)" />
      <span class="hint-body">
        <span class="hint-text"><strong v-html="prose(it.name)" /> — <span v-html="prose(it.text)" /></span>
        <span v-if="it.eq" class="hint-eq"><span class="hint-eq-label">enters</span><span v-html="tex(it.eq)" /></span>
      </span>
    </div>
  </div>
</template>

<style scoped>
.param-hints {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 8px 14px;
  margin: 4px 0 14px;
  grid-column: 1 / -1;   /* span the full row when placed inside a grid container */
}
.hint {
  display: flex;
  gap: 10px;
  align-items: baseline;
  background: var(--surface);
  border-radius: 6px;
  padding: 7px 10px;
  border-left: 2px solid var(--border);
  min-width: 0;
}
.hint-sym {
  color: var(--accent);
  font-size: 14px;
  min-width: 28px;
  flex-shrink: 0;
}
.hint-body { display: flex; flex-direction: column; gap: 5px; min-width: 0; }
.hint-text {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.55;
}
.hint-text strong { color: var(--text-primary); font-weight: 600; }
.hint-text :deep(.katex) { font-size: 1.05em; }
.hint-eq {
  font-size: 12px;
  color: var(--text-primary);
  overflow-x: auto;
  display: flex;
  align-items: baseline;
  gap: 6px;
  padding-top: 4px;
  border-top: 1px dashed var(--border);
}
.hint-eq-label {
  font-size: 9.5px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--accent);
  flex-shrink: 0;
}
</style>
