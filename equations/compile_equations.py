#!/usr/bin/env python3
"""
Compile decoded equations from JSON files into chapter markdown files.

Usage:
    python compile_equations.py --input-dir /tmp/ftpl_decoded --output-dir equations/

Each JSON input file should contain an array of equation objects:
[
  {
    "pdf_page": 31,
    "book_page": 5,
    "chapter": 1,        # optional if processing single-chapter files
    "tag": "1.1",         # equation number or "" for untagged
    "latex": "$$\\frac{B_0}{P_1} = s_1$$",
    "section": "1.1 The Last Day",
    "description": "One-period government budget constraint"
  },
  ...
]
"""

import json
import os
import sys
import re
from collections import defaultdict
from pathlib import Path

# Chapter metadata: (title, book_page_start, book_page_end)
CHAPTERS = {
    0:  ("Introduction", 3, 4),
    1:  ("A Two-Period Model", 5, 20),
    2:  ("An Intertemporal Model", 21, 51),
    3:  ("A Bit of Generality", 52, 80),
    4:  ("Debt, Deficits, Discount Rates, and Inflation", 81, 115),
    5:  ("Fiscal Theory in Sticky Price Models", 116, 186),
    6:  ("Fiscal Constraints", 187, 210),
    7:  ("Long-Term Debt Dynamics", 211, 234),
    8:  ("Assets and Choices", 237, 256),
    9:  ("Better Rules", 257, 283),
    10: ("Balance Sheets and Pots of Assets", 284, 308),
    11: ("Monetary Policies", 311, 319),
    12: ("Interest Rate Targets", 320, 324),
    13: ("Monetary Institutions", 325, 335),
    14: ("Stories and Histories", 336, 350),
    15: ("Esthetics and Philosophy", 351, 354),
    16: ("The New-Keynesian Model", 357, 390),
    17: ("Keynesian Models with Sticky Prices", 391, 414),
    18: ("History and Implications", 415, 426),
    19: ("Monetarism", 427, 457),
    20: ("The Zero Bound", 458, 477),
    21: ("The COVID-19 Inflation", 478, 486),
    22: ("Observational Equivalence", 487, 502),
    23: ("Past and Present", 505, 511),
    24: ("Tests, Models, and Applications", 512, 522),
    25: ("The Future", 523, 526),
}

CHAPTER_FILES = {
    0:  "ch00_introduction.md",
    1:  "ch01_two_period_model.md",
    2:  "ch02_intertemporal_model.md",
    3:  "ch03_generality.md",
    4:  "ch04_debt_deficits.md",
    5:  "ch05_sticky_price.md",
    6:  "ch06_fiscal_constraints.md",
    7:  "ch07_long_term_debt.md",
    8:  "ch08_assets_choices.md",
    9:  "ch09_better_rules.md",
    10: "ch10_balance_sheets.md",
    11: "ch11_monetary_policies.md",
    12: "ch12_interest_rate_targets.md",
    13: "ch13_monetary_institutions.md",
    14: "ch14_stories_histories.md",
    15: "ch15_esthetics_philosophy.md",
    16: "ch16_new_keynesian.md",
    17: "ch17_keynesian_sticky.md",
    18: "ch18_history_implications.md",
    19: "ch19_monetarism.md",
    20: "ch20_zero_bound.md",
    21: "ch21_covid_inflation.md",
    22: "ch22_observational_equivalence.md",
    23: "ch23_past_present.md",
    24: "ch24_tests_models.md",
    25: "ch25_future.md",
}

PARTS = [
    ("Part I: The Fiscal Theory", [0, 1, 2, 3, 4, 5, 6, 7]),
    ("Part II: Assets, Rules, and Institutions", [8, 9, 10]),
    ("Part III: Monetary Doctrines, Institutions, and Some Histories", [11, 12, 13, 14, 15]),
    ("Part IV: Money, Interest Rates, and Regimes", [16, 17, 18, 19, 20, 21, 22]),
    ("Part V: Past, Present, and Future", [23, 24, 25]),
]


def escape_pipe(s):
    """Escape pipe characters in table cells."""
    return s.replace("|", "\\|").replace("\n", " ")


def truncate(s, max_len=120):
    """Truncate description to fit table."""
    s = s.strip().replace("\n", " ")
    if len(s) > max_len:
        return s[:max_len-3] + "..."
    return s


def build_chapter_md(ch_num, equations):
    """Build chapter markdown file from decoded equations."""
    title, pg_start, pg_end = CHAPTERS[ch_num]

    # Group equations by section
    sections = defaultdict(list)
    for eq in sorted(equations, key=lambda e: (e.get("book_page", 0), e.get("_order", 0))):
        sec = eq.get("section", "Unsorted")
        sections[sec].append(eq)

    # Count tagged vs untagged
    tagged = sum(1 for eq in equations if eq.get("tag"))
    untagged = len(equations) - tagged

    lines = []
    lines.append(f"# Chapter {ch_num}: {title}")
    lines.append("")
    lines.append(f"**Pages**: {pg_start}–{pg_end} | **Equations**: {tagged} tagged, {untagged} untagged | **Decoded**: {len(equations)}")
    lines.append("")

    eq_num = 0
    for sec_name, sec_eqs in sections.items():
        lines.append("")
        lines.append(f"## Section {sec_name}")
        lines.append("")
        lines.append("| # | Tag | Equation | Description | Quality | Viz | Page |")
        lines.append("|---|-----|----------|-------------|---------|-----|------|")

        for eq in sec_eqs:
            eq_num += 1
            tag = eq.get("tag", "")
            if not tag:
                tag = "—"

            latex = eq.get("latex", "")
            # Ensure LaTeX is wrapped in backtick-$$
            if latex and not latex.startswith("`"):
                latex = f"`{latex}`"
            latex = escape_pipe(latex)

            desc = truncate(eq.get("description", ""))
            desc = escape_pipe(desc)

            quality = "tagged" if eq.get("tag") else "untagged_plausible"
            page = eq.get("book_page", "")

            lines.append(f"| {eq_num} | {tag} | {latex} | {desc} | {quality} |  | {page} |")

        lines.append("")

    return "\n".join(lines) + "\n"


def build_master_index(chapter_stats, output_dir):
    """Build 00_MASTER_INDEX.md from chapter statistics."""
    total_eqs = sum(s["total"] for s in chapter_stats.values())
    total_tagged = sum(s["tagged"] for s in chapter_stats.values())
    total_untagged = sum(s["untagged"] for s in chapter_stats.values())
    chs_with_eqs = sum(1 for s in chapter_stats.values() if s["total"] > 0)

    lines = []
    lines.append("# Equation Catalog: The Fiscal Theory of the Price Level (Cochrane 2023)")
    lines.append("")
    lines.append("**John H. Cochrane — Princeton University Press, 2023 — 25 Chapters**")
    lines.append("")
    lines.append("Equation inventory decoded via page-image vision (SKILL.md Section 8).")
    lines.append("")
    lines.append("## Summary Statistics")
    lines.append("")
    lines.append("| Metric | Count |")
    lines.append("|--------|-------|")
    lines.append(f"| Total equations decoded | {total_eqs} |")
    lines.append(f"| Tagged (numbered in book) | {total_tagged} |")
    lines.append(f"| Untagged (display equations) | {total_untagged} |")
    lines.append(f"| Chapters covered | {len(chapter_stats)} |")
    lines.append(f"| Chapters with equations | {chs_with_eqs} |")
    lines.append("")
    lines.append("## Chapter Index")
    lines.append("")
    lines.append("| Ch | Title | Tagged | Untagged | Total | File |")
    lines.append("|----|-------|--------|----------|-------|------|")

    for ch_num in sorted(chapter_stats.keys()):
        s = chapter_stats[ch_num]
        title = CHAPTERS[ch_num][0]
        fname = CHAPTER_FILES[ch_num]
        lines.append(f"| {ch_num} | {title} | {s['tagged']} | {s['untagged']} | {s['total']} | [{fname}]({fname}) |")

    lines.append("")
    lines.append("## Part Structure")
    lines.append("")

    for part_name, ch_list in PARTS:
        part_total = sum(chapter_stats.get(c, {}).get("total", 0) for c in ch_list)
        ch_range = f"Chs. {ch_list[0]}–{ch_list[-1]}"
        lines.append(f"- **{part_name}** ({ch_range}): {part_total} equations")

    lines.append("")
    return "\n".join(lines) + "\n"


def load_json_files(input_dir):
    """Load all JSON files from input directory and merge equations."""
    all_equations = []
    for f in sorted(Path(input_dir).glob("*.json")):
        with open(f) as fh:
            data = json.load(fh)
            if isinstance(data, list):
                all_equations.extend(data)
            elif isinstance(data, dict) and "equations" in data:
                all_equations.extend(data["equations"])
    return all_equations


def assign_chapters(equations):
    """Assign chapter numbers based on book_page if not present."""
    for eq in equations:
        if "chapter" not in eq or not eq["chapter"]:
            bp = eq.get("book_page", 0)
            for ch_num, (_, start, end) in CHAPTERS.items():
                if start <= bp <= end:
                    eq["chapter"] = ch_num
                    break
    return equations


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-dir", required=True, help="Directory with JSON equation files")
    parser.add_argument("--output-dir", required=True, help="Output directory for chapter .md files")
    args = parser.parse_args()

    # Load all equations
    equations = load_json_files(args.input_dir)
    print(f"Loaded {len(equations)} equations from JSON files")

    # Assign chapters
    equations = assign_chapters(equations)

    # Group by chapter
    by_chapter = defaultdict(list)
    for i, eq in enumerate(equations):
        eq["_order"] = i
        ch = eq.get("chapter", -1)
        by_chapter[ch].append(eq)

    # Build chapter files and collect stats
    chapter_stats = {}
    os.makedirs(args.output_dir, exist_ok=True)

    for ch_num in sorted(CHAPTERS.keys()):
        eqs = by_chapter.get(ch_num, [])
        tagged = sum(1 for e in eqs if e.get("tag"))
        chapter_stats[ch_num] = {
            "tagged": tagged,
            "untagged": len(eqs) - tagged,
            "total": len(eqs),
        }

        md = build_chapter_md(ch_num, eqs)
        out_path = os.path.join(args.output_dir, CHAPTER_FILES[ch_num])
        with open(out_path, "w") as f:
            f.write(md)
        print(f"  Ch {ch_num:2d}: {len(eqs):3d} equations → {CHAPTER_FILES[ch_num]}")

    # Build master index
    index_md = build_master_index(chapter_stats, args.output_dir)
    index_path = os.path.join(args.output_dir, "00_MASTER_INDEX.md")
    with open(index_path, "w") as f:
        f.write(index_md)
    print(f"\nMaster index → 00_MASTER_INDEX.md")
    print(f"Total: {sum(s['total'] for s in chapter_stats.values())} equations across {len(chapter_stats)} chapters")


if __name__ == "__main__":
    main()
