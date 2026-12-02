<script setup lang="ts">
// Worked derivations for the results the book defers to Cochrane's Online Appendix,
// from src/data/appendix/<chapter>.json. Written for this site — not Cochrane's text.
import { ref, onMounted } from 'vue'
import { proseHtml } from '../utils/prose'

interface Note {
  section: string        // the book's pointer, e.g. "A1.5"
  title: string          // the result derived
  bookRef: string        // where the book uses it, e.g. "§5.1.1, eq. (5.5)"
  derivation: string     // prose with $...$ / $$...$$, blank line = paragraph
}

const props = defineProps<{ chapter: number }>()
const APPENDIX_URL = 'https://www.johnhcochrane.com/research-all/the-fiscal-theory-of-the-price-level-1'

const files = import.meta.glob<{ default: { notes: Note[] } }>('../data/appendix/*.json')
const notes = ref<Note[]>([])
const open = ref<Record<number, boolean>>({})

onMounted(async () => {
  const load = files[`../data/appendix/${props.chapter}.json`]
  if (!load) return
  notes.value = (await load()).default.notes
})
</script>

<template>
  <section v-if="notes.length" class="appendix">
    <h2>Online Appendix notes</h2>
    <p class="appendix-note">
      The book leaves the algebra for these results to Cochrane's Online Appendix. The derivations below are
      written for this site, not copied from it; Cochrane's own appendix is at the bottom of his
      <a :href="APPENDIX_URL" target="_blank" rel="noopener">page for the book</a>.
    </p>
    <div v-for="(n, i) in notes" :key="i" class="note" :class="{ open: open[i] }">
      <button class="note-toggle" :aria-expanded="!!open[i]" @click="open[i] = !open[i]">
        <span class="note-icon">{{ open[i] ? '▾' : '▸' }}</span>
        <span class="note-sec mono">{{ n.section }}</span>
        <span class="note-title" v-html="proseHtml(n.title)" />
        <span class="note-ref" v-html="proseHtml(n.bookRef)" />
      </button>
      <div v-if="open[i]" class="note-body" v-html="proseHtml(n.derivation, true)" />
    </div>
  </section>
</template>

<style scoped>
.appendix { margin: 40px 0 24px; }
.appendix h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 6px; }
.appendix-note { font-size: 12.5px; color: var(--text-tertiary); margin-bottom: 14px; max-width: 820px; line-height: 1.55; }
.appendix-note a { color: var(--accent); }
.note { border: 1px solid var(--border); border-radius: var(--radius); margin-bottom: 8px; background: var(--card); }
.note.open { border-color: var(--accent); }
.note-toggle {
  width: 100%; display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap;
  padding: 10px 14px; background: none; border: none; cursor: pointer; text-align: left; color: var(--text);
}
.note-icon { font-size: 11px; color: var(--text-tertiary); }
.note-sec { font-size: 11px; color: var(--accent); }
.note-title { font-size: 13.5px; font-weight: 600; }
.note-ref { font-size: 12px; color: var(--text-tertiary); margin-left: auto; }
.note-body { padding: 4px 18px 14px 36px; font-size: 13.5px; line-height: 1.7; color: var(--text); overflow-x: auto; }
.note-body :deep(p) { margin: 0 0 10px; }
.note-body :deep(.katex-display) { margin: 0.6em 0; }
</style>
