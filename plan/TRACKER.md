# TRACKER — every task, one view

**Updated:** 2026-12-17 · **Sprint:** 14–20 December 2026 · **Freeze:** end of Day 4

Status marks: `[ ]` free · `[~]` in progress · `[!]` blocked · `[?]` ready for review · `[x]` done · `[-]` dropped.

Rules: the **Owner** is accountable for quality; the **Worker** is the person currently doing it.
They are often the same. Anyone may help; takeover needs a reason in `DECISIONS.md` or the session
log. Update the row in the same pull request as the work. Evidence is a path, commit, run ID or URL.

| ID | Day | Task | Owner | Worker | Status | Deliverable | Evidence |
|---|---|---|---|---|---|---|---|
| T-001 | D1 | Repository foundation: layout, rules, tracker, sessions, checks | H | H | [x] | root files + `scripts/check_repo.py` | commit d269335; CI `check-repo` green; `main` protected |
| T-002 | D1 | Confirm rubric: deadline, length, template, citation style, AI policy | Y | Y | [!] | answers to Q-001…Q-004 | `DECISIONS.md` Q rows |
| T-003 | D1 | Freeze title, aim, RQ1–RQ4 and scope | Y | Y | [x] | §1.3 and scope table | `DECISIONS.md` D-020; `docs/report/01-introduction.md` §1.3 |
| T-004 | D1 | Source list v1: papers, official docs, dataset pages | H | H | [x] | 31 sources with IEEE entries | `sources/references.md` |
| T-005 | D1 | Start the verification log and evidence map | H | H | [x] | V-001…V-031, C-001…C-030 | `sources/verification-log.md` |
| T-006 | D1 | Data provenance: SIFT1M URL, size, licence, checksum plan | B | H | [x] | `data/README.md` SIFT1M row | `data/README.md`; downloaded 2026-12-14 from TEXMEX, archive SHA-256 `92f1270c…`, shape check 1,000,000x128 / 10,000 queries (helper run by H) |
| T-007 | D1 | Data provenance: MS MARCO subset and embedding model licence | H | H | [x] | `data/README.md` MS MARCO row | `data/README.md`; ref [32]; D-019 |
| T-008 | D1 | Pin the Docker environment and record host facts | B | H | [x] | `benchmark/docker-compose.yml`, `benchmark/env.lock` | env.lock filled from the benchmark host on 2026-12-14: i3-7100U (2C/4T), 11.6 GiB, SATA SSD, Ubuntu 24.04.5, kernel 7.0.0-44, Python 3.13.9, client pins, and image digests for pgvector pg19, qdrant v1.20.3 and MongoDB Atlas local; compose brings all three services up on loopback |
| T-009 | D1 | Session tool, contribution ledger, check scripts | H | H | [x] | `scripts/session.py` + ledger | this commit |
| T-010 | D2 | Draft Chapter 1 (five subsections) | Y | Y | [x] | `docs/report/01-introduction.md` | chapter draft; C-007, C-012–C-018, C-020–C-021, C-024–C-025, C-028–C-030, C-032, C-035, C-037, C-039–C-041, C-043–C-044; reviewer H ; H reviewed 2026-12-15 and applied one correction (§1.4 said three measured systems; D-016 made MongoDB measured, so it now says four); Y re-checks that paragraph |
| T-011 | D2 | Draft Chapter 2 (four subsections) | H | H | [?] | `docs/report/02-background.md` | chapter draft; C-043..C-047; Y reviewed 2026-12-14 (pass with findings); all six applied, awaiting re-check; 2026-12-17 gap paragraph corrected to four measured systems and a fixed-parameter comparison (iso-recall promise removed) |
| T-012 | D2 | Draft Chapter 3 (five subsections + Table 1) | H | H | [x] | `docs/report/03-database-technologies.md` | Table 1; C-048..C-050; N reviewed 2026-12-14 and corrected Redis and Milvus rows (#10); `docs/report/README.md` marks Chapter 3 `final` |
| T-013 | D2 | Harness skeleton: datasets, metrics, run IDs, JSONL writer | B | H | [x] | `benchmark/run.py`, `benchmark/common.py` | present since seed `d269335` and extended; used by all four pilots and every study run; owner B to confirm |
| T-014 | D2 | SIFT1M loader and exact L2 ground truth | B | H | [x] | `benchmark/datasets.py`, `scripts/make_ground_truth.py` | loader reads the real SIFT1M (1,000,000x128); two pilots used the 10K subset with recomputed exact top-10 (helper run by H) |
| T-015 | D2 | PostgreSQL + pgvector service and adapter | Y | Y | [x] | `benchmark/adapters/pgvector_adapter.py` | service + adapter validated live in WSL Docker: `pgvector/pgvector:pg19` (PostgreSQL 19.0, pgvector 1.0.0), HNSW/IVFFlat/cosine smoke recall 1.000, `python benchmark/test_pgvector_integration.py` PASS; compose volume moved to `/var/lib/postgresql` for PG18+; independently re-run by H on a second host 2026-12-14 with the same result; not a study result |
| T-016 | D2 | Qdrant service and adapter | B | H | [x] | `benchmark/adapters/qdrant_adapter.py` | `qdrant/qdrant:v1.20.3` live on port 6333; adapter built and queried in pilot `2026-12-14T18-02_…_r1`; collection size not measured (0 B) |
| T-017 | D2 | FAISS adapter and exact baseline | B | H | [x] | `benchmark/adapters/faiss_adapter.py` | adapter validated in the 10K pilot `2026-12-14T17-57_…` and in every FAISS study run; `IndexFlatL2` exact baseline is wired in the adapter; owner B to confirm |
| T-018 | D2 | Draft Chapter 4 (seven subsections) | B | H | [?] | `docs/report/04-algorithms.md` | full draft (seven subsections + Table 2) written by H as helper; cites [1]–[5], [7], [10], [16], [18], [20], [22], [24], [26], [27], [29]; H read-through 2026-12-17 corrected the ground-truth cross-check sentence, `nprobe` wording, the Table 1 reference and the filter-axis tense (README review notes); owner B signs off |
| T-019 | D3 | MongoDB local deployment and adapter | H | H | [x] | `benchmark/adapters/mongodb_adapter.py` | MongoDB 9.0.9 local Atlas; `type: vectorSearch` fix; smoke 2,000x128 recall@10 0.995 |
| T-020 | D3 | Pilot SIFT10K on pgvector, Qdrant, FAISS | B | H | [x] | pilot run IDs | all three done, labelled plumbing not study results: FAISS `…17-57…`, pgvector `…17-58…`, Qdrant `…18-02…`; Qdrant size reads 0 B (adapter gap) |
| T-021 | D3 | Verify exact ground truth against brute force | B | H | [x] | ground-truth check output | `scripts/make_ground_truth.py --verify-sample 200`: 200/200 top-100 sets identical to the official file (helper run by H) |
| T-022 | D3 | Draft Chapter 5 (six subsections) | B | H | [?] | `docs/report/05-methodology.md` | six subsections + Tables 3–6 written by H as helper; describes the procedure as executed; H read-through 2026-12-17 corrected the query-sample seed wording and rewrote host facts, sequencing, internal validity and reproducibility for the CI runner; owner B reviews |
| T-023 | D3 | MongoDB go/no-go decision | H | H | [x] | D-016 with reason | `DECISIONS.md` D-016: go, local Atlas MongoDB 9.0.9 |
| T-024 | D4 | Pilot analysis: recall, latency, failures | N | N | [x] | pilot tables | `results/processed/pilot.csv` (4 runs) and `pilot-summary.csv`; `scripts/process_results.py` v3 keeps pilot datasets out of the study tables; all four pilots valid, no failed query; Qdrant size 0 B and MongoDB 4096 B are adapter gaps, recorded in `results/README.md` |
| T-025 | D4 | Freeze the parameter grid and tuning budget | B | H | [x] | `benchmark/configs/grid.yaml` | grid file present; the shared core point is recorded in D-020 and Table 5; filter/concurrency selectivity values are in the grid file but were not executed; owner B to confirm |
| T-026 | D4 | Functional comparison matrix v1 | H | H | [?] | Table 9 rows | `docs/report/06-results.md` §6.4: Table 9, 12 capabilities × 6 systems; refs [39]–[72]; V-039–V-072; C-056–C-091 |
| T-027 | D4 | Redis 8 / Milvus documented sections (measure only if free) | N | N | [x] | system sections | `docs/research/systems.md` §4, §6; `docs/report/03-database-technologies.md` §3.2, §3.3, Table 1; [36]–[38]; V-036–V-038; C-052–C-055 |
| T-028 | D4 | Freeze scope; record any substitution | Y | H | [?] | D-017 | `DECISIONS.md` D-017 written 2026-12-17 at the Day-4 freeze (H as helper for Y): measured systems, datasets, index families, `k`, repetitions, exclusions and the CI host recorded; consolidates D-016/D-019/D-020/D-021 without changing them; owner Y confirms |
| T-029 | D5 | Core SIFT1M runs: pgvector, three repetitions | Y | Y | [x] | six run IDs | laptop runs `2026-12-15T03-51_pgvector_sift1m_hnsw_r1..r3` (`k`=10) and `2026-12-15T04-13_…` (`k`=100) are kept as evidence and superseded by D-021; the reported series is the CI run `50003338380` imported into `results/raw/` (six pgvector HNSW files, 2026-12-17) |
| T-030 | D5 | Core SIFT1M runs: Qdrant, three repetitions | B | B | [x] | six run IDs | laptop runs `2026-12-15T04-17_qdrant_sift1m_hnsw_r1..r3` (`k`=10) and `2026-12-15T04-23_…` (`k`=100) are kept as evidence and superseded by D-021; the reported series is the CI run `50003338380` imported into `results/raw/` (six Qdrant HNSW files, 2026-12-17) |
| T-031 | D5 | Core SIFT1M runs: FAISS, three repetitions | B | B | [x] | six run IDs | laptop runs `2026-12-14T21-00_faiss_sift1m_hnsw_r1..r3` (`k`=10) and `2026-12-14T21-12_…` (`k`=100) are kept as evidence and superseded by D-021; the reported series is the CI run `50003338380` imported into `results/raw/` (six FAISS HNSW files, 2026-12-17) |
| T-032 | D5 | Core SIFT1M runs: MongoDB, if go | H | H | [x] | six run IDs | reported six 1M repetitions (`k`=10 and 100) imported from GitHub Actions `bench-core` run `50003338380` (`2026-12-17T08-16_mongodb_sift1m_vector_r1..r3`, `08-19_…_r1..r3`); laptop runs kept as evidence only (D-021) |
| T-033 | D5 | MS MARCO 50K embedding and exact ground truth | H | H | [-] | 384-d vectors + GT | dropped at the Day-4 scope freeze (D-017): embeddings and ground truth were not built; the semantic series is excluded under T-034, recorded in `data/README.md` and §7.4; no semantic claim is made |
| T-034 | D5 | MS MARCO core runs, if ready | N | N | [x] | run IDs or exclusion note | exclusion recorded: no MS MARCO run ID in `results/raw/` because the 50K subset was never built (T-033 open); `data/README.md` MS MARCO status; `results/README.md` Missing runs table; §7.4 threat |
| T-035 | D5 | Results processing pipeline: percentiles, recall, iso-recall | N | N | [x] | `scripts/process_results.py` v2 (pure Python) | synthetic 14-run fixture outside the repo: valid/incomplete/failed/legacy headers, iso-recall and CIs checked; no real `results/raw/` yet |
| T-036 | D5 | Raw-results audit: no missing config or log | B | B | [~] | `results/README.md` audit table | `scripts/audit_results.py` runs clean on the 29 CI files (`files=29 valid=29 incomplete=0; problems=0; AUDIT PASS`) and `results/README.md` lists the CI run index, missing axes and deviations; H ran the audit as helper, owner B signs off |
| T-037 | D6 | Draft Chapter 6 with measured results | N | N | [x] | `docs/report/06-results.md` | Rewritten 2026-12-17 for the CI series by H: Table 7 all four systems at `k`=10/100, FAISS Flat exact baseline, repetition behaviour, Tables 8a–8d and the RQ2 partial answer; §6.2 originally written by N; every number traced to `results/processed/main.csv` and `runs.csv` |
| T-038 | D6 | Draft Chapter 7 (four subsections) | N | N | [x] | `docs/report/07-discussion.md` | Rewritten 2026-12-17 for the CI series by H from `main.csv`/`runs.csv`: transport and server-side work, `k`-axis deltas, Qdrant asynchronous-segment tail, CI build repeatability, decision-procedure numbers and the updated threats table; independent review still needed because H authored the draft |
| T-039 | D6 | Draft Chapter 8 (three subsections) | Y | H | [?] | `docs/report/08-conclusion.md` | complete draft (H as helper, 2026-12-17) from the CI series: measured findings paragraph, RQ1/RQ2/RQ4 in Table 11 and H1–H3 assessments (all partial, with the fixed-parameter vs iso-recall distinction); every number restates Chapter 6; owner Y and reviewer N review |
| T-040 | D6 | Abstract, keywords, title page, abbreviations | Y | Y | [?] | `docs/report/00-front-matter.md` | 204-word abstract written from the CI series by H as helper (no citations, abbreviations defined); title page filled with known fields (course code Q-002 open); body word count set to 19,822; keywords and abbreviation list present; owner Y to confirm |
| T-041 | D6 | Generate Figures 1–8 from processed data | N | N | [x] | `figures/` + `scripts/make_figures.py` | First generated 2026-12-15 (Figs 5, 5b, 7; Fig 6 skipped); regenerated 2026-12-17 for the CI series by H under T-041: Fig 5 and 5b plot the 1M HNSW rows (8 points), Fig 6 is a 100K-vs-1M scale comparison, Fig 7 plots the 1M resource rows; all four PDFs in `figures/`; conceptual Figs 1–4 and 8 are not drawn and not referenced in the chapters |
| T-042 | D6 | Reference check: every citation resolves, every source cited | H | H | [?] | V rows complete | `sources/verification-log.md` | audit 2026-12-14: 72 refs, 64 URLs rechecked (all 200), V-001–V-072 one row per ref, [8] cited in §3.3 so no ref is unused, no undefined citation in any chapter, final periods added to [6], [7], [9], [10], [12], [13], [14]; the method is recorded in the log |
| T-043 | D6 | Appendices A–D (config, results, queries, code map) | B | H | [?] | `docs/report/09-appendices.md` | Rewritten 2026-12-17 for the CI series by H: A.1 CI host, A.2 image tags, A.4 workflow commands, A.5 29-run index, A.6 deviations; B.2 per-run table from `runs.csv`, B.3 superseded-laptop exclusions, B.4 figure list; C query examples; D.2 CI costs, D.3 code map and Qdrant size caveat; owner B review |
| T-044 | D6 | Appendix E: contribution table and AI-use statement | Y | H | [?] | `docs/report/09-appendices.md` §E | drafted by H as helper 2026-12-17 from `contributions/LOG.csv`: roles for all four members, ownership/helper credits, honest distribution, AI-use statement; owner Y and reviewer All to check |
| T-045 | D6 | Assemble full draft v1 with cross-references | Y | H | [?] | `docs/report/full-draft.md` | `scripts/build_draft.py` assembles the chapters, generates the table of contents and figure/table lists, strips the drafting scaffolding and renumbers citations in order of first citation (D-011); regenerated 2026-12-17 (2,283 lines, ~27,443 words, 72 refs, 4 figures, 13 tables) with one `⟦TBD⟧` left: course code Q-002; owner Y final review |
| T-046 | D7 | Independent cross-review of all chapters | All | All | [~] | review notes | `docs/report/README.md` §Review notes: H has reviewed Ch 1 and done read-throughs of Ch 4–5; H ran a numeric consistency pass over the CI rewrite of Ch 6–8, the abstract and Appendices A/B/D on 2026-12-17 (one wording fix, no numeric change); independent review of Ch 6–7 and owner sign-off for Ch 4–5 remain open |
| T-047 | D7 | Final QA: numbers match tables, links resolve, PDF check | Y | H | [~] | QA checklist | `docs/report/README.md` §Final QA checklist refreshed 2026-12-17: every Table 7–8 row, abstract and Chapter 8 number re-checked against `results/processed/` (one wording fix); abstract, TOC/lists, RQ answers, appendices, contribution counts and validity checks updated; `audit_results.py` 29/29 valid and `check_repo.py` PASS; final PDF check waits on T-050 after the text is frozen |
| T-048 | D7 | Submit and archive the confirmation | Y | Y | [ ] | submission receipt in `docs/report/README.md` | — |
| T-049 | D7 | Mirror raw results and tag `v1.0` | H | H | [ ] | tag + checksums | `results/README.md` |
| T-050 | D7 | Compile the final submission deliverable: PDF + editable DOCX with cover page | Y | H | [ ] | `deliverables/trw-vector-db-study-report.pdf` (submit) + `.docx` (edit) | cover fields in `deliverables/cover.yaml`; source `docs/report/full-draft.md`; generated after the text is frozen (D-022) |

## Ownership summary

| Person | Primary tasks | Count |
|---|---|---|
| **Y** Yohannes | T-002, T-003, T-010, T-015, T-028, T-029, T-039, T-040, T-044, T-045, T-047, T-048, T-050 | 13 |
| **H** Hayredin | T-001, T-004, T-005, T-007, T-009, T-011, T-012, T-019, T-023, T-026, T-032, T-033, T-042, T-049 | 14 |
| **B** Bemnet | T-006, T-008, T-013, T-014, T-016, T-017, T-018, T-020, T-021, T-022, T-025, T-030, T-031, T-036, T-043 | 15 |
| **N** Nahom | T-024, T-027, T-034, T-035, T-037, T-038, T-041 | 7 |
| **All** | T-046 | 1 |

Counts are a guide, not a quota. If one person is overloaded, move a task at the stand-up and record
it; if one person is idle, take a `[ ]` task from the critical path.

## Blocked and at risk

| Task | Blocker | Owner | Fallback |
|---|---|---|---|
| T-032, T-029–T-031 | resolved 2026-12-17: the CI series (run `50003338380`) completed and the artifact was imported; laptop files superseded under D-021 | H | — |
| T-033, T-034 | embedding 50K passages takes longer than expected | H | use 10K passages as a semantic example, or drop to SIFT1M only |
| T-033 | MS MARCO 50K subset and embeddings were not built; closed as an exclusion in T-034 | H | no semantic series in this sprint; stated in data/README.md and §7.4 |
| T-002 | instructor has not answered | Y | proceed with stated assumptions, mark them in §5.4 and §7.4 |
| T-050 | waits for the frozen final text and figures (T-045/T-047); course code Q-002 still open | Y | build the PDF/DOCX from the assembled draft with placeholders clearly marked only where an answer is truly unavailable |
