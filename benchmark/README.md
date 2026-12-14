# benchmark/ — one harness, four adapters, immutable runs

The harness owns timing, warm-up, run IDs, recall and the raw log. The adapter owns only one system's
client call. This separation is what makes the comparison fair: the same Python process, the same
query set, the same clock and the same output schema for every system.

## Quick start (FAISS, no server)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r benchmark/requirements.txt
export TRW_DATA_DIR="${TRW_DATA_DIR:-$HOME/trw-data}"
python scripts/download_data.py --dataset sift1m
docker compose -f benchmark/docker-compose.yml up -d qdrant   # optional
python benchmark/run.py --config benchmark/configs/pilot-sift10k-faiss.yaml
python scripts/process_results.py
python scripts/make_figures.py
```

## Databases

```bash
export POSTGRES_PASSWORD="$(python3 -c 'import secrets; print(secrets.token_urlsafe(24))')"
docker compose -f benchmark/docker-compose.yml up -d pgvector qdrant
# The password is local, exported in the shell only. Never commit it.
export PGPASSWORD="$POSTGRES_PASSWORD"
export PGVECTOR_DSN="postgresql://postgres@localhost:5433/postgres"
python benchmark/run.py --config benchmark/configs/sift1m-pgvector-hnsw.yaml
python benchmark/run.py --config benchmark/configs/sift1m-qdrant-hnsw.yaml
```

MongoDB is supported locally (D-016, go, 2026-12-14). The tested image is
`mongodb/mongodb-atlas-local:latest`, digest `sha256:c0308ff0c9db` (MongoDB 9.0.9, ~2.1 GB).
The container advertises its replica-set host as its container hostname (`trw-mongodb:27017`), which
the host cannot resolve, so the URI must use `directConnection=true`. If the host's 27017 is already
used, pick another port:

```bash
export MONGODB_PORT=27018
MONGODB_PORT=27018 docker compose -f benchmark/docker-compose.yml --profile mongo up -d mongodb
export MONGODB_URI="mongodb://127.0.0.1:${MONGODB_PORT}/?directConnection=true"
python benchmark/run.py --config benchmark/configs/sift1m-mongodb.yaml
```

MongoDB 9.0.9 rejects `createSearchIndexes` without `"type": "vectorSearch"` (it reports
`"indexes[0].mappings" is required`); the adapter sets that field. If the image or `$vectorSearch`
is unavailable, the adapter stops with a clear message; record that for D-016 and do not substitute
a cloud number on the local axis.

Adapter checks — neither is a study result:

```bash
python benchmark/test_pgvector_adapter.py          # static: metric, literal, GUC cache, no server
TRW_PGVECTOR_TEST=1 python benchmark/test_pgvector_integration.py   # live: drops trw_items
```

## Config

```yaml
system: pgvector          # faiss | pgvector | qdrant | mongodb
dataset: sift1m           # sift1m | msmarco-50k
index: hnsw               # system-specific
k: 10
metric: l2                # l2 | cosine | ip (must match the dataset)
warmup: 100
measured_queries: 1000
repetitions: 3
seed: 42
params:
  m: 16
  ef_construction: 64
  ef_search: 160
```

The full grid is [`configs/grid.yaml`](configs/grid.yaml). Freeze it on Day 4 (T-025).

## Output

One JSONL file per repetition in `results/raw/`:

- **header** — run ID, versions, dataset, index, params, `k`, host, config hash;
- **query** — one row per query: latency, returned IDs, recall, error;
- **footer** — recall mean, p50/p95/p99, QPS, build/ingest time, index size, peak client RSS.

Raw files are immutable. A failed run stays visible with `status: invalid`; it is never deleted.
`scripts/process_results.py` writes `results/processed/runs.csv`, `main.csv`, `scaling.csv`,
`filters.csv`, `iso-recall.csv` and `manifest.json`.

## What the numbers mean

- **Recall@k** is agreement with exact top-`k`, not semantic relevance.
- **Latency** is client-side, including serialization; FAISS is in-process and labelled as such.
- **QPS** is meaningful only with a stated recall; report iso-recall.
- **RSS** in the footer is the client process, not the database container. Server RSS must be
  measured separately (Docker stats/cgroup) and recorded in `results/README.md`; do not relabel the
  client number.
- **Pilot** runs are labelled pilot and never enter Chapter 6 as study results.

## Adapters

| File | System | Notes |
|---|---|---|
| `adapters/faiss_adapter.py` | FAISS 1.16.1 | Flat, HNSW, IVF/PQ; in-process baseline |
| `adapters/pgvector_adapter.py` | PostgreSQL 19 + pgvector 1.0.0 | HNSW, IVFFlat; SQL; iterative scans |
| `adapters/qdrant_adapter.py` | Qdrant 1.20.3 | HNSW, payload filters, `hnsw_ef` |
| `adapters/mongodb_adapter.py` | MongoDB Vector Search | `$vectorSearch`, ANN, pre-filter |

To add a system: implement `build`, `search`, `close`, `metadata`; add it to `adapters/__init__.py`;
add a config; add a row to `plan/TRACKER.md`. Do not add a system after Day 4 (D-009).

## Rules

1. One harness, one timing point, one schema. No per-system timing scripts.
2. Pin versions; write the version and config hash into the header.
3. Sequential runs; no competing workload; state the page-cache policy.
4. Warm-up outside the measured set; three repetitions.
5. Same vectors, query IDs, metric and `k` across systems.
6. No silent exclusion: a failure is a row, not a deletion.
7. No vendor number in a results table.
