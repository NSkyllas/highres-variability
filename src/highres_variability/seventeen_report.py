"""Illustrate Session 17: labels, uncertainty, sources of error and the comparison of reanalyses."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Patch
import numpy as np
import pandas as pd

from .seventeen import ALL, MEASURES, OUT
from .sixteen_report import COLOUR, FLAT, grey, pale, table
from .twelve_report import clay, finish, ink, teal

sand = "#e3b778"
SHORT = {"NLD": "NL", "CHE": "CH", "DEC": "DE", "FRM": "FR"}
TEXT = {k: v[0] for k, v in MEASURES.items()}
SIZE = {"small": teal, "moderate": sand, "large": clay, "percentage only": pale}
FILL = {"use": teal, "use with care": sand, "don't use": clay, "untested": pale}


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def page(n, title, deck):
    f = plt.figure(figsize=(10, 7.4))
    f.text(0.065, 0.935, "HIGHRES VARIABILITY    /    17    •    WHAT CAN BE TRUSTED FOR WHAT", color=teal, weight="bold")
    f.text(0.935, 0.935, f"1990–2019    /    {n:02d}", color=teal, weight="bold", ha="right")
    f.text(0.065, 0.85, title, size=21, weight="bold")
    f.text(0.065, 0.785, deck, size=11)
    return f


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)


def labels(pdf):
    r = read("recommendations").set_index(["measure", "use", "region"])
    a = read("amount").query("best").set_index(["measure", "region"])
    f = page(1, "What can each measure be used for?", "Best product per measure and use. Under How much, the number is the error divided by normal yearly variation.")
    letter = {"CHELSA": "C", "ERA5": "E", "Land": "L", "AgERA5": "A"}
    for i, (use, title) in enumerate([("amount", "How much?"), ("pattern", "Which place\nhas more?"), ("years", "Which year\nhad more?"), ("similar places", "Places with\nsimilar averages")]):
        ax = f.add_axes([[0.25, 0.505, 0.655, 0.805][i], 0.15, [0.24, 0.135, 0.135, 0.135][i], 0.55])
        q = [[r.loc[(m, use, c)] for c in ALL] for m in TEXT]
        text, colour = [[letter.get(x["product"], "") for x in row] for row in q], [[FILL[x.label] for x in row] for row in q]
        if use == "amount":
            cells = [[a.loc[(m, c)] if (m, c) in a.index else None for c in ALL] for m in TEXT]
            mark = {"yes": "+", "no": "−", "unclear": ""}
            text = [["" if x is None else f"{letter[x['product']]} " + (f"{x.percent:.0f}%" if x["size"] == "percentage only" else f"{x.ratio:.1f}") + mark[x.better] for x in row] for row in cells]
            colour = [["white" if x is None else SIZE[x["size"]] for x in row] for row in cells]
        table(ax, text, colour, list(TEXT.values()) if i == 0 else [""] * len(TEXT), [SHORT[c] for c in ALL], 7 if use == "amount" else 8)
        ax.set_title(title, size=9.5, weight="bold", pad=22)
        ax.tick_params(length=0)
    names = ["Use / small error", "Use with care / moderate", "Don't use / large", "Untested / percentage only"]
    f.legend(handles=[Patch(color=v, label=k) for k, v in zip(names, FILL.values())], loc="upper left", bbox_to_anchor=(0.055, 0.13), ncol=4, frameon=False)
    finish(pdf, f, "C = CHELSA, E = ERA5, L = ERA5-Land, A = AgERA5. + better, − worse than the regional station average.")


def uncertainty(pdf):
    u = read("uncertainty")
    f = page(2, "The shared error is the largest uncertainty", "Four sources, as a percentage of the observed average. Comparing ERA5-based products shows only the third.")
    names = ["rain", "wet_days", "frost_days", "warm_days", "wettest_day", "dry14", "hot_dry"]
    kinds = [("years", "Limited years", grey), ("station_sample", "Choice of stations", ink), ("product_range", "Choice among ERA5-based products", sand), ("shared_error", "Error they share", clay)]
    for i, c in enumerate(ALL):
        ax = f.add_axes([0.21 + (i % 2) * 0.4, 0.455 - (i // 2) * 0.32, 0.33, 0.235])
        q = u[u.region == c].set_index("measure").loc[names]
        for j, (k, label, colour) in enumerate(kinds):
            ax.barh(np.arange(len(names)) + (j - 1.5) * 0.2, 100 * q[k].abs() / q.observed, 0.19, color=colour, label=label)
        ax.set_yticks(range(len(names)), [TEXT[n] for n in names] if i % 2 == 0 else [""] * len(names))
        ax.invert_yaxis()
        ax.set_xlim(0, 90)
        ax.set_title(FLAT[c], loc="left", size=10, weight="bold")
        clean(ax)
        if i > 1:
            ax.set_xlabel("% of the observed average")
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.765), ncol=4, frameon=False, fontsize=9)
    finish(pdf, f, "Not additive. Half the 95% range for years and stations, range for products, absolute mean error for the shared part.")


def steps(pdf):
    e = read("chelsa-steps").set_index(["region", "measure"])
    f = page(3, "Two simple steps explain nearly all of CHELSA's gain", "Error of ERA5, then with a fixed height correction and CHELSA's monthly rain, then of CHELSA itself. ERA5 = 100.")
    names = ["midpoint", "rain", "frost_days", "warm_days", "wet_days", "wettest_day", "dry_spell", "dry14", "hot_dry"]
    for i, c in enumerate(["CHE", "FRM"]):
        ax = f.add_axes([0.23 + i * 0.385, 0.14, 0.325, 0.54])
        q = e.loc[c].loc[names]
        for j, (k, label, colour) in enumerate([("ERA5", "ERA5", grey), ("Step", "ERA5 with fixed height correction and monthly rain", sand), ("CHELSA", "CHELSA", teal)]):
            ax.barh(np.arange(len(names)) + (j - 1) * 0.26, 100 * q[f"{k}_error"] / q.ERA5_error, 0.25, color=colour, label=label)
        ax.set_yticks(range(len(names)), [TEXT[n] for n in names] if i == 0 else [""] * len(names))
        ax.invert_yaxis()
        ax.set_xlabel("Average station error, ERA5 = 100")
        ax.set_title(FLAT[c], loc="left", weight="bold", size=10)
        clean(ax)
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.76), ncol=3, frameon=False)
    finish(pdf, f, "The middle series only locates errors. It is not a product.")


def heat(pdf):
    h = read("heat").query("product=='CHELSA'").set_index(["region", "rule"])
    f = page(4, "Judge heat against each series' own climate", "Share of hot station days that are also hot in CHELSA. The black line is what chance would give.")
    rules = [("25 °C", "Fixed 25 °C", grey), ("station's local", "Station's local threshold", sand), ("own local", "Each its own local threshold", teal)]
    for i, (k, title) in enumerate([("detected", "Hot days"), ("spell_detected", "Hot spells of at least 5 days")]):
        ax = f.add_axes([0.08 + i * 0.45, 0.17, 0.4, 0.47])
        for j, (r, label, colour) in enumerate(rules):
            q = h.xs(r, level="rule").loc[ALL]
            x = np.arange(4) + (j - 1) * 0.27
            ax.bar(x, 100 * q[k], 0.25, color=colour, label=label)
            ax.hlines(100 * q["chance" if i == 0 else "spell_chance"], x - 0.125, x + 0.125, color="black", lw=1.6)
        ax.set_xticks(range(4), [FLAT[c].replace(" ", "\n", 1) for c in ALL], size=8.5)
        ax.set_ylim(0, 100)
        ax.set_ylabel("% found")
        ax.set_title(title, loc="left", weight="bold")
        clean(ax)
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.76), ncol=3, frameon=False)
    finish(pdf, f, "Local threshold: 90th percentile of April–September maxima. With own thresholds, only the timing is tested.")


def monthly(pdf):
    m = read("monthly-enough").set_index(["region", "measure"])
    f = page(5, "Monthly data rank places, seldom years", "Share of variation that monthly station data explain, tested on stations or years left out.")
    names = [n for n in TEXT if n not in ("midpoint", "rain")]
    for i, (k, title) in enumerate([("places_monthly", "Differences between places"), ("years_months", "Differences between years")]):
        ax = f.add_axes([0.25 + i * 0.36, 0.13, 0.32, 0.56])
        ax.axvspan(0, 50, color="#f6e3da", lw=0)
        ax.axvspan(80, 100, color="#dcebea", lw=0)
        for c in ALL:
            q = [100 * m[k].get((c, n), np.nan) for n in names]
            ax.scatter(np.maximum(q, 0), range(len(names)), color=COLOUR[c], s=42, label=FLAT[c], zorder=3)
        ax.set_yticks(range(len(names)), [TEXT[n] for n in names] if i == 0 else [""] * len(names))
        ax.set_xlim(-3, 101)
        ax.set_ylim(len(names) - 0.4, -0.6)
        ax.grid(axis="y", color=pale)
        ax.set_xlabel("% explained")
        ax.set_title(title, loc="left", weight="bold", size=10)
        clean(ax)
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.765), ncol=4, frameon=False)
    finish(pdf, f, "Red: daily data needed. Green: monthly data enough. Values below zero are drawn at zero.")


def foundation(pdf):
    t = read("reanalysis-scores").query("state=='same height'").set_index(["region", "measure", "reanalysis"])
    f = page(6, "Which errors belong to ERA5, and which to all reanalyses?", "Regional error at the same height, as a percentage of the observed average.")
    names = ["wet_days", "heavy_days", "frost_days", "warm_days", "wettest_day", "dry_spell", "dry14", "hot_dry"]
    for i, c in enumerate(ALL):
        ax = f.add_axes([0.21 + (i % 2) * 0.4, 0.455 - (i // 2) * 0.32, 0.33, 0.235])
        for b, colour, mark in (("ERA5", ink, "o"), ("MERRA-2", clay, "s"), ("JRA-3Q", teal, "^")):
            q = [100 * t.bias[c, n, b] / t.observed[c, n, b] for n in names]
            ax.scatter(q, range(len(names)), color=colour, marker=mark, s=38, label=b, zorder=3)
        ax.axvline(0, color="black", lw=0.8)
        ax.set_xlim(-100, 125)
        ax.set_yticks(range(len(names)), [TEXT[n] for n in names] if i % 2 == 0 else [""] * len(names))
        ax.invert_yaxis()
        ax.grid(axis="y", color=pale)
        ax.set_title(FLAT[c], loc="left", weight="bold", size=10)
        clean(ax)
        if i > 1:
            ax.set_xlabel("% of the observed average")
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.765), ncol=3, frameon=False)
    finish(pdf, f, "ERA5 from ECMWF, MERRA-2 from NASA, JRA-3Q from the Japan Meteorological Agency. They share many observations, so agreement is not proof.")


def spread(pdf):
    q = read("reanalysis-uncertainty").set_index(["region", "measure"])
    names = ["rain", "wet_days", "frost_days", "warm_days", "wettest_day", "dry_spell", "dry14", "hot_dry"]
    f = page(7, "How far apart are the reanalyses, and how far from the stations?", "Percentage of the observed value. Short sand beside long red: they agree, but miss the stations.")
    for i, c in enumerate(ALL):
        ax = f.add_axes([0.21 + (i % 2) * 0.4, 0.455 - (i // 2) * 0.32, 0.33, 0.235])
        p = q.loc[c].loc[names]
        for j, (k, label, colour) in enumerate([("between", "Difference between reanalyses", sand), ("error", "Their error against stations", clay)]):
            ax.barh(np.arange(len(names)) + (j - 0.5) * 0.36, 100 * p[k] / p.observed, 0.34, color=colour, label=label)
        ax.set_yticks(range(len(names)), [TEXT[n] for n in names] if i % 2 == 0 else [""] * len(names))
        ax.invert_yaxis()
        ax.set_xlim(0, 80)
        ax.set_title(FLAT[c], loc="left", weight="bold", size=10)
        clean(ax)
        if i > 1:
            ax.set_xlabel("% of the observed average")
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.765), ncol=2, frameon=False)
    finish(pdf, f, "ERA5, MERRA-2 and JRA-3Q at station height. They share many observations, so their difference is a minimum uncertainty.")


def owner(pdf):
    o = read("error-owner").set_index(["use", "measure", "region"])
    fill = {"small error": teal, "ERA5's, partly repaired": sand, "ERA5's, passed on": clay, "added by CHELSA": ink}
    f = page(8, "Whose error is it, ERA5's or CHELSA's?", "The number is CHELSA's average station error as a percentage of ERA5's. Below 100, CHELSA repaired part of it.")
    for i, (use, title) in enumerate([("amount", "How much?"), ("years", "Which year had more?")]):
        ax = f.add_axes([0.27 + i * 0.34, 0.13, 0.3, 0.57])
        text, colour = [], []
        for m in TEXT:
            have = [(use, m, c) in o.index for c in ALL]
            q = [o.loc[(use, m, c)] if h else None for c, h in zip(ALL, have)]
            text.append(["" if x is None else f"{100 * x.chelsa_error / x.era5_error:.0f}" for x in q])
            colour.append([pale if x is None else fill[x.label] for x in q])
        table(ax, text, colour, list(TEXT.values()) if i == 0 else [""] * len(TEXT), [SHORT[c] for c in ALL], 8)
        ax.set_title(title, size=9.5, weight="bold", pad=22)
        ax.tick_params(length=0)
    f.legend(handles=[Patch(color=v, label=k[0].upper() + k[1:]) for k, v in fill.items()] + [Patch(color=pale, label="Untested")], loc="upper left", bbox_to_anchor=(0.055, 0.115), ncol=5, frameon=False, fontsize=9)
    finish(pdf, f, "Small error: at most half the normal variation between years. A limit chosen by judgement.")


def gridding(pdf):
    t = read("dutch-gridding").set_index("measure")
    names = ["rain", "wet_days", "dry14", "dry_spell", "wettest_day", "warm_days", "frost_days", "hot_dry"]
    f = page(9, "How much error comes from making a 1 km grid?", "The Netherlands, at 25 stations. The KNMI maps are observations turned into a grid. Stations are zero.")
    ax = f.add_axes([0.27, 0.16, 0.65, 0.52])
    p = t.loc[names]
    for j, (k, label, colour) in enumerate([("map_minus_station", "KNMI map minus station", sand), ("chelsa_minus_station", "CHELSA minus station", clay)]):
        ax.barh(np.arange(len(names)) + (j - 0.5) * 0.36, 100 * p[k] / p.station, 0.34, color=colour, label=label)
    ax.axvline(0, color="black", lw=0.8)
    ax.set_yticks(range(len(names)), [TEXT[n] for n in names])
    ax.invert_yaxis()
    ax.set_xlabel("Difference from stations, % of the station average")
    clean(ax)
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.765), ncol=2, frameon=False)
    finish(pdf, f, "Temperature maps use these same stations. The rain map uses other gauges, so its difference is not gridding alone.")


def main():
    with PdfPages("reports/session-17.pdf") as pdf:
        for draw in (labels, uncertainty, steps, heat, monthly, foundation, spread, owner, gridding):
            draw(pdf)


if __name__ == "__main__":
    main()
