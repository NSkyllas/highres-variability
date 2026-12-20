"""Measure archive differences on the Dutch ERA5 grid using UTC calendar days."""
import calendar
from pathlib import Path

import numpy as np
import pandas as pd

from .earthhub import CACHE, FIELDS
from .era5 import ROOT, jobs, request_info


def year_values(folder, field, year):
    paths = [folder/str(year-1)/f"{year-1}-12-16_{field}.npz"]
    for job in jobs([year]):
        if job[-1] == field:
            paths.append(folder/str(year)/f"{request_info(*job)[0]}_{field}.npz")
    if not all(p.is_file() for p in paths):
        return None
    parts = []
    for path in paths:
        with np.load(path) as data:
            parts.append(data["hourly"].reshape(-1, 14, 19))
    parts[0] = parts[0][-6:]
    return np.concatenate(parts)[:-6].reshape(365+calendar.isleap(year), 24, 14, 19)


def frost_changes(a, b):
    u, v = (x.min(axis=1) < 273.15 for x in (a, b))
    n = len(u)-184
    dates = [np.where(x[:n], np.arange(n)[:, None, None], -1).max(axis=0) for x in (u, v)]
    d, e = dates
    paired = (d >= 0) & (e >= 0)
    return dict(cell_days=u.size, changed_days=(u != v).sum(),
                net_days=int(u.sum())-int(v.sum()), paired_dates=paired.sum(),
                changed_dates=((d != e) & paired).sum(), one_missing=((d < 0) != (e < 0)).sum(),
                largest_shift=np.max(abs(d-e)[paired], initial=0))


def compare():
    for field in FIELDS:
        for year in range(1990, 2020):
            a = year_values(CACHE/"windows", field.upper(), year)
            if a is None:
                raise ValueError(f"Missing Earth Data Hub windows for {field} {year}")
            b = year_values(ROOT/"era5", field.upper(), year)
            if b is None:
                continue
            error = np.abs(a-b)
            row = dict(field=field, year=year, hours=len(a)*24,
                       mean_abs_K=error.mean(), max_abs_K=error.max())
            if field == "mn2t":
                row.update(frost_changes(a, b))
            yield row


if __name__ == "__main__":
    folder = Path("results/era5/earthhub")
    folder.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(compare()).to_csv(folder/"precision.csv", index=False)
