"""Illustrate the station comparisons and the common-grid spread."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
import rasterio
import numpy as np
from .extension_archive import OUT

INK = "#143447"
COLORS = ["#ba4d30", "#697990", "#047b77", "#98649b"]
BANDS = ["NL", "low", "middle", "high"]
LABELS = ["Netherlands", "Swiss <500 m", "500–999 m", "≥1,000 m"]
PRODS = ["CHELSA", "ERA5", "WorldClim", "TerraClimate"]


def page(i, title, subtitle):
    fig = plt.figure(figsize=(11.7, 8.3), facecolor="white")
    fig.text(
        0.07,
        0.92,
        "CLIMATE EXPOSURE     /     SESSION 8 EXTENSION                                    "
        + str(i).zfill(2)
        + "    /    04",
        color="#047b77",
        size=11,
        weight="bold",
    )
    fig.text(0.07, 0.84, title, color=INK, size=23, weight="bold")
    fig.text(0.07, 0.79, subtitle, size=12, color=INK)
    return fig


def finish(pdf, fig, lines):
    fig.text(0.07, 0.125, lines, color=INK, size=11, linespacing=1.55, va="top")
    pdf.savefig(fig)
    plt.close(fig)


def build():
    plt.rcParams.update(
        {
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.edgecolor": "#c6d3d5",
            "xtick.color": INK,
            "ytick.color": INK,
            "text.color": INK,
            "axes.titleweight": "bold",
            "font.size": 10,
        }
    )
    scores = pd.read_csv(OUT / "scores.csv")
    with PdfPages("reports/highres_report_session8-extension_v1_2026-12-21.pdf") as pdf:
        for i, metric, unit, title, subtitle, caption in [
            (
                1,
                "mid",
                "°C",
                "Does a better local mean carry over to variability?",
                "Annual midpoint of minimum and maximum temperatures   ·   1990–2019",
                "At 500–999 m, WorldClim improves annual error by 1.68 °C against CRU. Its SD error improves by just 0.002 °C.\nThe paired 95% interval for the SD gain runs from −0.014 to +0.016 °C.",
            ),
            (
                2,
                "prec",
                "mm",
                "How well do products capture wet and dry years?",
                "Annual precipitation totals   ·   1990–2019",
                "Each station contributes equally. The right panel measures the error in the size of year-to-year fluctuations.\nIt cannot show whether a product identified the same wet years. The linked scores include extreme-year overlap.",
            ),
        ]:
            fig = page(i, title, subtitle)
            for k, (field, label) in enumerate(
                [("mae", "MAE of annual values"), ("sd_error", "Absolute error in interannual SD")]
            ):
                ax = fig.add_axes([0.17 + k * 0.43, 0.26, 0.33, 0.41])
                for j, p in enumerate(PRODS):
                    z = scores.query("metric==@metric and product==@p").set_index("band").loc[BANDS]
                    y = np.arange(4) + (j - 1.5) * 0.17
                    ax.barh(y, z[field], height=0.145, color=COLORS[j], label=p)
                ax.set_yticks(range(4), LABELS if not k else [""] * 4)
                ax.invert_yaxis()
                ax.set_title(label + " (" + unit + ")", loc="left", pad=10)
                ax.grid(axis="x", alpha=0.18)
                ax.set_axisbelow(True)
                if k == 0:
                    fig.legend(
                        *ax.get_legend_handles_labels(),
                        loc="lower center",
                        bbox_to_anchor=(0.5, 0.165),
                        ncol=4,
                        frameon=False,
                    )
            finish(pdf, fig, caption)
        fig = page(
            3,
            "Where do the estimates of variability diverge?",
            "Range of annual SD across CHELSA, WorldClim and TerraClimate   ·   1990–2019",
        )
        for k, (metric, unit, label) in enumerate(
            [("mid", "°C", "Temperature midpoint"), ("prec", "mm", "Precipitation")]
        ):
            maps = []
            for country in ["NLD", "CHE"]:
                with rasterio.open(OUT / f"{country}-{metric}.tif") as f:
                    maps.append(f.read(f.descriptions.index("range_sd") + 1, masked=True))
            limit = np.percentile(np.concatenate([m.compressed() for m in maps]), 98)
            for j, m in enumerate(maps):
                ax = fig.add_axes([0.05 + k * 0.47, 0.49 - j * 0.30, 0.37, 0.253])
                im = ax.imshow(
                    m,
                    cmap="viridis",
                    vmin=0,
                    vmax=limit,
                    aspect=[1.62, 1.46][j],
                    interpolation="nearest",
                )
                ax.axis("off")
                if j == 0:
                    ax.set_title(label + " (" + unit + ")", pad=6)
            fig.colorbar(im, cax=fig.add_axes([0.411 + k * 0.47, 0.235, 0.013, 0.43]), extend="max")
        finish(
            pdf,
            fig,
            "Netherlands above, Switzerland below. Each cell represents 2.5 arc-minutes. Colours saturate at the pooled 98th percentile.\nWhite marks water, areas outside each country or incomplete coverage. Product spread measures disagreement.",
        )
        fig = page(
            4,
            "Do nearby sites share the same anomalies?",
            "Station pairs within 25 km in Switzerland   ·   fixed differences between sites removed",
        )
        local = pd.read_csv(OUT / "local.csv").query('country=="CHE"')
        for k, (metric, label) in enumerate(
            [("mid", "Annual temperature midpoint"), ("prec", "Annual precipitation")]
        ):
            ax = fig.add_axes([0.17 + 0.43 * k, 0.285, 0.32, 0.38])
            q = local.query("metric==@metric").set_index("product").loc[PRODS]
            ax.barh(range(4), q.median_skill, color=COLORS, height=0.55)
            ax.axvline(0, color=INK, lw=1)
            ax.set_yticks(range(4), PRODS if not k else [""] * 4)
            ax.invert_yaxis()
            ax.set_title(label + "  ·  " + str(int(q.pairs.iloc[0])) + " pairs", loc="left", pad=12)
            ax.set_xlabel("Median skill relative to identical anomalies")
            ax.grid(axis="x", alpha=0.2)
            ax.set_axisbelow(True)
        finish(
            pdf,
            fig,
            "A score of 1 is perfect. Zero matches the identical-anomaly baseline. Negative scores mean larger squared errors.\nCHELSA beat that baseline for 65% of Swiss precipitation pairs. Pairs share stations. Only four Dutch pairs qualified.",
        )


if __name__ == "__main__":
    build()
