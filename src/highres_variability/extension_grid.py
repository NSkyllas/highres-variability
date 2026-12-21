"""Reconstruct strict annual fields from the two existing daily CHELSA caches."""

import numpy as np
import pandas as pd
from .extension_archive import CACHE, ROOT, wait_for_ram


def native(country, y):
    dst = CACHE / f"{country}-{y}.npz"
    if dst.exists():
        return
    wait_for_ram(2048)
    dates = pd.date_range(f"{y}-01-01", f"{y}-12-31")
    fields = {}
    for v in ["tasmin", "tasmax", "pr"]:
        for k, d in enumerate(dates):
            name = f"{v}/{y}/{d.date()}"
            if country == "NLD":
                with np.load(ROOT / f"daily/{name}.npz") as f:
                    a = f["raw"]
            else:
                a = np.load(ROOT / f"session7/{name}.npy")
            if k == 0:
                total = np.zeros(a.shape, "i4")
                missing = np.zeros(a.shape, bool)
            total += a
            missing |= a == 65535
        z = total.astype(float) / 10
        z[missing] = np.nan
        fields[v] = z if v == "pr" else z / len(dates) - 273.15
    np.savez(dst, **fields)
    print(dst.name, flush=True)


if __name__ == "__main__":
    for y in range(1990, 2020):
        for c in ["CHE", "NLD"]:
            native(c, y)
