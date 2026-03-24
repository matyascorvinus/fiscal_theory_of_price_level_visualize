<script setup lang="ts">
const props = withDefaults(defineProps<{
  modelValue: number
  min: number
  max: number
  step?: number
  label: string
  unit?: string
}>(), { step: 0.01, unit: '' })

const emit = defineEmits<{ 'update:modelValue': [value: number] }>()

function onInput(e: Event) {
  emit('update:modelValue', parseFloat((e.target as HTMLInputElement).value))
}
</script>

<template>
  <div class="slider-control">
    <div class="slider-header">
      <label class="slider-label">{{ label }}</label>
      <span class="slider-value">{{ modelValue.toFixed(2) }}{{ unit }}</span>
    </div>
    <input
      type="range"
      :min="min" :max="max" :step="step"
      :value="modelValue"
      @input="onInput"
      class="slider-input"
    />
    <div class="slider-range">
      <span>{{ min }}</span>
      <span>{{ max }}</span>
    </div>
  </div>
</template>

<style scoped>
.slider-control { margin: 12px 0; }
.slider-header { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 4px; }
.slider-label { font-size: 0.85rem; font-weight: 600; color: var(--text-primary); }
.slider-value { font-size: 0.85rem; font-family: 'JetBrains Mono', monospace; color: var(--accent); font-weight: 600; }
.slider-input { width: 100%; accent-color: var(--accent); cursor: pointer; }
.slider-range { display: flex; justify-content: space-between; font-size: 0.7rem; color: var(--text-tertiary); }
</style>
