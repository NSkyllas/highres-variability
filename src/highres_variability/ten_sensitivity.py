"""Cross-check earlier maps and quantify the impact of the flagged 2007 grids."""

import numpy as np
import pandas as pd
from .ten import CACHE, OUT, YEARS, FIELDS
from .download import ROOT


def build():
    rows = []
    for c in ["CHE", "NLD"]:
        folder = CACHE / c
        data = np.load(folder / "summary.npy", mmap_mode="r")
        for v, k in [("tasmin", "cold"), ("tasmax", "hot"), ("tasmin", "frost")]:
            values = []
            for year in YEARS:
                a = np.load(folder / f"{v}-{year}.npy", mmap_mode="r")
                if k == "frost":
                    z = (a < 2731.5).sum(1)
                else:
                    z = (a.min(1) if k == "cold" else a.max(1)) / 10 - 273.15
                values.append(z)
            x = np.stack(values)
            for i, stat in enumerate(["mean", "sd"]):
                ref = data[FIELDS.index(("annual", k)), i]

                def calc(z):
                    return z.mean(0) if not i else z.std(0, ddof=1)

                np.testing.assert_allclose(calc(x), ref, atol=0.00005)
                delta = abs(calc(x[np.array(list(YEARS)) != 2007]) - ref)
                rows.append(
                    dict(
                        country=c,
                        metric=k,
                        stat=stat,
                        median=np.median(delta),
                        p95=np.percentile(delta, 95),
                        maximum=delta.max(),
                    )
                )
        if c == "NLD":
            for key in ["temp", "rain", "frost", "dry", "hot", "rx1", "rx5", "cold"]:
                raw = np.stack(
                    [np.load(ROOT / f"annual/{year}.npz")[key] for year in YEARS]
                ).astype(float)
                ref = data[FIELDS.index(("annual", key))]
                np.testing.assert_allclose(raw.mean(0), ref[0], atol=0.001)
                np.testing.assert_allclose(raw.std(0, ddof=1), ref[1], atol=0.001)
                print(key, "verified", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "omit-2007.csv", index=False, float_format="%.6f")


if __name__ == "__main__":
    build()
