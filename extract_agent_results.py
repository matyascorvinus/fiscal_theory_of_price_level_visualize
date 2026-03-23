#!/usr/bin/env python3
"""
Extract decoded equation results from agent output JSONL files.
Converts agent JSON arrays into the line-number → LaTeX format
expected by collect_and_rebuild.py.
"""

import json
import re
import sys
from pathlib import Path
from collections import defaultdict

TASK_DIR = Path("/tmp/claude-1000/-home-dominus-Macroeconomy-EU-MasteryRecursiveEconomic/404e539e-b128-4a44-a812-5fc4f9bc0476/tasks")
RESULTS_DIR = Path(__file__).parent / "decode_results"
SCRIPT_DIR = Path(__file__).parent
MD_FILE = SCRIPT_DIR / "The Fiscal Theory of the Price Level -- John Howland Cochrane -- Princeton University Press, Princeton, 2023 -- Princeton University Press.md"

PAGE_OFFSET = 26


def load_md_lines():
    with open(MD_FILE) as f:
        return f.readlines()


def find_formula_lines(lines):
    """Return list of 1-indexed line numbers with formula-not-decoded."""
    result = []
    for i, line in enumerate(lines):
        if '<!-- formula-not-decoded -->' in line.strip():
            result.append(i + 1)  # 1-indexed
    return result


def estimate_page_for_line(line_1idx, lines, ch_boundaries):
    """Estimate the PDF page for a given 1-indexed line number."""
    from collections import OrderedDict
    CHAPTERS = OrderedDict([
        (1,  {"page_start": 5, "page_end": 20}),
        (2,  {"page_start": 21, "page_end": 51}),
        (3,  {"page_start": 52, "page_end": 80}),
        (4,  {"page_start": 81, "page_end": 115}),
        (5,  {"page_start": 116, "page_end": 186}),
        (6,  {"page_start": 187, "page_end": 210}),
        (7,  {"page_start": 211, "page_end": 234}),
        (8,  {"page_start": 237, "page_end": 256}),
        (9,  {"page_start": 257, "page_end": 283}),
        (10, {"page_start": 284, "page_end": 308}),
        (11, {"page_start": 311, "page_end": 319}),
        (13, {"page_start": 325, "page_end": 335}),
        (16, {"page_start": 357, "page_end": 390}),
        (17, {"page_start": 391, "page_end": 414}),
        (18, {"page_start": 415, "page_end": 426}),
        (19, {"page_start": 427, "page_end": 457}),
        (20, {"page_start": 458, "page_end": 477}),
        (22, {"page_start": 487, "page_end": 502}),
        (23, {"page_start": 505, "page_end": 511}),
        (24, {"page_start": 512, "page_end": 522}),
    ])

    line_0 = line_1idx - 1
    # Find which chapter this line belongs to
    ch_num = None
    for cn in sorted(ch_boundaries.keys(), reverse=True):
        if line_0 >= ch_boundaries[cn]:
            ch_num = cn
            break
    if ch_num is None or ch_num not in CHAPTERS:
        return None, None

    meta = CHAPTERS[ch_num]
    ch_start = ch_boundaries[ch_num]
    # Find next chapter start
    sorted_chs = sorted(ch_boundaries.keys())
    idx = sorted_chs.index(ch_num)
    ch_end = ch_boundaries[sorted_chs[idx + 1]] if idx + 1 < len(sorted_chs) else len(lines)
    total = max(ch_end - ch_start, 1)
    frac = (line_0 - ch_start) / total
    book_page = meta["page_start"] + int(frac * (meta["page_end"] - meta["page_start"]))
    pdf_page = book_page + PAGE_OFFSET
    return book_page, pdf_page


def extract_json_from_agent(filepath):
    """Extract all JSON arrays from agent JSONL output."""
    all_equations = []

    with open(filepath) as f:
        for raw_line in f:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError:
                continue

            if obj.get('type') != 'assistant':
                continue

            msg = obj.get('message', {})
            content = msg.get('content', '')

            # Handle both string and list content
            text_blocks = []
            if isinstance(content, str):
                text_blocks.append(content)
            elif isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get('type') == 'text':
                        text_blocks.append(block.get('text', ''))

            for text in text_blocks:
                # Find JSON arrays in markdown code blocks
                json_matches = re.findall(r'```json\s*\n(.*?)```', text, re.DOTALL)
                for jm in json_matches:
                    try:
                        arr = json.loads(jm)
                        if isinstance(arr, list) and len(arr) > 0:
                            all_equations.extend(arr)
                    except json.JSONDecodeError:
                        pass

                # Also try to find bare JSON arrays
                bare_matches = re.findall(r'(\[\s*\{[^`]*?\}\s*\])', text, re.DOTALL)
                for bm in bare_matches:
                    if '```' in bm:
                        continue  # already caught above
                    try:
                        arr = json.loads(bm)
                        if isinstance(arr, list) and len(arr) > 0:
                            # Only add if not duplicates
                            existing_keys = {(e.get('pdf_page'), e.get('tag'), e.get('latex', '')[:50]) for e in all_equations}
                            for eq in arr:
                                key = (eq.get('pdf_page'), eq.get('tag'), eq.get('latex', '')[:50])
                                if key not in existing_keys:
                                    all_equations.append(eq)
                                    existing_keys.add(key)
                    except json.JSONDecodeError:
                        pass

    return all_equations


def match_equations_to_lines(equations, formula_lines, md_lines, ch_boundaries):
    """Match decoded equations to their source markdown line numbers.

    Strategy:
    1. For each formula_line, estimate its PDF page
    2. For each decoded equation, find the formula_line on the matching page
    3. Use context/tag matching to disambiguate when multiple formulas share a page
    """
    # Group formula lines by estimated PDF page
    lines_by_page = defaultdict(list)
    for fl in formula_lines:
        book_p, pdf_p = estimate_page_for_line(fl, md_lines, ch_boundaries)
        if pdf_p:
            lines_by_page[pdf_p].append(fl)

    # Group equations by PDF page
    eqs_by_page = defaultdict(list)
    for eq in equations:
        pp = eq.get('pdf_page')
        if pp:
            eqs_by_page[pp].append(eq)

    results = {}  # line_number -> latex

    for pdf_page in sorted(set(list(lines_by_page.keys()) + list(eqs_by_page.keys()))):
        page_lines = lines_by_page.get(pdf_page, [])
        page_eqs = eqs_by_page.get(pdf_page, [])

        if not page_lines or not page_eqs:
            # Try neighboring pages (±1) for imprecise page estimates
            if not page_lines:
                for delta in [-1, 1]:
                    if lines_by_page.get(pdf_page + delta):
                        page_lines = lines_by_page[pdf_page + delta]
                        break
            if not page_lines or not page_eqs:
                continue

        # Simple case: same count, just zip in order
        if len(page_lines) == len(page_eqs):
            for fl, eq in zip(page_lines, page_eqs):
                latex = eq.get('latex', '')
                if latex:
                    results[fl] = latex
        else:
            # Match by position order (equations and lines should be in reading order)
            # Use min of both lengths
            for i, eq in enumerate(page_eqs):
                if i < len(page_lines):
                    latex = eq.get('latex', '')
                    if latex:
                        results[page_lines[i]] = latex
                # else: more equations than formula lines on this page
                # This can happen when page estimation is imprecise

    return results


def get_chapter_boundaries(lines):
    """Get approximate chapter start lines."""
    boundaries = {}
    sec_re = re.compile(r'^## (\d+)\.')
    ch_first = {}
    for i, line in enumerate(lines):
        m = sec_re.match(line.strip())
        if m:
            ch = int(m.group(1))
            if ch not in ch_first:
                ch_first[ch] = i
    return ch_first


def identify_agent_chapter(filepath):
    """Identify which chapter(s) an agent worked on from its prompt."""
    with open(filepath) as f:
        first_line = f.readline()
    try:
        obj = json.loads(first_line)
        msg = obj.get('message', {})
        content = msg.get('content', '')
        if isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get('type') == 'text':
                    content = block.get('text', '')
                    break
        m = re.search(r'Chapter (\d+)', content)
        if m:
            return int(m.group(1))
    except:
        pass
    return None


def main():
    RESULTS_DIR.mkdir(exist_ok=True)

    print("Loading markdown...")
    md_lines = load_md_lines()
    formula_lines = find_formula_lines(md_lines)
    ch_boundaries = get_chapter_boundaries(md_lines)
    print(f"  {len(formula_lines)} formula lines, {len(ch_boundaries)} chapters found")

    # Group formula lines by chapter
    formula_by_ch = defaultdict(list)
    for fl in formula_lines:
        line_0 = fl - 1
        ch = None
        for cn in sorted(ch_boundaries.keys(), reverse=True):
            if line_0 >= ch_boundaries[cn]:
                ch = cn
                break
        if ch is not None:
            formula_by_ch[ch].append(fl)

    # Process each agent output
    all_results_by_ch = defaultdict(dict)

    agent_files = sorted(TASK_DIR.glob("*.output"))
    print(f"\nProcessing {len(agent_files)} agent outputs...")

    for af in agent_files:
        if af.stat().st_size < 1000:
            continue

        ch_num = identify_agent_chapter(af)
        if ch_num is None:
            print(f"  {af.name}: could not identify chapter, skipping")
            continue

        equations = extract_json_from_agent(af)
        if not equations:
            print(f"  {af.name}: no equations found in output")
            continue

        print(f"  {af.name}: Ch {ch_num}, {len(equations)} equations extracted")

        # Match to formula lines for this chapter
        ch_formula_lines = formula_by_ch.get(ch_num, [])
        if not ch_formula_lines:
            print(f"    WARNING: no formula lines found for chapter {ch_num}")
            continue

        matched = match_equations_to_lines(equations, ch_formula_lines, md_lines, ch_boundaries)
        print(f"    Matched {len(matched)} to formula lines")

        # Merge into chapter results (don't overwrite existing)
        for line_num, latex in matched.items():
            if line_num not in all_results_by_ch[ch_num]:
                all_results_by_ch[ch_num][line_num] = latex

    # Write per-chapter results
    print("\nWriting results...")
    total_decoded = 0
    for ch_num in sorted(all_results_by_ch.keys()):
        results = all_results_by_ch[ch_num]
        if not results:
            continue

        # Merge with existing results
        out_path = RESULTS_DIR / f"ch{ch_num:02d}_results.json"
        existing = {}
        if out_path.exists():
            try:
                existing = json.load(open(out_path))
            except:
                pass

        merged = {**existing}
        for line_str, latex in results.items():
            key = str(line_str)
            if key not in merged:
                merged[key] = latex

        with open(out_path, 'w') as f:
            json.dump(merged, f, indent=2, ensure_ascii=False)

        ch_total = len(formula_by_ch.get(ch_num, []))
        print(f"  Ch {ch_num:2d}: {len(merged)} decoded / {ch_total} total → {out_path.name}")
        total_decoded += len(merged)

    print(f"\nTotal decoded: {total_decoded} / {len(formula_lines)}")
    print(f"Results in: {RESULTS_DIR}/")

    # Report missing chapters
    all_chs_with_formulas = sorted(formula_by_ch.keys())
    decoded_chs = set(all_results_by_ch.keys())
    missing = [ch for ch in all_chs_with_formulas if ch not in decoded_chs]
    if missing:
        print(f"\nChapters still needing decoding: {missing}")
        for ch in missing:
            print(f"  Ch {ch}: {len(formula_by_ch[ch])} formulas")


if __name__ == "__main__":
    main()
