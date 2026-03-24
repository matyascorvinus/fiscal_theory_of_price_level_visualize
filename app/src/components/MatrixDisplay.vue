<script setup lang="ts">
withDefaults(defineProps<{
  data: number[][]
  rowLabels?: string[]
  colLabels?: string[]
  precision?: number
}>(), { precision: 3 })
</script>

<template>
  <div class="matrix-display">
    <table>
      <thead v-if="colLabels">
        <tr>
          <th v-if="rowLabels"></th>
          <th v-for="(cl, i) in colLabels" :key="i">{{ cl }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(row, i) in data" :key="i">
          <th v-if="rowLabels">{{ rowLabels[i] }}</th>
          <td v-for="(val, j) in row" :key="j">{{ val.toFixed(precision) }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<style scoped>
.matrix-display { overflow-x: auto; margin: 12px 0; }
table { border-collapse: collapse; font-family: 'JetBrains Mono', monospace; font-size: 0.85rem; }
th, td { padding: 6px 12px; border: 1px solid var(--border); text-align: right; }
th { background: var(--surface); color: var(--text-secondary); font-weight: 600; }
td { color: var(--text-primary); }
</style>
