# deliverables/ — final submission files (T-050, D-022)

This folder holds the **built, ready-to-submit report** and the cover fields it is generated from.
The text is frozen for the 2026-12-20 submission (D-023); the one genuine placeholder is the
course code (`⟦TBD⟧`, Q-002).

| File | Role | Submit? |
|---|---|---|
| `trw-vector-db-study-report.pdf` | Final compiled report (80 pages) with the formal cover page, TOC, lists of figures/tables, 9 figures, 15 tables, appendices and references | **Yes — this is the submission** |
| `trw-vector-db-study-report.docx` | Editable copy of the same report with real TOC/LoF/LoT fields, heading styles, sections and landscape Table B.2 | No (edit copy only) |
| `cover.yaml` | Cover-page fields (names, student IDs, institution, course, instructor, date, body word count) | Source only |
| `README.md` | This folder's purpose and build instructions | — |

## Build

`docs/report/full-draft.md` is the canonical assembled source (never edited by hand). Rebuild the
whole chain after a chapter or cover change:

```bash
python scripts/build_draft.py         # assemble full-draft.md, renumber citations, check 72 refs
python scripts/build_deliverable.py   # build DOCX, update TOC/LoF/LoT fields in LibreOffice, export PDF
```

`scripts/build_deliverable.py` needs Python 3 with `python-docx`, `PyYAML` and `PyMuPDF`, plus
LibreOffice (headless, through its bundled UNO Python; set `LO_PYTHON` / `LO_SOFFICE` if it is not in
the default location). It rasterizes the figure PDFs, writes the formatted DOCX in a temporary
folder, updates the three index fields and exports both final files here.

## Build checks (2026-12-19)

- A4 portrait (landscape section only for Table B.2), 25 mm margins, Times New Roman 12 pt body
  with 1.5 line spacing, headings/body/tables in serif faces, code and inline code in Consolas.
- Cover is one unnumbered page; front matter is numbered i–vi (Abstract, TOC, List of Figures, List
  of Tables, List of Abbreviations); body, appendices and references are numbered 1–73.
- The TOC (86 entries), List of Figures (9 entries) and List of Tables (15 entries) page numbers
  were checked against the rendered PDF footers; all nine figures are embedded at 152 mm width and
  all fifteen captioned tables are present.
- PDF text is searchable; fonts are embedded; the DOCX retains the `TOC` field instructions, cached
  results, heading styles, cover and section layout.
- `python scripts/audit_results.py` → `AUDIT PASS` (29/29 valid); `check_repo.py` and
  `scan_secrets.py` clean.

## Rules

- Generated files are never edited by hand. Change `cover.yaml` or the chapter files, regenerate,
  and replace both files together so they cannot drift apart.
- The PDF is the submitted format; the DOCX is kept only so a fix can be made without rebuilding
  the Markdown by hand. Both are generated from `docs/report/full-draft.md`, which stays the
  canonical source assembled by `scripts/build_draft.py`.
- The track is **T-050** in `plan/TRACKER.md`. Course code Q-002 must be filled if the instructor
  answers before submission; the submission record (portal, file naming, confirmation) stays
  `⟦TBD⟧` until T-048 can be completed.
