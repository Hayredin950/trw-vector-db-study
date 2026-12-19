# 3. Overview of database technologies

> **Status:** draft for review (T-012). Owner: Hayredin. Reviewer: Nahom. Every capability statement
> is documentation evidence (E2) for the version named; nothing in this chapter is a performance
> measurement, and no system is ranked here. Measurements begin in Chapter 6.

## 3.1 Relational databases and vector extensions

A relational database management system stores typed rows in tables, is queried with SQL, and offers
transactions with the atomicity, consistency, isolation and durability properties that operational
applications rely on. Its indexes are auxiliary structures — typically B-trees — that the query planner
chooses between. The vector-extension pattern keeps that entire model and adds one new column type and
one new index family, so embeddings live in the same store, transaction and backup as the rest of the
data. Surveys of vector data management treat this as one of the main architectural positions, distinct
from purpose-built vector databases [9].

PostgreSQL 19.0, released on 19 November 2026 [17], takes this route through pgvector 1.0.0 [18]. The
extension provides four vector column types — `vector`, `halfvec`, `bit` and `sparsevec` — with
distance operators for L2, inner product, cosine, L1, Hamming and Jaccard, and two ANN index families:
HNSW and IVFFlat [18]. HNSW is governed by `m` and `ef_construction` at build time and
`hnsw.ef_search` at query time; IVFFlat by `lists` and `ivfflat.probes` [18]. Version 1.0 makes
iterative index scans the default behaviour, which matters for filtered queries: the index keeps
producing candidates until enough rows survive the predicate, instead of returning a short, filtered
result set [18]. The current release requires PostgreSQL 15 or newer [18]. The extension is open
source, distributed under the PostgreSQL Licence [18], [33].

**Strengths.** One store, one backup, one transaction boundary; SQL filtering and joins are native; a
team that already operates PostgreSQL gains vector search without a second system. **Limits.** The ANN
tuning surface is narrower than in a purpose-built vector database, index build memory is governed by
server settings, and a very large collection stresses a single primary. These are architectural
observations from the documentation, not measured results; Chapter 6 tests the consequences.

## 3.2 NoSQL databases and vector search

"NoSQL" is not a single data model. It covers document stores, key-value and in-memory stores,
wide-column stores and graph databases, and the systems differ in consistency, durability and query
language. Not every NoSQL product supports vectors, so the relevant statement is narrower: some
operational NoSQL systems now expose vector search, and two of them represent the position in this
study.

**MongoDB** is a document store whose `$vectorSearch` aggregation stage performs approximate (`ann`) or
exact (`enn`) vector search over an indexed field, with a `filter` applied before the search rather
than after it [27]. The index is defined over a fixed dimension with a documented maximum of 8192
[27], and it is held in memory, so index size is bounded by available RAM [27]. A local Atlas
deployment, created through the Atlas CLI, keeps the vector-search engine on the same machine and
removes the public network from the latency path, which is what makes a latency comparison with the
other systems defensible [28]. MongoDB publishes the Server Side Public License for its community
server, whose service clause is the reason its deployment terms are read separately from the other
systems [34].

**Redis** is an in-memory key-value store with two vector-search surfaces that must not be
conflated. The vector-set data type answers `VSIM` queries over an HNSW graph, supports JSON-attribute
filters and offers Q8, BIN or no quantization [26]; it has been available since Redis 8.0. Redis
Search, the query engine in Redis Open Source, indexes hashes or JSON documents and supports FLAT,
HNSW and SVS-VAMANA vector indexes, KNN and range queries, metadata filters and `FT.HYBRID` fusion
[36]. SVS-VAMANA was added in 8.2 and opt-in SQ8 compression for HNSW fields in 8.12 [25], [36]. The
licence position is precise and worth stating: Redis Open Source 8 and later is tri-licensed under
RSALv2, SSPLv1 or AGPLv3, while versions 7.2 and earlier were BSD-3-Clause [35]. A deployment that
relies on the AGPLv3 option and one that relies on RSALv2 have the same query behaviour but different
obligations.

**Strengths.** One operational store for documents or keys plus vectors; low latency when the working
set fits in memory; a query model the application may already use. **Limits.** Consistency and
durability guarantees differ by product and configuration; vector features are younger than the
relational core; and an in-memory index makes memory the binding resource.

## 3.3 Native vector databases and ANN libraries

Native vector databases are built around the vector workload: a collection holds points, each point
carries a vector and a payload, and the system owns indexing, filtering, persistence and, in
distributed deployments, sharding and replication. Qdrant 1.20.3 stores dense, sparse and multi-vector
representations, indexes with HNSW and offers scalar, product and binary quantization, filters on
payload, and fuses hybrid results with reciprocal rank fusion (RRF) or distribution-based score fusion
(DBSF) [19], [20]. Its documented 97 % memory reduction with quantization is a vendor claim (E3) and is
not used as a result in this report [20]. Milvus 3.0.7 supports FLAT, IVF, HNSW, ScaNN and DiskANN
indexes, scalar filtering and hybrid search, and can run standalone or distributed [23], [24], [37],
[38]. Its published design separates storage, indexing and query execution so that each layer scales
independently, which is the architectural difference from an in-process library [8]. Both are
Apache-2.0.

**FAISS is not a database.** It is an in-process library for similarity search and clustering: it
provides index objects and search routines, not a server, persistence layer, metadata filtering or
transactions [5], [6]. Its index families include `IndexFlat`, `IndexIVFFlat`, `IndexIVFPQ` and
`IndexHNSWFlat`, with GPU variants for several of them [22]. Keeping it in the comparison is
deliberate: exact `IndexFlat` search produces the reference ground truth against which every ANN
result is scored, and HNSW/IVF runs give a latency floor that excludes a network hop and a server
process. Reporting FAISS as if it were a database with operational features would be a category error.

**Strengths.** A focused ANN engine, first-class filtering in the native systems, and a clear scaling
path in distributed mode. **Limits.** They are not general transactional stores for the rest of an
application's data; they add a system to operate and secure; and feature depth varies by product.

## 3.4 Hybrid approaches

"Hybrid" has two distinct meanings in this literature and the report keeps them apart.

**Hybrid storage** means that vectors live inside the operational database — PostgreSQL with pgvector,
MongoDB, Redis — instead of in a separate vector service. Its advantage is one system to operate and
one consistency boundary; the cost is that ANN feature depth and index tuning may be behind a
purpose-built engine. The alternative, a dedicated vector database beside the operational store,
requires a second write path: every insert, update and delete must reach both systems, and a failure
between the two writes leaves them inconsistent. That dual-write problem is an architectural argument,
not a measured result, and it is the main reason a team may accept a slower index in exchange for one
store.

**Hybrid retrieval** means combining dense-vector search with lexical or sparse retrieval and fusing
the ranked lists, typically with RRF or DBSF [20]. It addresses a real weakness of dense embeddings:
exact terms, names and numbers may be poorly represented in a semantic vector, while a lexical method
retrieves them precisely. Hybrid retrieval is evaluated in this report as a documented capability; §6
separates functional support from measured latency, and no fusion quality claim is made without a
run.

## 3.5 Architectural and query-model comparison

Table 1 summarises the documented position of each system. The cells answer "does the documented
version support this", not "is it good at it". A `partial` cell means the capability exists with a
qualification given in the notes below the table.

**Table 1.** Architectural and query-model comparison. Documented capabilities as of 14 December 2026
for PostgreSQL 19.0 + pgvector 1.0.0, MongoDB Vector Search, Redis Open Source 8.12.2, Qdrant 1.20.3,
Milvus 3.0.7 and FAISS 1.16.1.

| Dimension | PostgreSQL + pgvector | MongoDB | Redis | Qdrant | Milvus | FAISS |
|---|---|---|---|---|---|---|
| Category | relational + extension | document store | key-value / in-memory | native vector DB | native vector DB | ANN library |
| Data model | rows, `vector` column | documents (BSON) | keys / vector sets | points + payload | collections + entities | in-memory indexes |
| Query interface | SQL | aggregation stage | commands / client | REST, gRPC, client | SDK / REST | Python, C++ |
| Vector representations | dense, half, bit, sparse | dense, fixed dimension | dense | dense, sparse, multi-vector | dense, sparse | dense |
| Index families | HNSW, IVFFlat | vector index (ANN) | vector sets: HNSW; Redis Search: FLAT, HNSW, SVS-VAMANA | HNSW + quantization | FLAT, IVF, HNSW, ScaNN, DiskANN | Flat, IVF, PQ, HNSW, GPU |
| Metadata filtering | SQL `WHERE`, iterative scan | pre-filter | vector-set attributes; Redis Search filters | payload filter | scalar filter | no (application-side) |
| Hybrid retrieval | partial: sparse type; fusion application-side | partial: lexical search is a separate feature | yes: `FT.HYBRID` (Redis Search) | yes: RRF, DBSF | yes: hybrid search | no |
| Transactions | full SQL transactions | partial: document-level | partial: command-level | no general transactions | no general transactions | none |
| Persistence | yes | yes | yes (AOF/RDB) | yes | yes | caller's responsibility |
| Scaling | vertical, read replicas | replica sets, sharding | cluster | distributed mode | standalone, distributed | single process, caller shards |
| Licence | PostgreSQL Licence | SSPL (community server) | RSALv2 / SSPLv1 / AGPLv3 | Apache-2.0 | Apache-2.0 | MIT |

**Table notes.** PostgreSQL and pgvector capabilities and the PostgreSQL Licence [17], [18], [33];
MongoDB stages, dimension limit, in-memory index, local deployment and SSPL [27], [28], [34]; Redis
vector-set graph, quantization and filters [26], Redis Search index types, filters and `FT.HYBRID`
[36], SQ8 and tri-licence [25], [35]; Qdrant representations,
indexing, filtering, fusion and licence [19], [20]; Milvus index types, deployment and licence [23],
[24], hybrid fusion [37] and scalar filters [38]; FAISS index families, absence of database features
and MIT licence [5], [6], [21], [22].
Transaction and scaling cells describe documented architecture; where a product does not document a
property, the cell says `partial` or `no` rather than implying a measured absence of the capability.
No latency, throughput or memory figure appears in this table.

Three conclusions follow for the rest of the report, and none of them is a performance claim. First,
the systems differ in category, so a fair comparison must state which category each result belongs to.
Second, the operational features — transactions, filtering, persistence — differ as much as the index
families, which is why Chapter 7 treats functional fit separately from latency. Third, every
capability in Table 1 is version-specific; the versions above are pinned in the benchmark
configuration, and a result obtained on a different version is a different result. Fig. 2 places the
four categories on an axis from database features to in-process operation and marks which systems
were measured and which were documented only.

![Fig. 2](../../figures/fig-02-technology-landscape.pdf)

**Fig. 2.** Technology landscape of the four categories compared in this report, from database
extensions on the left to an in-process ANN library on the right. Systems in parentheses were
documented only; PostgreSQL 19.0 + pgvector 1.0.0, MongoDB 9.0.9, Qdrant 1.20.3 and FAISS 1.16.1 were
measured. Conceptual diagram.
