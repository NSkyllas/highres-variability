"""Which product can be trusted for what, how certain is it, and where does the error come from?"""

from pathlib import Path
import sys

import numpy as np
import pandas as pd

from . import sixteen
from .contrast_scores import year_weights
from .coverage_score import km, sphere
from .fifteen import design
from .fourteen import shifted_days
from .seventeen_archive import CACHE
from .sixteen import ALL, FAULT, FLAGGED, NAMES, YEAR, complete_years, draws, raw, stations, statistic, steady, values
from .ten import DATES, FIELDS, calculate as annual
from .thirteen import scan
from .thirteen_scores import match as overlap

OUT = Path("results/session-17")
SOURCES = [*NAMES, "Step"]  # Step: ERA5 with a fixed height correction and CHELSA's monthly rain totals
FAMILY = ["CHELSA", "ERA5", "Land", "AgERA5"]
CI = [0.025, 0.975]
# measure: (label, distribution type, unit)
MEASURES = {
    "midpoint": ("Average temperature", "Exposure", "°C"),
    "rain": ("Annual rain", "Exposure", "mm"),
    "temp_sd": ("Temperature SD", "Exposure", "°C"),
    "rain_sd": ("Rainfall SD", "Exposure", "mm"),
    "daily_change": ("Daily temperature change", "Daily weather", "°C"),
    "wet_days": ("Wet days", "Daily weather", "days"),
    "heavy_days": ("Days of at least 20 mm", "Daily weather", "days"),
    "frost_days": ("Frost days", "Daily weather", "days"),
    "warm_days": ("Days of at least 25 °C", "Daily weather", "days"),
    "wettest_day": ("Wettest day", "Exposure", "mm"),
    "dry_spell": ("Longest dry spell", "Exposure", "days"),
    "dry14": ("Dry spells of 14 days", "Events", "spells"),
    "dry_persistence": ("7-day dry spells reaching 14", "Events", "share"),
    "frost_spell": ("Longest frost spell", "Exposure", "days"),
    "late_frost": ("Frost after warming", "Joint conditions", "share"),
    "hot_dry": ("Hot, dry days", "Joint conditions", "days"),
    "window14": ("14-day favourable window", "Joint conditions", "share"),
}
NEEDS_MEAN = ["temp_sd", "daily_change", "late_frost", "window14"]
NOT_YEARLY = ["temp_sd", "rain_sd", "dry_persistence"]
RANK = {"use": 3, "use with care": 2, "don't use": 1, "untested": 0}


def save(name, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.6g")


def measures(c):
    return [m for m in MEASURES if c != "FRM" or m not in NEEDS_MEAN]


def gaps(s):
    """ERA5's own surface height minus station height."""
    return np.load(sixteen.CACHE / "era5-height.npy") - s.height.to_numpy()


MONTH = DATES.month.to_numpy() - 1
YM = YEAR * 12 + MONTH


def month_sums(a):
    """Sum over the last axis by calendar month of each year, missing if any day is missing."""
    first = np.flatnonzero(DATES.day == 1)
    return np.add.reduceat(a, first, axis=-1)


def slopes(s):
    """One height slope per calendar month from all regions, in degC per m."""
    path = CACHE / "slopes.npy"
    if path.exists():
        return np.load(path)
    top, bottom, g = np.zeros(12), np.zeros(12), gaps(s)
    for c in ALL:
        k = (s.country == c).to_numpy()
        x, _ = complete_years(raw(c, s), (FAULT,))
        d = (x[:, 1, 1:3] - x[:, 2, 1:3]).mean(1)
        for m in range(12):
            q = d[:, MONTH == m]
            ok = np.isfinite(q)
            top[m] += (np.nan_to_num(q) * g[k][:, None]).sum()
            bottom[m] += (ok * g[k][:, None] ** 2).sum()
    np.save(path, top / bottom)
    return top / bottom


def daily(c, s):
    """Six matched sources and the constructed step, on complete years without 2016."""
    x, _ = complete_years(raw(c, s), (FAULT,))
    e, k = x[:, 2], (s.country == c).to_numpy()
    step = e.copy()
    step[:, :3] += (gaps(s)[k][:, None] * slopes(s)[MONTH][None]).astype("f4")[:, None]
    pc, pe = month_sums(x[:, 1, 3].astype(float)), month_sums(e[:, 3].astype(float))
    with np.errstate(invalid="ignore", divide="ignore"):
        f = np.where(pe > 0, pc / pe, np.where(np.isfinite(pe), 1.0, np.nan))
    step[:, 3] = e[:, 3] * f[:, YM]
    return np.concatenate([x, step[:, None]], 1)


def panel(c, s):
    path = CACHE / f"yearly-{c}.npz"
    if not path.exists():
        np.savez_compressed(path, **values(daily(c, s)))
    with np.load(path) as f:
        return {k: f[k].astype(float) for k in f.files}


def skill(e, alt, w):
    """One minus the ratio of mean errors, with a block-bootstrap interval."""
    with np.errstate(invalid="ignore", divide="ignore"):
        b = 1 - (w @ e) / (w @ alt)
    return 1 - e.mean() / alt.mean(), *np.nanquantile(b[w.sum(1) > 0], CI)


def leave_block(v, block, x=None):
    """Prediction from other blocks: their mean, or a linear model in x."""
    out = np.empty(len(v))
    for b in np.unique(block):
        k = block == b
        out[k] = v[~k].mean() if x is None else x[k] @ np.linalg.lstsq(x[~k], v[~k], rcond=None)[0]
    return out


def judge(z, name, g, c, products=NAMES[1:]):
    """Scores and raw labels for amount, pattern and years. `z` holds station x source x year."""
    block, rows = g.block.to_numpy(), []
    v = statistic(z, name)
    k = np.isfinite(v).all(1)
    enough = k.sum() >= 20 and len(np.unique(block[k])) >= 8
    base = dict(region=c, measure=name, stations=k.sum(), blocks=len(np.unique(block[k])))
    if k.sum() < 5:
        return [dict(**base, use=u, product=p, label="untested") for u in ("amount", "pattern", "years") for p in products]
    v, b = v[k], block[k]
    w = draws(b)
    o = v[:, 0]
    away = abs(leave_block(o, b) - o)
    flat = abs(o - o.mean())
    # Averages on the same years as the measure itself.
    ok = np.isfinite(z[name]).all(1)[k]
    t, r = [np.array([q[i, 0, ok[i]].mean() for i in range(len(o))]) for q in (z["midpoint"][k], z["rain"][k])]
    trivial = name in ("midpoint", "rain")
    pred = None if trivial else leave_block(o, b, design(t, r, c != "NLD"))
    model = None if trivial else abs((pred - pred.mean()) - (o - o.mean()))
    if name not in NOT_YEARLY:
        a = np.where(ok[:, None], z[name][k], np.nan)
        a = a - np.nanmean(a, 2, keepdims=True)
        none = np.nanmean(abs(a[:, 0]), 1)
    for p in products:
        j = SOURCES.index(p)
        d = v[:, j] - o
        e = abs(d)
        s, lo, hi = skill(e, away, w)
        rel = abs(d.mean()) if name == "midpoint" else abs(d.mean()) / abs(o.mean())
        strict, loose = (0.5, 1.0) if name == "midpoint" else (0.10, 0.25)
        label = "use" if lo > 0 and rel <= strict else "use with care" if s > 0 and rel <= loose else "don't use"
        rows.append(dict(**base, use="amount", product=p, observed=o.mean(), bias=d.mean(), relative_bias=rel, error=e.mean(), alternative=away.mean(),
                         skill=s, low=lo, high=hi, label=label if enough else "untested"))
        e = abs(d - d.mean())
        s, lo, hi = skill(e, flat, w)
        rec = dict(**base, use="pattern", product=p, observed=o.std(ddof=1), error=e.mean(), alternative=flat.mean(), skill=s, low=lo, high=hi,
                   rank=pd.Series(o).corr(pd.Series(v[:, j]), method="spearman"))
        best = lo > 0
        if not trivial:
            s2, lo2, hi2 = skill(e, model, w)
            rec.update(averages_error=model.mean(), averages_skill=s2, averages_low=lo2, averages_high=hi2)
            best = best and lo2 > 0
        rows.append(dict(**rec, label="untested" if not enough else "use" if best else "use with care" if lo > 0 else "don't use"))
        if name in NOT_YEARLY:
            rows.append(dict(**base, use="years", product=p, label="untested"))
            continue
        e = np.nanmean(abs(a[:, j] - a[:, 0]), 1)
        s, lo, hi = skill(e, none, w)
        with np.errstate(invalid="ignore", divide="ignore"):
            cor = np.nansum(a[:, j] * a[:, 0], 1) / np.sqrt(np.nansum(a[:, j] ** 2, 1) * np.nansum(a[:, 0] ** 2, 1))
        cor = np.nanmean(cor)
        rows.append(dict(**base, use="years", product=p, observed=none.mean(), error=e.mean(), alternative=none.mean(), skill=s, low=lo, high=hi, r=cor,
                         label="untested" if not enough else "use" if lo > 0 and cor >= 0.7 else "use with care" if lo > 0 else "don't use"))
    return rows


def paired(z, name, g, use, best, other):
    """Interval of the difference in error between two products, for the equivalence statement."""
    v = statistic(z, name)
    k = np.isfinite(v).all(1)
    i, j = SOURCES.index(best), SOURCES.index(other)
    if use == "years":
        a = np.where(np.isfinite(z[name]).all(1)[:, None], z[name], np.nan)[k]
        a = a - np.nanmean(a, 2, keepdims=True)
        e = [np.nanmean(abs(a[:, q] - a[:, 0]), 1) for q in (i, j)]
    else:
        d = v[k] - v[k][:, :1]
        d = d - d.mean(0) if use == "pattern" else d
        e = [abs(d[:, q]) for q in (i, j)]
    w = draws(g.block.to_numpy()[k])
    w = w[w.sum(1) > 0]
    return np.quantile((w @ (e[1] - e[0])) / w.sum(1), CI)


PERCENT_ONLY = [*NOT_YEARLY, "late_frost", "window14"]  # No yearly value, or an event that happens or not in a year
SMALL, LARGE = 0.5, 1.0


def size(ratio):
    return "small" if ratio <= SMALL else "moderate" if ratio <= LARGE else "large"


def amount_rows(z, name, g, c, products=NAMES[1:]):
    """How large is the error against the variation between years, and does it beat the regional average?"""
    v = statistic(z, name)
    k = np.isfinite(v).all(1)
    block = g.block.to_numpy()[k]
    if k.sum() < 20 or len(np.unique(block)) < 8:
        return []
    v, w = v[k], draws(block)
    o, away = v[:, 0], abs(leave_block(v[:, 0], block) - v[:, 0])
    sd = None
    if name not in PERCENT_ONLY:
        ok = np.isfinite(z[name]).all(1)[k]
        sd = np.nanstd(np.where(ok, z[name][k, 0], np.nan), 1, ddof=1)
    rows = []
    for p in products:
        d = v[:, SOURCES.index(p)] - o
        s, lo, hi = skill(abs(d), away, w)
        row = dict(region=c, measure=name, product=p, stations=k.sum(), observed=o.mean(), bias=d.mean(), error=abs(d).mean(), percent=100 * abs(d).mean() / abs(o.mean()), guess_error=away.mean(),
                   skill=s, skill_low=lo, skill_high=hi, better="yes" if lo > 0 else "no" if hi < 0 else "unclear", size="percentage only")
        if sd is not None:
            q = np.quantile((w @ abs(d)) / (w @ sd), CI)
            row.update(yearly_sd=sd.mean(), ratio=abs(d).mean() / sd.mean(), ratio_low=q[0], ratio_high=q[1], size=size(abs(d).mean() / sd.mean()))
        rows.append(row)
    return rows


def amount(s):
    """The amount labels of all products, with the two sensitivity checks."""
    rows, clean = [], steady(s)
    for c in ALL:
        z, g = panel(c, s), s[s.country == c].reset_index(drop=True)
        cases = [z, subset(z, FLAGGED), subset(z, keep=g.station.isin(clean[c]).to_numpy())]
        for name in measures(c):
            t = [amount_rows(q, name, g, c) for q in cases]
            for i, row in enumerate(t[0]):
                other = [q[i] for q in t[1:] if q]
                rows.append(dict(**row, size_stable=all(q["size"] == row["size"] for q in other), better_stable=all(q["better"] == row["better"] for q in other)))
    t = pd.DataFrame(rows)
    lowest = t[t["product"] != "EOBS"].groupby(["region", "measure"]).error.transform("min")
    t["best"] = (t.error == lowest.reindex(t.index)) & (t["product"] != "EOBS")
    save("amount", t.to_dict("records"))
    b = t[t.best]
    print(pd.crosstab(b["size"], b.better).to_string())
    print(b[["region", "measure", "product", "error", "yearly_sd", "ratio", "percent", "size", "better", "size_stable", "better_stable"]].round(2).to_string())


def subset(z, years=(), keep=None):
    out = {k: v.copy() for k, v in z.items()}
    for v in out.values():
        v[..., list(years)] = np.nan
        if keep is not None:
            v[~keep] = np.nan
    return out


SIMILAR = {"real and recovered": "use", "real, recovery uncertain": "use with care", "real but missed": "don't use",
           "mostly noise": "untested", "too little data": "untested"}


def similar():
    """Session 16 labels for places with similar averages, lowered when they fail without shifted stations."""
    q = pd.read_csv("results/session-16/pair-scores.csv").query("rule=='main'")
    t = pd.read_csv("results/session-16/pair-sensitivity.csv").query("case=='without shifted stations'").set_index(["country", "measure", "product"])
    rows = []
    for r in q.itertuples():
        raw_label = label = SIMILAR[r.label]
        if label == "use":
            u = t.loc[(r.country, r.measure, r.product)]
            if u.label != "real and recovered" and u.pairs >= 20 and u.separate >= 8:
                label = "use with care"
        rows.append(dict(region=r.country, measure=r.measure, use="similar places", product=r.product, stations=np.nan, error=r.error, alternative=r.averages_error,
                         skill=r.skill_averages, low=r.skill_averages_low, high=r.skill_averages_high, raw=raw_label, label=label, note=r.label))
    return rows


def labels(s):
    z, rows = {c: panel(c, s) for c in ALL}, []
    clean = steady(s)
    for c in ALL:
        g = s[s.country == c].reset_index(drop=True)
        cases = {"main": z[c], "years": subset(z[c], FLAGGED), "stations": subset(z[c], keep=g.station.isin(clean[c]).to_numpy())}
        for name in measures(c):
            t = {k: pd.DataFrame(judge(q, name, g, c)) for k, q in cases.items()}
            m = t["main"].rename(columns={"label": "raw"})
            m["label"] = m.raw
            for case in ("years", "stations"):
                m[f"without_{case}"] = t[case].label
                m.loc[(m.raw == "use") & ~t[case].label.isin(["use", "untested"]), "label"] = "use with care"
            rows.append(m)
        print(c, flush=True)
    t = pd.concat([*rows, pd.DataFrame(similar())], ignore_index=True)
    save("scores", t)
    recommend(t, z, s)


def recommend(t, z, s):
    rows = []
    for (c, name, use), q in t[t["product"] != "EOBS"].groupby(["region", "measure", "use"], sort=False):
        q = q[q.label != "untested"]
        if not len(q):
            continue
        q = q.assign(order=q.label.map(RANK)).sort_values(["error"])
        best = q.iloc[0] if use != "similar places" else q.sort_values(["order", "error"], ascending=[False, True]).iloc[0]
        same = []
        if use != "similar places":
            g = s[s.country == c].reset_index(drop=True)
            for p in q["product"].iloc[1:]:
                lo, hi = paired(z[c], name, g, use, best["product"], p)
                if lo <= 0:
                    same.append(p)
        rows.append(dict(region=c, measure=name, use=use, label=best.label, product=best["product"], equivalent=" ".join(same), error=best.error,
                         alternative=best.alternative, skill=best.skill, relative_bias=best.relative_bias if use == "amount" else np.nan, r=best.r if use == "years" else np.nan))
    r = pd.DataFrame(rows).set_index(["region", "measure", "use"])
    full = pd.MultiIndex.from_product([ALL, MEASURES, ["amount", "pattern", "years", "similar places"]], names=r.index.names)
    r = r.reindex(full)
    r["label"] = r.label.fillna("untested")
    r["type"] = [MEASURES[m][1] for m in r.index.get_level_values(1)]
    save("recommendations", r.reset_index())
    print(r.groupby(["region", "use"]).label.value_counts().unstack().to_string())


def uncertainty(s):
    rows, w3 = [], year_weights(n=2000)
    clean = steady(s)
    for c in ALL:
        z, g = panel(c, s), s[s.country == c].reset_index(drop=True)
        xyz = sphere(g.lon, g.lat)
        dist = km(np.linalg.norm(xyz[:, None] - xyz[None], axis=2))
        near = (dist <= 25) & (abs(g.height.to_numpy()[:, None] - g.height.to_numpy()) <= 100) & np.triu(np.ones_like(dist, bool), 1)
        for name in measures(c):
            v = statistic(z, name)
            k = np.isfinite(v).all(1)
            o, f = v[k, 0], v[k][:, [NAMES.index(p) for p in FAMILY]]
            ok = np.isfinite(z[name]).all(1)[k]
            if name in ("temp_sd", "rain_sd", "dry_persistence"):
                year_half = np.nan
            else:
                y = np.where(ok, z[name][k, 0], 0)
                y = y - np.where(ok, (y.sum(1) / ok.sum(1))[:, None], 0)
                q = (w3 @ y.T) / np.maximum(w3 @ ok.T.astype(float), 1)
                year_half = np.ptp(np.quantile(q.mean(1), CI)) / 2
            w = draws(g.block.to_numpy()[k])
            w = w[w.sum(1) > 0]
            station_half = np.ptp(np.quantile((w @ o) / w.sum(1), CI)) / 2
            keep = g.station.isin(clean[c]).to_numpy()[k]
            i, j = np.where(near[np.ix_(k, k)])
            rows.append(dict(region=c, measure=name, stations=k.sum(), observed=o.mean(), years=year_half, station_sample=station_half,
                             shifted_stations=abs((f[keep, 0] - o[keep]).mean() - (f[:, 0] - o).mean()) if keep.sum() >= 20 else np.nan,
                             near_pairs=len(i), near_difference=np.median(abs(o[i] - o[j])) if len(i) >= 5 else np.nan,
                             product_range=np.ptp(f.mean(0)), shared_error=f.mean() - o.mean(), eobs_error=v[k, 5].mean() - o.mean(),
                             outside_family=((o < f.min(1)) | (o > f.max(1))).mean(), same_direction=bool((np.sign(f.mean(0) - o.mean()) == np.sign(f.mean() - o.mean())).all())))
    save("uncertainty", rows)
    t = pd.DataFrame(rows)
    print(t.round(3).to_string())


def steps(s):
    rows = []
    for c in ALL:
        z, g = panel(c, s), s[s.country == c].reset_index(drop=True)
        for name in measures(c):
            v = statistic(z, name)
            k = np.isfinite(v).all(1)
            r = dict(region=c, measure=name, stations=k.sum(), observed=v[k, 0].mean())
            for p in ("ERA5", "Step", "CHELSA"):
                d = v[k, SOURCES.index(p)] - v[k, 0]
                r |= {f"{p}_error": abs(d).mean(), f"{p}_bias": d.mean()}
            rows.append(r)
    save("chelsa-steps", rows)
    print("slopes", (1000 * slopes(s)).round(2))
    print(pd.DataFrame(rows).round(2).to_string())


def hit_rates(o, p, valid):
    """Share of hot station days also hot in each product, and after shifting product years."""
    hot = o & valid
    direct = (hot[:, None] & p).sum(-1).sum(0) / hot.sum()
    chance = []
    for k in range(1, 30, 4):
        ix = shifted_days(k)
        both = valid & valid[:, ix]
        q = o & both
        chance.append((q[:, None] & p[..., ix]).sum(-1).sum(0) / q.sum())
    return direct, np.mean(chance, 0)


def spells(o, p):
    """Detection of runs of at least five days at or above 25 after thresholds are moved to 25."""
    n = p.shape[1]

    def lists(a):
        e, off = scan(a, "heatwave")
        return [t[(t["flags"] & 3) == 0] for t in np.split(e, off[1:-1])]

    def count(q):
        a, b = lists(np.where(np.isfinite(q[:, 0]), o, np.nan)), lists(q.reshape(-1, q.shape[-1]))
        hits = np.array([[len(overlap(a[i], b[i * n + j])[0]) for j in range(n)] for i in range(len(a))]).sum(0)
        return hits, sum(map(len, a))

    h, t = count(p)
    sh = [count(np.where(np.isfinite(o)[:, None], p[..., shifted_days(k)], np.nan)) for k in range(1, 30, 4)]
    return h / max(t, 1), sum(a for a, _ in sh) / max(sum(b for _, b in sh), 1), t


def heat(s):
    rows, warm = [], np.isin(DATES.month, range(4, 10))
    for c in ALL:
        x, _ = complete_years(raw(c, s), (FAULT,))
        x = x[np.isfinite(x[:, 0, 2]).any(1), :, 2]
        q = np.nanquantile(x[..., warm], 0.9, axis=-1)
        valid = np.isfinite(x[:, 0])
        for rule, thr in [("25 °C", np.full(q.shape, 25.0)), ("station's local", np.repeat(q[:, :1], 6, 1)), ("own local", q)]:
            y = (x - thr[..., None] + 25).astype("f4")
            a = y >= 25
            d, ch = hit_rates(a[:, 0], a[:, 1:], valid)
            sd, sch, n = spells(y[:, 0], y[:, 1:])
            years = valid.sum() / 365.25
            for j, p in enumerate(NAMES[1:]):
                rows.append(dict(region=c, rule=rule, product=p, stations=len(x), threshold=thr[:, 0].mean(), product_threshold=thr[:, j + 1].mean(),
                                 observed_days=a[:, 0].sum() / years, product_days=a[:, j + 1].sum() / years, detected=d[j], chance=ch[j],
                                 spells=n, spell_detected=sd[j], spell_chance=sch[j]))
        print(c, flush=True)
    save("heat", rows)
    t = pd.DataFrame(rows)
    print(t[t["product"].isin(["CHELSA", "ERA5"])].round(2).to_string())


SEASON_KEYS = {"temp": "Average temperature", "rain": "Rain", "frost": "Frost days", "summer": "Days above 25 °C", "rx1": "Wettest day", "dry": "Longest dry spell"}


def windows(s):
    """Terrain bands and seasons, descriptive."""
    rows, col = [], {k: i for i, k in enumerate(FIELDS)}
    bands = [("below 500 m", -99, 500), ("500-1,000 m", 500, 1000), ("from 1,000 m", 1000, 9999)]

    def add(kind, part, c, name, a):
        """a: station x source x year"""
        ok = np.isfinite(a).all(1)
        k = ok.sum(1) >= 20
        if k.sum() < 5:
            return
        a = np.where(ok[:, None], a, np.nan)[k]
        m = np.nanmean(a, 2)
        d = a - m[..., None]
        for j, p in enumerate(NAMES[1:], 1):
            e, n = np.nanmean(abs(d[:, j] - d[:, 0])), np.nanmean(abs(d[:, 0]))
            rows.append(dict(split=kind, part=part, region=c, measure=name, product=p, stations=k.sum(), observed=m[:, 0].mean(), bias=(m[:, j] - m[:, 0]).mean(),
                             error=abs(m[:, j] - m[:, 0]).mean(), years_skill=1 - e / n if n > 0 else np.nan))

    for c in ALL:
        z, g = panel(c, s), s[s.country == c].reset_index(drop=True)
        for band, lo, hi in bands:
            k = g.height.between(lo, hi, inclusive="left").to_numpy()
            for name in measures(c):
                if name not in NOT_YEARLY and k.sum() >= 5:
                    add("terrain", band, c, name, z[name][k][:, :6])
        x, good = complete_years(raw(c, s), (FAULT,))
        a = np.concatenate([annual(x[i : i + 32].reshape(-1, 4, len(DATES)), aggregate=False) for i in range(0, len(x), 32)]).reshape(len(x), 6, len(FIELDS), 30)
        for w in ("djf", "mam", "jja", "son"):
            use = good.copy()
            if w == "djf":  # December belongs to the previous year
                use[:, 1:] &= good[:, :-1]
                use[:, 0] = False
            for key in SEASON_KEYS:
                add("season", w, c, key, np.where(use[:, None], a[:, :, col[w, key]], np.nan))
    save("terrain-seasons", rows)


def main():
    s = stations()
    labels(s)
    amount(s)
    uncertainty(s)
    steps(s)
    heat(s)
    windows(s)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for name in sys.argv[1:]:
            globals()[name](stations())
    else:
        main()
