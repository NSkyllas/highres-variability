# Where does the bias enter?

Compare the same station and dates at three stages. Let K denote a KNMI
observation, E an ERA5 estimate and C a CHELSA estimate. For a quantity
such as annual frost-day count, compute each quantity separately before
taking differences.

**C − K = (E − K) + (C − E)**

The first term measures the mismatch already present at the ERA5 scale.
The second describes the change from ERA5 to CHELSA. Report the change
in absolute error as well. A correction can offset a pre-existing bias
or overshoot it. This identity applies to signed differences. RMSE,
correlation and variance require separate comparisons.

## Provenance

The [CHELSA v2 repository](https://code.wsl.ch/karger/chelsa_v2/-/tree/adde9c60b6767e159c86d92bff28d98a04672db4)
contains multiple input paths. We follow the NCAR field selection in
[get_ERA5.py](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/get_ERA5.py)
and the forecast aggregation in
[era5_helpers.py](https://code.wsl.ch/karger/chelsa_v2/-/blob/adde9c60b6767e159c86d92bff28d98a04672db4/functions/era5_helpers.py).
CHELSA raster metadata identifies ERA5 as forcing. We have no run manifest
that identifies the input path, archive revision or code commit used for
every published raster. Treat this as a reconstruction of a documented
path. Exact attribution to the downscaling algorithm would require holding
the forcing files, interpolation and all subsequent corrections fixed.

Use [ECMWF ERA5 via NCAR GDEX d633000](https://doi.org/10.5065/BH6N-5N20)
on its 0.25° latitude–longitude grid, covering 50.5–53.75° N and 3–7.5° E.
The archive stores analysis and forecast fields separately.

| CHELSA | NCAR variable | ECMWF table and parameter | Daily operation |
| --- | --- | --- | --- |
| tas | VAR_2T | 128.167 | Mean of 24 hourly analyses, 00–23 UTC |
| tasmin | MN2T | 128.202 | Minimum over 24 hourly forecast minima |
| tasmax | MX2T | 128.201 | Maximum over 24 hourly forecast maxima |
| pr | MTPR | 235.055 | Integrate hourly precipitation rates over 24 hours |

For each forecast day use the 06 and 18 UTC initializations on the stated
date and steps 1–12 of each. This covers 06 UTC through 06 UTC the next day.
Subtract 273.15 from kelvin. Multiply each rate in kg m⁻² s⁻¹ by 3,600 s
and sum to obtain mm water equivalent. The CHELSA helper also divides by
1,000, which yields metres. Keep mm here to match KNMI and decoded CHELSA.

## Retrieval and checks

Run `python -m src.highres_variability.era5` from the repository root with
the environment described in the [README](../README.md). Use
`--years 2017 2018 2019` for the development subset. The downloader reads
small OPeNDAP windows sequentially and caches the request URL and hourly
values outside Git. Rerunning skips completed files. Each year needs 12
analysis files and 72 half-month forecast files. Validate every UTC date,
lead hour, spatial axis and payload length before saving.

## Interpretation

Measure sensitivity to matching a station to its nearest ERA5 grid point
versus bilinear interpolation. Coastal grid points may mix sea and land.
The CHELSA grid cell, ERA5 footprint and station instrument represent
different spatial scales. KNMI daily extremes also use a different
observation window. See the [observation-window check](decisions.md#observation-windows).
For precipitation, the CHELSA product includes GPCC bias correction. The
ERA5-to-CHELSA change therefore includes more than spatial downscaling.
Station information may enter upstream products, so agreement does not
establish independent predictive skill.

## Matched analysis

After the baseline and coast scripts, run
`python -m src.highres_variability.attribution`. This reads only complete
ERA5 years for each field. The output lists the exact years by metric.
Within each year and variable, require complete coverage by all three
products at a land station. Daily rows summarize errors over that year.
For annual indices such as frost counts, calculate one index per product
before differencing. Match each station to the containing CHELSA cell.
Calculate daily ERA5 gridded fields first, then sample the nearest point
and bilinear interpolation separately. Bilinear interpolation of minima
is not equivalent to taking a minimum after interpolation.

Average signed differences and MAE within each station, then average the
station results with equal weights so that the signed differences add up.
The main two-product validation uses medians and a longer minimum coverage
requirement. Its numbers cannot be substituted into this comparison.
A negative change in MAE indicates lower absolute error after processing.
The sample size, period, station composition and matching method must
accompany any reported contrast.

## Timing sensitivity

An initial January 2017 comparison suggested closer agreement between
CHELSA and midnight-based ERA5 aggregates than with the documented 06 UTC
window. Treat that month as exploratory. The timing check
(`python -m src.highres_variability.timing`) compares all start hours from
21 UTC on the preceding day through 09 UTC on the indicated date, for
each complete forecast field and year. Negative offsets denote the previous
evening. Omit 1 January and 31 December for every candidate window to avoid
wrapping data across a year boundary. Compare each candidate separately
against CHELSA and KNMI, using both spatial matching methods. Average
absolute deviations first over days, then stations, then years. A window
that minimizes disagreement provides evidence about temporal alignment
without establishing which production workflow generated the rasters.

For the paired annual summaries, compute both 06 UTC and midnight versions
of each forecast variable. Midnight uses the last six hourly steps from
the preceding day and the first eighteen of the current day. Retrieve the
previous December boundary even for the first year. Omit the midnight
comparison if that boundary is missing. Mean temperature is already
defined from 00–23 UTC analyses. The timing scan excludes the two end
dates and remains a separate diagnostic.

The [2017–2019 results](era5-results.md) motivated a third annual comparison
using forecast intervals ending at 00–23 UTC. This uses seven hours from
the preceding day. The offset is exploratory. The 00 and 06 UTC definitions
remain available alongside it.

## Last frost in the first half of the year

Run `python -m src.highres_variability.frost_sources` after at least 20
complete years of forecast minima have been cached. Use the same
January–June definition as the [KNMI comparison](results.md#does-getting-the-count-right-imply-getting-the-date-right).
Calculate dates as days from 1 March. For each ERA5 time window and
spatial matching method, retain years with a frost in all three series
for correlations of dates and counts. Count years with observed but
unrepresented frost separately. The table contains one row per station,
window and method with at least 20 paired dates. Differences in sample
composition can influence comparisons between methods.

## Verify coverage before interpreting a period

Run the cache audit before analysis. It fails on a missing file, unexpected
source URL, wrong shape or data type, or nonfinite value. It also checks
the preceding December forecast needed to construct 1 January. That extra
file is excluded from annual hour counts. Ranges are in kelvin for
temperature and kg m⁻² s⁻¹ for precipitation rate.

```bash
python -m src.highres_variability.era5_audit --years {2017..2019} --output results/era5
python -m src.highres_variability.era5_audit --minimum-only --years {1990..2006} {2017..2019} --output results/era5/minimum
```

The [development inventory](../results/era5/coverage.csv) contains 26,280
hours per field. The [extended minimum inventory](../results/era5/minimum/coverage.csv)
contains 175,296 hours. These checks verify the local cache against the
requested NCAR files. They cannot establish which files CHELSA used.

## Why NCAR and when to use Copernicus

NCAR hosts ECMWF's ERA5 data. The public CHELSA code above identifies an
NCAR processing route, and the archive allows small spatial requests
without an account. Rate limits on the OPeNDAP endpoint can make retrieval
slow. The [Copernicus Climate Data Store](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels?tab=download)
offers the same four parameters through its hourly single-level collection.
The [CDS API](https://cds.climate.copernicus.eu/how-to-api) requires an
account, a personal token and acceptance of the dataset terms.

| NCAR | CDS request variable |
| --- | --- |
| VAR_2T | `2m_temperature` |
| MN2T | `minimum_2m_temperature_since_previous_post_processing` |
| MX2T | `maximum_2m_temperature_since_previous_post_processing` |
| MTPR | `mean_total_precipitation_rate` |

Before combining sources, compare overlapping hourly fields on the same
grid and UTC validity times. NCAR forecast steps 1–12 follow 06 and 18 UTC
initializations. Match a forecast step to its end time in CDS, including
the following calendar day as needed. Check units, grid orientation,
missing hours and numerical differences before daily aggregation. Record
the source for each file. Switching archives is a delivery check and does
not add an independent climate product to the uncertainty analysis.

See the [Session 2 Copernicus benchmark](copernicus.md) for the complete hourly request and measured timings.

The [user service](era5-service.md) resumes NCAR minimum and maximum temperature retrieval across logouts and reboots.
