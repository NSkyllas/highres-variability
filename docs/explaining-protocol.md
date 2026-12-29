# Iteration 2, why CHELSA behaves as it does · Protocol before calculating

Committed on 29 December 2026, before any of these analyses is calculated on the iteration-2 basis. The maintainer asked for analyses that explain CHELSA without adding variables: the [three layers](roadmap.md) keep their metrics, and these five analyses explain the errors found in them. They are the "why" sections of layer 1; layers 2 and 3 refer to them.

Several results are already known from iteration 1 for some regions. They are marked **known** and cannot count as new confirmation. What is new is the common basis and, for most predictions, Germany and France.

## Common basis

- **Metrics.** The seven layer-1 metrics (mean temperature, rain, hottest day, coldest night, wettest day, frost days, longest dry spell) and their summaries (mean, SD between years, trend, change between halves). For rain frequency, the wet-day share of layer 3. No new variables.
- **Data.** The same stations, years and fault rule as layer 1: temperature without 2007 everywhere, and without 2002 and 2016 in Switzerland. Rain keeps all years. At least 20 complete years per station.
- **Error size.** Error ÷ the station's SD between years, labelled small (≤ 0.5), moderate (≤ 1) or large (> 1).
- **Intervals.** 2,000 draws of 50 km station blocks, as in layer 1. Where years matter (A3, C2), three-year blocks are drawn as well. "Untested" below 20 stations or 8 blocks.
- **Code.** `src/highres_variability/explaining.py`. Outputs go to `results/iteration-2/explaining-*.csv`.

## A · Whose error is it?

**The steps.** CHELSA's error is the sum of three parts.

1. **ERA5's error.** Bilinear ERA5 at the station, as in layer 1.
2. **What the height step does.** ERA5 moved to the station height with one lapse rate per calendar month. These are the Session 17 slopes from all regions (`session17/slopes.npy`), with ERA5's own surface height (`session16/era5-height.npy`). For rain, the step is ERA5 scaled to CHELSA's monthly totals, which is the gauge correction (Session 17's middle step).
3. **What is left.** CHELSA minus the step. This holds CHELSA's daily lapse rates, terrain factors, spline interpolation and input differences.

**Owner labels.** For each region, metric and summary, compare CHELSA's median error with ERA5's.

| Label | When |
|---|---|
| Small | Both are small |
| ERA5's, partly repaired | The interval of the difference excludes zero and CHELSA is better |
| Added by CHELSA | The interval excludes zero and CHELSA is worse |
| ERA5's, passed on | The interval includes zero |

The height step's share of CHELSA's gain is (ERA5 − step) ÷ (ERA5 − CHELSA), reported where CHELSA's gain is not small.

| # | Prediction | Holds when |
|---|---|---|
| A1 | Most remaining error is ERA5's (**known** for Session 17's measures; new for SD, trend and change) | Of the region × metric × summary cells where CHELSA's error is not small, at least two thirds are labelled ERA5's, passed on or partly repaired |
| A2 | The height step explains CHELSA's temperature gain (**known** for mean temperature in CHE and FRM) | The step reaches at least 80% of CHELSA's gain for the mean of mean temperature, hottest day and coldest night, in every region where the gain is not small |
| A3 | Daily lapse rates add year-to-year variation where the height gap is large (Synthesis A T2, **known** for CHE) | At stations more than 500 m from the ERA5 surface, CHELSA's SD ratio for mean temperature exceeds the step's by at least 0.05 at the median, in CHE; in DEC and FRM, reported without a prediction |
| A4 | The correction follows the height gap (Synthesis A F2) | CHELSA − ERA5 mean temperature against ERA5-minus-station height: R² ≥ 0.8 and a slope of 4–8 °C per km in CHE, DEC and FRM; median absolute correction ≤ 0.3 °C in NLD |
| A5 | Valley cold air is missed (Synthesis A T1, translated to the coldest night) | CHELSA's coldest night is too warm at stations at least 300 m below the ERA5 surface and too cold at stations at least 300 m above it (medians), in CHE; weaker or absent in DEC and FRM |
| A6 | Rain frequency is passed on (F4, **known** for NLD and CHE) | CHELSA's wet-day share is within 0.03 of ERA5's at the median station in all four regions |

## B · What does any grid do to a point?

A perfect 1 km grid still differs from a point. Without this floor, part of CHELSA's error is blamed on CHELSA unfairly.

- **KNMI maps.** The official Dutch maps at the stations' cells. Stored yearly values cover mean temperature, rain, frost days, wettest day and longest dry spell. The hottest day and coldest night need the Session 4 daily map files. These are not on the VPS: if they can be copied from the ThinkPad they are added; otherwise the gap is reported.
- **E-OBS near and away.** Stations within 5 km of an E-OBS station against stations more than 5 km away, in CHE and FRM. The station match is in `results/iteration-2/eobs-stations.csv`.

| # | Prediction | Holds when |
|---|---|---|
| B1 | The floor is small for averages | The KNMI map's error in the mean of mean temperature and rain is small |
| B2 | The floor shares CHELSA's direction but not its size (**known**: 6–20% for Session 17's measures) | For frost days, wettest day and longest dry spell, the map's signed median error has CHELSA's sign and at most a third of its size |
| B3 | Gridding narrows the year-to-year spread of the wettest day (**known**, Session 4) | The KNMI map's SD ratio for the wettest day is below 0.9 |
| B4 | E-OBS is worse away from its stations | For the wettest day, longest dry spell and coldest night, E-OBS's median error at stations away is at least 1.5 times that at stations near, in CHE and FRM |

**Reported beside every CHELSA error in the Netherlands:** the floor, and CHELSA's error with the floor removed.

## C · Does 1 km add real local information?

**Pairs.** All station pairs within 50 km in a region, without other selection.

**What a real difference is.** A difference in a summary is real when its interval excludes zero. The interval comes from resampling three-year blocks of the pair's common years.

**What counts as recovered.** A product recovers a real difference when its own difference has the same sign and between half and twice the size. ERA5 is the comparison. Two stations in the same ERA5 cell differ in ERA5 only by interpolation, so CHELSA's added value is its recovery minus ERA5's.

**Local signal.** Across stations, the correlation between (station − ERA5) and (CHELSA − ERA5) for each summary (Session 8 extension).

| # | Prediction | Holds when |
|---|---|---|
| C1 | CHELSA recovers local differences in averages where terrain makes them | CHELSA recovers at least 70% of real differences in the mean of mean temperature, hottest day and coldest night in CHE and FRM, and at least 20 points more than ERA5 |
| C2 | CHELSA does not recover local differences in variability | For the SD of the hottest day, coldest night, wettest day, frost days and longest dry spell, CHELSA recovers at most 50% of real differences in every region with at least 10 real differences |
| C3 | CHELSA's years are too much alike between nearby places (inherited from its coarse input) | For station pairs within 50 km, the correlation of yearly anomalies is higher in CHELSA than at the stations, by at least 0.05 at the median, for wettest day, longest dry spell and frost days in at least three regions; mean temperature is reported without a prediction |
| C4 | The local signal is real for averages and absent for variability | The local-signal correlation is at least 0.7 for the mean of mean temperature in CHE, DEC and FRM, and below 0.3 for the SD and trend of every metric in every region |

## D · What do averages hide?

| # | Prediction | Holds when |
|---|---|---|
| D1 | Places with the same average differ in variability (**known** for NLD frost and dry spells, Session 1) | On the CHELSA maps (NLD, CHE), among cells in the same narrow band of the mean (0.1 °C, 10 mm, 1 day or 1 mm by metric), the 5th–95th percentile range of SD is at least 30% of the median SD for frost days, wettest day and longest dry spell, in both countries |
| D2 | At stations the same holds | At stations, within terciles of the mean, the same range is at least 30% for the same three metrics in at least three regions |
| D3 | CHELSA makes variability more predictable from averages than it is | Within each region, the SD of each metric is regressed on its mean, height and latitude. CHELSA's R² exceeds the stations' R² by at least 0.2 for the wettest day, longest dry spell and frost days in at least two regions. This follows from C3 and C4: smooth variability is easy to predict |

D1 uses the iteration-2 maps; DEC and FRM have no CHELSA grids, which is why D2 and D3 use stations.

## E · Robustness (supplement, without predictions)

Reported as how much the layer-1 labels change; nothing is interpreted from it.

- **Thresholds and definitions.** Wet day at 0.1 mm against 1 mm. Hot-day limit at the 95th against the 90th percentile. Heavy-rain limit at the 99th against the 95th percentile of wet days. The frost line stays at 0 °C, because moving it would make a new metric.
- **Timing of extremes.** The share of years in which the product's hottest day, coldest night and wettest day fall within one day of the station's, for CHELSA and ERA5. This is the "count right, date wrong" question for existing metrics.
- **ERA5 inputs, day boundaries and how the cell is sampled.** Repeated only if the inputs of Sessions 2 and 8 (forecast against analysis, alternative day boundaries, nearest against bilinear) are still stored. Otherwise the Session 2 and 8 results are cited as they stand.

## Reporting

- **Every prediction appears**, held or failed, with its numbers. A failed prediction is shown as prominently as a confirmed one.
- **Evidence labels.** Each explanation keeps a Synthesis A label: confirmed by our data, consistent but untested, contradicted, or not explained by the method.
- **Discuss before concluding.** Results go to the maintainer first and are written as settled only after discussion.

## Changes after calculating began

All are interpretations needed to write the code, made before looking at the results they affect, except where marked.

- **"Small" for the SD.** The protocol's small, moderate and large labels are for error ÷ SD. For the SD ratio, small means within 25% of the station (|ratio − 1| ≤ 0.25), which is layer 1's "good" band.
- **"Not small" gain (A2).** CHELSA's gain over ERA5 counts when it is at least 0.25 SD.
- **The height step borrows CHELSA's average lapse rates.** Session 17's monthly slopes were fitted to CHELSA − ERA5. A2 therefore shows that a fixed monthly correction is enough, not that ERA5 alone is.
- **The rain step equals CHELSA's monthly totals by construction,** so its share of CHELSA's gain is 1 for rain. A2 is about temperature only.
- **Near E-OBS (B4)** means E-OBS has the same site or a station within 5 km.
- **The KNMI floor (B)** for mean temperature, rain, frost days, wettest day and longest dry spell comes from Session 17's yearly values. These lack 2016, and their mean temperature is the daily mean rather than the midpoint. The hottest day and coldest night were extracted on the ThinkPad from the Session 4 daily maps at each station's nearest cell (at most 0.5 km away), on all years.
- **D1** takes the median, over bands with at least 100 cells, of each band's spread. **D2** takes the median over the three terciles.
