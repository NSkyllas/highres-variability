"""Generate station maps and product sensitivity figures from common-year summaries."""

import textwrap

import matplotlib
import numpy as np
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import Normalize, TwoSlopeNorm

from .product_archive import OUT, ROOT, SITES
from .product_scores import NAMES
from .swiss_report import GRAY, INK, RUST, TEAL
from .terrain_support import supported

LABELS = ["CHELSA", "ERA5", "ERA5-Land", "AgERA5", "E-OBS"]
COLORS = [TEAL, RUST, "#80669f", "#bc882c", "#446f98"]
BANDS = ["NL", "low", "middle", "high"]
GROUP = ["Netherlands", "Swiss <500 m", "Swiss 500–999 m", "Swiss ≥1,000 m"]


def note(f, y, t):
    f.text(0.085, y, textwrap.fill(t, 89), size=10.4, color=INK, va="top", linespacing=1.45)


def page(i, title, lead, status, period="1990–2019"):
    f = plt.figure(figsize=(8.27, 11.69))
    f.text(
        0.085,
        0.948,
        f"HIGHRES VARIABILITY    /    SESSION 08                                      {i:02}    /    {period}",
        size=10,
        color=TEAL,
        weight="bold",
    )
    f.text(0.085, 0.893, title, weight="bold", size=19, color=INK)
    note(f, 0.854, lead)
    f.text(0.085, 0.043, status, size=8.5, color=GRAY)
    return f


def finish(pdf, f):
    pdf.savefig(f)
    plt.close(f)


def bars(f, s, metric, field, y, title, legend=False):
    a = f.add_axes([0.263, y, 0.64, 0.19])
    a.set_title(title, loc="left", size=11, color=INK, pad=9, weight="bold")
    for i, name in enumerate(NAMES[1:]):
        z = s[(s.metric == metric) & (s["product"] == name)].set_index("band").loc[BANDS]
        a.barh(
            np.arange(4) + (i - 2) * 0.15, z[field], height=0.14, color=COLORS[i], label=LABELS[i]
        )
    a.set_yticks(range(4), GROUP)
    a.invert_yaxis()
    a.spines[["left", "right", "top"]].set_visible(False)
    a.tick_params(length=0, labelsize=9, colors=GRAY)
    a.set_axisbelow(True)
    a.grid(axis="x", color="#dfe6ea", linewidth=0.65)
    if legend:
        a.legend(
            loc="lower right",
            bbox_to_anchor=(1, 1.14),
            ncol=5,
            fontsize=8,
            frameon=False,
            columnspacing=1.3,
        )


def support():
    s = pd.read_csv("results/session-6/sites.csv", dtype={"station": str})
    for code in ("NLD", "CHE"):
        with np.load(ROOT / f"session6/{code}.npz") as g:
            p, h = g["points"], g["elevation"]
        sites = s[(s.country == code) & (s.network == "auto") & (s.years >= 20)]
        n = (supported(p, h, sites) <= 250).sum(0)
        yield code, p, n


def maps(pdf, st, status):
    data = list(support())
    f = page(
        3,
        "Where do products disagree?",
        "Each dot represents a station. Grey land has a working station within 25 km and 250 m vertically for at least 20 years. Beige land falls short. Grey crosses mark sites excluded from the matched comparison.",
        status,
    )
    for row, (metric, field, title) in enumerate(
        [
            ("annual_temp", "sd_range", "Range of temperature SD (°C)"),
            ("annual_rain", "chelsa_gain", "Annual rain error reduction (mm)"),
        ]
    ):
        q = st[st.metric == metric].merge(SITES[["station", "lon", "lat", "country"]], on="station")
        lim = max(abs(q[field]))
        norm = Normalize(0, lim) if not row else TwoSlopeNorm(0, -lim, lim)
        for i, (code, p, n) in enumerate(data):
            a = f.add_axes([0.075 + i * 0.425, 0.495 - row * 0.294, 0.397, 0.215])
            a.scatter(
                p[:, 2],
                p[:, 3],
                s=2,
                c=np.where(n >= 20, "#d7e1e6", "#e8d0b1"),
                lw=0,
                rasterized=True,
            )
            z = q[q.country == code]
            missing = SITES[(SITES.country == code) & ~SITES.station.isin(z.station)]
            a.scatter(missing.lon, missing.lat, c=GRAY, s=18, marker="x", lw=0.8)
            points = a.scatter(
                z.lon,
                z.lat,
                c=z[field],
                cmap="viridis" if not row else "RdBu",
                norm=norm,
                s=23,
                ec="white",
                lw=0.4,
            )
            a.set_aspect(1 / np.cos(np.deg2rad(p[:, 3].mean())))
            a.axis("off")
            if not row:
                a.set_title(["Netherlands", "Switzerland"][i], size=11, weight="bold", color=INK)
        cb = f.colorbar(
            points,
            cax=f.add_axes([0.18, 0.467 - row * 0.294, 0.64, 0.012]),
            orientation="horizontal",
        )
        cb.ax.tick_params(labelsize=8)
        cb.set_label(title, fontsize=9)
    note(
        f,
        0.10,
        "Positive rain gains favour CHELSA over bilinear ERA5. The station scores describe sampled locations. The background measures observational coverage only.",
    )
    finish(pdf, f)


def extensions(pdf, label):
    key = "w5-pilot" if label == "pilot" else "w5"
    w = pd.read_csv(OUT / f"{key}-scores.csv")
    f = page(
        5,
        "Two versions of CHELSA",
        "Compare the two 1 km products over the same 27 years. Both use CHELSA downscaling, with different inputs and algorithm versions. Each bar averages station-level absolute errors.",
        "CHELSA-W5E5 v1.0 uses W5E5 forcing. The high stations remain exploratory.",
        "1990–2016",
    )
    for y, field, title in [
        (0.505, "mae", "Annual temperature error (°C)"),
        (0.235, "sd_error", "Error in interannual temperature SD (°C)"),
    ]:
        a = f.add_axes([0.267, y, 0.63, 0.184])
        a.set_title(title, loc="left", weight="bold", color=INK, fontsize=11, pad=10)
        for i, k in enumerate(["CHELSA", "W5E5"]):
            q = w[(w.metric == "annual_temp") & (w["product"] == k)].set_index("band").loc[BANDS]
            a.barh(
                np.arange(4) + (i - 0.5) * 0.33,
                q[field],
                height=0.3,
                label=["CHELSA Daily", "CHELSA-W5E5"][i],
                color=[TEAL, RUST][i],
            )
        a.set_yticks(range(4), GROUP)
        a.invert_yaxis()
        a.spines[["top", "right", "left"]].set_visible(False)
        a.tick_params(length=0, colors=GRAY, labelsize=9)
        if y > 0.4:
            a.legend(ncol=2, frameon=False, fontsize=9, bbox_to_anchor=(1, 1.15), loc="lower right")
    note(
        f,
        0.16,
        "At 500–999 m, CHELSA Daily estimates the annual temperature more closely. CHELSA-W5E5 estimates the size of annual fluctuations more closely. GDD250 date errors average 4.8 and 9.6 days respectively.",
    )
    finish(pdf, f)
    f = page(
        6,
        "Rain extremes and climate normals",
        "CHIRPS adds a rainfall product for Switzerland. WorldClim provides monthly normals for a different period. Neither comparison changes the dates or membership of the main five-product analysis.",
        "WorldClim and E-OBS share some station information. Differences are between products.",
        "Additional checks",
    )
    q = (
        pd.read_csv(OUT / "chirps-scores.csv")
        .query("band=='middle' and metric=='annual_rx1'")
        .set_index("product")
        .loc[NAMES[1:] + ["CHIRPS"]]
    )
    a = f.add_axes([0.255, 0.50, 0.64, 0.20])
    a.set_title(
        "Wettest-day bias at 500–999 m, 1990–2019 (mm)",
        loc="left",
        fontsize=11,
        weight="bold",
        color=INK,
        pad=10,
    )
    a.barh(range(6), q.bias, color=COLORS + ["#b4597b"])
    a.set_yticks(range(6), LABELS + ["CHIRPS"])
    a.invert_yaxis()
    a.axvline(0, color=INK, lw=0.9)
    a.spines[["top", "right", "left"]].set_visible(False)
    a.tick_params(length=0, colors=GRAY, labelsize=9)
    note(
        f,
        0.43,
        "CHIRPS overestimates the wettest day by 32.7 mm on average in this band. CHELSA underestimates it by 17.7 mm. CHIRPS covers the Swiss sites and ends south of the Netherlands.",
    )
    f.text(0.085, 0.292, "WorldClim minus E-OBS, 1970–2000", size=13, color=INK, weight="bold")
    note(
        f,
        0.26,
        "Across the same elevation band the median difference in mean temperature is +0.78 °C and the median difference in annual precipitation is +2.7 mm. These comparisons use complete monthly normals. Monthly averages cannot reveal the sequence of frost or rain events.",
    )
    finish(pdf, f)


def build(label="pilot"):
    s = pd.read_csv(OUT / f"{label}-scores.csv")
    st = pd.read_csv(OUT / f"{label}-sites.csv", dtype={"station": str})
    e = pd.read_csv(OUT / f"{label}-events.csv")
    status = (
        "Swiss ERA5 extremes use hourly readings. Dutch ERA5 uses forecast intervals."
        if label == "pilot"
        else "ERA5 extrema use hourly forecast intervals in both countries."
    )
    with PdfPages("reports/highres_report_session8_v1_2026-12-21.pdf") as pdf:
        f = page(
            1,
            "Does the product change the answer?",
            "Each station contributes equally on matched years. Shorter bars indicate closer agreement with observations. E-OBS uses station data and can share observations with the reference network.",
            status,
        )
        bars(
            f, s, "annual_temp", "mae", 0.50, "Mean absolute error in annual temperature (°C)", True
        )
        bars(
            f,
            s,
            "annual_temp",
            "sd_error",
            0.225,
            "Absolute error in interannual temperature SD (°C)",
        )
        z = st.query("band=='middle' and metric=='annual_temp'")
        note(
            f,
            0.156,
            f"At {len(z)} Swiss stations from 500 to 999 m, the median range across products is {z.mean_range.median():.2f} °C for the long-term mean and {z.sd_range.median():.2f} °C for the interannual SD. These ranges describe product choice. They are not confidence intervals.",
        )
        finish(pdf, f)
        f = page(
            2,
            "Rainfall totals and extremes",
            "Annual totals and the wettest day measure different processes. Both plots compare the derived quantity against observations in the same year. Wettest-day errors also depend on day boundaries.",
            status,
        )
        bars(f, s, "annual_rain", "mae", 0.50, "Annual precipitation error (mm)", True)
        bars(f, s, "annual_rx1", "mae", 0.225, "Wettest-day error (mm)")
        z = s.query("band=='middle' and metric=='annual_rx1'")
        note(
            f,
            0.156,
            f"In the Swiss middle band, the five products recover {100 * z.upper_decile.min():.0f}–{100 * z.upper_decile.max():.0f}% of observed top-decile years for wettest-day intensity. Ties split membership. Most records contribute just three extreme years, so interpret this as a diagnostic.",
        )
        finish(pdf, f)
        maps(pdf, st, status)
        f = page(
            4,
            "Warmth and frost exposure",
            "GDD250 is the first day cumulative daily mean temperature above 5 °C reaches 250 degree days. A frost event is any daily minimum below 0 °C from 15 through 28 April.",
            status,
        )
        bars(f, s, "gdd250", "mae", 0.50, "GDD250 date error (days)", True)
        e["risk"] = 100 * e.miss / e.negative_predictions.replace(0, np.nan)
        bars(f, e, "frost14_45", "risk", 0.225, "Frost among predicted frost-free windows (%)")
        note(
            f,
            0.156,
            "The denominator changes with the product. Read event counts alongside these percentages, particularly above 1,000 m where few windows are called frost-free. This measures climate exposure. No biological response has been fitted."
            if label == "pilot"
            else "At 500–999 m, using ERA5 forecast extrema instead of hourly readings reduces missed frost windows from 67 to 41 but increases false alarms from 140 to 169. The denominator varies by product. Air frost measures exposure, not biological damage.",
        )
        finish(pdf, f)
        extensions(pdf, label)


if __name__ == "__main__":
    import sys

    build(sys.argv[1] if len(sys.argv) > 1 else "pilot")
