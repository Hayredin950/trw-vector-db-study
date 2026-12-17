# The plan — a seven-day sprint

**Day 1** Monday 14 December 2026 → **Day 7** Sunday 20 December 2026.
Submission target: **Sunday 20 December 2026, 23:59** (confirm the exact time — Q-001).

The three-week plan supplied at the start is preserved unchanged in
[`sources/original-brief/`](../sources/original-brief/); it is not the schedule. This sprint is the
plan of record (D-001). The report structure is the supplied 61-component list (D-002).

## Files

| File | What it is |
|---|---|
| [`TRACKER.md`](TRACKER.md) | every task, owner, worker, day, status and evidence — the canonical progress view |
| [`sprint/D1.md`](sprint/D1.md) … [`D7.md`](sprint/D7.md) | the detail for each day: goal, gate, tasks with live status column, gate checkboxes, risks |
| [`../sessions/HANDOFF.md`](../sessions/HANDOFF.md) | generated board: where each person stopped |
| [`../contributions/LOG.csv`](../contributions/LOG.csv) | append-only record of work and evidence |

Each day file's task table and gate checkboxes carry live status synced with `TRACKER.md` (last sync 2026-12-17). If the tracker and a day file disagree, fix both the same day.

## The shape of the week

| Day | Date | Theme | Gate (must be true at end of day) |
|---|---|---|---|
| **D1** | Mon 14 Dec | Foundation, scope, sources | repository live; scope and RQs frozen; rubric confirmed; 20+ sources logged |
| **D2** | Tue 15 Dec | Environment, harness, first drafts | three systems reachable; SIFT1M downloaded and checksummed; Chapters 2–3 drafted |
| **D3** | Wed 16 Dec | Adapters, pilot | pilot run on three systems; exact ground truth verified; MongoDB go/no-go |
| **D4** | Thu 17 Dec | Pilot analysis, scope freeze | parameter grid locked; no new system after today; Chapters 4–5 drafted |
| **D5** | Fri 18 Dec | Core runs | SIFT1M core runs complete; MS MARCO go/no-go; raw results committed |
| **D6** | Sat 19 Dec | Analysis, writing, integration | Chapters 6–8 drafted; figures generated; full draft assembled |
| **D7** | Sun 20 Dec | Review, QA, submit | all 59 required components; references resolve; PDF submitted |

## Deliverable by the end of each day

Every day ends with one visible, committed deliverable, not only a status update. The final compiled
submission package is built on Day 7 from the assembled draft (T-050, D-022).

| Day | End-of-day deliverable (committed/pushed) | Where it lives |
|---|---|---|
| **D1** Mon 14 Dec | Repository foundation with CI green, frozen scope and RQs, source list v1, verification log and evidence map, pinned environment, session tool | `README.md`, `DECISIONS.md`, `plan/`, `sources/`, `benchmark/env.lock`, `scripts/` |
| **D2** Tue 15 Dec | Working harness and adapters, SIFT1M downloaded and checksummed, exact ground truth, Chapters 1–4 drafts | `benchmark/`, `data/README.md`, `scripts/make_ground_truth.py`, `docs/report/01–04` |
| **D3** Wed 16 Dec | Four-system 10K pilot results and verified ground truth, MongoDB go/no-go decision, Chapter 5 draft | `results/raw/` pilot run IDs, `results/processed/pilot*.csv`, `DECISIONS.md` D-016, `docs/report/05-methodology.md` |
| **D4** Thu 17 Dec | Pilot analysis, frozen parameter grid and scope (D-017), functional comparison matrix v1, documented Redis/Milvus, Chapters 4–5 complete | `results/processed/`, `benchmark/configs/grid.yaml`, `DECISIONS.md` D-017, `docs/report/04–05` |
| **D5** Fri 18 Dec | Complete reported benchmark series from the single CI host, processed tables, raw-results audit, MS MARCO go/no-go recorded | `results/raw/`, `results/processed/`, `results/README.md`, `benchmark/env.lock` |
| **D6** Sat 19 Dec | Chapters 6–8 with measured numbers, abstract and front matter, figures regenerated, appendices A–E complete, references audited, assembled `full-draft.md` | `docs/report/00–09`, `figures/`, `sources/`, `docs/report/full-draft.md` |
| **D7** Sun 20 Dec | Independent cross-review notes, final QA checklist green, **final submission PDF + editable DOCX with formal cover page**, submission receipt, tag `v1.0` and raw-results mirror | `deliverables/trw-vector-db-study-report.pdf`, `deliverables/trw-vector-db-study-report.docx`, `docs/report/README.md`, `results/README.md` |

The final PDF is the submitted document; the DOCX beside it is the editable copy; the Markdown in
`docs/report/` remains the single source of truth. `deliverables/cover.yaml` holds the cover fields,
and the build script is recorded in `plan/sprint/D7.md` and `plan/TRACKER.md` (T-050).

## Rules of the sprint

1. **No waiting.** Ownership is accountability; any member may claim, help or take over (D-003).
   Help is always allowed. Takeover needs a recorded reason and a session entry.
2. **Scope freezes on Day 4.** After that: no new system, no new dataset, no new research question.
   Cut stretch items, not the report.
3. **Evidence before prose.** A paragraph that needs a number waits for the run; write the
   surrounding argument and leave `⟦TBD⟧` with a task ID.
4. **Small commits, pushed often.** Unpushed work is invisible and cannot be resumed.
5. **The critical path is:** environment → data → ground truth → pilot → core runs → analysis →
   full draft → submit. Protect it. Writing happens in parallel, not after.
6. **Stop experiments on Day 6, 12:00.** Whatever is not measured by then is reported as not
   measured, with the reason. Do not let a missing run consume the submission.

## Daily rhythm

- **Morning (15 min, async is fine):** each person posts done / next / blocked in their session
  log or the pull request. Update `STATUS.md` only if the state changed.
- **During the day:** work on a branch, commit, push.
- **Evening:** `session.py handoff`, tracker row, ledger row, one pull request. Merge when CI is
  green. You do not need an approval.

## What gets cut first

In order: Milvus/Redis measurement → MS MARCO semantic benchmark (keep as a qualitative example) →
concurrency 32 → extra index settings → optional GloVe/GIST. **Never cut:** exact ground truth,
three repetitions, the reference check, the limitations section, or the contribution ledger.
