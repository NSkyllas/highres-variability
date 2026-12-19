"""Sensitivity of dry spells and seasonal exposure to calendar definitions."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .download import ROOT
from .maps import export
from .metrics import cv
from .process import land


def longest(x, threshold):
    run = np.zeros(x.shape[1:], dtype="int16")
    peak = run.copy()
    for day in x:
        run = (run + 1) * (day < threshold)
        peak = np.maximum(peak, run)
    return np.where(np.isfinite(x).all(axis=0), peak, np.nan)


def temporal(x, dates, v):
    out = {}
    for name, months in {"mam": [3, 4, 5], "jja": [6, 7, 8], "son": [9, 10, 11],
                         "apr_sep": range(4, 10), "jan_feb": [1, 2], "dec": [12]}.items():
        sub = x[dates.month.isin(months)]
        out[name] = sub.sum(axis=0, dtype=float)
    if v == "pr":
        for mm in (.5, 1, 2):
            out[f"dry_{int(mm*10)}"] = longest(x, mm)
    else:
        out["gdd5"] = np.maximum(x-5, 0).sum(axis=0, dtype=float)
    return out


def cache(year, mask):
    dest = ROOT / f"seasonal/{year}.npz"
    if dest.exists():
        return
    dest.parent.mkdir(exist_ok=True)
    dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
    data = {}
    for v in ("tas", "pr"):
        x = np.empty((len(dates), mask.sum()), dtype="float32")
        for i, d in enumerate(dates):
            with np.load(ROOT/f"daily/{v}/{year}/{d.date()}.npz") as f:
                raw = f["raw"][mask]
            x[i] = raw.astype(float)/10 - (273.15 if v == "tas" else 0)
            x[i, raw == 65535] = np.nan
        for key, a in temporal(x, dates, v).items():
            data[f"{v}_{key}"] = a
        del x
    with np.load(ROOT/f"annual/{year}.npz") as f:
        np.testing.assert_array_equal(data["pr_dry_10"], f["dry"])
    tmp = dest.with_suffix(".tmp")
    with tmp.open("wb") as stream:
        np.savez_compressed(stream, **data)
    tmp.replace(dest)
    print(year, flush=True)


def summarize(years, mask, folder):
    data = {}
    for year in years:
        with np.load(ROOT/f"seasonal/{year}.npz") as f:
            for k in f.files:
                data.setdefault(k, []).append(f[k])
    values = {k: np.stack(v) for k, v in data.items()}
    for period, days in [("mam", 92), ("jja", 92), ("son", 91), ("apr_sep", 183), ("djf", None)]:
        if period == "djf":
            t = values["tas_dec"][:-1] + values["tas_jan_feb"][1:]
            rain = values["pr_dec"][:-1] + values["pr_jan_feb"][1:]
            days = np.array([59+31+int(pd.Timestamp(y, 1, 1).is_leap_year)
                             for y in years[1:]])[:, None]
        else:
            t, rain = values[f"tas_{period}"], values[f"pr_{period}"]
        temp = t/days
        layers = {"temp": temp.mean(0), "temp_sd": temp.std(0, ddof=1),
                  "rain": rain.mean(0), "rain_cv": cv(rain.std(0, ddof=1), rain.mean(0))}
        export(folder/period, years[1:] if period == "djf" else years, layers, mask)
    layers = {}
    for key in ("pr_dry_5", "pr_dry_10", "pr_dry_20", "tas_gdd5"):
        a = values[key]
        label = key.split("_", 1)[1]
        layers[label] = a.mean(0)
        layers[label+"_sd"] = a.std(0, ddof=1)
    export(folder/"sensitivity", years, layers, mask)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=1990)
    args = p.parse_args()
    years = list(range(args.start, 2020))
    mask = land()
    for year in years:
        cache(year, mask)
    summarize(years, mask, Path(f"results/{years[0]}-2019"))
