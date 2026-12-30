"""Station maps and synchrony figures for Session 9."""

import json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from shapely.geometry import shape
from .nine import ROOT, OUT, SITES

INK = "#143447"
TEAL = "#047b77"
RED = "#ba4d30"


def page(n, title, subtitle):
    fig = plt.figure(figsize=(11.7, 8.3))
    fig.text(
        0.07,
        0.92,
        f"CLIMATE EXPOSURE     /     SESSION 9                                           0{n}   /   04",
        color=TEAL,
        weight="bold",
        size=11,
    )
    fig.text(0.07, 0.845, title, color=INK, size=22, weight="bold")
    fig.text(0.07, 0.79, subtitle, size=12)
    return fig


def end(pdf, fig, text):
    fig.text(0.07, 0.135, text, va="top", size=11, linespacing=1.6)
    pdf.savefig(fig)
    plt.close(fig)


def read(name):
    return pd.read_csv(OUT / f"{name}.csv", dtype={"station": str})


def maps(pdf):
    fig = page(
        3,
        "Where does daily downscaling reduce error?",
        "Annual MAE of the fixed correction minus CHELSA MAE   ·   station locations, 2000–2019",
    )
    polygons = json.loads((ROOT / "countries.json").read_text())["features"]
    data = (
        read("sensitivity-sites")
        .query('width==0 and case=="main"')
        .merge(SITES, on=["station", "band"], validate="many_to_one")
    )
    for j, c in enumerate(["NLD", "CHE"]):
        poly = shape(next(f["geometry"] for f in polygons if f["properties"]["ADM0_A3"] == c))
        for i, (v, title, lim) in enumerate(
            [("tas", "Temperature (°C)", 0.25), ("pr", "Precipitation (mm)", 80)]
        ):
            ax = fig.add_axes([0.055 + 0.47 * i, 0.48 - 0.30 * j, 0.37, 0.247])
            for p in getattr(poly, "geoms", [poly]):
                ax.fill(*p.exterior.xy, color="#edf1f3", edgecolor="#859da6", lw=0.5)
            q = data.query("country==@c and variable==@v")
            im = ax.scatter(
                q.lon,
                q.lat,
                c=q.mae_gain,
                s=22,
                cmap="BrBG",
                norm=TwoSlopeNorm(0, -lim, lim),
                edgecolors="#384755",
                linewidths=0.35,
            )
            if c == "NLD":
                ax.set(xlim=(3.1, 7.5), ylim=(50.45, 53.8))
            ax.set_aspect(1 / np.cos(np.deg2rad(q.lat.mean())))
            ax.axis("off")
            if not j:
                ax.set_title(title, pad=6)
                fig.colorbar(
                    im, cax=fig.add_axes([0.417 + i * 0.47, 0.255, 0.012, 0.39]), extend="both"
                )
    end(
        pdf,
        fig,
        "Green favours CHELSA. Brown favours the fixed correction. The Netherlands is above Switzerland.\nOnly stations have observed errors. Colour scales saturate at the marked limits. No values are inferred between stations.",
    )
    fig.savefig(OUT / "added-value.png", dpi=180)


def build():
    plt.rcParams.update(
        {
            "text.color": INK,
            "axes.titleweight": "bold",
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.edgecolor": "#aac0c7",
            "font.size": 10,
        }
    )
    with PdfPages("reports/highres_report_session9_v1_2026-12-21.pdf") as pdf:
        fig = page(
            1,
            "How much does a fixed local correction explain?",
            "Swiss stations at 500–999 m   ·   1990–1999 calibration, 2000–2019 evaluation",
        )
        q = read("scores").query('band=="middle"')
        for j, (metric, col, label) in enumerate(
            [
                ("annual_temp", "mae", "Annual temperature MAE (°C)"),
                ("annual_temp", "sd_error", "Error in temperature SD (°C)"),
                ("annual_rain", "mae", "Annual precipitation MAE (mm)"),
                ("annual_rain", "sd_error", "Error in precipitation SD (mm)"),
            ]
        ):
            ax = fig.add_axes([0.17 + j % 2 * 0.435, 0.51 - j // 2 * 0.29, 0.325, 0.19])
            p = ["Nearest", "ERA5", "Fixed", "CHELSA"]
            a = q.query("metric==@metric").set_index("product").loc[p, col]
            bars = ax.barh(range(4), a, color=["#a3b6bd", "#617f92", TEAL, RED])
            ax.bar_label(bars, fmt="%.3f" if j < 2 else "%.1f", padding=3, size=9)
            ax.set_xlim(0, a.max() * 1.28)
            ax.set_yticks(
                range(4),
                ["Nearest ERA5", "Bilinear ERA5", "Fixed", "CHELSA"] if j % 2 == 0 else [""] * 4,
            )
            ax.invert_yaxis()
            ax.set_title(label, loc="left")
        end(
            pdf,
            fig,
            "A fixed monthly correction captures most of the temperature improvement at these 19 sites. Daily CHELSA reduces\nannual precipitation error by another 27 mm (95% block interval 16–41 mm). Lower values indicate smaller errors.",
        )
        fig = page(
            2,
            "Does the signal persist over distance?",
            "Swiss station pairs   ·   median pairwise correlation, 1990–2019   ·   at least 20 shared years",
        )
        a = read("synchrony").query('country=="CHE"')
        colors = {
            "Stations": INK,
            "CHELSA": RED,
            "ERA5": TEAL,
            "Land": "#9e7aaf",
            "AgERA5": "#c7952a",
            "EOBS": "#658cc5",
        }
        for i, (v, scale) in enumerate(
            [("tas", "daily"), ("pr", "daily"), ("tas", "annual"), ("pr", "annual")]
        ):
            ax = fig.add_axes([0.095 + i % 2 * 0.47, 0.515 - i // 2 * 0.285, 0.375, 0.182])
            for p, color in colors.items():
                k = "ERA5" if p == "Stations" else p
                z = a[(a.variable == v) & (a.scale == scale) & (a["product"] == k)].sort_values(
                    "lower"
                )
                ax.plot(
                    range(5),
                    z.obs_r if p == "Stations" else z.r,
                    color=color,
                    lw=2.2 if p in ["Stations", "CHELSA"] else 1.25,
                    marker="o",
                    ms=3,
                    linestyle="--" if p == "Stations" else "-",
                )
            ax.set_ylim(0, 1.03)
            ax.grid(axis="y", alpha=0.2)
            ax.set_xticks(
                range(5), ["0–10", "10–25", "25–50", "50–100", "100–200"] if i >= 2 else [""] * 5
            )
            ax.set_title(
                ("Temperature" if v == "tas" else "Precipitation")
                + "  /  "
                + ("daily anomalies" if scale == "daily" else "annual values"),
                loc="left",
            )
        fig.legend(
            [Line2D([], [], color=c, lw=2) for c in colors.values()],
            ["Stations", "CHELSA", "ERA5", "ERA5-Land", "AgERA5", "E-OBS"],
            loc="lower center",
            bbox_to_anchor=(0.5, 0.14),
            ncol=6,
            frameon=False,
        )
        end(
            pdf,
            fig,
            "Distance classes in km. At 25–50 km, daily rainfall correlation is 0.74 observed and 0.93 in CHELSA.\nAll five products overstate this median. Pairs share stations and the shortest distance class has only 12–13 pairs.",
        )
        maps(pdf)
        fig = page(
            4,
            "Rain arrives more often and in smaller amounts",
            "Swiss stations at 500–999 m   ·   1990–2019   ·   wet day threshold 1 mm",
        )
        a = read("components").query('band=="middle" and variable=="pr"')
        for i, (key, label) in enumerate(
            [
                ("wet_pct", "Wet days (%)"),
                ("intensity", "Mean on wet days (mm)"),
                ("residual_sd", "Residual daily SD (mm)"),
            ]
        ):
            ax = fig.add_axes([0.15 + i * 0.286, 0.29, 0.221, 0.38])
            q = (
                a.query("component==@key")
                .set_index("product")
                .loc[["CHELSA", "ERA5", "Land", "AgERA5", "EOBS"]]
            )
            val = [q.obs.iloc[0], *q.value]
            bars = ax.barh(range(6), val, color=[INK, RED, TEAL, "#9e7aaf", "#c7952a", "#658cc5"])
            ax.bar_label(bars, fmt="%.1f", padding=3)
            ax.set_xlim(0, max(val) * 1.25)
            ax.set_title(label, loc="left")
            ax.set_yticks(
                range(6),
                ["Station", "CHELSA", "ERA5", "ERA5-Land", "AgERA5", "E-OBS"]
                if not i
                else [""] * 6,
            )
            ax.invert_yaxis()
        end(
            pdf,
            fig,
            "At these stations, CHELSA gives 51% wet days versus 35% observed. A wet day averages 6.75 mm versus 9.40 mm.\nAnnual totals can conceal these differences. Evaluate occurrence and intensity separately before modelling dry spells.",
        )


if __name__ == "__main__":
    build()
