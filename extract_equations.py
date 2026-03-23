#!/usr/bin/env python3
"""
Extract equations from Cochrane's "The Fiscal Theory of the Price Level" markdown.

Produces chapter equation files + 00_MASTER_INDEX.md in the same format
as recursive-macro-viz/equations/.

Since the markdown was converted with standard Docling (no formula enrichment),
all equations are <!-- formula-not-decoded --> placeholders. The script extracts:
- Chapter/section structure
- Equation positions and surrounding context
- Equation tags from nearby text (e.g., "(2.4)", "(5.7.3)")
- Page numbers from the TOC
"""

import re
import os
from collections import defaultdict, OrderedDict
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
MD_FILE = SCRIPT_DIR / "The Fiscal Theory of the Price Level -- John Howland Cochrane -- Princeton University Press, Princeton, 2023 -- Princeton University Press.md"
OUT_DIR = SCRIPT_DIR / "equations"

# ── Chapter metadata ─────────────────────────────────────────────────────────
# Manually curated from the TOC (lines 30-450) with page numbers
CHAPTERS = OrderedDict([
    (0,  {"title": "Introduction", "slug": "introduction", "page_start": 3, "page_end": 4}),
    (1,  {"title": "A Two-Period Model", "slug": "two_period_model", "page_start": 5, "page_end": 20}),
    (2,  {"title": "An Intertemporal Model", "slug": "intertemporal_model", "page_start": 21, "page_end": 51}),
    (3,  {"title": "A Bit of Generality", "slug": "generality", "page_start": 52, "page_end": 80}),
    (4,  {"title": "Debt, Deficits, Discount Rates, and Inflation", "slug": "debt_deficits", "page_start": 81, "page_end": 115}),
    (5,  {"title": "Fiscal Theory in Sticky Price Models", "slug": "sticky_price", "page_start": 116, "page_end": 186}),
    (6,  {"title": "Fiscal Constraints", "slug": "fiscal_constraints", "page_start": 187, "page_end": 210}),
    (7,  {"title": "Long-Term Debt Dynamics", "slug": "long_term_debt", "page_start": 211, "page_end": 234}),
    (8,  {"title": "Assets and Choices", "slug": "assets_choices", "page_start": 237, "page_end": 256}),
    (9,  {"title": "Better Rules", "slug": "better_rules", "page_start": 257, "page_end": 283}),
    (10, {"title": "Balance Sheets and Pots of Assets", "slug": "balance_sheets", "page_start": 284, "page_end": 308}),
    (11, {"title": "Monetary Policies", "slug": "monetary_policies", "page_start": 311, "page_end": 319}),
    (12, {"title": "Interest Rate Targets", "slug": "interest_rate_targets", "page_start": 320, "page_end": 324}),
    (13, {"title": "Monetary Institutions", "slug": "monetary_institutions", "page_start": 325, "page_end": 335}),
    (14, {"title": "Stories and Histories", "slug": "stories_histories", "page_start": 336, "page_end": 350}),
    (15, {"title": "Esthetics and Philosophy", "slug": "esthetics_philosophy", "page_start": 351, "page_end": 354}),
    (16, {"title": "The New-Keynesian Model", "slug": "new_keynesian", "page_start": 357, "page_end": 390}),
    (17, {"title": "Keynesian Models with Sticky Prices", "slug": "keynesian_sticky", "page_start": 391, "page_end": 414}),
    (18, {"title": "History and Implications", "slug": "history_implications", "page_start": 415, "page_end": 426}),
    (19, {"title": "Monetarism", "slug": "monetarism", "page_start": 427, "page_end": 457}),
    (20, {"title": "The Zero Bound", "slug": "zero_bound", "page_start": 458, "page_end": 477}),
    (21, {"title": "The COVID-19 Inflation", "slug": "covid_inflation", "page_start": 478, "page_end": 486}),
    (22, {"title": "Observational Equivalence", "slug": "observational_equivalence", "page_start": 487, "page_end": 502}),
    (23, {"title": "Past and Present", "slug": "past_present", "page_start": 505, "page_end": 511}),
    (24, {"title": "Tests, Models, and Applications", "slug": "tests_models", "page_start": 512, "page_end": 522}),
    (25, {"title": "The Future", "slug": "future", "page_start": 523, "page_end": 526}),
])

# PDF page = book page + PAGE_OFFSET
PAGE_OFFSET = 26

PARTS = [
    {"num": "I", "title": "The Fiscal Theory", "chapters": [0,1,2,3,4,5,6,7]},
    {"num": "II", "title": "Assets, Rules, and Institutions", "chapters": [8,9,10]},
    {"num": "III", "title": "Monetary Doctrines, Institutions, and Some Histories", "chapters": [11,12,13,14,15]},
    {"num": "IV", "title": "Money, Interest Rates, and Regimes", "chapters": [16,17,18,19,20,21]},
    {"num": "V", "title": "Past, Present, and Future", "chapters": [22,23,24,25]},
]


def read_file():
    with open(MD_FILE, "r", encoding="utf-8") as f:
        return f.readlines()


def parse_sections(lines):
    """Parse ## N.M section headings into a list of (line_idx, chapter_num, section_id, title)."""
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


def find_chapter_boundaries(lines, sections):
    """Determine line ranges for each chapter."""
    # Build per-chapter first/last section line indices
    ch_first_line = {}
    ch_last_line = {}
    for line_idx, ch_num, _, _ in sections:
        if ch_num not in ch_first_line:
            ch_first_line[ch_num] = line_idx
        ch_last_line[ch_num] = line_idx

    # Also detect chapter-level headers and intro text
    # Some chapters start with ## N Title or ## Title before ## N.1
    ch_header_re = re.compile(r'^## (\d+)\s+[A-Z]')
    intro_re = re.compile(r'^## (Introduction|Preface|Notation)')
    part_re = re.compile(r'^## part\b', re.IGNORECASE)
    bib_re = re.compile(r'^## (bibliography|index)\b', re.IGNORECASE)

    # Build ordered list of chapter numbers that appear
    ch_numbers = sorted(set(ch for _, ch, _, _ in sections))

    # Add chapter 0 (Introduction) and chapters without sections
    # Chapter 0: Introduction starts around line 454
    # Chapter 15: Esthetics and Philosophy has no sections
    # Chapter 21: The COVID-19 Inflation has no sections

    boundaries = {}

    for ch_num in CHAPTERS:
        if ch_num in ch_first_line:
            # Look backwards from first section for chapter intro
            start = ch_first_line[ch_num]
            # Search backwards up to 30 lines for chapter header or intro text
            for j in range(start - 1, max(start - 40, 0), -1):
                stripped = lines[j].strip()
                if stripped.startswith('## ') and not stripped.startswith('## part'):
                    # Check if it's this chapter's header or a different section
                    m = re.match(r'^## (\d+)\b', stripped)
                    if m and int(m.group(1)) == ch_num:
                        start = j
                        break
                    m2 = re.match(r'^## (\d+)\.', stripped)
                    if m2:
                        break  # hit a section of a different chapter
                    # Unnamed chapter header
                    if re.match(r'^## [A-Z]', stripped) and not re.match(r'^## \d', stripped):
                        start = j
                        break
            boundaries[ch_num] = {"start": start}
        elif ch_num == 0:
            # Introduction
            for i, line in enumerate(lines):
                if '## Introduction' in line:
                    boundaries[0] = {"start": i}
                    break
        elif ch_num == 15:
            for i, line in enumerate(lines):
                if '## 15 Esthetics' in line:
                    boundaries[15] = {"start": i}
                    break
        elif ch_num == 21:
            for i, line in enumerate(lines):
                if '## 21' in line or '## The COVID-19 Inflation' in line:
                    boundaries[21] = {"start": i}
                    break

    # Set end boundaries (start of next chapter - 1)
    sorted_chs = sorted(boundaries.keys())
    for idx, ch in enumerate(sorted_chs):
        if idx + 1 < len(sorted_chs):
            boundaries[ch]["end"] = boundaries[sorted_chs[idx + 1]]["start"] - 1
        else:
            # Last chapter: end at bibliography or end of file
            bib_line = len(lines) - 1
            for i, line in enumerate(lines):
                if re.match(r'^## bibliography', line.strip(), re.IGNORECASE):
                    bib_line = i - 1
                    break
            boundaries[ch]["end"] = bib_line

    return boundaries


def find_formulas(lines):
    """Find all <!-- formula-not-decoded --> lines."""
    formulas = []
    for i, line in enumerate(lines):
        if '<!-- formula-not-decoded -->' in line.strip():
            formulas.append(i)
    return formulas


def get_section_for_line(line_idx, sections):
    """Find which section a line belongs to."""
    best = None
    for sec_line, ch_num, sec_id, title in sections:
        if sec_line <= line_idx:
            best = (ch_num, sec_id, title)
        else:
            break
    return best


def get_chapter_for_line(line_idx, boundaries):
    """Find which chapter a line belongs to."""
    for ch_num in sorted(boundaries.keys(), reverse=True):
        if line_idx >= boundaries[ch_num]["start"]:
            if line_idx <= boundaries[ch_num].get("end", float('inf')):
                return ch_num
    return None


def extract_context(lines, formula_line, window=5):
    """Extract text context around a formula for description."""
    context_parts = []
    # Look at lines before the formula
    for j in range(max(0, formula_line - window), formula_line):
        text = lines[j].strip()
        if text and not text.startswith('#') and not text.startswith('<!--') and not text.startswith('|'):
            context_parts.append(text)
    # If no context before, try after
    if not context_parts:
        for j in range(formula_line + 1, min(len(lines), formula_line + window + 1)):
            text = lines[j].strip()
            if text and not text.startswith('#') and not text.startswith('<!--') and not text.startswith('|'):
                context_parts.append(text)
                break

    desc = ' '.join(context_parts)
    # Truncate to ~150 chars
    if len(desc) > 150:
        desc = desc[:147] + '...'
    # Escape pipes for markdown tables
    desc = desc.replace('|', '\\|')
    return desc if desc else '[NEEDS DESCRIPTION]'


def find_equation_tag(lines, formula_line, ch_num):
    """Look for equation tags like (2.4) or (5.7.3) near the formula."""
    # Search in a window of ±3 lines
    tag_re = re.compile(r'\((\d+\.\d+(?:\.\d+)?(?:[a-z])?)\)')
    candidates = []
    for j in range(max(0, formula_line - 3), min(len(lines), formula_line + 4)):
        for m in tag_re.finditer(lines[j]):
            tag = m.group(1)
            # Tag should start with the current chapter number
            if tag.startswith(f"{ch_num}."):
                candidates.append(tag)
    # Return the last one found before or at the formula line, or the first after
    before = [t for j in range(max(0, formula_line - 3), formula_line + 1)
              for t in tag_re.findall(lines[j]) if t.startswith(f"{ch_num}.")]
    after = [t for j in range(formula_line + 1, min(len(lines), formula_line + 4))
             for t in tag_re.findall(lines[j]) if t.startswith(f"{ch_num}.")]

    if before:
        return before[-1]
    if after:
        return after[0]
    return None


def estimate_page(line_idx, lines, ch_num, boundaries):
    """Estimate page number based on position within chapter."""
    if ch_num not in CHAPTERS:
        return '?'
    ch_info = CHAPTERS[ch_num]
    ch_start = boundaries[ch_num]["start"]
    ch_end = boundaries[ch_num].get("end", len(lines) - 1)
    total_lines = max(ch_end - ch_start, 1)
    frac = (line_idx - ch_start) / total_lines
    page = ch_info["page_start"] + int(frac * (ch_info["page_end"] - ch_info["page_start"]))
    return page


def build_chapter_data(lines, formulas, sections, boundaries):
    """Build per-chapter equation data."""
    ch_data = defaultdict(lambda: {"sections": OrderedDict(), "equations": []})

    # Pre-build section lookup for each chapter
    ch_sections = defaultdict(list)
    for line_idx, ch_num, sec_id, title in sections:
        ch_sections[ch_num].append((line_idx, sec_id, title))

    # Track which tags we've already assigned to avoid duplicates
    used_tags = set()

    for formula_line in formulas:
        ch_num = get_chapter_for_line(formula_line, boundaries)
        if ch_num is None:
            continue

        sec_info = get_section_for_line(formula_line, sections)
        if sec_info:
            _, sec_id, sec_title = sec_info
        else:
            sec_id = f"{ch_num}.0" if ch_num > 0 else "intro"
            sec_title = CHAPTERS.get(ch_num, {}).get("title", "Introduction")

        context = extract_context(lines, formula_line)
        raw_tag = find_equation_tag(lines, formula_line, ch_num)

        # Deduplicate tags
        if raw_tag and raw_tag not in used_tags:
            tag = raw_tag
            used_tags.add(tag)
            quality = "tagged"
        else:
            tag = None
            quality = "untagged_plausible"

        page = estimate_page(formula_line, lines, ch_num, boundaries)

        eq_entry = {
            "line": formula_line + 1,  # 1-indexed
            "tag": tag,
            "quality": quality,
            "description": context,
            "page": page,
            "section_id": sec_id,
            "section_title": sec_title,
        }
        ch_data[ch_num]["equations"].append(eq_entry)

        if sec_id not in ch_data[ch_num]["sections"]:
            ch_data[ch_num]["sections"][sec_id] = sec_title

    return ch_data


def write_chapter_file(ch_num, ch_info, ch_eqs, out_dir):
    """Write a single chapter equation file."""
    meta = CHAPTERS[ch_num]
    title = meta["title"]
    slug = meta["slug"]

    if ch_num == 0:
        fname = f"ch00_{slug}.md"
    else:
        fname = f"ch{ch_num:02d}_{slug}.md"

    eqs = ch_eqs["equations"]
    sections = ch_eqs["sections"]

    tagged = sum(1 for e in eqs if e["quality"] == "tagged")
    untagged_p = sum(1 for e in eqs if e["quality"] == "untagged_plausible")
    untagged_s = sum(1 for e in eqs if e["quality"] == "untagged_suspect")

    if not eqs:
        line_range = "N/A"
        page_range = f"{meta['page_start']}–{meta['page_end']}"
    else:
        line_range = f"{eqs[0]['line']}–{eqs[-1]['line']}"
        page_range = f"{meta['page_start']}–{meta['page_end']}"

    out = []
    out.append(f"# Chapter {ch_num}: {title}\n")
    out.append(f"**Lines**: {line_range} | **Pages**: {page_range} | "
               f"**Equations**: {tagged} tagged, {untagged_p} untagged plausible, "
               f"{untagged_s} untagged suspect | **Viz keys**: 0\n\n")

    # Group equations by section
    eq_by_sec = OrderedDict()
    for eq in eqs:
        sid = eq["section_id"]
        if sid not in eq_by_sec:
            eq_by_sec[sid] = []
        eq_by_sec[sid].append(eq)

    eq_num = 0
    for sec_id, sec_eqs in eq_by_sec.items():
        sec_title = sec_eqs[0]["section_title"]
        out.append(f"\n## Section {sec_id}: {sec_title}\n")
        out.append("| # | Tag | Equation | Description | Quality | Viz | Page |")
        out.append("|---|-----|----------|-------------|---------|-----|------|")

        for eq in sec_eqs:
            eq_num += 1
            tag_str = eq["tag"] if eq["tag"] else "—"
            # Equation placeholder with line reference for future vision decoding
            eq_str = f"`<!-- formula-not-decoded (line {eq['line']}) -->`"
            desc = eq["description"]
            quality = eq["quality"]
            page = eq["page"]
            out.append(f"| {eq_num} | {tag_str} | {eq_str} | {desc} | {quality} |  | {page} |")

        out.append("")

    filepath = out_dir / fname
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(out))

    return fname, tagged, untagged_p, untagged_s, len(eqs)


def write_master_index(file_stats, total_stats, out_dir):
    """Write 00_MASTER_INDEX.md."""
    out = []
    out.append("# Equation Catalog: The Fiscal Theory of the Price Level (Cochrane 2023)")
    out.append("")
    out.append("**John H. Cochrane — Princeton University Press, 2023 — 25 Chapters**")
    out.append("")
    out.append("Auto-generated equation inventory. All equations are `<!-- formula-not-decoded -->` placeholders")
    out.append("from standard Docling conversion (no formula enrichment). Use SKILL.md Section 8 (page-image")
    out.append("subagent) to decode individual equations via vision.")
    out.append("")
    out.append("## Summary Statistics")
    out.append("")
    out.append("| Metric | Count |")
    out.append("|--------|-------|")
    out.append(f"| Total equations extracted | {total_stats['total']} |")
    out.append(f"| Tagged (from text references) | {total_stats['tagged']} |")
    out.append(f"| Untagged plausible | {total_stats['untagged_p']} |")
    out.append(f"| Untagged suspect | {total_stats['untagged_s']} |")
    out.append(f"| Chapters covered | {total_stats['chapters']} |")
    out.append(f"| Chapters with equations | {total_stats['chapters_with_eqs']} |")
    out.append("")
    out.append("## Chapter Index")
    out.append("")
    out.append("| Ch | Title | Tagged | Untagged (P) | Untagged (S) | Total | File |")
    out.append("|----|-------|--------|-------------|-------------|-------|------|")

    for ch_num, fname, tagged, untagged_p, untagged_s, total in file_stats:
        title = CHAPTERS[ch_num]["title"]
        out.append(f"| {ch_num} | {title} | {tagged} | {untagged_p} | {untagged_s} | {total} | [{fname}]({fname}) |")

    out.append("")
    out.append("## Part Structure")
    out.append("")

    for part in PARTS:
        part_total = sum(t for ch, _, _, _, _, t in file_stats if ch in part["chapters"])
        ch_range = f"Chs. {part['chapters'][0]}–{part['chapters'][-1]}"
        out.append(f"- **Part {part['num']}: {part['title']}** ({ch_range}): {part_total} equations")

    out.append("")
    out.append("## Decoding Workflow")
    out.append("")
    out.append("Each equation entry includes a `(line N)` reference to the source markdown.")
    out.append("To decode a specific equation:")
    out.append("")
    out.append("1. Find the equation's line number in the chapter file")
    out.append("2. Read context in the source markdown around that line")
    out.append("3. Find the nearest `<!-- page N -->` marker (if present) or estimate from page range")
    out.append("4. Extract page image: `python extract_page_image.py <pdf> --pages N`")
    out.append("5. Spawn a subagent to read the image and transcribe the formula (SKILL.md §8)")
    out.append("")

    filepath = out_dir / "00_MASTER_INDEX.md"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


def main():
    print("Reading markdown file...")
    lines = read_file()
    print(f"  {len(lines)} lines")

    print("Parsing sections...")
    sections = parse_sections(lines)
    print(f"  {len(sections)} section headings found")

    print("Finding chapter boundaries...")
    boundaries = find_chapter_boundaries(lines, sections)
    for ch in sorted(boundaries.keys()):
        b = boundaries[ch]
        title = CHAPTERS.get(ch, {}).get("title", "?")
        print(f"  Ch {ch:2d}: lines {b['start']:5d}–{b.get('end', '?'):>5} — {title}")

    print("Finding formula placeholders...")
    formulas = find_formulas(lines)
    print(f"  {len(formulas)} formulas found")

    print("Building chapter data...")
    ch_data = build_chapter_data(lines, formulas, sections, boundaries)

    print("Writing equation files...")
    os.makedirs(OUT_DIR, exist_ok=True)

    file_stats = []
    total_tagged = 0
    total_untagged_p = 0
    total_untagged_s = 0
    total_eqs = 0
    chapters_with_eqs = 0

    for ch_num in sorted(CHAPTERS.keys()):
        if ch_num in ch_data and ch_data[ch_num]["equations"]:
            fname, tagged, untagged_p, untagged_s, n_eqs = write_chapter_file(
                ch_num, CHAPTERS[ch_num], ch_data[ch_num], OUT_DIR
            )
            file_stats.append((ch_num, fname, tagged, untagged_p, untagged_s, n_eqs))
            total_tagged += tagged
            total_untagged_p += untagged_p
            total_untagged_s += untagged_s
            total_eqs += n_eqs
            chapters_with_eqs += 1
            print(f"  {fname}: {n_eqs} equations ({tagged} tagged, {untagged_p} untagged)")
        else:
            # Chapter with no equations — still create a file
            if ch_num in ch_data:
                fname, tagged, untagged_p, untagged_s, n_eqs = write_chapter_file(
                    ch_num, CHAPTERS[ch_num], ch_data[ch_num], OUT_DIR
                )
            else:
                # Empty chapter
                meta = CHAPTERS[ch_num]
                slug = meta["slug"]
                fname = f"ch{ch_num:02d}_{slug}.md"
                filepath = OUT_DIR / fname
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(f"# Chapter {ch_num}: {meta['title']}\n\n")
                    f.write(f"**Lines**: N/A | **Pages**: {meta['page_start']}–{meta['page_end']} | ")
                    f.write(f"**Equations**: 0 tagged, 0 untagged plausible, 0 untagged suspect | **Viz keys**: 0\n\n")
                    f.write("No equations found in this chapter (primarily narrative/discussion).\n")
                tagged = untagged_p = untagged_s = n_eqs = 0
            file_stats.append((ch_num, fname, tagged, untagged_p, untagged_s, n_eqs))
            print(f"  {fname}: {n_eqs} equations (narrative chapter)")

    total_stats = {
        "total": total_eqs,
        "tagged": total_tagged,
        "untagged_p": total_untagged_p,
        "untagged_s": total_untagged_s,
        "chapters": len(CHAPTERS),
        "chapters_with_eqs": chapters_with_eqs,
    }

    print("Writing MASTER_INDEX.md...")
    write_master_index(file_stats, total_stats, OUT_DIR)

    print(f"\nDone! {total_eqs} equations across {chapters_with_eqs} chapters.")
    print(f"  Tagged: {total_tagged}, Untagged: {total_untagged_p}")
    print(f"  Output: {OUT_DIR}/")


if __name__ == "__main__":
    main()
