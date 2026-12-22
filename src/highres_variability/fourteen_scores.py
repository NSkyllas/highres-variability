"""Station validation of joint conditions, with chance and pairing diagnostics."""

import numpy as np
import pandas as pd

from .download import ROOT
from .fourteen import CACHE, FIELDS, INDEX, INPUTS, YEARS, calculate, save, shifted_days
from .product_scores import NAMES, SITES, intervals
from .ten import DATES
from .thirteen import CACHE as DAILY

YEAR = DATES.year.to_numpy() - 1990
FLAGGED = [1, 12, 17]  # 1991, 2002, 2007
GROUPS = {"NLD": SITES.country == "NLD", "CHE": SITES.country == "CHE"}
ELEVATION = {
    "CHE below 800 m": (SITES.country == "CHE") & (SITES.height < 800),
    "CHE 800-1500 m": (SITES.country == "CHE") & SITES.height.between(800, 1500, inclusive="left"),
    "CHE from 1500 m": (SITES.country == "CHE") & (SITES.height >= 1500),
}


def panel():
    """Site x source x input x day, masked to years complete in all 24 series."""
    x = np.stack([np.load(DAILY / f"{v}.npy") for v in INPUTS], axis=1)
    x = x.reshape(len(SITES), len(NAMES), 4, len(DATES))
    ok = np.isfinite(x).all((1, 2))
    good = np.stack([ok[:, YEAR == y].all(1) for y in range(30)], axis=1)
    x[np.broadcast_to(~good[:, None, None, YEAR], x.shape)] = np.nan
    return x, good


def fields(x):
    return calculate(x.reshape(-1, 4, len(DATES))).reshape(len(SITES), -1, 30, len(FIELDS))


def metrics(f):
    """Name -> (kind, site x source x year). Binary metrics are 0, 1 or missing."""

    def g(k):
        return f[..., INDEX[k]].astype(float)

    def yes(flag, valid):
        return np.where(valid, flag.astype(float), np.nan)

    out = {}
    for c in ("gdd100", "gdd250", "gdd500", "warm10"):
        s = g(f"{c}_status")
        out[f"{c}_reached"] = yes(s > 0, np.isfinite(s))
        out[f"{c}_date"] = g(f"{c}_date")
        out[f"{c}_frost_days30"] = g(f"{c}_frost_days30")
        for d in (14, 30, 60):
            low = g(f"{c}_min{d}")
            out[f"{c}_frost{d}"] = yes(low < 0, np.isfinite(low))
        low = g(f"{c}_min30")
        out[f"{c}_frost30_m2"] = yes(low < -2, np.isfinite(low))
    for d in (7, 14, 21):
        n = g(f"dry{d}_count")
        out[f"dry{d}_count"] = n
    for h in (25, 30):
        out[f"hot{h}"] = g(f"hot{h}")
        for d in (7, 14):
            out[f"hot{h}_dry{d}"] = g(f"hot{h}_dry{d}")
    for s in ("mam", "apr_sep", "moving"):
        for k in ("days", "spells", "longest", "q14", "starts14", "bridge", "longest_2mm", "longest_5mm"):
            out[f"{s}_{k}"] = g(f"{s}_{k}")
        a = g(f"{s}_longest")
        for d in (7, 14, 21):
            out[f"{s}_fits{d}"] = yes(a >= d, np.isfinite(a))
        out[f"{s}_fits14_bridge"] = yes(g(f"{s}_bridge") >= 14, np.isfinite(a))
        for mm in (2, 5):
            out[f"{s}_fits14_{mm}mm"] = yes(g(f"{s}_longest_{mm}mm") >= 14, np.isfinite(a))
    for s in ("mam", "jja", "apr_sep"):
        t, r = g(f"{s}_temp"), g(f"{s}_rain")
        n = np.isfinite(t).sum(-1, keepdims=True)
        for name, share in [("third", 3), ("fifth", 5)]:
            k = np.ceil(n / share)
            # Missing years sort last, so rank warm years by descending temperature.
            warm = np.argsort(np.argsort(-t, -1), -1) < k
            dry = np.argsort(np.argsort(r, -1), -1) < k
            out[f"{s}_warm_dry_{name}"] = yes(warm & dry, np.isfinite(t))
    return out


BINARY = ("reached", "frost14", "frost30", "frost60", "_m2", "fits", "third", "fifth")


def is_binary(name):
    return any(k in name for k in BINARY)


def score(a, group, blocks):
    """a: site x source x year on shared support. Equal weight per site."""
    a = np.where(np.isfinite(a).all(1, keepdims=True), a, np.nan)
    keep = group & (np.isfinite(a[:, 0]).sum(-1) >= 20)
    return a[keep], blocks[keep], keep


def compare(m, group, label, omit=(), names=NAMES):
    rows = []
    blocks = SITES.block.values
    for name, a in m.items():
        a = a.copy()
        a[..., list(omit)] = np.nan
        z, b, keep = score(a, group, blocks)
        if len(z) < 5:
            continue
        o = z[:, 0]
        valid = np.isfinite(o)
        for j, product in enumerate(names[1:], 1):
            p = z[:, j]
            low, high = intervals((p - o).T, b)
            r = dict(group=label, metric=name, product=product, sites=len(z), years=valid.sum(),
                     observed=np.nanmean(o, 1).mean(), predicted=np.nanmean(p, 1).mean())
            r.update(bias=r["predicted"] - r["observed"], low=low, high=high,
                     mae=np.nanmean(abs(p - o), 1).mean())
            if is_binary(name):
                n = valid.sum(1)
                no, np_ = np.nansum(o, 1), np.nansum(p, 1)
                hits = np.nansum(o * p, 1)
                chance = no * np_ / n
                r.update(observed_events=no.sum(), hits=hits.sum(), misses=(no - hits).sum(),
                         false_alarms=(np_ - hits).sum(),
                         detection=hits.sum() / no.sum() if no.sum() else np.nan,
                         chance_detection=chance.sum() / no.sum() if no.sum() else np.nan)
                right = hits + n - no - np_ + hits
                expected = chance + (n - no) * (n - np_) / n
                den = (n - expected).sum()
                r["skill"] = (right - expected).sum() / den if den > 0 else np.nan
            else:
                c = [np.corrcoef(u[v], w[v])[0, 1] for u, w, v in zip(o, p, valid)
                     if np.ptp(u[v]) > 0 and np.ptp(w[v]) > 0]
                r["r"] = np.mean(c) if c else np.nan
            rows.append(r)
    return rows


def shuffled(x, replace):
    """Average each metric over all 29 circular year shifts of the replaced inputs."""
    total = count = None
    for shift in range(1, 30):
        y = x.copy()
        y[:, :, replace] = x[:, :, replace][..., shifted_days(shift)]
        m = metrics(fields(y))
        if total is None:
            total = {k: np.zeros_like(v) for k, v in m.items()}
            count = {k: np.zeros(v.shape, int) for k, v in m.items()}
        for k, v in m.items():
            total[k] += np.nan_to_num(v)
            count[k] += np.isfinite(v)
    return {k: np.where(count[k] >= 15, total[k] / np.maximum(count[k], 1), np.nan) for k in total}


def decompose(actual, broken, keys, label):
    """Split product error into separate-variable and pairing parts."""
    rows = []
    for name in keys:
        a, s = actual[name], broken[name]
        ok = np.isfinite(a).all(1, keepdims=True) & np.isfinite(s).all(1, keepdims=True)
        a, s = np.where(ok, a, np.nan), np.where(ok, s, np.nan)
        for c, group in GROUPS.items():
            keep = group & (ok[:, 0].sum(-1) >= 20)
            if keep.sum() < 5:
                continue
            u, v, b = a[keep], s[keep], SITES.block.values[keep]
            dependence = u - v

            def ci(e):
                return intervals(e.T, b)

            def avg(e):
                return np.nanmean(e, -1).mean()

            low, high = ci(dependence[:, 0])
            rows.append(dict(shuffled=label, country=c, metric=name, product="Station", sites=keep.sum(),
                             actual=avg(u[:, 0]), unpaired=avg(v[:, 0]), dependence=avg(dependence[:, 0]),
                             dependence_low=low, dependence_high=high))
            for j, product in enumerate(NAMES[1:], 1):
                parts = dict(total=u[:, j] - u[:, 0], separate=v[:, j] - v[:, 0],
                             pairing=dependence[:, j] - dependence[:, 0])
                r = dict(shuffled=label, country=c, metric=name, product=product, sites=keep.sum(),
                         actual=avg(u[:, j]), unpaired=avg(v[:, j]), dependence=avg(dependence[:, j]))
                r["dependence_low"], r["dependence_high"] = ci(dependence[:, j])
                for k, e in parts.items():
                    r[k] = avg(e)
                    r[k + "_low"], r[k + "_high"] = ci(e)
                rows.append(r)
    return rows


def swaps(x, base, inputs, label, keys):
    """Replace selected product inputs by the station series and rescore."""
    y = x.copy()
    y[:, 1:, inputs] = x[:, :1, inputs]
    m = metrics(fields(y))
    m = {k: np.where(np.isfinite(base[k]).all(1, keepdims=True), m[k], np.nan) for k in keys}
    rows = []
    for c, g in GROUPS.items():
        rows += [dict(station_input=label, **r) for r in compare(m, g, c)]
    return rows


def drought_events(x):
    """Rain after each qualifying dry spell, with the same observed dates in every product."""
    p = x[:, :, 3]
    month = DATES.month.to_numpy()
    rows = []
    for s in range(len(SITES)):
        for j in range(len(NAMES)):
            dry = np.r_[False, p[s, j] < 1, False]
            edge = np.flatnonzero(np.diff(dry.astype(int)))
            start, stop = edge[::2], edge[1::2]  # stop is the first day after the spell
            for a, b in zip(start, stop):
                if b + 7 > len(DATES) or not 4 <= month[b - 1] <= 9:
                    continue
                w = p[s, :, b : b + 7]
                if not np.isfinite(w).all():
                    continue
                own = w[j]
                r = dict(site=s, product=NAMES[j], year=YEAR[b - 1], days=b - a, rain7=own.sum(),
                         heavy=own.max() >= 20)
                if j == 0:
                    r.update({f"rain_{n}": v for n, v in zip(NAMES[1:], w[1:].sum(1))})
                    r.update({f"heavy_{n}": v for n, v in zip(NAMES[1:], w[1:].max(1) >= 20)})
                rows.append(r)
    e = pd.DataFrame(rows).join(SITES[["country", "station"]], on="site")
    e["length"] = pd.cut(e.days, [0, 6, 13, 20, 400], labels=["1-6", "7-13", "14-20", "21+"])
    g = e.groupby(["country", "product", "length"], observed=True)
    own = g.agg(events=("rain7", "size"), sites=("site", "nunique"), rain7=("rain7", "mean"),
                median=("rain7", "median"), p90=("rain7", lambda v: v.quantile(0.9)),
                heavy_pct=("heavy", lambda v: 100 * v.mean()),
                rain20_pct=("rain7", lambda v: 100 * (v >= 20).mean())).reset_index()
    save("drought-own", own)
    o = e[e["product"] == "Station"]
    rows = []
    for (c, length), t in o.groupby(["country", "length"], observed=True):
        for n in NAMES[1:]:
            h = t["heavy_" + n].astype(bool)
            rows.append(dict(country=c, length=length, product=n, events=len(t), observed=t.rain7.mean(),
                             predicted=t["rain_" + n].mean(), mae=(t["rain_" + n] - t.rain7).abs().mean(),
                             r=t["rain_" + n].corr(t.rain7), heavy_observed=t.heavy.sum(),
                             heavy_hits=(h & t.heavy).sum(), heavy_false=(h & ~t.heavy).sum()))
    save("drought-observed-dates", rows)


def reproduce():
    """Match the published Session 5 Dutch window counts exactly."""
    with np.load(ROOT / "session5/panel.npz") as f:
        x = np.stack([f[v] for v in INPUTS]).transpose(2, 3, 0, 1)  # site, source, input, day
    z = calculate(x.reshape(-1, 4, len(DATES))).reshape(len(x), 3, 30, -1)
    ref = pd.read_csv("results/session-5/events.csv").set_index(["test", "source"])
    rows = []
    for mm, k in [(1, "apr_sep_longest"), (5, "apr_sep_longest_5mm")]:
        a = z[..., INDEX[k]]
        ok = np.isfinite(a).all(1)
        ok &= ok.sum(1, keepdims=True) >= 20
        for d in (7, 14, 21):
            for j, source in enumerate(["knmi", "chelsa", "era"]):
                old = ref.loc[(f"run_{mm}mm_{d}d", source)]
                got = int((a[:, j][ok] >= d).sum())
                rows.append(dict(rain_mm=mm, days=d, source=source, station_years=ok.sum(), session5=int(old.predicted), session14=got))
                assert (ok.sum(), got) == (old.years, old.predicted), rows[-1]
    save("reproduction", rows)


def contrasts(m):
    """Observed station pairs with similar averages, from Session 12."""
    q = pd.read_csv("results/session-12/station-pairs.csv").drop_duplicates(["country", "a", "b"])
    where = {k: i for i, k in enumerate(SITES.station.astype(str))}
    rows = []
    for name in ["gdd250_frost30", "hot25_dry7", "apr_sep_longest", "apr_sep_fits14", "moving_fits14"]:
        a = m[name]
        for c, t in q.groupby("country"):
            d = []
            for i, j in zip(t.a.astype(str), t.b.astype(str)):
                u, v = a[where[i]], a[where[j]]
                ok = np.isfinite(u).all(0) & np.isfinite(v).all(0)
                if ok.sum() >= 20:
                    d.append((u[:, ok] - v[:, ok]).mean(1))
            if len(d) < 5:
                continue
            d = np.array(d)
            for j, product in enumerate(NAMES[1:], 1):
                rows.append(dict(country=c, metric=name, product=product, pairs=len(d),
                                 observed_median=np.median(abs(d[:, 0])), observed_p90=np.quantile(abs(d[:, 0]), 0.9),
                                 error_median=np.median(abs(d[:, j] - d[:, 0])),
                                 sign_agreement=np.mean(np.sign(d[:, j])[d[:, 0] != 0] == np.sign(d[:, 0])[d[:, 0] != 0]),
                                 rho=pd.Series(d[:, j]).corr(pd.Series(d[:, 0]), method="spearman")))
    save("contrasts", rows)


def fixed_moving(m):
    """Fixed spring and cue-based windows of equal length on identical station-years."""
    rows = []
    for d in (7, 14, 21):
        pair = np.stack([m[f"mam_fits{d}"], m[f"moving_fits{d}"]])
        pair = np.where(np.isfinite(pair).all((0, 2), keepdims=True), pair, np.nan)
        for c, g in GROUPS.items():
            keep = g & (np.isfinite(pair[0, :, 0]).sum(-1) >= 20)
            a = pair[:, keep]
            for j, product in enumerate(NAMES):
                low, high = intervals((a[1, :, j] - a[0, :, j]).T, SITES.block.values[keep])
                fixed, moving = np.nanmean(a[:, :, j], -1).mean(-1)
                rows.append(dict(country=c, days=d, product=product, sites=keep.sum(),
                                 years=np.isfinite(a[0, :, 0]).sum(), fixed=fixed, moving=moving,
                                 gain=moving - fixed, low=low, high=high))
    save("fixed-moving", rows)


def coupling(actual, broken):
    """Ratio of co-occurrence to its year-shuffled expectation, comparable across base rates."""
    rows = []
    for name in ("hot25_dry7", "hot25_dry14", "hot30_dry7"):
        a, s = actual[name], broken[name]
        ok = np.isfinite(a).all(1, keepdims=True) & np.isfinite(s).all(1, keepdims=True)
        for c, g in GROUPS.items():
            keep = g & (ok[:, 0].sum(-1) >= 20)
            u, v = [np.nanmean(np.where(ok, z, np.nan)[keep], -1) for z in (a, s)]
            b = SITES.block.values[keep]
            _, ix = np.unique(b, return_inverse=True)
            n = ix.max() + 1
            w = np.random.default_rng(42).multinomial(n, np.ones(n) / n, 1000)[:, ix]
            ratio = (w @ u) / (w @ v)
            for j, product in enumerate(NAMES):
                q = np.quantile(ratio[:, j], [0.025, 0.975])
                dq = np.quantile(ratio[:, j] - ratio[:, 0], [0.025, 0.975])
                rows.append(dict(country=c, metric=name, product=product, sites=keep.sum(),
                                 actual=u[:, j].mean(), unpaired=v[:, j].mean(),
                                 ratio=u[:, j].mean() / v[:, j].mean(), low=q[0], high=q[1],
                                 minus_station_low=dq[0], minus_station_high=dq[1]))
    save("coupling", rows)


def main():
    reproduce()
    x, good = panel()
    print("sites with 20 years", {c: int((good[g].sum(1) >= 20).sum()) for c, g in GROUPS.items()}, flush=True)
    f = fields(x)
    np.savez_compressed(CACHE / "stations.npz", data=f, good=good, fields=FIELDS, products=NAMES,
                        station=SITES.station.astype(str).values.astype("U"), years=YEARS)
    m = metrics(f)
    rows = []
    for label, g in {**GROUPS, **ELEVATION}.items():
        rows += compare(m, g.values, label)
    save("scores", rows)
    save("omit-flagged", sum([compare(m, g.values, c, FLAGGED) for c, g in GROUPS.items()], []))
    print("scores", flush=True)

    # The station cue in every product: only the following minimum temperatures differ.
    warm = [k for k in m if k.startswith(("gdd", "warm10")) and "frost" in k]
    window = [k for k in m if k.startswith(("mam_", "apr_sep_")) and "warm_dry" not in k] + ["hot25_dry7", "hot25_dry14", "hot30_dry7"]
    save("swaps", swaps(x, m, [0], "mean temperature", warm) + swaps(x, m, [1], "minimum temperature", warm)
         + swaps(x, m, [3], "precipitation", window) + swaps(x, m, [0, 1, 2], "temperature", window))
    print("swaps", flush=True)
    broken = shuffled(x, [3])
    coupling(m, broken)
    fixed_moving(m)
    rows = decompose(m, broken, window, "precipitation year")
    rows += decompose(m, shuffled(x, [1]), warm, "minimum temperature year")
    save("pairing", rows)
    print("pairing", flush=True)
    drought_events(x)
    contrasts(m)


if __name__ == "__main__":
    main()
