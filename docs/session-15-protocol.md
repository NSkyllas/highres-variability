# Session 15 protocol · Written before scoring

Committed before any Session 15 product score was calculated. Only the number of eligible station pairs was known. Earlier sessions had already examined related contrasts with other pair rules (Sessions 5, 7, 12 and 14), so this fixes the rules but is not a blind test. Later changes are listed at the end.

## Question

When two places have nearly the same average temperature and rainfall, do they still differ in ways that matter, and do climate products show the right difference?

## Data and pairs

- Daily mean, minimum and maximum temperature and precipitation at 26 Dutch and 86 Swiss stations, 1990–2019. Use only years complete in the stations and all five products, with at least 20 per station.
- A pair lies within one country and shares at least 20 years. Over those years the observed mean temperature differs by at most 0.5 °C and mean annual rainfall by at most 5% of the pair mean.
- Every statistic of a pair uses the same shared years at both stations and in every product.

## Twelve measures

| Type | Measure | Definition |
|---|---|---|
| Variability | Temperature SD | SD across years of the annual mean |
| | Rainfall SD | SD across years of the annual total |
| | Daily change | Mean absolute change in daily mean temperature |
| Extremes | Frost days | Minimum below 0 °C |
| | Warm days | Maximum at least 25 °C |
| | Wettest day | Annual maximum |
| Persistence | Longest dry spell | Below 1 mm, within the calendar year |
| | Dry persistence | Spells of at least 14 days divided by spells of at least 7 days, pooled over years, by year of onset |
| | Longest frost spell | Within the calendar year |
| Sequence | Frost after warming | Share of years with frost in the 30 days after 250 degree-days above 5 °C. Years need the cue in every series |
| | Hot, dry days | At least 25 °C within a dry spell of at least 7 days, April–September |
| | 14-day window | Share of years with 14 favourable days in a row, April–September (above 5 °C, no frost, below 1 mm) |

## Tests

1. **Real.** Calculate each pair difference separately in odd and even years. Repeatability is the correlation through the origin, which does not depend on which station comes first. Convert it to full-record length with the Spearman–Brown formula. Also repeat with 200 random halves. A repeatable difference can still come from instruments or exposure rather than climate.
2. **Explained by averages.** Predict each measure from observed mean temperature and rainfall, leaving out the station's whole 50 km block. Use a linear model, with squared temperature added in Switzerland because of its elevation range.
3. **Recovered.** Compare product and observed differences by sign, size and rank. The main test compares squared error with two alternatives, no difference and the prediction from averages. That prediction leaves out the blocks of both stations. It is trained on station records, which makes it a demanding reference.
4. **Right years.** Correlate yearly differences in the product with observed ones, and compare agreement on which station had the higher value with agreement after shifting product years. SD measures use the annual value. Dry persistence uses yearly counts of 14-day spells.

Intervals use 2,000 resamples of stations, weighting a pair by the product of its two station counts. One-sided bootstrap p-values are Holm-adjusted over the 12 measures within each country and product. CHELSA is the primary product.

## Labels

- **Too little data**: fewer than 20 pairs or 8 pairs without a shared station, or full-record repeatability of at least 0.5 that fails the adjusted test.
- **Mostly noise**: full-record repeatability below 0.5.
- **Real**: repeatability of at least 0.5 with adjusted p below 0.05. Then
  - *recovered* when the product has a smaller squared error than both alternatives, each with adjusted p below 0.05,
  - *recovery uncertain* when its error is smaller than both but not convincingly,
  - *missed* when at least one alternative has an equal or smaller error.

## Sensitivity

- Tolerances of 0.25 °C and 3%, and of 1 °C and 10%.
- Matching on March–May or June–August averages instead of annual ones.
- Swiss pairs less than 200 m apart in elevation, and at least 200 m apart.
- Pairs within 50 km, because map users usually compare nearby places.
- Pairs sharing no station, with exact or sampled sign-flip tests.
- Odd and even years separately, and without 1991, 2002 and 2007.
- A straight-line temperature model in Switzerland.
- E-OBS is reported apart from the other products because it probably includes many of these stations.

A separate check estimates how often Session 13 events would be detected by chance, by shifting product years and keeping the calendar day.

## Changes after scoring

- Added pairs within 50 km under the loose tolerance (1 °C, 10%), because the main rule left few nearby pairs.
- Added four exploratory checks, which do not affect any label: simulated false-positive rate, leaving out one station at a time, errors in the product's own averages, and CHELSA against ERA5.
- No measure, tolerance, test or label definition was changed.
- The group of Swiss pairs at least 200 m apart in elevation contains 4 pairs and could not be scored.

## Cross-country extension · Written before scoring

Requested after the main results were known. All main results stay unchanged. No Dutch–Swiss pair had been counted or scored when this was written.

**Question.** When a Dutch and a Swiss place have nearly the same average temperature and rainfall, do they have the same climate, and do products show the difference? This concerns comparison between regions, not between nearby places.

- **Pairs.** One Dutch and one Swiss station, with the same rule (0.5 °C, 5%, at least 20 shared years), measures, tests, intervals, labels and Holm adjustment over 12 measures. Differences are Swiss minus Dutch.
- **Averages.** One linear model with squared temperature, trained on stations of both countries and leaving out the blocks of both stations.
- **Shared country difference.** All pairs compare the same two countries, so a common difference makes odd and even years agree and signs easy to predict. Report the mean difference separately. Then remove the mean of the pairs, separately in the observations and in each product, and repeat the repeatability and rank tests on what remains. A result that disappears then concerns the two countries, not individual places.
- **Independence.** Two countries are one regional contrast. Station resampling describes these stations and cannot show how far the result extends to other countries. Differences between KNMI and MeteoSwiss instruments, siting and daily observation times cannot be separated from climate.
- **Seasons.** Describe the seasonal temperature and rainfall of the pairs, to show how equal annual averages arise.
- **Sensitivity.** The stricter and looser tolerances, matching on spring or summer averages, and omission of 1991, 2002 and 2007.
