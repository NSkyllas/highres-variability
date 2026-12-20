"""Station-level matched errors and spatial and year-block confidence intervals."""

import numpy as np
import pandas as pd
from .sequences import OUT, SOURCES, YEARS
from .scale import interval, blocks, xy
from .process import stations


def analyse(data):
    sites = stations(2019).set_index("station")
    rows = []
    detail = []
    for (period, metric), g in data.groupby(["period", "metric"]):
        z = g.pivot(index="year", columns="station", values=list(SOURCES)).reindex(YEARS)
        ids = z.knmi.columns
        loc = sites.loc[ids]
        groups = blocks(xy(loc.lon, loc.lat), 50)
        o, c, e = [z[m].to_numpy() for m in SOURCES]
        for case in ["all", "omit2007", "omit_flags"]:
            ok = np.isfinite(o + c + e)
            exclude = {"all": [], "omit2007": [2007], "omit_flags": [1991, 2002, 2007]}[case]
            if period == "djf":
                exclude = exclude + [y + 1 for y in exclude]
            ok[np.isin(list(YEARS), exclude)] = False
            keep = ok.sum(0) >= 20
            if not keep.any():
                continue
            av, lo, hi, jlo, jhi = interval(np.where(ok, abs(e - o) - abs(c - o), np.nan), groups)
            for name, a in [("chelsa", c), ("era", e)]:
                common = dict(period=period, metric=metric, case=case, model=name)
                stats = []
                for i in np.flatnonzero(keep):
                    obs = o[ok[:, i], i]
                    pred = a[ok[:, i], i]
                    delta = pred - obs
                    r = np.corrcoef(obs, pred)[0, 1] if obs.std() > 0 and pred.std() > 0 else np.nan
                    row = dict(
                        obs_mean=obs.mean(),
                        model_mean=pred.mean(),
                        obs_sd=obs.std(ddof=1),
                        model_sd=pred.std(ddof=1),
                        bias=delta.mean(),
                        mae=abs(delta).mean(),
                        rmse=np.sqrt(np.mean(delta**2)),
                        r=r,
                        sd_error=abs(pred.std(ddof=1) - obs.std(ddof=1)),
                    )
                    stats.append(row)
                    if case == "all":
                        detail.append(dict(**common, station=ids[i], years=len(obs), **row))
                df = pd.DataFrame(stats)
                rows.append(
                    dict(
                        **common,
                        sites=len(stats),
                        station_years=ok[:, keep].sum(),
                        correlations=df.r.count(),
                        **df.median().to_dict(),
                        gain=av,
                        low=lo,
                        high=hi,
                        joint_low=jlo,
                        joint_high=jhi,
                    )
                )
    for file, items in [("scores", rows), ("stations", detail)]:
        pd.DataFrame(items).to_csv(OUT / f"{file}.csv", index=False, float_format="%.7f")


if __name__ == "__main__":
    analyse(pd.read_csv(OUT / "years.csv"))
