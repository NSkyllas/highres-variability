"""Historical distribution errors and a disjoint 2010–2019 calendar test."""

import numpy as np
import pandas as pd
from .eleven import CACHE, SITES, NAMES, WIDTHS, VARS, KEYS, CAL, supported, save

EVENT = {"tas": "above10", "tasmin": "below0", "tasmax": "above25", "pr": "wet"}
SEASONS = {
    "annual": np.ones(365, bool),
    "djf": CAL.month.isin([12, 1, 2]),
    "mam": CAL.month.isin([3, 4, 5]),
    "jja": CAL.month.isin([6, 7, 8]),
    "son": CAL.month.isin([9, 10, 11]),
}


def flag(z, v):
    return {"tas": z > 10, "tasmin": z < 0, "tasmax": z > 25, "pr": z >= 1}[v]


def evaluate(x, v, i, full, train):
    site = SITES.iloc[i]
    test = x[20:, :, 0]
    event = flag(test, v)
    for season, season_mask in SEASONS.items():
        valid = np.isfinite(test) & np.isfinite(train).all((0, 1, 3))[None, :] & season_mask
        valid[valid.sum(1) < 0.8 * season_mask.sum()] = False
        if valid.any(1).sum() < 7:
            continue
        obs = test[valid].astype(float)
        dates = np.where(valid)[1]
        occurred = event[valid]
        for j, w in enumerate(WIDTHS):
            for k, product in enumerate(NAMES):
                pred = train[j, k, dates].astype(float)
                prob = pred[:, 3] / 100
                # Evaluate the central interval and both tails with quantile loss.
                diff = obs[:, None] - pred[:, 1:3]
                loss = np.maximum(diff * [0.05, 0.95], diff * [-0.95, -0.05])
                yield dict(
                    station=site.station,
                    country=site.country,
                    fold=site.fold,
                    band=site.band,
                    variable=v,
                    product=product,
                    season=season,
                    width=w,
                    days=len(obs),
                    years=valid.any(1).sum(),
                    brier=np.mean((prob - occurred) ** 2),
                    probability_bias=100 * np.mean(prob - occurred),
                    coverage90=100 * np.mean((diff[:, 0] >= 0) & (diff[:, 1] <= 0)),
                    loss05=loss[:, 0].mean(),
                    loss95=loss[:, 1].mean(),
                    mean_rmse=np.sqrt(np.mean((pred[:, 0] - obs) ** 2)),
                )


def historical(v, i, x, full):
    site = SITES.iloc[i]
    metrics = KEYS[v]
    keys = ["mean", "sd", "iqr", "q05", "q50", "q95", EVENT[v]]
    if v == "pr":
        keys += ["wet_mean", "wet_q95", "heavy10", "heavy20", "heavy30", "wet01", "wet2"]
    for j, w in enumerate(WIDTHS):
        a = full[j].astype(float)
        base = a[0, :, 1] >= 20
        for key in keys:
            ok = base.copy()
            if key in ["wet_mean", "wet_q95"]:
                ok &= (a[:, :, metrics.index("wet_days")] >= 30).all(0) & (
                    a[:, :, metrics.index("wet_years")] >= 10
                ).all(0)
            z = a[:, :, metrics.index(key)]
            ok &= np.isfinite(z).all(0)
            if ok.sum() < 300:
                continue
            for k, p in enumerate(NAMES[1:], 1):
                err = z[k, ok] - z[0, ok]
                yield dict(
                    country=site.country,
                    band=site.band,
                    station=site.station,
                    variable=v,
                    metric=key,
                    width=w,
                    product=p,
                    calendar_days=ok.sum(),
                    observed=z[0, ok].mean(),
                    estimate=z[k, ok].mean(),
                    bias=err.mean(),
                    mae=abs(err).mean(),
                )


def build():
    tests = []
    hist = []
    for v in VARS:
        x = supported(v)
        for i in SITES.index:
            with np.load(CACHE / f"{v}-{i}.npz") as f:
                full = f["full"]
                tests.extend(evaluate(x[:, :, i], v, i, full, f["training"]))
                hist.extend(historical(v, i, x, full))
        print(v, flush=True)
    t = pd.DataFrame(tests)
    h = pd.DataFrame(hist)
    save("heldout-sites", t)
    save("historical-sites", h)
    h["sites"] = 1
    save(
        "historical",
        h.groupby(["country", "variable", "metric", "width", "product"])
        .agg(
            sites=("sites", "size"),
            observed=("observed", "mean"),
            estimate=("estimate", "mean"),
            bias=("bias", "mean"),
            mae=("mae", "mean"),
        )
        .reset_index(),
    )
    result = []
    for name, q in [("development", t[t.fold != 0]), ("reserved", t[t.fold == 0]), ("all", t)]:
        a = (
            q.groupby(["country", "season", "variable", "width", "product"])
            .agg(
                sites=("station", "size"),
                days=("days", "sum"),
                **{
                    k: (k, "mean")
                    for k in [
                        "brier",
                        "probability_bias",
                        "coverage90",
                        "loss05",
                        "loss95",
                        "mean_rmse",
                    ]
                },
            )
            .reset_index()
        )
        a["group"] = name
        result.append(a)
    save("heldout", pd.concat(result))


if __name__ == "__main__":
    build()
