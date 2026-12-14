# Evidence map

Every factual claim that goes into the report gets a row here: **claim → source → tier**. A claim
without a row does not enter the report. Tiers are defined in
[`../CONTRIBUTING.md`](../CONTRIBUTING.md) §4.1: **E1** peer-reviewed/standard/dataset, **E2**
official documentation for a named version, **E3** vendor claim (must be labelled), **E4** our
measurement, **E5** assumption (**forbidden**).

Scope of a row: the claim as written, not the whole source. If the report paraphrases more than the
row supports, add a row or narrow the sentence.

## Background, algorithms and metrics

| ID | Claim | Evidence | Tier | Where |
|---|---|---|---|---|
| C-001 | As dimensionality grows, the ratio between nearest and farthest distances tends to 1, so distance-based indexing loses discriminating power. | [1] | E1 | §2.2 |
| C-002 | Exact nearest-neighbour search requires comparing the query with every base vector, i.e. Θ(N·d) distance computations per query. | [1], [3] | E1 | §2.2, §4.1 |
| C-003 | LSH answers approximate nearest-neighbour queries by hashing close points into the same bucket with higher probability than distant points. | [2] | E1 | §4.4 |
| C-004 | HNSW builds a multi-layer proximity graph and answers queries by greedy traversal from the top layer; `M`, `efConstruction` and `efSearch` control the recall/latency/memory trade-off. | [3] | E1 | §4.2 |
| C-005 | Product quantization splits a vector into sub-vectors and encodes each by the nearest centroid from a learned codebook, reducing memory at the cost of approximation. | [4] | E1 | §4.3 |
| C-006 | IVF partitions vectors into coarse lists and probes only `nprobe` of them; IVF-PQ combines this with compression. | [4] | E1 | §4.3 |
| C-007 | FAISS is a library for similarity search, not a database: it provides indexes and search routines, not persistence, transactions or a query server. | [5], [6] | E1 | §3.3, §5.2 |
| C-008 | FAISS supports GPU execution and billion-scale indexes through IVF and quantization. | [5] | E1 | §4.5 |
| C-009 | ScaNN uses anisotropic vector quantization to preserve inner-product ranking while compressing vectors. | [7] | E1 | §4.4 |
| C-010 | DiskANN combines a graph index with SSD-resident vectors to serve billion-point search on a single node. | [29] | E2 | §4.4 |
| C-011 | Milvus separates storage, indexing and query layers and targets large-scale vector management rather than in-process search. | [8] | E1 | §3.3 |
| C-012 | Vector DBMS research distinguishes vector-native systems from vector extensions of relational and NoSQL systems, and identifies filtering, updates and cost as open problems. | [9] | E1 | §2.4, §3.5 |
| C-013 | ANN-Benchmarks standardizes recall-vs-throughput comparisons across ANN libraries and shows that rankings depend on the dataset and the recall target. | [10] | E1 | §2.4 |
| C-014 | Sentence-BERT produces fixed-length sentence embeddings that can be compared with cosine similarity; `all-MiniLM-L6-v2` is a 384-dimensional model in this family. | [11], [31] | E1/E2 | §2.1 |
| C-015 | Retrieval-augmented generation retrieves passages from an external index and conditions a generator on them, making retrieval latency and recall part of the application. | [12] | E1 | §2.1 |
| C-016 | CLIP maps images and text into a shared embedding space, enabling cross-modal vector search. | [13] | E1 | §2.1 |
| C-017 | MS MARCO is a large passage/query dataset used for retrieval evaluation. | [14] | E1 | §5.3 |
| C-018 | SIFT1M contains 1,000,000 128-dimensional base vectors, 10,000 queries and exact ground truth for k=100; the descriptor originates in Lowe's SIFT work. | [15], [16] | E1 | §5.3 |
| C-019 | The official SIFT1M archive is about 161 MB and includes 100,000 learning vectors. | [16] | E1 | §5.3, `data/README.md` |

## Systems

| ID | Claim | Evidence | Tier | Where |
|---|---|---|---|---|
| C-020 | PostgreSQL 19.0 was released on 19 November 2026; 18.7 and 17.12 are current maintenance releases. | [17] | E2 | §3.1 |
| C-021 | pgvector 1.0.0 provides HNSW and IVFFlat indexes for vector columns, with `halfvec`, binary and sparse vector types. | [18] | E2 | §3.1, §4.5 |
| C-022 | In pgvector 1.0.0, iterative index scans are the default behaviour, which affects filtered queries. | [18] | E2 | §4.7 |
| C-023 | pgvector requires PostgreSQL 15 or newer for the current release. | [18] | E2 | §3.1 |
| C-024 | Qdrant v1.20.3 was released on 1 December 2026 under the Apache-2.0 licence. | [19] | E2 | §3.3 |
| C-025 | Qdrant stores dense, sparse and multi-vector representations, supports payload filtering and provides several quantization modes. | [20] | E2 | §3.3, §4.5 |
| C-026 | Qdrant supports hybrid retrieval with reciprocal rank fusion (RRF) and distribution-aware score fusion (DBSF). | [20] | E2 | §4.7 |
| C-027 | Qdrant reports memory reductions of up to 97 % with quantization. | [20] | **E3** | §6.3 — label as vendor claim; our RSS is measured separately |
| C-028 | FAISS v1.16.1 was released on 4 December 2026 under the MIT licence. | [21] | E2 | §3.3 |
| C-029 | FAISS provides Flat, IVF, PQ and HNSW index families, with GPU variants for several of them. | [22] | E2 | §4.5 |
| C-030 | Milvus v3.0.7 was released on 30 November 2026 under the Apache-2.0 licence. | [23] | E2 | §3.3 |
| C-031 | Milvus supports FLAT, IVF, HNSW, ScaNN and DiskANN index types and offers standalone and distributed deployments. | [24] | E2 | §4.5 |
| C-032 | Redis 8.12.2 was released on 8 December 2026. | [25] | E2 | §3.2 |
| C-033 | Redis vector sets answer KNN queries over an HNSW graph, support JSON-attribute filters and offer Q8, BIN or no quantization. | [26] | E2 | §3.2, §4.5 |
| C-034 | Redis added HNSW scalar quantization (SQ8) in version 8.12. | [25] | E2 | §4.5 |
| C-035 | MongoDB Vector Search exposes `$vectorSearch` with approximate (ANN) and exact (ENN) modes, pre-filtering on metadata, and a maximum of 8192 dimensions. | [27] | E2 | §3.2, §4.7 |
| C-036 | MongoDB's vector index is held in memory, so index size is bounded by available RAM. | [27] | E2 | §6.3 |
| C-037 | MongoDB provides a local Atlas deployment option, which allows a latency comparison without a network path. | [28] | E2 | §5.4 |
| C-038 | VectorDBBench is an open benchmark harness for vector databases, useful as a prior-work reference for workload design. | [30] | E2 | §2.4 |
| C-039 | `all-MiniLM-L6-v2` has 384 output dimensions, 22.7 M parameters, a 256 word-piece input limit and an Apache-2.0 licence. | [31] | E2 | §5.3 |
| C-040 | MS MARCO is offered for non-commercial research only, without a grant of licence or other intellectual-property rights, and the underlying documents may be owned by others. | [32] | E1 | §5.3, `data/README.md` |
| C-041 | The TEXMEX ANN datasets, including SIFT1M, are published with a waiver of copyright and related rights by their authors. | [16] | E1 | §5.3, `data/README.md` |
| C-042 | The MS MARCO passage collection contains 8.8 million passages; the passage-ranking task is retired. | [32] | E1 | §5.3 |
| C-043 | A vector retrieval pipeline encodes documents and queries with the same model and returns the stored vectors closest to the query under a chosen metric. | [11], [12] | E1 | §2.1 |
| C-044 | ANN-Benchmarks compares index implementations on recall and query throughput; it does not model persistence, filtering semantics or transactions. | [10] | E1 | §2.4 |
| C-045 | The TEXMEX page defines recall@R as the fraction of queries whose single nearest neighbour is ranked in the top R, which differs from recall@k over k neighbours. | [16] | E1 | §2.3 |
| C-046 | `all-MiniLM-L6-v2` is fine-tuned with a contrastive objective computed on cosine similarity between sentence pairs. | [31] | E2 | §2.3 |
| C-047 | SIFT1M is a standard evaluation set for approximate nearest-neighbour search. | [10], [16] | E1 | §2.4 |
| C-048 | PostgreSQL is released under the PostgreSQL License, a permissive licence similar to BSD or MIT. | [33] | E2 | §3.1, Table 1 |
| C-049 | MongoDB publishes the Server Side Public License, whose section 13 governs offering the program as a service. | [34] | E2 | §3.2, Table 1 |
| C-050 | Redis Open Source 8 and later is tri-licensed under RSALv2, SSPLv1 or AGPLv3; versions 7.2 and earlier were BSD-3-Clause. | [35] | E2 | §3.2, Table 1 |
| C-051 | The distance-concentration effect does not hold for every high-dimensional workload; some workloads retain enough contrast for indexing to remain meaningful. | [1] | E1 | §2.2 |
| C-052 | Redis Search, the query engine in Redis Open Source, supports FLAT, HNSW and SVS-VAMANA vector indexes (SVS since 8.2), KNN and range queries, metadata filters and `FT.HYBRID` fusion. | [36] | E2 | §3.2, Table 1 |
| C-053 | Redis vector sets and Redis Search are separate vector-search surfaces: the vector-set data type is HNSW-based, while Redis Search creates secondary indexes over hashes or JSON documents. | [26], [36] | E2 | §3.2, Table 1 |
| C-054 | Milvus performs multi-vector hybrid search by running ANN searches on several vector fields and fusing the results with a reranking strategy. | [37] | E2 | §3.3, §4.7 |
| C-055 | Milvus filters scalar fields with boolean predicate expressions using comparison, logical, term, JSON and array operators. | [38] | E2 | §3.3, Table 1 |
| C-056 | PostgreSQL supports four transaction isolation levels up to Serializable, where concurrent transactions behave as if executed serially. | [39] | E2 | §6.4, Table 9 |
| C-057 | PostgreSQL backup and restore covers SQL dumps, file-system-level backups and continuous archiving with point-in-time recovery. | [40] | E2 | §6.4, Table 9 |
| C-058 | PostgreSQL supports high availability through standby servers and streaming replication. | [41] | E2 | §6.4, Table 9 |
| C-059 | PostgreSQL's cumulative statistics system exposes activity and replication statistics through `pg_stat_*` views. | [42] | E2 | §6.4, Table 9 |
| C-060 | PostgreSQL manages access through database roles and their privileges. | [43] | E2 | §6.4, Table 9 |
| C-061 | PostgreSQL's Data Manipulation chapter documents `INSERT`, `UPDATE` and `DELETE` statements. | [72] | E2 | §6.4, Table 9 |
| C-062 | pgvector provides dense, half-precision, binary and sparse vector types, while dense/sparse score fusion is written by the application in SQL rather than by a built-in fusion operator. | [18] | E2 | §6.4, Table 9 |
| C-063 | MongoDB supports multi-document ACID transactions and single-document atomic operations; transaction atomicity, consistency, isolation and durability follow the configured read and write concerns. | [44] | E2 | §6.4, Table 9 |
| C-064 | MongoDB replica sets maintain the same data set across `mongod` processes to provide redundancy and high availability. | [45] | E2 | §6.4, Table 9 |
| C-065 | MongoDB sharding distributes data across multiple machines to support large data sets and high-throughput operations. | [46] | E2 | §6.4, Table 9 |
| C-066 | MongoDB's `mongodump` and `mongorestore` tools back up and restore self-managed deployments. | [47] | E2 | §6.4, Table 9 |
| C-067 | MongoDB monitoring utilities include `serverStatus`, `mongostat`, `mongotop` and log data, alongside diagnostic tools. | [48] | E2 | §6.4, Table 9 |
| C-068 | MongoDB authenticates clients with SCRAM (default), x.509 certificates and, in Enterprise, Kerberos or LDAP; when access control is enabled, authorization governs client actions. | [49] | E2 | §6.4, Table 9 |
| C-069 | MongoDB documents update operations (`updateOne`, `updateMany`, `replaceOne`) and delete operations through its CRUD tutorials. | [50], [51] | E2 | §6.4, Table 9 |
| C-070 | MongoDB `$rankFusion` (8.0 and later) runs multiple aggregation pipelines and combines their results with reciprocal rank fusion. | [71] | E2 | §6.4, Table 9 |
| C-071 | Redis persists data using RDB snapshots and append-only-file logs. | [52] | E2 | §6.4, Table 9 |
| C-072 | Redis replication is asynchronous by default, and acknowledged writes can still be lost during failover. | [53] | E2 | §6.4, Table 9 |
| C-073 | Redis security mechanisms include protected mode, authentication and TLS support. | [54] | E2 | §6.4, Table 9 |
| C-074 | Redis `INFO` returns information and statistics about the server. | [55] | E2 | §6.4, Table 9 |
| C-075 | Redis Cluster provides horizontal scaling across multiple nodes. | [56] | E2 | §6.4, Table 9 |
| C-076 | Redis transactions use `MULTI`/`EXEC`/`DISCARD`/`WATCH`; commands execute as one isolated operation and Redis does not support transaction rollbacks. | [70] | E2 | §6.4, Table 9 |
| C-077 | Redis vector sets support adding and removing vectors (`VADD`, `VREM`), and Redis Search indexes documents in hashes or JSON. | [26], [36] | E2 | §6.4, Table 9 |
| C-078 | Qdrant data operations are point-level upserts, updates and deletions; the reviewed documentation describes no general ACID transaction API. | [57] | E2 | §6.4, Table 9 |
| C-079 | Qdrant snapshots are tar archives containing the data and configuration of a collection on a node at a point in time. | [58] | E2 | §6.4, Table 9 |
| C-080 | Qdrant distributed deployment shards collections across nodes and supports a configurable replication factor. | [59] | E2 | §6.4, Table 9 |
| C-081 | Qdrant exposes a metrics endpoint, a slow-request log and Prometheus/Grafana integration for monitoring. | [60] | E2 | §6.4, Table 9 |
| C-082 | Qdrant supports API key authentication (admin, read-only and granular keys), TLS and audit logging. | [61] | E2 | §6.4, Table 9 |
| C-083 | Milvus offers four consistency levels: Strong, Bounded, Session and Eventually. | [62] | E2 | §6.4, Table 9 |
| C-084 | Milvus RBAC grants privileges to roles at collection, database and instance levels, and assigns roles to users. | [63] | E2 | §6.4, Table 9 |
| C-085 | Milvus monitoring uses Prometheus and Grafana monitoring services. | [64] | E2 | §6.4, Table 9 |
| C-086 | Milvus Backup backs up collections and restores them in the same or another instance through a CLI and HTTP API. | [65] | E2 | §6.4, Table 9 |
| C-087 | Milvus upsert inserts or updates an entity by primary key in override or merge mode. | [66] | E2 | §6.4, Table 9 |
| C-088 | Milvus deletes entities by primary key or by a filter expression. | [67] | E2 | §6.4, Table 9 |
| C-089 | Milvus supports user authentication. | [68] | E2 | §6.4, Table 9 |
| C-090 | Milvus data operations are entity-level upserts and deletes with selectable consistency levels; no general multi-entity transaction API is described in the reviewed documentation. | [62], [66], [67] | E2 | §6.4, Table 9 |
| C-091 | Faiss is an in-process index library: it provides index serialization (`write_index`/`read_index`) but no server, metadata filtering, transaction manager or telemetry. | [6], [22], [69] | E2 | §6.4, Table 9 |

## Claims that must wait for our own measurement (E4)

These are **not** in the report yet. They are the questions the benchmark exists to answer. Each
row must be replaced by a run ID before the sentence is written.

| ID | Claim to be decided by measurement | Metric | Task | Status |
|---|---|---|---|---|
| M-001 | Which measured system gives the lowest p95 latency at recall@10 ≥ 0.90 on SIFT1M? | p95 ms, recall@10 | T-029…T-032 | pending |
| M-002 | What is the recall–latency Pareto frontier for each system on SIFT1M? | recall, p95, QPS | T-035, T-041 | pending |
| M-003 | How does peak RSS compare per million vectors? | peak RSS, index size | T-029…T-032 | pending |
| M-004 | How long does index construction take for each system and index family? | wall-clock seconds | T-029…T-032 | pending |
| M-005 | How much does metadata filtering cost at 1 %, 10 % and 50 % selectivity? | p95 ms, recall | T-026, T-035 | pending |
| M-006 | Does pgvector remain competitive at 1M vectors in a single node? | recall, p95, QPS | T-029 | pending |
| M-007 | Does FAISS's in-process latency advantage survive at equal recall? | iso-recall p95 | T-031 | pending |
| M-008 | How does recall change with `k` = 10 vs 100? | recall@10, recall@100 | T-029…T-032 | pending |
| M-009 | What is the ingestion throughput for 1M vectors? | vectors/second | T-029…T-032 | pending |
| M-010 | Does the semantic MS MARCO workload change the ranking? | recall, p95 | T-034 | pending |

## How to add a claim

1. Write the sentence so it says exactly one thing.
2. Find the page/table/section that supports it; open it.
3. Add the reference if new, then a `V-` row, then a `C-` row here.
4. If the claim is ours, use the run ID and the exact metric; add a `results/` path.
5. If you cannot support it, delete the sentence or write `⟦TBD⟧` and add a task.
