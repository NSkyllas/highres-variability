"""Measure sensitivity of mapped fields to geographic averaging around station cells."""

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.spatial import cKDTree
from .ten import CACHE, OUT, STATS, grid
from .ten_export import layers, cv
from .product_archive import SITES


def support(c):
    mask, tr = grid(c)
    rows, cols = np.where(mask)
    lon, lat = tr @ (cols + 0.5, rows + 0.5)
    scale = 111.195 * np.cos(np.deg2rad(lat.mean()))
    tree = cKDTree(np.column_stack([lon * scale, lat * 111.195]))
    s = SITES.query("country==@c")
    x, y = (~tr) @ (s.lon.values, s.lat.values)
    lookup = np.full(mask.shape, -1)
    lookup[mask] = np.arange(mask.sum())
    idx = lookup[y.astype(int), x.astype(int)]
    idx = idx[idx >= 0]
    operators = []
    for width in [5, 10, 25]:
        lists = tree.query_ball_point(tree.data[idx], width / 2)
        lengths = np.array([len(z) for z in lists])
        col = np.concatenate(lists)
        operators.append(
            csr_matrix(
                (np.cos(np.deg2rad(lat[col])), col, np.r_[0, lengths.cumsum()]),
                shape=(len(idx), len(lat)),
            )
        )
    data = np.load(CACHE / c / "summary.npy", mmap_mode="r")
    records = []
    for r in layers():
        if r["stat"] == "years":
            continue
        z = data[r["index"]]
        a = cv(z[1], z[0]) if r["stat"] == "cv" else z[STATS.index(r["stat"])]
        valid = np.isfinite(a)
        row = dict(country=c, name=r["name"], support_sites=valid[idx].sum())
        for w, op in zip([5, 10, 25], operators):
            count = op @ valid
            avg = (op @ np.nan_to_num(a)) / np.where(count > 0, count, np.nan)
            diff = abs(a[idx] - avg)
            row[f"support_{w}km"] = np.nanmedian(diff) if valid[idx].any() else np.nan
        records.append(row)
    return pd.DataFrame(records)


def build():
    frame = pd.read_csv(OUT / "validation.csv").merge(
        pd.concat([support("CHE"), support("NLD")]), on=["country", "name"], validate="one_to_one"
    )
    frame = frame.merge(
        pd.read_csv(OUT / "catalogue.csv")[["name", "metric", "stat", "unit"]],
        on="name",
        validate="many_to_one",
    )
    risks = {
        "cold",
        "hot",
        "frost",
        "summer",
        "dtr",
        "tmin",
        "tmax",
        "last",
        "first_frost",
        "ffp",
        "warm_run",
        "frost_run",
        "any_frost",
    }
    frame["check_extrema_dates"] = frame.metric.isin(risks)
    frame["use"] = frame.screen.map(
        {
            "limited": "insufficient station contrast or coverage",
            "higher error": "exploratory only",
            "caution": "check against local observations",
            "lower error": "candidate for regional comparisons",
        }
    )
    frame.loc[frame.check_extrema_dates & (frame.screen == "lower error"), "use"] = (
        "check flagged dates before regional use"
    )
    frame.loc[frame.metric == "cold", "use"] = "sensitive to 2007, require independent verification"
    frame.to_csv(OUT / "use-guide.csv", index=False, float_format="%.7f")


if __name__ == "__main__":
    build()
