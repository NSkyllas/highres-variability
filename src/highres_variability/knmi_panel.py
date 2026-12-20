"""Fixed quarterly diagnostic, using only complete four-variable dates."""

import numpy as np
import pandas as pd
from .grid_check import geometry, sample
from .knmi_grids import ARCHIVE, filename, PRODUCTS, nc
from .exposure import ROOT, WORK, OUT, VARIABLES


def run(last=1994):
    mask, p = geometry()
    records = []
    for year in range(1990, last + 1):
        for month in (1, 4, 7, 10):
            date = pd.Timestamp(year, month, 15)
            for k, v in zip(PRODUCTS, VARIABLES, strict=True):
                with np.load(ROOT / f"daily/{v}/{year}/{date.date()}.npz") as f:
                    c = f["raw"][mask].astype(float) / 10 - (0 if v == "pr" else 273.15)
                e = np.load(WORK / f"{v}-{year}.npy", mmap_mode="r")[date.day_of_year - 1].astype(
                    float
                )
                with nc.Dataset(ARCHIVE / k / filename(k, date)) as ds:
                    for order in (0, 1):
                        o = sample(ds, p, order)
                        ok = np.isfinite(o + c + e)
                        row = dict(date=date.date(), product=k, order=order, cells=ok.sum())
                        for name, a in [("chelsa", c), ("era", e)]:
                            diff = (a - o)[ok]
                            row[name + "_mae"] = abs(diff).mean()
                            row[name + "_bias"] = diff.mean()
                        row["av"] = row["era_mae"] - row["chelsa_mae"]
                        records.append(row)
    pd.DataFrame(records).to_csv(
        OUT / f"knmi-panel-1990-{last}.csv", index=False, float_format="%.6f"
    )


if __name__ == "__main__":
    run()
