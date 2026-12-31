"""Iteration 2, version 3: how CHELSA is built and which of its errors matter (feedback on version 2, points 1-5).

- ranks: does CHELSA rank places correctly? Spearman rank correlation of 30-year station means (point 1).
- structure: CHELSA's daily range against ERA5's, and its precipitation as ERA5 times a factor (point 2, J1).
- warming: days above a heat limit before and after +2 degC, station against CHELSA (point 3, J3).
- future: CHELSA's future layers at the stations and a large CMIP6 ensemble from the IPCC AR6 Atlas (points 4-5, J6-J7).

Writes results/iteration-2/uses-*.csv and caches the station values of the future layers in the data cache.
Run from the repository root: python -m src.highres_variability.uses
"""
import io
import warnings

import numpy as np
import pandas as pd
import rasterio
import requests
from scipy.stats import spearmanr

from . import core
from .sixteen import ALL, YEAR, draws, stations
from .ten import DATES

OUT = "results/iteration-2"
CORE = ("temp", "rain", "hot", "cold", "rx1", "dry")
SUMMER = np.isin(DATES.month, range(4, 10))
WARMING = 2.0  # degC added to every day (point 3)
S3 = "/vsicurl/https://zhc-c.s3.cloud.switch.ch/chelsa02/chelsa/global"
ESMS = ["GFDL-ESM4", "IPSL-CM6A-LR", "MPI-ESM1-2-HR", "MRI-ESM2-0", "UKESM1-0-LL"]
SSPS = ["ssp370", "ssp585"]  # SSP3-7.0 leads, SSP5-8.5 is the check (J6)
PERIOD, BASE = (2041, 2070), (1981, 2010)
ATLAS = "https://raw.githubusercontent.com/IPCC-WG1/Atlas/main/datasets-aggregated-regionally/data/CMIP6"
AR6 = {"NLD": "WCE", "CHE": "WCE", "DEC": "WCE", "FRM": "MED"}  # IPCC AR6 reference region of each study region
JJA = [6, 7, 8]


def quiet():
    warnings.simplefilter("ignore", RuntimeWarning)


# ---------------------------------------------------------------- point 1: ranks

def rho_interval(a, b, block):
    """Spearman correlation with a 95% block-bootstrap interval (resampled stations repeated)."""
    ok = np.isfinite(a) & np.isfinite(b)
    a, b, block = a[ok], b[ok], block[ok]
    if len(a) < 10:
        return dict(stations=len(a), rho=np.nan, low=np.nan, high=np.nan)
    w = draws(block).astype(int)
    boot = [spearmanr(np.repeat(a, k), np.repeat(b, k)).statistic for k in w if k.sum() > 2]
    return dict(stations=len(a), rho=spearmanr(a, b).statistic, low=np.nanquantile(boot, 0.025), high=np.nanquantile(boot, 0.975))


def ranks(c, s):
    block = s[s.country == c].block.to_numpy()
    with np.load(core.KEEP / f"core-{c}.npz") as f:
        sources = list(f["sources"])
        z = {m: f[f"yearly_{m}"] for m in CORE}
    rows = []
    for m in CORE:
        mean = core.summaries(z[m])["mean"]
        for p in ("CHELSA", "ERA5"):
            rows.append(dict(region=c, metric=m, source=p, **rho_interval(mean[:, 0], mean[:, sources.index(p)], block)))
    return rows


# ---------------------------------------------------------------- point 2: structure

def structure(c, s, x, xt):
    """Per station: CHELSA's daily range against ERA5's, and CHELSA's precipitation against ERA5's."""
    g = s[s.country == c].reset_index(drop=True)
    month = np.asarray(DATES.year) * 100 + np.asarray(DATES.month)
    rows = []
    for i in range(len(g)):
        st, ch, er = (xt[i, k] for k in range(3))
        r_st, r_ch, r_er = (q[2] - q[1] for q in (st, ch, er))
        ok = np.isfinite(r_ch) & np.isfinite(r_er)
        pc, pe = x[i, 1, 3], x[i, 2, 3]
        okp = np.isfinite(pc) & np.isfinite(pe)
        dry = okp & (pe < 0.1)
        wet = okp & (pe >= 1) & (pc > 0)
        lr = pd.Series(np.log(pc[wet] / pe[wet])).groupby(month[wet])
        n = lr.count()
        rows.append(dict(region=c, station=g.station[i], height=g.height[i],
                         range_station=np.nanmean(r_st), range_chelsa=np.nanmean(r_ch), range_era5=np.nanmean(r_er),
                         range_daily_r=np.corrcoef(r_ch[ok], r_er[ok])[0, 1] if ok.sum() > 100 else np.nan,
                         shift_max=np.nanmean(ch[2] - er[2]), shift_min=np.nanmean(ch[1] - er[1]),
                         era5_dry_days=dry.sum(), chelsa_wet_on_era5_dry=(pc[dry] >= 1).mean() if dry.any() else np.nan,
                         chelsa_trace_on_era5_dry=((pc[dry] >= 0.1) & (pc[dry] < 1)).mean() if dry.any() else np.nan,
                         daily_factor_sd=np.exp(lr.std()[n >= 5].median()),
                         month_factor_p5=np.exp(lr.mean()[n >= 5].quantile(0.05)),
                         month_factor_p95=np.exp(lr.mean()[n >= 5].quantile(0.95))))
    return rows


# ---------------------------------------------------------------- point 3: +2 degC

def exceed(t, limit):
    """Days per year above a limit, April-September, from a site x day series."""
    n = np.full((t.shape[0], 30), np.nan)
    for y in range(30):
        d = t[:, (YEAR == y) & SUMMER]
        good = np.isfinite(d).sum(1) >= 150
        n[good, y] = (d[good] > limit[good, None]).sum(1)
    return np.nanmean(n, 1)


def warming(c, s, xt):
    """Increase in hot days after +2 degC: station's limit applied to both series, and each product's own limit."""
    tx = {p: xt[:, k, 2] for k, p in enumerate(("Station", "CHELSA", "ERA5"))}
    own = {p: np.nanpercentile(np.where(SUMMER, v, np.nan), 95, axis=1) for p, v in tx.items()}
    block = s[s.country == c].block.to_numpy()
    rows = []
    for p, v in tx.items():
        for rule, limit in (("station limit", own["Station"]), ("own limit", own[p])):
            now, later = exceed(v, limit), exceed(v + WARMING, limit)
            rows.append(dict(region=c, source=p, rule=rule, limit_bias=np.nanmean(limit - own["Station"]),
                             days_now=np.nanmean(now), days_after=np.nanmean(later), increase=np.nanmean(later - now)))
    # ratio of increases, CHELSA over station, with a block-bootstrap interval
    st = exceed(tx["Station"] + WARMING, own["Station"]) - exceed(tx["Station"], own["Station"])
    for p in ("CHELSA", "ERA5"):
        for rule, limit in (("station limit", own["Station"]), ("own limit", own[p])):
            pr = exceed(tx[p] + WARMING, limit) - exceed(tx[p], limit)
            ok = np.isfinite(pr) & np.isfinite(st)
            w = draws(block[ok])
            boot = (w @ pr[ok]) / (w @ st[ok])
            for r in rows:
                if r["source"] == p and r["rule"] == rule:
                    r.update(ratio=pr[ok].mean() / st[ok].mean(), ratio_low=np.quantile(boot, 0.025), ratio_high=np.quantile(boot, 0.975))
    return rows


# ---------------------------------------------------------------- points 4-5: future

def sample(path, lon, lat):
    with rasterio.Env(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="4", GDAL_HTTP_RETRY_DELAY="2"):
        with rasterio.open(path) as r:
            v = np.array([q[0] for q in r.sample(zip(lon, lat))], float)
            v[v == r.nodata] = np.nan
            return v * r.scales[0] + r.offsets[0]


def layers(c, s):
    """Monthly tas (degC) and pr (mm per month) of CHELSA V2.1 for 1981-2010 and 2041-2070 at the stations."""
    cache = core.KEEP / f"future-{c}.npz"
    if cache.exists():
        with np.load(cache) as f:
            return {k: f[k] for k in f.files}
    g = s[s.country == c]
    lon, lat = g.lon.to_numpy(), g.lat.to_numpy()
    out = {}
    for v in ("tas", "pr"):
        out[f"{v}_base"] = np.stack([sample(f"{S3}/climatologies/{v}/1981-2010/CHELSA_{v}_{m:02}_1981-2010_V.2.1.tif", lon, lat)
                                     for m in range(1, 13)], 1)
        for e in ESMS:
            for p in SSPS:
                out[f"{v}_{e}_{p}"] = np.stack([sample(f"{S3}/climatologies/{v}/2041-2070/{e}/{p}/CHELSA_{e.lower()}_"
                                                       f"r1i1p1f1_w5e5_{p}_{v}_{m:02}_2041-2070_V.2.1.tif",
                                                       lon, lat) for m in range(1, 13)], 1)
        print(c, v, "read", flush=True)
    for k in out:
        if k.startswith("tas"):
            out[k] = out[k] - 273.15
    np.savez_compressed(cache, **out)
    return out


def annual(q, v, months=None):
    m = slice(None) if months is None else [k - 1 for k in months]
    return q[:, m].mean(1) if v == "tas" else q[:, m].sum(1)


def baseline_error(x, xt):
    """CHELSA minus station over 1990-2019 in physical units: annual mean temperature, annual and summer precipitation."""
    month = np.asarray(DATES.month)
    out = {}
    for name, v, months, src in (("tas", 0, None, xt), ("pr", 3, None, x), ("pr_jja", 3, JJA, x)):
        sel = np.ones(len(month), bool) if months is None else np.isin(month, months)
        d = src[:, :2, v][..., sel]
        st, ch = np.nanmean(d[:, 0], 1), np.nanmean(d[:, 1], 1)  # for precipitation the mean daily amount; the ratio is unit-free
        out[name] = ch - st if v == 0 else 100 * (ch / st - 1)
    return out


def atlas(var, ssp):
    """Regional change 2041-2070 against 1981-2010 per CMIP6 model, from the IPCC AR6 Atlas (land only)."""
    folder = core.KEEP / "atlas"
    folder.mkdir(exist_ok=True)
    listing = requests.get(f"https://api.github.com/repos/IPCC-WG1/Atlas/contents/datasets-aggregated-regionally/data/CMIP6/CMIP6_{var}_land",
                           timeout=60).json()
    names = [d["name"] for d in listing]
    rows = []
    for f in names:
        if f"_{ssp}_" not in f:
            continue
        hist = f.replace(f"_{ssp}_", "_historical_")
        if hist not in names:
            continue
        frames = []
        for name in (hist, f):
            local = folder / f"{var}_{name}"
            if not local.exists():
                local.write_bytes(requests.get(f"{ATLAS}/CMIP6_{var}_land/{name}", timeout=60).content)
            frames.append(pd.read_csv(io.StringIO(local.read_text()), comment="#"))
        t = pd.concat(frames)
        t["year"] = t.date.str[:4].astype(int)
        t["month"] = t.date.str[5:7].astype(int)
        model = f.split("_")[1]
        for reg in sorted(set(AR6.values())):
            for season, months in (("year", range(1, 13)), ("jja", JJA)):
                if var == "tas" and season == "jja":
                    continue
                q = t[t.month.isin(months)]
                base = q[q.year.between(*BASE)][reg].mean()
                fut = q[q.year.between(*PERIOD)][reg].mean()
                change = fut - base if var == "tas" else 100 * (fut / base - 1)
                rows.append(dict(model=model, ssp=ssp, region=reg, variable=var if season == "year" else f"{var}_jja",
                                 change=change, chelsa_set=model in ESMS))
    return rows


def future(c, s, x, xt):
    q = layers(c, s)
    err = baseline_error(x, xt)
    rows = []
    for v, months, key in (("tas", None, "tas"), ("pr", None, "pr"), ("pr", JJA, "pr_jja")):
        base = annual(q[f"{v}_base"], v, months)
        for p in SSPS:
            per = []
            for e in ESMS:
                fut = annual(q[f"{v}_{e}_{p}"], v, months)
                ch = fut - base if v == "tas" else 100 * (fut / base - 1)
                per.append(np.nanmedian(ch))
                rows.append(dict(region=c, variable=key, ssp=p, esm=e, change=np.nanmedian(ch),
                                 change_station_min=np.nanmin(ch), change_station_max=np.nanmax(ch)))
            rows.append(dict(region=c, variable=key, ssp=p, esm="CHELSA baseline error (median; mean absolute)",
                             change=np.nanmedian(err[key]), mae=np.nanmean(np.abs(err[key]))))
    return rows


def main():
    quiet()
    s = stations()
    out = {"ranks": [], "structure": [], "warming": [], "future": []}
    for c in ALL:
        x, xt = core.daily(c, s), core.daily(c, s, core.faulty(c))
        out["ranks"] += ranks(c, s)
        out["structure"] += structure(c, s, x, xt)
        out["warming"] += warming(c, s, xt)
        out["future"] += future(c, s, x, xt)
        print(c, "done", flush=True)
    for k, rows in out.items():
        pd.DataFrame(rows).to_csv(f"{OUT}/uses-{k}.csv", index=False, float_format="%.5g")
    a = pd.DataFrame([r for v in ("tas", "pr") for p in SSPS for r in atlas(v, p)])
    a.to_csv(f"{OUT}/uses-atlas.csv", index=False, float_format="%.5g")


if __name__ == "__main__":
    main()
