# 8. Conclusion and future work

> **Status:** scaffold. Owner: Yohannes. Reviewer: Nahom. No new evidence. Every sentence here
> restates a result from Chapter 6 or a documented fact from Chapter 3.

## 8.1 Summary of contributions and findings

Restate in four short paragraphs:

1. The problem: database choice for high-dimensional semantic search spans four categories with
   incomparable claims.
2. The method: same data, queries, metric and `k`; three measured systems plus exact ground truth;
   pre-registered grid; reproducible harness.
3. The findings: ⟦TBD — two or three measured patterns from T-037⟧.
4. The contribution: an independent, reproducible comparison and a conditional decision guide, with
   explicit limits.

Do not introduce a number that is not in Chapter 6.

## 8.2 Answers to the research questions

**Table 11.** Question → short answer → evidence.

| RQ | Short answer | Evidence |
|---|---|---|
| RQ1 Performance | ⟦TBD — T-037⟧ | Table 7, Fig. 5 |
| RQ2 Scalability | ⟦TBD — T-037⟧ | Table 8, Fig. 6 |
| RQ3 Functionality/operations | ⟦TBD — T-026⟧ | Table 9 |
| RQ4 Decision guidance | ⟦TBD — T-038⟧ | Table 10, Fig. 8 |

If hypotheses H1–H4 were stated, revisit each: supported, partially supported, or not supported, with
the evidence. It is acceptable — and honest — for a hypothesis to be unsupported.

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

**Scale beyond one node and beyond RAM.** A million 128-dimensional vectors fit in 11.6 GiB, which is
why every system here was effectively in memory. Ten million vectors and a disk-resident index
(DiskANN-style) would test the part of the design space this host cannot reach, and a replicated
deployment would add the failover behaviour that Table 9 records as documented but unmeasured.

**Semantic quality.** SIFT1M has exact neighbours and no relevance labels, so recall@k measures
agreement with the exact answer, not usefulness (§7.4). A corpus with human judgements — MS MARCO
passages with graded relevance, or an in-domain set — would allow nDCG or MRR and would let a future
report say something about retrieval quality instead of only about index fidelity.

**Cost and operations over time.** Build time was measured once per configuration. Sustained ingest,
updates, deletes and embedding drift over days, plus the operational cost of running a second system
alongside the application database, are the questions a one-week measurement cannot answer and a
deployment review must.

**A wider, pre-registered field.** Redis and Milvus were documented and not measured (§6.0), and the
parameter point was fixed rather than tuned per system (§7.4). A multi-institution benchmark with a
published grid, a fixed host class and an iso-recall protocol would let these results be compared with
someone else's instead of only with each other.

## Writing notes

- The conclusion is not a second abstract; it answers the questions.
- Keep it under ~800 words.
- No "in conclusion" twice, no new citations unless restating a source already used.
