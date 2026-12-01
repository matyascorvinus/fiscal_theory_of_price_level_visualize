#!/usr/bin/env node
// Build the equation catalog the EquationDrawer lazy-loads.
//
//   equations/equations_base.json   frozen decode (898 equations, real book pages)
// + equations/patches/<ch>.json      corrections and plain-English explanations
// = app/src/data/equations.json      what the app ships — GENERATED, do not hand-edit
//
// Patch file format (keys are 0-based indices into that chapter's base array):
//   {
//     "12": {
//       "orig": "first ~25 chars of the base latex",   // guards against index drift
//       "latex": "corrected LaTeX",                      // optional
//       "explanation": "one or two plain sentences",     // what the equation says
//       "tag": "5.3",                                    // optional tag correction ("" = untag)
//       "section": "5.2: ...",                           // optional section correction
//       "hide": true                                     // drop junk / misfiled / duplicate rows
//     },
//     "add": [                                           // equations missing from the base
//       { "after": 12, "tag": "5.7", "latex": "...", "page": 120,
//         "section": "5.2: ...", "explanation": "..." }   // after = base index (-1 = top)
//     ]
//   }
//
// Usage:  node scripts/build_equations.mjs          (build + report)        [from app/]
//         node scripts/build_equations.mjs --check  (report only, exit 1 on patch errors)

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import katex from 'katex'

const here = path.dirname(fileURLToPath(import.meta.url))
const eqDir = path.resolve(here, '..', '..', 'equations')
const outFile = path.resolve(here, '..', 'src', 'data', 'equations.json')
const base = JSON.parse(fs.readFileSync(path.join(eqDir, 'equations_base.json'), 'utf8'))
const patchDir = path.join(eqDir, 'patches')
const checkOnly = process.argv.includes('--check')

const norm = (s) => s.replace(/\s+/g, '')

function status(latex) {
  try {
    katex.renderToString(latex, { displayMode: true, throwOnError: true, strict: 'ignore' })
  } catch {
    return 'broken'
  }
  return /\.\.\.\s*$/.test(latex.trim()) ? 'partial' : 'ok'
}

const errors = []
const totals = { n: 0, ok: 0, partial: 0, broken: 0, explained: 0, tagged: 0, hidden: 0, added: 0, patched: 0 }
const perChapter = []
const chapters = {}

for (const [ch, eqs] of Object.entries(base)) {
  const patchFile = path.join(patchDir, `${ch}.json`)
  const patches = fs.existsSync(patchFile) ? JSON.parse(fs.readFileSync(patchFile, 'utf8')) : {}

  const adds = Array.isArray(patches.add) ? patches.add : []
  delete patches.add
  for (const [j, a] of adds.entries()) {
    if (!a.latex || status(a.latex) === 'broken') errors.push(`ch${ch} add[${j}]: missing or unparseable latex`)
    if (!Number.isInteger(a.after) || a.after < -1 || a.after >= Math.max(eqs.length, 0)) {
      if (!(eqs.length === 0 && a.after === -1)) errors.push(`ch${ch} add[${j}]: bad "after"`)
    }
  }

  for (const [key, p] of Object.entries(patches)) {
    const i = Number(key)
    if (!Number.isInteger(i) || i < 0 || i >= eqs.length) {
      errors.push(`ch${ch} patch ${key}: index out of range (0..${eqs.length - 1})`)
      continue
    }
    if (p.orig && !norm(eqs[i].latex).startsWith(norm(p.orig))) {
      errors.push(`ch${ch} patch ${key}: orig does not match base latex "${eqs[i].latex.slice(0, 40)}"`)
    }
    if (p.latex && status(p.latex) === 'broken') errors.push(`ch${ch} patch ${key}: patched latex does not parse`)
  }

  const mkAdd = (a) => {
    const row = {
      chapter: Number(ch), section: a.section ?? '', tag: a.tag ?? '', latex: a.latex,
      description: a.description ?? '', quality: a.tag ? 'tagged' : 'untagged_plausible',
      page: a.page ?? 0, status: status(a.latex),
    }
    if (a.explanation) row.explanation = a.explanation
    return row
  }
  const out = adds.filter((a) => a.after === -1).map(mkAdd)
  let hidden = 0
  eqs.forEach((e, i) => {
    const p = patches[String(i)] ?? {}
    if (p.hide) hidden++
    else {
      const latex = p.latex ?? e.latex
      const tag = p.tag ?? e.tag
      const row = {
        chapter: Number(ch), section: p.section ?? e.section, tag, latex,
        description: e.description, quality: tag ? 'tagged' : 'untagged_plausible',
        page: p.page ?? e.page, status: status(latex),
      }
      if (p.explanation) row.explanation = p.explanation
      out.push(row)
    }
    for (const a of adds) if (a.after === i) out.push(mkAdd(a))
  })

  const c = { ch, n: out.length, hidden, added: adds.length, ok: 0, partial: 0, broken: 0, explained: 0, tagged: 0, patched: Object.keys(patches).length }
  for (const r of out) {
    c[r.status]++
    if (r.explanation) c.explained++
    if (r.tag) c.tagged++
  }
  perChapter.push(c)
  for (const k of Object.keys(totals)) totals[k] += c[k] ?? 0
  chapters[ch] = out
}

if (!checkOnly) {
  const meta = { total: totals.n, tagged: totals.tagged, chapters: Object.keys(chapters).length }
  fs.writeFileSync(outFile, JSON.stringify({ meta, chapters }))
}

console.log('ch    n    ok partial broken tagged explained hidden added')
for (const c of perChapter.sort((a, b) => a.ch - b.ch)) {
  console.log([c.ch.padStart(2), c.n, c.ok, c.partial, c.broken, c.tagged, c.explained, c.hidden, c.added]
    .map((v, i) => String(v).padStart(i ? [5, 5, 7, 6, 6, 9, 6, 5][i - 1] : 2)).join(' '))
}
console.log(`\nTOTAL ${totals.n} equations — ok ${totals.ok}, partial ${totals.partial}, broken ${totals.broken}; ` +
  `explained ${totals.explained}; tagged ${totals.tagged}; hidden ${totals.hidden}; added ${totals.added}`)
if (errors.length) {
  console.error(`\n${errors.length} patch error(s):\n  ` + errors.join('\n  '))
  process.exit(1)
}
