"""Month 3 pipeline: from raw data to an analysis-ready ward dataset.

Run from the root of your repository:
    uv run month-03/week-14/pipeline.py
"""
import logging
import time
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

import ward_tools as wt

# ----------- settings: the only part you edit for your own project -----------
WARDS = Path("data/processed/obafemi_owode_settlement.gpkg")
WARDS_LAYER = None
MARKETS_CSV = Path("data/raw/markets.csv")
POPULATION_CSV = Path("data/raw/mydata.csv")
DEM = Path("data/raw/n06_e003_1arc_v3.tif")
NDVI = Path("data/processed/my_ndvi.tif")
WORKING_CRS = "EPSG:32631"
REACH_M = 5000
CELL_SIZE_M = 2500
OUT_DIR = Path("month-03/week-14/outputs")
# -----------------------------------------------------------------------------

OUT_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    handlers=[
        logging.FileHandler(OUT_DIR / "pipeline.log", mode="w"),
        logging.StreamHandler(),
    ],
)
logging.getLogger("pyogrio").setLevel(logging.WARNING)
log = logging.getLogger("pipeline")


def load():
    """Read every input and report how many rows each one has."""
    wards = wt.load_layer(WARDS, WARDS_LAYER)
    markets = wt.load_points_from_csv(
        MARKETS_CSV, lon_col="X", lat_col="Y", crs=WORKING_CRS
    )
    population = pd.read_csv(POPULATION_CSV)
    log.info(
        "Loaded %d wards, %d markets, %d population rows",
        len(wards),
        len(markets),
        len(population),
    )
    return wards, markets, population


def prepare(wards, markets):
    """Put both vector layers in the working CRS with valid geometry."""
    wards = wt.prepare(wards, WORKING_CRS)
    markets = wt.prepare(markets, WORKING_CRS)
    if set(wards.geom_type) <= {"Point", "MultiPoint"}:
        wards = wt.points_to_grid_polygons(
            wards,
            cell_size_m=CELL_SIZE_M,
            clip_points=markets,
            id_col="wardname",
        )
        log.info(
            "Converted point layer into %d grid polygons (%d m)",
            len(wards),
            CELL_SIZE_M,
        )
    log.info("Reprojected everything to %s", WORKING_CRS)
    return wards, markets


def analyse(wards, markets, population):
    """Add one indicator column at a time, then join the population table."""
    wards["area_km2"] = (wards.area / 1_000_000).round(2)
    wards = wt.count_points(wards, markets, "wardname", "markets")
    wards = wt.points_per_100_km2(wards, "markets", "area_km2", "markets_per_100km2")
    wards = wt.nearest_distance_km(wards, markets, "nearest_km")
    wards = wt.percent_beyond(wards, markets, REACH_M, "pct_beyond_5km")
    wards = wt.zonal_mean(wards, DEM, "mean_elev_m", decimals=1)
    wards = wt.zonal_mean(wards, NDVI, "mean_ndvi", decimals=3)

    wards["join_key"] = wards["wardname"].apply(wt.clean_name)
    population["join_key"] = population["wardname"].apply(wt.clean_name)
    pop_summary = (
        population.groupby("join_key", as_index=False)["population"]
        .sum()
        .rename(columns={"population": "pop_csv_sum"})
    )
    wards = wards.merge(pop_summary, on="join_key", how="left")
    matched = wards["pop_csv_sum"].notna().sum()
    if matched < len(wards):
        log.warning(
            "Population matched only %d of %d rows", matched, len(wards)
        )
    wards = wards.drop(columns="join_key")
    log.info("Analysis complete")
    return wards


def check(wards, markets):
    """Test results against things that must be true, and warn if not."""
    counted = wards["markets"].sum()
    if counted != len(markets):
        outside = len(markets) - counted
        log.warning("%d markets fall outside every ward", outside)
    else:
        log.info("Check passed: all %d markets counted once", counted)

    pct = wards["pct_beyond_5km"]
    if ((pct < 0) | (pct > 100)).any():
        log.warning("Some percentages are outside 0 to 100")
    else:
        log.info("Check passed: every percentage is between 0 and 100")


def export(wards, markets):
    """Write the dataset, a table and a map into the outputs folder."""
    wards.to_file(OUT_DIR / "ward_indicators.gpkg", layer="ward_indicators")
    table = wards.drop(columns="geometry")
    table.to_csv(OUT_DIR / "ward_indicators.csv", index=False)

    fig, ax = plt.subplots(figsize=(7, 8))
    wards.plot(
        ax=ax,
        column="pct_beyond_5km",
        cmap="YlOrRd",
        vmin=0,
        vmax=100,
        legend=True,
        edgecolor="#037E8E",
        linewidth=0.35,
        legend_kwds={"label": "% of area beyond 5 km from a market"},
    )
    markets.plot(ax=ax, color="#0B1F33", markersize=10)
    ax.set_title("Market reach in Obafemi-Owode LGA")
    ax.set_axis_off()
    fig.savefig(OUT_DIR / "market_reach_map.png", dpi=150, bbox_inches="tight")
    log.info("Wrote outputs to %s", OUT_DIR)


def main():
    """Run the five stages in order: this is the table of contents."""
    start = time.perf_counter()
    wards, markets, population = load()
    wards, markets = prepare(wards, markets)
    wards = analyse(wards, markets, population)
    check(wards, markets)
    export(wards, markets)
    log.info("Pipeline finished in %.1f seconds", time.perf_counter() - start)


if __name__ == "__main__":
    main()