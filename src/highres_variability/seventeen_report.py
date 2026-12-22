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
    f = page(1, "Trust the years and the pattern, seldom the amount", "Best product per measure and use, judged against simple alternatives. The letter is the product.")
    letter = {"CHELSA": "C", "ERA5": "E", "Land": "L", "AgERA5": "A"}
    for i, (use, title) in enumerate([("amount", "How much?"), ("pattern", "Which place\nhas more?"), ("years", "Which year\nhad more?"), ("similar places", "Places with\nsimilar averages")]):
        ax = f.add_axes([0.25 + i * 0.175, 0.13, 0.16, 0.57])
        q = [[r.loc[(m, use, c)] for c in ALL] for m in TEXT]
        table(ax, [[letter.get(x["product"], "") for x in row] for row in q], [[FILL[x.label] for x in row] for row in q], list(TEXT.values()) if i == 0 else [""] * len(TEXT), [SHORT[c] for c in ALL], 8)
        ax.set_title(title, size=9.5, weight="bold", pad=22)
        ax.tick_params(length=0)
    f.legend(handles=[Patch(color=v, label=k.capitalize()) for k, v in FILL.items()], loc="upper left", bbox_to_anchor=(0.055, 0.105), ncol=4, frameon=False)
    finish(pdf, f, "C = CHELSA, E = ERA5, L = ERA5-Land, A = AgERA5. E-OBS probably uses these stations. Dutch labels are provisional.")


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
    q, e = read("reanalysis-spread"), read("era5-ensemble")
    f = page(7, "SPREAD", "DECK")
    names = ["midpoint", "rain", "wet_days", "frost_days", "warm_days", "wettest_day", "dry14", "hot_dry"]
    kinds = [("range_same_height", "Three reanalyses, same height", clay), ("range_foundation", "Three reanalyses after CHELSA-like steps", sand), ("range_era5_products", "Four ERA5-based products", teal)]
    a = q.merge(e[["region", "measure", "member_sd_region"]], on=["region", "measure"]).set_index(["region", "measure"])
    for i, c in enumerate(ALL):
        ax = f.add_axes([0.21 + (i % 2) * 0.4, 0.455 - (i // 2) * 0.32, 0.33, 0.235])
        p = a.loc[c].loc[names]
        den = np.where(p.index == "midpoint", 10, p.observed)  # Temperature: 1 degC is drawn as 10
        for j, (k, label, colour) in enumerate([*kinds, ("member_sd_region", "ERA5's own ensemble (SD)", ink)]):
            ax.barh(np.arange(len(names)) + (j - 1.5) * 0.2, 100 * p[k] / den, 0.19, color=colour, label=label)
        ax.set_yticks(range(len(names)), [TEXT[n] if n != "midpoint" else "Temperature (10 = 1 °C)" for n in names] if i % 2 == 0 else [""] * len(names))
        ax.invert_yaxis()
        ax.set_title(FLAT[c], loc="left", weight="bold", size=10)
        clean(ax)
        if i > 1:
            ax.set_xlabel("% of the observed average")
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.765), ncol=2, frameon=False, fontsize=8.5)
    finish(pdf, f, "Range of regional averages. The third bar is what a user sees when comparing products that all start from ERA5.")


def main():
    with PdfPages("reports/session-17.pdf") as pdf:
        for draw in (labels, uncertainty, steps, heat, monthly, foundation, spread):
            draw(pdf)


if __name__ == "__main__":
    main()
