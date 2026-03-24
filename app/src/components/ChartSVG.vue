<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(defineProps<{
  width?: number
  height?: number
  margin?: { top: number; right: number; bottom: number; left: number }
}>(), {
  width: 600,
  height: 400,
  margin: () => ({ top: 30, right: 30, bottom: 50, left: 60 }),
})

const innerWidth = computed(() => props.width - props.margin.left - props.margin.right)
const innerHeight = computed(() => props.height - props.margin.top - props.margin.bottom)
</script>

<template>
  <svg :width="width" :height="height" class="chart-svg">
    <g :transform="`translate(${margin.left},${margin.top})`">
      <slot :innerWidth="innerWidth" :innerHeight="innerHeight" />
    </g>
  </svg>
</template>

<style scoped>
.chart-svg {
  max-width: 100%;
  height: auto;
  font-family: 'Inter', system-ui, sans-serif;
}
</style>
