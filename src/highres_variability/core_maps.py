"""Iteration 2 maps of the core set and the bioclimatic variables from CHELSA daily, for the
Netherlands and Switzerland (the regions with CHELSA grids in the cache).

Netherlands: yearly core metrics from Session 1's land-cell values (`annual/`, built with the same
`metrics.annual`); limits and monthly inputs from one pass over the daily grids (`daily/`).
Switzerland: the packed land-pixel daily files of Session 10 (`s10/CHE/{var}-{year}.npy`), one
variable at a time, so that each can be copied, processed and deleted in turn.

Temperature metrics, the hot-day limit and all bioclimatic variables leave out the years of known
CHELSA faults (2007; and 2002 and 2016 in Switzerland). Mean temperature is CHELSA `tas`, as in the
core set; the station scores use the midpoint because French stations lack a daily mean.

Run from the repository root:
  python -m src.highres_variability.core_maps NLD
  python -m src.highres_variability.core_maps CHE tasmin   # one Swiss variable (tas, tasmin, tasmax, pr)
  python -m src.highres_variability.core_maps CHE          # combine the four Swiss variables
"""
import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio

from . import bioclim, core, metrics
from .download import ROOT
from .process import SHAPE, TRANSFORM, land
from .swiss_archive import GRID, H, W
from .ten import DATES
from .ten_cache import grid as swiss_grid

YEARS = np.arange(1990, 2020)
TEMPERATURE = {"temp", "hot", "cold", "frost"}
VARIABLE_METRICS = {"tas": ["temp"], "tasmin": ["cold", "frost"], "tasmax": ["hot"], "pr": ["rain", "rx1", "dry"]}
NAMES = {"temp": "mean temperature (°C)", "rain": "annual rain (mm)", "hot": "hottest day (°C)", "cold": "coldest night (°C)",
         "rx1": "wettest day (mm)", "frost": "frost days", "dry": "longest dry spell (days)"}
CHUNK = 6000
REGION = {
    "NLD": dict(name="Netherlands", faulty=(2007,), shape=SHAPE, transform=TRANSFORM),
    "CHE": dict(name="Switzerland", faulty=(2002, 2007, 2016), shape=(H, W), transform=GRID),
}


def out_folder(c):
    return Path(f"results/iteration-2/maps-{c}")


def mask_of(c):
    return land() if c == "NLD" else swiss_grid("CHE")[0]


def to_values(raw, v):
    a = raw.astype("f4") / 10
    a[raw == 65535] = np.nan
    return a - 273.15 if v != "pr" else a


def percentile_chunks(parts, q, wet=False):
    """Per-cell percentile over a list of days x cells arrays (stored as float16 to save memory), in chunks of cells."""
    out = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for k in range(0, parts[0].shape[1], CHUNK):
            b = np.concatenate([a[:, k : k + CHUNK] for a in parts]).astype("f4")
            if wet:
                b = np.where(b >= 1, b, np.nan)
            out.append(np.nanpercentile(b, q, axis=0))
    return np.concatenate(out)


# ---------------------------------------------------------------- per-variable work

def variable(c, v, days_cells):
    """Yearly metrics (cells x 30), monthly values (cells x 30 x 12) and limit of one variable.

    `days_cells(y)` returns the decoded days x cells array of year y."""
    faulty = REGION[c]["faulty"]
    yearly = {m: [] for m in VARIABLE_METRICS[v]}
    monthly, summer, wet = [], [], []
    for y in YEARS:
        a = days_cells(y)
        days = pd.date_range(f"{y}-01-01", f"{y}-12-31")
        found = metrics.annual(a, v)
        for m in VARIABLE_METRICS[v]:
            yearly[m].append(found[m].astype("f4"))
        if v != "tas":
            first = np.flatnonzero(days.day == 1)
            s = np.add.reduceat(a, first, 0)
            monthly.append((s / np.diff(np.append(first, len(days)))[:, None] if v != "pr" else s).T)  # cells x 12
        if v == "tasmax" and y not in faulty:
            summer.append(a[np.isin(days.month, range(4, 10))].astype("f2"))
        if v == "pr":
            wet.append(a.astype("f2"))
    out = {m: np.stack(q, 1) for m, q in yearly.items()}
    if monthly:
        out["monthly"] = np.stack(monthly, 1)  # cells x 30 x 12
    if summer:
        out["hot_limit"] = percentile_chunks(summer, 90)
    if wet:
        out["heavy_limit"] = percentile_chunks(wet, 95, wet=True)
    return out


def swiss_variable(v):
    folder = ROOT / "s10" / "CHE"
    n = mask_of("CHE").sum()

    def days_cells(y):
        a = np.load(folder / f"{v}-{y}.npy")
        if a.shape[0] == n:
            a = a.T
        return to_values(a, v)

    out = variable("CHE", v, days_cells)
    core.KEEP.mkdir(parents=True, exist_ok=True)
    np.savez(core.KEEP / f"maps-CHE-{v}.npz", **out)
    print("CHE", v, "done", {k: q.shape for k, q in out.items()}, flush=True)


def dutch_variables():
    """The Dutch equivalent of swiss_variable for all variables, from `annual/` and `daily/`."""
    mask = mask_of("NLD")
    keep = {}
    for v in ("tasmin", "tasmax", "pr"):
        def days_cells(y, v=v):
            days = pd.date_range(f"{y}-01-01", f"{y}-12-31")
            raw = np.empty((len(days), mask.sum()), "u2")
            for i, d in enumerate(days):
                with np.load(ROOT / f"daily/{v}/{y}/{d.date()}.npz") as f:
                    raw[i] = f["raw"][mask]
            return to_values(raw, v)
        keep[v] = variable("NLD", v, days_cells)
        print("NLD", v, "done", flush=True)
    temp = []
    for y in YEARS:
        with np.load(ROOT / f"annual/{y}.npz") as f:
            temp.append(f["temp"].astype("f4"))
    keep["tas"] = {"temp": np.stack(temp, 1)}
    return keep


# ---------------------------------------------------------------- combine and write

def layers_of(c, keep):
    faulty = np.isin(YEARS, REGION[c]["faulty"])
    layers = {}
    for v, q in keep.items():
        for m in VARIABLE_METRICS[v]:
            x = q[m].astype(float)
            if m in TEMPERATURE:
                x[:, faulty] = np.nan
            s = core.summaries(x)
            for k, name in (("mean", m), ("sd", f"{m}_sd"), ("trend", f"{m}_trend"), ("detrended_sd", f"{m}_detrended_sd"), ("shift", f"{m}_shift")):
                layers[name] = s[k]
    layers["rain_cv"] = layers["rain_sd"] / layers["rain"] * 100
    layers["hot_limit"], layers["heavy_limit"] = keep["tasmax"]["hot_limit"], keep["pr"]["heavy_limit"]
    monthly = {v: keep[v]["monthly"].astype(float) for v in ("tasmin", "tasmax", "pr")}
    for v in monthly:
        monthly[v][:, faulty] = np.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mm = {v: np.nanmean(a, 1) for v, a in monthly.items()}
        avg = bioclim.bioclim(mm["tasmin"], mm["tasmax"], mm["pr"])[0]
        yearly = bioclim.bioclim(monthly["tasmin"], monthly["tasmax"], monthly["pr"])[0]
        sd = np.nanstd(yearly, 1, ddof=1)
    for i, name in enumerate(bioclim.NAMES):
        layers[name], layers[f"{name}_sd"] = avg[:, i], sd[:, i]
    return layers


def place(c, mask, values):
    a = np.full(REGION[c]["shape"], np.nan, "f4")
    a[mask] = values
    return a


def write(c, layers, mask):
    out = out_folder(c)
    out.mkdir(parents=True, exist_ok=True)
    shape, transform = REGION[c]["shape"], REGION[c]["transform"]
    years = ", ".join(map(str, REGION[c]["faulty"]))
    stats = []
    for k, values in layers.items():
        with rasterio.open(out / f"{k}.tif", "w", driver="GTiff", width=shape[1], height=shape[0], count=1, compress="deflate",
                           predictor=3, dtype="float32", nodata=np.nan, crs="EPSG:4326", transform=transform) as ds:
            ds.write(place(c, mask, values), 1)
            ds.set_band_description(1, k)
            ds.update_tags(source="CHELSA daily v2.1", period="1990-2019", note=f"temperature and bioclim without {years}")
        stats.append([k, np.isfinite(values).sum(), *np.nanpercentile(values, [0, 5, 50, 95, 100])])
    pd.DataFrame(stats, columns=["layer", "cells", "min", "p05", "median", "p95", "max"]).to_csv(out / "summary.csv", index=False, float_format="%.5g")


def atlas(c, layers, mask, keys, path, title, cols=5):
    rows = int(np.ceil(len(keys) / cols))
    wide = REGION[c]["shape"][1] / REGION[c]["shape"][0] > 1.8
    fig, axes = plt.subplots(rows, cols, figsize=(11.7, (1.7 if wide else 2.3) * rows))
    for ax in axes.flat:
        ax.set_axis_off()
    for ax, (k, label) in zip(axes.flat, keys):
        a = place(c, mask, layers[k])
        diverging = k.endswith(("_trend", "_shift"))
        lim = np.nanpercentile(np.abs(a), 98) if diverging else None
        im = ax.imshow(a, cmap="RdBu_r" if diverging else "viridis", vmin=-lim if diverging else np.nanpercentile(a, 2),
                       vmax=lim if diverging else np.nanpercentile(a, 98), interpolation="nearest")
        ax.set_title(label, fontsize=7)
        cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
        cb.ax.tick_params(labelsize=6)
    fig.suptitle(title, x=0.01, ha="left", fontsize=10, fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def finish(c, keep):
    mask = mask_of(c)
    layers = layers_of(c, keep)
    write(c, layers, mask)
    name, years = REGION[c]["name"], ", ".join(map(str, REGION[c]["faulty"]))
    keys = []
    for m, label in NAMES.items():
        keys += [(m, f"{label}: mean"), (f"{m}_sd" if m != "rain" else "rain_cv", "SD between years" if m != "rain" else "CV between years (%)"),
                 (f"{m}_trend", "trend per decade"), (f"{m}_shift", "change between halves (SD)")]
    keys += [("hot_limit", "hot-day limit (°C)"), ("heavy_limit", "heavy-rain limit (mm)")]
    atlas(c, layers, mask, keys, out_folder(c) / "atlas-core.png", f"Core set, CHELSA, {name} 1990–2019 (temperature without {years})", cols=4)
    bio = [(n, n.upper()) for n in bioclim.NAMES] + [(f"{n}_sd", f"{n.upper()} SD between years") for n in ("bio1", "bio4", "bio12", "bio15", "bio18")]
    atlas(c, layers, mask, bio, out_folder(c) / "atlas-bioclim.png", f"Bioclimatic variables, CHELSA, {name} 1990–2019 without {years}: averages and year-to-year SD")
    print(c, "written", len(layers), "layers", flush=True)


def main(args):
    c = args[0] if args else "NLD"
    if c == "NLD":
        finish("NLD", dutch_variables())
    elif len(args) > 1:
        swiss_variable(args[1])
    else:
        keep = {}
        for v in VARIABLE_METRICS:
            with np.load(core.KEEP / f"maps-CHE-{v}.npz") as f:
                keep[v] = {k: f[k] for k in f.files}
        finish("CHE", keep)


if __name__ == "__main__":
    main(sys.argv[1:])
