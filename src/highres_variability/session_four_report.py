"""Generate the station report and separate reference-specific maps."""

import sys
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd
import rasterio
from .exposure import OUT, VARIABLES
from .session_two_report import GREEN, INK, RUST, PAPER, BASE, note, export, axis, NAMES

LABELS = {**NAMES, "gdd5": "GDD5", "ffp": "Frost-free period", "last": "Last frost"}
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
    last = 4 if source == "idw" else 5
    data = pd.concat([pd.read_csv(OUT / f"scale-{v}.csv") for v in VARIABLES])
    grids = pd.concat([pd.read_csv(OUT / f"{source}-{v}.csv") for v in VARIABLES])
    annual = data.query("period=='annual' and km==0 and not omit2007").set_index(
        ["metric", "model"]
    )
    path = "reports/session-4" + ("-interim" if source == "idw" else "") + ".pdf"
    with PdfPages(path) as pdf:
        f = page(
            1,
            "Which exposures improve at stations?",
            "Median root mean square error across Dutch automatic stations. Lower is better. Each row\nuses the same stations and years. Terms and references are explained on the last page.",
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
            for j, (x, s) in enumerate(zip([0.066, 0.36, 0.49, 0.63, 0.79, 0.927], values)):
                f.text(
                    x,
                    y,
                    s,
                    ha="left" if j < 2 else "right",
                    size=10.4,
                    weight="bold" if i == 0 or j == 5 else "normal",
                    color=GREEN if not i else INK,
                )
        note(
            f,
            0.235,
            "The frost-free period is about a month too long.",
            "Across 25 stations, the median bias is +31.3 days for CHELSA and +33.4 for bilinear ERA5.\nCHELSA’s bias remains +31.1 days without 2007, with 24 stations meeting the coverage rule.",
        )
        note(
            f,
            0.132,
            "Why it matters",
            "Counting days between two air frosts can overstate the time available for growth. Match local\nthreshold dates to observations before using them to explain ecological responses.",
        )
        export(pdf, f)
        f = page(
            2,
            "Does averaging over more land help?",
            "Each curve holds station-years fixed and averages land exposures within Dutch grid squares.\nThe point at zero uses the containing CHELSA pixel. Positive values favour CHELSA.",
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
            "Read the shaded intervals before interpreting a change in rank.",
            "Lines show station-average reductions in mean absolute error. Bands resample three-year blocks\nand 50 km regions jointly. Point observations cannot establish the true mean of a whole square.",
        )
        export(pdf, f)
        f = page(
            3,
            "Where does the error decrease?",
            "Annual mean absolute error of interpolated ERA5 minus that of CHELSA. Green favours CHELSA.\nEach panel has its own scale, clipped at the 98th percentile of absolute differences.",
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
            "The reference changes what these maps mean.",
            (
                "These maps use our own inverse-distance interpolation of KNMI stations and gauges. The official\nKNMI archive is still pending. Smoothing can conceal extremes and shift frost dates."
                if source == "idw"
                else "The official KNMI grids interpolate station observations. The two comparisons share evidence.\nRain gauges use an 08 UTC boundary, while ERA5 uses midnight."
            ),
        )
        export(pdf, f)
        f = page(
            4,
            "How does the answer change by season?",
            "Station-average reduction in mean absolute error relative to bilinear ERA5. Each quantity keeps\nits own units. Green indicates a positive estimate with a joint 95% interval above zero.",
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
            "Rust favours ERA5 with an interval below zero. Dark estimates have intervals spanning zero.",
            size=10,
        )
        g = grids.query("km==0 and not omit2007").set_index("quantity")
        note(
            f,
            0.289,
            "How often does CHELSA reduce annual error on the grid?",
            f"Mean temperature improves in {g.loc['annual_temp', 'pct_better']:.1f}% of paired cells, precipitation in {g.loc['annual_rain', 'pct_better']:.1f}% and frost-free period in {g.loc['annual_ffp', 'pct_better']:.1f}%.\nThese percentages describe agreement with the chosen gridded reference.",
        )
        note(
            f,
            0.17,
            "What came next",
            "The Netherlands is nearly flat. Session 7 repeated the comparison in the Swiss mountains, and\nSession 16 in Germany and France.",
        )
        export(pdf, f)
        if source == "knmi":
            two_references(pdf, ref)


def two_references(pdf, ref):
    """Station against map, and the words used in the report."""
    f = page(5, "Does the answer depend on the reference?",
             "Average at the same 25 stations and the same years, 1990–2019 without 2016. The KNMI maps are\ninterpolated from observations. CHELSA and ERA5 are the products being judged.", ref, 5)
    t = pd.read_csv(OUT / "references.csv").set_index("quantity")
    x = [0.065, 0.47, 0.6, 0.72, 0.83, 0.935]
    for j, h in enumerate(["Per year", "Stations", "KNMI map", "CHELSA", "ERA5", ""][:5]):
        f.text(x[j], 0.752, h, weight="bold", color=GREEN, ha="right" if j else "left")
    for i, (k, name, d) in enumerate([("rain", "Rain (mm)", 0), ("warm_days", "Days of at least 25 °C", 1), ("frost_days", "Days with frost", 1)]):
        for j, v in enumerate([name, *[f"{t.loc[k, c]:.{d}f}" for c in ("station", "knmi_map", "chelsa", "era5")]]):
            f.text(x[j], 0.712 - 0.036 * i, v, ha="right" if j else "left")
    a = t.loc["rain"]
    note(f, 0.565, "Only the judgement of rain amount changes fully.",
         f"The rain map is wetter than the automatic gauges at all {a.map_higher_at:.0f} stations. CHELSA's average error is\n{a.chelsa_error_station:.0f} mm against the gauges and {a.chelsa_error_map:.0f} mm against the map. Warm and frost days hardly differ.")
    note(f, 0.455, "Why neither is the truth",
         "The map smooths extremes, and its rain day runs from 08 to 08 UTC instead of midnight to midnight.\nCHELSA is adjusted to monthly gauges, perhaps some of the same ones, so agreement may be partly\nbuilt in. Why the automatic gauges give less rain has not been tested.")
    note(f, 0.325, "Checks",
         "All 43,828 daily files are present. One year recalculated from the raw files agrees with the results.\nLeaving out 2016, when CHELSA temperatures contain a fault, changes no comparison noticeably.")
    note(f, 0.215, "Words used",
         "ERA5: a weather model run over past years and steered by observations. CHELSA refines it to 1 km.\nNative ERA5 is the nearest original grid point. Bilinear ERA5 is a smooth average of the four nearest.\nGDD5: warmth above 5 °C added up over the year. Joint 95% interval: covers chance in years and places.")
    export(pdf, f)


if __name__ == "__main__":
    build(*sys.argv[1:])
