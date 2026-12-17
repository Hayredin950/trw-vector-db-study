# 8. Conclusion and future work

> **Status:** draft in progress (T-039). Owner: Yohannes. Worker: Hayredin as helper. Reviewer: Nahom.
> §8.1 paragraphs 1, 2 and 4, the RQ3 answer and the H4 assessment are drafted; the measured findings
> (§8.1 paragraph 3), the RQ1, RQ2 and RQ4 answers and the H1–H3 assessments stay `⟦TBD⟧` until the
> CI series is processed (T-037/T-038). No new evidence. Every sentence here restates a result from
> Chapter 6 or a documented fact from Chapter 3.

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
iso-recall point the design never measured. Each configuration is three repetitions of 1,000 measured
queries after 100 warm-up queries, timed on the client; a documented functional comparison adds Redis
8.12.2 and Milvus 3.0.7 without measuring them. The harness, configuration files, raw JSONL logs and
processed tables are in the repository, so every number can be re-derived.

**The findings.** ⟦TBD — two or three measured patterns from the CI series (T-037)⟧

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
| RQ1 Performance | ⟦TBD — CI series (T-037)⟧ | Table 7, Fig. 5 |
| RQ2 Scalability | ⟦TBD — CI series (T-037); the `k` axis and the 100K subset are measured, while concurrency and filter selectivity were not executed⟧ | Tables 8a–8c |
| RQ3 Functionality and operations | The four categories trade different capabilities rather than ranking on one axis. PostgreSQL with pgvector and MongoDB document ACID transactions, backup, security and replication; Qdrant documents payload filtering, hybrid fusion and a distributed deployment path but not general ACID transactions; Redis documents asynchronous replication and no transaction rollback; Milvus documents strong consistency levels and distributed deployment but no general transaction API; FAISS leaves filtering, persistence, transactions and telemetry to the caller. | Table 9; §6.4; §3.1–§3.5 |
| RQ4 Decision guidance | ⟦TBD — CI series (T-038)⟧ | Table 10, §7.3 |

**Expectations revisited.** §1.3 listed four expectations from the project brief, never findings. Each
is revisited here as supported, partially supported or not supported, with the evidence.

- **H1 — native vector database higher throughput at fixed recall than an extension.** ⟦TBD — CI
  series (T-037)⟧
- **H2 — pgvector competitive at small-to-medium scale and preferable with relational needs.** ⟦TBD —
  CI series (T-037)⟧
- **H3 — filtering and transactional workloads favour relational or NoSQL systems, unfiltered ANN
  throughput favours native vector systems.** ⟦TBD — CI series (T-037)⟧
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

**Cost and operations over time.** Build time was measured once per configuration. Sustained ingest,
updates, deletes and embedding drift over days, plus the operational cost of running a second system
alongside the application database, are the questions a one-week measurement cannot answer and a
deployment review must.

**A wider, pre-registered field.** Redis and Milvus were documented and not measured (§5.2, Table 9),
and the parameter point was fixed rather than tuned per system (§7.4). A multi-institution benchmark
with a published grid, a fixed host class and an iso-recall protocol would let these results be
compared with someone else's instead of only with each other.

## Writing notes

- The conclusion is not a second abstract; it answers the questions.
- Keep it under ~800 words.
- No "in conclusion" twice, no new citations unless restating a source already used.
