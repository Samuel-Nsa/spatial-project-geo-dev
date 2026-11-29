# Week 13: Batch processing and automation

## What this folder contains
- `paths_demo.py`: Demonstrates `pathlib.Path` folder discovery (`sorted(folder.glob(...))`), stem/suffix handling, and repository-relative path construction.
- `batch_convert.py`: Guided batch script that converts LGA facility CSVs (`data/raw/lga_facilities/`) into point GeoPackages (`data/processed/lga_points/`) in `EPSG:32631`, skips existing outputs unless `OVERWRITE = True`, logs run progress, and writes `batch_summary.csv` and `batch_run.log`.
- `batch_summary.csv`: Run summary table from `batch_convert.py` recording per-file status (`done`, `skipped`, `failed`) and point counts.
- `batch_run.log`: Execution log from `batch_convert.py` recording timestamps, conversion counts, and errors.
- `my_batch.py`: Independent batch script adapted to your own Obafemi-Owode market data (`data/raw/obafemi_owode_markets/`), reading `X` and `Y` coordinates in `EPSG:32631`, validating required columns and numeric coordinates, writing GeoPackages, respecting `OVERWRITE = False`, and logging results.
- `my_batch_summary.csv`: Summary table from `my_batch.py` across the 11 input CSVs (`10` `done`, `1` `failed` with `<NA>` points).
- `my_batch_run.log`: Execution log from `my_batch.py` capturing per-file conversion outcomes, the error trace for `broken_ward.csv`, and total runtime (`1.1` seconds).

## How to run it
From the repository root using `uv`:
```bash
uv run month-03/week-13/paths_demo.py
uv run month-03/week-13/batch_convert.py
uv run month-03/week-13/my_batch.py
```

## Input data & repository hygiene
- **Guided Input Folder:** `data/raw/lga_facilities/` (LGA facility CSVs)
- **Independent Challenge Input Folder:** `data/raw/obafemi_owode_markets/` (containing `all_markets.csv`, ward-level CSVs split from `data/raw/markets.csv` by `wardname`, and `broken_ward.csv` for error-handling verification)
- **Coordinate Reference System:** `EPSG:32631` (UTM Zone 31N, meters)
- **Git Hygiene:** Small text artifacts (`batch_summary.csv`, `batch_run.log`, `my_batch_summary.csv`, and `my_batch_run.log`) are committed as proof of execution, while large GeoPackages and raster files remain excluded via `.gitignore`.

## What I found
- **Batch Conversion Across Obafemi-Owode Market CSVs:** Running `my_batch.py` over `data/raw/obafemi_owode_markets/` processed **11 CSV files in 1.1 seconds**, converting `all_markets.csv` (**13 points**) and all 9 ward CSVs (**11 points** combined across `ajebo.csv`, `ajura.csv`, `egbeda.csv`, `ibafo.csv`, `magboro.csv`, `maloko_asipa.csv`, `molokiki.csv`, `mowe.csv`, and `ofada.csv`) while isolating `broken_ward.csv` as `failed` without interrupting the remaining files.
- **Idempotent Re-Runs via `OVERWRITE`:** Checking output existence before writing (`if out_path.exists() and not OVERWRITE:`) prevents redundant rewrites on repeat runs and records `skipped` status cleanly.

## What went wrong and how I fixed it
1. **Deliberate Schema Failure on `broken_ward.csv`:** To verify error handling in `my_batch.py`, `broken_ward.csv` was placed in `data/raw/obafemi_owode_markets/` with only `wardname` and `market_nam` columns (missing `X` and `Y` coordinates).
  - *What broke & what the log said:* `csv_to_points()` raised a `ValueError("missing required coordinate columns: ['X', 'Y']")`, which `main()` caught per item and logged as `ERROR Failed on broken_ward.csv: missing required coordinate columns: ['X', 'Y']` in `my_batch_run.log`, recording `status = failed` and `points = <NA>` in `my_batch_summary.csv` while allowing the other 10 files to succeed.
2. **Format Specifier Typo (`%.If`) in Final Log Line:** During testing of `batch_convert.py`, the final `logging.info("Finished %d files in %.If seconds", ...)` call raised `ValueError: unsupported format character 'I' (0x49) at index 23` because capital `I` was typed instead of `1`.
  - *Fix:* Updated the format string to `%.1f` so elapsed execution time formats cleanly in seconds.