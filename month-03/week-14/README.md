# Week 14: Obafemi-Owode Market Reach Pipeline

## What this folder contains
- `ward_tools.py`: Reusable spatial helper module containing vector loading (`load_layer`, `load_points_from_csv`), CRS and geometry preparation (`prepare`), spatial join and reach indicators (`count_points`, `nearest_distance_km`, `percent_beyond`, `points_per_100_km2`), raster zonal statistics (`zonal_mean`), point-to-grid polygon generation (`points_to_grid_polygons`), and name normalization (`clean_name`), each with a one-line docstring.
- `pipeline.py`: Five-stage pipeline (`load`, `prepare`, `analyse`, `check`, `export`) configured for Obafemi-Owode LGA in `EPSG:32631`, with a settings block, validation checks, logging, and `if __name__ == "__main__":`.
- `outputs/ward_indicators.gpkg`: Spatial GeoPackage (`ward_indicators` layer) containing the clipped 2,500 m analytical grid polygons and computed indicators in `EPSG:32631`.
- `outputs/ward_indicators.csv`: Tabular export of all computed indicators and joined ward population totals (`pop_csv_sum`) without geometry.
- `outputs/market_reach_map.png`: Choropleth map showing percentage of area beyond 5 km from a market (`0`–`100` scale, `YlOrRd`) alongside the 13 market points.
- `outputs/pipeline.log`: Execution log recording input row counts, check outcomes, output path, and total runtime (`3.3`–`3.8` seconds).

## How to run it
From the repository root using `uv`:

uv run month-03/week-14/pipeline.py

## Input data & repository hygiene
- **Settlement Layer:** `data/processed/obafemi_owode_settlement.gpkg` (settlement points with `wardname` and `set_name` attributes in `EPSG:32631`)
- **Market Coordinates:** `data/raw/markets.csv` (13 market points loaded from `X` and `Y` columns in `EPSG:32631`)
- **Population Table:** `data/raw/mydata.csv` (ward population table joined on cleaned `wardname` keys into `pop_csv_sum`)
- **Rasters:** `data/raw/n06_e003_1arc_v3.tif` (DEM elevation) and `data/processed/my_ndvi.tif` (dry-season NDVI)
- **Coordinate Reference System:** `EPSG:32631` (WGS 84 / UTM Zone 31N, meters)
- **Git Hygiene:** `outputs/` artifacts (`ward_indicators.gpkg`, `ward_indicators.csv`, `market_reach_map.png`, and `pipeline.log`) are generated reproducibly by `pipeline.py`, while `.venv/` and `.tif` files remain excluded via `.gitignore`.

## What I found
- **Spatial Accessibility Contrast:** Across the clipped `2,500 m` grid (`6.25 km²` interior cells), all **13 markets** are accounted for, with `0%` area beyond `5 km` concentrated along the southwestern Lagos–Ibadan corridor (including Mowe, Ibafo, and Magboro) and around town clusters such as Owode, Ofada, and Ajura.
- **Interior Coverage Gaps & Terrain/NDVI:** Rural cells across the central and northern interior frequently reach `100.0%` beyond `5 km` from any mapped market, with nearest market distances extending past `8–14 km` while maintaining moderate-to-high dry-season NDVI (`~0.23–0.63`) and low-to-moderate elevations (`~13–28 m` where covered by the `N06` DEM tile).

## What went wrong and how I fixed it
1. **Point Settlements Producing Empty Polygons and `NaN` Reach Values:** `obafemi_owode_settlement.gpkg` stores point geometries rather than ward boundary polygons, causing `wards.area` to be `0`, `outside.area / polygons.area` to divide `0 / 0` into `NaN` (with a `-0.100` to `0.100` colorbar), and `count_points(..., predicate="within")` to log `WARNING 13 markets fall outside every ward`.
   - *Fix:* Added `points_to_grid_polygons()` in `ward_tools.py` (`CELL_SIZE_M = 2500` in `pipeline.py`) to convert point layers into a clipped regular grid in `EPSG:32631` and locked the map colorbar to `vmin=0, vmax=100`.
2. **Duplicate Column Collisions and Raster Tile Boundary `ValueError`s:** Joining population directly onto `wards` risked `population_x` / `population_y` collisions, and grid cells extending beyond the `N06` SRTM raster extent raised `ValueError` during `rasterio.mask.mask`.
   - *Fix:* Aggregated `population` by cleaned `join_key` into `pop_csv_sum` before merging, and wrapped `mask()` in `zonal_mean()` with a `try...except ValueError` guard that assigns `np.nan` cleanly when a geometry falls outside a raster tile.