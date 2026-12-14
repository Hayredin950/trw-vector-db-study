"""PostgreSQL + pgvector adapter.

Connection string comes from PGVECTOR_DSN. The table `trw_items` is dropped and
recreated for each run, so point the DSN at a dedicated benchmark database.
"""

from __future__ import annotations

import os
import re
import time
from typing import Any

import numpy as np

DEFAULT_DSN = "postgresql://postgres@localhost:5433/postgres"  # set PGPASSWORD in the environment
TABLE = "trw_items"
_MEMORY_RE = re.compile(r"^\d+(?:kB|MB|GB|TB)?$")


def _vector_literal(vector: np.ndarray) -> str:
    return "[" + ",".join(f"{float(x):.7g}" for x in vector) + "]"


class PgvectorAdapter:
    def __init__(self, config: dict[str, Any], dataset: dict[str, Any]):
        self.config = config
        self.dataset = dataset
        self.dim = int(dataset["dim"])
        self.metric = dataset["metric"]
        configured_metric = str(config.get("metric", "")).strip().lower()
        if configured_metric and configured_metric != self.metric:
            raise ValueError(
                f"config metric {configured_metric!r} does not match dataset metric {self.metric!r}"
            )
        self.index_name = str(config.get("index", "hnsw")).lower()
        self.batch_size = int(config.get("batch_size", 1000))
        params = config.get("params", {}) or {}
        self.maintenance_work_mem = str(
            params.get("maintenance_work_mem", config.get("maintenance_work_mem", "1GB"))
        )
        if not _MEMORY_RE.fullmatch(self.maintenance_work_mem):
            raise ValueError(f"invalid maintenance_work_mem {self.maintenance_work_mem!r}")
        self.conn = None
        self.build_seconds = 0.0
        self.ingest_seconds = 0.0
        self.size_bytes = 0
        self._query_settings: tuple[tuple[str, str], ...] | None = None

    def _connect(self):
        try:
            import psycopg  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("psycopg is not installed. `pip install -r benchmark/requirements.txt`") from exc
        dsn = os.environ.get("PGVECTOR_DSN", DEFAULT_DSN)
        conn = psycopg.connect(dsn, autocommit=True)
        return conn

    def _ops(self) -> str:
        return {"l2": "vector_l2_ops", "cosine": "vector_cosine_ops", "ip": "vector_ip_ops"}[self.metric]

    def _operator(self) -> str:
        return {"l2": "<->", "cosine": "<=>", "ip": "<#>"}[self.metric]

    def _set_maintenance_work_mem(self) -> None:
        assert self.conn is not None
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('maintenance_work_mem', %s, false)",
                (self.maintenance_work_mem,),
            )

    def _apply_query_params(self, params: dict[str, Any]) -> None:
        """Set the index's query-time GUC once, outside the timed request.

        The harness calls ``search`` once per query. Issuing ``SET`` on every
        call would add a server round trip to every measured latency, so the
        settings are cached and only re-applied when the values change.
        """
        assert self.conn is not None
        params = params or {}
        if self.index_name == "hnsw":
            settings = (("hnsw.ef_search", str(int(params.get("ef_search", 160)))),)
        elif self.index_name in {"ivfflat", "ivf"}:
            settings = (("ivfflat.probes", str(int(params.get("probes", 8)))),)
        else:
            return
        if settings == self._query_settings:
            return
        with self.conn.cursor() as cur:
            for name, value in settings:
                cur.execute("SELECT set_config(%s, %s, false)", (name, value))
        self._query_settings = settings

    def _prepare(self) -> None:
        assert self.conn is not None
        with self.conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cur.execute(f"DROP TABLE IF EXISTS {TABLE}")
            cur.execute(f"CREATE TABLE {TABLE} (id bigint PRIMARY KEY, embedding vector({self.dim}))")

    def build(self, base: np.ndarray) -> None:
        self.conn = self._connect()
        self._set_maintenance_work_mem()
        self._prepare()
        assert self.conn is not None
        started = time.perf_counter()
        with self.conn.cursor() as cur:
            for start in range(0, len(base), self.batch_size):
                chunk = base[start:start + self.batch_size]
                rows = [(int(start + i), _vector_literal(vector)) for i, vector in enumerate(chunk)]
                cur.executemany(
                    f"INSERT INTO {TABLE} (id, embedding) VALUES (%s, %s::vector)", rows
                )
        self.ingest_seconds = time.perf_counter() - started

        params = self.config.get("params", {}) or {}
        started = time.perf_counter()
        with self.conn.cursor() as cur:
            if self.index_name == "hnsw":
                cur.execute(
                    f"CREATE INDEX {TABLE}_idx ON {TABLE} USING hnsw (embedding {self._ops()}) "
                    f"WITH (m = {int(params.get('m', 16))}, "
                    f"ef_construction = {int(params.get('ef_construction', 64))})"
                )
            elif self.index_name in {"ivfflat", "ivf"}:
                cur.execute(
                    f"CREATE INDEX {TABLE}_idx ON {TABLE} USING ivfflat (embedding {self._ops()}) "
                    f"WITH (lists = {int(params.get('lists', 100))})"
                )
            else:
                raise ValueError(f"unsupported pgvector index {self.index_name!r}")
            cur.execute("ANALYZE " + TABLE)
        self.build_seconds = time.perf_counter() - started
        self._apply_query_params(params)
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_total_relation_size(%s)", (TABLE,))
            self.size_bytes = int(cur.fetchone()[0])

    def search(self, query: np.ndarray, k: int, params: dict[str, Any]) -> list[int]:
        assert self.conn is not None
        self._apply_query_params(params)
        with self.conn.cursor() as cur:
            cur.execute(
                f"SELECT id FROM {TABLE} ORDER BY embedding {self._operator()} %s::vector LIMIT %s",
                (_vector_literal(query), int(k)),
            )
            return [int(row[0]) for row in cur.fetchall()]

    def close(self) -> None:
        if self.conn is not None:
            self.conn.close()
            self.conn = None

    def metadata(self) -> dict[str, Any]:
        version = "unknown"
        pg_version = "unknown"
        maintenance_work_mem = self.maintenance_work_mem
        if self.conn is not None:
            with self.conn.cursor() as cur:
                cur.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'")
                row = cur.fetchone()
                version = row[0] if row else "unknown"
                cur.execute("SHOW server_version")
                pg_version = cur.fetchone()[0]
                cur.execute("SHOW maintenance_work_mem")
                maintenance_work_mem = cur.fetchone()[0]
        return {
            "system_version": f"PostgreSQL {pg_version} / pgvector {version}",
            "index_build_s": round(self.build_seconds, 3),
            "ingestion_s": round(self.ingest_seconds, 3),
            "index_size_bytes": self.size_bytes,
            "maintenance_work_mem": maintenance_work_mem,
            "table": TABLE,
        }
