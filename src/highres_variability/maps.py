"""Write native-grid summaries and the paired climate atlas."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio

from .download import ROOT
from .metrics import cv, variability
from .process import SHAPE, TRANSFORM, land

CORE = {
    "temp": ("Annual mean temperature", "°C", "RdYlBu_r"),
    "rain": ("Annual precipitation", "mm", "YlGnBu"),
    "temp_sd": ("Annual temperature SD", "°C", "magma"),
    "rain_cv": ("Annual precipitation CV", "%", "viridis"),
    "hot": ("Hottest day of the year", "°C", "YlOrRd"),
    "dry": ("Longest dry spell", "days", "YlGnBu_r"),
    "frost_sd": ("Frost-day count SD", "days", "magma"),
    "dry_sd": ("Longest dry spell SD", "days", "viridis"),
}
EXTRA = {"frost": "days", "cold": "°C", "rx1": "mm", "rx5": "mm", "summer": "days"}


def summarize(years):
    arrays = {}
    for year in years:
        with np.load(ROOT / f"annual/{year}.npz") as f:
            for k in ("temp", "rain", "hot", "dry", *EXTRA):
                arrays.setdefault(k, []).append(f[k])
    layers = {}
    for k, values in arrays.items():
        x = np.stack(values).astype(float)
        layers[k] = x.mean(axis=0)
        if k in ("temp", "rain", "frost", "dry"):
            sd, trend, residual = variability(x, years)
            layers[k+"_sd"] = sd
            layers[k+"_trend"] = trend
            layers[k+"_residual_sd"] = residual
    layers["rain_cv"] = cv(layers["rain_sd"], layers["rain"])
    layers["rain_residual_cv"] = cv(layers["rain_residual_sd"], layers["rain"])
    return layers


def units(k):
    if k.endswith("_cv"):
        return "%"
    var = k.split("_")[0]
    if var == "gdd5":
        return "°C day"
    unit = EXTRA[var] if var in EXTRA else CORE[var][1]
    return unit + ("/decade" if k.endswith("_trend") else "")


def grid(mask, values):
    a = np.full(SHAPE, np.nan, dtype="float32")
    a[mask] = values
    return a


def export(folder, years, layers, mask):
    folder.mkdir(exist_ok=True, parents=True)
    stats = []
    for k, values in layers.items():
        a = grid(mask, values)
        path = folder / f"{k}.tif"
        with rasterio.open(path, "w", driver="GTiff", width=SHAPE[1], height=SHAPE[0],
                           count=1, compress="deflate", predictor=3, dtype="float32",
                           nodata=np.nan, crs="EPSG:4326", transform=TRANSFORM) as ds:
            ds.write(a, 1)
            ds.set_band_unit(1, units(k))
            ds.set_band_description(1, k)
            ds.update_tags(source="CHELSA daily v2.1", start=int(years[0]), end=int(years[-1]),
                           valid_years=len(years), mask="Natural Earth 10m countries minus lakes")
        with rasterio.open(path) as ds:
            np.testing.assert_array_equal(ds.read(1), a)
        stats.append([k, units(k), np.isfinite(values).sum(),
                      *np.nanpercentile(values, [0, 5, 50, 95, 100])])
    pd.DataFrame(stats, columns=["metric", "unit", "cells", "min", "p05", "median", "p95",
                                 "max"]).to_csv(folder/"summary.csv", index=False, float_format="%.6f")


def atlas(folder, years, layers, mask):
    fig, axes = plt.subplots(2, 4, figsize=(15, 9), facecolor="#f5f6f3")
    fig.subplots_adjust(left=.025, right=.975, bottom=.08, top=.86, wspace=.14, hspace=.34)
    fig.text(.04, .94, "Climate exposure in the Netherlands", fontsize=24, weight="bold")
    label = "Development subset" if len(years) < 30 else "Annual statistics across 30 years"
    fig.text(.04, .90, f"{years[0]}–{years[-1]}   /   {label}   /   CHELSA daily v2.1", fontsize=13)
    for ax, k in zip(axes.flat, list(CORE)[::2] + list(CORE)[1::2]):
        title, unit, cmap = CORE[k]
        values = layers[k]
        lo, hi = np.nanpercentile(values, [1, 99])
        im = ax.imshow(grid(mask, values), aspect=1/np.cos(np.deg2rad(52)), cmap=cmap,
                       vmin=lo, vmax=hi, interpolation="nearest")
        ax.set_title(f"{title} ({unit})", fontsize=11, weight="bold")
        ax.set_axis_off()
        cb = fig.colorbar(im, ax=ax, orientation="horizontal", pad=.03, fraction=.055,
                          aspect=24, extend="both")
        cb.ax.tick_params(labelsize=9)
    fig.text(.04, .027, "Pixel centres within the Natural Earth land mask. Colours saturate at the "
             "1st and 99th percentiles. SD = sample standard deviation. CV = coefficient of variation.",
             fontsize=10)
    fig.savefig(folder/"atlas.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=1990)
    args = p.parse_args()
    years = list(range(args.start, 2020))
    folder = Path(f"results/{years[0]}-2019")
    mask = land()
    layers = summarize(years)
    export(folder, years, layers, mask)
    atlas(folder, years, layers, mask)
