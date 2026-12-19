# figures/ — generated, never screenshots

Every figure is produced by a script in `scripts/`: the data figures by `scripts/make_figures.py`
from `results/processed/`, and the conceptual diagrams by `scripts/make_conceptual_figures.py`. The
script is the source of truth; the PDF is an export. If a number or label changes, rerun the script;
do not edit the image.

## Figures

| ID | File | Content | Script | Source table |
|---|---|---|---|---|
| Fig. 1 | `fig-01-semantic-search-pipeline.pdf` | ingest → embed → index → retrieve → rerank | `make_conceptual_figures.py` | — (diagram) |
| Fig. 2 | `fig-02-technology-landscape.pdf` | technology landscape | `make_conceptual_figures.py` | — (diagram) |
| Fig. 3 | `fig-03-index-concepts.pdf` | HNSW / IVF / PQ concepts | `make_conceptual_figures.py` | — (diagram) |
| Fig. 4 | `fig-04-benchmark-workflow.pdf` | benchmark workflow and timing points | `make_conceptual_figures.py` | protocol §7 |
| Fig. 5 | `fig-05-recall-latency.pdf` | recall vs p95 at 1M, `k`=10/100, iso-recall lines | `make_figures.py` | `processed/main.csv` (1M HNSW rows) |
| Fig. 5b | `fig-05b-recall-qps.pdf` | recall vs QPS at 1M (optional) | `make_figures.py` | `processed/main.csv` (1M HNSW rows) |
| Fig. 6 | `fig-06-scaling.pdf` | median latency and QPS at 100K vs 1M, `k`=10 | `make_figures.py` | `processed/main.csv` (100K and 1M `k`=10 rows) |
| Fig. 7 | `fig-07-resources.pdf` | index size, client peak RSS, build time at 1M | `make_figures.py` | `processed/main.csv` (1M HNSW rows) |
| Fig. 8 | `fig-08-decision-tree.pdf` | decision tree | `make_conceptual_figures.py` | Table 10 |

Figures 1–4 and 8 are conceptual diagrams drawn for their chapters and contain no data points;
`make_figures.py` only plots the data figures. Fig. 6 is a scale comparison (100K subset vs 1M at
`k`=10), not a concurrency curve: no reported raw header carries `concurrency`. A figure whose table
is missing or whose axis cannot be plotted is skipped rather than faked.

## Conceptual figures

Last run of `scripts/make_conceptual_figures.py`: 2026-12-19. The script is deterministic and
rewrites the same five vector PDFs:

| Figure | Output | Status |
|---|---|---|
| Fig. 1 | `fig-01-semantic-search-pipeline.pdf` | drawn; referenced in §2.1 |
| Fig. 2 | `fig-02-technology-landscape.pdf` | drawn; referenced in §3.5 |
| Fig. 3 | `fig-03-index-concepts.pdf` | drawn; referenced in §4.2–§4.3 |
| Fig. 4 | `fig-04-benchmark-workflow.pdf` | drawn; referenced in §5.4 |
| Fig. 8 | `fig-08-decision-tree.pdf` | drawn; referenced in §7.3.1; measured medians match Table 7 |

## Generation record

Last run: 2026-12-19, from `results/processed/manifest.json` (`process_results.py` v3, 29 raw files,
29 valid runs, 13 study aggregates; the four 10K pilot runs are superseded and excluded). All nine
figures were regenerated on 2026-12-19 with source labels ≥ 8 pt and native width ≤ 160 mm (the A4
text width), so they meet the 8 pt rule at final print size (Fig. 3/Fig. 7 layout adjusted).

| Figure | Output | Produced | Note |
|---|---|---|---|
| Fig. 5 | `fig-05-recall-latency.pdf` | yes | 8 points (4 systems × `k`=10, 100 at 1M), 0.90 and 0.95 reference lines; markers per system so it reads in grayscale |
| Fig. 5b | `fig-05b-recall-qps.pdf` | yes | same 8 points against achieved QPS; log x axis |
| Fig. 6 | `fig-06-scaling.pdf` | yes | 8 points: 4 systems at 100,000 and 1,000,000 base vectors, `k`=10; median latency and QPS panels, log x axis |
| Fig. 7 | `fig-07-resources.pdf` | yes | one bar group per system and `k` at 1M; Qdrant is absent from the size panel because its client reports 0 B and no container-filesystem measurement was captured in the CI run |

The regeneration is idempotent: a figure that renders blank or with a single point where a trend is
claimed is a defect, not an illustration.

## Rules

- Vector PDF for plots; PNG only if the template requires it. 300 dpi if raster.
- Font size ≥ 8 pt at final print size; line width ≥ 1 pt; colour-blind-safe palette.
- Axes labelled with quantity and unit (`p95 latency (ms)`), not `time`.
- Caption stands alone: what, on what data, with what `n`.
- Readable in grayscale: use markers and line styles, not colour alone.
- No title inside the image; the caption is the title.
- Every figure is referenced in the text before it appears.

## Regenerate

```bash
python scripts/process_results.py
python scripts/make_figures.py --input results/processed --output figures
python scripts/make_conceptual_figures.py
```

If the script cannot reproduce a figure from the committed inputs, the figure is not evidence.
