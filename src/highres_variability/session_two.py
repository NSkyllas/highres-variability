"""Common-year validation and the 2007 day-boundary diagnostic."""
from pathlib import Path

import numpy as np
import pandas as pd

from .arco import hour, series
from .attribution import aggregate, sample
from .download import ROOT
from .earthhub import CACHE
from .metrics import annual
from .precision import year_values
from .process import land, stations
from .validate import paired, scores

OUT = Path("results/session-2")
SOURCES = ("knmi", "era5", "chelsa")


def calendar_days(values, year, field):
    left, right = hour(year)-hour(1990), hour(year+1)-hour(1990)
    offset = int(field == "tp")
    x = values[left+offset:right+offset].reshape(-1, 24, 14, 19)
    if field == "tp":
        return x.sum(axis=1, dtype=float)*1000
    return aggregate(x, "tas")


def compare_rain(year, daily):
    rate = year_values(ROOT/"era5", "MTPR", year)
    ref = aggregate(rate, "pr")
    diff = daily-ref
    row = dict(year=year, cell_days=diff.size, mae=np.abs(diff).mean(),
               max_abs=np.abs(diff).max(), changed=int(((daily < 1) != (ref < 1)).sum()))
    for k, x in annual(daily, "pr").items():
        y = annual(ref, "pr")[k]
        row[k+"_mae"] = np.abs(x-y).mean()
        row[k+"_max"] = np.abs(x-y).max()
    return row


def window_errors(year, variable, sites, valid, chelsa):
    field = "MN2T" if variable == "tasmin" else "MX2T"
    # Calendar days contain intervals ending at 01 through the next 00 UTC.
    x = year_values(CACHE/"windows", field, year).reshape(-1, 14, 19)
    dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")[1:-1]
    for start in (-1, 0, 6):
        part = x[24+start:len(x)-24+start].reshape(-1, 24, 14, 19)
        e = sample(aggregate(part, variable), sites, "linear")
        err = np.abs(e[:, valid]-chelsa[1:-1, valid])
        for day, errors in zip(dates, err):
            yield dict(date=day, variable=variable, start=start, stations=len(errors),
                       mae=errors.mean(), median=np.median(errors))


def summarise(table, minimum=20):
    records = []
    for (metric, station), group in table.groupby(["metric", "station"]):
        g = group.dropna(subset=list(SOURCES))
        if len(g) < minimum:
            continue
        row = dict(metric=metric, station=station, years=len(g), knmi_sd=g.knmi.std(),
                   knmi_mean=g.knmi.mean())
        for name in SOURCES[1:]:
            result = scores(g.knmi.to_numpy(), g[name].to_numpy())
            row[name+"_sd"] = g[name].std()
            for k in ("bias", "rmse", "pearson", "sd_ratio", "mae"):
                row[name+"_"+k] = result[k]
        records.append(row)
    sites = pd.DataFrame(records)
    grouped = sites.groupby("metric")
    summary = grouped.median(numeric_only=True).drop(columns=["station", "years"])
    summary.insert(0, "station_years", grouped.years.sum())
    summary.insert(0, "stations", grouped.size())
    return sites, summary.reset_index()


def run():
    OUT.mkdir(exist_ok=True, parents=True)
    mask = land()
    temp, rain = series("t2m"), series("tp")
    records, checks, timing = [], [], []
    for year in range(1990, 2020):
        sites = stations(year)
        inside = mask[sites.r, sites.c]
        for var, obs, chelsa in paired(year):
            if var in ("tas", "pr"):
                daily = calendar_days(temp if var == "tas" else rain, year,
                                      "t2m" if var == "tas" else "tp")
                if var == "pr" and year >= 2017:
                    checks.append(compare_rain(year, daily))
            else:
                code = "MN2T" if var == "tasmin" else "MX2T"
                daily = aggregate(year_values(CACHE/"windows", code, year), var)
                if 2006 <= year <= 2008:
                    valid = inside & np.isfinite(obs+chelsa).all(axis=0)
                    timing.extend(window_errors(year, var, sites, valid, chelsa))
            era = sample(daily, sites, "linear")
            values = [annual(a, var) for a in (obs, era, chelsa)]
            for k in values[0]:
                for i in np.flatnonzero(inside):
                    records.append(dict(year=year, station=sites.station.iloc[i], metric=k,
                                        **{s: x[k][i] for s, x in zip(SOURCES, values)}))
    table = pd.DataFrame(records)
    sites, summary = summarise(table)
    errors = pd.DataFrame(timing)
    months = errors.groupby([errors.date.dt.to_period("M"), "variable", "start"]).mae.mean().unstack()
    months["best"] = months.idxmin(axis=1)
    for name, frame in [("annual", table), ("stations", sites), ("summary", summary),
                        ("precipitation", pd.DataFrame(checks)), ("daily_windows", errors),
                        ("monthly_windows", months.reset_index())]:
        frame.to_csv(OUT/f"{name}.csv", index=False, float_format="%.8f")


if __name__ == "__main__":
    run()
