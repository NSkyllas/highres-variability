"""Result figures of the iteration-2 report (docs/iteration-2.md), one per section, from the result tables.

Run from the repository root: python -m src.highres_variability.iteration2_results
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .iteration2_figures import CLAY, GREY, INK, OUT, SAND, SIZE, TEAL, style

PLACE = {"NLD": "Netherlands", "CHE": "Switzerland", "DEC": "Germany", "FRM": "France"}
MEASURE = {"temp": "Mean temperature", "hot": "Hottest day", "cold": "Coldest night",
           "rain": "Annual precipitation", "rx1": "Wettest day", "dry": "Longest dry spell"}  # the core of six
WITH_FROST = MEASURE | {"frost": "Frost days (layer 3)"}
TOP = 3  # linear error axes end here; larger values are drawn as arrows at the edge
BIO = ["Annual mean temperature", "Mean daily range", "Isothermality", "Temperature seasonality",
       "Max. temperature of warmest month", "Min. temperature of coldest month", "Annual temperature range",
       "Mean temperature of wettest quarter", "Mean temperature of driest quarter", "Mean temperature of warmest quarter",
       "Mean temperature of coldest quarter", "Annual precipitation", "Precipitation of wettest month", "Precipitation of driest month",
       "Precipitation seasonality", "Precipitation of wettest quarter", "Precipitation of driest quarter",
       "Precipitation of warmest quarter", "Precipitation of coldest quarter"]
NOTE = "Station SD: the standard deviation between years at the station. Error: mean over stations of |product − station| ÷ station SD."


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def label_colour(v):
    return next(c for top, c, _ in SIZE if v <= top)


def frame(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(colors=INK, length=2)


def finish(fig, name, title, note):
    fig.suptitle(title, x=0.01, ha="left", fontsize=10, fontweight="bold", color=INK)
    fig.text(0.01, 0.005, note, fontsize=6.3, color="#4a4a4a", va="bottom", wrap=True)
    fig.savefig(OUT / f"{name}.png", dpi=200)
    plt.close(fig)


def bands(ax):
    for x in (0.5, 1):
        ax.axvline(x, color=GREY, lw=0.6, ls=(0, (3, 3)), zorder=0)


def linear_axis(ax):
    ax.set_xlim(0, TOP + 0.25)
    ax.set_xticks([0, 0.5, 1, 2, 3], ["0", "0.5", "1", "2", "3"])


def point(ax, x, y, **kw):
    """A dot on a linear axis; beyond TOP an arrow at the edge with the value written beside it."""
    if x <= TOP:
        ax.scatter(x, y, **kw)
        return x
    colour = kw.get("edgecolor", kw.get("color", INK))
    ax.scatter(TOP + 0.12, y, marker=">", s=24, color=colour, zorder=kw.get("zorder", 3), label=kw.get("label"))
    ax.text(TOP + 0.05, y - 0.32, f"{x:.2f}", fontsize=5.5, color=colour, ha="right", va="center")
    return TOP + 0.12


def core():
    """Layer 1: error in the 30-year mean, CHELSA against ERA5."""
    s = read("core-scores").query("summary=='mean' and source in ['CHELSA','ERA5']").set_index(["region", "metric", "source"])
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.5), sharey=True, sharex=True)
    names = list(MEASURE)
    for ax, c in zip(axes, PLACE):
        for i, m in enumerate(names):
            e, ch = s.loc[(c, m, "ERA5")], s.loc[(c, m, "CHELSA")]
            ax.errorbar(ch.mae, i, xerr=[[ch.mae - ch.low], [min(ch.high, TOP) - ch.mae]], fmt="none", ecolor=TEAL, lw=0.8, zorder=2)
            xe = point(ax, e.mae, i, s=22, facecolor="white", edgecolor=CLAY, lw=1.1, zorder=3, label="ERA5" if i == 0 else None)
            ax.plot([xe, ch.mae], [i, i], color="#c9c9c9", lw=1, zorder=1)
            ax.scatter(ch.mae, i, s=22, color=TEAL, zorder=4, label="CHELSA (95% interval)" if i == 0 else None)
        bands(ax)
        linear_axis(ax)
        ax.set_title(f"{PLACE[c]} ({int(s.loc[(c, 'temp', 'CHELSA')].stations)} stations)", loc="left", fontsize=7.5, color=INK)
        ax.set_xlabel("error ÷ station SD")
        frame(ax)
    axes[0].set_yticks(range(len(names)), [MEASURE[m] for m in names])
    axes[0].set_ylim(len(names) - 0.5, -0.5)
    axes[0].legend(frameon=False, fontsize=6.5, loc="lower left", bbox_to_anchor=(0, 1.12), ncol=2)
    fig.subplots_adjust(left=0.15, right=0.99, top=0.74, bottom=0.25, wspace=0.08)
    finish(fig, "figure-r1-core", "CHELSA is closer to the stations than ERA5 in most cases, by far in Switzerland",
           "Error in the 30-year mean, 1990–2019, for the six core measures. Dashed lines: the limits of small (0.5) and moderate (1) errors. "
           "Intervals from 2,000 resamples of 50 km station blocks. Arrows: values beyond 3, written beside them.\n" + NOTE)


def bioclim():
    """Layer 2: CHELSA's error for the 19 bioclimatic variables."""
    s = read("bioclim-scores").query("source=='CHELSA'").set_index(["variable", "region"])
    fig, ax = plt.subplots(figsize=(5.6, 5.0))
    for i in range(19):
        for j, c in enumerate(PLACE):
            v = s.loc[(f"bio{i + 1}", c)].mae_scaled
            ax.add_patch(plt.Rectangle((j, i), 0.96, 0.92, color=label_colour(v)))
            ax.text(j + 0.48, i + 0.46, f"{v:.2f}", ha="center", va="center", fontsize=6.5, color="white" if v > 1 or v <= 0.5 else INK)
    ax.set_xlim(0, 4)
    ax.set_ylim(19, 0)
    ax.set_xticks(np.arange(4) + 0.48, list(PLACE.values()))
    ax.xaxis.tick_top()
    ax.set_yticks(np.arange(19) + 0.46, [f"BIO{i + 1}  {n}" for i, n in enumerate(BIO)])
    ax.tick_params(length=0, colors=INK)
    for side in ax.spines.values():
        side.set_visible(False)
    for k, (_, colour, text) in enumerate(SIZE):
        fig.text(0.42 + 0.16 * k, 0.065, "■", color=colour, fontsize=9, va="center")
        fig.text(0.44 + 0.16 * k, 0.065, text, fontsize=6.5, color=INK, va="center")
    fig.subplots_adjust(left=0.42, right=0.98, top=0.86, bottom=0.11)
    finish(fig, "figure-r2-bioclim", "The mean daily temperature range (BIO2) is CHELSA's weakest\nbioclimatic variable",
           "CHELSA's error in the 1990–2019 average of each bioclimatic variable. " + NOTE)


def rain():
    """Layer 3: too many wet days, too little on each."""
    days = {"NLD": 130, "CHE": 125, "DEC": 112, "FRM": 70}
    s = read("weather-scores").query("source in ['CHELSA','ERA5'] and measure in ['wet_share','pr_wet_p50']").set_index(["region", "measure", "source"])
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.5), sharey=True)
    for ax, (m, title) in zip(axes, [("wet_share", "Number of wet days (≥ 1 mm)"), ("pr_wet_p50", "Median precipitation on a wet day")]):
        for i, c in enumerate(PLACE):
            for k, (p, colour) in enumerate([("ERA5", CLAY), ("CHELSA", TEAL)]):
                r = s.loc[(c, m, p)]
                y = i + (k - 0.5) * 0.3
                ax.errorbar(r["median"], y, xerr=[[r["median"] - r.low], [r.high - r["median"]]], fmt="o", ms=4,
                            color=colour, mfc=colour if p == "CHELSA" else "white", lw=0.8, label=p if i == 0 else None)
        ax.axvline(1, color=INK, lw=0.7)
        ax.set_title(title, loc="left", fontsize=8, fontweight="bold", color=INK)
        ax.set_xlabel("product ÷ station (1 = right)")
        frame(ax)
    axes[0].set_xlim(0.95, 1.6)
    axes[1].set_xlim(0.65, 1.1)
    axes[0].set_yticks(range(4), [f"{PLACE[c]} ({int(s.loc[(c, 'wet_share', 'CHELSA')].stations)})" for c in PLACE])
    axes[0].set_ylim(3.5, -0.5)
    axes[0].legend(frameon=False, fontsize=6.5, loc="upper right")
    fig.subplots_adjust(left=0.16, right=0.98, top=0.78, bottom=0.27, wspace=0.08)
    finish(fig, "figure-r3-rain", "Products have too many wet days, with too little on each",
           "Median of the station ratios, 1990–2019, with 95% intervals from 2,000 resamples of 50 km station blocks; "
           "number of stations in brackets. The stations have about "
           + ", ".join(f"{days[c]} ({PLACE[c]})" for c in PLACE)
           + " wet days a year. The two errors offset each other in annual precipitation.")


def owners():
    """X-A: for temperature a fixed height correction gives most of CHELSA's gain; for precipitation, its monthly totals."""
    s = read("explaining-owners").query("summary=='mean'").set_index(["region", "metric"])
    fig, axes = plt.subplots(2, 3, figsize=(7.0, 4.3), sharey=True)
    panels = [(axes[0, k], m, "ERA5 moved to the station's height") for k, m in enumerate(["temp", "hot", "cold"])]
    panels += [(axes[1, k], m, "ERA5 scaled to CHELSA's monthly totals") for k, m in enumerate(["rx1", "dry"])]
    for ax, m, step in panels:
        for i, c in enumerate(PLACE):
            r = s.loc[(c, m)]
            xe = point(ax, r.ERA5, i, s=24, facecolor="white", edgecolor=CLAY, lw=1.1, zorder=2, label="ERA5" if i == 0 else None)
            ax.plot([xe, r.CHELSA], [i, i], color="#c9c9c9", lw=1, zorder=1)
            point(ax, r.step, i, s=40, marker="|", color=INK, lw=1.4, zorder=3, label=step if i == 0 else None)
            ax.scatter(r.CHELSA, i, s=24, color=TEAL, zorder=4, label="CHELSA" if i == 0 else None)
        bands(ax)
        linear_axis(ax)
        ax.set_title(MEASURE[m], loc="left", fontsize=8, fontweight="bold", color=INK)
        ax.set_xlabel("error ÷ station SD")
        frame(ax)
    axes[0, 0].legend(frameon=False, fontsize=6.5, loc="lower left", bbox_to_anchor=(0, 1.15), ncol=3)
    axes[1, 0].legend(frameon=False, fontsize=6.5, loc="lower left", bbox_to_anchor=(0, 1.15), ncol=3)
    axes[1, 2].axis("off")
    axes[1, 2].text(0, 0.5, "Annual precipitation is not shown:\nscaled to CHELSA's monthly totals,\nERA5 equals CHELSA by construction.",
                    fontsize=6.5, color=GREY, va="center", transform=axes[1, 2].transAxes)
    for row in axes:
        row[0].set_yticks(range(4), list(PLACE.values()))
    axes[0, 0].set_ylim(3.5, -0.5)
    fig.subplots_adjust(left=0.12, right=0.98, top=0.83, bottom=0.17, wspace=0.08, hspace=0.95)
    finish(fig, "figure-r4-height", "Temperature: a height correction gives most of CHELSA's gain.\nPrecipitation: CHELSA's monthly totals do",
           "Error in the 30-year mean. Top: the step moves ERA5 to the station's height with one lapse rate per month (Session 17). "
           "Bottom: the step scales ERA5's daily precipitation to CHELSA's monthly totals. Where the tick and CHELSA's dot coincide, "
           "CHELSA adds little beyond that step. Arrows: values beyond 3.\n" + NOTE)


def knmi():
    """X-B: the KNMI maps against CHELSA at the Dutch stations."""
    s = read("explaining-grid-floor").set_index(["metric", "product"])
    names = list(WITH_FROST)
    fig, ax = plt.subplots(figsize=(5.4, 2.6))
    y = np.arange(len(names))
    for k, (p, colour, text) in enumerate([("map", INK, "KNMI 1 km map"), ("CHELSA", TEAL, "CHELSA")]):
        v = [s.loc[(m, p)].mae for m in names]
        ax.barh(y + (k - 0.5) * 0.38, v, height=0.36, color=colour, label=text)
        for yy, vv in zip(y, v):
            ax.text(vv + 0.02, yy + (k - 0.5) * 0.38, f"{vv:.2f}", va="center", fontsize=6, color=colour)
    bands(ax)
    ax.set_yticks(y, [WITH_FROST[m] for m in names])
    ax.set_ylim(len(names) - 0.5, -0.6)
    ax.set_xlim(0, 1.4)
    ax.set_xlabel("error ÷ station SD")
    ax.legend(frameon=False, fontsize=6.5, loc="lower right")
    frame(ax)
    fig.subplots_adjust(left=0.24, right=0.98, top=0.84, bottom=0.27)
    finish(fig, "figure-r5-knmi", "A grid built from stations is close to them for extremes too",
           "25 Dutch stations, 1990–2019 (the hottest day, coldest night and frost days also lack 2016). The KNMI maps are interpolated "
           "from many of these stations, so they are a lower bound for any grid, not a fair competitor. " + NOTE)


def local():
    """X-C: real differences between nearby stations that each product recovers."""
    s = read("explaining-local-pairs").set_index(["region", "metric", "summary"])
    rows = [("temp", "mean", "Mean temperature"), ("hot", "mean", "Hottest day"), ("cold", "mean", "Coldest night"),
            ("hot", "sd", "SD of the hottest day"), ("rx1", "sd", "SD of the wettest day")]
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.4), sharey=True, sharex=True)
    for ax, c in zip(axes, PLACE):
        for i, (m, summ, _) in enumerate(rows):
            r = s.loc[(c, m, summ)]
            ax.plot([r.ERA5_recovered * 100, r.CHELSA_recovered * 100], [i, i], color="#c9c9c9", lw=1)
            ax.scatter(r.ERA5_recovered * 100, i, s=22, facecolor="white", edgecolor=CLAY, lw=1.1, zorder=2, label="ERA5" if i == 0 else None)
            ax.scatter(r.CHELSA_recovered * 100, i, s=22, color=TEAL, zorder=3, label="CHELSA" if i == 0 else None)
            ax.text(118, i, f"{int(r.real)}", fontsize=5.5, color=GREY, va="center", ha="right")
        ax.set_xlim(0, 120)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.text(118, -0.75, "real", fontsize=5.5, color=GREY, ha="right", va="bottom")
        ax.set_title(f"{PLACE[c]} ({int(s.loc[(c, 'temp', 'mean')].pairs)} pairs)", loc="left", fontsize=7, color=INK)
        ax.set_xlabel("real differences recovered (%)")
        frame(ax)
    axes[0].set_yticks(range(len(rows)), [t for *_, t in rows])
    axes[0].set_ylim(len(rows) - 0.5, -0.5)
    axes[0].legend(frameon=False, fontsize=6.5, loc="lower left", bbox_to_anchor=(0, 1.12), ncol=2)
    fig.subplots_adjust(left=0.16, right=0.99, top=0.68, bottom=0.27, wspace=0.12)
    finish(fig, "figure-r6-local", "CHELSA recovers local differences in temperature levels better than ERA5,\nrarely differences in variation",
           "Station pairs within 50 km. A difference is real when its interval (three-year blocks) excludes zero; grey numbers on the right count them. "
           "Recovered: same sign and between half and twice the size.")


def main():
    style()
    for make in (core, bioclim, rain, owners, knmi, local):
        make()


if __name__ == "__main__":
    main()
