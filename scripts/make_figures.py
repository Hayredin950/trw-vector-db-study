#!/usr/bin/env python3
"""Generate the data figures from processed results.

Only Figures 5-7 are data figures. Figures 1-4 (pipeline, landscape, index
concepts, workflow) and Figure 8 (decision tree) are conceptual diagrams and
are not plotted from ``results/processed``; they belong to the chapters that
define them. This script never invents a point: a figure whose input table is
missing or empty is skipped with a message, and the script still exits 0.

Sources (see ``figures/README.md``):

- ``main.csv``       Fig. 5  recall@k vs p95 latency for the 1M rows, plus the optional 5b;
- ``main.csv``       Fig. 6  median latency and QPS at the 100K subset and 1M, k=10;
- ``main.csv``       Fig. 7  index size, peak RSS and build time for the 1M HNSW rows.

If ``main.csv`` is empty, no figure is produced. A figure without data is worse
than no figure.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET_RECALLS = (0.90, 0.95)
MARKERS = ["o", "s", "^", "D", "v", "P", "X", "*"]


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists() or path.stat().st_size == 0:
        return []
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def number(value: str | None) -> float | None:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def setup_matplotlib():
    try:
        import matplotlib
    except ImportError:
        print("matplotlib is not installed; install benchmark/requirements.txt", file=sys.stderr)
        return None
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.size": 9,
            "axes.labelsize": 9,
            "axes.titlesize": 10,
            "legend.fontsize": 8,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "figure.dpi": 150,
            "savefig.bbox": "tight",
        }
    )
    return plt


def series_key(row: dict[str, str]) -> str:
    return f"{row.get('system', '?')} {row.get('index', '?')} k={row.get('k', '?')}"


def fig_recall_latency(rows: list[dict[str, str]], out: Path, plt) -> bool:
    """Fig. 5: recall@k against p95 latency on SIFT1M, with iso-recall targets."""
    rows = [row for row in rows if row.get("dataset") == "sift1m" and row.get("index") != "flat"]
    points = [
        (number(row.get("latency_p95_ms")), number(row.get("recall_mean")), series_key(row))
        for row in rows
    ]
    points = [point for point in points if point[0] is not None and point[1] is not None]
    if not points:
        return False

    fig, ax = plt.subplots(figsize=(6, 4))
    seen: dict[str, int] = {}
    for p95, recall, label in points:
        index = seen.setdefault(label, len(seen))
        ax.scatter(p95, recall, marker=MARKERS[index % len(MARKERS)], label=label)
    for target in TARGET_RECALLS:
        ax.axhline(target, linestyle="--", linewidth=0.7, color="grey", alpha=0.7)
        ax.annotate(
            f"recall {target:.2f}",
            xy=(0.22, target),
            xycoords=("axes fraction", "data"),
            xytext=(0, 3),
            textcoords="offset points",
            ha="left",
            fontsize=8,
            color="grey",
        )
    ax.set_xlabel("p95 query latency (ms)")
    ax.set_ylabel("Recall@k")
    ax.set_ylim(0, 1.02)
    ax.grid(True, alpha=0.3)
    if ax.get_legend_handles_labels()[0]:
        ax.legend(loc="lower right", frameon=False)
    fig.savefig(out / "fig-05-recall-latency.pdf")
    plt.close(fig)
    return True


def fig_recall_qps(rows: list[dict[str, str]], out: Path, plt) -> bool:
    """Optional Fig. 5b: recall@k against achieved QPS on SIFT1M."""
    from matplotlib.ticker import FuncFormatter, NullFormatter

    rows = [row for row in rows if row.get("dataset") == "sift1m" and row.get("index") != "flat"]
    points = [
        (number(row.get("qps_mean")), number(row.get("recall_mean")), series_key(row))
        for row in rows
    ]
    points = [point for point in points if point[0] is not None and point[0] > 0 and point[1] is not None]
    if not points:
        return False

    fig, ax = plt.subplots(figsize=(6, 4))
    seen: dict[str, int] = {}
    for qps, recall, label in points:
        index = seen.setdefault(label, len(seen))
        ax.scatter(qps, recall, marker=MARKERS[index % len(MARKERS)], label=label)
    for target in TARGET_RECALLS:
        ax.axhline(target, linestyle="--", linewidth=0.7, color="grey", alpha=0.7)
    ax.set_xlabel("Throughput (queries/s)")
    ax.set_ylabel("Recall@k")
    ax.set_xscale("log")
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _pos: f"{value:,.0f}"))
    ax.xaxis.set_minor_formatter(NullFormatter())
    ax.set_ylim(0, 1.02)
    ax.grid(True, alpha=0.3)
    if ax.get_legend_handles_labels()[0]:
        ax.legend(loc="lower left", frameon=False)
    fig.savefig(out / "fig-05b-recall-qps.pdf")
    plt.close(fig)
    return True


def fig_scaling(rows: list[dict[str, str]], out: Path, plt) -> bool:
    """Fig. 6: median latency and QPS at the 100K subset and 1M, k=10."""
    from matplotlib.ticker import FuncFormatter, NullFormatter

    usable = [
        row
        for row in rows
        if row.get("k") == "10"
        and number(row.get("n_base")) in (100000, 1000000)
        and row.get("index") != "flat"
    ]
    sizes = sorted({int(number(row["n_base"])) for row in usable})
    if len(sizes) < 2:
        # One size is a dot, not a scaling comparison.
        return False

    series: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in usable:
        series[row.get("system", "?")].append(row)

    fig, (top, bottom) = plt.subplots(2, 1, figsize=(6, 5.4), sharex=True)
    for index, (label, items) in enumerate(sorted(series.items())):
        items = sorted(items, key=lambda row: number(row["n_base"]) or 0)
        xs = [number(row["n_base"]) for row in items]
        qps = [number(row.get("qps_mean")) for row in items]
        p50 = [number(row.get("latency_p50_ms")) for row in items]
        marker = MARKERS[index % len(MARKERS)]
        if all(value is not None for value in qps):
            top.plot(xs, qps, marker=marker, label=label)
        if all(value is not None for value in p50):
            bottom.plot(xs, p50, marker=marker, label=label)

    top.set_ylabel("Throughput (queries/s)")
    bottom.set_ylabel("Median query latency (ms)")
    bottom.set_xlabel("Base vectors")
    bottom.set_xscale("log")
    bottom.set_xticks(sizes)
    bottom.set_xticklabels([f"{size:,}" for size in sizes])
    bottom.xaxis.set_major_formatter(FuncFormatter(lambda value, _pos: f"{value:,.0f}"))
    bottom.xaxis.set_minor_formatter(NullFormatter())
    top.grid(True, alpha=0.3)
    bottom.grid(True, alpha=0.3)
    if top.get_legend_handles_labels()[0]:
        top.legend(frameon=False)
    fig.savefig(out / "fig-06-scaling.pdf")
    plt.close(fig)
    return True


def fig_resources(rows: list[dict[str, str]], out: Path, plt) -> bool:
    """Fig. 7: index size, peak RSS and build time for the 1M HNSW rows."""
    rows = [row for row in rows if row.get("dataset") == "sift1m" and row.get("index") != "flat"]
    panels = [
        ("index_size_bytes", "Index size (GiB)", 1024 ** 3),
        ("peak_rss_bytes", "Peak client RSS (GiB)", 1024 ** 3),
        ("index_build_s", "Index build time (s)", 1.0),
    ]
    drawn = 0
    fig, axes = plt.subplots(1, 3, figsize=(6.3, 4.5))
    for axis, (field, label, divisor) in zip(axes, panels):
        items = [(row, number(row.get(field))) for row in rows]
        # A client that reports 0 for a size has not measured it; a zero bar would
        # read as "zero bytes", so the row is omitted instead (Qdrant today).
        items = [(row, value) for row, value in items if value is not None and value > 0]
        if not items:
            axis.set_visible(False)
            continue
        positions = range(len(items))
        axis.bar(positions, [value / divisor for _, value in items])  # type: ignore[operator]
        axis.set_ylabel(label)
        axis.set_xticks(list(positions))
        axis.set_xticklabels(
            [f"{row['system']} {row['index']} k={row.get('k', '?')}" for row, _ in items],
            rotation=90,
            ha="center",
            fontsize=8,
        )
        axis.grid(True, axis="y", alpha=0.3)
        drawn += 1
    if not drawn:
        plt.close(fig)
        return False
    fig.tight_layout()
    fig.savefig(out / "fig-07-resources.pdf")
    plt.close(fig)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate figures from processed results.")
    parser.add_argument("--input", default=str(ROOT / "results/processed"))
    parser.add_argument("--output", default=str(ROOT / "figures"))
    args = parser.parse_args()

    source = Path(args.input)
    main_rows = read_csv(source / "main.csv")
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    if not main_rows:
        print("No processed results yet; no figures generated. This is expected before Day 5.")
        return 0

    plt = setup_matplotlib()
    if plt is None:
        return 1

    made = []
    if fig_recall_latency(main_rows, out, plt):
        made.append("Fig. 5")
    if fig_recall_qps(main_rows, out, plt):
        made.append("Fig. 5b")
    if fig_scaling(main_rows, out, plt):
        made.append("Fig. 6")
    if fig_resources(main_rows, out, plt):
        made.append("Fig. 7")
    if not made:
        print("Processed results exist but no figure had usable columns; nothing written.")
        return 0
    print(f"Generated {', '.join(made)} in {out} from {len(main_rows)} processed rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
