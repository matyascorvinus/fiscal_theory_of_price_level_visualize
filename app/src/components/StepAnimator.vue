<script setup lang="ts">
withDefaults(defineProps<{
  playing: boolean
  speed?: number
}>(), { speed: 1 })

const emit = defineEmits<{
  'update:playing': [value: boolean]
  step: []
  reset: []
}>()
</script>

<template>
  <div class="step-animator">
    <button class="anim-btn" @click="emit('reset')" title="Reset">⟲</button>
    <button class="anim-btn" @click="emit('step')" title="Step" :disabled="playing">▶|</button>
    <button class="anim-btn primary" @click="emit('update:playing', !playing)">
      {{ playing ? '⏸' : '▶' }}
    </button>
  </div>
</template>

<style scoped>
.step-animator { display: flex; gap: 8px; align-items: center; }
.anim-btn {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 6px 12px;
  cursor: pointer;
  font-size: 1rem;
  color: var(--text-primary);
  transition: all 0.15s;
}
.anim-btn:hover { background: var(--surface-hover); border-color: var(--accent); }
.anim-btn.primary { background: var(--accent); color: white; border-color: var(--accent); }
.anim-btn:disabled { opacity: 0.4; cursor: not-allowed; }
</style>
