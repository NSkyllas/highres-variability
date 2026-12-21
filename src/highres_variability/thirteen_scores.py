"""One-to-one timing comparisons on common, complete calendar years."""

import numpy as np
import pandas as pd
from .thirteen import RULES, CACHE, BOUNDS, DATES, ALTS, scan, save
from .product_scores import SITES, NAMES
from .thirteen_maps import pool, POOL
from .contrast_scores import year_weights

YEAR = DATES.year.to_numpy() - 1990
MONTH = DATES.month.to_numpy()


def match(o, p, tolerance=None):
    # Ordered disjoint intervals. Earliest feasible partner maximises pair count.
    a = o["start"].tolist()
    b = p["start"].tolist()
    u = o["end"].tolist() if tolerance is None else a
    v = p["end"].tolist() if tolerance is None else b
    tol = tolerance or 0
    i = j = 0
    left = []
    right = []
    while i < len(a) and j < len(b):
        if u[i] + tol < b[j]:
            i += 1
        elif v[j] + tol < a[i]:
            j += 1
        else:
            left.append(i)
            right.append(j)
            i += 1
            j += 1
    return np.asarray(left, int), np.asarray(right, int)


def split(o, p):
    return (
        np.searchsorted(p["start"], o["end"], side="right") - np.searchsorted(p["end"], o["start"])
        > 1
    )


def byyear(events):
    return np.bincount(YEAR[events["start"]], minlength=30)


def scores(o, p):
    i, j = match(o, p)
    a = o[i]
    b = p[j]
    hits = len(i)
    rec = dict(
        observed=len(o),
        predicted=len(p),
        hits=hits,
        misses=len(o) - hits,
        false_alarms=len(p) - hits,
        fragmented=split(o, p).sum(),
        merged=split(p, o).sum(),
    )
    if len(o):
        rec.update(detection=hits / len(o), fragmentation=rec["fragmented"] / len(o))
        for t in (0, 1, 3):
            rec[f"onset_{t}"] = len(match(o, p, t)[0]) / len(o)
    if len(p):
        rec.update(false_fraction=1 - hits / len(p), merging=rec["merged"] / len(p))
    if hits:
        for field in ("start", "end", "active", "peak", "severity"):
            d = b[field].astype(float) - a[field]
            rec[field + "_bias"] = d.mean()
            rec[field + "_mae"] = abs(d).mean()
        rec["iou"] = (
            (np.minimum(a["end"], b["end"]) - np.maximum(a["start"], b["start"]) + 1)
            / (np.maximum(a["end"], b["end"]) - np.minimum(a["start"], b["start"]) + 1)
        ).mean()
    return rec, byyear(a)


def periods(x, omit=False):
    ok = np.isfinite(x).all(0)
    good = np.logical_and.reduceat(ok, BOUNDS[0, :, 0])
    if omit:
        good[[1, 12, 17]] = False
    return good, np.where(good[YEAR], x, np.nan)


def events(x, key, alt=None, bridge=False):
    e, off = scan(x, key, alt=alt, bridge=bridge)
    return [s[(s["flags"] & 3) == 0] for s in (e[i:j] for i, j in zip(off[:-1], off[1:]))]


def curve(e):
    return np.bincount(e["active"].clip(max=31), minlength=32)[::-1].cumsum()[::-1][1:]


def uncertainty(panel):
    w = year_weights(n=1000)
    result = []
    contrasts = []
    for (c, k), rows in panel.items():
        blocks, y = zip(*rows)
        a = np.array(y, dtype=float)
        _, ix = np.unique(blocks, return_inverse=True)
        b = ix.max() + 1
        sw = np.random.default_rng(42).multinomial(b, np.ones(b) / b, 1000)[:, ix]
        for stat, num, den in [("detection", 1, 0), ("persistence", 4, 3)]:
            estimates = {}
            # Counts pooled across station-years, resample dates and space together.
            for j, name in enumerate(NAMES[:3]):
                if stat == "detection" and not j:
                    continue
                t = a[:, j]
                if not t[:, den].sum():
                    continue

                def draws(idx):
                    return ((w @ t[:, idx].T) * sw).sum(1)

                d = draws(den)
                v = draws(num)[d > 0] / d[d > 0]
                estimates[name] = (
                    t[:, num].sum() / t[:, den].sum(),
                    np.divide(draws(num), d, out=np.full(len(d), np.nan), where=d > 0),
                )
                result.append(
                    dict(
                        country=c,
                        event=k,
                        stat=stat,
                        product=name,
                        sites=len(ix),
                        blocks=b,
                        denominator=t[:, den].sum(),
                        estimate=t[:, num].sum() / t[:, den].sum(),
                        draws=len(v),
                        low=np.quantile(v, 0.025),
                        high=np.quantile(v, 0.975),
                    )
                )
            for ref in ("ERA5", "Station"):
                if ref not in estimates or "CHELSA" not in estimates:
                    continue
                y, z = estimates["CHELSA"]
                r, q = estimates[ref]
                dif = z - q
                if np.isfinite(dif).any():
                    contrasts.append(
                        dict(
                            country=c,
                            event=k,
                            stat=stat,
                            reference=ref,
                            difference=y - r,
                            low=np.nanquantile(dif, 0.025),
                            high=np.nanquantile(dif, 0.975),
                            draws=np.isfinite(dif).sum(),
                        )
                    )
    save("contrasts", contrasts)
    save("intervals", result)


def main():
    rows = []
    dist = []
    sens = []
    curves = []
    panel = {}
    for k, (v, *_) in RULES.items():
        data = np.load(CACHE / f"{v}.npy", mmap_mode="r")
        for s, site in SITES.iterrows():
            x = data[6 * s : 6 * s + 6]
            good, a = periods(x)
            if good.sum() < 20:
                continue
            base = dict(
                country=site.country,
                station=site.station,
                event=k,
                band=site.band,
                height=site.height,
                sd5=site.sd5,
                years=good.sum(),
                valid_days=good[YEAR].sum(),
            )
            seq = events(a, k)
            counts = []
            for j, (e, name) in enumerate(zip(seq, NAMES)):
                meta = dict(**base, product=name)
                stats = pool(e, np.array([0, len(e)], "i8"))[0]
                yearly = byyear(e)[good]
                dist.append(
                    dict(
                        **meta,
                        **dict(zip(POOL, stats)),
                        per_year=yearly.mean(),
                        per_100days=len(e) * 100 / base["valid_days"],
                        sd_year=yearly.std(ddof=1),
                        mean_intensity=e["mean"].mean() if len(e) else np.nan,
                    )
                )
                h = byyear(e)
                if j:
                    rec, h = scores(seq[0], e)
                    rows.append(dict(**meta, **rec))
                if j < 3:
                    lower, upper = {"dry": (7, 14), "frost": (3, 4)}.get(k, (5, 10))
                    counts.append(
                        [
                            byyear(seq[0]),
                            h,
                            byyear(e),
                            byyear(e[e["active"] >= lower]),
                            byyear(e[e["active"] >= upper]),
                        ]
                    )
                for season, months in [
                    ("annual", None),
                    ("djf", [12, 1, 2]),
                    ("mam", [3, 4, 5]),
                    ("jja", [6, 7, 8]),
                    ("son", [9, 10, 11]),
                ]:
                    t = e if months is None else e[np.isin(MONTH[e["start"]], months)]
                    curves.append(
                        dict(
                            country=site.country,
                            event=k,
                            product=name,
                            season=season,
                            **{f"d{i + 1}": z for i, z in enumerate(curve(t))},
                        )
                    )
            panel.setdefault((site.country, k), []).append((site.block, counts))
            for test, other in [("omit_flags", None), ("bridge", None)] + [
                ("threshold", alt) for alt in ALTS.get(k, [])
            ]:
                valid, t = periods(x, True) if test == "omit_flags" else (good, a)
                if valid.sum() < 20:
                    continue
                es = events(t, k, other, test == "bridge")
                for j, e in enumerate(es):
                    hits = len(match(es[0], e)[0])
                    sens.append(
                        dict(
                            country=site.country,
                            event=k,
                            station=site.station,
                            product=NAMES[j],
                            test=test if other is None else f"alt_{other}",
                            years=valid.sum(),
                            events=len(e),
                            observed=len(es[0]),
                            hits=hits,
                            per_year=len(e) / valid.sum(),
                            days=(e["end"] - e["start"] + 1).mean() if len(e) else np.nan,
                            interruptions=e["interruptions"].sum(),
                        )
                    )
        print(k, len(rows), flush=True)
    save("site-scores", rows)
    save("site-distributions", dist)
    for name, r in [("scores", rows), ("distributions", dist)]:
        g = pd.DataFrame(r).groupby(["country", "event", "product"])
        table = g.mean(numeric_only=True)
        table["sites"] = g.size()
        if name == "scores":
            for key in [
                "observed",
                "predicted",
                "hits",
                "misses",
                "false_alarms",
                "fragmented",
                "merged",
            ]:
                table[key] = g[key].sum()
            table["detection_sites"] = g.detection.count()
            table["matched_sites"] = g.hits.apply(lambda x: (x > 0).sum())
        save(name, table.reset_index())
    survival = (
        pd.DataFrame(curves).groupby(["country", "event", "product", "season"]).sum().reset_index()
    )
    save("survival", survival)
    s = pd.DataFrame(sens).groupby(["country", "event", "product", "test"])
    save(
        "sensitivity",
        s.agg(
            sites=("years", "size"),
            years=("years", "sum"),
            events=("events", "sum"),
            observed=("observed", "sum"),
            hits=("hits", "sum"),
            per_year=("per_year", "mean"),
            days=("days", "mean"),
            interruptions=("interruptions", "sum"),
        ).reset_index(),
    )
    uncertainty(panel)


if __name__ == "__main__":
    main()
