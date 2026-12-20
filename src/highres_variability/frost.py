"""Calendar timing of air frost. These dates do not predict tissue damage."""
from pathlib import Path

import numpy as np
import pandas as pd

from .process import land, stations
from .validate import paired


def last_frost(x, dates):
    """Last subzero minimum through June, expressed in days from 1 March."""
    anchor = pd.Timestamp(dates[0].year, 3, 1)
    first_half = dates.month <= 6
    offset = (dates[first_half]-anchor).days.to_numpy()[:, None]
    a = x[first_half]
    complete = np.isfinite(a).all(axis=0)
    frost = a < 0
    day = np.where(frost, offset, -np.inf).max(axis=0)
    return np.where(complete & frost.any(axis=0), day, np.nan), complete


def compare(years, folder):
    mask = land()
    rows = []
    for year in years:
        sites = stations(year)
        dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")
        for variable, obs, model in paired(year):
            if variable != "tasmin":
                continue
            o, a = last_frost(obs, dates)
            m, b = last_frost(model, dates)
            observed_count = (obs[dates.month <= 6] < 0).sum(axis=0)
            model_count = (model[dates.month <= 6] < 0).sum(axis=0)
            for i in np.flatnonzero(a & b & mask[sites.r, sites.c]):
                rows.append(dict(station=sites.station.iloc[i], year=year, obs=o[i], model=m[i],
                                 obs_count=observed_count[i], model_count=model_count[i]))
    data = pd.DataFrame(rows)
    data["error"] = data.model - data.obs
    results = []
    for site, g in data.groupby("station"):
        if len(g) < 20:
            continue
        p = g.dropna()
        results.append(dict(station=site, complete=len(g), paired_dates=len(p),
                            missed_years=(g.obs.notna() & g.model.isna()).sum(),
                            extra_years=(g.obs.isna() & g.model.notna()).sum(),
                            both_absent=(g.obs.isna() & g.model.isna()).sum(),
                            count_r=p.obs_count.corr(p.model_count),
                            obs_mean=p.obs.mean(), model_mean=p.model.mean(),
                            obs_sd=p.obs.std(), model_sd=p.model.std(), bias=p.error.mean(),
                            rmse=np.sqrt((p.error**2).mean()), r=p.obs.corr(p.model)))
    result = pd.DataFrame(results)
    result.to_csv(folder/"last_frost.csv", index=False, float_format="%.4f")
    print(result[["complete", "paired_dates", "missed_years", "extra_years", "both_absent"]].sum())
    print(result[result.paired_dates >= 20].median().round(2))


if __name__ == "__main__":
    compare(range(1990, 2020), Path("results/1990-2019"))
