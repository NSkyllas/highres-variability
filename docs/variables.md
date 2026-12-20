# Reading the Netherlands rasters

**Temperature quality warning.** The [Session 2 audit](session-2.md) identified suspect CHELSA grids in 2007 and minimum–maximum inversions in 1991 and 2002. The original maps remain unchanged. Check the flagged dates before using cold extremes.

[Baseline directory](../results/1990-2019) · [Grid summaries](../results/1990-2019/summary.csv) · [Station comparison](results.md)

Each GeoTIFF contains a single float32 band in geographic WGS84 (EPSG:4326).
The native 30 arc-second grid is approximately 0.93 km north–south and
0.57 km east–west at 52° N. Treat the files as angular cells. Use cell
area weights or an equal-area projection before calculating areal
summaries. The mask selects grid-cell centres inside the European
Netherlands excluding mapped lakes. NoData is NaN. Pixel boundaries
and station footprints differ, especially along the coast.

## Annual fields

Each name below is a file stem. For example, [dry.tif](../results/1990-2019/dry.tif)
contains the 30-year mean of the longest dry spell in each calendar year.
Each year receives equal weight.

| Stem | Quantity calculated for each year | Unit |
| --- | --- | --- |
| `temp` | Average of daily mean air temperatures | °C |
| `hot` | Highest daily maximum temperature | °C |
| `cold` | Lowest daily minimum temperature | °C |
| `frost` | Days with minimum below 0 °C | days |
| `summer` | Days with maximum above 25 °C | days |
| `rain` | Total precipitation, including snow water equivalent | mm |
| `rx1` | Largest daily precipitation total | mm |
| `rx5` | Largest sum over five consecutive days within the year | mm |
| `dry` | Longest uninterrupted run with daily precipitation below 1 mm | days |

For `temp`, `rain`, `frost` and `dry`, suffixes identify additional outputs.

| Suffix | Definition |
| --- | --- |
| `_sd` | Sample SD of annual values, in the same units |
| `_trend` | Linear least-squares slope against year, multiplied by ten, in units per decade |
| `_residual_sd` | Residual standard deviation after removing intercept and slope, with 28 degrees of freedom |
| `_cv` | Precipitation only. 100 × sample SD divided by mean total, in percent |
| `_residual_cv` | Precipitation only. Same denominator with residual SD in the numerator |

## Seasonal and sensitivity directories

Each of `mam`, `jja`, `son`, `djf` and `apr_sep` contains mean temperature,
temperature SD, mean precipitation total and precipitation CV for that
window. December belongs to the following winter, so `djf` uses winters
ending in 1991–2019. The other windows have 30 values. The April–September
window is fixed. It is not a measured growing season.

Under [sensitivity](../results/1990-2019/sensitivity), `dry_5`, `dry_10`
and `dry_20` use strict thresholds of 0.5, 1 and 2 mm per day, respectively.
The `gdd5` field sums positive daily mean temperature departures above
5 °C in degree-days. The suffix `_sd` again denotes the SD across years.

## Checking the inputs

Run `python -m src.highres_variability.audit` after processing to read every
GeoTIFF and every cached day. The [inventory](../results/1990-2019/inventory.csv)
records date coverage, missing land values, encoded ranges, successful
response bytes and a SHA-256 digest of ordered URL and ETag pairs for each
variable-year. ETags identify archived objects and can change on reissue.
Raw temperature values are tenths of kelvin and precipitation values are
tenths of a millimetre. The missing-value code is 65535.
