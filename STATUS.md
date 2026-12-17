# STATUS — current state

**Updated:** 2026-12-17 (Day 4) · **Next gate:** end of Day 4, 2026-12-17 · **Submission:** 2026-12-20, 23:59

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
| Title, aim, objectives, RQ1–RQ4 and initial scope frozen for the sprint | `DECISIONS.md` D-020; `docs/report/01-introduction.md` §1.3 |
| SIFT1M downloaded and verified (1,000,000 × 128, 10,000 queries; archive and file SHA-256 recorded); official ground truth cross-checked 200/200 on laptop, tie-aware check merged after the runner hit a distance tie | `data/README.md`; `scripts/make_ground_truth.py`; T-006, T-021 |
| Four-system 10K pilot through the full harness → processed tables (plumbing only, not study results) | `results/processed/pilot*.csv`; `results/README.md`; T-016, T-020, T-024 |
| Results and figure scripts: bootstrap query-level CIs, iso-recall, scaling/filter aggregates, input-hash manifest; figures from processed tables, empty axes skipped rather than drawn | `scripts/process_results.py`; `scripts/make_figures.py`; `results/README.md`; `figures/README.md` |
| **D-021**: the reported measurement series is run on a GitHub-hosted `ubuntu-latest` runner through `.github/workflows/bench-core.yml`; the laptop series is kept as evidence and excluded from processed tables | `DECISIONS.md` D-021; `.github/workflows/bench-core.yml`; `scripts/hdf5_to_fvecs.py` |
| **Reported CI series imported**: GitHub Actions run `50003338380` completed green (38 min 46 s); the artifact's 29 raw JSONL files, `runner-host.txt` and 13 per-configuration logs are in `results/raw/` and `results/ci-50003338380/`; the 26 laptop raw files are kept unedited under `results/raw/superseded-laptop-2026-12-15/` and excluded (D-021) | `.github/workflows/bench-core.yml`; `results/processed/main.csv` (13 aggregates); `scripts/audit_results.py` → 29/29 valid, AUDIT PASS; `benchmark/env.lock`; `results/README.md` |
| Conceptual Figs 1–4 and 8 drawn with `scripts/make_conceptual_figures.py` (pipeline, technology landscape, index concepts, benchmark workflow, decision tree), rendered/inspected and referenced with standalone captions in §2.1, §3.5, §4.2–§4.3, §5.4 and §7.3.1; data-figure prose references added in Chapter 6; `figures/README.md`, Appendix B.4 and the QA checklist updated | `figures/fig-01-semantic-search-pipeline.pdf`; `figures/fig-02-technology-landscape.pdf`; `figures/fig-03-index-concepts.pdf`; `figures/fig-04-benchmark-workflow.pdf`; `figures/fig-08-decision-tree.pdf`; `scripts/make_conceptual_figures.py`; `docs/report/02-background.md`; `docs/report/03-database-technologies.md`; `docs/report/04-algorithms.md`; `docs/report/05-methodology.md`; `docs/report/07-discussion.md`; T-041, T-047 |
| Chapters 5–8, Appendices A/B/D, the abstract and figures 5/5b/6/7 rewritten from the CI series: Table 7 (all four systems, `k`=10/100), FAISS Flat exact baseline, Table 8a axes, 8b `k` axis, 8c 100K subset, 8d resources, RQ1–RQ4 and H1–H4 answered; Fig. 6 repurposed as the 100K-vs-1M scale comparison | `docs/report/05-methodology.md`–`09-appendices.md`; `docs/report/00-front-matter.md` (204-word abstract; body 19,822 words); `figures/`; `scripts/make_figures.py`; `figures/README.md` |
| Chapters 1–8 drafted; Chapter 3 `final` after N's corrections; front-matter figure and table captions aligned with the chapters | `docs/report/`; `docs/report/README.md`; T-010–T-012, T-018, T-022, T-026, T-037–T-039 |
| Chapter 4 and Chapter 5 read-through (H, 2026-12-17): corrected an unsupported "two independent implementations" ground-truth sentence, `nprobe` wording, the Table 1 reference, the filter-axis tense and the query-sample seed wording | `docs/report/04-algorithms.md`; `docs/report/05-methodology.md`; `docs/report/README.md` review notes |
| Chapter 8 complete draft (Y's task, H as helper): measured findings, RQ1/RQ2/RQ4 answers in Table 11, H1–H4 assessments (all partial) and future work, every number restating Chapter 6 | `docs/report/08-conclusion.md`; T-039 |
| Appendices A–E drafted for the CI series: A host/commands/29-run index/deviations, B per-run table/exclusions/figures, C query examples, D costs/code map, E contributions (49 H rows, 1,575 timed minutes) and truthful AI-use statement; Appendix F omitted as optional | `docs/report/09-appendices.md`; T-043, T-044 |
| Full-draft assembler: concatenates chapters, generates table of contents and figure/table lists, strips drafting scaffolding, renumbers citations in order of first citation (D-011), and fails on unresolved or uncited references | `scripts/build_draft.py`; `docs/report/full-draft.md`; T-045 |
| Front-matter abbreviation list checked against the body (four entries that never appear removed, body abbreviations added) | `docs/report/00-front-matter.md` §6 |
| Report status table and length ledger refreshed for the CI rewrite; body is 19,822 words against the unconfirmed 6,000–8,000 working assumption | `docs/report/README.md` |
| Sprint day files `D1`–`D7` synced with the tracker: every task table has Worker/Status/evidence columns, gate checkboxes reflect evidence (unverified items left open with reasons), and the figure list shows what exists | `plan/sprint/D1.md`–`D7.md`; `plan/README.md`; `plan/TRACKER.md` |

> The fact sheets and dossiers are **drafts**: every fact carries a citation, but none has been
> independently reviewed yet. Draft status is marked in `docs/report/README.md`.

## In progress

| Work | Worker | Where it stopped | Next action |
|---|---|---|---|
| Chapter 6 and Chapter 7 review | Bemnet (Ch 6), independent (Ch 7) | both chapters rewritten from the CI series by H, who authored §6.1/§6.3/§6.5 and §7.1–7.4, so their review cannot be H's | review every number against `results/processed/`, then move to `final` |
| Chapter 4 and Chapter 5 owner review | Bemnet | H's read-through corrections applied 2026-12-17; owner has not signed off | owner reviews and either signs off or lists findings |
| Final text freeze and cross-review (T-046, T-047) | All / Y | full draft regenerated from the CI series with 1 `⟦TBD⟧` left (course code Q-002); Chapters 4–6 owner/reviewer sign-off and independent Ch 7 review still open | review notes in `docs/report/README.md`, resolve Q-002, then freeze before T-050 compiles the PDF/DOCX |

## Blocked

| Blocker | Blocks | Who can unblock | Needed by |
|---|---|---|---|
| Instructor's exact submission time, rubric, word limit, citation style, template and AI policy not confirmed (Q-001…Q-006, Q-008) | final title page, trim to rubric length, abstract format, submission record | Yohannes (instructor contact) | as soon as possible |
| Bemnet has not started a session yet; T-033/T-036, the reviews of Chapters 4–6 and Table 9 sit with him | owner sign-offs, raw-results audit | Bemnet | before the freeze |
| Report body is 19,822 words against a working assumption of 6,000–8,000; trim order is recorded but not applied because the rubric is unconfirmed | submission length | Yohannes (Q-001) | Day 5–6 |
| MS MARCO 50K subset and embeddings were never built (T-033); the semantic series is closed as an exclusion, not a lost run | semantic realism claim | not planned in this sprint | recorded in `data/README.md`, §7.4 |
| No hypothesis test is reported and no iso-recall interpolation exists because the design has a single pre-registered parameter point (Q-008 open) | statistical claims | design decision, recorded in §4.6/§6.0 | settled |

## Scope at a glance

| Item | Decision |
|---|---|
| Measured core | PostgreSQL 19.0 + pgvector 1.0.0, MongoDB 9.0.9 Vector Search (local Atlas), Qdrant 1.20.3, FAISS 1.16.1 (library baseline) |
| Documented only | Redis 8.12.2, Milvus 3.0.7 |
| Primary dataset | SIFT1M, 128-d, official queries and exact L2 ground truth; 100K subset for one scaling point |
| Semantic dataset | 50K MS MARCO passages, 384-d `all-MiniLM-L6-v2` — not executed, recorded exclusion |
| Environment | GitHub-hosted `ubuntu-latest` runner via `.github/workflows/bench-core.yml` (D-021); one job, sequential runs, pinned versions, artifacts kept outside git history |

Scope is frozen by D-020. Changing a measured system or the primary dataset needs a superseding
`DECISIONS.md` row; it is not a silent edit.

## Definition of done for the sprint

1. A report of 6,000–8,000 words (rubric to confirm) with all 59 required components.
2. Every factual claim cited or measured; no `⟦TBD⟧` left in the body.
3. A reproducible harness, pinned environment, raw results and a code map.
4. RQ1–RQ4 answered explicitly in §8.2.
5. Contribution ledger and AI-use statement complete.
6. `python scripts/check_repo.py` prints `PASS` on `main`.
