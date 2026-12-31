"""Iteration 2: five analyses that explain CHELSA's errors in the layer-1 metrics (docs/explaining-protocol.md).

A whose error (ERA5, a height step, the rest), B what a grid does to a point, C local information,
D what averages hide, E robustness. Writes results/iteration-2/explaining-*.csv.

Run from the repository root: python -m src.highres_variability.explaining
"""
import sys
import warnings
from contextlib import contextmanager

import numpy as np
import pandas as pd
import rasterio

from . import core, metrics
from .download import ROOT
from .seventeen import MONTH, YM, gaps, month_sums, slopes
from .sixteen import ALL, YEAR, draws, stations
from .ten import DATES

OUT = "results/iteration-2"
NAMES = ["Station", "CHELSA", "ERA5", "Step", "EOBS"]
ST, CH, E5, STEP, EOBS = range(5)
TEMPERATURE = ("temp", "hot", "cold")
SUMMARIES = ("mean", "sd", "trend", "shift")
SMALL_GAIN = 0.25  # a CHELSA gain over ERA5 below this (in SD units) counts as small (A2)
rng = np.random.default_rng(7)


@contextmanager
def quiet():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        yield


# ---------------------------------------------------------------- data

FIXED_RATE = 0.0065  # degC per m, the standard lapse rate: a height step not fitted to CHELSA (reader of version 3)


def with_step(x, c, s, rate=None):
    """Station, CHELSA, ERA5, the height and gauge step, E-OBS: site x 5 x input x day.
    The step uses Session 17's monthly slopes (fitted to CHELSA), or a fixed rate in degC per m."""
    k = (s.country == c).to_numpy()
    e = x[:, 2]
    step = e.copy()
    rise = slopes(s)[MONTH][None] if rate is None else np.full((1, len(MONTH)), rate)
    step[:, 1:3] += (gaps(s)[k][:, None] * rise).astype("f4")[:, None]
    step[:, 0] = (step[:, 1] + step[:, 2]) / 2
    pc, pe = month_sums(x[:, 1, 3].astype(float)), month_sums(e[:, 3].astype(float))
    with np.errstate(invalid="ignore", divide="ignore"):
        f = np.where(pe > 0, pc / pe, np.where(np.isfinite(pe), 1.0, np.nan))
    step[:, 3] = e[:, 3] * f[:, YM]
    return np.concatenate([x[:, :3], step[:, None], x[:, 5:6]], 1)


def region_data(c, s, rate=None):
    """Yearly metrics (site x 5 x 30) on the layer-1 basis, plus the daily arrays."""
    x = with_step(core.daily(c, s), c, s, rate)
    xt = with_step(core.daily(c, s, core.faulty(c)), c, s, rate)
    z, zt = core.yearly(x), core.yearly(xt)
    for m in TEMPERATURE + ("frost",):
        z[m] = zt[m]
    with np.errstate(invalid="ignore"):
        wet = x[:, :, 3] >= 1
        z["wet"] = np.stack([np.where(np.isfinite(x[:, :, 3, YEAR == y]).all(-1), wet[..., YEAR == y].mean(-1), np.nan) for y in range(30)], -1)
    return z, x, xt


# ---------------------------------------------------------------- A

def station_errors(sm, m, j):
    """Per-station absolute error of product j for each summary, in the layer-1 units."""
    st, p = {k: v[:, ST] for k, v in sm.items()}, {k: v[:, j] for k, v in sm.items()}
    ok = np.isfinite(st["mean"]) & np.isfinite(p["mean"]) & (st["sd"] > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        e = {"mean": np.abs(p["mean"] - st["mean"]) / st["sd"], "sd": np.abs(p["sd"] / st["sd"] - 1),
             "trend": np.abs(p["trend"] - st["trend"]) * 3 / st["sd"], "shift": np.abs(p["shift"] - st["shift"])}
    return e, ok


def small(summary, v):
    return v <= (0.25 if summary == "sd" else 0.5)


def owners(c, g, sm):
    block = g.block.to_numpy()
    rows = []
    for m in core.METRICS:
        e5, ok5 = station_errors(sm[m], m, E5)
        ch, okc = station_errors(sm[m], m, CH)
        stp, oks = station_errors(sm[m], m, STEP)
        for k in SUMMARIES:
            ok = ok5 & okc & oks & np.isfinite(e5[k]) & np.isfinite(ch[k]) & np.isfinite(stp[k])
            if ok.sum() < 20 or len(np.unique(block[ok])) < 8:
                rows.append(dict(region=c, metric=m, summary=k, stations=ok.sum(), owner="untested"))
                continue
            w = draws(block[ok])
            d = ch[k][ok] - e5[k][ok]
            boot = (w @ d) / w.sum(1)
            lo, hi = np.quantile(boot, [0.025, 0.975])
            E, C, S = e5[k][ok].mean(), ch[k][ok].mean(), stp[k][ok].mean()
            owner = ("small" if small(k, E) and small(k, C) else "ERA5's, passed on" if lo <= 0 <= hi
                     else "ERA5's, partly repaired" if hi < 0 else "added by CHELSA")
            share = (E - S) / (E - C) if E - C >= SMALL_GAIN else np.nan
            rows.append(dict(region=c, metric=m, summary=k, stations=ok.sum(), ERA5=E, step=S, CHELSA=C, difference=d.mean(), low=lo, high=hi,
                             owner=owner, step_share=share))
    return rows


def fingerprints(c, g, x, xt, sm, s):
    """A3 extra variability, A4 correction against height gap, A5 valley cold air, A6 wet-day share."""
    k = (s.country == c).to_numpy()
    gap = gaps(s)[k]
    with quiet():
        corr = np.nanmean(xt[:, CH, 0] - xt[:, E5, 0], -1)
    ok = np.isfinite(corr)
    slope, icept = np.polyfit(gap[ok], corr[ok], 1)
    r2 = np.corrcoef(gap[ok], corr[ok])[0, 1] ** 2
    t = sm["temp"]
    with np.errstate(invalid="ignore", divide="ignore"):
        excess = t["sd"][:, CH] / t["sd"][:, ST] - t["sd"][:, STEP] / t["sd"][:, ST]
        cold_err = sm["cold"]["mean"][:, CH] - sm["cold"]["mean"][:, ST]
        cold_e5 = sm["cold"]["mean"][:, E5] - sm["cold"]["mean"][:, ST]
        cold_step = sm["cold"]["mean"][:, STEP] - sm["cold"]["mean"][:, ST]
    far = (np.abs(gap) > 500) & np.isfinite(excess)
    below, above = (gap >= 300) & np.isfinite(cold_err), (gap <= -300) & np.isfinite(cold_err)
    w = sm["wet"]["mean"]
    wd = np.abs(w[:, CH] - w[:, E5])
    return dict(region=c, a4_stations=ok.sum(), a4_slope_per_km=1000 * slope, a4_r2=r2, a4_median_abs_correction=np.median(np.abs(corr[ok])),
                a3_stations=far.sum(), a3_median_excess=np.median(excess[far]) if far.any() else np.nan,
                a5_below_stations=below.sum(), a5_below_median=np.median(cold_err[below]) if below.any() else np.nan,
                a5_above_stations=above.sum(), a5_above_median=np.median(cold_err[above]) if above.any() else np.nan,
                a5_below_era5=np.median(cold_e5[below]) if below.any() else np.nan, a5_below_step=np.median(cold_step[below]) if below.any() else np.nan,
                a5_above_era5=np.median(cold_e5[above]) if above.any() else np.nan, a5_above_step=np.median(cold_step[above]) if above.any() else np.nan,
                a6_stations=np.isfinite(wd).sum(), a6_median_abs=np.nanmedian(wd),
                a6_station_wet=np.nanmedian(w[:, ST]), a6_era5_wet=np.nanmedian(w[:, E5]), a6_chelsa_wet=np.nanmedian(w[:, CH]))


# ---------------------------------------------------------------- B

def knmi_floor(s):
    """KNMI maps at the Dutch stations (Session 17 yearly values, 2016 not available) against station and CHELSA."""
    keys = {"temp": "temp", "rain": "rain", "frost": "frost_days", "rx1": "wettest_day", "dry": "dry_spell"}
    with np.load(ROOT / "session17/yearly-NLD-map.npz") as f, np.load(ROOT / "session17/yearly-NLD.npz") as h:
        mp, z = {m: f[k].astype(float) for m, k in keys.items()}, {m: h[k].astype(float) for m, k in keys.items()}
    g = s[s.country == "NLD"].reset_index(drop=True)
    extra = ROOT / "session17/knmi-stations.npz"
    if extra.exists():
        with np.load(extra) as f, np.load(core.KEEP / "core-NLD.npz") as h:
            assert list(f["station"]) == list(g.station)
            for m, v, key in (("hot", "tasmax", "hot"), ("cold", "tasmin", "cold")):
                daily = f[v].astype(float)
                yr = np.stack([metrics.annual(daily[:, YEAR == y].T, v)[key] for y in range(30)], 1)
                st, ch = h[f"yearly_{m}"][:, 0].astype(float), h[f"yearly_{m}"][:, 1].astype(float)
                z[m], mp[m] = np.stack([st, ch], 1), yr[:, None]
                keys[m] = m
    rows = []
    for m in keys:
        v = np.stack([z[m][:, 0], mp[m][:, 0], z[m][:, 1]], 1)  # station, map, CHELSA
        if m in ("temp", "frost"):
            v[..., 17] = np.nan
        v[~np.isfinite(v).all(1)[:, None].repeat(3, 1)] = np.nan
        sm = core.summaries(v)
        sd = sm["sd"][:, 0]
        ok = np.isfinite(sm["mean"]).all(1) & (sd > 0)
        for name, j in (("map", 1), ("CHELSA", 2)):
            e = (sm["mean"][:, j] - sm["mean"][:, 0]) / sd
            rows.append(dict(metric=m, product=name, stations=ok.sum(), mae=np.abs(e[ok]).mean(), median=np.median(e[ok]),
                             sd_ratio=np.median(sm["sd"][ok, j] / sd[ok])))
        e = (sm["mean"][:, 2] - sm["mean"][:, 1]) / sd
        rows.append(dict(metric=m, product="CHELSA against map", stations=ok.sum(), mae=np.abs(e[ok]).mean(), median=np.median(e[ok]),
                         sd_ratio=np.median(sm["sd"][ok, 2] / sm["sd"][ok, 1])))
    return rows


def eobs_near_away(c, g, sm):
    if c not in ("CHE", "FRM"):
        return []
    match = pd.read_csv(f"{OUT}/eobs-stations.csv", dtype={"station": str})
    rows = []
    for m, var in (("rx1", "rr"), ("dry", "rr"), ("cold", "tn")):
        kind = g.station.map(match[(match.region == c) & (match.variable == var)].set_index("station")["match"]).to_numpy()
        q = sm[m]
        with np.errstate(invalid="ignore", divide="ignore"):
            e = np.abs(q["mean"][:, EOBS] - q["mean"][:, ST]) / q["sd"][:, ST]
        ok = np.isfinite(e)
        near, away = ok & (kind != "none within 5 km") & pd.notna(kind), ok & (kind == "none within 5 km")
        rows.append(dict(region=c, metric=m, near_stations=near.sum(), away_stations=away.sum(), near_mae=e[near].mean(), away_mae=e[away].mean(),
                         ratio=e[away].mean() / e[near].mean() if near.sum() >= 5 and away.sum() >= 5 else np.nan))
    return rows


# ---------------------------------------------------------------- C

def pairs_of(g, km=50):
    lat, lon = np.radians(g.lat.to_numpy()), np.radians(g.lon.to_numpy())
    d = 6371 * np.arccos(np.clip(np.sin(lat[:, None]) * np.sin(lat) + np.cos(lat[:, None]) * np.cos(lat) * np.cos(lon[:, None] - lon), -1, 1))
    i, j = np.where(np.triu(d <= km, 1))
    return i, j, d[i, j]


def year_draws(n=500):
    """Weights over 30 years from resampling ten three-year blocks."""
    b = rng.integers(0, 10, (n, 10))
    w = np.zeros((n, 30))
    for k in range(10):
        for t in range(3):
            np.add.at(w, (np.arange(n), b[:, k] * 3 + t), 1)
    return w


W = year_draws()


def weighted(v, mask, w):
    """Weighted mean and SD over years for each row of v (pairs x 30) and each draw: draws x pairs."""
    vm = np.where(mask, v, 0.0)
    n = w @ mask.T
    mean = (w @ vm.T) / n
    sq = (w @ (vm ** 2).T) / n
    sd = np.sqrt(np.maximum(sq - mean ** 2, 0) * n / (n - 1))
    return mean, sd


def local(c, g, z, sm):
    i, j, dist = pairs_of(g)
    rows, sync = [], []
    for m in core.METRICS:
        v = z[m]
        common = np.isfinite(v[i, ST]) & np.isfinite(v[j, ST]) & np.isfinite(v[i, CH]) & np.isfinite(v[j, CH]) & np.isfinite(v[i, E5]) & np.isfinite(v[j, E5])
        enough = common.sum(1) >= 20
        if enough.sum() == 0:
            continue
        ii, jj, cm = i[enough], j[enough], common[enough]
        with quiet():
            stats = {}
            for p in (ST, CH, E5):
                a, b = np.where(cm, v[ii, p], np.nan), np.where(cm, v[jj, p], np.nan)
                stats[p] = {"mean": np.nanmean(a, 1) - np.nanmean(b, 1), "sd": np.nanstd(a, 1, ddof=1) - np.nanstd(b, 1, ddof=1)}
            ma, sa = weighted(np.nan_to_num(v[ii, ST]), cm, W)
            mb, sb = weighted(np.nan_to_num(v[jj, ST]), cm, W)
        boot = {"mean": ma - mb, "sd": sa - sb}
        for k in ("mean", "sd"):
            lo, hi = np.nanquantile(boot[k], 0.025, 0), np.nanquantile(boot[k], 0.975, 0)
            real = (lo > 0) | (hi < 0)
            d = stats[ST][k]
            row = dict(region=c, metric=m, summary=k, pairs=len(ii), real=real.sum())
            for name, p in (("CHELSA", CH), ("ERA5", E5)):
                with np.errstate(invalid="ignore", divide="ignore"):
                    r = stats[p][k] / d
                rec = (r >= 0.5) & (r <= 2)
                row[f"{name}_recovered"] = rec[real].mean() if real.sum() else np.nan
            rows.append(row)
        # synchrony of yearly anomalies
        with quiet():
            out = {}
            for p in (ST, CH):
                a, b = np.where(cm, v[ii, p], np.nan), np.where(cm, v[jj, p], np.nan)
                a, b = a - np.nanmean(a, 1, keepdims=True), b - np.nanmean(b, 1, keepdims=True)
                out[p] = np.nansum(a * b, 1) / np.sqrt(np.nansum(a * a, 1) * np.nansum(b * b, 1))
        dd = out[CH] - out[ST]
        sync.append(dict(region=c, metric=m, pairs=np.isfinite(dd).sum(), station_r=np.nanmedian(out[ST]), CHELSA_r=np.nanmedian(out[CH]),
                         median_difference=np.nanmedian(dd)))
    signal = []
    for m in core.METRICS:
        for k in ("mean", "sd", "trend"):
            q = sm[m][k]
            a, b = q[:, ST] - q[:, E5], q[:, CH] - q[:, E5]
            ok = np.isfinite(a) & np.isfinite(b)
            signal.append(dict(region=c, metric=m, summary=k, stations=ok.sum(), r=np.corrcoef(a[ok], b[ok])[0, 1] if ok.sum() >= 10 else np.nan))
    return rows, sync, signal


# ---------------------------------------------------------------- D

BAND = {"frost": 1.0, "rx1": 1.0, "dry": 1.0, "temp": 0.1, "rain": 10.0}


def spread(sd):
    return (np.nanpercentile(sd, 95) - np.nanpercentile(sd, 5)) / np.nanmedian(sd)


def hidden_maps():
    rows = []
    for c in ("NLD", "CHE"):
        folder = f"{OUT}/maps-{c}"
        for m, width in BAND.items():
            with rasterio.open(f"{folder}/{m}.tif") as a, rasterio.open(f"{folder}/{m}_sd.tif") as b:
                mean, sd = a.read(1).ravel(), b.read(1).ravel()
            ok = np.isfinite(mean) & np.isfinite(sd)
            band = np.floor(mean[ok] / width)
            vals = [spread(sd[ok][band == u]) for u, n in zip(*np.unique(band, return_counts=True)) if n >= 100]
            rows.append(dict(region=c, metric=m, bands=len(vals), median_spread=np.median(vals) if vals else np.nan))
    return rows


def hidden_stations(c, g, sm):
    rows = []
    h, lat = g.height.to_numpy(float), g.lat.to_numpy(float)
    for m in core.METRICS:
        q = sm[m]
        row = dict(region=c, metric=m)
        ok = np.isfinite(q["mean"][:, ST]) & np.isfinite(q["sd"][:, ST]) & np.isfinite(q["sd"][:, CH])
        terc = pd.qcut(q["mean"][ok, ST], 3, labels=False, duplicates="drop")
        row["stations"] = ok.sum()
        row["station_spread"] = np.median([spread(q["sd"][ok, ST][terc == t]) for t in np.unique(terc)])
        for name, p in (("station", ST), ("CHELSA", CH)):
            X = np.column_stack([np.ones(ok.sum()), q["mean"][ok, p], h[ok], lat[ok]])
            y = q["sd"][ok, p]
            beta = np.linalg.lstsq(X, y, rcond=None)[0]
            row[f"{name}_r2"] = 1 - ((y - X @ beta) ** 2).sum() / ((y - y.mean()) ** 2).sum()
        rows.append(row)
    return rows


# ---------------------------------------------------------------- E

def robustness(c, g, x, xt, sm):
    rows = []
    pr = x[:, :, 3]
    with np.errstate(invalid="ignore"), quiet():
        for th in (0.1, 1.0):
            share = np.where(np.isfinite(pr), pr >= th, np.nan)
            sh = np.nanmean(share, -1)
            for name, p in (("CHELSA", CH), ("ERA5", E5)):
                rows.append(dict(region=c, check=f"wet share ratio at {th} mm", product=name, value=np.nanmedian(sh[:, p] / sh[:, ST])))
        for q in (90, 95):
            lim = np.nanpercentile(xt[:, :, 2][..., core.SUMMER], q, axis=-1)
            for name, p in (("CHELSA", CH), ("ERA5", E5)):
                e = np.abs(lim[:, p] - lim[:, ST]) / sm["hot"]["sd"][:, ST]
                rows.append(dict(region=c, check=f"hot limit at P{q}, mean abs error / SD", product=name, value=np.nanmean(e), label=core.labelled(np.nanmean(e))))
        wet = np.where(pr >= 1, pr, np.nan)
        for q in (95, 99):
            lim = np.nanpercentile(wet, q, axis=-1)
            for name, p in (("CHELSA", CH), ("ERA5", E5)):
                e = np.abs(lim[:, p] - lim[:, ST]) / sm["rx1"]["sd"][:, ST]
                rows.append(dict(region=c, check=f"heavy limit at P{q}, mean abs error / SD", product=name, value=np.nanmean(e), label=core.labelled(np.nanmean(e))))
    # timing of yearly extremes
    for metric, arr, i, fn in (("hottest day", xt, 2, np.argmax), ("coldest night", xt, 1, np.argmin), ("wettest day", x, 3, np.argmax)):
        hits = {CH: [], E5: []}
        for y in range(30):
            d = arr[:, :, i, YEAR == y]
            ok = np.isfinite(d).all(-1)
            dd = fn(np.nan_to_num(d, nan=-1e9 if fn is np.argmax else 1e9), -1)
            for p in hits:
                good = ok[:, ST] & ok[:, p]
                hits[p].append(np.where(good, np.abs(dd[:, p] - dd[:, ST]) <= 1, np.nan))
        for name, p in (("CHELSA", CH), ("ERA5", E5)):
            rows.append(dict(region=c, check=f"{metric} within one day of the station's", product=name, value=np.nanmean(np.stack(hits[p], 1))))
    return rows


# ---------------------------------------------------------------- predictions

def predictions(own, fp, floor, near, loc, sync, signal, maps, hid):
    own, fp, floor, near = pd.DataFrame(own), pd.DataFrame(fp).set_index("region"), pd.DataFrame(floor), pd.DataFrame(near)
    loc, sync, signal, maps, hid = map(pd.DataFrame, (loc, sync, signal, maps, hid))
    out = []

    def add(k, text, holds, detail):
        out.append(dict(prediction=k, text=text, holds=holds, detail=detail))

    big = own[own.owner.isin(["ERA5's, passed on", "ERA5's, partly repaired", "added by CHELSA"])]
    era = big.owner.str.startswith("ERA5").mean()
    add("A1", "Most remaining error is ERA5's", era >= 2 / 3, f"{big.owner.str.startswith('ERA5').sum()} of {len(big)} cells not small ({era:.2f}); added by CHELSA: "
        + "; ".join(f"{r.region} {r.metric} {r.summary}" for r in big[big.owner == "added by CHELSA"].itertuples()))
    a2 = own[(own.summary == "mean") & own.metric.isin(TEMPERATURE) & own.step_share.notna()]
    add("A2", "The height step explains CHELSA's temperature gain", bool(len(a2)) and (a2.step_share >= 0.8).all(),
        "; ".join(f"{r.region} {r.metric} {r.step_share:.2f}" for r in a2.itertuples()) or "no gain large enough")
    v = fp.loc["CHE", "a3_median_excess"]
    add("A3", "Daily lapse rates add year-to-year variation where the gap is large (CHE)", v >= 0.05,
        "; ".join(f"{c} {fp.loc[c, 'a3_median_excess']:+.3f} ({fp.loc[c, 'a3_stations']:.0f} stations)" for c in ALL))
    ok = all(fp.loc[c, "a4_r2"] >= 0.8 and 4 <= fp.loc[c, "a4_slope_per_km"] <= 8 for c in ("CHE", "DEC", "FRM")) and fp.loc["NLD", "a4_median_abs_correction"] <= 0.3
    add("A4", "The correction follows the height gap", ok, "; ".join(f"{c} slope {fp.loc[c, 'a4_slope_per_km']:.2f} °C/km R² {fp.loc[c, 'a4_r2']:.2f} median |corr| {fp.loc[c, 'a4_median_abs_correction']:.2f}" for c in ALL))
    che = fp.loc["CHE"]
    add("A5", "Valley cold air missed: coldest night too warm below the ERA5 surface, too cold above (CHE)",
        che.a5_below_median > 0 and che.a5_above_median < 0,
        "; ".join(f"{c} below {fp.loc[c, 'a5_below_median']:+.2f} °C (n {fp.loc[c, 'a5_below_stations']:.0f}), above {fp.loc[c, 'a5_above_median']:+.2f} °C (n {fp.loc[c, 'a5_above_stations']:.0f})" for c in ALL))
    add("A6", "Rain frequency is passed on", (fp.a6_median_abs <= 0.03).all(), "; ".join(f"{c} {fp.loc[c, 'a6_median_abs']:.3f}" for c in ALL))
    f = floor.set_index(["metric", "product"])
    add("B1", "The grid floor is small for averages", all(f.loc[(m, "map"), "mae"] <= 0.5 for m in ("temp", "rain")),
        "; ".join(f"{m} {f.loc[(m, 'map'), 'mae']:.2f}" for m in ("temp", "rain")))
    b2 = {m: (f.loc[(m, "map"), "median"], f.loc[(m, "CHELSA"), "median"]) for m in ("frost", "rx1", "dry")}
    add("B2", "The floor shares CHELSA's direction, at most a third of its size",
        all(np.sign(a) == np.sign(b) and abs(a) <= abs(b) / 3 for a, b in b2.values()), "; ".join(f"{m} map {a:+.2f} CHELSA {b:+.2f}" for m, (a, b) in b2.items()))
    add("B3", "Gridding narrows the spread of the wettest day", f.loc[("rx1", "map"), "sd_ratio"] < 0.9, f"map SD ratio {f.loc[('rx1', 'map'), 'sd_ratio']:.2f}")
    add("B4", "E-OBS worse away from its stations", bool(near.ratio.notna().all()) and (near.ratio >= 1.5).all(),
        "; ".join(f"{r.region} {r.metric} {r.ratio:.2f} ({r.near_stations}/{r.away_stations})" for r in near.itertuples()))
    l = loc.set_index(["region", "metric", "summary"])
    c1 = {(c, m): (l.loc[(c, m, "mean"), "CHELSA_recovered"], l.loc[(c, m, "mean"), "ERA5_recovered"]) for c in ("CHE", "FRM") for m in TEMPERATURE}
    add("C1", "CHELSA recovers local differences in temperature averages (CHE, FRM)", all(a >= 0.7 and a - b >= 0.2 for a, b in c1.values()),
        "; ".join(f"{c} {m} {a:.2f} vs ERA5 {b:.2f}" for (c, m), (a, b) in c1.items()))
    c2 = l.xs("sd", level="summary").reset_index()
    c2 = c2[c2.metric.isin(["hot", "cold", "rx1", "frost", "dry"]) & (c2.real >= 10)]
    add("C2", "CHELSA does not recover local differences in variability", bool(len(c2)) and (c2.CHELSA_recovered <= 0.5).all(),
        "; ".join(f"{r.region} {r.metric} {r.CHELSA_recovered:.2f} (n {r.real})" for r in c2.itertuples()))
    sy = sync.set_index(["region", "metric"])
    counts = {m: sum(sy.loc[(c, m), "median_difference"] >= 0.05 for c in ALL if (c, m) in sy.index) for m in ("rx1", "dry", "frost")}
    add("C3", "CHELSA's years too much alike between nearby places", all(n >= 3 for n in counts.values()),
        "; ".join(f"{c} {m} {sy.loc[(c, m), 'median_difference']:+.2f}" for m in ("rx1", "dry", "frost", "temp") for c in ALL if (c, m) in sy.index))
    sg = signal.set_index(["region", "metric", "summary"])
    high = all(sg.loc[(c, "temp", "mean"), "r"] >= 0.7 for c in ("CHE", "DEC", "FRM"))
    low = sg.xs("sd", level="summary").r.lt(0.3).all() and sg.xs("trend", level="summary").r.lt(0.3).all()
    worst = sg[sg.index.get_level_values("summary").isin(["sd", "trend"])].r.sort_values().tail(5)
    add("C4", "Local signal real for averages, absent for variability", high and low,
        "temp mean " + "; ".join(f"{c} {sg.loc[(c, 'temp', 'mean'), 'r']:.2f}" for c in ALL) + " | highest SD/trend r: " + "; ".join(f"{a} {b} {k} {v:.2f}" for (a, b, k), v in worst.items()))
    mp = maps.set_index(["region", "metric"])
    add("D1", "Same average, different variability, on the maps", all(mp.loc[(c, m), "median_spread"] >= 0.3 for c in ("NLD", "CHE") for m in ("frost", "rx1", "dry")),
        "; ".join(f"{c} {m} {mp.loc[(c, m), 'median_spread']:.2f}" for c in ("NLD", "CHE") for m in BAND))
    hd = hid.set_index(["region", "metric"])
    d2 = {m: sum(hd.loc[(c, m), "station_spread"] >= 0.3 for c in ALL) for m in ("frost", "rx1", "dry")}
    add("D2", "Same holds at stations", all(n >= 3 for n in d2.values()), "; ".join(f"{c} {m} {hd.loc[(c, m), 'station_spread']:.2f}" for m in ("frost", "rx1", "dry") for c in ALL))
    d3 = {m: sum(hd.loc[(c, m), "CHELSA_r2"] - hd.loc[(c, m), "station_r2"] >= 0.2 for c in ALL) for m in ("rx1", "dry", "frost")}
    add("D3", "CHELSA makes variability more predictable from averages", all(n >= 2 for n in d3.values()),
        "; ".join(f"{c} {m} {hd.loc[(c, m), 'station_r2']:.2f}→{hd.loc[(c, m), 'CHELSA_r2']:.2f}" for m in ("rx1", "dry", "frost") for c in ALL))
    return out


def save(name, rows):
    pd.DataFrame(rows).to_csv(f"{OUT}/explaining-{name}.csv", index=False, float_format="%.4g")


def fixed_step():
    """X-A2 and X-A5 again with the height step at a fixed 6.5 degC per km (sensitivity; reader of version 3)."""
    s = stations()
    own, fp = [], []
    for c in ALL:
        g = s[s.country == c].reset_index(drop=True)
        z, x, xt = region_data(c, s, FIXED_RATE)
        sm = {m: core.summaries(v) for m, v in z.items()}
        own += [r for r in owners(c, g, sm) if r["metric"] in TEMPERATURE + ("frost",)]
        fp.append(fingerprints(c, g, x, xt, sm, s))
        del x, xt
        print(c, "done", flush=True)
    save("step-fixed-owners", own)
    save("step-fixed-fingerprints", fp)


def main():
    if sys.argv[1:] == ["fixed_step"]:
        return fixed_step()
    s = stations()
    own, fp, near, loc, sync, signal, hid, rob = [], [], [], [], [], [], [], []
    for c in ALL:
        g = s[s.country == c].reset_index(drop=True)
        z, x, xt = region_data(c, s)
        sm = {m: core.summaries(v) for m, v in z.items()}
        own += owners(c, g, sm)
        fp.append(fingerprints(c, g, x, xt, sm, s))
        near += eobs_near_away(c, g, sm)
        a, b, d = local(c, g, z, sm)
        loc += a
        sync += b
        signal += d
        hid += hidden_stations(c, g, sm)
        rob += robustness(c, g, x, xt, sm)
        del x, xt
        print(c, "done", flush=True)
    floor, maps = knmi_floor(s), hidden_maps()
    for name, rows in (("owners", own), ("fingerprints", fp), ("grid-floor", floor), ("eobs-near-away", near), ("local-pairs", loc),
                       ("synchrony", sync), ("local-signal", signal), ("hidden-maps", maps), ("hidden-stations", hid), ("robustness", rob)):
        save(name, rows)
    p = pd.DataFrame(predictions(own, fp, floor, near, loc, sync, signal, maps, hid))
    save("predictions", p.to_dict("records"))
    pd.set_option("display.max_colwidth", 400)
    print(p.to_string(index=False))


if __name__ == "__main__":
    main()
