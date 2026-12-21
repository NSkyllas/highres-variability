# Session 2 · ERA5 forecast extremes via DestinE

Use [Earth Data Hub ERA5 single-level atmosphere](https://earthdatahub.destine.eu/collections/era5/datasets/era5-single-levels-atmosphere)
for the full 1990–2019 series of forecast minimum and maximum 2 m
temperature. The source is a repackaged version of ERA5. Keep the existing
[NCAR comparison](era5-results.md) as a separate precision reference.
A change of archive must never introduce a break within the time series.

## Retrieve and check

Use the project environment and configure access to
`data.earthdatahub.destine.eu` through the user's private netrc file.
The client uses requests' default credential handling. The repository
contains no keys. Run from the repository root in Bash.

```bash
python -m src.highres_variability.earthhub
python -m src.highres_variability.precision
(
    export HIGHRES_ERA5_WINDOWS="${HIGHRES_DATA:-$HOME/data/highres}/edh/windows"
    out=results/era5/earthhub
    python -m src.highres_variability.attribution --output "$out"
    python -m src.highres_variability.timing --output "$out"
    python -m src.highres_variability.frost_sources --output "$out"
)
```

The analysis commands above see only the two forecast temperature fields.
With the environment variable unset, the original NCAR commands reproduce
the earlier work. The precision check reads both caches directly. Its
sample can grow if additional NCAR years are available.

Each Zarr v3 chunk holds 1,080 hours over 60 × 60 cells. A single spatial
chunk covers the Dutch window. Verify the parameter IDs, units, grid,
hour index and array layout against the archive metadata. Extract the
14 × 19 grid spanning 50.5–53.75° N and 3–7.5° E. Cache native hourly
chunks under `edh` and export half-month windows under `edh/windows`.
The first forecast hour ends at 07 UTC for a 06 UTC initialization.
Include the second half of December 1989 so all three day boundaries
are available on 1 January 1990. Every exported file is read back and
compared with its input before analysis.

## Precision checks

Temperatures near freezing occur in increments of 0.25 K in this store.
For the [overlap audit](../results/era5/earthhub/precision.csv) compare
matching valid hours on all 266 ERA5 grid cells, including sea cells.
Aggregate to midnight UTC days before counting frost. Compute the last
January–June frost date separately in both products. Report cases with
a frost in only one archive separately. These comparisons describe
archive precision, not agreement with station observations.

## Benchmark and decision

The February 2017 trial retrieved both variables in 1.42 seconds after
coordinate checks. The full run then took 209.4 seconds, including the
first 102.3 seconds for minima. It reused the four test chunks and
transferred another 942 MB. The 490 native chunks yielded 1,442 verified
half-month windows including boundary inputs. Each field covers 262,968
hours in the 30 calendar years. The two outstanding CDS benchmarks were
cancelled after nearly three hours in the queue. The highres NCAR service
was stopped and disabled. Its cache remains available.

Across 22 complete years of minima and three of maxima common to NCAR,
the mean absolute hourly difference was about 0.0625 °C for each field
and the largest was 0.125 °C. Of 2,137,310 cell-days, 1,378 changed frost
classification, all toward fewer frost days in Earth Data Hub. This
averaged 0.24 fewer days per grid cell per year. Among 5,149 cell-years
with frost in both first halves, 86 last-frost dates differed. The
largest shift was 58 days. Six additional cases had frost in one archive
only. Use the same archive throughout each time series and report this
sensitivity when interpreting individual dates.

## Matched 1990–2019 results

With bilinear sampling and a midnight UTC boundary, [annual estimates](../results/era5/earthhub/comparison.csv)
at 35 stations show the following mean signed errors relative to KNMI.
Each station has equal weight after averaging its complete years.

| Quantity | Station-years | ERA5 | CHELSA |
| --- | ---: | ---: | ---: |
| Frost days per year | 902 | −12.92 days | −12.97 days |
| Coldest night | 902 | +2.53 °C | +1.76 °C |
| Hottest day | 903 | −2.58 °C | −2.52 °C |
| Days above 25 °C | 903 | −8.97 days | −8.71 days |

For [January–June periods with frost in all three records](../results/era5/earthhub/frost_stations.csv),
30 sites contributed 829 paired years. Median within-site correlations
with KNMI were 0.95 for frost counts in both products and 0.21 for the
ERA5 last frost date versus 0.24 for CHELSA. Median last-frost biases
were −17.6 and −15.8 days respectively. These station samples differ
from both the two-product validation and the earlier balanced panel.

The [annual timing scan](../results/era5/earthhub/timing_by_year.csv)
favoured a previous-day 23 UTC start for both extremes in 29 years
with bilinear sampling. **2007 was the exception.** The 06 UTC start
reduced the mean absolute minimum-temperature difference from 0.852
to 0.268 °C and the maximum-temperature difference from 0.628 to
0.549 °C. Repeating the 2007 minimum scan with NCAR also favoured
06 UTC (0.255 °C). The exception warrants investigation before assuming
a single production convention. No years were relabelled.

## Swiss extension · Session 8

Use the same private netrc entry and run `python -m src.highres_variability.swiss_edh` after the Session 7 CDS benchmark. The Swiss slice of the same archive tile is 12 × 23 cells. The module checks coordinates, field layout and valid times, then reads 45-day chunks with four workers. It caches the Swiss subset separately from the Dutch subset. For each calendar day it aggregates the 24 forecast intervals ending at 01 through 24 UTC, then interpolates the daily minimum or maximum to the relevant CHELSA cell centre.

The initial uncached 2007 transfer took 3.2 seconds for both variables. Comparing every 2007 hour and all 276 cells per field against CDS gave mean absolute differences of 0.0623–0.0624 °C. Both maxima were 0.12525 °C. A first 0.1 °C check rejected this difference. The revised check allows 0.126 °C for half the observed quarter-degree spacing plus packing precision, and requires absolute signed mean differences below 0.002 °C. These are engineering checks informed by this comparison, not independent validation criteria.

Over 364 complete days (31 December needs the next midnight), Earth Data Hub gave 129 fewer subzero minima and 42 more maxima above 25 °C in 100,464 native cell-days. A small archive difference can change a threshold classification. See [hourly comparison](../results/session-8/edh-overlap.csv) and [threshold counts](../results/session-8/edh-thresholds.csv).
