<script setup lang="ts">
// Companion page for Cochrane's Online Appendix. Not his text: it follows the appendix's outline
// (src/data/appendix/toc.json) and shows OUR derivations — the notes already used on chapter pages
// (src/data/appendix/<ch>.json, placed by toc refs) plus appendix-only notes (src/data/appendix/
// a*.json, matched to a section by their `section` field) — interactive models (src/appendix/), and
// practice questions (src/data/practice/26.json).
import { ref, computed, onMounted, defineAsyncComponent } from 'vue'
import { chapters, getPartColor } from '../theme/anthropic'
import { proseHtml } from '../utils/prose'
import PracticeQuestions from '../components/PracticeQuestions.vue'
import ChapterKeyIntuitions from '../components/ChapterKeyIntuitions.vue'
import { appendixViz } from '../appendix'
import toc from '../data/appendix/toc.json'

interface Note { section: string; title: string; bookRef: string; derivation: string }
interface Section { id: string; title: string; summary: string; chapters: number[]; notes: [string, number][] }
interface Part { id: string; title: string; blurb: string; sections: Section[] }

const ACCENT = getPartColor(26)
const APPENDIX_URL = 'https://www.johnhcochrane.com/research-all/the-fiscal-theory-of-the-price-level-1'
const parts = (toc as { parts: Part[] }).parts

const noteFiles = import.meta.glob<{ default: { notes: Note[] } }>('../data/appendix/*.json')
const loaded = ref<Record<string, Note[]>>({})

onMounted(async () => {
  const out: Record<string, Note[]> = {}
  for (const [path, load] of Object.entries(noteFiles)) {
    const stem = path.split('/').pop()!.replace('.json', '')
    if (stem === 'toc') continue
    out[stem] = (await load()).default.notes
  }
  loaded.value = out
})

// Notes for a section: chapter notes referenced by the outline, then appendix-only notes
// (files a*.json) whose `section` names this section.
function notesFor(s: Section): { note: Note; from?: number }[] {
  const res: { note: Note; from?: number }[] = []
  for (const [file, i] of s.notes) {
    const n = loaded.value[file]?.[i]
    if (n) res.push({ note: n, from: Number(file) })
  }
  for (const [file, notes] of Object.entries(loaded.value)) {
    if (!file.startsWith('a')) continue
    for (const n of notes) if (n.section === s.id) res.push({ note: n })
  }
  return res
}

const counts = computed(() => parts.map(p => ({
  id: p.id,
  sections: p.sections.length,
  notes: p.sections.reduce((k, s) => k + notesFor(s).length, 0),
})))

const open = ref<Record<string, boolean>>({})
const key = (s: Section, i: number) => `${s.id}#${i}`
const chapterOf = (id: number) => chapters.find(c => c.id === id)

const vizComponents = Object.fromEntries(
  Object.entries(appendixViz).map(([part, list]) => [part, list.map(v => ({ title: v.title, comp: defineAsyncComponent(v.component) }))]),
)
</script>

<template>
  <div class="chapter-page">
    <header class="chapter-header">
      <span class="chapter-number" :style="{ color: ACCENT }">Part VI · Companion</span>
      <h1 class="chapter-title">Online Appendix</h1>
      <p class="chapter-subtitle">
        The book leaves its longer algebra, its advice on testing, and its history of monetary equilibria to a
        separate Online Appendix. This page follows that appendix's outline. Everything on it is written for this
        site: our own derivations, models and questions, checked against the appendix but not copied from it.
        Cochrane's own appendix is at the bottom of his
        <a :href="APPENDIX_URL" target="_blank" rel="noopener">page for the book</a>.
      </p>
      <ChapterKeyIntuitions :items="parts.map(p => `${p.id} — ${p.title}: ${p.blurb}`)" />
    </header>

    <nav class="appx-overview" aria-label="Appendix parts">
      <a v-for="(p, i) in parts" :key="p.id" :href="`#${p.id}`" class="ov-card"
        @click.prevent="($event.currentTarget as HTMLElement).ownerDocument.getElementById(p.id)?.scrollIntoView({ behavior: 'smooth' })">
        <span class="ov-id mono">{{ p.id }}</span>
        <span class="ov-title">{{ p.title }}</span>
        <span class="ov-count">{{ counts[i].sections }} sections · {{ counts[i].notes }} derivations</span>
      </a>
    </nav>

    <section v-for="p in parts" :id="p.id" :key="p.id" class="appx-part">
      <h2><span class="part-id mono">{{ p.id }}</span> {{ p.title }}</h2>
      <p class="part-blurb">{{ p.blurb }}</p>

      <div v-for="s in p.sections" :key="s.id" class="appx-section">
        <div class="sec-head">
          <span class="sec-id mono">{{ s.id }}</span>
          <h3 class="sec-title">{{ s.title }}</h3>
          <span class="sec-chapters">
            <router-link v-for="c in s.chapters" :key="c" :to="chapterOf(c)?.route ?? '/'" class="ch-chip"
              :title="chapterOf(c)?.title">Ch. {{ c }}</router-link>
          </span>
        </div>
        <p class="sec-summary" v-html="proseHtml(s.summary)" />

        <div v-for="(n, i) in notesFor(s)" :key="key(s, i)" class="note" :class="{ open: open[key(s, i)] }">
          <button class="note-toggle" :aria-expanded="!!open[key(s, i)]" @click="open[key(s, i)] = !open[key(s, i)]">
            <span class="note-icon">{{ open[key(s, i)] ? '▾' : '▸' }}</span>
            <span class="note-title" v-html="proseHtml(n.note.title)" />
            <span class="note-ref" v-html="proseHtml(n.note.bookRef)" />
          </button>
          <div v-if="open[key(s, i)]" class="note-body">
            <div v-html="proseHtml(n.note.derivation, true)" />
            <router-link v-if="n.from !== undefined" :to="chapterOf(n.from)?.route ?? '/'" class="note-from">
              Also shown on Chapter {{ n.from }}, {{ chapterOf(n.from)?.title }} →
            </router-link>
          </div>
        </div>
        <p v-if="!notesFor(s).length" class="sec-empty">Derivation in preparation.</p>
      </div>

      <section v-for="v in vizComponents[p.id]" :key="v.title" class="viz-section appx-viz">
        <h2>{{ v.title }}</h2>
        <component :is="v.comp" />
      </section>
    </section>

    <PracticeQuestions :chapter="26" />
  </div>
</template>

<style scoped>
.chapter-subtitle a { color: var(--accent); }
.appx-overview {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 10px; margin: 8px 0 28px;
}
.ov-card {
  display: flex; flex-direction: column; gap: 4px; padding: 12px 14px; border-radius: var(--radius);
  background: var(--card); border: 1px solid var(--border); border-top: 3px solid var(--blue);
  text-decoration: none; color: var(--text); cursor: pointer;
}
.ov-card:hover { background: var(--surface-hover); }
.ov-id { font-size: 12px; color: var(--blue); }
.ov-title { font-size: 13.5px; font-weight: 600; line-height: 1.35; }
.ov-count { font-size: 11.5px; color: var(--text-tertiary); }
.appx-part { margin: 36px 0 12px; scroll-margin-top: 16px; }
.appx-part > h2 { font-size: 1.2rem; font-weight: 700; margin-bottom: 4px; }
.part-id { color: var(--blue); margin-right: 6px; }
.part-blurb { font-size: 13.5px; color: var(--text-secondary); margin-bottom: 14px; max-width: 820px; line-height: 1.6; }
.appx-section { border-left: 2px solid var(--border); padding: 2px 0 10px 14px; margin: 0 0 16px; }
.sec-head { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
.sec-id { font-size: 12px; color: var(--blue); }
.sec-title { font-size: 14.5px; font-weight: 650; margin: 0; }
.sec-chapters { display: flex; gap: 6px; margin-left: auto; }
.ch-chip {
  font-size: 11px; padding: 1px 8px; border-radius: 10px; border: 1px solid var(--border);
  color: var(--text-secondary); text-decoration: none;
}
.ch-chip:hover { border-color: var(--accent); color: var(--accent); }
.sec-summary { font-size: 13px; color: var(--text-secondary); margin: 4px 0 8px; line-height: 1.55; }
.sec-empty { font-size: 12px; color: var(--text-tertiary); font-style: italic; }
.note { border: 1px solid var(--border); border-radius: var(--radius); margin-bottom: 8px; background: var(--card); }
.note.open { border-color: var(--blue); }
.note-toggle {
  width: 100%; display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap;
  padding: 9px 14px; background: none; border: none; cursor: pointer; text-align: left; color: var(--text);
}
.note-icon { font-size: 11px; color: var(--text-tertiary); }
.note-title { font-size: 13.5px; font-weight: 600; }
.note-ref { font-size: 12px; color: var(--text-tertiary); margin-left: auto; }
.note-body { padding: 4px 18px 14px 36px; font-size: 13.5px; line-height: 1.7; color: var(--text); overflow-x: auto; }
.note-body :deep(p) { margin: 0 0 10px; }
.note-from { display: inline-block; margin-top: 4px; font-size: 12px; color: var(--accent); text-decoration: none; }
.appx-viz { margin-top: 28px; }
</style>
