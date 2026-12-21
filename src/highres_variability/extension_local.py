"""Do neighbouring locations experience different anomalies in the same year?"""

from itertools import combinations
import numpy as np
import pandas as pd
from .extension_scores import PRODUCTS, SITES, save, reduce_months, panel
from .product_scores import corr


def contrast(a):
    d = a - a.mean(0)
    baseline = np.mean(d[:, 0] ** 2)
    if baseline < 1e-12:
        return None
    return 1 - np.mean((d[:, 1:] - d[:, :1]) ** 2, axis=0) / baseline


def local(metric, a):
    for country, g in SITES.groupby("country"):
        for i, j in combinations(g.index, 2):
            s, t = SITES.loc[i], SITES.loc[j]
            dx = (s.lon - t.lon) * np.cos(np.deg2rad((s.lat + t.lat) / 2))
            km = 111.195 * np.hypot(dx, s.lat - t.lat)
            if km > 25:
                continue
            z = a[:, i] - a[:, j]
            z = z[np.isfinite(z).all(1)]
            if len(z) < 20:
                continue
            skill = contrast(z)
            if skill is None:
                continue
            r = corr(z)
            for k, p in enumerate(PRODUCTS):
                yield dict(
                    metric=metric,
                    country=country,
                    first=s.station,
                    second=t.station,
                    km=km,
                    relief=abs(s.height - t.height),
                    years=len(z),
                    product=p,
                    skill=skill[k],
                    r=r[k],
                    obs_sd=z[:, 0].std(ddof=1),
                    sd=z[:, k + 1].std(ddof=1),
                    mean_error=abs(z[:, 0].mean() - z[:, k + 1].mean()),
                )


def build():
    mid = reduce_months((panel("tmin") + panel("tmax")) / 2)
    rain = reduce_months(panel("prec"), True)
    df = pd.DataFrame([*local("mid", mid), *local("prec", rain)])
    save("neighbours", df)
    save(
        "local",
        df.groupby(["metric", "country", "product"])
        .agg(
            pairs=("skill", "size"),
            median_skill=("skill", "median"),
            positive_fraction=("skill", lambda x: (x > 0).mean()),
            median_r=("r", "median"),
            obs_sd=("obs_sd", "median"),
            sd=("sd", "median"),
            mean_error=("mean_error", "median"),
        )
        .reset_index(),
    )


if __name__ == "__main__":
    build()
