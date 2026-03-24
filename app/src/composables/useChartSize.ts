import { ref, onMounted, onUnmounted, type Ref } from 'vue'

/**
 * Returns a reactive width based on the SVG element's container.
 * Use with viewBox: `svg.attr('viewBox', `0 0 ${width.value} ${height}`)`
 * and style="width:100%; height:auto;" on the SVG element.
 */
export function useChartSize(
  svgRef: Ref<SVGSVGElement | undefined>,
  defaultWidth = 800,
  aspectRatio = 0.45, // height / width
) {
  const width = ref(defaultWidth)
  const height = ref(Math.round(defaultWidth * aspectRatio))
  let ro: ResizeObserver | null = null

  function update() {
    const el = svgRef.value
    if (!el) return
    const parent = el.parentElement
    if (!parent) return
    const w = parent.clientWidth - 24 // account for padding
    if (w > 100) {
      width.value = w
      height.value = Math.round(w * aspectRatio)
    }
  }

  onMounted(() => {
    update()
    const el = svgRef.value?.parentElement
    if (el) {
      ro = new ResizeObserver(update)
      ro.observe(el)
    }
  })

  onUnmounted(() => {
    ro?.disconnect()
  })

  return { width, height, update }
}
