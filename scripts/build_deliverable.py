#!/usr/bin/env python3
"""Build the final submission deliverables from the assembled draft (T-050, D-022).

Inputs
------
``docs/report/full-draft.md``
    The canonical assembled report produced by ``scripts/build_draft.py``.
``deliverables/cover.yaml``
    The formal cover-page fields (title, group, student IDs, course, instructor, date).

Outputs
-------
``deliverables/trw-vector-db-study-report.docx``
    Editable Word document with Heading styles, real TOC / List of Figures / List of Tables
    fields (with cached results), numbered pages and the formal cover page.
``deliverables/trw-vector-db-study-report.pdf``
    The submission PDF exported from the same DOCX after LibreOffice updates the fields.

Usage
-----
    python scripts/build_deliverable.py

The script uses python-docx, PyMuPDF, PyYAML and LibreOffice (headless, through UNO). It finds
LibreOffice's bundled Python for the UNO export step; set ``LO_PYTHON`` and ``LO_SOFFICE`` to
override the paths.

What is included: the cover page from ``cover.yaml``, the abstract and keywords, the generated
table of contents, lists of figures and tables, the list of abbreviations, Chapters 1-8,
Appendices A-E and the references. The generated HTML comment and the Markdown front-matter
scaffolding are not exported (D-023).
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAFT = ROOT / "docs/report/full-draft.md"
COVER = ROOT / "deliverables/cover.yaml"
OUT_DIR = ROOT / "deliverables"
OUT_DOCX = OUT_DIR / "trw-vector-db-study-report.docx"
OUT_PDF = OUT_DIR / "trw-vector-db-study-report.pdf"

BODY_FONT = "Times New Roman"
CODE_FONT = "Consolas"

# A4 portrait and the formal margins from D-022.
PAGE_W_MM = 210.0
PAGE_H_MM = 297.0
MARGIN_MM = 25.0
TEXT_W_MM = PAGE_W_MM - 2 * MARGIN_MM  # 160 mm
FIGURE_W_MM = 152.0  # leaves a safe symmetric margin for inline figure placement in Word/LO


# --------------------------------------------------------------------------------------
# Markdown parsing
# --------------------------------------------------------------------------------------


def clean_front_matter(text: str) -> str:
    """Remove the generated HTML comment at the top of the engineered draft."""
    return re.sub(r"\A\s*<!--.*?-->\s*", "", text, flags=re.S)


def read_front_sections(front_text: str) -> dict[str, str]:
    """Split the front matter into its numbered sections (2=Abstract, 3=Keywords, 6=Abbreviations)."""
    matches = list(re.finditer(r"^## (\d+)\. [^\n]+\n", front_text, flags=re.M))
    sections: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(front_text)
        sections[match.group(1)] = front_text[match.end() : end].strip()
    return sections


def split_table_row(line: str) -> list[str]:
    """Split a Markdown table row on unescaped pipes outside code spans."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    cells: list[str] = []
    buf: list[str] = []
    in_code = False
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text) and text[i + 1] == "|":
            buf.append("|")
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
            buf.append(ch)
            i += 1
            continue
        if ch == "|" and not in_code:
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


def is_separator_row(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells)


def parse_blocks(body_text: str) -> list[dict]:
    """Parse the body Markdown into a small block list for rendering."""
    lines = body_text.splitlines()
    blocks: list[dict] = []
    i = 0
    n = len(lines)
    refs_mode = False

    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue

        if line.startswith("```"):
            i += 1
            code_lines: list[str] = []
            while i < n and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            if i < n and lines[i].startswith("```"):
                i += 1
            blocks.append({"type": "code", "lines": code_lines})
            continue

        heading_match = re.match(r"^(#{1,4}) (.*)$", line)
        if heading_match:
            level = len(heading_match.group(1))
            text = heading_match.group(2).strip()
            blocks.append({"type": "heading", "level": level, "text": text})
            refs_mode = level <= 2 and text == "References"
            i += 1
            continue

        image_match = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line)
        if image_match:
            blocks.append(
                {"type": "image", "alt": image_match.group(1), "path": image_match.group(2)}
            )
            i += 1
            continue

        if line.startswith("|"):
            table_lines = []
            while i < n and lines[i].lstrip().startswith("|"):
                table_lines.append(lines[i])
                i += 1
            rows = [split_table_row(row) for row in table_lines]
            rows = [row for row in rows if not is_separator_row(row)]
            width = max(len(row) for row in rows)
            rows = [row + [""] * (width - len(row)) for row in rows]
            blocks.append({"type": "table", "rows": rows})
            continue

        if refs_mode and re.match(r"^\[\d+\] ", line):
            blocks.append({"type": "ref", "text": line.strip()})
            i += 1
            continue

        list_match = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", line)
        if list_match:
            ordered = bool(re.match(r"\d+\.", list_match.group(2)))
            items: list[tuple[str, str]] = []
            while i < n:
                current = lines[i]
                item_match = re.match(r"^(\s*)([-*+]|\d+\.)\s+(.*)$", current)
                if item_match:
                    marker = item_match.group(2)
                    label = "•" if not ordered else marker
                    items.append((label, item_match.group(3).strip()))
                    i += 1
                    continue
                if current.strip() and current[:1].isspace():
                    label, text = items[-1]
                    items[-1] = (label, text + " " + current.strip())
                    i += 1
                    continue
                break
            blocks.append({"type": "list", "ordered": ordered, "items": items})
            continue

        # Plain paragraph: join wrapped source lines until a blank line or another block.
        para_lines = [line.strip()]
        i += 1
        while i < n:
            current = lines[i]
            if not current.strip():
                break
            if (
                current.startswith("```")
                or current.startswith("|")
                or re.match(r"^#{1,4} ", current)
                or re.match(r"^!\[", current)
                or re.match(r"^(\s*)([-*+]|\d+\.)\s+", current)
                or (refs_mode and re.match(r"^\[\d+\] ", current))
            ):
                break
            para_lines.append(current.strip())
            i += 1
        blocks.append({"type": "para", "text": " ".join(para_lines)})

    return blocks


# --------------------------------------------------------------------------------------
# Inline Markdown
# --------------------------------------------------------------------------------------


def parse_inline(text: str, bold: bool = False, italic: bool = False) -> list[tuple[str, bool, bool, bool]]:
    """Return (text, bold, italic, code) runs from inline Markdown."""
    runs: list[tuple[str, bool, bool, bool]] = []
    buf: list[str] = []

    def flush() -> None:
        if buf:
            runs.append(("".join(buf), bold, italic, False))
            buf.clear()

    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "`":
            end = text.find("`", i + 1)
            if end != -1:
                flush()
                code = text[i + 1 : end]
                if len(code) >= 2 and code.startswith(" ") and code.endswith(" ") and code.strip():
                    code = code[1:-1]
                runs.append((code, bold, italic, True))
                i = end + 1
                continue
        if text.startswith("**", i):
            if bold or "**" in text[i + 2 :]:
                flush()
                bold = not bold
                i += 2
                continue
        if ch == "*" and not text.startswith("**", i):
            rest = text[i + 1 :]
            if italic or re.search(r"(?<!\*)\*(?!\*)", rest):
                flush()
                italic = not italic
                i += 1
                continue
        if ch == "\\" and i + 1 < len(text) and text[i + 1] in "\\|*_[]()#`+-.!~":
            buf.append(text[i + 1])
            i += 2
            continue
        if ch == "[":
            link = re.match(r"\[([^\]]+)\]\(([^)]+)\)", text[i:])
            if link:
                flush()
                runs.extend(parse_inline(link.group(1), bold, italic))
                i += len(link.group(0))
                continue
        buf.append(ch)
        i += 1
    flush()

    # Merge adjacent runs with the same formatting.
    merged: list[tuple[str, bool, bool, bool]] = []
    for item in runs:
        if merged and merged[-1][1:] == item[1:] and not item[3] and not merged[-1][3]:
            merged[-1] = (merged[-1][0] + item[0], *item[1:])
        else:
            merged.append(item)
    return merged


def plain_text(markdown: str) -> str:
    return "".join(text for text, _b, _i, _c in parse_inline(markdown))


# --------------------------------------------------------------------------------------
# DOCX building
# --------------------------------------------------------------------------------------


def set_rfonts(rpr_parent, font_name: str) -> None:
    """Set all four rFonts attributes on a style or run properties owner."""
    from docx.oxml.ns import qn

    rpr = rpr_parent.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font_name)
    # Theme-font attributes take precedence over explicit names; remove them so headings
    # and styles actually render in the requested serif face.
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if qn(attr) in rfonts.attrib:
            del rfonts.attrib[qn(attr)]


def force_font(font, name: str) -> None:
    font.name = name
    rpr = font._element
    set_rfonts(rpr, name)


def create_styles(doc) -> None:
    from docx.enum.style import WD_STYLE_TYPE
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Mm, Pt, RGBColor

    styles = doc.styles
    normal = styles["Normal"]
    force_font(normal.font, BODY_FONT)
    normal.font.size = Pt(12)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.widow_control = True

    heading_specs = {
        "Heading 1": (16, True, False, 0, 12),
        "Heading 2": (14, True, False, 14, 6),
        "Heading 3": (12, True, True, 10, 4),
    }
    for name, (size, bold, italic, before, after) in heading_specs.items():
        style = styles[name]
        force_font(style.font, BODY_FONT)
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.italic = italic
        style.font.color.rgb = RGBColor(0, 0, 0)
        pf = style.paragraph_format
        pf.line_spacing = 1.15
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.keep_with_next = True
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT

    h1 = styles["Heading 1"]
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.space_after = Pt(14)

    front = styles.add_style("FrontHeading", WD_STYLE_TYPE.PARAGRAPH)
    front.base_style = normal
    force_font(front.font, BODY_FONT)
    front.font.size = Pt(16)
    front.font.bold = True
    front.font.color.rgb = RGBColor(0, 0, 0)
    pf = front.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.space_before = Pt(0)
    pf.space_after = Pt(14)
    pf.line_spacing = 1.15
    pf.keep_with_next = True

    def caption_style(name: str, align, keep_next: bool, before: float, after: float):
        style = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = normal
        force_font(style.font, BODY_FONT)
        style.font.size = Pt(10)
        style.font.color.rgb = RGBColor(0, 0, 0)
        pf = style.paragraph_format
        pf.alignment = align
        pf.line_spacing = 1.0
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.keep_with_next = keep_next
        pf.widow_control = True
        return style

    caption_style(
        "FigureCaption", WD_ALIGN_PARAGRAPH.CENTER, False, 4, 12
    )
    caption_style("TableCaption", WD_ALIGN_PARAGRAPH.LEFT, True, 8, 3)

    table_note = styles.add_style("TableNote", WD_STYLE_TYPE.PARAGRAPH)
    table_note.base_style = normal
    force_font(table_note.font, BODY_FONT)
    table_note.font.size = Pt(9)
    pf = table_note.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.line_spacing = 1.0
    pf.space_before = Pt(2)
    pf.space_after = Pt(9)

    item = styles.add_style("ListItem", WD_STYLE_TYPE.PARAGRAPH)
    item.base_style = normal
    force_font(item.font, BODY_FONT)
    item.font.size = Pt(12)
    pf = item.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.left_indent = Mm(7.5)
    pf.first_line_indent = Mm(-4.5)
    pf.tab_stops.add_tab_stop(Mm(7.5))
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    ref = styles.add_style("Reference", WD_STYLE_TYPE.PARAGRAPH)
    ref.base_style = normal
    force_font(ref.font, BODY_FONT)
    ref.font.size = Pt(11)
    pf = ref.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(5)
    pf.left_indent = Mm(9)
    pf.first_line_indent = Mm(-9)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT

    code = styles.add_style("CodeBlock", WD_STYLE_TYPE.PARAGRAPH)
    code.base_style = normal
    force_font(code.font, CODE_FONT)
    code.font.size = Pt(7.5)
    pf = code.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(4)
    pf.space_after = Pt(10)
    pf.left_indent = Mm(1.5)
    pf.right_indent = Mm(1.0)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT

    abbrev = styles.add_style("Abbreviations", WD_STYLE_TYPE.PARAGRAPH)
    abbrev.base_style = normal
    force_font(abbrev.font, BODY_FONT)
    abbrev.font.size = Pt(11)
    pf = abbrev.paragraph_format
    pf.line_spacing = 1.35
    pf.space_after = Pt(0)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT

    footer = styles["Footer"]
    force_font(footer.font, BODY_FONT)
    footer.font.size = Pt(10)
    footer.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.space_before = Pt(0)
    footer.paragraph_format.space_after = Pt(0)


def add_runs(paragraph, markdown: str, base_size: float | None = None, base_bold: bool = False):
    from docx.shared import Pt

    for text, bold, italic, is_code in parse_inline(markdown):
        run = paragraph.add_run(text)
        if bold or base_bold:
            run.bold = True
        if italic:
            run.italic = True
        if is_code:
            force_font(run.font, CODE_FONT)
            size = Pt(base_size * 0.92) if base_size else Pt(10.5)
            run.font.size = size
        elif base_size is not None:
            run.font.size = Pt(base_size)
    return paragraph


def add_bookmark(paragraph, name: str, bookmark_id: int) -> None:
    """Wrap a paragraph's runs in a Word bookmark (used by the PDF outline/hyperlinks)."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    start = OxmlElement("w:bookmarkStart")
    start.set(qn("w:id"), str(bookmark_id))
    start.set(qn("w:name"), name)
    end = OxmlElement("w:bookmarkEnd")
    end.set(qn("w:id"), str(bookmark_id))
    p = paragraph._p
    ppr = p.find(qn("w:pPr"))
    if ppr is not None:
        ppr.addnext(start)
    else:
        p.insert(0, start)
    p.append(end)


def add_field(paragraph, instruction: str, placeholder: str = ""):
    """Insert a complex Word field (TOC, PAGE, ...) with a cached placeholder result."""
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    def field_run():
        return paragraph.add_run()

    r1 = field_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r1._r.append(fld_begin)

    r2 = field_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {instruction} "
    r2._r.append(instr)

    r3 = field_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r3._r.append(fld_sep)

    r4 = field_run()
    r4.text = placeholder

    r5 = field_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r5._r.append(fld_end)


def shade_paragraph(paragraph, fill: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    ppr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    for edge in ("top", "left", "bottom", "right"):
        border = OxmlElement(f"w:{edge}")
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:space"), "4")
        border.set(qn("w:color"), "BFBFBF")
        borders.append(border)
    ppr.append(borders)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def shade_cell(cell, fill: str) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tcpr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcpr.append(shd)


TBLPR_ORDER = [
    "w:tblStyle", "w:tblpPr", "w:tblOverlap", "w:bidiVisual", "w:tblStyleRowBandSize",
    "w:tblStyleColBandSize", "w:tblW", "w:jc", "w:tblCellSpacing", "w:tblInd", "w:tblBorders",
    "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription",
    "w:tblPrChange",
]


def insert_tblpr_child(tblpr, element) -> None:
    """Insert a tblPr child at its schema position, replacing any existing same-tag child."""
    from docx.oxml.ns import qn

    for old in list(tblpr):
        if old.tag == element.tag:
            tblpr.remove(old)
    order = [qn(tag) for tag in TBLPR_ORDER]
    index = order.index(element.tag)
    for child in tblpr:
        if child.tag in order and order.index(child.tag) > index:
            child.addprevious(element)
            return
    tblpr.append(element)


def set_table_cell_margins(table, left_right_twips: int, top_bottom_twips: int) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tblpr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for edge, width in (
        ("top", top_bottom_twips),
        ("left", left_right_twips),
        ("bottom", top_bottom_twips),
        ("right", left_right_twips),
    ):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:w"), str(width))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    insert_tblpr_child(tblpr, mar)


def set_table_borders(table, color: str = "808080", size: int = 4) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    tblpr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    insert_tblpr_child(tblpr, borders)


def set_repeat_header(row) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    trpr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    trpr.append(header)


def set_cant_split(row) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn

    trpr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    cant.set(qn("w:val"), "true")
    trpr.append(cant)


def set_table_fixed_layout(table, total_width_mm: float) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Mm

    table.autofit = False
    table.alignment = 1  # center
    tblpr = table._tbl.tblPr
    tblw = OxmlElement("w:tblW")
    tblw.set(qn("w:w"), str(int(Mm(total_width_mm).twips)))
    tblw.set(qn("w:type"), "dxa")
    insert_tblpr_child(tblpr, tblw)


def column_widths(rows: list[list[str]], total_mm: float, font_pt: float) -> list[float]:
    """Allocate table-column widths from content: a fit floor plus weighted spare space.

    Each column first receives enough width for its longest unbreakable token (words split at
    spaces, hyphens, underscores and slashes) so numbers and short labels do not wrap mid-value.
    The remaining width is shared in proportion to how much extra each text-heavy column would
    use to reach its longest cell.
    """
    ncols = len(rows[0])
    char_mm = font_pt * 0.50 * 0.3528  # ~0.5 em average glyph advance for Times New Roman
    pad_mm = 3.0  # cell margins plus a little slack

    def longest_token(text: str) -> int:
        parts = [part for part in re.split(r"[\s\-_/]+", text) if part]
        return max((len(part) for part in parts), default=1)

    mins: list[float] = []
    desired: list[float] = []
    longest: list[int] = []
    for col in range(ncols):
        texts = [plain_text(row[col]) for row in rows]
        max_len = max((len(text) for text in texts), default=1)
        longest.append(max_len)
        token_widths = []
        for row_index, text in enumerate(texts):
            factor = 1.07 if row_index == 0 else 1.0  # bold header
            token_widths.append(longest_token(text) * char_mm * factor + pad_mm)
        mins.append(max(6.0, max(token_widths)))
        desired.append(min(max_len, 60) * char_mm + pad_mm)

    total_min = sum(mins)
    if total_min > total_mm:  # defensive: squeeze proportionally rather than overflow the page
        scale = total_mm / total_min
        return [width * scale for width in mins]

    extra = total_mm - total_min
    excess = [max(0.0, desired[i] - mins[i]) for i in range(ncols)]
    if sum(excess) > 0:
        share = min(extra, sum(excess))
        widths = [mins[i] + share * excess[i] / sum(excess) for i in range(ncols)]
        extra -= share
    else:
        widths = list(mins)
    if extra > 0.01:
        weights = [max(float(length), 1.0) for length in longest]
        widths = [widths[i] + extra * weights[i] / sum(weights) for i in range(ncols)]
    scale = total_mm / sum(widths)
    return [width * scale for width in widths]


def add_markdown_table(doc, rows: list[list[str]], available_mm: float, landscape: bool) -> None:
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Mm, Pt

    ncols = len(rows[0])
    if landscape:
        font_pt = 8.5
    elif ncols <= 4:
        font_pt = 10.0
    elif ncols <= 6:
        font_pt = 9.5
    elif ncols <= 8:
        font_pt = 9.0
    elif ncols <= 10:
        font_pt = 8.5
    else:
        font_pt = 8.0

    widths = column_widths(rows, available_mm, font_pt)
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_layout(table, available_mm)
    set_table_borders(table)
    set_table_cell_margins(table, left_right_twips=70, top_bottom_twips=25)

    for col_index, width_mm in enumerate(widths):
        table.columns[col_index].width = Mm(width_mm)

    for row_index, row in enumerate(rows):
        tr = table.rows[row_index]
        set_cant_split(tr)
        if row_index == 0:
            set_repeat_header(tr)
        for col_index, cell_text in enumerate(row):
            cell = tr.cells[col_index]
            cell.width = Mm(widths[col_index])
            paragraph = cell.paragraphs[0]
            pf = paragraph.paragraph_format
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 1.0
            pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_runs(paragraph, cell_text, base_size=font_pt, base_bold=(row_index == 0))
            if row_index == 0:
                shade_cell(cell, "E8E8E8")
    return table


def add_landscape_heading_page(doc):
    """Return a new section object (to be configured after layout)."""
    from docx.enum.section import WD_SECTION

    return doc.add_section(WD_SECTION.NEW_PAGE)


def configure_sections(doc, sections_meta: list[dict]) -> None:
    """Set page sizes, margins, footers and page-numbering formats on all sections."""
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Mm, Pt

    def remove_pgnum(sect_pr) -> None:
        for child in list(sect_pr):
            if child.tag == qn("w:pgNumType"):
                sect_pr.remove(child)

    def insert_pgnum(sect_pr, fmt: str, start: int) -> None:
        pg = OxmlElement("w:pgNumType")
        pg.set(qn("w:fmt"), fmt)
        pg.set(qn("w:start"), str(start))
        # Insert before cols / docGrid / sectPrChange (schema order).
        anchor = None
        for tag in ("w:cols", "w:formProt", "w:vAlign", "w:titlePg", "w:textDirection", "w:docGrid"):
            anchor = sect_pr.find(qn(tag))
            if anchor is not None:
                break
        if anchor is not None:
            anchor.addprevious(pg)
        else:
            sect_pr.append(pg)

    def footer_page_field(section) -> None:
        section.footer.is_linked_to_previous = False
        footer = section.footer
        paragraph = footer.paragraphs[0]
        paragraph.style = doc.styles["Footer"]
        for run in list(paragraph.runs):
            run._r.getparent().remove(run._r)
        paragraph.alignment = 1
        add_field(paragraph, "PAGE", "1")
        for run in paragraph.runs:
            force_font(run.font, BODY_FONT)
            run.font.size = Pt(10)

    for index, (section, meta) in enumerate(zip(doc.sections, sections_meta)):
        section.orientation = WD_ORIENT.LANDSCAPE if meta["landscape"] else WD_ORIENT.PORTRAIT
        if meta["landscape"]:
            section.page_width = Mm(PAGE_H_MM)
            section.page_height = Mm(PAGE_W_MM)
        else:
            section.page_width = Mm(PAGE_W_MM)
            section.page_height = Mm(PAGE_H_MM)
        section.left_margin = Mm(MARGIN_MM)
        section.right_margin = Mm(MARGIN_MM)
        section.top_margin = Mm(MARGIN_MM)
        section.bottom_margin = Mm(MARGIN_MM)
        section.header_distance = Mm(12.5)
        section.footer_distance = Mm(12.5)
        section.different_first_page_header_footer = False

        remove_pgnum(section._sectPr)
        if meta.get("pgnum") is not None:
            fmt, start = meta["pgnum"]
            insert_pgnum(section._sectPr, fmt, start)
        if meta["footer"]:
            footer_page_field(section)
        # Cover section: leave the footer empty (no page number).


def add_cover_page(doc, cover: dict) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Pt

    def line(text: str, size: float, bold: bool = False, italic: bool = False,
             before: float = 0, after: float = 0) -> None:
        paragraph = doc.add_paragraph()
        pf = paragraph.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.line_spacing = 1.15
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        run = paragraph.add_run(text)
        force_font(run.font, BODY_FONT)
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic

    line(str(cover["institution"]).upper(), 16, bold=True, before=18, after=2)
    line(str(cover["department"]), 12, after=30)
    line(str(cover["title"]), 21, bold=True, before=30, after=44)
    line("Group members", 12, bold=True, after=4)
    for member in cover["group"]:
        line(f"{member['name']}  —  {member['student_id']}", 12, after=1)
    line(f"Course: {cover['course']}", 12, before=34, after=2)
    line(f"Course code: {cover['course_code']}", 12, after=2)
    line(f"Instructor: {cover['instructor']}", 12, after=2)
    line(f"Submission date: {cover['submission_date']}", 12, bold=True, before=4, after=2)
    line(f"Word count (body): {cover['word_count_body']}", 10.5, italic=True, before=2)
    # The paragraph break advances to the next page/section; nothing else belongs on the cover.


def build_docx(cover: dict, front: dict[str, str], blocks: list[dict], build_dir: Path, out_docx: Path) -> None:
    """Create the Word document from the parsed report."""
    from docx import Document
    from docx.enum.section import WD_SECTION
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Mm, Pt
    import pymupdf

    doc = Document()
    create_styles(doc)

    # Core properties (no build-tool comments).
    props = doc.core_properties
    props.title = str(cover["title"])
    props.subject = "Technical report"
    props.author = ", ".join(str(member["name"]) for member in cover["group"])
    props.last_modified_by = ""
    props.comments = ""
    props.keywords = "vector databases; semantic search; approximate nearest neighbour; embeddings; relational databases; NoSQL; benchmarking"
    props.category = "Technical report"

    sections_meta: list[dict] = []
    sections_meta.append({"landscape": False, "footer": False, "pgnum": None})

    # --- Cover page (section 0) ------------------------------------------------
    add_cover_page(doc, cover)

    # --- Front matter (section 1, lower-roman page numbers) --------------------
    doc.add_section(WD_SECTION.NEW_PAGE)
    sections_meta.append({"landscape": False, "footer": True, "pgnum": ("lowerRoman", 1)})

    def front_heading(text: str, page_break: bool) -> None:
        paragraph = doc.add_paragraph(style="FrontHeading")
        paragraph.paragraph_format.page_break_before = page_break
        add_runs(paragraph, text, base_size=16, base_bold=True)

    front_heading("Abstract", False)
    abstract_text = front.get("2", "")
    abstract_paras = [p.strip() for p in re.split(r"\n\s*\n", abstract_text) if p.strip()]
    for para in abstract_paras:
        paragraph = doc.add_paragraph(style="Normal")
        add_runs(paragraph, " ".join(para.split()))

    keywords = " ".join(front.get("3", "").split())
    keywords_plain = plain_text(keywords)
    para = doc.add_paragraph(style="Normal")
    para.paragraph_format.space_before = Pt(12)
    run = para.add_run("Keywords: ")
    run.bold = True
    para.add_run(keywords_plain)

    front_heading("Table of Contents", True)
    toc_para = doc.add_paragraph()
    toc_para.paragraph_format.line_spacing = 1.0
    add_field(toc_para, 'TOC \\o "1-3" \\h \\z \\u', "Table of contents will be updated on export.")

    front_heading("List of Figures", True)
    lof_para = doc.add_paragraph()
    lof_para.paragraph_format.line_spacing = 1.0
    add_field(lof_para, 'TOC \\h \\z \\t "FigureCaption,1"', "List of figures will be updated on export.")

    front_heading("List of Tables", True)
    lot_para = doc.add_paragraph()
    lot_para.paragraph_format.line_spacing = 1.0
    add_field(lot_para, 'TOC \\h \\z \\t "TableCaption,1"', "List of tables will be updated on export.")

    front_heading("List of Abbreviations", True)
    abbrev = " ".join(front.get("6", "").split())
    para = doc.add_paragraph(style="Abbreviations")
    add_runs(para, abbrev, base_size=11)

    # --- Body (section 2, arabic page numbers restarting at 1) -----------------
    doc.add_section(WD_SECTION.NEW_PAGE)
    sections_meta.append({"landscape": False, "footer": True, "pgnum": ("decimal", 1)})

    landscape_active = False
    pending_landscape = False
    first_body_block = True
    bookmark_id = 1
    figure_cache: dict[str, str] = {}

    for block in blocks:
        btype = block["type"]

        if btype == "heading":
            text = block["text"]
            level = block["level"]
            if text == "B.2 Per-run results":
                doc.add_section(WD_SECTION.NEW_PAGE)
                sections_meta.append({"landscape": True, "footer": True, "pgnum": None})
                landscape_active = True
                pending_landscape = True
            elif landscape_active and level <= 3:
                doc.add_section(WD_SECTION.NEW_PAGE)
                sections_meta.append({"landscape": False, "footer": True, "pgnum": None})
                landscape_active = False
                pending_landscape = True
            else:
                pending_landscape = False

            if text == "References":
                style_name = "Heading 1"
                page_break = True
                base_size = 16
            elif level == 1:
                style_name = "Heading 1"
                page_break = not first_body_block
                base_size = 16
            elif level == 2:
                style_name = "Heading 2"
                page_break = text.startswith("Appendix ") and not text.startswith("Appendix A ")
                base_size = 14
            else:
                style_name = "Heading 3"
                page_break = False
                base_size = 12

            paragraph = doc.add_paragraph(style=style_name)
            if page_break:
                paragraph.paragraph_format.page_break_before = True
            add_runs(paragraph, text, base_size=base_size, base_bold=True)
            # Heading 3 is bold italic in the style; keep the inline runs bold.
            add_bookmark(paragraph, f"Heading_{bookmark_id}", bookmark_id)
            bookmark_id += 1
            first_body_block = False

        elif btype == "para":
            text = block["text"]
            if text.startswith("**Fig. "):
                style_name = "FigureCaption"
                base_size = 10
            elif re.match(r"^\*\*Table [0-9A-Z]", text):
                style_name = "TableCaption"
                base_size = 10
            elif text.startswith("**Table notes.**"):
                style_name = "TableNote"
                base_size = 9
            else:
                style_name = "Normal"
                base_size = None
            paragraph = doc.add_paragraph(style=style_name)
            add_runs(paragraph, text, base_size=base_size)

        elif btype == "list":
            for label, item_text in block["items"]:
                paragraph = doc.add_paragraph(style="ListItem")
                run = paragraph.add_run(label + "\t")
                if label == "•":
                    run.bold = True
                add_runs(paragraph, item_text)

        elif btype == "image":
            image_path = (DRAFT.parent / block["path"]).resolve()
            key = str(image_path)
            if key not in figure_cache:
                pdf = pymupdf.open(image_path)
                page = pdf[0]
                pix = page.get_pixmap(dpi=400, alpha=False)
                png_path = build_dir / (image_path.stem + ".png")
                pix.save(str(png_path))
                pdf.close()
                figure_cache[key] = str(png_path)
            paragraph = doc.add_paragraph()
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pf = paragraph.paragraph_format
            pf.line_spacing = 1.0
            pf.space_before = Pt(6)
            pf.space_after = Pt(2)
            pf.keep_with_next = True
            run = paragraph.add_run()
            run.add_picture(figure_cache[key], width=Mm(FIGURE_W_MM))
            # Set alt text on the inline drawing for accessibility.
            doc_pr = run._r.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr")
            if doc_pr:
                doc_pr[0].set("descr", block["alt"])
                doc_pr[0].set("title", block["alt"])
            first_body_block = False

        elif btype == "table":
            available = (PAGE_H_MM - 2 * MARGIN_MM) if landscape_active else TEXT_W_MM
            add_markdown_table(doc, block["rows"], available, landscape_active)
            first_body_block = False

        elif btype == "code":
            paragraph = doc.add_paragraph(style="CodeBlock")
            shade_paragraph(paragraph, "F2F2F2")
            lines = block["lines"] or [""]
            for line_index, line in enumerate(lines):
                run = paragraph.add_run(line)
                force_font(run.font, CODE_FONT)
                run.font.size = Pt(7.5)
                if line_index < len(lines) - 1:
                    run.add_break()
            first_body_block = False

        elif btype == "ref":
            paragraph = doc.add_paragraph(style="Reference")
            add_runs(paragraph, block["text"], base_size=11)
            first_body_block = False

        else:  # pragma: no cover - parser guards the block types
            raise ValueError(f"unknown block type: {btype}")

    if len(doc.sections) != len(sections_meta):
        raise RuntimeError(
            f"section metadata mismatch: {len(doc.sections)} sections, {len(sections_meta)} descriptors"
        )
    configure_sections(doc, sections_meta)
    doc.save(str(out_docx))


# --------------------------------------------------------------------------------------
# LibreOffice UNO export (runs under LibreOffice's bundled Python)
# --------------------------------------------------------------------------------------


def _prop(name: str, value):
    from com.sun.star.beans import PropertyValue

    item = PropertyValue()
    item.Name = name
    item.Value = value
    return item


def uno_export(src_docx: Path, out_docx: Path, out_pdf: Path) -> int:
    """Load the DOCX in LibreOffice, update TOC/LoF/LoT fields, save DOCX and export PDF."""
    import uno

    soffice = Path(os.environ.get("LO_SOFFICE", "")) if os.environ.get("LO_SOFFICE") else None
    if soffice is None:
        exe_name = "soffice.exe" if os.name == "nt" else "soffice"
        candidates = [
            Path(sys.executable).with_name(exe_name),
            Path(r"C:\Program Files\LibreOffice\program\soffice.exe"),
            Path(r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"),
            Path("/usr/bin/soffice"),
            Path("/usr/lib/libreoffice/program/soffice"),
            Path("/Applications/LibreOffice.app/Contents/MacOS/soffice"),
        ]
        soffice = next((c for c in candidates if c.exists()), None)
    if soffice is None:
        raise SystemExit("error: LibreOffice (soffice) not found; set LO_SOFFICE")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    profile_dir = Path(tempfile.mkdtemp(prefix="lo-profile-"))
    profile_url = profile_dir.resolve().as_uri()
    proc = subprocess.Popen(
        [
            str(soffice),
            "--headless",
            "--norestore",
            "--nologo",
            "--nodefault",
            "--nolockcheck",
            f"-env:UserInstallation={profile_url}",
            f"--accept=socket,host=127.0.0.1,port={port};urp;StarOffice.ServiceManager",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        local_ctx = uno.getComponentContext()
        resolver = local_ctx.ServiceManager.createInstanceWithContext(
            "com.sun.star.bridge.UnoUrlResolver", local_ctx
        )
        ctx = None
        deadline = time.time() + 60
        while time.time() < deadline:
            try:
                ctx = resolver.resolve(
                    f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext"
                )
                break
            except Exception:
                time.sleep(0.5)
        if ctx is None:
            raise SystemExit("error: could not connect to LibreOffice")

        desktop = ctx.ServiceManager.createInstanceWithContext(
            "com.sun.star.frame.Desktop", ctx
        )
        src_url = src_docx.resolve().as_uri()
        doc = desktop.loadComponentFromURL(src_url, "_blank", 0, (_prop("Hidden", True),))

        indexes = doc.getDocumentIndexes()
        if indexes.getCount() < 3:
            doc.close(True)
            raise SystemExit(
                f"error: expected 3 indexes (TOC, figures, tables), found {indexes.getCount()}"
            )
        # Update repeatedly so page numbers settle after the indexes expand.
        for _ in range(4):
            indexes = doc.getDocumentIndexes()
            for index in range(indexes.getCount()):
                indexes.getByIndex(index).update()
            doc.refresh()

        # Restyle the generated contents/list entries: serif, compact and consistent with the
        # body. TOC1/TOC2/TOC3 are imported as LibreOffice's built-in Contents 1/2/3 styles.
        para_styles = doc.getStyleFamilies().getByName("ParagraphStyles")
        contents_specs = {
            "Contents 1": (11.0, 0, 120, 60, 0),
            "Contents 2": (11.0, 600, 40, 30, 0),
            "Contents 3": (10.5, 1200, 20, 20, 0),
        }
        for name, (height, left, top, bottom, weight) in contents_specs.items():
            if name not in para_styles.getElementNames():
                continue
            style = para_styles.getByName(name)
            style.CharFontName = BODY_FONT
            style.CharFontNameAsian = BODY_FONT
            style.CharFontNameComplex = BODY_FONT
            style.CharHeight = height
            style.CharHeightAsian = height
            style.CharHeightComplex = height
            style.CharWeight = weight if weight else 100.0
            style.ParaLeftMargin = left
            style.ParaTopMargin = top
            style.ParaBottomMargin = bottom
            spacing = uno.createUnoStruct("com.sun.star.style.LineSpacing")
            spacing.Mode = 0
            spacing.Height = 112
            style.ParaLineSpacing = spacing

        # One more pass so the cached entries reflect the restyled metrics and page numbers.
        for _ in range(2):
            indexes = doc.getDocumentIndexes()
            for index in range(indexes.getCount()):
                indexes.getByIndex(index).update()
            doc.refresh()

        out_docx.parent.mkdir(parents=True, exist_ok=True)
        doc.storeToURL(
            out_docx.resolve().as_uri(),
            (_prop("FilterName", "Office Open XML Text"), _prop("Overwrite", True)),
        )
        doc.storeToURL(
            out_pdf.resolve().as_uri(),
            (_prop("FilterName", "writer_pdf_Export"), _prop("Overwrite", True)),
        )
        doc.close(True)
        desktop.terminate()
        return 0
    finally:
        try:
            proc.wait(timeout=20)
        except Exception:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
        shutil.rmtree(profile_dir, ignore_errors=True)


# --------------------------------------------------------------------------------------
# Driver
# --------------------------------------------------------------------------------------


def find_uno_python() -> str | None:
    """Return a Python interpreter that can import LibreOffice's uno module."""
    candidates: list[str] = []
    if os.environ.get("LO_PYTHON"):
        candidates.append(os.environ["LO_PYTHON"])
    if os.name == "nt":
        candidates.extend(
            [
                r"C:\Program Files\LibreOffice\program\python.exe",
                r"C:\Program Files (x86)\LibreOffice\program\python.exe",
            ]
        )
    else:
        candidates.extend(
            [
                "/usr/lib/libreoffice/program/python",
                "/usr/lib64/libreoffice/program/python",
                "/opt/libreoffice/program/python",
                "/Applications/LibreOffice.app/Contents/Resources/python",
            ]
        )
    # The current interpreter works if uno is already importable.
    candidates.append(sys.executable)
    for candidate in candidates:
        if not Path(candidate).exists():
            continue
        try:
            result = subprocess.run(
                [candidate, "-c", "import uno"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=30,
            )
        except Exception:
            continue
        if result.returncode == 0:
            return candidate
    return None


def inspect_pdf(pdf_path: Path, out_docx: Path) -> None:
    """Print a compact verification summary of the exported files."""
    import pymupdf

    pdf = pymupdf.open(pdf_path)
    pages = len(pdf)
    text = "\n".join(page.get_text() for page in pdf)
    images = sum(len(page.get_images(full=True)) for page in pdf)
    headings = len(pdf.get_toc())
    figures = len(re.findall(r"^Fig\. \d+[a-z]?\.", text, flags=re.M))
    tables = len(re.findall(r"^Table (?:[0-9]+[a-z]?|A\.\d+)\.", text, flags=re.M))
    refs = len(re.findall(r"^\[\d+\] ", text, flags=re.M))
    tbd = text.count("⟦TBD⟧")
    print(
        f"PDF: {pages} pages, {images} image placements, {headings} outline entries, "
        f"searchable text {len(text):,} chars; captions seen: {figures} fig labels, "
        f"{tables} table labels; {refs} reference lines; TBD markers: {tbd}"
    )
    print(f"DOCX: {out_docx.stat().st_size:,} bytes; PDF: {pdf_path.stat().st_size:,} bytes")
    pdf.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uno-export", nargs=3, metavar=("SRC_DOCX", "OUT_DOCX", "OUT_PDF"))
    args = parser.parse_args(argv)

    if args.uno_export:
        src, out_docx, out_pdf = (Path(p) for p in args.uno_export)
        return uno_export(src, out_docx, out_pdf)

    import yaml

    if not DRAFT.exists():
        print("error: docs/report/full-draft.md missing; run scripts/build_draft.py first", file=sys.stderr)
        return 1
    cover = yaml.safe_load(COVER.read_text(encoding="utf-8"))
    required = ["title", "institution", "department", "course", "course_code", "instructor",
                "submission_date", "word_count_body", "group"]
    missing = [key for key in required if key not in cover]
    if missing:
        print(f"error: cover.yaml missing fields: {missing}", file=sys.stderr)
        return 1

    draft = clean_front_matter(DRAFT.read_text(encoding="utf-8"))
    body_match = re.search(r"^# ", draft, flags=re.M)
    if not body_match:
        print("error: no level-1 chapter heading found in full-draft.md", file=sys.stderr)
        return 1
    front_text = draft[: body_match.start()]
    body_text = draft[body_match.start() :]
    front = read_front_sections(front_text)
    for key in ("2", "3", "6"):
        if key not in front:
            print(f"error: front-matter section {key} missing", file=sys.stderr)
            return 1
    blocks = parse_blocks(body_text)

    build_dir = Path(tempfile.mkdtemp(prefix="trw-deliverable-"))
    raw_docx = build_dir / "report-raw.docx"
    try:
        print("Parsing complete; building DOCX ...")
        build_docx(cover, front, blocks, build_dir, raw_docx)
        print(f"DOCX built ({len(blocks)} blocks); updating fields and exporting with LibreOffice ...")
        lo_python = find_uno_python()
        if lo_python is None:
            print(
                "error: no Python with LibreOffice uno found; set LO_PYTHON to LibreOffice's "
                "python executable",
                file=sys.stderr,
            )
            return 1
        result = subprocess.run(
            [
                lo_python,
                str(Path(__file__).resolve()),
                "--uno-export",
                str(raw_docx),
                str(OUT_DOCX),
                str(OUT_PDF),
            ]
        )
        if result.returncode != 0:
            print("error: LibreOffice export failed", file=sys.stderr)
            return result.returncode
        inspect_pdf(OUT_PDF, OUT_DOCX)
        return 0
    finally:
        shutil.rmtree(build_dir, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
