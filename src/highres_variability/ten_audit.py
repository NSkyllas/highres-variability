"""Audit raw daily flags and verify every exported band against the calculation cache."""

import numpy as np
import pandas as pd
import rasterio
from .ten import CACHE, OUT, YEARS, WINDOWS, grid, STATS
from .ten_export import layers, cv


def build():
    records = []
    checks = []
    for c in ["CHE", "NLD"]:
        mask, tr = grid(c)
        folder = CACHE / c
        for year in YEARS:
            t, lo, hi = [
                np.load(folder / f"{v}-{year}.npy", mmap_mode="r")
                for v in ["tas", "tasmin", "tasmax"]
            ]
            inv = (lo > hi).sum(0)
            outside = ((t < lo) | (t > hi)).sum(0)
            for i, d in enumerate(pd.date_range(f"{year}-01-01", f"{year}-12-31")):
                if inv[i] or outside[i] >= mask.sum() * 0.01:
                    records.append(
                        dict(
                            country=c,
                            date=d.date(),
                            inversions=inv[i],
                            mean_outside=outside[i],
                            pixels=mask.sum(),
                        )
                    )
            del t, lo, hi
        data = np.load(folder / "summary.npy", mmap_mode="r")
        for w in WINDOWS:
            with (
                rasterio.Env(GDAL_CACHEMAX=16000000),
                rasterio.open(folder / "atlas" / f"{w}.tif") as f,
            ):
                assert f.transform.almost_equals(tr) and f.crs.to_epsg() == 4326
                rows = [r for r in layers() if r["window"] == w]
                assert len(rows) == f.count
                for r in rows:
                    j = r["band"]
                    assert f.descriptions[j - 1] == r["name"]
                    x = f.read(j)
                    assert (x[~mask] == -9999).all()
                    a = data[r["index"]]
                    b = cv(a[1], a[0]) if r["stat"] == "cv" else a[STATS.index(r["stat"])]
                    np.testing.assert_allclose(
                        x[mask], np.where(np.isfinite(b), b, -9999), rtol=1e-6
                    )
                checks.append(dict(country=c, file=w, bands=f.count, cells=mask.sum()))
    pd.DataFrame(records).to_csv(OUT / "flagged-dates.csv", index=False)
    pd.DataFrame(checks).to_csv(OUT / "verified.csv", index=False)


if __name__ == "__main__":
    build()
