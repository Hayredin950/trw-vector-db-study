#!/usr/bin/env python3
"""Convert the ann-benchmarks SIFT1M HDF5 file into fvecs/ivecs.

The upstream TEXMEX archive is served over FTP, which GitHub-hosted runners cannot
reach. The ann-benchmarks mirror serves the same 1M vectors as an HDF5 file over
HTTPS. This converter writes the same four files the download script expects:

    sift_base.fvecs       train vectors,  1,000,000 x 128 float32
    sift_query.fvecs      test vectors,      10,000 x 128 float32
    sift_groundtruth.ivecs  neighbours,      10,000 x 100 int32

The caller is expected to verify the resulting files against the SHA-256 values
recorded in data/README.md; this script only converts.

Usage:
    python scripts/hdf5_to_fvecs.py sift-128-euclidean.hdf5 DEST_DIR
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np


def write_rows(path: Path, array: np.ndarray, dtype) -> None:
    array = np.ascontiguousarray(array, dtype=dtype)
    header = np.int32(array.shape[1]).tobytes()
    with path.open("wb") as handle:
        for row in array:
            handle.write(header)
            handle.write(row.tobytes())


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    import h5py  # imported here so the rest of the benchmark does not depend on it

    source = Path(sys.argv[1])
    dest = Path(sys.argv[2])
    dest.mkdir(parents=True, exist_ok=True)
    with h5py.File(source, "r") as handle:
        train = handle["train"][:]
        test = handle["test"][:]
        neighbours = handle["neighbors"][:]
    write_rows(dest / "sift_base.fvecs", train, np.float32)
    write_rows(dest / "sift_query.fvecs", test, np.float32)
    write_rows(dest / "sift_groundtruth.ivecs", neighbours, np.int32)
    print(f"wrote {train.shape} base, {test.shape} queries, {neighbours.shape} neighbours to {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
