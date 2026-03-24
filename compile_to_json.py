#!/usr/bin/env python3
"""Compile chapter markdown equation tables into src/data/equations.json for the Vue app."""

import json
import re
import os

EQUATIONS_DIR = os.path.join(os.path.dirname(__file__), "equations")
OUTPUT = os.path.join(os.path.dirname(__file__), "app", "src", "data", "equations.json")

CHAPTERS = {
    0: "Introduction", 1: "A Two-Period Model", 2: "An Intertemporal Model",
    3: "A Bit of Generality", 4: "Debt, Deficits, Discount Rates, and Inflation",
    5: "Fiscal Theory in Sticky Price Models", 6: "Fiscal Constraints",
    7: "Long-Term Debt Dynamics", 8: "Assets and Choices", 9: "Better Rules",
    10: "Balance Sheets and Pots of Assets", 11: "Monetary Policies",
    12: "Interest Rate Targets", 13: "Monetary Institutions",
    14: "Stories and Histories", 15: "Esthetics and Philosophy",
    16: "The New-Keynesian Model", 17: "Keynesian Models with Sticky Prices",
    18: "History and Implications", 19: "Monetarism", 20: "The Zero Bound",
    21: "The COVID-19 Inflation", 22: "Observational Equivalence",
    23: "Past and Present", 24: "Tests, Models, and Applications", 25: "The Future",
}

FILES = {
    0: "ch00_introduction.md", 1: "ch01_two_period_model.md",
    2: "ch02_intertemporal_model.md", 3: "ch03_generality.md",
    4: "ch04_debt_deficits.md", 5: "ch05_sticky_price.md",
    6: "ch06_fiscal_constraints.md", 7: "ch07_long_term_debt.md",
    8: "ch08_assets_choices.md", 9: "ch09_better_rules.md",
    10: "ch10_balance_sheets.md", 11: "ch11_monetary_policies.md",
    12: "ch12_interest_rate_targets.md", 13: "ch13_monetary_institutions.md",
    14: "ch14_stories_histories.md", 15: "ch15_esthetics_philosophy.md",
    16: "ch16_new_keynesian.md", 17: "ch17_keynesian_sticky.md",
    18: "ch18_history_implications.md", 19: "ch19_monetarism.md",
    20: "ch20_zero_bound.md", 21: "ch21_covid_inflation.md",
    22: "ch22_observational_equivalence.md", 23: "ch23_past_present.md",
    24: "ch24_tests_models.md", 25: "ch25_future.md",
}

def parse_chapter_md(filepath, ch_num):
    equations = []
    current_section = ""
    with open(filepath, "r") as f:
        for line in f:
            line = line.rstrip()
            # Detect section headers
            m = re.match(r"^## Section (.+)$", line)
            if m:
                current_section = m.group(1)
                continue
            # Detect table rows (skip header/separator)
            if not line.startswith("|") or line.startswith("|---") or line.startswith("| #"):
                continue
            cells = [c.strip() for c in line.split("|")]
            # cells[0] is empty (before first |), cells[-1] is empty (after last |)
            if len(cells) < 8:
                continue
            num_str = cells[1]
            tag = cells[2]
            latex_raw = cells[3]
            description = cells[4]
            quality = cells[5]
            page_str = cells[7] if len(cells) > 7 else ""

            # Skip non-decoded
            if "formula-not-decoded" in latex_raw:
                continue

            # Clean latex: remove surrounding backticks and $$
            latex = latex_raw.strip("`").strip()
            if latex.startswith("$$"):
                latex = latex[2:]
            if latex.endswith("$$"):
                latex = latex[:-2]
            latex = latex.strip()
            # Unescape pipes
            latex = latex.replace("\\|", "|")

            tag_clean = tag if tag != "—" else ""

            try:
                page = int(page_str)
            except (ValueError, TypeError):
                page = 0

            equations.append({
                "chapter": ch_num,
                "section": current_section,
                "tag": tag_clean,
                "latex": latex,
                "description": description.replace("\\|", "|"),
                "quality": quality,
                "page": page,
            })
    return equations

def main():
    all_equations = {}
    total = 0
    tagged = 0
    for ch_num in sorted(CHAPTERS.keys()):
        fname = FILES.get(ch_num)
        if not fname:
            continue
        fpath = os.path.join(EQUATIONS_DIR, fname)
        if not os.path.exists(fpath):
            all_equations[str(ch_num)] = []
            continue
        eqs = parse_chapter_md(fpath, ch_num)
        all_equations[str(ch_num)] = eqs
        total += len(eqs)
        tagged += sum(1 for e in eqs if e["tag"])
        print(f"  Ch {ch_num:2d}: {len(eqs):3d} equations ({sum(1 for e in eqs if e['tag'])} tagged)")

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "w") as f:
        json.dump({
            "meta": {"total": total, "tagged": tagged, "chapters": len(CHAPTERS)},
            "chapters": all_equations,
        }, f, indent=2)
    print(f"\nWrote {OUTPUT}: {total} equations ({tagged} tagged)")

if __name__ == "__main__":
    main()
