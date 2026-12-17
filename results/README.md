# results/ — evidence, immutable

## Layout

```
results/
  raw/          one JSONL file per run; append-only; never edited
  processed/    tables and summaries generated from raw
  README.md     this file: run index, audit, deviations
```

## Run ID

```
<UTC date>T<UTC time>_<system>_<dataset>_<index>_r<rep>
2026-12-18T09-14_pgvector_sift1m-hnsw_r1
```

A run ID is permanent. If a run is invalid, write `status: invalid` in its first row and in this
file; do not delete the file and do not reuse the ID.

## Raw row (required fields)

```json
{"run_id":"2026-12-18T09-14_pgvector_sift1m-hnsw_r1","type":"header","system":"pgvector","system_version":"0.8.1","dataset":"sift1m","n_base":1000000,"dim":128,"metric":"l2","index":"hnsw","params":{"m":16,"ef_construction":64,"ef_search":160},"k":10,"queries":1000,"warmup":100,"config_hash":"…","host":"…","started_utc":"…"}
{"run_id":"…","type":"query","query_id":0,"latency_ms":1.23,"result_ids":[…],"error":null}
{"run_id":"…","type":"footer","index_build_s":123.4,"index_size_bytes":123456789,"peak_rss_bytes":123456789,"ingestion_s":50.1,"failed_queries":0,"finished_utc":"…"}
```

The exact schema is defined in `benchmark/common.py`. A raw file without a header or footer is
incomplete and is treated as failed.

## Run index

Every run gets a row **before** it is used in the report.

| Run ID | System | Dataset | Index | Params | Status | Notes |
|---|---|---|---|---|---|---|
| `2026-12-14T17-57_faiss_sift1m-10000_hnsw_r1` | FAISS 1.16.1 | SIFT1M 10K subset | HNSW | M=16, efConstruction=64, efSearch=160 | valid | pilot: plumbing and correctness, 1 extension, not a study result |
| `2026-12-14T17-58_pgvector_sift1m-10000_hnsw_r1` | PostgreSQL 19.0 / pgvector 1.0.0 | SIFT1M 10K subset | HNSW | m=16, ef_construction=64, ef_search=160 | valid | pilot: plumbing and correctness, 1 repetition, not a study result |
| `2026-12-14T18-02_qdrant_sift1m-10000_hnsw_r1` | Qdrant 1.20.3 | SIFT1M 10K subset | HNSW | m=16, ef_construct=64, hnsw_ef=160 | valid | pilot: plumbing and correctness, 1 repetition, not a study result; collection size reported as 0 B (not measured by the adapter yet) |
| `2026-12-14T18-05_mongodb_sift1m-10000_vector_r1` | MongoDB 9.0.9 (local Atlas) | SIFT1M 10K subset | vectorSearch | numCandidates=200 | valid | pilot: plumbing and correctness, 1 repetition, not a study result; size 4096 B is collection storage only, not the search index |
| `2026-12-14T21-00_faiss_sift1m_hnsw_r1`, `2026-12-14T21-00_faiss_sift1m_hnsw_r2`, `2026-12-14T21-00_faiss_sift1m_hnsw_r3` | FAISS 1.16.1 | SIFT1M | HNSW | M=16, efConstruction=64, efSearch=160 | valid | core study, k=10, 3 repetitions; build 891.7 s, index 656,258,362 B |
| `2026-12-14T21-12_faiss_sift1m_hnsw_r1`, `2026-12-14T21-12_faiss_sift1m_hnsw_r2`, `2026-12-14T21-12_faiss_sift1m_hnsw_r3` | FAISS 1.16.1 | SIFT1M | HNSW | M=16, efConstruction=64, efSearch=160 | valid | core study, k=100, 3 repetitions; the same index definition rebuilt, 685.4 s this time (build time varies ~30 % run to run on this host) |
| `2026-12-15T03-51_pgvector_sift1m_hnsw_r1`, `2026-12-15T03-52_pgvector_sift1m_hnsw_r2`, `2026-12-15T03-52_pgvector_sift1m_hnsw_r3` | PostgreSQL 19.0 / pgvector 1.0.0 | SIFT1M | HNSW | m=16, ef_construction=64, ef_search=160 | valid | core study, k=10, 3 repetitions; ingest 291.0 s, build 1164.0 s, index 1,427,808,256 B |
| `2026-12-15T04-13_pgvector_sift1m_hnsw_r1`, `2026-12-15T04-13_pgvector_sift1m_hnsw_r2`, `2026-12-15T04-14_pgvector_sift1m_hnsw_r3` | PostgreSQL 19.0 / pgvector 1.0.0 | SIFT1M | HNSW | m=16, ef_construction=64, ef_search=160 | valid | core study, k=100, 3 repetitions |
| `2026-12-15T04-17_qdrant_sift1m_hnsw_r1`, `2026-12-15T04-18_qdrant_sift1m_hnsw_r2`, `2026-12-15T04-18_qdrant_sift1m_hnsw_r3` | Qdrant 1.20.3 | SIFT1M | HNSW | m=16, ef_construct=64, hnsw_ef=160 | valid | core study, k=10, 3 repetitions; build 170.9 s; client reports 0 B, container `du` measured 752,024,113 B after the k=100 build |
| `2026-12-15T04-23_qdrant_sift1m_hnsw_r1`, `2026-12-15T04-23_qdrant_sift1m_hnsw_r2`, `2026-12-15T04-23_qdrant_sift1m_hnsw_r3` | Qdrant 1.20.3 | SIFT1M | HNSW | m=16, ef_construct=64, hnsw_ef=160 | valid | core study, k=100, 3 repetitions; recall falls and latency drops between repetitions because Qdrant keeps building and optimising segments asynchronously |
| `2026-12-15T04-39_mongodb_sift1m_vector_r1`, `2026-12-15T04-42_mongodb_sift1m_vector_r2`, `2026-12-15T04-42_mongodb_sift1m_vector_r3` | MongoDB 9.0.9 (local Atlas) | SIFT1M | vectorSearch | numCandidates=200 | valid | core study, k=10, 3 repetitions; index 643,895,296 B (collection storage); first repetition carries the Atas build tail (p99 2,420 ms) |

| `2026-12-14T20-00_mongodb_sift1m_vector_r1` | MongoDB 9.0.9 (local Atlas) | SIFT1M | vectorSearch | numCandidates=200 | incomplete | cut off after 108/1,000 queries by a host reboot; no footer, not aggregated |

Both pilot runs use the first 10,000 base vectors and 1,000 queries with newly computed exact
top-10 ground truth; they exist to prove the harness, adapter, timing and JSONL path before the D5
runs. Their numbers appear in `processed/` and must not be cited as study results. All four systems that can be
measured locally (FAISS, pgvector, Qdrant, MongoDB) have now completed the pilot. Two measurement
gaps are recorded rather than hidden: Qdrant reports collection size as 0 B, and MongoDB's 4096 B is
collection storage only, not the vector index.

Status: `valid` · `incomplete` · `invalid` · `failed` · `superseded`.

An `incomplete` run has no footer and is kept as evidence only; it is never aggregated. The 1M
MongoDB attempt below is the only such file, and it is listed under Deviations.

## Missing runs

Every planned series that has no raw file is listed here with the reason, so that an empty table cell
can be traced to a decision rather than to a lost file.

| Planned series | Status | Reason | Where the report says so |
|---|---|---|---|
| MS MARCO 50K core runs (T-034) | not run | the conditional subset was never built: no 50K passage embedding, ID-list hash or exact ground truth exists in the data directory, and `sentence-transformers` is not installed in the environment used for this work (T-033 stayed open) | `data/README.md` MS MARCO status; §7.4 |
| MongoDB 1M `k`=100 core runs (T-032) | attempted, incomplete | `2026-12-14T20-00_mongodb_sift1m_vector_r1` stopped after 108 of 1,000 queries when the host rebooted; the later `k`=100 attempt (2026-12-15 05:26) was stopped mid-build before a file was written. The 1M `k`=10 series completed (`2026-12-15T04-39`/`04-42`, three valid repetitions) | Table 7 note; §7.4; deviation log above |
| SIFT 100K and 500K subsets | not run | the 1M core fit on all measured systems, so the reduced-scale contingency was not triggered and the D5 window went to four systems at 1M; no subset ground truth was computed | Table 8a; §6.2 |
| Concurrency 1 vs 8, filter selectivity 1/10/50 % | not run | `benchmark/common.py` has no `concurrency` or `filter` header field, so no adapter could record the axis; `scaling.csv` and `filters.csv` carry the column with no value | Table 8a; §6.2; §7.4 |
| `ef_search` sweep for iso-recall | not run | one pre-registered parameter point per system (D-020); with one point per `k` the target recall is not bracketed, so `iso-recall.csv` reports `not_bracketed` | Table 8a; §6.2 |

## Audit (T-036)

Run on 2026-12-17 with `python3 scripts/audit_results.py` against the laptop raw files; the same
command is rerun after the CI series is imported (D-021).

- [ ] Every measured configuration in the protocol has three valid repetitions. — every series in
  hand has valid repetitions `r1..r3`; the CI series and the missing MongoDB `k`=100 series are
  rechecked after import.
- [x] Every raw file has a header and a footer (or is the documented incomplete attempt
  `2026-12-14T20-00_mongodb_sift1m_vector_r1`).
- [x] Every header has a pinned version and a config hash.
- [x] Every report table cites existing run IDs (11 IDs cited in the chapters, all present).
- [ ] No raw file was edited after creation (`git log --follow`) — checked again before submission.
- [x] Missing runs are listed with the reason.

## Deviations

| Date | Run IDs | What changed | Why | Effect on claims |
|---|---|---|---|---|
| 2026-12-14 | none (aborted before the first JSONL was written) | First 1M MongoDB k=10 attempt was interrupted while the Atlas search index was still building | The harness host restarted and stopped `trw-mongodb` (exit 255); no result file existed | No data used. The run was repeated from scratch on the restarted host. |
| 2026-12-14 | `2026-12-14T20-00_mongodb_sift1m_vector_r1` (incomplete) | Second 1M MongoDB k=10 attempt was cut off by a host reboot 22 minutes in, after the index became queryable and 108 of 1,000 measured queries had run | The host rebooted at 20:30 UTC; the detached process did not survive it. The file has a header and 108 query lines but no footer | Kept as evidence of the attempt and reported as `incomplete` by `process_results.py`. No statistic is drawn from it: it contains 108 queries with 4.9–21.5 s latencies, all measured while the Atlas search node was still saturated after its index build, so it is not comparable to the completed runs. |
| 2026-12-14 | `2026-12-14T18-05_mongodb_sift1m-10000_vector_r1` (pilot) | MongoDB warm-up was 20 queries, not the protocol's 100 | The 10K config was written while the adapter was still being validated | The run stays labelled plumbing, not a study result, and no warm-up figure is compared across systems. Every 1M run uses 100 warm-up queries. |
| 2026-12-14 | none (adapter change before the first valid 1M run) | `index_timeout_s` raised from the hard-coded 600 s to a config value of 1,800 s | A legitimate 1M Atlas build was cut off at 600 s while its index was still `BUILDING`, and the same index reached `READY` roughly 11 minutes later | Build time is reported per run from the completed builds; the timeout itself is not a measurement. The adapter default stays 600 s unless a config overrides it. |
| 2026-12-14 | none (both pgvector 1M attempts aborted before a JSONL was written) | The pgvector 1M k=10 and k=100 runs failed with `psycopg.errors.DiskFull: could not resize shared memory segment ... No space left on device` after loading 686,000 of 1,000,000 rows | `trw-pg-test` was created with Docker's default 64 MiB `/dev/shm`, and the parallel index build wanted a 1.07 GB shared-memory segment; the adapter's text-literal `executemany` path uses more shared memory than a binary COPY would | No data used. The container was recreated with `--shm-size=1g` and verified (`shm=1073741824`), and both runs were repeated from scratch. The report states the required `/dev/shm` because another reader will hit the same wall. |
| 2026-12-14 | none (Qdrant 1M k=10 was killed before it wrote a file) | A Qdrant 1M k=10 upsert was killed mid-build by an agent-server restart (no raw file and no `exit=` line) | The run was started detached with `nohup`/`setsid`, which did not survive the server restart on this machine | No data used. Every run after that point is launched as a `systemd --user` unit, and the whole remaining series is sequenced inside one unit so a restart cannot strand a half-done chain. |
| 2026-12-15 | none (MongoDB 1M k=100 was stopped mid-build before a JSONL was written) | The run started at 05:26 UTC; about four minutes later the transient systemd unit `trw-core3` and all three containers stopped (MongoDB exited 137, Qdrant 143, PostgreSQL 0), and the steps that followed never ran | The containers and the user unit were not restarted by the host, which had rebooted at 05:20 UTC and was back up for the launch; the stop came from outside the harness | No data used. The index and the three repetitions were repeated from scratch on 2026-12-17, after the containers were started again and their restart policy was confirmed (`unless-stopped` on all three). |

Examples of a legitimate deviation: a system failed to install; 1M did not fit in RAM so 500K was
used for all systems; a cloud deployment replaced a local one (separate series); a repetition was
lost to a host restart. State it, do not hide it.

## Processing

`scripts/process_results.py` reads `raw/` and writes `processed/`:

- `runs.csv` — one row per run with summary statistics and, for a bad run, the reason;
- `pilot.csv` — one row per pilot run, and `pilot-summary.csv` its aggregates;
- `main.csv` — system × index × `k` × params aggregates with bootstrap intervals;
- `scaling.csv` — dataset-size and concurrency aggregates (RQ2);
- `filters.csv` — filter-selectivity aggregates (RQ2);
- `iso-recall.csv` — p50/p95 interpolated at recall 0.90 and 0.95, with the bracketing params;
- `manifest.json` — input hashes, script version, method, seed and timestamp.

A run whose `dataset` matches `--pilot-dataset` (default `sift1m-10000`) is a pilot. Pilots remain in
`runs.csv` and `pilot*.csv`, but are excluded from `main.csv`, `scaling.csv`, `filters.csv` and
`iso-recall.csv`; the rule and the pilot count are written to the manifest. This is what keeps the
10K plumbing runs out of the 1M study tables.

The bootstrap resamples **queries within a group** (2,000 resamples, seed in the manifest); the
interval describes uncertainty over the query sample. Run-to-run spread is reported separately as
`recall_min`/`recall_max`. Iso-recall is linear interpolation between adjacent configurations that
bracket the target; a group that never reaches the target is reported as `not_reached`, not filled
in.

The raw header schema from `benchmark/common.py` has no `concurrency` or `filter` key yet. The
processor reads them when present and leaves the axis empty otherwise, printing a note; it never
guesses a value. Until the harness writes them, `scaling.csv` has one concurrency column value and
`filters.csv` stays empty.

Processed files are regenerable. If a processed file disagrees with the raw file, the raw file wins.

## Rules

1. **Raw is immutable.** No hand edits, no "fixing" a latency value.
2. **No result in the report without a run ID.**
3. **No summary without `n` and the aggregation rule.**
4. **Pilot numbers are labelled pilot** and never enter Chapter 6 as study results.
5. **Backups.** Mirror `raw/` outside the repository after Day 5 and before submission (T-049).
