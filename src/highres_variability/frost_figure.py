"""Plot station agreement for spring frost frequency and timing."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def draw(folder):
    table = pd.read_csv(folder/"frost_stations.csv")
    sites = pd.read_csv("results/1990-2019/coast_distance.csv")
    panel = table[(table.method == "linear") & (table.start_utc == 0)].merge(sites, on="station")
    panel = panel.sort_values("km").reset_index(drop=True)
    dates = pd.read_csv(folder/"frost_years.csv")
    years = np.sort(dates.year.unique())
    runs = np.split(years, np.where(np.diff(years) > 1)[0]+1)
    period = ", ".join(str(r[0]) if len(r) == 1 else f"{r[0]}–{r[-1]}" for r in runs)
    counts = panel.paired_dates
    sample = (f"Same {len(years)} years at every site" if counts.min() == len(years)
              else f"{counts.min()}–{counts.max()} paired years per site")
    y = np.arange(len(panel))
    fig, axes = plt.subplots(1, 3, figsize=(13, 7.5), sharey=True)
    fig.subplots_adjust(left=.215, right=.97, top=.80, bottom=.14, wspace=.16)
    fig.text(.05, .93, "Frost counts and dates give different answers", fontsize=20, weight="bold")
    fig.text(.05, .875, f"January–June {period}   /   {len(panel)} stations ordered from coast to inland"
             f"   /   {sample}", fontsize=12)
    for ax, metric, title in zip(axes, ["count_r", "date_r", "bias"],
                                 ["Frost count · r", "Last frost date · r", "Last frost bias · days"]):
        a, b = panel["era_"+metric], panel["chelsa_"+metric]
        ax.hlines(y, a, b, linewidth=1.5, color="#9bacae")
        ax.scatter(a, y, marker="o", facecolors="none", edgecolors="#176b72", linewidth=1.7,
                   label="ERA5", s=70, zorder=3)
        ax.scatter(b, y, marker="D", color="#be5225", label="CHELSA", s=17, zorder=4)
        ax.set_title(title, fontsize=12, weight="bold", pad=12)
        ax.spines[:].set_visible(False)
        ax.grid(axis="x", color="#dce4e4")
        ax.tick_params(length=0, pad=6)
        ax.set_axisbelow(True)
        if metric.endswith("_r"):
            ax.set_xlim(-1.04, 1.04)
            ax.set_xticks([-1, -.5, 0, .5, 1])
        else:
            ax.axvline(0, color="#525b5b", linewidth=1)
    axes[0].set_yticks(y, panel.name)
    axes[0].invert_yaxis()
    axes[0].legend(loc="upper left", bbox_to_anchor=(-.05, -.075), ncol=2, frameon=False)
    fig.text(.47, .046, "Reference: KNMI   /   Midnight UTC   /   Negative bias means earlier frost dates",
             fontsize=10)
    fig.savefig(folder/"frost.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    draw(Path("results/era5/panel-1990-2003"))
    if Path("results/era5/minimum/frost_stations.csv").exists():
        draw(Path("results/era5/minimum"))
