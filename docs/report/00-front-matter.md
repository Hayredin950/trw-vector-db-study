# Front matter

> **Status:** complete draft for review. Owner: Yohannes. Reviewer: Hayredin. The abstract is
> written from the reported CI series (D-021) and every number in it appears in Chapter 6.

## 1. Title page

**Vector Databases vs. Traditional Relational and NoSQL Databases: A Comparative Study for
High-Dimensional Semantic Search**

| Field | Value |
|---|---|
| Course | Technical Report Writing in Computer Science |
| Course code | ⟦TBD — Q-002⟧ |
| Group | Yohannes Berhanu · Hayredin Mohammed · Bemnet Tesfaye · Nahom Solomon |
| Student IDs | UGR/9440/16 · UGR/2361/16 · UGR/3266/16 · UGR/3155/16 |
| Instructor | Mr. Samuel (confirm for this course) |
| Department / institution | Addis Ababa University — Department of Computer Science |
| Submission date | 20 December 2026 |
| Word count (body) | 19,822 (Chapters 1–8; excludes front matter, references and appendices) |

Follow the instructor's template for order, fonts and margins. If the template omits the page number
on the title page, omit it.

## 2. Abstract

Target 200–230 words (range 150–250). Structure: problem → gap → method → systems and data → two or
three measured findings with numbers → conclusion. No citations. No abbreviation that is not defined.

Choosing a data store for high-dimensional semantic search means comparing relational, NoSQL, native
vector and in-process approximate nearest-neighbour (ANN) approaches, yet existing claims rest on
different hardware, datasets and parameter settings. This report benchmarks four representative
systems — PostgreSQL 19.0 with pgvector 1.0.0, MongoDB 9.0.9 Vector Search on local Atlas, Qdrant
1.20.3 and FAISS 1.16.1 — on the same one million 128-dimensional Scale-Invariant Feature Transform
(SIFT) descriptors (SIFT1M), exact Euclidean (L2) ground truth, one shared parameter point and 1,000 measured queries after 100 warm-up,
with three repetitions for k=10 and k=100 returned neighbours on one GitHub-hosted runner. A
documented functional comparison adds Redis and Milvus, while a 100,000-vector subset and an exact
FAISS scan bound the scale and accuracy axes.

At k=10 the median query latency was 0.330 ms for FAISS, 2.722 ms for Qdrant, 8.552 ms for MongoDB
and 18.068 ms for pgvector, at recalls between 0.9837 and 0.9934. Raising k to 100 cost 0.72 to 4.14
recall percentage points and increased median latency up to 2.52-fold, while index builds ranged
from 50 s to 557 s. No system dominates: the choice trades raw latency against filtering,
transactions, persistence and operational surface. These findings offer conditional guidance rather
than a universal ranking for deploying vector search.

## 3. Keywords

`vector databases` · `semantic search` · `approximate nearest neighbour` · `embeddings` ·
`relational databases` · `NoSQL` · `benchmarking`

Five to seven terms, alphabetical or by importance; match the instructor's template.

## 4. Table of contents

Generate from heading styles after the final edit. Check that every chapter and subsection appears
and that page numbers match the PDF.

## 5. List of figures and tables

Generate from captions after the final edit. Captions must stand alone:

- **Fig. 5.** Recall@k against p95 query latency, one point per measured system and `k` on SIFT1M
  (1M × 128-d, three repetitions of 1,000 queries). Higher and further left is better.
- **Table 7.** Main results on SIFT1M at the shared parameter point: recall@k is the mean over 3,000
  measured queries (three repetitions of 1,000), with a 95 % query-level bootstrap interval; latency
  is client-side p50/p95/p99 in milliseconds.

## 6. List of abbreviations

ACID · ANN · API · AOF · BERT · BM25 · BSON · CLIP · CLI · CPU · FAISS · GPU · HNSW · HTTP · IVF · JSON ·
LDAP · LSH · MRR · nDCG · NoSQL · PITR · PQ · QPS · RAG · RAM · RBAC · RPC · RQ · RRF · RSS · SATA ·
ScaNN · SCRAM · SDK · SIFT · SQL · SSD · TLS

Define each at first use in the body as well. Do not list an abbreviation that never appears.

## 7. Acknowledgments (optional)

Only if the instructor's template includes it and there is something true to say (instructor, lab
staff, compute or data provider). Otherwise omit and mark BM-07 optional in the report README.
