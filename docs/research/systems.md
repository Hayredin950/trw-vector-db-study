# Research dossier — database technologies

**Status:** draft, Day 1. Every fact is tied to a source in
[`../../sources/evidence-map.md`](../../sources/evidence-map.md); this file is the raw material for
Chapter 3, not the chapter. Version-specific facts are stated for the pinned version.

**Scope.** Six systems represent four positions: a relational DBMS with a vector extension
(PostgreSQL + pgvector), two NoSQL systems with vector search (MongoDB, Redis), two native vector
databases (Qdrant, Milvus), and one ANN library (FAISS). FAISS is deliberately included as a
baseline, not as a database.

## 1. Comparison at a glance

| Dimension | PostgreSQL + pgvector | MongoDB Vector Search | Redis vector sets | Qdrant | Milvus | FAISS |
|---|---|---|---|---|---|---|
| Category | relational + extension | document NoSQL + search engine | key-value/in-memory NoSQL | native vector DB | native vector DB | ANN library |
| Version used | PostgreSQL 19.0, pgvector 1.0.0 [17], [18] | Atlas/local, current docs [27], [28] | 8.12.2 [25] | 1.20.3 [19] | 3.0.7 [23] | 1.16.1 [21] |
| Licence | PostgreSQL licence; pgvector open source [18] | Atlas is a managed service; Community server uses the SSPL — check terms before redistribution | tri-licensed RSALv2 / SSPLv1 / AGPLv3 since Redis 8 [25] | Apache-2.0 [19] | Apache-2.0 [23] | MIT [21] |
| Data model | rows, columns, `vector` type | documents, BSON | keys / vector sets | collections, points + payload | collections, entities + fields | in-memory index objects |
| Query interface | SQL | aggregation `$vectorSearch` [27] | commands / client API [26] | REST/gRPC/client [20] | SDK/REST [24] | Python/C++ API [22] |
| Exact search | sequential scan / IVFFlat with probes = lists | ENN mode [27] | Redis Search: FLAT [36] | exact via full scan setting | FLAT [24] | `IndexFlat` [22] |
| ANN indexes | HNSW, IVFFlat [18] | proprietary vector index, ANN [27] | vector sets: HNSW; Redis Search: FLAT, HNSW, SVS-VAMANA [26], [36] | HNSW (+ quantization) [20] | FLAT, IVF, HNSW, ScaNN, DiskANN [24] | Flat, IVF, PQ, HNSW, GPU variants [22] |
| Metadata filtering | SQL `WHERE`, iterative scans [18] | pre-filter [27] | vector-set attributes; Redis Search filters [26], [36] | payload filter [20] | scalar filtering [24] | none (application-side) |
| Hybrid / sparse | via SQL + extensions | Atlas Search integration | Redis Search `FT.HYBRID` [36] | sparse vectors + RRF/DBSF [20] | sparse vectors, hybrid search | none built in |
| Transactions | full ACID | document-level atomicity; not the focus | limited | no general ACID transactions | no general ACID transactions | none |
| Persistence | yes | yes | yes (AOF/RDB) | yes | yes | caller's responsibility |
| Scaling | vertical + read replicas | replica sets / sharding | cluster | distributed mode [20] | standalone + distributed [24] | single process / shards by caller |
| Operational weight | existing DBA skills | Atlas or self-managed | low if Redis already used | moderate | high (distributed) | lowest (library) |

Cells describe **documented capability**, not measured performance. "No" means not a documented
feature of the version in scope; it is not a judgement that the system is unsuitable.

## 2. PostgreSQL + pgvector

**Why it represents the relational position.** PostgreSQL is a mature relational DBMS with SQL,
ACID transactions, joins, constraints and a large extension ecosystem [17]. pgvector adds a `vector`
column type and ANN indexes, so an application can keep operational data and embeddings in one
transactional store instead of running a second system.

**Documented capabilities (v1.0.0).**

- Vector types: `vector`, `halfvec`, `bit` and `sparsevec`, with L2, inner-product, cosine, L1,
  Hamming and Jaccard operators [18].
- Indexes: HNSW and IVFFlat; HNSW parameters `m` and `ef_construction`, query-time `hnsw.ef_search`;
  IVFFlat `lists` and `ivfflat.probes` [18].
- Iterative index scans are the default in 1.0, which matters for filtered queries: the index keeps
  producing candidates until enough rows survive the filter [18].
- Requires PostgreSQL 15 or newer for the current release [18].
- Binary quantization and expression indexes are documented; half-precision storage is a separate
  column type, not a query-time cast [18].

**Strengths.** One store, one backup, one transaction boundary; SQL filtering and joins are native;
the team probably already operates PostgreSQL. **Limits.** ANN feature depth and tuning surface are
smaller than a native vector database; index build memory is governed by `maintenance_work_mem`;
very large collections stress a single primary. These are architectural observations, not measured
results.

**Benchmark implications.** Use the same 1M vectors in a `vector(128)` column, build HNSW and
IVFFlat separately, and record `maintenance_work_mem`, `m`, `ef_construction`, `lists`. Filtered
queries must use the same predicate as other systems and the ground truth must be filtered too.

## 3. MongoDB Vector Search

**Position.** A document database with a dedicated vector-search index and the `$vectorSearch`
aggregation stage [27]. It represents the "vector search inside an operational NoSQL store" option.

**Documented capabilities.**

- `$vectorSearch` supports approximate (`ann`) and exact (`enn`) modes, `numCandidates`, `limit`,
  and a `filter` on indexed fields [27].
- The vector index is defined over a field with a fixed dimension; the documented maximum is 8192
  dimensions [27].
- The index is held in memory; the documentation ties index size to available RAM [27].
- Pre-filtering is part of the query stage, so filtering happens before the ANN search rather than
  after it [27].
- A local Atlas deployment is available through the Atlas CLI, which removes the public network from
  the latency path [28].

**Strengths.** Documents and vectors in one place; rich query language; managed Atlas option.
**Limits.** The search engine is a separate component in self-managed deployments; memory-resident
index; licensing/deployment terms differ from the core server. Verify the exact deployment terms
before publishing a cost comparison.

**Benchmark implications.** Prefer the local Atlas deployment [28]; if only cloud Atlas is available,
report it as a separate, network-inclusive series and never put it on the same latency axis as local
systems. Use the same filter fields and selectivity as the other systems.

## 4. Redis vector search

**Position.** An in-memory key-value store with two vector-search surfaces. It represents the
low-latency, operational-cache end of the NoSQL space. The two surfaces must not be conflated: they
have different data models, index families and query commands.

**Documented capabilities (Redis Open Source 8.12.2).**

*Vector sets.* The vector-set data type stores vectors under string keys and answers `VSIM` queries
over an HNSW graph [26]. Commands include `VADD`, `VREM`, `VEMB`, `VCARD` and `VSIM` (introduced in
8.0); filtered search applies JSON-attribute predicates to the candidates [26]. Each element uses
one of three quantization modes: `Q8` (the default, 4× smaller than FP32), `BIN` (32× smaller) or
`NOQUANT` (full precision) [26]. Vector sets do not expose the FLAT or SVS-VAMANA index types, and
sharding is manual: the client partitions keys across instances and merges `VSIM` results [26].

*Redis Search.* The query engine indexes hashes or JSON documents and creates a secondary index
whose vector field can use FLAT, HNSW or SVS-VAMANA [36]. SVS-VAMANA support was added in 8.2, and
HNSW fields gained opt-in SQ8 compression in 8.12 [25], [36]. Redis Search provides KNN and vector
range queries, metadata filters, and `FT.HYBRID` for combining full-text and vector retrieval [36].

Persistence uses the normal Redis mechanisms (RDB/AOF). Both surfaces run in the same server, but
their operational characteristics differ: vector sets are a single key per set, whereas Redis Search
maintains an index over many documents.

**Strengths.** Very low latency when the working set fits in RAM; simple operations; useful when the
application already uses Redis; Redis Search offers a richer index choice and hybrid retrieval.
**Limits.** Memory cost; durability and consistency are not the same as a relational DBMS; the
vector-set data type is younger and narrower than Redis Search, which is in turn younger than the
native vector databases; vector-set sharding is client-side.

**Benchmark implications.** This is an optional, documented system (D-009). If measured, pin 8.12.2
and state which surface is used: a vector-set run (`VSIM`) and a Redis Search run (`FT.SEARCH` over
a FLAT or HNSW index) are different experiments and must not share one results row. Record the
quantization mode and, for Redis Search, whether SQ8 is on. Do not compare an in-memory system's
latency with a disk-backed one without stating the memory footprint.

## 5. Qdrant

**Position.** A native vector database written in Rust, Apache-2.0, with a focus on payload
filtering and a simple single-binary deployment [19], [20].

**Documented capabilities (v1.20.3).**

- Collections of points with dense, sparse and multi-vector representations [20].
- HNSW indexing with `m`, `ef_construct` and query-time `hnsw_ef`; scalar, product and binary
  quantization [20].
- Payload indexes and filter expressions; filter-aware search [20].
- Hybrid retrieval with RRF and DBSF fusion [20].
- Distributed mode with sharding and replication [20].
- A vendor claim of up to 97 % memory reduction with quantization [20] — **E3, must be labelled**.

**Strengths.** Focused ANN engine; filtering is a first-class feature; straightforward Docker
deployment; permissive licence. **Limits.** Not a general transactional store; operational surface
grows in distributed mode; quantization changes recall and must be measured, not assumed.

**Benchmark implications.** Pin the image, disable quantization for the primary comparison, record
`m`, `ef_construct`, `hnsw_ef`, and use the same payload filter as the other systems. Treat the 97 %
figure as a vendor claim, never as our result.

## 6. Milvus

**Position.** A purpose-built, distributed vector data management system, Apache-2.0 [8], [23].

**Documented capabilities (v3.0.7).**

- FLAT, IVF, HNSW, ScaNN and DiskANN index types [24].
- Standalone and distributed deployments; object storage and message queue in the distributed
  architecture [8], [24].
- Scalar filtering with predicate expressions [38].
- Multi-vector hybrid search that fuses ANN searches over several vector fields [37].

**Strengths.** Broad index coverage; designed for large scale; strong separation of storage and
compute. **Limits.** The most operationally heavy option in this set; standalone Docker is feasible
but the distributed architecture is out of scope. Measurement is optional (D-009).

**Benchmark implications.** If measured, use standalone mode with pinned components and state that
distributed behaviour is out of scope. If not measured, document it and say so; do not import vendor
numbers into the results chapter.

## 7. FAISS

**Position.** A library for efficient similarity search and clustering of dense vectors [5], [6].
It is **not** a database: no server, no persistence layer, no metadata filtering, no transactions.

**Documented capabilities (v1.16.1).**

- Index families: `IndexFlat`, `IndexIVFFlat`, `IndexIVFPQ`, `IndexHNSWFlat`, GPU variants [22].
- Training for IVF/PQ; `nprobe` at query time; `efSearch` for HNSW [22].
- Exact search with `IndexFlat` is the natural ground-truth implementation [22].

**Strengths.** Lowest possible overhead in-process; excellent baseline; exact ground truth; MIT
licence. **Limits.** Everything a database provides is the caller's job: persistence, filtering,
updates, concurrency, failure recovery.

**Benchmark implications.** Report FAISS in a separate row labelled "library baseline". Its latency
excludes a network hop and a server process; that is the point, and it must be stated. Exact
`IndexFlat` produces the reference top-100 used for recall.

## 8. What the comparison must not claim

- It must not rank systems by a single latency number at incomparable recall.
- It must not present vendor "up to" figures as measurements.
- It must not treat FAISS as a database with operational features.
- It must not generalise from one CPU node, one dataset and a small parameter grid to production.
- It must not call a cloud round trip "database latency".

These constraints are carried into Chapter 5 (method) and Chapter 7 (threats to validity).
