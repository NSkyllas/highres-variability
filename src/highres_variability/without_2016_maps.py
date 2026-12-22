"""Rebuild the Swiss temperature maps of Sessions 10 and 12 without 2016, from stored yearly values."""

import numpy as np
import pandas as pd
import rasterio

from .product_archive import SITES
from .ten import FIELDS, WINDOWS, grid
from .ten_export import DEFS, write
from .twelve import read
from .twelve_grids import summary
from .without_2016 import CHE, OUT, WORK

KEYS = {"temp", "tmin", "tmax", "dtr", "gdd5", "daily_change", "anomaly_sd", "lag1", "cold", "frost", "frost_run", "hot", "summer", "warm_run",
        "gdd100", "gdd250", "gdd500", "onset", "end", "length", "last", "first_frost", "ffp"}
STATS = ["mean", "sd", "residual_sd", "trend", "iqr", "p10", "p50", "p90", "years"]


def drop(x, window):
    x = x.copy()
    x[:, 26] = np.nan
    # A winter is labelled by its January, so December 2016 belongs to 2017.
    if window == "djf":
        x[:, 27] = np.nan
    return x


def main():
    mask, tr = grid("CHE")
    folder = WORK / "CHE"
    folder.mkdir(exist_ok=True, parents=True)
    pairs = pd.read_csv("results/session-10/CHE-pairs.csv")
    index = np.full(mask.shape, -1)
    index[mask] = np.arange(mask.sum())
    x, y = (~tr) @ (CHE.lon.values, CHE.lat.values)
    at = index[y.astype(int), x.astype(int)]
    rows, extra, catalogue = [], [], []
    for w in WINDOWS:
        items, values = [], []
        for i, (window, k) in enumerate(FIELDS):
            if window != w or k not in KEYS:
                continue
            a = read("CHE", i)
            old, new = summary(a, k), summary(drop(a, w), k)
            for s in STATS:
                items.append(dict(name=f"{w}_{k}_{s}", unit="years" if s == "years" else DEFS[k][0] + (" per decade" if s == "trend" else ""), definition=DEFS[k][1]))
                values.append(new[s].astype("f4"))
                if s == "years":
                    continue
                p, q = old[s], new[s]
                ok = np.isfinite(p) & np.isfinite(q)
                if not ok.any():
                    continue
                d = q[ok] - p[ok]
                r = dict(layer=f"{w}_{k}_{s}", unit=items[-1]["unit"], cells=ok.sum())
                for tag, v in [("original", p[ok]), ("without_2016", q[ok])]:
                    r.update({f"{tag}_{n}": np.quantile(v, f) for n, f in [("p05", 0.05), ("median", 0.5), ("p95", 0.95)]})
                r.update(change_median=np.median(d), change_p95_abs=np.quantile(abs(d), 0.95), largest_change=abs(d).max(),
                         rank_r=pd.Series(p[ok]).corr(pd.Series(q[ok]), method="spearman") if np.ptp(p[ok]) and np.ptp(q[ok]) else np.nan)
                rows.append(r)
                if w == "annual" and (k, s) in [("temp", "sd"), ("frost", "sd")]:
                    on = at >= 0
                    for tag, v in [("original", p), ("without_2016", q)]:
                        gap = abs(v[pairs.i] - v[pairs.j])
                        rel = pd.Series(v[at[on]])
                        extra.append(dict(layer=r["layer"], version=tag, matched_pair_median=np.nanmedian(gap), matched_pair_p90=np.nanquantile(gap, 0.9),
                                          stations=on.sum(), rank_r_relief=rel.corr(pd.Series(CHE.sd5.values[on]), method="spearman"),
                                          rank_r_height=rel.corr(pd.Series(CHE.height.values[on]), method="spearman")))
        path = folder / f"{w}.tif"
        write(path, mask, tr, items, values)
        with rasterio.open(path, "r+") as f:
            f.update_tags(period="1990-2019 without 2016", source="CHELSA Daily v2.1")
        catalogue += [dict(file=path.name, band=j, **r) for j, r in enumerate(items, 1)]
        print(w, len(items), flush=True)
    save = lambda n, r: pd.DataFrame(r).to_csv(OUT / f"{n}.csv", index=False, float_format="%.6g")
    save("maps", rows)
    save("maps-catalogue", catalogue)
    save("maps-terrain", extra)


def ranges():
    """Session 8 extension: spread between products in the temperature SD map."""
    from . import extension_maps as m, extension_scores as e

    full = m.reduce_months
    m.OUT = e.OUT = OUT / "extension-8"
    m.YEARS = m.YEARS[m.YEARS != 2016]
    m.reduce_months = lambda a, precip=False, spring=False: np.delete(full(a, precip, spring), 26, 0)
    m.build()
    # Only the Swiss temperature map is affected.
    for name in ("CHE-prec", "NLD-mid", "NLD-prec"):
        (m.OUT / f"{name}.tif").unlink()


if __name__ == "__main__":
    main()
    ranges()
