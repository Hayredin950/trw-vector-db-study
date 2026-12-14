"""Live integration test for the pgvector adapter (not a study result).

Requires a running PostgreSQL + pgvector instance. Nothing is committed to
``results/raw/``: this test only proves that DDL, ingestion, index build,
query GUCs and the distance operators work end to end.

    TRW_PGVECTOR_TEST=1 PGVECTOR_DSN=postgresql://postgres@localhost:5433/postgres \
        python benchmark/test_pgvector_integration.py

Without ``TRW_PGVECTOR_TEST=1`` the test prints SKIP and exits 0, so CI does not
need a database. The adapter drops and recreates its own table; point the DSN at
a dedicated benchmark database.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "adapters"))

from pgvector_adapter import PgvectorAdapter  # noqa: E402

DIM = 64
N_BASE = 2000
N_QUERY = 100
K = 10


def exact_topk(base: np.ndarray, queries: np.ndarray, k: int, metric: str) -> np.ndarray:
    truth = []
    for query in queries:
        if metric == "l2":
            distance = ((base - query) ** 2).sum(axis=1)
        else:
            denom = np.linalg.norm(base, axis=1) * np.linalg.norm(query) + 1e-12
            distance = -(base @ query) / denom
        truth.append(np.argsort(distance)[:k])
    return np.asarray(truth)


def recall_at_k(got: list[list[int]], truth: np.ndarray) -> float:
    hits = 0
    for row, expected in zip(got, truth):
        hits += len(set(int(x) for x in row) & set(int(x) for x in expected))
    return hits / (len(truth) * truth.shape[1])


def run_index(config: dict, base: np.ndarray, queries: np.ndarray, metric: str) -> float:
    adapter = PgvectorAdapter(config, {"dim": DIM, "metric": metric})
    adapter.build(base)
    metadata = adapter.metadata()
    assert metadata["system_version"].startswith("PostgreSQL"), metadata
    assert "pgvector" in metadata["system_version"], metadata
    assert metadata["index_size_bytes"] > 0, metadata
    assert metadata["ingestion_s"] > 0 and metadata["index_build_s"] >= 0, metadata

    got = [adapter.search(query, K, config["params"]) for query in queries]
    for row in got:
        assert len(row) == K, row
        assert len(set(row)) == K, f"duplicate ids in {row}"
        assert all(0 <= int(x) < N_BASE for x in row), row

    truth = exact_topk(base, queries, K, metric)
    recall = recall_at_k(got, truth)
    print(
        f"{config['index']:8s} {metric:6s} {metadata['system_version']} | "
        f"build {metadata['index_build_s']:.3f}s ingest {metadata['ingestion_s']:.3f}s "
        f"size {metadata['index_size_bytes']} B | recall@{K} {recall:.3f}"
    )
    adapter.close()
    return recall


def main() -> int:
    if os.environ.get("TRW_PGVECTOR_TEST") != "1":
        print("SKIP live pgvector test: set TRW_PGVECTOR_TEST=1 with a reachable PGVECTOR_DSN")
        return 0

    rng = np.random.default_rng(42)
    base = rng.normal(size=(N_BASE, DIM)).astype(np.float32)
    queries = rng.normal(size=(N_QUERY, DIM)).astype(np.float32)

    hnsw = {
        "index": "hnsw",
        "metric": "l2",
        "batch_size": 500,
        "params": {
            "m": 16,
            "ef_construction": 64,
            "ef_search": 200,
            "maintenance_work_mem": "256MB",
        },
    }
    ivfflat = {
        "index": "ivfflat",
        "metric": "l2",
        "batch_size": 500,
        "params": {"lists": 10, "probes": 10, "maintenance_work_mem": "256MB"},
    }
    cosine = {
        "index": "hnsw",
        "metric": "cosine",
        "batch_size": 500,
        "params": {"m": 16, "ef_construction": 64, "ef_search": 200},
    }

    hnsw_recall = run_index(hnsw, base, queries, "l2")
    assert hnsw_recall >= 0.90, f"HNSW recall too low: {hnsw_recall:.3f}"

    # probes == lists scans every list, so this must match brute force.
    ivf_recall = run_index(ivfflat, base, queries, "l2")
    assert ivf_recall >= 0.99, f"IVFFlat recall too low with probes == lists: {ivf_recall:.3f}"

    cosine_recall = run_index(cosine, base, queries, "cosine")
    assert cosine_recall >= 0.90, f"cosine recall too low: {cosine_recall:.3f}"

    print(f"PASS live pgvector adapter: HNSW {hnsw_recall:.3f}, IVFFlat {ivf_recall:.3f}, cosine {cosine_recall:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
