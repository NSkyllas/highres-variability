"""Iteration 2, layer 3: daily weather beneath the core (docs/weather-protocol.md).

Distributions of daily minimum and maximum temperature (as departures from each series' own
seasonal cycle) and of rain (frequency and wet-day amount), the order of days, and links between
core errors and distribution errors. Writes results/iteration-2/weather-*.csv.

Run from the repository root: python -m src.highres_variability.weather
"""
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from . import core
from .sixteen import ALL, draws, stations, values
from .ten import DATES

OUT = core.OUT
SOURCES = core.SOURCES[: core.DAILY - 2]  # height-corrected reanalyses differ only by a constant
PCT = [1, 5, 50, 95, 99]
MONTH = np.asarray(DATES.month)
SEASONS = {"all": np.ones(len(DATES), bool), "winter": np.isin(MONTH, (12, 1, 2)), "summer": np.isin(MONTH, (6, 7, 8))}
LINKS = {  # core metric: (variable, season, statistic) of the matched distribution measure
    "cold": ("tasmin", "winter", "p1"),
    "hot": ("tasmax", "summer", "p99"),
    "frost": ("tasmin", "winter", "p5"),
    "hot_limit": ("tasmax", "summer", "p95"),
    "rx1": ("pr", "wet", "p99"),
    "heavy_limit": ("pr", "wet", "p95"),
    "dry": ("pr", "order", "wet_after_wet"),
}


def harmonics(n=3):
    t = 2 * np.pi * np.asarray(DATES.day_of_year) / 365.25
    return np.column_stack([np.ones(len(t))] + [f(k * t) for k in range(1, n + 1) for f in (np.cos, np.sin)])


def departures(v):
    """Departures of series x day from each series' own smoothed seasonal cycle."""
    h = harmonics()
    out = np.full(v.shape, np.nan)
    for i, q in enumerate(v):
        ok = np.isfinite(q)
        if ok.sum() < 365 * 20:
            continue
        b, *_ = np.linalg.lstsq(h[ok], q[ok], rcond=None)
        out[i] = q - h @ b
    return out


def lag_one(d):
    a, b = d[:, :-1], d[:, 1:]
    ok = np.isfinite(a) & np.isfinite(b)
    with np.errstate(invalid="ignore", divide="ignore"):
        a, b = np.where(ok, a, np.nan), np.where(ok, b, np.nan)
        a, b = a - np.nanmean(a, 1, keepdims=True), b - np.nanmean(b, 1, keepdims=True)
        return np.nansum(a * b, 1) / np.sqrt(np.nansum(a * a, 1) * np.nansum(b * b, 1))


def measures(xt, x):
    """Per site x source: temperature-departure percentiles, rain measures and order."""
    n, k = x.shape[:2]
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for i, var in ((1, "tasmin"), (2, "tasmax")):
            d = departures(xt[:, :k, i].reshape(n * k, -1).astype(float))
            out[f"{var}_sd"] = np.nanstd(d, 1).reshape(n, k)
            for season, sel in SEASONS.items():
                p = np.nanpercentile(d[:, sel], PCT, axis=1)
                for q, v in zip(PCT, p):
                    out[f"{var}_{season}_p{q}"] = v.reshape(n, k)
            out[f"{var}_lag1"] = lag_one(d).reshape(n, k)
            out[f"{var}_winter_spread"] = out[f"{var}_winter_p95"] - out[f"{var}_winter_p5"]
        pr = x[:, :k, 3].reshape(n * k, -1).astype(float)
        valid = np.isfinite(pr)
        wet = pr >= 1
        out["wet_share"] = (wet.sum(1) / valid.sum(1)).reshape(n, k)
        amount = np.where(wet, pr, np.nan)
        for q, v in zip([50, 95, 99], np.nanpercentile(amount, [50, 95, 99], axis=1)):
            out[f"pr_wet_p{q}"] = v.reshape(n, k)
        out["wet_mean"] = np.nanmean(amount, 1).reshape(n, k)
        both = valid[:, :-1] & valid[:, 1:]
        out["wet_after_wet"] = ((wet[:, :-1] & wet[:, 1:] & both).sum(1) / (wet[:, :-1] & both).sum(1)).reshape(n, k)
    late = values(xt[:, :k])["late_frost"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        out["late_frost"] = np.nanmean(late, -1)
    return out


def weighted_median(e, w):
    order = np.argsort(e)
    c = np.cumsum(w[:, order], 1)
    return e[order][(c >= c[:, -1:] / 2).argmax(1)]


def score(c, s, m):
    g = s[s.country == c].reset_index(drop=True)
    block = g.block.to_numpy()
    rows = []
    for name, v in m.items():
        st = v[:, 0]
        kind = "ratio" if name in ("wet_share", "wet_mean") or name.startswith("pr_wet") else "difference"
        for j, p in enumerate(SOURCES[1:], 1):
            e = v[:, j] / st if kind == "ratio" else v[:, j] - st
            ok = np.isfinite(e)
            row = dict(region=c, measure=name, source=p, kind=kind, stations=ok.sum(), observed=np.nanmedian(st[ok]) if ok.any() else np.nan)
            if ok.sum() < 20 or len(np.unique(block[ok])) < 8:
                rows.append(row | dict(median=np.nan))
                continue
            boot = weighted_median(e[ok], draws(block[ok]))
            row |= dict(median=np.median(e[ok]), low=np.quantile(boot, 0.025), high=np.quantile(boot, 0.975), share_above=(e[ok] > (1 if kind == "ratio" else 0)).mean())
            if name.startswith(("tasmin_", "tasmax_")) and not name.endswith(("_sd", "_lag1")):
                sd = m[name.split("_")[0] + "_sd"][:, 0]
                row["median_scaled"] = np.median((e / sd)[ok])
            rows.append(row)
    return rows


def links(c, m):
    """Spearman correlation across stations between core errors and matched distribution errors."""
    with np.load(core.KEEP / f"core-{c}.npz") as f:
        z = {k: f[k] for k in f.files}
    rows = []
    for metric, (var, season, stat) in LINKS.items():
        if metric.endswith("_limit"):
            core_v = z[metric]
        else:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                core_v = np.nanmean(z[f"yearly_{metric}"], -1)
        dist = m["wet_after_wet"] if stat == "wet_after_wet" else m[f"pr_wet_{stat}"] if var == "pr" else m[f"{var}_{season}_{stat}"]
        for j, p in enumerate(SOURCES[1:], 1):
            ce = core_v[:, core.SOURCES.index(p)] - core_v[:, 0]
            de = dist[:, j] - dist[:, 0]
            ok = np.isfinite(ce) & np.isfinite(de)
            r = spearmanr(ce[ok], de[ok]).statistic if ok.sum() >= 20 else np.nan
            rows.append(dict(region=c, metric=metric, matched=f"{var} {season} {stat}", source=p, stations=ok.sum(), spearman=r))
    # total rain split exactly into frequency and wet-day amount (log ratios)
    for j, p in enumerate(SOURCES[1:], 1):
        f = np.log(m["wet_share"][:, j] / m["wet_share"][:, 0])
        a = np.log(m["wet_mean"][:, j] / m["wet_mean"][:, 0])
        ok = np.isfinite(f) & np.isfinite(a)
        rows.append(dict(region=c, metric="rain", matched="frequency x wet-day amount", source=p, stations=ok.sum(),
                         log_frequency=np.median(f[ok]), log_amount=np.median(a[ok]), opposite_share=(np.sign(f[ok]) != np.sign(a[ok])).mean()))
    return rows


def predictions(t, lk):
    def med(c, name, p):
        q = t[(t.region == c) & (t.measure == name) & (t.source == p)]
        return q["median"].iloc[0] if len(q) else np.nan

    def link(c, metric, p="CHELSA", col="spearman"):
        q = lk[(lk.region == c) & (lk.metric == metric) & (lk.source == p)]
        return q[col].iloc[0] if len(q) else np.nan

    out = []

    def add(k, text, holds, detail):
        out.append(dict(prediction=k, text=text, holds=holds, detail=detail))

    w1 = {(c, p): (med(c, "wet_share", p), med(c, "pr_wet_p50", p)) for c in ALL for p in ("ERA5", "CHELSA")}
    add("W1", "Products rain too often and too little on a wet day", all(f > 1 and a < 1 for f, a in w1.values()),
        "; ".join(f"{c} {p} frequency {f:.2f} amount {a:.2f}" for (c, p), (f, a) in w1.items()))
    w2 = {c: link(c, "rain", col="opposite_share") for c in ALL}
    add("W2", "CHELSA's frequency and amount errors offset each other", all(v >= 0.75 for v in w2.values()), "; ".join(f"{c} {v:.2f}" for c, v in w2.items()))
    w3 = {c: med(c, "tasmin_winter_spread", "CHELSA") for c in ALL}
    w3r = {}
    for c in ALL:
        with np.load(core.KEEP / f"weather-{c}.npz") as f:
            sp = f["tasmin_winter_spread"]
        w3r[c] = np.nanmedian(sp[:, SOURCES.index("CHELSA")] / sp[:, 0])
    add("W3", "Winter minimum temperatures too narrow, most in Switzerland", all(v < 0 for v in w3.values()) and min(w3r, key=w3r.get) == "CHE",
        "; ".join(f"{c} {w3[c]:+.2f} °C, ratio {w3r[c]:.2f}" for c in ALL) + " (CHELSA minus station spread P95-P5, median station)")
    w4 = {c: med(c, "tasmin_lag1", "CHELSA") for c in ALL}
    add("W4", "Temperature more persistent in products", all(v >= 0.02 for v in w4.values()), "; ".join(f"{c} {v:+.3f}" for c, v in w4.items()))
    w5 = {(c, p): med(c, "wet_after_wet", p) for c in ALL for p in ("ERA5", "CHELSA")}
    add("W5", "Wet days follow each other too often", all(v > 0 for v in w5.values()), "; ".join(f"{c} {p} {v:+.3f}" for (c, p), v in w5.items()))
    w6 = {(c, m): link(c, m) for c in ALL for m in ("cold", "hot", "rx1")}
    holds = all(sum(w6[c, m] >= 0.7 for c in ALL) >= 3 for m in ("cold", "hot", "rx1"))
    add("W6", "The tails explain the extremes (CHELSA)", holds, "; ".join(f"{c} {m} {v:.2f}" for (c, m), v in w6.items()))
    w7 = {c: link(c, "dry") for c in ALL}
    add("W7", "Wet-day persistence explains the longest dry spell (CHELSA)", sum(v <= -0.7 for v in w7.values()) >= 3, "; ".join(f"{c} {v:.2f}" for c, v in w7.items()))
    return out


def main():
    s = stations()
    rows, lk = [], []
    for c in ALL:
        x, xt = core.daily(c, s), core.daily(c, s, core.faulty(c))
        m = measures(xt, x)
        np.savez_compressed(core.KEEP / f"weather-{c}.npz", sources=SOURCES, **m)
        rows += score(c, s, m)
        lk += links(c, m)
        print(c, "done", flush=True)
    t, lk = pd.DataFrame(rows), pd.DataFrame(lk)
    t.to_csv(f"{OUT}/weather-scores.csv", index=False, float_format="%.5g")
    lk.to_csv(f"{OUT}/weather-links.csv", index=False, float_format="%.4g")
    p = pd.DataFrame(predictions(t, lk))
    p.to_csv(f"{OUT}/weather-predictions.csv", index=False)
    print(p[["prediction", "holds"]].to_string(index=False))


if __name__ == "__main__":
    main()
