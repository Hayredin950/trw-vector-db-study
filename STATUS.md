# STATUS — current state

**Updated:** 2026-12-19 (Day 6) · **Deadline:** 2026-12-20, 23:59

This file answers three questions only: what is **done**, what is **in progress**, what is
**blocked**. The task-level view is [`plan/TRACKER.md`](plan/TRACKER.md); the reasons are in
[`DECISIONS.md`](DECISIONS.md).

## Done

| What | Evidence |
|---|---|
| GitHub repository created, now **public** so standard Actions runner minutes are unlimited; four members with write access | <https://github.com/Hayredin950/trw-vector-db-study>; `gh repo view` reports `PUBLIC`, 2026-12-17 |
| Root layout, rules, agent checklist, glossary, tracker, session system, conflict playbook and safe-sync tool | commit `d269335` |
| CI `check-repo` green on `main`; `main` requires a PR, a green check, 0 approvals, no force-push, no deletion | branch protection API; every merge since #10 |
| Original 21-day plan and 61-component section list archived read-only | `sources/original-brief/` |
| Core reference set opened and metadata checked (papers + official docs); all 72 references audited, every entry cited, no undefined citation | `sources/verification-log.md` V-001…V-072; T-042 |
| Technical fact sheets for the candidate systems, algorithms and metrics drafted from official documentation | `docs/research/systems.md`, `algorithms.md`, `datasets-and-metrics.md` |
| Benchmark protocol v1 and the harness (`run.py`, `common.py`, four adapters, configs, grid) | `docs/methods/benchmark-protocol.md`; `benchmark/`; seed `d269335` and later commits |
| PostgreSQL + pgvector service and adapter validated live (PG 19.0, pgvector 1.0.0; HNSW, IVFFlat, cosine) | `benchmark/docker-compose.yml`; `benchmark/test_pgvector_integration.py` PASS twice |
| Qdrant 1.20.3 service and adapter validated live (HNSW pilot, recall@10 1.000) | `benchmark/adapters/qdrant_adapter.py`; T-016 |
| MongoDB 9.0.9 local Atlas deployment and adapter validated (`$vectorSearch`, smoke recall@10 0.995 on 2,000 synthetic vectors) | D-016; `benchmark/adapters/mongodb_adapter.py`; T-019, T-023 |
| Title, aim, objectives, RQ1–RQ4 and scope frozen; D-017 records the Day-4 scope freeze (four measured systems, SIFT1M + 100K subset, MS MARCO excluded) and Y confirmed it on 2026-12-19 | `DECISIONS.md` D-017, D-020; `docs/report/01-introduction.md` §1.3–§1.4 |
| SIFT1M downloaded and verified (1,000,000 × 128, 10,000 queries; archive and file SHA-256 recorded); official ground truth cross-checked 200/200 on laptop, tie-aware check merged after the runner hit a distance tie | `data/README.md`; `scripts/make_ground_truth.py`; T-006, T-021 |
| Four-system 10K pilot through the full harness → processed tables (plumbing only, not study results) | `results/processed/pilot*.csv`; `results/README.md`; T-016, T-020, T-024 |
| Results and figure scripts: bootstrap query-level CIs, iso-recall, scaling/filter aggregates, input-hash manifest; figures from processed tables, empty axes skipped rather than drawn | `scripts/process_results.py`; `scripts/make_figures.py`; `results/README.md`; `figures/README.md` |
| **D-021**: the reported measurement series is run on a GitHub-hosted `ubuntu-latest` runner through `.github/workflows/bench-core.yml`; the laptop series is kept as evidence and excluded from processed tables | `DECISIONS.md` D-021; `.github/workflows/bench-core.yml`; `scripts/hdf5_to_fvecs.py` |
| **Reported CI series imported**: GitHub Actions run `50003338380` completed green (38 min 46 s); the artifact's 29 raw JSONL files, `runner-host.txt` and 13 per-configuration logs are in `results/raw/` and `results/ci-50003338380/`; the 26 laptop raw files are kept unedited under `results/raw/superseded-laptop-2026-12-15/` and excluded (D-021) | `.github/workflows/bench-core.yml`; `results/processed/main.csv` (13 aggregates); `python scripts/audit_results.py` → 29/29 valid, `AUDIT PASS`; `benchmark/env.lock`; `results/README.md` |
| All nine figures regenerated 2026-12-19 (conceptual Figs 1–4, 8 and data Figs 5, 5b, 6, 7) with source fonts ≥ 8.0 pt and native widths ≤ 160 mm; layout overlaps fixed and Fig. 4 warm-up wording aligned | `figures/fig-*.pdf`; `scripts/make_figures.py`; `scripts/make_conceptual_figures.py`; `figures/README.md`; T-041, T-047 |
| Chapters 1–8, front matter and Appendices A–E rewritten/finalised from the CI series; abstract 207 words; body 20,507 words; one `⟦TBD⟧` marker (course code Q-002) | `docs/report/00-front-matter.md`–`09-appendices.md`; `docs/report/README.md`; T-037–T-045 |
| Y final review pass 2026-12-19: Chapter 1 §1.4 and Chapter 2 scope corrections (`final`), Chapter 5 review (`final`: exclusion citation, MS MARCO row, QPS definition, warm-up wording), Appendix A review (MongoDB/FAISS rows, A.4–A.6 checked), Appendix E update, front matter cleaned, Fig. 4 caption/diagram aligned | `docs/report/01-introduction.md`, `02-background.md`, `05-methodology.md`, `06-results.md`, `08-conclusion.md`, `09-appendices.md`; `docs/report/README.md` review notes; T-010–T-011, T-022, T-043–T-044 |
| Full-draft assembler: concatenates chapters, generates table of contents and figure/table lists, strips drafting scaffolding, renumbers citations in order of first citation (D-011), and fails on unresolved or uncited references; fence-aware TOC; Appendix F omitted | `scripts/build_draft.py`; `docs/report/full-draft.md` (2,363 lines, 28,647 words, 20,507 body words, 72 references, 1 `⟦TBD⟧`); T-045 |
| **Final deliverables built (T-050, D-022/D-023)**: 80-page PDF (cover unnumbered, front matter i–vi, body through references 1–73) + matching editable DOCX with real TOC/LoF/LoT fields | `deliverables/trw-vector-db-study-report.pdf`; `deliverables/trw-vector-db-study-report.docx`; `scripts/build_deliverable.py`; `deliverables/cover.yaml`; `deliverables/README.md` |
| Deliverable QA: TOC 86 entries / LoF 9 / LoT 15 page numbers match PDF footers; 9 figures and 15 captioned tables present; headings/body/tables in Times New Roman (code in Consolas), 12 pt body 1.5 spacing, 25 mm margins, A4 (Table B.2 landscape); searchable text, embedded fonts; DOCX retains fields, styles and sections | QA script output and rendered page checks, 2026-12-19; `docs/report/README.md` §Final QA checklist; T-047, T-050 |
| Contribution ledger and AI-use statement updated; 66 ledger rows (49 H / 8 N / 9 Y / 0 B; 1,575 timed minutes) including the closing 2026-12-19 Y handoff entry | `contributions/LOG.csv`; `docs/report/09-appendices.md` §E.2; `sessions/HANDOFF.md` |
| `docs/report/README.md` status table, length ledger, review sign-off, final review notes and QA checklist refreshed | `docs/report/README.md` |

## In progress

| Work | Worker | Where it stopped | Next action |
|---|---|---|---|
| Independent reviews and remaining sign-offs (T-046) | All | Y completed the assigned reviews of Chapter 2 and Chapter 5, the Chapter 1 scope note and Appendix A; Chapter 4 owner sign-off, independent reviews of Chapters 6–7, Chapter 8 reviewer N and Appendix E reviewer All remain outside Y's sign-off | assign/review and record notes in `docs/report/README.md` |
| Final cross-review evidence (T-047) | Y | Repository-side QA complete: checks, 29/29 results audit, PDF/DOCX verification; portal-dependent items remain with T-048 | keep T-048 blocked until Q-001/Q-002/portal are answered |
| Tag and raw-results mirror (T-049) | H | waits on submission | after submission: tag `v1.0` and record checksums |

## Blocked

| Blocker | Blocks | Who can unblock | Needed by |
|---|---|---|---|
| Instructor's exact submission time, rubric, word limit, citation style, template, course code and AI policy not confirmed (Q-001…Q-004, Q-006, Q-008; only Q-005 answered) | exact title-page course code, trim to rubric length, template conformance, submission record | Yohannes (instructor contact) | as soon as possible |
| Submission portal, file-naming rule and confirmation path are unavailable in the repository; T-048 is `[!]` blocked | submission receipt and archive | Yohannes / group | before 2026-12-20 23:59 |
| Report body is 20,507 words against a working assumption of 6,000–8,000; trim order is recorded but not applied because the rubric is unconfirmed (Q-001) | submission length | Yohannes (Q-001) | before submission if the limit is firm |
| MS MARCO 50K subset and embeddings were never built (T-033); the semantic series is closed as an exclusion, not a lost run | semantic realism claim | not planned in this sprint | recorded in `data/README.md`, §7.4, D-017 |
| No hypothesis test is reported and no iso-recall interpolation exists because the design has a single pre-registered parameter point (Q-008 open) | statistical claims | design decision, recorded in §4.6/§6.0 | settled |

## Scope at a glance

| Item | Decision |
|---|---|
| Measured core | PostgreSQL 19.0 + pgvector 1.0.0, MongoDB 9.0.9 Vector Search (local Atlas), Qdrant 1.20.3, FAISS 1.16.1 (library baseline) |
| Documented only | Redis 8.12.2, Milvus 3.0.7 |
| Primary dataset | SIFT1M, 128-d, official queries and exact L2 ground truth; 100K subset for one scaling point |
| Semantic dataset | 50K MS MARCO passages, 384-d `all-MiniLM-L6-v2` — not executed, recorded exclusion |
| Environment | GitHub-hosted `ubuntu-latest` runner via `.github/workflows/bench-core.yml` (D-021); one job, sequential runs, pinned versions, artifacts kept outside git history |

Scope is frozen by D-020 and re-checked at the Day-4 freeze (D-017). Changing a measured system or
the primary dataset needs a superseding `DECISIONS.md` row; it is not a silent edit.

## Definition of done for the sprint

1. A report of 6,000–8,000 words (rubric to confirm) with all 59 required components.
2. Every factual claim cited or measured; no `⟦TBD⟧` left in the body.
3. A reproducible harness, pinned environment, raw results and a code map.
4. RQ1–RQ4 answered explicitly in §8.2.
5. Contribution ledger and AI-use statement complete.
6. `python scripts/check_repo.py` prints `PASS` on `main`.
7. Submission confirmed and archived (T-048, still blocked on the portal/rubric).
