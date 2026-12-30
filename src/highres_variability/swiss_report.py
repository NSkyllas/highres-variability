"""Rebuild the illustrated station comparison from the published tables."""

import textwrap

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from .swiss_terrain import OUT

INK = "#162e44"
TEAL = "#00796f"
RUST = "#b54a27"
GRAY = "#536779"
BANDS = ["NL", "low", "middle", "high"]
NAMES = ["Netherlands", "Swiss <500 m", "Swiss 500–999 m", "Swiss ≥1,000 m*"]


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def page(no, title, lead):
    f = plt.figure(figsize=(8.27, 11.69), facecolor="white")
    f.text(
        0.09,
        0.947,
        f"HIGHRES VARIABILITY     /     SESSION 07                                      1990–2019     /     0{no}",
        fontsize=10,
        color=TEAL,
        weight="bold",
    )
    f.text(0.09, 0.884, title, size=21, weight="bold", color=INK)
    note(f, 0.844, lead)
    f.text(
        0.09,
        0.042,
        "* High stations are exploratory. Each station has equal weight unless counts are shown.",
        color=GRAY,
        size=9,
    )
    return f


def note(f, y, t):
    f.text(0.09, y, textwrap.fill(t, 84), size=11, color=INK, linespacing=1.5, va="top")


def ax(f, rect, title):
    a = f.add_axes(rect)
    a.set_title(title, loc="left", size=12, color=INK, weight="bold", pad=11)
    a.spines[["top", "right", "left"]].set_visible(False)
    a.tick_params(length=0, labelsize=9, colors=GRAY, pad=6)
    a.grid(axis="x", color="#dfe6ea", linewidth=0.65)
    a.set_axisbelow(True)
    return a


def paired(f, rect, title, left, right, labels, legend=False):
    a = ax(f, rect, title)
    y = np.arange(len(labels))
    a.barh(y - 0.17, left, height=0.31, color=TEAL, label="CHELSA")
    a.barh(y + 0.17, right, height=0.31, color=RUST, label="ERA5 bilinear")
    a.set_yticks(y, labels)
    a.invert_yaxis()
    if legend:
        a.legend(loc="lower right", bbox_to_anchor=(1, 1.14), ncol=2, frameon=False, fontsize=9)


def finish(pdf, f):
    pdf.savefig(f)
    plt.close(f)


def build():
    s = read("scores").query("test=='all'")
    d = read("spread")
    with PdfPages("reports/highres_report_session7_v1_2026-12-20.pdf") as pdf:
        f = page(
            1,
            "Where does 1 km detail help?",
            "Across 19 Swiss stations at 500–999 m, CHELSA reduces mean absolute error in annual temperature from 3.03 to 0.60 °C. Its error in the size of year-to-year fluctuations is twice as large as ERA5’s.",
        )
        q = (
            s.query("metric=='annual_temp'")
            .pivot(index="band", columns="source", values="mae")
            .loc[BANDS]
        )
        paired(
            f,
            [0.30, 0.508, 0.58, 0.18],
            "Annual mean temperature error (°C)",
            q.CHELSA,
            q.ERA5,
            NAMES,
            True,
        )
        z = d.query("metric=='annual_temp'").set_index("band").loc[BANDS]
        paired(
            f,
            [0.30, 0.227, 0.58, 0.18],
            "Absolute error in interannual SD (°C)",
            z.chelsa_error,
            z.era_error,
            NAMES,
        )
        note(
            f,
            0.157,
            "At 500–999 m, observed annual temperature SD averages 0.61 °C. CHELSA gives 0.75 °C and ERA5 0.66 °C. The Swiss station-based grids give the same ranking. Against those grids, absolute SD errors are 0.166 °C for CHELSA and 0.072 °C for ERA5.",
        )
        finish(pdf, f)
        f = page(
            2,
            "The size of the elevation mismatch",
            "The largest gains occur where the station sits far above or below the average surface of its nearest quarter-degree cell. Copernicus GLO-90 provides an approximate cell elevation.",
        )
        z = (
            read("stations")
            .query("metric=='annual_temp' and band!='NL'")
            .merge(read("sites"), on=["station", "band"])
        )
        a = ax(f, [0.14, 0.453, 0.75, 0.245], "Reduction in annual temperature error (°C)")
        for k, col, name in zip(BANDS[1:], [TEAL, RUST, GRAY], NAMES[1:]):
            g = z[z.band == k]
            a.scatter(g.coarse_minus_station.abs(), g.gain, s=25, color=col, label=name, alpha=0.83)
        a.axhline(0, color=INK, lw=0.8)
        a.set_xlabel("Absolute cell–station height difference (m)", color=GRAY)
        a.legend(frameon=False, fontsize=9, loc="upper left")
        note(
            f,
            0.365,
            "Across 86 Swiss sites the rank correlation is 0.80. Positive values on the vertical axis favour CHELSA. A nine-point average across 25 km reduces the mean advantage at 500–999 m from 2.43 °C to 0.14 °C.",
        )
        note(
            f,
            0.236,
            "With a station within 25 km and 250 m vertically, 82.9% of land-years at 500–999 m have support. Withhold stations in the same catchment and only 20.6% remain covered. These results describe sampled locations. They cannot establish accuracy across the Alps.",
        )
        finish(pdf, f)
        f = page(
            3,
            "Annual rain and the wettest day",
            "The annual total improves in each elevation band. For the wettest day CHELSA has larger errors below 1,000 m. Dots show ERA5 error minus CHELSA error. Horizontal lines show joint 95% resampling intervals.",
        )
        for y, metric, title in [
            (0.516, "annual_rain", "Annual precipitation advantage (mm)"),
            (0.254, "annual_rx1", "Wettest-day advantage (mm)"),
        ]:
            a = ax(f, [0.30, y, 0.59, 0.17], title)
            z = s[(s.source == "CHELSA") & (s.metric == metric)].set_index("band").loc[BANDS]
            a.axvline(0, color=INK, lw=0.8)
            for i, r in enumerate(z.itertuples()):
                col = TEAL if r.gain > 0 else RUST
                a.plot([r.low, r.high], [i, i], color=col, lw=2)
                a.scatter(r.gain, i, color=col, s=34)
            a.set_yticks(range(4), NAMES)
            a.set_ylim(3.55, -0.55)
        note(
            f,
            0.18,
            "At 500–999 m, the average observed annual maximum is 58.9 mm. CHELSA underestimates it by 17.7 mm. Moving the ERA5 day boundary to 06 UTC to match the gauges reduces its error from 15.5 to 14.6 mm. Gauge information can enter CHELSA through GPCC.",
        )
        finish(pdf, f)
        f = page(
            4,
            "Can a frost-free window be trusted?",
            "For 14 days starting 15 April, count a failure whenever CHELSA predicts no air frost but a station records a minimum below 0 °C. The denominator is all windows classified as frost-free by CHELSA.",
        )
        z = (
            read("events")
            .query("test=='all' and source=='CHELSA' and metric=='frost14_45'")
            .set_index("band")
            .loc[BANDS]
        )
        a = ax(
            f, [0.30, 0.522, 0.58, 0.169], "Observed frost among predicted frost-free windows (%)"
        )
        pct = 100 * z.miss / z.predicted_negative
        a.barh(range(4), pct, color=TEAL, height=0.55)
        a.set_yticks(range(4), NAMES)
        a.invert_yaxis()
        a.set_xlim(0, 55)
        for i, r in enumerate(z.itertuples()):
            a.text(
                pct.iloc[i] + 1,
                i,
                f"{r.miss} / {r.predicted_negative}",
                va="center",
                fontsize=9,
                color=INK,
            )
        note(
            f,
            0.46,
            "At 500–999 m, 71 of 253 apparently frost-free windows contain frost. CHELSA estimates the date of 250 growing degree days above 5 °C with an average absolute error of 5.1 days. The last frost through June has an error of 10.9 days.",
        )
        note(
            f,
            0.315,
            "Swiss ERA5 minima and maxima use hourly readings. Dutch extrema use forecast intervals. A Dutch sensitivity check changes annual frost-count error from 12.6 to 15.0 days with hourly readings. The CHELSA frost-window counts above use direct station observations.",
        )
        note(
            f,
            0.165,
            "The study retains sites with at least 20 matching years. Error intervals resample three-year runs and 50 km spatial blocks. Air frost is an exposure measure. The next ecological test needs independent biological dates and a defined consequence of mistiming.",
        )
        finish(pdf, f)


if __name__ == "__main__":
    build()
