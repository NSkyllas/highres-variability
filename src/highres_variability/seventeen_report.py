"""The Session 17 report: what CHELSA can be used for, how wrong it is, whose error that is and how sure we are."""

import json
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Patch
import numpy as np
import pandas as pd

from .download import ROOT
from .seventeen import ALL, MEASURES, OUT
from .sixteen_report import COLOUR, grey, outline, pale, table
from .sixteen_sites import CACHE, REGIONS
from .twelve_report import clay, ink, teal

sand = "#e3b778"
PLACE = {"NLD": "Netherlands", "CHE": "Switzerland", "DEC": "Germany", "FRM": "France"}
TEXT = {
    **{k: v[0] for k, v in MEASURES.items()},
    "wet_days": "Rainy days",
    "heavy_days": "Days of 20+ mm rain",
    "warm_days": "Days of 25+ °C",
    "dry14": "Dry spells of 14+ days",
    "hot_dry": "Hot, dry days",
    "temp_sd": "Temperature variation between years",
    "rain_sd": "Rain variation between years",
    "dry_persistence": "Share of 7-day dry spells reaching 14",
    "late_frost": "Frost after spring warming",
    "window14": "14-day mild spring window",
}
MAIN = ["midpoint", "rain", "wet_days", "heavy_days", "wettest_day", "dry_spell", "dry14", "frost_days", "warm_days", "hot_dry"]
SIZE = {"small": teal, "moderate": sand, "large": clay}


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def span(v, scale=100, digits=0, unit="%"):
    """The range of a few values, as text."""
    v = np.abs(np.asarray(v, float)) * scale
    lo, hi = (f"{q:.{digits}f}" for q in (v.min(), v.max()))
    return f"{lo}{unit}" if lo == hi else f"{lo}–{hi}{unit}"


def para(f, x, y, text, width=109, size=10.5, **k):
    """Wrapped text. Returns the height where the next paragraph can start."""
    lines = textwrap.wrap(text.replace(" °C", "\u00a0°C"), width)
    f.text(x, y, "\n".join(lines), size=size, va="top", linespacing=1.45, **k)
    return y - (len(lines) * size * 1.45 + 6) / 72 / f.get_figheight()


def page(n, title, *lead):
    f = plt.figure(figsize=(10, 7.4))
    f.text(0.065, 0.955, "WHAT CAN CHELSA BE TRUSTED FOR?    /    SESSION 17    /    DRAFT", color=teal, weight="bold", size=9)
    f.text(0.935, 0.955, f"{n}", color=teal, weight="bold", ha="right", size=9)
    f.text(0.065, 0.885, title, size=19, weight="bold")
    y = 0.857
    for p in lead:
        y = para(f, 0.065, y, p)
    return f


def box(f, text, label, y=0.028, height=0.1):
    f.patches.append(FancyBboxPatch((0.065, y), 0.87, height, boxstyle="round,pad=0,rounding_size=0.008", transform=f.transFigure, fc="#eef5f4", ec="none"))
    f.text(0.08, y + height - 0.014, label, weight="bold", color=teal, size=10, va="top")
    para(f, 0.08, y + height - 0.04, text, 116, 10)


def note(f, text, y=0.155):
    para(f, 0.065, y, text, 135, 8.5, color="#5d727d")


def clean(ax):
    ax.spines[["top", "right"]].set_visible(False)


def rows(ax, names, first=True):
    ax.set_yticks(range(len(names)), [TEXT[n] for n in names] if first else [""] * len(names))
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.tick_params(axis="y", length=0)
    clean(ax)


def grid(f, cells, x, y, widths, heights, header, size=9.5, wrap=()):
    """A plain text table."""
    for i, row in enumerate([header, *cells]):
        left = x
        for j, (t, w) in enumerate(zip(row, widths)):
            colour = {"Yes": teal, "Yes, with care": "#a9762a", "No": clay, "Held": teal, "Failed": clay}.get(t.split(":")[0], ink)
            f.text(left, y, "\n".join(textwrap.wrap(t.replace(" °C", "\u00a0°C"), wrap[j])), size=size, va="top", linespacing=1.35, weight="bold" if i == 0 or (colour != ink) else "normal", color=teal if i == 0 else colour)
            left += w
        y -= 0.034 if i == 0 else heights[i - 1] if isinstance(heights, list) else heights
        f.add_artist(plt.Line2D([x, 0.935], [y + 0.008] * 2, color=pale, lw=1))
    return y


def numbers():
    a = read("amount").query("product=='CHELSA'").set_index(["measure", "region"])
    s = read("scores").query("product=='CHELSA'").set_index(["use", "measure", "region"])
    return a, s


def answer(n):
    a, s = numbers()
    off = {m: span((a.bias / a.observed)[m]) for m in ("wet_days", "warm_days", "dry14", "wettest_day")}
    s = s.sort_index()
    r = lambda m: span(s.r["years", m], 1, 2, "")
    k = lambda m: span(s["rank"]["pattern", m], 1, 2, "")
    h = read("heat").query("product=='CHELSA' and rule=='own local'").detected
    f = page(
        n,
        "CHELSA ranks years and places, but miscounts extremes",
        "CHELSA is good at showing which years and days were unusual, and which places in a region are warmer or wetter, but not at counting extremes. It counts too many rainy days and too few hot days and "
        "long dry spells. Most of that error comes from ERA5, the global weather reconstruction it is built on, and other reconstructions share much of it. So check counts against local stations.",
        "Between places with similar averages, CHELSA is rarely convincing.",
    )
    cells = [
        ["Which years had more warm, frost or rainy days?", "Yes", f"Agreement with stations {span(s.r['years'][['warm_days', 'frost_days', 'wet_days']], 1, 2, '')}, where 1 is perfect"],
        ["When was it unusually hot at this place?", "Yes", f"Finds {span(h)} of hot days, if hot is judged against CHELSA's own climate"],
        ["Which places in a region are warmer or wetter on average?", "Yes", f"Order of places agrees {k('midpoint')} for temperature and {k('rain')} for rain"],
        ["Which years had long dry spells or an extreme wettest day?", "Yes, with care", f"Agreement only {span(s.r['years'][['dry_spell', 'dry14']], 1, 2, '')} and {r('wettest_day')}"],
        ["How many rainy days, hot days or long dry spells were there?", "No", f"Rainy days {off['wet_days']} too many. Days of 25+ °C {off['warm_days']} and dry spells of 14+ days {off['dry14']} too few"],
        ["Which of two places with similar averages is more extreme?", "No", "Convincing in only 2 of 27 tested cases, both Dutch"],
    ]
    y = grid(f, cells, 0.065, 0.67, [0.34, 0.14, 0.39], 0.066, ["Your question", "Use CHELSA?", "Why"], wrap=(46, 20, 52))
    para(f, 0.065, y - 0.008, "For amounts, simply taking the average of other stations in the region is more often better than CHELSA than worse (page 4). Long averages are a different matter. CHELSA clearly improves average temperature and yearly rain over ERA5 in the three regions with hills or mountains (page 6). All results are for 1990–2019 in four European regions.", 116, 10)
    note(f, "This is a draft. Boxes called “What it means” are marked as agreed or proposed. Agreed means by the maintainer, the researcher who leads this project. The technical guide, docs/session-17.md, links every number to its table.", 0.085)
    return f


def compared(n):
    f = page(
        n,
        "We compared climate products with weather stations",
        "A climate product estimates the weather everywhere, also where nobody measured. We read each product at the exact place of a weather station and compared the two, "
        "day by day, for 1990–2019. Stations are the reference in all four regions.",
    )
    s = pd.read_csv("results/session-16/stations.csv", dtype={"station": str})
    ax = f.add_axes([0.03, 0.13, 0.42, 0.58])
    for c in json.loads((ROOT / "countries.json").read_text())["features"]:
        if c["properties"]["ADM0_A3"] in ("NLD", "CHE", "DEU", "FRA", "BEL", "LUX", "ITA", "ESP", "AUT", "CZE", "POL"):
            outline(ax, c["geometry"], color="#c4d0d5", lw=0.7)
    for g in json.loads((CACHE / "regions.json").read_text()):
        if g["properties"]["iso_3166_2"] in sum(REGIONS.values(), []):
            outline(ax, g["geometry"], color="#7d929b", lw=0.8)
    used = read("amount").groupby("region").stations.max()
    for c, x, y, t in [("NLD", 0.7, 53.6, "Netherlands"), ("CHE", 10.7, 46.0, "Switzerland"), ("DEC", 9.6, 54.6, "Central-eastern Germany"), ("FRM", 1.2, 44.9, "Mediterranean\nFrance")]:
        g = s[s.country == c]
        ax.scatter(g.lon, g.lat, s=8, color=COLOUR[c], zorder=3)
        ax.text(x, y, f"{t}\n{used[c]} stations", color=COLOUR[c] if c != "NLD" else "#6f838c", weight="bold", size=9, bbox=dict(fc="white", ec="none", pad=1), zorder=4)
    ax.set_xlim(1, 16)
    ax.set_ylim(41.8, 55)
    ax.set_aspect(1 / np.cos(np.deg2rad(48)))
    ax.axis("off")
    x, y = 0.49, 0.70
    for head, text in [
        ("CHELSA", "Daily temperature and rain on a map of about 1 km. Version 2.1. It starts from ERA5, corrects temperature for height, spreads rain using wind and terrain, and adjusts monthly rain to gauges."),
        ("ERA5", "A reanalysis: a weather model kept close to past measurements. One value for about every 25 km. It is the foundation of CHELSA, and of ERA5-Land and AgERA5, two finer versions of about 10 km."),
        ("MERRA-2 and JRA-3Q", "Two other reanalyses, American and Japanese. They show whether an error belongs to ERA5 or to reanalyses in general."),
        ("Other products", "E-OBS is interpolated from stations, probably many of ours, so we cannot test it fairly or recommend it. WorldClim and TerraClimate give one value a month and appear only in the guide and on page 12."),
    ]:
        f.text(x, y, head, weight="bold", color=teal, size=10.5, va="top")
        y = para(f, x, y - 0.027, text, 62, 10) - 0.012
    note(f, "Dots are all candidate stations. The numbers are the stations with at least 20 complete years in every daily product. The year 2016 is left out everywhere, because of a fault in CHELSA. "
         "The fault affects CHELSA's temperature in hilly land. On the next pages, regions are named by their country only.", 0.115)
    return f


def measured(n):
    f = page(
        n,
        "What we measured, and what counts as good",
        "Each measure is calculated per station and year, in the same way for stations and products. We checked 17 measures. The ten most useful for ecology are shown in this report.",
    )
    cells = [
        ["Average temperature, annual rain", "Midpoint of each day's lowest and highest temperature, averaged over the year. Rain is added up over the year"],
        ["Rainy day, dry day", "At least 1 mm of rain. Below that, the day is dry"],
        ["Wettest day, days of 20+ mm", "The largest daily rain of the year, and the number of days with at least 20 mm"],
        ["Longest dry spell, dry spells of 14+ days", "Dry days in a row: the longest run of the year, and the number of runs of at least 14 days"],
        ["Frost day, day of 25+ °C", "Lowest temperature below 0 °C, and highest temperature of at least 25 °C"],
        ["Hot, dry day", "April–September day of 25+ °C inside a dry spell of at least 7 days"],
    ]
    y = grid(f, cells, 0.065, 0.775, [0.31, 0.56], [0.056, 0.037, 0.037, 0.056, 0.037, 0.04], ["Measure", "Definition"], 9.5, (50, 80))
    y = para(f, 0.065, y - 0.004, "The seven others: how much temperature and rain vary between years, the change from day to day, the share of 7-day dry spells that reach 14 days, the longest frost spell, frost after spring warming, and a mild 14-day spring window. "
             "Four of these need a recorded daily average temperature, which is missing for France and JRA-3Q. That gives 64 cases: 17 measures in three regions and 13 in France.", 116, 9.5) - 0.012
    cells = [
        ["Planned or added?", "All questions were planned before scoring, except whose error it is (page 6) and the Dutch maps (page 9). The limits for a small error (page 4) and a second monthly test (page 11) were also added afterwards"],
        ["“Clearly” or “clear”", "The 95% range of the difference does not include zero. We get it by recalculating 2,000 times with different groups of stations. Groups are blocks of 50 km, a judgement"],
        ["Enough data", "At least 20 complete years per station, 20 stations and 8 groups. This is a judgement"],
        ["Limits in the definitions", "1 mm, 20 mm, 0 °C and 25 °C are common in climate statistics. Seven and 14 days, the hottest 10% and spells of 5 days are judgements, not limits of a species"],
    ]
    grid(f, cells, 0.065, y, [0.22, 0.65], [0.078, 0.056, 0.036, 0.056], ["How we judged", ""], 9.5, (32, 88))
    return f


def counts(n):
    a, _ = numbers()
    b, c = a.bias / a.observed, a["better"].value_counts()
    f = page(
        n,
        "How far off are the numbers?",
        f"CHELSA counts {span(b['wet_days'])} too many rainy days, {span(b['warm_days'])} too few days of 25+ °C and {span(b['dry14'])} too few dry spells of 14+ days. "
        f"A simple guess, the average of the region's other stations, beats CHELSA in {c['no']} of 64 cases. CHELSA beats the guess in {c['yes']}, including 7 of 8 for average temperature and annual rain, and {c['unclear']} are unclear.",
        "Is an error large? We divide it by the normal variation between years at that station (standard deviation). Dutch stations have 27 days of 25+ °C a year, give or take about 10. "
        "CHELSA counts 17, so its error is as large as that normal variation.",
    )
    ax = f.add_axes([0.27, 0.272, 0.665, 0.37])
    digits = {"midpoint": 1, "dry14": 1, "heavy_days": 1}
    cells, colours = [], []
    for m in MAIN:
        q = [a.loc[(m, c)] for c in ALL]
        d = digits.get(m, 0)
        cells.append([f"{v.observed:.{d}f} → {v.observed + v.bias:.{d}f}   " + {"yes": "+", "no": "−", "unclear": "?"}[v.better] for v in q])
        colours.append([SIZE[v["size"]] for v in q])
    unit = {"midpoint": " (°C)", "rain": " (mm)", "wettest_day": " (mm)", "dry_spell": " (days)"}
    table(ax, cells, colours, [TEXT[m] + unit.get(m, "") for m in MAIN], [PLACE[c] for c in ALL], 9.5)
    f.legend(handles=[Patch(color=c, label=k) for k, c in zip(["Small error (up to 0.5)", "Moderate (up to 1)", "Large (above 1)"], SIZE.values())], loc="upper left", bbox_to_anchor=(0.26, 0.272), ncol=3, frameon=False, fontsize=9)
    note(f, "Stations → CHELSA, average per station and year. Colour: average size of the error at single stations, divided by the normal variation between years. Opposite errors cancel in the numbers but not in the colour: "
         f"French frost days look right, but single stations are {a.error['frost_days', 'FRM']:.0f} days off. CHELSA is clearly better (+) or worse (−) than the guess, or it is unclear (?). "
         "The limits 0.5 and 1 are a judgement, set after seeing the results. Moving them changes 2–8 of 47 colours (40 shown). The other 17 cases have no useful yearly variation.", 0.235)
    box(f, "Do not use CHELSA's counts of extremes as they are. A large error can still be the best choice: Swiss stations are on average 1.0 °C off, which is large, but with the regional guess they are 2.9 °C off.", "What it means · proposed")
    return f


def order(n):
    _, s = numbers()
    beyond = s.averages_low["pattern"].dropna()
    f = page(
        n,
        "CHELSA ranks places and years better than it counts",
        "A product can count wrongly and still be useful, if places or years with more are also the ones where it shows more. Here 1 means the same order or the same ups and downs as the stations, "
        "and 0 means no link.",
        "Most places are ranked well. Dutch dry spells of 14+ days are the exception. Between years, temperature and yearly rain follow the stations closely, dry spells and the wettest day only partly.",
    )
    for i, (use, col, title) in enumerate([("pattern", "rank", "Which places have more?"), ("years", "r", "Which years had more?")]):
        ax = f.add_axes([0.25 + i * 0.36, 0.29, 0.32, 0.325])
        for c in ALL:
            ax.scatter([s[col][use, m, c] for m in MAIN], np.arange(len(MAIN)) + (ALL.index(c) - 1.5) * 0.17, color=COLOUR[c], s=30, label=PLACE[c], zorder=3)
        rows(ax, MAIN, i == 0)
        ax.set_xlim(0, 1.02)
        ax.grid(axis="y", color=pale)
        ax.set_title(title, loc="left", weight="bold", size=10.5)
        ax.set_xlabel("Agreement with stations")
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.24, 0.695), ncol=4, frameon=False, fontsize=9.5)
    note(f, "Left: Spearman rank correlation of station averages. Right: correlation of yearly departures from each station's own average, averaged over stations. For places, part of the agreement is simple: "
         f"warmer places have more hot days. Beyond average temperature and rain, CHELSA adds clear information in only {(beyond > 0).sum()} of {len(beyond)} cases (all but those two measures). "
         "A stricter test in Session 16 used pairs of stations within 0.5 °C and 5% of rain. CHELSA clearly recovered their other differences in 2 of the 27 cases with enough pairs.", 0.222)
    box(f, "Use CHELSA to compare years, and places across a region. Be careful with yearly dry spells and the yearly wettest day. For two places with similar averages, check local stations.", "What it means · partly agreed (heat), otherwise proposed")
    return f


def owner(n):
    o = read("error-owner").set_index(["use", "measure", "region"])
    k = o.groupby(["use", "label"]).size()
    fill = {"small error": teal, "ERA5's, partly repaired": sand, "ERA5's, passed on": clay, "added by CHELSA": ink}
    names = ["Small error", "Already in ERA5, partly repaired", "Already in ERA5, passed on", "Added by CHELSA"]
    f = page(
        n,
        "Most of CHELSA's error is already in ERA5",
        "CHELSA starts from ERA5, so we compared their errors at the same stations. If CHELSA's error is clearly smaller, it repaired part of ERA5's. If there is no clear difference, we call it passed on. "
        "Only a clearly larger error counts as added by CHELSA.",
        f"CHELSA added error in {k['amount', 'added by CHELSA']} of 64 cases for amounts and {k['years', 'added by CHELSA']} of 53 for years: Swiss frost after spring warming, and by about 0.01 °C the yearly temperature in three regions. Its repairs are largest for yearly rain, and for temperature where the land is not flat.",
    )
    for i, (use, title) in enumerate([("amount", "How much?"), ("years", "Which years had more?")]):
        ax = f.add_axes([0.27 + i * 0.345, 0.24, 0.32, 0.36])
        text = [[f"{100 * o.chelsa_error[use, m, c] / o.era5_error[use, m, c]:.0f}" for c in ALL] for m in MAIN]
        table(ax, text, [[fill[o.label[use, m, c]] for c in ALL] for m in MAIN], [TEXT[m] for m in MAIN] if i == 0 else [""] * len(MAIN), [PLACE[c] for c in ALL], 9.5)
        ax.tick_params(axis="x", labelsize=8.5)
        ax.set_title(title, size=10.5, weight="bold", pad=20, loc="left")
    f.legend(handles=[Patch(color=c, label=t) for t, c in zip(names, fill.values())], loc="upper left", bbox_to_anchor=(0.055, 0.24), ncol=4, frameon=False, fontsize=9)
    note(f, "The number is CHELSA's average station error as a percentage of ERA5's. 100 means no change, below 100 is better. Green: small error, whatever its source. "
         "The text counts all 17 measures, of which 53 cases have a yearly value. This comparison was added after the first results. It does not show why ERA5 has the error.", 0.2)
    box(f, "A finer map does not repair wrong weather. The likely reason: CHELSA corrects height and monthly rain, but no step in its published method moves rain to another day. So most of ERA5's extra rainy days and missing dry spells stay.", "What it means · proposed")
    return f


def foundation(n):
    t = read("reanalysis-scores").query("state=='same height'").copy()
    t["percent"] = 100 * t.bias / t.observed
    own = read("reanalysis-spread").owner.value_counts()
    f = page(
        n,
        "Other reanalyses make many of the same mistakes",
        "If ERA5 were simply a poor choice, the American and Japanese reanalyses should do better. We compared all three with the same stations, after moving their temperatures to the height of the station.",
        f"Of 52 errors, {own['common']} are shared by all three and only {own['specific to ERA5']} belong to ERA5 alone (Swiss rain and French days of 25+ °C). "
        f"Another {own['mixed']} are mixed and {own['too small to judge']} are too small to judge. For frost days they differ more, and in Germany even on whether there are too many or too few.",
    )
    show = ["wet_days", "dry14", "wettest_day", "warm_days", "frost_days"]
    for i, m in enumerate(show):
        ax = f.add_axes([0.15 + i * 0.16, 0.285, 0.145, 0.285])
        for (b, colour), d in zip({"ERA5": ink, "MERRA-2": clay, "JRA-3Q": teal}.items(), (-0.2, 0, 0.2)):
            q = t[(t.measure == m) & (t.reanalysis == b)].set_index("region").percent.loc[ALL]
            ax.scatter(q, np.arange(4) + d, color=colour, s=40, label=b, zorder=3)
        ax.axvline(0, color="black", lw=0.8)
        ax.set_yticks(range(4), [PLACE[c] for c in ALL] if i == 0 else [""] * 4)
        ax.set_ylim(3.5, -0.5)
        ax.tick_params(axis="y", length=0)
        ax.set_xlim(-72, 72)
        ax.set_xticks([-50, 0, 50])
        ax.grid(axis="x", color=pale)
        ax.set_title(TEXT[m].replace("spells of", "spells\nof"), loc="left", size=9.5, weight="bold")
        clean(ax)
    f.text(0.54, 0.23, "Too few or too weak  ←  error, % of the station average  →  too many or too strong", ha="center", size=9.5)
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.14, 0.655), ncol=3, frameon=False, fontsize=9.5)
    note(f, "Shared: all three err in the same direction, and the smallest error is at least half of ERA5's. ERA5 alone: its error is at least twice the average of the other two. Too small: below the uncertainty from the choice of stations. These limits are a judgement. "
         "Thirteen of the 17 measures. MERRA-2's rain is partly adjusted to gauges.", 0.205)
    box(f, "A CHELSA built on another reanalysis would probably still have too many rainy days and too few dry spells, though perhaps with somewhat smaller errors. We did not test this.", "What it means · agreed")
    return f


def uncertainty(n):
    u = read("uncertainty")
    names = ["rain", "wet_days", "wettest_day", "dry14", "frost_days", "warm_days", "hot_dry"]
    kinds = [("years", "Only 29 years", grey), ("station_sample", "Which stations happen to exist", ink), ("product_range", "Choice among four ERA5-based products", sand), ("shared_error", "Error those products share", clay)]
    q = u[u.measure.isin(names)].copy()
    most = (q.shared_error.abs() >= q[["years", "station_sample", "product_range"]].max(axis=1)).sum()
    r = read("reanalysis-uncertainty").groupby("measure").between_over_error.mean()
    f = page(
        n,
        "Products can agree with each other and still be wrong",
        "People often judge uncertainty by comparing products. CHELSA, ERA5, ERA5-Land and AgERA5 share the same weather, so they also share its errors. "
        f"In {most} of the {len(q)} cases below, the error they share is the largest uncertainty, and comparing them cannot reveal it.",
        f"Comparing the three reanalyses helps only a little. For rainy days, dry spells of 14+ days and the wettest day, the typical difference between them is only {span(r[['wet_days', 'dry14', 'wettest_day']])} of their real error (in the guide, not shown here).",
    )
    for i, c in enumerate(ALL):
        ax = f.add_axes([0.21 + (i % 2) * 0.385, 0.445 - (i // 2) * 0.215, 0.34, 0.155])
        p = q[q.region == c].set_index("measure").loc[names]
        for j, (k, label, colour) in enumerate(kinds):
            ax.barh(np.arange(len(names)) + (j - 1.5) * 0.2, 100 * p[k].abs() / p.observed, 0.19, color=colour, label=label)
        rows(ax, names, i % 2 == 0)
        ax.set_xlim(0, 90)
        for m in names:
            if 100 * abs(p.shared_error[m]) / p.observed[m] < 1:
                ax.text(19, names.index(m) + 0.2, "near 0", color=clay, size=6.5, va="center")
        ax.tick_params(labelsize=8.5)
        ax.set_title(PLACE[c], loc="left", size=9.5, weight="bold", pad=3)
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.055, 0.675), ncol=4, frameon=False, fontsize=8.5, columnspacing=1.2)
    note(f, "Bars are percentages of the station average. Years and stations: half of the 95% range. Products: lowest to highest. Shared error: the average of the four products minus the stations. The four overlap, so do not add them up.", 0.19)
    box(f, "Differences between products or reanalyses often understate the real uncertainty. Stations remain necessary.", "What it means · agreed, “often” added after the independent reading")
    return f


def gridding(n):
    t = read("dutch-gridding").set_index("measure")
    names = ["rain", "wet_days", "wettest_day", "dry_spell", "dry14", "frost_days", "warm_days", "hot_dry"]
    p = t.loc[names]
    share = lambda m: f"{t.share_percent[m]:.0f}%"
    f = page(
        n,
        "In the Netherlands, mapping explains little of the error",
        "Turning point measurements into a map smooths the weather. To see how much this matters, we used the official Dutch 1 km maps, which the weather institute KNMI makes from measurements, and compared them with 25 stations.",
        f"The Dutch maps also have too many rainy days and too few long dry spells, but far less so. The maps' difference equals {share('wet_days')} of CHELSA's error in rainy days, {share('dry14')} for dry spells of 14+ days, "
        f"{share('warm_days')} for days of 25+ °C and {share('wettest_day')} for the wettest day.",
    )
    ax = f.add_axes([0.25, 0.28, 0.67, 0.335])
    for j, (k, label, colour) in enumerate([("map_minus_station", "KNMI map minus station", sand), ("chelsa_minus_station", "CHELSA minus station", clay)]):
        ax.barh(np.arange(len(names)) + (j - 0.5) * 0.36, 100 * p[k] / p.station, 0.34, color=colour, label=label)
    ax.axvline(0, color="black", lw=0.8)
    rows(ax, names)
    ax.set_xlabel("Difference from the stations, % of the station average")
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.24, 0.66), ncol=2, frameon=False, fontsize=9.5)
    note(f, "Added after the first results. The temperature maps are made from these same stations, so they stay close to them, and the effect between stations is probably larger. The rain map uses other gauges and a different 24-hour period, "
         "so its difference is not mapping alone. That is why we draw no conclusion from yearly rain, where the map and CHELSA are both 6% wetter than the stations.", 0.205)
    box(f, "Some difference between a map and a station is normal, but in the Netherlands it seems too small to explain most of CHELSA's error. For temperature our test gives a minimum. The other regions were not tested.", "What it means · proposed")
    return f


def heat(n):
    h = read("heat").query("product=='CHELSA'").set_index(["region", "rule"])
    own, same = h.xs("own local", level="rule").loc[ALL], h.xs("station's local", level="rule").loc[ALL]
    e = read("heat").query("product=='ERA5' and rule=='own local'").detected
    f = page(
        n,
        "CHELSA knows when it was hot, but not how hot",
        f"CHELSA's limit for the hottest 10% of days is {span(own.threshold - own.product_threshold, 1, 1, ' °C')} too low, so many hot days stay below a fixed limit such as 25 °C. "
        "We therefore also planned a second question: was the day hot for that place, so among the hottest 10% from April to September?",
        f"With the station's limit for both, CHELSA finds {span(same.detected)} of the hot days. If CHELSA uses its own limit, it finds {span(own.detected)}, and {span(own.detected * own.observed_days / own.product_days)} of the hot days it shows are real. Hot spells are harder: it then finds {span(own.spell_detected)} of them, fewest in France.",
    )
    rules = [("25 °C", "25 °C for both", grey), ("station's local", "The station's limit for both", sand), ("own local", "Each its own limit", teal)]
    for i, (k, title) in enumerate([("detected", "Hot days"), ("spell_detected", "Hot spells of 5+ days")]):
        ax = f.add_axes([0.1 + i * 0.44, 0.27, 0.39, 0.32])
        for j, (r, label, colour) in enumerate(rules):
            q = h.xs(r, level="rule").loc[ALL]
            x = np.arange(4) + (j - 1) * 0.27
            ax.bar_label(ax.bar(x, 100 * q[k], 0.25, color=colour, label=label), fmt="%.0f", size=8, padding=1)
            ax.hlines(100 * q["chance" if i == 0 else "spell_chance"], x - 0.125, x + 0.125, color="black", lw=1.6, label="Expected by luck" if j == 2 else None)
        ax.set_xticks(range(4), [PLACE[c] for c in ALL], size=9)
        ax.set_ylim(0, 100)
        ax.set_ylabel("Found by CHELSA (%)" if i == 0 else "")
        ax.set_title(title, loc="left", weight="bold", size=10.5)
        clean(ax)
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.09, 0.665), ncol=4, frameon=False, fontsize=9)
    note(f, f"The timing comes from ERA5, which finds {span(e)} with its own limit. In France 25 °C is an ordinary summer day, so luck alone finds {100 * h.chance['FRM', '25 °C']:.0f}%. Luck is estimated by comparing different years.", 0.19)
    box(f, "CHELSA is good for which days were unusually hot, using its own limit, which needs no station. It is not suited to counting days above a real temperature, such as the heat limit of a species.", "What it means · agreed")
    return f


def monthly(n):
    d = read("monthly-seasonal")
    m = read("monthly-enough").groupby("measure").places_monthly.mean()
    names = ["frost_days", "warm_days", "wet_days", "heavy_days", "hot_dry", "wettest_day", "dry_spell", "dry14"]
    f = page(
        n,
        "Monthly data can be enough, but not for dry spells",
        f"Many ecologists use monthly data. For showing where frost or heat is common, that can be enough: with months measured at stations, a simple model explains {100 * m.frost_days:.0f}% of the differences between places in frost days and "
        f"{100 * m.warm_days:.0f}% in days of 25+ °C. For the longest dry spell it explains only {100 * m.dry_spell:.0f}%.",
        "For unusual years, daily data usually do better. The difference is largest for long dry spells, which monthly and seasonal values hardly show. For days of 20+ mm rain, seasonal values and daily data do not clearly differ, except in France, where seasonal values are slightly better.",
    )
    for i, c in enumerate(ALL):
        ax = f.add_axes([0.21 + i * 0.185, 0.295, 0.17, 0.27])
        q = d[d.region == c].set_index("measure").loc[names]
        y = np.arange(len(names))
        ax.scatter(100 * q.chelsa_36, y - 0.24, s=28, facecolor="white", edgecolor=clay, label="36 monthly values (planned test)")
        ax.scatter(100 * q.chelsa_seasons, y, s=28, color=clay, label="8 seasonal values (added test)")
        ax.scatter(100 * q.daily_helped, y + 0.24, s=28, color=teal, label="Daily data (added test)")
        ax.axvline(0, color="black", lw=0.8)
        rows(ax, names, i == 0)
        ax.grid(axis="y", color=pale)
        ax.set_axisbelow(True)
        ax.set_xlim(-35, 100)
        ax.set_title(PLACE[c], loc="left", weight="bold", size=10)
    f.text(0.575, 0.24, "Differences between years explained by CHELSA (%)", ha="center", size=9.5)
    f.legend(*ax.get_legend_handles_labels(), loc="upper left", bbox_to_anchor=(0.2, 0.645), ncol=3, frameon=False, fontsize=9)
    note(f, "Tested on years left out of the model. Below zero is worse than assuming a normal year. The planned test asked too much of 29 years, so we added a fairer one after seeing the results, "
         "with daily data also adjusted to stations. 36 values: lowest and highest temperature and rain of 12 months. 8 values: average temperature and rain of four seasons. The first paragraph uses station data, the figure CHELSA. All links are straight lines, so a better monthly method might do more.", 0.225)
    box(f, "Monthly data may be enough for where frost or heat is common, and seasonal values for years with many days of 20+ mm, though poorly in the Netherlands. For other unusual years use daily data, but expect them to show dry spells and the wettest day only partly.", "What it means · agreed, limits added after the independent reading", y=0.012, height=0.12)
    return f


def predictions(n):
    f = page(
        n,
        "Eight of our twelve predictions held",
        "Before scoring, we wrote down what we expected from the way the products are made. This shows whether we understand them, or only explain afterwards. Four failed in at least one region. Of the eight that held, four were partly known beforehand (*).",
    )
    q = read("predictions")
    v = lambda t, c=None: q[(q.test == t) & ((q.region == c) if c else True)].value
    p6 = q[(q.test == "P6") & q.quantity.str.contains("frost_days|warm_days")].value
    cells = [
        ["ERA5-Land has the same rain as ERA5", "Held", f"Same rainy and dry days, {span(v('P1'))}"],
        ["Products based on ERA5 share their errors *", "Held", "For most measures, most stations fall outside the range of the four products"],
        ["Missing dry spells are already in ERA5", "Held", "ERA5's error is as large or larger"],
        ["A fixed height correction gives most of CHELSA's gain in temperature", "Held", f"At least {100 * v('P4').min():.0f}% in the two regions tested"],
        ["E-OBS also makes the wettest day too weak, but less so *", "Held", f"{span(v('P8'))} of the ERA5-based error"],
        ["All three reanalyses have too many rainy days and too few dry spells *", "Held", "In all four regions"],
        ["All three make the wettest day too weak, MERRA-2 most *", "Held", "In all four regions"],
        ["Reanalyses differ more than the four products based on ERA5", "Held", f"In {100 * read('reanalysis-predictions').query('test==\"R4\"').value.iloc[0]:.0f}% of cases"],
        ["Local hot-day limits find at least 10 points more hot days than 25 °C", "Failed: France", "There, 25 °C is ordinary, so the test did not suit a hot climate"],
        ["Monthly data explain over 80% of yearly frost and warm days", "Failed: all four", f"With station data only {span(p6)}. We expected too much"],
        ["TerraClimate follows ERA5's yearly temperature above 0.98", "Failed: Switzerland", f"{v('P7', 'CHE').iloc[0]:.3f}. We do not know why"],
        ["ERA5 follows yearly temperature best of the three", "Failed: Switzerland, Germany", "Practically a tie, within 0.01"],
    ]
    grid(f, cells, 0.065, 0.765, [0.43, 0.165, 0.28], 0.0525, ["We expected", "Result", "What we saw"], 9, (60, 22, 40))
    note(f, "* Partly known beforehand. Either earlier sessions had shown it, or ERA5's own error was known when we wrote the prediction about the other two reanalyses. Two more predictions were withdrawn with the tests they belonged to: CHELSA on another reanalysis, and a set of ERA5 versions meant to show its own uncertainty. "
         "The rule for passing each one is in the protocols. The failures count as failures, also where we think we know the reason.", 0.1)
    return f


def limits(n):
    f = page(n, "What this does not show, and what to do")
    y = 0.835
    f.text(0.065, y, "Limits", weight="bold", size=12, color=teal, va="top")
    y -= 0.035
    for t in [
        "Four regions in Europe, all with many stations. Trends over time and separate seasons are not in this report.",
        "Those stations may also feed ERA5 and the gauges behind CHELSA. In regions with few stations, errors could be larger. We have not tested that.",
        "We tested weather, not nature. No animal or plant data are used here, so we cannot say which errors matter for a species.",
        "A station is one point and CHELSA gives one value for about 1 km. Some difference is normal, and stations have their own errors.",
        "Many earlier results were known when we planned this session. The limits for a small error, and the fairer monthly test, were set after seeing results.",
        "Several limits are our judgement. A register lists each one, what it rests on and, where tested, how much changes if it moves.",
        "The three reanalyses use many of the same measurements, so they are not independent witnesses.",
    ]:
        f.text(0.07, y, "•", va="top", size=10.5, color=teal)
        y = para(f, 0.085, y, t, 118, 9.8) + 0.003
    y -= 0.012
    f.text(0.065, y, "For ecologists, proposed", weight="bold", size=12, color=teal, va="top")
    y -= 0.035
    for t in [
        "Ask first whether your question is about when, where or how much. CHELSA suits the first two better than the third.",
        "To compare years at one place, use departures from CHELSA's own average, not its raw counts.",
        "For heat, use CHELSA's own local limit when you need timing. When the real temperature matters, check a nearby station first.",
        "Before using counts of rainy days, hot days or dry spells, compare them with nearby stations at a similar height and report the difference. We did not test how near is near enough. Without a station, avoid the counts.",
        "This project tests existing products and does not correct their counts. Whether a correction would work is untested here.",
        "Do not take agreement between CHELSA, ERA5, ERA5-Land and AgERA5 as confirmation. They share the same weather.",
        "Leave out 2016 when using CHELSA temperature in hilly land.",
    ]:
        f.text(0.07, y, "•", va="top", size=10.5, color=teal)
        y = para(f, 0.085, y, t, 118, 9.8) + 0.003
    note(f, "Technical guide: docs/session-17.md. Rules written before scoring: docs/session-17-protocol.md and docs/session-17-reanalysis-protocol.md. Choices: docs/parameters.md. Data: docs/datasets.md.", 0.052)
    return f


def main():
    with PdfPages("reports/session-17.pdf") as pdf:
        for n, draw in enumerate((answer, compared, measured, counts, order, owner, foundation, uncertainty, gridding, heat, monthly, predictions, limits), 1):
            f = draw(n)
            pdf.savefig(f)
            plt.close(f)


if __name__ == "__main__":
    main()
