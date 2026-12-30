# Iteration 2, layer 3 protocol · Daily weather beneath the core, before scoring

Committed on 29 December 2026, before any distribution is scored. Layer 3 of [iteration 2](roadmap.md) asks why the core metrics of [layer 1](core-protocol.md) are right or wrong, by looking at the daily distributions they are made from and at the order of days. Session 11 compared calendar-day distributions; Session 17 scored wet days, persistence and frost after warming. Predictions that rest on known numbers are marked. Changes after scoring are listed at the end.

## Question

How do the daily distributions of minimum and maximum temperature and of rain, and the order of days, differ between products and stations, and do these differences explain the errors of the core metrics?

## Data

As in [layer 1](core-protocol.md): the same stations, years, completeness rules and daily products (CHELSA, ERA5, ERA5-Land, AgERA5, E-OBS, MERRA-2, JRA-3Q). Daily mean temperature only where stations have it, so not in France. Monthly products are not used.

## Measures

**Temperature.** Daily minimum and maximum, as departures from each series' own seasonal cycle (its 1990–2019 average for each calendar day, smoothed with three harmonics), so that width measures weather and not the seasons. Each series uses its own cycle, so a constant offset does not enter the departures; the offset is layer 1's mean error. Percentiles 1, 5, 50, 95 and 99 of the departures, all seasons together and for winter (December–February) and summer (June–August).

**Rain.** Split into how often it rains and how much falls on a wet day: the share of wet days (at least 1 mm), and percentiles 50, 95 and 99 of the amount on wet days. Annual rain is exactly frequency × mean wet-day amount × days, so its error splits into two parts in log ratios.

**Order.** The lag-one autocorrelation of temperature departures; the chance that a wet day follows a wet day; and frost after warming as in Session 17 (`late_frost`).

Thirty years give about 11,000 days per station, enough for daily 1st and 99th percentiles. The core set's rule against 99th percentiles concerns annual values and does not apply here.

## Scoring

Product minus station at each station. Temperature percentiles in °C, and as a fraction of the station's SD of departures. Rain as ratios, product to station. Order as differences. Median over stations per region, with 95% intervals from 2,000 resamples of 50 km blocks. No labels: layer 3 explains, layer 1 judges.

**Links to the core, fixed now.** Each core metric is matched to one distribution measure. Across stations in a region, the Spearman correlation between the two errors is reported; the distribution measure *explains* the core error when it is at least 0.7.

| Core metric | Matched distribution measure |
|---|---|
| Coldest night (TNn) | 1st percentile of minimum-temperature departures in winter |
| Hottest day (TXx) | 99th percentile of maximum-temperature departures in summer |
| Frost days | 5th percentile of minimum-temperature departures in winter |
| Hot-day limit | 95th percentile of maximum-temperature departures in summer |
| Wettest day | 99th percentile of wet-day amounts |
| Heavy-rain limit | 95th percentile of wet-day amounts |
| Longest dry spell | Chance that a wet day follows a wet day |
| Total rain | Split exactly into frequency and amount, see Measures |

The mean temperature error is a level error and has no match here. Twenty to a hundred stations per region cannot support more than one predictor per metric.

## Predictions

| # | Prediction | Why | It holds if |
|---|---|---|---|
| W1 | Products rain too often and too little on a wet day. **Partly known** (Session 17, wet days) | Grid cells and models spread rain over area and days | For ERA5 and CHELSA, the wet-day share is higher and the median wet-day amount lower than at the station, at the median station in every region |
| W2 | For CHELSA, these two errors offset each other in total rain | Monthly gauge scaling fixes totals but not days | The log ratios of frequency and amount have opposite signs at ≥75% of stations in every region |
| W3 | Winter minimum temperatures are too narrow, most in Switzerland | Grid cells miss valley cold air and inversions | The spread between the 5th and 95th percentile of winter minimum departures is smaller for CHELSA than at the station at the median station in every region, and smallest relative to the station in Switzerland |
| W4 | Temperature in products is more persistent than at stations | Area averages smooth day-to-day noise | Lag-one autocorrelation of minimum-temperature departures is higher by at least 0.02 at the median station, for CHELSA in every region |
| W5 | Wet days follow each other too often in the ERA5 family | Drizzle persists in the model | The chance of a wet day after a wet day is higher for ERA5 and CHELSA than at the station, at the median station in every region |
| W6 | The tails explain the extremes | TNn, TXx and the wettest day are the tails of these distributions | Spearman correlation ≥0.7 between core error and matched distribution error for TNn, TXx and the wettest day in at least three regions each |
| W7 | Wet-day persistence explains the longest dry spell | Dry spells end when a wet day arrives | Spearman correlation ≥0.7 (as a negative relation) in at least three regions |

A failed prediction is shown as prominently as a confirmed one.

## Figure 1 station

Figure 1 shows one station, chosen now: the Dutch station whose CHELSA error in mean frost days is the median of the Dutch stations (the lower of the two middle ones if the number is even). Its ERA5 and CHELSA cells are drawn beside it.

## Figure 1b stations: three environments

Figure 1b (added 29 December 2026, before any station-level look at it) puts Figure 1's daily distributions side by side for three very different places. Each environment gets one station, chosen by this rule.

1. **Groups.**
   - **Lowland by the sea:** all Dutch stations.
   - **High mountains:** Swiss stations at 1,500 m or higher.
   - **Mediterranean coast:** French stations within 20 km of the coast.
2. **Eligible stations.** A station must have at least 20 complete years of daily minimum, daily maximum and rain.
3. **Choice.** Within each group, take the station whose CHELSA error in mean temperature (the midpoint, as scored in layer 1) is the group's median, the lower of the two middle ones if the number is even. Mean temperature is not drawn in the figure, so the choice does not depend on what the figure shows.
4. **Content.**
   - **Three columns:**
     - daily minimum on all days, with the 0 °C frost line and the share of days below it;
     - daily maximum from April to September, with each source's hot-day limit;
     - rain on wet days (≥ 1 mm) on a log axis, with each source's heavy-rain limit and the share of wet days.
   - **Sources and their cells:** Station, ERA5 and CHELSA, as in Figure 1.
   - **Years left out:** the same faulty years for temperature as everywhere else.

## Outputs

- One table per region of the percentiles, ratios and order measures by product.
- The table of links between core errors and distribution errors.
- Figure 1 with real data.
- Figure 1b: three stations in three environments.

## Changes after scoring

- **30 December 2026. Layer 3 holds the exposure metrics.** Frost days and the hot-day and heavy-rain limits move here from layer 1, as points on the daily distributions ([feedback point 2](feedback/highres_report_iteration2_v1.md)). Their values come from the layer-1 calculation, unchanged. Predictions are no longer scored for this layer.
- **30 December 2026. One rule for both limits** ([feedback point 4](feedback/highres_report_iteration2_v1.md)): the 95th percentile of daily maximum and of wet-day rain, both April–September; the 90th and 99th percentiles and the whole year as sensitivity. Needs recalculation, done after the feedback round closes.
- **30 December 2026. Interaction check after the round** ([feedback log](feedback/highres_report_iteration2_v1.md), I1 and I2). The heavy-precipitation limit uses all days, not wet days, so that the products' extra light-rain days do not lower it by themselves. The links to layer 1 keep only the six core measures: the rows for frost days and the two limits go, since those are layer-3 measures now (the heavy-precipitation row was 1.00 by construction).

- **Same faulty years as layer 1 (post hoc).** Temperature leaves out 2007 everywhere, and 2002 and 2016 in Switzerland, for the published CHELSA faults found in layer 1 ([core protocol](core-protocol.md)). Rain keeps all years.
- **Two coding errors, fixed before any interpretation.** The chance of a wet day after a wet day was first scored as a ratio, which made W5 hold trivially; it is a difference as written above. W3 first combined regional medians of the two percentiles; it now uses the spread at each station.
- **One link is a tautology of this protocol.** The heavy-rain limit is the 95th percentile of wet days, and its matched measure is the same quantity, so its correlation is 1.00 by construction and says nothing. It is reported but not interpreted.
- **W6 and W7 use CHELSA.** The protocol did not name a product for them; CHELSA is the product of the other predictions. ERA5 is in the same table.
