"""Illustrate what averages hide and which products recover it. Write the map guidance."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np
import pandas as pd

from .fifteen import MEASURES, OUT, save
from .twelve_report import clay, countries, finish, ink, teal

grey = "#9fb0b8"
ORDER = list(MEASURES)
TEXT = {k: v[0] for k, v in MEASURES.items()}
MAPS = {
    "temp_sd": "annual_temp_sd", "rain_sd": "annual_rain_sd", "daily_change": "annual_daily_change_mean",
    "frost_days": "annual_frost_mean", "warm_days": "annual_summer_mean", "wettest_day": "annual_rx1_mean",
    "dry_spell": "annual_dry_mean", "dry_persistence": "dry_pct14_given7", "frost_spell": "annual_frost_run_mean",
    "late_frost": "gdd250_frost30_pct", "hot_dry": "hot25_dry7_days", "window14": "apr_sep_fits14_pct",
}
ADVICE = {
    "real and recovered": "Supported across the country. Promising but not confirmed within 50 km",
    "real, recovery uncertain": "Check against stations before comparing similar places",
    "real but missed": "Do not use for comparing places with similar averages",
    "mostly noise": "Describes 1990-2019 weather. Do not read small contrasts as lasting",
    "too little data": "Local contrasts untested",
}


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def page(n, title, deck):
    f = plt.figure(figsize=(10, 7.4))
    f.text(0.065, 0.935, "HIGHRES VARIABILITY    /    15    •    WHAT AVERAGES HIDE", color=teal, weight="bold")
    f.text(0.935, 0.935, f"1990–2019    /    {n:02d}", color=teal, weight="bold", ha="right")
    f.text(0.065, 0.85, title, size=21, weight="bold")
    f.text(0.065, 0.785, deck, size=11)
    return f


def guidance(s):
    q = s[s["product"] == "CHELSA"]
    save("map-guidance", [dict(country=r.country, map=MAPS[r.measure], measure=TEXT[r.measure], pairs=r.pairs, rank=r["rank"],
                               sign=r.sign, label=r.label, advice=ADVICE[r.label]) for _, r in q.iterrows()])


def main():
    s, real, a = read("scores"), read("real"), read("averages")
    guidance(s)
    d = pd.read_csv(OUT / "pair-differences.csv", dtype={"a": str, "b": str})
    # A label of real depends on observations only, so any product gives the same set.
    lasting = {c: [m for m in ORDER if s[(s.country == c) & (s.measure == m)].label.str.startswith("real").all()] for c in countries}
    y = np.arange(len(ORDER))

    with PdfPages("reports/highres_report_session15_v1_2026-12-22.pdf") as pdf:
        f = page(1, "Same averages, different conditions", "De Kooy on the coast and Gilze-Rijen inland, 152 km apart. Annual temperature differs by 0.1 °C and rainfall by 2.5%.")
        q = d[(d.a == "235") & (d.b == "350")].set_index("measure")
        st = read("stations").astype({"station": str}).set_index(["station", "measure"])
        for i, (m, unit) in enumerate([("frost_days", "Frost days per year"), ("warm_days", "Days ≥25 °C per year"), ("hot_dry", "Hot, dry days, April–September")]):
            ax = f.add_axes([0.075 + 0.305 * i, 0.27, 0.25, 0.4])
            for k, (site, label) in enumerate([("235", "De Kooy"), ("350", "Gilze-Rijen")]):
                v = st.loc[(site, m)]
                for h, (col, colour) in enumerate([("observed", ink), ("CHELSA", teal)]):
                    x = k + 0.36 * h
                    ax.bar(x, v[col], 0.33, color=colour, label={"observed": "Stations", "CHELSA": "CHELSA"}[col] if not k else None)
                    ax.text(x, v[col] + 0.8, f"{v[col]:.0f}", ha="center")
            ax.set_xticks([0.18, 1.18], ["De Kooy", "Gilze-Rijen"])
            ax.set_yticks([])
            ax.spines["left"].set_visible(False)
            ax.set_ylim(0, 72)
            ax.set_title(unit, loc="left", size=10, weight="bold")
        f.legend(*ax.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.5, 0.185), ncol=2, frameon=False)
        finish(pdf, f, f"This is one of the strongest of 88 Dutch pairs. The typical (median) pair differs by {real[(real.country=='NLD')&(real.measure=='frost_days')]['median'].iloc[0]:.1f} frost days and {real[(real.country=='NLD')&(real.measure=='warm_days')]['median'].iloc[0]:.1f} warm days.\nCHELSA finds the direction of all three differences, although its counts are too low.\nThe next pages test whether that holds in general.")

        f = page(2, "Which differences last?", "Agreement between pair differences in odd and in even years. 1 means the same difference returns.")
        for i, (c, name) in enumerate(countries.items()):
            ax = f.add_axes([0.27 + 0.34 * i, 0.2, 0.3, 0.52])
            r = real[real.country == c].set_index("measure").loc[ORDER]
            col = [ink if m in lasting[c] else grey for m in ORDER]
            ax.hlines(y, r.half_low, r.half_high, color=col, lw=2)
            ax.scatter(r.half_r, y, s=58, color=col, zorder=3)
            ax.axvline(0, color=ink, lw=0.8)
            ax.set_yticks(y, [TEXT[m] for m in ORDER] if not i else [""] * len(y))
            ax.invert_yaxis()
            ax.set_xlim(-0.6, 1.05)
            ax.grid(axis="x", alpha=0.2)
            ax.set_title(f"{name} · {int(r.pairs.max())} pairs", weight="bold", size=11)
            ax.set_xlabel("Correlation, odd against even years")
        finish(pdf, f, f"Dark points pass the test: {len(lasting['NLD'])} measures in the Netherlands and {len(lasting['CHE'])} in Switzerland. Lines are 95% intervals.\nWe could not show that differences in Dutch rainfall SD, wettest day, dry spells or 14-day windows last.\nA lasting difference can also come from a station's instruments or surroundings.")

        f = page(3, "How much do averages leave unexplained?", "Share of lasting differences among all stations that mean temperature and rainfall cannot predict at left-out sites.")
        for i, (c, name) in enumerate(countries.items()):
            ax = f.add_axes([0.24 + 0.47 * i, 0.2, 0.2, 0.52])
            r = a[(a.country == c) & (a.model == ("linear" if c == "NLD" else "squared"))].set_index("measure").lasting_unexplained
            v = 100 * r.reindex(lasting[c]).clip(0, 1)
            v = v[r.reindex(lasting[c]).notna() & ~v.index.isin(["temp_sd"])].sort_values()
            ax.barh(range(len(v)), v, 0.62, color=ink)
            for k, t in enumerate(v):
                ax.text(t + 2, k, f"{t:.0f}%", va="center")
            ax.set_yticks(range(len(v)), [TEXT[m] for m in v.index])
            ax.set_xlim(0, 118)
            ax.set_xticks([])
            ax.spines["bottom"].set_visible(False)
            ax.set_title(name, weight="bold", loc="left")
        finish(pdf, f, "Dutch sites span about 1.3 °C, so averages separate them poorly. Swiss sites span more than 2,000 m, and there\naverages explain most of the frost and heat. They do not explain dry spells, and leave half of day-to-day change.\nSwiss temperature SD is left out because averages do not predict it at all.")

        f = page(4, "Does CHELSA find the difference?", "Each point is one pair with similar averages. Titles give the share of pairs with the right direction.")
        for i, (c, name) in enumerate(countries.items()):
            for k, m in enumerate(["warm_days", "hot_dry", "frost_days"]):
                ax = f.add_axes([0.12 + 0.295 * k, 0.505 - 0.3 * i, 0.225, 0.215])
                q = d[(d.country == c) & (d.measure == m)]
                flip = np.where(q.Station < 0, -1, 1)
                lim = 1.08 * max(q.Station.abs().max(), q.CHELSA.abs().max())
                ax.plot([0, lim], [0, lim], color=clay, lw=1.5)
                ax.axhline(0, color=ink, lw=0.7)
                ax.scatter(q.Station * flip, q.CHELSA * flip, s=17, color=teal, alpha=0.65, lw=0)
                ax.set_xlim(0, lim)
                ax.set_ylim(-lim, lim)
                r = s[(s.country == c) & (s.measure == m) & (s["product"] == "CHELSA")].iloc[0]
                ax.set_title(f"{TEXT[m]} · {100 * r.sign:.0f}%", size=9.5, loc="left", weight="bold")
                if not k:
                    ax.set_ylabel(f"{name}\nCHELSA (days)")
                if i:
                    ax.set_xlabel("Observed difference (days)")
        finish(pdf, f, "Observed differences are turned positive. CHELSA matches them on the orange line and has the wrong direction\nbelow zero. It recovers Dutch warm days and hot, dry days. Swiss frost contrasts are close to guessing.")

        f = page(5, "Do products beat the averages?", "Error in the pair difference, relative to predicting it from observed mean temperature and rainfall (100%).")
        for i, (c, name) in enumerate(countries.items()):
            ax = f.add_axes([0.27 + 0.34 * i, 0.235, 0.3, 0.485])
            ms = [m for m in ORDER if m in set(lasting["NLD"]) | set(lasting["CHE"])]
            for m_i, m in enumerate(ms):
                if m not in lasting[c]:
                    continue
                for k, (p, colour, mark) in enumerate([("CHELSA", teal, "o"), ("ERA5", clay, "s")]):
                    r = s[(s.country == c) & (s.measure == m) & (s["product"] == p)].iloc[0]
                    lo, hi = [100 * np.sqrt(1 - r[f"skill_averages_{b}"]) for b in ("high", "low")]
                    ax.plot([lo, hi], [m_i + 0.24 * k - 0.12] * 2, color=colour, lw=2)
                    ax.scatter(100 * r.error / r.averages_error, m_i + 0.24 * k - 0.12, color=colour, marker=mark, s=46, zorder=3, label=p if m == lasting[c][0] else None)
            ax.axvline(100, color=ink, lw=1)
            ax.set_xscale("log")
            ax.set_xlim(14, 1700)
            ax.set_xticks([25, 50, 100, 200, 400, 800], ["25", "50", "100", "200", "400", "800"])
            ax.minorticks_off()
            ax.set_ylim(len(ms) - 0.5, -0.5)
            ax.set_yticks(range(len(ms)), [TEXT[m] for m in ms] if not i else [""] * len(ms))
            ax.grid(axis="x", alpha=0.2)
            ax.set_xlabel("Error relative to averages (%, log scale)")
            ax.set_title(name, weight="bold")
        f.legend(*ax.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.6, 0.15), ncol=2, frameon=False)
        finish(pdf, f, "Left of the line, a product adds information. Blank rows had no lasting difference. In the Netherlands coarse ERA5\ndoes as well as CHELSA. In Switzerland CHELSA has much smaller errors than ERA5 for frost and warm days,\nyet neither convincingly beats the averages. Intervals are 95% and unadjusted.")

        f = page(6, "Which CHELSA maps can compare similar places?", "Verdicts under rules fixed before scoring, for places with nearly equal temperature and rainfall.")
        ax = f.add_axes([0.065, 0.17, 0.87, 0.56])
        ax.axis("off")
        ax.set_xlim(0, 1)
        ax.set_ylim(len(ORDER) + 0.2, -1.1)
        looks = {"real and recovered": ("●", teal, "Recovered"), "real, recovery uncertain": ("◐", ink, "Real, recovery uncertain"),
                 "real but missed": ("✕", clay, "Real but missed"), "mostly noise": ("–", "#6d808a", "Mostly noise"), "too little data": ("?", "#6d808a", "Too little data")}
        for x, t in [(0.33, "Netherlands"), (0.67, "Switzerland")]:
            ax.text(x, -0.75, t, weight="bold", size=11)
        for k, m in enumerate(ORDER):
            ax.axhline(k - 0.5, color="#dbe4e8", lw=0.8)
            ax.text(0, k, TEXT[m], va="center", size=10.5)
            for x, c in [(0.33, "NLD"), (0.67, "CHE")]:
                mark, colour, words = looks[s[(s.country == c) & (s.measure == m) & (s["product"] == "CHELSA")].label.iloc[0]]
                ax.text(x, k, mark, va="center", color=colour, size=13, weight="bold", family="DejaVu Sans")
                ax.text(x + 0.03, k, words, va="center", size=10.5)
        finish(pdf, f, "This concerns contrasts between similar places. Swiss maps can still show the large change from valley to summit.\n“Uncertain” means the evidence did not settle it. Several Swiss cases are hardly better than assuming no difference.")

        f = page(7, "Extension: same averages in two countries", "17 pairs of one Dutch and one Swiss station (Basel, Chur or Payerne) that pass the same matching rule.")
        t = read("cross-country-seasons").query('variable=="temp" and product=="Station"')
        ax = f.add_axes([0.09, 0.3, 0.3, 0.38])
        for col, colour, name in [("dutch", clay, "Dutch"), ("swiss", ink, "Swiss")]:
            ax.plot(range(4), t[col], "-o", color=colour, lw=2, label=name)
        ax.legend(frameon=False, loc="upper left")
        ax.set_xticks(range(4), ["Winter", "Spring", "Summer", "Autumn"])
        ax.set_ylim(0, 21)
        ax.set_ylabel("Mean temperature (°C)")
        ax.set_title("Equal years, different seasons", loc="left", size=10, weight="bold")
        q = read("cross-country-split").query('rule=="main"')
        ax = f.add_axes([0.58, 0.3, 0.35, 0.38])
        ms = ["warm_days", "hot_dry", "frost_days", "frost_spell"]
        for k, (p, colour, name) in enumerate([("Station", ink, "Stations"), ("CHELSA", teal, "CHELSA")]):
            v = q[q["product"] == p].set_index("measure")["mean"].loc[ms]
            ax.barh(np.arange(4) + 0.37 * k, v, 0.33, color=colour, label=name)
            for j, w in enumerate(v):
                ax.text(max(w, 0) + 0.8, j + 0.37 * k, f"{0.0 if abs(w) < 0.5 else w:+.0f}".replace("+0", "0"), va="center")
        ax.set_yticks(np.arange(4) + 0.18, [TEXT[m] for m in ms])
        ax.invert_yaxis()
        ax.set_xticks([])
        ax.spines["bottom"].set_visible(False)
        ax.set_xlim(-1, 58)
        ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.45, 0), ncol=2)
        ax.set_title("Swiss minus Dutch (days per year)", loc="left", size=10, weight="bold")
        finish(pdf, f, "CHELSA finds the extra Swiss warm days, but none of the extra hot, dry days. It doubles the frost contrast.\nOnly three Swiss stations qualify, so this illustrates the idea and cannot settle it. Instruments,\nsiting and observation times may also differ between the two national networks.")


if __name__ == "__main__":
    main()
