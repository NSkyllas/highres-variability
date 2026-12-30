"""Illustrate joint conditions, event order and opportunity windows."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd
import rasterio

from .fourteen import CACHE, OUT
from .fourteen_scores import metrics
from .product_scores import SITES
from .twelve_report import clay, countries, finish, ink, teal

violet, grey = "#856baa", "#9fb0b8"
COLOURS = {"Station": ink, "CHELSA": teal, "ERA5": clay, "EOBS": violet}


def page(n, title, deck):
    f = plt.figure(figsize=(10, 7.4))
    f.text(0.065, 0.935, "HIGHRES VARIABILITY    /    14    •    JOINT CONDITIONS AND OPPORTUNITIES", color=teal, weight="bold")
    f.text(0.935, 0.935, f"1990–2019    /    {n:02d}", color=teal, weight="bold", ha="right")
    f.text(0.065, 0.85, title, size=21, weight="bold")
    f.text(0.065, 0.785, deck, size=11)
    return f


def two(f, bottom=0.27, height=0.42, left=0.1):
    return [f.add_axes([left + 0.465 * i, bottom, 0.9 - left - 0.44, height]) for i in range(2)]


def bars(a, labels, values, colours, top):
    a.barh(range(len(values)), values, 0.62, color=colours)
    for i, v in enumerate(values):
        a.text(v + top * 0.015, i, f"{v:.0f}%", va="center", size=10)
    a.set_yticks(range(len(values)), labels)
    a.invert_yaxis()
    a.set_xlim(0, top)


def main():
    s = pd.read_csv(OUT / "scores.csv")
    sw = pd.read_csv(OUT / "swaps.csv").query('product=="CHELSA"')

    def value(c, metric, product, col="predicted"):
        return s[(s.group == c) & (s.metric == metric) & (s["product"] == product)][col].iloc[0]

    def swap(c, metric, given):
        return sw[(sw.group == c) & (sw.metric == metric) & (sw.station_input == given)].predicted.iloc[0]

    with PdfPages("reports/highres_report_session14_v1_2026-12-22.pdf") as pdf:
        f = page(1, "Which input breaks the two-week window?", "Years with 14 favourable days in a row, April–September. Favourable means above 5 °C, no frost and under 1 mm.")
        for i, (a, (c, name)) in enumerate(zip([f.add_axes([0.235, 0.27, 0.29, 0.42]), f.add_axes([0.62, 0.27, 0.29, 0.42])], countries.items())):
            m = "apr_sep_fits14"
            v = [value(c, m, "CHELSA", "observed"), value(c, m, "CHELSA"), swap(c, m, "temperature"), swap(c, m, "precipitation")]
            bars(a, ["Stations", "CHELSA", "CHELSA with\nstation temperature", "CHELSA with\nstation rain"] if not i else [""] * 4, 100 * np.array(v), [ink, teal, grey, clay], 100)
            a.set_title(name, weight="bold")
        finish(pdf, f, "Station rain restores the observed frequency in both countries. Station temperature does not.\nCHELSA has too many days with at least 1 mm, which cut long windows short. Point gauges and\n1 km averages differ in support, so part of this gap is expected from any gridded product.")

        f = page(2, "Does frost return after warming?", "Years with a freezing night within 30 days after the cue. Each source uses its own cue date.")
        cues = [("gdd100", "100 degree-days"), ("warm10", "Six days above 10 °C"), ("gdd250", "250 degree-days")]
        for a, (c, name) in zip(two(f, left=0.2), countries.items()):
            for k, (p, col) in enumerate(COLOURS.items()):
                v = [100 * (value(c, q + "_frost30", "CHELSA", "observed") if p == "Station" else value(c, q + "_frost30", p)) for q, _ in cues]
                a.scatter(v, np.arange(3) + 0.13 * (k - 1.5), s=62, color=col, label="E-OBS" if p == "EOBS" else p, zorder=3)
            a.set_yticks(range(3), [q[1] for q in cues] if c == "NLD" else [""] * 3)
            a.set_ylim(2.5, -0.5)
            a.set_xlim(-2, 100)
            a.set_xlabel("Years (%)")
            a.grid(axis="x", alpha=0.2)
            a.set_title(name, weight="bold")
        f.legend(*a.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.55, 0.165), ncol=4, frameon=False)
        finish(pdf, f, f"In the Netherlands CHELSA dates the 250 degree-day cue within about two days, then detects only\n{value('NLD','gdd250_frost30','CHELSA','hits'):.0f} of {value('NLD','gdd250_frost30','CHELSA','observed_events'):.0f} frosts after it. With station minimum temperatures it finds 114. Swiss sites cover lower\nelevations, where all sources reach the cue. E-OBS may share these stations, so it is no independent test.")

        f = page(3, "Where does CHELSA find two-week windows?", "Years with 14 favourable days in a row, April–September. Circles show the observed frequency at stations.")
        with np.load(CACHE / "stations.npz") as z:
            fits = metrics(z["data"])["apr_sep_fits14"]
        shared = np.isfinite(fits).all(1)
        obs = np.where(shared.sum(1) >= 20, 100 * np.nansum(np.where(shared, fits[:, 0], 0), 1) / np.maximum(shared.sum(1), 1), np.nan)
        band = pd.read_csv(OUT / "NLD-maps.csv").set_index("name").band["apr_sep_fits14_pct"]
        for j, (c, name) in enumerate(countries.items()):
            a = f.add_axes([0.055 + 0.47 * j, 0.27, 0.42, 0.44])
            with rasterio.open(CACHE / f"{c}-windows.tif") as r:
                b = r.bounds
                im = a.imshow(r.read(int(band), masked=True), vmin=0, vmax=100, cmap="YlGnBu", interpolation="nearest",
                              extent=(b.left, b.right, b.bottom, b.top), aspect=1 / np.cos(np.deg2rad((b.top + b.bottom) / 2)))
            q = (SITES.country == c) & np.isfinite(obs)
            a.scatter(SITES.lon[q], SITES.lat[q], c=obs[q], vmin=0, vmax=100, cmap="YlGnBu", s=36, edgecolor="#222", lw=0.8)
            a.set_title(name, weight="bold")
            a.axis("off")
        f.colorbar(im, cax=f.add_axes([0.29, 0.21, 0.42, 0.017]), orientation="horizontal").set_label("Years (%)")
        finish(pdf, f, "The circles stand out because stations record these windows more often than the surrounding map.\nIn Switzerland the observed frequency is 43% against 9% in CHELSA. Use the maps to describe the\nproduct, and avoid reading them as the chance of a real two-week window.")

        f = page(4, "Do products pair the right conditions?", "Share of observed warm, dry summers that each product finds in the right year (warmest and driest third).")
        for a, (c, name) in zip(two(f, left=0.14), countries.items()):
            ps = ["CHELSA", "ERA5", "Land", "AgERA5", "EOBS"]
            d = [100 * value(c, "jja_warm_dry_third", p, "detection") for p in ps]
            ch = [100 * value(c, "jja_warm_dry_third", p, "chance_detection") for p in ps]
            bars(a, ["CHELSA", "ERA5", "ERA5-Land", "AgERA5", "E-OBS"], d, [teal, clay, clay, clay, violet], 110)
            for i, v in enumerate(ch):
                a.plot([v, v], [i - 0.31, i + 0.31], color="white", lw=2.5)
            a.set_title(name, weight="bold")
            a.set_xlabel("Detected (%)")
        finish(pdf, f, "White lines mark the detection expected by chance. Pairing holds well at seasonal scale. For daily hot\nand dry conditions the products also link the two at least as strongly as stations. Their errors come\nfrom too few hot days and too few long dry spells, rather than from putting them in the wrong years.")

        f = page(5, "How do long dry spells end?", "Dry spells of at least 14 days ending in April–September, with rain in the following seven days.")
        o = pd.read_csv(OUT / "drought-own.csv")
        o = o[o.length.isin(["14-20", "21+"])].copy()
        o["heavy"] = o.events * o.heavy_pct
        g = o.groupby(["country", "product"])[["events", "heavy"]].sum()
        g["pct"] = g.heavy / g.events
        for i, (c, name) in enumerate(countries.items()):
            q = g.loc[c].loc[["Station", "CHELSA", "ERA5", "EOBS"]]
            for j, (col, label) in enumerate([("events", "Number of spells"), ("pct", "Followed by a day ≥20 mm (%)")]):
                a = f.add_axes([0.16 + 0.42 * j, 0.5 - 0.27 * i, 0.32, 0.19])
                a.barh(range(4), q[col], 0.65, color=list(COLOURS.values()))
                for y, v in enumerate(q[col]):
                    a.text(v + q[col].max() * 0.02, y, f"{v:,.0f}" + ("%" if j else ""), va="center", size=9)
                a.set_yticks(range(4), ["Stations", "CHELSA", "ERA5", "E-OBS"] if not j else [""] * 4)
                a.invert_yaxis()
                a.set_xticks([])
                a.spines["bottom"].set_visible(False)
                a.set_xlim(0, q[col].max() * 1.18)
                a.set_title((name + " · " if not j else "") + label, loc="left", size=10, weight="bold")
        finish(pdf, f, "Counts pool station records, so sites with more spells weigh more. On the observed dates CHELSA gives\nnearly the right seven-day total after Swiss spells of 14–20 days (30.8 mm against 31.1), but it contains\n181 of 424 observed heavy-rain endings. The amount is right, the intensity is not.")

        f = page(6, "Does moving the window with spring help?", "Years with an uninterrupted run, in 92 days from 1 March or from the day after 250 degree-days.")
        t = pd.read_csv(OUT / "fixed-moving.csv")
        for a, (c, name) in zip(two(f), countries.items()):
            for p, col in [("Station", ink), ("CHELSA", teal)]:
                q = t[(t.country == c) & (t["product"] == p)]
                a.plot(q.days, 100 * q.fixed, "--o", color=col, mfc="white", label=f"{p}, fixed")
                a.plot(q.days, 100 * q.moving, "-o", color=col, label=f"{p}, moving")
            a.set_xticks([7, 14, 21])
            a.set_ylim(0, 103)
            a.set_xlabel("Required run (days)")
            a.set_ylabel("Years (%)")
            a.grid(axis="y", alpha=0.2)
            a.set_title(name, weight="bold")
        f.legend(*a.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.5, 0.165), ncol=4, frameon=False)
        finish(pdf, f, "Both windows use the same station-years. For 14 days, moving adds 12 points at Dutch stations (95%\ninterval −1 to 26) and 4 in CHELSA. At 48 Swiss sites it adds 1 point observed, while CHELSA loses 6.\nWhich window looks better can therefore depend on the product, although most intervals include zero.")


if __name__ == "__main__":
    main()
