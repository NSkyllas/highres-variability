# Synthesis A protocol · Predictions before testing

Written after reading the CHELSA papers, model page and code, and before calculating any test below. Some related results were already known and are marked **known**. They cannot count as new confirmation.

## What the method implies

CHELSA V2.1 computes, for each day,

- temperature = interpolated ERA5 temperature + daily lapse rate × (CHELSA height − ERA5 height), with one lapse rate for the daily minimum, mean and maximum
- rain = ERA5 rain × daily wind and terrain factor × monthly gauge factor

## Fingerprints · does our archive behave this way?

We compare CHELSA with bilinear ERA5 at the 115 stations. CHELSA uses spline interpolation and its own input path, so agreement should be close but not exact.

| # | Prediction | Counts as confirmed when |
|---|---|---|
| F1 | The correction (CHELSA − ERA5) is the same for minimum, mean and maximum | At Swiss sites with a mean correction above 1 °C, median daily correlation with the mean-temperature correction is at least 0.8 for both extremes, and median absolute difference in mean correction is at most 0.3 °C |
| F2 | The correction follows the height difference | Swiss mean correction against ERA5-minus-station height has R² of at least 0.9 and a slope of 4–8 °C per km. Median absolute Dutch correction is at most 0.3 °C |
| F3 | The implied lapse rate varies by day and is weaker in winter | December–February slope is below the April–September slope |
| F4 | CHELSA keeps the ERA5 rain days (partly **known**, Session 13) | Wet days (≥1 mm) agree on at least 90% of days, and at most 5% of ERA5 days below 0.1 mm become wet |
| F5 | The rain factor is nearly constant within a month on flat land, and varies by day in mountains | Median within-month variation of the ratio on wet days is at most 10% in the Netherlands and larger in Switzerland |

An explanation that depends on a failed fingerprint is not used.

## Focused tests

**T1 · Valley cold air.** An inversion night is one where observed minimum temperature rises with height across Swiss stations. For each station, the slope leaves out its own 50 km block. In October–March, compared with other nights:
- stations below the ERA5 surface by at least 300 m should become warmer in CHELSA relative to observations
- stations above it by at least 300 m should become colder
- the contrast should be weaker for maximum temperature

**T2 · Extra year-to-year variability** (excess SD **known**, Sessions 9 and 12). The excess should grow with the height difference and disappear when each station's correction is held at its calendar-month mean. If changing lapse rates add real information, the yearly correction should correlate with the yearly difference between stations and ERA5.

**T3 · Origin of dry-spell and heavy-rain errors.** Compare stations, ERA5, ERA5 scaled to CHELSA's monthly totals, and CHELSA. Most of the shortfall in long dry spells should already be in ERA5. Monthly scaling should add wet days where the factor exceeds one. The daily terrain factor should matter in Switzerland and hardly in the Netherlands.

Intervals use 1,000 draws of three-year blocks and 50 km blocks, as before. Years need complete records in the stations, CHELSA and ERA5, with at least 20 per station. Repeat T1 and T2 without 1991, 2002 and 2007.

## Labels for the session discussion

- **Confirmed by our data**: the method predicts it and a fingerprint or test supports it.
- **Consistent, untested**: the method predicts it, but we have not tested the link.
- **Contradicted**: a test points the other way.
- **Not explained by the method**: the cause lies elsewhere, for example in ERA5 or in station sampling.

## Changes after testing began

- **2016.** The fingerprints exposed a fault in the published temperatures from 3 September to 22 December 2016. We kept the planned runs with all years and added a second run without 2016. The second run is post hoc.
- **T1 intervals.** Inversion nights are too rare for yearly averages at each station. We pool nights over years and resample three-year blocks and 50 km blocks. We also added a looser group, nights when temperature falls by less than 2 °C per km, as an exploratory check.
- **T3.** We did not separate stations where the gauge factor exceeds one, so that prediction remains untested.
