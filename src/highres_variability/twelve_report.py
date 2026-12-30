"""Render the Type II report from verified yearly records and score tables."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import netCDF4 as nc
import numpy as np
import pandas as pd
import rasterio
from .twelve import OUT, CACHE

ink, teal, clay = "#17364a", "#007f77", "#c3582f"
countries = {"NLD": "Netherlands", "CHE": "Switzerland"}
plt.rcParams.update(
    {
        "font.size": 10,
        "text.color": ink,
        "axes.labelcolor": ink,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#aac0c8",
        "xtick.color": ink,
        "ytick.color": ink,
        "pdf.fonttype": 42,
    }
)


def page(n, title, deck):
    f = plt.figure(figsize=(10, 7.4))
    f.text(
        0.065,
        0.935,
        f"HIGHRES VARIABILITY     /     12     •     EXPOSURE DISTRIBUTIONS                                   1990–2019      /      {n:02d}",
        color=teal,
        weight="bold",
    )
    f.text(0.065, 0.85, title, size=21, weight="bold")
    f.text(0.065, 0.785, deck, size=11)
    return f


def finish(pdf, f, note):
    f.text(0.065, 0.052, note, linespacing=1.5, size=10)
    pdf.savefig(f)
    plt.close(f)


def main():
    v = pd.read_csv(OUT / "validation.csv")
    keys = ["temp", "rain", "frost", "hot", "dry", "rx1"]
    labels = [
        "Mean temperature",
        "Total precipitation",
        "Frost days",
        "Hottest day",
        "Longest dry spell",
        "Wettest day",
    ]
    with PdfPages("reports/highres_report_session12_v1_2026-12-21.pdf") as pdf:
        f = page(
            1,
            "Which years stand out?",
            "Share of observed upper-decile years also identified by CHELSA, averaged across stations.",
        )
        a = f.add_axes([0.26, 0.24, 0.63, 0.46])
        y = np.arange(6)
        for j, (c, name) in enumerate(countries.items()):
            z = v.query('country==@c and product=="CHELSA"').set_index("name")
            vals = z.loc[["annual_" + k for k in keys]].upper_hit * 100
            a.barh(y + 0.36 * j, vals, height=0.32, label=name, color=[teal, clay][j])
            for i, t in enumerate(vals):
                a.text(t + 1, i + 0.36 * j, f"{t:.0f}%", va="center", size=9)
        a.set_yticks(y + 0.18, labels)
        a.set_xlim(0, 105)
        a.invert_yaxis()
        a.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2, frameon=False)
        finish(
            pdf,
            f,
            "A 30-year record contributes three upper-decile years. Ties share weight at the cutoff.\nThe strongest agreement is for annual temperature. Wettest-day years overlap by just 38–40%.\nThese comparisons use 26 Dutch and 86 Swiss sites with at least 20 shared years for each indicator.",
        )
        f = page(
            2,
            "How long can a dry spell last?",
            "CHELSA 90th percentile of each year’s longest run below 1 mm per day, in days.",
        )
        for j, (c, name) in enumerate(countries.items()):
            a = f.add_axes([0.055 + 0.47 * j, 0.27, 0.42, 0.42])
            with rasterio.open(CACHE / c / "atlas/annual.tif") as r:
                im = a.imshow(
                    r.read(r.descriptions.index("annual_dry_p90") + 1, masked=True),
                    vmin=15,
                    vmax=35,
                    aspect=1 / np.cos(np.deg2rad((r.bounds.top + r.bounds.bottom) / 2)),
                    cmap="YlGnBu",
                    interpolation="nearest",
                )
            a.set_title(name, weight="bold")
            a.axis("off")
        f.colorbar(
            im, cax=f.add_axes([0.29, 0.21, 0.42, 0.017]), orientation="horizontal", extend="both"
        )
        finish(
            pdf,
            f,
            "Median land-cell P90 is 24.2 days in the Netherlands and 23.3 days in Switzerland. Map scales differ.\nAt station locations CHELSA underestimates this tail by 5.2 and 5.4 days on average, respectively.\nThe maps describe the product. A local contrast requires observational support.",
        )
        with nc.Dataset(CACHE / "stations.nc") as ds:
            for n, (site, title, k, unit) in enumerate(
                [
                    ("260", "De Bilt  /  longest dry spell", "dry", "days"),
                    ("BER", "Bern  /  wettest day", "rx1", "mm"),
                ],
                3,
            ):
                x = ds["annual_" + k][list(ds["station"][:]).index(site)].filled(np.nan)
                x = x[:, np.isfinite(x).all(0)][:3]
                f = page(
                    n,
                    title,
                    f"One value per complete year at station {site}. All six records share {x.shape[1]} years.",
                )
                a, b = [f.add_axes([0.095 + 0.465 * j, 0.25, 0.37, 0.42]) for j in range(2)]
                for t, label, color in zip(x, ["Station", "CHELSA", "ERA5"], [ink, teal, clay]):
                    a.hist(
                        t,
                        bins=np.linspace(x.min(), x.max(), 10),
                        histtype="step",
                        lw=2,
                        color=color,
                        label=label,
                    )
                    b.step(
                        np.r_[x.min(), np.sort(t), x.max()],
                        np.r_[np.arange(len(t) + 1) / len(t), 1],
                        where="post",
                        color=color,
                        lw=2,
                    )
                a.set_ylabel("Years")
                b.set_ylabel("Cumulative fraction")
                b.axhline(0.9, ls=":", color=ink)
                a.set_xlabel(unit)
                b.set_xlabel(unit)
                f.legend(
                    *a.get_legend_handles_labels(),
                    loc="center",
                    bbox_to_anchor=(0.5, 0.722),
                    ncol=3,
                    frameon=False,
                )
                q = np.quantile(x, 0.9, axis=1)
                finish(
                    pdf,
                    f,
                    f"P90 in {unit}     •     Station {q[0]:.1f}      CHELSA {q[1]:.1f}      ERA5 {q[2]:.1f}\nThe left panel counts years in shared bins. The right panel shows the fraction at or below each value.\nNeither plot retains chronology. These two examples illustrate individual sites, not national averages.",
                )
        f = page(
            5,
            "What does downscaling add to the tail?",
            "Reduction in P90 absolute error relative to ERA5. Positive values favour CHELSA.",
        )
        t = pd.read_csv(OUT / "intervals.csv").query('stat=="p90"')
        for j, (k, label) in enumerate(
            [
                ("frost", "Frost days  /  days"),
                ("dry", "Dry spell  /  days"),
                ("rx1", "Wettest day  /  mm"),
                ("rx5", "Wettest five days  /  mm"),
            ]
        ):
            a = f.add_axes([0.14 + 0.465 * (j % 2), 0.53 - 0.29 * (j // 2), 0.32, 0.15])
            a.axvline(0, color="#9faeb5", ls="--")
            for i, c in enumerate(countries):
                r = t[(t.country == c) & (t.name == "annual_" + k)].iloc[0]
                a.plot([r.low, r.high], [i, i], lw=3, color=[teal, clay][i])
                a.scatter(r.gain, i, color=ink, zorder=3)
            a.set_title(label)
            a.set_yticks([0, 1], ["NL", "CH"])
            a.set_ylim(-0.6, 1.6)
        finish(
            pdf,
            f,
            "Lines show 95% resampling intervals from 1,000 paired draws of three-year and spatial blocks.\nSwiss frost counts improve substantially. For the wettest day, both intervals include zero.\nA gain over ERA5 can coexist with a large remaining station error.",
        )
        f = page(
            6,
            "Does record selection change the result?",
            "CHELSA error in the 90th percentile of annual wettest-day amounts, in mm.",
        )
        s = pd.read_csv(OUT / "sensitivity.csv").query(
            'name=="annual_rx1" and stat=="p90" and product=="CHELSA"'
        )
        a = f.add_axes([0.29, 0.245, 0.61, 0.45])
        for i, (c, name) in enumerate(countries.items()):
            g = (
                s[s.country == c]
                .set_index("test")
                .loc[["baseline", "early", "late", "omit2007", "omit_flags", "min25", "min30"]]
            )
            a.scatter(g.mae, np.arange(7) + i * 0.19, label=name, color=[teal, clay][i], s=55)
        a.set_yticks(
            np.arange(7) + 0.095,
            [
                "Full record",
                "1990–2004",
                "2005–2019",
                "Without 2007",
                "Without inversion years",
                "At least 25 years",
                "All 30 years",
            ],
        )
        a.invert_yaxis()
        a.set_xlim(0, 27)
        a.set_xlabel("Mean absolute error (mm)")
        a.legend(ncol=2, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1))
        finish(
            pdf,
            f,
            "The error persists across selections. Site membership also changes, particularly for complete records.\nHalf-periods require 10 years. The inversion check drops 1991, 2002 and 2007 across both countries.\nThese empirical tails describe 1990–2019. Individual event dates and durations follow in Session 13.",
        )


if __name__ == "__main__":
    main()
