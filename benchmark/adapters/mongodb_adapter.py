"""MongoDB Vector Search adapter (local Atlas or self-managed `mongot`).

The adapter expects a MongoDB deployment that exposes `$vectorSearch` and
`createSearchIndexes`. It fails with a clear message if the deployment does
not support them; that failure is the D-016 go/no-go evidence.
"""

from __future__ import annotations

import os
import time
from typing import Any

import numpy as np

DEFAULT_URI = "mongodb://localhost:27017"
DB_NAME = "trw"
COLLECTION = "items"
INDEX_NAME = "vector_index"


class MongoAdapter:
    def __init__(self, config: dict[str, Any], dataset: dict[str, Any]):
        self.config = config
        self.dataset = dataset
        self.dim = int(dataset["dim"])
        self.metric = dataset["metric"]
        self.batch_size = int(config.get("batch_size", 1000))
        self.client = None
        self.db = None
        self.collection = None
        self.build_seconds = 0.0
        self.ingest_seconds = 0.0
        self.size_bytes = 0

    def _similarity(self) -> str:
        return {"l2": "euclidean", "cosine": "cosine", "ip": "dotProduct"}[self.metric]

    def build(self, base: np.ndarray) -> None:
        try:
            from pymongo import MongoClient  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("pymongo is not installed. See benchmark/requirements.txt") from exc

        uri = os.environ.get("MONGODB_URI", DEFAULT_URI)
        self.client = MongoClient(uri, serverSelectionTimeoutMS=10_000)
        self.db = self.client[DB_NAME]
        self.collection = self.db[COLLECTION]
        self.collection.drop()
        started = time.perf_counter()
        for start in range(0, len(base), self.batch_size):
            chunk = base[start:start + self.batch_size]
            docs = [
                {"_id": int(start + i), "embedding": vector.tolist()}
                for i, vector in enumerate(chunk)
            ]
            self.collection.insert_many(docs, ordered=False)
        self.ingest_seconds = time.perf_counter() - started

        started = time.perf_counter()
        try:
            self.db.command(
                {
                    "createSearchIndexes": COLLECTION,
                    "indexes": [
                        {
                            "name": INDEX_NAME,
                            "type": "vectorSearch",
                            "definition": {
                                "fields": [
                                    {
                                        "type": "vector",
                                        "path": "embedding",
                                        "numDimensions": self.dim,
                                        "similarity": self._similarity(),
                                    }
                                ]
                            },
                        }
                    ],
                }
            )
        except Exception as exc:
            raise SystemExit(
                "This MongoDB deployment does not expose createSearchIndexes/$vectorSearch. "
                "Record the failure for D-016; do not fake a MongoDB result. "
                f"Underlying error: {exc}"
            ) from exc
        self._wait_for_index(int(self.config.get("index_timeout_s", 600)))
        self.build_seconds = time.perf_counter() - started
        self._measure_size()

    def _wait_for_index(self, timeout_s: int = 600) -> None:
        assert self.db is not None
        deadline = time.time() + timeout_s
        while time.time() < deadline:
            try:
                status = list(self.db[COLLECTION].list_search_indexes(INDEX_NAME))
            except Exception:
                status = []
            if status and all(item.get("queryable") for item in status):
                return
            time.sleep(2)
        raise TimeoutError(f"vector index {INDEX_NAME} did not become queryable in {timeout_s}s")

    def _measure_size(self) -> None:
        assert self.db is not None
        try:
            stats = self.db.command("collStats", COLLECTION)
            self.size_bytes = int(stats.get("storageSize", 0))
        except Exception:
            self.size_bytes = 0

    def search(self, query: np.ndarray, k: int, params: dict[str, Any]) -> list[int]:
        assert self.collection is not None
        pipeline = [
            {
                "$vectorSearch": {
                    "index": INDEX_NAME,
                    "path": "embedding",
                    "queryVector": query.tolist(),
                    "numCandidates": int(params.get("numCandidates", 200)),
                    "limit": int(k),
                }
            },
            {"$project": {"_id": 1}},
        ]
        return [int(doc["_id"]) for doc in self.collection.aggregate(pipeline)]

    def close(self) -> None:
        if self.client is not None:
            self.client.close()
            self.client = None

    def metadata(self) -> dict[str, Any]:
        version = "unknown"
        if self.client is not None:
            try:
                version = self.client.server_info().get("version", "unknown")
            except Exception:
                pass
        return {
            "system_version": f"MongoDB {version}",
            "index_build_s": round(self.build_seconds, 3),
            "ingestion_s": round(self.ingest_seconds, 3),
            "index_size_bytes": self.size_bytes,
            "collection": COLLECTION,
        }
