#!/usr/bin/env python3
"""Generate the conceptual diagrams (Figures 1–4 and 8).

These diagrams are schematics, not plotted measurements: they illustrate the
semantic-search pipeline, the system landscape, the three index families
discussed in Chapter 4, the benchmark workflow and the decision guidance in
§7.3. They contain no data points and are deterministic, so re-running the
script reproduces the same PDFs.

The data figures (5, 5b, 6, 7) are produced separately by
``scripts/make_figures.py`` from ``results/processed/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"

BOX_FILL = "#f2f2f2"
ACCENT_FILL = "#d9e2f3"
EDGE = "#333333"
MUTED = "#555555"


def setup_matplotlib():
    try:
        import matplotlib
    except ImportError:
        print("matplotlib is not installed; install benchmark/requirements.txt", file=sys.stderr)
        return None
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 9,
            "axes.labelsize": 9,
            "axes.titlesize": 10,
            "figure.dpi": 150,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.08,
        }
    )
    return plt, FancyBboxPatch, FancyArrowPatch


def box(ax, x, y, w, h, text, patch_cls, fill=BOX_FILL, fontsize=8.2, weight="normal"):
    rect = patch_cls(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.0,rounding_size=0.015",
        linewidth=0.9, edgecolor=EDGE, facecolor=fill,
    )
    ax.add_patch(rect)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize, weight=weight, linespacing=1.3)
    return rect


def arrow(ax, start, end, arrow_cls, *, style="-|>", color=EDGE, lw=1.0, linestyle="-", rad=0.0, label=None, label_xy=None):
    arr = arrow_cls(
        start, end,
        arrowstyle=style, mutation_scale=10, linewidth=lw, color=color,
        linestyle=linestyle, shrinkA=0, shrinkB=0,
        connectionstyle=f"arc3,rad={rad}",
    )
    ax.add_patch(arr)
    if label:
        lx, ly = label_xy if label_xy else ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        ax.text(lx, ly, label, fontsize=8.0, color=color, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none"))
    return arr


def canvas(plt, w, h, ylim=(-0.02, 1.02)):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 1)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def fig_pipeline(plt, patch_cls, arrow_cls, out: Path):
    fig, ax = canvas(plt, 6.6, 2.9)
    ax.text(0.02, 0.95, "Offline: build the index", fontsize=8.5, weight="bold", color=MUTED)
    offline = [
        (0.13, "Source\ncollection"),
        (0.38, "Clean and\nsegment"),
        (0.63, "Embedding\nmodel"),
        (0.87, "Vector index"),
    ]
    for x, label in offline:
        box(ax, x, 0.73, 0.19, 0.18, label, patch_cls)
    for (x1, _), (x2, _) in zip(offline, offline[1:]):
        arrow(ax, (x1 + 0.095, 0.73), (x2 - 0.095, 0.73), arrow_cls)

    ax.text(0.02, 0.46, "Online: answer a query", fontsize=8.5, weight="bold", color=MUTED)
    online = [
        (0.13, "Query"),
        (0.38, "Same embedding\nmodel"),
        (0.63, "ANN search\n(metric, k)"),
        (0.87, "Top-k results\n+ rerank"),
    ]
    for x, label in online:
        fill = ACCENT_FILL if "ANN search" in label else BOX_FILL
        fs = 8.0 if "rerank" in label else 8.2
        box(ax, x, 0.22, 0.19, 0.18, label, patch_cls, fill=fill, fontsize=fs)
    for (x1, _), (x2, _) in zip(online, online[1:]):
        arrow(ax, (x1 + 0.095, 0.22), (x2 - 0.095, 0.22), arrow_cls)

    # the index feeds the search; the embedding model is shared by both paths
    arrow(ax, (0.87, 0.62), (0.66, 0.32), arrow_cls, rad=-0.12)
    ax.text(0.87, 0.55, "index lookup", fontsize=8.0, color=MUTED, ha="center")
    arrow(ax, (0.63, 0.62), (0.41, 0.32), arrow_cls, linestyle=(0, (4, 3)), color=MUTED, rad=0.10)
    ax.text(0.49, 0.49, "same weights", fontsize=8.0, color=MUTED, ha="center")
    fig.savefig(out / "fig-01-semantic-search-pipeline.pdf")
    plt.close(fig)


def fig_landscape(plt, patch_cls, arrow_cls, out: Path):
    fig, ax = canvas(plt, 6.6, 3.3)
    categories = [
        (0.125, "Relational +\nextension", "PostgreSQL 19.0\n+ pgvector 1.0.0\nmeasured"),
        (0.375, "NoSQL +\nvector search", "MongoDB 9.0.9\nmeasured\n(Redis 8.12.2)"),
        (0.625, "Native vector\ndatabase", "Qdrant 1.20.3\nmeasured\n(Milvus 3.0.7)"),
        (0.875, "ANN library\n(in-process)", "FAISS 1.16.1\nmeasured"),
    ]
    for x, title, systems in categories:
        box(ax, x, 0.68, 0.205, 0.15, title, patch_cls, fill=ACCENT_FILL, fontsize=8.6, weight="bold")
        box(ax, x, 0.40, 0.205, 0.21, systems, patch_cls, fontsize=8.0)
        arrow(ax, (x, 0.60), (x, 0.51), arrow_cls, lw=0.8)

    arrow(ax, (0.05, 0.15), (0.95, 0.15), arrow_cls, style="<|-|>", lw=1.0)
    ax.text(0.50, 0.215, "operational surface decreases", fontsize=8.0, ha="center", color=MUTED)
    ax.text(0.03, 0.07, "database features, transactions", fontsize=8.0, ha="left", color=MUTED)
    ax.text(0.97, 0.07, "in-process, no server", fontsize=8.0, ha="right", color=MUTED)
    ax.text(0.02, 0.95,
            "Four categories compared in this report (parentheses: documented only, not measured)",
            fontsize=8.0, color=MUTED)
    fig.savefig(out / "fig-02-technology-landscape.pdf")
    plt.close(fig)


def fig_index_concepts(plt, patch_cls, arrow_cls, out: Path):
    fig, axes = plt.subplots(1, 3, figsize=(6.3, 2.9), gridspec_kw={"width_ratios": [1.0, 1.0, 1.25]})
    for ax in axes:
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")

    # (a) HNSW hierarchy
    ax = axes[0]
    ax.set_title("(a) HNSW: layered graph", fontsize=9)
    layers = [
        (0.80, [(0.22, 0.80), (0.52, 0.82), (0.78, 0.78)]),
        (0.54, [(0.16, 0.54), (0.40, 0.58), (0.63, 0.52), (0.86, 0.56)]),
        (0.26, [(0.10, 0.25), (0.29, 0.30), (0.50, 0.22), (0.70, 0.29), (0.89, 0.24)]),
    ]
    for li, (y, pts) in enumerate(layers):
        for i in range(len(pts) - 1):
            ax.plot([pts[i][0], pts[i + 1][0]], [pts[i][1], pts[i + 1][1]], color=EDGE, lw=0.8, zorder=1)
        for (x, yy) in pts:
            ax.scatter([x], [yy], s=18, color=EDGE, zorder=2)
        if li < len(layers) - 1:
            arrow(ax, (pts[0][0], pts[0][1] - 0.035), (layers[li + 1][1][0][0], layers[li + 1][1][0][1] + 0.04),
                  arrow_cls, lw=0.9)
    ax.scatter([0.22], [0.80], s=45, facecolors="none", edgecolors="black", linewidths=1.0, zorder=3)
    ax.text(0.22, 0.91, "entry point", fontsize=8.0, ha="center")
    ax.text(0.5, 0.04, "M links/node; efSearch at query", fontsize=8.0, ha="center", color=MUTED)

    # (b) IVF
    ax = axes[1]
    ax.set_title("(b) IVF: coarse lists", fontsize=9)
    centroids = [(0.30, 0.68), (0.72, 0.66), (0.50, 0.26)]
    clusters = [
        [(0.20, 0.75), (0.36, 0.78), (0.26, 0.58), (0.40, 0.62)],
        [(0.62, 0.75), (0.78, 0.78), (0.68, 0.56), (0.84, 0.60)],
        [(0.42, 0.18), (0.58, 0.16), (0.50, 0.34), (0.64, 0.28)],
    ]
    for (cx, cy), pts in zip(centroids, clusters):
        for (px, py) in pts:
            ax.scatter([px], [py], s=12, color=MUTED, zorder=1)
        ax.scatter([cx], [cy], marker="*", s=80, color=EDGE, zorder=2)
    ax.scatter([0.86], [0.44], marker="X", s=45, color="black", zorder=3)
    ax.text(0.86, 0.53, "query", fontsize=8.0, ha="center")
    arrow(ax, (0.84, 0.44), (0.74, 0.62), arrow_cls, lw=0.8)
    ax.text(0.5, 0.04, "nprobe nearest lists are scanned", fontsize=8.0, ha="center", color=MUTED)

    # (c) PQ
    ax = axes[2]
    ax.set_title("(c) PQ: sub-vector codes", fontsize=9)
    ax.text(0.5, 0.86, "vector x (d dims)", fontsize=8.0, ha="center")
    for i in range(4):
        x0 = 0.04 + i * 0.24
        ax.add_patch(patch_cls((x0, 0.67), 0.18, 0.10, boxstyle="round,pad=0.0,rounding_size=0.01",
                               linewidth=0.8, edgecolor=EDGE, facecolor=BOX_FILL))
        ax.text(x0 + 0.09, 0.72, f"x{i+1}", fontsize=8.0, ha="center", va="center")
        arrow(ax, (x0 + 0.09, 0.665), (x0 + 0.09, 0.545), arrow_cls, lw=0.8)
        ax.text(x0 + 0.09, 0.50, f"book{i+1}", fontsize=8.0, ha="center", va="center", color=MUTED)
        arrow(ax, (x0 + 0.09, 0.455), (x0 + 0.09, 0.365), arrow_cls, lw=0.8)
        ax.add_patch(patch_cls((x0, 0.25), 0.18, 0.10, boxstyle="round,pad=0.0,rounding_size=0.01",
                               linewidth=0.8, edgecolor=EDGE, facecolor=ACCENT_FILL))
        ax.text(x0 + 0.09, 0.30, f"id{i+1}", fontsize=8.0, ha="center", va="center")
    ax.text(0.5, 0.04, "four codebooks; one id per sub-vector", fontsize=8.0, ha="center", color=MUTED)

    fig.tight_layout(w_pad=1.2)
    fig.savefig(out / "fig-03-index-concepts.pdf")
    plt.close(fig)


def fig_workflow(plt, patch_cls, arrow_cls, out: Path):
    fig, ax = canvas(plt, 6.6, 3.1)
    # top row: index build path
    box(ax, 0.14, 0.80, 0.22, 0.17, "SIFT1M\n1,000,000 × 128", patch_cls)
    box(ax, 0.47, 0.80, 0.23, 0.17, "Build index once\n(time, size, RSS,\ningest)", patch_cls, fill=ACCENT_FILL, fontsize=8.0)
    box(ax, 0.80, 0.80, 0.22, 0.17, "100 untimed\nwarm-up calls", patch_cls)
    arrow(ax, (0.25, 0.80), (0.355, 0.80), arrow_cls)
    arrow(ax, (0.585, 0.80), (0.69, 0.80), arrow_cls)

    # bottom row: query path
    box(ax, 0.14, 0.33, 0.22, 0.17, "Official queries\n(10,000)", patch_cls)
    box(ax, 0.47, 0.33, 0.23, 0.17, "Exact L2\nground truth\n(top-100)", patch_cls)
    box(ax, 0.78, 0.34, 0.38, 0.19, "3 × 1,000 measured queries\nlatency p50/p95/p99\nrecall@k, QPS",
        patch_cls, fill=ACCENT_FILL, fontsize=8.0)
    arrow(ax, (0.25, 0.33), (0.355, 0.33), arrow_cls)
    arrow(ax, (0.585, 0.33), (0.59, 0.33), arrow_cls)

    # links between rows
    arrow(ax, (0.14, 0.715), (0.14, 0.415), arrow_cls)
    arrow(ax, (0.80, 0.715), (0.80, 0.435), arrow_cls)
    box(ax, 0.76, 0.08, 0.34, 0.11, "raw JSONL →\nprocessed tables", patch_cls, fontsize=8.0)
    arrow(ax, (0.76, 0.245), (0.76, 0.135), arrow_cls)

    ax.text(0.47, 0.56, "one system at a time, one host, sequential", fontsize=8.0, ha="center", color=MUTED)
    ax.text(0.47, 0.47, "same vectors, query IDs, metric and k for every system", fontsize=8.0,
            ha="center", color=MUTED)
    ax.text(0.02, 0.95, "Benchmark workflow and measurement points (§5.4–§5.5)", fontsize=8.0, color=MUTED)
    fig.savefig(out / "fig-04-benchmark-workflow.pdf")
    plt.close(fig)


def fig_decision(plt, patch_cls, arrow_cls, out: Path):
    fig, ax = canvas(plt, 6.8, 4.3, ylim=(-0.06, 1.03))
    decisions = [
        (0.84, "Already own a transactional\nrelational store?"),
        (0.63, "Already own a\ndocument store?"),
        (0.42, "Vector search is the product:\nfiltering, hybrid, distributed?"),
        (0.21, "Index offline or embedded?"),
    ]
    outcomes = [
        (0.84, "PostgreSQL 19.0\n+ pgvector 1.0.0\n≈18 ms p50 at 1M"),
        (0.63, "MongoDB 9.0.9\nhighest recall at shared point\n≈8.5 ms p50"),
        (0.42, "Qdrant 1.20.3\n≈2.7 ms p50 at k=10\nsettling first repetition"),
        (0.21, "FAISS 1.16.1\n≈0.33 ms p50\nFlat exact baseline"),
    ]
    for y, text in decisions:
        box(ax, 0.29, y, 0.40, 0.11, text, patch_cls, fill=ACCENT_FILL, fontsize=8.0)
    for y, text in outcomes:
        box(ax, 0.78, y, 0.40, 0.13, text, patch_cls, fontsize=8.0)
        arrow(ax, (0.49, y), (0.58, y), arrow_cls)
        ax.text(0.537, y + 0.035, "yes", fontsize=8.0, ha="center", color=MUTED)

    for i in range(3):
        y1 = decisions[i][0] - 0.055
        y2 = decisions[i + 1][0] + 0.055
        arrow(ax, (0.29, y1), (0.29, y2), arrow_cls)
        ax.text(0.315, (y1 + y2) / 2, "no", fontsize=8.0, ha="left", va="center", color=MUTED)
    arrow(ax, (0.29, 0.155), (0.29, 0.115), arrow_cls)
    ax.text(0.315, 0.135, "no", fontsize=8.0, ha="left", va="center", color=MUTED)
    box(ax, 0.50, 0.045, 0.84, 0.12,
        "Redis 8.12.2 (documented only, not measured): RAM-sized working sets\n"
        "Milvus 3.0.7 (documented only, not measured): multi-node scale",
        patch_cls, fontsize=8.0)

    ax.text(0.02, 0.98,
            "Decision guidance from Table 10 and §7.3.1 (measured on one 4-vCPU runner, SIFT1M)",
            fontsize=8.0, color=MUTED)
    fig.savefig(out / "fig-08-decision-tree.pdf")
    plt.close(fig)


def main() -> int:
    loaded = setup_matplotlib()
    if loaded is None:
        return 1
    plt, patch_cls, arrow_cls = loaded
    OUT.mkdir(parents=True, exist_ok=True)
    figs = [
        (fig_pipeline, "Fig. 1"),
        (fig_landscape, "Fig. 2"),
        (fig_index_concepts, "Fig. 3"),
        (fig_workflow, "Fig. 4"),
        (fig_decision, "Fig. 8"),
    ]
    made = []
    for fn, name in figs:
        fn(plt, patch_cls, arrow_cls, OUT)
        made.append(name)
    print("Generated " + ", ".join(made) + f" in {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
