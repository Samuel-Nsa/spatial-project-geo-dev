"""Reusable functions for the Month 3 pipeline."""
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask
from shapely.geometry import box


def load_layer(path, layer=None):
    """Read a vector layer, refusing one that is empty or has no CRS."""
    data = gpd.read_file(path, layer=layer)
    if data.empty:
        raise ValueError(f"{path} has no features")
    if data.crs is None:
        raise ValueError(f"{path} has no CRS; set it before running")
    return data


def load_points_from_csv(
    path, lon_col="longitude", lat_col="latitude", crs="EPSG:4326"
):
    """Turn a CSV with coordinate columns into a point layer with the given CRS."""
    table = pd.read_csv(path)
    missing = {lon_col, lat_col} - set(table.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    return gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(table[lon_col], table[lat_col]),
        crs=crs,
    )


def prepare(layer, crs):
    """Reproject a layer and repair any invalid geometry."""
    layer = layer.to_crs(crs)
    layer["geometry"] = layer.make_valid()
    return layer


def count_points(polygons, points, id_col, out_col):
    """Add a column counting the points inside each polygon, zeros included."""
    joined = gpd.sjoin(
        points[["geometry"]],
        polygons[[id_col, "geometry"]],
        how="inner",
        predicate="within",
    )
    counts = joined.groupby("index_right").size()
    result = polygons.copy()
    result[out_col] = result.index.map(counts).fillna(0).astype(int)
    return result


def nearest_distance_km(polygons, points, out_col):
    """Add the distance in km from each polygon's centre to the nearest point."""
    centres = polygons[["geometry"]].copy()
    centres["geometry"] = polygons.centroid
    nearest = gpd.sjoin_nearest(
        centres, points[["geometry"]], how="left", distance_col="d"
    )
    nearest = nearest[~nearest.index.duplicated(keep="first")]
    polygons[out_col] = (nearest["d"] / 1000).round(2)
    return polygons


def percent_beyond(polygons, points, distance_m, out_col):
    """Add the percentage of each polygon farther than distance_m from any point."""
    reach = points[["geometry"]].copy()
    reach["geometry"] = reach.buffer(distance_m)
    reach = reach.dissolve()
    outside = polygons.geometry.difference(reach.geometry.iloc[0])
    polygons[out_col] = (outside.area / polygons.area * 100).round(1)
    return polygons


def zonal_mean(polygons, raster_path, out_col, decimals=2):
    """Add the mean raster value inside each polygon, ignoring nodata."""
    with rasterio.open(raster_path) as src:
        shapes = polygons.to_crs(src.crs).geometry
        means = []
        for geom in shapes:
            try:
                cells, _ = mask(src, [geom], crop=True, filled=False)
                means.append(
                    float(cells.mean()) if cells.count() > 0 else np.nan
                )
            except ValueError:
                means.append(np.nan)
    polygons[out_col] = np.round(means, decimals)
    return polygons


def points_per_100_km2(polygons, count_col, area_col, out_col, decimals=2):
    """Compute point density per 100 square kilometers for each polygon."""
    safe_area = polygons[area_col].replace(0, np.nan)
    polygons[out_col] = ((polygons[count_col] / safe_area) * 100).round(decimals)
    return polygons


def points_to_grid_polygons(
    points, cell_size_m=2500, clip_points=None, buffer_m=2000, id_col="wardname"
):
    """Turn points into a clipped regular grid of polygons for area analysis."""
    all_pts = (
        gpd.GeoSeries(
            pd.concat([points.geometry, clip_points.geometry], ignore_index=True),
            crs=points.crs,
        )
        if clip_points is not None
        else points.geometry
    )
    boundary = all_pts.union_all().convex_hull.buffer(buffer_m)
    minx, miny, maxx, maxy = boundary.bounds

    xs = np.arange(minx, maxx, cell_size_m)
    ys = np.arange(miny, maxy, cell_size_m)
    boxes = [
        box(x, y, x + cell_size_m, y + cell_size_m)
        for x in xs
        for y in ys
    ]
    grid = gpd.GeoDataFrame({"geometry": boxes}, crs=points.crs)
    grid = grid[grid.intersects(boundary)].copy()
    grid["geometry"] = grid.geometry.intersection(boundary)
    grid = grid[~grid.is_empty].reset_index(drop=True)

    # Assign nearest settlement attributes so every grid cell has a valid wardname
    attr_cols = [c for c in points.columns if c != "geometry"]
    if attr_cols:
        nearest = gpd.sjoin_nearest(
            grid[["geometry"]],
            points[attr_cols + ["geometry"]],
            how="left",
        )
        nearest = nearest[~nearest.index.duplicated(keep="first")]
        for col in attr_cols:
            if col != "index_right":
                grid[col] = nearest[col].values

    if id_col not in grid.columns:
        grid[id_col] = [f"Cell_{i + 1}" for i in range(len(grid))]
    grid[id_col] = grid[id_col].fillna("Unassigned")
    return grid


def clean_name(name):
    """Make a place name comparable: no outer spaces, capitals, no hyphens."""
    return str(name).strip().upper().replace("-", " ")