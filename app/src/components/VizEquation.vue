<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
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
}

onMounted(render)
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
  text-align: center;
  color: var(--text, #e5e7eb);
}
</style>
