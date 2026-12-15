# data/ — provenance, not payload

**No dataset, embedding, model weight or database volume is committed.** This folder records what the
data is, where it came from, how to obtain it, how to verify it and what the licence allows. The data
lives outside the repository in `TRW_DATA_DIR` (default `../trw-data`).

## Datasets

### SIFT1M — primary (E1)

| Field | Value |
|---|---|
| Source | TEXMEX / IRISA, <http://corpus-texmex.irisa.fr/> [16] |
| Files | `sift_base.fvecs`, `sift_query.fvecs`, `sift_learn.fvecs`, `sift_groundtruth.ivecs` |
| Base vectors | 1,000,000 |
| Queries | 10,000 |
| Learning vectors | 100,000 |
| Dimension | 128 |
| Metric | Euclidean (L2) |
| Ground truth | exact 100-NN per query (`k = 100`) |
| Archive size | 168,280,445 bytes compressed (`sift.tar.gz`); 1,000,000 × 128 floats extracted [16] |
| Licence | copyright and related rights waived by the authors [16] (see C-041); still cite [15], [16] |
| Checksums | see the table below; recorded from the 2026-12-14 download |
| Local path | `$TRW_DATA_DIR/sift1m/` |

**Verified download (2026-12-14, T-006).** Retrieved from
`ftp://ftp.irisa.fr/local/texmex/corpus/sift.tar.gz`, extracted with the path-traversal guard in
`scripts/download_data.py`. The loader reports `1,000,000 × 128-d` base vectors and `10,000 × 128-d`
queries, and `scripts/make_ground_truth.py --verify-sample 200` reproduced the official top-100 sets
identically for 200 queries (T-021). Hashes are also in `dataset.json` next to the files, written by
the download script.

| File | Bytes | SHA-256 |
|---|---|---|
| `sift.tar.gz` | 168,280,445 | `92f1270c5e3a0cb46b89983e72b0511e4df065c31a9fa0276d8c9b1fca5bc81a` |
| `sift_base.fvecs` | 516,000,000 | `21f66e2975057b5728ba56de1c825bac4f4d89d596609ae985741c6242631816` |
| `sift_query.fvecs` | 5,160,000 | `f7fc9be140accdfd64116c2fa2365ecdb69b8f084970c6b0532db5ff79ac8fdc` |
| `sift_learn.fvecs` | 51,600,000 | `331bc82b6a0e89465776a3ba0c2113e0bd0cceaa014ec3ed639bc8b981af72ea` |
| `sift_groundtruth.ivecs` | 4,040,000 | `2b71de0a8d5a83e6a84eec3e23fb8b611d8801dd9b3a6cd62f070ab65ea65f4f` |

A reader who obtains the same archive can therefore confirm the exact bytes this study measured. The
files stay outside Git.

**Licence.** The TEXMEX page states that the authors have waived copyright and related rights in the
datasets [16]. The data is therefore redistributable, but the repository still does **not** carry the
files: they are large, Git is not a data store, and a download script reproduces them exactly. The
formal citation remains the paper that introduced the set [15], [16].

**Download.** Use the official archive from the TEXMEX page. Record the URL, date, byte size and
SHA-256 in this file. Do not use a random mirror without recording why.

**Read format.** `.fvecs`: for each vector, a little-endian `int32` dimension followed by `d`
little-endian `float32` values. `.ivecs`: same, with `int32` values (neighbour IDs). The SIFT
descriptors are stored as floats in the file; do not rescale.

**Subsets.** The pilot uses the first 10K base vectors and 1K queries, with **new** exact ground
truth. Scaling subsets (100K, 500K) likewise need their own exact top-100. Never reuse the 1M
ground truth for a subset.

### MS MARCO subset — conditional (E1/E2)

| Field | Value |
|---|---|
| Source | MS MARCO passage collection [14]; terms and conditions [32] |
| Subset | 50,000 passages, fixed ID list |
| Queries | 500 queries, fixed sample from the official dev query set; order and seed recorded |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` [31] |
| Dimensions | 384 |
| Metric | cosine |
| Licence (data) | non-commercial research only; no licence or IP rights granted; underlying documents may belong to others [32] |
| Licence (model) | Apache-2.0 [31] |
| ID list hash | `⟦TBD — SHA-256 of the sorted passage-ID and query-ID lists (T-033)⟧` |
| Local path | `$TRW_DATA_DIR/msmarco-50k/` |

**Selection rule (fixed now, so it cannot be tuned later).** The passage IDs are read from the
official collection, sorted ascending as integers, and the first 50,000 are kept. The queries are
the first 500 lines of the official dev query file in file order. Exact top-100 is computed on the
50K embeddings; the official relevance judgements are **not** used, because this study measures
agreement with exact vector search, not answer relevance. Record the SHA-256 of both ID lists when
the subset is built (T-033).

**Preprocessing.** Passages are embedded as raw text with no cleaning beyond the model's own
tokenizer. `all-MiniLM-L6-v2` truncates inputs longer than 256 word pieces by default [31], so a
passage longer than that is embedded from its first 256 pieces; this is recorded as a limitation, not
silently corrected. Vectors are L2-normalised after encoding so that cosine similarity equals inner
product on the stored vectors. Batch size and device are written into each run header.

**Licence.** The MS MARCO terms allow non-commercial research use only and grant no licence or other
intellectual-property rights; the underlying web documents may be owned by third parties [32].
Consequences, recorded as D-019: passages, queries and derived embeddings stay outside Git and are
not redistributed with the report; the report cites the collection and describes the subset so a
reader can rebuild it. The model itself is Apache-2.0 [31], which does not change the data terms.

Conditional on D-008 and T-033. If it is not ready by Day 4, it is a qualitative example or it is
dropped, and §5.3 says so.

**Status at the D5 freeze (T-034): not built, not run.** The resolution is an exclusion, and this is
the record of it. No MS MARCO run ID exists in `results/raw/`; no 50K passage embedding matrix, no
ID-list SHA-256 and no exact top-100 file exists in the data directory used here; `sentence-transformers`
is not installed in the environment used for this work. The semantic series is therefore absent from
Chapter 6, no result rests on it, and §7.4 states the external-validity cost: the study has no evidence
about 384-dimensional embedding distributions, only about 128-dimensional SIFT descriptors. If the
subset is built later it starts a new series with its own run IDs and ground truth; it is not merged
into the SIFT1M tables and it does not reopen this task.

### Optional stretch sets

GloVe (100/300-d) and GIST (960-d) are **not** in the core. If used, they follow the same rules and
get their own rows, checksums and exact ground truth. They never delay the report.

## Download and verify

```bash
export TRW_DATA_DIR="${TRW_DATA_DIR:-$HOME/trw-data}"
python scripts/download_data.py --dataset sift1m --dest "$TRW_DATA_DIR"
sha256sum "$TRW_DATA_DIR/sift1m/"* | tee "$TRW_DATA_DIR/sift1m/SHA256SUMS"
python scripts/make_ground_truth.py --dataset sift1m --dest "$TRW_DATA_DIR"
```

Record the output of `sha256sum` here (not in Git as a data file). The script must be idempotent: if
the checksum matches, do not download again.

## What never goes here

- `.fvecs`, `.ivecs`, `.hdf5`, `.npy` datasets, embedding matrices, `.faiss` indexes.
- Database data directories, Docker volumes, model weights.
- Anything with personal data or a restrictive licence that forbids redistribution.

## Data statement for the report

> SIFT1M was obtained from the TEXMEX repository [16] under the authors' waiver of copyright and
> related rights. The MS MARCO subset was derived from the public MS MARCO collection [14], [32] for
> non-commercial research and embedded with `all-MiniLM-L6-v2` [31]. No private or personal data was
> used. Checksums and the exact selection rule are recorded in the repository; neither the data nor
> the derived embeddings are redistributed.

Use this wording only after the checksums and ID-list hashes exist; until then it is a statement of
intent, not a record.
