<script setup lang="ts">
// Plain-English cards explaining what each slider's parameter means.
// Place directly under the sliders it describes:
//   <ParamHints :items="[{ sym: '\\kappa', name: 'Phillips-curve slope', text: '...' }]" />
// `sym` is inline LaTeX (bound JS string, so write '\\kappa' in templates).
import katex from 'katex'

defineProps<{
  items: { sym: string; name: string; text: string }[]
}>()

function tex(s: string) {
  return katex.renderToString(s, { throwOnError: false, displayMode: false })
}
</script>

<template>
  <div class="param-hints">
    <div v-for="it in items" :key="it.sym + it.name" class="hint">
      <span class="hint-sym" v-html="tex(it.sym)" />
      <span class="hint-text"><strong>{{ it.name }}</strong> — {{ it.text }}</span>
    </div>
  </div>
</template>

<style scoped>
.param-hints {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 8px 14px;
  margin: 4px 0 14px;
}
.hint {
  display: flex;
  gap: 10px;
  align-items: baseline;
  background: var(--surface);
  border-radius: 6px;
  padding: 7px 10px;
  border-left: 2px solid var(--border);
}
.hint-sym {
  color: var(--accent);
  font-size: 14px;
  min-width: 28px;
  flex-shrink: 0;
}
.hint-text {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.5;
}
.hint-text strong { color: var(--text-primary); font-weight: 600; }
</style>
