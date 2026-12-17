# 5. Comparative framework and methodology

> **Status:** draft for review (T-022). Owner: Bemnet. Worker: Hayredin. Reviewer: Yohannes. The
> binding protocol is [`../methods/benchmark-protocol.md`](../methods/benchmark-protocol.md); this
> chapter explains and justifies it and records what was actually executed. Host and version facts
> are in [`../../benchmark/env.lock`](../../benchmark/env.lock).

## 5.1 Research design and evaluation criteria

The study is a quasi-experiment with a structured functional comparison attached. The independent
variable is the system (and, within a system, the index family); the dependent variables are recall,
latency, throughput, build time and resource use. Everything else — the vectors, the queries, the
metric, `k`, the host and the tuning budget — is held constant, so a difference in a dependent
variable can be attributed to the system rather than to the data.

| RQ | Independent variable | Dependent variables | Held constant |
|---|---|---|---|
| RQ1 | system + index | recall, p50/p95/p99 latency, QPS | data, queries, `k`, host, warm-up |
| RQ2 | scale, `k`, filter selectivity | recall, latency, peak RSS, index size | system, index, host |
| RQ3 | system | supported / partial / no, with a citation | documentation access date |
| RQ4 | synthesis of RQ1–RQ3 | decision matrix | bounded by the measured results |

A controlled benchmark is the appropriate design because the question is comparative: "which system
should a team choose" cannot be answered from vendor documentation, and it cannot be answered from a
single system's numbers either, because the interesting differences are ratios between systems on
identical work. What the design cannot establish is equally important. It does not predict
production behaviour under concurrent traffic at a different scale, it does not explain *why* a
system is slow beyond the index family and deployment it used, and it says nothing about cost of
ownership. Those limits are restated in §7.4 rather than left implicit.

## 5.2 Systems selected and justification

Four systems are measured: three server-based stores and one in-process library. The library is the
baseline that separates "the index is good" from "the database is good": FAISS performs the same HNSW
search without a network hop, a query planner or a storage engine, so the gap between FAISS and a
server-based system is the price of everything the server adds. Two further systems, Redis 8.12.2 and
Milvus 3.0.7, are documented in Chapters 3 and 6 and were not measured, because the core matrix had
to fit the available host time (D-016, D-009).

**Table 3.** Measured systems and what each represents.

| System | Version | Deployment | Category | What it represents | Licence |
|---|---|---|---|---|---|
| PostgreSQL + pgvector | 19.0 / 1.0.0 [17], [18] | Docker, single node, `127.0.0.1:5433` | relational + extension | vectors inside an operational SQL database | PostgreSQL Licence [33] |
| MongoDB Vector Search | 9.0.9 [27], [28] | Docker, local Atlas, `127.0.0.1:27018` | document store | vectors inside a document database, search as a managed component | SSPL [34] |
| Qdrant | 1.20.3 [19], [20] | Docker, single node, `127.0.0.1:6333` | native vector database | purpose-built vector engine | Apache-2.0 |
| FAISS | 1.16.1 [21], [22] | in-process, no server | ANN library | the index alone, as a lower bound on latency | MIT |

Two exclusions need a reason rather than silence. Managed cloud services (Pinecone, Weaviate Cloud,
Zilliz Cloud) were excluded because their latency includes a wide-area network and their cost model
would dominate the comparison; GPU indexes were excluded because the host has no GPU, and reporting a
CPU-only comparison as if it covered GPU behaviour would misstate the state of the art. Redis and
Milvus remain in the functional comparison with "documented, not measured" in every performance
cell, which is the honest label rather than an omission (Chapter 6, Table 9).

## 5.3 Datasets and embedding models

**Table 4.** Datasets, ground truth and licence.

| Dataset | Size | Dim | Metric | Queries | Ground truth | Role | Licence |
|---|---|---|---|---|---|---|---|
| SIFT1M [16] | 1,000,000 | 128 | L2 | 10,000 | official exact top-100, reproduced | primary benchmark | research use, TEXMEX |
| SIFT 100K subset | 100,000 | 128 | L2 | 1,000 | recomputed exactly on the subset | one smaller-scale point | as above |
| SIFT 10K / 500K subsets | 10K–500K | 128 | L2 | 1,000 | recomputed exactly per subset | not reported: 10K pilots are superseded, 500K was not built | as above |
| MS MARCO passages [14] | 50,000 | 384 | cosine | 500 | exact top-100 after embedding | conditional, semantic realism | non-commercial research only [32] |

SIFT1M is the primary dataset for three reasons: it is the standard benchmark of the ANN literature,
so its numbers can be compared with published ones [10]; its vectors are already descriptors, so no
embedding model sits between the data and the index; and it ships 100,000 learning vectors, which an
IVF index needs for training [16]. Its limitation is equally clear: 128-dimensional SIFT descriptors
are not sentence embeddings, and an ANN result on them says nothing about semantic relevance.

MS MARCO was the planned counterweight — real passages, real queries, 384-dimensional
`all-MiniLM-L6-v2` embeddings [31], cosine distance — and it is conditional on time (D-008). If it is
not measured, the report says so and the semantic claim stays untested; what MS MARCO would have
added is *distributional realism*, not more statistical power.

Ground truth is not taken on trust. The exact top-100 for SIFT1M was recomputed by brute force and
compared with the official file on a 200-query sample: 200 of 200 top-100 sets were identical. Any
subset gets its own exact ground truth computed on that subset, because the nearest neighbours of a
100,000-vector subset are not the nearest neighbours within the full million. Recall is scored
against the exact top-`k` for the same `k` and the same query, and never against relevance labels.

## 5.4 Experimental setup

Every reported measurement ran on one host: a GitHub-hosted `ubuntu-latest` runner
(`runnervm5g69j`, Azure VM) with a 4-vCPU Intel Xeon Platinum 8573C, 15.6 GiB of RAM, Ubuntu 26.04.1
with kernel 7.0.0-1020-azure, Python 3.13.18 and Docker 29.4.2, in Actions run `50003338380` on
2026-12-17 (D-021). The virtual machine had a 145 GB root filesystem with 87 GB free at the start.
All containers bind to loopback, and the benchmark process runs on the same machine, so server-based
systems pay a Docker bridge hop while FAISS pays none. That asymmetry is part of what is being
measured, not an accident: it is a deployment a student team can run without owning benchmark
hardware, and §7.4 states how it limits the generalisation. An earlier series on the authors' laptop
(2026-12-14/15) is superseded under D-021, kept unedited under
`results/raw/superseded-laptop-2026-12-15/` and excluded from every table. Versions, host facts and
the exact container tags are recorded in `benchmark/env.lock` and repeated in Appendix A; image
digests and exact resolved client-library versions were not captured by the workflow and are not
claimed.

**Sequencing.** Only one configuration is benchmarked at a time, on one runner, because running two
servers concurrently on four shared vCPUs would make every latency number a function of the other
system's load. Each run builds
its own index from scratch, measures build and ingest time, performs 100 warm-up queries outside the
timed region, and then runs the measured queries in three repetitions. Each repetition is written to
its own immutable JSONL file with a header (versions, shape, parameters, config hash, start time) and
a footer (summary statistics, index size, peak RSS); a run without a footer is reported as
`incomplete` and never used. Fig. 4 summarises the workflow and the points at which time, size and
memory are measured.

**Fig. 4.** Benchmark workflow and measurement points: SIFT1M is indexed once per system (build time,
index size, peak RSS and ingest time measured), 100 warm-up queries are excluded, and 3 × 1,000
measured queries are scored against exact L2 top-100 ground truth. One system runs at a time on one
host, with the same vectors, query IDs, metric and `k` for every system. Conceptual diagram.

**Table 5.** Parameter grid and tuning budget (pre-registered in `benchmark/configs/grid.yaml`).

| System / index | Build parameters | Query parameter | Core value used | Grid |
|---|---|---|---|---|
| pgvector HNSW | `m`, `ef_construction` | `ef_search` | `m=16`, `ef_construction=64`, `ef_search=160` | `m` 16/32, `ef_construction` 64/128, `ef_search` 40–320 |
| pgvector IVFFlat | `lists` | `probes` | — | `lists` 1000/2000, `probes` 1/8/32 |
| Qdrant HNSW | `m`, `ef_construct` | `hnsw_ef` | `m=16`, `ef_construct=64`, `hnsw_ef=160` | as pgvector |
| MongoDB vector index | none exposed | `numCandidates` | 200 | 100/200/400 |
| FAISS HNSW | `M`, `efConstruction` | `efSearch` | `M=16`, `efConstruction=64`, `efSearch=160` | as pgvector |
| FAISS IVF-PQ | `nlist`, `m`, `nbits` | `nprobe` | — | `nlist` 1024/4096, `m` 16/32, `nbits` 8 |

The budget is one default point per system plus at most five tuned points, ninety minutes of tuning
per system, and the same budget for every system. The core series reported in Chapter 6 uses the
default point at `k = 10` and `k = 100`, three repetitions each, unfiltered. Where the sweep was not
completed, the report says so and does not present an interpolated iso-recall point as measured.

## 5.5 Metrics and measurement procedure

**Table 6.** Metrics, definition and instrument.

| Metric | Definition | Instrument | Unit |
|---|---|---|---|
| recall@k | \|return \| truth\| / k against exact top-`k` | `recall_at_k` | ratio 0–1 |
| p50 / p95 / p99 latency | percentiles over measured queries | `perf_counter` around one search call | ms |
| throughput | 1,000 / (sum of measured latencies) for the single-client loop | derived | queries/s |
| build time | wall clock for index construction, excluding ingest | adapter timer | s |
| ingest time | wall clock for inserting the base vectors | adapter timer | s |
| index size | system-reported size of the index or collection | adapter metadata | bytes |
| peak RSS | `ru_maxrss` of the benchmark process | `resource` | bytes |

The timing point is deliberate: the client clock starts immediately before the search call and stops
immediately after the ids are returned, so serialization and the network hop are inside the
measurement. That is the latency a caller experiences, not the server's internal service time.
`peak_rss` is the RSS of the benchmark process; for server-based systems the server runs in a
container and its memory is reported separately, which is why index-size rows for those systems
describe the index rather than the process.

The query sample is fixed before the run: 1,000 queries drawn from the 10,000 with `numpy`'s
`default_rng(42)`; the seed is recorded in every header together with the configuration hash, so
two runs of the same configuration score the same queries. Warm-up queries are the first 100 of that sample and are excluded from every
statistic. Repetitions are reported individually in the raw files and aggregated in Chapter 6 with a
bootstrap interval that resamples queries, not runs.

Failures are data. A query that raises is recorded with its error and excluded from the latency
statistics; a run that cannot build an index is recorded as failed with the reason and appears in the
results index as a failed row rather than being deleted.

## 5.6 Validity controls and reproducibility

**Internal validity.** The same vectors, the same query ids, the same `k`, the same host and the same
warm-up protocol apply to every system; runs are sequential; container images are pinned by tag
(`pgvector/pgvector:pg19`, `qdrant/qdrant:v1.20.3`, `mongodb/mongodb-atlas-local:latest`) and
system versions are recorded in every raw header. Image digests and exact resolved client versions
were not captured, so a silent upstream change to a `latest` or minor-version tag cannot be ruled
out. The threats that remain are load from the shared virtual machine and the Docker bridge hop
discussed above. Both are reported, and the run index in `results/README.md` records every deviation
with its reason — including the single-repetition subset and exact-baseline rows and the
first-repetition settling behaviour of Qdrant and MongoDB.

**External validity.** One host, one node, one primary dataset, four systems. The results support
statements of the form "on this hardware, at this scale, with this index family", and the report
keeps them in that form. They do not support statements about clusters, GPUs or production traffic.

**Construct validity.** Recall@k measures agreement with exact nearest neighbours, not semantic
quality; p50 latency measures one client's experience, not a service level objective; index size
measures the index, not the whole deployment. Each metric is reported next to what it does not
measure.

**Statistical validity.** Latency distributions are right-skewed, so medians and high percentiles are
reported instead of means, with bootstrap intervals over queries; run-to-run spread is reported
separately as the minimum and maximum recall across repetitions rather than hidden inside a single
interval. No significance test is applied to a comparison the design cannot support at this scale.

**Reproducibility.** Every stage is one command: `scripts/download_data.py` for the data,
`scripts/make_ground_truth.py` for the ground truth, `python benchmark/run.py --config …` for a run,
`scripts/process_results.py` for the tables; the reported matrix is also reproducible on a fresh
runner through `.github/workflows/bench-core.yml` (D-021). Configuration files are in
`benchmark/configs/`, run ids encode system, dataset, index and repetition, and Appendix D maps each
claim to the file that produces it. A reader with the repository and the data can regenerate every
number in Chapter 6; a reader without the data can still audit the method.
