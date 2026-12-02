#!/usr/bin/env node
// Validate the practice-question and appendix-note data files:
//   src/data/practice/<ch>.json   { questions: [{ kind, q, hint?, answer }] }
//   src/data/appendix/<ch>.json   { notes: [{ section, title, bookRef, derivation }] }
// Every $...$ / $$...$$ segment must parse in KaTeX, and no string may contain control characters
// (a LaTeX "\t" or "\f" that lost its escaping turns into a tab or form feed).
// Usage (from app/): node scripts/check_study.mjs     — exits 1 on any problem.
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import katex from 'katex'

const here = path.dirname(fileURLToPath(import.meta.url))
const dataDir = path.resolve(here, '..', 'src', 'data')
const errors = []
const counts = { practice: {}, appendix: {} }

function checkProse(where, s) {
  if (typeof s !== 'string' || !s.trim()) { errors.push(`${where}: empty or not a string`); return }
  if (/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(s)) errors.push(`${where}: control character (lost backslash?)`)
  const stripped = s.replace(/\$\$[\s\S]+?\$\$|\$[^$]+\$/g, '')
  if (stripped.includes('$')) errors.push(`${where}: unbalanced $`)
  for (const m of s.matchAll(/\$\$([\s\S]+?)\$\$|\$([^$]+)\$/g)) {
    const src = m[1] ?? m[2]
    try { katex.renderToString(src, { throwOnError: true, displayMode: m[1] !== undefined, strict: 'ignore' }) }
    catch (e) { errors.push(`${where}: KaTeX error in "${src.slice(0, 60)}": ${String(e.message).slice(0, 80)}`) }
  }
}

for (const kind of ['practice', 'appendix']) {
  const dir = path.join(dataDir, kind)
  if (!fs.existsSync(dir)) continue
  for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.json')).sort((a, b) => parseInt(a) - parseInt(b))) {
    const ch = f.replace('.json', '')
    let data
    try { data = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')) }
    catch (e) { errors.push(`${kind}/${f}: invalid JSON: ${e.message}`); continue }
    if (kind === 'practice') {
      const qs = data.questions
      if (!Array.isArray(qs) || !qs.length) { errors.push(`${kind}/${f}: no questions`); continue }
      qs.forEach((q, i) => {
        if (!['try', 'derive', 'think'].includes(q.kind)) errors.push(`${kind}/${f} q${i + 1}: bad kind "${q.kind}"`)
        checkProse(`${kind}/${f} q${i + 1}.q`, q.q)
        checkProse(`${kind}/${f} q${i + 1}.answer`, q.answer)
        if (q.hint !== undefined) checkProse(`${kind}/${f} q${i + 1}.hint`, q.hint)
      })
      counts.practice[ch] = qs.length
    } else {
      const ns = data.notes
      if (!Array.isArray(ns) || !ns.length) { errors.push(`${kind}/${f}: no notes`); continue }
      ns.forEach((n, i) => {
        for (const k of ['section', 'title', 'bookRef', 'derivation']) checkProse(`${kind}/${f} note${i + 1}.${k}`, n[k])
      })
      counts.appendix[ch] = ns.length
    }
  }
}

const sum = o => Object.values(o).reduce((a, b) => a + b, 0)
console.log(`practice: ${sum(counts.practice)} questions in ${Object.keys(counts.practice).length} chapters ${JSON.stringify(counts.practice)}`)
console.log(`appendix: ${sum(counts.appendix)} notes in ${Object.keys(counts.appendix).length} chapters ${JSON.stringify(counts.appendix)}`)
if (errors.length) {
  console.error(`\n${errors.length} problem(s):\n  ` + errors.join('\n  '))
  process.exit(1)
}
