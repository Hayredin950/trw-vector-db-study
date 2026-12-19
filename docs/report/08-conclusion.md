# 8. Conclusion and future work

> **Status:** owner review complete (T-039); reviewer sign-off pending. Owner: Yohannes. Worker:
> Hayredin as helper. Reviewer: Nahom. §8.1 measured findings and the RQ1, RQ2, RQ4 and H1–H3 answers
> are written from the reported CI series (D-021, Actions run `50003338380`); Y re-checked every
> numeric claim against `results/processed/main.csv` and `runs.csv` on 2026-12-19. No new evidence:
> every sentence here restates a result from Chapter 6 or a documented fact from Chapter 3.

## 8.1 Summary of contributions and findings

**The problem.** A team building high-dimensional semantic search has to choose among four
categories — relational databases with a vector extension, NoSQL stores with vector search, native
vector databases and in-process ANN libraries — whose vendors publish incomparable claims on different
hardware, datasets and parameter settings. The report asks how representative systems from those
categories compare on recall, latency and throughput, how their cost changes with scale and `k`, what
functional trade-offs they carry, and what evidence should guide a choice.

**The method.** The study compares four measured systems — PostgreSQL 19.0 with pgvector 1.0.0,
MongoDB 9.0.9 Vector Search on local Atlas, Qdrant 1.20.3 and FAISS 1.16.1 — on the same million
128-dimensional SIFT1M vectors, the same 10,000 queries, the same exact L2 ground truth and the same
`k` values of 10 and 100. One pre-registered parameter point is shared across the systems rather than
tuned per system, so the report states the recall each system reached instead of interpolating to an
iso-recall point the design never measured. Each core configuration at `k`=10 and `k`=100 is three
repetitions of 1,000 measured queries after 100 untimed warm-up calls, timed on the client; the 100K
subset and the FAISS Flat exact baseline ran once. A documented functional comparison adds Redis
8.12.2 and Milvus 3.0.7 without measuring them. The harness, configuration files, raw JSONL logs and
processed tables are in the repository, so every number can be re-derived.

**The findings.** On one 4-vCPU GitHub-hosted runner the median query latency at `k`=10 was 0.330 ms
for FAISS HNSW, 2.722 ms for Qdrant, 8.552 ms for MongoDB and 18.068 ms for pgvector, at recalls
between 0.9837 and 0.9934; the FAISS exact scan reached 0.99984 recall at 45.608 ms. At `k`=100 every
system lost recall (by 0.72 to 4.14 percentage points) and the median latency rose 1.01× to 2.52×,
most clearly for Qdrant (2.722 to 6.864 ms). The 100K subset kept recall above 0.996 for all four
systems, while build time was dominated by pgvector (about 557 s at 1M, against 124 s for MongoDB,
61 s for Qdrant and 50 s for FAISS). Qdrant and MongoDB showed settling tails in their first
repetition, and the largest size footprint measured was pgvector's 1.43 GB relation.

**The contribution.** The report contributes an independent, reproducible comparison across the four
categories on one host under one protocol, a conditional decision table that names the evidence and
the condition that would change each recommendation, and an explicit account of what a one-week,
one-host, one-dataset study cannot claim. The functional matrix shows that the four categories differ
in what they bring beyond the index as much as in the index itself: no system documents every
capability, and the library that has the least operational surface is also the one with no
filtering, transactions or telemetry. The limits are part of the contribution: one small CPU host, one
dataset, one parameter point, and two planned axes — concurrency and filtering — that were documented
but not executed.

## 8.2 Answers to the research questions

**Table 11.** Question → short answer → evidence.

| RQ | Short answer | Evidence |
|---|---|---|
| RQ1 Performance | At the shared parameter point all four systems reached recall above 0.98 at `k`=10; FAISS was fastest by median (0.330 ms), followed by Qdrant (2.722 ms), MongoDB (8.552 ms) and pgvector (18.068 ms). At `k`=100 MongoDB was most accurate (0.9823) and FAISS fastest (0.369 ms). These are comparisons at fixed parameters, not iso-recall. | Table 7, Figs. 5/5b; §6.1 |
| RQ2 Scalability | Raising `k` from 10 to 100 cost 0.72–4.14 recall points and increased median latency 1.01–2.52×. At `k`=10 the 100K subset reached recall above 0.996 for all systems and build times of 5.0–12.5 s against 49.5–556.7 s at 1M. The concurrency and filter-selectivity axes were not executed, so RQ2 is answered only for `k` and one 100K→1M scale point. | Tables 8a–8d, Fig. 6; §6.2 |
| RQ3 Functionality and operations | The four categories trade different capabilities rather than ranking on one axis. PostgreSQL with pgvector and MongoDB document ACID transactions, backup, security and replication; Qdrant documents payload filtering, hybrid fusion and a distributed deployment path but not general ACID transactions; Redis documents asynchronous replication and no transaction rollback; Milvus documents strong consistency levels and distributed deployment but no general transaction API; FAISS leaves filtering, persistence, transactions and telemetry to the caller. | Table 9; §6.4; §3.1–§3.5 |
| RQ4 Decision guidance | No system dominates. Choose FAISS when the index is in-process or offline and raw latency matters; PostgreSQL with pgvector when vectors belong next to transactional relational data and a median around 18 ms at 1M is acceptable; MongoDB when the documents already live there and the highest recall at the shared point is wanted; Qdrant for a low-median-latency vector service that needs filtering, hybrid retrieval and a distributed path. Redis and Milvus are documented-only candidates. | Table 10, §7.3 |

**Expectations revisited.** §1.3 listed four expectations from the project brief, never findings. Each
is revisited here as supported, partially supported or not supported, with the evidence.

- **H1 — native vector database higher throughput at fixed recall than an extension.** Partially
  supported. Qdrant achieved 168.9 queries/s at `k`=10 against 56.9 for pgvector (recalls 0.9837 and
  0.9906), and 111.1 against 56.2 at `k`=100 (recalls 0.9765 and 0.9681): higher throughput, but not
  at a controlled equal recall, because the single-point design has no iso-recall measurement
  (§6.2). MongoDB, a document store, also exceeded pgvector's throughput. The fixed-recall claim
  itself remains untested.
- **H2 — pgvector competitive at small-to-medium scale and preferable with relational needs.**
  Partially supported. At the 100K subset pgvector's median was 2.250 ms with recall 0.9968, second
  only to FAISS (0.233 ms) and ahead of Qdrant (2.986 ms) and MongoDB (4.718 ms) at `k`=10, so it is
  competitive at that scale. At 1M its median was the slowest of the four (18.068 ms), though its
  recall (0.9906 at `k`=10, 0.9681 at `k`=100) stayed near the top. Its relational advantages are
  documented in Table 9, not measured here.
- **H3 — filtering and transactional workloads favour relational or NoSQL systems, unfiltered ANN
  throughput favours native vector systems.** Partially supported and partly untested. The
  transactional half is documented (Table 9): only PostgreSQL and MongoDB document full ACID
  transactions. The filtering half cannot be tested because no filter was executed. For unfiltered
  throughput among the server-based systems, the native vector database Qdrant led at both `k` values
  (168.9 and 111.1 queries/s), but the in-process library FAISS was faster still (2873.0 and 2370.1
  queries/s), so the claim holds against the other servers but not against the library baseline.
- **H4 — no single system dominates every criterion.** Supported. Table 9 records capabilities that
  no measured system combines: the relational and document stores document transactions, backup and
  access control that the library does not provide, while the library and native engine carry no
  general transactional store; Table 10 has no row in which one option wins unconditionally, and each
  recommendation names the condition that would change it. The measured tables (Tables 7 and 8c) do
  not produce a single dominating option either: each system's advantage is bounded by a cost the
  others do not carry.

## 8.3 Future directions

Each direction below is tied to a limitation this study met, not to a generic wish list.

**Concurrency and mixed workloads.** This study issued one query at a time. A server that is fast on a
single stream can still collapse under a batch of parallel queries competing for the same cores, and
the three server-based systems have different mechanisms for that contention. A follow-up should hold
recall fixed and raise concurrency to 8, 32 and 128 clients, reporting the throughput curve and the
p99 rather than a single median (§4.7 states the axis; no adapter implemented it here).

**Filtered and hybrid retrieval.** No adapter in this harness writes a filter, so the systems'
pre-filter, inline and post-filter strategies were compared from documentation only (§7.2, Table 9). A
selectivity sweep at 1 %, 10 % and 50 % would test the claim that the strategies diverge exactly where
the filter is selective, and a hybrid series would test whether fusion changes the ranking or only the
recall ceiling.

**Scale beyond one node and beyond RAM.** A million 128-dimensional vectors fit in the RAM of the
benchmark host, which is why every system here was effectively in memory. Ten million vectors and a
disk-resident index (DiskANN-style) would test the part of the design space this host cannot reach,
and a replicated deployment would add the failover behaviour that Table 9 records as documented but
unmeasured.

**Semantic quality.** SIFT1M has exact neighbours and no relevance labels, so recall@k measures
agreement with the exact answer, not usefulness (§7.4). A corpus with human judgements — MS MARCO
passages with graded relevance, or an in-domain set — would allow nDCG or MRR and would let a future
report say something about retrieval quality instead of only about index fidelity.

**Cost and operations over time.** Build time was measured twice per configuration (for the two `k`
values) and query time three times. Sustained ingest, updates, deletes and embedding drift over days,
plus the operational cost of running a second system alongside the application database, are the
questions a one-week measurement cannot answer and a deployment review must.

**A wider, pre-registered field.** Redis and Milvus were documented and not measured (§5.2, Table 9),
and the parameter point was fixed rather than tuned per system (§7.4). A multi-institution benchmark
with a published grid, a fixed host class, an iso-recall sweep and concurrency and filter axes would
let these results be compared with someone else's instead of only with each other.

## Writing notes

- The conclusion is not a second abstract; it answers the questions.
- Keep it under ~800 words.
- No "in conclusion" twice, no new citations unless restating a source already used.
