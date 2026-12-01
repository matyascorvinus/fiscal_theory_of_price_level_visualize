<script setup lang="ts">
import { computed } from 'vue'
import katex from 'katex'

const props = withDefaults(defineProps<{
  modelValue: number
  min: number
  max: number
  step?: number
  label: string
  unit?: string
  decimals?: number
}>(), {
  step: 0.01,
  decimals: 3,
})

const emit = defineEmits<{
  'update:modelValue': [value: number]
}>()

const displayVal = computed(() =>
  props.modelValue.toFixed(props.decimals) + (props.unit ? ' ' + props.unit : '')
)

// Label may mix prose and inline math: "$\\kappa$ (Phillips slope)"
const labelHtml = computed(() => props.label.split(/(\$[^$]+\$)/g).map(part =>
  part.length > 2 && part.startsWith('$') && part.endsWith('$')
    ? katex.renderToString(part.slice(1, -1), { throwOnError: false })
    : part.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'),
).join(''))

function onInput(e: Event) {
  emit('update:modelValue', parseFloat((e.target as HTMLInputElement).value))
}
</script>

<template>
  <div class="slider-control">
    <div class="slider-header">
      <span class="slider-label" v-html="labelHtml" />
      <span class="slider-value mono">{{ displayVal }}</span>
    </div>
    <input
      type="range"
      class="slider-input"
      :min="min"
      :max="max"
      :step="step"
      :value="modelValue"
      @input="onInput"
    />
    <div class="slider-bounds">
      <span class="mono">{{ min }}</span>
      <span class="mono">{{ max }}</span>
    </div>
  </div>
</template>

<style scoped>
.slider-control {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.slider-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}

.slider-label {
  font-size: 13px;
  color: var(--text);
  line-height: 1.4;
}

.slider-value {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--accent);
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 1px 6px;
  white-space: nowrap;
  min-width: 52px;
  text-align: right;
}

.slider-input {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 4px;
  border-radius: 2px;
  background: var(--border);
  outline: none;
  cursor: pointer;
  transition: background 0.15s;
}
.slider-input:hover {
  background: var(--dim);
}

.slider-input::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--accent);
  cursor: pointer;
  border: 2px solid var(--bg);
  box-shadow: 0 0 0 1px var(--accent);
  transition: transform 0.1s;
}
.slider-input::-webkit-slider-thumb:hover {
  transform: scale(1.2);
}
.slider-input::-moz-range-thumb {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--accent);
  cursor: pointer;
  border: 2px solid var(--bg);
}

.slider-bounds {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: var(--dim);
}
</style>
