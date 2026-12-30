# Session 17 · What can CHELSA be trusted for?

[Report](../reports/highres_report_session17_v1_2026-12-22.pdf), draft · [This guide as PDF](../reports/highres_guide_session17_v1_2026-12-22.pdf) · [Protocol](session-17-protocol.md) · [Protocol for the reanalyses](session-17-reanalysis-protocol.md) · [Parameters](parameters.md) · [Datasets](datasets.md) · [All tables](../results/session-17/)

**CHELSA is good at showing which years and days were unusual, and which places in a region are warmer or wetter, but not at counting extremes. It counts too many rainy days and too few hot days and long dry spells. Most of that error comes from ERA5, and other reanalyses share much of it. So check counts against local stations.**

Draft of 22 December 2026. The maintainer agreed with this message, worded after the independent reader's advice, and with the readings marked *agreed* below. The others are proposals until they have read the report. This page follows the report and adds what a reader needs to check it.

Four regions, 1990–2019 without 2016: the Netherlands (25 stations), Switzerland (85), central-eastern Germany (48) and Mediterranean France (151). Seventeen measures, thirteen in France.

## 1. How large are the errors?

[Table](../results/session-17/amount.csv). Averages per station and year, stations → CHELSA.

| | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Rainy days (at least 1 mm) | 130 → 163 | 124 → 182 | 119 → 150 | 75 → 109 |
| Dry spells of 14+ days | 2.8 → 1.9 | 2.7 → 1.2 | 2.7 → 1.6 | 6.0 → 3.8 |
| Wettest day (mm) | 36 → 26 | 61 → 47 | 40 → 29 | 92 → 66 |
| Days of 25+ °C | 27 → 17 | 33 → 22 | 37 → 24 | 99 → 74 |
| Frost days | 53 → 42 | 117 → 133 | 94 → 93 | 40 → 38 |

Two questions judge each error.

1. **How large is it?** The average station error divided by the normal variation between years (SD): small up to 0.5, moderate up to 1, large above. For CHELSA, 11 of 47 errors are small, 14 moderate and 22 large.
2. **Is it better than a simple guess?** The guess is the average of the region's stations outside the station's own 50 km block. CHELSA is better in 17 of 64 cases, worse in 28 and unclear in 19.

They can disagree. Swiss average temperature is 1.0 °C off, or 1.55 times the normal variation, and still far better than the guess (2.9 °C). CHELSA has the lowest error of the products we could test in 45 of 64 cases. E-OBS is left out, because it probably uses many of these stations.

## 2. Which places and which years?

[Table](../results/session-17/scores.csv). *Use with care* means better than assuming no differences. *Use* asks more. For places, the product must also beat a prediction from observed average temperature and rain. For years, the correlation must reach 0.7.

| CHELSA, 64 cases | Use | Use with care | Don't use | Untested |
|---|---:|---:|---:|---:|
| Which places have more? | 15 | 32 | 17 | 0 |
| Which years had more? | 26 | 20 | 7 | 11 |

- **Years.** All four regions reach *use* for average temperature, rain, rainy days and days of 25+ °C. The wettest day (correlation 0.47–0.60) and dry spells of 14+ days (0.50–0.67) reach only *use with care*.
- **Places.** The order is usually right, but much of it already follows from average temperature and rain. CHELSA clearly adds to those averages in 11 of 56 cases.
- **Two places with similar averages.** Convincing in 2 of 27 tested cases, both Dutch ([Session 16](session-16.md)).

## 3. Whose error is it?

[Table](../results/session-17/error-owner.csv). CHELSA's error against ERA5's at the same stations.

| | Small | ERA5's, partly repaired | ERA5's, passed on | Added by CHELSA |
|---|---:|---:|---:|---:|
| How much? (64) | 11 | 35 | 17 | 1 |
| Which years? (53) | not judged | 30 | 20 | 3 |

CHELSA adds error to Swiss frost after spring warming, and about 0.01 °C to yearly temperature in three regions. A [middle step](../results/session-17/chelsa-steps.csv) of ERA5 with a fixed height correction and CHELSA's monthly rain reaches at least 91% of CHELSA's gain in average temperature in Switzerland and France.

## 4. Do other reanalyses do better?

[Errors](../results/session-17/reanalysis-scores.csv) · [Owners](../results/session-17/reanalysis-spread.csv) · [Pairs](../results/session-17/reanalysis-pairs.csv). At station height, average of four regions.

| | ERA5 | MERRA-2 | JRA-3Q |
|---|---:|---:|---:|
| Rainy days | +39% | +32% | +27% |
| Dry spells of 14+ days | −47% | −35% | −38% |
| Wettest day | −29% | −40% | −31% |
| Days of 25+ °C | −33% | −19% | −30% |

Of 52 errors, 31 are shared by all three, 2 belong to ERA5 alone, 8 are mixed and 11 are too small to judge. No reanalysis is best everywhere.

**Agreed.** A CHELSA built on another reanalysis would probably still have too many rainy days and too few dry spells, though perhaps with somewhat smaller errors. This was not tested.

## 5. How uncertain is this?

[Products](../results/session-17/uncertainty.csv) · [Reanalyses](../results/session-17/reanalysis-uncertainty.csv). In 24 of the 28 cases shown in the report, the error that the four ERA5-based products share is larger than the uncertainty from the years, the stations or the choice among them. For rainy days, dry spells of 14+ days and the wettest day, the three reanalyses differ by 26–28% of their error.

**Agreed**, with “often” added after the independent reading. Differences between reanalyses often understate the real uncertainty. Stations remain necessary.

## 6. What does making a 1 km map do?

[Table](../results/session-17/dutch-gridding.csv), Netherlands only. The official KNMI maps differ from the stations in the same direction as CHELSA, by 20% of CHELSA's error for rainy days, 17% for dry spells of 14+ days, 10% for days of 25+ °C and 6% for the wettest day. See [Session 4](session-4.md).

## 7. When was it hot, and how hot?

[Table](../results/session-17/heat.csv). A hot day is one of the hottest 10% of April–September days. With the station's limit for both, CHELSA finds 36–55% of the hot days. With its own limit, which is 1.3–1.9 °C lower, it finds 77–87%, and 77–88% of its hot days are real. ERA5 finds 75–87%.

**Agreed.** CHELSA shows well when it was unusually hot, against its own local limit. It should not be used without station checks to count days above a fixed temperature.

## 8. Are monthly data enough?

[Places and planned test](../results/session-17/monthly-enough.csv) · [Added test](../results/session-17/monthly-seasonal.csv). Share of yearly differences explained by CHELSA, average of four regions.

| | 36 monthly values | 8 seasonal values | Daily |
|---|---:|---:|---:|
| Frost days | 57% | 57% | 71% |
| Days of 25+ °C | 59% | 51% | 73% |
| Rainy days | 39% | 56% | 74% |
| Days of 20+ mm rain | 37% | 44% | 45% |
| Wettest day | 3% | 10% | 30% |
| Longest dry spell | −22% | −7% | 43% |

**Agreed.** Monthly data may be enough to map where frost or heat is common, and seasonal totals for years with many days of 20+ mm, though these explain only 16% in the Netherlands. Daily data are needed for years with long dry spells, more rainy days or an extreme wettest day, and are usually better for frost and warm days. The model uses straight-line links, so a better monthly method might do more.

## 9. Predictions

[Part A](../results/session-17/predictions.csv) · [Reanalyses](../results/session-17/reanalysis-predictions.csv). Eight of twelve held in every region.

| Failed | Where | Result |
|---|---|---|
| P5 · Own heat limits find at least 10 points more hot days | France | 0.3–8.5 points |
| P6 · Monthly data explain over 80% of yearly frost and warm days | All four | 55–78% |
| P7 · TerraClimate follows ERA5's yearly temperature above 0.98 | Switzerland | 0.967 |
| R2 · ERA5 follows yearly temperature best | Switzerland, Germany | Behind by at most 0.007 |

R5 and R6 were withdrawn with their tests. P2, P8, R1 and R3 were partly known when written.

## 10. Why?

From the [CHELSA method](chelsa-method.md), with the evidence labels of [Synthesis A](synthesis-a.md). All proposed.

| What we found | Why | Label |
|---|---|---|
| Too many rainy days and too few long dry spells stay | CHELSA rescales ERA5's rain and never moves it to another day | Confirmed |
| Average temperature improves where land is not flat | Height correction | Confirmed |
| All three reanalyses rain too often and too lightly | Coarse models spread rain over a large cell | Consistent but untested |
| Timing of heat is good in both CHELSA and ERA5 | CHELSA takes its daily weather from ERA5 | Consistent but untested |
| Days of 25+ °C are too few | ERA5's hottest days are too cool, and no step corrects that on flat land | Consistent but untested |
| Local heat limits help little in France against 25 °C | 25 °C is an ordinary summer day there, so luck finds 61% | Consistent, checked after scoring |
| TerraClimate follows ERA5 less closely in Switzerland | – | Not explained |

## 11. Limits

- Four European regions with many stations, which may also feed ERA5 and CHELSA's gauges. Regions with few stations are untested.
- Weather only. No species data are used.
- France has no usable daily average temperature. Four measures are missing there, and for all regions in the comparison of reanalyses.
- The limits for a small error, the assignment of errors and the fairer monthly test were set after seeing results. Changes are listed at the end of both protocols.
- Several limits are a judgement. The [register](parameters.md) shows how much changes when the main ones move.

## Checks

Errors recalculated by a second route match in [140 of 140 cases](../results/session-17/recalculated.csv). All products and reanalyses [align best](../results/session-17/alignment.csv) with the stations without a shift. Results were repeated without 1991, 2002 and 2007, and without stations showing sudden shifts. A test compares the register with the code.

## Reproduction

```sh
python -m src.highres_variability.seventeen_archive
python -m src.highres_variability.seventeen
python -m src.highres_variability.seventeen amount
python -m src.highres_variability.seventeen_monthly
python -m src.highres_variability.seventeen_seasonal
python -m src.highres_variability.seventeen_owner
python -m src.highres_variability.seventeen_reference
python -m src.highres_variability.reanalysis_archive
python -m src.highres_variability.seventeen_reanalysis
python -m src.highres_variability.seventeen_checks
python -m src.highres_variability.seventeen_report
python -m pytest -q
```
