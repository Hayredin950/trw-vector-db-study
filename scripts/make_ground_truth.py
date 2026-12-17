#!/usr/bin/env python3
"""Create or verify exact ground truth. Data stays outside the repository.

The official SIFT1M ground truth is used as-is after a sample cross-check.
Subsets and MS MARCO get a newly computed exact top-k, because the true
neighbours change when the base set changes.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmark"))

from common import DEFAULT_DATA_DIR, exact_topk, read_fvecs, read_ivecs  # noqa: E402


def sift_paths(root: Path) -> tuple[Path, Path, Path]:
    return (
        root / "sift_base.fvecs",
        root / "sift_query.fvecs",
        root / "sift_groundtruth.ivecs",
    )


def save(root: Path, label: str, ids: np.ndarray) -> Path:
    path = root / f"groundtruth-{label}.npy"
    np.save(path, ids.astype(np.int32))
    print(f"Saved {path}  shape={ids.shape}  bytes={path.stat().st_size:,}")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute or verify exact top-k ground truth.")
    parser.add_argument("--dataset", default="sift1m", choices=["sift1m", "msmarco-50k"])
    parser.add_argument("--dest", default=str(DEFAULT_DATA_DIR))
    parser.add_argument("--limit", type=int, default=None, help="base vectors to use")
    parser.add_argument("--queries", type=int, default=None, help="queries to use")
    parser.add_argument("--k", type=int, default=100)
    parser.add_argument("--verify-sample", type=int, default=0,
                        help="compare N queries with the official ground truth")
    args = parser.parse_args()
    root = Path(args.dest).expanduser().resolve()

    if args.dataset == "sift1m":
        root = root / "sift1m"
        base_path, query_path, gt_path = sift_paths(root)
        base = read_fvecs(base_path)
        queries = read_fvecs(query_path)
        official = read_ivecs(gt_path) if gt_path.exists() else None
        full_n = len(base)
        limit = args.limit or full_n
        base = base[:limit]
        queries = queries[: (args.queries or len(queries))]
        label = f"sift{len(base)}-q{len(queries)}-k{args.k}"

        if official is not None and limit == full_n and args.limit is None and args.queries is None:
            # Full set: keep the official file, but prove the loader is correct.
            sample = min(args.verify_sample or 100, len(queries))
            computed = exact_topk(base, queries[:sample], k=args.k, metric="l2", batch=64)
            expected = official[:sample, : args.k]
            same = np.mean([set(a.tolist()) == set(b.tolist()) for a, b in zip(computed, expected)])
            # Sets can differ when two base vectors are exactly tied at the k-th distance and the
            # BLAS kernel breaks the tie differently. What must agree is the multiset of
            # distances: if it does, the returned neighbours are as close as the official ones.
            def distances(ids: np.ndarray) -> np.ndarray:
                diff = base[ids] - queries[:sample, None, :]
                return np.sort(np.einsum("ijk,ijk->ij", diff, diff), axis=1)

            computed_d = distances(computed)
            expected_d = distances(expected)
            delta = np.abs(computed_d - expected_d)
            relative = delta <= 1e-4 * np.maximum(expected_d, 1.0)
            same_distance = float(np.mean(np.all(relative, axis=1)))
            print(
                f"Cross-check on {sample} queries: {same:.3%} identical top-{args.k} sets, "
                f"{same_distance:.3%} identical distance multisets (max delta {float(delta.max()):.3g})"
            )
            if same_distance < 1.0:
                print("error: loader or metric does not reproduce the official ground truth", file=sys.stderr)
                return 1
            print(f"Using official {gt_path} ({official.shape})")
            return 0

        ids = exact_topk(base, queries, k=args.k, metric="l2", batch=64)
        save(root, label, ids)
        return 0

    root = root / "msmarco-50k"
    base = np.load(root / "embeddings.npy")
    queries = np.load(root / "queries.npy")
    if args.limit:
        base = base[: args.limit]
    if args.queries:
        queries = queries[: args.queries]
    ids = exact_topk(base, queries, k=args.k, metric="cosine", batch=128)
    save(root, f"msmarco{len(base)}-q{len(queries)}-k{args.k}", ids)
    return 0


if __name__ == "__main__":
    sys.exit(main())
