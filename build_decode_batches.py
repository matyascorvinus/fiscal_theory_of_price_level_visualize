#!/usr/bin/env python3
"""
Build per-chapter decode batches for vision-based formula extraction.
Groups formulas by estimated PDF page and creates JSON batch files
for parallel agent dispatch.
"""

import re
import json
from collections import defaultdict, OrderedDict
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
MD_FILE = SCRIPT_DIR / "The Fiscal Theory of the Price Level -- John Howland Cochrane -- Princeton University Press, Princeton, 2023 -- Princeton University Press.md"
BATCH_DIR = SCRIPT_DIR / "decode_batches"
IMG_DIR = Path("/tmp/ftpl_imgs")

PAGE_OFFSET = 26  # PDF page = book page + 26

# Correct page numbers from TOC
CHAPTERS = OrderedDict([
    (1,  {"title": "A Two-Period Model", "page_start": 5, "page_end": 20}),
    (2,  {"title": "An Intertemporal Model", "page_start": 21, "page_end": 51}),
    (3,  {"title": "A Bit of Generality", "page_start": 52, "page_end": 80}),
    (4,  {"title": "Debt, Deficits, Discount Rates, and Inflation", "page_start": 81, "page_end": 115}),
    (5,  {"title": "Fiscal Theory in Sticky Price Models", "page_start": 116, "page_end": 186}),
    (6,  {"title": "Fiscal Constraints", "page_start": 187, "page_end": 210}),
    (7,  {"title": "Long-Term Debt Dynamics", "page_start": 211, "page_end": 234}),
    (8,  {"title": "Assets and Choices", "page_start": 237, "page_end": 256}),
    (9,  {"title": "Better Rules", "page_start": 257, "page_end": 283}),
    (10, {"title": "Balance Sheets and Pots of Assets", "page_start": 284, "page_end": 308}),
    (11, {"title": "Monetary Policies", "page_start": 311, "page_end": 319}),
    (13, {"title": "Monetary Institutions", "page_start": 325, "page_end": 335}),
    (16, {"title": "The New-Keynesian Model", "page_start": 357, "page_end": 390}),
    (17, {"title": "Keynesian Models with Sticky Prices", "page_start": 391, "page_end": 414}),
    (18, {"title": "History and Implications", "page_start": 415, "page_end": 426}),
    (19, {"title": "Monetarism", "page_start": 427, "page_end": 457}),
    (20, {"title": "The Zero Bound", "page_start": 458, "page_end": 477}),
    (22, {"title": "Observational Equivalence", "page_start": 487, "page_end": 502}),
    (23, {"title": "Past and Present", "page_start": 505, "page_end": 511}),
    (24, {"title": "Tests, Models, and Applications", "page_start": 512, "page_end": 522}),
])


def parse_sections(lines):
    sec_re = re.compile(r'^## (\d+)\.(\S+)\s+(.*)')
    sections = []
    for i, line in enumerate(lines):
        m = sec_re.match(line.strip())
        if m:
            ch_num = int(m.group(1))
            sub = m.group(2)
            title = m.group(3).strip()
            sec_id = f"{ch_num}.{sub}"
            sections.append((i, ch_num, sec_id, title))
    return sections


def find_chapter_line_boundaries(lines, sections):
    """Get line ranges for each chapter."""
    ch_first = {}
    for line_idx, ch_num, sec_id, title in sections:
        if ch_num not in ch_first:
            ch_first[ch_num] = line_idx
    # Manual overrides for chapters with headers before first section
    header_positions = {}
    for i, line in enumerate(lines):
        m = re.match(r'^## (\d+)\s+[A-Z]', line.strip())
        if m:
            header_positions[int(m.group(1))] = i
        if '## Introduction' in line:
            header_positions[0] = i
        if '## 15 Esthetics' in line:
            header_positions[15] = i
        if '## 21' in line and 'COVID' not in line:
            pass
        if '## The COVID-19 Inflation' in line:
            header_positions[21] = i

    boundaries = {}
    for ch_num in CHAPTERS:
        if ch_num in ch_first:
            start = ch_first[ch_num]
            if ch_num in header_positions and header_positions[ch_num] < start:
                start = header_positions[ch_num]
            boundaries[ch_num] = start

    return boundaries


def get_context_snippet(lines, formula_line, max_words=8):
    """Get a short text snippet near a formula for anchoring."""
    # Look at lines before (prefer) and after the formula
    for offset in [-1, -2, 1, 2, -3, 3]:
        idx = formula_line + offset
        if 0 <= idx < len(lines):
            text = lines[idx].strip()
            if text and not text.startswith('<!--') and not text.startswith('#') and not text.startswith('|'):
                words = text.split()[:max_words]
                return ' '.join(words)
    return ''


def main():
    with open(MD_FILE) as f:
        lines = f.readlines()

    sections = parse_sections(lines)
    ch_boundaries = find_chapter_line_boundaries(lines, sections)

    # Find all formulas
    formulas = []
    for i, line in enumerate(lines):
        if '<!-- formula-not-decoded -->' in line.strip():
            formulas.append(i)

    # Assign each formula to a chapter
    ch_line_starts = sorted(ch_boundaries.items(), key=lambda x: x[1])

    def get_chapter(line_idx):
        ch = None
        for ch_num, start_line in ch_line_starts:
            if start_line <= line_idx:
                ch = ch_num
            else:
                break
        return ch

    # Group formulas by chapter, then by estimated PDF page
    ch_formulas = defaultdict(list)
    for f_line in formulas:
        ch = get_chapter(f_line)
        if ch is None or ch not in CHAPTERS:
            continue

        meta = CHAPTERS[ch]
        # Estimate book page
        ch_start_line = ch_boundaries.get(ch, 0)
        # Find next chapter start
        next_ch = None
        for cn, sl in ch_line_starts:
            if cn > ch:
                next_ch = sl
                break
        ch_end_line = (next_ch - 1) if next_ch else len(lines) - 1
        total_lines = max(ch_end_line - ch_start_line, 1)
        frac = (f_line - ch_start_line) / total_lines
        book_page = meta["page_start"] + int(frac * (meta["page_end"] - meta["page_start"]))
        pdf_page = book_page + PAGE_OFFSET

        snippet = get_context_snippet(lines, f_line)

        ch_formulas[ch].append({
            "md_line": f_line + 1,  # 1-indexed
            "book_page": book_page,
            "pdf_page": pdf_page,
            "context": snippet,
        })

    # Write batch files
    BATCH_DIR.mkdir(exist_ok=True)

    summary = {}
    for ch_num in sorted(ch_formulas.keys()):
        flist = ch_formulas[ch_num]
        if not flist:
            continue

        # Group by PDF page
        by_page = defaultdict(list)
        for f in flist:
            by_page[f["pdf_page"]].append(f)

        # Get unique pages needed
        pages_needed = sorted(by_page.keys())

        batch = {
            "chapter": ch_num,
            "title": CHAPTERS[ch_num]["title"],
            "total_formulas": len(flist),
            "pages_needed": pages_needed,
            "img_dir": str(IMG_DIR),
            "formulas_by_page": {str(p): by_page[p] for p in pages_needed},
        }

        out_path = BATCH_DIR / f"ch{ch_num:02d}_batch.json"
        with open(out_path, 'w') as f:
            json.dump(batch, f, indent=2)

        summary[ch_num] = {
            "title": CHAPTERS[ch_num]["title"],
            "formulas": len(flist),
            "pages": len(pages_needed),
        }
        print(f"Ch {ch_num:2d}: {len(flist):3d} formulas across {len(pages_needed):3d} pages → {out_path.name}")

    # Write summary
    total_f = sum(s["formulas"] for s in summary.values())
    total_p = sum(s["pages"] for s in summary.values())
    print(f"\nTotal: {total_f} formulas across {total_p} estimated pages in {len(summary)} chapters")

    # Write summary JSON
    with open(BATCH_DIR / "summary.json", 'w') as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    main()
