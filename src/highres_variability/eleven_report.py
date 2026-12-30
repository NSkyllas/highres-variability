"""Seasonal weather curves and empirical CDFs, maps and out-of-sample checks."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd
import rasterio
import netCDF4 as nc
from .eleven import SITES, CACHE, OUT, CAL, supported, window
from .eleven_maps import TARGET

INK = "#143447"
TEAL = "#007969"
ORANGE = "#b65227"
COLORS = [INK, ORANGE, TEAL]


def page(i, title, sub):
    fig = plt.figure(figsize=(11.7, 8.3))
    fig.text(
        0.07,
        0.924,
        f"WEATHER DISTRIBUTIONS     /     SESSION 11                            1990–2019          •          {i}  /  6",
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


def curves(pdf, rain):
    v = "pr" if rain else "tasmin"
    title = (
        "Wet days are more frequent and less intense in CHELSA"
        if rain
        else "When is a freezing night likely?"
    )
    fig = page(
        2 if rain else 1,
        title,
        "31-day centred windows   ·   De Bilt, Netherlands (left) and Bern, Switzerland (right)",
    )
    with nc.Dataset(CACHE / f"{v}.nc") as f:
        for i, name in enumerate(["260", "BER"]):
            ix = list(f["station"][:]).index(name)
            for j, key in enumerate(["wet", "wet_q95"] if rain else ["q50", "below0"]):
                ax = fig.add_axes([0.09 + i * 0.46, 0.518 - j * 0.288, 0.375, 0.182])
                if key == "q50":
                    ax.fill_between(
                        np.arange(365), f["q05"][ix, 1, 0], f["q95"][ix, 1, 0], color="#d3e2ec"
                    )
                    ax.axhline(0, color="#87929e", lw=0.8, ls="--")
                for k, p in enumerate(["Station", "CHELSA", "ERA5"]):
                    ax.plot(f[key][ix, 1, k], color=COLORS[k], label=p, lw=1.55)
                ax.set_xlim(0, 364)
                ax.set_xticks(
                    np.where(CAL.day == 1)[0][::2], ["Jan", "Mar", "May", "Jul", "Sep", "Nov"]
                )
                ax.set_title(
                    {
                        "q50": "Median daily minimum (°C)",
                        "below0": "Frost probability (%)",
                        "wet": "Wet-day probability (%)",
                        "wet_q95": "95th percentile on wet days (mm)",
                    }[key],
                    loc="left",
                    size=11,
                )
                if key in ["wet", "below0"]:
                    ax.set_ylim(-1, 101)
                if key == "wet_q95":
                    ax.set_ylim(0, 60)
                ax.grid(axis="y", alpha=0.16)
    fig.legend(
        *ax.get_legend_handles_labels(),
        loc="lower center",
        bbox_to_anchor=(0.5, 0.137),
        ncol=3,
        frameon=False,
    )
    finish(
        pdf,
        fig,
        "Wet days receive at least 1 mm. The lower panels condition on those days. The two sites illustrate the seasonal cycle.\nAcross Swiss sites, CHELSA averages 50% wet days versus 34% observed, and 7.2 versus 9.6 mm per wet day."
        if rain
        else "The blue band spans the observed 5th to 95th percentiles. It describes weather variability. Sampling uncertainty\nis reported separately. A frost night has a daily minimum below 0 °C.",
    )


def cdf(pdf):
    fig = page(
        3,
        "Nearly equal spring means, different frost probabilities",
        "Swiss stations NAP and SMM   ·   31 days centred on 15 April   ·   930 paired daily minima",
    )
    data = supported("tasmin")[:, window(31)[TARGET[1]]]
    for j, k in enumerate([0, 1]):
        ax = fig.add_axes([0.09 + 0.46 * j, 0.298, 0.37, 0.38])
        for name, color in [("NAP", TEAL), ("SMM", ORANGE)]:
            x = np.sort(data[:, :, SITES.index[SITES.station == name][0], k].ravel())
            assert np.isfinite(x).all()
            ax.step(
                x,
                100 * np.arange(1, len(x) + 1) / len(x),
                where="post",
                color=color,
                lw=2,
                label=f"{name}    {x.mean():.2f} °C mean, {100 * (x < 0).mean():.1f}% frost",
            )
        ax.axvline(0, color=INK, ls="--", lw=1)
        ax.set_xlim(-15, 15)
        ax.set_ylim(0, 101)
        ax.set_title(["Observations", "CHELSA"][j], loc="left")
        ax.set_xlabel("Minimum temperature (°C)")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), frameon=False, fontsize=9)
        if j == 0:
            ax.set_ylabel("Cumulative percentage of days")
    finish(
        pdf,
        fig,
        "An illustrative extreme selected after matching. Across 191 Swiss pairs within 0.3 °C of each other and at least\n25 km apart, the median absolute frost gap was 2.37 percentage points. CHELSA’s median absolute gap error was 5.71.",
    )


def maps(pdf, n, date, settings, title, caption):
    fig = page(
        n,
        title,
        "Netherlands above, Switzerland below   ·   31-day windows   ·   native CHELSA grid",
    )
    for col, (band, label, cmap, low, high) in enumerate(settings):
        for row, c in enumerate(["NLD", "CHE"]):
            with rasterio.open(CACHE / f"{c}-{date}.tif") as f:
                z = f.read(band, masked=True)
            ax = fig.add_axes([0.055 + 0.47 * col, 0.487 - 0.323 * row, 0.36, 0.25])
            im = ax.imshow(
                z, aspect=[1.62, 1.46][row], cmap=cmap, interpolation="nearest", vmin=low, vmax=high
            )
            ax.axis("off")
            if not row:
                ax.set_title(label, pad=7)
                fig.colorbar(
                    im,
                    cax=fig.add_axes([0.408 + 0.47 * col, 0.237, 0.013, 0.43]),
                    extend="both" if band in [2, 4] else "neither",
                )
    finish(pdf, fig, caption)


def heldout(pdf):
    fig = page(
        6,
        "Which historical curves fit later observations?",
        "1990–2009 estimates tested on 2010–2019 observations   ·   31-day windows   ·   lower Brier scores are better",
    )
    df = pd.read_csv(OUT / "heldout.csv")
    df = df.query('group=="all" and season=="annual" and width==31')
    for j, c in enumerate(["NLD", "CHE"]):
        ax = fig.add_axes([0.15 + j * 0.435, 0.31, 0.365, 0.36])
        q = (
            df[df.country == c]
            .pivot(index="product", columns="variable", values="brier")
            .loc[
                ["Station", "CHELSA", "ERA5", "Land", "AgERA5", "EOBS"],
                ["tasmin", "tas", "tasmax", "pr"],
            ]
            .values
        )
        ax.imshow(q, aspect="auto", cmap="Blues", vmin=0, vmax=0.32)
        ax.set_yticks(
            range(6),
            ["Station history", "CHELSA", "ERA5", "ERA5-Land", "AgERA5", "E-OBS"]
            if not j
            else [""] * 6,
        )
        ax.set_xticks(range(4), ["Frost", "Mean >10 °C", "Max >25 °C", "Wet"], size=9)
        for (r, k), value in np.ndenumerate(q):
            ax.text(
                k,
                r,
                f"{value:.3f}",
                ha="center",
                va="center",
                color="white" if value > 0.175 else INK,
            )
        ax.set_title(["Netherlands · 23 sites", "Switzerland · 86 sites"][j])
    fig.text(
        0.15,
        0.202,
        "Compare products within a column. Event frequencies differ between columns.",
        size=11,
        weight="bold",
    )
    finish(
        pdf,
        fig,
        "These are calendar probabilities, not daily forecasts. E-OBS may incorporate validation stations. In the separate test\nwithout station inputs during estimation, only four Swiss and five Dutch reserved sites qualified.",
    )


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
    with PdfPages("reports/highres_report_session11_v1_2026-12-21.pdf") as pdf:
        curves(pdf, False)
        curves(pdf, True)
        cdf(pdf)
        maps(
            pdf,
            4,
            "04-15",
            [
                (1, "Frost probability (%)", "viridis", 0, 100),
                (2, "5th percentile of minimum temperature (°C)", "RdBu_r", -18, 4),
            ],
            "Spring frost around 15 April",
            "At matched Dutch sites, CHELSA gives 5.6% frost versus 12.0% observed. At Swiss sites it gives 38.3% versus 31.0%.\nValues are unadjusted. Check the flagged-date analysis before interpreting the cold tail.",
        )
        maps(
            pdf,
            5,
            "07-15",
            [
                (3, "Wet-day probability (%)", "viridis", 0, 100),
                (4, "95th percentile on wet days (mm)", "YlGnBu", 0, 55),
            ],
            "Summer rainfall around 15 July",
            "At Swiss sites, CHELSA overestimates wet-day probability by 22.5 percentage points (paired year-block interval\n21.2–23.8). The maps are descriptive. A fine grid does not establish local accuracy.",
        )
        heldout(pdf)


if __name__ == "__main__":
    build()
