<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import * as d3 from 'd3'

const props = withDefaults(defineProps<{
  width?: number
  height?: number
  xLabel?: string
  yLabel?: string
  trajectories?: { x: number; y: number }[][]
  nullclines?: { x: number; y: number }[][]
  steadyStates?: { x: number; y: number; stable: boolean }[]
  xDomain?: [number, number]
  yDomain?: [number, number]
}>(), {
  width: 500,
  height: 500,
  xLabel: 'x',
  yLabel: 'y',
  trajectories: () => [],
  nullclines: () => [],
  steadyStates: () => [],
})

const svgRef = ref<SVGSVGElement>()
const margin = { top: 20, right: 20, bottom: 50, left: 60 }

function draw() {
  if (!svgRef.value) return
  const svg = d3.select(svgRef.value)
  svg.selectAll('*').remove()

  const w = props.width - margin.left - margin.right
  const h = props.height - margin.top - margin.bottom
  const g = svg.append('g').attr('transform', `translate(${margin.left},${margin.top})`)

  // Compute domains from data
  const allPts = [...props.trajectories.flat(), ...props.nullclines.flat(), ...props.steadyStates]
  const xExt = props.xDomain || d3.extent(allPts, d => d.x) as [number, number]
  const yExt = props.yDomain || d3.extent(allPts, d => d.y) as [number, number]

  const x = d3.scaleLinear().domain(xExt).range([0, w]).nice()
  const y = d3.scaleLinear().domain(yExt).range([h, 0]).nice()

  // Axes
  g.append('g').attr('transform', `translate(0,${h})`).call(d3.axisBottom(x).ticks(6))
    .append('text').attr('x', w / 2).attr('y', 40).attr('fill', 'var(--text-primary)')
    .attr('text-anchor', 'middle').text(props.xLabel)
  g.append('g').call(d3.axisLeft(y).ticks(6))
    .append('text').attr('transform', 'rotate(-90)').attr('x', -h / 2).attr('y', -45)
    .attr('fill', 'var(--text-primary)').attr('text-anchor', 'middle').text(props.yLabel)

  const line = d3.line<{ x: number; y: number }>().x(d => x(d.x)).y(d => y(d.y))

  // Nullclines
  props.nullclines.forEach((nc, i) => {
    g.append('path').datum(nc).attr('d', line)
      .attr('fill', 'none').attr('stroke', i === 0 ? '#e57373' : '#64b5f6')
      .attr('stroke-width', 2).attr('stroke-dasharray', '6,4')
  })

  // Trajectories
  const colors = ['var(--accent)', '#4caf50', '#ab47bc', '#26c6da']
  props.trajectories.forEach((traj, i) => {
    g.append('path').datum(traj).attr('d', line)
      .attr('fill', 'none').attr('stroke', colors[i % colors.length])
      .attr('stroke-width', 1.5).attr('opacity', 0.8)
  })

  // Steady states
  props.steadyStates.forEach(ss => {
    g.append('circle').attr('cx', x(ss.x)).attr('cy', y(ss.y)).attr('r', 6)
      .attr('fill', ss.stable ? '#4caf50' : '#e57373').attr('stroke', '#fff').attr('stroke-width', 2)
  })
}

onMounted(draw)
watch(() => [props.trajectories, props.nullclines, props.steadyStates, props.xDomain, props.yDomain], draw, { deep: true })
</script>

<template>
  <svg ref="svgRef" :width="width" :height="height" class="phase-portrait"></svg>
</template>

<style scoped>
.phase-portrait { max-width: 100%; height: auto; }
</style>
