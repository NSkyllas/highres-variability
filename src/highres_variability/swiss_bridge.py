"""Dutch bridge between forecast extrema and extrema of hourly readings."""

import numpy as np
import pandas as pd

from .arco import series
from .grid_daily import weights
from .process import TRANSFORM
from .swiss_archive import CACHE, DATES, ROOT
from .swiss_checks import byyear, summarize
from .swiss_terrain import OUT


def build():
    s = pd.read_csv(OUT / "sites.csv", dtype={"station": str}).query("band=='NL'")
    g = (
        pd.read_csv(ROOT / "session4/sites.csv", dtype={"station": str})
        .set_index("station")
        .loc[s.station]
    )
    lon, lat = TRANSFORM @ (g.c.to_numpy() + 0.5, g.r.to_numpy() + 0.5)
    w = weights(lat, lon)
    hourly = series("t2m", 0).reshape(len(DATES), 24, -1)
    rows = []
    for v, fn in [("tasmin", np.min), ("tasmax", np.max)]:
        a = (w @ (fn(hourly, axis=1) - 273.15).T).T
        x = np.load(CACHE / f"combined-{v}.npy", mmap_mode="r")[:, s.index, :3]
        for label, j in [("CHELSA vs snapshot", 1), ("forecast vs snapshot", 2)]:
            for k, z in byyear(np.dstack([x[:, :, 0], x[:, :, j], a]), v).items():
                summarize(z, s.reset_index(drop=True), k, label, rows)
    pd.DataFrame(rows).to_csv(OUT / "bridge.csv", index=False, float_format="%.5f")


if __name__ == "__main__":
    build()
