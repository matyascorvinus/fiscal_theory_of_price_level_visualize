<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import katex from 'katex'

const props = withDefaults(defineProps<{
  latex: string
  label?: string
  tag?: string
  description?: string
  highlighted?: boolean
  color?: string
  // structured explanation props
  purpose?: string     // what this equation does / why it exists
  intuition?: string   // economic/mathematical intuition
  notation?: string    // key symbols, semicolon-separated e.g. "β — discount; k — capital"
}>(), {
  highlighted: false,
})

const container = ref<HTMLElement>()

function render() {
  if (!container.value) return
  try {
    container.value.innerHTML = katex.renderToString(props.latex, {
      displayMode: true,
      throwOnError: false,
      trust: true,
    })
  } catch {
    container.value.textContent = props.latex
  }
}

onMounted(render)
watch(() => props.latex, render)

// Parse "sym — meaning; sym — meaning" into [{sym, meaning}]
const notationItems = computed(() => {
  if (!props.notation) return []
  return props.notation.split(';').map(s => {
    const idx = s.indexOf('—')
    if (idx === -1) return { sym: s.trim(), meaning: '' }
    return { sym: s.slice(0, idx).trim(), meaning: s.slice(idx + 1).trim() }
  }).filter(x => x.sym)
})

const hasExplainer = computed(() => !!(props.purpose || props.intuition || props.notation))
</script>

<template>
  <div class="eq-card" :class="{ highlight: highlighted }" :style="color ? { '--eq-accent': color } : {}">
    <div class="eq-header" v-if="tag || label">
      <span class="eq-tag mono" v-if="tag">({{ tag }})</span>
      <span class="eq-label" v-if="label">{{ label }}</span>
    </div>
    <div ref="container" class="eq-body" />
    <p class="eq-desc" v-if="description">{{ description }}</p>

    <div class="eq-explainer" v-if="hasExplainer">
      <div class="explainer-divider" />
      <div class="explainer-row" v-if="purpose">
        <span class="explainer-pill purpose">Purpose</span>
        <span class="explainer-text">{{ purpose }}</span>
      </div>
      <div class="explainer-row" v-if="intuition">
        <span class="explainer-pill intuition">Intuition</span>
        <span class="explainer-text">{{ intuition }}</span>
      </div>
      <div class="explainer-row notation-row" v-if="notationItems.length">
        <span class="explainer-pill notation">Notation</span>
        <span class="notation-list">
          <span class="notation-item" v-for="(item, i) in notationItems" :key="i">
            <code class="notation-sym">{{ item.sym }}</code>
            <span class="notation-meaning" v-if="item.meaning"> — {{ item.meaning }}</span>
          </span>
        </span>
      </div>
    </div>
  </div>
</template>

<style scoped>
.eq-card {
  --eq-accent: var(--accent);
  background: var(--card);
  border: 1px solid var(--border);
  border-left: 3px solid var(--eq-accent);
  border-radius: var(--radius);
  padding: 12px 16px;
  transition: border-color 0.2s, background 0.2s;
}
.eq-card.highlight {
  background: var(--highlight);
  border-color: var(--eq-accent);
  box-shadow: 0 0 0 1px #C15F3C33;
}

.eq-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.eq-tag {
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--eq-accent);
  background: color-mix(in srgb, var(--eq-accent) 12%, transparent);
  border-radius: 3px;
  padding: 1px 5px;
}

.eq-label {
  font-size: 12px;
  color: var(--muted);
  font-weight: 500;
}

.eq-body {
  text-align: center;
  overflow-x: auto;
  padding: 4px 0;
}

.eq-desc {
  font-size: 12px;
  color: var(--muted);
  margin-top: 8px;
  line-height: 1.5;
}

/* ── Explainer block ── */
.eq-explainer {
  margin-top: 10px;
}

.explainer-divider {
  height: 1px;
  background: var(--border);
  margin-bottom: 10px;
}

.explainer-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  margin-bottom: 7px;
  font-size: 12px;
  line-height: 1.55;
}

.explainer-pill {
  flex-shrink: 0;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  border-radius: 3px;
  padding: 2px 6px;
  margin-top: 1px;
}

.explainer-pill.purpose {
  background: color-mix(in srgb, var(--accent) 15%, transparent);
  color: var(--accent);
}

.explainer-pill.intuition {
  background: color-mix(in srgb, var(--cyan) 15%, transparent);
  color: var(--cyan);
}

.explainer-pill.notation {
  background: color-mix(in srgb, var(--yellow) 15%, transparent);
  color: var(--yellow);
}

.explainer-text {
  color: var(--text);
  flex: 1;
}

.notation-row {
  align-items: flex-start;
}

.notation-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 14px;
  flex: 1;
}

.notation-item {
  display: inline-flex;
  align-items: baseline;
  gap: 2px;
  color: var(--text);
}

.notation-sym {
  font-family: var(--font-mono);
  font-size: 11.5px;
  color: var(--yellow);
  background: color-mix(in srgb, var(--yellow) 10%, transparent);
  border-radius: 3px;
  padding: 0 4px;
}

.notation-meaning {
  color: var(--muted);
  font-size: 12px;
}
</style>
