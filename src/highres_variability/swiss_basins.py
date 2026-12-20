"""Recalculate Swiss station coverage while holding out each level-6 catchment."""

from zipfile import ZipFile

import numpy as np
import pandas as pd
import shapefile
import shapely

from .swiss_archive import CACHE, ROOT, sites
from .swiss_reference import get
from .swiss_terrain import OUT
from .terrain_support import supported


def build():
    path = CACHE / "basins.zip"
    get(("https://data.hydrosheds.org/file/hydrobasins/standard/hybas_eu_lev01-12_v1c.zip", path))
    name = "hybas_eu_lev06_v1c"
    with ZipFile(path) as archive:
        for ext in (".shp", ".dbf", ".shx"):
            archive.extract(name + ext, CACHE)
    s = sites()
    with np.load(ROOT / "session6/CHE.npz") as f:
        p, h = f["points"], f["elevation"]
    x = np.r_[p[:, 2], s.lon]
    y = np.r_[p[:, 3], s.lat]
    ids = np.zeros(len(x), dtype="int64")
    with shapefile.Reader(str(CACHE / (name + ".shp"))) as reader:
        for rec in reader.iterShapeRecords(bbox=(5.5, 45.5, 11, 48)):
            shape = shapely.geometry.shape(rec.shape.__geo_interface__)
            ids[shapely.intersects_xy(shape, x, y)] = rec.record["HYBAS_ID"]
    assert ids.min() > 0
    points, stations = ids[: len(p)], ids[len(p) :]
    base = supported(p, h, s) <= 250
    held = np.zeros_like(base)
    for code in np.unique(points):
        ix = points == code
        held[:, ix] = supported(p[ix], h[ix], s[stations != code]) <= 250
    rows = []
    for band, mask in [
        ("all", np.isfinite(h)),
        ("low", h < 500),
        ("middle", (h >= 500) & (h < 1000)),
        ("high", h >= 1000),
    ]:
        rows.append(
            {
                "band": band,
                "catchments": len(np.unique(points[mask])),
                "points": mask.sum(),
                "base": base[:, mask].mean(),
                "held": held[:, mask].mean(),
            }
        )
    pd.DataFrame(rows).to_csv(OUT / "coverage.csv", index=False, float_format="%.5f")
    pd.DataFrame({"station": s.station, "basin": stations}).to_csv(OUT / "basins.csv", index=False)


if __name__ == "__main__":
    build()
