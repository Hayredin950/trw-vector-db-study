#!/usr/bin/env python3
"""Assemble the full draft from the canonical chapter files.

The chapter files in ``docs/report/0*.md`` are the single source of truth; this script only
concatenates them, generates the table of contents and the lists of figures and tables,
and renumbers citations in order of first citation (D-011). The generated file
``docs/report/full-draft.md`` must never be edited by hand: edit the chapter and re-run:

    python scripts/build_draft.py

What is stripped from the assembled text is drafting scaffolding, not report content:
the ``> **Status:** ...`` blockquote at the top of each chapter, trailing
``## Writing notes`` sections, and the ``Owner: ... Reviewer: ...`` line that opens an
appendix.

Citation numbers in the chapter files are the stable IDs of ``sources/references.md``.
In the assembled draft the IEEE number of each source is its position in order of first
citation; the reference list is printed in that order. The script fails if a citation
does not resolve to a reference or if a reference is never cited.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT = ROOT / "docs/report"
REFERENCES = ROOT / "sources/references.md"
OUTPUT = REPORT / "full-draft.md"

CHAPTERS = [
    "00-front-matter.md",
    "01-introduction.md",
    "02-background.md",
    "03-database-technologies.md",
    "04-algorithms.md",
    "05-methodology.md",
    "06-results.md",
    "07-discussion.md",
    "08-conclusion.md",
    "09-appendices.md",
]

# A citation in the prose is [n] or a range [a]–[b] (en dash or hyphen). Ranges are
# written that way only for reference numbers; code literals such as indexes[0] sit
# inside backticks and are masked before matching.
CITATION = re.compile(r"\[(\d+)\](?:(\s*[–-]\s*)\[(\d+)\])?")
CODE_SPAN = re.compile(r"`[^`\n]*`")


def strip_scaffolding(text: str, *, is_appendix: bool = False) -> str:
    """Drop status blockquote, trailing writing-notes section and appendix owner line."""
    lines = text.splitlines()
    # Remove a blockquote immediately after the first H1.
    out: list[str] = []
    seen_h1 = False
    skipping = False
    for line in lines:
        if not seen_h1:
            out.append(line)
            if line.startswith("# "):
                seen_h1 = True
            continue
        if skipping:
            if line.startswith(">"):
                continue
            skipping = False
        if line.startswith(">"):
            skipping = True
            continue
        out.append(line)
    text = "\n".join(out)

    # Remove a trailing "## Writing notes" section.
    text = re.sub(r"\n## Writing notes\n.*\Z", "\n", text, flags=re.S)

    if is_appendix:
        # "Owner: X. Worker: Y. Reviewer: Z. " opens each appendix; the prose after it stays.
        text = re.sub(
            r"^Owner:[^\n]*?Reviewer:[^.\n]*\.\s*",
            "",
            text,
            flags=re.M,
        )
        # Appendix F is optional and omitted (BM-07); never export its placeholder note.
        text = re.sub(r"\n## Appendix F\b.*\Z", "\n", text, flags=re.S)
    return text.strip() + "\n"


def parse_front_matter(text: str) -> dict[str, str]:
    """Split the front-matter file into its numbered sections."""
    sections: dict[str, str] = {}
    current = None
    for line in text.splitlines():
        match = re.match(r"^## (\d+)\.\s", line)
        if match:
            current = match.group(1)
            sections[current] = line
        elif current is not None:
            sections[current] += "\n" + line
    return sections


def load_references() -> dict[int, str]:
    refs: dict[int, str] = {}
    for line in REFERENCES.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\[(\d+)\]\s+(.*)$", line)
        if match:
            refs[int(match.group(1))] = match.group(2).strip()
    return refs


def citations_in(text: str) -> list[int]:
    """Return cited reference numbers in order of appearance, ranges expanded."""
    masked = CODE_SPAN.sub(lambda m: " " * len(m.group(0)), text)
    found: list[int] = []
    for match in CITATION.finditer(masked):
        first = int(match.group(1))
        if match.group(3) is not None:
            last = int(match.group(3))
            lo, hi = sorted((first, last))
            found.extend(range(lo, hi + 1))
        else:
            found.append(first)
    return found


def renumber(text: str, mapping: dict[int, int]) -> str:
    """Rewrite citations to their IEEE numbers, keeping code spans untouched."""

    def repl(match: re.Match[str]) -> str:
        if match.group(3) is None:
            return f"[{mapping[int(match.group(1))]}]"
        first = int(match.group(1))
        last = int(match.group(3))
        lo, hi = sorted((first, last))
        numbers = sorted({mapping[n] for n in range(lo, hi + 1)})
        # Collapse runs of three or more consecutive numbers into an en-dash range.
        parts: list[str] = []
        run = [numbers[0]]
        for number in numbers[1:]:
            if number == run[-1] + 1:
                run.append(number)
            else:
                parts.append(format_run(run))
                run = [number]
        parts.append(format_run(run))
        return ", ".join(parts)

    chunks: list[str] = []
    last = 0
    for span in CODE_SPAN.finditer(text):
        chunks.append(CITATION.sub(repl, text[last : span.start()]))
        chunks.append(span.group(0))
        last = span.end()
    chunks.append(CITATION.sub(repl, text[last:]))
    return "".join(chunks)


def format_run(run: list[int]) -> str:
    if len(run) >= 3:
        return f"[{run[0]}]–[{run[-1]}]"
    return ", ".join(f"[{number}]" for number in run)


def slug(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[`*_]", "", text)
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"\s+", "-", text.strip())
    return text


def build_toc(body: str) -> str:
    lines = ["## 4. Table of contents", ""]
    in_fence = False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^(#{1,3}) (.+)$", line)
        if not match:
            continue
        heading = match.group(2).strip()
        level = len(match.group(1)) - 1
        indent = "  " * level
        lines.append(f"{indent}- [{heading}](#{slug(heading)})")
    lines.append("- [References](#references)")
    lines.append("")
    return "\n".join(lines)


def build_figure_table_lists(chapters: list[tuple[str, str]]) -> str:
    captions: list[str] = []
    for _name, text in chapters:
        for block in text.split("\n\n"):
            stripped = block.strip()
            if re.match(r"^\*\*(?:Table|Fig\.) [0-9A-Z]", stripped):
                captions.append(" ".join(stripped.split()))
    figures = [c for c in captions if c.startswith("**Fig. ")]
    tables = [c for c in captions if c.startswith("**Table ")]
    lines = ["## 5. List of figures and tables", ""]
    lines.append("### Figures")
    lines.append("")
    lines.extend(f"- {caption}" for caption in figures)
    lines.append("")
    lines.append("### Tables")
    lines.append("")
    lines.extend(f"- {caption}" for caption in tables)
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    refs = load_references()
    if not refs:
        print("error: no references parsed", file=sys.stderr)
        return 1

    chapters: list[tuple[str, str]] = []
    for name in CHAPTERS:
        text = (REPORT / name).read_text(encoding="utf-8")
        text = strip_scaffolding(text, is_appendix=name.startswith("09-"))
        chapters.append((name, text))

    front = parse_front_matter(chapters[0][1])
    for key in ("1", "2", "3", "6"):
        if key not in front:
            print(f"error: front matter section {key} missing", file=sys.stderr)
            return 1

    body_chapters = chapters[1:]

    # Order of first citation over chapters and appendices in reading order.
    order: list[int] = []
    seen: set[int] = set()
    for _name, text in body_chapters:
        for number in citations_in(text):
            if number not in seen:
                seen.add(number)
                order.append(number)
    unknown = sorted(n for n in seen if n not in refs)
    uncited = sorted(n for n in refs if n not in seen)
    if unknown:
        print(f"error: citations without a reference entry: {unknown}", file=sys.stderr)
        return 1
    if uncited:
        print(f"error: reference entries never cited: {uncited}", file=sys.stderr)
        return 1
    mapping = {old: new for new, old in enumerate(order, start=1)}

    renumbered = [(name, renumber(text, mapping)) for name, text in body_chapters]
    all_body = "\n\n".join(text for _name, text in renumbered)

    toc = build_toc(all_body)
    lists = build_figure_table_lists(renumbered)

    header = (
        "<!-- Generated by scripts/build_draft.py from docs/report/0*.md and "
        "sources/references.md. Do not edit this file; edit the chapter files and re-run "
        "the script. Citations are renumbered in order of first citation (D-011); the "
        "stable IDs in the chapter files are the numbers in sources/references.md. -->\n\n"
    )

    parts = [header]
    parts.append(front["1"].strip())
    parts.append("")
    parts.append(front["2"].strip())
    parts.append("")
    parts.append(front["3"].strip())
    parts.append("")
    parts.append(toc)
    parts.append(lists)
    parts.append(front["6"].strip())
    parts.append("")
    for _name, text in renumbered:
        parts.append(text)
    parts.append("## References")
    parts.append("")
    for new, old in enumerate(order, start=1):
        parts.append(f"[{new}] {refs[old]}")
        parts.append("")

    draft = "\n".join(parts).rstrip() + "\n"
    draft = re.sub(r"\n{3,}", "\n\n", draft)
    OUTPUT.write_text(draft, encoding="utf-8")

    tbd = draft.count("⟦TBD")
    body_words = sum(
        len(text.split()) for name, text in renumbered if name != "00-front-matter.md" and not name.startswith("09-")
    )
    print(
        f"wrote {OUTPUT.relative_to(ROOT)}: {len(draft.splitlines())} lines, "
        f"{len(draft.split())} words, {body_words} body words (Chapters 1–8), "
        f"{len(refs)} references renumbered, {tbd} TBD marker(s)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
