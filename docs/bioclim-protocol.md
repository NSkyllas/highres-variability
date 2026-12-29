# Bioclim supplement protocol · Rules and predictions before calculating

Written on 29 December 2026, before any bioclimatic variable was calculated. Results from earlier sessions that bear on a prediction are marked **known** and cannot count as new confirmation. The supplement sits outside the [core set](core-set.md) and outside the session numbering, like Synthesis A.

## Questions

1. **How well do products reproduce the 19 bioclimatic variables at stations?** These are the variables most ecologists take from CHELSA and WorldClim.
2. **What do 30-year bioclimatic averages hide?** The same variables calculated for each year show how much a single year departs from the average, and whether that is larger than the differences between places.

## Definitions

The 19 variables follow [O'Donnell and Ignizio (2012)](https://doi.org/10.3133/ds691), as WorldClim uses them. All are calculated from 12 monthly values of mean daily minimum and maximum temperature and of total precipitation.

- Monthly mean temperature is the average of monthly minimum and maximum. All products and all four regions then use the same inputs, including French stations and the monthly products, which have no daily mean. A run with `tas` where it exists is a sensitivity check.
- A quarter is three consecutive months, wrapping from December to January within the same 12 months.
- BIO4 is the sample SD of the 12 monthly means in °C, without the factor of 100 some products apply. BIO15 is 100 × sample SD ÷ mean of the 12 monthly totals, without adding 1.
- **Averages** use the 1990–2019 monthly means. **Yearly values** use the 12 months of each calendar year. For nonlinear variables, such as BIO4, BIO5 and the quarter-selected ones, the average of the yearly values differs from the value of the averages. Both are kept and never mixed.

| Group | Variables |
|---|---|
| Temperature level | BIO1 annual mean, BIO5 warmest month maximum, BIO6 coldest month minimum, BIO10 warmest quarter, BIO11 coldest quarter |
| Temperature range | BIO2 mean diurnal range, BIO3 isothermality, BIO4 seasonality, BIO7 annual range |
| Precipitation amount | BIO12 annual, BIO13 wettest month, BIO14 driest month, BIO16 wettest quarter, BIO17 driest quarter |
| Precipitation seasonality | BIO15 |
| Selected by another variable | BIO8 temperature of wettest quarter, BIO9 of driest quarter, BIO18 precipitation of warmest quarter, BIO19 of coldest quarter |

## Data

- **Stations, the reference.** Dutch, Swiss, German and French stations as in Sessions 16 and 17 ([datasets](datasets.md)). A month needs a complete daily record. A year needs 12 complete months. A station needs at least 20 complete years.
- **Products.** CHELSA daily and ERA5, both aggregated to months, and the two monthly products TerraClimate v1.1 and WorldClim historical weather, all at the station cells used before. ERA5 separates what CHELSA inherits from what it adds.
- **Side check, not scored.** The official CHELSA V2.1 (1981–2010) and WorldClim 2.1 (1970–2000) bioclimatic layers against our CHELSA averages for 1990–2019. Their periods differ, so the comparison is descriptive. Check their scaling of BIO4 and BIO15 before comparing.
- Swiss temperature without 2016 ([why](without-2016.md)). Repeat without 1991, 2002 and 2007 as a check.

## Scoring

The rules of the [core set](core-set.md) and of [Session 17](parameters.md).

- **Error in the average.** Product minus station, in physical units, and as a fraction of the station's SD across years for that variable: small up to 0.5, moderate up to 1, large above.
- **Year to year.** Correlation of yearly values with the station, good from 0.7, and the ratio of SD across years, product to station.
- **Between places.** Spearman rank correlation of the station averages within each region, product against stations.
- **Quarter-selected variables are reported, not scored.** For BIO8, 9, 18 and 19, give how often the selected quarter differs between product and station in the same year, and how often it changes between years at the station.
- **Averages against years.** For each region and variable, the median SD across years at stations divided by the SD of the station averages across the region. Above 1, a single year departs from the average by more than places differ from each other.
- Intervals: 95%, 2,000 resamples of three-year blocks and 50 km station blocks.

## Predictions

| # | Prediction | Counts as confirmed when |
|---|---|---|
| B1 | Temperature level is reproduced well in flat regions (partly **known** from Sessions 1 and 16 for BIO1) | Errors in the average of BIO1, 5, 6, 10 and 11 are small for CHELSA at the median Dutch and German station |
| B2 | Temperature range is the weakest temperature group in Switzerland, because CHELSA corrects minimum and maximum with one lapse rate and misses valley cold air (Synthesis A) | The median error label of BIO2 and BIO7 is larger than that of BIO1, 10 and 11 in Switzerland |
| B3 | Monthly precipitation amounts fare better than daily rain measures, because CHELSA is scaled to monthly gauges (partly **known**, Session 17) | Errors in BIO12–14, 16 and 17, as a fraction of SD, are smaller at the median station than those of the wettest day and the longest dry spell in each region |
| B4 | In the Netherlands, weak rainfall seasonality makes the quarter selection unstable | The selected quarter of BIO8 or BIO9 differs between CHELSA and the station in at least 20% of Dutch station-years |
| B5 | Products that share inputs agree more with each other than with stations: TerraClimate builds on ERA5 changes and CHELSA averages | For BIO1 and BIO12 averages, the median absolute difference between CHELSA and TerraClimate is smaller than either one's error against stations |
| B6 | In flat regions, a single year departs from the average more than places differ | The ratio of averages against years is above 1 for BIO1 and BIO12 in the Netherlands, and below 1 for BIO1 in Switzerland |
| B7 | CHELSA overstates Swiss year-to-year temperature variation (**known** from Sessions 9 and 12, before the 2016 fault was found) | Without 2016, the SD ratio of BIO1 and BIO10 to stations is above 1 at the median Swiss station |

A failed prediction is shown as prominently as a confirmed one.

## Outputs

- A table of all 19 variables by region and product, with errors, labels and intervals.
- CHELSA maps of the averages and of the SD across years for the Netherlands and Switzerland.
- A short report and guide as A4 PDFs, checked by the independent reader.

## Changes after calculating began

None yet. Any change is listed here with its reason and marked post hoc.
