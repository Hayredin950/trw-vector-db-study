# 7. Discussion

> **Status:** rewritten from the reported CI series (D-021, Actions run `50003338380`) by H; owner
> Nahom. Because H authored the draft, an independent reviewer is still needed before the freeze.
> §7.1 numbers were checked against `results/processed/main.csv` and `results/processed/runs.csv` on
> 2026-12-17 and the `k` axis cross-referenced to Table 8b. This chapter interprets Chapter 6 and
> answers RQ4. It may use "consistent with" and "suggests"; it may not use "proves" or "in production".

## 7.1 Interpretation of findings

Every mechanism below is offered as an explanation of a measured pattern, not as a fact about the
systems in general. Where the data cannot separate two explanations, both are stated and neither is
asserted. The patterns themselves are in §6.1–6.3; the discussion does not introduce a number that is
not already there.

### 7.1.1 Why the spread is one order of magnitude

The measured ordering at `k`=10 is FAISS at 0.33 ms p50, Qdrant at 2.72 ms, MongoDB at 8.55 ms and
pgvector at 18.07 ms, at recalls between 0.9837 and 0.9934 (`k`=10, Table 7). Three mechanisms could
produce that ordering, and the study can support two of them.

*Transport is part of the answer, and it is bounded.* FAISS is a library call in the benchmark process;
the three server-based systems each pay a Docker bridge hop plus a serialisation step in both
directions. But the hop alone does not explain the spread among the servers — all three pay it, yet
Qdrant's median is 2.72 ms, MongoDB's 8.55 ms and pgvector's 18.07 ms — and it accounts for only part
of the gap between FAISS and Qdrant. The transport explanation therefore accounts for the difference
between FAISS and Qdrant — low single-digit milliseconds on this host — and cannot account for the
rest. This is a hypothesis about magnitude, and the study did not measure a loopback-RPC baseline that
would bound it exactly.

*Work per query inside the server is the rest of the answer.* pgvector executes the search inside
PostgreSQL, so every query passes through the executor, the plan for an `ORDER BY <-> LIMIT`, and a
shared-memory handoff between the backend and any parallel workers, all of which the FAISS call does
not have. The 1.43 GB relation it built is also larger than FAISS's 656 MB serialised index for the
same graph shape, which suggests the graph is stored less densely in the heap (measured, §6.3); a
larger working set costs more cache misses per hop. MongoDB's intermediate median is consistent with
an Atlas search process that is separate from the document store but still pays the client hop and
its own query planning. All three are mechanisms, not measurements: the study did not profile the
servers during the queries.

*The graph topology cannot explain it, because the graph is the same.* All four were built at
`m`=16 and `ef_construction`=64 (MongoDB exposes no graph parameters of its own) and searched at
breadth 160, or 200 candidates for MongoDB. A difference in index quality would show up as a
difference in recall at fixed search breadth, and the recalls are 0.9845, 0.9837, 0.9934 and 0.9906 —
close enough that the latency gap cannot be bought accuracy, as §6.1 already notes.

### 7.1.2 Why recall moves differently with `k`

FAISS's recall falls from 0.9845 at `k`=10 to 0.9431 at `k`=100 (−4.14 pp), while pgvector falls
from 0.9906 to 0.9681 (−2.25 pp), MongoDB from 0.9934 to 0.9823 (−1.11 pp) and Qdrant from 0.9837 to
0.9765 (−0.72 pp) (Table 7; the paired deltas are Table 8b). A candidate-list explanation fits: all
four search a bounded list of neighbours determined by the query breadth, and then return the best
`k` of what they found. At `k`=10 the list is long enough that the top ten are almost always inside
it; at `k`=100 the tail of the answer has to come from further down the list, and any neighbour the
traversal missed is now visible as missing recall. The pattern is consistent with a fixed breadth
being spent on a larger answer, and it predicts that raising `ef_search` would recover the `k`=100
accuracy at a latency cost. That prediction was not tested, because the point was pre-registered and
not swept, so it is stated as a hypothesis and not as a finding.

### 7.1.3 Why Qdrant's repetitions differ

Qdrant's three repetitions returned different recalls and very different medians (0.9879/0.9816/0.9815
and 28.21/2.57/2.72 ms at `k`=10; 0.9791/0.9752/0.9752 and 27.77/6.54/6.86 ms at `k`=100). The
mechanism this study can support is that Qdrant builds and optimises segments asynchronously: `upsert`
returns once the points are accepted, the HNSW graph for a segment is constructed afterwards, and a
segment can be optimised again when it grows. The first repetition therefore queried an index that was
still being reorganised — slower, and closer to exhaustive — and the later repetitions queried the
settled graph. The direction of both changes is consistent with that mechanism: as the exact fallback
disappears, latency drops and recall drops with it. The alternative explanation — that the later
repetitions benefited from a warmer page cache — would predict a latency drop but not a *recall* drop,
since caching does not change which neighbours a graph traversal finds. That asymmetry is why the
asynchronous-build explanation is preferred here, and it is still a hypothesis: the harness did not
read Qdrant's indexer state between repetitions.

The practical consequence matters more than the mechanism. A benchmark that runs one repetition per
configuration reports whichever of 28 ms or 3 ms the schedule produced, and neither is wrong. This is
the reason §6.1 reports the spread instead of a single median.

### 7.1.4 Why the build dominates and cannot be ranked

The build took about 50 s for FAISS, 557 s for pgvector, 61 s for Qdrant, and 124 s for MongoDB after
41 s of insertion (§6.3), which looks like an 11× advantage for FAISS over pgvector and is not one. The
four numbers measure four different things: pgvector's is a blocking `CREATE INDEX` that must finish
before the first query; FAISS's is an `add()` call that does the same; MongoDB's is a blocking wait for
the Atlas search index to report `READY`; and Qdrant's upsert returns while the graph is built in the
background, measuring an ingest pipeline rather than a blocking construction. The numbers answer
different questions, and the report does not divide them.

The same data contains a warning about build-time comparisons in general: the two builds of the same
FAISS definition took 49.77 s and 49.52 s (0.5 % apart), the pgvector builds 556.7 s and 555.0 s
(0.3 %), Qdrant 60.7 s and 58.0 s (4.6 %) and MongoDB 124.5 s and 117.9 s (5.4 %). On a shared
virtual machine with no operating-system tuning, that few-per-cent variation is the noise floor for
this host, and it is far smaller than the laptop variation the superseded series showed. It still does
not justify rank-ordering systems by build time from one build each, because the numbers are not the
same quantity; it does show that the order-of-magnitude difference between pgvector and the others is
well outside the noise.

### 7.1.5 What the dataset does and does not licence

SIFT1M is 128-dimensional SIFT descriptors with exact Euclidean neighbours. Two of its properties
bound the generalisation. It is *not* an embedding: the vectors are hand-crafted local descriptors, so
their distance structure is not the distance structure of a sentence-transformer space, and a claim
about semantic retrieval quality cannot be made from it (§7.4). And it is *small*: a million vectors
fit in the RAM of the 15.6 GiB CI runner, so every system here was effectively in memory and none of
them was forced to page a graph from disk. A dataset one or two orders of magnitude larger would test
the disk-resident part of the design space, which this study does not reach.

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

Table 10 in §6.5 maps priorities to options. This section turns the same evidence into a short
decision procedure for the three scenarios a course project or a first deployment usually faces, and
states the cost that the table cannot show: what it takes to run a second system.

### 7.3.1 The decision procedure

Start with the constraints that eliminate options rather than with the benchmark, because the
benchmark only orders what is left.

1. **Does the application already own a transactional store?** If the vectors describe rows that are
   already in PostgreSQL, the extension keeps the vector and the row in one transaction, one backup and
   one authorisation model. Choose pgvector when that co-location, not raw latency, is the deciding
   constraint — and accept about 18 ms p50 here rather than 0.33 ms (§6.1).
2. **Does the application already own a document store?** The same argument applies to MongoDB, with
   the extra caveat that its search index is a separate process with its own build lifecycle and memory
   (§6.3, §7.4), so the operational saving on the write path is partly paid back on the index path.
3. **Is vector search the product rather than a feature?** If filtering, hybrid retrieval and a
   distributed deployment path are on the roadmap, a native vector database is the category built for
   that, and Qdrant's 2.72 ms median at recall 0.9837 (with a settling first-repetition p95 of 28 ms)
   and payload filters documented is the measured data point here (§6.1, Table 9).
4. **Is the index offline or embedded?** If nothing needs a server — an evaluation pipeline, a research
   prototype, a batch job — FAISS gives the lowest latency and the exact baseline from the same code,
   and imposes no operational surface at all (§6.3).
5. **None of the above, and the working set is RAM-sized?** Redis is the documented candidate, and the
   study did not measure it (§6.0). Treat the category claim as unverified on this host.

Fig. 8 summarises the procedure as a decision tree and annotates each outcome with the measured or
documented position from this study.

![Fig. 8](../../figures/fig-08-decision-tree.pdf)

**Fig. 8.** Decision guidance from §7.3.1 and Table 10 for the six systems in this report. The
measured medians are at `k`=10 on SIFT1M: FAISS 0.33 ms, Qdrant 2.72 ms (first repetition p50
28.21 ms), MongoDB 8.55 ms and pgvector 18.07 ms. Redis 8.12.2 and Milvus 3.0.7 were documented only,
not measured. Conceptual diagram; all latencies are host-specific.

### 7.3.2 Three scenarios

**Retrieval-augmented generation over an application's own documents.** The passages usually already
live in an operational store, and the index must be updated as documents change. The decision is
dominated by the update path, not by the median query: an extension or a document store keeps the
write single, a native vector database introduces a second write that has to be made consistent
(§3.4), and a library has no write path at all beyond a rebuild. The measured latency differences are
real but secondary, because a RAG request spends most of its budget in the generator, not in the
retriever.

**Image or media similarity search.** Vectors are produced by a model the application already runs,
the corpus is large and mostly append-only, and metadata filters (tenant, date, moderation state) are
routinely required. That combination points to a system with filtering inside the search — the
relational extension, the document store or a native vector database — and away from a library, whose
filtering is application-side (Table 9). FAISS remains the right tool for the offline evaluation that
precedes the choice.

**Analytical or research workload.** A fixed corpus, no concurrent writers, an exact baseline needed
for validation. The library wins on every axis that matters here, and the 0.33 ms median is a bonus
rather than the reason.

### 7.3.3 The cost of a second system

Every option except the extension and the document store adds a system to operate. The cost is not the
licence; it is the dual write and everything downstream of it. A write that succeeds in the application
database and fails in the vector store leaves the two permanently inconsistent unless the application
retries, reconciles or rebuilds, and none of the systems in this study provides a transaction that
spans both. Backups must be taken in two places and restored to a consistent pair. Monitoring, access
control and on-call all double. A full total-cost-of-ownership model is out of scope for this report,
and the qualitative statement is enough to explain why co-location often wins: the fastest index is not
worth a permanently inconsistent corpus.

### 7.3.4 What the guidance refuses to say

No row of Table 10 says a system is best. Each says what to choose under a condition, with the table or
document that supports it, and what would change the answer. Two of the six systems were never
measured, so their rows are statements about documented capability and nothing else. The measured
ordering between the four systems is a property of one four-vCPU shared CI runner on one dataset
(§7.4), and a team that adopts it as a general law will be over-fitting to this study in exactly the
way §7.4 warns against.

## 7.4 Threats to validity and limitations

The threats below are the ones this study actually met, not a generic checklist. Each row states what
happened, what was done about it, and what remains true after the mitigation.

| Type | Threat | What happened in this study | Mitigation | Residual limit |
|---|---|---|---|---|
| Internal | unequal tuning effort | every system was measured at one pre-registered parameter point (`m=16`, `ef_construction=64`, `ef_search`/`hnsw_ef`=160, `numCandidates`=200) rather than at its own best point | the grid was fixed before the runs (`benchmark/configs/grid.yaml`, Table 5) so no system was tuned harder than another | a better-tuned configuration exists for every system, and the comparison is at fixed *parameters*, not fixed *recall*; Chapter 6 reports the recall each system reached at the shared point |
| Internal | cache and cold-start state | on the CI host the first MongoDB repetition had p95 23.56 ms at `k`=10 against 11.73–13.45 ms in later repetitions, and Qdrant's first repetition had p50 28.21 ms against 2.57–2.72 ms; the Atlas search process and Qdrant segments settle after the index reports ready | runs wait for the index to report `READY`/queryable before the 100 warm-up queries, and the first-repetition tails are reported in §6.1 and in `results/README.md` rather than averaged away | query latency depends on the state of the search process, and a single run order cannot rule out that a later run benefits from a warmer cache |
| Internal | host load and shared virtual machine | the reported series ran on one shared 4-vCPU GitHub-hosted runner with no operating-system tuning; an earlier laptop series could not sustain the full matrix and is superseded under D-021 | runs are sequential on one runner, one configuration at a time, and every deviation and superseded file is listed in `results/README.md` | wall-clock times contain whatever else the shared virtual machine was doing; the few-per-cent build repeatability in §6.3 is evidence of stability in this run, not a controlled-experiment guarantee |
| Internal | client/server asymmetry | FAISS runs in the benchmark process; the three server-based systems pay a Docker bridge hop and a serialization step | the timing point is the same for all four (client clock around the call), so the hop is part of the measured latency by design | part of the FAISS advantage is transport, not index quality; the data cannot separate the two |
| External | one shared small CPU host | a 4-vCPU virtual machine with 15.6 GiB of RAM, no GPU, shared with the runner's own services | absolute numbers are labelled host-specific and the comparison is between systems on the same host | nothing in the results supports a claim about clusters, GPUs or servers with more cores |
| External | one primary dataset | SIFT1M only; the MS MARCO semantic series was not executed | the report states the absence and makes no semantic claim | 128-d SIFT descriptors are not embeddings, so no claim about text retrieval quality is made |
| External | small system set | four of the six systems compared were measured; Redis 8.12.2 and Milvus 3.0.7 stayed documented-only | Redis and Milvus appear in the functional matrix with "documented, not measured" in every performance cell | the study is not a market survey and does not rank the products it did not run |
| Construct | recall is not relevance | SIFT1M has exact neighbours but no relevance labels | recall@k is defined against exact top-`k`; no nDCG or MRR is reported because no qrels exist | agreement with exact search says nothing about whether a result is useful to a user |
| Construct | memory and size mean different things per system | peak RSS is the benchmark process; pgvector reports its total relation size, FAISS reports the serialised index, MongoDB reports collection storage, and the Qdrant client reported 0 B with no container-filesystem measurement in the CI run | size figures are labelled with what they measure, and no Qdrant size is reported rather than treating 0 B as zero | the size numbers are not the same quantity and are not compared as if they were |
| Construct | filtered and concurrent queries not executed | no adapter writes a `filter` or `concurrency` field, so `filters.csv` and the concurrency column are empty | §4.7 and §5.5 describe the strategies as documented, not as measured, and the results index shows the empty axes | RQ2 is answered only for scale and `k`; the filtering behaviour of the four systems is untested |
| Statistical | few repetitions, skewed latency | three repetitions of 1,000 queries per configuration | medians and p95/p99 instead of means, bootstrap intervals that resample queries, run-to-run min/max reported separately | three repetitions cannot estimate run-to-run variance well; the interval describes query sampling, not run sampling |
| Measurement | superseded series and single-repetition rows | the laptop series (2026-12-14/15) was superseded by the CI series under D-021; the 100K subset and FAISS Flat baseline ran once rather than three times | the laptop files are kept unedited under `results/raw/superseded-laptop-2026-12-15/` and excluded from every table; the single-repetition rows are labelled `n=1` in §6.2 and `results/README.md` | the laptop deviations (Atlas timeout, 20-query warm-up, lost runs) affect no reported statistic; the 100K/Flat rows carry no run-to-run spread |

**What this study can support.** On one shared four-vCPU CI host, at one million 128-dimensional
vectors, with one pre-registered index configuration per system and `k` of 10 and 100, the study
reports measured recall and latency for four systems, one 100K subset point and one exact baseline,
the build time and size each system needed, and a documented functional comparison of six. It can say
which system was faster here and why that is consistent with its index design and deployment. It
cannot say which system is faster in production, how any of them behaves under concurrent load, how
filtering changes the ranking, or whether a different parameter point would reverse any of the latency
findings.

## Writing notes

- No new evidence in this chapter; refer back to Chapter 6.
- Every "because" is a hypothesis unless it was manipulated and measured.
- The limitations must match Chapter 5; do not invent a control that was not run.
