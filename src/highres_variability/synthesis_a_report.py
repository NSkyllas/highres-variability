"""Illustrate the CHELSA method, the 2016 fault and what explains earlier results."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

from .synthesis_a import OUT
from .twelve_report import clay, finish, ink, teal

grey = "#9fb0b8"


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def page(n, title, deck):
    f = plt.figure(figsize=(10, 7.4))
    f.text(0.065, 0.935, "HIGHRES VARIABILITY    /    SYNTHESIS A    •    WHY CHELSA BEHAVES AS IT DOES", color=teal, weight="bold")
    f.text(0.935, 0.935, f"1990–2019    /    {n:02d}", color=teal, weight="bold", ha="right")
    f.text(0.065, 0.85, title, size=21, weight="bold")
    f.text(0.065, 0.785, deck, size=11)
    return f


def box(ax, x, y, text, colour, w=0.2, h=0.17):
    ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0.008", fc="white", ec=colour, lw=1.8))
    ax.text(x + w / 2, y, text, ha="center", va="center", size=10, linespacing=1.4)


def arrow(ax, a, b):
    ax.annotate("", b, a, arrowprops=dict(arrowstyle="-|>", color=ink, lw=1.3))


def bars(ax, labels, values, colours, fmt="{:.2f}"):
    ax.bar(range(len(values)), values, 0.68, color=colours)
    for i, v in enumerate(values):
        ax.text(i, v + 0.02 * max(values), fmt.format(v), ha="center")
    ax.set_xticks(range(len(values)), labels)
    ax.set_ylim(0, 1.16 * max(values))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)


def main():
    with PdfPages("reports/highres_report_synthesis-a_v1_2026-12-22.pdf") as pdf:
        f = page(1, "How CHELSA makes a fine map", "ERA5 supplies the weather. CHELSA adds height for temperature, and wind, terrain and monthly gauges for rain.")
        ax = f.add_axes([0.065, 0.16, 0.87, 0.57])
        ax.axis("off")
        ax.set_xlim(-0.012, 1.012)
        ax.set_ylim(0, 1)
        ax.text(0, 0.98, "Temperature", weight="bold", size=12, color=clay)
        box(ax, 0.0, 0.77, "ERA5 temperature\nabout 25 km, daily", ink)
        box(ax, 0.385, 0.77, "+ lapse rate of the day\n× height difference", clay, 0.23)
        box(ax, 0.79, 0.77, "Minimum, mean\nand maximum", ink)
        arrow(ax, (0.215, 0.77), (0.37, 0.77))
        arrow(ax, (0.63, 0.77), (0.775, 0.77))
        ax.text(0.5, 0.6, "One rate per day for all three. It comes from air at about 500–1,500 m.", ha="center", size=10)
        ax.text(0, 0.46, "Rain", weight="bold", size=12, color=teal)
        for x, t, c in [(0, "ERA5 rain\ndaily", ink), (0.265, "× wind and\nterrain factor", teal), (0.53, "× gauge factor\nmonthly", teal), (0.79, "Rain used in\nthis project", ink)]:
            box(ax, x, 0.25, t, c)
        for x in (0.212, 0.477, 0.742):
            arrow(ax, (x, 0.25), (x + 0.045, 0.25))
        ax.text(0.5, 0.08, "A dry ERA5 day stays dry. No step moves rain to another day.", ha="center", size=10)
        finish(pdf, f, "Drawn from the papers, the model page and the released code. The gauge step is described on the model page but is not in\nthe released code. We read the code and checked its predictions. We did not run the model.")

        f = page(2, "A fault in autumn 2016", "From 3 September to 22 December 2016, CHELSA applied over twice the usual height correction in mountains.")
        y = read("implied-lapse-yearly")
        ax = f.add_axes([0.09, 0.2, 0.37, 0.47])
        ax.bar(y.year, y["mean"], color=np.where(y.year == 2016, clay, grey))
        ax.set_ylabel("Height correction (°C per km)")
        ax.set_title("Swiss stations, yearly average", loc="left", weight="bold", size=10)
        q = read("fault-2016").set_index("year")
        ax = f.add_axes([0.57, 0.2, 0.37, 0.47])
        for c, colour, name in [("tas_below_chelsa_error", clay, "Stations below the ERA5 surface"), ("tas_above_chelsa_error", ink, "Stations above it"), ("tas_dutch_chelsa_error", teal, "Netherlands")]:
            ax.plot(q.index, q[c], "-o", ms=3.5, color=colour, label=name)
        ax.axhline(0, color=ink, lw=0.7)
        ax.set_ylim(-7.5, 11)
        ax.legend(frameon=False, loc="upper left")
        ax.set_ylabel("CHELSA minus stations (°C)")
        ax.set_title("Mean error, 3 September–22 December", loc="left", weight="bold", size=10)
        finish(pdf, f, "The published files contain the same values as our copies. Sampled days show the same jump in the Rocky Mountains, Andes,\nHimalaya and Caucasus. The cause is unknown. Rain and Dutch temperatures show no sign of it.")

        f = page(3, "What the fault changes", "Our Swiss results on year-to-year temperature variability are affected. Averages and Dutch results are not.")
        s = read("impact-stations")
        g = s[(s.measure == "Mean temperature") & (s.statistic == "SD") & (s.group == "Switzerland")].set_index("product")
        ax = f.add_axes([0.08, 0.27, 0.24, 0.4])
        bars(ax, ["Stations", "CHELSA", "CHELSA\nno 2016", "ERA5\nno 2016"], [g["all"]["Station"], g["all"]["CHELSA"], g.without_2016["CHELSA"], g.without_2016["ERA5"]], [ink, clay, teal, grey])
        ax.set_title("Temperature SD (°C)\n86 Swiss stations", loc="left", weight="bold", size=10)
        g = s[(s.measure == "Mean temperature") & (s.statistic == "SD") & (s.group == "Swiss, 500-999 m")].set_index("product")
        ax = f.add_axes([0.39, 0.27, 0.24, 0.4])
        bars(ax, ["CHELSA", "ERA5", "CHELSA\nno 2016", "ERA5\nno 2016"], [g.error_all["CHELSA"], g.error_all["ERA5"], g.error_without_2016["CHELSA"], g.error_without_2016["ERA5"]], [clay, grey, teal, grey])
        ax.set_title("Error in that SD (°C)\n19 stations, 500–999 m", loc="left", weight="bold", size=10)
        n = read("impact-neighbours").set_index(["years", "product"]).median_skill
        ax = f.add_axes([0.71, 0.27, 0.22, 0.4])
        v = [n["all years", "CHELSA"], n["without 2016", "CHELSA"], n["without 2016", "ERA5"]]
        ax.bar(range(3), v, 0.68, color=[clay, teal, grey])
        for i, a in enumerate(v):
            ax.text(i, a - 0.02, f"{a:.2f}".replace("-", "−"), ha="center", va="top")
        ax.axhline(0, color=ink, lw=0.8)
        ax.set_ylim(-0.85, 0.02)
        ax.set_yticks([])
        ax.spines[["left", "bottom"]].set_visible(False)
        ax.set_xticks(range(3), ["CHELSA", "CHELSA\nno 2016", "ERA5\nno 2016"])
        ax.set_title("Skill between neighbours\npairs within 25 km", loc="left", weight="bold", size=10)
        finish(pdf, f, "Skill of zero means no better than assuming both neighbours depart equally from normal. Of 24 Session 15 verdicts, 23 stay the\nsame. Average temperature, frost days and warm days move by at most 0.03 °C or 0.4 days across the Swiss stations.")

        f = page(4, "Do the files follow the published method?", "Mostly. We set the limits before testing. Values below exclude 2016.")
        q = read("temperature-correction-without-2016")
        ax = f.add_axes([0.09, 0.2, 0.37, 0.48])
        for c, colour, name in [("CHE", clay, "Swiss stations")]:
            k = q[q.country == c]
            ax.scatter(k.gap, k.mean_tas, s=20, color=colour, alpha=0.75, lw=0, label=name)
        ax.axhline(0, color=ink, lw=0.7)
        ax.legend(frameon=False, loc="upper left")
        ax.set_xlabel("Surrounding height minus station height (m)")
        ax.set_ylabel("CHELSA minus ERA5 (°C)")
        ax.set_title("Correction grows with height difference", loc="left", weight="bold", size=10)
        ax = f.add_axes([0.53, 0.17, 0.41, 0.53])
        ax.axis("off")
        ax.set_xlim(0, 1)
        ax.set_ylim(9.5, -0.6)
        table = [("Same correction for min, mean, max, on average", 1), ("Same correction on each day", 0), ("Correction follows height (R² 0.87, limit 0.9)", 0), ("Plausible size, 5.6 °C per km", 1), ("Almost none in the Netherlands", 1),
                 ("Weaker in winter", 1), ("Same rain days as ERA5", 1), ("Dry ERA5 days stay dry", 1), ("Dutch rain factor steady in a month (11%, limit 10%)", 0)]
        for i, (t, ok) in enumerate(table):
            ax.text(0, i, "✓" if ok else "✕", color=teal if ok else clay, size=13, weight="bold", va="center", family="DejaVu Sans")
            ax.text(0.07, i, t, va="center", size=10)
        finish(pdf, f, "Our ERA5 comparison is not CHELSA's exact input, which may explain the misses. We did not test that. Explanations that need a\nfailed check are not called confirmed.")

        f = page(5, "Where does the extra variability come from?", "Swiss stations at least 300 m below the ERA5 surface. Year-to-year SD of annual temperature.")
        for i, (tag, name) in enumerate([("", "All years"), ("-without-2016", "Without 2016")]):
            r = read("variability" + tag).query('years=="all years" and variable=="tas" and group=="Swiss, below ERA5 surface"').iloc[0]
            ax = f.add_axes([0.1 + 0.45 * i, 0.22, 0.36, 0.44])
            bars(ax, ["Stations", "CHELSA", "ERA5, fixed\ncorrection"], [r.Stations, r.CHELSA, r["ERA5 + fixed correction"]], [ink, clay, grey])
            ax.set_ylim(0, 0.95)
            ax.set_title(f"{name} (°C)", loc="left", weight="bold", size=11)
        finish(pdf, f, "The fault causes about half of the excess at these 36 stations. The rest is already in ERA5. Letting the lapse rate change each day\nadds almost nothing, which contradicts what we expected.")

        f = page(6, "Rain errors start in ERA5", "The same weather followed through each step. Values are averages per year.")
        r = read("rain-chain").set_index(["country", "metric", "series"]).value
        for i, (c, m, name, fmt) in enumerate([("NLD", "spells14", "Dry spells ≥14 days\nNetherlands", "{:.1f}"), ("CHE", "spells14", "Dry spells ≥14 days\nSwitzerland", "{:.1f}"), ("CHE", "wet_days", "Wet days\nSwitzerland", "{:.0f}"), ("CHE", "heavy_days", "Days ≥20 mm\nSwitzerland", "{:.1f}")]):
            ax = f.add_axes([0.07 + 0.225 * i, 0.25, 0.195, 0.4])
            bars(ax, ["Stations", "ERA5", "+gauge", "CHELSA"], [r[c, m, s] for s in ["Stations", "ERA5", "ERA5 at CHELSA monthly totals", "CHELSA"]], [ink, grey, "#7fbfba", teal], fmt)
            ax.tick_params(axis="x", labelsize=8)
            ax.set_title(name, loc="left", weight="bold", size=10)
        finish(pdf, f, "ERA5 rains too often, so long dry spells are already broken. “+gauge” is ERA5 scaled to CHELSA's monthly totals. This improves\nthe Swiss total but keeps the rain days and lowers the number of heavy days.")

        f = page(7, "What explains our earlier results?", "Main findings and their most likely origin. The full table is in docs/synthesis-a.md.")
        ax = f.add_axes([0.065, 0.13, 0.87, 0.6])
        ax.axis("off")
        ax.set_xlim(0, 1)
        rows = [("1–4", "Too few Dutch frost days", "Copied from ERA5. Flat land gets no height correction", "Confirmed"), ("2, 13", "Heavy rain too weak or missed", "Weak in ERA5. The gauge step works on months", "Confirmed"),
                ("5, 13, 14", "Too many wet days, short dry spells", "ERA5 rains too often and its rain days are kept", "Confirmed"), ("7, 8", "Better Swiss average temperature", "Height correction", "Consistent"),
                ("7–10", "Too much Swiss variability", "Half the 2016 fault, half ERA5", "Not the method"), ("8", "No skill between Swiss neighbours", "Very poor value due to 2016. Still no skill without it", "Not the method"),
                ("9", "Fixed correction does as well", "Changing lapse rates add little", "Confirmed"), ("11", "Too much Swiss April frost", "One lapse rate also serves the minimum", "Consistent"), ("15", "Few Swiss contrasts recovered", "Shelter, soil, lakes and cold pools are not included", "Consistent")]
        ax.set_ylim(len(rows) - 0.4, -1.2)
        cols = [0, 0.1, 0.43, 0.86]
        for x, t in zip(cols, ["Session", "Finding", "Origin", "Evidence"]):
            ax.text(x, -0.8, t, weight="bold", color=teal)
        for i, r in enumerate(rows):
            ax.axhline(i - 0.5, color="#dbe4e8", lw=0.8)
            for x, t in zip(cols, r):
                ax.text(x, i, t, va="center", size=9.5, weight="bold" if x == cols[-1] else None, color={"Confirmed": teal, "Not the method": clay}.get(t, ink))
        finish(pdf, f, "“Confirmed” means a check in this study supports the explanation. “Consistent” means the method predicts it but our evidence\ndoes not settle it.")


if __name__ == "__main__":
    main()
