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
</script>

<template>
  <div class="eq-card" :class="{ highlight: highlighted }" :style="color ? { '--eq-accent': color } : {}">
    <div class="eq-header" v-if="tag || label">
      <span class="eq-tag mono" v-if="tag">({{ tag }})</span>
      <span class="eq-label" v-if="label">{{ label }}</span>
    </div>
    <div ref="container" class="eq-body" />
    <p class="eq-desc" v-if="description">{{ description }}</p>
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
</style>
