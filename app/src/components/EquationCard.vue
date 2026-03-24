<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import katex from 'katex'

const props = withDefaults(defineProps<{
  latex: string
  tag?: string
  description?: string
  highlighted?: boolean
}>(), { highlighted: false })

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
  <div class="equation-card" :class="{ highlighted }">
    <span v-if="tag" class="eq-tag">({{ tag }})</span>
    <div ref="container" class="eq-math"></div>
    <p v-if="description" class="eq-desc">{{ description }}</p>
  </div>
</template>

<style scoped>
.equation-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 16px 20px;
  margin: 12px 0;
  position: relative;
  transition: border-color 0.2s;
}
.equation-card.highlighted {
  border-color: var(--accent);
  background: var(--surface-highlight);
}
.eq-tag {
  position: absolute;
  top: 8px;
  right: 12px;
  font-size: 0.8rem;
  color: var(--text-secondary);
  font-weight: 600;
}
.eq-math {
  overflow-x: auto;
  padding: 4px 0;
}
.eq-desc {
  margin: 8px 0 0;
  font-size: 0.85rem;
  color: var(--text-secondary);
  line-height: 1.4;
}
</style>
