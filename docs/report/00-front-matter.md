# Front matter

> **Status:** complete draft for review (T-040). Owner: Yohannes. Reviewer: Hayredin. The abstract is
> written from the reported CI series (D-021) and every number in it appears in Chapter 6. Y confirmed
> the front matter on 2026-12-19 and removed the drafting notes from the assembled export; the course
> code remains the one genuine placeholder (Q-002).

## 1. Title page

**Vector Databases vs. Traditional Relational and NoSQL Databases: A Comparative Study for
High-Dimensional Semantic Search**

| Field | Value |
|---|---|
| Course | Technical Report Writing in Computer Science |
| Course code | ⟦TBD⟧ |
| Group | Yohannes Berhanu · Hayredin Mohammed · Bemnet Tesfaye · Nahom Solomon |
| Student IDs | UGR/9440/16 · UGR/2361/16 · UGR/3266/16 · UGR/3155/16 |
| Instructor | Mr. Samuel |
| Department / institution | Addis Ababa University — Department of Computer Science |
| Submission date | 20 December 2026 |
| Word count (body) | 20,507 (Chapters 1–8 of the assembled draft; excludes front matter, references and appendices) |

## 2. Abstract

Choosing a data store for high-dimensional semantic search means comparing relational, NoSQL, native
vector and in-process approximate nearest-neighbour (ANN) approaches, yet existing claims rest on
different hardware, datasets and parameter settings. This report benchmarks four representative
systems — PostgreSQL 19.0 with pgvector 1.0.0, MongoDB 9.0.9 Vector Search on local Atlas, Qdrant
1.20.3 and FAISS 1.16.1 — on the same one million 128-dimensional Scale-Invariant Feature Transform
(SIFT) descriptors (SIFT1M), exact Euclidean (L2) ground truth, one shared parameter point and 1,000
measured queries after 100 untimed warm-up calls, with three repetitions for k=10 and k=100 returned
neighbours on one GitHub-hosted runner. A documented functional comparison adds Redis and Milvus,
while a 100,000-vector subset and an exact FAISS scan bound the scale and accuracy axes.

At k=10 the median query latency was 0.330 ms for FAISS, 2.722 ms for Qdrant, 8.552 ms for MongoDB
and 18.068 ms for pgvector, at recalls between 0.9837 and 0.9934. Raising k to 100 cost 0.72 to 4.14
recall percentage points and increased median latency up to 2.52-fold, while index builds ranged
from 50 s to 557 s. No system dominates: the choice trades raw latency against filtering,
transactions, persistence and operational surface. These findings offer conditional guidance rather
than a universal ranking for deploying vector search.

## 3. Keywords

`vector databases` · `semantic search` · `approximate nearest neighbour` · `embeddings` ·
`relational databases` · `NoSQL` · `benchmarking`

## 6. List of abbreviations

ACID · ANN · API · AOF · BERT · BM25 · BSON · CLIP · CLI · CPU · FAISS · GPU · HNSW · HTTP · IVF · JSON ·
LDAP · LSH · MRR · nDCG · NoSQL · PITR · PQ · QPS · RAG · RAM · RBAC · RPC · RQ · RRF · RSS · SATA ·
ScaNN · SCRAM · SDK · SIFT · SQL · SSD · TLS
