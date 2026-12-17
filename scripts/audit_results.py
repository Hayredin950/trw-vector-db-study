#!/usr/bin/env python3
"""Audit the raw JSONL results against the checks in results/README.md (T-036).

Reads every ``results/raw/*.jsonl`` (non-recursive, so a superseded series kept in a
subdirectory is left alone) and checks:

- the file has a header first and, unless it is a documented incomplete attempt, a footer last;
- the file stem, header ``run_id`` and footer ``run_id`` agree, and no run ID repeats;
- the header carries the pinned version, dataset shape, parameters, seed, config hash
  and start time;
- the footer carries the summary fields and ``queries_ok + failed_queries`` is the
  header's query count;
- the query rows are the expected number, with unique IDs and valid recall/latency;
- the footer recall equals the mean of the query recalls;
- every full run ID cited in the results README run index exists;
- every run ID cited in the report chapters exists either in ``raw/`` or in a superseded
  series under ``raw/``;
- every series with more than one valid run has repetitions r1..rN without a gap.

An incomplete file is only accepted when it is named as incomplete in ``results/README.md``
(run index or deviations); undocumented incomplete files fail the audit.

Exit code 0 if every check passes, 1 otherwise. This script never edits raw files.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

HEADER_REQUIRED = [
    "run_id", "system", "system_version", "dataset", "n_base", "dim", "metric",
    "index", "params", "k", "queries", "warmup", "repetition", "seed",
    "config_hash", "host", "started_utc",
]
FOOTER_REQUIRED = [
    "run_id", "queries_ok", "failed_queries", "recall_at_k_mean", "latency_p50_ms",
    "latency_p95_ms", "latency_p99_ms", "qps", "index_build_s", "index_size_bytes",
    "peak_rss_bytes",
]
RUN_ID_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}T\d{2}-\d{2}_[a-z0-9-]+_[a-z0-9-]+_[a-z0-9-]+_r\d+"
)
CITED_RE = re.compile(
    r"`?(" + RUN_ID_RE.pattern + r")`?"
)
PILOT_DATASET = "sift1m-10000"


def documented_incomplete(readme: Path) -> set[str]:
    """Run IDs that the results README explicitly marks as incomplete."""
    if not readme.exists():
        return set()
    documented: set[str] = set()
    for line in readme.read_text(encoding="utf-8").splitlines():
        if "incomplete" not in line.lower():
            continue
        documented.update(RUN_ID_RE.findall(line))
    return documented


def audit_file(path: Path, documented: set[str] | None = None) -> tuple[dict, dict]:
    """Return (problems, info) for one raw file."""
    documented = documented or set()
    problems: list[str] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return [f"cannot read: {exc}"], {}
    if len(lines) < 2:
        return ["fewer than two lines"], {}
    try:
        header = json.loads(lines[0])
        footer = json.loads(lines[-1])
    except json.JSONDecodeError as exc:
        return [f"invalid JSON: {exc}"], {}
    if header.get("type") != "header":
        problems.append("first line is not a header")
    run_id = header.get("run_id")
    has_footer = footer.get("type") == "footer"
    allowed_incomplete = (not has_footer) and path.stem in documented
    if not has_footer and not allowed_incomplete:
        problems.append("last line is not a footer (incomplete or malformed)")
    if run_id != path.stem:
        problems.append(f"header run_id {run_id!r} != file stem")
    if has_footer and footer.get("run_id") != path.stem:
        problems.append(f"footer run_id {footer.get('run_id')!r} != file stem")
    if not RUN_ID_RE.fullmatch(path.stem):
        problems.append("file stem does not match the run-ID pattern")
    for key in HEADER_REQUIRED:
        if key not in header or header[key] in (None, ""):
            problems.append(f"header missing {key}")
    host = header.get("host")
    if not isinstance(host, dict) or not host:
        problems.append("header host facts missing")
    queries = lines[1:-1] if has_footer else lines[1:]
    expected = int(header.get("queries", len(queries)))
    seen_ids: set = set()
    recalls: list[float] = []
    bad_rows = 0
    for index, line in enumerate(queries, start=2):
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            bad_rows += 1
            continue
        if row.get("type") != "query":
            problems.append(f"line {index}: not a query row")
            continue
        qid = row.get("query_id")
        if qid in seen_ids:
            problems.append(f"duplicate query_id {qid}")
        seen_ids.add(qid)
        recall = row.get("recall_at_k")
        latency = row.get("latency_ms")
        if row.get("error") is None:
            if not isinstance(recall, (int, float)) or not 0.0 <= recall <= 1.0:
                bad_rows += 1
                continue
            if not isinstance(latency, (int, float)) or latency < 0 or math.isnan(latency):
                bad_rows += 1
                continue
            recalls.append(float(recall))
    if bad_rows:
        problems.append(f"{bad_rows} query rows with invalid recall/latency/JSON")
    if has_footer:
        for key in FOOTER_REQUIRED:
            if key not in footer:
                problems.append(f"footer missing {key}")
        ok = footer.get("queries_ok")
        failed = footer.get("failed_queries")
        if isinstance(ok, int) and isinstance(failed, int) and ok + failed != expected:
            problems.append(
                f"queries_ok + failed_queries = {ok + failed}, header queries = {expected}"
            )
        if len(queries) != expected:
            problems.append(f"{len(queries)} query rows, header says {expected}")
        footer_recall = footer.get("recall_at_k_mean")
        if recalls and isinstance(footer_recall, (int, float)):
            mean = sum(recalls) / len(recalls)
            if abs(mean - footer_recall) > 1e-4:
                problems.append(
                    f"footer recall {footer_recall} != mean of rows {mean:.6f}"
                )
    if problems:
        status = "incomplete" if allowed_incomplete else "invalid"
    elif allowed_incomplete:
        status = "incomplete"
    else:
        status = "valid"
    info = {
        "run_id": path.stem,
        "system": header.get("system"),
        "dataset": header.get("dataset"),
        "index": header.get("index"),
        "k": header.get("k"),
        "repetition": header.get("repetition"),
        "params": header.get("params"),
        "rows": len(queries),
        "status": status,
        "documented_incomplete": allowed_incomplete,
        "problems": problems,
    }
    return problems, info


def check_readme_run_ids(readme: Path) -> tuple[list[str], int]:
    problems: list[str] = []
    if not readme.exists():
        return [f"missing {readme}"], 0
    text = readme.read_text(encoding="utf-8")
    start = text.find("## Run index")
    end = text.find("## Missing runs")
    if start == -1 or end == -1:
        return ["could not find the Run index section"], 0
    section = text[start:end]
    checked = 0
    for token in re.findall(r"`([^`]+)`", section):
        if re.fullmatch(RUN_ID_RE.pattern, token):
            checked += 1
        elif ".." in token or "…" in token:
            problems.append(
                f"run index shorthand {token!r} is ambiguous; list each run ID exactly"
            )
        # Other backticked tokens (paths, field names) are not run IDs.
    return problems, checked


def check_run_ids_exist(readme_files: dict[str, set[str]], ids: set[str], label: str) -> tuple[list[str], int]:
    problems = [f"{label} cites {run_id} but no raw or superseded file exists" for run_id in sorted(ids) if run_id not in readme_files["all"]]
    return problems, len(ids)


def collect_report_ids(docs_dir: Path) -> set[str]:
    ids: set[str] = set()
    if not docs_dir.exists():
        return ids
    for path in sorted(docs_dir.glob("[0-9][0-9]-*.md")):
        ids.update(CITED_RE.findall(path.read_text(encoding="utf-8")))
    return ids


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit raw JSONL benchmark results (T-036).")
    parser.add_argument("--raw", default=str(ROOT / "results/raw"))
    parser.add_argument("--readme", default=str(ROOT / "results/README.md"))
    parser.add_argument("--report-docs", default=str(ROOT / "docs/report"))
    args = parser.parse_args()
    raw = Path(args.raw)
    readme = Path(args.readme)
    files = sorted(p for p in raw.glob("*.jsonl") if p.is_file())
    if not files:
        print(f"no raw files in {raw}")
        return 1
    documented = documented_incomplete(readme)
    failures: list[str] = []
    seen_runs: dict[str, str] = {}
    valid = incomplete = 0
    infos: list[dict] = []
    print(f"{'run id':<52} {'rows':>5}  status")
    for path in files:
        problems, info = audit_file(path, documented)
        if info.get("run_id") in seen_runs:
            problems.append(f"duplicate run id with {seen_runs[info['run_id']]}")
        seen_runs[info.get("run_id", path.stem)] = path.name
        if info.get("status") == "valid" and not problems:
            valid += 1
            status = "valid"
        elif info.get("status") == "incomplete" and not problems:
            incomplete += 1
            status = "incomplete (documented)"
        else:
            incomplete += 1
            status = "invalid"
            failures.extend(f"{path.name}: {problem}" for problem in problems)
        infos.append(info)
        print(f"{info.get('run_id', path.stem):<52} {info.get('rows', 0):>5}  {status}")

    # Series repetition coverage: a series with more than one valid run must have r1..rN with no gap.
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for info in infos:
        if not info:
            continue
        dataset = info.get("dataset")
        if dataset == PILOT_DATASET:
            continue
        key = (
            info.get("system"), info.get("dataset"), info.get("index"), info.get("k"),
            json.dumps(info.get("params"), sort_keys=True),
        )
        groups[key].append(info)
    print("\nseries coverage (pilots excluded):")
    for key, members in sorted(groups.items(), key=lambda item: str(item[0])):
        reps = sorted(m.get("repetition") for m in members if m.get("status") == "valid")
        inc = sum(1 for m in members if m.get("status") == "incomplete")
        system, dataset, index, k, _ = key
        print(
            f"  {system} {dataset} {index} k={k}: valid reps={reps}"
            + (f", incomplete={inc}" if inc else "")
        )
        if len(reps) > 1 and reps != list(range(1, len(reps) + 1)):
            failures.append(f"series {system} {dataset} {index} k={k} has repetition gap: {reps}")
        if len(reps) == 2:
            failures.append(f"series {system} {dataset} {index} k={k} has only 2 valid repetitions")

    readme_problems, checked = check_readme_run_ids(readme)
    failures.extend(readme_problems)
    all_ids = {
        p.stem
        for p in raw.rglob("*.jsonl")
        if p.is_file()
    }
    existing = {
        "all": all_ids,
        "raw": {p.stem for p in files},
    }
    run_index_section = ""
    if readme.exists():
        text = readme.read_text(encoding="utf-8")
        start = text.find("## Run index")
        end = text.find("## Missing runs")
        if start != -1 and end != -1:
            run_index_section = text[start:end]
    index_ids = set(re.findall(RUN_ID_RE.pattern, run_index_section))
    index_problems, _ = check_run_ids_exist(existing, index_ids, "run index")
    failures.extend(index_problems)

    report_ids = collect_report_ids(Path(args.report_docs))
    report_problems, report_checked = check_run_ids_exist(existing, report_ids, "report")
    failures.extend(report_problems)

    print(
        f"\nfiles={len(files)} valid={valid} incomplete={incomplete}; "
        f"README run-index tokens checked={checked}; report run IDs checked={report_checked}; "
        f"problems={len(failures)}"
    )
    for failure in failures:
        print(f"  FAIL {failure}")
    if failures:
        return 1
    print("AUDIT PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
