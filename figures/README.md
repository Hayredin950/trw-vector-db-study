# figures/ — generated, never screenshots

Every figure is produced by `scripts/make_figures.py` from `results/processed/`. The script is the
source of truth; the PDF/PNG is an export. If a number changes, rerun the script; do not edit the
image.

## Planned figures

| ID | File | Content | Script | Source table |
|---|---|---|---|---|
| Fig. 1 | `fig-01-pipeline.pdf` | ingest → embed → index → retrieve → rerank | — (diagram) | — |
| Fig. 2 | `fig-02-landscape.pdf` | technology landscape | — (diagram) | — |
| Fig. 3 | `fig-03-indexes.pdf` | HNSW / IVF / PQ concepts | — (diagram) | — |
| Fig. 4 | `fig-04-workflow.pdf` | benchmark workflow and timing points | — (diagram) | protocol §7 |
| Fig. 5 | `fig-05-recall-latency.pdf` | recall vs p95, iso-recall lines | `make_figures.py` | `processed/main.csv` |
| Fig. 5b | `fig-05b-recall-qps.pdf` | recall vs QPS (optional) | `make_figures.py` | `processed/main.csv` |
| Fig. 6 | `fig-06-concurrency.pdf` | QPS and p95 vs concurrency | `make_figures.py` | `processed/scaling.csv` |
| Fig. 7 | `fig-07-resources.pdf` | index size, RSS, build time | `make_figures.py` | `processed/main.csv` |
| Fig. 8 | `fig-08-decision.pdf` | decision tree | — (diagram) | Table 10 |

Figures 1–4 and 8 are conceptual diagrams drawn for their chapters; `make_figures.py` only plots
the data figures. Fig. 6 is skipped when fewer than two distinct concurrency values exist, and a
figure whose table is missing is skipped rather than faked.

## Generation record

Last run: 2026-12-15, from `results/processed/manifest.json` (`process_results.py` v3, 23 raw files,
22 valid runs, 6 study aggregates; the four 10K pilot runs are excluded by the pilot rule).

| Figure | Output | Produced | Note |
|---|---|---|---|
| Fig. 5 | `fig-05-recall-latency.pdf` | yes | 6 points (3 systems × `k`=10, 100), 0.90 and 0.95 reference lines; markers per system so it reads in grayscale |
| Fig. 5b | `fig-05b-recall-qps.pdf` | yes | same 6 points against achieved QPS; log x axis |
| Fig. 6 | — | skipped | no study header carries `concurrency`, so there is one point, not a trend; the script refuses to draw a line over it |
| Fig. 7 | `fig-07-resources.pdf` | yes | one bar group per system and `k`; Qdrant is absent from the size panel because its client reports 0 B, and the `du` figure (752,024,113 B, §6.3) is server-side, not the same quantity as the other two bars |

The regeneration is idempotent: the three PNG copies rendered from the same inputs outside the repo
were checked for non-blank output (7.5 %, 6.4 % and 38.2 % non-white pixels) before the PDFs were
accepted. A figure that renders blank or with a single point where a trend is claimed is a defect, not
an illustration.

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
```

If the script cannot reproduce a figure from the committed inputs, the figure is not evidence.
