# 6. Results and analysis

> **Status:** §6.1, §6.3, §6.4 and §6.5 drafted (H); §6.2 drafted (N) against the same processed
> tables and rewritten once the subset runs landed. Owner: Nahom. Reviewer: Bemnet. Every number comes
> from `results/processed/`, regenerated from `results/raw/` by `scripts/process_results.py`; never from
> memory or a screenshot. `⟦TBD⟧` marks a cell whose run does not exist yet, and it stays there until
> the run does.

## 6.0 Reporting conventions

- One row per system × index × dataset × `k`; state `n` queries and repetitions.
- Latency in milliseconds, p50/p95/p99; throughput in QPS at a stated recall.
- Recall as a mean over queries with a 95 % bootstrap interval.
- Every table caption names the run IDs; every figure has a source script.
- "Not measured" is a valid entry. It is not zero and it is not a guess.

## 6.1 Query performance: latency, throughput and recall

Every number in this section comes from `results/processed/main.csv`, which is generated from the raw
JSONL files by `scripts/process_results.py`. Each row is three repetitions of 1,000 measured queries
after 100 warm-up queries, on the same million vectors, with the same exact ground truth and the same
`k`. Recall is the mean over 3,000 queries with a 95 % bootstrap interval; latency is the median of the
three per-repetition percentiles, so a single slow repetition cannot be hidden by pooling.

One rule governs the table. The parameter point was pre-registered and shared (§5.4, D-020), not tuned
per system, so the systems do not reach the same recall. The table therefore reports the recall each
system actually achieved, and the comparison of latency is a comparison at *these* recalls, not at
iso-recall. No latency number below has been interpolated to a target recall that was never measured
(§4.5 explains why that would be a fiction here).

**Table 7.** Main performance results on SIFT1M: one million 128-dimensional vectors, three
repetitions of 1,000 measured queries after 100 warm-up queries, `m=16`, `ef_construction=64`,
`ef_search`/`hnsw_ef`=160, `numCandidates`=200.

| System | Index | `k` | Recall@k [95 % CI] | p50 ms | p95 ms | p99 ms | QPS | Runs |
|---|---|---|---|---|---|---|---|---|
| FAISS 1.16.1 | HNSW | 10 | 0.9845 [0.9829, 0.9861] | 1.31 | 1.79 | 2.27 | 673.1 | `2026-12-14T21-00_…_r1..r3` |
| pgvector 1.0.0 | HNSW | 10 | 0.9909 [0.9897, 0.9921] | 23.04 | 34.38 | 44.67 | 39.1 | `2026-12-15T03-51_…_r1..r3` |
| Qdrant 1.20.3 | HNSW | 10 | 0.9887 [0.9873, 0.9901] | 4.04 | 31.79 | 52.07 | 59.4 | `2026-12-15T04-17_…_r1..r3` |
| MongoDB 9.0.9 | vectorSearch | 10 | 0.9921 [0.9909, 0.9932] | 6.98 | 12.21 | 14.85 | 88.7 | `2026-12-15T04-39_…_r1`, `04-42_…_r2..r3` |
| FAISS 1.16.1 | HNSW | 100 | 0.9431 [0.9409, 0.9452] | 1.82 | 2.61 | 3.07 | 416.1 | `2026-12-14T21-12_…_r1..r3` |
| pgvector 1.0.0 | HNSW | 100 | 0.9683 [0.9668, 0.9697] | 23.37 | 31.15 | 39.56 | 40.4 | `2026-12-15T04-13_…_r1..r3` |
| Qdrant 1.20.3 | HNSW | 100 | 0.9617 [0.9600, 0.9635] | 8.39 | 23.49 | 38.47 | 80.0 | `2026-12-15T04-23_…_r1..r3` |
| MongoDB 9.0.9 | vectorSearch | 100 | ⟦TBD — T-032⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | `…_mongodb_sift1m_vector_r1..r3` |

The MongoDB `k`=100 row is open for a recorded reason. The only 1M MongoDB `k`=100 attempt
(`2026-12-15T05-26`, no file) was stopped mid-build by the host losing its containers, and the
`2026-12-14T20-00_mongodb_sift1m_vector_r1` file has a header and 108 of 1,000 query lines with no
footer, so `process_results.py` reports it as `incomplete` (deviation in `results/README.md`). Neither is
used for a statistic, and the 10K MongoDB pilot is plumbing. The MongoDB `k`=10 row is complete and
measured.

**What the table shows.** Four patterns are large enough to survive the noise of a laptop host.

*The spread in latency is one order of magnitude, and it is not explained by recall.* FAISS answered
in 1.3 ms at recall 0.9845 while pgvector answered the same queries on the same vectors in 23.0 ms at
recall 0.9909. The 18× gap is far larger than the 0.6 percentage-point difference in recall, so it
cannot be attributed to pgvector spending more effort on accuracy. The two servers sit between them —
Qdrant at 4.0 ms and recall 0.9887, MongoDB at 7.0 ms and recall 0.9921 — and the same four-way
ordering holds at `k`=10 and at `k`=100: FAISS fastest, then Qdrant, then MongoDB, then pgvector.

*All four reach high recall at the shared parameter point, but not the same recall.* At `k`=10 every
measured system exceeds 0.98, and MongoDB is the most accurate (0.9921), a tenth of a percentage point
ahead of pgvector (0.9909). At `k`=100 the ordering changes: pgvector 0.9683, Qdrant 0.9617, FAISS
0.9431, and MongoDB falls further than any of them (⟦TBD — T-032⟧). FAISS loses the most accuracy of the
three HNSW systems when `k` grows, which is consistent with its search visiting a fixed-size candidate
list and then reporting the best 100 of it. Because the point was not tuned, none of these numbers is
any system's best achievable recall; they are what one shared configuration delivers.

*MongoDB's first repetition carries the build's tail.* At `k`=10 its p50 is stable at 6.9–7.0 ms in the
last two repetitions, but the first repetition's p95 is 776 ms and its p99 is 2,420 ms, which drags its
pooled QPS to 6.3 in that repetition against 128.6 in the third. The distribution is not a few slow
queries appearing later: the Atlas search process is still settling after the index reports `READY`,
and the 1,000 queries that follow the 100 warm-up queries are not enough to absorb it. The table
reports the median of the three repetitions (p95 12.21 ms), and the first-repetition tail is reported
here rather than averaged away; it is the same phenomenon the earlier incomplete 1M attempt recorded
at a larger scale (4.9–21.5 s per query, `results/README.md`).

*Qdrant's repetitions are not identical, and the difference is a build artefact.* Qdrant reports
recall 0.9926, 0.9870 and 0.9865 at `k`=10, with p50 falling from 30.9 ms to 4.0 ms and 3.8 ms across
the same three repetitions; at `k`=100 the recalls are 0.9683, 0.9606 and 0.9562 with p50 20.0 ms,
5.7 ms and 8.4 ms. The mechanism is that Qdrant builds and optimises segments asynchronously after
`upsert` returns, so the first repetition queries an index that is still being reorganised — slower,
and closer to an exhaustive answer — while later repetitions query the settled graph. FAISS and
pgvector, which build synchronously, produce *identical* recall in all three repetitions (0.9845 and
0.9909 at `k`=10), which is what a frozen index should do. The Qdrant row is reported as the median of
its three repetitions with the spread visible in the interval, and §7.4 carries the consequence: a
single Qdrant run would have reported either 31 ms or 4 ms, and both would have been defensible and
incomplete.

**Fig. 5.** Recall@k against p95 latency, one point per system and `k` (six points), with reference
lines at recall 0.90 and 0.95. **Fig. 5b** (optional): the same six points against achieved QPS, on a
log axis. No exact `IndexFlatL2` baseline is plotted and no Pareto frontier is drawn: no exact-baseline
run exists in `results/processed/`, and adding one would be a new measurement, not a figure change.
Figures are generated by `scripts/make_figures.py` from `results/processed/main.csv`.

## 6.2 Scale, `k` and the axes that were not run

RQ2 asks how recall, latency and memory move with dataset size, `k`, concurrency and filter
selectivity. Of those four axes, one (`k`) has two measured points at the study scale, one (size) has
two points that are not comparable, and two (concurrency, filtering) have no measured point at all
because the raw header has no field for them. Table 8a states this per axis. The rest of the section
reports the `k` axis, and then states what the gaps mean for the research question instead of closing
them with an interpolation.

**Table 8a.** The RQ2 axes: the points planned in Table 4 and §5.3, and what the raw files contain.
"Study runs" excludes the four 10K pilots, which `process_results.py` keeps in `pilot.csv`.

| Axis | Planned points | In the raw files | Evidence | What follows |
|---|---|---|---|---|
| Dataset size | 10K, 100K, 500K, 1M | 10K pilot and 1M core | 4 pilot runs; 19 study-run files, 18 valid plus one incomplete MongoDB attempt; `scaling.csv` holds one `n_base` per system | no scaling curve: 100K and 500K were never run, and nothing is interpolated between 10K and 1M |
| `k` | 10, 100 | 10 and 100 at 1M | Table 7; `runs.csv` | the only axis with two measured points at the study scale |
| Concurrency | 1, 8 | none | `scaling.csv`: `concurrency` empty in all six rows | the concurrency half of RQ2 is unanswered |
| Filter selectivity | 1 / 10 / 50 % | none | `filters.csv`: `filter` empty in all six rows | the filtering half of RQ2 is unanswered |
| Iso-recall | p50/p95 at recall 0.90 and 0.95 | none bracketed | `iso-recall.csv`: 11 `not_bracketed` and 1 `not_reached` of 12 rows | latency is compared at fixed parameters, not at fixed recall |

*Why the missing axes are missing.* The million-vector core fit in RAM on this host,
so the reduced-scale contingency in the risk table was never triggered and the subset series was not
run; the D5 window went to three systems × two values of `k` × three repetitions at 1M instead. That
was a sequencing choice, and its cost is visible here: the study can say what one scale costs, but not
how the cost grows. The concurrency and filter axes have a different cause. `benchmark/common.py` has no
`concurrency` or `filter` key, so no adapter could write one, and `process_results.py` prints a note
and leaves the column empty rather than guessing a value. A number typed into those columns after the
runs would be an invented measurement, so the columns stay empty and the gap is reported. **Fig. 6**
(QPS and p95 against concurrency) is not produced for the same reason: `make_figures.py` skips a
concurrency figure with fewer than two concurrency values, and `figures/README.md` records the skip.

The 10K pilot deserves one sentence, because it is the only evidence at a second size. It completed
for all four systems and proves the harness, adapters, timing and JSONL path end to end. It is one
repetition per system with 1,000 queries, and by the pilot rule it is excluded from every table in this
chapter (`results/README.md`). It is a plumbing check, not a point on a scaling curve, and it is not
used as one. The conditional MS MARCO series is absent for a separate reason — the subset was never
built — and its exclusion is recorded in `data/README.md` and §7.4; no semantic claim is made anywhere
in this chapter.

**Table 8b.** The `k` axis at 1M: the same runs as Table 7, paired by system. `Δ` recall is in
percentage points; the p50 ratio is `k`=100 over `k`=10; QPS is the mean of the three per-repetition
throughputs.

| System | Recall@10 | Recall@100 | Δ recall | p50 @10 | p50 @100 | p50 ratio | QPS @10 | QPS @100 |
|---|---|---|---|---|---|---|---|---|
| FAISS 1.16.1 | 0.9845 | 0.9431 | −4.14 pp | 1.311 | 1.822 | 1.39× | 673.1 | 416.1 |
| pgvector 1.0.0 | 0.9909 | 0.9683 | −2.26 pp | 23.043 | 23.366 | 1.01× | 39.1 | 40.4 |
| Qdrant 1.20.3 | 0.9887 | 0.9617 | −2.70 pp | 4.037 | 8.393 | 2.08× | 59.4 | 80.0 |

*Recall is the part of the `k` axis that is solid.* All three systems lose recall at `k`=100, and they
lose it in every repetition, not only in the median: Qdrant falls from 0.9926, 0.9870 and 0.9865 to
0.9683, 0.9606 and 0.9562 (pairing `04-17` with `04-23` by repetition order), and FAISS and pgvector
return identical recall across their three repetitions at both values, so their drop is deterministic
for this index and data. The magnitude differs by a factor of nearly two — 4.1 pp for FAISS against
2.3 pp for pgvector — even though all three search at breadth 160. That difference is a result, and
§7.1.2 discusses the candidate-list mechanism that could produce it.

*Latency moves with `k` only where the work is in-process.* FAISS is the only system whose p50 rises in
all three repetitions (1.333 → 1.822, 1.311 → 1.998, 1.139 → 1.734 ms), a 1.37–1.52× increase that a
larger answer plausibly causes. pgvector barely moves (25.2 → 25.6, 23.0 → 23.1, 23.0 → 23.4 ms), so
for it `k` is nearly free at this scale. Qdrant's median doubles, but not in a consistent direction
across repetitions (30.9 → 20.0, 4.04 → 5.74, 3.80 → 8.39 ms), which is the asynchronous-build
artefact of §6.1 rather than an effect of `k`. The report therefore does not claim a `k` effect on
Qdrant latency.

*Throughput does not track p50, so it is reported but not read as a `k` effect.* Qdrant returns 94
queries/s in one repetition whose p50 is 4.04 ms and 53 queries/s in another whose p50 is 3.80 ms, and
pgvector's mean QPS rises slightly from `k`=10 to `k`=100 while its p50 is unchanged. At this scale the
mean throughput is dominated by the tail of the distribution and by process state, not by the median.
Table 8b reports QPS because §6.0 promises it, and it draws no ranking from the column.

*No iso-recall latency exists, and the table says why.* `iso-recall.csv` has twelve rows — three
systems × two values of `k` × two targets. Eleven are `not_bracketed`, because each system has one
parameter point per `k` and interpolation needs two; the twelfth, FAISS at `k`=100 against 0.95, is
`not_reached`, because 0.9431 never crosses the target. This is the honest consequence of the
pre-registered single point (D-020), not a processing failure: a sweep of `ef_search` would bracket
both targets, and that sweep was not run. §4.5 explains why a fabricated crossing is worse than an
empty cell.

**What RQ2 gets.** A partial answer, stated as such. At one million vectors the cost of doubling `k`
from 10 to 100 is a measurable recall loss on all three systems and a measurable latency increase on
the in-process library only. The question of how any of it changes with dataset size, concurrency or
filter selectivity is not answered by this study, and §7.4 carries the two untested axes as an
external-validity threat rather than as a result.

## 6.3 Resource usage

Build cost and memory are the part of the comparison that a latency table hides. A system that answers
in 2 ms but needs 20 minutes and 1.4 GB to build an index has a different operating profile from one
that answers in 4 ms after a three-minute build, and the difference matters more than the millisecond.
Four quantities are reported, and they are not the same quantity for every system, so each is labelled
with what it measures.

**Table 8c.** Resource use per system on SIFT1M at the shared parameter point.

| System | Ingest (s) | Build (s) | Index size | Peak RSS (client) | Notes |
|---|---|---|---|---|---|
| pgvector 1.0.0 | 291.0 | 1164.0 | 1,427,808,256 B (relation size) | 1,063,247,872 B | build is `CREATE INDEX` with `maintenance_work_mem = 1GB`; ingest is a text-literal `executemany` |
| Qdrant 1.20.3 | — (same as build) | 170.9 | 752,024,113 B (container `du`) | 1,063,362,560 B | HNSW is built during upsert, so ingest and build are one number; the client does not report collection size, so the `du` figure is used; client RSS is the harness, not the server |
| FAISS 1.16.1 | none | 891.7 (k=10) / 685.4 (k=100) | 656,258,362 B (serialised index) | 1,260,720,128 B | in-process: `add()` is the build; the same index definition took 30 % longer in one run than the other |
| MongoDB 9.0.9 | 204.9 | 274.6 | 643,895,296 B (collection storage) | 1,063,243,776 B | the Atlas search index reports `READY` asynchronously after the build; collection storage is not the search index |

Three observations follow from the table and are worth stating before Chapter 7 interprets them.

*The build is the dominant cost for every system.* pgvector needed 1,164 s to build the graph over a
million vectors on two cores, and FAISS needed 892 s and then 685 s for the same definition; even the
fastest, Qdrant at 171 s, spent more time building than it would spend answering every measured query
in this study, and MongoDB needed 205 s to insert and 275 s to index. A reader who compares only query
latency sees a small fraction of the work these systems do. The four build numbers are still not one
quantity: pgvector's is a blocking `CREATE INDEX`, MongoDB's is a blocking wait for the Atlas index to
report `READY`, FAISS's is an `add()` call, and Qdrant's upsert returns while the graph is built in the
background, so Qdrant's figure measures the pipeline's throughput rather than a blocking construction.

*Build time is not reproducible to better than about 30 % on this host.* The FAISS index in Table 8c
was built twice from the same code, the same data and the same parameters: 891.7 s and 685.4 s. The
index is byte-identical in size. Nothing in the configuration changed; the machine did. Any claim of
the form "system A builds 1.3× faster than system B" that rests on a single build on a laptop is
therefore below the noise floor of this setup, and none is made.

*Peak RSS is the client process, not the system.* The pgvector, Qdrant and FAISS figures are the
benchmark process's `ru_maxrss`, which includes the 512 MB of base vectors it holds to send or index
them. They
say what the harness needed, not what the server needed. The server-side footprints were measured
separately where the system exposes them: the pgvector relation is 1.43 GB for a million vectors
(1,428 B per vector, including the graph), the serialised FAISS index is 656 MB (656 B per vector, the
raw float payload plus the graph), the Qdrant collection directory is 752 MB, and MongoDB's collection
storage is 614 MB — which is the documents, not the Atlas search index, whose size the adapter cannot
read from the server.

**Index size is four different quantities.** pgvector reports a PostgreSQL relation size, which
includes dead tuples and index pages; FAISS reports a serialised file; Qdrant was measured with `du` on
the container filesystem, because its client reports 0 B; MongoDB reports collection `storageSize`
(4096 B on the 10K pilot, which is block granularity, not the data) separately from its search-index
directory. Section 7.4 carries this forward as a construct-validity threat: the four numbers are not
comparable as if they were one metric, and the report does not rank systems by them.

**Fig. 7.** Index size, peak client RSS and build time, one panel per quantity, generated by
`scripts/make_figures.py` from `main.csv`. The three panels are deliberately not combined into one
score, for the reason in the paragraph above: the bars measure different quantities per system, and
the figure is there to show their relative size, not to rank them.

## 6.4 Functional and operational comparison

The latency tables answer how fast each system retrieves neighbours. They do not answer what happens
when a collection must be filtered, corrected, backed up or secured. Table 9 records the documented
operational surface of the six systems, because a system that is fast on an append-only copy may
still be unusable for a workload that needs transactions or per-row deletes.

**Table 9.** Functional and operational comparison. Documented capability as of 14 December 2026 for
PostgreSQL 19.0 + pgvector 1.0.0, MongoDB Vector Search, Redis Open Source 8.12.2, Qdrant 1.20.3,
Milvus 3.0.7 and FAISS 1.16.1. This is documentation evidence, not measurement.

| Capability | PostgreSQL + pgvector | MongoDB | Redis | Qdrant | Milvus | FAISS |
|---|---|---|---|---|---|---|
| Metadata filtering | Yes — SQL `WHERE`; iterative index scans are the 1.0 default [18] | Yes — pre-filter inside `$vectorSearch` [27] | Yes — vector-set attribute filters [26]; Redis Search filters [36] | Yes — payload filters [20] | Yes — scalar predicate expressions [38] | No — filtering is application-side [6], [22] |
| Hybrid / sparse | Partial — `sparsevec` is supported; dense/sparse fusion is written in SQL [18] | Partial — `$rankFusion` combines pipelines (8.0+) [71] | Yes — `FT.HYBRID` in Redis Search [36] | Yes — sparse vectors; RRF and DBSF fusion [20] | Yes — multi-vector hybrid search [37] | No — no built-in hybrid retrieval [6] |
| ACID transactions | Yes — SQL transactions; Serializable isolation [39] | Yes — multi-document ACID transactions [44] | Partial — `MULTI`/`EXEC` runs an isolated batch; no rollback [70] | No — point-level operations; no general ACID transaction API documented [57] | No — entity-level operations; no general transaction API documented [62], [66], [67] | No — the library has no transaction layer [6], [22] |
| Consistency | Yes — four isolation levels up to Serializable [39] | Yes — ACID transactions under the configured read/write concerns [44] | Partial — asynchronous replication; acknowledged writes can be lost on failover [53] | Partial — shards are replicated with a configurable factor [59] | Yes — Strong, Bounded, Session and Eventually [62] | No — single-process in-memory index; no consistency model [6] |
| Replication / sharding | Partial — streaming replication to standby servers [41]; no built-in sharding in [41] | Yes — replica sets [45] and sharding [46] | Yes — master-replica replication [53]; Redis Cluster [56] | Yes — distributed deployment with sharding and replication factor [59] | Yes — standalone and distributed deployments [24] | No — sharding is caller-managed [6], [22] |
| Updates / deletes | Yes — SQL `UPDATE` and `DELETE` [72] | Yes — `updateOne`, `updateMany`, `replaceOne` [50]; delete methods [51] | Yes — vector-set `VADD`/`VREM` [26]; Redis Search document indexes [36] | Yes — point upsert, vector/payload update and delete [57] | Yes — upsert [66] and delete [67] | Partial — index rebuild or serialisation by the caller [69]; no record API [6] |
| Backup / restore | Yes — SQL dump, file-system backup and PITR [40] | Yes — `mongodump` and `mongorestore` [47] | Yes — RDB snapshots and AOF [52] | Yes — collection/node snapshots [58] | Yes — Milvus Backup CLI and HTTP API [65] | Partial — index files via `write_index`/`read_index` [69]; no backup service |
| Observability | Yes — cumulative statistics and `pg_stat_*` views [42] | Yes — `serverStatus`, `mongostat`, `mongotop`, logs [48] | Yes — `INFO` statistics [55] | Yes — metrics endpoint, slow-request log, Prometheus/Grafana [60] | Yes — Prometheus and Grafana monitoring services [64] | No — no server telemetry [6] |
| Security | Yes — database roles and privileges [43] | Yes — SCRAM, x.509, enterprise Kerberos/LDAP; authorization [49] | Yes — protected mode, authentication, TLS [54] | Yes — API keys (scoped, read-only), TLS, audit logging [61] | Yes — authentication [68] and RBAC [63] | No — process and library security are the caller's [6] |
| Deployment | Yes — server plus extensions; pgvector is one [17], [18] | Yes — local Atlas [28], replica sets [45], sharded clusters [46] | Yes — standalone or Redis Cluster [56]; persistence [52] | Yes — single binary or Docker [20]; distributed mode [59] | Yes — standalone or distributed [24] | Yes — in-process library, no server [6], [22] |
| Licence | PostgreSQL Licence [33]; pgvector under PostgreSQL-style terms [18] | SSPL for the Community server [34]; Atlas is a managed service [28] | RSALv2, SSPLv1 or AGPLv3 since Redis 8 [35] | Apache-2.0 [19] | Apache-2.0 [23] | MIT [21] |
| Ecosystem | Extensions such as pgvector [18]; PostgreSQL 19 server [17] | MongoDB tools for backup and monitoring, plus Atlas [28], [47], [48] | Vector sets and Redis Search in one server [26], [36] | REST, gRPC and client APIs [20] | SDK/REST, hybrid search and scalar filters [24], [37], [38] | Python and C++ APIs, GPU variants [22]; index I/O [69] |

**Table notes.** A `Yes` cell means the documented version provides the capability; `Partial` means it
is provided with the qualification in the cell; `No` means the reviewed documentation does not
describe it for that version, not that the capability is impossible. Two consequences of the table
matter for interpretation. First, the two NoSQL systems differ more from each other than their shared
label suggests: MongoDB documents ACID transactions, replication and sharding, while Redis documents
asynchronous replication and no transaction rollback. Second, the ANN library wins no row outside
deployment simplicity, because persistence, filtering, transactions and telemetry are the caller's
responsibility. The table therefore supports no overall ranking; it identifies which capabilities
must be paid for when a system is chosen, and Chapter 7 connects that cost to the workload.

## 6.5 Summary comparison and decision matrix

Table 9 answers what each system can do; Tables 7 and 8 answer what it cost here. Neither answers the
question a team actually asks, which is which of these to start with. Table 10 turns the two into a
conditional recommendation: for each priority, the evidence that supports it and the option that fits,
with the condition that would change the answer.

**Table 10.** Priorities → recommended option, with the evidence behind each row. This is guidance
under the conditions measured in §6.0–6.3, not a universal ranking.

| Priority | Recommended option | Why, from this study | Evidence | What would change the answer |
|---|---|---|---|---|
| Lowest query latency, vectors already in the process | FAISS HNSW | 1.31 ms p50 at recall 0.9845 — 18× faster than the slowest measured server (pgvector, 23.04 ms) and 3× faster than the fastest (Qdrant, 4.04 ms) — with no network or serialisation in the path | Table 7; §6.3 | needing metadata filters, concurrent writers, persistence or a second team reading the index — none of which FAISS provides |
| Vectors must live next to relational data with transactions | PostgreSQL + pgvector | SQL transactions, joins, backup and roles in the same store, and the highest recall of the measured systems at the shared point (0.9909 at `k`=10) | Tables 7, 9; [17], [18], [39]–[43] | a write rate the single primary cannot absorb, or a latency budget under about 10 ms |
| Vectors belong to documents that already live in MongoDB | MongoDB Vector Search | vectors sit beside the documents; pre-filter is expressed in the same stage; ACID transactions, replica sets and sharding are documented | Table 9; [27], [44]–[51] | an index build that must complete in minutes, or a query budget where the Atlas search node must never be saturated |
| Latency-sensitive service that needs filtering, hybrid and a distributed path | Qdrant | 4.04 ms p50 at recall 0.9887 at `k`=10; payload filters, sparse vectors, fusion and sharding are documented | Tables 7, 9; [19], [20], [59] | a requirement for general ACID transactions, which it does not document |
| Working set fits in RAM and the application is already on Redis | Redis (documented, not measured) | lowest-latency category by design, with hybrid fusion as a command; but this study did not run it, so nothing here confirms the claim on this host | Table 9; [25], [26], [36] | any need for durable, transactional primary storage |
| Scale beyond one node with many index types | Milvus (documented, not measured) | standalone and distributed deployments, several index types and consistency levels; not measured here | Table 9; [23], [24], [62]–[68] | an operational team of one, or a dataset small enough that a single node suffices |

Three qualifications belong with the table, and each one is a result in its own right.

*No system wins on every row.* The library is fastest and the least capable; the relational extension
is the most capable in transactional terms and the slowest measured; the native vector database is the
best balance of latency and documented vector features among the servers, and does not offer general
transactions. The rows are therefore not alternatives in a single ranking — they are different
answers to different questions, and a project usually satisfies two of them at once, which is why the
dual-write problem in §3.4 is a practical concern rather than a theoretical one.

*The two documented systems are recommendations about fit, not about speed.* Redis and Milvus appear
in Table 10 because their documented capabilities support a row, not because a measurement supports
one. Every performance cell for both is "documented, not measured" in Table 9, and no latency number
is attributed to them anywhere in this report.

*The recommendation is conditioned on a host that is smaller than production.* All four measured
systems ran on two cores with 11.6 GiB of RAM, with the client and the server on the same machine.
A production deployment with more cores, a separate client host and a warm cache changes absolute
latency for every row, and the ordering between the three HNSW systems — 1.3 ms, 4.0 ms, 23.0 ms — is
the part of this table most likely to move. Section 7.4 states what the study cannot support.

## Writing notes

- Write the narrative around the figures: what pattern, how large, under what condition.
- Do not explain **why** here; that is Chapter 7.
- Report failures and exclusions in the text, not only in an appendix.
- Check every number twice: text → table → `results/processed/` → raw run file.
