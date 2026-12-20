"""Find out how the ERA5 day definition affects agreement with CHELSA."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .attribution import CODES, aggregate, files, sample
from .download import ROOT
from .process import land, stations
from .validate import paired


def daily_window(hourly, v, start):
    """Use identical interior days for all offsets, avoiding year wraparound."""
    n = len(hourly)
    flat = hourly.reshape(-1, *hourly.shape[2:])
    begin = 24 + start - 6
    subset = flat[begin:begin + 24*(n-2)].reshape(n-2, 24, *hourly.shape[2:])
    return aggregate(subset, v)


def load_year(year, v):
    paths = files(year, CODES[v])
    if not all(p.is_file() for p in paths):
        return None
    data = []
    for path in paths:
        with np.load(path) as f:
            data.append(f["hourly"])
    return np.concatenate(data)


def scan(year, mask, minimum_only=False):
    sites = stations(year)
    inside = mask[sites.r, sites.c]
    for v, obs, c in paired(year):
        if v == "tas" or (minimum_only and v != "tasmin"):
            continue
        x = load_year(year, v)
        if x is None:
            continue
        c, obs = c[1:-1], obs[1:-1]
        ok = np.isfinite(obs+c).all(axis=0) & inside
        for start in range(-3, 10):
            a = daily_window(x, v, start)
            for method in ("nearest", "linear"):
                e = sample(a, sites, method)
                for target, ref in [("CHELSA", c), ("KNMI", obs)]:
                    mae = np.abs(e[:, ok]-ref[:, ok]).mean(axis=0)
                    yield dict(year=year, variable=v, method=method, target=target,
                               start_utc=start, stations=ok.sum(), days=len(c),
                               median_mae=np.median(mae), mean_mae=mae.mean())


def report(years, folder, minimum_only=False):
    mask = land()
    rows = pd.DataFrame(r for y in years for r in scan(y, mask, minimum_only))
    folder.mkdir(exist_ok=True, parents=True)
    rows.to_csv(folder/"timing_by_year.csv", index=False, float_format="%.6f")
    averages = rows.groupby(["variable", "method", "target", "start_utc"]).agg(
        years=("year", "size"), mae=("mean_mae", "mean")).reset_index()
    averages.to_csv(folder/"timing.csv", index=False, float_format="%.6f")
    print(averages[(averages.method == "linear") & averages.start_utc.isin([0, 6])])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--years", type=int, nargs="+", default=range(1990, 2020))
    p.add_argument("--output", type=Path, default=Path("results/era5"))
    p.add_argument("--minimum-only", action="store_true")
    args = p.parse_args()
    report(args.years, args.output, args.minimum_only)
