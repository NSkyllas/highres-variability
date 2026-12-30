"""Generate the station report and separate reference-specific maps."""

import sys
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd
import rasterio
from .exposure import OUT, VARIABLES
from .session_two_report import GREEN, INK, RUST, PAPER, BASE, note, export, axis, NAMES

LABELS = {**NAMES, "summer": "Days of at least 25 °C", "gdd5": "GDD5", "ffp": "Frost-free period", "last": "Last frost"}
UNITS = dict(temp="°C", cold="°C", hot="°C", gdd5="°C days", rain="mm", rx1="mm", rx5="mm")


def page(n, title, lead, ref, pages=4):
    fig = plt.figure(figsize=(10, 11), facecolor=PAPER)
    fig.text(
        0.065,
        0.946,
        "SESSION 4    /    NETHERLANDS     •     1990–2019     /     " + ref,
        weight="bold",
        color=GREEN,
    )
    fig.text(0.065, 0.888, title, weight="bold", size=21)
    fig.text(0.065, 0.85, lead, va="top", linespacing=1.5, size=11.5)
    fig.text(
        0.065, 0.035, "METHODS AND DATA", url=BASE + "docs/session-4.md", weight="bold", color=GREEN
    )
    fig.text(0.935, 0.035, f"{n}   /   {pages}", ha="right", color=GREEN)
    return fig


def build(source="idw"):
    plt.rcParams.update({"pdf.fonttype": 42, "text.color": INK, "axes.titlecolor": INK})
    ref = "EXPLORATORY STATION IDW" if source == "idw" else "OFFICIAL KNMI GRIDS"
    last = 4 if source == "idw" else 6
    data = pd.concat([pd.read_csv(OUT / f"scale-{v}.csv") for v in VARIABLES])
    grids = pd.concat([pd.read_csv(OUT / f"{source}-{v}.csv") for v in VARIABLES])
    annual = data.query("period=='annual' and km==0 and not omit2007").set_index(
        ["metric", "model"]
    )
    path = "reports/highres_report_session4-interim_v1_2026-12-20.pdf" if source == "idw" else "reports/highres_report_session4_v1_2026-12-22.pdf"
    with PdfPages(path) as pdf:
        f = page(
            1,
            "Which exposures improve at stations?",
            "Median root mean square error across Dutch automatic stations. Lower is better. Each row\nuses the same stations and years. The lowest error in each row is bold. Terms are explained on the last page.",
            ref,
            last,
        )
        for i, k in enumerate(["metric", *LABELS]):
            y = 0.757 - 0.038 * i
            if i == 0:
                values = [
                    "Annual exposure",
                    "Unit",
                    "Sites",
                    "Native ERA5",
                    "Bilinear ERA5",
                    "CHELSA",
                ]
            else:
                g = annual.loc[k]
                values = [
                    LABELS[k],
                    UNITS.get(k, "days"),
                    str(int(g.sites.iloc[0])),
                    *[f"{g.loc[m, 'rmse']:.3f}" for m in ["native", "era", "chelsa"]],
                ]
            best = 3 + int(np.argmin([float(v) for v in values[3:]])) if i else 0
            for j, (x, s) in enumerate(zip([0.066, 0.36, 0.49, 0.63, 0.79, 0.927], values)):
                f.text(
                    x,
                    y,
                    s,
                    ha="left" if j < 2 else "right",
                    size=10.4,
                    weight="bold" if i == 0 or j == best else "normal",
                    color=GREEN if not i else INK,
                )
        note(
            f,
            0.235,
            "CHELSA is clearly better for rain, but not for temperature.",
            "The large error for the coldest night comes from 2007, when CHELSA has a faulty night. Without that\nyear both products have an error of 2.9 °C. Other small differences in this table may be chance.",
        )
        note(
            f,
            0.132,
            "Both products make the frost-free period about a month too long.",
            "The typical station excess is 31 days in CHELSA and 33 in bilinear ERA5, over 25 stations. Used\nas a growing season, either one would overstate the time available for growth.",
        )
        export(pdf, f)
        f = page(
            2,
            "Does averaging over more land help?",
            "Each curve holds station-years fixed and averages land exposures within Dutch grid squares.\nWidth zero is the single CHELSA cell. Lines above the dark axis mean CHELSA beats bilinear ERA5.",
            ref,
            last,
        )
        for i, k in enumerate(["temp", "rain", "ffp", "dry"]):
            ax = axis(f, [0.115 + 0.45 * (i % 2), 0.55 - 0.29 * (i // 2), 0.345, 0.175])
            g = pd.read_csv(OUT / "balanced.csv").query("metric==@k").sort_values("km")
            ax.axhline(0, color=INK, lw=0.9)
            ax.fill_between(g.km, g.joint_low, g.joint_high, color=GREEN, alpha=0.16)
            ax.plot(g.km, g.av, "o-", color=GREEN, ms=4)
            ax.set_title(LABELS[k] + "  /  " + UNITS.get(k, "days"), weight="bold", size=11)
            ax.set_xticks([0, 5, 10, 20, 25])
            ax.set_xlabel("Square width (km)")
        note(
            f,
            0.159,
            "No clear effect of square size, up to 20 km.",
            "The lines are nearly flat compared with the bands, which show the 95% range left by chance in years\nand places. Points lie at 0, 1, 2, 5, 10, 20 and 25 km. A station cannot show the true average of a\nwhole square, so this does not prove that size never matters.",
        )
        export(pdf, f)
        f = page(
            3,
            "Where does the error decrease?",
            ("Error of bilinear ERA5 minus error of CHELSA, against the KNMI maps. Green: CHELSA is closer.\nEach panel has its own scale. The most extreme 2% share the darkest colour." if source == "knmi" else "Annual mean absolute error of bilinear ERA5 minus that of CHELSA. Green favours CHELSA.\nEach panel has its own scale, clipped at the 98th percentile of absolute differences."),
            ref,
            last,
        )
        for i, k in enumerate(["temp", "rain", "ffp", "dry"]):
            x = 0.07 + 0.45 * (i % 2)
            y = 0.53 - 0.31 * (i // 2)
            ax = f.add_axes([x, y, 0.4, 0.226])
            with rasterio.open(OUT / "layers" / f"{source}-annual_{k}.tif") as ds:
                a = ds.read(4)
            lim = np.nanpercentile(abs(a), 98)
            im = ax.imshow(
                a, cmap="BrBG", aspect=1.62, vmin=-lim, vmax=lim, interpolation="nearest"
            )
            ax.set_axis_off()
            ax.set_title(LABELS[k] + "  /  " + UNITS.get(k, "days"), fontsize=11, weight="bold")
            f.colorbar(
                im,
                cax=f.add_axes([x + 0.065, y - 0.014, 0.27, 0.009]),
                orientation="horizontal",
                extend="both",
                ticks=[-lim, 0, lim],
                format="%.3g",
            ).ax.tick_params(labelsize=9, length=0)
        note(
            f,
            0.156,
            "The reference changes what these maps mean." if source == "idw" else "Almost everywhere for rain. For temperature, in fewer than half of the cells.",
            (
                "These maps use our own inverse-distance interpolation of KNMI stations and gauges. The official\nKNMI archive is still pending. Smoothing can conceal extremes and shift frost dates."
                if source == "idw"
                else "CHELSA is closer in 98% of cells for rain, 74% for the frost-free period, 66% for the longest dry\nspell and 39% for average temperature. The share says how often, not by how much. The KNMI maps\nare made from station observations, so they are not separate evidence from the station results."
            ),
        )
        export(pdf, f)
        f = page(
            4,
            "How does the answer change by season?",
            "How much closer CHELSA is to stations than bilinear ERA5, as average error. Positive favours CHELSA.\nGreen: the 95% range left by chance lies above zero.",
            ref,
            last,
        )
        for j, k in enumerate(["temp", "gdd5", "rain", "rx5", "dry", "frost"]):
            y = 0.684 - j * 0.057
            f.text(0.065, y, LABELS[k].replace("Annual precipitation", "Precipitation") + " (" + UNITS.get(k, "days") + ")", size=10.2)
            for i, period in enumerate(["djf", "mam", "jja", "son", "apr_sep"]):
                x = 0.43 + i * 0.115
                if j == 0:
                    f.text(
                        x,
                        0.739,
                        ["Winter", "Spring", "Summer", "Autumn", "Apr–Sep"][i],
                        ha="center",
                        weight="bold",
                        size=10,
                    )
                row = data.query(
                    "metric==@k and period==@period and km==0 and model=='chelsa' and not omit2007"
                ).iloc[0]
                f.text(
                    x,
                    y,
                    f"{row.av:+.3f}",
                    ha="center",
                    weight="bold",
                    color=GREEN if row.joint_low > 0 else RUST if row.joint_high < 0 else INK,
                )
        f.text(
            0.065,
            0.338,
            "For dark numbers the range includes zero, so no clear difference is shown. No season clearly favours ERA5.",
            size=10,
        )
        g = grids.query("km==0 and not omit2007").set_index("quantity")
        note(
            f,
            0.289,
            "How often does CHELSA reduce annual error on the grid?" if source == "idw" else "Rain improves in every season except winter.",
            "CHELSA's gain in total rain is clear in spring, summer and autumn. The wettest five days follow the\nsame pattern. Temperature, warmth, dry spells and frost show no clear gain in any season." if source == "knmi" else f"Mean temperature improves in {g.loc['annual_temp', 'pct_better']:.1f}% of paired cells, precipitation in {g.loc['annual_rain', 'pct_better']:.1f}% and frost-free period in {g.loc['annual_ffp', 'pct_better']:.1f}%.\nThese percentages describe agreement with the chosen gridded reference.",
        )
        note(
            f,
            0.17,
            "What came next",
            "The Netherlands is nearly flat. Session 7 repeated the comparison in the Swiss mountains, and\nSession 16 in Germany and France.",
        )
        export(pdf, f)
        if source == "knmi":
            gridding(pdf, ref)


def gridding(pdf, ref):
    """What an observed grid changes by itself, and the words used in the report."""
    f = page(5, "What does a 1 km grid change by itself?",
             "Yearly averages at the same 25 stations, 1990–2019 without 2016. Stations are the main reference.\nThe KNMI maps are observations turned into a 1 km grid, so they hint at what gridding does.", ref, 6)
    t = pd.read_csv("results/session-17/dutch-gridding.csv").set_index("measure")
    x = [0.065, 0.5, 0.64, 0.775, 0.935]
    for j, h in enumerate(["Per year", "Stations", "KNMI map", "CHELSA", "Share of CHELSA\nerror in the map"]):
        f.text(x[j], 0.752, h, weight="bold", color=GREEN, ha="right" if j else "left", size=10, va="center")
    show = [("rain", "Rain (mm)", 0), ("wet_days", "Days with at least 1 mm of rain", 1), ("dry14", "Dry spells of 14 days or more", 2), ("dry_spell", "Longest dry spell (days)", 1),
            ("wettest_day", "Wettest day (mm)", 1), ("warm_days", "Days of at least 25 °C", 1), ("frost_days", "Days with frost", 1)]
    for i, (k, name, d) in enumerate(show):
        r = t.loc[k]
        share = "other direction" if np.sign(r.map_minus_station) != np.sign(r.chelsa_minus_station) else f"{r.share_percent:.0f}%"
        for j, v in enumerate([name, *[f"{r.station + q:.{d}f}" for q in (0, r.map_minus_station, r.chelsa_minus_station)], share]):
            f.text(x[j], 0.712 - 0.031 * i, v, ha="right" if j else "left", size=10.4)
    note(f, 0.468, "Most CHELSA errors are much larger than the change seen in an observed grid.",
         "The rain amount is the exception: the map is wetter than the automatic gauges at all 25 stations,\nabout as much as CHELSA. The map uses other gauges and a rain day from 08 to 08 UTC, so this\ndifference is not gridding alone. Its cause has not been tested.")
    note(f, 0.34, "What limits this check",
         "The temperature maps are made from these same stations and stay close to them. Between stations,\ngridding probably changes more. CHELSA is adjusted to monthly gauges, perhaps some of the same\nones as the rain map. Results for the flat Netherlands need not hold in mountains.")
    export(pdf, f)
    f = page(6, "How to read this report", "The words, the choices behind the numbers, and what was planned.", ref, 6)
    note(f, 0.785, "The data",
         "KNMI is the Dutch weather service. ERA5 is a weather model run over past years and steered by\nobservations. CHELSA refines ERA5 to 1 km. Native ERA5 is the nearest original grid point. Bilinear\nERA5 blends the four nearest points.")
    note(f, 0.655, "The measures",
         "Frost-free period: days between the last night below 0 °C before July and the first one after.\nDry spell: days in a row with less than 1 mm of rain. GDD5: warmth above 5 °C, added up over the year.\nWettest five days: the largest total over five days in a row.")
    note(f, 0.525, "The errors",
         "Page 1 uses the root mean square error, which counts large misses more, at the middle station.\nPages 2 to 5 use plain averages. Average temperature differs so little between the products that the\norder changes with the error used. Station numbers differ because each needs 20 complete years.")
    note(f, 0.395, "Choices made by judgement",
         "25 °C, 0 °C, 5 °C and 1 mm are common limits in climate studies, not limits for a species. Years were\nresampled in blocks of three and places in blocks of 50 km, because neighbours resemble each other.\nPage 5 leaves out 2016, when CHELSA temperatures contain a fault. Pages 1 to 4 keep it: without it,\nthe map comparison hardly changes.")
    note(f, 0.245, "What was planned",
         "No protocol was written before Session 4, so its results are exploratory. The comparison with the\nKNMI maps was planned from the start. Page 5 and the check without 2016 were added on\n22 December 2026. Full methods are in docs/session-4.md.")
    export(pdf, f)


if __name__ == "__main__":
    build(*sys.argv[1:])
