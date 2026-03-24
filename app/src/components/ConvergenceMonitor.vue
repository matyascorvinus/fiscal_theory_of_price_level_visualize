<script setup lang="ts">
withDefaults(defineProps<{
  iterations: number
  error: number
  threshold?: number
  converged?: boolean
}>(), { threshold: 1e-6, converged: false })
</script>

<template>
  <div class="convergence-monitor" :class="{ converged }">
    <div class="conv-row">
      <span class="conv-label">Iterations:</span>
      <span class="conv-value">{{ iterations }}</span>
    </div>
    <div class="conv-row">
      <span class="conv-label">Error:</span>
      <span class="conv-value">{{ error.toExponential(2) }}</span>
    </div>
    <div class="conv-row">
      <span class="conv-label">Status:</span>
      <span class="conv-status" :class="{ done: converged }">
        {{ converged ? 'Converged' : 'Iterating...' }}
      </span>
    </div>
  </div>
</template>

<style scoped>
.convergence-monitor {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 8px 12px;
  font-size: 11px;
  font-family: var(--font-mono);
  display: inline-flex;
  flex-direction: column;
  gap: 4px;
}
.convergence-monitor.converged { border-color: var(--green); }
.conv-row { display: flex; gap: 8px; }
.conv-label { color: var(--muted); }
.conv-value { color: var(--text); font-weight: 600; }
.conv-status { color: var(--accent); }
.conv-status.done { color: var(--green); }
</style>
