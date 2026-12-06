# Month 3: Geospatial Python and automation

## The question
Which areas in Obafemi-Owode LGA lie farthest beyond 5 km from a local market, and what are their terrain, vegetation, and ward population characteristics?

## What the pipeline does
The pipeline runs five automated stages (`load`, `prepare`, `analyse`, `check`, `export`) in `EPSG:32631` (WGS 84 / UTM Zone 31N). It converts settlement coordinates into a clipped 2,500 m analytical polygon grid, computes area, market counts, market density per 100 km², nearest market distance, percentage of area beyond 5 km from a market, mean elevation, and mean dry-season NDVI, joins cleaned ward population totals, validates results with automated checks, and exports analysis-ready spatial, tabular, and map outputs.

## How to run it
1. Clone the repository and run `uv sync` to install the environment.
2. Put the input files in place (see `data-notes.md` for sources).
3. From the repository root: `uv run month-03/week-14/pipeline.py`

## Inputs
| File | Source | Notes |
|---|---|---|
| `data/processed/obafemi_owode_settlement.gpkg` | Week 11 spatial processing output | 1,066 settlement points with `wardname` and `set_name` attributes |
| `data/raw/markets.csv` | Field / LGA market coordinate dataset | 13 market locations with `X` and `Y` coordinates in `EPSG:32631` |
| `data/raw/mydata.csv` | Ward demographic table | Ward-level population records joined on cleaned `wardname` |
| `data/raw/n06_e003_1arc_v3.tif` | SRTM 1-arc-second DEM | Elevation raster used for zonal mean elevation (`mean_elev_m`) |
| `data/processed/my_ndvi.tif` | Week 12 Landsat 9 processing output | Dry-season NDVI raster used for zonal mean vegetation (`mean_ndvi`) |

## Outputs
| File | What it holds |
|---|---|
| `month-03/week-14/outputs/ward_indicators.gpkg` | Spatial GeoPackage (`ward_indicators` layer) of all clipped 2,500 m grid polygons and computed indicators in `EPSG:32631` |
| `month-03/week-14/outputs/ward_indicators.csv` | Attribute table of all indicators and joined ward population totals without geometry |
| `month-03/week-14/outputs/market_reach_map.png` | Choropleth map showing percentage of area beyond 5 km from a market alongside the 13 market locations |
| `month-03/week-14/outputs/pipeline.log` | Timestamped execution log recording row counts, check results, and runtime |

## Findings
All 13 markets were accounted for across the Obafemi-Owode study grid, with interior grid cells measuring 6.25 km² and edge cells clipped to the convex hull boundary. Market access is concentrated along the southwestern Lagos–Ibadan corridor (including Mowe, Ibafo, and Magboro) and around central/eastern clusters near Owode, Ofada, and Ajura, where cells record 0% area beyond 5 km and nearest distances under 5 km. In contrast, large portions of the northern and central rural interior lie 100% beyond 5 km from any mapped market, with nearest distances reaching 8 km to 14+ km while maintaining moderate-to-high dry-season NDVI (typically 0.45–0.63).

## Limitations
Because official administrative ward boundary polygons were not available, the pipeline constructs a 2,500 m regular grid clipped to a 2 km buffer around the settlement and market convex hull; consequently, ward names and joined population sums (`pop_csv_sum`) reflect nearest-settlement spatial assignment rather than exact administrative boundaries. Furthermore, `pct_beyond_5km` and `nearest_km` measure Euclidean straight-line distance rather than road-network travel time or transport cost, and northern cells extending past the `N06` SRTM tile boundary return missing (`NaN`) elevation values.

## Weekly work
- [Week 10](week-10/) GeoPandas
- [Week 11](week-11/) CRS and spatial operations
- [Week 12](week-12/) Rasters
- [Week 13](week-13/) Batch processing
- [Week 14](week-14/) Pipeline