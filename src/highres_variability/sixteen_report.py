"""Illustrate the Session 16 regions, method tests and transfer results."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

from .download import ROOT
from .fifteen import MEASURES
from .sixteen import ALL, FAULT, complete_years, raw
from .sixteen_sites import CACHE, OUT, REGIONS
from .twelve_report import clay, finish, ink, teal

grey, pale = "#9fb0b8", "#e4ebee"
NAME = {"NLD": "Netherlands", "CHE": "Switzerland", "DEC": "Central-eastern\nGermany", "FRM": "Mediterranean\nFrance"}
FLAT = {k: v.replace("\n", " ") for k, v in NAME.items()}
COLOUR = {"NLD": grey, "CHE": ink, "DEC": teal, "FRM": clay}
TEXT = {k: v[0] for k, v in MEASURES.items()}


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def page(n, title, deck):
    f = plt.figure(figsize=(10, 7.4))
    f.text(0.065, 0.935, "HIGHRES VARIABILITY    /    16    •    BEYOND TWO COUNTRIES", color=teal, weight="bold")
    f.text(0.935, 0.935, f"1990–2019    /    {n:02d}", color=teal, weight="bold", ha="right")
    f.text(0.065, 0.85, title, size=21, weight="bold")
    f.text(0.065, 0.785, deck, size=11)
    return f


def outline(ax, geometry, **k):
    parts = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
    for p in parts:
        ax.plot(*np.array(p[0])[:, :2].T, **k)


def table(ax, cells, colours, rows, columns, size=9):
    ax.set_xlim(0, len(columns))
    ax.set_ylim(len(rows), 0)
    for i in range(len(rows)):
        for j in range(len(columns)):
            ax.add_patch(plt.Rectangle((j + 0.03, i + 0.06), 0.94, 0.88, color=colours[i][j], lw=0))
            ax.text(j + 0.5, i + 0.5, cells[i][j], ha="center", va="center", size=size, color="white" if colours[i][j] in (teal, clay, ink) else ink)
    ax.set_yticks(np.arange(len(rows)) + 0.5, rows)
    ax.set_xticks(np.arange(len(columns)) + 0.5, columns)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)


def regions(pdf):
    s = pd.read_csv(OUT / "stations.csv", dtype={"station": str})
    f = page(1, "Two new regions, two different roles", "Germany meets the Dutch standard with all four variables. France meets it only for minimum, maximum and rain.")
    ax = f.add_axes([0.05, 0.13, 0.46, 0.61])
    for c in json.loads((ROOT / "countries.json").read_text())["features"]:
        if c["properties"]["ADM0_A3"] in ("NLD", "CHE", "DEU", "FRA", "BEL", "LUX", "ITA", "ESP", "AUT", "CZE", "POL"):
            outline(ax, c["geometry"], color="#c4d0d5", lw=0.7)
    for g in json.loads((CACHE / "regions.json").read_text()):
        if g["properties"]["iso_3166_2"] in sum(REGIONS.values(), []):
            outline(ax, g["geometry"], color="#7d929b", lw=0.8)
    for c in ALL:
        g = s[s.country == c]
        ax.scatter(g.lon, g.lat, s=9, color=COLOUR[c], zorder=3)
    for c, x, y in [("NLD", 2.0, 53.2), ("CHE", 10.7, 46.3), ("DEC", 10.4, 54.0), ("FRM", 1.7, 45.2)]:
        ax.text(x, y, NAME[c], color=COLOUR[c] if c != "NLD" else "#6f838c", weight="bold", size=10)
    ax.set_xlim(1, 16)
    ax.set_ylim(41.8, 54.6)
    ax.set_aspect(1 / np.cos(np.deg2rad(48)))
    ax.axis("off")
    c = read("coverage")
    old = pd.read_csv("results/session-6/summary.csv")
    q = c[c.part == "whole"].set_index(["country", "network"])
    lines = [("Netherlands, benchmark", 29.8, grey), ("Germany, four variables", q.p90["DEC", "auto-whole"], teal),
             ("France, four variables", q.p90["FRM", "auto-whole"], pale), ("France, min, max and rain", q.p90["FRM", "minmax-whole"], clay)]
    ax = f.add_axes([0.71, 0.4, 0.22, 0.28])
    ax.barh(range(4), [v for _, v, _ in lines], color=[k for *_, k in lines], height=0.62)
    ax.axvline(1.1 * old[(old.country == "NLD") & (old.network == "auto")].p90.iloc[0], color=ink, lw=1, ls="--")
    def color_is_light(i):
        return lines[i][2] in (grey, pale)

    for i, (_, v, _) in enumerate(lines):
        ax.text(1.2, i, f"{v:.0f} km", va="center", color=ink if color_is_light(i) else "white", weight="bold")
    ax.text(33.6, -0.62, "limit", size=9)
    ax.set_yticks(range(4), [n for n, *_ in lines])
    ax.set_ylim(3.5, -0.9)
    ax.set_xlim(0, 52)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.set_title("90% of land has a station within", loc="right", size=10, weight="bold")
    f.text(0.55, 0.3, "Stations  29 Dutch, 86 Swiss, 48 German, 171 French", size=10)
    f.text(0.55, 0.255, "Neither new region has enough rain gauges to repeat\nthe dense-gauge work of Sessions 3–5.", size=10, va="top", linespacing=1.5)
    finish(pdf, f, "Limits were fixed before the audit. Sweden is too sparse. Norway and Spain need a personal registration. Austria resembles\nSwitzerland and its records change substations often.")


SHORT = {"M1": "Flat land: temperature as in ERA5", "M2": "Large height gap: better average", "M3": "Rains on the same days as ERA5", "M4": "Too few 14-day dry spells, as ERA5",
         "M5": "Flat land: ERA5's frost-day errors", "M6": "Too few days of 20 mm", "M7": "Better annual rain", "M8": "No better temperature SD", "M9": "Flat coast: no gain in warm days", "M10": "2016 fault with a large height gap"}


def method(pdf):
    t = read("method-tests")
    fault = read("fault").set_index(["region", "year"])
    cells, colours = [], []
    for k in SHORT:
        a, b = [], []
        for c in ALL:
            q = t[(t.test == k) & (t.region == c) & t.holds.notna()]
            if k == "M10":
                v = fault.loc[c].lapse_tasmin
                known = np.isfinite(v[2016])
                ok = known and v[2016] / v[[2015, 2017]].mean() >= 1.5
                text = f"{v[2016] / v[[2015, 2017]].mean():.1f} times" if known else "–"
            else:
                known = len(q) > 0
                ok = known and q.holds.astype(str).eq("True").all()
                v = q.value.max() if k == "M1" else q.value.iloc[0] if known else np.nan
                text = "–" if not known else {"M1": f"{v:.2f} °C", "M2": f"error {100 * (v - 1):+.0f}%", "M3": f"{100 * v:.0f}% agree", "M4": f"{v:.2f} of ERA5's", "M5": f"r = {v:.2f}",
                                             "M6": f"{v:+.1f} days", "M7": f"error {100 * (v - 1):+.0f}%", "M8": f"error {100 * (v - 1):+.0f}%", "M9": f"error {100 * (v - 1):+.0f}%"}[k]
            a.append(text)
            b.append(pale if not known else teal if ok else clay)
        cells.append(a)
        colours.append(b)
    f = page(2, "The method predicts most of what we see", "Ten predictions from the CHELSA papers and code, written before scoring. Green held, orange did not.")
    ax = f.add_axes([0.36, 0.13, 0.58, 0.56])
    table(ax, cells, colours, [f"{k}  {v}" for k, v in SHORT.items()], [NAME[c] for c in ALL])
    finish(pdf, f, "– means fewer than five suitable stations, or not planned there. M4 is CHELSA's shortfall divided by ERA5's.\nM1 shows the larger of minimum and maximum. Its misses, and M9, mostly trace to our height estimate (page 3).")


def height(pdf):
    s = pd.read_csv(OUT / "stations.csv", dtype={"station": str})
    h = np.load(CACHE / "era5-height.npy")
    t = read("exploratory-height").set_index(["region", "height"]).r2
    f = page(3, "One height rule explains the corrections", "CHELSA minus ERA5, average of minimum and maximum. Each dot is a station.")
    for j, (label, key) in enumerate([("Height from a terrain map", "terrain cell"), ("Height used by ERA5", "ERA5 surface")]):
        ax = f.add_axes([0.09 + j * 0.46, 0.2, 0.39, 0.5])
        for c in ("FRM", "DEC"):
            k = (s.country == c).to_numpy()
            g = s[k]
            x, _ = complete_years(raw(c, s)[:, :3], (FAULT,))
            d = np.nanmean(x[:, 1, 1:3] - x[:, 2, 1:3], (1, 2))
            gap = g.gap.to_numpy() if j == 0 else h[k] - g.height.to_numpy()
            ax.scatter(gap, d, s=16, color=COLOUR[c], alpha=0.75, lw=0)
            ax.text(0.04, 0.93 - 0.07 * (c == "DEC"), f"{FLAT[c]}, R² = {t[c, key]:.2f}", transform=ax.transAxes, color=COLOUR[c], weight="bold")
        ax.axhline(0, color=grey, lw=0.7)
        ax.axvline(0, color=grey, lw=0.7)
        ax.set_title(label, loc="left", weight="bold", size=11)
        ax.set_xlabel("ERA5 surface minus station (m)")
        ax.set_xlim(-950, 1100)
        ax.set_ylim(-6, 6.5)
        if not j:
            ax.set_ylabel("Correction by CHELSA (°C)")
    finish(pdf, f, "Added after scoring. The right panel uses ERA5's published surface height. Slopes are 4.9 °C per km in Germany and 5.6 in France.\nSwitzerland rises from 0.87 to 0.99, so the narrow failure in Synthesis A probably came from our height estimate.")


def errors(pdf):
    v = read("validation")
    v = v[v["product"] == "CHELSA"].set_index(["measure", "region"])
    f = page(4, "The same weaknesses in every region", "Average per station and year. Filled dots are stations, open dots are CHELSA.")
    items = [("warm_days", "Days ≥25 °C"), ("hot_dry", "Hot, dry days"), ("frost_days", "Frost days"), ("dry14", "Dry spells of 14 days"), ("wet_days", "Wet days"), ("wettest_day", "Wettest day (mm)")]
    for i, (m, title) in enumerate(items):
        ax = f.add_axes([0.15 + (i % 3) * 0.275, 0.48 - (i // 3) * 0.32, 0.21, 0.2])
        for j, c in enumerate(ALL):
            r = v.loc[m, c]
            ax.plot([r.observed, r.estimate], [j, j], color=COLOUR[c], lw=1.6)
            ax.scatter(r.observed, j, s=46, color=COLOUR[c], zorder=3)
            ax.scatter(r.estimate, j, s=46, facecolor="white", edgecolor=COLOUR[c], lw=1.6, zorder=3)
        ax.set_yticks(range(4), [NAME[c] for c in ALL] if i % 3 == 0 else [""] * 4)
        ax.set_ylim(3.6, -0.6)
        ax.set_xlim(left=0)
        ax.set_title(title, loc="left", size=10.5, weight="bold")
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    finish(pdf, f, "Too few warm days, too few hot, dry days, too many wet days and too weak wettest days in all four regions.\nIn France CHELSA misses 27 of 74 hot, dry days a year. ERA5 misses more. Frost errors change sign between regions.")


def transfer(pdf):
    t = read("transfer-averages")
    f = page(5, "Rules based on averages do not travel", "Error of each approach at the new stations, relative to a model of averages trained inside the region (dashed line).")
    for j, c in enumerate(["DEC", "FRM"]):
        q = t[t.region == c].set_index("measure")
        q = q.loc[[m for m in MEASURES if m in q.index]]
        ax = f.add_axes([0.26 + j * 0.36, 0.17, 0.29, 0.49])
        y = np.array([list(MEASURES).index(m) for m in q.index])
        ax.barh(y - 0.19, q.error_elsewhere / q.error_inside, 0.36, color=clay, label="Averages, trained in the old regions")
        ax.barh(y + 0.19, q.error_chelsa / q.error_inside, 0.36, color=teal, label="CHELSA")
        ax.axvline(1, color=ink, lw=1, ls="--")
        ax.set_ylim(11.6, -0.6)
        ax.set_yticks(range(12), list(TEXT.values()) if not j else [""] * 12)
        ax.tick_params(axis="y", length=0)
        ax.set_title(FLAT[c], loc="left", weight="bold", size=11)
        ax.set_xlim(0, 4.6)
        ax.set_xlabel("Error ratio")
        if not j:
            ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(-0.75, 1.17), ncol=2, fontsize=9)
        else:
            for m in MEASURES:
                if m not in q.index:
                    ax.text(0.08, list(MEASURES).index(m), "needs daily means", va="center", size=8, color="#6f838c")
    n = (t.error_chelsa < t.error_elsewhere).groupby(t.region).sum()
    finish(pdf, f, f"CHELSA beats averages trained elsewhere on {n['DEC']} of 12 German and {n['FRM']} of 8 French measures. Local averages usually beat both.\nIn France 77% of stations are warmer than any station used for training.")


def pairs(pdf):
    s = read("pair-scores")
    s = s[(s.rule == "main") & (s["product"] == "CHELSA")].set_index(["measure", "country"])
    words = {"real and recovered": ("Recovered", teal), "real, recovery uncertain": ("Uncertain", "#a9d3cf"), "real but missed": ("Missed", clay),
             "mostly noise": ("Not lasting", pale), "too little data": ("Too little data", pale)}
    cells, colours = [], []
    for m in MEASURES:
        got = [words[s.label[m, c]] if (m, c) in s.index else ("–", pale) for c in ALL]
        cells.append([g[0] for g in got])
        colours.append([g[1] for g in got])
    f = page(6, "Similar averages hide differences everywhere", "Does CHELSA recover lasting differences between places with similar average temperature and rain?")
    ax = f.add_axes([0.3, 0.13, 0.64, 0.56])
    table(ax, cells, colours, list(TEXT.values()), [NAME[c] for c in ALL])
    p = s.pairs.groupby("country").max()
    finish(pdf, f, f"Pairs: {p['NLD']:.0f} Dutch, {p['CHE']:.0f} Swiss, {p['DEC']:.0f} German and {p['FRM']:.0f} French, without 2016. Frost, warm days and hot, dry days differ lastingly in all four.\nThe Dutch successes do not repeat in Germany. The French success, dry spells, is shared by ERA5.")


def main():
    with PdfPages("reports/highres_report_session16_v1_2026-12-22.pdf") as pdf:
        for p in (regions, method, height, errors, transfer, pairs):
            p(pdf)


if __name__ == "__main__":
    main()
