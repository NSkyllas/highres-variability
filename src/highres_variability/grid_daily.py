"""Interpolate daily ERA5 to actual CHELSA cell centres before calculating exposures."""

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from .arco import series
from .attribution import aggregate
from .earthhub import CACHE
from .era5 import LAT, LON, ROOT
from .frost import last_frost
from .metrics import annual
from .precision import year_values
from .process import TRANSFORM, land
from .session_two import calendar_days

WORK = ROOT / "grid-comparison"
YEARS = range(1990, 2020)


def weights(lat, lon):
    y = (LAT[0] - lat) * 4
    x = (lon - LON[0]) * 4
    if y.min() < 0 or x.min() < 0 or y.max() > len(LAT) - 1 or x.max() > len(LON) - 1:
        raise ValueError("Outside ERA5 grid")
    r = np.minimum(y.astype(int), len(LAT) - 2)
    c = np.minimum(x.astype(int), len(LON) - 2)
    f, g = y - r, x - c
    ix = r * len(LON) + c
    ids = ix[:, None] + [0, 1, len(LON), len(LON) + 1]
    w = np.column_stack(((1 - f) * (1 - g), (1 - f) * g, f * (1 - g), f * g))
    return csr_matrix(
        (w.ravel(), ids.ravel(), np.arange(0, 4 * len(x) + 1, 4)),
        shape=(len(x), len(LAT) * len(LON)),
    )


def centres(mask):
    rows, cols = np.where(mask)
    lon, lat = TRANSFORM * (cols + 0.5, rows + 0.5)
    return lat, lon


def build():
    WORK.mkdir(exist_ok=True, parents=True)
    mask = land()
    lat, lon = centres(mask)
    W = weights(lat, lon)
    np.savez(WORK / "grid.npz", mask=mask, lat=lat, lon=lon)
    temp, rain = series("t2m"), series("tp")
    for year in YEARS:
        path = WORK / f"{year}.npz"
        dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
        result = {}
        for var, code in [("tasmin", "MN2T"), ("tasmax", "MX2T"), ("tas", "t2m"), ("pr", "tp")]:
            if var in ("tas", "pr"):
                daily = calendar_days(temp if var == "tas" else rain, year, code)
            else:
                daily = aggregate(year_values(CACHE / "windows", code, year), var)
            a = (W @ daily.reshape(len(dates), -1).T).T.copy()
            if not np.isfinite(a).all():
                raise ValueError((year, var))
            result.update(annual(a, var))
            if var == "tasmin":
                result["last"] = last_frost(a, dates)[0]
                first = dates[dates.month <= 6]
                b = np.empty((len(first), mask.sum()), dtype="f4")
                for i, d in enumerate(first):
                    with np.load(ROOT / f"daily/tasmin/{year}/{d.date()}.npz") as f:
                        raw = f["raw"][mask]
                    if (raw == 65535).any():
                        raise ValueError(d)
                    b[i] = raw.astype("f4") / 10 - 273.15
                result["chelsa_last"] = last_frost(b, first)[0]
                del b
            np.save(WORK / f"{var}-{year}.npy", a.astype("f4"))
            del a
        np.savez(path, **result)
        print(year, mask.sum(), flush=True)


if __name__ == "__main__":
    build()
