"""Paired error summaries, shared-year resampling and spatial leverage checks."""

import numpy as np
import pandas as pd

from .network import OUT, YEARS


def year_weights(seed=301, n=2000, years=30):
    if years % 3:
        raise ValueError("Complete three-year blocks required")
    starts = np.random.default_rng(seed).integers(0, years, (n, years // 3))
    draws = ((starts[:, :, None] + np.arange(3)) % years).reshape(n, years)
    return np.stack([(draws == j).sum(axis=1) for j in range(years)], axis=1)


def weights(index, gauge):
    if gauge:
        cells = index.get_level_values("cell")
        w = 1 / cells.map(cells.value_counts()).to_numpy()
    else:
        w = np.ones(len(index))
    return w / w.sum()


def pair_scores(x, y):
    valid = np.isfinite(x)
    n = valid.sum(axis=1)
    delta = y - x
    nonzero = valid & (np.abs(x) > 1e-6)
    hit = nonzero & (np.sign(x) == np.sign(y)) & (np.abs(y) > 1e-6)
    sx, sy = np.nanstd(x, axis=1, ddof=1), np.nanstd(y, axis=1, ddof=1)
    centered = (x - np.nanmean(x, axis=1)[:, None]) * (y - np.nanmean(y, axis=1)[:, None])
    with np.errstate(invalid="ignore", divide="ignore"):
        return dict(
            years=n,
            observed=np.nanmean(x, axis=1),
            predicted=np.nanmean(y, axis=1),
            observed_sd=sx,
            predicted_sd=sy,
            bias=np.nanmean(delta, axis=1),
            rmse=np.sqrt(np.nanmean(delta**2, axis=1)),
            r=np.nansum(centered, axis=1) / ((n - 1) * sx * sy),
            sign=hit.sum(axis=1) / nonzero.sum(axis=1),
        )


def evaluate(g, case, obs="knmi", models=("nearest", "linear", "chelsa"), bootstrap=False):
    net, metric = g.network.iloc[0], g.metric.iloc[0]
    keys = ["cell", "a", "b", "km"]
    z = g.dropna(subset=[obs, *models]).pivot(index=keys, columns="year", values=[obs, *models])
    z = z[z[obs].count(axis=1) >= (17 if case == "omit_flag_years" else 20)]
    if not len(z):
        return [], []
    w = weights(z.index, net == "gauge")
    x = z[obs].reindex(columns=YEARS).to_numpy()
    res, detail, draws, errors = {}, [], {}, {}
    counts = year_weights() if bootstrap else None
    for name in models:
        y = z[name].reindex(columns=YEARS).to_numpy()
        info = pair_scores(x, y)
        d = z.index.to_frame(index=False).assign(network=net, metric=metric, model=name, **info)
        detail.append(d)
        res[name] = dict(
            network=net,
            metric=metric,
            case=case,
            model=name,
            pairs=len(w),
            sites=len(set(d.a) | set(d.b)),
            pair_years=d.years.sum(),
            mean_abs_obs=w @ abs(d.observed),
            mean_abs_model=w @ abs(d.predicted),
            mean_bias_abs=w @ abs(d.bias),
            obs_sd=w @ d.observed_sd,
            model_sd=w @ d.predicted_sd,
            rmse=w @ d.rmse,
            r_pairs=d.r.count(),
        )
        for col in ("r", "sign"):
            ok = d[col].notna()
            res[name][col] = np.average(d[col][ok], weights=w[ok]) if ok.any() else np.nan
        if bootstrap:
            numer = counts @ np.nan_to_num((x - y) ** 2).T
            denom = counts @ np.isfinite(x).astype(float).T
            errors[name] = np.sqrt(numer / denom)
            draws[name] = errors[name] @ w
    for name in models[:-1]:
        res[name]["gain"] = res[name]["rmse"] - res["chelsa"]["rmse"]
        if bootstrap:
            diff = draws[name] - draws["chelsa"]
            res[name]["low"], res[name]["high"] = np.quantile(diff, [0.025, 0.975])
            delta = (detail[models.index(name)].rmse - detail[-1].rmse).to_numpy()
            groups = set(d.cell) if net == "gauge" else set(d.a) | set(d.b)
            leave = []
            for item in groups:
                keep = (d.cell != item) if net == "gauge" else ((d.a != item) & (d.b != item))
                leave.append(np.average(delta[keep], weights=w[keep]))
            res[name]["leave_min"], res[name]["leave_max"] = min(leave), max(leave)
            if net == "gauge":
                # Keep every pair sharing a cell together. Use the same sampled
                # years for every cell and both products in a given replicate.
                cell_id, cells = pd.factorize(d.cell)
                rng = np.random.default_rng(302)
                mult = rng.multinomial(len(cells), np.full(len(cells), 1 / len(cells)), len(counts))
                joint = ((errors[name] - errors["chelsa"]) * w * mult[:, cell_id]).sum(axis=1)
                res[name]["joint_low"], res[name]["joint_high"] = np.quantile(joint, [0.025, 0.975])
    return list(res.values()), detail


def run():
    data = pd.read_csv(OUT / "contrasts.csv")
    summary, details = [], []
    for (net, k), g in data.groupby(["network", "metric"]):
        g = g.dropna(subset=["knmi", "nearest", "linear", "chelsa"])
        g = g[g.groupby(["a", "b"]).year.transform("size") >= 20]
        rows, detail = evaluate(g, "main", bootstrap=True)
        summary.extend(rows)
        details.extend(detail)
        cuts = [0, 5, 10, 15, 20, 30] if net == "gauge" else [0, 25, 30, 40, 50]
        for lo, hi in zip(cuts, cuts[1:]):
            h = g[(g.km > lo) & (g.km <= hi)]
            if len(h):
                summary.extend(evaluate(h, f"km_{lo}_{hi}")[0])
        if net == "gauge":
            closest = g.sort_values(["km", "a", "b"]).drop_duplicates("cell")
            single = g.merge(closest[["a", "b"]], on=["a", "b"])
            summary.extend(evaluate(single, "one_per_cell")[0])
            for case, h in [
                ("edge_1km", g[g.edge >= 1]),
                ("coastal", g[g.coastal == 2]),
                ("inland", g[g.coastal == 0]),
                (
                    "name_check",
                    g[~g.a.isin([583, 670, 733, 977]) & ~g.b.isin([583, 670, 733, 977])],
                ),
            ]:
                summary.extend(evaluate(h, case)[0])
            summary.extend(
                evaluate(g, "midnight", models=("nearest_utc", "linear_utc", "chelsa"))[0]
            )
            summary.extend(
                evaluate(
                    g, "end_label", obs="end_label", models=("nearest_utc", "linear_utc", "chelsa")
                )[0]
            )
        else:
            if k in ("frost", "last"):
                alternative = pd.read_csv(OUT / "flag_sensitivity.csv").query("metric==@k")
                h = g.drop(columns=["knmi", "nearest", "linear", "chelsa"]).merge(
                    alternative, on=["a", "b", "year", "metric"], validate="one_to_one"
                )
                summary.extend(evaluate(h, "omit_flag_days")[0])
            if k in ("temp", "frost", "last"):
                summary.extend(evaluate(g[~g.year.isin([1991, 2002, 2007])], "omit_flag_years")[0])
            # Use a deterministic shortest-first subset without repeated endpoints.
            used, chosen = set(), []
            for p in g.sort_values(["km", "a", "b"]).drop_duplicates(["a", "b"]).itertuples():
                if p.a not in used and p.b not in used:
                    used.update([p.a, p.b])
                    chosen.append((p.a, p.b))
            h = g.merge(pd.DataFrame(chosen, columns=["a", "b"]))
            summary.extend(evaluate(h, "disjoint")[0])
    pd.DataFrame(summary).to_csv(OUT / "scores.csv", index=False, float_format="%.7f")
    pd.concat(details).to_csv(OUT / "pair_scores.csv", index=False, float_format="%.7f")


if __name__ == "__main__":
    run()
