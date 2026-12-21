"""Remove the three flagged Dutch archive years together as a sensitivity check."""

import numpy as np
import pandas as pd
from .extension_scores import panel, reduce_months, YEARS, SITES, PRODUCTS, save
from .product_scores import stats


def build():
    mid = reduce_months((panel("tmin") + panel("tmax")) / 2)
    rows = []
    for i, s in SITES.iterrows():
        if s.country != "NLD":
            continue
        ok = np.isfinite(mid[:, i]).all(1)
        clean = ok & ~np.isin(YEARS, [1991, 2002, 2007])
        if clean.sum() < 20:
            continue
        for period, ix in [("full", ok), ("omit_three", clean)]:
            v = stats(mid[ix, i], YEARS[ix])
            for j, p in enumerate(PRODUCTS):
                rows.append(
                    dict(
                        period=period,
                        station=s.station,
                        product=p,
                        years=ix.sum(),
                        mae=v["mae"][j],
                        sd_error=v["sd_error"][j],
                    )
                )
    save("audit", pd.DataFrame(rows))


if __name__ == "__main__":
    build()
