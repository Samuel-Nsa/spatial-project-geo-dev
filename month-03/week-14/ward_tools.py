"""Reusable functions for the Month 3 pipeline."""
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask


def load_layer(path, layer=None):
    """Read a vector layer, refusing one that is empty or has no CRS."""
    data = gpd.read_file(path, layer=layer)
    if data.empty:
        raise ValueError(f"{path} has no features")
    if data.crs is None:
        raise ValueError(f"{path} has no CRS; set it before running")
    return data


def load_points_from_csv(path, lon_col="longitude", lat_col="latitude"):
    """Turn a CSV with coordinate columns into a point layer in EPSG:4326."""
    table = pd.read_csv(path)
    missing = {lon_col, lat_col} - set(table.columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")
    return gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(table[lon_col], table[lat_col]),
        crs="EPSG:4326",
    )


def prepare(layer, crs):
    """Reproject a layer and repair any invalid geometry."""
    layer = layer.to_crs(crs)
    layer["geometry"] = layer.make_valid()
    return layer


def count_points(polygons, points, id_col, out_col):
    """Add a column counting the points inside each polygon, zeros included."""
    joined = gpd.sjoin(
        points, polygons[[id_col, "geometry"]], how="inner", predicate="within"
    )
    counts = joined.groupby(id_col).size().rename(out_col).reset_index()
    result = polygons.merge(counts, on=id_col, how="left")
    result[out_col] = result[out_col].fillna(0).astype(int)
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
            cells, _ = mask(src, [geom], crop=True, filled=False)
            means.append(float(cells.mean()) if cells.count() > 0 else np.nan)
    polygons[out_col] = np.round(means, decimals)
    return polygons


def clean_name(name):
    """Make a place name comparable: no outer spaces, capitals, no hyphens."""
    return str(name).strip().upper().replace("-", " ")