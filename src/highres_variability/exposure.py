"""Common daily-to-seasonal reductions for Session 4."""

from pathlib import Path
import numpy as np
import pandas as pd
from .download import ROOT, VARIABLES
from .grid_daily import WORK, YEARS
from .process import land, stations
from .metrics import annual
from .validate import paired
from .frost import last_frost
from .arco import series
from .session_two import calendar_days
from .precision import year_values
from .earthhub import CACHE
from .attribution import aggregate
from .era5 import LAT, LON
from .network import cell

OUT = Path("results/session-4")
DATA = ROOT / "session4"
SEASONS = dict(mam=(3, 4, 5), jja=(6, 7, 8), son=(9, 10, 11), apr_sep=tuple(range(4, 10)))


def reduce_daily(x, v, dates, previous=None):
    out = {}

    def add(a, period):
        stats = annual(a, v)
        if v == "tas":
            stats["gdd5"] = np.maximum(a - 5, 0).sum(axis=0, dtype=float)
        out.update({period + "_" + k: y for k, y in stats.items()})

    add(x, "annual")
    if v == "tasmin":
        last = last_frost(x, dates)[0]
        offset = (dates - pd.Timestamp(dates[0].year, 3, 1)).days.to_numpy()
        second = dates.month >= 7
        first = np.where(x[second] < 0, offset[second, None], np.inf).min(axis=0)
        out["annual_last"] = last
        out["annual_ffp"] = np.where(
            np.isfinite(first) & np.isfinite(x).all(axis=0), first - last - 1, np.nan
        )
    for period, months in SEASONS.items():
        add(x[dates.month.isin(months)], period)
    if previous is not None:
        add(np.concatenate([previous, x[dates.month <= 2]]), "djf")
    return out


def make():
    DATA.mkdir(exist_ok=True, parents=True)
    mask = land()
    sites = stations(2019)
    keep = mask[sites.r, sites.c]
    sites = sites[keep]
    sites.to_csv(DATA / "sites.csv", index=False)
    r = np.rint((LAT[0] - cell(sites.lat.to_numpy())) * 4).astype(int)
    c = np.rint((cell(sites.lon.to_numpy()) - LON[0]) * 4).astype(int)
    previous = {}
    for v in VARIABLES:
        hourly = series({"tas": "t2m", "pr": "tp"}[v]) if v in ("tas", "pr") else None
        for year in YEARS:
            dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
            a = np.empty((len(dates), mask.sum()), "f4")
            for i, d in enumerate(dates):
                with np.load(ROOT / f"daily/{v}/{year}/{d.date()}.npz") as f:
                    raw = f["raw"][mask]
                if (raw == 65535).any():
                    raise ValueError(d)
                a[i] = raw.astype("f4") / 10 - (0 if v == "pr" else 273.15)
            native = (
                calendar_days(hourly, year, {"tas": "t2m", "pr": "tp"}[v])
                if hourly is not None
                else aggregate(
                    year_values(CACHE / "windows", {"tasmin": "MN2T", "tasmax": "MX2T"}[v], year), v
                )
            )
            obs = next(x for var, x, _ in paired(year) if var == v)
            for name, x in [
                ("chelsa", a),
                ("era", np.load(WORK / f"{v}-{year}.npy", mmap_mode="r")),
                ("station", obs[:, keep]),
                ("native", native[:, r, c]),
            ]:
                result = reduce_daily(x, v, dates, previous.get(name) if year > 1990 else None)
                previous[name] = x[-31:].copy()
                np.savez(DATA / f"{name}-{v}-{year}.npz", **result)
            print(v, year, flush=True)


if __name__ == "__main__":
    make()
