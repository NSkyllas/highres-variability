"""Does our archive behave as the published CHELSA method implies, and does that explain the errors?"""

from pathlib import Path

import numpy as np
import pandas as pd

from .contrast_scores import year_weights
from .fourteen_scores import FLAGGED
from .product_scores import SITES, intervals
from .thirteen import CACHE, DATES, scan

OUT = Path("results/synthesis-a")
FAULT = 26  # 2016, see fault()
SUFFIX = ""
YEAR = DATES.year.to_numpy() - 1990
MONTH = DATES.month.to_numpy()
YM = YEAR * 12 + MONTH - 1
CHE = (SITES.country == "CHE").to_numpy()
NLD = ~CHE
BLOCK = SITES.block.to_numpy()
HEIGHT = SITES.height.to_numpy(float)
GAP = SITES.coarse_minus_station.to_numpy(float)  # surrounding quarter-degree mean minus station
LOW, HIGH = GAP >= 300, GAP <= -300
COUNTRIES = {"NLD": NLD, "CHE": CHE}


def save(name, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{name}{SUFFIX}.csv", index=False, float_format="%.6g")


def load():
    """Station, CHELSA and ERA5 as site x source x day, on years complete in all twelve series."""
    x = {v: np.array(np.load(CACHE / f"{v}.npy", mmap_mode="r").reshape(len(SITES), 6, -1)[:, :3]) for v in ("tas", "tasmin", "tasmax", "pr")}
    ok = np.logical_and.reduce([np.isfinite(a).all(1) for a in x.values()])
    good = np.stack([ok[:, YEAR == y].all(1) for y in range(30)], 1)
    good[good.sum(1) < 20] = False
    for a in x.values():
        a[np.broadcast_to(~good[:, None, YEAR], a.shape)] = np.nan
    return x, good


def slopes(y, h):
    """Least-squares slope per column of y (site x day) against h, ignoring missing sites."""
    ok = np.isfinite(y) & np.isfinite(h)[:, None]
    n = ok.sum(0)
    a, b = np.where(ok, h[:, None], 0), np.where(ok, y, 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ma, mb = a.sum(0) / n, b.sum(0) / n
        u, v = np.where(ok, a - ma, 0), np.where(ok, b - mb, 0)
        s = (u * v).sum(0) / (u**2).sum(0)
        r2 = (u * v).sum(0) ** 2 / ((u**2).sum(0) * (v**2).sum(0))
    few = n < 20
    return np.where(few, np.nan, s), np.where(few, np.nan, r2)


def yearmean(a):
    return np.stack([a[..., YEAR == y].mean(-1) for y in range(30)], -1)


def fault(x, good):
    """Days on which the implied Swiss lapse rate is far outside its normal range."""
    use = CHE & good.any(1)
    rows = {}
    for v in ("tas", "tasmin", "tasmax"):
        d = x[v][:, 1] - x[v][:, 2]
        rows[v], _ = slopes(d[use], GAP[use] / 1000)
        for name, g in [("below", use & LOW), ("above", use & HIGH), ("dutch", NLD & good.any(1))]:
            for j, p in [(1, "chelsa"), (2, "era5")]:
                rows[f"{v}_{name}_{p}_error"] = np.nanmean((x[v][:, j] - x[v][:, 0])[g], 0)
    t = pd.DataFrame(rows, index=DATES)
    # Normal days span about 3 to 6.5 degC per km.
    odd = ((t[["tas", "tasmin", "tasmax"]] > 8) | (t[["tas", "tasmin", "tasmax"]] < 0)).any(axis=1)
    save("suspect-days", t[odd].reset_index(names="date"))
    span = t["2016-09-03":"2016-12-22"]
    save("fault-2016", [dict(period="3 Sep-22 Dec", year=y, **t[f"{y}-09-03":f"{y}-12-22"].mean()) for y in range(1990, 2020)])
    print("suspect days", odd.groupby(DATES.year).sum().loc[lambda q: q > 0].to_dict(), "inside 2016 span", odd[span.index].sum(), "of", len(span))


def fingerprints(x, good):
    use = good.any(1)
    d = {v: x[v][:, 1] - x[v][:, 2] for v in ("tas", "tasmin", "tasmax")}
    rows = []
    for i in np.flatnonzero(use):
        k = np.isfinite(d["tas"][i])
        r = dict(country=SITES.country[i], station=SITES.station[i], height=HEIGHT[i], gap=GAP[i])
        for v in d:
            r["mean_" + v], r["sd_" + v] = d[v][i, k].mean(), d[v][i, k].std()
        for v in ("tasmin", "tasmax"):
            r["r_" + v] = np.corrcoef(d["tas"][i, k], d[v][i, k])[0, 1]
        rows.append(r)
    s = pd.DataFrame(rows)
    save("temperature-correction", s)
    big = s[(s.country == "CHE") & (s.mean_tas.abs() > 1)]
    c = s[(s.country == "CHE")]
    b, r = np.polyfit(c.gap / 1000, c.mean_tas, 1)[0], np.corrcoef(c.gap, c.mean_tas)[0, 1]
    out = [dict(test="F1", quantity="Swiss sites with mean correction above 1 degC", value=len(big))]
    for v in ("tasmin", "tasmax"):
        out += [dict(test="F1", quantity=f"median daily correlation, {v} with tas", value=big["r_" + v].median()),
                dict(test="F1", quantity=f"median absolute difference in mean correction, {v}", value=(big["mean_" + v] - big.mean_tas).abs().median())]
    out += [dict(test="F2", quantity="Swiss slope, degC per km", value=b), dict(test="F2", quantity="Swiss R2", value=r**2)]
    for v in d:
        out.append(dict(test="F2", quantity=f"median absolute Dutch correction, {v}", value=s[s.country == "NLD"]["mean_" + v].abs().median()))

    swiss = CHE & use
    lapse, fit = slopes(d["tas"][swiss], GAP[swiss] / 1000)
    daily = pd.DataFrame(dict(lapse=lapse, r2=fit, month=MONTH, year=YEAR + 1990))
    save("implied-lapse-monthly", daily.groupby("month").agg(mean=("lapse", "mean"), sd=("lapse", "std"), p5=("lapse", lambda v: v.quantile(0.05)), p95=("lapse", lambda v: v.quantile(0.95)), r2=("r2", "median")).reset_index())
    save("implied-lapse-yearly", daily.groupby("year").agg(mean=("lapse", "mean"), days=("lapse", "count")).reset_index())
    out += [dict(test="F3", quantity="slope December-February", value=daily[daily.month.isin([12, 1, 2])].lapse.mean()),
            dict(test="F3", quantity="slope April-September", value=daily[daily.month.between(4, 9)].lapse.mean()),
            dict(test="F3", quantity="day-to-day SD of slope", value=daily.lapse.std()),
            dict(test="F3", quantity="median daily R2 with height", value=daily.r2.median())]

    o, p, e = x["pr"].transpose(1, 0, 2)
    for c, g in COUNTRIES.items():
        g = g & use
        k = np.isfinite(e[g])
        O, P, E = o[g][k], p[g][k], e[g][k]
        out += [dict(test="F4", quantity=f"{c} wet-day agreement CHELSA-ERA5", value=((P >= 1) == (E >= 1)).mean()),
                dict(test="F4", quantity=f"{c} wet-day agreement CHELSA-stations", value=((P >= 1) == (O >= 1)).mean()),
                dict(test="F4", quantity=f"{c} dry ERA5 days (<0.1 mm) wet in CHELSA", value=(P[E < 0.1] >= 1).mean())]
    rows = []
    for i in np.flatnonzero(use):
        wet = (e[i] >= 1) & (p[i] > 0)
        q = pd.DataFrame(dict(r=np.log(p[i][wet] / e[i][wet]), m=YM[wet]))
        n = q.groupby("m").r.agg(["size", "std", "mean"])
        n = n[n["size"] >= 5]
        t = pd.DataFrame(dict(o=o[i], p=p[i], e=e[i], m=YM)).dropna().groupby("m").sum()
        t = t[(t.e > 10) & (t.o > 0) & (t.p > 0)]
        rows.append(dict(country=SITES.country[i], station=SITES.station[i], gap=GAP[i], within=n["std"].median(), between=n["mean"].std(),
                         factor=p[i][good[i][YEAR]].sum() / e[i][good[i][YEAR]].sum(),
                         tracks_gauge=np.corrcoef(np.log(t.p / t.e), np.log(t.o / t.e))[0, 1]))
    q = pd.DataFrame(rows)
    save("rain-factor", q)
    for c, g in q.groupby("country"):
        out += [dict(test="F5", quantity=f"{c} {n}", value=g[k].median()) for k, n in
                [("within", "within-month SD of log ratio"), ("between", "between-month SD of log ratio"), ("factor", "long-term factor"),
                 ("tracks_gauge", "monthly correlation of the factor with stations over ERA5")]]
    save("fingerprints", out)


def interval(a, keep):
    n = int((np.isfinite(a[keep]).sum(1) >= 20).sum())
    low, high = intervals(a[keep].T, BLOCK[keep]) if n >= 5 else (np.nan, np.nan)
    return dict(interval_sites=n, low=low, high=high)


def ratio_draws(total, count, block, n=1000, seed=42):
    """Mean contrast between two kinds of night, pooled over years, for resampled years and blocks.

    total and count are kind x site x year."""
    years = year_weights(n=n, seed=seed)
    b = np.unique(block, return_inverse=True)[1]
    w = np.random.default_rng(seed + 1).multinomial(b.max() + 1, np.ones(b.max() + 1) / (b.max() + 1), n)[:, b]
    with np.errstate(invalid="ignore", divide="ignore"):
        m = np.einsum("ksy,ny->nks", total, years) / np.einsum("ksy,ny->nks", count, years)
    d = m[:, 0] - m[:, 1]
    ok = np.isfinite(d)
    return (np.where(ok, d, 0) * w).sum(1) / (w * ok).sum(1)


def nights(x):
    """Observed inversion nights, and nights with a weak fall of temperature with height."""
    y = np.where(CHE[:, None], x["tasmin"][:, 0], np.nan)
    s = np.full((len(SITES), len(DATES)), np.nan, "f4")
    for b in np.unique(BLOCK[CHE]):
        s[BLOCK == b] = slopes(np.where((BLOCK == b)[:, None], np.nan, y), HEIGHT / 1000)[0]
    return s


def valley(x, good):
    slope = nights(x)
    winter = np.isin(MONTH, [10, 11, 12, 1, 2, 3])
    groups = [("below ERA5 surface", CHE & LOW), ("near ERA5 surface", CHE & (abs(GAP) < 300)), ("above ERA5 surface", CHE & HIGH)]
    rows = []
    for tag, omit in [("all years", []), ("without flagged years", FLAGGED)]:
        year = good.copy()
        year[:, omit] = False
        valid = winter & year[:, YEAR] & np.isfinite(slope)
        for kind, limit in [("inversion", 0), ("weak lapse", -2)]:
            for name, g in groups:
                g = g & good.any(1)
                k = valid[g]
                sets = np.stack([k & (slope[g] > limit), k & (slope[g] <= limit)])
                for v in ("tasmin", "tas", "tasmax"):
                    errs = {p: x[v][g, j] - x[v][g, 0] for p, j in [("CHELSA", 1), ("ERA5", 2)]}
                    errs["correction"] = x[v][g, 1] - x[v][g, 2]
                    for product, err in errs.items():
                        t = np.stack([[np.where(q[:, YEAR == y], err[:, YEAR == y], 0).sum(1) for y in range(30)] for q in sets]).transpose(0, 2, 1)
                        n = np.stack([[q[:, YEAR == y].sum(1) for y in range(30)] for q in sets]).transpose(0, 2, 1)
                        m = t.sum(2) / n.sum(2)
                        low, high = np.nanquantile(ratio_draws(t, n, BLOCK[g]), [0.025, 0.975])
                        rows.append(dict(years=tag, nights=kind, group=name, variable=v, product=product, sites=g.sum(), share=n[0].sum() / n.sum(),
                                         selected=m[0].mean(), other=m[1].mean(), difference=(m[0] - m[1]).mean(), low=low, high=high))
    save("valley-cold-air", rows)
    o, p = x["tasmin"][:, 0], x["tasmin"][:, 1]
    rows = []
    for name, g in [("below ERA5 surface", CHE & LOW), ("near ERA5 surface", CHE & (abs(GAP) < 300)), ("above ERA5 surface", CHE & HIGH)]:
        k = np.isfinite(o[g]) & winter
        for t, sel in [("inversion", (slope[g] > 0) & k), ("weak lapse", (slope[g] > -2) & k), ("other", (slope[g] <= -2) & k)]:
            frost = (o[g] < 0) & sel
            rows.append(dict(group=name, nights=t, station_nights=sel.sum(), share=sel.sum() / k.sum(), frost=frost.sum(),
                             missed=(frost & (p[g] >= 0)).sum() / frost.sum(), false=((o[g] >= 0) & sel & (p[g] < 0)).sum() / ((o[g] >= 0) & sel).sum()))
    save("valley-frost", rows)


def variability(x, good):
    rows, yearly = [], []
    for v in ("tas", "tasmin", "tasmax"):
        o, p, e = x[v].transpose(1, 0, 2)
        d = p - e
        fixed = np.full_like(d, np.nan)
        for m in range(1, 13):
            k = MONTH == m
            fixed[:, k] = e[:, k] + np.nanmean(np.where(good.any(1)[:, None], d[:, k], 0), 1, keepdims=True)
        series = {"Stations": yearmean(o), "CHELSA": yearmean(p), "ERA5": yearmean(e), "ERA5 + fixed correction": yearmean(fixed)}
        for tag, omit in [("all years", []), ("without flagged years", FLAGGED)]:
            ok = good.copy()
            ok[:, omit] = False
            for i in np.flatnonzero(good.any(1)):
                k = ok[i]
                sd = {n: a[i, k].std(ddof=1) for n, a in series.items()}
                real, added = (series["Stations"] - series["ERA5"])[i, k], (series["CHELSA"] - series["ERA5"])[i, k]
                t = np.flatnonzero(k)
                res = [a - np.polyval(np.polyfit(t, a, 1), t) for a in (real, added)]
                rows.append(dict(years=tag, variable=v, country=SITES.country[i], station=SITES.station[i], gap=GAP[i], **sd, excess=sd["CHELSA"] - sd["Stations"],
                                 correction_sd=added.std(ddof=1), real_sd=real.std(ddof=1), r=np.corrcoef(real, added)[0, 1], r_detrended=np.corrcoef(*res)[0, 1],
                                 error_changing=np.sqrt(((added - added.mean() - real + real.mean()) ** 2).mean()), error_fixed=real.std()))
        yearly.append(pd.DataFrame({"year": np.arange(1990, 2020), "variable": v, "below": np.nanmean((series["CHELSA"] - series["ERA5"])[CHE & LOW], 0),
                                    "below_real": np.nanmean((series["Stations"] - series["ERA5"])[CHE & LOW], 0),
                                    "above": np.nanmean((series["CHELSA"] - series["ERA5"])[CHE & HIGH], 0),
                                    "above_real": np.nanmean((series["Stations"] - series["ERA5"])[CHE & HIGH], 0)}))
    s = pd.DataFrame(rows)
    save("variability-sites", s)
    save("correction-by-year", pd.concat(yearly))
    s["group"] = np.where(s.country == "NLD", "Netherlands", np.where(s.gap >= 300, "Swiss, below ERA5 surface", np.where(s.gap <= -300, "Swiss, above ERA5 surface", "Swiss, near ERA5 surface")))
    t = s.groupby(["years", "variable", "group"]).mean(numeric_only=True)
    t["sites"] = s.groupby(["years", "variable", "group"]).size()
    save("variability", t.drop(columns="gap").reset_index())
    c = s[(s.country == "CHE") & (s.years == "all years")]
    print(c.groupby("variable").apply(lambda q: pd.Series(dict(rank=q.excess.corr(q.gap.abs(), method="spearman")))))


def spells(p):
    e, off = scan(p, "dry")
    row = np.repeat(np.arange(len(p)), np.diff(off))
    k = (e["flags"] & 3) == 0
    row, n, y = row[k], e["active"][k].astype(float), YEAR[e["start"][k]]
    out = {}
    for name, w in [("spells", np.ones(len(n))), ("spell_days", n), ("spells14", n >= 14)]:
        a = np.zeros((len(p), 30))
        np.add.at(a, (row, y), w)
        out[name] = a
    return out


def rain(x, good):
    """Follow rain errors from ERA5 through monthly totals to daily CHELSA."""
    o, p, e = x["pr"].transpose(1, 0, 2).astype(float)
    scaled = np.full_like(e, np.nan)
    for m in range(360):
        k = YM == m
        t = e[:, k].sum(1, keepdims=True)
        scaled[:, k] = e[:, k] * np.divide(p[:, k].sum(1, keepdims=True), t, out=np.ones_like(t), where=t > 0)
    chain = {"Stations": o, "ERA5": e, "ERA5 at CHELSA monthly totals": scaled, "CHELSA": p}
    values = {}
    for n, a in chain.items():
        s = spells(a.astype("f4"))
        ys = lambda z: np.stack([z[:, YEAR == y].sum(1) for y in range(30)], 1).astype(float)
        values[n] = dict(total=ys(np.nan_to_num(a)), wet_days=ys(a >= 1), heavy_days=ys(a >= 20), spells14=s["spells14"], spells=s["spells"], spell_days=s["spell_days"],
                         wettest=np.stack([np.nanmax(np.where(np.isfinite(a[:, YEAR == y]), a[:, YEAR == y], -1), 1) for y in range(30)], 1))
    rows = []
    for c, g in COUNTRIES.items():
        keep = g & good.any(1)
        for metric in ("total", "wet_days", "heavy_days", "wettest", "spells14"):
            z = {n: np.where(good, v[metric], np.nan) for n, v in values.items()}
            base = np.nanmean(z["Stations"][keep], 1).mean()
            last = None
            for n, a in z.items():
                r = dict(country=c, metric=metric, series=n, value=np.nanmean(a[keep], 1).mean())
                r["error"] = r["value"] - base
                if n != "Stations":
                    step = a - (z["Stations"] if last is None else last)
                    r["step"] = np.nanmean(step[keep], 1).mean()
                    q = interval(step, keep)
                    r.update(step_low=q["low"], step_high=q["high"], sites=q["interval_sites"])
                    last = a
                rows.append(r)
    save("rain-chain", rows)
    # Agreement on the actual days shows whether a step adds timing.
    rows = []
    for c, g in COUNTRIES.items():
        k = np.isfinite(o[g])
        for n, a in chain.items():
            if n == "Stations":
                continue
            A, O = a[g][k], o[g][k]
            rows.append(dict(country=c, series=n, wet_hit=(A[O >= 1] >= 1).mean(), false_wet=(A[O < 1] >= 1).mean(), heavy_hit=(A[O >= 20] >= 20).mean(),
                             false_heavy=(O[A >= 20] < 20).mean(), r=np.mean([np.corrcoef(u[m], w[m])[0, 1] for u, w, m in zip(a[g], o[g], k) if m.any()])))
    save("rain-days", rows)


def main():
    x, good = load()
    print("sites", {c: int((g & good.any(1)).sum()) for c, g in COUNTRIES.items()}, "below", (CHE & LOW & good.any(1)).sum(), "above", (CHE & HIGH & good.any(1)).sum(), flush=True)
    fault(x, good)
    global SUFFIX
    for SUFFIX in ("", "-without-2016"):
        if SUFFIX:
            for a in x.values():
                a[..., YEAR == FAULT] = np.nan
            good[:, FAULT] = False
            good[good.sum(1) < 20] = False
        fingerprints(x, good)
        valley(x, good)
        variability(x, good)
        rain(x, good)


if __name__ == "__main__":
    main()
