<script setup lang="ts">
// Practice questions for a chapter, from src/data/practice/<chapter>.json.
// Written for this site (not from Cochrane's book, which has no exercises).
import { ref, onMounted } from 'vue'
import { proseHtml } from '../utils/prose'

interface Question {
  kind: 'try' | 'derive' | 'think'
  q: string
  hint?: string
  answer: string
}

const props = defineProps<{ chapter: number }>()

const files = import.meta.glob<{ default: { questions: Question[] } }>('../data/practice/*.json')
const questions = ref<Question[]>([])
const shown = ref<Record<number, { hint: boolean; answer: boolean }>>({})

onMounted(async () => {
  const load = files[`../data/practice/${props.chapter}.json`]
  if (!load) return
  questions.value = (await load()).default.questions
  questions.value.forEach((_, i) => { shown.value[i] = { hint: false, answer: false } })
})

const KIND = {
  try: { label: 'Try it', title: 'Use the sliders on this page' },
  derive: { label: 'Derive', title: 'Pen and paper' },
  think: { label: 'Think', title: 'Concepts' },
} as const
</script>

<template>
  <section v-if="questions.length" class="practice">
    <h2>Practice questions</h2>
    <p class="practice-note">
      Written for this companion site — Cochrane's book has no exercises. “Try it” questions use the charts
      above; answers come from the same models the charts compute.
    </p>
    <ol class="q-list">
      <li v-for="(q, i) in questions" :key="i" class="q-card">
        <div class="q-head">
          <span class="q-num">{{ i + 1 }}</span>
          <span class="q-kind" :class="q.kind" :title="KIND[q.kind].title">{{ KIND[q.kind].label }}</span>
        </div>
        <div class="q-text" v-html="proseHtml(q.q, true)" />
        <div class="q-actions">
          <button v-if="q.hint" class="q-btn" :aria-expanded="shown[i]?.hint"
            @click="shown[i].hint = !shown[i].hint">{{ shown[i]?.hint ? 'Hide hint' : 'Hint' }}</button>
          <button class="q-btn primary" :aria-expanded="shown[i]?.answer"
            @click="shown[i].answer = !shown[i].answer">{{ shown[i]?.answer ? 'Hide answer' : 'Show answer' }}</button>
        </div>
        <div v-if="q.hint && shown[i]?.hint" class="q-hint" v-html="proseHtml(q.hint, true)" />
        <div v-if="shown[i]?.answer" class="q-answer" v-html="proseHtml(q.answer, true)" />
      </li>
    </ol>
  </section>
</template>

<style scoped>
.practice { margin: 40px 0 24px; }
.practice h2 { font-size: 1.1rem; font-weight: 700; margin-bottom: 6px; }
.practice-note { font-size: 12.5px; color: var(--text-tertiary); margin-bottom: 14px; max-width: 820px; line-height: 1.55; }
.q-list { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 12px; }
.q-card {
  background: var(--card);
  border: 1px solid var(--border);
  border-left: 3px solid var(--accent);
  border-radius: var(--radius);
  padding: 12px 16px;
}
.q-head { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.q-num { font-family: var(--font-mono); font-size: 12px; color: var(--text-tertiary); }
.q-kind {
  font-size: 10px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
  padding: 2px 8px; border-radius: 10px; border: 1px solid currentColor;
}
.q-kind.try { color: var(--accent); }
.q-kind.derive { color: var(--blue); }
.q-kind.think { color: var(--green); }
.q-text, .q-hint, .q-answer { font-size: 13.5px; line-height: 1.65; color: var(--text); overflow-x: auto; }
.q-text :deep(p), .q-hint :deep(p), .q-answer :deep(p) { margin: 0 0 8px; }
.q-actions { display: flex; gap: 8px; margin-top: 4px; }
.q-btn {
  font-size: 12px; padding: 4px 12px; border-radius: 4px; cursor: pointer;
  background: var(--surface); color: var(--text-secondary); border: 1px solid var(--border);
}
.q-btn.primary { color: var(--accent); border-color: var(--accent); }
.q-btn:hover { background: var(--surface-hover); }
.q-hint { margin-top: 10px; padding: 8px 12px; border-radius: 6px; background: var(--surface); color: var(--text-secondary); }
.q-answer { margin-top: 10px; padding: 10px 12px; border-radius: 6px; background: var(--highlight); border-left: 2px solid var(--accent); }
</style>
