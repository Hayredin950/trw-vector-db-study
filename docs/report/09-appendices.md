# Appendices

> **Status:** Appendices A–E reviewed for the reported CI series (D-021, Actions run
> `50003338380`) and the ledger; Appendix F is omitted as optional. Appendix C was drafted by H; A,
> B, D and E were rewritten for the CI host by H, and Y reviewed Appendix A and updated Appendix E on
> 2026-12-19. Only include what is referenced from the main text. An appendix is evidence, not a dump.

## Appendix A — System configuration and benchmark commands

Owner: Bemnet. Worker: Hayredin. Reviewer: Yohannes. Every value here is read off the machine that ran
the benchmarks, not copied from a vendor page.

### A.1 Host

| Item | Value |
|---|---|
| Machine | GitHub Actions hosted runner `runnervm5g69j`, Azure VM, runner image `ubuntu26 20261129.15.1` |
| CPU | Intel Xeon Platinum 8573C, 4 logical CPUs |
| RAM | 15.6 GiB |
| Disk | 145 GB root filesystem, 87 GB free at the start (41 % used) |
| OS / kernel | Ubuntu 26.04.1 LTS, Linux 7.0.0-1020-azure |
| Python / Docker | 3.13.18 / 29.4.2 (build 055a478) |
| Topology | one node; every server, every client and the benchmark process share the host |

The machine is a shared 4-vCPU virtual machine, not a dedicated benchmark server. Absolute latencies
are properties of this host. The comparison is still fair because every system ran on the same host,
one configuration at a time, with no other benchmark process running; the host facts are preserved
verbatim in `results/ci-50003338380/runner-host.txt`. The earlier laptop host is described in
`benchmark/env.lock` only as the superseded series (D-021).

### A.2 Software and images

| Component | Version | Pin |
|---|---|---|
| PostgreSQL / pgvector | 19.0 (Debian 19.0-2.pgdg13+1) / 1.0.0 | tag `pgvector/pgvector:pg19` |
| MongoDB Atlas local | 9.0.9 | tag `mongodb/mongodb-atlas-local:latest` |
| Qdrant | 1.20.3 server | tag `qdrant/qdrant:v1.20.3` |
| FAISS | 1.16.1 (CPU) | `faiss-cpu==1.16.1` in `benchmark/requirements.txt` |
| Redis / Milvus | 8.12.2 / 3.0.7 | documented only, never started |
| Clients | installed from `benchmark/requirements.txt` (`numpy>=1.26,<3`, `psycopg>=3.2,<4`, `qdrant-client>=1.12,<2`, `pymongo>=4.8,<5`, `PyYAML>=6,<7`, `matplotlib>=3.8,<4`) | `benchmark/env.lock` |

The versions above come from every raw header and the workflow logs. Image digests and exact resolved
client-library versions were not captured by the workflow and are not claimed in `benchmark/env.lock`.
Containers bind to loopback only (`127.0.0.1:5433`, `127.0.0.1:6333`, `127.0.0.1:27018`); the MongoDB
URI needs `?directConnection=true`.

### A.3 Index definition per system

One parameter point was pre-registered for all four systems (`DECISIONS.md` D-020): graph degree 16,
build breadth 64, query breadth 160, and `numCandidates` 200 for the one system that exposes a
candidate list instead of a query breadth.

**Table A.1.** Index definition as sent to each system.

| System | Index | Build parameters | Query parameters | Table/collection |
|---|---|---|---|---|
| PostgreSQL + pgvector | HNSW, `vector_l2_ops` | `m = 16`, `ef_construction = 64`, `maintenance_work_mem = 1GB` | `hnsw.ef_search = 160` | `trw_items (id bigint, embedding vector(128))`, dropped and recreated per run |
| MongoDB Atlas | `vectorSearch` index, `euclidean` | default Lucene HNSW; `numDimensions = 128` | `numCandidates = 200`, `limit = k` | collection `items` in database `trw`, index `vector_index`; dropped and recreated per run |
| Qdrant | HNSW, `Distance.EUCLID` | `m = 16`, `ef_construct = 64` (built during upsert) | `hnsw_ef = 160` | collection `trw_items`, recreated per run |
| FAISS | `IndexHNSWFlat(128, 16, METRIC_L2)` | `efConstruction = 64` | `efSearch = 160` | in-process; index serialized to a temporary directory to measure size |

MongoDB does not expose graph degree or build breadth in the index definition, so the shared point is
enforced only on the query side (`numCandidates`); the report says so rather than implying the two
build parameters were matched.

### A.4 Exact commands

```bash
# data and ground truth (once; the workflow performs SHA-256 checks on every file)
python scripts/download_data.py --dataset sift1m
python scripts/make_ground_truth.py --verify-sample 200

# one configuration: warm-up, repetitions, recall, raw JSONL
python benchmark/run.py --config benchmark/configs/sift1m-pgvector-hnsw.yaml --data-dir "$HOME/trw-data"

# aggregate and plot
python scripts/process_results.py
python scripts/make_figures.py
```

The reported series ran the 13 configurations sequentially through
`.github/workflows/bench-core.yml` (`series=all`, Actions run `50003338380`); the workflow starts the
three containers once, verifies the data hashes and the 200-query ground-truth sample, invokes the
same `benchmark/run.py` command per configuration, uploads the raw files and logs as an artifact, and
never writes to the repository. `run.py` loads the dataset, builds the index once, runs 100 untimed
warm-up calls on the first 100 queries of the sample, then runs all 1,000 sampled queries in each
repetition and writes one immutable JSONL file per repetition into `results/raw/`. A run id is a UTC
timestamp, so re-running a config never overwrites an earlier result.

### A.5 Run index

Generated from `results/processed/runs.csv`; all 29 files in `results/raw/` are valid runs from the
GitHub Actions artifact (2026-12-17). The superseded laptop files in
`results/raw/superseded-laptop-2026-12-15/` are not listed here.

| Run ID | System | Dataset | Index | `k` | Rep | Status |
|---|---|---|---|---|---|---|
| `2026-12-17T07-46_faiss_sift1m_hnsw_r1` | faiss | sift1m | hnsw | 10 | 1 | valid |
| `2026-12-17T07-46_faiss_sift1m_hnsw_r2` | faiss | sift1m | hnsw | 10 | 2 | valid |
| `2026-12-17T07-46_faiss_sift1m_hnsw_r3` | faiss | sift1m | hnsw | 10 | 3 | valid |
| `2026-12-17T07-47_faiss_sift1m_hnsw_r1` | faiss | sift1m | hnsw | 100 | 1 | valid |
| `2026-12-17T07-47_faiss_sift1m_hnsw_r2` | faiss | sift1m | hnsw | 100 | 2 | valid |
| `2026-12-17T07-47_faiss_sift1m_hnsw_r3` | faiss | sift1m | hnsw | 100 | 3 | valid |
| `2026-12-17T07-57_pgvector_sift1m_hnsw_r1` | pgvector | sift1m | hnsw | 10 | 1 | valid |
| `2026-12-17T07-58_pgvector_sift1m_hnsw_r2` | pgvector | sift1m | hnsw | 10 | 2 | valid |
| `2026-12-17T07-58_pgvector_sift1m_hnsw_r3` | pgvector | sift1m | hnsw | 10 | 3 | valid |
| `2026-12-17T08-09_pgvector_sift1m_hnsw_r1` | pgvector | sift1m | hnsw | 100 | 1 | valid |
| `2026-12-17T08-09_pgvector_sift1m_hnsw_r2` | pgvector | sift1m | hnsw | 100 | 2 | valid |
| `2026-12-17T08-09_pgvector_sift1m_hnsw_r3` | pgvector | sift1m | hnsw | 100 | 3 | valid |
| `2026-12-17T08-11_qdrant_sift1m_hnsw_r1` | qdrant | sift1m | hnsw | 10 | 1 | valid |
| `2026-12-17T08-11_qdrant_sift1m_hnsw_r2` | qdrant | sift1m | hnsw | 10 | 2 | valid |
| `2026-12-17T08-11_qdrant_sift1m_hnsw_r3` | qdrant | sift1m | hnsw | 10 | 3 | valid |
| `2026-12-17T08-12_qdrant_sift1m_hnsw_r1` | qdrant | sift1m | hnsw | 100 | 1 | valid |
| `2026-12-17T08-13_qdrant_sift1m_hnsw_r2` | qdrant | sift1m | hnsw | 100 | 2 | valid |
| `2026-12-17T08-13_qdrant_sift1m_hnsw_r3` | qdrant | sift1m | hnsw | 100 | 3 | valid |
| `2026-12-17T08-16_mongodb_sift1m_vector_r1` | mongodb | sift1m | vector | 10 | 1 | valid |
| `2026-12-17T08-16_mongodb_sift1m_vector_r2` | mongodb | sift1m | vector | 10 | 2 | valid |
| `2026-12-17T08-16_mongodb_sift1m_vector_r3` | mongodb | sift1m | vector | 10 | 3 | valid |
| `2026-12-17T08-19_mongodb_sift1m_vector_r1` | mongodb | sift1m | vector | 100 | 1 | valid |
| `2026-12-17T08-19_mongodb_sift1m_vector_r2` | mongodb | sift1m | vector | 100 | 2 | valid |
| `2026-12-17T08-19_mongodb_sift1m_vector_r3` | mongodb | sift1m | vector | 100 | 3 | valid |
| `2026-12-17T08-20_faiss_sift1m-100000_hnsw_r1` | faiss | sift1m-100000 | hnsw | 10 | 1 | valid |
| `2026-12-17T08-20_pgvector_sift1m-100000_hnsw_r1` | pgvector | sift1m-100000 | hnsw | 10 | 1 | valid |
| `2026-12-17T08-20_qdrant_sift1m-100000_hnsw_r1` | qdrant | sift1m-100000 | hnsw | 10 | 1 | valid |
| `2026-12-17T08-21_faiss_sift1m_flat_r1` | faiss | sift1m | flat | 100 | 1 | valid |
| `2026-12-17T08-21_mongodb_sift1m-100000_vector_r1` | mongodb | sift1m-100000 | vector | 10 | 1 | valid |

### A.6 Deviations

The deviations that touch the reported series are recorded in `results/README.md` §Deviations with
the run IDs they affect: the 100K subset and FAISS Flat rows ran once rather than three times (D-017),
Qdrant repetitions 1–3 differ because segments optimise asynchronously, and MongoDB's first
repetition carries a settling tail after the Atlas index reports `READY`. There are no incomplete,
invalid or failed files in the reported raw set; every run exited 0 and every file has a header,
1,000 measured query records (the first 100 queries of the sample had also been issued during
untimed warm-up) and a footer. The superseded laptop series, retained for audit only, contained one
incomplete file (`2026-12-14T20-00_mongodb_sift1m_vector_r1`, 108 of 1,000 queries) and four 10K
pilot files; none is used in any statistic.

## Appendix B — Full results, additional figures and statistical tests

Owner: Nahom. Worker: Hayredin. Reviewer: Bemnet. Nothing in this appendix is hand-typed: the per-run
table is generated from `results/raw/` and `results/processed/runs.csv` by `scripts/process_results.py`,
and the figures are generated by `scripts/make_figures.py`.

### B.1 How the numbers were produced

Each `benchmark/run.py` invocation writes one immutable JSONL file per repetition into
`results/raw/`. `scripts/process_results.py` reads those files and writes `results/processed/`:

- `runs.csv` — one row per raw file with its status (`valid`, `incomplete`, `invalid` or `failed`);
- `main.csv` — one aggregate per system × index × `k` × parameter set;
- `scaling.csv`, `filters.csv`, `iso-recall.csv` — the RQ2 axes, empty where no run carries the field;
- `pilot.csv`, `pilot-summary.csv` — the 10K plumbing runs, kept out of `main.csv`.

### B.2 Per-run results

Generated from `results/processed/runs.csv` (29 valid files from Actions run `50003338380`). A dash
means the adapter did not record that quantity (FAISS has no separate ingest stage; Qdrant's client
reports 0 B for collection size and the CI run did not measure the container filesystem separately).

| Run ID | System | Dataset (`n`) | Index | `k` | Rep | Recall | p50 ms | p95 ms | p99 ms | QPS | Build s | Ingest s | Size B | Peak RSS B |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `2026-12-17T07-46_faiss_sift1m_hnsw_r1` | faiss | sift1m (1,000,000) | hnsw | 10 | 1 | 0.9845 | 0.336 | 0.398 | 0.446 | 2832.345 | 49.77 | — | 656258362 | 1279741952 |
| `2026-12-17T07-46_faiss_sift1m_hnsw_r2` | faiss | sift1m (1,000,000) | hnsw | 10 | 2 | 0.9845 | 0.329 | 0.386 | 0.408 | 2912.172 | 49.77 | — | 656258362 | 1279741952 |
| `2026-12-17T07-46_faiss_sift1m_hnsw_r3` | faiss | sift1m (1,000,000) | hnsw | 10 | 3 | 0.9845 | 0.33 | 0.393 | 0.485 | 2874.521 | 49.77 | — | 656258362 | 1279741952 |
| `2026-12-17T07-47_faiss_sift1m_hnsw_r1` | faiss | sift1m (1,000,000) | hnsw | 100 | 1 | 0.94308 | 0.369 | 0.432 | 0.486 | 2377.057 | 49.522 | — | 656258362 | 1279614976 |
| `2026-12-17T07-47_faiss_sift1m_hnsw_r2` | faiss | sift1m (1,000,000) | hnsw | 100 | 2 | 0.94308 | 0.367 | 0.428 | 0.453 | 2393.62 | 49.522 | — | 656258362 | 1279614976 |
| `2026-12-17T07-47_faiss_sift1m_hnsw_r3` | faiss | sift1m (1,000,000) | hnsw | 100 | 3 | 0.94308 | 0.371 | 0.444 | 0.526 | 2339.535 | 49.522 | — | 656258362 | 1279614976 |
| `2026-12-17T07-57_pgvector_sift1m_hnsw_r1` | pgvector | sift1m (1,000,000) | hnsw | 10 | 1 | 0.9906 | 18.155 | 22.64 | 24.036 | 56.871 | 556.704 | 69.535 | 1427898368 | 1068589056 |
| `2026-12-17T07-58_pgvector_sift1m_hnsw_r2` | pgvector | sift1m (1,000,000) | hnsw | 10 | 2 | 0.9906 | 18.068 | 22.636 | 23.935 | 56.739 | 556.704 | 69.535 | 1427898368 | 1068589056 |
| `2026-12-17T07-58_pgvector_sift1m_hnsw_r3` | pgvector | sift1m (1,000,000) | hnsw | 10 | 3 | 0.9906 | 17.972 | 22.721 | 24.35 | 57.221 | 556.704 | 69.535 | 1427898368 | 1068589056 |
| `2026-12-17T08-09_pgvector_sift1m_hnsw_r1` | pgvector | sift1m (1,000,000) | hnsw | 100 | 1 | 0.96812 | 18.34 | 23.248 | 25.191 | 55.315 | 554.986 | 64.326 | 1427980288 | 1068552192 |
| `2026-12-17T08-09_pgvector_sift1m_hnsw_r2` | pgvector | sift1m (1,000,000) | hnsw | 100 | 2 | 0.96812 | 18.209 | 22.657 | 24.083 | 56.608 | 554.986 | 64.326 | 1427980288 | 1068552192 |
| `2026-12-17T08-09_pgvector_sift1m_hnsw_r3` | pgvector | sift1m (1,000,000) | hnsw | 100 | 3 | 0.96812 | 18.162 | 22.709 | 24.416 | 56.534 | 554.986 | 64.326 | 1427980288 | 1068552192 |
| `2026-12-17T08-11_qdrant_sift1m_hnsw_r1` | qdrant | sift1m (1,000,000) | hnsw | 10 | 1 | 0.9879 | 28.208 | 30.682 | 35.637 | 35.899 | 60.722 | 60.722 | 0 (not reported) | 1068580864 |
| `2026-12-17T08-11_qdrant_sift1m_hnsw_r2` | qdrant | sift1m (1,000,000) | hnsw | 10 | 2 | 0.9816 | 2.566 | 28.213 | 29.261 | 173.539 | 60.722 | 60.722 | 0 (not reported) | 1068580864 |
| `2026-12-17T08-11_qdrant_sift1m_hnsw_r3` | qdrant | sift1m (1,000,000) | hnsw | 10 | 3 | 0.9815 | 2.722 | 5.799 | 8.448 | 297.121 | 60.722 | 60.722 | 0 (not reported) | 1068580864 |
| `2026-12-17T08-12_qdrant_sift1m_hnsw_r1` | qdrant | sift1m (1,000,000) | hnsw | 100 | 1 | 0.97907 | 27.766 | 38.719 | 50.565 | 43.646 | 57.957 | 57.957 | 0 (not reported) | 1068396544 |
| `2026-12-17T08-13_qdrant_sift1m_hnsw_r2` | qdrant | sift1m (1,000,000) | hnsw | 100 | 2 | 0.97521 | 6.538 | 10.653 | 14.249 | 154.479 | 57.957 | 57.957 | 0 (not reported) | 1068396544 |
| `2026-12-17T08-13_qdrant_sift1m_hnsw_r3` | qdrant | sift1m (1,000,000) | hnsw | 100 | 3 | 0.97521 | 6.864 | 10.808 | 14.888 | 135.119 | 57.957 | 57.957 | 0 (not reported) | 1068396544 |
| `2026-12-17T08-16_mongodb_sift1m_vector_r1` | mongodb | sift1m (1,000,000) | vector | 10 | 1 | 0.9936 | 11.064 | 23.556 | 28.912 | 77.794 | 124.479 | 41.343 | 642404352 | 1068576768 |
| `2026-12-17T08-16_mongodb_sift1m_vector_r2` | mongodb | sift1m (1,000,000) | vector | 10 | 2 | 0.9933 | 8.552 | 13.451 | 19.448 | 105.992 | 124.479 | 41.343 | 642404352 | 1068576768 |
| `2026-12-17T08-16_mongodb_sift1m_vector_r3` | mongodb | sift1m (1,000,000) | vector | 10 | 3 | 0.9934 | 8.036 | 11.727 | 15.866 | 113.644 | 124.479 | 41.343 | 642404352 | 1068576768 |
| `2026-12-17T08-19_mongodb_sift1m_vector_r1` | mongodb | sift1m (1,000,000) | vector | 100 | 1 | 0.98123 | 14.177 | 22.626 | 31.245 | 65.569 | 117.924 | 30.361 | 633180160 | 1065349120 |
| `2026-12-17T08-19_mongodb_sift1m_vector_r2` | mongodb | sift1m (1,000,000) | vector | 100 | 2 | 0.98292 | 10.08 | 13.854 | 16.866 | 94.097 | 117.924 | 30.361 | 633180160 | 1065349120 |
| `2026-12-17T08-19_mongodb_sift1m_vector_r3` | mongodb | sift1m (1,000,000) | vector | 100 | 3 | 0.98287 | 9.88 | 13.952 | 21.154 | 94.539 | 117.924 | 30.361 | 633180160 | 1065349120 |
| `2026-12-17T08-20_faiss_sift1m-100000_hnsw_r1` | faiss | sift1m-100000 (100,000) | hnsw | 10 | 1 | 0.9967 | 0.233 | 0.311 | 0.352 | 3918.221 | 5.304 | — | 65633274 | 1080066048 |
| `2026-12-17T08-20_pgvector_sift1m-100000_hnsw_r1` | pgvector | sift1m-100000 (100,000) | hnsw | 10 | 1 | 0.9968 | 2.25 | 2.897 | 3.134 | 439.772 | 12.46 | 6.292 | 144056320 | 1080033280 |
| `2026-12-17T08-20_qdrant_sift1m-100000_hnsw_r1` | qdrant | sift1m-100000 (100,000) | hnsw | 10 | 1 | 0.9973 | 2.986 | 7.793 | 10.839 | 258.327 | 4.999 | 4.999 | 0 (not reported) | 1080057856 |
| `2026-12-17T08-21_faiss_sift1m_flat_r1` | faiss | sift1m (1,000,000) | flat | 100 | 1 | 0.99984 | 45.608 | 59.043 | 64.857 | 21.044 | 0.314 | — | 512000045 | 1108013056 |
| `2026-12-17T08-21_mongodb_sift1m-100000_vector_r1` | mongodb | sift1m-100000 (100,000) | vector | 10 | 1 | 0.997 | 4.718 | 5.22 | 5.715 | 207.658 | 10.182 | 2.369 | 65388544 | 1080115200 |

### B.3 Excluded and incomplete runs

The reported raw directory contains 29 valid files and no incomplete, invalid or failed file. The
following files are excluded from every processed table and kept only for audit:

| Path / run ID | Status | Reason |
|---|---|---|
| `results/raw/superseded-laptop-2026-12-15/2026-12-14T20-00_mongodb_sift1m_vector_r1.jsonl` | incomplete | stopped after 108 of 1,000 queries with no footer; laptop series superseded by D-021 |
| `results/raw/superseded-laptop-2026-12-15/2026-12-14T17-57_faiss_sift1m-10000_hnsw_r1.jsonl` | superseded pilot | 10K plumbing run; pilot dataset excluded by the pilot rule and the series superseded by D-021 |
| `results/raw/superseded-laptop-2026-12-15/2026-12-14T17-58_pgvector_sift1m-10000_hnsw_r1.jsonl` | superseded pilot | 10K plumbing run; as above |
| `results/raw/superseded-laptop-2026-12-15/2026-12-14T18-02_qdrant_sift1m-10000_hnsw_r1.jsonl` | superseded pilot | 10K plumbing run; as above |
| `results/raw/superseded-laptop-2026-12-15/2026-12-14T18-05_mongodb_sift1m-10000_vector_r1.jsonl` | superseded pilot | 10K plumbing run; as above |
| 25 valid laptop study files in `results/raw/superseded-laptop-2026-12-15/` | superseded | the laptop series (2026-12-14/15) is kept unedited as evidence for D-021 and replaced by the CI series |

There are no MS MARCO runs (the subset was never built; §7.4), no 500K runs, no concurrency or filter
runs, and no iso-recall parameter sweep; `results/README.md` §Missing runs records each one with the
reason.

### B.4 Figures

The data figures in `figures/` are generated by `scripts/make_figures.py` from `results/processed/` and
documented in `figures/README.md`: Fig. 5 (`fig-05-recall-latency.pdf`, 1M rows), Fig. 5b
(`fig-05b-recall-qps.pdf`, 1M rows), Fig. 6 (`fig-06-scaling.pdf`, 100K subset vs 1M at `k`=10) and
Fig. 7 (`fig-07-resources.pdf`, 1M build/resource rows). Figures 1–4 and 8 are conceptual diagrams
generated by `scripts/make_conceptual_figures.py` and referenced in §2.1, §3.5, §4.2–§4.3, §5.4 and
§7.3.1: Fig. 1 (`fig-01-semantic-search-pipeline.pdf`), Fig. 2
(`fig-02-technology-landscape.pdf`), Fig. 3 (`fig-03-index-concepts.pdf`), Fig. 4
(`fig-04-benchmark-workflow.pdf`) and Fig. 8 (`fig-08-decision-tree.pdf`). A figure whose source
table is present is regenerated from it; none is hand-edited.

### B.5 Statistical notes

**Bootstrap interval.** The 95 % interval on recall in Table 7 is a query-level percentile bootstrap
(2,000 resamples, fixed seed) over the pooled query recalls of the three repetitions. It describes
how much the mean would move if a different sample of 1,000 queries had been drawn from the same
query distribution. It does **not** describe run-to-run variation: with three repetitions, a run-level
interval cannot be estimated reliably, which is why the per-repetition minimum and maximum are
reported separately and why the Qdrant and MongoDB spreads are discussed in the text.

**Percentiles.** Latency is summarised by p50, p95 and p99 with linear interpolation between order
statistics (the numpy convention). The figure in the main table is the median of the three
per-repetition percentiles; the per-repetition values are in B.2 and in the raw files.

**No hypothesis test.** No significance test is reported. Differences are
described with their spread, and the text says when a difference is smaller than the noise the study
can see (for example, the 30 % build-time variation of the same FAISS index).

## Appendix C — Schema and query examples

Owner: Hayredin. Reviewer: Nahom. Every statement below is the syntax the harness actually sent to the
pinned version during the runs reported in Chapter 6; anything the harness did not send is labelled
"syntax example, not benchmarked". The code is in `benchmark/adapters/`.

### C.1 PostgreSQL 19.0 + pgvector 1.0.0

```sql
CREATE TABLE trw_items (id bigint PRIMARY KEY, embedding vector(128));
CREATE INDEX trw_items_idx ON trw_items USING hnsw (embedding vector_l2_ops)
    WITH (m = 16, ef_construction = 64);
SET maintenance_work_mem = '1GB';   -- before the index build
SET hnsw.ef_search = 160;           -- before the first measured query
SELECT id FROM trw_items ORDER BY embedding <-> '[...]'::vector LIMIT 10;
```

The table is dropped and recreated for every run, so a run never inherits another run's rows or index
[18]. A filtered query adds a `WHERE` clause and, in pgvector 1.0.0, relies on the iterative index scan
that is the default behaviour; the benchmarked queries were unfiltered.

```sql
-- syntax example, not benchmarked
SELECT id FROM trw_items WHERE category = 'x' ORDER BY embedding <-> '[...]' LIMIT 10;
```

### C.2 MongoDB 9.0.9 (local Atlas)

```javascript
db.items.insertMany([{ _id: 0, embedding: [ /* 128 floats */ ] }, /* … */]);
db.runCommand({
  createSearchIndexes: "items",
  indexes: [{
    name: "vector_index",
    type: "vectorSearch",
    definition: { fields: [{ type: "vector", path: "embedding", numDimensions: 128, similarity: "euclidean" }] }
  }]
});
db.items.aggregate([
  { $vectorSearch: { index: "vector_index", path: "embedding",
                     queryVector: [ /* 128 floats */ ], numCandidates: 200, limit: 10 } },
  { $project: { _id: 1 } }
]);
```

The `type: "vectorSearch"` field is required by MongoDB 9.0.9; omitting it is rejected with
`indexes[0].mappings is required` (D-016). The index is created asynchronously and queried only after
its status becomes `READY`; the adapter polls `listSearchIndexes` until `queryable` is true. A pre-filter
is expressed inside the same stage [27]:

```javascript
// syntax example, not benchmarked
db.items.aggregate([
  { $vectorSearch: { index: "vector_index", path: "embedding", queryVector: q,
                     numCandidates: 200, limit: 10, filter: { category: "x" } } }
]);
```

### C.3 Qdrant 1.20.3

```python
client.recreate_collection(
    collection_name="trw_items",
    vectors_config=VectorParams(size=128, distance=Distance.EUCLID),
    hnsw_config=HnswConfigDiff(m=16, ef_construct=64),
)
client.upsert(collection_name="trw_items",
              points=[{"id": i, "vector": vector.tolist()} for i, vector in enumerate(chunk)],
              wait=True)
client.query_points(collection_name="trw_items", query=query.tolist(), limit=10,
                    search_params=SearchParams(hnsw_ef=160))
```

Qdrant builds the HNSW graph while points are upserted, so the run's "build" time and its "ingest" time
are the same number; the report says so rather than presenting a separate build figure [20]. A payload
filter is a `filter` argument on the same query:

```python
# syntax example, not benchmarked
client.query_points(collection_name="trw_items", query=query.tolist(), limit=10,
                    query_filter=Filter(must=[FieldCondition(key="category",
                                                             match=MatchValue(value="x"))]))
```

### C.4 FAISS 1.16.1

```python
index = faiss.IndexHNSWFlat(128, 16, faiss.METRIC_L2)
index.hnsw.efConstruction = 64
index.hnsw.efSearch = 160
index.add(base)                       # 1,000,000 × 128 float32
distances, ids = index.search(query.reshape(1, -1), 10)
```

FAISS has no payload, no filter and no update path beyond removing ids from the index, which is why the
functional comparison in Table 9 records "no" for metadata filtering and "none" for transactions [22].
`IndexFlatL2` is used with the same calls, without an index structure, to cross-check the ground truth.

## Appendix D — Reproducibility package and code map

Owner: Bemnet. Worker: Hayredin. Reviewer: Nahom. Everything below was executed on the benchmark host
described in `benchmark/env.lock`; the commands are the ones that produced the runs in Chapter 6.

### D.1 From a clone to a run

```bash
git clone https://github.com/Hayredin950/trw-vector-db-study.git
cd trw-vector-db-study
./scripts/bootstrap.sh "Your Name" "you@example.com"
python scripts/session.py start --person H --task T-029 --goal "reproduce the core series"

python scripts/download_data.py --dataset sift1m       # ~168 MB archive, ~0.7 GB extracted
python scripts/make_ground_truth.py --verify-sample 200 # 200/200 identical to the official top-100

docker start trw-pg-test trw-qdrant-test trw-mongodb    # or: docker compose up -d
export PGPASSWORD=trwtest
export PGVECTOR_DSN="postgresql://postgres@127.0.0.1:5433/postgres"
export QDRANT_URL="http://localhost:6333"
export MONGODB_URI="mongodb://127.0.0.1:27018/?directConnection=true"

python benchmark/run.py --config benchmark/configs/sift1m-faiss-hnsw.yaml --data-dir "$HOME/trw-data"
python scripts/process_results.py                       # rewrites results/processed/
python scripts/make_figures.py                          # rewrites figures/
```

Each `benchmark/run.py` invocation writes one immutable JSONL file per repetition into `results/raw/`.
Re-running a configuration never overwrites an existing run: the run id carries a timestamp, and the
harness refuses to write a file that already exists.

### D.2 What it costs on this host

| Stage | Time | Disk |
|---|---|---|
| SIFT1M fetch, SHA-256 check and extract (workflow step) | job setup; all four pinned hashes matched | 0.7 GB outside Git |
| Exact ground-truth verification, 200 queries (workflow step) | job setup; 200/200 top-100 sets identical | — |
| FAISS HNSW 1M build, `M=16`, `efConstruction=64` | 49.77 s (`k`=10) / 49.52 s (`k`=100) | 656,258,362 B serialised index; ~1.28 GB client peak RSS |
| pgvector 1M: ingest + HNSW build | 69.5 s + 556.7 s (`k`=10); 64.3 s + 555.0 s (`k`=100) | 1.43 GB relation; ~1.07 GB client peak RSS |
| Qdrant 1M: upsert + HNSW build | 60.7 s (`k`=10) / 58.0 s (`k`=100) | size not reported by client; ~1.07 GB client peak RSS |
| MongoDB 1M: insert + Atlas index | 41.3 s + 124.5 s (`k`=10); 30.4 s + 117.9 s (`k`=100) | 642 MB / 633 MB collection storage; ~1.07 GB client peak RSS |
| 100K subset: build per system | FAISS 5.3 s, pgvector 12.5 s, Qdrant 5.0 s, MongoDB 10.2 s | 65.6 MB, 144.1 MB, not reported, 65.4 MB respectively |
| Result processing and figures | < 10 s | — |

The RAM requirement is dominated by the base vectors: 1,000,000 × 128 float32 is 512 MB, which the
harness holds in the client process while a server holds its own copy. The CI runner had 15.6 GiB and
completed every configuration with no OOM or swap record; the client process peaked at 1.07–1.28 GB.
The whole 13-configuration job, including runner setup and data fetch, took 38 min 46 s (07:43:59 to
08:22:45 UTC).

### D.3 Code map

| Path | What it is |
|---|---|
| `benchmark/run.py` | one configuration → warm-up, repetitions, recall, raw JSONL |
| `benchmark/common.py` | run ids, config hashing, percentiles, exact top-k, JSONL writer |
| `benchmark/datasets.py` | SIFT1M and subset loaders; ground-truth loading |
| `benchmark/adapters/` | one adapter per system: `build`, `search`, `metadata`, `close` |
| `benchmark/configs/` | the pre-registered grid and one config per core run |
| `scripts/make_ground_truth.py` | exact top-100, subset ground truth, official-file verification |
| `scripts/process_results.py` | raw JSONL → `results/processed/*.csv` with bootstrap intervals |
| `scripts/make_figures.py` | processed CSV → `figures/` (Figs 5, 5b, 6, 7) |
| `scripts/build_draft.py` | chapters + references → `docs/report/full-draft.md` (TOC, figure/table lists, IEEE renumbering) |
| `scripts/build_deliverable.py` | `docs/report/full-draft.md` + `deliverables/cover.yaml` → formal PDF and editable DOCX |
| `scripts/hdf5_to_fvecs.py` | HTTP mirror fallback converter for SIFT1M when the TEXMEX FTP is unreachable |
| `.github/workflows/bench-core.yml` | runs the 13-configuration measurement matrix on one GitHub-hosted runner and uploads the artifacts (D-021); reported run `50003338380` |
| `results/ci-50003338380/` | runner host facts, per-configuration logs and run README for the reported series |
| `scripts/check_repo.py`, `sync.py`, `session.py` | the repository's own gate, sync and session tools |
| `results/raw/` | immutable runs; `results/processed/` is generated and never hand-edited |
| `sources/` | references, verification log, evidence map, data and system dossiers |

### D.4 Known limitations of the package

- The MongoDB adapter depends on Atlas local (`mongodb/mongodb-atlas-local`), which is a different
  binary from a self-managed community server with `mongot`; the report says which one it measured.
- The Qdrant client reports 0 B for collection size; the CI run did not capture the container
  filesystem measurement, so Qdrant's size is reported as not available rather than as zero.
- The harness has no filter or concurrency field, so those two axes of RQ2 are described but not
  measured.
- Figures are generated from `results/processed/`; a figure whose input is empty is skipped rather
  than drawn from nothing.

## Appendix E — Author contributions and AI-use statement

Owner: Yohannes. Reviewer: All. Y reviewed and updated this appendix on 2026-12-19. The source of
truth is `contributions/LOG.csv`; the table below is a summary generated from it, and every claim here
can be checked against a ledger row or a commit.

### E.1 Contributions

| Member | Sections and artefacts | Runs and analysis | Review | Ledger entries |
|---|---|---|---|---|
| H (Hayredin) | repository foundation, rules and tooling; Chapters 4 and 5; §§6.1, 6.3, 6.5; Chapter 7; Appendices A–D; reference audit; CI-series rewrite of Chapters 5–8, Appendices A/B/D, the abstract and the figures (as helper); conceptual Figs 1–4 and 8 (as helper) | the SIFT1M dataset and ground truth; the four-system harness and adapters; the 10K pilot; the CI benchmark workflow and artifact import; all processed tables and the raw-results audit | Chapter 1 review; the Table 9 draft; cross-reference audit; CI-rewrite read-through | 49 |
| N (Nahom) | §6.2 (scale, `k` and the unmeasured axes); §6.4 edits; re-verification of Chapter 7; owner of the figure and Chapter 6 tasks | figures 5, 5b and 7 and the figure script in the first data series (regenerated for the CI series by H as helper); re-verification of recalls, percentiles and build figures against `main.csv` and `runs.csv` | Chapter 6 and 7 figures and tables | 8 |
| Y (Yohannes) | Chapter 1 draft and §1.4 scope revision; reviewer of Chapter 2, Chapter 5 and Appendix A; owner review of Chapter 8, the front matter, Appendix E, the assembled draft and final QA; scope and deliverable decisions D-020 and D-022; build of the final PDF and DOCX | — (no benchmark runs) | Chapters 2 and 5 and Appendix A (2026-12-19); Chapter 1 was reviewed by H | 9 |
| B (Bemnet) | Chapter 4, 5 and Table 9 were *owned* by B and drafted by H as helper under the ownership rule | — | — | 0 recorded |

**Takeovers and helpers.** Ownership in this project is accountability, not a lock; the rules allow
any member to help or take over and require both people to be credited. B owns the algorithm,
methodology and table tasks and H executed them; H owns the experiment tasks and executed them; N
owns Chapters 6 and 7 and H drafted the §6.1/6.3/6.5 and §7.1–7.4 text while N wrote §6.2 and
produced the first figures. For the CI series, H imported the artifact and rewrote the numeric
chapters and appendices while Y and N retained ownership of the tasks they own. Both names are
recorded in the project tracker and in the ledger.

### E.2 Work distribution

The distribution is uneven and the report says so. Of the 1,575 timed minutes in the ledger, H
accounts for 1,130 (72 %), N for 415 (26 %), Y for 30 (2 %), and B logged none. H also has fifteen
untimed entries for the CI import, rewrite, QA pass and conceptual diagrams, which are counted as rows
but not as minutes; the ledger has 49 H rows, eight N rows, nine Y rows and no B row (66 rows in
total). The imbalance is visible in the ledger rather than normalised away: most of H's time went into
building the harness, running the measurements, importing the CI series and drafting chapters whose
owners were unavailable, while N returned on the second day and contributed §6.2, the figures and a
re-verification pass, and Y contributed Chapter 1, the scope work, the final review of Chapters 2 and
5 and Appendix A, and the deliverable plan and QA. No hours are estimated and no contribution is
inflated; a member with zero logged entries is not listed as having done work they did not log.

### E.3 AI use

An AI coding assistant (OpenCode) was used to: draft prose in the report chapters and appendices,
write and refactor the benchmark harness, adapters, processing and repository scripts, run grep-style
consistency checks across the repository, and draft the 2026-12-17 CI-series rewrite of Chapters 5–8,
Appendices A/B/D, the abstract and the figure script. It was not treated as an author, it did not
decide scope, and it has no authority to introduce evidence. Every number in the rewrite was checked
by the authors against `results/processed/main.csv` and `results/processed/runs.csv` before it was
kept.

On 2026-12-19 the final review pass, wording corrections, draft regeneration, deliverable build
script and QA checks were carried out with the same AI coding assistant working in Yohannes's project
session (`sessions/Y/2026-12-19-0701-T-047.md`, branch `y/final-review-deliverables`). The corrected
claims were checked against `benchmark/run.py`, the adapters, `results/processed/main.csv` and
`results/processed/runs.csv`; the assistant fabricated no evidence or approval and did not submit the
report. Those edits are recorded against Y in the ledger because they were made in Y's session, and
this disclosure makes the AI assistance explicit so the attribution is not overstated; human owners
still hold responsibility for sign-off and submission.

Every number in Chapter 6 comes from a raw file under `results/raw/` and a processed table under
`results/processed/` generated by `scripts/process_results.py`; every citation points to an entry in
`sources/references.md` that was opened and logged in `sources/verification-log.md`; claims that could
not be supported were written as open items or as explicit exclusions rather than filled in. Two
corrections were made during review specifically because an AI-drafted sentence overstated what the
study could claim: §1.4 described three measured systems while D-016 had made MongoDB measured, and
§4.6 promised an iso-recall interpolation that the single-point design never allowed. The 2026-12-19
pass corrected the same class of stale-scope wording in §1.4, §2.1, §2.3, §5.2–§5.5 and §8.1
(conditional MS MARCO, removed dimension and metric claims, the throughput definition and the warm-up
procedure). These are recorded in the review table of `docs/report/README.md` and in the ledger. If
the instructor requires prompt-level disclosure, the session directory structure (`session.py`) and
the commit history record the sequence of edits.
