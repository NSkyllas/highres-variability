# Session 17 protocol · Written before scoring

Committed before any new score was calculated. Many related results were already known from Sessions 1–16, including average errors of all daily products in the four regions. Tests based on known numbers are marked. Changes after scoring are listed at the end.

## Question

For each measure and region, which product can be trusted for which use, how certain is that, and where does the error come from?

## Data

- **Stations.** The Netherlands, Switzerland, central-eastern Germany and Mediterranean France, as in [Session 16](session-16-protocol.md), 1990–2019 without 2016. A year must be complete at the station and in all five daily products, with at least 20 years per station. France keeps only results that need no daily mean.
- **Daily products.** CHELSA, ERA5, ERA5-Land, AgERA5 and E-OBS.
- **Monthly products.** WorldClim historical weather and TerraClimate v1.1. They are scored only on monthly and yearly averages, totals and SD, and in the monthly test below.
- No new maps and no corrected product. Constructed series serve only to locate errors.

## Families of products

| Family | Members | Shared source |
|---|---|---|
| ERA5 | ERA5, ERA5-Land, AgERA5, CHELSA, TerraClimate v1.1 | ERA5 weather. CHELSA adds monthly gauges. TerraClimate uses ERA5 changes over CHELSA averages |
| Stations | E-OBS | European stations, probably many of ours |
| CRU | WorldClim historical | Monthly station grids of CRU TS, adjusted with WorldClim averages |

E-OBS is reported but never recommended, because we cannot test it independently.

## Measures

Seventeen, covering all four distribution types: average temperature (midpoint of minimum and maximum), annual rain, temperature SD, rainfall SD, daily temperature change, wet days, days of at least 20 mm, frost days, days of at least 25 °C, wettest day, longest dry spell, dry spells of at least 14 days, dry persistence, longest frost spell, frost after warming, hot, dry days, and the 14-day window. Definitions follow Sessions 13–16.

## Uses and labels

Each measure is judged for four uses. Errors are mean absolute errors over stations, with 2,000 resamples of 50 km blocks. Three-year blocks of years are resampled where stated.

| Use | Question | Simple alternatives |
|---|---|---|
| **Amount** | Is the value at a place right? | The average of stations in other blocks of the region |
| **Pattern** | Which places have more, after removing the regional mean error? | No difference between places, and a prediction from observed average temperature and rain at other blocks |
| **Years** | Which years had more, as departures from each station's own average? | No difference between years |
| **Similar places** | Do places with similar averages differ? | Session 15 rules, as scored in Session 16 |

Skill is one minus the product's error divided by the alternative's error.

| Label | Amount | Pattern | Years | Similar places |
|---|---|---|---|---|
| **Use** | Skill interval above 0, and regional error within 10% (0.5 °C for temperature) | Skill interval above 0 against both alternatives | Skill interval above 0, and mean correlation at least 0.7 | Real and recovered |
| **Use with care** | Skill above 0, and regional error within 25% (1 °C) | Skill interval above 0 against no difference | Skill interval above 0 | Real, recovery uncertain |
| **Don't use** | Otherwise | Otherwise | Otherwise | Real but missed |
| **Untested** | Fewer than 20 stations or 8 blocks, or measure unavailable | Same | Same. SD measures and dry persistence have no yearly value | Too little data, or no lasting difference shown |

- **Sensitivity.** A *use* label must also reach *use* without 1991, 2002 and 2007, and without stations showing sudden shifts of at least 0.5 °C, when at least 20 stations and 8 blocks remain. Otherwise it becomes *use with care*. For similar places the same downgrade applies, using the Session 16 sensitivity results.
- For average temperature and annual rain, the prediction from averages is the measure itself, so *pattern* is judged against no difference only.
- **Which product?** The one with the lowest error outside E-OBS. Others are called equivalent when the interval of the paired difference in error includes zero.
- Dutch labels remain provisional until the Session 4 grid comparison is finished. *(Finished on 22 December 2026. See the end of this page.)*

## Four sources of uncertainty, side by side

They overlap and are not added up. All are expressed in the unit of the measure, for the regional average.

- **Limited years.** Half the 95% range of the observed average when three-year blocks are resampled.
- **Stations.** Half the 95% range when station blocks are resampled, and the change in the CHELSA error without shifted stations. Also the typical difference between stations at most 25 km and 100 m of height apart, as a guide to what one point can represent.
- **Product choice.** The range among the four ERA5-based daily products.
- **Shared error.** Their average minus the stations.

## Where CHELSA's error comes from

Three steps, scored alike: ERA5, then ERA5 with a fixed height correction and CHELSA's monthly rain totals, then CHELSA.

- The fixed correction is one slope per calendar month, fitted to CHELSA minus ERA5 against ERA5's own surface height over all four regions. It removes day-to-day changes in the lapse rate.
- Monthly rain totals are CHELSA's, with ERA5's days. The step combines the gauge correction with the average wind effect, because the gauge code is not public.
- The final step holds daily changes in lapse rate, daily wind effects and everything unexplained.

## Heat relative to local climate

The local threshold is the 90th percentile of daily maxima in April–September. Compare three rules on the same days: 25 °C for all, the station's local threshold for all, and each series with its own threshold. Report the share of hot station days also hot in the product, and the share expected by chance after shifting product years. Repeat for spells of at least five days.

## Monthly or daily data?

- **Places.** Predict each measure from observed annual averages alone (temperature and rain), and from annual averages with five monthly summaries: minimum of the coldest month, maximum of the warmest month, April–September rain, rain of the wettest month, and SD of monthly temperature departures. Ridge regression with a fixed penalty (0.1 per station on standardised predictors), leaving out the station's block.
- **Years.** Predict yearly departures from annual departures, and from departures of all twelve months in minimum, maximum and rain. Same penalty, leaving out blocks of three years.
- **Practical test.** Feed the yearly model, trained on stations, with monthly values of WorldClim, TerraClimate and CHELSA. Compare with CHELSA's daily result.
- Daily data are called necessary where the monthly model explains less than half of the variation, sufficient monthly above 80%, and useful in between.

## Terrain and seasons

Repeat *amount* and *years* below 500 m, at 500–1,000 m and from 1,000 m (at least five stations), and for the four seasons for temperature, rain, frost days, days above 25 °C, wettest day and longest dry spell. These are descriptive and carry no labels.

## Predictions from the methods

| | Prediction | Why | It holds if |
|---|---|---|---|
| P1 | ERA5-Land rain is ERA5 rain | Its rain is interpolated without correction | Wet-day agreement ≥95% in each region |
| P2 | ERA5-based products hide their shared error. *Partly known: they err in the same direction in 58 of 67 cases* | One source of weather | Stations lie outside the range of the four products in at least 60% of cases (40% if they were independent and unbiased) for most measures in each region |
| P3 | Too few long dry spells are inherited | No step moves rain between days | ERA5's error is at least 80% of CHELSA's in each region |
| P4 | A fixed height correction gives nearly all of CHELSA's gain in average temperature | The lapse rate varies little in effect | At least 80% of the gain in Switzerland and France |
| P5 | Products find local heat better than they count 25 °C days | Their maxima are too low, their weather is right | Detection with own thresholds at least 10 points higher in each region |
| P6 | Monthly data are enough for yearly frost and warm days, not for the wettest day, dry spells or frost after warming | Only the latter depend on single days or order | Explained share above 80% for the first two, below 50% for the others |
| P7 | TerraClimate follows ERA5 from year to year, WorldClim does not | TerraClimate's changes come from ERA5 alone | Correlation of yearly temperature departures with ERA5 above 0.98 for TerraClimate and lower for WorldClim in each region |
| P8 | E-OBS weakens the wettest day less than ERA5-based products do, yet still weakens it | Interpolation smooths, but it uses gauges | Error negative in all regions and smaller than the ERA5 family's |

P8 is partly known from Session 16.

## Sources for the methods

ERA5-Land: [Muñoz-Sabater et al. 2021](https://essd.copernicus.org/articles/13/4349/2021/). AgERA5: [catalogue description](https://cds.climate.copernicus.eu/datasets/sis-agrometeorological-indicators). E-OBS: [data page](https://surfobs.climate.copernicus.eu/dataaccess/access_eobs.php) and [known issues](https://surfobs.climate.copernicus.eu/userguidance/known_issues_eobs.php). TerraClimate: [product page](https://www.climatologylab.org/terraclimate.html). WorldClim: [monthly weather page](https://www.worldclim.org/data/monthlywth.html). CHELSA: our [method guide](chelsa-method.md). The original E-OBS and TerraClimate papers could not be opened, so those rows rest on the providers' pages.

## Changes after scoring

**Two references for the Netherlands, 22 December 2026.** The official KNMI maps arrived after the labels were scored. At the 25 Dutch stations the KNMI rain map is about 53 mm a year wetter than the automatic stations, and wetter at every one of them. The maintainer asked to show both references. The rule below was written after seeing this for annual rain, and before scoring the other measures.

- Repeat *amount*, *pattern* and *years* for the Netherlands with the KNMI map at the station's CHELSA cell in place of the station. Everything else stays the same: stations, years, products, alternatives, resampling and limits.
- Show both labels. Where they differ, the label becomes **uncertain**. It does not take the better of the two.
- The map is not the truth. It is interpolated from stations, which smooths extremes and adds rainy days. Its rain day runs from 08 to 08 UTC, against 00 to 24 for the automatic stations and products. CHELSA's monthly gauge correction may use some of the same gauges.
- *Similar places* is not repeated, because it relies on real contrasts between neighbouring stations, which a map smooths.

**Stations come first, 22 December 2026.** The maintainer decided that stations are the main reference in every country, because all of them have stations. This replaces the *uncertain* label above. Every label stays as judged against stations. The map label is shown beside it for the Netherlands only, as a check.

The Dutch maps get a second use: **what does making a 1 km grid do by itself?** At the same stations and years, compare

- *map minus station*, the change that comes with a gridded product made from observations;
- *CHELSA minus station*, the full CHELSA error.

Their ratio is the share of CHELSA's average error that also appears in an observed grid. It is reported only when both have the same sign and CHELSA's error exceeds the uncertainty from the choice of stations. It is descriptive, since the first differences were already seen. Two limits apply. The temperature maps are made from these same stations, so they stay close to them, and the effect between stations is probably larger. The rain map uses other gauges and another rain day, so its difference mixes gridding with those.

**Amount judged by two questions, 22 December 2026.** Agreed with the maintainer after they saw the results. It replaces the *amount* labels and the 10%, 25%, 0.5 °C and 1 °C limits, which were round numbers without a reason.

1. **How large is the error?** The average station error divided by the normal variation between years, which is the observed SD between years at each station, averaged over the same stations. *Small* is at most 0.5, *moderate* at most 1, *large* above 1. The scale follows the thesis (pp. 84–91). The limits are a judgement and the ratio is always shown, with 2,000 resamples of station blocks.
2. **Is it better than a simple guess?** The guess is the average of the region's stations outside the station's own 50 km block. *Yes* when the interval of the skill lies above zero, *no* when it lies below, *unclear* otherwise.

- **Percentage only.** Temperature SD, rainfall SD and dry persistence have no yearly value. Frost after warming and the 14-day window either happen or not in a year, so their SD is large whatever the error. They get no size label.
- The product shown is still the one with the lowest error outside E-OBS.
- Size labels are repeated without 1991, 2002 and 2007 and without shifted stations. A label that changes is marked.
- *Small error* in the assignment between ERA5 and CHELSA now means at most 0.5 on this scale. Measures without a size label are always assigned.
- *Pattern*, *years* and *similar places* do not change.

**A fairer yearly test of monthly data, 22 December 2026.** Requested by the maintainer after the first results were seen, so it is exploratory. P6 stays judged by the original test. The first yearly model learned 36 monthly values from 29 years, and for long dry spells it did worse than two annual averages. The rule below was written before calculating the new scores.

- **Fewer values.** Yearly departures are predicted from eight numbers: average temperature and total rain in January–February with December of the same calendar year, March–May, June–August and September–November. The penalty, training stations and left-out three-year blocks stay the same. This is the only new monthly model. No other set of seasons or variables is tried.
- **The same help for daily data.** The monthly model learns from stations how strongly to respond. CHELSA's daily result did not get this help. It now gets one slope, fitted to stations in the training years. The result without help is shown beside it.
- **Comparison.** Explained share of the yearly departures, for station seasons, CHELSA seasons and CHELSA daily with help. The gain of daily is CHELSA daily with help minus CHELSA seasons. Its 95% interval comes from 2,000 joint resamples of 50 km station blocks and three-year blocks, without refitting the models.
- **Reading.** *Daily better* when the interval lies above zero, *monthly better* when below, *no clear difference* otherwise. The first 36-value result is always shown beside it.
- **Expected.** The seasonal model beats the 36 values for dry spells and the wettest day. CHELSA daily stays better for the wettest day, rainy days and dry spells. For frost and warm days, eight values do no better than 36, because averaging over seasons hides which month was cold or hot.
