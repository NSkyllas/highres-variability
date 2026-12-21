"""Pack daily native-grid land pixels into resumable year files."""

from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from rasterio.features import geometry_mask
from .download import ROOT
from .process import TRANSFORM, land
from .swiss_archive import GRID, H, W
from .memory import wait_for_ram

CACHE = ROOT / "s10"
OUT = Path("results/session-10")
YEARS = range(1990, 2020)


def grid(c):
    if c == "NLD":
        return land(), TRANSFORM
    countries = json.loads((ROOT / "countries.json").read_text())["features"]
    poly = next(f["geometry"] for f in countries if f["properties"]["ADM0_A3"] == "CHE")
    lakes = json.loads((ROOT / "lakes.json").read_text())["features"]
    return geometry_mask([poly], (H, W), GRID, invert=True) & geometry_mask(
        [f["geometry"] for f in lakes], (H, W), GRID
    ), GRID


def pack(c, v):
    mask, _ = grid(c)
    folder = CACHE / c
    folder.mkdir(exist_ok=True, parents=True)
    for y in YEARS:
        path = folder / f"{v}-{y}.npy"
        if path.exists():
            continue
        dates = pd.date_range(f"{y}-01-01", f"{y}-12-31")
        wait_for_ram(2048)
        out = np.empty((len(dates), mask.sum()), "u2")
        for i, d in enumerate(dates):
            name = f"{v}/{y}/{d.date()}"
            if c == "CHE":
                a = np.load(ROOT / f"session7/{name}.npy")
            else:
                with np.load(ROOT / f"daily/{name}.npz") as f:
                    a = f["raw"]
            assert a.shape == mask.shape and a.dtype == "uint16"
            out[i] = a[mask]
        tmp = path.with_suffix(".tmp")
        with tmp.open("wb") as f:
            np.save(f, out.T.copy())
        tmp.replace(path)
        print(c, v, y, out.shape, (out == 65535).sum(), flush=True)
        del out


if __name__ == "__main__":
    for c in ["CHE", "NLD"]:
        pack(c, sys.argv[1])
