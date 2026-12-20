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

## Faster access for two variables

The [Copernicus cloud archive](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels-timeseries?tab=analysis_ready_data)
allows [direct, authenticated reads](https://confluence.ecmwf.int/spaces/CKB/pages/639215345/Analysis%2BReady%2BCloud%2BOptimised%2BARCO%2BData).
On 20 December the second standard hourly request waited over 29 minutes
and the derived daily request over 25 minutes before processing could
start. The first monthly timing is too optimistic for scheduling.

We read the geo-chunked surface store sequentially using the CDS token.
The two variables together took **105 seconds** for about 295 MB, including
decompression checks and local writes. Transfer times were 70.4 seconds
for 2 m air temperature and 34.6 seconds for total precipitation. The
160 chunks are stored separately under `~/data/highres/cds/arco`.

To reproduce the selection, use the geo-chunked surface store
`https://arco.datastores.ecmwf.int/cadl-arco-geo-002/arco/reanalysis_era5_single_levels/sfc/geoChunked.zarr`.
Read `t2m` and `tp` over 50.5–53.75° N and 3–7.5° E from January 1990
through January 2017 inclusive. For this store revision, chunks have
67,584 hours × 4 latitudes × 4 longitudes. Zero-based chunk indices
are 6–9, 140–143 and 183–187, respectively. Check coordinates first.
The latitude axis runs south to north and longitudes start at −180°.
Reverse the selected latitude axis before comparing to NCAR. The time
axis was continuous and all 237,432 hours per field were finite on the
14 × 19 grid. January 2017 provides an overlap with the original cache.

- All 744 January hourly temperature grids matched the NCAR values exactly.
- Compare hourly total precipitation in metres multiplied by 1,000 to
  the NCAR mean rate multiplied by 3,600 at the same interval end.
  Over 737 hourly grids the maximum absolute difference was 0.00191 mm.
  For 30 complete 06–06 UTC days, the mean absolute difference was
  0.000825 mm and the maximum was 0.00582 mm. Two of 7,980 cell-days
  changed dry-day classification at 1 mm. Keep this alternative separate
  for sensitivity analysis.
- The cloud store lacks MN2T and MX2T. Use the original forecast variables
  for extrema. Hourly snapshots can miss the coldest or warmest moment.

The first January GRIB minimum illustrates why interval metadata matter.
The forecast began at 18 UTC on 31 December 2006. Steps 5–6 end at midnight
on 1 January. ecCodes 2.50.2 reported a generic step type of `max` for
both extrema in this GRIB1 sample. Identify the minimum with parameter
202 and check the values against NCAR before aggregation.
