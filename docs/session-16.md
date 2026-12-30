# Session 16 · Do the findings hold beyond two countries?

[Six-page report](../reports/highres_report_session16_v1_2026-12-22.pdf) · [Protocol, written before scoring](session-16-protocol.md) · [Method tests](../results/session-16/method-tests.csv) · [Transfer tests](../results/session-16/transfer-tests.csv) · [All tables](../results/session-16/)

**Mostly yes. In central-eastern Germany and Mediterranean France, CHELSA shows the same strengths and weaknesses as before, and its published method predicts 15 of 17 of them. Similar averages again hide lasting differences. What does not carry over is success at recovering those differences, and any rule that predicts extremes from averages.**

All results leave out 2016, because its CHELSA fault also appears in France. No product was corrected.

## 1. Which regions qualified?

| Region | Stations | 90% of land within | Verdict |
|---|---:|---:|---|
| Netherlands, the benchmark | 29 | 29.8 km | – |
| Central-eastern Germany (Saxony, Saxony-Anhalt, Thuringia) | 48 | 28.9 km | **Qualifies**, all twelve measures |
| Mediterranean France (eight departments), four variables | 34 | 41.8 km | **Fails**, the stations are unevenly spread |
| Mediterranean France, minimum, maximum and rain | 171 | 14.8 km | **Qualifies**, eight measures that need no daily mean |

- **Rain gauges.** Neither region reaches the Dutch density (54 and 73 against 92 per 10,000 km²). The dense-gauge analyses of Sessions 3–5 were not repeated.
- **Mountains.** French stations support 44% of the land above 1,000 m (12 stations), close to the 37% in Switzerland. Germany has two stations above 1,000 m.
- **Quality.** Sudden shifts of at least 0.5 °C in daily minimum occur at 30% of French and 31% of German stations, against 33% in Switzerland and 3% in the Netherlands. [Table](../results/session-16/break-summary.csv)
- **Gaps.** Sweden has about 104 suitable stations for the whole country, so it is too sparse. Norway and Spain need a personal registration. Austria resembles Switzerland and its records change substations often. A Mediterranean region with recorded daily means, and any region outside Europe, remain untested.

[Coverage](../results/session-16/coverage.csv) · [Support by elevation](../results/session-16/terrain-support.csv)

## 2. The same errors return

Averages per station and year.

| | Germany: stations | CHELSA | France: stations | CHELSA |
|---|---:|---:|---:|---:|
| Days ≥25 °C | 37 | 24 | 99 | 74 |
| Hot, dry days | 17 | 8 | 74 | 47 |
| Frost days | 94 | 93 | 40 | 38 |
| Dry spells of at least 14 days | 2.7 | 1.6 | 6.0 | 3.8 |
| Wet days | 119 | 150 | 75 | 109 |
| Wettest day (mm) | 40 | 29 | 92 | 66 |

Too few warm days, too few dry spells, too many wet days and weak extremes appear in all four regions. The frost error does not. CHELSA has 11 frost days too few in the Netherlands, 17 too many in Switzerland and is close on average in the new regions. Single stations can still be far off (average error 7 days in Germany and 16 in France).

**The Mediterranean matters most here.** CHELSA misses 27 of 74 hot, dry days a year, and ERA5 misses 31. [All products](../results/session-16/validation.csv)

## 3. What carries over?

| Expectation | Germany | France |
|---|---|---|
| T1 · Products keep their order | Yes (rank correlation 0.67 and 0.70) | Yes (0.69 and 0.77) |
| T2 · The best earlier product is still a safe choice | 11 of 12 measures | 7 of 8 |
| T3 · Similar averages hide lasting differences in frost, warm days and hot, dry days | Yes, all three | Yes, all three |
| T4 · CHELSA recovers warm days and hot, dry days in Germany, and nothing in France | **No**, both uncertain | **No**, it recovers dry spells |
| T5 · Rules from averages work elsewhere | **2 of 12** | **0 of 8** |
| T6 · Events are detected at familiar rates, above chance | 6 of 7 | 6 of 7 |

- **CHELSA is the best or a safe choice** among the products that do not use these stations, for most measures.
- **Rules from averages fail abroad.** A model trained on Dutch and Swiss averages predicts 13 frost days a year in Mediterranean France, where stations have 40. 77% of French stations are warmer than any station used for training. CHELSA beats such a model on 6 of 8 French measures but only 4 of 12 German ones. A model trained on local stations usually beats both. [Table](../results/session-16/transfer-averages.csv)
- **Similar averages, 68 German and 314 French pairs.** Differences last for [seven of twelve measures](../results/session-16/pair-real.csv) in Germany and six of eight in France. CHELSA convincingly recovers one of these thirteen, the longest dry spell in France. ERA5, ERA5-Land and AgERA5 recover it too. The Dutch success with warm days did not repeat.
- **Heatwaves are a warning.** CHELSA detects 57% of French heatwaves, but 49% would be found by chance, because long runs above 25 °C are normal there. A fixed threshold loses its meaning in a hot climate.
- **Contrasts between regions keep their direction and shrink.** Stations have 72 more warm days a year in France than in the Netherlands. CHELSA has 57. [Table](../results/session-16/between-regions.csv)
- **No new station matches a Dutch one** on both averages. Only 12 German–Swiss and 50 French–Swiss pairs do, so pairs across regions were not scored.

## 4. Why?

Predictions were written from the [CHELSA method](chelsa-method.md), based on the papers ([2017](https://doi.org/10.1038/sdata.2017.122), [2021](https://doi.org/10.1038/s41597-021-01084-6), [2023](https://doi.org/10.5194/essd-15-2445-2023)) and the [released code](https://code.wsl.ch/karger/chelsa_v2/-/tree/adde9c60b6767e159c86d92bff28d98a04672db4).

| What we found | Why | Label |
|---|---|---|
| CHELSA cuts the error in average temperature by 64% in France where the height gap is large | Height correction | Confirmed. Too few such stations in Germany |
| Rain days match ERA5 on 95–96% of days. Practically no dry ERA5 day becomes wet | Rain is rescaled, never moved | Confirmed |
| Too few long dry spells, with 76% (Germany) and 95% (France) of ERA5's shortfall | ERA5 rains too often and CHELSA keeps its rain days | Confirmed |
| Annual rain error falls by 71% and 40% | Monthly gauge correction | Confirmed |
| Too few days with 20 mm | Heavy local rain is not resolved | Confirmed for the shortfall, consistent for its cause |
| No improvement in temperature variability between years | The height correction hardly changes from year to year | Confirmed |
| Frost errors on flat land follow ERA5 (r = 0.96 and 0.89) | Nothing is added for soils or cold air | Confirmed |
| Too few warm days on flat land too, where maxima are 0.9 °C (Germany) and 1.3 °C (France) too low | ERA5 has nearly the same error and CHELSA has no step to remove it | Consistent, checked after scoring |
| French dry spells are recovered between similar places | ERA5 already recovers them, so the contrast is in its rain days | Consistent, checked after scoring |
| The height correction in autumn 2016 is 2.8 times its usual size in France | Fault in the published files | Not explained by the method |

**Two predictions failed in France as written.** CHELSA differed from ERA5 by 0.5 °C on land we called flat, and it reduced warm-day errors at the coast by 16%. Both depend on how we estimated the height of the ERA5 surface. We had averaged a terrain map over one ERA5 cell. ERA5 itself uses a smoother surface.

**With ERA5's own surface height, one straight line explains nearly all of the correction**: R² rises from 0.55 to 0.97 in France, 0.89 to 0.99 in Germany and 0.87 to 0.99 in Switzerland. The difference on flat land falls to 0.3 °C and the coastal gain to 8%. We added this check after scoring, so the two predictions remain recorded as failed. It also suggests that the narrow failure of the height check in [Synthesis A](synthesis-a.md#2-does-our-archive-behave-like-the-published-method) came from our estimate and not from CHELSA. [Table](../results/session-16/exploratory-height.csv)

## 5. What this means for using the maps

| Use | Advice |
|---|---|
| Average temperature and annual rain in hilly land | CHELSA clearly improves on ERA5 in every region where we could test it |
| Hot, dry conditions and dry spells | Treat counts as too low everywhere, most of all in the Mediterranean |
| Comparing two places with similar averages | Do not assume Dutch results apply. Check against local stations |
| Predicting extremes from averages in a new region | Avoid it without local training data |
| 2016 | Leave it out wherever stations or cells differ from ERA5 in height |

## 6. Limits

- Two new regions are two cases. Both are in Europe, where stations feed ERA5 and the gauge data behind CHELSA.
- **France has no assessed daily means.** Temperature SD, daily change, frost after warming and 14-day windows are untested there. Its averages are midpoints of minimum and maximum.
- **Observation hours differ.** French minima run from 18 to 18 UTC and maxima from 06 to 06. Many German stations changed from an evening reading to midnight around 2001. CHELSA has 4 German frost days too many before 2001 and 3 too few after. ERA5 shifts by a similar amount, which points to the observations or to ERA5 and not to CHELSA. [Table](../results/session-16/german-hours.csv)
- ERA5-Land and E-OBS lack data at some coastal stations, so the five-product table has 151 of 171 French stations. The [CHELSA–ERA5 table](../results/session-16/validation-two.csv) has 170 and gives the same picture.
- **Sensitivity.** Errors barely change with 2016, or without 1991, 2002 and 2007. Without stations showing sudden shifts, only 71 French stations and 65 pairs remain, and the French dry-spell recovery becomes uncertain. [Scores](../results/session-16/validation-sensitivity.csv) · [Pairs](../results/session-16/pair-sensitivity.csv)
- Stations only. No new maps were made.

## Checks

Dutch and Swiss pair labels reproduce the [version without 2016](without-2016.md) in all 120 cases. Station values recalculated from the raw German files matched in 138 of 138 cases. CHELSA pixels matched a standard reader, and all products align best with the stations on the same day.

## Reproduction

Station files come from [Météo-France](https://www.data.gouv.fr/datasets/donnees-climatologiques-de-base-quotidiennes) and the [German Weather Service](https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/daily). Product values are read remotely at station points (about 17.5 GB transferred).

```sh
python -m src.highres_variability.sixteen_sites
python -m src.highres_variability.sixteen_archive
python -m src.highres_variability.sixteen
python -m src.highres_variability.sixteen_checks
python -m src.highres_variability.sixteen_report
python -m pytest -q
```
