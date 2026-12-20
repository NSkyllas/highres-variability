"""Resumable Swiss ERA5 forecast years, including the final midnight."""

import cdsapi

from .memory import wait_for_ram
from .swiss_forecast import CACHE, fetch


def build():
    dest = CACHE / "midnight-2020.grib"
    if not dest.exists():
        tmp = dest.with_suffix(".partial")
        cdsapi.Client(quiet=True, progress=False).retrieve(
            "reanalysis-era5-single-levels",
            {
                "product_type": ["reanalysis"],
                "variable": [
                    v + "imum_2m_temperature_since_previous_post_processing" for v in ("min", "max")
                ],
                "year": ["2020"],
                "month": ["01"],
                "day": ["01"],
                "time": ["00:00"],
                "area": [48, 5.5, 45.25, 11],
                "data_format": "grib",
                "download_format": "unarchived",
            },
        ).download(str(tmp))
        tmp.replace(dest)
    for y in reversed(range(1990, 2020)):
        wait_for_ram(2048)
        fetch(y)
        print(y, flush=True)


if __name__ == "__main__":
    build()


def reduce_cds():
    import eccodes as ec
    import numpy as np

    from .product_archive import CACHE as dest
    from .swiss_forecast import hourly
    from .swiss_panel import era, sites, stencil

    last = {}
    with (CACHE / "midnight-2020.grib").open("rb") as f:
        while (msg := ec.codes_grib_new_from_file(f)) is not None:
            try:
                assert (
                    ec.codes_get(msg, "validityDate") == 20200101
                    and ec.codes_get(msg, "validityTime") == 0
                )
                last[ec.codes_get(msg, "paramId")] = (
                    ec.codes_get_values(msg).reshape(12, 23)[::-1] - 273.15
                )
            finally:
                ec.codes_release(msg)
    r, c = stencil(sites())
    for y in reversed(range(1990, 2020)):
        wait_for_ram(2048)
        data = hourly(y)
        for k, v, fn in [(201, "tasmax", np.max), (202, "tasmin", np.min)]:
            x = data[k]
            d = np.concatenate([x[1:], last[k][None]]).reshape(-1, 24, 12, 23)
            last[k] = x[0].copy()
            np.save(dest / f"cds-{y}-{v}.npy", era(fn(d, 1), r, c)[:, :, 0])
    for v in ("tasmin", "tasmax"):
        np.save(
            dest / f"forecast-{v}.npy",
            np.concatenate([np.load(dest / f"cds-{y}-{v}.npy") for y in range(1990, 2020)]),
        )
