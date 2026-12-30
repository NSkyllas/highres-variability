# Iteration 2 · Results report, for discussion

[Report as PDF](../reports/highres_report_iteration2_v1_2026-12-30.pdf) · Protocols: [layer 1](core-protocol.md), [layer 2](bioclim-protocol.md), [layer 3](weather-protocol.md), [explaining analyses](explaining-protocol.md) · [Parameters](parameters.md) · [All tables](../results/iteration-2/)

**Draft of 30 December 2026, for the maintainer's reading.** It shows what iteration 2 calculated and found, without settled conclusions: since 22 December, results are explained and discussed with the maintainer before anything is written as concluded. Each protocol wrote its predictions down before scoring, and every prediction is listed here, held or failed. **19 of 39 held:** 4 of 8 in layer 1, 4 of 7 in layer 2, 3 of 7 in layer 3 and 8 of 17 in the explaining analyses.

## What iteration 2 is

Iteration 1 (Sessions 1–17, each one question) found its results on slightly different stations and years. Iteration 2 recalculates what the manuscript needs on one common basis, in three layers of decreasing detail.

1. **Layer 1, the core set.** Seven yearly measures: mean temperature, annual rain, hottest day, coldest night, wettest day, frost days (minimum below 0 °C) and longest dry spell (days below 1 mm). Each is summarised by its 30-year mean, its standard deviation (SD) between years, its trend per decade and the change between 1990–2004 and 2005–2019. Two local limits are added: the hot-day limit (90th percentile of April–September daily maxima) and the heavy-rain limit (95th percentile of rain on wet days, days with at least 1 mm).
2. **Layer 2, the 19 bioclimatic variables** (BIO1–BIO19, the standard set used in species distribution models), in less detail.
3. **Layer 3, the daily weather beneath the core:** daily distributions, how often it rains and how much falls on a wet day, and how much each day resembles the one before.

Five **explaining analyses** sit inside layer 1 and ask why CHELSA's errors look as they do, with the same variables.

**Products.**
- **CHELSA V2.1** is the 1 km product built by correcting the ERA5 reanalysis for terrain.
- **ERA5, ERA5-Land and AgERA5** are ECMWF's reanalysis and two products built on it.
- **MERRA-2 and JRA-3Q** are two other reanalyses, used raw and moved to the station's height.
- **E-OBS** is a European grid interpolated from weather stations.
- **TerraClimate and WorldClim** are monthly products.

All are taken at the stations' cells. CHELSA's values in Germany and France were extracted at the stations in Session 16; only its Dutch and Swiss grids are kept for maps.

**Common basis.**

- **Regions:** the Netherlands (25–26 stations, depending on the measure), Switzerland (82–86), central-eastern Germany (48) and Mediterranean France (142–152), 1990–2019. "Flat regions" means the Netherlands and Germany.
- **Faulty years:** years with known faults in the published CHELSA temperatures are left out of temperature for every product: 2007 everywhere, and 2002 and 2016 in Switzerland. This rule was added after scoring began, because a French coldest-night SD ratio of 2.27 led back to eight published 2007 grids that are 17–45 °C too cold. Rain keeps all years.
- **Error:** product minus station, divided by the station's SD between years, so that 1 means one normal year-to-year departure. "Error" in the tables is the mean of its absolute value over stations; "bias" is the signed median. Labels: small (≤ 0.5), moderate (≤ 1), large (> 1).
- **Thresholds:** these labels, and every other threshold in the predictions, are judgements set in the protocols before scoring, listed in the parameter register.
- **Uncertainty:** intervals come from 2,000 resamples of 50 km station blocks and are given in the tables. A prediction is judged on its point estimates unless its protocol says otherwise.

## Layer 1 · How large are CHELSA's errors?

**CHELSA's errors in the 30-year means are moderate to large for the hottest day everywhere and for most measures in Switzerland and France. Its year-to-year variation is right except for the wettest day.** In most cells CHELSA is closer than ERA5, by far in Switzerland.

[Scores](../results/iteration-2/core-scores.csv). Error in the 30-year mean ÷ station SD; CHELSA, with ERA5 in brackets.

| Measure | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Mean temperature | 0.29 (0.26) | 1.57 (5.71) | 0.30 (0.91) | 1.13 (2.15) |
| Annual rain | 0.45 (0.57) | 0.96 (2.40) | 0.35 (1.32) | 0.34 (0.59) |
| Hottest day | 1.21 (1.24) | 1.14 (2.89) | 0.94 (1.11) | 1.42 (1.90) |
| Coldest night | 0.56 (0.58) | 1.36 (1.93) | 0.35 (0.32) | 1.17 (1.11) |
| Wettest day | 0.78 (0.85) | 0.92 (0.75) | 0.79 (0.75) | 0.61 (0.79) |
| Frost days | 0.62 (0.61) | 1.65 (4.12) | 0.39 (0.75) | 1.22 (1.24) |
| Longest dry spell | 0.38 (0.49) | 0.72 (0.93) | 0.38 (0.62) | 0.53 (0.83) |

**In physical units,** CHELSA's mean bias is:
- hottest day: 1.5–2.3 °C too low in every region;
- wettest day: 10–25 mm too low (36 → 26 mm in the Netherlands, 92 → 66 mm in France);
- longest dry spell: 2.6–5.5 days too short.

![Error in the 30-year mean of each layer-1 measure: CHELSA, with its 95% interval, and ERA5](../results/iteration-2/figure-r1-core.png)

*Figure R1 · Error in the 30-year mean of each layer-1 measure: CHELSA, with its 95% interval, and ERA5. Log scale; dashed lines at 0.5 and 1.*

**Variation between years.** The SD ratio, CHELSA over station, is 0.91–1.11 for every temperature measure, frost days and annual rain in every region, but 0.55–0.69 for the wettest day.

**Trends and the change between halves.** Trend errors are 0.16–0.79 and half-period errors 0.07–0.41. CHELSA and ERA5 differ by at most 0.2 in these cells.

| # | Prediction | Result | Numbers |
|---|---|---|---|
| C1 | Mean temperature, hottest day and coldest night small (≤ 0.5) in flat regions, large in Switzerland | **Failed** | Dutch hottest day 1.21, German 0.94 |
| C2 | SD ratio of the same three within 0.8–1.25 outside Switzerland | Held | 0.91–1.11 |
| C3 | Trend signs agree at ≥ 80% of stations for temperature, < 70% for rain | **Failed** | Rain agrees at 73–85% |
| C4 | Half-period change of mean temperature small | Held | 0.05–0.19 |
| C5 | Wettest day and longest dry spell biased low (known) | Held | −10 to −25 mm; −2.6 to −5.5 days |
| C6 | Local limits biased low in CHELSA and ERA5 | Held | Hot-day limit −1.4 to −1.8 °C in CHELSA; heavy-rain limit −3.3 to −7.2 mm |
| C7 | CHELSA's error in frost days and dry spells ≥ 90% of ERA5's (in physical units) | **Failed** | Frost 0.40 of ERA5's in Switzerland, 0.57 in Germany; dry spells 0.60–0.78 |
| C8 | E-OBS ≥ 1.5 times worse at stations it does not use, in ≥ 2 height bands | **Failed** | Swiss wettest day 3 of 3 bands, Swiss mean temperature 0 of 3, French wettest day 1 of 3 |

## Layer 2 · The bioclimatic variables

**The mean daily temperature range (BIO2) is CHELSA's weakest bioclimatic variable, with large errors in every region.** In flat regions, a single year departs further from the 30-year average than places differ from each other.

[Scores](../results/iteration-2/bioclim-scores.csv) · [Averages and years](../results/iteration-2/bioclim-averages-vs-years.csv)

- **BIO2 errors** are 2.5–4.3 SD (mean over stations) or 1.9–3.9 (median). In the Netherlands the range is 6.6 °C in CHELSA against 8.2 °C at the stations. ERA5 and TerraClimate have similar errors.
- **Averages against years.** The SD between years, divided by the spread of station averages across the region, is 1.85 for annual mean temperature (BIO1) and 2.91 for annual rain (BIO12) in the Netherlands, against 0.18 for BIO1 in Switzerland.

![CHELSA's error in the 1990–2019 average of each bioclimatic variable, coloured by label](../results/iteration-2/figure-r2-bioclim.png)

*Figure R2 · CHELSA's error in the 1990–2019 average of each bioclimatic variable, coloured by label.*

| # | Prediction | Result | Numbers |
|---|---|---|---|
| B1 | Temperature levels (BIO1, 5, 6, 10, 11) small in flat regions | **Failed** | Maximum temperature of the warmest month (BIO5) 0.67 in the Netherlands, 0.78 in Germany |
| B2 | Temperature range (BIO2, BIO7) the weakest temperature group in Switzerland | Held | Median BIO2 error 1.90 |
| B3 | Every monthly rain amount better than the better of wettest day and dry spell | **Failed** | Worst monthly against best daily: Netherlands 0.43 > 0.38, Switzerland 0.80 > 0.67 |
| B4 | Quarter picked differently from the station in ≥ 20% of years (BIO8, 9), Netherlands | Held | 22% and 20% |
| B5 | CHELSA and TerraClimate closer to each other than to stations | **Failed** | Swiss BIO1: 0.71 apart, against 0.62 and 0.77 from stations |
| B6 | Years depart more than places differ, tested in the Netherlands, and the reverse in Switzerland | Held | 1.85, 2.91; 0.18 |
| B7 | CHELSA's Swiss SD ratio for temperature above 1 (known before the 2016 fault) | Held | 1.04 (BIO1), 1.03 (BIO10) |

C2 and B7 use different questions on the same scale. C2 asks whether the ratio lies in the band 0.8–1.25; B7 asks only whether it exceeds 1.

**Side check (planned, not scored).** Our definitions agree with the official CHELSA V2.1 and WorldClim 2.1 layers: BIO4 matches once theirs is divided by 100 (5.38 against 5.34 °C in the Netherlands), and BIO16–19 are sums in both ([table](../results/iteration-2/bioclim-side-check.csv)).

## Layer 3 · The daily weather beneath the core

**Products rain on too many days with too little on each, and the two errors offset each other in the annual total.**

[Scores](../results/iteration-2/weather-scores.csv) · [Links to layer 1](../results/iteration-2/weather-links.csv). CHELSA has 1.25–1.45 times the stations' wet days and 0.73–0.87 of their median rain on a wet day (Figure R3). The two errors have opposite signs at 98–100% of stations. This is consistent with annual rain being close while the wettest day and dry spells are not.

![Wet days and the median rain on a wet day, product ÷ station: median over stations, with 95% intervals](../results/iteration-2/figure-r3-rain.png)

*Figure R3 · Wet days and the median rain on a wet day, product ÷ station: median over stations, with 95% intervals.*

| # | Prediction | Result | Numbers |
|---|---|---|---|
| W1 | Wet-day frequency ratio > 1 and amount ratio < 1 | Held | 1.24–1.48 and 0.73–0.96, CHELSA and ERA5 |
| W2 | Frequency and amount errors of opposite sign at most stations | Held | 98–100% |
| W3 | Winter spread of daily minima (5th–95th percentile) too narrow, most in Switzerland | **Failed** | France −2.05 °C, Switzerland +0.37 °C |
| W4 | Day-to-day correlation of temperature departures higher in products | **Failed** | Difference +0.06 (Netherlands), 0.000 (Switzerland), +0.05, +0.13 |
| W5 | Chance of a wet day after a wet day higher in products | Held | +0.09 to +0.14 |
| W6 | Spearman ≥ 0.7 between core error and tail error, for the coldest night, hottest day and wettest day, in ≥ 3 regions each | **Failed** | Holds for the coldest night only (0.70–0.88) |
| W7 | Spearman ≤ −0.7 between wet-day persistence error and dry-spell error, in ≥ 3 regions | **Failed** | −0.53 to +0.19 |

## Why · Five explaining analyses

[Predictions](../results/iteration-2/explaining-predictions.csv). Their labels are prefixed X here (X-A1 is the protocol's A1), so that they do not clash with layers 1 and 2.

### X-A. Whose error is it?

**Almost all of CHELSA's remaining error comes from ERA5, and a fixed height correction gives almost all of its gain.**

CHELSA's error was split into three parts. ERA5's error comes first. Then a height step: ERA5 moved to the station's height with one lapse rate per month (Session 17's, which were fitted to CHELSA), and rain scaled to CHELSA's monthly totals. The rest is what CHELSA does beyond that. A cell is "added by CHELSA" when CHELSA's error is larger than ERA5's and the interval of the difference excludes zero.

![Error in the 30-year mean of ERA5, of ERA5 moved to the station's height, and of CHELSA](../results/iteration-2/figure-r4-height.png)

*Figure R4 · Error in the 30-year mean of ERA5, of ERA5 moved to the station's height, and of CHELSA.*

| # | Prediction | Result | Numbers |
|---|---|---|---|
| X-A1 | ≥ two thirds of errors that are not small are ERA5's (passed on or partly repaired) | Held | 43 of 45 (of 112 region × measure × summary cells, 67 are small). Added by CHELSA: Swiss temperature trend (0.51 → 0.53) and Swiss wettest day (0.75 → 0.92) |
| X-A2 | The height step reaches ≥ 80% of CHELSA's gain in mean temperature, hottest day and coldest night | Held | 81–103% |
| X-A3 | CHELSA's SD ratio for mean temperature ≥ 0.05 above the step's where the height gap exceeds 500 m (Switzerland) | **Failed** | +0.004 |
| X-A4 | CHELSA − ERA5, regressed on ERA5's height minus the station's: slope 4–8 °C per km, R² ≥ 0.8 | Held | 5.9, 5.0 and 5.8 °C per km in Switzerland, Germany and France; R² 0.97–0.99 |
| X-A5 | Coldest night too warm at stations ≥ 300 m below the ERA5 surface (valley cold air missed), too cold above it | **Failed** | Swiss valley stations 3.5 °C too cold, as is the height step; ERA5 there is 8.6 °C too cold |
| X-A6 | CHELSA's wet-day share within 0.03 of ERA5's | Held | 0.01–0.03 |

### X-B. What does a grid built from stations do to a point?

**The official KNMI 1 km maps are close to the Dutch stations for every measure except annual rain.** CHELSA's errors in extremes are therefore not an unavoidable cost of gridding. The KNMI maps are interpolated from many of these same stations, so they give a lower bound, as E-OBS does.

![Error at the 25 Dutch stations: the official KNMI 1 km maps against CHELSA](../results/iteration-2/figure-r5-knmi.png)

*Figure R5 · Error at the 25 Dutch stations: the official KNMI 1 km maps against CHELSA.*

Error in the mean ÷ station SD, on the years both share (2016 is missing for five measures).

| Measure | KNMI map | CHELSA |
|---|---:|---:|
| Mean temperature | 0.04 | 0.23 |
| Annual rain | 0.42 | 0.40 |
| Hottest day | 0.07 | 1.21 |
| Coldest night | 0.07 | 0.56 |
| Wettest day | 0.12 | 0.78 |
| Frost days | 0.08 | 0.59 |
| Longest dry spell | 0.10 | 0.39 |

| # | Prediction | Result | Numbers |
|---|---|---|---|
| X-B1 | KNMI map error small for mean temperature and annual rain | Held | 0.04 and 0.42 |
| X-B2 | KNMI map bias has CHELSA's sign and at most a third of its size, for frost days, wettest day and dry spells | **Failed** | Map +0.02, −0.02, −0.07 against CHELSA −0.56, −0.78, −0.37 (signed medians) |
| X-B3 | KNMI map SD ratio for the wettest day below 0.9 | Held | 0.80 (CHELSA 0.59) |
| X-B4 | E-OBS ≥ 1.5 times worse at stations > 5 km from its own (than within 5 km), for the wettest day, dry spells and coldest night in Switzerland and France | **Failed** | 1.31–1.99 in five cases, 0.98 for Swiss dry spells |

X-B4 compares near against away. Figure 2's E-OBS columns compare all stations against away, so in Switzerland, where 48 of 86 are away, they look alike.

### X-C. Does 1 km add real local information?

**CHELSA recovers real differences between nearby stations in mean temperature and the hottest day much better than ERA5, but rarely differences in variability, and it makes nearby places' years too alike.**

All station pairs within 50 km were used. A difference is real when its interval, from resampling three-year blocks, excludes zero. A product recovers it when its own difference has the same sign and is between half and twice the size.

![Share of real differences between nearby stations that each product recovers](../results/iteration-2/figure-r6-local.png)

*Figure R6 · Share of real differences between nearby stations that each product recovers. Grey numbers: real differences.*

Real differences recovered, CHELSA (ERA5):

| Measure | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Mean temperature | 37% (33%) | 74% (21%) | 66% (25%) | 59% (41%) |
| Hottest day | 54% (58%) | 80% (20%) | 73% (24%) | 52% (32%) |
| Coldest night | 10% (20%) | 45% (23%) | 34% (33%) | 36% (34%) |
| SD of the hottest day | 63% (63%) | 38% (23%) | 0% (0%) | 18% (14%) |
| SD of the wettest day | 29% (43%) | 45% (15%) | 41% (18%) | 15% (2%) |

The Netherlands has 32–37 pairs, against 96–1,206 elsewhere.

| # | Prediction | Result | Numbers |
|---|---|---|---|
| X-C1 | CHELSA recovers ≥ 70% of real differences in the three temperature means, and ≥ 20 points more than ERA5, in Switzerland and France | **Failed** | Holds for the Swiss mean and hottest day; the coldest night is 36–45%, France 36–59% |
| X-C2 | ≤ 50% recovered for the SD of five measures, wherever there are ≥ 10 real differences | Held | 0–45% |
| X-C3 | Correlation of yearly anomalies between nearby places ≥ 0.05 higher in CHELSA, for the wettest day, dry spells and frost days, in ≥ 3 regions | Held | Wettest day 0.30–0.41 at stations against 0.75–0.81 in CHELSA |
| X-C4 | Correlation of (station − ERA5) with (CHELSA − ERA5) across stations ≥ 0.7 for mean temperature, < 0.3 for every SD and trend | **Failed** | Mean temperature 0.85–0.97 outside the Netherlands; the SD of annual rain reaches 0.93 in Germany |

### X-D. What do averages hide?

**Places with the same average differ in the year-to-year variation of the wettest day and of dry spells, but less so in frost days.**

The spread is the 5th–95th percentile range of the SD, divided by its median. On the maps it is taken among cells in the same narrow band of the mean; at stations, within terciles of the mean.

| # | Prediction | Result | Numbers |
|---|---|---|---|
| X-D1 | Spread ≥ 30% on the maps for frost days, wettest day and dry spells | **Failed** | Wettest day 46% and 55%, dry spells 30% and 38%, frost days 14% and 25% (Netherlands, Switzerland) |
| X-D2 | Spread ≥ 30% at stations for the same three, in ≥ 3 regions | **Failed** | Wettest day 49–94% everywhere; dry spells 29% in the Netherlands, 33–71% elsewhere; frost days ≥ 30% only in Switzerland and France |
| X-D3 | R² of SD from mean, height and latitude ≥ 0.2 higher in CHELSA than at stations, in ≥ 2 regions | **Failed** | At most +0.24, in two regions for dry spells only |

### X-E. Robustness (planned, not interpreted)

[Table](../results/iteration-2/explaining-robustness.csv).

- **Wet-day threshold.** At 0.1 mm instead of 1 mm, CHELSA's excess of wet days grows from 1.26–1.45 to 1.50–1.76 times the stations'.
- **Higher percentiles.** At the 95th instead of the 90th percentile for the hot-day limit, and the 99th instead of the 95th for the heavy-rain limit, errors grow by about 0.1–0.4. One label changes: CHELSA's Swiss hot-day limit goes from moderate to large.
- **Dates of extremes.** CHELSA's hottest day falls within one day of the station's in 51–82% of years (ERA5 52–81%). For the coldest night it is 44–64% (45–65%), and for the wettest day 33–45% (28–38%).

## Figures and maps

Two summary figures, drawn for readers who use these products, and maps.

![How the measures are made](../results/iteration-2/figure-1-metrics.png)

*Figure 1 · How the measures are made, at Rotterdam Airport, the Dutch station with the median CHELSA error in frost days. A: daily minima and the 0 °C line. B: the hot-day limit. C: yearly frost days at the station, with the 30-year mean ± SD, the trend and the two half-periods. D: the yearly counts from the station, ERA5 and CHELSA.*

![The same daily distributions in three environments](../results/iteration-2/figure-1b-environments.png)

*Figure 1b · The same daily distributions at three stations chosen by rule: Valkenburg (coast, Netherlands), Piz Corvatsch (3,294 m, Switzerland) and Mandelieu-La Napoule (coast, France). Columns: daily minima on all days, April–September maxima, rain on wet days (log scale).*

![Where the errors appear](../results/iteration-2/figure-2-cascade.png)

*Figure 2 · Where the errors appear: error ÷ station SD for each product, from gridded stations (E-OBS, at all stations and at those it does not use) to reanalyses, CHELSA and monthly products.*

**Maps** of all layer-1 measures and the 19 bioclimatic variables come as 76 GeoTIFFs per country, with two atlases each: [Netherlands](../results/iteration-2/maps-NLD/), [Switzerland](../results/iteration-2/maps-CHE/). There are no CHELSA grids for Germany or France in the cache.

## Changes after scoring, and limits

- **Post hoc:**
  - the faulty years (above);
  - in layer 3, two coding errors fixed before any interpretation: the chance of a wet day after a wet day was first scored as a ratio, and W3 first combined regional medians;
  - the explaining analyses' coding choices, in their [protocol](explaining-protocol.md).

  The side check and the robustness checks were planned in the protocols.
- **Circularity:** E-OBS uses all our Dutch stations and 47 of 48 German ones, and the KNMI maps use many Dutch ones.
- **Mean temperature** is the midpoint of the daily minimum and maximum, because French stations record no daily mean.
- **Not independent:** the 39 predictions use the same stations, and none were corrected for multiple testing.

## For discussion

1. X-A1, X-A2 and X-A6 say that most of CHELSA's error comes from ERA5, and most of its gain from a fixed height correction. X-B says a grid built from stations makes much smaller errors in extremes. Is it fair to say that CHELSA's errors in extremes are inherited from ERA5, not a cost of gridding?
2. X-C1 failed its 70% target but showed a large gain over ERA5 for mean temperature and the hottest day. X-C2 and X-C3 held. How should this be put to an ecologist choosing between products?
3. Twenty predictions failed. Which change the message, and which are details?
4. What is the main message, in one sentence, before the manuscript is outlined?
