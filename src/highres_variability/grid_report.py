"""Illustrate the common-grid comparison from published layers and pair scores."""

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
import rasterio
from .grid_comparison import OUT
from .session_two_report import GREEN, INK, RUST, PAPER, BASE, note, export


def page(n, title, lead):
    f = plt.figure(figsize=(10, 11), facecolor=PAPER)
    f.text(
        0.065,
        0.945,
        "NETHERLANDS    /    1990–2019     •     SESSION 3 EXTENSION",
        color=GREEN,
        weight="bold",
    )
    f.text(0.065, 0.89, title, weight="bold", size=22)
    f.text(0.065, 0.852, lead, size=12, va="top", linespacing=1.45)
    f.text(
        0.065,
        0.034,
        "METHODS AND SOURCE DATA",
        color=GREEN,
        url=BASE + "docs/session-3-extension.md",
        weight="bold",
        size=9,
    )
    f.text(0.935, 0.034, f"{n}   /   3", ha="right", color=GREEN)
    return f


def maps(f, items):
    for i, (key, title, limit, unit) in enumerate(items):
        x = 0.07 + 0.45 * (i % 2)
        y = 0.53 - 0.31 * (i // 2)
        ax = f.add_axes([x, y, 0.4, 0.235])
        with rasterio.open(OUT / "layers" / (key + ".tif")) as src:
            im = ax.imshow(
                src.read(3),
                cmap="RdBu_r",
                aspect=1.62,
                vmin=-limit,
                vmax=limit,
                interpolation="nearest",
            )
        ax.set_axis_off()
        ax.set_title(title + "  (" + unit + ")", fontsize=11, weight="bold")
        f.colorbar(
            im,
            cax=f.add_axes([x + 0.065, y - 0.014, 0.27, 0.009]),
            orientation="horizontal",
            extend="both",
            ticks=[-limit, 0, limit],
        ).ax.tick_params(labelsize=9, length=0)


def build():
    plt.rcParams.update({"pdf.fonttype": 42, "text.color": INK, "axes.titlecolor": INK})
    with PdfPages("reports/highres_report_session3-extension_v1_2026-12-20.pdf") as pdf:
        f = page(
            1,
            "How much changes on the same grid?",
            "CHELSA minus daily ERA5 interpolated to 66,509 land cells. Red indicates higher values\nin CHELSA. Each scale saturates at its endpoints. SD measures variation across years.",
        )
        maps(
            f,
            [
                ("temp", "Annual mean temperature", 0.1, "°C"),
                ("temp_sd", "SD of annual temperature", 0.005, "°C"),
                ("rain", "Annual precipitation", 100, "mm"),
                ("rain_sd", "SD of annual precipitation", 25, "mm"),
            ],
        )
        note(
            f,
            0.151,
            "Temperature means agree closely. Rainfall varies more in CHELSA.",
            "The median absolute temperature difference is 0.018 °C. For precipitation it is 29.7 mm per year.\nThe median signed difference in precipitation SD is +7.6 mm. Local differences run both ways.",
        )
        export(pdf, f)
        f = page(
            2,
            "One year changes the frost story",
            "Both columns show CHELSA minus interpolated ERA5. The right column omits 2007\nfrom both products after the temperature checks in Session 2. Scales match within rows.",
        )
        maps(
            f,
            [
                ("cold_sd", "Coldest night SD · all years", 2, "°C"),
                ("cold_sd_without_2007", "Coldest night SD · omit 2007", 2, "°C"),
                ("last", "Last frost · all years", 5, "days"),
                ("last_without_2007", "Last frost · omit 2007", 5, "days"),
            ],
        )
        note(
            f,
            0.151,
            "The median difference in coldest-night SD falls from +1.203 to +0.014 °C.",
            "The mean last frost shifts from 0.97 days later to 0.10 days later in CHELSA at the median cell.\nDates include only years with frost through June in both products. The exclusion tests sensitivity.",
        )
        export(pdf, f)
        f = page(
            3,
            "Do the extra rainfall patterns help?",
            "Across 375 pairs of gauges sharing an ERA5 cell, CHELSA reduces the error in annual\nrainfall contrasts. Both products miss much of their year-to-year variation.",
        )
        scores = (
            pd.read_csv(OUT / "pair_summary.csv")
            .query("network=='gauge' and metric=='rain'")
            .set_index("model")
        )
        for y, title, labels, values in [
            (
                0.59,
                "Error in annual differences  /  RMSE in mm",
                ["ERA5 at station", "ERA5 at pixel centre", "CHELSA"],
                scores.loc[["point", "pixel", "chelsa"], "rmse"],
            ),
            (
                0.335,
                "Year-to-year SD of differences  /  mm",
                ["KNMI gauges", "ERA5 at pixel centre", "CHELSA"],
                [
                    scores.loc["pixel", "obs_sd"],
                    scores.loc["pixel", "model_sd"],
                    scores.loc["chelsa", "model_sd"],
                ],
            ),
        ]:
            ax = f.add_axes([0.27, y, 0.61, 0.155], facecolor=PAPER)
            ax.barh(range(3), values, color=[INK, GREEN, RUST], height=0.57)
            ax.set_yticks(range(3), labels)
            ax.set_xticks([])
            ax.set_xlim(0, 80)
            ax.invert_yaxis()
            ax.tick_params(length=0, pad=10)
            ax.spines[:].set_visible(False)
            ax.set_title(title, loc="left", weight="bold", size=12, pad=12)
            for i, v in enumerate(values):
                ax.text(v + 1, i, f"{v:.2f}", va="center")
        note(
            f,
            0.277,
            "The gain depends on the exposure.",
            "Annual rainfall contrast RMSE falls by 6.92 mm versus ERA5 at pixel centres. The 95% interval\nfrom resampling years and cells is 2.36 to 11.41 mm. Dry-spell error rises from 4.38 to 4.45 days.",
        )
        note(
            f,
            0.163,
            "What a one-kilometre map can tell us",
            "Only six pairs lie within 5 km. KNMI also interpolates its stations onto a 1 km grid. That surface\ncan show how interpolation changes the pattern, but it shares observations with this test.",
        )
        export(pdf, f)


if __name__ == "__main__":
    build()
