# Does the frost bias appear before downscaling?

**Most of the shortfall in annual frost counts was already present in ERA5 during 2017–2019.** The estimated difference between ERA5 and CHELSA depends on how hourly forecast intervals are assigned to a day. Across the three years, switching the ERA5 day boundary changed the comparison more than switching between nearest and bilinear sampling at midnight.

## Which hours line up?

The [CHELSA catalogue](https://www.chelsa-climate.org/datasets/chelsa_daily) describes 06–06 UTC temperature extrema. The public NCAR processing path groups two 12-hour forecasts. We tested this definition alongside other daily windows using the [archived ERA5 fields](era5.md).

The smallest mean absolute difference from CHELSA occurred for the hourly intervals **ending at 00 through 23 UTC** on the indicated date. Their first interval starts at 23 UTC on the preceding date. That distinction between interval start and timestamp accounts for the −1 label in the tables. The same offset minimized disagreement for all three forecast fields under both spatial matching methods.

| ERA5 interval start | Minimum air temperature | Maximum air temperature | Precipitation |
| --- | ---: | ---: | ---: |
| 23 UTC on previous day | 0.057 °C | 0.059 °C | 0.383 mm/day |
| 00 UTC | 0.132 °C | 0.074 °C | 0.430 mm/day |
| 06 UTC | 0.914 °C | 0.158 °C | 1.044 mm/day |

These are mean absolute ERA5–CHELSA differences at station coordinates using bilinear ERA5 sampling. The [scan](../results/era5/timing.csv) uses the same interior days for every offset. It measures agreement with CHELSA. It does not show which interval best represents observed weather. The −1 result was selected on these years. The held-out check below tests this alignment. Production metadata are still needed before changing any date labels.

## Differences from KNMI

For the common UTC calendar day, calculate annual quantities with complete records only. Give each station equal weight after averaging its available years. There were 94 temperature station-years at 32 sites and 90 precipitation station-years at 31 sites. This developmental comparison uses a different period and coverage rule from the [30-year report](results.md).

| Metric | ERA5 − KNMI | CHELSA − ERA5 | CHELSA − KNMI |
| --- | ---: | ---: | ---: |
| Daily mean temperature | +0.15 °C | −0.01 °C | +0.14 °C |
| Daily minimum | +1.46 °C | +0.05 °C | +1.52 °C |
| Daily maximum | −0.88 °C | +0.01 °C | −0.86 °C |
| Frost days per year | −15.90 | −0.19 | −16.09 |
| Annual precipitation | +84.19 mm | −10.70 mm | +73.49 mm |
| Wettest day | −7.18 mm | +0.34 mm | −6.85 mm |
| Longest annual dry spell | −7.23 days | +3.16 days | −4.07 days |

Rounding can affect the final decimal. For frost, the ERA5 bias was −16.29 days for the best-matching −1 start and −13.73 for 06 UTC. The CHELSA bias stays fixed. Under nearest sampling the midnight ERA5 bias was −16.19 days. Small differences in the spatial average can hide larger opposing local changes.

For dry spells the mean absolute error fell from 8.01 to 5.83 days, with an improvement at 23 of 31 stations under midnight bilinear matching. This suggests an improvement in the derived quantity during this period. Bias correction, day boundaries and spatial interpolation all contribute to this contrast. It cannot be assigned solely to downscaling.

[Station-year differences](../results/era5/matched.csv) · [Regional summaries](../results/era5/comparison.csv) · [Timing by year](../results/era5/timing_by_year.csv)

To reproduce the three-year comparison after the baseline and ERA5 retrieval, run both analysis modules with the development years.

```bash
python -m src.highres_variability.attribution --years 2017 2018 2019
python -m src.highres_variability.timing --years 2017 2018 2019
```

## Does the timing result persist in earlier years?

We selected the −1 offset using 2017–2019 and then tested it in 1990–1995.
It gave the smallest ERA5–CHELSA minimum temperature difference in **each
of the six earlier years** for both nearest and bilinear sampling.
[Year-by-year diagnostics](../results/era5/holdout/timing_by_year.csv)
show mean absolute differences averaged across years of 0.065 °C at −1,
0.139 °C at midnight and 0.911 °C at 06 UTC with bilinear interpolation.
This supports a consistent time alignment across periods. It does not
identify the production code or imply that a station’s day should be shifted.

At −1, the [earlier comparison](../results/era5/holdout/comparison.csv)
includes 146 complete station-years across 29 stations. ERA5 averaged
12.26 fewer frost days per year than KNMI and CHELSA averaged 11.89 fewer.
At midnight the ERA5 shortfall was 11.68 days. The sign of the small
difference between products changes with the window. The much larger
shortfall relative to station observations persists.

To reproduce these tables, run both commands above with
`--minimum-only --years {1990..1995} --output results/era5/holdout`
in place of the development years. The large station-year file can be
regenerated locally.

## Does the timing problem already appear in ERA5?

The first 14 consecutive complete years available during the overnight run
were 1990–2003. We used that interval for a separate, balanced comparison.
Fourteen stations had a recorded frost in every January–June period in
all three sources across both sampling methods and all three day windows.

![Frost occurrence and dates in the balanced station panel](../results/era5/panel-1990-2003/frost.png)

With bilinear ERA5 sampling and a midnight boundary, both products had
a median within-station correlation of 0.97 with KNMI for the January–June
frost count. For the last frost date, the median dropped to 0.48 for ERA5
and 0.50 for CHELSA. Median signed errors were −10.8 and −10.5 days,
respectively. The two products often missed the date in the same direction.
The measurement problem is therefore already visible at the ERA5 scale.

The [station table](../results/era5/panel-1990-2003/frost_stations.csv)
is deliberately restricted. Requiring all 14 dates excludes stations
where frost was absent in one record and favours locations with regular
frost. This is a sensitivity check on identical years, separate from the
20-year minimum for the main station analysis. Avoid interpreting the
difference between these correlations and the 30-year estimate as change
over time. Both the stations and years differ.

```bash
python -m src.highres_variability.frost_sources --complete-panel 1990 2003
python -m src.highres_variability.frost_figure
```

## Twenty matched springs

The January–June temperature record is complete for 1990–2006 and 2017–2019.
These are **20 nonconsecutive years**. Twelve stations had valid frost dates
in all three sources in all 20 years for both spatial methods and every
day boundary. This comparison uses the original minimum of 20 paired dates.


![Frost counts and dates at 12 sites](../results/era5/minimum/frost.png)

With bilinear interpolation and the midnight boundary, ERA5 and CHELSA
identified **the same final frost date in 229 of 240 station-years**.
They matched KNMI exactly in 68 and 70 station-years, respectively.
The [annual dates](../results/era5/minimum/frost_years.csv) are expressed as
days relative to 1 March. Exact-date agreement is sensitive to the definition
of a day. The comparison below also measures the magnitude of the error.

| Median across the 12 stations | ERA5 | CHELSA |
| --- | ---: | ---: |
| Correlation of January–June frost counts with KNMI | 0.96 | 0.96 |
| Correlation of final frost dates with KNMI | 0.23 | 0.23 |
| Final frost date bias | −13.8 days | −13.7 days |
| Final frost date RMSE | 21.5 days | 21.4 days |
| Interannual SD of final frost date | 11.8 days | 11.8 days |

The median KNMI SD was 13.5 days. The two gridded products can reproduce
a similar amount of variation while placing early and late frosts in
different years from the station record. At De Bilt the correlation with
KNMI increased from 0.68 to 0.82 after downscaling. At Schiphol it stayed
at 0.14. A single national score obscures this contrast.

Changing the ERA5 day or using the nearest grid point left the median
correlation for the date between 0.22 and 0.25. See the [station breakdown](../results/era5/minimum/frost_stations.csv).
The difference between the 14- and 20-year panels cannot be interpreted as
a trend. They have different stations and years. No inference is made
about conditions in the missing decade.

```bash
python -m src.highres_variability.frost_sources --years {1990..2006} {2017..2019}
python -m src.highres_variability.frost_figure
```

## Annual frost counts across 20 years

Across 35 stations and 586 complete station-years, ERA5 and CHELSA both
missed about 13 frost days per year relative to KNMI. These are averages
of station means, with equal weight per station. The [annual records](../results/era5/minimum/matched.csv)
cover 1990–2006 and 2017–2019. Unlike the balanced spring panel above,
stations can contribute fewer than 20 complete years.

| Start of ERA5 day | ERA5 − KNMI (days/year) | CHELSA − ERA5 (days/year) | CHELSA − KNMI (days/year) | ERA5–CHELSA daily minimum MAE (°C) |
| --- | ---: | ---: | ---: | ---: |
| Previous day at 23 UTC | −13.15 | +0.34 | −12.81 | 0.061 |
| Midnight UTC | −12.63 | −0.18 | −12.81 | 0.133 |
| 06 UTC | −11.06 | −1.75 | −12.81 | 0.897 |

The previous-day 23 UTC start gave the closest match to CHELSA in
[every year](../results/era5/minimum/timing_by_year.csv) for both spatial
methods. The table uses bilinear sampling. The [timing scan](../results/era5/minimum/timing.csv)
uses interior days and the [annual comparison](../results/era5/minimum/comparison.csv)
uses complete calendar years.

The conclusion depends on the question. A large frost deficit is already
visible in ERA5 under every window. Whether CHELSA reduces the error
depends on the window. At midnight, annual count MAE fell at 10 of 35
stations, compared with 25 at the previous-day 23 UTC start. These data
cannot isolate the effect of the downscaling algorithm. The exact production
inputs and station-to-grid differences remain sources of uncertainty.

To reproduce the extended comparison in Bash, use the baseline station
and CHELSA data and run these commands from the repository root.

```bash
python -m src.highres_variability.era5 --minimum-only --years {1990..2006} {2017..2019}
python -m src.highres_variability.attribution --minimum-only --years {1990..2006} {2017..2019} --output results/era5/minimum
python -m src.highres_variability.timing --minimum-only --years {1990..2006} {2017..2019} --output results/era5/minimum
```
