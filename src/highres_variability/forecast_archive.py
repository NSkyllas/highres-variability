"""Resumable Swiss ERA5 forecast years, including the final midnight."""

from .swiss_forecast import fetch, CACHE
from .memory import wait_for_ram
import cdsapi


def build():
    dest = CACHE / "midnight-2020.grib"
    if not dest.exists():
        tmp = dest.with_suffix(".partial")
        cdsapi.Client(quiet=True, progress=False).retrieve(
            "reanalysis-era5-single-levels",
            dict(
                product_type=["reanalysis"],
                variable=[
                    v + "imum_2m_temperature_since_previous_post_processing" for v in ("min", "max")
                ],
                year=["2020"],
                month=["01"],
                day=["01"],
                time=["00:00"],
                area=[48, 5.5, 45.25, 11],
                data_format="grib",
                download_format="unarchived",
            ),
        ).download(str(tmp))
        tmp.replace(dest)
    for y in reversed(range(1990, 2020)):
        wait_for_ram(2048)
        fetch(y)
        print(y, flush=True)


if __name__ == "__main__":
    build()
