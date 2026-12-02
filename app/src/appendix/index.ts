// Interactive visualizations shown on the Online Appendix page, keyed by appendix part.
// Each entry is placed at the end of that part's sections.
import type { Component } from 'vue'

export const appendixViz: Record<string, { title: string; component: () => Promise<{ default: Component }> }[]> = {
  A1: [
    { title: 'Maturity and the price-level jump: exact vs linearized', component: () => import('./AppxMaturityJump.vue') },
  ],
  A2: [
    { title: 'Recovering an s-shaped surplus process: surpluses alone vs a VAR with debt', component: () => import('./AppxSurplusIdentification.vue') },
  ],
  A3: [],
  A4: [
    { title: 'CES money demand and nonseparable intertemporal substitution', component: () => import('./AppxCesMoney.vue') },
  ],
}
