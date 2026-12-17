# Appendices

> **Status:** Appendix C drafted (H); A, B, D, E, F are scaffolds with owners. Only include what is
> referenced from the main text. An appendix is evidence, not a dump.

## Appendix A — System configuration and benchmark commands

Owner: Bemnet. Worker: Hayredin. Reviewer: Yohannes. Every value here is read off the machine that ran
the benchmarks, not copied from a vendor page.

### A.1 Host

| Item | Value |
|---|---|
| Machine | HP Laptop 15-bs0xx, firmware F.02 (2017-04-07) |
| CPU | Intel Core i3-7100U @ 2.40 GHz, 2 physical cores, 4 logical threads, L3 3 MiB |
| RAM / swap | 11.6 GiB / 8.0 GiB |
| Disk | HS-SSD-E100 1024G SATA SSD; 52 GiB free on `/` when the core runs started |
| OS / kernel | Ubuntu 24.04.5 LTS, Linux 7.0.0-44-generic |
| Python / Docker | 3.13.9 / 29.9.0 (build f415da8) |
| Topology | one node; every server, every client and the benchmark process share the host |

The machine is a dual-core laptop, not a benchmark server. Absolute latencies are properties of this
host. The comparison is still fair because every system ran on the same host, one at a time, with no
other benchmark process running.

### A.2 Software and images

| Component | Version | Pin |
|---|---|---|
| PostgreSQL / pgvector | 19.0 (Debian 19.0-2.pgdg13+1) / 1.0.0 | `pgvector/pgvector:pg19@sha256:9829500…bb837` |
| MongoDB Atlas local | 9.0.9 | `mongodb/mongodb-atlas-local:latest@sha256:c0308ff…449fb0` |
| Qdrant | 1.20.3 server, 1.20.1 client | `qdrant/qdrant:v1.20.3@sha256:688a2aa…f3649` |
| FAISS | 1.16.1 (CPU) | PyPI wheel |
| Redis / Milvus | 8.12.2 / 3.0.7 | documented only, never started |
| Clients | psycopg 3.3.3, pymongo 4.20.3, numpy 2.2.6, PyYAML 6.0.3 | `benchmark/env.lock` |

The full digests are in `benchmark/env.lock`. Containers bind to loopback only
(`127.0.0.1:5433`, `127.0.0.1:6333`, `127.0.0.1:27018`); the MongoDB URI needs
`?directConnection=true`.

### A.3 Index definition per system

One parameter point was pre-registered for all four systems (`DECISIONS.md` D-020): graph degree 16,
build breadth 64, query breadth 160, and `numCandidates` 200 for the one system that exposes a
candidate list instead of a query breadth.

**Table A.1.** Index definition as sent to each system.

| System | Index | Build parameters | Query parameters | Table/collection |
|---|---|---|---|---|
| PostgreSQL + pgvector | HNSW, `vector_l2_ops` | `m = 16`, `ef_construction = 64`, `maintenance_work_mem = 1GB` | `hnsw.ef_search = 160` | `trw_items (id bigint, embedding vector(128))`, dropped and recreated per run |
| MongoDB Atlas | `vectorSearch` index, `euclidean` | default Lucene HNSW; `numDimensions = 128` | `numCandidates = 200`, `limit = k` | `trw_items` dropped and recreated per run |
| Qdrant | HNSW, `Distance.EUCLID` | `m = 16`, `ef_construct = 64` (built during upsert) | `hnsw_ef = 160` | collection `trw_items`, recreated per run |
| FAISS | `IndexHNSWFlat(128, 16, METRIC_L2)` | `efConstruction = 64` | `efSearch = 160` | in-process; index written to `results/` for size |

MongoDB does not expose graph degree or build breadth in the index definition, so the shared point is
enforced only on the query side (`numCandidates`); the report says so rather than implying the two
build parameters were matched.

### A.4 Exact commands

```bash
# data and ground truth (once)
python scripts/download_data.py --dataset sift1m
python scripts/make_ground_truth.py --verify-sample 200

# one configuration: warm-up, repetitions, recall, raw JSONL
python benchmark/run.py --config benchmark/configs/sift1m-pgvector-hnsw.yaml --data-dir "$HOME/trw-data"

# aggregate and plot
python scripts/process_results.py
python scripts/make_figures.py
```

`run.py` loads the dataset, builds the index once, runs 100 warm-up queries, then `repetitions ×
1,000` measured queries, and writes one immutable JSONL file per repetition into `results/raw/`. A
run id is a UTC timestamp, so re-running a config never overwrites an earlier result.

### A.5 Run index

Generated from `results/raw/`; `incomplete` means the file has no footer and is excluded from every
statistic.

| Run ID | System | Dataset | Index | `k` | Rep | Status |
|---|---|---|---|---|---|---|
| `2026-12-14T17-57_faiss_sift1m-10000_hnsw_r1` | faiss | sift1m-10000 | hnsw | 10 | 1 | complete |
| `2026-12-14T17-58_pgvector_sift1m-10000_hnsw_r1` | pgvector | sift1m-10000 | hnsw | 10 | 1 | complete |
| `2026-12-14T18-02_qdrant_sift1m-10000_hnsw_r1` | qdrant | sift1m-10000 | hnsw | 10 | 1 | complete |
| `2026-12-14T18-05_mongodb_sift1m-10000_vector_r1` | mongodb | sift1m-10000 | vector | 10 | 1 | complete |
| `2026-12-14T20-00_mongodb_sift1m_vector_r1` | mongodb | sift1m | vector | 10 | 1 | incomplete |
| `2026-12-14T21-00_faiss_sift1m_hnsw_r1` | faiss | sift1m | hnsw | 10 | 1 | complete |
| `2026-12-14T21-00_faiss_sift1m_hnsw_r2` | faiss | sift1m | hnsw | 10 | 2 | complete |
| `2026-12-14T21-00_faiss_sift1m_hnsw_r3` | faiss | sift1m | hnsw | 10 | 3 | complete |
| `2026-12-14T21-12_faiss_sift1m_hnsw_r1` | faiss | sift1m | hnsw | 100 | 1 | complete |
| `2026-12-14T21-12_faiss_sift1m_hnsw_r2` | faiss | sift1m | hnsw | 100 | 2 | complete |
| `2026-12-14T21-12_faiss_sift1m_hnsw_r3` | faiss | sift1m | hnsw | 100 | 3 | complete |

### A.6 Deviations

Six deviations are recorded in `results/README.md` §Deviations with the run IDs they affect. Three of
them touch Chapter 6: the 20-query warm-up in the 10K MongoDB pilot (that run is plumbing only), the
Atlas index timeout raised from 600 s to 1,800 s, and the two pgvector 1M attempts that failed on a
64 MiB `/dev/shm` before the container was recreated with 1 GiB. The other three are the two interrupted
MongoDB attempts and the Qdrant run killed by an agent restart; none of them produced a file that is
used in any statistic.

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

⟦TBD — regenerate from runs.csv after the CI series completes⟧

### B.3 Excluded and incomplete runs

⟦TBD — regenerate from runs.csv + results/README.md deviations⟧

### B.4 Figures

⟦TBD — list from figures/README.md⟧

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

**No hypothesis test.** No significance test is reported (Q-008 is unanswered). Differences are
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
| SIFT1M download and extract | 2–5 min on a domestic connection | 0.7 GB outside Git |
| Exact ground-truth verification, 200 queries | 21 s | — |
| FAISS HNSW 1M build, `M=16`, `efConstruction=64` | 891.7 s (one core) | 656 MB index, ~1.3 GB peak RSS |
| FAISS 1M measured queries, 1,000 × 3 | 2–5 s per repetition | — |
| pgvector 1M: ingest + HNSW build | see Chapter 6 | see Chapter 6 |
| Qdrant 1M: upsert + HNSW build | see Chapter 6 | see Chapter 6 |
| MongoDB 1M: insert + Atlas index | insert of 1,000,000 documents finished inside 4 min; the Atlas index then reported about 16,000 documents/min, so a full build is tens of minutes on this host (one attempt was still building when the host restarted) | 652 MB collection (`storageSize`); the search index directory was measured at 541 MB after compaction and 1.28 GB in a fresh build |
| Result processing and figures | < 10 s | — |

The RAM requirement is dominated by the base vectors: 1,000,000 × 128 float32 is 512 MB, which the
harness holds in the client process while the server holds its own copy. A host with 8 GiB is enough
for FAISS and marginal for four servers plus a desktop session; the 11.6 GiB host used here swapped
during the MongoDB builds.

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
| `scripts/make_figures.py` | processed CSV → `figures/` |
| `scripts/build_draft.py` | chapters + references → `docs/report/full-draft.md` (TOC, figure/table lists, IEEE renumbering) |
| `scripts/hdf5_to_fvecs.py` | HTTP mirror fallback converter for SIFT1M when the TEXMEX FTP is unreachable |
| `.github/workflows/bench-core.yml` | runs the 13-configuration measurement matrix on one GitHub-hosted runner and uploads the artifacts (D-021) |
| `scripts/check_repo.py`, `sync.py`, `session.py` | the repository's own gate, sync and session tools |
| `results/raw/` | immutable runs; `results/processed/` is generated and never hand-edited |
| `sources/` | references, verification log, evidence map, data and system dossiers |

### D.4 Known limitations of the package

- The MongoDB adapter depends on Atlas local (`mongodb/mongodb-atlas-local`), which is a different
  binary from a self-managed community server with `mongot`; the report says which one it measured.
- The Qdrant client does not expose the on-disk index size, so the size column for Qdrant is measured
  from the container filesystem and labelled as such rather than reported as 0 B.
- The harness has no filter or concurrency field, so those two axes of RQ2 are described but not
  measured.
- Figures are generated from `results/processed/`; a figure whose input is empty is skipped rather
  than drawn from nothing.

## Appendix E — Author contributions and AI-use statement

Owner: Yohannes. Reviewer: All. The source of truth is `contributions/LOG.csv`; the table below is a
summary generated from it, and every claim here can be checked against a ledger row or a commit.

### E.1 Contributions

| Member | Sections and artefacts | Runs and analysis | Review | Ledger entries |
|---|---|---|---|---|
| H (Hayredin) | repository foundation, rules and tooling; Chapters 4 and 5; §§6.1, 6.3, 6.5; Chapter 7; Appendices A, C, D; reference audit | the SIFT1M dataset and ground truth; the four-system harness and adapters; the 10K pilot; the CI benchmark workflow; all recorded experiment rows | Chapter 1 review; the Table 9 draft; cross-reference audit | 24 |
| N (Nahom) | §6.2 (scale, `k` and the unmeasured axes); §6.4 edits and re-verification of Chapter 7 | figures 5, 5b and 7; the figure script; re-verification of recalls, percentiles and build figures against `main.csv` and `runs.csv` | Chapter 6 and 7 figures and tables | 8 |
| Y (Yohannes) | Chapter 1 draft; scope and coordination notes | — | Chapter 1 review threshold; scope decisions D-020 | 8 |
| B (Bemnet) | Chapter 4, 5 and Table 9 were *owned* by B and drafted by H as helper under the ownership rule | — | — | 0 recorded |

**Takeovers and helpers.** Ownership in this project is accountability, not a lock; the rules allow
any member to help or take over and require both people to be credited. B owns Tasks T-018, T-022 and
T-026 and H executed them; H owns the experiment tasks T-029–T-032 and executed them; N owns Chapter 6
and 7 and H drafted the §6.1/6.3/6.5 and §7.1–7.4 text while N wrote §6.2 and produced the figures.
Both names are recorded on each row of `plan/TRACKER.md` and in the ledger.

### E.2 Work distribution

The distribution is uneven and the report says so. Of the logged minutes, H accounts for roughly two
thirds of the recorded work (850 of about 1,295 timed minutes across the three members who logged
sessions), N for about a third (415), Y for a small share (30), and B logged none. The imbalance is
visible in the ledger rather than normalised away: most of H's time went into building the harness,
running the measurements and drafting chapters whose owners were unavailable, while N returned on the
second day and contributed §6.2, the figures and a re-verification pass, and Y contributed Chapter 1
and the Day-1 scope work. No hours are estimated and no contribution is inflated; a member with zero
logged entries is not listed as having done work they did not log.

### E.3 AI use

An AI coding assistant (OpenCode) was used to: draft prose in the report chapters and appendices,
write and refactor the benchmark harness, adapters, processing and repository scripts, and run
grep-style consistency checks across the repository. It was not treated as an author, it did not
decide scope, and it has no authority to introduce evidence.

Every number in Chapter 6 comes from a raw file under `results/raw/` and a processed table under
`results/processed/` generated by `scripts/process_results.py`; every citation points to an entry in
`sources/references.md` that was opened and logged in `sources/verification-log.md`; claims that could
not be supported were written as `⟦TBD⟧` or as an explicit exclusion rather than filled in. Two
corrections were made during review specifically because an AI-drafted sentence overstated what the
study could claim: §1.4 described three measured systems while D-016 had made MongoDB measured, and
§4.6 promised an iso-recall interpolation that the single-point design never allowed. Both are
recorded in the review table of `docs/report/README.md` and in the ledger. If the instructor requires
prompt-level disclosure, the session directory structure (`session.py`) and the commit history record
the sequence of edits.

## Appendix F — Acknowledgments (optional)

Only if true and permitted. Otherwise omit and mark BM-07 optional in `docs/report/README.md`.
