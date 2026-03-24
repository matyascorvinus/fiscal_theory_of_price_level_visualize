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
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 10px 14px;
  font-size: 0.8rem;
  font-family: 'JetBrains Mono', monospace;
  display: inline-flex;
  flex-direction: column;
  gap: 4px;
}
.convergence-monitor.converged { border-color: #4caf50; }
.conv-row { display: flex; gap: 8px; }
.conv-label { color: var(--text-secondary); }
.conv-value { color: var(--text-primary); font-weight: 600; }
.conv-status { color: var(--accent); }
.conv-status.done { color: #4caf50; }
</style>
