# 6. Results and analysis

> **Status:** scaffold except §6.4, which is a first draft (T-026, H) awaiting review. Owner: Nahom.
> Reviewer: Bemnet. **No measured result exists yet.** Every measurement number below is a placeholder
> with its run ID task. Do not type a plausible number; write `⟦TBD — T-0xx⟧` until the run exists.
> Results come from `results/processed/`, never from memory or a screenshot.

## 6.0 Reporting conventions

- One row per system × index × dataset × `k`; state `n` queries and repetitions.
- Latency in milliseconds, p50/p95/p99; throughput in QPS at a stated recall.
- Recall as a mean over queries with a 95 % bootstrap interval.
- Every table caption names the run IDs; every figure has a source script.
- "Not measured" is a valid entry. It is not zero and it is not a guess.

## 6.1 Query performance: latency, throughput and recall

**Table 7.** Main performance results on SIFT1M.

| System | Index | `k` | Recall@k [95 % CI] | p50 ms | p95 ms | p99 ms | QPS | Runs |
|---|---|---|---|---|---|---|---|---|
| pgvector | HNSW | 10 | ⟦TBD — T-029⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |
| Qdrant | HNSW | 10 | ⟦TBD — T-030⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |
| FAISS | HNSW | 10 | ⟦TBD — T-031⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |
| MongoDB | vector | 10 | ⟦TBD — T-032⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |
| FAISS | Flat (exact) | 100 | 1.000 by definition | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | ⟦TBD⟧ | |

Report iso-recall latency at recall ≥ 0.90 and ≥ 0.95. If a system never reaches a target, write
"not reached (max recall = …)" — do not interpolate a fiction.

**Fig. 5.** Recall@10 vs p95 latency. **Fig. 5b** (optional): recall vs QPS. Mark the Pareto frontier.

## 6.2 Scalability

Subsets 100K → 500K → 1M; `k` = 10 vs 100; concurrency 1 vs 8; filter selectivity 1/10/50 %.
Report the trend, the saturation point and the runs behind each point. If a subset was not run, say
so.

**Table 8a.** Scaling. **Table 8b.** `k` and concurrency. **Fig. 6.** QPS/latency vs concurrency.

## 6.3 Resource usage

Build time, index size, peak RSS, ingestion throughput, update/delete cost. Normalize per million
vectors where meaningful. Label vendor memory claims (E3) separately from measured RSS (E4).

**Table 8c.** Resources. **Fig. 7.** Memory, index size and build time.

## 6.4 Functional and operational comparison

The latency tables answer how fast each system retrieves neighbours. They do not answer what happens
when a collection must be filtered, corrected, backed up or secured. Table 9 records the documented
operational surface of the six systems, because a system that is fast on an append-only copy may
still be unusable for a workload that needs transactions or per-row deletes.

**Table 9.** Functional and operational comparison. Documented capability as of 14 December 2026 for
PostgreSQL 19.0 + pgvector 1.0.0, MongoDB Vector Search, Redis Open Source 8.12.2, Qdrant 1.20.3,
Milvus 3.0.7 and FAISS 1.16.1. This is documentation evidence, not measurement.

| Capability | PostgreSQL + pgvector | MongoDB | Redis | Qdrant | Milvus | FAISS |
|---|---|---|---|---|---|---|
| Metadata filtering | Yes — SQL `WHERE`; iterative index scans are the 1.0 default [18] | Yes — pre-filter inside `$vectorSearch` [27] | Yes — vector-set attribute filters [26]; Redis Search filters [36] | Yes — payload filters [20] | Yes — scalar predicate expressions [38] | No — filtering is application-side [6], [22] |
| Hybrid / sparse | Partial — `sparsevec` is supported; dense/sparse fusion is written in SQL [18] | Partial — `$rankFusion` combines pipelines (8.0+) [71] | Yes — `FT.HYBRID` in Redis Search [36] | Yes — sparse vectors; RRF and DBSF fusion [20] | Yes — multi-vector hybrid search [37] | No — no built-in hybrid retrieval [6] |
| ACID transactions | Yes — SQL transactions; Serializable isolation [39] | Yes — multi-document ACID transactions [44] | Partial — `MULTI`/`EXEC` runs an isolated batch; no rollback [70] | No — point-level operations; no general ACID transaction API documented [57] | No — entity-level operations; no general transaction API documented [62], [66], [67] | No — the library has no transaction layer [6], [22] |
| Consistency | Yes — four isolation levels up to Serializable [39] | Yes — ACID transactions under the configured read/write concerns [44] | Partial — asynchronous replication; acknowledged writes can be lost on failover [53] | Partial — shards are replicated with a configurable factor [59] | Yes — Strong, Bounded, Session and Eventually [62] | No — single-process in-memory index; no consistency model [6] |
| Replication / sharding | Partial — streaming replication to standby servers [41]; no built-in sharding in [41] | Yes — replica sets [45] and sharding [46] | Yes — master-replica replication [53]; Redis Cluster [56] | Yes — distributed deployment with sharding and replication factor [59] | Yes — standalone and distributed deployments [24] | No — sharding is caller-managed [6], [22] |
| Updates / deletes | Yes — SQL `UPDATE` and `DELETE` [72] | Yes — `updateOne`, `updateMany`, `replaceOne` [50]; delete methods [51] | Yes — vector-set `VADD`/`VREM` [26]; Redis Search document indexes [36] | Yes — point upsert, vector/payload update and delete [57] | Yes — upsert [66] and delete [67] | Partial — index rebuild or serialisation by the caller [69]; no record API [6] |
| Backup / restore | Yes — SQL dump, file-system backup and PITR [40] | Yes — `mongodump` and `mongorestore` [47] | Yes — RDB snapshots and AOF [52] | Yes — collection/node snapshots [58] | Yes — Milvus Backup CLI and HTTP API [65] | Partial — index files via `write_index`/`read_index` [69]; no backup service |
| Observability | Yes — cumulative statistics and `pg_stat_*` views [42] | Yes — `serverStatus`, `mongostat`, `mongotop`, logs [48] | Yes — `INFO` statistics [55] | Yes — metrics endpoint, slow-request log, Prometheus/Grafana [60] | Yes — Prometheus and Grafana monitoring services [64] | No — no server telemetry [6] |
| Security | Yes — database roles and privileges [43] | Yes — SCRAM, x.509, enterprise Kerberos/LDAP; authorization [49] | Yes — protected mode, authentication, TLS [54] | Yes — API keys (scoped, read-only), TLS, audit logging [61] | Yes — authentication [68] and RBAC [63] | No — process and library security are the caller's [6] |
| Deployment | Yes — server plus extensions; pgvector is one [17], [18] | Yes — local Atlas [28], replica sets [45], sharded clusters [46] | Yes — standalone or Redis Cluster [56]; persistence [52] | Yes — single binary or Docker [20]; distributed mode [59] | Yes — standalone or distributed [24] | Yes — in-process library, no server [6], [22] |
| Licence | PostgreSQL Licence [33]; pgvector under PostgreSQL-style terms [18] | SSPL for the Community server [34]; Atlas is a managed service [28] | RSALv2, SSPLv1 or AGPLv3 since Redis 8 [35] | Apache-2.0 [19] | Apache-2.0 [23] | MIT [21] |
| Ecosystem | Extensions such as pgvector [18]; PostgreSQL 19 server [17] | MongoDB tools for backup and monitoring, plus Atlas [28], [47], [48] | Vector sets and Redis Search in one server [26], [36] | REST, gRPC and client APIs [20] | SDK/REST, hybrid search and scalar filters [24], [37], [38] | Python and C++ APIs, GPU variants [22]; index I/O [69] |

**Table notes.** A `Yes` cell means the documented version provides the capability; `Partial` means it
is provided with the qualification in the cell; `No` means the reviewed documentation does not
describe it for that version, not that the capability is impossible. Two consequences of the table
matter for interpretation. First, the two NoSQL systems differ more from each other than their shared
label suggests: MongoDB documents ACID transactions, replication and sharding, while Redis documents
asynchronous replication and no transaction rollback. Second, the ANN library wins no row outside
deployment simplicity, because persistence, filtering, transactions and telemetry are the caller's
responsibility. The table therefore supports no overall ranking; it identifies which capabilities
must be paid for when a system is chosen, and Chapter 7 connects that cost to the workload.

## 6.5 Summary comparison and decision matrix

**Table 10.** Priorities (scale, latency at iso-recall, filtering, transactions, operational
simplicity, cost, ecosystem) → recommended category/option, with the evidence that supports it.
Explicitly state that no system wins on every criterion.

The matrix is guidance, not a universal ranking. Every recommendation must trace to a row in Tables
7–9 or to a cited documented capability.

## Writing notes

- Write the narrative around the figures: what pattern, how large, under what condition.
- Do not explain **why** here; that is Chapter 7.
- Report failures and exclusions in the text, not only in an appendix.
- Check every number twice: text → table → `results/processed/` → raw run file.
