# 1. Introduction

> **Status:** draft for review (T-010). Owner: Yohannes. Reviewer: Hayredin. Every factual claim is
> mapped in [`../../sources/evidence-map.md`](../../sources/evidence-map.md); this chapter reports no
> measured result. Citation numbers are the stable IDs in `sources/references.md`; IEEE renumbering in
> order of first citation happens at assembly (T-045).

## 1.1 Background and motivation

A semantic search system represents each item as a vector and answers a query by returning the stored
vectors closest to the query vector under a chosen metric [11], [12]. The representation comes from an
embedding model. Sentence-BERT fine-tunes a transformer to produce sentence-level vectors that can be
compared directly with cosine similarity [11], and CLIP maps images and text into a shared space, so a
text query can retrieve images [13]. The same operation — encode, index, compare — therefore serves
text retrieval, cross-modal search and retrieval-augmented generation (RAG), where retrieved passages
are supplied to a generator and retrieval latency and recall become part of the application's
behaviour [12].

This changes what a database is asked to do. A lexical index returns documents that contain the query
terms; a vector index returns neighbours in a metric space, and its fidelity is measured by how much
of the exact neighbour set it recovers [10]. The index is also only one component of the chain: the
embedding model, the segment length and the metric decide what "nearest" means before any index is
consulted [11].

Once vectors enter the data model, the choice of store determines more than raw speed. Vector database
management systems differ in storage layout, index families and query processing, and a survey of the
area treats filtering, updates and cost as open problems rather than settled features [9]. A
relational database with a vector extension, a document store with vector search, a native vector
database and an in-process ANN library therefore offer different combinations of transactionality,
filtering, operational surface and performance [6], [9]. The decision is an architectural one, not a
score read off a leaderboard.

## 1.2 Problem statement

The practical choice is fragmented across four categories. PostgreSQL with the pgvector extension adds
vector columns together with HNSW and IVFFlat indexes to a relational engine [17], [18]. Qdrant is a
native vector database with payload filtering and quantization [19], [20]. MongoDB exposes
`$vectorSearch` inside a document store [27]. FAISS is a library: it provides indexes and search
routines, not persistence, transactions or a query server [5], [6]. Redis vector sets and Milvus add
further variants inside the NoSQL and native-vector categories [24], [26].

The evidence available to a team that must choose is uneven. ANN-Benchmarks fixes a dataset and a
ground truth and reports recall as a function of query throughput, which makes index implementations
comparable, but it does not model persistence, filtering semantics or transactions [10]. Its results
also show that rankings depend on the dataset and on the recall target, so a single "fastest" claim is
not well defined [10]. Product documentation establishes what a system supports [17], [20], [22], not
how it performs on an independent workload; vendor performance claims are a separate evidence tier and
are never aggregated into a ranking here [19], [23]. What is missing is a comparison across categories
on the same hardware, vectors, queries and recall target, with the raw runs available for inspection.

The problem addressed here is therefore not "which database is fastest" but which category offers the
best-supported trade-off for a given scale, query mix and operational constraint, and what evidence
justifies that choice.

## 1.3 Aim, objectives and research questions

**Aim.** To compare relational, NoSQL, native-vector and ANN-library approaches to high-dimensional
semantic search under a transparent protocol, and to explain when each is appropriate.

**Objectives.**

1. Review semantic search, vector embeddings, similarity metrics and ANN indexing.
2. Characterize how representative systems in each category store and retrieve vectors.
3. Design and execute a reproducible benchmark on a single CPU node.
4. Measure recall, latency, throughput, memory, index size and build time, plus functional
   differences.
5. Produce evidence-based guidance and state the limits of that guidance.

**Research questions.**

- **RQ1 — Performance.** How do representative relational, NoSQL, native-vector and ANN-library
  approaches compare on recall, query latency and throughput for high-dimensional semantic search?
- **RQ2 — Scalability.** How do performance and resource use change with dataset size,
  dimensionality, `k`, concurrency and metadata filtering?
- **RQ3 — Functionality and operations.** What trade-offs exist in filtering, hybrid search,
  transactions/ACID, consistency, updates and deletes, ecosystem, deployment and cost?
- **RQ4 — Decision guidance.** Under what workload and application conditions should a team choose
  each category, and what evidence supports that recommendation?

**Expectations (optional hypotheses).** These are expectations from the project brief, never findings;
§8.2 revisits each as supported, partially supported or not.

- **H1.** At the million-vector scale, a native vector database achieves higher throughput at a fixed
  recall target than a relational or NoSQL extension.
- **H2.** PostgreSQL with pgvector is competitive at small-to-medium scale and is preferable when
  transactions, joins or an existing relational application matter.
- **H3.** Metadata filtering and transactional workloads favour relational or NoSQL systems, while
  unfiltered ANN throughput favours native vector systems.
- **H4.** No single system dominates every criterion; the best choice depends on workload, scale,
  operational capacity and consistency requirements.

The aim, objectives, RQ1–RQ4 and scope are frozen for the sprint by D-020. A change needs a
superseding decision row; it is not a silent edit.

## 1.4 Scope and limitations

The measured core is four systems on one node: PostgreSQL 19.0 with pgvector 1.0.0, representing
the relational extension; MongoDB 9.0.9 Vector Search in a local Atlas container, representing the
document store; Qdrant 1.20.3, representing the native vector database; and FAISS 1.16.1, an
in-process library baseline [17], [18], [19], [21], [27], [28]. MongoDB moved from conditional to
measured under D-016, once a local Atlas deployment answered `$vectorSearch` without a cloud
dependency. Redis 8.12.2 and Milvus 3.0.7 stay documented and unmeasured, as fixed at the Day-4
scope freeze (D-017; [23], [25]).

The primary dataset is SIFT1M: 1,000,000 base vectors of 128 dimensions, 10,000 queries and official
exact L2 ground truth [16], with a 100,000-vector subset for one scaling point. The planned
50,000-passage MS MARCO subset embedded at 384 dimensions with `all-MiniLM-L6-v2` [14], [31] was
excluded at the Day-4 freeze because its embeddings and exact ground truth were not built (D-017),
so the report makes no semantic-workload measurement; SIFT1M is used within its licence and kept
outside Git, and MS MARCO material would have been kept outside Git under its non-commercial
research licence [16], [32].

The reported measurements run on one GitHub-hosted, CPU-only runner (D-021), with the servers in
Docker and client versions pinned; an earlier laptop series is superseded and excluded. The primary
`k` is 10 and the secondary value is 100; each core configuration is repeated three times, while the
100K subset and the FAISS Flat exact baseline ran once (D-017), and the parameter grid is fixed before
the runs. GPU acceleration, multi-node deployment, production traffic, full cost of ownership and
every commercial product are out of scope. The scope is frozen for the sprint (D-020) and was
re-checked at the Day-4 freeze (D-017). Threats to validity are analysed in §7.4.

## 1.5 Report organization

Chapter 2 defines semantic search, embeddings, similarity metrics and the evidence gap. Chapter 3
characterizes the relational, NoSQL, native-vector and library categories and compares their
architectures and query models. Chapter 4 explains exact search, HNSW, IVF/PQ, LSH, ScaNN, DiskANN and
filter-aware retrieval. Chapter 5 states the benchmark design, systems, datasets, metrics and validity
controls. Chapter 6 reports measured results and the functional comparison; Chapter 7 interprets them,
states the threats to validity and gives conditional guidance; Chapter 8 answers RQ1–RQ4 and names
future work. Appendices A–E hold the configuration, full results, schema examples, code map and
contribution statement.
