# 7. Discussion

> **Status:** scaffold. Owner: Nahom. Reviewer: Hayredin. This chapter interprets Chapter 6 and
> answers RQ4. It may use "consistent with" and "suggests"; it may not use "proves" or "in production".

## 7.1 Interpretation of findings

For each observed pattern, offer a mechanism and label it as a hypothesis:

- Index design (graph vs list vs scan) explains the shape of the recall–latency curve.
- Filtering strategy explains the low-selectivity difference: pre-filter, inline traversal or
  post-filter.
- Memory layout (in-memory graph, memory-mapped vectors, disk-resident graph) explains RSS and tail
  latency.
- Client/server overhead explains part of the FAISS vs database gap; quantify what the data supports,
  and do not attribute all of it to the index.
- Dataset properties (128-d SIFT vs 384-d text) limit generalisation.

Every explanation is tied to a measured table or explicitly marked as a hypothesis.

## 7.2 Strengths and weaknesses of each category

A category is not a product. The four measured systems and the two documented ones fall into five
categories, and the comparison is only useful if it is made at that level: the difference between two
native vector databases is smaller than the difference between any of them and an in-process library.

*Strengths and weaknesses by category, with the evidence that supports each cell (unnumbered;
Table 10 is the decision matrix in §7.3).*

| Category | Strengths | Weaknesses | Evidence |
|---|---|---|---|
| Relational + extension | full SQL transactions, joins between vectors and relational data, one system to back up and secure, a mature operational story, one consistency boundary for the write path | ANN feature depth trails purpose-built engines; the index lives in the same memory the rest of the database needs; scale-out is vertical or read-replica | [17], [18], [39], [40], [42], [43]; §3.1; Table 1; measured in §6.1–6.3 |
| Document NoSQL + vector | vectors sit beside the documents they describe; rich document queries; a managed Atlas option; pre-filtering is expressed in the same stage as the search | the search index is a separate component with its own build lifecycle and memory footprint; licensing constrains deployment; index configuration surface is smaller than a native engine's | [27], [28], [34], [44]–[48]; §3.2; Table 9; measured in §6.1–6.3 |
| Key-value / in-memory NoSQL | the lowest latency category when the working set fits in RAM; simple operational model; hybrid fusion is a first-class command in Redis Search | RAM is the cost model; durability and consistency differ from a relational store; the vector feature is younger and split across two surfaces (vector sets versus Redis Search) | [25], [26], [35], [36], [52], [70]; §3.2; documented only |
| Native vector database | the index is the product: HNSW with quantisation, payload filtering, hybrid fusion, filtering-aware traversal, a distributed deployment path | not a general transactional store, so a second system enters the architecture; the dual-write problem between it and the operational store is the caller's to solve | [19], [20], [23], [24], [37], [38]; §3.3, §3.4; measured in §6.1–6.3 (Qdrant) |
| ANN library | the lowest overhead available: no server, no serialization, no network; the exact baseline comes from the same code; MIT licence | no persistence, no metadata filtering, no transactions, no telemetry; every operational concern is the caller's | [5], [6], [21], [22], [69]; §3.3; measured in §6.1–6.3 |

Two patterns in that table matter more than any single cell. The first is that the categories differ
in *what else they bring to the write path*: a relational store and a document store already hold the
application's data, so adding vectors to them adds no second write; a native vector database and a
library do not, so the architecture must decide how a write reaches both stores and what happens when
the second write fails (§3.4). The second is that the cost of that convenience is visible in the
measurements as per-query overhead rather than as recall: the library can break ties on latency
because it does less, and the servers can do more because they pay for it.

Redis and Milvus are in the table because their documentation supports every claim in their row, not
because they were measured. That distinction is stated in every performance cell of Table 9 and is
not softened here.

## 7.3 Use-case recommendations and decision guidance

**Fig. 8.** Decision tree. Start with the constraints that eliminate options:

1. Do you need multi-row transactions or joins? → relational extension is a strong default.
2. Is the working set RAM-sized and latency-critical, and is Redis already operated? → in-memory
   vector sets.
3. Is vector search the core workload at large scale, with filtering and quantization? → native
   vector DB.
4. Are you building a research pipeline or an offline index with no operational requirements? →
   library baseline.
5. Are documents and vectors naturally co-located in an existing MongoDB deployment? → MongoDB, if
   the memory and deployment constraints fit.

For each recommendation, state the condition and the evidence. Include RAG, recommendation, image
search and enterprise/transactional scenarios. Discuss the cost of running two systems (dual write,
consistency, backup, on-call) qualitatively; a full TCO is out of scope.

Do **not** write "X is best". Write "choose X when …, because … (evidence)".

## 7.4 Threats to validity and limitations

The threats below are the ones this study actually met, not a generic checklist. Each row states what
happened, what was done about it, and what remains true after the mitigation.

| Type | Threat | What happened in this study | Mitigation | Residual limit |
|---|---|---|---|---|
| Internal | unequal tuning effort | every system was measured at one pre-registered parameter point (`m=16`, `ef_construction=64`, `ef_search`/`hnsw_ef`=160, `numCandidates`=200) rather than at its own best point | the grid was fixed before the runs (`benchmark/configs/grid.yaml`, Table 5) so no system was tuned harder than another | a better-tuned configuration exists for every system, and the comparison is at fixed *parameters*, not fixed *recall*; Chapter 6 reports the recall each system reached at the shared point |
| Internal | cache and cold-start state | the first 1M MongoDB attempt measured 4.9–21.5 s per query while the Atlas search node was still saturated after its index build; a later probe on the settled node measured 0.05–0.34 s | that attempt is kept as an `incomplete` file, excluded from every statistic, and recorded as a deviation; runs wait for the index to report `queryable` before timing | query latency depends on the state of the search process, and a single run order cannot rule out that a later run benefits from a warmer cache |
| Internal | host load and reboots | the host rebooted twice during the first evening of runs; one reboot killed a detached 1M run after 108 of 1,000 queries | runs are detached with `setsid`, containers use `unless-stopped`, runs are sequential, and every lost run is listed in `results/README.md` | wall-clock build times contain whatever else the machine was doing; the desktop session was not a controlled environment |
| Internal | client/server asymmetry | FAISS runs in the benchmark process; the three server-based systems pay a Docker bridge hop and a serialization step | the timing point is the same for all four (client clock around the call), so the hop is part of the measured latency by design | part of the FAISS advantage is transport, not index quality; the data cannot separate the two |
| External | one small CPU host | a dual-core laptop-class CPU with 11.6 GiB of RAM, no GPU | absolute numbers are labelled host-specific and the comparison is between systems on the same host | nothing in the results supports a claim about clusters, GPUs or servers with more cores |
| External | one primary dataset | SIFT1M only; the MS MARCO semantic series was not executed | the report states the absence and makes no semantic claim | 128-d SIFT descriptors are not embeddings, so no claim about text retrieval quality is made |
| External | small system set | four of the six systems compared were measured; Redis 8.12.2 and Milvus 3.0.7 stayed documented-only | Redis and Milvus appear in the functional matrix with "documented, not measured" in every performance cell | the study is not a market survey and does not rank the products it did not run |
| Construct | recall is not relevance | SIFT1M has exact neighbours but no relevance labels | recall@k is defined against exact top-`k`; no nDCG or MRR is reported because no qrels exist | agreement with exact search says nothing about whether a result is useful to a user |
| Construct | memory and size mean different things per system | peak RSS is the benchmark process; pgvector reports its total relation size, FAISS reports the serialized index, MongoDB reports collection storage, and the Qdrant client reported 0 B | size figures are labelled with what they measure, and the container filesystem is measured separately where the client cannot report it | the four size numbers are not the same quantity and are not compared as if they were |
| Construct | filtered and concurrent queries not executed | no adapter writes a `filter` or `concurrency` field, so `filters.csv` and the concurrency column are empty | §4.7 and §5.5 describe the strategies as documented, not as measured, and the results index shows the empty axes | RQ2 is answered only for scale and `k`; the filtering behaviour of the four systems is untested |
| Statistical | few repetitions, skewed latency | three repetitions of 1,000 queries per configuration | medians and p95/p99 instead of means, bootstrap intervals that resample queries, run-to-run min/max reported separately | three repetitions cannot estimate run-to-run variance well; the interval describes query sampling, not run sampling |
| Measurement | protocol changed mid-study | the Atlas index timeout was raised from 600 s to 1,800 s after a legitimate build was cut off; MongoDB warm-up was raised from 20 to 100 queries to match the protocol | both changes are recorded in `results/README.md` with the runs they affect | the earlier 10K MongoDB pilot ran with 20 warm-up queries and is labelled plumbing, not a study result |

**What this study can support.** On one small CPU host, at one million 128-dimensional vectors, with
one pre-registered index configuration per system and `k` of 10 and 100, the study reports measured
recall and latency for four systems, the build time and size each system needed, and a documented
functional comparison of six. It can say which system was faster here and why that is consistent with
its index design and deployment. It cannot say which system is faster in production, how any of them
behaves under concurrent load, how filtering changes the ranking, or whether a different parameter
point would reverse any of the latency findings.

## Writing notes

- No new evidence in this chapter; refer back to Chapter 6.
- Every "because" is a hypothesis unless it was manipulated and measured.
- The limitations must match Chapter 5; do not invent a control that was not run.
