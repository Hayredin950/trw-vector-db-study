# Report — structure, ownership and status

Canonical chapter files live in this folder. One chapter, one file. The chapter is the unit of
writing; the 61 components from the supplied section list are tracked below so nothing is lost.

**Status marks:** `scaffold` = headings and evidence plan only · `draft` = prose exists, evidence
incomplete · `review` = complete draft awaiting reviewer · `final` = reviewed and checked.
**A chapter is not `final` until its reviewer signs it and every number resolves.**

## Front matter

| Ref | Component | Owner | Reviewer | File | Status |
|---|---|---|---|---|---|
| FM-01 | Title page | Y | All | `00-front-matter.md` §1 | scaffold |
| FM-02 | Abstract | Y | H | `00-front-matter.md` §2 | scaffold |
| FM-03 | Keywords | Y | H | `00-front-matter.md` §3 | scaffold |
| FM-04 | Table of contents | Y | N | generated | scaffold |
| FM-05 | List of figures and tables | N | Y | generated | scaffold |
| FM-06 | List of abbreviations | H | B | `00-front-matter.md` §6 | scaffold |

## Main body

| Ref | Section | Owner | Reviewer | File | Status |
|---|---|---|---|---|---|
| 1 | Introduction | Y | H | `01-introduction.md` | review |
| 1.1 | Background and motivation | Y | H | `01-introduction.md` | review |
| 1.2 | Problem statement | Y | H | `01-introduction.md` | review |
| 1.3 | Aim, objectives, research questions | Y | H | `01-introduction.md` | review |
| 1.4 | Scope and limitations | Y | H | `01-introduction.md` | review |
| 1.5 | Report organization | Y | H | `01-introduction.md` | review |
| 2 | Background and related work | H | Y | `02-background.md` | draft |
| 2.1 | Semantic search and vector embeddings | H | Y | `02-background.md` | draft |
| 2.2 | The curse of dimensionality | H | Y | `02-background.md` | draft |
| 2.3 | Similarity metrics | H | Y | `02-background.md` | draft |
| 2.4 | Prior studies, benchmarks, research gap | H | Y | `02-background.md` | draft |
| 3 | Overview of database technologies | H | N | `03-database-technologies.md` | final |
| 3.1 | Relational databases and vector extensions | H | N | `03-database-technologies.md` | final |
| 3.2 | NoSQL databases and vector search | H | N | `03-database-technologies.md` | final |
| 3.3 | Native vector databases and ANN libraries | H | N | `03-database-technologies.md` | final |
| 3.4 | Hybrid approaches | H | N | `03-database-technologies.md` | final |
| 3.5 | Architectural and query-model comparison | H | N | `03-database-technologies.md` | final |
| 4 | Indexing and search algorithms | B | H | `04-algorithms.md` | draft |
| 4.1 | Exact search | B | H | `04-algorithms.md` | draft |
| 4.2 | HNSW | B | H | `04-algorithms.md` | draft |
| 4.3 | IVF and product quantization | B | H | `04-algorithms.md` | draft |
| 4.4 | LSH, ScaNN and DiskANN | B | H | `04-algorithms.md` | draft |
| 4.5 | Index support across systems | B | H | `04-algorithms.md` | draft |
| 4.6 | Accuracy–speed–memory trade-offs | B | H | `04-algorithms.md` | draft |
| 4.7 | Filtered and hybrid vector search | B | H | `04-algorithms.md` | draft |
| 5 | Comparative framework and methodology | B | Y | `05-methodology.md` | scaffold |
| 5.1 | Research design and evaluation criteria | B | Y | `05-methodology.md` | scaffold |
| 5.2 | Systems selected and justification | B | Y | `05-methodology.md` | scaffold |
| 5.3 | Datasets and embedding models | B | Y | `05-methodology.md` | scaffold |
| 5.4 | Experimental setup | B | Y | `05-methodology.md` | scaffold |
| 5.5 | Metrics and measurement procedure | B | Y | `05-methodology.md` | scaffold |
| 5.6 | Validity controls and reproducibility | B | Y | `05-methodology.md` | scaffold |
| 6 | Results and analysis | N | B | `06-results.md` | scaffold |
| 6.1 | Latency, throughput and recall | N | B | `06-results.md` | scaffold |
| 6.2 | Scalability | N | B | `06-results.md` | scaffold |
| 6.3 | Resource usage | N | B | `06-results.md` | scaffold |
| 6.4 | Functional and operational comparison | N | B | `06-results.md` | draft |
| 6.5 | Summary table and decision matrix | N | B | `06-results.md` | scaffold |
| 7 | Discussion | N | H | `07-discussion.md` | scaffold |
| 7.1 | Interpretation of findings | N | H | `07-discussion.md` | scaffold |
| 7.2 | Strengths and weaknesses by category | N | H | `07-discussion.md` | scaffold |
| 7.3 | Use-case recommendations | N | H | `07-discussion.md` | scaffold |
| 7.4 | Threats to validity | N | H | `07-discussion.md` | scaffold |
| 8 | Conclusion and future work | Y | N | `08-conclusion.md` | scaffold |
| 8.1 | Summary of contributions | Y | N | `08-conclusion.md` | scaffold |
| 8.2 | Answers to the research questions | Y | N | `08-conclusion.md` | scaffold |
| 8.3 | Future directions | Y | N | `08-conclusion.md` | scaffold |

## Length ledger

The rubric word limit is unconfirmed (Q-001). The working assumption is 6,000–8,000 words excluding
references and appendices, which the draft currently exceeds; the chapters were written for content
first so that trimming is a subtraction, not a rewrite. When Q-001 is answered, trim in this order:

1. Chapter 2 — the dimensionality discussion can lose its worked example.
2. Chapter 3 — Table 1 carries much of §3.1–§3.3; the prose repeats it.
3. Chapter 4 — §4.4 (unmeasured families) and the second half of §4.6.
4. Chapter 5 — §5.1 and §5.6 restate the protocol; keep the tables, compress the prose.

| File | Words now | Status |
|---|---|---|
| `01-introduction.md` | 1,242 | 1,242 (final) |
| `02-background.md` | 1,657 | 1,657 (final) |
| `03-database-technologies.md` | 1,858 | 1,858 (final) |
| `04-algorithms.md` | 2,440 | draft |
| `05-methodology.md` | 2,043 | draft |
| `06-results.md` | 1,511 | scaffold + 6.4 draft |
| `07-discussion.md` | 710 | scaffold |
| `08-conclusion.md` | 330 | scaffold |
| **Total body** | **11,791** | target 6,000–8,000 pending Q-001 |

## Back matter

| Ref | Component | Owner | Reviewer | File | Status |
|---|---|---|---|---|---|
| BM-01 | References | H | All | `../../sources/references.md` | draft |
| BM-02 | Appendix A: configuration and commands | B | Y | `09-appendices.md` §A | scaffold |
| BM-03 | Appendix B: full results and statistics | N | B | `09-appendices.md` §B | scaffold |
| BM-04 | Appendix C: schema and query examples | H | N | `09-appendices.md` §C | scaffold |
| BM-05 | Appendix D: reproducibility package | B | N | `09-appendices.md` §D | scaffold |
| BM-06 | Appendix E: contributions and AI use | Y | All | `09-appendices.md` §E | scaffold |
| BM-07 | Acknowledgments (optional) | Y | All | `09-appendices.md` §F | optional |
| BM-08 | Glossary (optional) | H | B | `../../GLOSSARY.md` | draft |

**Required:** 59; **optional:** 2. If an optional item is omitted, say so once in the front matter and
leave the row `optional`; do not leave a broken cross-reference.

## Review sign-off

A reviewer writes one line per chapter. "Looks fine" is not a sign-off.

| Chapter | Reviewer | Date | Result | Finding |
|---|---|---|---|---|
| 1 | H | 2026-12-15 | pass with one correction applied | §1.4 still called the measured core three systems and treated MongoDB as conditional; D-016 made it measured and Chapters 3, 5 and STATUS already treat it that way. Rewrote the paragraph to four systems with the D-016 reason. No other finding: every claim in §1.1–§1.3 carries a citation, the RQ numbering matches §5.1 and §8.2, and the chapter reports no measured number. Y re-checks §1.4. |
| 2 | Y | 2026-12-14 | pass with findings | Six items below; the two substantive ones are the §2.2 conditional claim and the unmeasured interactive-rate sentence. All six applied by H on 2026-12-14; Y re-checks before `final`. |
| 3 | N | 2026-12-14 | pass with corrections | Corrected two rows. Redis: vector sets are HNSW-based; FLAT, SVS-VAMANA and `FT.HYBRID` belong to Redis Search, now [36]. Milvus: hybrid search and scalar filtering were cited to the index page [24]; they now cite [37] and [38]. Evidence V-036–V-038, C-052–C-055. Other claims match [17]–[35]; Table 1 remains documentation evidence, not measurement. Corrections merged in #10; H marked the chapter `final` 2026-12-14 because no number in it needs a run. |
| 4 | H | | | |
| 5 | Y | | | |
| 6 | B | | | |
| 7 | H | | | |
| 8 | N | | | |
| Front/back matter | All | | | |

## Review notes

### Chapter 2 — Y, 2026-12-14

All 15 cited references resolve; no measured result is claimed; the metric table and the TEXMEX
`recall@R` distinction are correct. Apply before the chapter moves to `final`:

1. **§2.1, tense.** "128 … and 384 … are measured" — no run exists yet. Write "are the dimensions
   this study measures" or "the two measured workloads" so the sentence cannot be read as a result.
2. **§2.1, GIST.** "960 (GIST) is discussed only" promises a discussion that no chapter contains
   yet. Either add GIST to §5.3 or say "960 (GIST) is outside the measured scope".
3. **§2.2, conditional claim.** "correlated or strongly clustered data can retain contrast" is
   narrower than [1] as logged in C-001/C-051. Use the supported wording ("some high-dimensional
   workloads do not show the effect") or add a page-level evidence row for the correlation case.
4. **§2.2, unmeasured claim.** "does not support interactive query rates at this scale on one node"
   is an expectation, not a measurement. Mark it as an expectation or leave the judgement to
   Chapter 6.
5. **Status note.** "numbers … are definitions or quoted dataset facts" — §2.2 also contains
   arithmetic from stated sizes (1.28 × 10^8 and 1.28 × 10^12). Say "definitions, arithmetic from
   stated sizes, or quoted dataset facts".
6. **Evidence map.** C-044 does not yet cover the "server-side memory" clause in §2.4; add it to the
   row or drop the clause. C-002 now records §2.2 as a second use site.

**Resolution (H, 2026-12-14).** 1: now "are the two dimensions this study measures". 2: GIST is
"outside the measured scope". 3: the sentence now follows C-051 ("some high-dimensional workloads
retain enough contrast for indexing to remain meaningful"). 4: the interactive-rate sentence is
labelled an expectation and points to Chapter 6. 5: the status note says "definitions, arithmetic
from stated sizes, or quoted dataset facts". 6: the server-side-memory clause was dropped, so C-044
needs no extension. The chapter awaits Y's re-check before it moves to `final`.

## Final submission record

| Item | Value |
|---|---|
| PDF file name | ⟦TBD — per instructor rule⟧ |
| Submitted at | ⟦TBD⟧ |
| Portal | ⟦TBD⟧ |
| Confirmation | ⟦TBD — link or screenshot path outside the repo⟧ |
| Tag | `v1.0` (after submission) |
| Word count (body) | ⟦TBD⟧ |
