# Benchmark protocol v1

**Status:** draft for the Day 4 freeze (T-025). **Owner:** Bemnet. **Reviewer:** Yohannes.
**Rule:** after D-017 this protocol is frozen; any change is recorded as a deviation in
`results/README.md` and discussed in §7.4.

## 1. Questions this protocol answers

| RQ | Question | Metrics | Evidence |
|---|---|---|---|
| **RQ1** | How do representative systems compare on recall, latency and throughput? | recall@10, p50/p95/p99, QPS at iso-recall | `results/processed/main.csv` |
| **RQ2** | How do performance and resources change with scale, `k`, filtering and concurrency? | recall, latency, RSS, index size, build time | `results/processed/scaling.csv` |
| **RQ3** | What functional and operational trade-offs exist? | supported/partial/no + citation | `docs/report/06-results.md` Table 9 |
| **RQ4** | When should a team choose each category? | decision matrix grounded in RQ1–RQ3 | `docs/report/07-discussion.md` |

The protocol does **not** answer questions about distributed deployments, GPU acceleration, cost of
ownership or production traffic. Those are out of scope and stated as such.

## 2. Design

A quasi-experiment: the same vectors, queries, metric and `k` are sent to each system; the system is
the independent variable; recall, latency, throughput and resource use are the dependent variables.
A structured functional comparison covers what a latency benchmark cannot.

**Measured systems (D-006):**

| System | Version | Deployment | Category | Adapter |
|---|---|---|---|---|
| PostgreSQL + pgvector | PostgreSQL 19.0, pgvector 1.0.0 | Docker, single node | relational + extension | `pgvector_adapter.py` |
| Qdrant | 1.20.3 | Docker, single node | native vector DB | `qdrant_adapter.py` |
| FAISS | 1.16.1 | in-process Python | ANN library (baseline) | `faiss_adapter.py` |
| MongoDB Vector Search | MongoDB 9.0.9 (`mongodb/mongodb-atlas-local`, digest `sha256:c0308ff0c9db`) | Docker, local Atlas, port 27018, `?directConnection=true` | document NoSQL | `mongodb_adapter.py` |

**Documented, measured only if the core is green (D-009):** Redis 8.12.2 vector sets, Milvus 3.0.7
standalone. If not measured, they appear in the functional comparison with "documented, not
measured" and no latency number.

## 3. Data

- **SIFT1M:** 1,000,000 × 128-d, 10,000 queries, official exact top-100, L2. Subsets: 100K, 500K, 1M
  for scaling; pilot 10K.
- **MS MARCO:** 50,000 passages × 384-d, `all-MiniLM-L6-v2`, cosine, fixed query sample, exact
  top-100 computed after embedding. Conditional on D-008.
- **Ground truth:** exact top-100 for every query and every filter, produced by
  `scripts/make_ground_truth.py` and cross-checked (T-021). Stored outside Git with a checksum.

## 4. Environment

Record before the first run:

```
host:        <hostname>
CPU:         <model>, <cores>, <base GHz>
RAM:         <GiB>, <available at start>
disk:        <model>, <free GiB>, <filesystem>
OS:          <distribution, kernel>
Docker:      <version>
Python:      <version>
client libs: <pinned versions from env.lock>
```

All systems run sequentially on the same host. No other workload. Containers are stopped between
systems; free memory is recorded. GPU is not used. Network is loopback only. If a cloud deployment is
used, it is a separate series with the network path stated.

## 5. Parameters

The grid is small and pre-registered (T-025). One default and at most five tuned points per system;
at most 90 minutes of tuning per system.

| System | Build parameters | Query parameter | Fixed |
|---|---|---|---|
| pgvector HNSW | `m` ∈ {16, 32}, `ef_construction` ∈ {64, 128} | `hnsw.ef_search` ∈ {40, 80, 160, 320} | metric L2, `maintenance_work_mem` recorded |
| pgvector IVFFlat | `lists` ∈ {√N, 2√N} | `ivfflat.probes` ∈ {1, 8, 32} | same data, same metric |
| Qdrant HNSW | `m` ∈ {16, 32}, `ef_construct` ∈ {64, 128} | `hnsw_ef` ∈ {40, 80, 160, 320} | cosine/L2 per dataset, quantization off |
| FAISS HNSW | `M` ∈ {16, 32}, `efConstruction` ∈ {64, 128} | `efSearch` ∈ {40, 80, 160, 320} | `IndexHNSWFlat`, L2 |
| FAISS IVF/PQ | `nlist`, `m`, `nbits` (secondary) | `nprobe` | trained on the official learning set |
| MongoDB | index definition per docs | `numCandidates` ∈ {100, 200, 400} | `limit = k`, same filter |
| Redis (if measured) | HNSW, SQ8 off/on | `EF_RUNTIME` | same vectors |
| Milvus (if measured) | HNSW `M`, `efConstruction` | `ef` | standalone |

`k` = 10 primary, 100 secondary. Concurrency = 1 primary, 8 secondary. Filtering = none primary;
1 %, 10 %, 50 % selectivity secondary.

## 6. Run matrix (core)

| Dataset | System | Index | `k` | Reps | Runs |
|---|---|---|---|---|---|
| SIFT1M | pgvector | HNSW | 10, 100 | 3 | 6 |
| SIFT1M | pgvector | IVFFlat | 10 | 3 | 3 |
| SIFT1M | Qdrant | HNSW | 10, 100 | 3 | 6 |
| SIFT1M | FAISS | Flat (exact) | 100 | 1 | 1 |
| SIFT1M | FAISS | HNSW | 10, 100 | 3 | 6 |
| SIFT1M | MongoDB | vector index | 10, 100 | 3 | 6 |
| SIFT1M subsets | all measured | best HNSW | 10 | 1 | scaling |
| MS MARCO 50K | pgvector, Qdrant, FAISS | HNSW | 10 | 3 | 9 (if ready) |

A "run" is one system × one index × one parameter set × one dataset × one repetition. Run IDs follow
`<UTC date>T<UTC time>_<system>_<dataset>_<index>_r<rep>`, e.g.
`2026-12-18T09-14_pgvector_sift1m-hnsw_r1`.

## 7. Procedure

1. **Prepare.** Verify checksums and row counts. Start the target system and wait for readiness.
2. **Load.** Insert vectors in fixed batches (1,000). Measure ingestion time separately.
3. **Build.** Create the index. Measure wall-clock to readiness. Record index size.
4. **Warm up.** 100 queries; discard.
5. **Measure.** Send 1,000 fixed queries (or all 10,000) at the stated `k`, concurrency and filter.
   Record per-query latency and returned IDs. Sample RSS every 250 ms.
6. **Repeat.** Three repetitions; restart the client between repetitions; keep the server up unless
   the protocol says otherwise.
7. **Stop.** Record free memory, stop the container, archive the JSONL and the config.
8. **Audit.** `results/README.md` maps every run ID to system, dataset, index, params, status.

**Timing point.** The harness starts the clock immediately before the client call and stops it after
the response is parsed. Connection setup is outside the timed region; the connection is established
once per worker. For FAISS the call is in-process; this is recorded in the result row.

**Failure handling.** A failed query is logged with its error and excluded from latency percentiles,
but counted in a failure rate. A failed run is kept with `status: failed`; it is never overwritten.

## 8. Fairness rules

1. Same vectors, IDs, queries, metric and `k`.
2. Same host; sequential runs; no competing workload.
3. Pinned versions; config hash in every row.
4. Equal tuning budget; default and tuned both reported.
5. Build, ingest and query time measured separately.
6. Warm-up excluded; three repetitions; percentiles, not just means.
7. Same page-cache policy; stated in the results.
8. Cloud results in a separate series, never on the same axis.
9. Ground truth verified independently.
10. No silent exclusion; every missing run has a reason.

## 9. Analysis plan

- **Main table:** system × index × `k` → recall@k, p50/p95/p99, QPS, index size, build time, RSS.
- **Iso-recall:** interpolate latency at recall 0.90 and 0.95 where the sweep brackets the target;
  if it does not, say "not reached".
- **Pareto:** recall vs p95 and recall vs QPS; mark dominated configurations.
- **Scaling:** 100K → 500K → 1M; report the trend and the saturation point.
- **Filtering:** latency and recall at 1/10/50 % selectivity; compare with unfiltered.
- **Resources:** build time, index size and RSS per million vectors where meaningful.
- **Uncertainty:** median and bootstrap 95 % CI across queries; run-to-run spread reported.
- **No causal claims** about production; mechanisms are hypotheses, labelled as such.

## 10. Reproducibility

A reader must be able to:

```bash
git clone https://github.com/Hayredin950/trw-vector-db-study.git
cd trw-vector-db-study
./scripts/bootstrap.sh "Name" "email"
python scripts/download_data.py --dataset sift1m --dest ../data
python scripts/make_ground_truth.py --dataset sift1m --dest ../data
docker compose -f benchmark/docker-compose.yml up -d
python benchmark/run.py --config benchmark/configs/sift1m-pgvector-hnsw.yaml
python scripts/process_results.py
python scripts/make_figures.py
```

The exact commands, image digests, client versions and config hashes are in Appendix A and
`benchmark/env.lock`. If a step is not scripted, it is not reproducible; fix the script.

## 11. Deviations

Record in `results/README.md`:

| Field | Meaning |
|---|---|
| date | when the deviation happened |
| run IDs | affected runs |
| what changed | parameter, dataset, system, procedure |
| why | the operational reason |
| effect on claims | which sentence/table is affected |

A deviation is not a failure. A silent deviation is.
