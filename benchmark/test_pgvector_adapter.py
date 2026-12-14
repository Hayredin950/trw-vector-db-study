"""Static checks for the pgvector adapter. No PostgreSQL server is required.

Run with: python benchmark/test_pgvector_adapter.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "adapters"))

from pgvector_adapter import PgvectorAdapter, _vector_literal  # noqa: E402


class FakeCursor:
    def __init__(self, log: list[tuple[str, tuple | None]]):
        self.log = log

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql: str, params: tuple | None = None) -> None:
        self.log.append((sql, params))

    def fetchone(self):
        return ("19.0",)


class FakeConn:
    def __init__(self):
        self.log: list[tuple[str, tuple | None]] = []

    def cursor(self):
        return FakeCursor(self.log)


def main() -> int:
    dataset = {"dim": 128, "metric": "l2"}
    adapter = PgvectorAdapter(
        {
            "index": "hnsw",
            "metric": "l2",
            "params": {"ef_search": 160, "maintenance_work_mem": "1GB"},
        },
        dataset,
    )
    assert adapter._ops() == "vector_l2_ops"
    assert adapter._operator() == "<->"
    assert _vector_literal(np.array([1.5, -2.0], dtype=np.float32)) == "[1.5,-2]"

    adapter.conn = FakeConn()
    adapter._set_maintenance_work_mem()
    assert adapter.conn.log[-1][1] == ("1GB",)

    adapter._apply_query_params({"ef_search": 160})
    assert len(adapter.conn.log) == 2, adapter.conn.log
    adapter._apply_query_params({"ef_search": 160})
    assert len(adapter.conn.log) == 2, "unchanged settings must not be re-applied"
    adapter._apply_query_params({"ef_search": 320})
    assert len(adapter.conn.log) == 3, "changed settings must be re-applied"

    ivf = PgvectorAdapter({"index": "ivfflat", "params": {"probes": 8}}, dataset)
    ivf.conn = FakeConn()
    ivf._apply_query_params({"probes": 8})
    ivf._apply_query_params({"probes": 8})
    assert len(ivf.conn.log) == 1

    for bad in ({"metric": "cosine"}, {"params": {"maintenance_work_mem": "1 GB"}}):
        try:
            PgvectorAdapter(bad, dataset)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {bad!r}")

    print("PASS static pgvector adapter checks: metric, literal, GUC cache, memory validation")
    return 0


if __name__ == "__main__":
    sys.exit(main())
