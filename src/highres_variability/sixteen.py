"""Do the findings of Sessions 1-15 hold in central-eastern Germany and Mediterranean France?"""

import sys

import numpy as np
import pandas as pd
from rasterio.warp import transform

from . import fifteen, fifteen_scores
from .coast import coast_distance
from .contrast_scores import year_weights
from .download import ROOT
from .fifteen import MEASURES, design, holm, match, spells, summarise, yearly
from .scale import blocks
from .sixteen_sites import CACHE, OUT, REGIONS, VARS, save
from .swiss_terrain import terrain
from .ten import DATES

NAMES = ["Station", "CHELSA", "ERA5", "Land", "AgERA5", "EOBS"]
YEAR = DATES.year.to_numpy() - 1990
ALL = ["NLD", "CHE", "DEC", "FRM"]
OLD, NEW = ALL[:2], ALL[2:]
FAULT = 26  # 2016
# France is scored only on measures that need no recorded daily mean.
NO_MEAN = ["rain_sd", "frost_days", "warm_days", "wettest_day", "dry_spell", "dry_persistence", "frost_spell", "hot_dry"]
FLAGGED = [1, 12, 17]
CI = [0.025, 0.975]


def measures(region):
    return NO_MEAN if region == "FRM" else list(MEASURES)


def stations():
    """One table for all regions, with 50 km blocks and the height of the surrounding ERA5 cell."""
    path = OUT / "stations.csv"
    if path.exists():
        return pd.read_csv(path, dtype={"station": str})
    old = pd.read_csv("results/session-7/sites.csv", dtype={"station": str})
    s = pd.read_csv(OUT / "sites.csv", dtype={"station": str}).query("network=='minmax'").sort_values(["country", "station"])
    s = s.reset_index(drop=True)
    s["coarse_minus_station"] = [terrain(r)["coarse_minus_station"] for r in s.itertuples()]
    q = pd.concat([old, s])[["country", "station", "lon", "lat", "height", "coarse_minus_station"]].reset_index(drop=True)
    q = q.rename(columns={"coarse_minus_station": "gap"})
    empty = q.gap.isna()  # Session 7 left the Dutch height gap blank
    q.loc[empty, "gap"] = [terrain(r)["coarse_minus_station"] for r in q[empty].itertuples()]
    q["block"] = blocks(np.array(transform(4326, 3035, q.lon.values, q.lat.values)).T / 1000, 50)
    fr = q.country == "FRM"
    q.loc[fr, "coast_km"] = mediterranean(q[fr])
    q.to_csv(path, index=False, float_format="%.6g")
    return q


def mediterranean(s):
    import shapely
    from shapely.affinity import scale

    lines = shapely.clip_by_rect(shapely.from_geojson((ROOT / "coastline.json").read_text()), 1, 41, 9, 45)
    x = 111.32 * np.cos(np.deg2rad(43.5))
    return shapely.distance(shapely.points(s.lon * x, s.lat * 111.2), scale(lines, xfact=x, yfact=111.2, origin=(0, 0)))


def raw(region, s):
    """Site x source x input x day. French daily means are midpoints of minimum and maximum."""
    g = s[s.country == region]
    if region in OLD:
        x = np.stack([np.load(ROOT / f"s13/{v}.npy", mmap_mode="r").reshape(-1, 6, len(DATES))[g.index] for v in VARS], 2)
        return np.array(x, "f4")
    new = s[s.country.isin(NEW)].reset_index(drop=True)
    k = np.flatnonzero(new.country == region)
    x = np.full((len(k), 6, 4, len(DATES)), np.nan, "f4")
    with np.load(CACHE / f"{region}-daily.npz") as f:
        order = {n: i for i, n in enumerate(f["station"])}
        x[:, 0] = f["daily"][[order[n] for n in g.station]]
    for j, p in enumerate(NAMES[1:], 1):
        for i, v in enumerate(VARS):
            x[:, j, i] = np.load(CACHE / f"{p}-{v}.npy", mmap_mode="r")[:, k].T
    if region == "FRM":
        x[:, :, 0] = (x[:, :, 1] + x[:, :, 2]) / 2
    return x


def complete_years(x, keep=()):
    """Mask days outside years complete in every source given. `keep` lists years to leave out."""
    x = x.copy()
    ok = np.isfinite(x).all((1, 2))
    good = np.stack([ok[:, YEAR == y].all(1) for y in range(30)], 1)
    good[:, list(keep)] = False
    good[good.sum(1) < 20] = False
    x[np.broadcast_to(~good[:, None, None, YEAR], x.shape)] = np.nan
    return x, good


def values(x):
    """Yearly measures as site x source x year, with a few extra counts."""
    n, k = x.shape[:2]
    out = {}
    for i in range(0, n, 32):
        a = x[i : i + 32].reshape(-1, 4, len(DATES))
        z = yearly(a)
        good = np.isfinite(z["rain"])
        z["wet_days"] = np.stack([(a[:, 3, YEAR == y] >= 1).sum(1) for y in range(30)], 1)
        z["heavy_days"] = np.stack([(a[:, 3, YEAR == y] >= 20).sum(1) for y in range(30)], 1)
        z["dry14"] = spells(a[:, 3], 14)
        z["midpoint"] = np.stack([a[:, 1:3, YEAR == y].mean((1, 2)) for y in range(30)], 1)
        for key, v in z.items():
            out.setdefault(key, []).append(np.where(good, v, np.nan).reshape(-1, k, 30))
    return {key: np.concatenate(v) for key, v in out.items()}


def panel(region, s, sources=6, omit=(FAULT,)):
    tag = f"{region}-{sources}-{'-'.join(map(str, omit)) or 'all'}"
    path = CACHE / f"yearly-{tag}.npz"
    if not path.exists():
        x, _ = complete_years(raw(region, s)[:, :sources], omit)
        np.savez_compressed(path, **values(x))
    with np.load(path) as f:
        return {k: f[k] for k in f.files}


def statistic(z, name):
    """Station statistic over its usable years, site x source."""
    ok = np.isfinite(z[name]).all(1)
    v = summarise(z[name], MEASURES[name][3] if name in MEASURES else "mean", ok[:, None].astype(float), z["dry7"])
    v[ok.sum(1) < 20] = np.nan
    return v


def draws(block, n=2000, seed=42):
    _, ix = np.unique(block, return_inverse=True)
    b = ix.max() + 1
    return np.random.default_rng(seed).multinomial(b, np.ones(b) / b, n)[:, ix].astype(float)


def interval(num, block, den=None):
    """Block-bootstrap interval of a mean, or of the ratio of two means."""
    w = draws(block)
    w = w[w.sum(1) > 0]
    return np.quantile((w @ num) / ((w @ den) if den is not None else w.sum(1)), CI)


def validate(s, sources, omit, label, only=None):
    rows = []
    for c in ALL:
        z = panel(c, s, sources, omit)
        g = s[s.country == c].reset_index(drop=True)
        use = np.ones(len(g), bool) if only is None else g.station.isin(only[c]).to_numpy()
        for name in [*measures(c), "heavy_days", "wet_days", "dry14", "rain", "midpoint", *([] if c == "FRM" else ["temp"])]:
            v = statistic(z, name)
            k = np.isfinite(v).all(1) & use
            if k.sum() < 5:
                continue
            a, b = v[k], g.block[k].to_numpy()
            for j in range(1, sources):
                d = a[:, j] - a[:, 0]
                lo, hi = interval(d, b)
                ok = np.isfinite(z[name][k]).all(1)
                r = [np.corrcoef(z[name][k][i, 0, ok[i]], z[name][k][i, j, ok[i]])[0, 1] for i in range(k.sum())
                     if min(np.ptp(z[name][k][i, 0, ok[i]]), np.ptp(z[name][k][i, j, ok[i]])) > 0]
                rows.append(dict(rule=label, region=c, measure=name, product=NAMES[j], stations=k.sum(), blocks=len(np.unique(b)), observed=a[:, 0].mean(),
                                 estimate=a[:, j].mean(), bias=d.mean(), bias_low=lo, bias_high=hi, error=abs(d).mean(),
                                 between_station_sd=a[:, 0].std(ddof=1), rank=pd.Series(a[:, 0]).corr(pd.Series(a[:, j]), method="spearman"),
                                 yearly_r=np.mean(r) if r else np.nan))
    return pd.DataFrame(rows)


def ratio(z, name, k, block):
    """CHELSA error over ERA5 error in the station statistic."""
    v = statistic(z, name)
    k = k & np.isfinite(v).all(1)
    if k.sum() < 5:
        return dict(stations=k.sum())
    c, e = abs(v[k, 1] - v[k, 0]), abs(v[k, 2] - v[k, 0])
    lo, hi = interval(c, block[k], e)
    return dict(stations=k.sum(), chelsa=c.mean(), era5=e.mean(), value=c.mean() / e.mean(), low=lo, high=hi)


def method(s):
    """Predictions M1-M10 on the CHELSA-ERA5 table."""
    rows = []

    def add(test, region, quantity, holds, **k):
        rows.append(dict(test=test, region=region, quantity=quantity, holds=holds, **k))

    for c in ALL:
        g = s[s.country == c].reset_index(drop=True)
        z = panel(c, s, 3)
        x, good = complete_years(raw(c, s)[:, :3], (FAULT,))
        use, gap, block = good.any(1), g.gap.to_numpy(), g.block.to_numpy()
        flat, large = abs(gap) <= 100, abs(gap) >= 300
        for i, v in [(1, "minimum"), (2, "maximum")]:
            k = flat & use
            if k.sum() >= 5:
                d = abs(np.nanmean(x[k, 1, i] - x[k, 2, i], 1))
                add("M1", c, f"median absolute CHELSA minus ERA5, daily {v}, flat", np.median(d) <= 0.3, stations=k.sum(), value=np.median(d))
        r = ratio(z, "midpoint", large, block)
        add("M2", c, "error of average temperature, CHELSA over ERA5, large gap", r["value"] <= 0.75 and r["high"] < 1 if "value" in r else None, **r)
        k = np.isfinite(x[:, 1, 3])
        p, e, o = x[:, 1, 3][k], x[:, 2, 3][k], x[:, 0, 3][k]
        agree, made = ((p >= 1) == (e >= 1)).mean(), (p[e < 0.1] >= 1).mean()
        add("M3", c, "wet-day agreement CHELSA and ERA5", agree >= 0.9, stations=use.sum(), value=agree)
        add("M3", c, "dry ERA5 days made wet", made <= 0.05, stations=use.sum(), value=made)
        add("M3", c, "for reference, wet-day agreement CHELSA and stations", None, stations=use.sum(), value=((p >= 1) == (o >= 1)).mean())
        v = statistic(z, "dry14")
        v = v[np.isfinite(v).all(1)].mean(0)
        short = v[1:] - v[0]
        add("M4", c, "dry spells of 14 days, shortfall CHELSA over shortfall ERA5", bool((short < 0).all() and abs(short[0] / short[1] - 1) <= 0.25),
            stations=use.sum(), observed=v[0], chelsa=v[1], era5=v[2], value=short[0] / short[1])
        v = statistic(z, "frost_days")
        k = flat & np.isfinite(v).all(1)
        if k.sum() >= 5:
            a, b = v[k, 1] - v[k, 0], v[k, 2] - v[k, 0]
            q = np.corrcoef(a, b)[0, 1]
            add("M5", c, "correlation of frost-day errors, CHELSA and ERA5, flat", bool(q >= 0.8 and np.sign(a.mean()) == np.sign(b.mean())), stations=k.sum(),
                chelsa=a.mean(), era5=b.mean(), value=q)
        v = statistic(z, "heavy_days")
        k = np.isfinite(v).all(1)
        d = v[k, 1] - v[k, 0]
        lo, hi = interval(d, block[k])
        add("M6", c, "days with at least 20 mm, CHELSA minus stations", hi < 0, stations=k.sum(), observed=v[k, 0].mean(), chelsa=v[k, 1].mean(),
            era5=v[k, 2].mean(), value=d.mean(), low=lo, high=hi)
        r = ratio(z, "rain", use, block)
        add("M7", c, "error of annual rain, CHELSA over ERA5", r["value"] <= 0.75 and r["high"] < 1, **r)
        z["temp_sd"] = z["temp"]
        r = ratio(z, "temp_sd", use, block)
        add("M8", c, "error of temperature SD between years, CHELSA over ERA5", r["value"] >= 0.9, **r)
        if c == "FRM":
            r = ratio(z, "warm_days", flat & (g.coast_km <= 10).to_numpy(), block)
            add("M9", c, "error of warm days, CHELSA over ERA5, flat coast", r["value"] >= 0.9 if "value" in r else None, **r)
    save("method-tests", rows)
    print(pd.DataFrame(rows).drop(columns=["quantity"]).round(3).to_string())


def fault(s):
    """M10. Height correction and rain factor in autumn 2016 against other years."""
    days = pd.date_range("2016-09-03", "2016-12-22").difference(pd.to_datetime(["2016-09-04", "2016-09-05", "2016-09-06", "2016-09-09"]))
    rows = []
    for c in ALL:
        g = s[s.country == c].reset_index(drop=True)
        x = raw(c, s)[:, 1:3]
        large = (abs(g.gap) >= 300).to_numpy()
        for y in range(1990, 2020):
            k = np.isin(DATES, pd.to_datetime([f"{y}-{d:%m-%d}" for d in days]))
            r = dict(region=c, year=y, stations=large.sum(), rain_factor=x[:, 0, 3][:, k].sum() / x[:, 1, 3][:, k].sum())
            if large.sum() >= 5:
                for i, v in [(1, "tasmin"), (2, "tasmax")]:
                    d = (x[:, 0, i] - x[:, 1, i])[large][:, k].mean(1)
                    r[f"lapse_{v}"] = (d @ g.gap[large]) / (g.gap[large] @ g.gap[large]) * 1000
            rows.append(r)
    save("fault", rows)
    t = pd.DataFrame(rows).set_index("year")
    for c, q in t.groupby("region"):
        q = q.drop(columns="region")
        print(c, "2016 over 2015 and 2017\n", (q.loc[2016] / q.loc[[2015, 2017]].mean()).round(2).to_dict(), "rain factor 2016", round(q.rain_factor[2016], 2),
              "others", q.rain_factor.drop(2016).min().round(2), q.rain_factor.drop(2016).max().round(2))


def carried(t):
    """T1 and T2: order of products and safety of the earlier choice."""
    order, choice = [], []
    e = t[t.measure.isin(MEASURES)].pivot(index=["region", "measure"], columns="product", values="error")
    for a in OLD:
        for b in NEW:
            for name in measures(b):
                u, v = e.loc[a, name], e.loc[b, name]
                order.append(dict(old=a, new=b, measure=name, rank=u.corr(v, method="spearman"), best_old=u.idxmin(), best_new=v.idxmin()))
    free = e.drop(columns="EOBS")
    for b in NEW:
        for name in measures(b):
            # Errors in the two old regions are put on one scale before averaging.
            u = sum(free.loc[a, name] / free.loc[a, name].min() for a in OLD) / 2
            pick = u.idxmin()
            v = free.loc[b, name]
            choice.append(dict(new=b, measure=name, chosen=pick, error=v[pick], best=v.idxmin(), best_error=v.min(), excess_pct=100 * (v[pick] / v.min() - 1),
                               holds=v[pick] <= 1.1 * v.min()))
    save("transfer-order", order)
    save("transfer-choice", choice)
    print(pd.DataFrame(order).groupby(["old", "new"])["rank"].agg(["mean", "median"]).round(2))
    print(pd.DataFrame(choice).round(2).to_string())


def averages_model(s):
    """T5: predict each measure from observed averages, trained elsewhere or inside the region."""
    z = {c: panel(c, s) for c in ALL}
    rows = []

    def table(c, name):
        v = statistic(z[c], name)[:, 0]
        ok = np.isfinite(z[c][name]).all(1)[:, None].astype(float)
        t, r = [summarise(z[c][k], "mean", ok)[:, 0] for k in ("midpoint", "rain")]
        k = np.isfinite(v)
        return v[k], design(t[k], r[k], True), s[s.country == c].block.to_numpy()[k], statistic(z[c], name)[k], t[k]

    for b in NEW:
        for name in measures(b):
            old = [table(a, name) for a in OLD]
            beta = np.linalg.lstsq(np.concatenate([o[1] for o in old]), np.concatenate([o[0] for o in old]), rcond=None)[0]
            v, x, block, full, t = table(b, name)
            away = x @ beta
            inside = np.array([x[i] @ np.linalg.lstsq(x[block != block[i]], v[block != block[i]], rcond=None)[0] for i in range(len(v))])
            low, high = np.concatenate([o[4] for o in old]).min(), np.concatenate([o[4] for o in old]).max()
            ea, ei, ec = abs(away - v), abs(inside - v), abs(full[:, 1] - v)
            lo, hi = interval(ea, block, ei)
            rows.append(dict(region=b, measure=name, stations=len(v), warmer_than_training=(t > high).mean(), observed=v.mean(), trained_elsewhere=away.mean(),
                             error_elsewhere=ea.mean(), error_inside=ei.mean(), error_chelsa=ec.mean(), ratio=ea.mean() / ei.mean(), low=lo, high=hi,
                             holds=ea.mean() <= 1.25 * ei.mean()))
    save("transfer-averages", rows)
    print(pd.DataFrame(rows).round(2).to_string())


def pairs(s, omit=(FAULT,), rules=None, only=None):
    """T3 and T4 with the Session 15 functions, one region at a time."""
    real, scores, listing = [], [], []
    rules = rules or {"main": {}, "strict": dict(temp=0.25, rain=0.03), "loose": dict(temp=1, rain=0.1)}
    for c in ALL:
        g = s[s.country == c].reset_index(drop=True)
        z = panel(c, s, 6, omit)
        if only is not None:
            for v in z.values():
                v[~g.station.isin(only[c]).to_numpy()] = np.nan
        fifteen_scores.GROUPS = {c: pd.Series(np.ones(len(g), bool))}
        fifteen_scores.BLOCK = g.block.to_numpy()
        fifteen_scores.MEASURES = {k: MEASURES[k] for k in measures(c)}
        for tag, rule in rules.items():
            q = match(z, g.country.to_numpy(), g.height.to_numpy(), g[["lat", "lon"]].to_numpy(), **rule)
            a, b = fifteen_scores.assess(z, q, tag, square=c != "NLD")
            real += a
            scores += b
            if tag == "main":
                q["a"], q["b"] = g.station.to_numpy()[q.a], g.station.to_numpy()[q.b]
                listing.append(q)
            print(c, tag, len(q), flush=True)
    return pd.DataFrame(real), pd.DataFrame(scores), pd.concat(listing)


def events(s):
    """T6 with the Session 15 chance test."""
    f = fifteen_scores
    parts = []
    original = f.save
    for c in ALL:
        g = s[s.country == c].reset_index(drop=True)
        x, _ = complete_years(raw(c, s), (FAULT,))
        f.SITES, f.COUNTRY, f.GROUPS = g, g.country.to_numpy(), {c: pd.Series(np.ones(len(g), bool))}
        f.save = lambda name, rows: parts.append(pd.DataFrame(rows))
        f.chance(x)
    f.save = original
    t = pd.concat(parts)
    save("events", t)
    q = t[t["product"] == "CHELSA"].pivot(index="event", columns="country", values=["detection", "chance"])
    print(q.round(2).to_string())


def hours(s):
    """German errors before and after the change of observation hours in 2001."""
    z = panel("DEC", s)
    rows = []
    for name in ("frost_days", "warm_days", "midpoint", "temp", "rain"):
        for tag, k in [("1990-2000", slice(0, 11)), ("2001-2019", slice(11, 30))]:
            v = z[name][:, :3, k]
            ok = np.isfinite(v).all(1)
            keep = ok.sum(1) >= 8
            for j in (1, 2):
                d = np.nanmean(v[keep, j] - v[keep, 0], 1)
                rows.append(dict(measure=name, period=tag, product=NAMES[j], stations=keep.sum(), bias=d.mean()))
    save("german-hours", rows)
    print(pd.DataFrame(rows).pivot(index=["measure", "product"], columns="period", values="bias").round(2))


def steady(s):
    """Stations without a sudden shift of at least 0.5 degC in minimum or maximum."""
    b = pd.read_csv(OUT / "breaks.csv", dtype={"station": str})
    bad = b[b.variable.isin(["tasmin", "tasmax"]) & (b.flagged == 1) & (b["shift"].abs() >= 0.5)]
    return {c: set(s[s.country == c].station) - set(bad[bad.region == c].station) for c in ALL}


def main():
    s = stations()
    print(s.groupby("country").gap.describe().round(0))
    five = validate(s, 6, (FAULT,), "main")
    two = validate(s, 3, (FAULT,), "CHELSA-ERA5 table")
    clean = steady(s)
    extra = [validate(s, 6, (), "with 2016"), validate(s, 6, (FAULT, *FLAGGED), "omit flagged years"), validate(s, 6, (FAULT,), "without shifted stations", clean)]
    save("validation", five)
    save("validation-two", two)
    save("validation-sensitivity", pd.concat(extra))
    print(five.groupby("region").stations.max(), two.groupby("region").stations.max())
    fault(s)
    method(s)
    carried(five)
    averages_model(s)
    real, scores, listing = pairs(s)
    save("pairs", listing)
    save("pair-real", real)
    save("pair-scores", scores)
    a, b, _ = pairs(s, (), {"main": {}})
    c, d, _ = pairs(s, rules={"main": {}}, only=clean)
    save("pair-sensitivity", pd.concat([b.assign(case="with 2016"), d.assign(case="without shifted stations")]))
    save("pair-real-sensitivity", pd.concat([a.assign(case="with 2016"), c.assign(case="without shifted stations")]))
    hours(s)
    events(s)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        globals()[sys.argv[1]](stations())
    else:
        main()
