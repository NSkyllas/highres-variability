"""The two iteration-2 summary figures (docs/roadmap.md, "Two summary figures"), from real data.

figure1: how the metrics are made, at the Dutch station fixed in docs/weather-protocol.md.
figure1b: the same daily distributions at three stations in three environments (rule in the same protocol).
figure2: where errors appear, from the layer-1 and layer-2 results (and Session 17 for wet days).

Run from the repository root: python -m src.highres_variability.iteration2_figures [figure1] [figure2]
"""
import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch, Rectangle

from . import core
from .sixteen import YEAR, draws, stations
from .ten import DATES

OUT = Path("results/iteration-2")
INK, TEAL, SAND, CLAY, EMPTY, GREY = "#17364a", "#007f77", "#e3b778", "#c3582f", "#f1f1ef", "#6b6b6b"
SIZE = [(0.5, TEAL, "small (≤ 0.5)"), (1.0, SAND, "moderate (≤ 1)"), (np.inf, CLAY, "large (> 1)")]
REGIONS = [("NLD", "Netherlands"), ("CHE", "Switzerland"), ("DEC", "Central-eastern Germany"), ("FRM", "Mediterranean France")]
COLOUR = {"Station": INK, "ERA5": CLAY, "CHELSA": TEAL}


def style():
    plt.rcParams.update({"font.family": ["Noto Sans", "DejaVu Sans"], "font.size": 7, "svg.fonttype": "path"})


# ---------------------------------------------------------------- Figure 1

def chosen_station(s):
    """The Dutch station whose CHELSA error in mean frost days is the median (the lower middle one)."""
    with np.load(core.KEEP / "core-NLD.npz") as f:
        frost = f["yearly_frost"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        e = np.nanmean(frost[:, core.SOURCES.index("CHELSA")], -1) - np.nanmean(frost[:, 0], -1)
    ok = np.flatnonzero(np.isfinite(e))
    order = ok[np.argsort(e[ok])]
    return order[(len(order) - 1) // 2], e


def density(x, grid):
    x = x[np.isfinite(x)][::2]
    bw = 1.06 * x.std() * len(x) ** -0.2
    return np.exp(-0.5 * ((grid[:, None] - x[None, :]) / bw) ** 2).sum(1) / (len(x) * bw * np.sqrt(2 * np.pi))


def figure1():
    s = stations()
    i, err = chosen_station(s)
    g = s[s.country == "NLD"].reset_index(drop=True)
    names = pd.read_csv("results/1990-2019/stations.csv", dtype={"station": str}).drop_duplicates("station").set_index("station")["name"]
    name = names.get(g.station[i], g.station[i]).title()
    x = core.daily("NLD", s, core.faulty("NLD"))[i]
    src = {n: core.SOURCES.index(n) for n in COLOUR}
    tmin = {n: x[j, 1].astype(float) for n, j in src.items()}
    tmax = {n: x[j, 2].astype(float) for n, j in src.items()}
    with np.load(core.KEEP / "core-NLD.npz") as f:
        frost = {n: f["yearly_frost"][i, j] for n, j in src.items()}
        cold = {n: np.nanmean(f["yearly_cold"][i, j]) for n, j in src.items()}
        hot_limit = {n: f["hot_limit"][i, j] for n, j in src.items()}

    fig = plt.figure(figsize=(11.7, 7.8))
    grid = fig.add_gridspec(2, 3, width_ratios=[1.35, 1, 1], wspace=0.32, hspace=0.45)

    ax = fig.add_subplot(grid[0, :2])
    t = np.linspace(-20, 22, 420)
    top = 0
    for n, c in COLOUR.items():
        y = density(tmin[n], t)
        top = max(top, y.max())
        share = np.nanmean(tmin[n] < 0) * 100
        ax.plot(t, y, color=c, lw=1.6, label=f"{n}: {share:.1f}% of days below 0 °C")
    ys = density(tmin["Station"], t)
    ax.fill_between(t[t <= 0], ys[t <= 0], color=INK, alpha=0.15, lw=0)
    ax.axvline(0, color=INK, lw=0.9, ls="--")
    ax.text(0.3, top * 1.02, "0 °C: a frost day if the minimum is below", fontsize=6.5, color=INK, va="bottom")
    for k, (n, c) in enumerate(COLOUR.items()):
        ax.plot([cold[n]], [top * (0.05 + 0.05 * k)], marker="v", color=c, ms=6)
    ax.text(-19.8, top * 0.24, "mean coldest night\nof the year (▼)", fontsize=6.5, color=GREY)
    q5, q95 = np.nanpercentile(tmin["Station"], [5, 95])
    ax.annotate("", (q5, top * 1.12), (q95, top * 1.12), arrowprops=dict(arrowstyle="<->", color=GREY, lw=0.8))
    ax.text((q5 + q95) / 2, top * 1.14, f"width at the station: 5th–95th percentile, {q5:.1f} to {q95:.1f} °C", fontsize=6.5, color=GREY, ha="center", va="bottom")
    ax.set(ylim=(0, top * 1.28), xlim=(t[0], t[-1]), yticks=[])
    ax.set_xlabel("Daily minimum temperature (°C), all days of the years used")
    ax.legend(frameon=False, loc="upper left", fontsize=7)
    ax.set_title("A  Daily distribution and where the limits sit", loc="left", fontsize=8.5, fontweight="bold", color=INK)

    ax = fig.add_subplot(grid[0, 2])
    summer = np.isin(DATES.month, range(4, 10))
    t = np.linspace(0, 36, 300)
    for n, c in COLOUR.items():
        ax.plot(t, density(tmax[n][summer], t), color=c, lw=1.4)
        ax.axvline(hot_limit[n], color=c, lw=0.9, ls="--" if n == "Station" else ":")
    ax.text(hot_limit["Station"] + 0.4, ax.get_ylim()[1] * 0.95,
            "hot-day limit:\n95th percentile\n" + "\n".join(f"{n} {hot_limit[n]:.1f} °C" for n in COLOUR), fontsize=6.5, color=INK, va="top")
    ax.set(yticks=[])
    ax.set_xlabel("Daily maximum (°C), April–September")
    ax.set_title("B  The hot-day limit", loc="left", fontsize=8.5, fontweight="bold", color=INK)

    ax = fig.add_subplot(grid[1, :2])
    f = frost["Station"]
    yrs = np.arange(1990, 2020)
    ok = np.isfinite(f)
    sm = core.summaries(f[None])
    m, sd, trend, rsd, shift = (sm[k][0] for k in ("mean", "sd", "trend", "detrended_sd", "shift"))
    tt = yrs[ok] - yrs[ok].mean()
    ax.axhspan(m - sd, m + sd, color=INK, alpha=0.07, lw=0)
    ax.axhline(m, color=INK, lw=0.8)
    ax.plot(yrs, f, "o-", color=INK, ms=3, lw=0.8)
    ax.plot(yrs[ok], m + trend / 10 * tt, color=GREY, lw=1.2)
    for a, b in ((1990, 2004), (2005, 2019)):
        ax.plot([a, b], [np.nanmean(f[(yrs >= a) & (yrs <= b)])] * 2, color="#9b7a3c", lw=2.2, solid_capstyle="butt")
    ax.text(1990, m + sd + 1, f"mean {m:.0f} ± SD {sd:.0f} days between years", fontsize=6.5, color=INK, va="bottom")
    ax.text(2019.4, m + trend / 10 * (2019 - yrs[ok].mean()), f"sensitivity check:\ntrend {trend:+.1f} days\nper decade", fontsize=6.5, color=GREY, va="center")
    ax.text(2012, np.nanmax(f), f"change between halves\n{shift:+.2f} SD", fontsize=6.5, color="#9b7a3c", va="top", ha="center")
    ax.set_xlim(1989, 2024.5)
    ax.set_ylabel("Frost days per year")
    ax.set_title("C  From days to years: mean, SD and change between halves (station)", loc="left", fontsize=8.5, fontweight="bold", color=INK)

    ax = fig.add_subplot(grid[1, 2])
    for k, (n, c) in enumerate(COLOUR.items()):
        v = frost[n][np.isfinite(frost[n])]
        ax.scatter(k + np.linspace(-0.18, 0.18, len(v)), v, s=7, color=c, alpha=0.55, lw=0)
        ax.errorbar(k + 0.32, v.mean(), yerr=v.std(ddof=1), fmt="o", color=c, ms=4, capsize=2, lw=1)
    ax.set_xticks(range(len(COLOUR)), list(COLOUR))
    ax.set_ylabel("Frost days per year")
    ax.set_title("D  Yearly counts by source", loc="left", fontsize=8.5, fontweight="bold", color=INK)

    for a in fig.axes:
        for side in ("top", "right"):
            a.spines[side].set_visible(False)
    fig.suptitle(f"How the measures are made: {name}, from daily values to yearly summaries", x=0.01, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.text(0.01, 0.945, f"Station chosen by a rule fixed in advance: the Dutch station with the median CHELSA error in frost days ({err[i]:+.1f} days a year). "
             "ERA5 and CHELSA at the station's cell. 1990–2019 without 2007 (published CHELSA fault).\n"
             "A pooled distribution cannot show variation between years, so C and D count frost days year by year.", fontsize=6.5, color="#4a4a4a", va="top")
    fig.subplots_adjust(left=0.06, right=0.97, top=0.86, bottom=0.08)
    fig.savefig(OUT / "figure-1-metrics.png", dpi=170)
    fig.savefig(OUT / "figure-1-metrics.pdf")


# ---------------------------------------------------------------- Figure 1b

ENVIRONMENTS = [("NLD", "Lowland by the sea"), ("CHE", "High mountains"), ("FRM", "Mediterranean coast")]


def station_names():
    out = pd.read_csv("results/1990-2019/stations.csv", dtype={"station": str}).drop_duplicates("station").set_index("station")["name"].str.title()
    swiss = pd.read_csv(core.ROOT / "session6/smn-stations.csv", sep=";", encoding="latin-1").set_index("station_abbr")["station_name"]
    french = pd.read_csv("results/session-16/station-metadata.csv", dtype={"station": str}).set_index("station")["name"].str.title()
    return pd.concat([out, swiss, french])


def environment_station(c, s):
    """The station of one environment by the rule in docs/weather-protocol.md (Figure 1b)."""
    g = s[s.country == c].reset_index(drop=True)
    group = {"NLD": np.ones(len(g), bool), "CHE": (g.height >= 1500).to_numpy(), "FRM": (g.coast_km <= 20).to_numpy()}[c]
    with np.load(core.KEEP / f"core-{c}.npz") as f:
        years = np.min([np.isfinite(f[f"yearly_{m}"][:, 0]).sum(-1) for m in ("cold", "hot", "rain")], 0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            e = np.nanmean(f["yearly_temp"][:, core.SOURCES.index("CHELSA")] - f["yearly_temp"][:, 0], -1)
    ok = np.flatnonzero(group & (years >= 20) & np.isfinite(e))
    order = ok[np.argsort(e[ok])]
    return order[(len(order) - 1) // 2], e, len(ok), g


def figure1b():
    s = stations()
    names = station_names()
    src = {n: core.SOURCES.index(n) for n in COLOUR}
    fig, axes = plt.subplots(3, 3, figsize=(11.7, 8.6), gridspec_kw=dict(wspace=0.18, hspace=0.55))
    for r, (c, label) in enumerate(ENVIRONMENTS):
        i, err, n_ok, g = environment_station(c, s)
        temp = core.daily(c, s, core.faulty(c))[i]
        rain = core.daily(c, s)[i]
        with np.load(core.KEEP / f"core-{c}.npz") as f:
            hot = {n: f["hot_limit"][i, j] for n, j in src.items()}
            heavy = {n: f["heavy_limit"][i, j] for n, j in src.items()}
        name = str(names.get(g.station[i], g.station[i])).replace("_", " ")
        where = f"{label}: {name}, {max(g.height[i], 0):.0f} m"

        ax = axes[r, 0]
        t = np.linspace(-35, 27, 400)
        for n, col in COLOUR.items():
            v = temp[src[n], 1].astype(float)
            ax.plot(t, density(v, t), color=col, lw=1.4, label=f"{n}: {np.nanmean(v[np.isfinite(v)] < 0) * 100:.0f}% below 0 °C")
        ax.axvline(0, color=INK, lw=0.8, ls="--")
        ax.set_xlabel("Daily minimum (°C), all days")
        ax.legend(frameon=False, loc="upper left", fontsize=6.5, handlelength=1.2)
        ax.set_title(f"{where}\nCHELSA error in mean temperature {err[i]:+.2f} °C (median of {n_ok})", loc="left", fontsize=7.5, color=INK)

        ax = axes[r, 1]
        t = np.linspace(-15, 42, 400)
        for n, col in COLOUR.items():
            ax.plot(t, density(temp[src[n], 2].astype(float)[core.SUMMER], t), color=col, lw=1.4, label=f"{n}: limit {hot[n]:.1f} °C")
            ax.axvline(hot[n], color=col, lw=0.9, ls="--" if n == "Station" else ":")
        ax.set_xlabel("Daily maximum (°C), April–September")
        ax.legend(frameon=False, loc="upper left", fontsize=6.5, handlelength=1.2)

        ax = axes[r, 2]
        t = np.linspace(0, np.log10(200), 400)
        for n, col in COLOUR.items():
            v = rain[src[n], 3].astype(float)
            v = v[np.isfinite(v)]
            ax.plot(10 ** t, density(np.log10(v[v >= 1]), t), color=col, lw=1.4, label=f"{n}: {np.mean(v >= 1) * 100:.0f}% wet, limit " + (f"{heavy[n]:.0f} mm" if np.isfinite(heavy[n]) else "below 1 mm"))
            ax.axvline(heavy[n], color=col, lw=0.9, ls="--" if n == "Station" else ":")
        ax.set_xscale("log")
        for a in axes[r]:
            a.set_ylim(0, a.get_ylim()[1] * 1.45)
        ax.set_xticks([1, 3, 10, 30, 100], ["1", "3", "10", "30", "100"])
        ax.set_xlabel("Precipitation on wet days (mm, log scale)")
        ax.legend(frameon=False, loc="upper left", fontsize=6.5, handlelength=1.2)

    for col, title in enumerate(["Frost: the 0 °C line", "Heat: the hot-day limit (95th percentile)", "Precipitation: the heavy-precipitation limit\n(95th percentile of all April–September days)"]):
        axes[0, col].annotate(title, (0, 1.36), xycoords="axes fraction", fontsize=8.5, fontweight="bold", color=INK)
    for a in axes.flat:
        a.set_yticks([])
        for side in ("top", "right", "left"):
            a.spines[side].set_visible(False)
    fig.suptitle("The same daily distributions in three environments", x=0.01, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.text(0.01, 0.962, "One station per environment, chosen by a rule fixed in advance: the median CHELSA error in mean temperature within the group "
             "(all Dutch stations; Swiss stations at 1,500 m or higher; French stations within 20 km of the coast).\n"
             "ERA5 and CHELSA at the station's cell; dashed lines: station limits, dotted: product limits. "
             "Temperature 1990–2019 without 2007 (and 2002 and 2016 in Switzerland); precipitation all years.", fontsize=6.5, color="#4a4a4a", va="top")
    fig.subplots_adjust(left=0.03, right=0.99, top=0.83, bottom=0.06)
    fig.savefig(OUT / "figure-1b-environments.png", dpi=170)
    fig.savefig(OUT / "figure-1b-environments.pdf")


# ---------------------------------------------------------------- Figure 2

ROWS = [  # (group, label, source table, key); grouped by layer (feedback interaction I12)
    ("Layer 1 · temperature", "Mean temperature", 1, "temp"),
    ("Layer 1 · temperature", "Hottest day", 1, "hot"),
    ("Layer 1 · temperature", "Coldest night", 1, "cold"),
    ("Layer 1 · precipitation", "Annual precipitation", 1, "rain"),
    ("Layer 1 · precipitation", "Wettest day", 1, "rx1"),
    ("Layer 1 · precipitation", "Longest dry spell", 1, "dry"),
    ("Layer 2 · bioclimatic", "Daily range (BIO2)", 2, "bio2"),
    ("Layer 2 · bioclimatic", "Seasonality (BIO4)", 2, "bio4"),
    ("Layer 2 · bioclimatic", "Driest quarter (BIO17)", 2, "bio17"),
    ("Layer 3 · exposure", "Frost days", 1, "frost"),
    ("Layer 3 · exposure", "Hot-day limit", 1, "hot_limit"),
    ("Layer 3 · exposure", "Heavy-precipitation limit", 1, "heavy_limit"),
    ("Layer 3 · exposure", "Wet days", 17, "wet_days"),
]
COLS = [("E-OBS*", "EOBS"), ("E-OBS\naway†", "EOBS away"), ("MERRA-2", "MERRA-2"), ("JRA-3Q", "JRA-3Q"), ("ERA5", "ERA5"),
        ("ERA5-\nLand", "Land"), ("AgERA5", "AgERA5"), ("CHELSA", "CHELSA"), ("Terra-\nClimate", "TerraClimate"), ("World-\nClim", "WorldClim")]
STAGE = [("Gridded stations", 0, 1), ("Reanalyses", 2, 4), ("Built on ERA5", 5, 7), ("Monthly", 8, 9)]


def away(c, s, key):
    """E-OBS's scaled error at stations more than 5 km from any E-OBS station (Switzerland and France only)."""
    if c not in ("CHE", "FRM"):
        return np.nan
    g = s[s.country == c].reset_index(drop=True)
    match = pd.read_csv(OUT / "eobs-stations.csv", dtype={"station": str})
    var = "rr" if key in ("rain", "rx1", "heavy_limit", "dry") else "tn"
    kind = g.station.map(match[(match.region == c) & (match.variable == var)].set_index("station")["match"]).to_numpy()
    with np.load(core.KEEP / f"core-{c}.npz") as f, warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        if key.endswith("_limit"):
            v, sd = f[key], f[f"sd_{key}"]
        else:
            sd = np.nanstd(f[f"yearly_{key}"][:, 0], -1, ddof=1)
            v = np.nanmean(f[f"yearly_{key}"], -1)
    j = core.SOURCES.index("EOBS")
    e = (v[:, j] - v[:, 0]) / sd
    ok = (kind == "none within 5 km") & np.isfinite(e)
    a = core.aggregate(e, g.block.to_numpy(), ok)
    return a["mae"]


def cell(c, s, layer, key, source, t1, t2, s17):
    if source == "EOBS away":
        return away(c, s, key) if layer == 1 else np.nan
    if layer == 1:
        q = t1[(t1.region == c) & (t1.metric == key) & (t1.source == source) & t1.summary.isin(["mean", "limit"])]
        return q.mae.iloc[0] if len(q) else np.nan
    if layer == 2:
        q = t2[(t2.region == c) & (t2.variable == key) & (t2.source == source)]
        return q.mae_scaled.iloc[0] if len(q) else np.nan
    amount, rean = s17
    a = amount[(amount.region == c) & (amount.measure == key)]
    if source in ("MERRA-2", "JRA-3Q"):
        q = rean[(rean.region == c) & (rean.measure == key) & (rean.state == "raw") & (rean.reanalysis == source)].error
        return q.iloc[0] / a.yearly_sd.dropna().iloc[0] if len(q) and len(a.yearly_sd.dropna()) else np.nan
    q = a[a["product"] == source].ratio
    return q.iloc[0] if len(q) else np.nan


def figure2():
    s = stations()
    t1, t2 = pd.read_csv(OUT / "core-scores.csv"), pd.read_csv(OUT / "bioclim-scores.csv")
    s17 = pd.read_csv("results/session-17/amount.csv"), pd.read_csv("results/session-17/reanalysis-scores.csv")
    fig, axes = plt.subplots(2, 2, figsize=(11.7, 10))
    values = []
    for ax, (code, name) in zip(axes.flat, REGIONS):
        for i, (_, label, layer, key) in enumerate(ROWS):
            for j, (_, source) in enumerate(COLS):
                v = cell(code, s, layer, key, source, t1, t2, s17)
                values.append(dict(region=code, row=label, layer=layer, source=source, value=v))
                face = EMPTY if not np.isfinite(v) else next(c for limit, c, _ in SIZE if v <= limit)
                circular = source == "EOBS" and code in ("NLD", "DEC") and np.isfinite(v)
                ax.add_patch(Rectangle((j + 0.04, i + 0.04), 0.92, 0.92, facecolor=face, edgecolor="white", linewidth=1.5, alpha=0.3 if circular else 1))
                text = "–" if not np.isfinite(v) else f"{v:.1f}" if v < 10 else f"{v:.0f}"
                colour = "#9a9a9a" if face == EMPTY else INK if circular else "white" if face in (TEAL, CLAY) else INK
                ax.text(j + 0.5, i + 0.5, text, ha="center", va="center", color=colour, fontsize=6.5)
        ax.set_xlim(0, len(COLS))
        ax.set_ylim(len(ROWS), -1.25)
        ax.set_xticks(np.arange(len(COLS)) + 0.5, [c for c, _ in COLS], fontsize=6.3)
        ax.xaxis.tick_top()
        ax.tick_params(axis="x", pad=2)
        ax.set_yticks(np.arange(len(ROWS)) + 0.5, [label for _, label, _, _ in ROWS] if ax in axes[:, 0] else [])
        ax.tick_params(length=0, colors=INK)
        for side in ax.spines.values():
            side.set_visible(False)
        prev = None
        for i, (group, _, _, _) in enumerate(ROWS):
            if group != prev:
                if ax in axes[:, 1]:
                    ax.text(len(COLS) + 0.15, i + 0.1, group.upper().replace(" · ", "\n"), ha="left", va="top", fontsize=5.5, color=GREY, fontweight="bold")
                if prev is not None:
                    ax.axhline(i, color="white", linewidth=3)
                prev = group
        for label, a, b in STAGE:
            ax.annotate("", (a + 0.08, -0.25), (b + 0.92, -0.25), arrowprops=dict(arrowstyle="-", color="#9a9a9a", lw=0.8))
            ax.text((a + b + 1) / 2, -0.32, label, ha="center", va="bottom", fontsize=6, color=GREY)
        ax.set_title(name, loc="left", fontsize=9, fontweight="bold", color=INK, pad=4)
    handles = [Patch(facecolor=c, label=l) for _, c, l in SIZE] + [Patch(facecolor=EMPTY, label="not available")]
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, fontsize=7.5,
               title="Error in the 30-year average at stations, as a multiple of normal variation between years", title_fontsize=8)
    fig.suptitle("Where errors appear: products along the chain, measures by variable", x=0.01, ha="left", fontsize=11, fontweight="bold", color=INK)
    fig.text(0.01, 0.958,
             "Iteration 2, layers 1–3, 1990–2019; temperature without years of known CHELSA faults (2007; 2002 and 2016 in Switzerland). Wet days from Session 17. "
             "Mean absolute error over stations ÷ each station's SD between years.\n"
             "*E-OBS is gridded from stations, including all our Dutch and 47 of 48 German ones (faded: circular there). †E-OBS at stations more than 5 km from any E-OBS station "
             "(Switzerland and France): a fairer gridding error.\nMERRA-2 and JRA-3Q without height correction. Not shown: station uncertainty, the Dutch KNMI maps, year-to-year variation "
             "(right for temperature outside Switzerland, layer 1), and order of days (layer 3).", fontsize=6.3, color="#4a4a4a", va="top")
    fig.subplots_adjust(left=0.13, right=0.93, top=0.85, bottom=0.08, wspace=0.06, hspace=0.36)
    fig.savefig(OUT / "figure-2-cascade.png", dpi=170)
    fig.savefig(OUT / "figure-2-cascade.pdf")
    pd.DataFrame(values).to_csv(OUT / "figure-2-cascade.csv", index=False, float_format="%.4g")


# ---------------------------------------------------------------- Method figure (feedback on version 2, point 2)

def method_station(s):
    """The Swiss station with the largest height gap to ERA5's surface, and the month of its wettest day."""
    g = s[s.country == "CHE"].reset_index(drop=True)
    x = core.daily("CHE", s, core.faulty("CHE"))
    complete = np.isfinite(x[:, :3, 3]).all(1).mean(1) >= 0.85  # three faulty years leave 90%
    i = int(np.nanargmax(np.where(complete, g.gap.abs(), np.nan)))
    day = int(np.nanargmax(x[i, 0, 3]))
    return i, g, x[i], DATES[day]


def figure_method():
    """How CHELSA is built, from data: temperature shifted, precipitation multiplied."""
    s = stations()
    i, g, x, wet = method_station(s)
    names = pd.read_csv("results/1990-2019/stations.csv", dtype={"station": str}).drop_duplicates("station").set_index("station")["name"]
    name = names.get(g.station[i], g.station[i]).title()
    month = (DATES.year == wet.year) & (DATES.month == wet.month)
    days = np.asarray(DATES.day[month])
    src = {"Station": 0, "CHELSA": 1, "ERA5": 2}
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.0), gridspec_kw={"width_ratios": [2.3, 1]})
    a = axes[0, 0]
    for n, k in src.items():
        for v, ls in ((2, "-"), (1, "--")):
            a.plot(days, x[k, v, month], ls, color=COLOUR[n], lw=1.3 if n != "Station" else 1.0, label=n if v == 2 else None)
    shift = np.nanmean(x[1, 1:3, month] - x[2, 1:3, month])
    a.set_ylabel("Daily maximum (solid) and minimum (dashed), °C")
    a.set_title(f"A · Temperature: ERA5 shifted by the lapse rate × height difference (here {shift:+.1f} °C)", loc="left", fontsize=7.5, color=INK)
    a.legend(frameon=False, fontsize=6.5, ncol=3, loc="upper left")
    st = pd.read_csv(OUT / "uses-structure.csv")
    b = axes[0, 1]
    b.scatter(st.range_era5, st.range_chelsa, s=5, color=TEAL, alpha=0.6, lw=0)
    lim = [st[["range_era5", "range_chelsa"]].min().min() - 0.3, st[["range_era5", "range_chelsa"]].max().max() + 0.3]
    b.plot(lim, lim, color=GREY, lw=0.7)
    b.scatter(st.range_era5, st.range_station, s=5, color=INK, alpha=0.35, lw=0)
    b.set_xlabel("ERA5 mean daily range, °C")
    b.set_ylabel("CHELSA (teal) and station (dark), °C")
    b.set_title(f"Daily range, all {len(st)} stations", loc="left", fontsize=7.5, color=INK)
    c = axes[1, 0]
    w = 0.28
    for j, (n, k) in enumerate(src.items()):
        c.bar(days + (j - 1) * w, x[k, 3, month], w, color=COLOUR[n], label=n)
    c.set_ylabel("Daily precipitation, mm")
    c.set_xlabel(f"Day of {wet:%B %Y}")
    c.set_title("B · Precipitation: ERA5's days multiplied by a factor (gauges, terrain, wind, clouds)", loc="left", fontsize=7.5, color=INK)
    d = axes[1, 1]
    e, ch = x[2, 3], x[1, 3]
    ok = np.isfinite(e) & np.isfinite(ch)
    d.scatter(np.maximum(e[ok], 0.01), np.maximum(ch[ok], 0.01), s=2, color=TEAL, alpha=0.25, lw=0)
    d.plot([0.01, 200], [0.01, 200], color=GREY, lw=0.7)
    d.set_xscale("log"), d.set_yscale("log")
    d.set_xlabel("ERA5, mm per day")
    d.set_ylabel("CHELSA, mm per day")
    d.set_title("Every day 1990–2019, this station", loc="left", fontsize=7.5, color=INK)
    for ax in axes.flat:
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(f"How CHELSA is built: {name} ({g.height[i]:.0f} m, {abs(g.gap[i]):.0f} m {'below' if g.gap[i] > 0 else 'above'} ERA5's surface)",
                 x=0.01, ha="left", fontsize=10, fontweight="bold", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(OUT / "figure-method.png", dpi=170)
    fig.savefig(OUT / "figure-method.pdf")


if __name__ == "__main__":
    style()
    for name in sys.argv[1:] or ["figure1", "figure2"]:
        globals()[name]()
