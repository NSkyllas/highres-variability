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

These are mean absolute ERA5–CHELSA differences at station coordinates using bilinear ERA5 sampling. The [scan](../results/era5/timing.csv) uses the same interior days for every offset. It measures agreement with CHELSA. It does not show which interval best represents observed weather. The −1 result was selected on these years. Check it on held-out years and seek production metadata before changing any date labels.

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
