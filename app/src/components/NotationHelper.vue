<script setup lang="ts">
// Notation helper: a chat-style panel (bottom-right) that answers "what is θ_iπ?" from the site's
// notation glossary (src/data/notation.json) and lists the glossary symbols used on the current page.
// Runs entirely in the browser — no AI service, no network calls.
import { ref, computed, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import katex from 'katex'
import { proseHtml } from '../utils/prose'
import { chapters } from '../theme/anthropic'
import { search, symbolsOnPage, noteFor, type NotationEntry } from '../utils/notation'

type Msg =
  | { from: 'user'; text: string }
  | { from: 'bot'; kind: 'text'; html: string; chips?: NotationEntry[] }
  | { from: 'bot'; kind: 'entry'; entry: NotationEntry; also: NotationEntry[] }

const route = useRoute()
const chapter = computed<number | undefined>(() => route.meta.chapter as number | undefined)
const open = ref(false)
const input = ref('')
const entries = ref<NotationEntry[]>([])
const messages = ref<Msg[]>([])
const listEl = ref<HTMLElement>()
const inputEl = ref<HTMLInputElement>()

const glossary = import.meta.glob<{ default: { symbols: NotationEntry[] } }>('../data/notation.json')
async function load() {
  if (entries.value.length) return
  const l = glossary['../data/notation.json']
  if (l) entries.value = (await l()).default.symbols
}

const tex = (s: string) => katex.renderToString(s, { throwOnError: false, displayMode: false })
const byId = (id: string) => entries.value.find(e => e.id === id)
const chapterLabel = (id: number) => (id === 0 ? 'Intro' : id === 26 ? 'Appendix' : `Ch.${id}`)
const chapterRoute = (id: number) => chapters.find(c => c.id === id)?.route ?? '/'
const chapterTitle = (id: number) => chapters.find(c => c.id === id)?.title ?? ''

function pageSymbols(): NotationEntry[] {
  const main = document.querySelector('.main-content')
  return main ? symbolsOnPage(main, entries.value) : []
}

function scroll() {
  nextTick(() => listEl.value?.scrollTo({ top: listEl.value.scrollHeight, behavior: 'smooth' }))
}

function botText(html: string, chips?: NotationEntry[]) {
  messages.value.push({ from: 'bot', kind: 'text', html, chips })
  scroll()
}

function greet() {
  const here = pageSymbols()
  const where = chapter.value !== undefined ? `${chapterLabel(chapter.value)}, ${chapterTitle(chapter.value)}` : 'this page'
  botText(
    `Ask me about any symbol — type it as <b>θ_iπ</b>, <b>\\theta_{i\\pi}</b>, <b>theta i pi</b> or a name like <b>discount factor</b>.` +
      (here.length ? ` These are the symbols used on ${where}:` : ''),
    here.slice(0, 24),
  )
}

function answer(q: string) {
  const text = q.trim()
  if (!text) return
  messages.value.push({ from: 'user', text })
  const lower = text.toLowerCase()
  if (/^(help|\?|hi|hello|hey)$/.test(lower)) { greet(); return }
  if (/(this|current) page|symbols? (here|used|on)|^list|^all symbols/.test(lower)) {
    const here = pageSymbols()
    botText(here.length ? `${here.length} glossary symbols appear on this page:` : 'I could not find glossary symbols in this page’s equations.', here)
    return
  }
  const ranked = search(text, entries.value, chapter.value)
  if (!ranked.length || ranked[0].score < 20) {
    const near = ranked.slice(0, 6).map(m => m.entry)
    botText(near.length ? 'I’m not sure which symbol you mean. Did you mean one of these?' : 'I don’t know that symbol yet. Try its Greek letter, its LaTeX, or a word like “inflation” or “discount”.', near)
    return
  }
  const top = ranked[0]
  const close = ranked.slice(1).filter(m => m.score >= Math.max(20, top.score - 25)).slice(0, 5).map(m => m.entry)
  messages.value.push({ from: 'bot', kind: 'entry', entry: top.entry, also: close })
  scroll()
}

function ask(e: NotationEntry) {
  answer(e.aliases[0] ?? e.id)
}

function send() {
  const q = input.value
  input.value = ''
  answer(q)
}

async function toggle() {
  open.value = !open.value
  if (open.value) {
    await load()
    if (!messages.value.length) greet()
    nextTick(() => inputEl.value?.focus())
  }
}

// New page → offer that page's symbols again (only if the panel has been used)
watch(() => route.fullPath, () => {
  if (!messages.value.length) return
  setTimeout(() => { if (open.value) greet() }, 600)
})
</script>

<template>
  <div class="nh" :class="{ open }">
    <section v-if="open" class="nh-panel" role="dialog" aria-label="Notation helper" @keydown.esc="open = false">
      <header class="nh-head">
        <span class="nh-title"><span class="nh-badge" v-html="tex('\\alpha\\beta')" /> Notation helper</span>
        <span class="nh-sub">Our glossary of the book’s symbols</span>
        <button class="nh-x" aria-label="Close notation helper" @click="open = false">×</button>
      </header>

      <div ref="listEl" class="nh-list" aria-live="polite">
        <template v-for="(m, i) in messages" :key="i">
          <div v-if="m.from === 'user'" class="nh-msg user">{{ m.text }}</div>

          <div v-else-if="m.kind === 'text'" class="nh-msg bot">
            <div v-html="m.html" />
            <div v-if="m.chips?.length" class="nh-chips">
              <button v-for="c in m.chips" :key="c.id" class="nh-chip" :title="c.name" @click="ask(c)" v-html="tex(c.tex)" />
            </div>
          </div>

          <div v-else class="nh-msg bot entry">
            <div class="nh-sym">
              <span class="nh-sym-tex" v-html="tex(m.entry.tex)" />
              <span class="nh-sym-name">{{ m.entry.name }}</span>
            </div>
            <div class="nh-meaning" v-html="proseHtml(m.entry.meaning)" />
            <div v-if="noteFor(m.entry, chapter)" class="nh-note">
              <span class="nh-tag">{{ chapterLabel(chapter!) }}</span>
              <span v-html="proseHtml(noteFor(m.entry, chapter)!.text)" />
            </div>
            <div v-if="m.entry.eq" class="nh-eq">
              <span class="nh-tag">enters</span>
              <span v-html="tex(m.entry.eq)" />
              <span v-if="m.entry.eqRef" class="nh-ref">{{ m.entry.eqRef }}</span>
            </div>
            <div v-for="n in (m.entry.notes ?? []).filter(n => !(chapter !== undefined && n.chapters.includes(chapter)))"
              :key="n.text" class="nh-other">
              <span class="nh-tag dim">{{ n.chapters.map(chapterLabel).join(', ') }}</span>
              <span v-html="proseHtml(n.text)" />
            </div>
            <div v-if="m.entry.chapters.length" class="nh-chapters">
              <router-link v-for="c in m.entry.chapters" :key="c" :to="chapterRoute(c)" class="nh-ch"
                :class="{ here: c === chapter }" :title="chapterTitle(c)">{{ chapterLabel(c) }}</router-link>
            </div>
            <div v-if="(m.entry.related?.length ?? 0) + m.also.length" class="nh-chips">
              <span class="nh-tag dim">see also</span>
              <button v-for="c in [...m.also, ...(m.entry.related ?? []).map(byId).filter((x): x is NotationEntry => !!x && !m.also.includes(x))].slice(0, 8)"
                :key="c.id" class="nh-chip" :title="c.name" @click="ask(c)" v-html="tex(c.tex)" />
            </div>
          </div>
        </template>
      </div>

      <form class="nh-input" @submit.prevent="send">
        <input ref="inputEl" v-model="input" type="text" placeholder="e.g. θ_iπ, rho, discount factor…"
          aria-label="Ask about a symbol" autocomplete="off" />
        <button type="submit" :disabled="!input.trim()" aria-label="Ask">↑</button>
      </form>
    </section>

    <button class="nh-fab" :aria-expanded="open" :aria-label="open ? 'Close notation helper' : 'Open notation helper'" @click="toggle">
      <span v-if="!open" class="nh-fab-icon" v-html="tex('\\alpha\\beta')" />
      <span v-else class="nh-fab-icon">×</span>
    </button>
  </div>
</template>

<style scoped>
.nh { position: fixed; right: 20px; bottom: 20px; z-index: 1000; display: flex; flex-direction: column; align-items: flex-end; gap: 12px; }
.nh-fab {
  width: 54px; height: 54px; border-radius: 50%; border: 1px solid #5a2a2f; cursor: pointer;
  background: #3b1c20; color: #f3b1a9; box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
  display: grid; place-items: center; transition: transform 0.15s;
}
.nh-fab:hover { transform: translateY(-2px); }
.nh-fab-icon { font-size: 18px; line-height: 1; }
.nh-panel {
  width: min(380px, calc(100vw - 32px)); height: min(560px, calc(100vh - 110px));
  display: flex; flex-direction: column; background: var(--bg-sidebar, #1a1816); color: var(--text);
  border: 1px solid var(--border); border-radius: 14px; box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45); overflow: hidden;
}
.nh-head { position: relative; padding: 12px 40px 10px 14px; border-bottom: 1px solid var(--border); background: #2a1619; }
.nh-title { display: flex; align-items: center; gap: 8px; font-weight: 700; font-size: 14px; }
.nh-badge { color: #e8655c; font-size: 13px; }
.nh-sub { display: block; font-size: 11px; color: var(--text-tertiary); margin-top: 2px; }
.nh-x { position: absolute; right: 10px; top: 10px; background: none; border: none; color: var(--text-secondary); font-size: 20px; cursor: pointer; }
.nh-list { flex: 1; overflow-y: auto; padding: 12px; display: flex; flex-direction: column; gap: 10px; }
.nh-msg { flex-shrink: 0; max-width: 92%; font-size: 13px; line-height: 1.55; padding: 8px 11px; border-radius: 10px; overflow-x: auto; }
.nh-msg.user { align-self: flex-end; background: #3b1c20; color: #f6d6d1; border-bottom-right-radius: 3px; }
.nh-msg.bot { align-self: flex-start; background: var(--card); border: 1px solid var(--border); border-bottom-left-radius: 3px; }
.nh-msg.entry { max-width: 100%; width: 100%; }
.nh-sym { display: flex; align-items: baseline; gap: 10px; margin-bottom: 4px; }
.nh-sym-tex { font-size: 20px; color: #e8655c; }
.nh-sym-name { font-weight: 650; }
.nh-meaning { color: var(--text); }
.nh-note, .nh-eq, .nh-other { margin-top: 7px; display: flex; gap: 8px; align-items: baseline; flex-wrap: wrap; }
.nh-note { padding: 6px 8px; border-radius: 6px; background: rgba(232, 101, 92, 0.1); border-left: 2px solid #e8655c; }
.nh-other { color: var(--text-secondary); font-size: 12px; }
.nh-tag { font-size: 9.5px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #e8655c; flex-shrink: 0; }
.nh-tag.dim { color: var(--text-tertiary); }
.nh-ref { font-family: var(--font-mono); font-size: 11px; color: var(--text-tertiary); }
.nh-chapters { display: flex; flex-wrap: wrap; gap: 5px; margin-top: 8px; }
.nh-ch { font-size: 11px; padding: 1px 7px; border-radius: 9px; border: 1px solid var(--border); color: var(--text-secondary); text-decoration: none; }
.nh-ch.here { border-color: #e8655c; color: #e8655c; }
.nh-ch:hover { color: var(--text); }
.nh-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; align-items: center; }
.nh-chip {
  padding: 3px 9px; border-radius: 12px; border: 1px solid var(--border); background: var(--surface);
  color: var(--text); cursor: pointer; font-size: 13px;
}
.nh-chip:hover { border-color: #e8655c; }
.nh-input { display: flex; gap: 8px; padding: 10px; border-top: 1px solid var(--border); }
.nh-input input {
  flex: 1; min-width: 0; padding: 8px 11px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--card); color: var(--text); font-size: 13px;
}
.nh-input input:focus { outline: none; border-color: #e8655c; }
.nh-input button {
  width: 36px; border-radius: 8px; border: none; background: #e8655c; color: #fff; font-weight: 700; cursor: pointer;
}
.nh-input button:disabled { opacity: 0.4; cursor: default; }
@media (max-width: 520px) {
  .nh { right: 12px; bottom: 12px; }
  .nh-panel { height: min(520px, calc(100vh - 90px)); }
}
</style>
