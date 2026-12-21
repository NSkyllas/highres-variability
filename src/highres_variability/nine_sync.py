"""Balanced site decomposition and station-pair synchrony on a 365-day calendar."""

from itertools import combinations
import numpy as np
import pandas as pd
from scipy.ndimage import uniform_filter1d
from .nine import SITES, DATES, load, save, wait_for_ram
from .product_scores import NAMES

BINS = [0, 10, 25, 50, 100, 200]


def split(a):
    mu = a.mean((0, 1))
    cycle = uniform_filter1d(a.mean(0), 31, axis=0, mode="wrap") - mu
    year = a.mean(1) - mu
    return mu, cycle, year, a - mu - cycle - year[:, None]


def components(v, a):
    rows = []
    for i, s in SITES.iterrows():
        x = a[:, :, i]
        x = x[np.isfinite(x).all((1, 2))].astype(float)
        if len(x) < 20:
            continue
        mu, cycle, year, res = split(x)
        items = dict(
            level=mu,
            seasonal_sd=cycle.std(0),
            annual_sd=year.std(0, ddof=1),
            residual_sd=res.std((0, 1)),
            daily_change=abs(np.diff(x, axis=1)).mean((0, 1)),
        )
        if v == "pr":
            wet = x >= 1
            items.update(
                wet_pct=100 * wet.mean((0, 1)),
                intensity=(x * wet).sum((0, 1)) / wet.sum((0, 1)),
                wet_sd=(100 * wet.mean(1)).std(0, ddof=1),
            )
        for k, z in items.items():
            for j, p in enumerate(NAMES[1:], 1):
                rows.append(
                    dict(
                        variable=v,
                        station=s.station,
                        band=s.band,
                        product=p,
                        component=k,
                        years=len(x),
                        obs=z[0],
                        value=z[j],
                        error=abs(z[j] - z[0]),
                    )
                )
    return rows


def compare(x, y):
    x = x - x.mean(0)
    y = y - y.mean(0)
    d = x - y
    den = np.sqrt((x * x).sum(0) * (y * y).sum(0))
    return (x * y).sum(0) / den, d.std(0, ddof=1), np.sqrt(np.mean((d - d[:, :1]) ** 2, axis=0))


def pairs(v, a):
    for country, g in SITES.groupby("country"):
        for i, j in combinations(g.index, 2):
            s, t = SITES.loc[i], SITES.loc[j]
            km = 111.195 * np.hypot(
                (s.lon - t.lon) * np.cos(np.deg2rad((s.lat + t.lat) / 2)), s.lat - t.lat
            )
            if km >= 200:
                continue
            u = a[:, :, i]
            w = a[:, :, j]
            ok = np.isfinite(u).all((1, 2)) & np.isfinite(w).all((1, 2))
            if ok.sum() < 20:
                continue
            x, y = u[ok].astype(float), w[ok].astype(float)
            xx, yy = [z - uniform_filter1d(z.mean(0), 31, axis=0, mode="wrap") for z in [x, y]]
            for scale, values in [
                ("daily", (xx.reshape(-1, 6), yy.reshape(-1, 6))),
                ("annual", ((x.sum(1), y.sum(1)) if v == "pr" else (x.mean(1), y.mean(1)))),
            ]:
                r, sd, rmse = compare(*values)
                for k, p in enumerate(NAMES[1:], 1):
                    yield dict(
                        country=country,
                        variable=v,
                        scale=scale,
                        first=s.station,
                        second=t.station,
                        years=ok.sum(),
                        km=km,
                        lower=BINS[np.searchsorted(BINS, km, side="right") - 1],
                        elevation_gap=abs(s.height - t.height),
                        terrain=(s.sd5 + t.sd5) / 2,
                        product=p,
                        obs_r=r[0],
                        r=r[k],
                        r_error=abs(r[k] - r[0]),
                        obs_sd=sd[0],
                        sd=sd[k],
                        contrast_rmse=rmse[k],
                    )


def build():
    rows = []
    pr = []
    for v in ["tas", "pr"]:
        wait_for_ram(2048)
        a = load(v, True)[~((DATES.month == 2) & (DATES.day == 29))].reshape(30, 365, len(SITES), 6)
        rows.extend(components(v, a))
        pr.extend(pairs(v, a))
        del a
    df = pd.DataFrame(rows)
    save("components-sites", df)
    save(
        "components",
        df.groupby(["variable", "band", "component", "product"])
        .agg(
            sites=("error", "size"),
            obs=("obs", "mean"),
            value=("value", "mean"),
            mae=("error", "mean"),
        )
        .reset_index(),
    )
    df = pd.DataFrame(pr)
    save("pairs", df)

    def summary(data, keys):
        return (
            data.groupby(keys)
            .agg(
                pairs=("r", "size"),
                obs_r=("obs_r", "median"),
                r=("r", "median"),
                r_error=("r_error", "median"),
                obs_sd=("obs_sd", "median"),
                sd=("sd", "median"),
                contrast_rmse=("contrast_rmse", "median"),
            )
            .reset_index()
        )

    keys = ["country", "variable", "scale", "lower", "product"]
    save("synchrony", summary(df, keys))
    df["gap"] = np.where(df.elevation_gap >= 500, "500+", "under500")
    df["roughness"] = np.where(df.terrain >= 200, "200+", "under200")
    save("terrain", summary(df, keys + ["gap", "roughness"]))


if __name__ == "__main__":
    build()
