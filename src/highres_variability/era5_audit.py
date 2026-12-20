"""Verify every cached ERA5 window needed for the requested comparison."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .era5 import FIELDS, LAT, LON, ROOT, jobs, request_info


def verify(job, root):
    year, _, _, field = job
    start, days, url = request_info(*job)
    path = root / f"era5/{year}/{start}_{field}.npz"
    with np.load(path) as data:
        if data["source"].item() != url:
            raise ValueError(f"Unexpected source in {path}")
        values = data["hourly"]
        if values.shape != (days, 24, len(LAT), len(LON)) or values.dtype != np.float32:
            raise ValueError(f"Unexpected hourly array in {path}")
        if not np.isfinite(values).all():
            raise ValueError(f"Nonfinite values in {path}")
        return days, float(values.min()), float(values.max())


def inventory(years, minimum_only=False, root=ROOT):
    rows = []
    for year in sorted(set(years)):
        for field in (["MN2T"] if minimum_only else FIELDS):
            group = [job for job in jobs([year]) if job[3] == field]
            if field != "VAR_2T":
                verify((year-1, 12, 16, field), root)
            chunks = [verify(job, root) for job in group]
            rows.append(dict(year=year, field=field, files=len(group),
                             hours=24*sum(x[0] for x in chunks),
                             minimum=min(x[1] for x in chunks), maximum=max(x[2] for x in chunks)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", type=int, nargs="+", default=range(1990, 2020))
    parser.add_argument("--minimum-only", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    table = inventory(args.years, args.minimum_only)
    args.output.mkdir(exist_ok=True, parents=True)
    table.to_csv(args.output/"coverage.csv", index=False)
    print(table.groupby("field").hours.sum())
