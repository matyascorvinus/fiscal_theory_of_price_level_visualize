<script setup lang="ts">
import { ref, computed } from 'vue'
import EquationCard from './EquationCard.vue'

const props = defineProps<{ chapter: number }>()

interface Equation {
  chapter: number
  section: string
  tag: string
  latex: string
  description: string
  quality: string
  page: number
  status?: 'ok' | 'partial' | 'broken'
  explanation?: string   // plain-English reading of the equation (equations/patches)
}

const isOpen = ref(false)
const equations = ref<Equation[]>([])
const loaded = ref(false)
const taggedOnly = ref(false)
const page = ref(0)
const PAGE_SIZE = 30

async function loadEquations() {
  if (loaded.value) return
  const data = await import('../data/equations.json')
  const chEqs: Equation[] = (data as any).chapters[String(props.chapter)] || []
  equations.value = inSectionOrder(chEqs)
  loaded.value = true
}

// Section number "5.2.1: Long-Term Debt" → [5, 2, 1]. Catalog corrections moved some rows to their
// correct section, so a section can appear in several separate runs; sort rows by section number
// (stable, so rows keep their book order within a section) so each section is shown once, together.
function sectionKey(section: string): number[] | null {
  const m = section.match(/^\s*(\d+(?:\.\d+)*)/)
  return m ? m[1].split('.').map(Number) : null
}
function inSectionOrder(rows: Equation[]): Equation[] {
  let last: number[] = [-1]
  const keyed = rows.map((eq, i) => {
    const k = sectionKey(eq.section) ?? last   // unnumbered rows stay with the section before them
    last = k
    return { eq, k, i }
  })
  keyed.sort((a, b) => {
    for (let j = 0; j < Math.max(a.k.length, b.k.length); j++) {
      const d = (a.k[j] ?? -1) - (b.k[j] ?? -1)
      if (d) return d
    }
    return a.i - b.i
  })
  return keyed.map(x => x.eq)
}

function toggle() {
  isOpen.value = !isOpen.value
  if (isOpen.value && !loaded.value) loadEquations()
}

const filtered = computed(() =>
  taggedOnly.value ? equations.value.filter(e => e.tag) : equations.value
)

const pageCount = computed(() => Math.ceil(filtered.value.length / PAGE_SIZE))
const displayed = computed(() =>
  filtered.value.slice(page.value * PAGE_SIZE, (page.value + 1) * PAGE_SIZE)
)

const grouped = computed(() => {
  const groups: { key: string; section: string; equations: { eq: Equation; key: number }[] }[] = []
  const start = page.value * PAGE_SIZE
  let currentSection = ''
  displayed.value.forEach((eq, j) => {
    if (eq.section !== currentSection || !groups.length) {
      currentSection = eq.section
      groups.push({ key: `${start + j}`, section: currentSection, equations: [] })
    }
    groups[groups.length - 1].equations.push({ eq, key: start + j })   // unique per row, so cards re-render
  })
  return groups
})
</script>

<template>
  <div class="equation-drawer">
    <button class="drawer-toggle" @click="toggle">
      <span class="drawer-icon">{{ isOpen ? '▾' : '▸' }}</span>
      All equations from the textbook
      <span v-if="loaded" class="drawer-count">({{ filtered.length }})</span>
    </button>
    <div v-if="isOpen" class="drawer-content">
      <div class="drawer-controls">
        <label class="toggle-label">
          <input type="checkbox" v-model="taggedOnly" @change="page = 0" />
          Tagged only
        </label>
        <div v-if="pageCount > 1" class="pagination">
          <button :disabled="page === 0" @click="page--">←</button>
          <span class="mono">{{ page + 1 }} / {{ pageCount }}</span>
          <button :disabled="page >= pageCount - 1" @click="page++">→</button>
        </div>
      </div>
      <div v-for="group in grouped" :key="group.key" class="eq-group">
        <h4 class="eq-section-title">§ {{ group.section }}</h4>
        <div class="eq-grid">
          <EquationCard
            v-for="{ eq, key } in group.equations"
            :key="key"
            :latex="eq.latex"
            :tag="eq.tag || undefined"
            :description="eq.explanation || ''"
            :class="{ flagged: eq.status && eq.status !== 'ok' }"
            :title="eq.status && eq.status !== 'ok' ? 'Decoded source may be incomplete' : undefined"
          />
        </div>
      </div>
      <div v-if="filtered.length === 0" class="hint-box">
        No equations found for this chapter.
      </div>
    </div>
  </div>
</template>

<style scoped>
.equation-drawer {
  border: 1px solid var(--border);
  border-radius: var(--radius);
}
.drawer-toggle {
  width: 100%;
  padding: 12px 16px;
  background: var(--card);
  border: none;
  border-radius: var(--radius);
  cursor: pointer;
  font-size: 13px;
  font-weight: 600;
  color: var(--text);
  text-align: left;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: background 0.15s;
}
.drawer-toggle:hover { background: var(--highlight); }
.drawer-icon { font-size: 11px; }
.drawer-count { color: var(--muted); font-weight: 400; }
.drawer-content { padding: 16px; border-top: 1px solid var(--border); }
.drawer-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}
.toggle-label {
  font-size: 12px;
  color: var(--muted);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
}
.pagination { display: flex; align-items: center; gap: 8px; font-size: 12px; }
.pagination button {
  background: var(--card);
  border: 1px solid var(--border);
  border-radius: 3px;
  padding: 3px 10px;
  cursor: pointer;
  color: var(--text);
  font-size: 11px;
  transition: border-color 0.15s;
}
.pagination button:hover { border-color: var(--dim); }
.pagination button:disabled { opacity: 0.4; cursor: not-allowed; }
.eq-group { margin: 16px 0; }
.eq-grid :deep(.flagged) { border-left-color: var(--yellow); }
.eq-section-title {
  font-size: 12px;
  color: var(--accent);
  margin: 12px 0 8px;
  font-weight: 600;
}
</style>
