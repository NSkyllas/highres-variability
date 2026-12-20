"""Retrieve forecast interval extrema for a Swiss cross-check via CDS."""

import cdsapi

from .swiss_archive import CACHE


def fetch(year):
    dest = CACHE / f"forecast-{year}.grib"
    if dest.exists():
        return
    request = {
        "product_type": ["reanalysis"],
        "variable": [
            v + "imum_2m_temperature_since_previous_post_processing" for v in ("min", "max")
        ],
        "year": [str(year)],
        "month": [f"{i:02}" for i in range(1, 13)],
        "day": [f"{i:02}" for i in range(1, 32)],
        "time": [f"{i:02}:00" for i in range(24)],
        "area": [48, 5.5, 45.25, 11],
        "data_format": "grib",
        "download_format": "unarchived",
    }
    tmp = dest.with_suffix(".partial")
    cdsapi.Client(quiet=True, progress=False, sleep_max=30).retrieve(
        "reanalysis-era5-single-levels", request
    ).download(str(tmp))
    tmp.replace(dest)


def hourly(year):
    import eccodes as ec
    import numpy as np
    import pandas as pd

    times = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h")
    lookup = {int(t.strftime("%Y%m%d%H")): i for i, t in enumerate(times)}
    data = {k: np.full((len(times), 12, 23), np.nan, dtype="f4") for k in (201, 202)}
    with (CACHE / f"forecast-{year}.grib").open("rb") as f:
        while (msg := ec.codes_grib_new_from_file(f)) is not None:
            try:

                def get(name):
                    return ec.codes_get(msg, name)

                code = get("paramId")
                i = lookup[get("validityDate") * 100 + get("validityTime") // 100]
                if not i:
                    np.testing.assert_allclose(
                        ec.codes_get_array(msg, "latitudes").reshape(12, 23)[:, 0],
                        48 - np.arange(12) / 4,
                    )
                    np.testing.assert_allclose(
                        ec.codes_get_array(msg, "longitudes").reshape(12, 23)[0],
                        5.5 + np.arange(23) / 4,
                    )
                data[code][i] = ec.codes_get_values(msg).reshape(12, 23)[::-1] - 273.15
            finally:
                ec.codes_release(msg)
    if not all(np.isfinite(a).all() for a in data.values()):
        raise ValueError(f"Incomplete forecast {year}")
    return data


def compare(year=2007):
    import numpy as np
    import pandas as pd

    from .swiss_archive import DATES, sites
    from .swiss_panel import era, stencil
    from .swiss_terrain import OUT

    data = hourly(year)
    r, c = stencil(sites())
    s = pd.read_csv(OUT / "sites.csv").query("country=='CHE'")
    rows = []
    for code, v, j in [(202, "tasmin", 1), (201, "tasmax", 2)]:
        assert np.isfinite(data[code]).all()
        d = data[code][1:-23].reshape(-1, 24, 12, 23)
        forecast = era(d.min(1) if j == 1 else d.max(1), r, c)[:, :, 0]
        snap = np.load(CACHE / f"panel-{year}-{v}.npz")["era"][:-1, :, 0]
        obs = np.load(CACHE / f"combined-{v}.npy", mmap_mode="r")[DATES.year == year][
            :-1, : len(s), 0
        ]
        for band, g in s.groupby("band"):
            k = g.index
            rows.append(
                {
                    "year": year,
                    "band": band,
                    "variable": v,
                    "days": len(d),
                    "forecast_minus_snapshot": np.mean(forecast[:, k] - snap[:, k]),
                    "snapshot_mae": np.nanmean(abs(snap[:, k] - obs[:, k])),
                    "forecast_mae": np.nanmean(abs(forecast[:, k] - obs[:, k])),
                }
            )
    pd.DataFrame(rows).to_csv(OUT / "forecast.csv", index=False, float_format="%.5f")


if __name__ == "__main__":
    fetch(2007)
    compare()
