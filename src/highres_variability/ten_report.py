"""Illustrate the unmodified CHELSA layers, matched cells and station limitations."""

import matplotlib

matplotlib.use("Agg")
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
from .ten import CACHE, OUT

INK = "#143447"
TEAL = "#007969"
ORANGE = "#b65227"


def page(n, title, sub):
    fig = plt.figure(figsize=(11.7, 8.3))
    fig.text(
        0.07,
        0.924,
        "CLIMATE EXPOSURE     /     SESSION 10                                     1990–2019          •          "
        + str(n)
        + "  /  6",
        size=11,
        color=TEAL,
        weight="bold",
    )
    fig.text(0.07, 0.851, title, size=22, weight="bold")
    fig.text(0.07, 0.797, sub, size=12)
    return fig


def finish(pdf, fig, note):
    fig.text(0.07, 0.119, note, va="top", size=11, linespacing=1.55)
    pdf.savefig(fig)
    plt.close(fig)


def maps(pdf, n, title, labels, note):
    fig = page(
        n,
        title,
        "Netherlands above, Switzerland below   ·   identical colour scale within each column",
    )
    for col, (key, name, cmap, low, high) in enumerate(labels):
        for row, c in enumerate(["NLD", "CHE"]):
            with rasterio.open(CACHE / c / "atlas/annual.tif") as f:
                z = f.read(f.descriptions.index("annual_" + key) + 1, masked=True)
            ax = fig.add_axes([0.055 + 0.47 * col, 0.487 - 0.323 * row, 0.36, 0.25])
            im = ax.imshow(
                z, aspect=[1.62, 1.46][row], cmap=cmap, interpolation="nearest", vmin=low, vmax=high
            )
            ax.axis("off")
            if not row:
                ax.set_title(name, pad=7)
                fig.colorbar(
                    im, cax=fig.add_axes([0.408 + 0.47 * col, 0.237, 0.013, 0.43]), extend="both"
                )
    finish(pdf, fig, note)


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
    with PdfPages("reports/highres_report_session10_v1_2026-12-21.pdf") as pdf:
        maps(
            pdf,
            1,
            "Where does temperature vary most between years?",
            [
                ("temp_mean", "Mean annual air temperature (°C)", "RdYlBu_r", -5, 12),
                ("temp_sd", "SD of annual means (°C)", "viridis", 0.55, 0.95),
            ],
            "Median interannual SD is close to 0.67 °C in both countries. The Swiss upper tail is much wider. Station errors\nexceed the observed spatial interquartile range of Swiss temperature SD, so fine-scale patterns need verification.",
        )
        maps(
            pdf,
            2,
            "How variable is annual precipitation?",
            [
                ("rain_mean", "Mean annual total (mm)", "YlGnBu", 700, 2600),
                ("rain_sd", "SD of annual totals (mm)", "viridis", 90, 440),
            ],
            "The median annual SD is 204 mm in Switzerland and 125 mm in the Netherlands. A wet location can also have\nlarge absolute fluctuations. The catalogue includes CV for comparisons relative to the local mean.",
        )
        maps(
            pdf,
            3,
            "Two dimensions of temperature exposure",
            [
                ("anomaly_sd_mean", "Mean within-year anomaly SD (°C)", "viridis", 2.6, 4.1),
                ("gdd250_sd", "SD of date reaching 250 degree-days (days)", "magma", 4, 16),
            ],
            "Left, daily fluctuations around a smoothed seasonal cycle. Right, timing of accumulated warmth above 5 °C.\nWhite includes cells with fewer than 20 qualifying years. The threshold is a climate diagnostic.",
        )
        fig = page(
            4,
            "Similar averages can conceal different exposures",
            "Anchor cells matched within 0.2 °C and 25 mm of annual means, at least 25 km apart",
        )
        df = pd.read_csv(OUT / "contrasts.csv")
        for i, (k, label) in enumerate(
            [
                ("rain_sd", "Annual precipitation SD (mm)"),
                ("temp_sd", "Annual temperature SD (°C)"),
                ("frost_sd", "SD of annual frost counts (days)"),
                ("dry_mean", "Mean longest dry spell (days)"),
            ]
        ):
            ax = fig.add_axes([0.164 + i % 2 * 0.443, 0.517 - i // 2 * 0.287, 0.3, 0.155])
            q = df[df.metric == k].set_index("country").loc[["NLD", "CHE"]]
            for j, color in enumerate([TEAL, ORANGE]):
                m, p = q.iloc[j][["median", "p90"]]
                ax.plot([m, p], [j, j], lw=3, color=color)
                ax.scatter(m, j, s=65, color=color)
                ax.scatter(p, j, s=55, facecolor="white", edgecolor=color)
                ax.text(p + 0.035 * q.p90.max(), j, f"{p:.2f}", va="center")
            ax.set_xlim(0, q.p90.max() * 1.34)
            ax.set_ylim(-0.6, 1.6)
            ax.set_title(label, loc="left")
            ax.set_yticks([0, 1], ["Netherlands", "Switzerland"] if not i % 2 else ["", ""])
            ax.grid(axis="x", alpha=0.15)
        finish(
            pdf,
            fig,
            "Filled circles show median absolute differences. Open circles show the 90th percentile. We matched 4,880 Swiss\nand 4,985 Dutch anchors out of 5,000 per country. These are differences between mapped estimates.",
        )
        fig = page(
            5,
            "Which layers describe similar spatial patterns?",
            "Spearman rank correlations across land pixels   ·   annual summaries",
        )
        keys = [
            "temp_mean",
            "gdd5_mean",
            "gdd250_mean",
            "frost_mean",
            "temp_sd",
            "frost_sd",
            "anomaly_sd_mean",
            "rain_mean",
            "rain_sd",
            "rain_cv",
            "dry_mean",
            "dry_sd",
        ]
        names = [
            "Temp",
            "GDD",
            "GDD date",
            "Frost",
            "Temp SD",
            "Frost SD",
            "Daily SD",
            "Rain",
            "Rain SD",
            "Rain CV",
            "Dry spell",
            "Dry SD",
        ]
        for i, c in enumerate(["NLD", "CHE"]):
            q = pd.read_csv(OUT / f"{c}-correlation.csv", index_col=0).loc[keys, keys]
            ax = fig.add_axes([0.113 + 0.423 * i, 0.298, 0.36, 0.44])
            im = ax.imshow(q, cmap="RdBu_r", vmin=-1, vmax=1)
            ax.set_xticks(range(len(names)), names, rotation=55, ha="right", size=8)
            ax.set_yticks(range(len(names)), names if not i else [""] * len(names), size=9)
            ax.set_title(["Netherlands", "Switzerland"][i])
        fig.colorbar(im, cax=fig.add_axes([0.902, 0.32, 0.012, 0.39]))
        finish(
            pdf,
            fig,
            "Across 27 indicators, clustering at absolute rank correlation of 0.85 gave 16 Dutch and 13 Swiss groups.\nThe same variable can be redundant in one region and informative elsewhere. Correlations do not measure accuracy.",
        )
        fig = page(
            6,
            "Which differences can stations resolve?",
            "CHELSA mean absolute error divided by the interquartile range across station summaries",
        )
        q = pd.read_csv(OUT / "validation.csv")
        ax = fig.add_axes([0.255, 0.258, 0.645, 0.462])
        keys = [
            "rain_sd",
            "gdd250_sd",
            "anomaly_sd_mean",
            "temp_sd",
            "frost_sd",
            "dry_mean",
            "dry_sd",
            "rx1_mean",
        ]
        names = [
            "Precipitation SD",
            "GDD250 date SD",
            "Daily anomaly SD",
            "Temperature SD",
            "Frost-count SD",
            "Longest dry spell",
            "Dry-spell SD",
            "Wettest day",
        ]
        for i, (c, color) in enumerate([("NLD", TEAL), ("CHE", ORANGE)]):
            a = q[q.country == c].set_index("name").loc[["annual_" + k for k in keys]]
            ax.scatter(
                a.error_over_iqr,
                np.arange(len(keys)) + (i - 0.5) * 0.24,
                color=color,
                s=45,
                label=["Netherlands", "Switzerland"][i],
            )
        ax.set_yticks(range(len(names)), names)
        ax.invert_yaxis()
        ax.set_xlim(0, 3.55)
        ax.axvline(1, lw=1, color=INK, ls="--")
        ax.grid(axis="x", alpha=0.2)
        ax.legend(frameon=False, loc="upper right")
        finish(
            pdf,
            fig,
            "Above 1, the typical absolute error exceeds the middle half of observed spatial variation. The ratio is a screening aid.\nUse the station errors in physical units alongside it. Check the 2007 quality flags before interpreting cold extremes.",
        )


if __name__ == "__main__":
    build()
