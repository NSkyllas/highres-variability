"""Sketches of the two iteration-2 summary figures (docs/roadmap.md, "Two summary figures").

cascade: where errors appear, from the Session 17 tables, no new calculation. Cell value:
mean absolute error at stations divided by the mean SD between years at those stations (the
Session 17 'ratio'). Labels: small <= 0.5, moderate <= 1, large > 1. Rows by variable.

distributions: how the metrics are made. Layout only, from synthetic daily data, because the
daily cache is not on this machine. Replace with one real station when the data is back.

Run from the repository root: python -m src.highres_variability.iteration2_sketches [cascade] [distributions]
"""
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch, Rectangle

OUT = Path("results/iteration-2")
INK, TEAL, SAND, CLAY, EMPTY, GREY = "#17364a", "#007f77", "#e3b778", "#c3582f", "#f1f1ef", "#6b6b6b"
SIZE = [(0.5, TEAL, "small (≤ 0.5)"), (1.0, SAND, "moderate (≤ 1)"), (np.inf, CLAY, "large (> 1)")]

ROWS = [  # (group, measure, label): by variable, rain split into amount and frequency
    ("Temperature", "midpoint", "Average temperature"),
    ("Temperature", "daily_change", "Daily temperature change"),
    ("Temperature", "frost_days", "Frost days"),
    ("Temperature", "warm_days", "Days ≥ 25 °C"),
    ("Temperature", "frost_spell", "Longest frost spell"),
    ("Rain amount", "rain", "Annual rain"),
    ("Rain amount", "wettest_day", "Wettest day"),
    ("Rain amount", "heavy_days", "Days ≥ 20 mm"),
    ("Rain frequency", "wet_days", "Wet days"),
    ("Rain frequency", "dry_spell", "Longest dry spell"),
    ("Rain frequency", "dry14", "Dry spells of 14 days"),
    ("Joint", "hot_dry", "Hot, dry days"),
]
COLS = [  # (column label, source)
    ("E-OBS*", "EOBS"), ("MERRA-2", "MERRA-2"), ("JRA-3Q", "JRA-3Q"), ("ERA5", "ERA5"),
    ("ERA5-\nLand", "Land"), ("AgERA5", "AgERA5"), ("CHELSA", "CHELSA"),
    ("Terra-\nClimate", "TerraClimate"), ("World-\nClim", "WorldClim"),
]
STAGE = [("Gridded", 0, 0), ("Reanalyses", 1, 3), ("Built on ERA5", 4, 6), ("Monthly", 7, 8)]
REGIONS = [("NLD", "Netherlands"), ("CHE", "Switzerland"), ("DEC", "Central-eastern Germany"), ("FRM", "Mediterranean France")]


def style():
    plt.rcParams.update({"font.family": ["Noto Sans", "DejaVu Sans"], "font.size": 7, "svg.fonttype": "path"})


def ratio(tables, region, measure, source):
    amount, rean, monthly = tables
    a = amount[(amount.region == region) & (amount.measure == measure)]
    sd = a.yearly_sd.dropna()
    if sd.empty:
        return np.nan
    if source in ("MERRA-2", "JRA-3Q"):
        q = rean[(rean.region == region) & (rean.measure == measure) & (rean.state == "raw") & (rean.reanalysis == source)].error
    elif source in ("TerraClimate", "WorldClim"):
        quantity = {"midpoint": "temperature", "rain": "rain"}.get(measure)
        q = monthly[(monthly.region == region) & (monthly.quantity == quantity) & (monthly["product"] == source)].error
    else:
        q = a[a["product"] == source].ratio
        return q.iloc[0] if len(q) else np.nan
    return q.iloc[0] / sd.iloc[0] if len(q) else np.nan


def cascade():
    r17 = Path("results/session-17")
    tables = [pd.read_csv(r17 / f) for f in ("amount.csv", "reanalysis-scores.csv", "monthly-products.csv")]
    fig, axes = plt.subplots(2, 2, figsize=(11.7, 9.6))
    for ax, (code, name) in zip(axes.flat, REGIONS):
        for i, (_, measure, _) in enumerate(ROWS):
            for j, (_, source) in enumerate(COLS):
                v = ratio(tables, code, measure, source)
                face = EMPTY if not np.isfinite(v) else next(c for limit, c, _ in SIZE if v <= limit)
                ax.add_patch(Rectangle((j + 0.04, i + 0.04), 0.92, 0.92, facecolor=face, edgecolor="white", linewidth=1.5))
                text = "–" if not np.isfinite(v) else f"{v:.1f}" if v < 10 else f"{v:.0f}"
                colour = "#9a9a9a" if face == EMPTY else "white" if face in (TEAL, CLAY) else INK
                ax.text(j + 0.5, i + 0.5, text, ha="center", va="center", color=colour, fontsize=6.5)
        ax.set_xlim(0, len(COLS))
        ax.set_ylim(len(ROWS), -1.25)
        ax.set_xticks(np.arange(len(COLS)) + 0.5, [c for c, _ in COLS], fontsize=6.5)
        ax.xaxis.tick_top()
        ax.tick_params(axis="x", pad=2)
        ax.set_yticks(np.arange(len(ROWS)) + 0.5, [label for _, _, label in ROWS] if ax in axes[:, 0] else [])
        ax.tick_params(length=0, colors=INK)
        for s in ax.spines.values():
            s.set_visible(False)
        prev = None
        for i, (group, _, _) in enumerate(ROWS):
            if group != prev:
                if ax in axes[:, 1]:
                    ax.text(len(COLS) + 0.15, i + 0.1, group.upper().replace(" ", "\n"), ha="left", va="top", fontsize=5.5, color=GREY, fontweight="bold")
                if prev is not None:
                    ax.axhline(i, color="white", linewidth=3)
                prev = group
        for label, a, b in STAGE:
            ax.annotate("", (a + 0.08, -0.25), (b + 0.92, -0.25), arrowprops=dict(arrowstyle="-", color="#9a9a9a", lw=0.8))
            ax.text((a + b + 1) / 2, -0.32, label, ha="center", va="bottom", fontsize=6, color=GREY)
        ax.set_title(name, loc="left", fontsize=9, fontweight="bold", color=INK, pad=4)

    handles = [Patch(facecolor=c, label=l) for _, c, l in SIZE] + [Patch(facecolor=EMPTY, label="not available in the Session 17 tables")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=7.5,
               title="Error at stations as a multiple of normal variation between years", title_fontsize=8)
    fig.suptitle("Sketch · Where errors appear: products along the chain, measures by variable", x=0.01, ha="left",
                 fontsize=11, fontweight="bold", color=INK)
    fig.text(0.01, 0.955, "From the Session 17 tables, no new calculation. *E-OBS v33.0e is gridded from stations, including 29 of our 29 Dutch and 47 of 48 German reference stations, "
             "so there its error is circular and says nothing about gridding.\nIn Switzerland and France about 30 and 100 of ours are in E-OBS, so its error is a lower limit of gridding error, "
             "mixed with height and area effects (a point against a 0.1° cell). MERRA-2 and JRA-3Q without height correction. Monthly products: averages only. "
             "\nNot shown: station uncertainty (needs its own measure), Dutch KNMI maps (only a mean difference is stored), SD between years, "
             "frost after warming and 14-day windows (no yearly value). France has no daily mean.", fontsize=6.5, color="#4a4a4a", va="top")
    fig.subplots_adjust(left=0.13, right=0.93, top=0.86, bottom=0.08, wspace=0.06, hspace=0.42)
    fig.savefig(OUT / "cascade-sketch.png", dpi=170)
    fig.savefig(OUT / "cascade-sketch.pdf")
    rows = [dict(region=c, measure=m, source=s, ratio=ratio(tables, c, m, s)) for c, _ in REGIONS for _, m, _ in ROWS for _, s in COLS]
    pd.DataFrame(rows).to_csv(OUT / "cascade-sketch.csv", index=False, float_format="%.4g")


SOURCES = [("Station", INK, 0.0, 1.0), ("ERA5", "#c3582f", 1.2, 0.8), ("CHELSA", "#007f77", 0.6, 0.9)]  # (name, colour, winter-night shift °C, noise scale): invented


def synthetic(seed=1):
    """Thirty years of invented daily minimum and maximum temperature for one lowland station."""
    rng = np.random.default_rng(seed)
    days = pd.date_range("1990-01-01", "2019-12-31", freq="D")
    doy = days.day_of_year.to_numpy()
    season = -np.cos(2 * np.pi * (doy - 15) / 365.25)
    years = days.year.to_numpy()
    year_anom = rng.normal(0, 0.8, 30)[years - 1990] + 0.035 * (years - 1990)
    weather = pd.Series(rng.normal(0, 1, len(days))).ewm(alpha=0.45).mean().to_numpy() * 3.2
    out = {}
    for name, _, shift, noise in SOURCES:
        winter = np.clip(-season, 0, None)
        tmin = 6 + 6.5 * season + year_anom + noise * weather + shift * winter
        tmax = 14 + 8.5 * season + year_anom + noise * weather * 0.9 - 0.4 * shift * (season > 0)
        out[name] = pd.DataFrame({"tmin": tmin, "tmax": tmax}, index=days)
    return out


def density(x, grid):
    bw = 1.06 * x.std() * len(x) ** -0.2
    return np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bw) ** 2).sum(1) / (len(x) * bw * np.sqrt(2 * np.pi))


def distributions():
    data = synthetic()
    station = data["Station"]
    hot_limit = station.tmax[station.index.month.isin(range(4, 10))].quantile(0.9)
    fig = plt.figure(figsize=(11.7, 7.8))
    grid = fig.add_gridspec(2, 3, width_ratios=[1.35, 1, 1], height_ratios=[1, 1], wspace=0.32, hspace=0.45)

    ax = fig.add_subplot(grid[0, :2])  # A: daily minimum, all sources
    x = np.linspace(-15, 22, 400)
    top = 0
    for name, colour, _, _ in SOURCES:
        y = density(data[name].tmin.to_numpy()[::3], x)
        top = max(top, y.max())
        ax.plot(x, y, color=colour, lw=1.6, label=name)
    ys = density(station.tmin.to_numpy()[::3], x)
    ax.fill_between(x[x <= 0], ys[x <= 0], color=INK, alpha=0.18, lw=0)
    ax.axvline(0, color=INK, lw=0.9, ls="--")
    ax.text(0.3, top * 1.02, "0 °C: frost day if the daily minimum is below", fontsize=6.5, color=INK, va="bottom")
    ax.annotate("frost share (station, shaded)", (-1.6, top * 0.22), (-11, top * 0.5), fontsize=6.5, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.6))
    for k, (name, colour, _, _) in enumerate(SOURCES):
        lo = data[name].tmin.min()
        ax.plot([lo], [top * (0.06 + 0.05 * k)], marker="v", color=colour, ms=6)
    ax.text(-14.8, top * 0.22, "coldest night of\n30 years (TNn ▼)", fontsize=6.5, color=GREY)
    q5, q95 = station.tmin.quantile([0.05, 0.95])
    ax.annotate("", (q5, top * 1.12), (q95, top * 1.12), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.8))
    ax.text((q5 + q95) / 2, top * 1.14, "width: 5th–95th percentile (station)", fontsize=6.5, color=GREY, ha="center", va="bottom")
    ax.set_ylim(0, top * 1.28)
    ax.set_xlim(x[0], x[-1])
    ax.set_xlabel("Daily minimum temperature (°C), all days 1990–2019")
    ax.set_yticks([])
    ax.legend(frameon=False, loc="upper right", fontsize=7)
    ax.set_title("A  Daily distribution: where the limits sit", loc="left", fontsize=8.5, fontweight="bold", color=INK)

    ax = fig.add_subplot(grid[0, 2])  # B: daily maximum, April–September, hot-day limit
    x = np.linspace(2, 36, 300)
    for name, colour, _, _ in SOURCES:
        t = data[name].tmax
        ax.plot(x, density(t[t.index.month.isin(range(4, 10))].to_numpy()[::2], x), color=colour, lw=1.4)
    ax.axvline(hot_limit, color=INK, lw=0.9, ls="--")
    ax.text(hot_limit + 0.4, ax.get_ylim()[1] * 0.92, f"hot-day limit\n90th percentile\nof station\n({hot_limit:.1f} °C)", fontsize=6.5, color=INK, va="top")
    ax.set_yticks([])
    ax.set_xlabel("Daily maximum (°C), April–September")
    ax.set_title("B  Mirror: the hot-day limit", loc="left", fontsize=8.5, fontweight="bold", color=INK)

    frost = {name: (d.tmin < 0).groupby(d.index.year).sum() for name, d in data.items()}
    ax = fig.add_subplot(grid[1, :2])  # C: the four summaries across years, station
    f = frost["Station"]
    yrs = f.index.to_numpy()
    slope, intercept = np.polyfit(yrs, f.to_numpy(), 1)
    ax.axhspan(f.mean() - f.std(), f.mean() + f.std(), color=INK, alpha=0.08, lw=0)
    ax.axhline(f.mean(), color=INK, lw=0.8)
    ax.plot(yrs, f, "o-", color=INK, ms=3, lw=0.8)
    ax.plot(yrs, intercept + slope * yrs, color=CLAY, lw=1.2)
    for a, b in ((1990, 2004), (2005, 2019)):
        m = f.loc[a:b].mean()
        ax.plot([a, b], [m, m], color=TEAL, lw=2.2, solid_capstyle="butt")
    shift = (f.loc[2005:].mean() - f.loc[:2004].mean()) / f.std()
    ax.text(1990, f.mean() + f.std() + 1, "mean ± SD between years", fontsize=6.5, color=INK, va="bottom")
    ax.text(2019.4, intercept + slope * 2019, f"trend\n{10 * slope:+.1f} days\nper decade", fontsize=6.5, color=CLAY, va="center")
    ax.text(2012, f.loc[2005:].mean() - 2.5, f"half-period shift\n{shift:+.2f} SD", fontsize=6.5, color=TEAL, va="top", ha="center")
    ax.set_xlim(1989, 2023.5)
    ax.set_ylabel("Frost days per year")
    ax.set_title("C  From days to years: the four summaries (station)", loc="left", fontsize=8.5, fontweight="bold", color=INK)

    ax = fig.add_subplot(grid[1, 2])  # D: the yearly counts per source
    for k, (name, colour, _, _) in enumerate(SOURCES):
        v = frost[name].to_numpy()
        ax.scatter(k + np.linspace(-0.18, 0.18, len(v)), v, s=7, color=colour, alpha=0.55, lw=0)
        ax.errorbar(k + 0.32, v.mean(), yerr=v.std(ddof=1), fmt="o", color=colour, ms=4, capsize=2, lw=1)
    ax.set_xticks(range(len(SOURCES)), [n for n, _, _, _ in SOURCES])
    ax.set_ylabel("Frost days per year")
    ax.set_title("D  Yearly counts by source", loc="left", fontsize=8.5, fontweight="bold", color=INK)

    for a in fig.axes:
        for s in ("top", "right"):
            a.spines[s].set_visible(False)
    fig.suptitle("Sketch · How the metrics are made: from daily distributions to yearly summaries", x=0.01, ha="left",
                 fontsize=11, fontweight="bold", color=INK)
    fig.text(0.01, 0.945, "INVENTED DATA, layout only: the daily cache is not on this machine. Real version: one station chosen by a rule fixed in advance "
             "(for example the median error), with its ERA5 and CHELSA cells.\nA pooled distribution cannot show variation between years, "
             "so C and D count frost days year by year. Heavy rain (95th percentile of wet days ≥ 1 mm) would need its own panel.",
             fontsize=6.5, color=CLAY, va="top")
    fig.subplots_adjust(left=0.06, right=0.97, top=0.86, bottom=0.08)
    fig.savefig(OUT / "distributions-sketch.png", dpi=170)
    fig.savefig(OUT / "distributions-sketch.pdf")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    style()
    for name in sys.argv[1:] or ["cascade", "distributions"]:
        globals()[name]()
