"""Station and spatial diagnostics for the Netherlands baseline."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import TwoSlopeNorm

from .maps import CORE, summarize
from .process import TRANSFORM, SHAPE, land, stations
from .validate import paired
from .metrics import annual

METRICS = {"temp": "Mean temperature (°C)", "rain": "Precipitation (mm)",
           "frost": "Frost days", "dry": "Longest dry spell (days)"}


def station_plots(folder, mask):
    table = pd.read_csv(folder/"stations.csv")
    table = table[table.land]
    f, axes = plt.subplots(2, 4, figsize=(15, 8), layout="constrained")
    west, north = TRANSFORM @ (0, 0)
    east, south = TRANSFORM @ SHAPE[::-1]
    for j, (metric, label) in enumerate(METRICS.items()):
        group = table[table.metric == metric]
        ax = axes[0, j]
        x, y = group.observed, group.modelled
        lo, hi = min(x.min(), y.min()), max(x.max(), y.max())
        ax.plot([lo, hi], [lo, hi], "--", color="#6a767b", linewidth=1)
        ax.scatter(x, y, color="#126868", s=32, alpha=.8)
        ax.set_title(label, weight="bold")
        ax.set_xlabel("KNMI")
        ax.set_ylabel("CHELSA")
        ax.set_aspect("equal", adjustable="box")
        ax = axes[1, j]
        ax.imshow(np.where(mask, 1., np.nan), extent=(west, east, south, north),
                  cmap="Greys", vmin=0, vmax=6, interpolation="nearest", aspect=1.62)
        lim = group.bias.abs().max()
        sc = ax.scatter(group.lon, group.lat, c=group.bias, edgecolors="white", linewidths=.6,
                        s=47, cmap="RdBu_r", norm=TwoSlopeNorm(0, -lim, lim))
        ax.axis("off")
        f.colorbar(sc, ax=ax, orientation="horizontal", fraction=.045, pad=.025,
                   label="CHELSA − KNMI")
    f.suptitle("Station averages and local bias   /   1990–2019   /   ≥20 complete paired years",
               fontsize=16, weight="bold")
    f.savefig(folder/"stations.png", dpi=170)
    plt.close(f)


def correlations(folder, years):
    layers = summarize(years)
    values = pd.DataFrame({k: layers[k] for k in CORE})
    corr = values.corr(method="spearman")
    corr.to_csv(folder/"rank_correlations.csv", float_format="%.5f")
    f, ax = plt.subplots(figsize=(9, 8), layout="constrained")
    im = ax.imshow(corr, vmin=-1, vmax=1, cmap="BrBG")
    labels = [v[0] for v in CORE.values()]
    ax.set_xticks(range(len(labels)), labels, rotation=40, ha="right")
    ax.set_yticks(range(len(labels)), labels)
    for (i, j), r in np.ndenumerate(corr.values):
        ax.text(j, i, f"{r:.2f}", ha="center", va="center",
                color="white" if abs(r) > .6 else "#152627")
    ax.set_title("Spatial rank correlations   /   Dutch land pixels", weight="bold", pad=15)
    f.colorbar(im, ax=ax, fraction=.045, label="Spearman ρ")
    f.savefig(folder/"correlation.png", dpi=160)
    plt.close(f)


def timeseries(folder, years):
    sites = stations(years[-1])
    i = sites.index[sites.station == 260][0]
    series = []
    for year in years:
        row = {"year": year}
        for v, obs, mod in paired(year):
            for source, x in (("KNMI", obs), ("CHELSA", mod)):
                for k, value in annual(x[:, i], v).items():
                    if k in METRICS:
                        row[k+source] = value.item()
        series.append(row)
    data = pd.DataFrame(series)
    f, axes = plt.subplots(4, 1, figsize=(11, 9), sharex=True, layout="constrained")
    for ax, (k, label) in zip(axes, METRICS.items()):
        for source, color in (("KNMI", "#0c626f"), ("CHELSA", "#be5429")):
            ax.plot(years, data[k+source], ".-", color=color, label=source)
        ax.set_title(label, loc="left", fontsize=11, weight="bold")
        ax.grid(axis="y", alpha=.2)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].legend(ncol=2, loc="upper right")
    f.suptitle("De Bilt   /   Station 260 and its CHELSA grid cell", weight="bold", fontsize=16)
    f.savefig(folder/"de_bilt.png", dpi=160)
    plt.close(f)


if __name__ == "__main__":
    folder = Path("results/1990-2019")
    years = list(range(1990, 2020))
    station_plots(folder, land())
    correlations(folder, years)
    timeseries(folder, years)
