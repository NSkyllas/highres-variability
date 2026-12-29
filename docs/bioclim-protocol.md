# Bioclim supplement protocol · Rules and predictions before calculating

Written on 29 December 2026, before any bioclimatic variable was calculated. Results from earlier sessions that bear on a prediction are marked **known** and cannot count as new confirmation. The supplement sits outside the [core set](core-set.md) and outside the session numbering, like Synthesis A.

## Questions

1. **How well do products reproduce the 19 bioclimatic variables at stations?** These are the variables most ecologists take from CHELSA and WorldClim.
2. **What do 30-year bioclimatic averages hide?** The same variables calculated for each year show how much a single year departs from the average, and whether that is larger than the differences between places.

## Definitions

The 19 variables follow CHELSA V2.1, so that our values match what users download. The definitions were checked on 29 December 2026 against four sources, which differ in places (table below). Where CHELSA's own sources disagree, the CHELSA bioclim code decides.

- **Temperature input.** BIO2, 3, 5, 6 and 7 use monthly mean daily maximum and minimum. The others use monthly mean temperature. CHELSA V2.1 takes that from `tas`. We take the average of monthly minimum and maximum, so that all products and all four regions use the same inputs: French stations and the monthly products have no daily mean. A run with `tas` where it exists, as CHELSA does, is a sensitivity check.
- **BIO4** is the SD of the 12 monthly means in °C, with the population formula (divide by 12) and without a factor of 100.
- **BIO15** is 100 × SD ÷ mean of the 12 monthly totals, with the population SD and without adding 1.
- **Quarters** are three consecutive months centred on each month, wrapping from December to January within the same 12 months. BIO8–11 average the monthly temperatures of the selected quarter. BIO16–19 sum its monthly precipitation, in mm per quarter. Warmest and coldest quarters are chosen by monthly mean temperature, also for BIO18. A tie goes to the first quarter in the year.
- **Averages** use the 1990–2019 monthly means. **Yearly values** use the 12 months of each calendar year, with quarters wrapping within that year as for the averages. For nonlinear variables, such as BIO4, BIO5 and the quarter-selected ones, the average of the yearly values differs from the value of the averages. Both are kept and never mixed.

| Point | [CHELSA V2.1 page](https://www.chelsa-climate.org/datasets/chelsa_bioclim) | CHELSA bioclim code | [Karger et al. (2017)](https://doi.org/10.1038/sdata.2017.122), CHELSA V1 | [O'Donnell and Ignizio (2012)](https://doi.org/10.3133/ds691) |
|---|---|---|---|---|
| Monthly mean temperature | "mean monthly temperatures" | `tas` | Monthly mean of daily mean | Monthly average temperature |
| BIO4 | SD, unit given as °C/100 | Population SD, no factor 100 | Sample SD × 100 | SD, no factor 100 |
| BIO15 | 100 × SD ÷ mean | Population SD × 100 ÷ mean | Sample SD ÷ mean | 100 × SD ÷ (mean + 1) |
| BIO16–19 | "Average monthly precipitation" of the quarter | Sum over the quarter | mm per quarter | Sum over the quarter |
| Warmest quarter for BIO18 | Not stated | By monthly maximum temperature | Not stated | By monthly mean temperature |
| Quarter in a single year | Not stated | Wraps within the 12 months | Not stated | May run into the next year |
| Reference period | 1981–2010 (page metadata) | – | 1979–2013 | 1971–2000 |

The code is `BioClim.py` in the CHELSA CMIP6 repository ([karger/chelsa_cmip6](https://gitlabext.wsl.ch/karger/chelsa_cmip6), commit `ac569bd0` of 16 December 2026). It computes the bioclimatic layers from monthly climatologies. A copy in the ISIMIP3 bioclim repository is the same. The page links no technical specification, and the old specification link returns 404, so the code is the closest record of how the published layers were made. We did not find code dated to the 1981–2010 release itself.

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
- **Side check, not scored.** The official CHELSA V2.1 (1981–2010) and WorldClim 2.1 (1970–2000) bioclimatic layers against our CHELSA averages for 1990–2019. Their periods differ, so the comparison is descriptive. Check the stored scaling of BIO4 against the page's °C/100 and the code's °C, and whether BIO16–19 are sums or monthly averages, before comparing.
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

- **Post hoc, 29 December 2026. Years with known CHELSA faults.** As in [layer 1](core-protocol.md), 2007 is left out everywhere, and 2002 and 2016 in Switzerland. Several variables mix temperature and rain, so the rule applies to all 19 variables, not only to temperature. This replaces the planned Swiss-only exclusion of 2016 and the check without 1991, 2002 and 2007.
- **Choices the protocol left open, made before reading results.** "Median error label" in B2 is the label of the median absolute scaled error at stations, averaged as ranks (small 0, moderate 1, large 2) over the variables of each group. In B3 the daily rain measures are layer 1's median scaled errors of the wettest day and the longest dry spell for CHELSA, and a region holds when even the worst of the five monthly amounts is better than the better of the two. Intervals resample three-year blocks of years and 50 km blocks of stations together.
- **Side check done (30 December 2026), descriptive** ([table](../results/iteration-2/bioclim-side-check.csv), `bioclim_side.py`).
  - **Scaling.** Both official products store BIO4 as 100 × the SD of monthly means in °C. After dividing by 100 it matches ours: 5.34 against 5.38 at the Dutch median, 6.70 against 6.70 in Switzerland. CHELSA stores BIO3 as a fraction (0.31), where ours and WorldClim's are percentages (31–36).
  - **BIO16–19 are sums,** like ours: official CHELSA over ours is 0.98–1.10.
  - **Remaining differences** reflect the different periods and inputs. Official CHELSA rain for 1981–2010 is 3–10% above ours in Switzerland, while WorldClim is 6–15% below ours.
  - **WorldClim** used the 2.5-minute layers (about 4.6 km), because the 30-second set is a 10 GB download.
