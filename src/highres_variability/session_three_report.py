"""Illustrate the spatial validation with the frozen Session 3 tables."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages

from .network import OUT
from .session_two_report import GREEN, INK, RUST, PAPER, axis, note, export, BASE


def page(n, title, lead):
    fig = plt.figure(figsize=(10, 11), facecolor=PAPER)
    fig.text(
        0.065,
        0.945,
        "HIGHRES VARIABILITY    /    SESSION 3     •     NETHERLANDS    1990–2019",
        color=GREEN,
        weight="bold",
        size=10,
    )
    fig.text(0.065, 0.882, title, size=22, weight="bold", color=INK)
    fig.text(0.065, 0.844, lead, va="top", size=12, linespacing=1.45)
    fig.text(
        0.065,
        0.034,
        "KNMI  /  ERA5  /  CHELSA     •     METHODS AND DATA",
        url=BASE + "docs/session-3.md",
        size=9,
        weight="bold",
        color=GREEN,
    )
    fig.text(0.935, 0.034, f"0{n}   /   04", ha="right", color=GREEN, size=10)
    return fig


def picture(fig, name, bottom, height):
    ax = fig.add_axes([0.055, bottom, 0.89, height])
    ax.imshow(plt.imread(OUT / name))
    ax.set_axis_off()


def build():
    plt.rcParams.update({"pdf.fonttype": 42, "text.color": INK})
    scores = pd.read_csv(OUT / "scores.csv")
    gauges = scores[scores.network == "gauge"]
    Path("reports").mkdir(exist_ok=True)
    with PdfPages(
        "reports/highres_report_session3_v1_2026-12-20.pdf", metadata={"Title": "What can a finer grid resolve? | Session 3"}
    ) as pdf:
        fig = page(
            1,
            "What can a finer climate grid resolve?",
            "Two gauges can share one ERA5 grid point and still record different weather. We tested whether\n"
            "CHELSA captures those differences for annual precipitation and the longest dry spell.",
        )
        picture(fig, "network.png", 0.343, 0.427)
        note(
            fig,
            0.315,
            "The manual rain gauges make the test possible",
            "Of 293 eligible land gauges, 271 contributed 375 pairs in 81 shared ERA5 cells. They provided\n"
            "10,897 paired years per measure. Gauge separations ranged from 2.70 to 26.89 km. Only six\n"
            "pairs were within 5 km. We cannot establish accuracy at 1 km from these data.",
        )
        note(
            fig,
            0.18,
            "Temperature needs a different test",
            "No two automatic stations sharing an ERA5 cell had 20 complete years in common. The closest\n"
            "eligible stations were 19.5 km apart. We used pairs up to 50 km apart to test broader gradients.\n"
            "Each cell on the map is the area closest to one 0.25° ERA5 grid centre.",
        )
        export(pdf, fig)

        fig = page(
            2,
            "Rainfall and dry spells give different answers",
            "For each pair and year, we subtracted the second site’s value from the first. We then measured\n"
            "how far each estimated difference was from the observed difference. Lower error is better.",
        )
        for i, (k, label) in enumerate(
            [("rain", "Annual precipitation  /  mm"), ("dry", "Longest dry spell  /  days")]
        ):
            ax = axis(fig, [0.225, 0.626 - i * 0.197, 0.66, 0.114])
            g = (
                gauges[(gauges.metric == k) & (gauges.case == "main")]
                .set_index("model")
                .loc[["nearest", "linear", "chelsa"]]
            )
            ax.barh([2, 1, 0], g.rmse, color=["#8a9ba6", GREEN, RUST], height=0.62)
            ax.set_yticks([2, 1, 0], ["Zero difference", "Bilinear ERA5", "CHELSA"])
            ax.set_xlim(0, g.rmse.max() * 1.14)
            ax.set_title(label + "    •    Mean pair RMSE", loc="left", weight="bold", size=12)
            for y, v in zip([2, 1, 0], g.rmse):
                ax.text(
                    v + g.rmse.max() * 0.018, y, f"{v:.2f}", va="center", weight="bold", size=10
                )
        note(
            fig,
            0.36,
            "Annual precipitation improves against an interpolated baseline",
            "CHELSA reduced mean pair error by 6.94 mm compared with bilinear ERA5. The central 95% of\n"
            "resampled gains spanned 2.39 to 11.41 mm. Against the shared nearest point, the gain was only\n"
            "2.40 mm and the range included zero (−1.62 to 5.89 mm).",
        )
        note(
            fig,
            0.21,
            "For dry spells, a shared value was more accurate",
            "CHELSA increased error by 0.46 days relative to predicting no difference (resampled increase\n"
            "0.31 to 0.62 days). We used less than 1 mm to define a dry day. Pairs were averaged within each\n"
            "cell, then across cells. Resampling kept nearby pairs together within cells and used shared\n"
            "three-year blocks. These ranges describe sensitivity to the sampled cells and years.",
        )
        export(pdf, fig)

        fig = page(
            3,
            "How much local variation survives?",
            "Observed annual differences varied more from year to year than either grid estimated.\n"
            "The size of the advantage over ERA5 also depended on station separation.",
        )
        for i, (k, title) in enumerate(
            [("rain", "Annual precipitation (mm)"), ("dry", "Longest dry spell (days)")]
        ):
            ax = axis(fig, [0.12 + 0.455 * i, 0.459, 0.35, 0.226])
            bins = ["km_0_5", "km_5_10", "km_10_15", "km_15_20", "km_20_30"]
            for name, color, label, marker in [
                ("nearest", "#70808d", "Nearest ERA5", "s"),
                ("linear", GREEN, "Bilinear ERA5", "o"),
                ("chelsa", RUST, "CHELSA", "D"),
            ]:
                g = (
                    gauges[(gauges.metric == k) & (gauges.model == name)]
                    .set_index("case")
                    .loc[bins]
                )
                ax.plot(range(5), g.rmse, color=color, marker=marker, lw=1.7, label=label)
            ax.set_title(title, weight="bold", size=12)
            ax.set_xticks(
                range(5),
                [
                    f"{a}–{b}\n({p})"
                    for a, b, p in zip([0, 5, 10, 15, 20], [5, 10, 15, 20, 30], g.pairs)
                ],
                size=9,
            )
            ax.set_xlabel("Distance in km (pairs)", labelpad=8)
            if not i:
                ax.set_ylabel("Mean pair RMSE")
        fig.legend(
            *ax.get_legend_handles_labels(),
            loc="center",
            bbox_to_anchor=(0.5, 0.75),
            ncol=3,
            frameon=False,
        )
        note(
            fig,
            0.34,
            "The nearest six pairs do not define a resolution threshold",
            "CHELSA had higher annual precipitation error than both ERA5 estimates within 5 km. Above 5 km,\n"
            "its average error was lower in each distance group. Different groups cover different locations.\n"
            "The evidence cannot establish a distance at which CHELSA becomes reliable.",
        )
        note(
            fig,
            0.193,
            "Year-to-year changes are particularly difficult",
            "The SD of paired annual precipitation differences averaged 53.64 mm at gauges, 17.56 mm in\n"
            "CHELSA and 9.83 mm in bilinear ERA5. For longest dry spells, the corresponding values were\n"
            "3.98, 1.80 and 1.65 days. CHELSA’s mean temporal correlation with the observed dry-spell\n"
            "differences was close to zero.",
        )
        export(pdf, fig)

        fig = page(
            4,
            "Frost counts diverge between nearby sites",
            "At individual stations, CHELSA tracked annual frost counts well. Across 50 station pairs, the\n"
            "mean correlation for year-to-year differences in frost counts was only 0.11.",
        )
        picture(fig, "flags.png", 0.48, 0.29)
        note(
            fig,
            0.45,
            "How much did the suspect dates matter?",
            "The maps show inconsistencies on 13 dates flagged in Session 2. On six dates in 2007 the maximum\n"
            "fell below the minimum nationwide. On 9 March, the mean fell outside the two extremes. Differences\n"
            "in exposure windows can also affect the mean check. The underlying cause remains unresolved.",
        )
        note(
            fig,
            0.308,
            "Automatic station pairs, 19.5–50 km apart",
            "For frost counts, CHELSA and bilinear ERA5 had errors of 8.39 and 8.33 days. Removing the flagged\n"
            "dates from all records changed their difference by less than 0.01 day. For the last frost date,\n"
            "the errors were 23.16 and 23.62 days. Neither result supports ranking neighbouring sites by risk.",
        )
        note(
            fig,
            0.162,
            "Recommendation for ecological use",
            "Retain observed annual variability and check the exposure itself. A fine grid can describe regional\n"
            "patterns while missing local contrasts. The next study will compare seasonal weather distributions\n"
            "at 12 selected sites before producing new national layers.",
        )
        export(pdf, fig)


if __name__ == "__main__":
    build()
