"""Aggregate complete native-grid years and keep daily station extractions."""
import argparse
import json
import re

import numpy as np
import pandas as pd
import rasterio
from rasterio.features import geometry_mask
from rasterio.transform import from_origin, rowcol

from .download import ROOT, VARIABLES, COL, ROW, HEIGHT, WIDTH, url
from .metrics import annual

TRANSFORM = from_origin(-180.00013888885002, 83.99986041515001,
                        .0083333333, .0083333333) @ rasterio.Affine.translation(COL, ROW)
SHAPE = (HEIGHT, WIDTH)


def land():
    countries = json.loads((ROOT / "countries.json").read_text())["features"]
    nl = next(f["geometry"] for f in countries if f["properties"]["ADM0_A3"] == "NLD")
    lakes = json.loads((ROOT / "lakes.json").read_text())["features"]
    return (geometry_mask([nl], SHAPE, TRANSFORM, invert=True)
            & geometry_mask([f["geometry"] for f in lakes], SHAPE, TRANSFORM))


def stations(year):
    path = ROOT / f"knmi/{year}.txt"
    rows = []
    for line in path.read_text().splitlines():
        if re.match(r"^#\s+\d{3}\s+", line):
            _, number, lon, lat, altitude, name = line.split(maxsplit=5)
            r, c = rowcol(TRANSFORM, float(lon), float(lat))
            if 0 <= r < HEIGHT and 0 <= c < WIDTH:
                rows.append((int(number), float(lon), float(lat), name.strip(), r, c))
    return pd.DataFrame(rows, columns=["station", "lon", "lat", "name", "r", "c"])


def process(year, mask):
    dest = ROOT / f"annual/{year}.npz"
    dest.parent.mkdir(exist_ok=True)
    dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
    sites = stations(year)
    out = {"station": sites.station.values}
    for v in VARIABLES:
        x = np.empty((len(dates), mask.sum()), dtype="float32")
        sampled = np.empty((len(dates), len(sites)), dtype="float32")
        for i, d in enumerate(dates):
            path = ROOT / f"daily/{v}/{year}/{d.date()}.npz"
            with np.load(path) as cached:
                raw = cached["raw"]
                if raw.shape != SHAPE or cached["source"].item() != url(v, d):
                    raise ValueError(path)
            a = raw.astype("float32") / 10
            a[raw == 65535] = np.nan
            if v != "pr":
                a -= 273.15
            if np.nanmin(a) < (-60 if v != "pr" else 0) or np.nanmax(a) > (60 if v != "pr" else 1000):
                raise ValueError(f"Check range in {path}")
            x[i] = a[mask]
            sampled[i] = a[sites.r.values, sites.c.values]
        out.update(annual(x, v))
        out[v] = sampled
        del x
    temp = dest.with_suffix(".tmp")
    with temp.open("wb") as stream:
        np.savez_compressed(stream, **out)
    temp.replace(dest)
    print(year, mask.sum(), len(sites), {k: round(float(np.nanmean(out[k])), 2)
                                       for k in ("temp", "rain", "frost", "dry")}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("years", nargs="+", type=int)
    args = parser.parse_args()
    mask = land()
    for year in args.years:
        process(year, mask)
