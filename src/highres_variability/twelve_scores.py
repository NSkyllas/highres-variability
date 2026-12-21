"""Common-year comparisons. Keep marginal quantiles separate from year ranks."""

import numpy as np
from scipy.stats import rankdata
from .twelve import OLD, FIELDS, save
from .twelve_grids import summary
from .product_scores import SITES, NAMES
from .contrast_scores import year_weights
from .swiss_spread import spread

CORE = ["temp", "rain", "frost", "dry", "hot", "cold", "rx1", "rx5", "gdd250"]


def ranks(x):
    r = rankdata(x, axis=-1, nan_policy="omit")
    r -= np.nanmean(r, -1, keepdims=True)
    norm = np.linalg.norm(np.nan_to_num(r), axis=-1)
    return r / np.where(norm > 0, norm, np.nan)[..., None]


def overlap(x):
    n = np.isfinite(x[:, 0]).sum(1)
    k = np.ceil(n / 10).astype(int)
    cutoff = np.sort(-x, axis=-1)[np.arange(len(x)), :, k - 1, None]
    greater = -x < cutoff
    tie = -x == cutoff
    weight = greater + tie * (k[:, None] - greater.sum(-1))[:, :, None] / tie.sum(-1, keepdims=True)
    score = (weight[:, :1] * weight).sum(-1) / k[:, None]
    varies = np.nanstd(x, axis=-1) > 0
    return np.where(varies & varies[:, :1], score, np.nan)


def matched(x):
    return np.where(np.isfinite(x).all(1, keepdims=True), x, np.nan).astype(float)


def validate(x, k, meta):
    n = len(x)
    z = summary(x.reshape(-1, 30), k)
    z = {key: v.reshape(n, -1) for key, v in z.items()}
    r = ranks(x)
    rho = np.sum(np.nan_to_num(r * r[:, :1]), axis=-1)
    rho[~np.isfinite(r * r[:, :1]).any(-1)] = np.nan
    high = overlap(x)
    low = overlap(-x)
    for j in range(1, 6):
        d = x[:, j] - x[:, 0]
        row = dict(
            **meta,
            product=NAMES[j],
            sites=n,
            years=z["years"][:, 0].sum(),
            annual_mae=np.nanmean(abs(d), 1).mean(),
            rho_sites=np.isfinite(rho[:, j]).sum(),
        )
        for name, v in [("rho", rho), ("upper_hit", high), ("lower_hit", low)]:
            if np.isfinite(v[:, j]).any():
                row[name] = np.nanmean(v[:, j])
        for key, v in z.items():
            if key == "years":
                continue
            row[key + "_obs"] = v[:, 0].mean()
            row[key + "_bias"] = (v[:, j] - v[:, 0]).mean()
            row[key + "_mae"] = abs(v[:, j] - v[:, 0]).mean()
            row[key + "_spread"] = np.ptp(v[:, 1:], axis=1).mean()
        yield row


def bootstrap(x, blocks):
    rec = spread(x[:, :3].transpose(2, 0, 1), blocks)
    yield dict(stat="sd", **rec)
    _, ix = np.unique(blocks, return_inverse=True)
    b = ix.max() + 1
    weights = np.random.default_rng(42).multinomial(b, np.ones(b) / b, 1000)[:, ix]
    counts = year_weights(n=1000)
    indices = np.stack([np.repeat(np.arange(30), v) for v in counts])

    def error(a):
        s = np.sort(a, axis=-1)
        n = np.isfinite(a).sum(-1)
        j = 0.9 * (n - 1)
        lo = j.astype(int)
        q = np.take_along_axis(s, lo[..., None], -1)[..., 0] * (1 - j + lo) + np.take_along_axis(
            s, np.ceil(j).astype(int)[..., None], -1
        )[..., 0] * (j - lo)
        return q, abs(q[..., 1:] - q[..., :1])

    q, e = error(x[:, :3])
    err = np.concatenate(
        [error(x[:, :3, v].transpose(2, 0, 1, 3))[1] for v in np.split(indices, 50)]
    )
    gain = err[:, :, 1] - err[:, :, 0]
    good = np.isfinite(gain)
    draws = np.nansum(gain * weights, 1) / (weights * good).sum(1)
    yield dict(
        stat="p90",
        sites=len(x),
        blocks=b,
        observed=q[:, 0].mean(),
        chelsa=q[:, 1].mean(),
        era=q[:, 2].mean(),
        chelsa_error=e[:, 0].mean(),
        era_error=e[:, 1].mean(),
        gain=(e[:, 1] - e[:, 0]).mean(),
        low=np.quantile(draws, 0.025),
        high=np.quantile(draws, 0.975),
    )


def pairs(a, g, c):
    for i, j in zip(*np.triu_indices(len(g), 1)):
        ids = g.index[[i, j]]
        v = a[ids, 0]
        valid = np.isfinite(v[:, [0, 3]]).all((0, 1))
        if valid.sum() < 20:
            continue
        temp, rain = np.diff(v[:, [0, 3]][:, :, valid].mean(-1), axis=0)[0]
        if abs(temp) > 0.5 or abs(rain) > 50:
            continue
        for k in CORE:
            x = v[:, FIELDS.index(("annual", k))]
            ok = valid & np.isfinite(x).all(0)
            if ok.sum() < 20:
                continue
            d = np.diff(np.quantile(x[:, ok], [0.1, 0.5, 0.9], axis=1), axis=1).ravel()
            yield dict(
                country=c,
                a=g.station.iloc[i],
                b=g.station.iloc[j],
                temp=temp,
                rain=rain,
                metric=k,
                years=ok.sum(),
                p10=d[0],
                p50=d[1],
                p90=d[2],
            )


def main():
    a = np.load(OLD / "station-years.npy", mmap_mode="r")
    rows = []
    sens = []
    interval = []
    pair = []
    y = np.arange(1990, 2020)
    for c, g in SITES.groupby("country"):
        pair.extend(pairs(a, g, c))
        for i, (w, k) in enumerate(FIELDS):
            x = matched(a[g.index, :, i])
            ok = np.isfinite(x[:, 0]).sum(-1) >= 20
            meta = dict(country=c, name=w + "_" + k)
            if not ok.any():
                continue
            rows.extend(validate(x[ok], k, meta))
            if w != "annual" or k not in CORE:
                continue
            interval.extend(dict(**meta, **r) for r in bootstrap(x[ok], g.block.values[ok]))
            for test, mask, m in [
                ("baseline", y > 0, 20),
                ("early", y < 2005, 10),
                ("late", y >= 2005, 10),
                ("omit2007", y != 2007, 20),
                ("omit_flags", ~np.isin(y, [1991, 2002, 2007]), 20),
                ("min25", y > 0, 25),
                ("min30", y > 0, 30),
            ]:
                t = x[:, :, mask]
                t = t[np.isfinite(t[:, 0]).sum(1) >= m]
                if not len(t):
                    continue
                hit = overlap(t)
                for stat, v in [
                    ("p90", np.nanquantile(t, 0.9, axis=-1)),
                    ("sd", np.nanstd(t, axis=-1, ddof=1)),
                ]:
                    for j in range(1, 6):
                        sens.append(
                            dict(
                                **meta,
                                test=test,
                                stat=stat,
                                product=NAMES[j],
                                sites=len(t),
                                upper_hit=np.nanmean(hit[:, j]),
                                observed=v[:, 0].mean(),
                                mae=abs(v[:, 0] - v[:, j]).mean(),
                            )
                        )
    for key, v in [
        ("validation", rows),
        ("sensitivity", sens),
        ("intervals", interval),
        ("station-pairs", pair),
    ]:
        save(key, v)


if __name__ == "__main__":
    main()
