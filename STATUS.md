# STATUS — current state

**Updated:** 2026-12-14 (Day 1) · **Next gate:** Day 2, 2026-12-15 · **Submission:** 2026-12-20, 23:59

This file answers three questions only: what is **done**, what is **in progress**, what is
**blocked**. The task-level view is [`plan/TRACKER.md`](plan/TRACKER.md); the reasons are in
[`DECISIONS.md`](DECISIONS.md).

## Done

| What | Evidence |
|---|---|
| GitHub repository created, private, four members with write access | <https://github.com/Hayredin950/trw-vector-db-study> |
| Root layout, rules, agent checklist, glossary, tracker, session system, conflict playbook and safe-sync tool | commit `d269335` |
| CI `check-repo` green on `main`; `main` requires a PR, a green check, 0 approvals, no force-push, no deletion | run 49244950520; branch protection API |
| Original 21-day plan and 61-component section list archived read-only | `sources/original-brief/` |
| Core reference set opened and metadata checked (papers + official docs) | `sources/verification-log.md` V-001…V-072 |
| Technical fact sheets for the candidate systems drafted from official documentation | `docs/research/systems.md` |
| Algorithm and metric dossiers drafted from primary papers | `docs/research/algorithms.md`, `docs/research/datasets-and-metrics.md` |
| Benchmark protocol v1 drafted (not yet piloted) | `docs/methods/benchmark-protocol.md` |
| Redis 8 and Milvus documented coverage checked; Redis vector sets separated from Redis Search; Milvus filtering and hybrid search given their own citations; Chapter 3 peer review signed off | `docs/research/systems.md` §4, §6; `docs/report/03-database-technologies.md`; [36]–[38]; V-036–V-038; C-052–C-055 |
| Report chapter scaffolds created with the 61 components mapped | `docs/report/README.md` |
| PostgreSQL + pgvector service and adapter validated live (PG 19.0, pgvector 1.0.0; HNSW, IVFFlat, cosine), then re-run independently on a second host | `benchmark/docker-compose.yml`; `benchmark/test_pgvector_integration.py` PASS twice |
| Title, aim, objectives, RQ1–RQ4 and initial scope frozen for the sprint | `DECISIONS.md` D-020; `docs/report/01-introduction.md` §1.3 |
| Results pipeline upgraded to the promised tables: bootstrap query-level CIs, iso-recall at 0.90/0.95, scaling and filter aggregates, input-hash manifest; pure Python, no numpy | `scripts/process_results.py`; `results/README.md`; synthetic fixture outside the repo (14 runs covering valid, incomplete, failed and legacy headers) |
| Figure script ready for data: Figs 5, 5b, 6 and 7 from processed tables; skips empty inputs and one-point concurrency series | `scripts/make_figures.py`; `figures/README.md` |
| CI check and secret scan implemented | `scripts/check_repo.py`, `scripts/scan_secrets.py` |
| Chapter 2 drafted (4 subsections, ~1,580 body words) and merged | `docs/report/02-background.md`; commit `0f7ea9b`; C-043…C-047 |
| Chapter 3 drafted (5 subsections + Table 1) and merged | `docs/report/03-database-technologies.md`; commit `a9c0794`; C-048…C-050 |
| Data licences recorded for MS MARCO and SIFT1M, with the fixed 50K/500 selection rule | `data/README.md`; ref [32]; D-019 |
| MongoDB local Atlas deployment tested: MongoDB 9.0.9, `$vectorSearch` works, adapter smoke test recall@10 0.995 on 2,000 synthetic vectors | D-016; `benchmark/adapters/mongodb_adapter.py`; T-019, T-023 |
| SIFT1M downloaded and verified (1,000,000 × 128, 10,000 queries; archive and file SHA-256 recorded) | `data/README.md` checksum block; T-006 (helper run by H, owner B) |
| Official SIFT1M ground truth cross-checked against brute force: 200/200 queries identical top-100 | `scripts/make_ground_truth.py --verify-sample 200`; T-021 |
| Four-system pilot on a 10K subset through the full harness → processed tables (plumbing only, not study results) | `results/raw/2026-12-14T17-57_faiss…`, `…17-58_pgvector…`, `…18-02_qdrant…`, `…18-05_mongodb…`; `results/processed/`; T-016, T-020, T-032 partial |
| Qdrant 1.20.3 service and adapter validated live (HNSW pilot, recall@10 1.000) | `benchmark/adapters/qdrant_adapter.py`; T-016 |
| Chapter 3 reviewer corrections merged and chapter marked `final` | commit `31dd88f`; `docs/report/README.md` |
| Functional comparison matrix v1: Table 9 covers 12 capabilities across the six systems, every cell cited to opened documentation | `docs/report/06-results.md` §6.4; refs [39]–[72]; V-039–V-072; C-056–C-091; T-026 |

> The fact sheets and dossiers are **drafts**: every fact carries a citation, but none has been
> independently reviewed yet. Draft status is marked in `docs/report/README.md`.

## In progress

| Work | Worker | Where it stopped | Next action |
|---|---|---|---|
| Reference verification | H | 72 sources logged, 91 claim rows | re-check every citation in the draft chapters (T-042) |
| System fact sheets | H | six systems drafted; Table 1 merged in Chapter 3; Table 9 drafted (T-026 `[?]`) | B reviews Table 9 |
| Benchmark protocol | B | v1 drafted; four-system 10K pilot done | fix the two size gaps, then the D5 core runs |
| Chapter 1 draft | Y | complete draft, source-mapped; no measured numbers | Hayredin review (T-010 `[?]`) |
| Chapter 2 and 3 review | Y / N | Y's six Chapter 2 findings are applied; Chapter 3 corrections merged with N's sign-off | Y re-checks Chapter 2, then both chapters can move to `final` |
| Figures | N | script ready for Figs 5–7 | generate once `results/processed/main.csv` has real runs (T-041) |

## Blocked

| Blocker | Blocks | Who can unblock | Needed by |
|---|---|---|---|
| Instructor's exact submission time, rubric, word limit, citation style and AI policy not confirmed | final scope, abstract, Appendix E | Yohannes (instructor contact) | Day 1, 2026-12-14 |
| Bemnet has not started a session yet; T-008, T-013, T-016–T-018, T-022, T-025, T-030, T-031, T-036, T-043 and the D5 Qdrant/FAISS runs sit with him | Qdrant adapter and pilot, DataFrame-shaped Chapters 4–5, D5 core runs | `varus860` (Bemnet) | Day 2, 2026-12-15 |
| SIFT1M archive is 168,280,445 B and extract is ~0.73 GB; the 1M-vector RAM envelope is still untested | T-029–T-032 at 1M (`Q-007`) | B / Y | Day 4, 2026-12-17 |

## Scope at a glance

| Item | Decision |
|---|---|
| Measured core | PostgreSQL + pgvector, Qdrant, FAISS (library baseline) |
| Measured if installable by D3 | MongoDB Vector Search (local Atlas or self-managed `mongot`) |
| Documented, measured only if time permits | Redis 8 vector sets, Milvus |
| Primary dataset | SIFT1M, 128-d, official queries and exact L2 ground truth |
| Semantic dataset | 50K MS MARCO passages, 384-d `all-MiniLM-L6-v2`, if embeddings finish by D4 |
| Environment | single node, CPU, Docker, pinned versions |

Scope is frozen at the end of Day 4. Changing a measured system or the primary dataset after that
needs a `DECISIONS.md` row; it is not a silent edit.

## Definition of done for the sprint

1. A report of 6,000–8,000 words (rubric to confirm) with all 59 required components.
2. Every factual claim cited or measured; no `⟦TBD⟧` left in the body.
3. A reproducible harness, pinned environment, raw results and a code map.
4. RQ1–RQ4 answered explicitly in §8.2.
5. Contribution ledger and AI-use statement complete.
6. `python scripts/check_repo.py` prints `PASS` on `main`.
