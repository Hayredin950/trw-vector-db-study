# deliverables/ — final submission files (T-050, D-022)

This folder is where the **finished, ready-to-submit report** will live once the text and numbers
are frozen. It is intentionally empty of compiled files while the report is still changing.

| File | Role | Submit? |
|---|---|---|
| `trw-vector-db-study-report.pdf` | Final compiled report with the formal cover page, TOC, figures and tables | **Yes — this is the submission** |
| `trw-vector-db-study-report.docx` | Editable copy of the same report for fixing wording or formatting later | No (edit copy only) |
| `cover.yaml` | Cover-page fields (names, student IDs, institution, course, instructor, date) | Source only |

Rules:

- The PDF is the submitted format; the DOCX is kept only so a fix can be made without rebuilding
  the Markdown by hand. Both are generated from `docs/report/full-draft.md`, which stays the
  canonical source assembled by `scripts/build_draft.py`.
- Generated files are never edited by hand. Change `cover.yaml` or the chapter files, regenerate,
  and replace both files together so they cannot drift apart.
- The track is **T-050** in `plan/TRACKER.md`; the build waits for the final text (T-045/T-047).
  Course code Q-002 must be filled if the instructor answers before submission.
