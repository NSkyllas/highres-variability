"""Retrieve forecast interval extrema for a Swiss cross-check via CDS."""

import cdsapi
from .swiss_archive import CACHE


def fetch(year):
    dest = CACHE / f"forecast-{year}.grib"
    if dest.exists():
        return
    request = dict(
        product_type=["reanalysis"],
        variable=[v + "imum_2m_temperature_since_previous_post_processing" for v in ("min", "max")],
        year=[str(year)],
        month=[f"{i:02}" for i in range(1, 13)],
        day=[f"{i:02}" for i in range(1, 32)],
        time=[f"{i:02}:00" for i in range(24)],
        area=[48, 5.5, 45.25, 11],
        data_format="grib",
        download_format="unarchived",
    )
    tmp = dest.with_suffix(".partial")
    cdsapi.Client(quiet=True, progress=False, sleep_max=30).retrieve(
        "reanalysis-era5-single-levels", request
    ).download(str(tmp))
    tmp.replace(dest)


if __name__ == "__main__":
    fetch(2007)
