"""Equal-area sampling of land and terrain for the station-network screen."""

import json
import numpy as np
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from rasterio.warp import transform, transform_geom
import requests
from .swiss import CACHE
from .download import ROOT
from .memory import wait_for_ram

BOUNDS = {
    "NLD": (3, 50.6, 7.4, 53.7),
    "CHE": (5.8, 45.7, 10.6, 47.9),
    "AUT": (9.4, 46.3, 17.3, 49.2),
}


def land_points(code):
    wait_for_ram(2048)
    countries = json.loads((ROOT / "countries.json").read_text())["features"]
    boundary = next(f["geometry"] for f in countries if f["properties"]["ADM0_A3"] == code)
    del countries
    west, south, east, north = BOUNDS[code]
    x, y = transform(4326, 3035, [west, west, east, east, 10], [south, north, south, north, south])
    step = 2000
    left, top = np.floor(min(x) / step) * step - 20000, np.ceil(max(y) / step) * step + 20000
    tr = from_origin(left, top, step, step)
    shape = (int((top - min(y) + 24000) / step), int((max(x) - left + 24000) / step))
    mask = geometry_mask([transform_geom(4326, 3035, boundary)], shape, tr, invert=True)
    lakes = json.loads((ROOT / "lakes.json").read_text())["features"]
    rows, cols = np.where(mask)
    xx, yy = tr * (cols + 0.5, rows + 0.5)
    lon, lat = transform(3035, 4326, xx, yy)
    import shapely
    from shapely.geometry import shape as geometry

    points = shapely.points(lon, lat)
    water = np.zeros(len(points), bool)
    box = shapely.box(west, south, east, north)
    for f in lakes:
        lake = geometry(f["geometry"])
        if lake.intersects(box):
            water |= shapely.contains(lake, points)
    return np.column_stack([xx, yy, lon, lat])[~water]


def terrain(code):
    points = land_points(code)
    lon, lat = points[:, 2:].T
    tiles = ROOT / "grid-comparison/dem"
    tiles.mkdir(exist_ok=True, parents=True)
    elev = np.full(len(points), np.nan)
    keys = set(zip(np.floor(lat).astype(int), np.floor(lon).astype(int)))
    for y, x in sorted(keys):
        wait_for_ram(2048)
        key = f"Copernicus_DSM_COG_30_N{y:02}_00_E{x:03}_00_DEM"
        path = tiles / f"{key}.tif"
        if not path.exists():
            with requests.get(
                f"https://copernicus-dem-90m.s3.amazonaws.com/{key}/{key}.tif",
                stream=True,
                timeout=60,
            ) as r:
                r.raise_for_status()
                tmp = path.with_suffix(".part")
                with tmp.open("wb") as stream:
                    for part in r.iter_content(262144):
                        stream.write(part)
                tmp.replace(path)
        with rasterio.open(path) as src:
            b = src.bounds
            ix = (lon >= b.left) & (lon < b.right) & (lat > b.bottom) & (lat <= b.top)
            rr, cc = rasterio.transform.rowcol(src.transform, lon[ix], lat[ix])
            elev[ix] = src.read(1, masked=True)[rr, cc].filled(np.nan)
        print(code, y, x, ix.sum(), flush=True)
    np.savez(CACHE / f"{code}.npz", points=points, elevation=elev)
    print(code, len(points), "missing terrain", np.isnan(elev).sum(), flush=True)


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True, parents=True)
    with rasterio.Env(GDAL_CACHEMAX=32000000):
        for code in BOUNDS:
            terrain(code)
