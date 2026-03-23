#!/usr/bin/env python3
"""
Collect decoded formulas from agent output files and regenerate chapter equation files.

Usage:
  1. Save each agent's JSON output to decode_results/chNN_results.json
  2. Run this script to rebuild equations/ with actual LaTeX

The script reads the original extraction data + decoded LaTeX and produces
updated chapter files in the same format as recursive-macro-viz/equations/.
"""

import re
import os
import json
from collections import defaultdict, OrderedDict
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
MD_FILE = SCRIPT_DIR / "The Fiscal Theory of the Price Level -- John Howland Cochrane -- Princeton University Press, Princeton, 2023 -- Princeton University Press.md"
RESULTS_DIR = SCRIPT_DIR / "decode_results"
OUT_DIR = SCRIPT_DIR / "equations"

PAGE_OFFSET = 26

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

PARTS = [
    {"num": "I", "title": "The Fiscal Theory", "chapters": [0,1,2,3,4,5,6,7]},
    {"num": "II", "title": "Assets, Rules, and Institutions", "chapters": [8,9,10]},
    {"num": "III", "title": "Monetary Doctrines, Institutions, and Some Histories", "chapters": [11,12,13,14,15]},
    {"num": "IV", "title": "Money, Interest Rates, and Regimes", "chapters": [16,17,18,19,20,21]},
    {"num": "V", "title": "Past, Present, and Future", "chapters": [22,23,24,25]},
]


def load_decoded_formulas():
    """Load all decoded formulas from results JSON files."""
    decoded = {}  # md_line -> latex
    if not RESULTS_DIR.exists():
        print(f"Warning: {RESULTS_DIR} does not exist")
        return decoded

    for f in sorted(RESULTS_DIR.glob("*.json")):
        try:
            data = json.load(open(f))
            for line_str, latex in data.items():
                decoded[int(line_str)] = latex
            print(f"  Loaded {len(data)} formulas from {f.name}")
        except Exception as e:
            print(f"  Error loading {f.name}: {e}")

    return decoded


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


def find_chapter_boundaries(lines, sections):
    ch_first_line = {}
    for line_idx, ch_num, _, _ in sections:
        if ch_num not in ch_first_line:
            ch_first_line[ch_num] = line_idx

    header_positions = {}
    for i, line in enumerate(lines):
        m = re.match(r'^## (\d+)\s+[A-Z]', line.strip())
        if m:
            header_positions[int(m.group(1))] = i
        if '## Introduction' in line:
            header_positions[0] = i
        if '## 15 Esthetics' in line:
            header_positions[15] = i
        if '## The COVID-19 Inflation' in line:
            header_positions[21] = i

    boundaries = {}
    for ch_num in CHAPTERS:
        if ch_num in ch_first_line:
            start = ch_first_line[ch_num]
            if ch_num in header_positions and header_positions[ch_num] < start:
                start = header_positions[ch_num]
            boundaries[ch_num] = {"start": start}
        elif ch_num in header_positions:
            boundaries[ch_num] = {"start": header_positions[ch_num]}

    sorted_chs = sorted(boundaries.keys())
    for idx, ch in enumerate(sorted_chs):
        if idx + 1 < len(sorted_chs):
            boundaries[ch]["end"] = boundaries[sorted_chs[idx + 1]]["start"] - 1
        else:
            bib_line = len(lines) - 1
            for i, line in enumerate(lines):
                if re.match(r'^## bibliography', line.strip(), re.IGNORECASE):
                    bib_line = i - 1
                    break
            boundaries[ch]["end"] = bib_line

    return boundaries


def get_section_for_line(line_idx, sections):
    best = None
    for sec_line, ch_num, sec_id, title in sections:
        if sec_line <= line_idx:
            best = (ch_num, sec_id, title)
        else:
            break
    return best


def get_chapter_for_line(line_idx, boundaries):
    for ch_num in sorted(boundaries.keys(), reverse=True):
        if line_idx >= boundaries[ch_num]["start"]:
            if line_idx <= boundaries[ch_num].get("end", float('inf')):
                return ch_num
    return None


def extract_context(lines, formula_line, window=5):
    context_parts = []
    for j in range(max(0, formula_line - window), formula_line):
        text = lines[j].strip()
        if text and not text.startswith('#') and not text.startswith('<!--') and not text.startswith('|'):
            context_parts.append(text)
    if not context_parts:
        for j in range(formula_line + 1, min(len(lines), formula_line + window + 1)):
            text = lines[j].strip()
            if text and not text.startswith('#') and not text.startswith('<!--') and not text.startswith('|'):
                context_parts.append(text)
                break
    desc = ' '.join(context_parts)
    if len(desc) > 150:
        desc = desc[:147] + '...'
    desc = desc.replace('|', '\\|')
    return desc if desc else '[NEEDS DESCRIPTION]'


def find_equation_tag(lines, formula_line, ch_num):
    tag_re = re.compile(r'\((\d+\.\d+(?:\.\d+)?(?:[a-z])?)\)')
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
    if ch_num not in CHAPTERS:
        return '?'
    ch_info = CHAPTERS[ch_num]
    ch_start = boundaries[ch_num]["start"]
    ch_end = boundaries[ch_num].get("end", len(lines) - 1)
    total_lines = max(ch_end - ch_start, 1)
    frac = (line_idx - ch_start) / total_lines
    page = ch_info["page_start"] + int(frac * (ch_info["page_end"] - ch_info["page_start"]))
    return page


def build_and_write(lines, decoded):
    sections = parse_sections(lines)
    boundaries = find_chapter_boundaries(lines, sections)

    formulas = []
    for i, line in enumerate(lines):
        if '<!-- formula-not-decoded -->' in line.strip():
            formulas.append(i)

    used_tags = set()
    ch_data = defaultdict(lambda: {"sections": OrderedDict(), "equations": []})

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

        if raw_tag and raw_tag not in used_tags:
            tag = raw_tag
            used_tags.add(tag)
            quality = "tagged"
        else:
            tag = None
            quality = "untagged_plausible"

        page = estimate_page(formula_line, lines, ch_num, boundaries)
        md_line = formula_line + 1  # 1-indexed

        # Check if we have a decoded LaTeX for this line
        latex = decoded.get(md_line, None)

        eq_entry = {
            "line": md_line,
            "tag": tag,
            "quality": quality,
            "description": context,
            "page": page,
            "section_id": sec_id,
            "section_title": sec_title,
            "latex": latex,
        }
        ch_data[ch_num]["equations"].append(eq_entry)

    # Write chapter files
    os.makedirs(OUT_DIR, exist_ok=True)
    file_stats = []
    total_decoded = 0
    total_undecoded = 0

    for ch_num in sorted(CHAPTERS.keys()):
        meta = CHAPTERS[ch_num]
        slug = meta["slug"]
        fname = f"ch{ch_num:02d}_{slug}.md"

        if ch_num in ch_data and ch_data[ch_num]["equations"]:
            eqs = ch_data[ch_num]["equations"]
        else:
            eqs = []

        tagged = sum(1 for e in eqs if e["quality"] == "tagged")
        untagged_p = sum(1 for e in eqs if e["quality"] == "untagged_plausible")
        n_decoded = sum(1 for e in eqs if e.get("latex"))
        n_undecoded = len(eqs) - n_decoded
        total_decoded += n_decoded
        total_undecoded += n_undecoded

        if not eqs:
            filepath = OUT_DIR / fname
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(f"# Chapter {ch_num}: {meta['title']}\n\n")
                f.write(f"**Lines**: N/A | **Pages**: {meta['page_start']}–{meta['page_end']} | ")
                f.write(f"**Equations**: 0 tagged, 0 untagged plausible, 0 untagged suspect | **Viz keys**: 0\n\n")
                f.write("No equations found in this chapter (primarily narrative/discussion).\n")
            file_stats.append((ch_num, fname, 0, 0, 0, 0, 0, 0))
            continue

        line_range = f"{eqs[0]['line']}–{eqs[-1]['line']}"
        page_range = f"{meta['page_start']}–{meta['page_end']}"

        out = []
        out.append(f"# Chapter {ch_num}: {meta['title']}\n")
        out.append(f"**Lines**: {line_range} | **Pages**: {page_range} | "
                   f"**Equations**: {tagged} tagged, {untagged_p} untagged plausible, "
                   f"0 untagged suspect | **Decoded**: {n_decoded}/{len(eqs)} | **Viz keys**: 0\n\n")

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

                if eq.get("latex"):
                    latex = eq["latex"]
                    # Ensure it's wrapped in $$ if not already
                    if not latex.startswith("$$"):
                        latex = f"$${latex}$$"
                    # Escape pipes in LaTeX for markdown tables
                    latex_escaped = latex.replace('|', '\\|')
                    eq_str = f"`{latex_escaped}`"
                else:
                    eq_str = f"`<!-- formula-not-decoded (line {eq['line']}) -->`"

                desc = eq["description"]
                quality = eq["quality"]
                page = eq["page"]
                out.append(f"| {eq_num} | {tag_str} | {eq_str} | {desc} | {quality} |  | {page} |")

            out.append("")

        filepath = OUT_DIR / fname
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(out))

        file_stats.append((ch_num, fname, tagged, untagged_p, 0, len(eqs), n_decoded, n_undecoded))
        print(f"  {fname}: {len(eqs)} eqs ({n_decoded} decoded, {n_undecoded} remaining)")

    # Write MASTER_INDEX
    write_master_index(file_stats, total_decoded, total_undecoded)
    return total_decoded, total_undecoded


def write_master_index(file_stats, total_decoded, total_undecoded):
    total_eqs = total_decoded + total_undecoded
    out = []
    out.append("# Equation Catalog: The Fiscal Theory of the Price Level (Cochrane 2023)")
    out.append("")
    out.append("**John H. Cochrane — Princeton University Press, 2023 — 25 Chapters**")
    out.append("")
    out.append("Auto-generated equation inventory with vision-decoded LaTeX formulas.")
    out.append("")
    out.append("## Summary Statistics")
    out.append("")
    out.append("| Metric | Count |")
    out.append("|--------|-------|")
    out.append(f"| Total equations extracted | {total_eqs} |")
    out.append(f"| Decoded (LaTeX available) | {total_decoded} |")
    out.append(f"| Not yet decoded | {total_undecoded} |")
    tagged = sum(s[2] for s in file_stats)
    untagged = sum(s[3] for s in file_stats)
    out.append(f"| Tagged (from text references) | {tagged} |")
    out.append(f"| Untagged plausible | {untagged} |")
    chs_with = sum(1 for s in file_stats if s[5] > 0)
    out.append(f"| Chapters covered | {len(CHAPTERS)} |")
    out.append(f"| Chapters with equations | {chs_with} |")
    out.append("")
    out.append("## Chapter Index")
    out.append("")
    out.append("| Ch | Title | Total | Decoded | Tagged | Untagged | File |")
    out.append("|----|-------|-------|---------|--------|----------|------|")

    for ch_num, fname, tagged, untagged_p, _, total, n_dec, n_undec in file_stats:
        title = CHAPTERS[ch_num]["title"]
        out.append(f"| {ch_num} | {title} | {total} | {n_dec} | {tagged} | {untagged_p} | [{fname}]({fname}) |")

    out.append("")
    out.append("## Part Structure")
    out.append("")

    for part in PARTS:
        part_total = sum(t for ch, _, _, _, _, t, _, _ in file_stats if ch in part["chapters"])
        part_decoded = sum(d for ch, _, _, _, _, _, d, _ in file_stats if ch in part["chapters"])
        ch_range = f"Chs. {part['chapters'][0]}–{part['chapters'][-1]}"
        out.append(f"- **Part {part['num']}: {part['title']}** ({ch_range}): {part_total} equations ({part_decoded} decoded)")

    out.append("")

    filepath = OUT_DIR / "00_MASTER_INDEX.md"
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(out))


def main():
    print("Loading decoded formulas...")
    decoded = load_decoded_formulas()
    print(f"  Total decoded: {len(decoded)}")

    print("\nReading markdown file...")
    with open(MD_FILE) as f:
        lines = f.readlines()
    print(f"  {len(lines)} lines")

    print("\nBuilding and writing chapter files...")
    total_dec, total_undec = build_and_write(lines, decoded)

    print(f"\nDone! {total_dec} decoded, {total_undec} remaining.")
    print(f"Output: {OUT_DIR}/")


if __name__ == "__main__":
    main()
