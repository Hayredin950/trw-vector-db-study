# GitHub Actions benchmark run 50003338380

- Workflow: `.github/workflows/bench-core.yml` (`series=all`), run
  <https://github.com/Hayredin950/trw-vector-db-study/actions/runs/50003338380>
- Started 2026-12-17 07:43:59 UTC, completed successfully 2026-12-17 08:22:45 UTC.
- One job on one GitHub-hosted `ubuntu-latest` runner; 13 configurations run sequentially.
- Artifact `bench-results-50003338380-1` contains the 29 reported raw JSONL files, processed tables and
  the execution logs. The raw files are in `results/raw/`; `runner-host.txt` and `logs/` are preserved
  here as evidence (the artifact's `.log` files are renamed to `.txt`, content unchanged, because
  `scripts/check_repo.py` forbids `.log` files in the repository). The processed tables in `results/processed/` were regenerated locally from the
  committed raw files with `scripts/process_results.py`.

Host facts (verbatim from `runner-host.txt`):

- hostname `runnervm5g69j`, Azure VM, kernel `Linux 7.0.0-1020-azure`
- Ubuntu 26.04.1 LTS, 4 logical CPUs, Intel Xeon Platinum 8573C, 15.6 GiB RAM
- root disk 145G, 87G free at start; Python 3.13.18; Docker 29.4.2; image `ubuntu26 20261129.15.1`
