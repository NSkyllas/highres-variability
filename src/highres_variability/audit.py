"""Audit cached daily inputs and read back the derived Dutch grids."""
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio

from .download import ROOT, VARIABLES, url
from .process import SHAPE, TRANSFORM, land


def verify_day(path, variable, date):
    with np.load(path) as f:
        source, tag = f["source"].item(), f["etag"].item()
        raw = f["raw"]
        if not tag or source != url(variable, date) or raw.shape != SHAPE or raw.dtype != np.uint16:
            raise ValueError(f"Unexpected cache metadata in {path}")
        return raw, source, tag, int(f["transferred"])


def inventory(folder, mask):
    rows = []
    for year in range(1990, 2020):
        dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
        for variable in VARIABLES:
            digest = hashlib.sha256()
            low, high, missing, size = 65535, 0, 0, 0
            for date in dates:
                path = ROOT / f"daily/{variable}/{year}/{date.date()}.npz"
                raw, source, tag, n = verify_day(path, variable, date)
                digest.update(f"{source}\t{tag}\n".encode())
                values = raw[mask]
                missing += int((values == 65535).sum())
                low, high = min(low, values.min()), max(high, values.max())
                size += n
            rows.append(dict(year=year, variable=variable, days=len(dates),
                             missing_land_values=missing, raw_min=low, raw_max=high,
                             response_bytes=size, source_etag_sha256=digest.hexdigest()))
    pd.DataFrame(rows).to_csv(folder/"inventory.csv", index=False)


def check_layers(folder, mask):
    paths = sorted(folder.rglob("*.tif"))
    if not paths:
        raise ValueError("No GeoTIFFs found")
    for path in paths:
        with rasterio.open(path) as ds:
            if (ds.shape != SHAPE or ds.transform != TRANSFORM or ds.crs.to_epsg() != 4326
                    or not ds.units[0] or ds.descriptions[0] != path.stem):
                raise ValueError(f"Incorrect grid or missing metadata in {path}")
            np.testing.assert_array_equal(np.isfinite(ds.read(1)), mask)
            if int(ds.tags()["valid_years"]) != (29 if path.parent.name == "djf" else 30):
                raise ValueError(f"Unexpected period in {path}")
    print(f"Checked {len(paths)} GeoTIFFs covering {mask.sum()} cells", flush=True)


if __name__ == "__main__":
    folder = Path("results/1990-2019")
    mask = land()
    check_layers(folder, mask)
    inventory(folder, mask)
