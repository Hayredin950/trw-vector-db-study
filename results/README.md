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

Every run gets a row **before** it is used in the report. The reported study series is the
GitHub Actions run `50003338380` (D-021); all 29 raw files in `results/raw/` come from that single
`ubuntu-latest` runner. The earlier laptop series (2026-12-14/15) is kept unedited in
`results/raw/superseded-laptop-2026-12-15/`, is excluded from every processed table and is not cited
as a study result.

| Run IDs | System | Dataset | Index | Params | Status | Notes |
|---|---|---|---|---|---|---|
| `2026-12-17T07-46_faiss_sift1m_hnsw_r1`, `2026-12-17T07-46_faiss_sift1m_hnsw_r2`, `2026-12-17T07-46_faiss_sift1m_hnsw_r3` | FAISS 1.16.1 | SIFT1M | HNSW | M=16, efConstruction=64, efSearch=160 | valid | k=10, 3 repetitions; build 49.77 s, index 656,258,362 B |
| `2026-12-17T07-47_faiss_sift1m_hnsw_r1`, `2026-12-17T07-47_faiss_sift1m_hnsw_r2`, `2026-12-17T07-47_faiss_sift1m_hnsw_r3` | FAISS 1.16.1 | SIFT1M | HNSW | M=16, efConstruction=64, efSearch=160 | valid | k=100, 3 repetitions; build 49.52 s |
| `2026-12-17T07-57_pgvector_sift1m_hnsw_r1`, `2026-12-17T07-58_pgvector_sift1m_hnsw_r2`, `2026-12-17T07-58_pgvector_sift1m_hnsw_r3` | PostgreSQL 19.0 / pgvector 1.0.0 | SIFT1M | HNSW | m=16, ef_construction=64, ef_search=160 | valid | k=10, 3 repetitions; ingest 69.5 s, build 556.7 s, index 1,427,898,368 B |
| `2026-12-17T08-09_pgvector_sift1m_hnsw_r1`, `2026-12-17T08-09_pgvector_sift1m_hnsw_r2`, `2026-12-17T08-09_pgvector_sift1m_hnsw_r3` | PostgreSQL 19.0 / pgvector 1.0.0 | SIFT1M | HNSW | m=16, ef_construction=64, ef_search=160 | valid | k=100, 3 repetitions; ingest 64.3 s, build 555.0 s |
| `2026-12-17T08-11_qdrant_sift1m_hnsw_r1`, `2026-12-17T08-11_qdrant_sift1m_hnsw_r2`, `2026-12-17T08-11_qdrant_sift1m_hnsw_r3` | Qdrant 1.20.3 | SIFT1M | HNSW | m=16, ef_construct=64, hnsw_ef=160 | valid | k=10, 3 repetitions; build 60.7 s; client reports 0 B for collection size; repetitions differ because segments keep optimising asynchronously |
| `2026-12-17T08-12_qdrant_sift1m_hnsw_r1`, `2026-12-17T08-13_qdrant_sift1m_hnsw_r2`, `2026-12-17T08-13_qdrant_sift1m_hnsw_r3` | Qdrant 1.20.3 | SIFT1M | HNSW | m=16, ef_construct=64, hnsw_ef=160 | valid | k=100, 3 repetitions; build 58.0 s |
| `2026-12-17T08-16_mongodb_sift1m_vector_r1`, `2026-12-17T08-16_mongodb_sift1m_vector_r2`, `2026-12-17T08-16_mongodb_sift1m_vector_r3` | MongoDB 9.0.9 (local Atlas) | SIFT1M | vectorSearch | numCandidates=200 | valid | k=10, 3 repetitions; ingest 41.3 s, build 124.5 s, collection storage 642,404,352 B |
| `2026-12-17T08-19_mongodb_sift1m_vector_r1`, `2026-12-17T08-19_mongodb_sift1m_vector_r2`, `2026-12-17T08-19_mongodb_sift1m_vector_r3` | MongoDB 9.0.9 (local Atlas) | SIFT1M | vectorSearch | numCandidates=200 | valid | k=100, 3 repetitions; ingest 30.4 s, build 117.9 s, collection storage 633,180,160 B |
| `2026-12-17T08-20_faiss_sift1m-100000_hnsw_r1` | FAISS 1.16.1 | SIFT1M 100K subset | HNSW | M=16, efConstruction=64, efSearch=160 | valid | 100K subset, k=10, 1 repetition (one scaling point); build 5.30 s |
| `2026-12-17T08-20_pgvector_sift1m-100000_hnsw_r1` | PostgreSQL 19.0 / pgvector 1.0.0 | SIFT1M 100K subset | HNSW | m=16, ef_construction=64, ef_search=160 | valid | 100K subset, k=10, 1 repetition; ingest 6.3 s, build 12.46 s |
| `2026-12-17T08-20_qdrant_sift1m-100000_hnsw_r1` | Qdrant 1.20.3 | SIFT1M 100K subset | HNSW | m=16, ef_construct=64, hnsw_ef=160 | valid | 100K subset, k=10, 1 repetition; build 5.00 s |
| `2026-12-17T08-21_mongodb_sift1m-100000_vector_r1` | MongoDB 9.0.9 (local Atlas) | SIFT1M 100K subset | vectorSearch | numCandidates=200 | valid | 100K subset, k=10, 1 repetition; ingest 2.4 s, build 10.18 s |
| `2026-12-17T08-21_faiss_sift1m_flat_r1` | FAISS 1.16.1 | SIFT1M | Flat (exact) | none | valid | exact baseline, k=100, 1 repetition; build 0.314 s, index 512,000,045 B |

The 13 configurations match the plan of record: 4 measured systems × k=10 and k=100 at 1M (three
repetitions each), the same 4 systems on the 100K subset at k=10 (one repetition per system), and the
FAISS Flat exact baseline at k=100 (one repetition). Every reported file has 1,000 measured queries
after 100 warm-up queries, `seed=42`, 0 failed queries, and a header and footer. Full runs: 29 valid,
0 incomplete, 0 invalid. The superseded laptop directory contains 25 valid files, one incomplete
attempt (`2026-12-14T20-00_mongodb_sift1m_vector_r1`) and four 10K pilot files; none is aggregated.

Status: `valid` · `incomplete` · `invalid` · `failed` · `superseded`.

## Missing runs

Every planned series that has no raw file is listed here with the reason, so that an empty table cell
can be traced to a decision rather than to a lost file.

| Planned series | Status | Reason | Where the report says so |
|---|---|---|---|
| MS MARCO 50K core runs (T-034) | not run | the conditional subset was never built: no 50K passage embedding, ID-list hash or exact ground truth exists in the data directory; the series was dropped at the Day-4 freeze (D-017) | `data/README.md` MS MARCO status; §5.3; §7.4 |
| SIFT 500K subset | not run | the 100K subset provides the scale point and the 1M core fit on all measured systems; no 500K ground truth was computed | Table 8a; §6.2 |
| Concurrency 1 vs 8, filter selectivity 1/10/50 % | not run | `benchmark/common.py` has no `concurrency` or `filter` header field, so no adapter could record the axis; `scaling.csv` and `filters.csv` carry the column with no value | Table 8a; §6.2; §7.4 |
| `ef_search` sweep for iso-recall | not run | one pre-registered parameter point per system (D-020); with one point per `k` the target recall is not bracketed, so `iso-recall.csv` reports `not_bracketed` or `not_reached` | Table 8a; §6.2 |
| Three repetitions for the 100K subset and FAISS Flat | not run | the subset is one scaling point and the exact baseline one reference row; both ran once (1,000 queries) and are labelled `n=1` wherever reported | Table 8b; §6.2 |
| MongoDB 1M k=100 on the laptop host | superseded | stopped mid-build on 2026-12-15 before a file was written; the complete 1M k=100 series was then run on the CI host under D-021 | `2026-12-17T08-19_mongodb_sift1m_vector_r1`–`r3`; §6.1 |

## Audit (T-036)

Run on 2026-12-17 with `python3 scripts/audit_results.py` after the CI series was imported.

- [x] Every measured configuration in the protocol has three valid repetitions (1M HNSW series:
  four systems × two `k` values × three repetitions = 24 files; 100K subset and FAISS Flat are
  single-repetition reference rows by design, and the CI workflow logs confirm all 13 configs
  exited 0).
- [x] Every raw file has a header and a footer (29 valid).
- [x] Every header has a pinned version and a config hash.
- [x] Every report table cites existing run IDs.
- [x] No raw file was edited after creation (`results/raw/` files are the CI artifact copies;
  the laptop files were moved unedited to `results/raw/superseded-laptop-2026-12-15/`).
- [x] Missing runs are listed with the reason.

`scripts/audit_results.py` output: `files=29 valid=29 incomplete=0; ... problems=0; AUDIT PASS`.
The superseded directory is not read by the audit or by `process_results.py`; it is kept as
historical evidence for D-021.

## Deviations

The reported series is the GitHub Actions run `50003338380`; its deviations are listed first. The
laptop-series deviations below it are kept as historical evidence and affect no reported statistic.

| Date | Run IDs | What changed | Why | Effect on claims |
|---|---|---|---|---|
| 2026-12-17 | all laptops runs in `results/raw/superseded-laptop-2026-12-15/` | All Chapter 6 measurements were moved from the laptop host to one GitHub-hosted `ubuntu-latest` runner and the laptop series was marked superseded | The laptop could not sustain the remaining 1M runs and was unusable while the Atlas container held 4.2 GiB (D-021) | The reported numbers are the CI series only; the laptop files are retained as evidence and excluded from processed tables |
| 2026-12-17 | `2026-12-17T08-20_*_sift1m-100000_*_r1`, `2026-12-17T08-21_faiss_sift1m_flat_r1` | 100K subset and FAISS Flat ran once (1,000 queries) rather than three repetitions | D-017 fixed the subset as one scaling point and the exact scan as one reference baseline; the 1M HNSW series carries the three repetitions | Subset and exact-baseline numbers are single-run (`n=1`) and are not given a run-to-run spread |
| 2026-12-17 | `2026-12-17T08-11_qdrant_*`, `2026-12-17T08-12_qdrant_*` | Qdrant repetitions differ in recall and latency | Qdrant builds and optimises segments asynchronously after upsert returns; the first repetitions query a still-reorganising index | Reported as median of three repetitions with the per-repetition spread discussed in §6.1 and §7.1.3 |
| 2026-12-17 | `2026-12-17T08-16_mongodb_*` | MongoDB first repetition has a higher tail than repetitions 2–3 | Local Atlas search process settles after the index reports `READY`; warm-up is 100 queries | Median of three repetitions reported; the first-repetition tail is disclosed in §6.1 |
| 2026-12-14/15 | laptop series (superseded) | Earlier deviations: MongoDB 10K pilot used 20 warm-up queries; Atlas index timeout raised from 600 s to 1,800 s; two pgvector 1M attempts failed on 64 MiB `/dev/shm`; the 20-00 MongoDB 1M attempt was cut off after 108/1,000 queries with no footer; two runs were lost to host restarts | Historical record of the laptop series | No effect on the reported CI series; the incomplete file and the four 10K pilot files are kept only under `results/raw/superseded-laptop-2026-12-15/` |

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
