# 6. Results and analysis

> **Status:** rewritten for the reported CI series (D-021, Actions run `50003338380`); §6.1, §6.3,
> §6.4 and §6.5 drafted by H, §6.2 drafted by N. Owner: Nahom. Reviewer: Bemnet. Every number comes
> from `results/processed/`, regenerated from `results/raw/` by `scripts/process_results.py`; never
> from memory or a screenshot. The 29 raw files are the 2026-12-17 GitHub Actions runs imported from
> artifact `bench-results-50003338380-1`.

## 6.0 Reporting conventions

- One row per system × index × dataset × `k`; state `n` queries and repetitions.
- Latency in milliseconds, p50/p95/p99; throughput in QPS at a stated recall.
- Recall as a mean over queries with a 95 % bootstrap interval.
- Every table caption names the run IDs; every figure has a source script.
- "Not measured" is a valid entry. It is not zero and it is not a guess.

All measurements in this chapter ran on one GitHub-hosted `ubuntu-latest` runner
(`runnervm5g69j`: 4 logical CPUs, Intel Xeon Platinum 8573C, 15.6 GiB RAM, Ubuntu 26.04.1, kernel
7.0.0-1020-azure) in Actions run `50003338380` on 2026-12-17, one configuration at a time. The
earlier laptop series is superseded (D-021) and is kept only under
`results/raw/superseded-laptop-2026-12-15/`; no number in this chapter comes from it.

## 6.1 Query performance: latency, throughput and recall

Every number in this section comes from `results/processed/main.csv`, which is generated from the raw
JSONL files by `scripts/process_results.py`. Each 1M row is three repetitions of 1,000 measured
queries after 100 untimed warm-up calls, on the same million vectors, with the same exact ground
truth and the same `k`. Recall is the mean over 3,000 queries with a 95 % bootstrap interval; latency is the
median of the three per-repetition percentiles, so a single slow repetition cannot be hidden by
pooling.

One rule governs the table. The parameter point was pre-registered and shared (§5.4, D-020), not
tuned per system, so the systems do not reach the same recall. The table therefore reports the recall
each system actually achieved, and the comparison of latency is a comparison at *these* recalls, not
at iso-recall. No latency number below has been interpolated to a target recall that was never
measured (§4.5 explains why that would be a fiction here).

**Table 7.** Main performance results on SIFT1M: one million 128-dimensional vectors, three
repetitions of 1,000 measured queries after 100 untimed warm-up calls, `m=16`, `ef_construction=64`,
`ef_search`/`hnsw_ef`=160, `numCandidates`=200.

| System | Index | `k` | Recall@k [95 % CI] | p50 ms | p95 ms | p99 ms | QPS | Runs |
|---|---|---|---|---|---|---|---|---|
| FAISS 1.16.1 | HNSW | 10 | 0.9845 [0.9829, 0.9861] | 0.330 | 0.393 | 0.446 | 2873.0 | `2026-12-17T07-46_faiss_sift1m_hnsw_r1..r3` |
| pgvector 1.0.0 | HNSW | 10 | 0.9906 [0.9893, 0.9919] | 18.068 | 22.640 | 24.036 | 56.9 | `2026-12-17T07-57_pgvector_sift1m_hnsw_r1`, `07-58_…_r2..r3` |
| Qdrant 1.20.3 | HNSW | 10 | 0.9837 [0.9813, 0.9860] | 2.722 | 28.213 | 29.261 | 168.9 | `2026-12-17T08-11_qdrant_sift1m_hnsw_r1..r3` |
| MongoDB 9.0.9 | vectorSearch | 10 | 0.9934 [0.9925, 0.9943] | 8.552 | 13.451 | 19.448 | 99.1 | `2026-12-17T08-16_mongodb_sift1m_vector_r1..r3` |
| FAISS 1.16.1 | HNSW | 100 | 0.9431 [0.9409, 0.9452] | 0.369 | 0.432 | 0.486 | 2370.1 | `2026-12-17T07-47_faiss_sift1m_hnsw_r1..r3` |
| pgvector 1.0.0 | HNSW | 100 | 0.9681 [0.9666, 0.9695] | 18.209 | 22.709 | 24.416 | 56.2 | `2026-12-17T08-09_pgvector_sift1m_hnsw_r1..r3` |
| Qdrant 1.20.3 | HNSW | 100 | 0.9765 [0.9751, 0.9778] | 6.864 | 10.808 | 14.888 | 111.1 | `2026-12-17T08-12_qdrant_sift1m_hnsw_r1`, `08-13_…_r2..r3` |
| MongoDB 9.0.9 | vectorSearch | 100 | 0.9823 [0.9813, 0.9834] | 10.080 | 13.952 | 21.154 | 84.7 | `2026-12-17T08-19_mongodb_sift1m_vector_r1..r3` |

The exact baseline is one separate row: FAISS `IndexFlatL2` over the same million vectors at `k`=100
(`2026-12-17T08-21_faiss_sift1m_flat_r1`, one repetition of 1,000 queries) reaches recall 0.99984
with p50 45.608 ms, p95 59.043 ms, p99 64.857 ms and 21.0 queries/s. It builds in 0.314 s and is
512,000,045 B on disk. Its recall is below 1.000 because where exact distances are tied, a given
`k`-subset of the tied neighbours may differ from the official ground-truth set; the tie-aware
ground truth is described in §5.3. The flat scan is a reference for the price of exactness, not an
ANN competitor.

**What the table shows.** Four patterns are large enough to state as results.

*Latency separates the library from the servers, and separates the servers from each other.* FAISS
answers in 0.33 ms at `k`=10 (recall 0.9845) and 0.37 ms at `k`=100 (recall 0.9431). The fastest
server, Qdrant, has a median of 2.72 ms at `k`=10, but its p95 is 28.2 ms — nearly the same as
pgvector's p95 of 22.6 ms — because its first repetition was slower than its later ones (below). By
median at `k`=10, MongoDB is 8.55 ms and pgvector is 18.07 ms. pgvector is 55× slower than FAISS in
median latency and MongoDB 26× slower, while the recall difference between them is under one
percentage point. The ordering of medians is the same at both values of `k`: FAISS, then Qdrant,
then MongoDB, then pgvector. Part of the FAISS advantage is the absence of a network hop and
serialisation, which the three server-based systems pay (Table 9; §7.1.1).

*All four reach high recall at the shared parameter point, but not the same recall.* At `k`=10 every
measured system exceeds 0.98: MongoDB is highest at 0.9934, then pgvector 0.9906, FAISS 0.9845 and
Qdrant 0.9837. At `k`=100 the ordering changes: MongoDB remains highest at 0.9823, Qdrant rises to
second at 0.9765, pgvector is 0.9681 and FAISS drops to 0.9431. The drop from `k`=10 to `k`=100 is
largest for FAISS (−4.14 percentage points) and smallest for Qdrant (−0.72 points); §6.2 and §7.1.2
discuss the candidate-list mechanism. Because the point was not tuned, none of these numbers is any
system's best achievable recall; they are what one shared configuration delivers.

*Qdrant's three repetitions are not identical, and the difference is a build artefact.* At `k`=10
Qdrant reports recall 0.9879, 0.9816 and 0.9815 across repetitions 1–3, with p50 28.21, 2.57 and
2.72 ms and p95 30.68, 28.21 and 5.80 ms; at `k`=100 the recalls are 0.9791, 0.9752 and 0.9752 with
p50 27.77, 6.54 and 6.86 ms and p95 38.72, 10.65 and 10.81 ms. The mechanism is that Qdrant builds
and optimises segments asynchronously after `upsert` returns, so the first repetition queries an
index that is still being reorganised — slower, with higher recall — while later repetitions query
the settled graph. FAISS and pgvector, which build synchronously, produce *identical* recall in all
three repetitions at both `k` values (0.9845 / 0.9431 and 0.9906 / 0.9681), which is what a frozen
index should do. The Qdrant row in Table 7 is reported as the median of its three repetitions with
the spread visible in the interval; §7.1.3 carries the consequence.

*MongoDB's first repetition carries the settling tail.* At `k`=10 MongoDB's p50 falls across
repetitions from 11.06 ms to 8.55 and 8.04 ms, and its p95 from 23.56 to 13.45 and 11.73 ms; at
`k`=100 its p95 falls from 22.63 to 13.85 and 13.95 ms. Its recall is stable across repetitions
(0.9936/0.9933/0.9934 at `k`=10; 0.98123/0.98292/0.98287 at `k`=100). The tail is consistent with
the Atlas search process still settling after the index reports `READY`, and the table reports the
median of the three repetitions (p95 13.45 ms at `k`=10) with that first-repetition tail disclosed
here rather than averaged away. Fig. 5 plots the eight `k`=10 and `k`=100 points from Table 7 as
recall against p95 latency, and Fig. 5b shows the same points against achieved QPS.

![Fig. 5](../../figures/fig-05-recall-latency.pdf)

**Fig. 5.** Recall@k against p95 latency for the four measured systems at `k`=10 and `k`=100 on
SIFT1M (eight points), with reference lines at recall 0.90 and 0.95. The FAISS Flat exact baseline is
tabulated in the text rather than plotted here, and no Pareto frontier is drawn. Generated by
`scripts/make_figures.py` from `results/processed/main.csv`.

![Fig. 5b](../../figures/fig-05b-recall-qps.pdf)

**Fig. 5b.** (Optional companion to Fig. 5.) The same eight points against achieved QPS on a log
axis. Generated by `scripts/make_figures.py` from `results/processed/main.csv`.

## 6.2 Scale, `k` and the axes that were not run

RQ2 asks how recall, latency and memory move with dataset size, `k`, concurrency and filter
selectivity. Of those four axes, one (`k`) has two measured points at 1M, one (size) has two points
at 100K and 1M (one repetition each at 100K), and two (concurrency, filtering) have no measured
point at all because the raw header has no field for them. Table 8a states this per axis. The rest
of the section reports the `k` axis and the 100K-to-1M comparison, and states what the gaps mean for
the research question instead of closing them with an interpolation.

**Table 8a.** The RQ2 axes: the points planned in Table 4 and §5.3, and what the raw files contain.
The reported series is the 29 CI files; the 10K pilots are superseded and excluded.

| Axis | Planned points | In the raw files | Evidence | What follows |
|---|---|---|---|---|
| Dataset size | 10K, 100K, 500K, 1M | 100K subset and 1M core (at `k`=10) | four 100K runs (one repetition each) and 25 1M runs (24 HNSW repetitions plus one exact baseline); `scaling.csv` has 13 rows; no 500K or 10K reported run | a two-point 100K→1M comparison at `k`=10, not a curve; nothing is interpolated across the missing sizes |
| `k` | 10, 100 | 10 and 100 at 1M | Table 7; `runs.csv` | two measured points at 1M for all four systems |
| Concurrency | 1, 8 | none | `scaling.csv`: `concurrency` empty in all 13 rows | the concurrency half of RQ2 is unanswered |
| Filter selectivity | 1 / 10 / 50 % | none | `filters.csv`: `filter` empty in all 13 rows | the filtering half of RQ2 is unanswered |
| Iso-recall | p50/p95 at recall 0.90 and 0.95 | none bracketed | `iso-recall.csv`: 25 `not_bracketed` and 1 `not_reached` of 26 rows | latency is compared at fixed parameters, not at fixed recall |

*Why the missing axes are missing.* The 100K subset was added to give one smaller scale point, and
it ran once per system at `k`=10; the 500K subset and its ground truth were never built, and the
reported series uses no 10K run, so the study has two sizes rather than a scaling curve. The
concurrency and filter axes have a different cause: `benchmark/common.py` has no `concurrency` or
`filter` key, so no adapter could write one, and `process_results.py` prints a note and leaves the
column empty rather than guessing a value. A number typed into those columns after the runs would be
an invented measurement, so the columns stay empty and the gap is reported. The planned MS MARCO
series is absent for a separate reason — the subset was excluded at the Day-4 freeze and never built
(D-017) — and its exclusion is recorded in `data/README.md` and §7.4; no semantic claim is made
anywhere in this chapter.

**Table 8b.** The `k` axis at 1M: the same runs as Table 7, paired by system. `Δ` recall is in
percentage points; the p50 ratio is `k`=100 over `k`=10; QPS is the mean of the three per-repetition
throughputs.

| System | Recall@10 | Recall@100 | Δ recall | p50 @10 | p50 @100 | p50 ratio | QPS @10 | QPS @100 |
|---|---|---|---|---|---|---|---|---|
| FAISS 1.16.1 | 0.9845 | 0.9431 | −4.14 pp | 0.330 | 0.369 | 1.12× | 2873.0 | 2370.1 |
| pgvector 1.0.0 | 0.9906 | 0.9681 | −2.25 pp | 18.068 | 18.209 | 1.01× | 56.9 | 56.2 |
| Qdrant 1.20.3 | 0.9837 | 0.9765 | −0.72 pp | 2.722 | 6.864 | 2.52× | 168.9 | 111.1 |
| MongoDB 9.0.9 | 0.9934 | 0.9823 | −1.11 pp | 8.552 | 10.080 | 1.18× | 99.1 | 84.7 |

*Every system loses recall at `k`=100, by different amounts.* FAISS falls 4.14 percentage points,
pgvector 2.25, MongoDB 1.11 and Qdrant 0.72. The recalls are deterministic across repetitions for
FAISS and pgvector at both values, so those drops are properties of the frozen index and data;
Qdrant's drop appears in each repetition pairing (0.9879 → 0.9791, 0.9816 → 0.9752, 0.9815 → 0.9752)
and MongoDB's too (0.9936 → 0.98123, 0.9933 → 0.98292, 0.9934 → 0.98287). All four searched with the
same nominal breadth of 160 (or 200 candidates for MongoDB), which makes the difference in recall
loss a result rather than a tuning artefact.

*Latency rises modestly with `k` for the in-process and server systems alike, most clearly for
Qdrant.* FAISS p50 rises from 0.330 to 0.369 ms (1.12×), pgvector from 18.068 to 18.209 ms (1.01×),
MongoDB from 8.552 to 10.080 ms (1.18×) and Qdrant from 2.722 to 6.864 ms (2.52×); Qdrant's rise
holds in repetitions 2 and 3 (2.57 → 6.54 ms and 2.72 → 6.86 ms) while its first, still-optimising
repetition is flat (28.21 → 27.77 ms). For pgvector, `k` is nearly free at this scale. The p50 ratio
for Qdrant mixes the `k` effect with the asynchronous-build artefact of §6.1 and is read with that
caveat.

*Throughput generally falls with `k`, but not in proportion to p50.* Qdrant drops from 168.9 to
111.1 queries/s, MongoDB from 99.1 to 84.7, FAISS from 2873.0 to 2370.1 and pgvector only from 56.9
to 56.2. Because QPS is measured as queries divided by the wall-clock duration of the measured loop
(including per-query JSONL writes), the tail and process state affect it more than the median;
Table 8b reports it because §6.0 promises it and draws no finer
ranking from the column.

*The 100K subset is one smaller-scale point, not a curve.* At `k`=10 and 1,000 queries (one
repetition per system, so no run-to-run spread), recall is slightly higher for all four systems at
100K than at 1M: FAISS 0.9967, pgvector 0.9968, Qdrant 0.9973 and MongoDB 0.9970. Table 8c lists the
100K rows beside the 1M `k`=10 rows. Between 100K and 1M the median latency grows 1.42× for FAISS
(0.233 → 0.330 ms), 8.03× for pgvector (2.250 → 18.068 ms), 1.81× for MongoDB (4.718 → 8.552 ms)
and falls slightly for Qdrant's median (2.986 → 2.722 ms) while its p95 rises 3.6× (7.793 → 28.213
ms); build time grows from 4.999–12.46 s at 100K to 49.5–556.7 s at 1M, by 9.4× for FAISS, 44.7×
for pgvector, 12.2× for MongoDB and 12.1× for Qdrant. Those ratios are descriptive: with one
repetition at 100K and three at 1M, no uncertainty interval is attached to them, and they are
consistent with index build and search both scaling with the number of vectors rather than with a
single constant factor across systems. Fig. 6 plots median latency and achieved QPS at the 100K and
1M points for `k`=10.

![Fig. 6](../../figures/fig-06-scaling.pdf)

**Fig. 6.** Median query latency and achieved QPS at 100,000 and 1,000,000 base vectors for the four
measured systems at `k`=10. Generated by `scripts/make_figures.py` from `results/processed/main.csv`.

**Table 8c.** The 100K subset point at `k`=10 (one repetition of 1,000 measured queries after 100
untimed warm-up calls), beside the 1M `k`=10 aggregate from Table 7.

| System | `n_base` | Recall@10 [95 % CI] | p50 ms | p95 ms | QPS | Build s | Index size B | Runs |
|---|---|---|---|---|---|---|---|---|
| FAISS 1.16.1 | 100,000 | 0.9967 [0.9951, 0.9980] | 0.233 | 0.311 | 3918.2 | 5.304 | 65,633,274 | `2026-12-17T08-20_faiss_sift1m-100000_hnsw_r1` |
| pgvector 1.0.0 | 100,000 | 0.9968 [0.9954, 0.9980] | 2.250 | 2.897 | 439.8 | 12.460 | 144,056,320 | `2026-12-17T08-20_pgvector_sift1m-100000_hnsw_r1` |
| Qdrant 1.20.3 | 100,000 | 0.9973 [0.9960, 0.9984] | 2.986 | 7.793 | 258.3 | 4.999 | not reported (client reads 0) | `2026-12-17T08-20_qdrant_sift1m-100000_hnsw_r1` |
| MongoDB 9.0.9 | 100,000 | 0.9970 [0.9955, 0.9984] | 4.718 | 5.220 | 207.7 | 10.182 | 65,388,544 | `2026-12-17T08-21_mongodb_sift1m-100000_vector_r1` |

*No iso-recall latency exists, and the table says why.* `iso-recall.csv` has 26 rows — 13
aggregates × two targets. Twenty-five are `not_bracketed`, because each system has one parameter
point per dataset and `k` and interpolation needs two; the twenty-sixth, FAISS at 1M `k`=100 against
0.95, is `not_reached`, because 0.9431 never crosses the target. This is the honest consequence of
the pre-registered single point (D-020), not a processing failure: a sweep of `ef_search` would
bracket both targets, and that sweep was not run. §4.5 explains why a fabricated crossing is worse
than an empty cell.

**What RQ2 gets.** A partial answer, stated as such. At one million vectors the cost of raising `k`
from 10 to 100 is a measurable recall loss on all four systems and a median-latency increase between
1.01× and 2.52×. Between 100K and 1M the median cost of a query rises for three systems while build
time rises for all four, and recall stays above 0.996 at 100K. The question of how any of it changes
at 500K, under concurrency or under filter selectivity is not answered by this study, and §7.4
carries the untested axes as an external-validity threat rather than as a result.

## 6.3 Resource usage

Build cost and memory are the part of the comparison that a latency table hides. A system that
answers in 2 ms but needs 9 minutes and 1.4 GB to build an index has a different operating profile
from one that answers in 8 ms after a 60-second build, and the difference matters more than the
millisecond. Four quantities are reported, and they are not the same quantity for every system, so
each is labelled with what it measures.

**Table 8d.** Resource use per system on SIFT1M at the shared parameter point. Ingest and build are
the medians over the available builds (`k`=10 and `k`=100 builds are listed individually where they
differ).

| System | Ingest (s) | Build (s) | Index size | Peak RSS (client) | Notes |
|---|---|---|---|---|---|
| pgvector 1.0.0 | 69.5 / 64.3 | 556.7 / 555.0 | 1,427,898,368 / 1,427,980,288 B (relation size) | 1,068,589,056 / 1,068,552,192 B | build is `CREATE INDEX` with `maintenance_work_mem = 1GB`; ingest is a text-literal `executemany` |
| Qdrant 1.20.3 | 60.7 / 58.0 (same as build) | 60.7 / 58.0 | not reported (client reads 0 B) | 1,068,580,864 / 1,068,396,544 B | HNSW is built during upsert, so ingest and build are one number; the client does not report collection size |
| FAISS 1.16.1 | none | 49.77 / 49.52 | 656,258,362 B (serialised index) | 1,279,741,952 / 1,279,614,976 B | in-process: `add()` is the build; the two builds agree within 0.5 % |
| MongoDB 9.0.9 | 41.3 / 30.4 | 124.5 / 117.9 | 642,404,352 / 633,180,160 B (collection storage) | 1,068,576,768 / 1,065,349,120 B | the Atlas search index reports `READY` asynchronously after the build; collection storage is not the search index |

Three observations follow from the table and are worth stating before Chapter 7 interprets them.

*The build is still the dominant cost for every system, though far shorter than on the laptop series.*
pgvector needed 557 s to build the graph over a million vectors on four vCPUs; FAISS needed about
50 s for the same definition, Qdrant 61 s, and MongoDB 124 s to build its search index after 41 s of
insertion. A reader who compares only query latency sees a small fraction of the work these systems
do. The four build numbers are still not one quantity: pgvector's is a blocking `CREATE INDEX`,
MongoDB's is a blocking wait for the Atlas index to report `READY`, FAISS's is an `add()` call, and
Qdrant's upsert returns while the graph is built in the background, so Qdrant's figure measures the
pipeline's throughput rather than a blocking construction.

*The two independent builds of each configuration are repeatable to within about 5 % on the CI
host.* FAISS built the 1M index in 49.77 s for `k`=10 and 49.52 s for `k`=100; pgvector in 556.7 s
and 555.0 s; Qdrant in 60.7 s and 58.0 s; MongoDB in 124.5 s and 117.9 s. The index files are
byte-identical in size for FAISS, and the pgvector relation sizes differ by 81,920 B. Those builds
ran on a shared virtual machine rather than a dedicated server, so the agreement is evidence that
the build measure is stable in this run, not a guarantee for a different host.

*Peak RSS is the client process, not the system.* The FAISS figure is the benchmark process's
`ru_maxrss`, which includes the 512 MB of base vectors it holds to index them; the pgvector and
MongoDB figures (about 1.07 GB) are the same harness after receiving or sending another copy of the
data, and they say what the harness needed, not what the server needed. The server-side footprints
were measured where the system exposes them: the pgvector relation is 1.43 GB for a million vectors
(1,428 B per vector, including the graph), the serialised FAISS index is 656 MB (656 B per vector,
the raw float payload plus the graph), and MongoDB's collection storage is about 642 MB — which is
the documents, not the Atlas search index, whose size the adapter cannot read from the server.
Qdrant's client reports 0 B for the collection; the container filesystem was not measured in the CI
run, so no Qdrant size is reported rather than treating 0 B as zero.

**Index size is three different quantities.** pgvector reports a PostgreSQL relation size, which
includes dead tuples and index pages; FAISS reports a serialised file; MongoDB reports collection
`storageSize`. Section 7.4 carries this forward as a construct-validity threat: the numbers are not
comparable as if they were one metric, and the report does not rank systems by them. Fig. 7 shows
index size, peak client RSS and build time side by side for the 1M rows, with the three panels kept
separate for that reason.

![Fig. 7](../../figures/fig-07-resources.pdf)

**Fig. 7.** Index size, peak client RSS and build time, one panel per quantity, generated by
`scripts/make_figures.py` from `main.csv` (1M HNSW rows). The three panels are deliberately not
combined into one score, for the reason in the paragraph above: the bars measure different quantities
per system, and the figure is there to show their relative size, not to rank them; Qdrant is omitted
from the size panel for the reason just given.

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
| Lowest query latency, vectors already in the process | FAISS HNSW | 0.330 ms p50 at recall 0.9845 — 55× faster than the slowest measured server by median (pgvector, 18.068 ms) and 8× faster than Qdrant's 2.722 ms — with no network or serialisation in the path | Table 7; §6.3 | needing metadata filters, concurrent writers, persistence or a second team reading the index — none of which FAISS provides |
| Vectors must live next to relational data with transactions | PostgreSQL + pgvector | SQL transactions, joins, backup and roles in the same store, and recall 0.9906 at `k`=10 and 0.9681 at `k`=100 at the shared point, within about one percentage point of the highest measured recall | Tables 7, 9; [17], [18], [39]–[43] | a latency budget under about 18 ms p50 per query, or a write rate the single primary cannot absorb |
| Vectors belong to documents that already live in MongoDB | MongoDB Vector Search | the highest recall of the four measured systems at the shared point (0.9934 at `k`=10, 0.9823 at `k`=100), with median latency 8.552 ms at `k`=10; pre-filter is expressed in the same stage; ACID transactions, replica sets and sharding are documented | Tables 7, 9; [27], [44]–[51] | an index build that must complete in under a minute, or a query budget where the Atlas search node must never be saturated |
| Latency-sensitive service that needs filtering, hybrid and a distributed path | Qdrant | 2.722 ms p50 at recall 0.9837 at `k`=10 (with a first-repetition settling tail to 28 ms p95), and 6.864 ms at `k`=100; payload filters, sparse vectors, fusion and sharding are documented | Tables 7, 9; [19], [20], [59] | a requirement for general ACID transactions, which it does not document, or a p95 budget below about 30 ms with untuned segmenting |
| Working set fits in RAM and the application is already on Redis | Redis (documented, not measured) | lowest-latency category by design, with hybrid fusion as a command; but this study did not run it, so nothing here confirms the claim on this host | Table 9; [25], [26], [36] | any need for durable, transactional primary storage |
| Scale beyond one node with many index types | Milvus (documented, not measured) | standalone and distributed deployments, several index types and consistency levels; not measured here | Table 9; [23], [24], [62]–[68] | an operational team of one, or a dataset small enough that a single node suffices |

Three qualifications belong with the table, and each one is a result in its own right.

*No system wins on every row.* The library is fastest and the least capable; the relational extension
documents the fullest transactional and operational surface and has the slowest median latency of the
three servers; the native vector database has the lowest median latency among the servers and the
weakest recall at `k`=10, and does not offer general transactions; the document store has the highest
recall at the shared point and the second-slowest median latency. The rows are therefore not
alternatives in a single ranking — they are different answers to different questions, and a project
usually satisfies two of them at once, which is why the dual-write problem in §3.4 is a practical
concern rather than a theoretical one.

*The two documented systems are recommendations about fit, not about speed.* Redis and Milvus appear
in Table 10 because their documented capabilities support a row, not because a measurement supports
one. Every performance cell for both is "documented, not measured" in Table 9, and no latency number
is attributed to them anywhere in this report.

*The recommendation is conditioned on a shared virtual machine.* All four measured systems ran on
one 4-vCPU GitHub-hosted runner with 15.6 GiB of RAM, with the client and the server on the same
machine. A production deployment with more cores, a separate client host and a warm cache changes
absolute latency for every row, and the ordering between the four systems — 0.33 ms, 2.72 ms,
8.55 ms and 18.07 ms by median — is the part of this table most likely to move. Section 7.4 states
what the study cannot support.

## Writing notes

- Write the narrative around the figures: what pattern, how large, under what condition.
- Do not explain **why** here; that is Chapter 7.
- Report failures and exclusions in the text, not only in an appendix.
- Check every number twice: text → table → `results/processed/` → raw run file.
