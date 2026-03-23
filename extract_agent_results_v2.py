#!/usr/bin/env python3
"""
Extract decoded equation results from agent outputs + saved JSON files.
Uses ordered matching within chapters: equations in reading order match
formula-not-decoded placeholders in reading order.
"""

import json
import re
import sys
from pathlib import Path
from collections import defaultdict, OrderedDict

TASK_DIRS = [
    Path("/tmp/claude-1000/-home-dominus-Macroeconomy-EU-MasteryRecursiveEconomic/404e539e-b128-4a44-a812-5fc4f9bc0476/tasks"),
    Path("/tmp/claude-1000/-home-dominus-Macroeconomy-EU-MasteryRecursiveEconomic/b6dd1f83-fcdc-41d9-b563-dfb93739dc36/tasks"),
]
RESULTS_DIR = Path(__file__).parent / "decode_results"
SCRIPT_DIR = Path(__file__).parent
MD_FILE = SCRIPT_DIR / "The Fiscal Theory of the Price Level -- John Howland Cochrane -- Princeton University Press, Princeton, 2023 -- Princeton University Press.md"

PAGE_OFFSET = 26

# File-based results from agents that wrote to disk
EXTRA_FILES = {
    4: [Path("/home/dominus/Macroeconomy/research_docs/decoded_formulas/ftpl_ch4_equations.json")],
    6: [Path("/tmp/ftpl_img/decoded_formulas/ch6_ch7_equations.json")],
    7: [Path("/tmp/ftpl_img/decoded_formulas/ch6_ch7_equations.json")],
}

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


def load_md_lines():
    with open(MD_FILE) as f:
        return f.readlines()


def get_chapter_boundaries(lines):
    """Get 0-indexed line where each chapter starts (first section heading)."""
    boundaries = {}
    for i, line in enumerate(lines):
        m = re.match(r'^## (\d+)\.', line.strip())
        if m:
            ch = int(m.group(1))
            if ch not in boundaries:
                boundaries[ch] = i
    return boundaries


def get_formula_lines_by_chapter(lines, ch_boundaries):
    """Return {ch_num: [1-indexed line numbers]} for formula placeholders."""
    sorted_chs = sorted(ch_boundaries.items(), key=lambda x: x[1])
    result = defaultdict(list)
    for i, line in enumerate(lines):
        if '<!-- formula-not-decoded -->' not in line:
            continue
        line_1 = i + 1
        ch = None
        for cn, start in reversed(sorted_chs):
            if i >= start:
                ch = cn
                break
        if ch is not None:
            result[ch].append(line_1)
    return result


def extract_json_from_agent(filepath):
    """Extract all equation JSON arrays from agent JSONL output."""
    all_equations = []
    seen = set()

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

            text_blocks = []
            if isinstance(content, str):
                text_blocks.append(content)
            elif isinstance(content, list):
                for block in content:
                    if isinstance(block, dict) and block.get('type') == 'text':
                        text_blocks.append(block.get('text', ''))
                    # Also check Write tool inputs for JSON content
                    if isinstance(block, dict) and block.get('type') == 'tool_use' and block.get('name') == 'Write':
                        fc = block.get('input', {}).get('content', '')
                        if fc.strip().startswith('['):
                            text_blocks.append(f"```json\n{fc}\n```")

            for text in text_blocks:
                # Find JSON arrays in code blocks
                for jm in re.findall(r'```(?:json)?\s*\n(.*?)```', text, re.DOTALL):
                    try:
                        arr = json.loads(jm)
                        if isinstance(arr, list):
                            for eq in arr:
                                key = (eq.get('pdf_page'), eq.get('tag'), eq.get('latex', '')[:60])
                                if key not in seen:
                                    all_equations.append(eq)
                                    seen.add(key)
                    except json.JSONDecodeError:
                        pass

    return all_equations


def load_file_results(filepath, chapter_filter=None):
    """Load equations from a saved JSON file."""
    try:
        with open(filepath) as f:
            data = json.load(f)
        if isinstance(data, list):
            if chapter_filter is not None:
                return [eq for eq in data if infer_chapter(eq) == chapter_filter]
            return data
    except Exception as e:
        print(f"  Error loading {filepath}: {e}")
    return []


def infer_chapter(eq):
    """Infer chapter number from an equation's section field."""
    sec = eq.get('section', '')
    m = re.match(r'(\d+)\.', sec)
    if m:
        return int(m.group(1))
    return None


def identify_agent_chapter(filepath):
    """Identify which chapter an agent worked on from its prompt."""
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


def get_agent_page_range(filepath):
    """Get the PDF page range an agent was assigned."""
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
        m = re.search(r'PDF pages (\d+)-(\d+)', content)
        if m:
            return int(m.group(1)), int(m.group(2))
    except:
        pass
    return None, None


def match_by_page_order(equations, formula_lines, lines, ch_boundaries, ch_num):
    """Match equations to formula lines using PDF page + order within page.

    For each formula line, estimate its book page. Group both equations
    and formula lines by book page, then match in order within each page.
    """
    if not equations or not formula_lines:
        return {}

    meta = CHAPTERS.get(ch_num)
    if not meta:
        return {}

    ch_start = ch_boundaries.get(ch_num, 0)
    sorted_chs = sorted(ch_boundaries.keys())
    idx = sorted_chs.index(ch_num) if ch_num in sorted_chs else -1
    ch_end = ch_boundaries[sorted_chs[idx + 1]] if idx >= 0 and idx + 1 < len(sorted_chs) else len(lines)
    total = max(ch_end - ch_start, 1)

    def line_to_book_page(fl):
        frac = (fl - 1 - ch_start) / total
        return meta["page_start"] + int(frac * (meta["page_end"] - meta["page_start"]))

    # Group formula lines by book page
    fl_by_page = defaultdict(list)
    for fl in formula_lines:
        bp = line_to_book_page(fl)
        fl_by_page[bp].append(fl)

    # Group equations by book page
    eq_by_page = defaultdict(list)
    for eq in equations:
        bp = eq.get('book_page') or (eq.get('pdf_page', 0) - PAGE_OFFSET)
        eq_by_page[bp].append(eq)

    results = {}

    # For each page, match in order
    all_pages = sorted(set(list(fl_by_page.keys()) + list(eq_by_page.keys())))

    # Build a mapping: for each formula line, find its best matching equation
    # Strategy: iterate through pages, consume equations and formula lines together
    unmatched_eqs = []
    unmatched_fls = []

    for page in all_pages:
        page_fls = fl_by_page.get(page, [])
        page_eqs = eq_by_page.get(page, [])

        if not page_fls and page_eqs:
            # Try adjacent pages
            for delta in [-1, 1, -2, 2]:
                adj = page + delta
                if adj in fl_by_page and fl_by_page[adj]:
                    # Steal unmatched formula lines from adjacent page
                    # Only if adjacent page has more formula lines than equations
                    adj_eqs = eq_by_page.get(adj, [])
                    if len(fl_by_page[adj]) > len(adj_eqs):
                        excess = len(fl_by_page[adj]) - len(adj_eqs)
                        page_fls = fl_by_page[adj][-min(excess, len(page_eqs)):]
                        break
            if not page_fls:
                unmatched_eqs.extend(page_eqs)
                continue

        if not page_eqs and page_fls:
            unmatched_fls.extend(page_fls)
            continue

        # Match in order
        for i, eq in enumerate(page_eqs):
            if i < len(page_fls):
                latex = eq.get('latex', '')
                if latex:
                    results[page_fls[i]] = latex
            else:
                unmatched_eqs.append(eq)

        if len(page_fls) > len(page_eqs):
            unmatched_fls.extend(page_fls[len(page_eqs):])

    # Try to match remaining by order
    for i, eq in enumerate(unmatched_eqs):
        if i < len(unmatched_fls):
            latex = eq.get('latex', '')
            if latex:
                results[unmatched_fls[i]] = latex

    return results


def match_sequential(equations, formula_lines):
    """Simple sequential matching: equations in order match formula lines in order.

    Best used when we're confident both lists cover the same range.
    """
    results = {}
    for i, eq in enumerate(equations):
        if i < len(formula_lines):
            latex = eq.get('latex', '')
            if latex:
                results[formula_lines[i]] = latex
    return results


def match_hybrid(equations, formula_lines, lines, ch_boundaries, ch_num):
    """Try page-based matching first, fall back to sequential for unmatched."""
    page_results = match_by_page_order(equations, formula_lines, lines, ch_boundaries, ch_num)

    # Check coverage
    coverage = len(page_results) / max(len(formula_lines), 1)

    if coverage >= 0.7:
        return page_results

    # If page matching got poor results, try sequential
    seq_results = match_sequential(equations, formula_lines)

    # Use whichever got more matches
    if len(seq_results) > len(page_results):
        return seq_results
    return page_results


def main():
    RESULTS_DIR.mkdir(exist_ok=True)

    print("Loading markdown...")
    md_lines = load_md_lines()
    ch_boundaries = get_chapter_boundaries(md_lines)
    formula_by_ch = get_formula_lines_by_chapter(md_lines, ch_boundaries)
    total_formulas = sum(len(v) for v in formula_by_ch.values())
    print(f"  {total_formulas} formula lines across {len(formula_by_ch)} chapters")

    all_results = defaultdict(dict)  # ch -> {line -> latex}

    # 1. Process agent JSONL outputs
    print("\n--- Agent JSONL outputs ---")
    agent_files = []
    for td in TASK_DIRS:
        if td.exists():
            agent_files.extend(sorted(td.glob("*.output")))

    # Group agents by chapter, keeping page ranges for ordering
    agents_by_ch = defaultdict(list)
    for af in agent_files:
        if af.stat().st_size < 1000:
            continue
        ch_num = identify_agent_chapter(af)
        if ch_num is None:
            continue
        page_start, page_end = get_agent_page_range(af)
        agents_by_ch[ch_num].append((af, page_start, page_end))

    for ch_num in sorted(agents_by_ch.keys()):
        agents = agents_by_ch[ch_num]
        # Sort by page range start
        agents.sort(key=lambda x: x[1] or 0)

        # Collect all equations from all agents for this chapter, in page order
        all_eqs = []
        for af, ps, pe in agents:
            eqs = extract_json_from_agent(af)
            if eqs:
                # Sort by pdf_page
                eqs.sort(key=lambda e: (e.get('pdf_page', 0), e.get('tag', '') or 'zzz'))
                all_eqs.extend(eqs)
                print(f"  {af.name}: Ch {ch_num} pages {ps}-{pe}, {len(eqs)} eqs")

        if not all_eqs:
            continue

        # Deduplicate by (pdf_page, latex)
        seen = set()
        deduped = []
        for eq in all_eqs:
            key = (eq.get('pdf_page'), eq.get('latex', '')[:80])
            if key not in seen:
                deduped.append(eq)
                seen.add(key)
        all_eqs = deduped

        # Sort all equations by pdf_page
        all_eqs.sort(key=lambda e: e.get('pdf_page', 0))

        ch_fls = formula_by_ch.get(ch_num, [])
        matched = match_hybrid(all_eqs, ch_fls, md_lines, ch_boundaries, ch_num)
        print(f"  Ch {ch_num}: {len(all_eqs)} total eqs → {len(matched)} matched / {len(ch_fls)} formula lines")

        for fl, latex in matched.items():
            all_results[ch_num][fl] = latex

    # 2. Process file-based results
    print("\n--- File-based results ---")
    for ch_num, files in EXTRA_FILES.items():
        for fpath in files:
            if not fpath.exists():
                print(f"  {fpath}: not found")
                continue
            eqs = load_file_results(fpath, chapter_filter=ch_num)
            if not eqs:
                # Try without filter
                eqs = load_file_results(fpath)
                eqs = [e for e in eqs if infer_chapter(e) == ch_num]
            if not eqs:
                print(f"  {fpath}: no ch {ch_num} equations")
                continue

            eqs.sort(key=lambda e: e.get('pdf_page', 0))
            ch_fls = formula_by_ch.get(ch_num, [])

            # Only match formula lines not already matched
            unmatched_fls = [fl for fl in ch_fls if fl not in all_results.get(ch_num, {})]
            matched = match_hybrid(eqs, unmatched_fls, md_lines, ch_boundaries, ch_num)
            print(f"  {fpath.name} → Ch {ch_num}: {len(eqs)} eqs, {len(matched)} new matches")

            for fl, latex in matched.items():
                if fl not in all_results[ch_num]:
                    all_results[ch_num][fl] = latex

    # 3. Write per-chapter results
    print("\n--- Writing results ---")
    total_decoded = 0
    for ch_num in sorted(set(all_results.keys()) | set(formula_by_ch.keys())):
        results = all_results.get(ch_num, {})
        ch_fls = formula_by_ch.get(ch_num, [])

        # Merge with existing results file
        out_path = RESULTS_DIR / f"ch{ch_num:02d}_results.json"
        existing = {}
        if out_path.exists():
            try:
                with open(out_path) as f:
                    existing = json.load(f)
            except:
                pass

        merged = {}
        for k, v in existing.items():
            merged[str(k)] = v
        for k, v in results.items():
            merged[str(k)] = v

        if merged:
            with open(out_path, 'w') as f:
                json.dump(merged, f, indent=2, ensure_ascii=False)

        n_dec = len(merged)
        n_total = len(ch_fls)
        total_decoded += n_dec
        status = "✓" if n_dec >= n_total else f"{n_dec}/{n_total}"
        if n_total > 0:
            print(f"  Ch {ch_num:2d}: {status} ({n_dec} decoded, {n_total} total)")

    print(f"\nTotal: {total_decoded} / {total_formulas} decoded")

    # Report what's missing
    print("\n--- Chapters needing work ---")
    for ch_num in sorted(formula_by_ch.keys()):
        n_total = len(formula_by_ch[ch_num])
        n_dec = len(all_results.get(ch_num, {}))
        out_path = RESULTS_DIR / f"ch{ch_num:02d}_results.json"
        if out_path.exists():
            try:
                with open(out_path) as f:
                    n_dec = max(n_dec, len(json.load(f)))
            except:
                pass
        if n_dec < n_total:
            print(f"  Ch {ch_num:2d}: {n_dec}/{n_total} ({n_total - n_dec} remaining)")


if __name__ == "__main__":
    main()
