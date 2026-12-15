#!/usr/bin/env python3
"""Read immutable raw JSONL runs and produce processed tables.

Raw is never modified. If a processed table disagrees with a raw file, the raw
file wins. Missing/failed runs stay visible as failed rows.

Outputs in ``results/processed/``:

- ``runs.csv``        one row per raw run, with its status and summary;
- ``pilot.csv``       one row per pilot run, kept out of the study tables;
- ``pilot-summary.csv`` pilot aggregates with the same CI method;
- ``main.csv``        system x index x k x params aggregates with bootstrap CIs;
- ``scaling.csv``     dataset-size / concurrency aggregates (RQ2);
- ``filters.csv``     filter-sensitivity aggregates (RQ2);
- ``iso-recall.csv``  interpolated p50/p95 latency at recall 0.90 and 0.95;
- ``manifest.json``   input hashes, counts, method, seed and timestamp.

A run is a pilot when its ``dataset`` matches ``--pilot-dataset`` (default
``sift1m-10000``). Pilots are plumbing checks on a subset, not study results, so
they stay in ``runs.csv`` and ``pilot*.csv`` but never enter ``main.csv`` or the
other study tables. The rule is written to the manifest.

The bootstrap resamples queries, not runs: the interval describes uncertainty
over the query sample. Run-to-run spread is reported separately as
``recall_min`` / ``recall_max``. The method and seed are written to the
manifest so a table can be reproduced.

The raw schema is defined by ``benchmark/common.py`` and ``benchmark/run.py``.
Optional header fields used here when present: ``concurrency`` and ``filter``.
The harness must write them for the concurrency and filter tables to have rows;
an absent field is reported as empty, never guessed.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = "process_results.py v3"
CI_LEVEL = 95
ISO_TARGETS = (0.90, 0.95)
DEFAULT_PILOT_DATASETS = ["sift1m-10000"]

RUN_FIELDS = [
    "run_id", "dataset", "n_base", "dim", "metric", "system", "system_version",
    "index", "k", "params", "concurrency", "filter", "repetition", "queries",
    "queries_ok", "failed_queries", "recall_mean", "latency_p50_ms",
    "latency_p95_ms", "latency_p99_ms", "qps", "index_build_s", "ingestion_s",
    "index_size_bytes", "peak_rss_bytes", "status", "reason", "config_hash", "path",
]

MAIN_FIELDS = [
    "dataset", "n_base", "system", "index", "k", "params", "concurrency",
    "filter", "runs", "queries_ok", "recall_mean", "recall_ci95_low",
    "recall_ci95_high", "recall_min", "recall_max", "latency_p50_ms",
    "latency_p95_ms", "latency_p99_ms", "qps_mean", "index_build_s",
    "index_size_bytes", "peak_rss_bytes", "status",
]

PILOT_SUMMARY_FIELDS = [
    "dataset", "n_base", "system", "system_version", "index", "k", "params",
    "repetition", "runs", "queries_ok", "recall_mean", "recall_ci95_low",
    "recall_ci95_high", "latency_p50_ms", "latency_p95_ms", "latency_p99_ms",
    "qps_mean", "index_build_s", "index_size_bytes", "peak_rss_bytes", "status",
]

SCALING_FIELDS = [
    "dataset", "system", "index", "k", "n_base", "concurrency", "runs",
    "queries_ok", "recall_mean", "recall_ci95_low", "recall_ci95_high",
    "latency_p50_ms", "latency_p95_ms", "latency_p99_ms", "qps_mean",
    "index_build_s", "index_size_bytes", "peak_rss_bytes",
]

FILTER_FIELDS = [
    "dataset", "system", "index", "k", "filter", "runs", "queries_ok",
    "recall_mean", "recall_ci95_low", "recall_ci95_high", "latency_p50_ms",
    "latency_p95_ms", "latency_p99_ms", "qps_mean",
]

ISO_FIELDS = [
    "dataset", "n_base", "system", "index", "k", "concurrency", "filter",
    "target_recall", "status", "points", "recall_min", "recall_max",
    "latency_p50_ms", "latency_p95_ms", "params_low", "params_high",
]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def number(value, cast=float):
    """Return ``cast(value)`` or ``None``; raw files may carry null."""
    if value in (None, ""):
        return None
    try:
        return cast(value)
    except (TypeError, ValueError):
        return None


def quantile(values: list[float], q: float) -> float | None:
    """Linear-interpolation percentile (the same convention as numpy)."""
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    position = (len(ordered) - 1) * q / 100.0
    low = math.floor(position)
    high = min(low + 1, len(ordered) - 1)
    fraction = position - low
    return ordered[low] + (ordered[high] - ordered[low]) * fraction


def rounded(value, digits: int = 6):
    return "" if value is None else round(value, digits)


def group_seed(base: int, key: tuple) -> int:
    blob = json.dumps(key, sort_keys=True, separators=(",", ":"), default=str)
    return base + int(hashlib.sha256(blob.encode()).hexdigest()[:8], 16)


def bootstrap_mean_ci(values: list[float], resamples: int, seed: int) -> tuple[float | None, float | None]:
    """Query-level bootstrap 95 % CI for the mean."""
    if not values or resamples <= 0:
        return None, None
    rng = random.Random(seed)
    n = len(values)
    means = []
    for _ in range(resamples):
        sample = rng.choices(values, k=n)
        means.append(sum(sample) / n)
    means.sort()
    return quantile(means, (100 - CI_LEVEL) / 2), quantile(means, 100 - (100 - CI_LEVEL) / 2)


def display_path(path: Path) -> str:
    """Path relative to the repo when possible; raw may live outside during tests."""
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def read_run(path: Path) -> dict:
    header = footer = None
    latencies: list[float] = []
    recalls: list[float] = []
    errors = 0
    query_rows = 0
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(row, dict):
                continue
            kind = row.get("type")
            if kind == "header":
                header = row
            elif kind == "footer":
                footer = row
            elif kind == "query":
                query_rows += 1
                if row.get("error"):
                    errors += 1
                    continue
                latency = number(row.get("latency_ms"))
                if latency is not None:
                    latencies.append(latency)
                recall = number(row.get("recall_at_k"))
                if recall is not None:
                    recalls.append(recall)

    base = {
        "run_id": path.stem,
        "dataset": "",
        "n_base": "",
        "dim": "",
        "metric": "",
        "system": "",
        "system_version": "",
        "index": "",
        "k": "",
        "params": "{}",
        "concurrency": "",
        "filter": "",
        "repetition": "",
        "queries": query_rows,
        "queries_ok": len(latencies),
        "failed_queries": errors,
        "status": "invalid",
        "config_hash": "",
        "path": display_path(path),
    }
    if not header:
        base["reason"] = "missing header"
        return base

    base.update(
        {
            "run_id": header.get("run_id", path.stem),
            "dataset": header.get("dataset", ""),
            "n_base": header.get("n_base", ""),
            "dim": header.get("dim", ""),
            "metric": header.get("metric", ""),
            "system": header.get("system", ""),
            "system_version": header.get("system_version", ""),
            "index": header.get("index", ""),
            "k": header.get("k", ""),
            "params": json.dumps(header.get("params", {}), sort_keys=True, separators=(",", ":")),
            "concurrency": header.get("concurrency", header.get("concurrency_workers", "")),
            "filter": header.get("filter", header.get("filter_selectivity", "")),
            "repetition": header.get("repetition", ""),
            "config_hash": header.get("config_hash", ""),
        }
    )
    if not footer:
        base["status"] = "incomplete"
        base["reason"] = "missing footer"
    elif not latencies:
        base["status"] = "failed"
        base["reason"] = "no successful query"
    else:
        base["status"] = "valid"

    base["recall_mean"] = rounded(statistics.fmean(recalls) if recalls else None)
    base["latency_p50_ms"] = rounded(quantile(latencies, 50), 3)
    base["latency_p95_ms"] = rounded(quantile(latencies, 95), 3)
    base["latency_p99_ms"] = rounded(quantile(latencies, 99), 3)
    if footer:
        qps = number(footer.get("qps"))
        if qps is None and latencies:
            total_s = sum(latencies) / 1000.0
            qps = len(latencies) / total_s if total_s else None
        base["qps"] = rounded(qps, 3)
        base["index_build_s"] = rounded(number(footer.get("index_build_s")), 3)
        base["ingestion_s"] = rounded(number(footer.get("ingestion_s")), 3)
        base["index_size_bytes"] = rounded(number(footer.get("index_size_bytes"), int), 0)
        base["peak_rss_bytes"] = rounded(number(footer.get("peak_rss_bytes"), int), 0)

    base["_recalls"] = recalls
    base["_latencies"] = latencies
    return base


def aggregate(runs: list[dict], key_fields: list[str], resamples: int, seed: int) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for run in runs:
        if run.get("status") != "valid":
            continue
        groups[tuple(run.get(field, "") for field in key_fields)].append(run)

    rows = []
    for key, items in sorted(groups.items(), key=lambda pair: json.dumps(pair[0], default=str)):
        recalls = [value for item in items for value in item["_recalls"]]
        latencies = [value for item in items for value in item["_latencies"]]
        p50 = [float(item["latency_p50_ms"]) for item in items if item["latency_p50_ms"] != ""]
        p95 = [float(item["latency_p95_ms"]) for item in items if item["latency_p95_ms"] != ""]
        p99 = [float(item["latency_p99_ms"]) for item in items if item["latency_p99_ms"] != ""]
        qps = [float(item["qps"]) for item in items if item["qps"] != ""]
        recall_means = [float(item["recall_mean"]) for item in items if item["recall_mean"] != ""]
        low, high = bootstrap_mean_ci(recalls, resamples, group_seed(seed, key))
        row = dict(zip(key_fields, key))
        row.update(
            {
                "runs": len(items),
                "queries_ok": len(latencies),
                "recall_mean": rounded(statistics.fmean(recalls) if recalls else None),
                "recall_ci95_low": rounded(low),
                "recall_ci95_high": rounded(high),
                "recall_min": rounded(min(recall_means) if recall_means else None),
                "recall_max": rounded(max(recall_means) if recall_means else None),
                "latency_p50_ms": rounded(statistics.median(p50) if p50 else quantile(latencies, 50), 3),
                "latency_p95_ms": rounded(statistics.median(p95) if p95 else quantile(latencies, 95), 3),
                "latency_p99_ms": rounded(statistics.median(p99) if p99 else quantile(latencies, 99), 3),
                "qps_mean": rounded(statistics.fmean(qps) if qps else None, 3),
                "index_build_s": rounded(statistics.median([float(item["index_build_s"]) for item in items
                                                            if item["index_build_s"] != ""]), 3),
                "index_size_bytes": max([int(item["index_size_bytes"]) for item in items
                                         if item["index_size_bytes"] not in ("", None)], default=""),
                "peak_rss_bytes": max([int(item["peak_rss_bytes"]) for item in items
                                       if item["peak_rss_bytes"] not in ("", None)], default=""),
                "status": "ok" if recalls else "no_recall",
            }
        )
        rows.append(row)
    return rows


def iso_recall(main_rows: list[dict]) -> list[dict]:
    """Interpolate latency at target recall within each configuration sweep."""
    key_fields = ["dataset", "n_base", "system", "index", "k", "concurrency", "filter"]
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in main_rows:
        recall = number(row.get("recall_mean"))
        if recall is None:
            continue
        groups[tuple(row.get(field, "") for field in key_fields)].append(row)

    rows = []
    for key, items in sorted(groups.items(), key=lambda pair: json.dumps(pair[0], default=str)):
        points = sorted(
            (
                {
                    "params": item["params"],
                    "recall": number(item["recall_mean"]),
                    "p50": number(item["latency_p50_ms"]),
                    "p95": number(item["latency_p95_ms"]),
                }
                for item in items
            ),
            key=lambda point: point["recall"],
        )
        for target in ISO_TARGETS:
            row = dict(zip(key_fields, key))
            row.update(
                {
                    "target_recall": target,
                    "points": len(points),
                    "recall_min": rounded(points[0]["recall"] if points else None),
                    "recall_max": rounded(points[-1]["recall"] if points else None),
                    "latency_p50_ms": "",
                    "latency_p95_ms": "",
                    "params_low": "",
                    "params_high": "",
                }
            )
            if not points:
                row["status"] = "no_data"
            elif points[-1]["recall"] < target:
                row["status"] = "not_reached"
            elif points[0]["recall"] > target:
                row["status"] = "not_bracketed"
            elif len(points) < 2:
                row["status"] = "insufficient_points"
            else:
                low = high = None
                for left, right in zip(points, points[1:]):
                    if left["recall"] <= target <= right["recall"]:
                        low, high = left, right
                        break
                if low is None:
                    row["status"] = "not_bracketed"
                else:
                    span = high["recall"] - low["recall"]
                    weight = 0.0 if span == 0 else (target - low["recall"]) / span
                    row["latency_p50_ms"] = rounded(
                        None if low["p50"] is None or high["p50"] is None
                        else low["p50"] + (high["p50"] - low["p50"]) * weight, 3)
                    row["latency_p95_ms"] = rounded(
                        None if low["p95"] is None or high["p95"] is None
                        else low["p95"] + (high["p95"] - low["p95"]) * weight, 3)
                    row["params_low"] = low["params"]
                    row["params_high"] = high["params"]
                    row["status"] = "interpolated"
            rows.append(row)
    return rows


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Process raw benchmark runs.")
    parser.add_argument("--raw", default=str(ROOT / "results/raw"))
    parser.add_argument("--out", default=str(ROOT / "results/processed"))
    parser.add_argument("--bootstrap", type=int, default=2000,
                        help="resamples for the 95%% CI; 0 disables the interval")
    parser.add_argument("--seed", type=int, default=20261214)
    parser.add_argument(
        "--pilot-dataset",
        action="append",
        default=None,
        help="dataset name treated as a pilot and kept out of the study tables "
             "(repeatable; default: sift1m-10000)",
    )
    args = parser.parse_args()

    raw = Path(args.raw)
    out = Path(args.out)
    files = sorted(raw.glob("*.jsonl"))
    if not files:
        print(f"No raw runs in {raw}. Nothing to process (this is not an error).")
        return 0

    runs = [read_run(path) for path in files]
    pilot_datasets = set(args.pilot_dataset or DEFAULT_PILOT_DATASETS)
    pilot_runs = [run for run in runs if run.get("dataset") in pilot_datasets]
    study_runs = [run for run in runs if run.get("dataset") not in pilot_datasets]
    write_csv(out / "runs.csv", runs, RUN_FIELDS)
    write_csv(out / "pilot.csv", pilot_runs, RUN_FIELDS)

    pilot_rows = aggregate(
        pilot_runs,
        ["dataset", "n_base", "system", "system_version", "index", "k", "params", "repetition"],
        args.bootstrap,
        args.seed,
    )
    main_rows = aggregate(
        study_runs,
        ["dataset", "n_base", "system", "index", "k", "params", "concurrency", "filter"],
        args.bootstrap,
        args.seed,
    )
    scaling_rows = aggregate(
        study_runs,
        ["dataset", "system", "index", "k", "n_base", "concurrency"],
        args.bootstrap,
        args.seed,
    )
    filter_rows = aggregate(
        study_runs, ["dataset", "system", "index", "k", "filter"], args.bootstrap, args.seed
    )
    iso_rows = iso_recall(main_rows)

    write_csv(out / "pilot-summary.csv", pilot_rows, PILOT_SUMMARY_FIELDS)
    write_csv(out / "main.csv", main_rows, MAIN_FIELDS)
    write_csv(out / "scaling.csv", scaling_rows, SCALING_FIELDS)
    write_csv(out / "filters.csv", filter_rows, FILTER_FIELDS)
    write_csv(out / "iso-recall.csv", iso_rows, ISO_FIELDS)

    counts: dict[str, int] = defaultdict(int)
    for run in runs:
        counts[run["status"]] += 1
    manifest = {
        "script": VERSION,
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "raw_files": len(files),
        "valid_runs": counts.get("valid", 0),
        "incomplete_runs": counts.get("incomplete", 0),
        "invalid_runs": counts.get("invalid", 0),
        "failed_runs": counts.get("failed", 0),
        "pilot": {
            "datasets": sorted(pilot_datasets),
            "runs": len(pilot_runs),
            "rule": "a run whose dataset matches --pilot-dataset is plumbing and is excluded from the study tables",
        },
        "bootstrap": {
            "resamples": args.bootstrap,
            "seed": args.seed,
            "ci_level": CI_LEVEL,
            "unit": "queries pooled within the group",
        },
        "iso_recall": {
            "targets": list(ISO_TARGETS),
            "method": "linear interpolation in recall between adjacent configurations",
        },
        "rows": {
            "pilot": len(pilot_runs),
            "pilot_summary": len(pilot_rows),
            "main": len(main_rows),
            "scaling": len(scaling_rows),
            "filters": len(filter_rows),
            "iso_recall": len(iso_rows),
        },
        "inputs": {path.name: digest(path) for path in files},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"Wrote {out / 'runs.csv'} ({len(runs)} runs)")
    print(f"Wrote {out / 'pilot.csv'} ({len(pilot_runs)} pilot runs)")
    print(f"Wrote {out / 'pilot-summary.csv'} ({len(pilot_rows)} pilot aggregates)")
    print(f"Wrote {out / 'main.csv'} ({len(main_rows)} aggregates from {len(study_runs)} study runs)")
    print(f"Wrote {out / 'scaling.csv'} ({len(scaling_rows)} rows)")
    print(f"Wrote {out / 'filters.csv'} ({len(filter_rows)} rows)")
    print(f"Wrote {out / 'iso-recall.csv'} ({len(iso_rows)} rows)")
    print(f"Wrote {out / 'manifest.json'}")
    skipped = len(runs) - counts.get("valid", 0)
    if skipped:
        print(f"WARNING: {skipped} run(s) are incomplete, invalid or failed; see runs.csv")
    if pilot_runs:
        print(f"NOTE: {len(pilot_runs)} pilot run(s) excluded from main/scaling/filters/iso-recall.")
    if not any(run.get("concurrency") not in ("", None) for run in study_runs):
        print("NOTE: no study header carries `concurrency`; every concurrency value is empty.")
    if not any(run.get("filter") not in ("", None) for run in study_runs):
        print("NOTE: no study header carries `filter`; every filter value is empty.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
