# Front matter

> **Status:** scaffold. Owner: Yohannes. Reviewer: Hayredin. Write the abstract **last**, after
> Chapter 6 is frozen. Every number in it must appear in Chapter 6.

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
| Word count (body) | ⟦TBD⟧ |

Follow the instructor's template for order, fonts and margins. If the template omits the page number
on the title page, omit it.

## 2. Abstract

Target 200–230 words (range 150–250). Structure: problem → gap → method → systems and data → two or
three measured findings with numbers → conclusion. No citations. No abbreviation that is not defined.

> ⟦TBD — write after Chapter 6. Do not draft a finding before the run exists.⟧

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
