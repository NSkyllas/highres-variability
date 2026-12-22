"""Station pairs with similar averages: measures, matching and pair statistics."""

from pathlib import Path

import numpy as np
import pandas as pd

from .contrast_scores import year_weights
from .download import ROOT
from .fourteen import INDEX, calculate as joint
from .ten import FIELDS, calculate as annual
from .thirteen import DATES, scan

CACHE = ROOT / "s15"
OUT = Path("results/session-15")
YEAR = DATES.year.to_numpy() - 1990
DRAWS = 2000
# name: (label, type, unit, statistic)
MEASURES = {
    "temp_sd": ("Temperature SD", "Variability", "°C", "sd"),
    "rain_sd": ("Rainfall SD", "Variability", "mm", "sd"),
    "daily_change": ("Daily temperature change", "Variability", "°C", "mean"),
    "frost_days": ("Frost days", "Extremes", "days", "mean"),
    "warm_days": ("Days ≥25 °C", "Extremes", "days", "mean"),
    "wettest_day": ("Wettest day", "Extremes", "mm", "mean"),
    "dry_spell": ("Longest dry spell", "Persistence", "days", "mean"),
    "dry_persistence": ("7-day dry spells reaching 14", "Persistence", "share", "ratio"),
    "frost_spell": ("Longest frost spell", "Persistence", "days", "mean"),
    "late_frost": ("Frost after warming", "Sequence", "share", "mean"),
    "hot_dry": ("Hot, dry days", "Sequence", "days", "mean"),
    "window14": ("14-day favourable window", "Sequence", "share", "mean"),
}


def save(name, rows):
    OUT.mkdir(exist_ok=True, parents=True)
    pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False, float_format="%.7g")


def spells(p, days):
    """Yearly number of complete dry spells of at least `days`, by year of onset."""
    e, off = scan(p, "dry")
    out = np.zeros((len(p), 30))
    row = np.repeat(np.arange(len(p)), np.diff(off))
    keep = ((e["flags"] & 3) == 0) & (e["active"] >= days)
    np.add.at(out, (row[keep], YEAR[e["start"][keep]]), 1)
    return out


def yearly(x):
    """Yearly values, series x year, from series x input x day with whole missing years."""
    good = np.stack([np.isfinite(x[..., YEAR == y]).all((1, 2)) for y in range(30)], 1)
    a = annual(x, aggregate=False)
    f = joint(x)
    col = {k: i for i, k in enumerate(FIELDS)}

    def g(k, window="annual"):
        return a[:, col[window, k]].astype(float)

    low = f[..., INDEX["gdd250_min30"]].astype(float)
    longest = f[..., INDEX["apr_sep_longest"]].astype(float)
    warm = np.stack([(x[:, 2, YEAR == y] >= 25).sum(1) for y in range(30)], 1).astype(float)
    out = {
        "temp": g("temp"),
        "rain": g("rain"),
        "temp_sd": g("temp"),
        "rain_sd": g("rain"),
        "daily_change": g("daily_change"),
        "frost_days": g("frost"),
        "warm_days": warm,
        "wettest_day": g("rx1"),
        "dry_spell": g("dry"),
        "dry_persistence": spells(x[:, 3], 14),
        "dry7": spells(x[:, 3], 7),
        "frost_spell": g("frost_run"),
        "late_frost": np.where(np.isfinite(low), low < 0, np.nan),
        "hot_dry": f[..., INDEX["hot25_dry7"]].astype(float),
        "window14": np.where(np.isfinite(longest), longest >= 14, np.nan),
    }
    for w in ("mam", "jja"):
        out[f"temp_{w}"], out[f"rain_{w}"] = g("temp", w), g("rain", w)
    return {k: np.where(good, v, np.nan) for k, v in out.items()}


def summarise(v, kind, w, den=None):
    """Weighted statistic over the last axis; w holds year weights, zero where unused."""
    v = np.nan_to_num(v)
    n = w.sum(-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        if kind == "ratio":
            return (w * v).sum(-1) / (w * np.nan_to_num(den)).sum(-1)
        m = (w * v).sum(-1) / n
        if kind == "mean":
            return m
        return np.sqrt((w * (v - m[..., None]) ** 2).sum(-1) / (n - 1))


def support(z, name):
    """Years usable at a site for one measure: complete in every source."""
    return np.isfinite(z[name]).all(1)


def differences(z, name, pairs, years=None):
    """Pair x source difference a minus b on identical years. `years` limits the calendar."""
    ok = support(z, name)
    m = ok[pairs.a] & ok[pairs.b]
    short = m.sum(1) < 20
    if years is not None:
        m = m & years
    w = m[:, None].astype(float)
    kind = MEASURES[name][3]
    den = z["dry7"]
    s = [summarise(z[name][i], kind, w, den[i]) for i in (pairs.a.values, pairs.b.values)]
    d = s[0] - s[1]
    d[short] = np.nan
    return d


def match(z, country, height, xy, temp=0.5, rain=0.05, season="", across=False):
    """Pairs with similar observed averages over at least 20 shared years.

    Both stations lie in one country, or in different countries when `across` is set.
    """
    ok = support(z, "temp")
    t, r = z["temp" + season][:, 0], z["rain" + season][:, 0]
    rows = []
    for a in range(len(ok)):
        for b in range(a + 1, len(ok)):
            m = ok[a] & ok[b]
            if (country[a] != country[b]) != across or m.sum() < 20:
                continue
            ta, tb, ra, rb = t[a, m].mean(), t[b, m].mean(), r[a, m].mean(), r[b, m].mean()
            dt, dr = ta - tb, (ra - rb) / ((ra + rb) / 2)
            if abs(dt) <= temp and abs(dr) <= rain:
                km = distance(xy[a], xy[b])
                rows.append(("both" if across else country[a], a, b, m.sum(), dt, 100 * dr, km, abs(height[a] - height[b])))
    return pd.DataFrame(rows, columns="country a b years dtemp drain_pct km dheight".split())


def distance(p, q):
    (la, lo), (lb, lp) = np.deg2rad(p), np.deg2rad(q)
    h = np.sin((lb - la) / 2) ** 2 + np.cos(la) * np.cos(lb) * np.sin((lp - lo) / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(h))


def disjoint(pairs, tries=500):
    """Largest set found in which every station appears once, then the closest match."""
    rng = np.random.default_rng(15)
    cost = (pairs.dtemp.abs() / 0.5 + pairs.drain_pct.abs() / 5).to_numpy()
    a, b = pairs.a.to_numpy(), pairs.b.to_numpy()
    best, key = [], (0, 0)
    for t in range(tries):
        used, chosen = set(), []
        for i in np.argsort(cost) if not t else rng.permutation(len(a)):
            if a[i] not in used and b[i] not in used:
                used.update((a[i], b[i]))
                chosen.append(i)
        k = (len(chosen), -cost[chosen].sum())
        if k > key:
            best, key = chosen, k
    return np.isin(np.arange(len(a)), best)


def pair_weights(pairs, n=DRAWS, seed=42):
    """Station bootstrap: a pair counts as often as the product of its two stations."""
    sites, ix = np.unique(np.r_[pairs.a, pairs.b], return_inverse=True)
    k = len(sites)
    w = np.random.default_rng(seed).multinomial(k, np.ones(k) / k, n)
    ia, ib = ix.reshape(2, -1)
    return (w[:, ia] * w[:, ib]).astype(float)


def boot(w, *columns):
    """Weighted means per draw. Draws without any pair are dropped."""
    n = w.sum(1)
    return [(w @ c)[n > 0] / n[n > 0] for c in columns]


def pvalue(d):
    return (1 + (d <= 0).sum()) / (1 + len(d))


def holm(p):
    p = np.asarray(p, float)
    out = np.full(len(p), np.nan)
    ix = np.flatnonzero(np.isfinite(p))
    order = ix[np.argsort(p[ix])]
    out[order] = np.minimum(1, np.maximum.accumulate(p[order] * np.arange(len(order), 0, -1)))
    return out


def origin(a, b, w=None):
    """Correlation through the origin, unchanged when a pair is reversed."""
    w = np.ones(len(a)) if w is None else w
    with np.errstate(invalid="ignore", divide="ignore"):
        return (w @ (a * b)) / np.sqrt((w @ a**2) * (w @ b**2))


def full_length(r):
    return np.where(r > 0, 2 * r / (1 + r), 0.0)


def mirrored_rank(a, b):
    """Spearman correlation with each pair entered in both directions."""
    return pd.Series(np.r_[a, -a]).corr(pd.Series(np.r_[b, -b]), method="spearman")


def resolved(z, name, pairs):
    """Pairs whose observed difference has a 95% year-block interval excluding zero."""
    ok = support(z, name)
    counts = year_weights(n=1000)[:, None]
    m = (ok[pairs.a] & ok[pairs.b])[None]
    kind = MEASURES[name][3]
    s = [summarise(z[name][i, 0], kind, counts * m, z["dry7"][i, 0]) for i in (pairs.a.values, pairs.b.values)]
    low, high = np.nanquantile(s[0] - s[1], [0.025, 0.975], axis=0)
    return (low > 0) | (high < 0)


def design(t, r, square):
    """Averages as predictors, scaled to keep the fit well conditioned."""
    t, r = (np.asarray(t) - 8) / 5, (np.asarray(r) - 1000) / 500
    return np.stack([np.ones_like(t), t, r] + ([t**2] if square else []), -1)


def site_values(z, name, source, years=None):
    ok = support(z, name)
    short = ok.sum(1) < 20
    if years is not None:
        ok = ok & years
    w = ok.astype(float)
    v = summarise(z[name][:, source], MEASURES[name][3], w, z["dry7"][:, source])
    t = summarise(z["temp"][:, 0], "mean", w)
    r = summarise(z["rain"][:, 0], "mean", w)
    v[short] = np.nan
    return v, t, r


def from_averages(z, name, pairs, block, group, square, years=None):
    """Pair difference predicted from observed averages, leaving out both stations' blocks."""
    v, t, r = site_values(z, name, 0, years)
    x = design(t, r, square)
    use = group & np.isfinite(v)
    ok = support(z, name)
    share = name in ("late_frost", "window14", "dry_persistence")
    out = np.full(len(pairs), np.nan)
    for k, (a, b) in enumerate(zip(pairs.a, pairs.b)):
        train = use & ~np.isin(block, [block[a], block[b]])
        if train.sum() < 10:
            continue
        beta = np.linalg.lstsq(x[train], v[train], rcond=None)[0]
        w = ok[a] & ok[b] if years is None else ok[a] & ok[b] & years
        if not w.any():
            continue
        at = design(z["temp"][[a, b], 0][:, w].mean(1), z["rain"][[a, b], 0][:, w].mean(1), square)
        p = np.clip(at @ beta, 0, 1 if share else None)
        out[k] = p[0] - p[1]
    return out
