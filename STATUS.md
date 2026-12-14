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
| Core reference set opened and metadata checked (papers + official docs) | `sources/verification-log.md` V-001…V-031 |
| Technical fact sheets for the candidate systems drafted from official documentation | `docs/research/systems.md` |
| Algorithm and metric dossiers drafted from primary papers | `docs/research/algorithms.md`, `docs/research/datasets-and-metrics.md` |
| Benchmark protocol v1 drafted (not yet piloted) | `docs/methods/benchmark-protocol.md` |
| Report chapter scaffolds created with the 61 components mapped | `docs/report/README.md` |
| PostgreSQL + pgvector service and adapter validated live (PG 19.0, pgvector 1.0.0; HNSW, IVFFlat, cosine) | `benchmark/docker-compose.yml`; `benchmark/test_pgvector_integration.py` PASS |
| Title, aim, objectives, RQ1–RQ4 and initial scope frozen for the sprint | `DECISIONS.md` D-020; `docs/report/01-introduction.md` §1.3 |
| CI check and secret scan implemented | `scripts/check_repo.py`, `scripts/scan_secrets.py` |

> The fact sheets and dossiers are **drafts**: every fact carries a citation, but none has been
> independently reviewed yet. Draft status is marked in `docs/report/README.md`.

## In progress

| Work | Worker | Where it stopped | Next action |
|---|---|---|---|
| Reference verification | H | 31 sources logged | review entries against the report text on D2 (T-004) |
| System fact sheets | H | six systems drafted | add the functional comparison rows on D4 |
| Benchmark protocol | B | v1 drafted | pilot on SIFT10K on D3 |
| Chapter 1 draft | Y | complete draft, source-mapped; no measured numbers | Hayredin review (T-010 `[?]`) |

## Blocked

| Blocker | Blocks | Who can unblock | Needed by |
|---|---|---|---|
| Instructor's exact submission time, rubric, word limit, citation style and AI policy not confirmed | final scope, abstract, Appendix E | Yohannes (instructor contact) | Day 1, 2026-12-14 |
| Team invitations not yet accepted | branch protection, PR review, CI on team PRs | `jov1523`, `varus860`, `nahoom-sh` | Day 2, 2026-12-15 |
| MongoDB Atlas local image and `mongot` availability not yet tested on the lab machine | MongoDB measured runs; fallback may be Redis 8 | H | Day 3, 2026-12-16 |
| Dataset download size and disk budget for SIFT1M + MS MARCO subset not yet measured | harness pilot | B | Day 2, 2026-12-15 |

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
