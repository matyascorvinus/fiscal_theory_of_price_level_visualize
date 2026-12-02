// Interactive visualizations shown on the Online Appendix page, keyed by appendix part.
// Each entry is placed at the end of that part's sections.
import type { Component } from 'vue'

export const appendixViz: Record<string, { title: string; component: () => Promise<{ default: Component }> }[]> = {
  A1: [],
  A2: [],
  A3: [],
  A4: [],
}
