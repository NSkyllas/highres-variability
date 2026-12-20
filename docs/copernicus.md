# Session 2 · ERA5 delivery benchmark

Use the [CDS hourly single-level dataset](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download)
with the [API set up](https://cds.climate.copernicus.eu/how-to-api) and
the licence accepted by the account holder. The first request returned
HTTP 403 until the licence was accepted. Keep credentials outside Git.

## Reproduce the January 2007 request

Run this Python example from the repository root with `cdsapi` installed.
It downloads the Dutch grid only. The output stays separate from the
NCAR cache. A repeat request may use a cached result on the server.

```python
import time
from pathlib import Path

import cdsapi

dataset = "reanalysis-era5-single-levels"
request = {
    "product_type": ["reanalysis"],
    "variable": [
        "minimum_2m_temperature_since_previous_post_processing",
        "maximum_2m_temperature_since_previous_post_processing",
        "mean_total_precipitation_rate",
        "2m_temperature",
    ],
    "year": ["2007"],
    "month": ["01"],
    "day": [f"{i:02}" for i in range(1, 32)],
    "time": [f"{i:02}:00" for i in range(24)],
    "area": [53.75, 3, 50.5, 7.5],
    "data_format": "grib",
    "download_format": "unarchived",
}
folder = Path.home() / "data/highres/cds"
folder.mkdir(parents=True, exist_ok=True)
target = folder / "2007-01-31-all.grib"
if target.exists():
    raise FileExistsError(target)
client = cdsapi.Client(quiet=True, progress=False, sleep_max=10)
start = time.monotonic()
result = client.retrieve(dataset, request)
ready = time.monotonic()
result.download(str(target))
print("Wait and processing (s)", ready - start)
print("Download (s)", time.monotonic() - ready)
print("Bytes", target.stat().st_size)
```

## Initial result

On 20 December 2026 the CDS job spent 10.9 seconds queued and 231.8 seconds
running. The client took 254.9 seconds to observe readiness, including
submission and polling. Transfer took 0.71 seconds for 1,904,640 bytes.
Each of the four fields had 744 valid hours on a 14 × 19 grid.

The January NCAR forecast starts at 06 UTC with its first interval ending
at 07 UTC. Across the 737 overlapping hourly minima, mean absolute
difference was 0.000032 °C and the maximum was 0.000122 °C. These differences
are small enough to warrant checking the classification of temperatures
very close to freezing before combining products.

At the end of Session 1 the missing 1,855 NCAR files represented 795,840
hourly grids. The same number of fields and grid cells at this GRIB
packing density would require about 509 MB. Monthly batches would span
324 months from 1990 through 2016, with some overlap at forecast boundaries.
At 256 seconds per month that would take 23 hours sequentially. This is
a scenario based on a single request. Queue time varies and subsequent
requests can wait while an earlier job runs. The benchmark does not
replace any [NCAR files](era5.md).
