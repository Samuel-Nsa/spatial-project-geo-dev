"""Batch-convert Obafemi Owode market CSVs into EPSG:32631 GeoPackages.

Run from the root of your repository:
    uv run month-03/week-13/my_batch.py
"""
import logging
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd

INPUT_FOLDER = Path("data/raw/obafemi_owode_markets")
OUTPUT_FOLDER = Path("data/processed/obafemi_owode_markets_gpkg")
SUMMARY_FILE = Path("month-03/week-13/my_batch_summary.csv")
LOG_FILE = Path("month-03/week-13/my_batch_run.log")
SOURCE_CRS = "EPSG:32631"
TARGET_CRS = "EPSG:32631"
OVERWRITE = False

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
)
logging.getLogger("pyogrio").setLevel(logging.WARNING)


def csv_to_points(csv_path: Path) -> gpd.GeoDataFrame:
    """Read a market CSV, validate X/Y coordinate columns, and build a GeoDataFrame."""
    table = pd.read_csv(csv_path)
    if table.empty:
        raise ValueError("CSV file is empty")

    table = table.rename(
        columns={
            "x": "X",
            "y": "Y",
            "wardname": "ward_name",
            "mrkt_sctn": "market_section",
            "market_nam": "market_name",
        }
    )

    missing = {"X", "Y"} - set(table.columns)
    if missing:
        raise ValueError(f"missing required coordinate columns: {sorted(missing)}")

    x_vals = pd.to_numeric(table["X"], errors="coerce")
    y_vals = pd.to_numeric(table["Y"], errors="coerce")
    valid = x_vals.notna() & y_vals.notna()
    if not valid.any():
        raise ValueError("no valid numeric X/Y coordinates found")

    points = gpd.GeoDataFrame(
        table.loc[valid].copy(),
        geometry=gpd.points_from_xy(x_vals.loc[valid], y_vals.loc[valid]),
        crs=SOURCE_CRS,
    )
    return points.to_crs(TARGET_CRS)


def process_one(csv_path: Path) -> dict:
    """Convert one market CSV into a GeoPackage and return a status record."""
    out_path = OUTPUT_FOLDER / f"{csv_path.stem}.gpkg"
    if out_path.exists() and not OVERWRITE:
        logging.info("Skipping %s, output already exists", csv_path.name)
        return {"file": csv_path.name, "status": "skipped", "points": None}

    points = csv_to_points(csv_path)
    points.to_file(out_path, layer="markets", driver="GPKG")
    logging.info("Converted %s: %d points", csv_path.name, len(points))
    return {"file": csv_path.name, "status": "done", "points": len(points)}


def main() -> None:
    """Loop over market CSVs, isolate errors per file, and save summary CSV."""
    start = time.perf_counter()
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    results = []

    for csv_path in sorted(INPUT_FOLDER.glob("*.csv")):
        try:
            results.append(process_one(csv_path))
        except Exception as error:
            logging.error("Failed on %s: %s", csv_path.name, error)
            results.append(
                {"file": csv_path.name, "status": "failed", "points": None}
            )

    summary = pd.DataFrame(results)
    if not summary.empty and "points" in summary.columns:
        summary["points"] = summary["points"].astype("Int64")
    summary.to_csv(SUMMARY_FILE, index=False)

    elapsed = time.perf_counter() - start
    logging.info("Finished %d files in %.1f seconds", len(results), elapsed)
    print(summary)


if __name__ == "__main__":
    main()