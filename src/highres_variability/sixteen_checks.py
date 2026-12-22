"""Verdicts on the carried-over expectations, and exploratory checks added after scoring."""

import numcodecs
import numpy as np
import pandas as pd
import requests

from . import earthhub
from .sixteen import ALL, FAULT, NEW, complete_years, interval, measures, panel, raw, stations, statistic
from .sixteen_archive import centre, pixels
from .sixteen_sites import CACHE, OUT, save


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def verdicts():
    rows = []
    o = read("transfer-order").groupby(["old", "new"])["rank"].mean()
    rows += [dict(test="T1", region=b, detail=f"mean rank correlation with {a}", value=v, holds=v >= 0.6) for (a, b), v in o.items()]
    for r in read("transfer-choice").itertuples():
        rows.append(dict(test="T2", region=r.new, detail=r.measure, value=r.excess_pct, holds=r.holds))
    real = read("pair-real").query("rule=='main'")
    for r in real[real.country.isin(NEW) & real.measure.isin(["frost_days", "warm_days", "hot_dry"])].itertuples():
        rows.append(dict(test="T3", region=r.country, detail=r.measure, value=r.full_repeatability, holds=r.full_repeatability >= 0.5 and r.p_holm < 0.05))
    s = read("pair-scores").query("rule=='main' and product=='CHELSA'").set_index(["country", "measure"]).label
    for m in ("warm_days", "hot_dry"):
        rows.append(dict(test="T4", region="DEC", detail=f"{m} recovered", value=np.nan, holds=s["DEC", m] == "real and recovered"))
    found = [m for m in measures("FRM") if s["FRM", m] == "real and recovered"]
    rows.append(dict(test="T4", region="FRM", detail="nothing recovered. Found: " + (", ".join(found) or "none"), value=len(found), holds=not found))
    for r in read("transfer-averages").itertuples():
        rows.append(dict(test="T5", region=r.region, detail=r.measure, value=r.ratio, holds=r.holds))
    e = read("events").query("product=='CHELSA'").pivot(index="event", columns="country")
    for k in e.index:
        old = e.detection.loc[k, ["NLD", "CHE"]]
        for c in NEW:
            d = e.detection.loc[k, c]
            rows.append(dict(test="T6", region=c, detail=k, value=d, holds=d > e.chance.loc[k, c] and old.min() - 0.1 <= d <= old.max() + 0.1))
    save("transfer-tests", rows)
    t = pd.DataFrame(rows)
    print(t.groupby(["test", "region"]).holds.agg(["sum", "size"]))
    print(t[~t.holds.astype(bool)].round(3).to_string())


def orography(s):
    """Height of the ERA5 surface at each station, interpolated like its temperature."""
    path = CACHE / "era5-height.npy"
    if path.exists():
        return np.load(path)
    lon, lat = centre(*pixels(s.lon.to_numpy(), s.lat.to_numpy()))
    i, j = np.floor(lat * 4).astype(int), np.floor(lon * 4).astype(int)
    u, v = lat * 4 - i, lon * 4 - j
    out = np.zeros(len(s))
    with requests.Session() as q:
        meta = requests.get(earthhub.BASE + "zarr.json", timeout=60).json()["consolidated_metadata"]["metadata"]["z"]
        chunk = meta["chunk_grid"]["configuration"]["chunk_shape"]
        print(meta["dimension_names"], chunk, meta["attributes"].get("units"))
        blocks = {}
        for a in (0, 1):
            for b in (0, 1):
                row, col = 360 - (i + a), j + b
                w = (u if a else 1 - u) * (v if b else 1 - v)
                for k in range(len(s)):
                    key = (row[k] // chunk[-2], col[k] // chunk[-1])
                    if key not in blocks:
                        name = "z/c/" + "/".join(map(str, ([600] if len(chunk) == 3 else []) + list(map(int, key))))
                        z = np.frombuffer(numcodecs.blosc.decompress(earthhub.fetch(q, name)), "<f4").reshape(chunk)
                        blocks[key] = z[0] if len(chunk) == 3 else z
                    out[k] += w[k] * blocks[key][row[k] % chunk[-2], col[k] % chunk[-1]]
    out /= 9.80665
    np.save(path, out)
    return out


def height(s):
    """Exploratory: does the height ERA5 really uses explain the corrections on land we called flat?"""
    h = orography(s)
    rows, keep = [], []
    for c in ALL:
        k = (s.country == c).to_numpy()
        g = s[k].reset_index(drop=True)
        gap = h[k] - g.height.to_numpy()
        x, good = complete_years(raw(c, s)[:, :3], (FAULT,))
        d = np.nanmean(x[:, 1, 1:3] - x[:, 2, 1:3], (1, 2))
        ok = np.isfinite(d)
        for name, q in [("terrain cell", g.gap.to_numpy()), ("ERA5 surface", gap)]:
            flat = ok & (abs(q) <= 100)
            rows.append(dict(region=c, height=name, stations=ok.sum(), flat=flat.sum(), median_correction=np.median(abs(d[flat])) if flat.any() else np.nan,
                             slope_per_km=1000 * np.polyfit(q[ok], d[ok], 1)[0], r2=np.corrcoef(q[ok], d[ok])[0, 1] ** 2))
        z = panel(c, s, 3)
        if c == "FRM":
            coast = (abs(gap) <= 100) & (g.coast_km <= 10).to_numpy()
            v = statistic(z, "warm_days")
            m = coast & np.isfinite(v).all(1)
            a, b = abs(v[m, 1] - v[m, 0]), abs(v[m, 2] - v[m, 0])
            rows.append(dict(region=c, height="M9 with ERA5 surface", stations=m.sum(), flat=m.sum(), median_correction=np.nan,
                             slope_per_km=np.nan, r2=np.nan, ratio=a.mean() / b.mean(), low=interval(a, g.block[m].to_numpy(), b)[0], high=interval(a, g.block[m].to_numpy(), b)[1]))
        # Average error of the daily extremes tells where missing hot days come from.
        for i, v in [(1, "tasmin"), (2, "tasmax")]:
            e = np.nanmean(x[:, 1:, i] - x[:, :1, i], 2)
            f = ok & (abs(gap) <= 100)
            keep.append(dict(region=c, variable=v, stations=ok.sum(), chelsa=np.nanmean(e[ok, 0]), era5=np.nanmean(e[ok, 1]), flat=f.sum(),
                             chelsa_flat=np.nanmean(e[f, 0]) if f.any() else np.nan, era5_flat=np.nanmean(e[f, 1]) if f.any() else np.nan))
    save("exploratory-height", rows)
    save("exploratory-extremes", keep)
    print(pd.DataFrame(rows).round(2).to_string())
    print(pd.DataFrame(keep).round(2).to_string())


def between():
    """Contrasts between regional station means, and how many stations match an old region on averages."""
    v = read("validation").query("product in ['CHELSA','ERA5']").pivot(index="measure", columns=["region", "product"], values=["observed", "estimate"])
    rows = []
    for i, a in enumerate(ALL):
        for b in ALL[i + 1 :]:
            for m in v.index:
                o = v.loc[m, ("observed", b, "CHELSA")] - v.loc[m, ("observed", a, "CHELSA")]
                if np.isfinite(o):
                    rows.append(dict(first=a, second=b, measure=m, observed=o, **{q: v.loc[m, ("estimate", b, q)] - v.loc[m, ("estimate", a, q)] for q in ("CHELSA", "ERA5")}))
    save("between-regions", rows)
    s = stations()
    m = {}
    for c in ALL:
        z = panel(c, s)
        m[c] = [q[np.isfinite(q)] for q in (statistic(z, "midpoint")[:, 0], statistic(z, "rain")[:, 0])]
    rows = []
    for a in ALL[:2]:
        for b in NEW:
            near = (abs(m[a][0][:, None] - m[b][0]) <= 0.5) & (abs(m[a][1][:, None] - m[b][1]) <= 0.05 * (m[a][1][:, None] + m[b][1]) / 2)
            rows.append(dict(old=a, new=b, pairs=near.sum(), old_stations=near.any(1).sum(), new_stations=near.any(0).sum()))
    save("similar-stations", rows)
    print(pd.DataFrame(rows).to_string())


def reproduce():
    """The old regions must give the labels already published without 2016."""
    a = read("pair-scores").query("rule=='main' and country in ['NLD','CHE']").set_index(["country", "measure", "product"]).label
    b = pd.read_csv("results/without-2016/session-15/scores.csv").query("rule=='main'").set_index(["country", "measure", "product"]).label
    j = pd.concat([a.rename("now"), b.rename("before")], axis=1).dropna()
    print("same labels", (j.now == j.before).sum(), "of", len(j))
    print(j[j.now != j.before].to_string())


if __name__ == "__main__":
    verdicts()
    reproduce()
    between()
    height(stations())
