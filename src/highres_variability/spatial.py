"""Station-pair contrasts on common complete years for the Dutch pilot."""

import numpy as np
import pandas as pd

from .arco import series
from .attribution import aggregate, sample
from .earthhub import CACHE
from .frost import last_frost
from .gauges import DATES, chelsa, observed
from .metrics import annual
from .network import OUT, YEARS, gauge_days
from .precision import year_values

PRODUCTS = ["knmi", "nearest", "linear", "chelsa"]


def precip_days(hourly, start):
    # Hour labels are interval ends. Start 08 UTC uses ends 09 through next 08.
    x = hourly[1 + start : 1 + start + 24 * len(DATES)]
    return x.reshape(len(DATES), 24, 14, 19).sum(axis=1, dtype=float) * 1000


def gauge_values(rain):
    sites = pd.read_csv(OUT / "gauges.csv", index_col="station").query("land and complete>=20")
    gauges = observed()[sites.index]
    values = {
        "knmi": gauge_days(gauges).to_numpy(),
        "end_label": gauge_days(gauges, 0).to_numpy(),
        "chelsa": chelsa()[sites.index].to_numpy(dtype=float),
    }
    for start in [0, 8]:
        grids = precip_days(rain, start)
        for method in ["nearest", "linear"]:
            values[method if start == 8 else method + "_utc"] = sample(grids, sites, method)
    for year in YEARS:
        subset = DATES.year == year
        measures = {key: annual(x[subset], "pr") for key, x in values.items()}
        for k in ("rain", "dry"):
            yield pd.DataFrame(
                dict(
                    year=year,
                    metric=k,
                    network="gauge",
                    station=sites.index,
                    **{key: a[k] for key, a in measures.items()},
                )
            )


def automatic_values(rain):
    sites = pd.read_csv(OUT / "automatic.csv", index_col="station")
    base = pd.read_csv("results/session-2/annual.csv").rename(columns={"era5": "linear"})
    dates = pd.read_csv("results/era5/earthhub/frost_years.csv").query(
        "start_utc==0 and method=='linear'"
    )
    dates = dates.rename(columns={"era": "linear"}).assign(metric="last")
    base = pd.concat([base, dates])[["year", "metric", "station", "knmi", "chelsa", "linear"]]
    grid = precip_days(rain, 0)
    temp = series("t2m")
    for year in YEARS:
        when = DATES[DATES.year == year]
        t = 24 * (when[0] - DATES[0]).days
        mean = aggregate(temp[t : t + 24 * len(when)].reshape(-1, 24, 14, 19), "tas")
        low = aggregate(year_values(CACHE / "windows", "MN2T", year), "tasmin")
        minimum = sample(low, sites, "nearest")
        all_values = dict(
            temp=sample(mean, sites, "nearest").mean(axis=0),
            frost=(minimum < 0).sum(axis=0),
            last=last_frost(minimum, when)[0],
        )
        all_values.update(annual(sample(grid[DATES.year == year], sites, "nearest"), "pr"))
        for k in ("temp", "frost", "last", "rain", "dry"):
            g = base[(base.year == year) & (base.metric == k)].copy()
            g["nearest"] = g.station.map(pd.Series(all_values[k], index=sites.index))
            g["network"] = "auto"
            yield g


def contrasts(values, pairs):
    rows = []
    for (net, k), g in values.groupby(["network", "metric"]):
        matrix = g.set_index(["station", "year"]).sort_index()
        for pair in pairs[(pairs.network == net) & pairs.metric.isin([k, "rain_dry"])].itertuples():
            years = [int(y) for y in pair.years.split()]
            cols = PRODUCTS + (["linear_utc", "nearest_utc", "end_label"] if net == "gauge" else [])
            d = matrix.loc[pair.a, cols].reindex(years) - matrix.loc[pair.b, cols].reindex(years)
            if pair.same:
                np.testing.assert_array_equal(d.nearest, 0)
            if d[["knmi", "linear", "chelsa"]].isna().any().any():
                raise ValueError(f"Incomplete pair {pair.a} {pair.b} {k}")
            rows.append(
                d.reset_index().assign(
                    network=net,
                    metric=k,
                    a=pair.a,
                    b=pair.b,
                    cell=pair.cell_a,
                    km=pair.km,
                    edge=pair.edge_km,
                    coastal=pair.coastal_sites,
                )
            )
    return pd.concat(rows, ignore_index=True)


def run():
    rain = series("tp", extra_hours=9)
    values = pd.concat([*gauge_values(rain), *automatic_values(rain)], ignore_index=True)
    data = contrasts(values, pd.read_csv(OUT / "pairs.csv"))
    data.to_csv(OUT / "contrasts.csv", index=False, float_format="%.8f")
    print(data.groupby(["network", "metric"]).nearest.agg(["size", "count"]))


if __name__ == "__main__":
    run()
