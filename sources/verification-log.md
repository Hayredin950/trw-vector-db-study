# Verification log

One row per source, per check. A source is "verified" only when the identifier resolves **and** the
cited part was read. Web pages are checked on the access date because they change.

**Checks used:** `DOI` = doi.org resolves to the publisher record; `ARXIV` = arXiv abstract page
resolves; `HTTP` = official page returns 200; `REL` = official release/tag page exists with the
stated version; `API` = machine-readable metadata endpoint returns the stated fields.

| ID | Ref | Source | Check | Result | Date | Note |
|---|---|---|---|---|---|---|
| V-001 | [1] | Beyer et al., ICDT 1999 | DOI | resolves | 2026-12-14 | pp. 217–235 confirmed |
| V-002 | [2] | Indyk & Motwani, STOC 1998 | DOI | resolves | 2026-12-14 | pp. 604–613 confirmed |
| V-003 | [3] | Malkov & Yashunin, TPAMI 2020 | DOI + ARXIV | resolves | 2026-12-14 | 42(4):824–836; arXiv:1603.09320 |
| V-004 | [4] | Jégou et al., TPAMI 2011 | DOI | resolves | 2026-12-14 | 33(1):117–128 |
| V-005 | [5] | Johnson et al., IEEE TBD 2021 | DOI + ARXIV | resolves | 2026-12-14 | 7(3):535–547; arXiv:1702.08734 |
| V-006 | [6] | Douze et al., Faiss library | ARXIV | resolves | 2026-12-14 | arXiv:2401.08281 |
| V-007 | [7] | Guo et al., ScaNN | ARXIV | resolves | 2026-12-14 | arXiv:1908.10396; ICML 2020 |
| V-008 | [8] | Wang et al., Milvus, SIGMOD 2021 | DOI | resolves | 2026-12-14 | pp. 2614–2627 |
| V-009 | [9] | Pan et al., vector DBMS survey | ARXIV | resolves | 2026-12-14 | arXiv:2310.14021 |
| V-010 | [10] | Aumüller et al., ANN-Benchmarks | ARXIV | resolves | 2026-12-14 | arXiv:1807.05614 |
| V-011 | [11] | Reimers & Gurevych, SBERT | DOI | resolves | 2026-12-14 | pp. 3982–3992 |
| V-012 | [12] | Lewis et al., RAG | ARXIV | resolves | 2026-12-14 | arXiv:2005.11401 |
| V-013 | [13] | Radford et al., CLIP | ARXIV | resolves | 2026-12-14 | arXiv:2103.00020 |
| V-014 | [14] | Nguyen et al., MS MARCO | ARXIV | resolves | 2026-12-14 | arXiv:1611.09268 |
| V-015 | [15] | Lowe, SIFT, IJCV 2004 | DOI | resolves | 2026-12-14 | 60(2):91–110 |
| V-016 | [16] | SIFT1M dataset | HTTP | 200 | 2026-12-14 | 1M base, 10K queries, 128-d, 161 MB; ground truth k=100 |
| V-017 | [17] | PostgreSQL 19.0 release notes | HTTP | 200 | 2026-12-14 | 19.0 released 19 Nov 2026; 18.7 and 17.12 current |
| V-018 | [18] | pgvector v1.0.0 | HTTP + REL | 200 | 2026-12-14 | HNSW/IVFFlat; halfvec/binary/sparse; iterative scans default in 1.0; PG 15+ |
| V-019 | [19] | Qdrant v1.20.3 | HTTP + REL | 200 | 2026-12-14 | released 1 Dec 2026; Apache-2.0 |
| V-020 | [20] | Qdrant documentation | HTTP | 200 | 2026-12-14 | dense/sparse/multivector, filtering, quantization, hybrid RRF/DBSF, distributed |
| V-021 | [21] | FAISS v1.16.1 | HTTP + REL | 200 | 2026-12-14 | released 4 Dec 2026; MIT |
| V-022 | [22] | FAISS index wiki | HTTP | 200 | 2026-12-14 | Flat, IVF, PQ, HNSW, GPU families |
| V-023 | [23] | Milvus v3.0.7 | HTTP + REL | 200 | 2026-12-14 | released 30 Nov 2026; Apache-2.0 |
| V-024 | [24] | Milvus index docs | HTTP | 200 | 2026-12-14 | FLAT, IVF, HNSW, ScaNN, DiskANN; standalone/distributed |
| V-025 | [25] | Redis 8.12.2 | HTTP + REL | 200 | 2026-12-14 | released 8 Dec 2026; HNSW SQ8 since 8.12 |
| V-026 | [26] | Redis vector sets | HTTP | 200 | 2026-12-14 | FLAT/HNSW/SVS-VAMANA; KNN/range/filter/hybrid |
| V-027 | [27] | MongoDB Vector Search | HTTP | 200 | 2026-12-14 | redirects to `/docs/vector-search/`; `$vectorSearch`, ANN+ENN, pre-filtering, dims ≤ 8192 |
| V-028 | [28] | Atlas local deployment | HTTP | 200 | 2026-12-14 | local Atlas deployment path for comparable latency |
| V-029 | [29] | DiskANN repository | HTTP | 200 | 2026-12-14 | graph + SSD design; Microsoft Research |
| V-030 | [30] | VectorDBBench | HTTP | 200 | 2026-12-14 | independent benchmark harness, used as prior work |
| V-031 | [31] | all-MiniLM-L6-v2 | HTTP | 200 | 2026-12-14 | model card fetched; 384-d, 22.7M params, Apache-2.0, inputs longer than 256 word pieces truncated by default |
| V-032 | [32] | MS MARCO terms and conditions | HTTP | 200 | 2026-12-14 | non-commercial research only; no licence or IP rights granted; data "as is"; underlying document rights may belong to others; acceptance required before download links appear |
| V-033 | [33] | PostgreSQL licence | HTTP | 200 | 2026-12-14 | PostgreSQL License, "similar to BSD or MIT"; permission to use, copy, modify and distribute |
| V-034 | [34] | MongoDB SSPL | HTTP | 200 | 2026-12-14 | SSPL v1 text, copyright MongoDB Inc.; section 13 covers offering the program as a service |
| V-035 | [35] | Redis licences | HTTP | 200 | 2026-12-14 | Redis Open Source 8+ tri-licensed RSALv2 / SSPLv1 / AGPLv3; 7.4 dual RSALv2/SSPLv1; ≤7.2 BSD-3 |
| V-036 | [36] | Redis Search vector concepts | HTTP | 200 | 2026-12-14 | FLAT, HNSW and SVS-VAMANA indexes (SVS since 8.2); KNN and range queries; filters; SQ8 for HNSW since 8.12; `FT.HYBRID` fusion |
| V-037 | [37] | Milvus multi-vector hybrid search | HTTP | 200 | 2026-12-14 | Dense+sparse, multimodal and multi-vector hybrid search; ANN searches on several vector fields fused with a reranking strategy |
| V-038 | [38] | Milvus scalar filtering rules | HTTP | 200 | 2026-12-14 | Predicate expressions over scalar fields; boolean, comparison, term, JSON and array operators |

## Checks that failed or need care

| Ref | Issue | Handling |
|---|---|---|
| [27] | The old URL `/docs/atlas/atlas-vector-search/` returned **301**, not 200; the canonical page is `/docs/vector-search/`. | Entry updated; do not cite the redirect. |
| [31] | The model-card HTML first returned no response from this network (`000`); the Hugging Face API was used to confirm the metadata. | HTML fetched on 2026-12-14 and the card now confirms the 384-d output, Apache-2.0 licence and 256 word-piece truncation; re-check before submission. |
| [20], [22], [24], [26] | Unversioned documentation pages change without notice. | Facts are tied to the version in the adjacent release note; access date recorded. |

## Rules for adding a row

1. Add the reference entry first, with the next free number.
2. Add a `V-0xx` row **before** citing it in the report. No row, no citation.
3. Record the exact check and the date. "Looks right" is not a check.
4. If a check fails, either fix the entry or delete it. Never leave a broken source in the list.
5. A retracted or superseded source stays in the log with status `superseded`, not silently removed.

## AI-use log

If the instructor requires prompt-level disclosure, record it here. The report's Appendix E carries
the summary table required by the default policy.

| Date | Tool | Use | Human verification |
|---|---|---|---|
| 2026-12-14 | AI coding assistant | repository scaffolding, check scripts, Markdown structure | H read every file; no citation or result was generated by the tool |
