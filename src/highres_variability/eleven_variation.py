"""Balanced seasonal variation, day-to-day dependence and paired event timing checks."""

import numpy as np
from .eleven import SITES, CACHE, NAMES, VARS, supported, save, CAL
from .eleven_scores import flag


def decompose(a):
    means = a.mean(1)
    within = a.var(1).mean(0)
    between = means.var(0)
    np.testing.assert_allclose(within + between, a.var((0, 1)), atol=1e-8)
    return np.sqrt(within), np.sqrt(between)


def season_indices(name):
    if name == "djf":
        return np.arange(-31, 59)
    lo, hi = {"mam": (3, 5), "jja": (6, 8), "son": (9, 11)}[name]
    return np.where((CAL.month >= lo) & (CAL.month <= hi))[0]


def ratio(x, y):
    return np.divide(x, y, out=np.full_like(x, np.nan, dtype=float), where=y > 0)


def corr(a, b):
    x = a - a.mean(0)
    y = b - b.mean(0)
    return ratio((x * y).sum(0), np.sqrt((x * x).sum(0) * (y * y).sum(0)))


def build():
    records = []
    events = []
    for v in VARS:
        x = supported(v)
        for i, s in SITES.iterrows():
            a = x[:, :, i].reshape(-1, 6).astype(float)
            with np.load(CACHE / f"{v}-{i}.npz") as f:
                base = f["training"][1, :, :, 0].T
            for season in ["djf", "mam", "jja", "son"]:
                ix = season_indices(season)
                years = np.arange(1 if season == "djf" else 0, 30)
                z = a[years[:, None] * 365 + ix]
                keep = np.isfinite(z).all((1, 2))
                years = years[keep]
                if len(years) < 20:
                    continue
                raw = z[keep]
                anom = raw - base[ix % 365]
                if not np.isfinite(anom).all():
                    continue
                within, between = decompose(raw)
                aw, ab = decompose(anom)
                t = years - years.mean()
                trend = t @ raw.mean(1) / (t @ t)
                residual = (raw.mean(1) - t[:, None] * trend).std(0, ddof=2)
                left = anom[:, :-1].reshape(-1, 6)
                right = anom[:, 1:].reshape(-1, 6)
                lag = corr(left, right)
                change = abs(np.diff(raw, axis=1)).mean((0, 1))
                dry = raw < 1
                dd = ratio((dry[:, :-1] & dry[:, 1:]).sum((0, 1)), dry[:, :-1].sum((0, 1)))
                wd = ratio((~dry[:, :-1] & dry[:, 1:]).sum((0, 1)), (~dry[:, :-1]).sum((0, 1)))
                for k, p in enumerate(NAMES):
                    records.append(
                        dict(
                            country=s.country,
                            station=s.station,
                            variable=v,
                            season=season,
                            product=p,
                            years=len(years),
                            within=within[k],
                            between=between[k],
                            anomaly_within=aw[k],
                            anomaly_between=ab[k],
                            trend_decade=10 * trend[k],
                            residual_sd=residual[k],
                            lag1=lag[k],
                            daily_change=change[k],
                            dry_after_dry=dd[k] if v == "pr" else np.nan,
                            dry_after_wet=wd[k] if v == "pr" else np.nan,
                        )
                    )
            y = a[20 * 365 :]
            y = y[np.isfinite(y).all(1)]
            if len(y) < 0.7 * 3650:
                continue
            occ = flag(y, v)
            err = y - y[:, :1]
            r = corr(y, y[:, :1])
            for k, p in enumerate(NAMES[1:], 1):
                events.append(
                    dict(
                        country=s.country,
                        station=s.station,
                        variable=v,
                        product=p,
                        days=len(y),
                        bias=err[:, k].mean(),
                        rmse=np.sqrt(np.mean(err[:, k] ** 2)),
                        r=r[k],
                        observed=occ[:, 0].sum(),
                        hits=(occ[:, 0] & occ[:, k]).sum(),
                        misses=(occ[:, 0] & ~occ[:, k]).sum(),
                        false_alarms=(~occ[:, 0] & occ[:, k]).sum(),
                    )
                )
    save("chronology", events)
    save("variation", records)


if __name__ == "__main__":
    build()
