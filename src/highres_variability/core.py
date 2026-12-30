"""Iteration 2, layer 1: the core set at stations (docs/core-protocol.md, docs/core-set.md).

Seven annual metrics (six core measures and frost days, which layer 3 reports) and two local limits,
summaries across years, scored against stations for every product. Writes results/iteration-2/core-*.csv
and keeps the per-station values in the data cache for layer 3 and the figures.
Predictions are no longer scored for this layer (feedback point 1); core-predictions.csv is the
record of version 1.

Run from the repository root: python -m src.highres_variability.core
"""
import warnings

import numpy as np
import pandas as pd

from . import metrics
from .download import ROOT
from .reanalysis_archive import OUT as REANALYSIS
from .seventeen import gaps
from .seventeen_archive import CACHE as S17
from .sixteen import ALL, FAULT, YEAR, complete_years, draws, raw, stations
from .ten import DATES

OUT = "results/iteration-2"
KEEP = ROOT / "iteration2"
SOURCES = ["Station", "CHELSA", "ERA5", "Land", "AgERA5", "EOBS",
           "MERRA-2", "JRA-3Q", "MERRA-2 height", "JRA-3Q height", "TerraClimate", "WorldClim"]
DAILY = len(SOURCES) - 2
METRICS = {  # name: (input index, metrics.annual variable, key, temperature?)
    "temp": (0, "tas", "temp", True),
    "rain": (3, "pr", "rain", False),
    "hot": (2, "tasmax", "hot", True),
    "cold": (1, "tasmin", "cold", True),
    "rx1": (3, "pr", "rx1", False),
    "frost": (1, "tasmin", "frost", True),
    "dry": (3, "pr", "dry", False),
}
LIMITS = {"hot_limit": ("hot", True), "heavy_limit": ("rx1", False)}  # limit: (related annual metric, temperature?)
# Each limit's error is scaled by its own year-to-year SD at the station (decision of 30 December 2026).
# Both limits: a percentile of all days, April-September (feedback point 4, interaction I1).
LIMIT_RULES = {"": (95, "summer"), "_p90": (90, "summer"), "_p99": (99, "summer"), "_year": (95, "year")}
RATE = 0.0065
SUMMER = np.isin(DATES.month, range(4, 10))


def daily(c, s, omit=()):
    """Site x source x (midpoint, tasmin, tasmax, pr) x day for the ten daily sources."""
    x, _ = complete_years(raw(c, s), omit)
    k = (s.country == c).to_numpy()
    usable = np.isfinite(x[:, 0, 1])
    extra = {}
    for name, file in (("MERRA-2", "MERRA2"), ("JRA-3Q", "JRA3Q")):
        q = np.stack([np.load(REANALYSIS / f"{file}-{v}.npy", mmap_mode="r")[:, k].T for v in ("tasmin", "tasmin", "tasmax", "pr")], 1)
        q = np.where(usable[:, None], q, np.nan).astype("f4")
        gap = np.load(REANALYSIS / f"{file}-height.npy")[k] - s.height.to_numpy()[k]
        h = q.copy()
        h[:, 1:3] += (RATE * gap)[:, None, None]
        extra[name], extra[f"{name} height"] = q, h
    x = np.concatenate([x, np.stack([extra[n] for n in SOURCES[6:DAILY]], 1)], 1)
    x[:, :, 0] = (x[:, :, 1] + x[:, :, 2]) / 2
    return x


def yearly(x):
    """Metric -> site x source x year, from daily site x source x input x day."""
    n, k = x.shape[:2]
    out = {m: np.full((n, k, 30), np.nan) for m in METRICS}
    for y in range(30):
        d = x[..., YEAR == y]
        for m, (i, var, key, _) in METRICS.items():
            out[m][:, :, y] = metrics.annual(d[:, :, i].reshape(n * k, -1).T, var)[key].reshape(n, k)
    return out


def limits(x):
    """Local limits, site x source: a percentile of daily maximum and of daily precipitation on all days.

    The main rule is the 95th percentile within April-September; the variants (90th, 99th, whole year)
    are the sensitivity tests. A precipitation limit below 1 mm (fewer than 5% wet days) is missing.
    """
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for tag, (q, season) in LIMIT_RULES.items():
            sel = SUMMER if season == "summer" else slice(None)
            out[f"hot_limit{tag}"] = np.nanpercentile(x[:, :, 2][..., sel], q, axis=-1)
            heavy = np.nanpercentile(x[:, :, 3][..., sel], q, axis=-1)
            out[f"heavy_limit{tag}"] = np.where(heavy >= 1, heavy, np.nan)
    return out


def limit_sd(x, xt, minimum=20):
    """Year-to-year SD at the station (source 0) of each limit computed within each year (its own scale)."""
    out = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for tag, (q, season) in LIMIT_RULES.items():
            for name, data, i in (("hot_limit", xt, 2), ("heavy_limit", x, 3)):
                per_year = np.full((len(x), 30), np.nan)
                for y in range(30):
                    sel = (YEAR == y) & (SUMMER if season == "summer" else True)
                    v = data[:, 0, i][:, sel]
                    full = np.isfinite(v).all(-1)
                    per_year[:, y] = np.where(full, np.nanpercentile(v, q, axis=-1), np.nan)
                sd = np.nanstd(per_year, -1, ddof=1)
                out[name + tag] = np.where(np.isfinite(per_year).sum(-1) >= minimum, sd, np.nan)
    return out


def monthly_products(c, s, years):
    """Yearly mean temperature and rain from TerraClimate and WorldClim, site x 2 x 30, on the station's years."""
    k = (s.country == c).to_numpy()
    out = {}
    for m, v in (("temp", ("tmin", "tmax")), ("rain", ("prec",))):
        q = [np.mean([np.load(S17 / f"{p}-{w}.npy")[:, k].T for w in v], 0).reshape(-1, 30, 12) for p in SOURCES[DAILY:]]
        q = np.stack(q, 1)
        q = q.mean(-1) if m == "temp" else q.sum(-1)
        out[m] = np.where(years[m][:, None], q, np.nan)
    return out


def summaries(v, minimum=20, half=5):
    """Mean, SD, CV, trend per decade, detrended SD and half-period change over the last axis (30 years)."""
    ok = np.isfinite(v)
    n = ok.sum(-1)
    t = np.where(ok, np.arange(30), np.nan)
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        mean = np.nanmean(v, -1)
        sd = np.nanstd(v, -1, ddof=1)
        dt = t - np.nanmean(t, -1, keepdims=True)
        slope = np.nansum(dt * (v - mean[..., None]), -1) / np.nansum(dt**2, -1)
        resid = v - mean[..., None] - dt * slope[..., None]
        rsd = np.sqrt(np.nansum(resid**2, -1) / (n - 2))
        early, late = np.nanmean(v[..., :15], -1), np.nanmean(v[..., 15:], -1)
        shift = (late - early) / sd
        cv = 100 * sd / mean
    enough = (n >= minimum) & (ok[..., :15].sum(-1) >= half) & (ok[..., 15:].sum(-1) >= half)
    out = dict(mean=mean, sd=sd, cv=cv, trend=10 * slope, detrended_sd=rsd, shift=shift, years=n.astype(float))
    return {k: np.where(enough, q, np.nan) for k, q in out.items()}


def faulty(c):
    """Years left out of temperature: published CHELSA faults (Session 2: early 2007 everywhere;
    Synthesis A: the height adjustment in 2002 and 2016, in the mountains)."""
    return (12, 17, FAULT) if c == "CHE" else (17,)


def region(c, s):
    """Per-site yearly values, summaries and limits for one region."""
    x = daily(c, s)
    z, lim = yearly(x), limits(x)
    xt = daily(c, s, faulty(c))
    zt, limt = yearly(xt), limits(xt)
    for m, (_, _, _, temp) in METRICS.items():
        if temp:
            z[m] = zt[m]
    for k in lim:
        if k.startswith("hot_limit"):
            lim[k] = limt[k]
    years = {m: np.isfinite(z[m][:, 0]) for m in ("temp", "rain")}
    more = monthly_products(c, s, years)
    for m in METRICS:
        add = more.get(m, np.full((len(x), 2, 30), np.nan))
        z[m] = np.concatenate([z[m], add], 1)
    for m in lim:
        lim[m] = np.concatenate([lim[m], np.full((len(x), 2), np.nan)], 1)
    return z, lim, limit_sd(x, xt)


def correlation(a, b, minimum=20):
    """Pearson correlation over the last axis (years), using years present in both."""
    ok = np.isfinite(a) & np.isfinite(b)
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        a, b = np.where(ok, a, np.nan), np.where(ok, b, np.nan)
        a, b = a - np.nanmean(a, -1, keepdims=True), b - np.nanmean(b, -1, keepdims=True)
        r = np.nansum(a * b, -1) / np.sqrt(np.nansum(a * a, -1) * np.nansum(b * b, -1))
    return np.where(ok.sum(-1) >= minimum, r, np.nan)


def weighted_median(e, w):
    """Median of e under each row of weights w (bootstrap draws)."""
    order = np.argsort(e)
    c = np.cumsum(w[:, order], 1)
    return e[order][(c >= c[:, -1:] / 2).argmax(1)]


def median_interval(e, block, ok):
    """Median over stations with a 95% block-bootstrap interval."""
    e, b = e[ok], block[ok]
    if len(e) < 20 or len(np.unique(b)) < 8:
        return dict(stations=len(e), blocks=len(np.unique(b)), median=np.nan, low=np.nan, high=np.nan)
    boot = weighted_median(e, draws(b))
    return dict(stations=len(e), blocks=len(np.unique(b)), median=np.median(e), low=np.quantile(boot, 0.025), high=np.quantile(boot, 0.975))


def labelled(e):
    return "small" if e <= 0.5 else "moderate" if e <= 1 else "large"


def aggregate(e, block, ok):
    """Mean absolute value with a 95% block-bootstrap interval, the signed median and the sample."""
    e, b = e[ok], block[ok]
    if len(e) < 20 or len(np.unique(b)) < 8:
        return dict(stations=len(e), blocks=len(np.unique(b)), mae=np.nan, low=np.nan, high=np.nan, median=np.nan, label="untested")
    w = draws(b)
    boot = (w @ np.abs(e)) / w.sum(1)
    mae = np.abs(e).mean()
    return dict(stations=len(e), blocks=len(np.unique(b)), mae=mae, low=np.quantile(boot, 0.025), high=np.quantile(boot, 0.975),
                median=np.median(e), label=labelled(mae))


def score(c, s, z, lim, lsd):
    g = s[s.country == c].reset_index(drop=True)
    block = g.block.to_numpy()
    rows = []
    sm = {m: summaries(v) for m, v in z.items()}
    for m, q in sm.items():
        st = {k: v[:, 0] for k, v in q.items()}
        alt = np.array([np.nanmean(st["mean"][block != b]) for b in block])
        for j, p in enumerate(SOURCES[1:], 1):
            pr = {k: v[:, j] for k, v in q.items()}
            if not np.isfinite(pr["mean"]).any():
                continue
            ok = np.isfinite(pr["mean"]) & np.isfinite(st["mean"]) & (st["sd"] > 0)
            raw_err = pr["mean"] - st["mean"]
            base = dict(region=c, metric=m, source=p)
            a = aggregate(raw_err / st["sd"], block, ok)
            alt_mae = np.abs(alt - st["mean"])[ok].mean() if ok.any() else np.nan
            # the same error against the spread of station averages across the region (feedback point 8)
            spread = np.std(st["mean"][ok], ddof=1) if ok.sum() > 1 else np.nan
            sp = aggregate(raw_err / spread, block, ok)
            rows.append(base | dict(summary="mean", bias=raw_err[ok].mean(), abs_error=np.abs(raw_err[ok]).mean(),
                                    raw_median=np.median(raw_err[ok]) if ok.any() else np.nan,
                                    skill=1 - np.abs(raw_err[ok]).mean() / alt_mae, observed=st["mean"][ok].mean(), **a,
                                    spread=spread, mae_spread=sp["mae"], low_spread=sp["low"], high_spread=sp["high"]))
            # year-to-year agreement: Pearson correlation of annual values, product with station (feedback point 8)
            r = correlation(z[m][:, j], z[m][:, 0])
            a = median_interval(r, block, ok & np.isfinite(r))
            rows.append(base | dict(summary="correlation", **a))
            ratio = pr["sd"] / st["sd"]
            a = aggregate(ratio, block, ok)
            rows.append(base | dict(summary="sd", stations=a["stations"], blocks=a["blocks"], median=np.median(ratio[ok]) if ok.any() else np.nan,
                                    good_share=((ratio[ok] >= 0.8) & (ratio[ok] <= 1.25)).mean() if ok.any() else np.nan,
                                    observed=st["sd"][ok].mean(), label="untested" if a["label"] == "untested" else
                                    "good" if 0.8 <= np.median(ratio[ok]) <= 1.25 else "off"))
            e = (pr["trend"] - st["trend"]) * 3 / st["sd"]
            a = aggregate(e, block, ok)
            rows.append(base | dict(summary="trend", bias=(pr["trend"] - st["trend"])[ok].mean(), observed=st["trend"][ok].mean(),
                                    sign_agreement=(np.sign(pr["trend"]) == np.sign(st["trend"]))[ok].mean(), **a))
            a = aggregate(pr["shift"] - st["shift"], block, ok)
            rows.append(base | dict(summary="shift", observed=st["shift"][ok].mean(), median_abs=np.median(np.abs(pr["shift"] - st["shift"])[ok]) if ok.any() else np.nan, **a))
    for base_name in LIMITS:
        for tag, (q, season) in LIMIT_RULES.items():
            m = base_name + tag
            sd = lsd[m]  # the limit's own year-to-year SD at the station
            for j, p in enumerate(SOURCES[1:DAILY], 1):
                raw_err = lim[m][:, j] - lim[m][:, 0]
                ok = np.isfinite(raw_err) & np.isfinite(sd) & (sd > 0)
                a = aggregate(raw_err / sd, block, ok)
                rows.append(dict(region=c, metric=m, source=p, summary="limit", rule=f"p{q} {season}", bias=raw_err[ok].mean(),
                                 abs_error=np.abs(raw_err[ok]).mean(), observed=lim[m][ok, 0].mean(),
                                 raw_median=np.median(raw_err[ok]) if ok.any() else np.nan, **a))
    return rows, sm


def monthly_diagnostic(c, s):
    """Mean error by calendar month of minimum and maximum temperature and rain totals, over stations."""
    x, xt = daily(c, s), daily(c, s, faulty(c))
    rows = []
    month = np.asarray(DATES.month)
    days = np.array([np.mean([pd.Period(f"2001-{m:02}").days_in_month]) for m in range(1, 13)])
    for m in range(1, 13):
        d, dt = x[..., month == m], xt[..., month == m]
        with np.errstate(invalid="ignore"), warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            v = {"tasmin": np.nanmean(dt[:, :, 1], -1), "tasmax": np.nanmean(dt[:, :, 2], -1), "pr": np.nanmean(d[:, :, 3], -1) * days[m - 1]}
        for var, q in v.items():
            for j, p in enumerate(SOURCES[1:DAILY], 1):
                e = q[:, j] - q[:, 0]
                ok = np.isfinite(e)
                rows.append(dict(region=c, variable=var, month=m, source=p, stations=ok.sum(), bias=e[ok].mean(), abs_error=np.abs(e[ok]).mean(),
                                 observed=q[ok, 0].mean()))
    return rows


def precipitation_check(c, s):
    """Exploratory (feedback point 18, interaction I4): CHELSA's and ERA5's precipitation bias by season and height band.

    Expectation written before the check: if CHELSA adds an allowance for gauge losses, mostly snow, its surplus
    over the stations is larger in winter and at higher stations, and larger than ERA5's there.
    Bias = product total / station total - 1, per station over the shared days; median over stations.
    """
    g = s[s.country == c].reset_index(drop=True)
    x = daily(c, s)
    month = np.asarray(DATES.month)
    seasons = {"winter (DJF)": np.isin(month, (12, 1, 2)), "summer (JJA)": np.isin(month, (6, 7, 8)), "year": np.ones(len(month), bool)}
    band = pd.cut(g.height, [-np.inf, 500, 1000, np.inf], right=False, labels=["below 500 m", "500-1000 m", "from 1000 m"])
    rows = []
    with np.errstate(invalid="ignore", divide="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for season, sel in seasons.items():
            tot = np.nansum(x[:, :, 3][..., sel], -1)
            days = np.isfinite(x[:, :, 3][..., sel]).sum(-1)
            tot = np.where(days > 0, tot, np.nan)
            for p in ("CHELSA", "ERA5"):
                j = SOURCES.index(p)
                rel = tot[:, j] / tot[:, 0] - 1
                for b in ["all"] + list(band.cat.categories):
                    pick = np.isfinite(rel) & ((band == b).to_numpy() if b != "all" else True)
                    rows.append(dict(region=c, season=season, band=b, source=p, stations=int(pick.sum()),
                                     median_bias=np.median(rel[pick]) if pick.sum() >= 5 else np.nan,
                                     observed_mm_per_day=np.nanmean(tot[pick, 0] / days[pick, 0]) if pick.any() else np.nan))
    return rows


def gridding(c, s, sm):
    """E-OBS errors in the mean at stations it uses and does not use, by height band."""
    if c not in ("CHE", "FRM"):
        return []
    g = s[s.country == c].reset_index(drop=True)
    match = pd.read_csv(f"{OUT}/eobs-stations.csv", dtype={"station": str})
    band = pd.cut(g.height, [-np.inf, 500, 1000, np.inf], right=False, labels=["below 500 m", "500-1000 m", "from 1000 m"])
    j = SOURCES.index("EOBS")
    rows = []
    for m, var in (("temp", "tn"), ("rx1", "rr")):
        kind = g.station.map(match[(match.region == c) & (match.variable == var)].set_index("station")["match"])
        e = np.abs(sm[m]["mean"][:, j] - sm[m]["mean"][:, 0])
        for b in band.cat.categories:
            row = dict(region=c, metric=m, band=b)
            for name, k in (("used", "same site"), ("not used", "none within 5 km")):
                sel = (band == b).to_numpy() & (kind == k).to_numpy() & np.isfinite(e)
                row[f"{name}_stations"], row[f"{name}_abs_error"] = sel.sum(), e[sel].mean() if sel.any() else np.nan
            row["ratio"] = row["not used_abs_error"] / row["used_abs_error"]
            row["eligible"] = row["used_stations"] >= 5 and row["not used_stations"] >= 5
            rows.append(row)
    return rows


def predictions(t, grid):
    def get(c, m, summ, p, col):
        q = t[(t.region == c) & (t.metric == m) & (t.summary == summ) & (t.source == p)]
        return q[col].iloc[0] if len(q) else np.nan

    flat, three = ["NLD", "DEC"], ["NLD", "DEC", "FRM"]
    out = []

    def add(k, text, holds, detail):
        out.append(dict(prediction=k, text=text, holds=holds, detail=detail))

    c1a = {(c, m): get(c, m, "mean", "CHELSA", "mae") for c in ALL for m in ("temp", "hot", "cold")}
    add("C1", "Temperature means right in flat regions, wrong in Switzerland",
        all(c1a[c, m] <= 0.5 for c in flat for m in ("temp", "hot", "cold")) and sum(c1a["CHE", m] > 1 for m in ("temp", "hot", "cold")) >= 2,
        "; ".join(f"{c} {m} {v:.2f}" for (c, m), v in c1a.items()))
    c2 = {(c, m): get(c, m, "sd", "CHELSA", "median") for c in three for m in ("temp", "hot", "cold")}
    add("C2", "Year-to-year temperature variation right outside Switzerland", all(0.8 <= v <= 1.25 for v in c2.values()),
        "; ".join(f"{c} {m} {v:.2f}" for (c, m), v in c2.items()))
    c3 = {(c, m): get(c, m, "trend", "CHELSA", "sign_agreement") for c in ALL for m in ("temp", "rain")}
    add("C3", "Products follow temperature trends, not rain trends", all(c3[c, "temp"] >= 0.8 and c3[c, "rain"] < 0.7 for c in ALL),
        "; ".join(f"{c} {m} {v:.2f}" for (c, m), v in c3.items()))
    c4 = {c: get(c, "temp", "shift", "CHELSA", "median_abs") for c in ALL}
    add("C4", "Half-period change right for mean temperature", all(v <= 0.5 for v in c4.values()), "; ".join(f"{c} {v:.2f}" for c, v in c4.items()))
    c5 = {(c, m): get(c, m, "mean", "CHELSA", "bias") for c in ALL for m in ("rx1", "dry")}
    add("C5", "Wettest day and longest dry spell too low (known)", all(v < 0 for v in c5.values()), "; ".join(f"{c} {m} {v:.2f}" for (c, m), v in c5.items()))
    c6 = {(c, m, p): get(c, m, "limit", p, "raw_median") for c in ALL for m in LIMITS for p in ("CHELSA", "ERA5")}
    add("C6", "Products set the local limits too low", all(v < 0 for v in c6.values()), "; ".join(f"{c} {m} {p} {v:.2f}" for (c, m, p), v in c6.items()))
    c7 = {(c, m): get(c, m, "mean", "CHELSA", "abs_error") / get(c, m, "mean", "ERA5", "abs_error") for c in ALL for m in ("frost", "dry")}
    add("C7", "CHELSA does not improve on ERA5 for counts and spells", all(v >= 0.9 for v in c7.values()), "; ".join(f"{c} {m} {v:.2f}" for (c, m), v in c7.items()))
    g = pd.DataFrame(grid)
    res = {}
    for (c, m), q in g.groupby(["region", "metric"]):
        q = q[q.eligible]
        res[c, m] = (len(q), (q.ratio >= 1.5).sum())
    holds = "untested" if any(n < 2 for n, _ in res.values()) else all(k >= 2 for _, k in res.values())
    add("C8", "E-OBS worse away from its own stations", holds, "; ".join(f"{c} {m}: {k} of {n} eligible bands ≥1.5" for (c, m), (n, k) in res.items()))
    return out


def main():
    s = stations()
    KEEP.mkdir(parents=True, exist_ok=True)
    rows, months, grid, check = [], [], [], []
    for c in ALL:
        z, lim, lsd = region(c, s)
        r, sm = score(c, s, z, lim, lsd)
        rows += r
        months += monthly_diagnostic(c, s)
        grid += gridding(c, s, sm)
        check += precipitation_check(c, s)
        np.savez_compressed(KEEP / f"core-{c}.npz", sources=SOURCES, **{f"yearly_{m}": v for m, v in z.items()}, **lim,
                            **{f"sd_{m}": v for m, v in lsd.items()})
        print(c, "done", flush=True)
    t = pd.DataFrame(rows)
    t.to_csv(f"{OUT}/core-scores.csv", index=False, float_format="%.5g")
    pd.DataFrame(months).to_csv(f"{OUT}/core-monthly.csv", index=False, float_format="%.5g")
    pd.DataFrame(grid).to_csv(f"{OUT}/core-gridding.csv", index=False, float_format="%.5g")
    pd.DataFrame(check).to_csv(f"{OUT}/core-precipitation-check.csv", index=False, float_format="%.4g")


if __name__ == "__main__":
    main()
