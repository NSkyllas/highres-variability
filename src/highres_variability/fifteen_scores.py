"""Are differences between similar-average stations real, and do products recover them?"""

import numpy as np
import pandas as pd

from .fifteen import (CACHE, DRAWS, MEASURES, YEAR, boot, differences, disjoint, from_averages, full_length,
                      holm, match, mirrored_rank, origin, pair_weights, pvalue, resolved, save, site_values,
                      support, yearly, design)
from .fourteen import shifted_days
from .fourteen_scores import FLAGGED, GROUPS, panel
from .product_scores import NAMES, SITES
from .thirteen import DATES, RULES, scan
from .thirteen_scores import match as overlap

PARITY = np.arange(30) % 2 == 0
XY = SITES[["lat", "lon"]].to_numpy()
HEIGHT = SITES.height.to_numpy()
BLOCK = SITES.block.to_numpy()
COUNTRY = SITES.country.to_numpy()
CI = [0.025, 0.975]


def label(pairs, separate, repeat, p, skill_none, skill_averages, p_none, p_averages):
    if pairs < 20 or separate < 8 or (repeat >= 0.5 and not p < 0.05):
        return "too little data"
    if repeat < 0.5:
        return "mostly noise"
    if skill_none > 0 and skill_averages > 0:
        return "real and recovered" if max(p_none, p_averages) < 0.05 else "real, recovery uncertain"
    return "real but missed"


def sign_flip(d):
    """One-sided p-value that the mean gain is zero, for pairs without shared stations."""
    n = len(d)
    if n < 5:
        return np.nan
    if n <= 14:
        s = 1 - 2.0 * ((np.arange(2**n)[:, None] >> np.arange(n)) & 1)
        return (s @ d >= d.sum() - 1e-12).mean()
    s = np.random.default_rng(7).choice([-1.0, 1.0], (20000, n))
    return (1 + (s @ d >= d.sum()).sum()) / 20001


def evaluate(z, name, pairs, block, group, square, names=NAMES, years=None, halves=0):
    """Repeatability of observed differences, then recovery by each product."""
    d = differences(z, name, pairs, years)
    parts = [differences(z, name, pairs, h if years is None else h & years) for h in (PARITY, ~PARITY)]
    avg = from_averages(z, name, pairs, block, group, square, years)
    ok = np.isfinite(d).all(1) & np.isfinite(avg) & np.isfinite(parts[0]).all(1) & np.isfinite(parts[1]).all(1)
    q = pairs[ok]
    real = dict(measure=name, pairs=len(q), stations=len(set(q.a) | set(q.b)))
    if len(q) < 5:
        return real, []
    d, avg = d[ok], avg[ok]
    e, o = parts[0][ok], parts[1][ok]
    w = pair_weights(q)
    w = w[w.sum(1) > 0]
    single = disjoint(q)
    r = origin(e[:, 0], o[:, 0])
    rb = origin(e[:, 0], o[:, 0], w)
    cross = boot(w, e[:, 0] * o[:, 0])[0]
    obs = d[:, 0]
    seen = resolved(z, name, q)
    real.update(separate=single.sum(), median=np.median(abs(obs)), p90=np.quantile(abs(obs), 0.9),
                half_r=r, half_low=np.nanquantile(rb, CI[0]), half_high=np.nanquantile(rb, CI[1]),
                full_repeatability=float(full_length(r)), p=pvalue(cross), separate_half_r=origin(e[single, 0], o[single, 0]),
                resolved=seen.mean(), averages_skill=1 - ((obs - avg) ** 2).mean() / (obs**2).mean())
    if halves:
        rng, rs = np.random.default_rng(5), []
        for _ in range(halves):
            h = np.zeros(30, bool)
            h[rng.choice(30, 15, replace=False)] = True
            u, v = [differences(z, name, q, s)[:, 0] for s in (h, ~h)]
            k = np.isfinite(u) & np.isfinite(v)
            rs.append(origin(u[k], v[k]))
        real.update(random_r=np.median(rs), random_low=np.quantile(rs, 0.05), random_high=np.quantile(rs, 0.95))
    rows = []
    none, mean = obs**2, (obs - avg) ** 2
    for j, product in enumerate(names[1:], 1):
        p = d[:, j]
        loss = (p - obs) ** 2
        bl, bn, ba = boot(w, loss, none, mean)
        s = np.sign(p) == np.sign(obs)
        nz = obs != 0
        rec = dict(measure=name, product=product, pairs=len(q), sign=s[nz].mean(),
                   sign_resolved=s[seen].mean() if seen.any() else np.nan, resolved_pairs=seen.sum(),
                   size=np.sqrt((p**2).mean() / none.mean()), rank=mirrored_rank(p, obs), origin_r=origin(p, obs),
                   averages_rank=mirrored_rank(avg, obs), error=np.sqrt(loss.mean()), none_error=np.sqrt(none.mean()),
                   averages_error=np.sqrt(mean.mean()), median_error=np.median(abs(p - obs)))
        rb = origin(p, obs, w)
        rec["origin_low"], rec["origin_high"] = np.nanquantile(rb, CI)
        for key, alt, ab in [("none", none, bn), ("averages", mean, ba)]:
            rec[f"skill_{key}"] = 1 - loss.mean() / alt.mean()
            rec[f"skill_{key}_low"], rec[f"skill_{key}_high"] = np.quantile(1 - bl[ab > 0] / ab[ab > 0], CI)
            rec[f"p_{key}"] = pvalue(ab - bl)
            rec[f"separate_skill_{key}"] = 1 - loss[single].mean() / alt[single].mean()
            rec[f"separate_p_{key}"] = sign_flip((alt - loss)[single])
        for tag, half in [("even", e), ("odd", o)]:
            rec[f"skill_none_{tag}"] = 1 - ((half[:, j] - half[:, 0]) ** 2).mean() / (half[:, 0] ** 2).mean()
        rows.append(rec)
    return real, rows


def assess(z, pairs, tag, square=None, years=None, halves=0):
    """All measures for one rule, with Holm adjustment inside each country and product."""
    reals, recs = [], []
    for c, group in GROUPS.items():
        q = pairs[pairs.country == c]
        a, b = [], []
        for name in MEASURES:
            if not len(q):
                continue
            real, rows = evaluate(z, name, q, BLOCK, group.values, (c == "CHE") if square is None else square, years=years, halves=halves)
            a.append(dict(rule=tag, country=c, **real))
            b += [dict(rule=tag, country=c, **r) for r in rows]
        if not a or not b:
            reals += a
            continue
        a = pd.DataFrame(a)
        if "p" not in a:
            a["p"] = np.nan
        a["p_holm"] = holm(a.p)
        b = pd.DataFrame(b)
        for k in ("p_none", "p_averages"):
            b[k + "_holm"] = b.groupby("product")[k].transform(lambda v: holm(v))
        b = b.merge(a[["measure", "separate", "full_repeatability", "p_holm"]], on="measure")
        b["label"] = [label(r.pairs, r.separate, r.full_repeatability, r.p_holm, r.skill_none, r.skill_averages,
                            r.p_none_holm, r.p_averages_holm) for r in b.itertuples()]
        reals += a.to_dict("records")
        recs += b.to_dict("records")
    return reals, recs


def explained(z):
    """How well observed averages predict each measure at stations in left-out blocks."""
    rows, sites = [], []
    for c, group in GROUPS.items():
        g = group.values
        for name in MEASURES:
            for square in ((False,) if c == "NLD" else (True, False)):
                res, val = [], []
                for years in (None, PARITY, ~PARITY):
                    v, t, r = site_values(z, name, 0, years)
                    x, use = design(t, r, square), g & np.isfinite(v)
                    pred, ref = np.full(len(v), np.nan), np.full(len(v), np.nan)
                    for i in np.flatnonzero(use):
                        train = use & (BLOCK != BLOCK[i])
                        pred[i] = x[i] @ np.linalg.lstsq(x[train], v[train], rcond=None)[0]
                        ref[i] = v[train].mean()
                    res.append(v - pred)
                    val.append(v)
                    if years is None:
                        full = pred, ref, use
                pred, ref, use = full
                v = val[0]
                k = np.isfinite(res[1]) & np.isfinite(res[2])
                cov = np.cov(val[1][k], val[2][k])[0, 1]
                left = (res[1][k] * res[2][k]).mean()
                b = np.unique(BLOCK[use], return_inverse=True)[1]
                n = b.max() + 1
                w = np.random.default_rng(42).multinomial(n, np.ones(n) / n, DRAWS)[:, b]
                r2 = 1 - (w @ (v - pred)[use] ** 2) / (w @ (v - ref)[use] ** 2)
                rows.append(dict(country=c, measure=name, model="squared" if square else "linear", stations=use.sum(), blocks=n,
                                 sd=v[use].std(ddof=1), error=np.sqrt(((v - pred)[use] ** 2).mean()),
                                 r2=1 - ((v - pred)[use] ** 2).sum() / ((v - ref)[use] ** 2).sum(),
                                 low=np.quantile(r2, CI[0]), high=np.quantile(r2, CI[1]),
                                 residual_repeatability=np.corrcoef(res[1][k], res[2][k])[0, 1],
                                 lasting_unexplained=left / cov if cov > 0 else np.nan))
                if square == (c == "CHE"):
                    sites += [dict(country=c, station=SITES.station[i], measure=name, observed=v[i], from_averages=pred[i],
                                   **{p: site_values(z, name, j)[0][i] for j, p in enumerate(NAMES[1:], 1)})
                              for i in np.flatnonzero(use)]
    save("averages", rows)
    save("stations", sites)


def everyday(z, pairs):
    """Similar-average pairs against all within-country pairs."""
    rows = []
    for c, group in GROUPS.items():
        ix = np.flatnonzero(group.values)
        a, b = np.triu_indices(len(ix), 1)
        every = pd.DataFrame(dict(a=ix[a], b=ix[b]))
        for name in MEASURES:
            u, v = [np.abs(differences(z, name, q)[:, 0]) for q in (pairs[pairs.country == c], every)]
            u, v = u[np.isfinite(u)], v[np.isfinite(v)]
            rows.append(dict(country=c, measure=name, similar_pairs=len(u), all_pairs=len(v), similar=np.median(u),
                             all=np.median(v), ratio=np.median(u) / np.median(v)))
    save("similar-vs-all", rows)


def timing(z, pairs):
    """Agreement on yearly differences, beside agreement after shifting product years."""
    rows = []
    for name in MEASURES:
        v, ok = z[name], support(z, name)
        for c in GROUPS:
            q = pairs[pairs.country == c]
            keep, rec = [], {j: [] for j in range(1, len(NAMES))}
            for a, b in zip(q.a, q.b):
                m = ok[a] & ok[b]
                if m.sum() < 20:
                    continue
                y = v[a][:, m] - v[b][:, m]
                nz = y[0] != 0
                if not nz.any() or np.ptp(y[0]) == 0:
                    continue
                keep.append((a, b))
                for j in rec:
                    s = np.sign(y[0]) == np.sign(y[j])
                    r = np.corrcoef(y[0], y[j])[0, 1] if np.ptp(y[j]) > 0 else np.nan
                    ch = np.mean([(np.sign(y[0]) == np.sign(np.roll(y[j], k)))[nz].mean() for k in range(1, len(nz))])
                    rec[j].append((r, s[nz].mean(), ch))
            w = pair_weights(pd.DataFrame(keep, columns=["a", "b"]))
            for j, t in rec.items():
                t = np.array(t)
                k = np.isfinite(t[:, 0])
                n = w[:, k].sum(1)
                br = (w[:, k] @ t[k, 0])[n > 0] / n[n > 0]
                gain = boot(w, t[:, 1] - t[:, 2])[0]
                rows.append(dict(country=c, measure=name, product=NAMES[j], pairs=len(t), pairs_with_r=k.sum(), r=t[k, 0].mean(),
                                 low=np.quantile(br, CI[0]), high=np.quantile(br, CI[1]), agreement=t[:, 1].mean(),
                                 chance=t[:, 2].mean(), gain_low=np.quantile(gain, CI[0]), gain_high=np.quantile(gain, CI[1])))
    save("timing", rows)


def chance(x):
    """Session 13 overlap detection after moving product years, keeping the calendar day."""
    good = np.isfinite(x).all((1, 2))
    rows = []
    for key, (v, *_) in RULES.items():
        k = ["tas", "tasmin", "tasmax", "pr"].index(v)
        a = x[:, :, k]
        n = {c: np.zeros((len(NAMES), 4)) for c in GROUPS}
        for shift in range(30):
            y = a[..., shifted_days(shift)] if shift else a
            both = np.isfinite(y[:, 0]) & good
            sets = []
            for s in (np.where(both, a[:, 0], np.nan), np.where(both[:, None], y, np.nan).reshape(-1, len(DATES))):
                e, off = scan(s, key)
                sets.append([t[(t["flags"] & 3) == 0] for t in np.split(e, off[1:-1])])
            for s in range(len(SITES)):
                if np.unique(YEAR[good[s]]).size < 20:
                    continue
                for j in range(len(NAMES)):
                    o, p = sets[0][s], sets[1][s * len(NAMES) + j]
                    t = n[COUNTRY[s]][j]
                    t[2 * bool(shift)] += len(overlap(o, p)[0])
                    t[2 * bool(shift) + 1] += len(o)
        for c in GROUPS:
            for j in range(1, len(NAMES)):
                h, o, hs, os = n[c][j]
                rows.append(dict(country=c, event=key, product=NAMES[j], observed=int(o), hits=int(h), detection=h / o if o else np.nan,
                                 chance=hs / os if os else np.nan,
                                 skill=(h / o - hs / os) / (1 - hs / os) if o and os else np.nan))
        print(key, flush=True)
    save("event-chance", rows)


def main():
    CACHE.mkdir(exist_ok=True)
    x, good = panel()
    z = {k: v.reshape(len(SITES), len(NAMES), 30) for k, v in yearly(x.reshape(-1, 4, len(DATES))).items()}
    keep = good.sum(1) >= 20
    for v in z.values():
        v[~keep] = np.nan
    np.savez_compressed(CACHE / "stations.npz", station=SITES.station.astype(str).values.astype("U"), products=NAMES,
                        years=np.arange(1990, 2020), **z)

    def find(**k):
        return match(z, COUNTRY, HEIGHT, XY, **k)

    main_pairs = find()
    table = main_pairs.copy()
    table["separate"] = False
    for c in GROUPS:
        i = table.country == c
        table.loc[i, "separate"] = disjoint(table[i])
    for k in "ab":
        table[k] = SITES.station.astype(str).values[main_pairs[k]]
    save("pairs", table)
    detail = []
    for name in MEASURES:
        d = differences(z, name, main_pairs)
        detail.append(table[["country", "a", "b"]].assign(measure=name, distinct=resolved(z, name, main_pairs),
                                                       **{n: d[:, j] for j, n in enumerate(NAMES)}))
    save("pair-differences", pd.concat(detail))

    # Do products keep the averages similar as well?
    rows = []
    for c in GROUPS:
        q = main_pairs[main_pairs.country == c]
        for j, n in enumerate(NAMES):
            t, r = [np.nanmean(z[k][:, j], 1) for k in ("temp", "rain")]
            dt = abs(t[q.a] - t[q.b])
            dr = 100 * abs(r[q.a] - r[q.b]) / ((r[q.a] + r[q.b]) / 2)
            rows.append(dict(country=c, product=n, pairs=len(q), median_dtemp=np.median(dt), median_drain_pct=np.median(dr),
                             still_similar=np.mean((dt <= 0.5) & (dr <= 5))))
    save("product-averages", rows)

    reals, recs = assess(z, main_pairs, "main", halves=200)
    save("real", reals)
    save("scores", recs)
    print("main", flush=True)
    omit = np.ones(30, bool)
    omit[FLAGGED] = False
    rules = {"strict": find(temp=0.25, rain=0.03), "loose": find(temp=1, rain=0.1), "spring": find(season="_mam"),
             "summer": find(season="_jja"), "similar elevation": main_pairs[(main_pairs.country == "CHE") & (main_pairs.dheight < 200)],
             "different elevation": main_pairs[(main_pairs.country == "CHE") & (main_pairs.dheight >= 200)],
             "within 50 km": main_pairs[main_pairs.km <= 50], "loose within 50 km": find(temp=1, rain=0.1).query("km <= 50")}
    a, b = [], []
    for tag, q in rules.items():
        r, s = assess(z, q, tag)
        a, b = a + r, b + s
    for tag, kw in [("omit flagged years", dict(years=omit)), ("straight line", dict(square=False))]:
        r, s = assess(z, main_pairs, tag, **kw)
        a, b = a + r, b + s
    save("sensitivity-real", a)
    save("sensitivity-scores", b)
    print("sensitivity", flush=True)
    explained(z)
    everyday(z, main_pairs)
    timing(z, main_pairs)
    chance(x)


if __name__ == "__main__":
    main()
