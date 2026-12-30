"""Station-network screening maps, with separate horizontal and elevation diagnostics."""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import LinearSegmentedColormap
from .coverage_sites import CACHE, OUT
from .session_two_report import GREEN, INK, RUST, PAPER, BASE, note, export, axis

NAMES = {"NLD": "Netherlands", "CHE": "Switzerland", "AUT": "Austria"}
COLD = LinearSegmentedColormap.from_list(
    "distance", ["#007669", "#b6e2d5", "#f9f1d8", "#de8051", "#752734"]
)


def page(i, title, lead):
    f = plt.figure(figsize=(10, 11), facecolor=PAPER)
    f.text(
        0.065,
        0.945,
        "SESSION 6    /    STATION NETWORKS     •     1990–2019",
        color=GREEN,
        weight="bold",
    )
    f.text(0.065, 0.89, title, weight="bold", size=21)
    f.text(0.065, 0.85, lead, va="top", linespacing=1.5, size=11.5)
    f.text(
        0.065,
        0.036,
        "METHODS AND DATA",
        url=BASE + "docs/session-6.md",
        color=GREEN,
        weight="bold",
        size=9,
    )
    f.text(0.935, 0.036, f"{i}   /   4", ha="right", color=GREEN)
    return f


def raster(ax, code, values, limit, reverse=False):
    with np.load(CACHE / f"{code}.npz") as f:
        pts = f["points"]
    i, j = np.rint((pts[:, :2] - pts[:, :2].min(0)) / 2000).astype(int).T
    grid = np.full((j.max() + 1, i.max() + 1), np.nan)
    grid[j, i] = values
    ax.set_axis_off()
    return ax.imshow(
        grid,
        cmap=COLD.reversed() if reverse else COLD,
        vmin=0,
        vmax=limit,
        origin="lower",
        interpolation="nearest",
    )


def build():
    plt.rcParams.update({"pdf.fonttype": 42, "text.color": INK, "axes.titlecolor": INK})
    d = pd.read_csv(OUT / "summary.csv").set_index(["country", "network"])
    z = (
        pd.read_csv(OUT / "terrain.csv")
        .query("km==25 and metres==250 and network=='auto' and band=='all'")
        .set_index("country")
    )
    with PdfPages("reports/highres_report_session6_v1_2026-12-20.pdf") as pdf:
        f = page(
            1,
            "How far away is a working station?",
            "Each map shows the median distance over 30 years from land to a station with a complete year.\nThe left column requires four daily variables. The right column requires precipitation alone.",
        )
        for i, code in enumerate(NAMES):
            for j, net in enumerate(["auto", "rain"]):
                x = 0.075 + 0.45 * j
                y = 0.58 - 0.21 * i
                ax = f.add_axes([x, y, 0.39, 0.163])
                with np.load(CACHE / f"{code}-{net}.npz") as a:
                    im = raster(ax, code, a["median"], 25)
                row = d.loc[(code, net)]
                f.text(
                    x + 0.195,
                    y + 0.171,
                    f"{NAMES[code]}   /   {int(row.sites)} sites",
                    ha="center",
                    weight="bold",
                    size=10.5,
                )
                if i == 0:
                    f.text(
                        x + 0.195,
                        0.788,
                        ["Temperature and precipitation", "Precipitation"][j],
                        ha="center",
                        color=GREEN,
                        weight="bold",
                        size=11,
                    )
        f.colorbar(
            im,
            cax=f.add_axes([0.245, 0.126, 0.51, 0.012]),
            orientation="horizontal",
            extend="max",
            ticks=[0, 5, 10, 15, 20, 25],
        ).ax.tick_params(length=0)
        f.text(
            0.5,
            0.077,
            "Kilometres to the nearest active station   •   Maps fitted separately",
            ha="center",
            size=10,
        )
        export(pdf, f)
        f = page(
            2,
            "A nearby station can be far below a ridge",
            "For each land sample, what fraction of years had an active four-variable station within 25 km\nand 250 m of surface elevation? These distances illustrate sensitivity to terrain.",
        )
        for i, code in enumerate(NAMES):
            y = 0.574 - 0.205 * i
            ax = f.add_axes([0.063, y, 0.44, 0.177])
            im = raster(ax, code, 100 * np.load(CACHE / f"{code}-auto-joint.npy"), 100, True)
            f.text(0.54, y + 0.130, NAMES[code], size=14, weight="bold")
            f.text(
                0.54,
                y + 0.079,
                f"{z.loc[code, 'pct']:.1f}% of land-years covered",
                color=GREEN,
                size=13,
                weight="bold",
            )
            f.text(
                0.54,
                y + 0.033,
                f"Annual range   {z.loc[code, 'worst']:.1f}–{z.loc[code, 'best']:.1f}%",
                size=10.5,
            )
        f.colorbar(
            im,
            cax=f.add_axes([0.245, 0.134, 0.51, 0.012]),
            orientation="horizontal",
            ticks=[0, 25, 50, 75, 100],
        ).ax.tick_params(length=0)
        f.text(
            0.5,
            0.08,
            "Percentage of years meeting both conditions   •   Maps fitted separately",
            ha="center",
            size=10,
        )
        export(pdf, f)
        f = page(
            3,
            "How stable is coverage over time?",
            "Annual 90th percentile distance across land. For 90% of the sampled area the nearest active\nstation lies within this distance. Smaller values indicate fewer large gaps.",
        )
        years = pd.read_csv(OUT / "annual.csv")
        for i, net in enumerate(["auto", "rain"]):
            ax = axis(f, [0.135, 0.546 - 0.279 * i, 0.76, 0.177])
            for code, color, style in zip(NAMES, [INK, GREEN, RUST], ["-", "--", "-."]):
                a = years[(years.country == code) & (years.network == net)]
                ax.plot(a.year, a.p90, color=color, lw=2, ls=style, label=NAMES[code])
            ax.set_title(["All four variables", "Precipitation"][i], size=12, weight="bold")
            ax.set_ylabel("Distance (km)")
            ax.set_ylim(bottom=0)
            ax.set_xlim(1990, 2019)
            ax.set_xticks([1990, 1995, 2000, 2005, 2010, 2015, 2019])
            if i == 0:
                ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.14), ncol=3, frameon=False)
        note(
            f,
            0.182,
            "What the networks include",
            "The Dutch and Swiss rain networks include dedicated gauges. Austria covers the combined climate\nseries screened here. Station moves, measurement hours and snow undercatch still need review.\nSources include KNMI, MeteoSwiss, GeoSphere Austria, Natural Earth and Copernicus DEM.",
        )
        export(pdf, f)

        f = page(
            4,
            "Where could a Dutch comparison transfer?",
            "Swiss and Austrian low elevations have strong coverage. Above 1,000 m, fewer than half of\nthe sampled land-years have a four-variable station within 25 km and 250 m vertically.",
        )
        a = (
            pd.read_csv(OUT / "terrain.csv")
            .query("network=='auto' and km==25 and metres==250")
            .set_index(["country", "band"])
        )
        ax = axis(f, [0.145, 0.486, 0.76, 0.249])
        bands = ["below500", "500to1000", "1000to1500", "above1500"]
        for j, (code, color) in enumerate([("CHE", GREEN), ("AUT", RUST)]):
            y = [a.loc[(code, b), "pct"] for b in bands]
            bars = ax.bar(
                np.arange(4) + (j - 0.5) * 0.36, y, width=0.34, color=color, label=NAMES[code]
            )
            ax.bar_label(bars, fmt="%.1f", size=9, padding=3)
        ax.axhline(
            a.loc[("NLD", "all"), "pct"], ls="--", color=INK, label="Dutch national reference"
        )
        ax.set_ylim(0, 110)
        ax.set_ylabel("Land-years covered (%)")
        ax.set_xticks(range(4), ["Below 500 m", "500–999 m", "1,000–1,499 m", "1,500 m and up"])
        ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.02), ncol=3, frameon=False)
        note(
            f,
            0.41,
            "First candidate for closer review  /  Swiss foothills",
            "At 500–999 m the Swiss network covers 82.9% of land-years under this rule. The Dutch national\nfigure is 81.0%. The Swiss rainfall network also puts 90% of these land-years within 6.9 km of a\ngauge, compared with 8.1 km across the Netherlands.",
        )
        note(
            f,
            0.264,
            "The Austrian result depends on station histories.",
            "Across Austria, 173 combined records meet the completeness rule. Only 30 use one substation ID.\nRestricting to those reduces national terrain coverage from 69.8% to 24.0%. Separate hydrological\ngauges still need assessment.",
        )
        note(
            f,
            0.14,
            "Decision",
            "Keep the Netherlands as the benchmark. Review site histories and independent validation options\nbefore accepting a new domain. Neither country qualifies across all elevations.",
        )
        export(pdf, f)


if __name__ == "__main__":
    build()
