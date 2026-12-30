"""Illustrate the chronology and exposure tests using published matched scores."""

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd
from .sequences import OUT, SOURCES
from .session_two_report import GREEN, INK, RUST, PAPER, BASE, note, export, axis

COLORS = [INK, RUST, GREEN]
LABELS = ["KNMI stations", "CHELSA", "Bilinear ERA5"]


def page(n, title, lead):
    f = plt.figure(figsize=(10, 11), facecolor=PAPER)
    f.text(
        0.065,
        0.945,
        "NETHERLANDS    /    1990–2019      •      SESSION 5     /     DAILY WEATHER",
        weight="bold",
        color=GREEN,
    )
    f.text(0.065, 0.89, title, weight="bold", size=21)
    f.text(0.065, 0.85, lead, va="top", linespacing=1.5, size=11.5)
    f.text(
        0.065,
        0.035,
        "METHODS AND MATCHED RECORDS",
        url=BASE + "docs/session-5.md",
        color=GREEN,
        weight="bold",
        size=9,
    )
    f.text(0.935, 0.035, f"{n}   /   4", ha="right", color=GREEN)
    return f


def legend(ax):
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=3, frameon=False)


def build():
    plt.rcParams.update({"pdf.fonttype": 42, "text.color": INK, "axes.titlecolor": INK})
    g = (
        pd.read_csv(OUT / "scores.csv")
        .query("case=='all'")
        .set_index(["period", "metric", "model"])
        .sort_index()
    )
    with PdfPages("reports/highres_report_session5_v1_2026-12-20.pdf") as pdf:
        f = page(
            1,
            "Would a two-week window escape frost?",
            "For each possible start, we checked the next 14 days for a minimum below 0 °C. Both grids\nshow the decline in spring frost risk. They imply much lower exposure than the stations.",
        )
        ax = axis(f, [0.13, 0.442, 0.775, 0.284])
        curves = pd.read_csv(OUT / "spring_curve.csv").query("days==14")
        for m, color, label, style in zip(SOURCES, COLORS, LABELS, ["-", "-", "--"]):
            s = curves[curves.source == m]
            ax.plot(s.start, 100 * s.frost, style, color=color, label=label, lw=2.3)
        ax.axvline(45, color=INK, lw=0.9, ls=":")
        ax.set_xticks(
            [0, 14, 31, 45, 61, 75, 91],
            ["1 Mar", "15 Mar", "1 Apr", "15 Apr", "1 May", "15 May", "31 May"],
        )
        ax.set_xlim(0, 91)
        ax.set_ylim(0, 100)
        ax.set_ylabel("Station-years with frost (%)")
        legend(ax)
        note(
            f,
            0.365,
            "15–28 April   /   31 stations, 875 matched station-years",
            "In the shift experiment, stations recorded frost 450 times. CHELSA missed 247 of those cases\nand raised 5 false alarms. ERA5 missed 256 and raised 3. Excluding 1991, 2002 and 2007\nstill left 212 CHELSA misses among 389 observed events.",
        )
        note(
            f,
            0.206,
            "Moving the window ten days earlier",
            "Observed exposure rose by 17.8 percentage points on average across sites (95% interval 4.9–32.2).\nThe two grids estimated increases of 14.9 and 15.4 points. The direction agrees despite the bias\nin absolute risk. The curve uses available years at each start. The experiment matches all three starts.",
        )
        export(pdf, f)
        f = page(
            2,
            "A close timing estimate can miss the hazard",
            "We accumulated daily mean temperature above 5 °C from 1 January. A thermal sum is a weather\ncue. No emergence, breeding or vegetation dates were used to calibrate these thresholds.",
        )
        ax = axis(f, [0.24, 0.45, 0.65, 0.274])
        keys = ["gdd100", "gdd250", "gdd500", "spring", "onset", "end"]
        for j, m in enumerate(["chelsa", "era"]):
            values = [g.loc[("annual", k, m), "mae"] for k in keys]
            ax.barh(
                np.arange(len(keys)) + (j - 0.5) * 0.34,
                values,
                height=0.31,
                color=COLORS[j + 1],
                label=LABELS[j + 1],
            )
        ax.set_yticks(
            range(6),
            [
                "100 GDD5",
                "250 GDD5",
                "500 GDD5",
                "Spring above 10 °C",
                "Season onset",
                "Season end",
            ],
        )
        ax.invert_yaxis()
        ax.set_xlabel("Median station mean absolute error (days)")
        legend(ax)
        note(
            f,
            0.36,
            "The 250 degree-day date was typically within a few days.",
            "The median station MAE was 2.00 days for CHELSA and 2.15 days for ERA5. The observed date\nvaried by 10.3 days across years at the median station. The paired average error difference\nwas close to zero. The season end comparison has only 22 eligible sites.",
        )
        note(
            f,
            0.20,
            "What happens after the same observed cue?",
            "Of 816 matched cases, 115 had frost within 14 days of reaching 250 GDD5. With that same start,\nCHELSA missed 95 and ERA5 missed 98. Using each product’s own cue also yielded many misses.\nThese are retrospective exposure tests. A shift before the cue would require advance information.",
        )
        export(pdf, f)
        f = page(
            3,
            "More wet days, fewer long dry intervals",
            "April–September precipitation is spread over more days in both grids. We counted uninterrupted\nruns with mean temperature above 5 °C, no air frost and precipitation below a daily limit.",
        )
        ax = axis(f, [0.135, 0.456, 0.765, 0.258])
        events = pd.read_csv(OUT / "events.csv").set_index(["test", "source"])
        for j, m in enumerate(SOURCES):
            values = []
            for k in ["0.1", "1", "5"]:
                row = events.loc[(f"run_{k}mm_14d", m)]
                values.append(100 * row.predicted / row.years)
            bars = ax.bar(
                np.arange(3) + (j - 1) * 0.25, values, width=0.225, color=COLORS[j], label=LABELS[j]
            )
            ax.bar_label(bars, fmt="%.1f", padding=3, size=9)
        ax.set_xticks(range(3), ["Below 0.1 mm", "Below 1 mm", "Below 5 mm"])
        ax.set_ylabel("Seasons with a 14-day run (%)")
        ax.set_ylim(0, 115)
        legend(ax)
        note(
            f,
            0.376,
            "With a 1 mm limit, CHELSA missed 178 observed opportunities.",
            "Stations had a qualifying run in 594 of 782 seasons. CHELSA identified 449, including 33 false\nalarms. ERA5 identified 412, including 23 false alarms. Across stations, CHELSA’s ranking of\nthese frequencies correlated only weakly with observations (Spearman 0.17).",
        )
        note(
            f,
            0.214,
            "Which input accounts for the missed runs?",
            "Using observed precipitation with CHELSA temperatures recovered all 178 missed runs, with 17\nfalse alarms. Using observed temperatures with CHELSA precipitation still missed 189. This isolates\nthe influential input for this rule. Daily traces and spatial averaging matter at low thresholds.",
        )
        export(pdf, f)
        f = page(
            4,
            "What is preserved in the daily sequence?",
            "April–September, except where marked. Each number is the median across sites of the site’s\nmean seasonal value. Each comparison requires at least 20 shared, complete seasons.",
        )
        fields = [
            ("anomaly_sd", "Temperature anomaly SD", "°C"),
            ("daily_change", "Day-to-day change", "°C"),
            ("lag1", "Lag-one correlation", "r"),
            ("wet_pct", "Wet days", "%"),
            ("top10_pct", "Share on wettest 10% of days", "%"),
            ("wet_run", "Longest wet run", "days"),
            ("dry_run", "Longest dry run", "days"),
            ("warm_run", "Longest run at or above 25 °C", "days"),
            ("heatwave", "Longest heatwave · summer", "days"),
            ("frost_run", "Longest frost run · winter", "days"),
            ("days", "Qualifying days at 1 mm", "days"),
            ("longest", "Longest qualifying run", "days"),
        ]
        for i, (k, title, unit) in enumerate([("", "Measure", "Unit")] + fields):
            y = 0.766 - i * 0.038
            if i:
                period = {"heatwave": "jja", "frost_run": "djf"}.get(k, "apr_sep")
                pair = g.loc[(period, k)]
                vals = [
                    pair.loc["chelsa", "obs_mean"],
                    pair.loc["chelsa", "model_mean"],
                    pair.loc["era", "model_mean"],
                ]
                vals = [f"{x:.3f}" if k == "lag1" else f"{x:.2f}" for x in vals]
            else:
                vals = ["KNMI", "CHELSA", "ERA5"]
            for j, (x, s) in enumerate(
                zip([0.066, 0.478, 0.65, 0.788, 0.92], [title, unit, *vals])
            ):
                f.text(
                    x,
                    y,
                    s,
                    ha="left" if j < 2 else "right",
                    size=10.4,
                    color=GREEN if not i else INK,
                    weight="bold" if not i else "normal",
                )
        note(
            f,
            0.237,
            "Local heatwaves are frequently missed.",
            "Stations recorded qualifying heat in 320 of 879 summers. CHELSA missed 159 and ERA5 missed 163.\nWe applied the KNMI temperature rule at each site and confined events to June–August.",
        )
        note(
            f,
            0.13,
            "Use the observation network to decide what transfers.",
            "Retain paired station tests for threshold events. Future regions must first demonstrate comparable\nrecord completeness, spacing and coverage of the elevations used in the analysis.",
        )
        export(pdf, f)


if __name__ == "__main__":
    build()
