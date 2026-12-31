# Iteration 2 · Results report, version 3, for discussion

[Report as PDF](../reports/highres_report_iteration2_v3_2026-12-31.pdf) · [Version 2](../reports/highres_report_iteration2_v2_2026-12-31.pdf) and [its feedback](feedback/highres_report_iteration2_v2.md) · [Version 1](../reports/highres_report_iteration2_v1_2026-12-30.pdf) and [its feedback](feedback/highres_report_iteration2_v1.md) · Protocols: [layer 1](core-protocol.md), [layer 2](bioclim-protocol.md), [layer 3](weather-protocol.md), [explaining analyses](explaining-protocol.md) · [Parameters](parameters.md) · [Products](iteration-2-products.md) · [All tables](../results/iteration-2/)

**Draft of 31 December 2026, for the maintainer's reading.** It shows what iteration 2 calculated and found, without settled conclusions. Version 3 applies the five points of the second reading: how CHELSA is built, whether it orders places correctly, and which of its errors matter for the ways ecologists use it, now and in projections. The section [What changed since version 2](#what-changed-since-version-2) lists them.

## What iteration 2 is and how to read it

### The question and the three layers

Ecologists use climate products such as CHELSA in place of weather stations, because stations are few and products cover every square kilometre. Iteration 2 asks how far that substitution can be trusted: how large CHELSA's errors are at the stations, which quantities they affect, and why they look as they do. Iteration 1 (Sessions 1–17, each one question) found its answers on slightly different stations and years. Iteration 2 recalculates what the manuscript needs on one common basis, in three layers of decreasing detail.

1. **Layer 1, the core set:** six yearly measures that a typical study would use, scored in detail.
2. **Layer 2, the 19 bioclimatic variables,** the standard set in species distribution models, in less detail.
3. **Layer 3, the daily weather beneath the core:** first the daily distributions (how often it rains, how much falls on a wet day, how one day follows another), then three exposure metrics built from days (frost days and two local limits).

The layers describe errors. A fourth section, [Why CHELSA's errors look as they do](#why-chelseas-errors-look-as-they-do), starts from how CHELSA is built and tests explanations with predictions written before scoring. A fifth, [What the errors mean for users](#what-the-errors-mean-for-users), reasons about which errors matter for which use, including projections of future climate.

### Regions, stations and period

Every product is compared with weather stations in four regions, 1990–2019. Each region was chosen for a reason:

| Region | Stations | Why it is in the study |
|---|---:|---|
| The Netherlands | 25–26 | A small, flat and therefore easy first test, with a dense, well-kept station network and official daily maps of the Royal Netherlands Meteorological Institute (KNMI) |
| Switzerland | 82–86 | A dense Alpine network (21 stations per 10,000 km², against 8 in the Netherlands) and official grids, to test CHELSA where its main method, the height correction, matters most (Session 6) |
| Central-eastern Germany | 45–48 | Added in Session 16 to test whether findings hold in other climates: a more continental climate with low mountains |
| Mediterranean France | 138–152 | Added in Session 16 for the same reason: hot, dry summers, a coast and mountains |

The number of stations varies with the measure, because a station needs at least 20 complete years for it (a judgement, Session 17). The period 1990–2019 is covered by every daily product; why these 30 years were chosen rather than, say, 1991–2020 was not recorded.

The reason for choosing Germany and France among other candidates was not recorded at the time; the one given here was reconstructed from the iteration-1 records. Both have open national station data, which the alternatives lacked (Norway and Spain need a personal registration, Sweden is too sparse, Austria resembles Switzerland). Germany and France were admitted only where their networks match the Dutch density and station distance within 10% (a judgement, Session 16), so that differences between regions are not differences between networks.

Maps exist for the Netherlands and Switzerland only: the project began with Dutch maps, Swiss grids came with the mountain sessions, and Germany and France were approved as stations only to save download time and disk.

**Faulty years.** Some published CHELSA temperature grids are wrong: eight days in early 2007 are 17–45 °C too cold in all regions, and Swiss heights were mishandled in 2002 and 2016. These years are left out of every temperature measure, for every product alike. Precipitation keeps all years. This rule was added after scoring began, when a French result led back to the 2007 grids.

### Products, and why each kind is in the study

The products fall into three kinds by time step, and ecologists use each kind differently.

- **30-year climatologies** (CHELSA and WorldClim bioclimatic layers) are static maps of the average climate. They are widely used in species distribution and niche models and in conservation planning (Karger et al. 2017; Fick & Hijmans 2017). Their user meets the error in the 30-year mean, which is what layer 1 scores first.
- **Monthly series** (TerraClimate, WorldClim historical weather) give one value per month and year. Studies of populations and phenology use them for year-specific covariates such as drought or a warm spring. Their user also meets errors in how years differ: the SD between years, the change over time and the correlation of annual values.
- **Daily series** (CHELSA daily, ERA5 and the products built on it, E-OBS, the KNMI maps) are the only ones that give thresholds, extremes, the timing of events and the order of days. Every measure in this report is derived from daily values; layer 3 is what a user of daily data meets.

| Product | Built from | Resolution | Time step | Period | Role here, and why |
|---|---|---|---|---|---|
| **CHELSA V2.1 daily** | ERA5: temperature moved to the terrain with ERA5's own lapse rates (the fall of temperature with height); precipitation × a wind and valley factor, then corrected monthly to the rain gauges of the Global Precipitation Climatology Centre (GPCC), with an allowance for what gauges miss | 30″ (about 1 km) | Daily | 1941–2025; we use 1990–2019 | The product under evaluation, the most used 1 km climate product in ecology |
| **CHELSA V2.1 climatologies** | CHELSA's monthly fields | 30″ | 30-year means | 1981–2010 | Side check: do our bioclimatic variables match the layers ecologists download? |
| **ERA5** | The global reanalysis of the European Centre for Medium-Range Weather Forecasts (ECMWF): a weather model fitted to observations | About 31 km | Hourly | 1940– | CHELSA's parent: separates what CHELSA inherits from what it adds |
| **ERA5-Land** | ERA5's land model rerun at finer resolution, no observations of its own | 9 km | Hourly | 1950– | Built on ERA5: does a finer land surface alone change the errors? |
| **AgERA5** | ERA5 summed to local days and corrected statistically | 0.1° | Daily | 1979– | Built on ERA5, for agriculture, with a statistical correction |
| **MERRA-2** | NASA's global reanalysis | 0.5° × 0.625° | Daily (from NASA's POWER service) | 1980– | An independent reanalysis: are ERA5's errors shared? |
| **JRA-3Q** | The Japan Meteorological Agency's global reanalysis | 0.375° | Hourly | 1947– | As MERRA-2 |
| **E-OBS v33.0e** | Weather stations of the European Climate Assessment & Dataset (ECA&D), interpolated | 0.1° | Daily | 1950–2025 | A grid built from stations: what gridding alone costs at a point. It contains almost all Dutch and German stations, so it is circular there |
| **KNMI daily maps** | Dutch stations (33–35 for temperature, about 300 gauges for precipitation), interpolated | 1 km | Daily | 1951/1961– | The official Dutch maps: the floor for any grid at a point. Built from many of the same stations |
| **TerraClimate v1.1** | CHELSA's 30-year normals plus ERA5's monthly departures | About 4 km | Monthly | 1950– | A monthly product for layer 2; not independent of CHELSA or ERA5 |
| **WorldClim monthly weather** | Station data of the Climatic Research Unit (CRU TS), adjusted to WorldClim 2.1 | About 4.6 km | Monthly | 1950–2024 | A monthly product for layer 2 built from stations, independent of ERA5 |
| **WorldClim 2.1 climatologies** | 9,000–60,000 stations, interpolated with height, coast and satellite data | 30″ (we use 2.5′) | 30-year means | 1970–2000 | Side check, as for CHELSA's climatologies |

Half the products descend from ERA5, so their agreement is weak evidence that any of them is right. Only E-OBS, the KNMI maps and WorldClim are built from stations. Every cell of the table was checked against the product's paper, documentation or file metadata ([sources](iteration-2-products.md)). All products are taken at the cell that contains each station, without interpolation, because that is the value a user of the product reads (a judgement). MERRA-2 and JRA-3Q, whose cells are 40–60 km wide, are also scored moved to the station's height with 6.5 °C per km; Figure 2 shows them without that step, and the height-corrected scores are in the tables.

### The measures

**Precipitation** means rain and snow together, as water, which is what gauges and every product here record. "Rain" is used only where liquid water is meant. No product here separates snow, so a study that needs rain alone would have to borrow the split from elsewhere.

**Layer 1, the core set.** For each variable, a typical value and both extremes:

- **Temperature:** mean temperature (the midpoint of daily minimum and maximum, because French stations record no daily mean), the hottest day (highest daily maximum of the year) and the coldest night (lowest daily minimum).
- **Precipitation:** annual precipitation, the wettest day (highest daily total) and the longest dry spell (most consecutive days below 1 mm).

**Layer 3, exposure metrics.** Frost days (daily minimum below 0 °C), the **hot-day limit** (95th percentile of April–September daily maxima, the temperature exceeded on 5% of summer-half days) and the **heavy-precipitation limit** (95th percentile of all April–September daily totals). A **wet day** has at least 1 mm, the usual convention in climate indices; 0.1 mm is a robustness check. The core of six and the limits' rule were decided after the first reading of version 1, with results known ([version 2's changes](feedback/highres_report_iteration2_v1.md)).

Figure 1 shows how one measure, frost days, goes from daily values to the yearly numbers that are scored.

![How the measures are made](../results/iteration-2/figure-1-metrics.png)

*Figure 1 · How the measures are made, at Rotterdam Airport, the Dutch station with the median CHELSA error in frost days. A: daily minima, with the 0 °C line that defines a frost day. B: the hot-day limit, the 95th percentile of April–September maxima. The arrow in A marks the station's 5th–95th percentile range. C: frost days at the station year by year, with the 30-year mean ± standard deviation (SD), the two halves and, as a sensitivity check, the trend. D: the yearly counts from the station, ERA5 and CHELSA.*

### The statistics

Each measure is calculated for every year at each station and in each product's cell. Its yearly values (30, or 27–29 for temperature without the faulty years) are then summarised, and each summary is compared between product and station.

**Error, scaled by the station's variation between years.** For each station,

> scaled error = (product − station) ÷ SD,

where "product − station" is the difference in the 30-year mean, and SD is the station's standard deviation between years: the typical size of one year's departure from its 30-year mean. The scale puts °C, mm and days on one footing, so measures and regions can be compared. It also has an ecological meaning: below 0.5, the error is smaller than the difference between two ordinary years, which organisms live with anyway; above 1, the product's normal year would be an unusual one at the station.

**Mean absolute error over stations.** The region's error is the mean of the absolute scaled errors over its stations: the error at a typical station, which is what a user of one cell meets. The usual alternative, the root mean square error, squares the errors first, so a few valley or summit stations would set the regional score, and it mixes the size of the errors with their spread (Willmott & Matsuura 2005). Beside it, the **bias** is the signed median over stations, which shows the direction.

**Labels.** Small (≤ 0.5), moderate (≤ 1) and large (> 1). They are a reading aid, not verdicts. The limits are conventions (judgement, Session 17), and an SD from 30 years is itself uncertain by about 13%, so a value of 0.48 or 0.53 is a close call.

**Physical units.** The scale depends on the climate as well as on the product: the same 1 °C error looks small where years vary a lot. So every scaled error is given beside the bias in °C, mm or days.

**Error against the spread between places** (added after the first reading). A 1 km product promises to tell nearby places apart. For the mean, the error is therefore also divided by the spread of the stations' 30-year means across the region (their SD). Below 1, the product's error is smaller than the typical difference between places; above 1, it is larger, so the product gets the contrasts between places wrong in size. Whether it still puts the places in the right order is a separate question, answered by the order of places below: a bias shared by all stations raises this measure but leaves the order unchanged.

**Order of places** (added after the second reading). The error against the spread between places mixes two things: a bias shared by every station, and errors that differ between places. Only the second changes which place a product puts warmer or wetter than another. The Spearman rank correlation isolates it: the stations' 30-year means and the product's are each replaced by their ranks (1 for the lowest), and the Pearson correlation of the ranks is taken,

> ρ = 1 − 6 Σ dᵢ² ÷ [n (n² − 1)],

where dᵢ is the difference between a station's two ranks and n the number of stations (the formula holds without ties). ρ = 1 means the product orders the places exactly as the stations do, whatever its bias; ρ = 0 means its order is unrelated. It matters to a species distribution model, which learns from the contrast between places. Ranks rather than values, because a shared bias then has no effect and one extreme station cannot set the result.

**SD ratio** = product SD ÷ station SD, the median over stations. 1 means the product varies between years as much as the station; 0.6 means its years are too alike.

**Change between halves** = (mean of 2005–2019 − mean of 1990–2004) ÷ SD, the change over the period in units of normal year-to-year variation. The product's error in it is scored like the mean. The trend per decade gives the same picture and is kept only as a sensitivity check.

**Correlation of annual values** (added after the first reading). For each station, the Pearson correlation between the product's and the station's 30 yearly values,

> r = Σ (pᵢ − p̄)(sᵢ − s̄) ÷ √[Σ (pᵢ − p̄)² · Σ (sᵢ − s̄)²],

then the median over stations. r = 1 means the product gets the good and bad years right; r = 0 means its years are unrelated to the station's. It matters to anyone who links a species to particular years. A product can have a large bias and still r = 1.

**Intervals.** Stations close together share weather, so they are not independent. Intervals are 95% intervals from 2,000 resamples of 50 km blocks of stations (block size a judgement): whole blocks are drawn with replacement, and the summary is recalculated each time.

**Predictions.** Only the explaining analyses carry predictions, written before scoring and judged held or failed. The layers report estimates with intervals and no verdicts; their predictions stay in the protocols as a record.

## Layer 1 · How large are CHELSA's errors?

**CHELSA gets the year-to-year rhythm of temperature right, but its long-term level is off for heat extremes everywhere and for most measures in the mountains and the south.**

**What we found.** In the flat Netherlands and Germany, CHELSA's mean temperature is off by less than a third of a normal difference between years. A user would hardly notice. The hottest day is not: in every region, CHELSA's typical hottest day of the year is 1.6–2.3 °C cooler than the stations'. That is about one ordinary year-to-year swing, or more. For precipitation, CHELSA's annual totals are close except in Switzerland (+113 mm, 9% of the stations' mean), but its wettest day falls 9–23 mm short and its longest dry spell is 3–5 days too short, in every region.

**What it means for an ecologist.** A study of heat stress built on CHELSA would underestimate exposure every summer, systematically and not at random. In Switzerland and France the mean itself is off by more than one year's swing. CHELSA still does much better than ERA5 there (1.57 against 5.71 in Switzerland), so its correction for height works, but it does not close the gap. In the Netherlands, where places differ little, even small errors are as large as the differences between places.

**Order of Dutch places.** CHELSA keeps roughly the order of Dutch temperatures (rank correlation 0.72–0.88, the same as ERA5's); for the wettest day the order is uncertain (0.64, interval 0.18–0.86). A bias shared by all stations raises the error against the spread between places but does not change the order, so the two measures can disagree ([order of places](#error-in-the-30-year-mean)).

**Why.** [X-A](#x-a-whose-error-is-it) tests this: almost all of what remains comes from ERA5, CHELSA's starting point. For temperature, a simple height correction delivers almost all of CHELSA's gain; for precipitation, CHELSA's monthly totals do. One explanation for the remaining temperature error, that CHELSA misses cold air pooling in valleys, was tested and not supported (X-A5): at Swiss valley stations CHELSA's coldest night is too cold, not too warm. The explaining analyses are labelled X-A to X-D and described in their own section.

**Years and change.** CHELSA reproduces how much temperature and annual precipitation vary between years, and which years were warm or wet. It inherits that from ERA5, which is built from observed weather, and for precipitation it improves on ERA5. The wettest day is the exception: it varies only 55–70% as much as at the stations, and its years match poorly. CHELSA keeps ERA5's days and only rescales months, so it keeps ERA5's flattened heavy-rain days; a study of extreme-rain years would see too little contrast. CHELSA's change between 1990–2004 and 2005–2019 is ERA5's change.

### Error in the 30-year mean

Scaled error, CHELSA with its 95% interval, ERA5 in brackets ([scores](../results/iteration-2/core-scores.csv)).

| Measure | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Mean temperature | 0.29 [0.23–0.34] (0.26) | 1.57 [1.12–2.05] (5.71) | 0.30 [0.23–0.36] (0.91) | 1.13 [0.91–1.40] (2.15) |
| Hottest day | 1.21 [0.88–1.58] (1.24) | 1.14 [0.92–1.37] (2.89) | 0.94 [0.85–1.03] (1.11) | 1.42 [1.10–1.77] (1.90) |
| Coldest night | 0.56 [0.45–0.69] (0.58) | 1.36 [1.00–1.75] (1.93) | 0.35 [0.30–0.40] (0.32) | 1.17 [0.96–1.39] (1.11) |
| Annual precipitation | 0.45 [0.39–0.52] (0.57) | 0.96 [0.74–1.20] (2.40) | 0.35 [0.25–0.45] (1.32) | 0.34 [0.28–0.41] (0.59) |
| Wettest day | 0.78 [0.71–0.85] (0.85) | 0.92 [0.83–1.00] (0.75) | 0.79 [0.71–0.86] (0.75) | 0.61 [0.56–0.66] (0.79) |
| Longest dry spell | 0.38 [0.34–0.42] (0.49) | 0.72 [0.62–0.82] (0.93) | 0.38 [0.33–0.42] (0.62) | 0.53 [0.45–0.63] (0.83) |

Figure R1 shows the same errors with ERA5 beside CHELSA.

![Error in the 30-year mean of each core measure: CHELSA, with its 95% interval, and ERA5](../results/iteration-2/figure-r1-core.png)

*Figure R1 · Error in the 30-year mean of the six core measures, CHELSA with its 95% interval and ERA5. Linear axis; dashed lines at 0.5 and 1; ERA5's Swiss mean temperature (5.71) is off the scale and marked by an arrow.*

**In physical units.** CHELSA's bias (median over stations), with the station value it is compared with:

| Measure | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Mean temperature (°C) | +0.2 (of 10.3) | −0.6 (of 7.7) | −0.1 (of 8.7) | −0.4 (of 13.8) |
| Hottest day (°C) | −1.8 (of 33.4) | −1.6 (of 29.4) | −2.0 (of 33.1) | −2.3 (of 35.7) |
| Coldest night (°C) | +1.9 (of −10.2) | −1.6 (of −14.4) | +0.7 (of −15.2) | +1.5 (of −6.6) |
| Annual precipitation (mm) | +53 (of 798) | +113 (of 1,227) | +9 (of 742) | +27 (of 880) |
| Wettest day (mm) | −9 (of 36) | −14 (of 62) | −11 (of 40) | −23 (of 92) |
| Longest dry spell (days) | −2.9 (of 21.5) | −4.5 (of 23.0) | −2.8 (of 21.2) | −5.3 (of 33.8) |

The Swiss median bias in mean temperature is modest (−0.6 °C) while the error is large (1.57): CHELSA is too cold at 62 of 82 stations, by more than 2.5 SD at a quarter of them, and too warm at 20. A few large errors raise the mean absolute error above the median.

**Against the spread between places.** The same error, divided by the SD of the stations' 30-year means across the region:

| Measure | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Mean temperature | 0.54 | 0.28 | 0.15 | 0.31 |
| Hottest day | 2.25 | 0.38 | 0.75 | 0.88 |
| Coldest night | 1.60 | 0.74 | 1.06 | 0.89 |
| Annual precipitation | 1.17 | 0.47 | 0.19 | 0.30 |
| Wettest day | 3.24 | 0.72 | 1.52 | 1.04 |
| Longest dry spell | 2.27 | 1.40 | 1.20 | 0.85 |

The two scales disagree because the regions differ in how much places differ. Dutch stations differ little: their mean temperatures spread by 0.38 °C and their wettest days by 3 mm, against a year-to-year SD of 0.71 °C and 13 mm. Swiss stations differ a lot (3.6 °C between places against 0.64 °C between years). So a Swiss error that is large against the years is still small against the differences between places, and the reverse in the Netherlands.

**Order of places: CHELSA puts places in the stations' order for the means (0.85–0.95), less so for the coldest night, the Swiss dry spell and the Dutch extremes.** Spearman rank correlation between the stations' 30-year means and CHELSA's, with its 95% interval for CHELSA; ERA5 in brackets ([table](../results/iteration-2/uses-ranks.csv)):

| Measure | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Mean temperature | 0.88 [0.61–0.97] (0.88) | 0.95 [0.91–0.97] (0.58) | 0.92 [0.75–0.97] (0.83) | 0.89 [0.79–0.94] (0.80) |
| Hottest day | 0.78 [0.57–0.93] (0.79) | 0.92 [0.86–0.96] (0.58) | 0.94 [0.85–0.97] (0.82) | 0.77 [0.65–0.87] (0.64) |
| Coldest night | 0.72 [0.33–0.89] (0.72) | 0.79 [0.65–0.88] (0.59) | 0.63 [0.38–0.77] (0.66) | 0.71 [0.59–0.80] (0.68) |
| Annual precipitation | 0.90 [0.77–0.95] (0.33) | 0.85 [0.73–0.92] (0.55) | 0.95 [0.88–0.97] (0.88) | 0.90 [0.82–0.94] (0.70) |
| Wettest day | 0.64 [0.18–0.86] (0.12) | 0.84 [0.73–0.91] (0.73) | 0.87 [0.75–0.92] (0.59) | 0.85 [0.74–0.92] (0.78) |
| Longest dry spell | 0.69 [0.39–0.84] (0.42) | 0.62 [0.35–0.79] (0.34) | 0.83 [0.70–0.90] (0.51) | 0.89 [0.82–0.94] (0.78) |

The rank correlation is 0.85–0.95 for mean temperature and annual precipitation, and 0.62–0.79 for the coldest night, the Swiss longest dry spell and the Dutch extremes. CHELSA's gain over ERA5 comes where its two corrections act: precipitation everywhere (gauges and terrain; Dutch annual precipitation 0.90 against 0.33), and temperature where the terrain varies, most in Switzerland (0.95 against 0.58), less in Germany and France (hottest day 0.94 against 0.82 and 0.77 against 0.64). On flat Dutch land the two products order temperature identically, and ERA5 is slightly ahead for the German coldest night (0.66 against 0.63).

### Variation between years

| Measure | SD ratio, CHELSA (ERA5) | Correlation of annual values, CHELSA (ERA5) |
|---|---|---|
| Mean temperature | 0.98–1.04 (0.98–1.05) | 0.92–0.99 (0.92–0.99) |
| Hottest day | 0.91–0.99 (0.89–0.99) | 0.83–0.92 (0.84–0.92) |
| Coldest night | 0.91–1.11 (0.91–1.11) | 0.67–0.89 (0.70–0.89) |
| Annual precipitation | 0.94–1.00 (0.85–0.98) | 0.92–0.95 (0.80–0.87) |
| Wettest day | 0.55–0.69 (0.43–0.62) | 0.48–0.61 (0.34–0.43) |
| Longest dry spell | 0.87–1.04 (0.74–0.79) | 0.57–0.75 (0.48–0.67) |

Ranges over the four regions; values per region are in the [scores](../results/iteration-2/core-scores.csv). The coldest night correlates least well in Switzerland and France (0.67 and 0.69), where a single cold night depends most on the local terrain. CHELSA's better correlation for annual precipitation fits its monthly correction to rain gauges, which brings observed totals into each year. Its wettest day falls within one day of the station's in only 33–45% of years.

### Change between halves

At the stations, mean temperature rose by 0.50–0.59 SD between 1990–2004 and 2005–2019, and the hottest day by 0.45–0.77 SD. CHELSA's error in this change is 0.07–0.26 SD for mean temperature and at most 0.36 SD for any core measure. CHELSA and ERA5 differ by at most 0.11, so CHELSA's change is ERA5's. In Switzerland, Germany and France, an error of 0.24–0.26 SD in a warming of about 0.55 SD is still about half the signal at a single station. The trend per decade gives the same picture: CHELSA's trend errors are within 0.13 of ERA5's, except for Swiss annual precipitation (0.39 against 0.58).

## Layer 2 · The bioclimatic variables

**CHELSA's 30-year bioclimatic layers are close for most temperature levels and seasonality, but the mean daily temperature range (BIO2) and isothermality (BIO3) have large errors in every region, and in the Netherlands a single year departs further from the average than places differ.**

**What we found.** BIO2, the average difference between day and night temperature, has errors of 2.5–4.3 SD in every region. In the Netherlands CHELSA's daily range is 6.6 °C against 8.2 °C at the stations: its days are not warm enough compared with its nights. ERA5 has nearly the same errors (2.5–4.3), so it is inherited. Isothermality (BIO3), the daily range divided by the annual range, follows it (errors 1.23–1.96).

**What it means for an ecologist.** A species distribution model that uses BIO2 or BIO3 would learn the wrong relation between a species and day-night contrast. The second finding matters for every bioclimatic variable: in the Netherlands, the SD between years of annual mean temperature is 1.85 times the spread of station averages across the country, and 2.91 times for annual precipitation. One unusual year moves a Dutch place further than the distance between places. A 30-year average there describes a climate no single year has. In Germany, Switzerland and France the reverse holds (0.18–0.51 for annual mean temperature): places differ more than years do.

**Why.** CHELSA moves the daily maximum and the daily minimum by the same amount, the lapse rate times the height difference ([How CHELSA is built](#how-chelsa-is-built)), so its daily range is ERA5's by construction. Our data confirm it: CHELSA's mean daily range is within 0.1 °C of ERA5's at two in three stations and within 0.2 °C at four in five; in the Netherlands both have 6.6 °C against the stations' 8.2 °C. Why ERA5's days are too narrow is not tested here. This check was made after seeing the BIO2 result, so it carries no verdict.

Tables: [scores](../results/iteration-2/bioclim-scores.csv), [averages and years](../results/iteration-2/bioclim-averages-vs-years.csv). Figure R2 shows every variable in every region.

- **Temperature levels** (BIO1, 5, 6, 10, 11) are small to moderate in the Netherlands and Germany; the highest is the maximum temperature of the warmest month (BIO5), 0.74 in both the Netherlands and Germany.
- **Quarters.** In the Netherlands, BIO8 and BIO9 (temperature of the wettest and driest quarter) pick a different quarter from the station in 20–22% of years, because the quarters of a flat, maritime climate differ little.

![CHELSA's error in the 1990–2019 average of each bioclimatic variable](../results/iteration-2/figure-r2-bioclim.png)

*Figure R2 · CHELSA's error in the 1990–2019 average of each bioclimatic variable, scaled by the station's SD between years and coloured by label.*

**Side check (planned).** Our definitions agree with the official CHELSA V2.1 and WorldClim 2.1 layers: BIO4 matches once theirs is divided by 100 (5.38 against 5.34 °C in the Netherlands), and BIO16–19 are sums in both ([table](../results/iteration-2/bioclim-side-check.csv)).

## Layer 3 · The daily weather and the exposure metrics

**Products have too many wet days with too little on each, the two errors cancel in the annual total, and the exposure metrics built from days inherit layer 1's errors: too few frost days where the coldest night is too warm, a hot-day limit 1.6–2.1 °C too low, and a heavy-precipitation limit that falls further short the further into the tail it is set.**

**What we found.** CHELSA has 29–56 more wet days per year than the stations, and less precipitation on each. The day-level errors explain the yearly ones: the stations where CHELSA's coldest night is worst are those where its coldest 1% of winter nights is worst. The exposure metrics follow. Frost days are too few in the Netherlands (10.6 a year) and too many in Switzerland (12.7), as the coldest night is too warm or too cold. The hot-day limit is 1.6–2.1 °C too low in every region. The heavy-precipitation limit is 0.6–3.0 mm too low at the 95th percentile and 5–9 mm too low at the 99th.

**What it means for an ecologist.** Any count of days above or below a threshold inherits the product's error in that tail. A study that counts heat-stress days above a station-based threshold would underestimate them in CHELSA; one that sets the threshold from CHELSA itself (its own 95th percentile) avoids the level error but still faces flattened extremes. Under warming the two err in opposite directions ([a worked example](#a-worked-example-2-c-of-warming)). A study of insect flight or pollination that needs dry days would find too few, because drizzle days replace them. Daily precipitation in CHELSA is a reasonable monthly total spread over too many days.

**Why.** [X-A](#x-a-whose-error-is-it) tests where the drizzle comes from: CHELSA's share of wet days is within 0.03 of ERA5's in every region (X-A6), and ERA5's rescaled days already give CHELSA's wettest day and dry spells. The other reanalyses have as many extra wet days. One possible reason, not tested here: a reanalysis spreads precipitation over cells of 30 km or more, so a shower somewhere in the cell becomes a wet day everywhere in it.

### Daily distributions

Tables: [scores](../results/iteration-2/weather-scores.csv), [links to layer 1](../results/iteration-2/weather-links.csv).

**How often it rains.** CHELSA has a quarter to almost half more wet days than the stations, with less on each (Figure R3). Wet days per year at the stations, and CHELSA ÷ station (median over stations, 95% interval):

| | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Station wet days per year | 130 | 125 | 112 | 70 |
| CHELSA ÷ station | 1.25 [1.25–1.27] | 1.45 [1.40–1.51] | 1.26 [1.25–1.30] | 1.42 [1.38–1.53] |
| Extra wet days per year in CHELSA | about 33 | about 56 | about 29 | about 30 |
| Median on a wet day, CHELSA ÷ station | 0.87 | 0.80 | 0.83 | 0.73 |

Every station has more wet days in CHELSA, except one in Germany. ERA5, MERRA-2 and JRA-3Q give the same (1.21–1.48 times); E-OBS, built from stations, is close (1.03–1.12). At 98–100% of stations, the error in the number of wet days and the error in the amount per wet day have opposite signs, so the annual total stays close.

![Wet days and the median precipitation on a wet day, product ÷ station](../results/iteration-2/figure-r3-rain.png)

*Figure R3 · Wet days and the median precipitation on a wet day, product ÷ station: median over stations, with 95% intervals. The stations have about 130, 125, 112 and 70 wet days per year in the Netherlands, Switzerland, Germany and France.*

**How one day follows another.** In CHELSA and ERA5, a wet day is followed by another wet day 10–14 percentage points more often than at the stations (station chance 0.42–0.55). The day-to-day correlation of daily minimum temperature is slightly too high in the Netherlands, Germany and France (by 0.05–0.13), not in Switzerland: product days are smoother than station days.

**Width of winter** (planned in the layer-3 protocol). The range of winter daily minima (5th to 95th percentile) is 1.0–2.1 °C too narrow in the Netherlands, Germany and France, and close in Switzerland (+0.4 °C).

**Links to layer 1** (planned). Across stations, CHELSA's error in the coldest night ranks with its error in the coldest 1% of winter nights (Spearman rank correlation 0.59–0.88 over the regions); for the hottest day the correlation with the hottest summer days is 0.49–0.84, and for the wettest day with the wettest 1% of days 0.54–0.87. This suggests that the yearly extremes are wrong largely because the product's tail is wrong. Picking the wrong day plays a part too: CHELSA's hottest day falls within one day of the station's in only 51–82% of years (Limits). The longest dry spell, by contrast, is not explained by how often a wet day follows a wet day (−0.53 to +0.19).

Figure 1b shows these distributions at three contrasting stations.

![The same daily distributions in three environments](../results/iteration-2/figure-1b-environments.png)

*Figure 1b · The same daily distributions at three stations chosen by rule: Valkenburg (coast, Netherlands), Piz Corvatsch (3,294 m, Switzerland) and Mandelieu-La Napoule (coast, France). Columns: daily minima on all days with the 0 °C line, April–September maxima with the hot-day limit, and precipitation on wet days (log scale) with the heavy-precipitation limit, which is the 95th percentile of all April–September days and drawn on the wet-day axis.*

### Exposure metrics

CHELSA's hot-day limit is too low in every region, its heavy-precipitation limit slightly low, and its frost days follow its coldest night. Scaled errors, CHELSA (ERA5), and CHELSA's bias in physical units. Each limit is scaled by its own SD between years at the station: the limit is calculated within each year, and the SD is taken over those 30 values.

| Metric | | Netherlands | Switzerland | Germany | France |
|---|---|---:|---:|---:|---:|
| Frost days | error | 0.62 (0.61) | 1.65 (4.12) | 0.39 (0.75) | 1.22 (1.24) |
| | bias, days per year | −10.6 (of 53) | +12.7 (of 119) | −1.1 (of 94) | −3.1 (of 40) |
| Hot-day limit | error | 1.36 (1.39) | 1.16 (3.31) | 1.12 (1.36) | 1.58 (2.14) |
| | bias, °C | −1.6 (of 28.3) | −1.6 (of 26.8) | −1.9 (of 29.2) | −2.1 (of 33.1) |
| Heavy-precipitation limit | error | 0.64 (0.51) | 0.92 (0.81) | 0.69 (0.45) | 0.36 (0.42) |
| | bias, mm | −1.4 (of 11.4) | −3.0 (of 19.8) | −1.8 (of 11.6) | −0.6 (of 11.7) |

CHELSA's error in frost days is about the same as for the coldest night in every region (layer 1). For the heavy-precipitation limit, ERA5 is closer than CHELSA in three regions, possibly because ERA5 is wetter overall (annual precipitation 7–30% above the stations), which would lift its percentile; this was not tested.

**How the limits depend on the percentile.** CHELSA's bias at other percentiles (sensitivity checks):

| Limit | Percentile | Netherlands | Switzerland | Germany | France |
|---|---|---:|---:|---:|---:|
| Hot-day (°C) | 90th / 95th / 99th | −1.6 / −1.6 / −1.7 | −1.5 / −1.6 / −1.6 | −1.8 / −1.9 / −1.9 | −1.9 / −2.1 / −2.2 |
| Heavy-precipitation (mm) | 90th / 95th / 99th | −0.2 / −1.4 / −5.1 | −0.9 / −3.0 / −8.7 | −0.3 / −1.8 / −6.4 | +1.1 / −0.6 / −6.4 |

The hot-day limit is about equally low at every percentile, and the 95th percentile of the whole year gives the same bias as the 90th of April–September (within 0.05 °C). The heavy-precipitation limit falls further short the higher the percentile: at the 90th, CHELSA's drizzle days lift the percentile and the error is small (in France it is even too high); at the 99th, the shortfall is about a fifth to a quarter of the station value (22.7, 39.4, 25.9 and 35.2 mm). The 95th percentile sits between these two effects, so its small error partly reflects the two cancelling.

## All layers and products at a glance

**The errors in extremes and wet days appear in every reanalysis and every product built on ERA5; CHELSA reduces mainly the errors that depend on height. Only the grid built from stations avoids most of them where it contains the stations.**

Figure 2 places CHELSA among the other products for the core measures, three bioclimatic variables and the exposure metrics. Reading across a row shows where along the chain from stations to reanalyses an error appears. E-OBS, a grid built from stations, has errors of at most 0.5 where it contains our stations (the Netherlands and Germany), except for wet days, and larger ones in Switzerland and France, where the terrain varies within its 0.1° cells and many stations are not in it. The independent reanalyses MERRA-2 and JRA-3Q share ERA5's errors in the extremes and the wet days, so these are errors of coarse reanalyses in general, not of ERA5 alone.

![Where the errors appear](../results/iteration-2/figure-2-cascade.png)

*Figure 2 · Where the errors appear: error in the 30-year mean ÷ station SD for each product, from grids built from stations (E-OBS at all stations, and at those it does not use) to reanalyses, products built on ERA5 and monthly products. Rows grouped by layer: layer 1 temperature and precipitation, three layer-2 bioclimatic variables, and the layer-3 exposure metrics.*

**Maps.** Maps of the layer-1 measures and the 19 bioclimatic variables come as 76 GeoTIFFs per country, with two atlases each: [Netherlands](../results/iteration-2/maps-NLD/), [Switzerland](../results/iteration-2/maps-CHE/). They follow version 1's definitions: the limit maps use the old rules (hot-day limit at the 90th percentile; heavy precipitation from wet days only) and are not used in any analysis; the frost-day and trend maps belong to layer 3 and the sensitivity check. X-D uses the SD maps, which are unchanged.

## Why CHELSA's errors look as they do

Four explaining analyses ask where CHELSA's errors come from. Each tested explanation had predictions, written in the [protocol](explaining-protocol.md) before scoring; [the verdicts](#verdicts-of-the-explaining-analyses) are collected at the end of this section, with close calls marked. The verdicts were scored on version 1's seven measures, frost days included, and stay as scored. Labels are prefixed X (X-A1 is the protocol's A1).

### X-A. Whose error is it?

**Almost all of CHELSA's remaining error is ERA5's. For temperature, a fixed height correction gives almost all of CHELSA's gain; for precipitation, CHELSA's gain lies in its monthly totals, and within the month it keeps ERA5's days.**

**What it means.** CHELSA is best understood as ERA5 moved to the right height and rescaled to the right monthly precipitation. Where ERA5's daily weather is wrong (too few hot days, flattened heavy-precipitation days, drizzle), CHELSA is wrong in the same way. An ecologist who needs precipitation extremes or the order of days gains little from CHELSA over ERA5 at the same place; one who needs temperature, average or extreme, in the mountains gains a lot, from the height correction.

#### How CHELSA is built

CHELSA V2.1's daily data start from ERA5 and change it in two ways, one per variable (Karger et al. 2021, 2023a; Brun et al. 2022). Our data confirm both structures ([table](../results/iteration-2/uses-structure.csv)).

**Temperature is shifted.** Each day, the temperature of ERA5's cell, interpolated to 1 km, is moved to the height of the 1 km terrain:

> T₁ₖₘ = T_ERA5 + Γ · (z₁ₖₘ − z_ERA5),  with Γ = (T₈₅₀ − T₉₅₀) ÷ (z₈₅₀ − z₉₅₀),

where z is height and Γ the lapse rate, the change of temperature with height (negative when the air cools upward), taken each hour from ERA5's air temperatures at two pressure levels, 850 and 950 hPa (air pressure marks height: about 1.5 and 0.5 km above sea level), and averaged over the day. The same shift is applied to the daily mean, maximum and minimum. Where the ground lies above these levels, as in the high Alps, how Γ is taken is not described in the papers we read.

- *What it can change:* the level of temperature, by height. That is where CHELSA gains over ERA5 in the mountains.
- *What it cannot change:* which days and years are warm (the shift is almost the same every day), the daily range (maximum and minimum move together), and how far an extreme lies from the mean. A lapse rate measured 0.5–1.5 km up also cannot see cold air pooling near the ground.

**Precipitation is multiplied.** ERA5's daily precipitation is multiplied by three factors: one that brings the cell's monthly total to the gauges, one that shares it out within the 0.25° cell without changing the total, and one that adds what gauges miss:

> P₁ₖₘ = P_ERA5 × R_month × (w ÷ w̄) × U,

- R_month = (P_GPCC + c) ÷ (P_ERA5 + c) brings ERA5's monthly total to that of the rain gauges of the Global Precipitation Climatology Centre (c a small constant);
- w is a 1 km weight for wind and terrain (about 0.7 in the lee to 1.3 on the windward side, from ERA5's daily winds and the height of the lowest air layer) and for how often the place is cloudy (monthly, from satellites), divided by its mean over the 0.25° cell w̄, so that the cell's total is kept;
- U adds precipitation that gauges miss (Beck et al. 2020, as used by Karger et al. 2021).

- *What it can change:* monthly totals, and how precipitation is shared between places within a cell.
- *What it cannot change:* whether a day is wet. Zero times any factor is zero, so a day that is dry in ERA5 stays dry, and a drizzle day stays a light day; CHELSA keeps ERA5's wet days and their order. Nor can it create a shower that ERA5's 31 km cell smoothed away: a factor of 0.7–1.3 scales a flattened peak but does not restore it.

**In our data, temperature is shifted as described.** The shift is the same for maximum and minimum (Switzerland +1.43 and +1.48 °C on average), so CHELSA's daily range is ERA5's: the two correlate at 0.995–0.997 from day to day.

**Precipitation is multiplied as described.** A day that ERA5 leaves dry is wet (≥ 1 mm) in CHELSA on 0.01% of days. The factor varies by about ±13–16% from day to day within a month, as a daily wind weight should, and from about 0.4 to 1.6 between months and places.

Figure R4 shows both at one station, chosen by a rule fixed before drawing it: the Swiss station with the largest height gap to ERA5's surface, in the month of its wettest day.

![How CHELSA is built, at Visp](../results/iteration-2/figure-method.png)

*Figure R4 · How CHELSA is built, at Visp (639 m, 1,389 m below ERA5's surface), April 2009. A: daily maximum (solid) and minimum (dashed); CHELSA runs parallel to ERA5, 9.2 °C higher, and its daily range stays ERA5's, about half the station's. B: daily precipitation; over the month CHELSA is ERA5 times 0.62, and on the wettest day ERA5's 69 mm becomes 40 mm, where the station had 88 mm. The gauge factor and the wind-and-terrain weight cannot be told apart without CHELSA's intermediate fields. C: mean daily range at every station with a full record; CHELSA lies on the 1:1 line with ERA5, the stations mostly above it. D: every day 1990–2019 at Visp, CHELSA against ERA5, log scales. CHELSA's values come in steps of 0.1 mm; its zeros are drawn at 0.01 mm, so the lowest band holds ERA5's lightest days that CHELSA left dry.*

**Our findings, traced to the two steps.** "By construction" follows from the formulas; "tested" refers to the predictions below; "hypothesis" is untested.

| Finding | Step responsible | Status |
|---|---|---|
| CHELSA's gain in mean temperature and extremes in the mountains | Shift by height | Tested: X-A2 (79–104% with a standard 6.5 °C per km), X-A4 |
| Years and change of temperature as ERA5's | Shift (nearly constant) | Tested: X-A3 |
| Hottest day too cool, coldest night too warm in flat regions | ERA5's, passed on by the shift | Tested as ERA5's (X-A1); ERA5's cause not tested |
| Daily range (BIO2, BIO3) as ERA5's | Same shift for maximum and minimum | By construction; confirmed in our data |
| Annual precipitation close and years right | Monthly ratio to gauges | By construction; possibly partly circular (Limits) |
| Too many wet days, wet day after wet day | Multiplication keeps ERA5's days | By construction; tested: X-A6 |
| Wettest day too small, its years too alike | Multiplication cannot restore ERA5's flattened showers | Tested: scaled ERA5 within 0.05 of CHELSA |
| Wet bias larger in winter and at height | Gauge-catch factor U? | Hypothesis; check below inconclusive |
| Swiss valley stations too cold, not too warm | ERA5's own cold error at these cells, which the height shift reduces but does not remove (ERA5 −8.6 °C, CHELSA −3.5 °C) | Tested: X-A5 failed |

The formulas explain how CHELSA passes ERA5's errors on, not why ERA5 has them.

#### Whose error, tested

**How it was tested.** CHELSA's error is split into three parts. ERA5's error comes first. Then a middle step: for temperature, ERA5 moved to the station's height with one lapse rate per month (Session 17's, which were fitted to CHELSA, so the step reproduces part of CHELSA's gain by construction; as a sensitivity check it was repeated with the standard 6.5 °C per km, which owes nothing to CHELSA); for precipitation, ERA5's daily values scaled to CHELSA's monthly totals. The rest is what CHELSA does beyond that step. A cell is "added by CHELSA" when CHELSA's error is larger than ERA5's and the interval of the difference excludes zero.

![Error in the 30-year mean of ERA5, of the middle step, and of CHELSA](../results/iteration-2/figure-r4-height.png)

*Figure R5 · Error in the 30-year mean of ERA5, of the middle step and of CHELSA. Top: temperature, with ERA5 moved to the station's height. Bottom: precipitation, with ERA5 scaled to CHELSA's monthly totals. Annual precipitation is not shown, because scaled ERA5 equals CHELSA by construction. Linear axis; the arrow marks a value beyond 3.*

- **Temperature.** The height step reaches 81–103% of CHELSA's gain over ERA5 in mean temperature, hottest day and coldest night, wherever CHELSA gains. With the standard 6.5 °C per km instead of the fitted rates, it reaches 79–104%: the same picture, but German mean temperature falls just below the 80% of X-A2 (0.79), so that verdict depends on which step is used ([table](../results/iteration-2/explaining-step-fixed-owners.csv)). CHELSA − ERA5 follows the height difference between ERA5's surface and the station almost exactly: 5.9, 5.0 and 5.8 °C per km in Switzerland, Germany and France, close to the standard 6.5 °C per km (R², the share of the variation explained, 0.97–0.99). CHELSA's daily lapse rates add no year-to-year variation beyond the fixed step, even where the height gap exceeds 500 m (X-A3, +0.004). Nor does CHELSA miss valley cold air as expected (X-A5): at Swiss stations 300 m or more below ERA5's surface, its coldest night is 3.5 °C too cold, exactly as ERA5 moved down with 6.5 °C per km (−3.5 °C; −2.5 °C with the fitted rates), where ERA5 is 8.6 °C too cold.
- **Precipitation.** Scaled ERA5 comes within 0.05 of CHELSA: wettest day 0.76, 0.89, 0.78 and 0.58 against CHELSA's 0.78, 0.92, 0.79 and 0.61; longest dry spell 0.35, 0.67, 0.33 and 0.49 against 0.38, 0.72, 0.38 and 0.53. The Swiss wettest day, where CHELSA is worse than ERA5, worsens already in the scaling step (0.75 → 0.89). CHELSA's monthly totals cannot be split further (terrain and wind effects against the gauge correction) without its intermediate fields.
- **Wet days.** CHELSA's share of wet days is within 0.01–0.03 of ERA5's.
- **Owners.** Of 112 region × measure × summary cells, 45 are not small; 43 of these are ERA5's, passed on or partly repaired. Two are added by CHELSA: the Swiss temperature trend (0.51 → 0.53) and the Swiss wettest day (0.75 → 0.92). On version 2's six core measures and three summaries (mean, SD, change between halves), 25 of 26 cells that are not small are ERA5's; the one added by CHELSA is the Swiss wettest day.

**Exploratory check: is CHELSA's wet bias a correction for what gauges miss?** CHELSA's annual precipitation is above the stations in every region (+53 mm in the Netherlands, +113 mm in Switzerland). The table gives the median of (product total ÷ station total − 1), by season (winter December–February, summer June–August) and height. CHELSA's documentation says it adds an allowance for precipitation that gauges miss, mostly snow and wind loss; if so, part of the surplus would be deliberate, and larger in winter and at height. This check was proposed after seeing the bias, so it has no verdict ([table](../results/iteration-2/core-precipitation-check.csv)):

| | Winter (DJF) | Summer (JJA) | Year | Year, from 1,000 m |
|---|---:|---:|---:|---:|
| Switzerland, CHELSA | +16% | +8% | +11% | +16% |
| Switzerland, ERA5 | +38% | +32% | +30% | +27% |
| Germany, CHELSA | +3% | +0% | +2% | (2 stations) |
| Germany, ERA5 | +33% | +10% | +22% | (2 stations) |
| Netherlands, CHELSA | +10% | +6% | +7% | – |
| Netherlands, ERA5 | +7% | +8% | +8% | – |
| France, CHELSA | +5% | +4% | +4% | +9% (11 stations) |
| France, ERA5 | +6% | +6% | +7% | +1% (11 stations) |

CHELSA's surplus is larger in winter and at height, as expected. But ERA5, which has no such allowance, shows the same pattern in Switzerland and Germany with a larger surplus, and over the year CHELSA's surplus is smaller than ERA5's in every region (not in every season and height band: Dutch winter +10% against +7%, French stations from 1,000 m +9% against +1%). There is no clear sign of an allowance added on top. The pattern fits gauges missing snow, which makes any product look wet in winter and at height. The check is inconclusive; confirming either reading needs CHELSA's correction fields.

### X-B. What does a grid built from stations do to a point?

**The official KNMI 1 km maps are close to the Dutch stations for every measure except annual precipitation, so CHELSA's errors in extremes are not an unavoidable cost of putting weather on a grid.**

**What it means.** A grid can reproduce extremes at a point when it is built from dense stations. CHELSA's flattened extremes therefore come from its parent, not from gridding as such. The comparison favours the KNMI maps, which are interpolated from many of these same stations: it gives a lower bound for any grid, as E-OBS does.

Figure R6 compares the maps with CHELSA at the 25 Dutch stations, on the years both share, so CHELSA's values differ slightly from layer 1 (mean temperature 0.23 against 0.29). The maps' errors are 0.04–0.12 for every measure except annual precipitation (0.42). Their bias is not a smaller copy of CHELSA's, as predicted (X-B2): it is close to zero for frost days, the wettest day and dry spells (scaled bias +0.02, −0.02 and −0.07, against CHELSA's −0.56, −0.78 and −0.37).

![Error at the 25 Dutch stations: the official KNMI 1 km maps against CHELSA](../results/iteration-2/figure-r5-knmi.png)

*Figure R6 · Error at the 25 Dutch stations: the official KNMI 1 km maps against CHELSA.*

The KNMI maps' annual precipitation error (0.42) is as large as CHELSA's, although they are built from about 300 gauges; how they treat the stations' gauges is not known here. The maps also flatten the wettest day, less than CHELSA (SD ratio 0.80 against 0.59).

E-OBS is worse at stations more than 5 km from its own than at those within 5 km by 1.31–1.99 times in five of six Swiss and French cases (0.98 for Swiss dry spells). Figure 2's E-OBS columns compare all stations against those away, so in Switzerland, where 48 of 86 are away, they look alike.

### X-C. Does 1 km add real local information?

**In Switzerland and Germany, and less so in France, CHELSA recovers real differences in mean temperature and the hottest day between nearby places much better than ERA5; in the Netherlands it does not. It rarely recovers differences in how much years vary, and it makes nearby places' years too alike.**

**What it means.** CHELSA's fine resolution is real for the average climate in varied terrain: it puts one valley warmer than the next, as the stations do. It is not real for variability: two nearby cells in CHELSA have nearly the same years, because they share the same ERA5 weather. A study that compares how populations at nearby sites respond to their own good and bad years would find the sites more alike than they are.

**How it was tested.** All station pairs within 50 km were used. A difference between two stations is real when its interval, from resampling three-year blocks, excludes zero. A product recovers it when its own difference has the same sign and is between half and twice the size.

CHELSA recovers more real differences than ERA5 in the means outside the Netherlands, and few in the SDs. Real differences recovered, CHELSA (ERA5):

| Measure | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Mean temperature | 37% (33%) | 74% (21%) | 66% (25%) | 59% (41%) |
| Hottest day | 54% (58%) | 80% (20%) | 73% (24%) | 52% (32%) |
| Coldest night | 10% (20%) | 45% (23%) | 34% (33%) | 36% (34%) |
| SD of the hottest day | 63% (63%) | 38% (23%) | 0% (0%) | 18% (14%) |
| SD of the wettest day | 29% (43%) | 45% (15%) | 41% (18%) | 15% (2%) |

The Netherlands has 32–37 pairs, against 96–1,206 elsewhere (depending on the measure), and few real differences (8 for the SD of the hottest day). X-C2 counts only measures with at least 10 real differences, so the Dutch SDs do not enter it. For the wettest day, nearby stations' years correlate at 0.30–0.41, against 0.75–0.81 in CHELSA. Where CHELSA departs from ERA5, it does so in the direction of the stations for mean temperature (correlation 0.85–0.97 outside the Netherlands), but, against the prediction, also for some SDs (0.93 for annual precipitation in Germany; X-C4).

Figure R7 shows all three measures and both SDs for every product.

![Share of real differences between nearby stations that each product recovers](../results/iteration-2/figure-r6-local.png)

*Figure R7 · Share of real differences between nearby stations that each product recovers. Grey numbers: real differences.*

### X-D. What do averages hide?

**Places with the same average climate differ in how much their wettest day and dry spells vary between years, less so in frost days.**

**What it means.** A model that uses only averages, such as a species distribution model built on 30-year layers, treats two places with the same mean as the same. For heavy precipitation and drought they are not. Whether CHELSA reproduces these differences is answered by X-C: mostly not.

**How it was tested.** The spread is the 5th–95th percentile range of the SD between years, divided by its median, among places with a similar mean: on the maps, among cells in the same narrow band of the mean; at stations, within thirds of the mean.

- **Wettest day:** spread 46% and 55% on the Dutch and Swiss maps, 49–94% at stations in every region.
- **Longest dry spell:** 30% and 38% on the maps; 29% at Dutch stations, 33–71% elsewhere.
- **Frost days:** 14% and 25% on the maps; at stations 30% or more only in Switzerland and France.
- **Predictable from the mean?** In CHELSA, the SD is not much more predictable from mean, height and latitude than at stations: the share explained (R²) is at most 0.24 higher, for dry spells in two regions. So CHELSA does not simply derive variability from the average.

### Verdicts of the explaining analyses

Judged on point estimates, as the protocol set before scoring. "Close" marks a result within about 10% of its threshold, where the verdict could turn with a small change.

| # | Prediction | Result | Numbers | Close? |
|---|---|---|---|---|
| X-A1 | ≥ two thirds of errors that are not small are ERA5's | Held | 43 of 45 | |
| X-A2 | Height step reaches ≥ 80% of CHELSA's gain in the three temperature measures | Held | 81–103%; 79–104% with 6.5 °C per km (Germany 0.79 would fail) | Close (81%) |
| X-A3 | CHELSA's SD ratio for mean temperature ≥ 0.05 above the step's where the height gap exceeds 500 m | Failed | +0.004 | |
| X-A4 | CHELSA − ERA5 against the height gap: slope 4–8 °C per km, R² ≥ 0.8 | Held | 5.0–5.9 °C per km; R² 0.97–0.99 | |
| X-A5 | Coldest night too warm at stations ≥ 300 m below the ERA5 surface (valley cold air missed) | Failed | Swiss valley stations 3.5 °C too cold | |
| X-A6 | CHELSA's wet-day share within 0.03 of ERA5's | Held | 0.01–0.03 | Close (Germany 0.029) |
| X-B1 | KNMI map error small for mean temperature and annual precipitation | Held | 0.04 and 0.42 | |
| X-B2 | KNMI map bias has CHELSA's sign and at most a third of its size (frost days, wettest day, dry spells) | Failed | Scaled bias +0.02, −0.02, −0.07 against CHELSA −0.56, −0.78, −0.37 | |
| X-B3 | KNMI map SD ratio for the wettest day below 0.9 | Held | 0.80 | |
| X-B4 | E-OBS ≥ 1.5 times worse away from its stations (Swiss and French extremes) | Failed | 1.31–1.99; 0.98 for Swiss dry spells | |
| X-C1 | CHELSA recovers ≥ 70% of real differences in the temperature means, ≥ 20 points above ERA5 (Switzerland, France) | Failed | Holds for the Swiss mean and hottest day only | |
| X-C2 | ≤ 50% recovered for the SD of five measures, where ≥ 10 real differences | Held | 0–45% | Close (45%) |
| X-C3 | Nearby places' years ≥ 0.05 more alike in CHELSA (wettest day, dry spells, frost days) | Held | Wettest day +0.30 to +0.44 | Close (dry spells +0.07) |
| X-C4 | Station − ERA5 correlates with CHELSA − ERA5 ≥ 0.7 for mean temperature, < 0.3 for every SD and trend | Failed | Mean 0.85–0.97 outside the Netherlands; SD of annual precipitation 0.93 in Germany | |
| X-D1 | Spread ≥ 30% on the maps for frost days, wettest day and dry spells | Failed | Frost days 14% and 25% | Close (Dutch dry spells 30%) |
| X-D2 | The same at stations, in ≥ 3 regions | Failed | Frost days in two regions only | Close (Dutch dry spells 29%) |
| X-D3 | R² of SD from mean, height and latitude ≥ 0.2 higher in CHELSA | Failed | At most +0.24, dry spells only | |

## What the errors mean for users

**For a species distribution model fitted and projected with CHELSA, a bias shared by all places matters least. Errors that differ between places and flattened extremes matter in every use, and with a fixed threshold every error counts in full. For precipitation, CHELSA's present-day error is as large as the change projected for the coming decades.**

This section is reasoning built on our results, not a test: no prediction was written for it, and projections of the future cannot be checked against stations. Where it goes beyond the data, it says so.

**Terms.** A climate model of the Coupled Model Intercomparison Project, phase 6 (CMIP6), simulates the climate under an emission scenario; the scenarios used here, SSP1-2.6, SSP3-7.0 and SSP5-8.5, run from low to high emissions (the number is the extra radiative forcing by 2100, in W m⁻²). The models are Earth system models (ESMs). Their climate sensitivity is how much they warm for a doubling of CO₂. A model's future is turned into local data in one of two ways. **Delta change** adds the model's change between two 30-year periods to a present-day climatology, such as CHELSA's. **Bias adjustment** reshapes the model's daily values so that their distribution matches a reference product over a past period, and applies the same reshaping to the future; the Inter-Sectoral Impact Model Intercomparison Project (ISIMIP) does this with W5E5, a reference built on ERA5 and adjusted to observations.

### Which errors cancel and which do not

**Whether an error matters depends on the use: a shared bias cancels only when the same product is used throughout.** A bias that is the same at every place moves the species' climate and the map together, so a species distribution model (SDM) fitted and projected with CHELSA mostly cancels it. An error that differs between places does not cancel: it changes the contrast the model learns from. A threshold taken from elsewhere (a physiological limit, a heat limit from stations) meets the whole error. Reasoning from how CHELSA is built and from our results:

| Error | SDM fitted and projected with CHELSA | Fixed threshold (physiology, stations) | Future by delta change (CHELSA's future layers) | Future by bias adjustment to a reference | Study of observed change |
|---|---|---|---|---|---|
| Bias shared by all places (hottest day 1.6–2.3 °C too cool) | Mostly cancels | Counts in full, and distorts the projected change (below) | Carried into the future unchanged | Copied into the future | Cancels if constant |
| Error that differs between places (contrast and [order of places](#error-in-the-30-year-mean)) | Distorts the niche | Counts in full | Carried over | Copied | Distorts comparisons between sites |
| Too little variation, flattened extremes (wettest day SD ratio 0.55–0.69) | Matters for extreme predictors | Counts in the tails | Not in 30-year layers, which hold means only | Copied: the reference's distribution becomes the future's | Weaker signal |
| Wrong daily sequence (wet days, persistence) | Not in 30-year layers | Counts of days wrong | Not in 30-year layers | Copied | Counts of days wrong |
| Error in the observed change (CHELSA's change is ERA5's) | Not used | Not used | Not used: the change comes from the climate model | Not used | Counts in full |

### A worked example: 2 °C of warming

**Under 2 °C of warming, CHELSA gives a third to a half too few new hot days with a station-based limit, and 8–18% too many with its own limit.** To show how a bias in the present distorts a projected change, every daily maximum 1990–2019 was raised by 2 °C (a round value within the 1.6–4.2 °C projected below for 2041–2070; a judgement), at the station and in CHELSA, and the days above the report's hot-day limit (the 95th percentile of April–September daily maxima) were counted before and after ([table](../results/iteration-2/uses-warming.csv)). Two common practices were compared: the station's limit applied to both series, as with a threshold from stations or physiology; and each series' own 95th percentile, as when a study takes the threshold from CHELSA itself.

| CHELSA's increase in hot days as a share of the station's (95% interval) | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Station: hot days per year now → after +2 °C | 9.0 → 17.5 | 8.9 → 21.5 | 9.0 → 18.0 | 8.8 → 23.5 |
| CHELSA, station's limit | 0.64 [0.58–0.69] | 0.69 [0.61–0.76] | 0.65 [0.61–0.69] | 0.53 [0.42–0.65] |
| CHELSA, its own limit | 1.18 [1.09–1.31] | 1.11 [1.03–1.19] | 1.08 [1.05–1.10] | 1.17 [1.12–1.22] |

With the station's limit, CHELSA's days start further below the limit, so fewer cross it. With its own limit, more cross than at the station. A likely reason, not tested: CHELSA's April–September maxima are slightly narrower than the stations' (the gap between their 85th and 95th percentiles is 0.1–0.2 °C smaller in every region), so more of its days lie just below its own limit and a shift pushes them over. Neither practice recovers the station's change. A uniform +2 °C is a simplification; real warming also changes the spread of days.

### CHELSA's future layers

**CHELSA's future layers carry its present-day errors unchanged; only the change comes from the climate model.** The layers for 2011–2040, 2041–2070 and 2071–2100 are 30-year monthly means, not daily weather. For each of five ESMs and three scenarios, the model's change between 1981–2010 and the future period is calculated at the model's own resolution, interpolated to 1 km, and added to (temperature) or multiplied with (precipitation) CHELSA's 1981–2010 climatology (Brun et al. 2022; Karger et al. 2023b). By this delta change, CHELSA's future is its present plus the model's change, so every error in CHELSA's present climate, as measured in layers 1 and 2, is in its future layers too.

The five ESMs are the primary models of ISIMIP's third round (ISIMIP3b), chosen for structural independence, process representation, performance in the past and climate sensitivity: three with low sensitivity (GFDL-ESM4, MPI-ESM1-2-HR, MRI-ESM2-0) and two with high (IPSL-CM6A-LR, UKESM1-0-LL) (Lange 2021).

### Present-day error against the future change

**For mean temperature, CHELSA's present-day error is a small fraction of the projected warming; for precipitation it is as large as the projected change.** The table sets CHELSA's error 1990–2019 at the stations against the change in its future layers at the same stations, 2041–2070 against 1981–2010, under SSP3-7.0 ([table](../results/iteration-2/uses-future.csv)). The period is the middle of CHELSA's three and the scenario the middle of its three (a judgement); SSP5-8.5 in the table gives the same picture with larger changes. Summer precipitation is added because it is the season of the largest projected change. Errors here are unscaled, in °C or %: the median over stations (the typical bias) and the mean absolute value (the error at a typical station). Swiss mean temperature, 1.0 °C here, is the same error as 1.57 in layer 1, where it is divided by the SD between years.

| CHELSA's error 1990–2019 and the change in its future layers, SSP3-7.0 | Netherlands | Switzerland | Germany | France |
|---|---:|---:|---:|---:|
| Mean temperature: CHELSA's error, median; mean absolute (°C) | +0.2; 0.2 | −0.6; 1.0 | −0.1; 0.2 | −0.4; 0.7 |
| Change, five ESMs: median; lowest to highest (°C) | 2.1; 1.6 to 2.9 | 2.7; 1.9 to 4.2 | 2.5; 2.1 to 3.7 | 2.3; 2.1 to 3.4 |
| Annual precipitation: CHELSA's error, median; mean absolute | +7%; 7% | +11%; 17% | +2%; 6% | +4%; 9% |
| Change, five ESMs: median; lowest to highest | −1%; −4% to +6% | 0%; −3% to +4% | +1%; −3% to +4% | −1%; −6% to +3% |
| Summer precipitation (June–August): CHELSA's error | +6%; 6% | +8%; 16% | +0%; 5% | +4%; 11% |
| Change, five ESMs: median; lowest to highest | −7%; −17% to 0% | −8%; −18% to +3% | −4%; −10% to −1% | −12%; −14% to −4% |

For each ESM, the change is the median over stations; the table gives the median of the five and the lowest and highest.

- **Temperature.** CHELSA's typical bias in the mean (−0.6 to +0.2 °C) and its error at a typical station (0.2–1.0 °C) are small next to the projected warming (1.6–4.2 °C). Even in Switzerland its error at a typical station is half the smallest model's warming. For the mean, the choice of climate model matters more than CHELSA's error. For the hottest day, CHELSA's bias (1.6–2.3 °C too cool) is about as large as the projected warming of the mean; the 30-year layers do not hold the hottest day, so this was not compared directly.
- **Precipitation.** CHELSA's typical bias in annual precipitation (+2% to +11%) is as large as or larger than the projected change (median of the five −1% to +1%; −6% to +6% over all five), and its error at a typical station (6–17%) is wider than the spread between models. In summer its error at a typical station (5–16%) is about the size of the projected decrease (median of the five −4% to −12%).
- **When it matters.** Wherever CHELSA's present or future is set against something that does not share its bias: a threshold (a drought or water-balance limit), station data, or another product. In an SDM fitted and projected with CHELSA alone, the shared part of the bias cancels and only the part that differs between places remains.
- **Stations against regions.** At the Dutch stations the five ESMs give 1.6–2.9 °C of warming, less than their land mean over Western and Central Europe (2.3–4.4 °C, below). A likely reason, not tested: a coastal point warms less than a continental land mean.

**Are five ESMs enough? Their median matches the full CMIP6 ensemble for temperature, but averaging them gives about 0.4 °C more warming, and for precipitation they cover only part of the ensemble's range.** The IPCC's Sixth Assessment Report (AR6) has an interactive atlas whose data give the change for every CMIP6 model with the variables, averaged over land in reference regions. Our stations fall in two: Western and Central Europe (WCE: the Netherlands, Switzerland and Germany) and the Mediterranean (MED: our French stations) (Iturbide et al. 2020; [table](../results/iteration-2/uses-atlas.csv)). SSP3-7.0, 2041–2070 against 1981–2010, the five against all 28–30 models:

| Region and variable | Five ESMs: lowest, median, mean, highest | All models: lowest, median, highest |
|---|---:|---:|
| WCE, mean temperature (°C) | 2.3, 2.5, 2.9, 4.4 | 1.9, 2.5, 4.4 |
| WCE, annual precipitation | −1%, +1%, +1%, +4% | −7%, +3%, +11% |
| WCE, summer precipitation | −21%, −5%, −8%, 0% | −32%, −7%, 0% |
| MED, mean temperature (°C) | 2.0, 2.4, 2.5, 3.7 | 1.6, 2.4, 3.7 |
| MED, annual precipitation | −15%, −11%, −9%, −3% | −15%, −5%, +1% |
| MED, summer precipitation | −36%, −21%, −20%, +4% | −38%, −13%, +9% |

For temperature, the median of the five equals the ensemble's (2.5 °C in WCE, 2.4 °C in MED), but their mean is higher (2.9 against 2.5 °C in WCE), because two of the five are high-sensitivity models; their lowest value lies above the ensemble's lowest in both regions. For annual precipitation in WCE the five span −1% to +4%, against −7% to +11% for all models. In MED they lie at the dry end: median −11% against −5%, and none wetter than −3%, where the ensemble reaches +1%. In summer the five miss the driest models in WCE (lowest −21% against −32%) and are drier than the ensemble's median in MED (−21% against −13%). A user who averages CHELSA's five future layers gets about 0.4 °C more warming than the median CMIP6 model in WCE and a drier Mediterranean.

**Caveats.** Our errors are for 1990–2019; CHELSA's future layers rest on 1981–2010. The atlas values are land means over large regions at 1°; CHELSA's are station points. One simulation per model. Daily extremes in the future would need daily model data, which CHELSA does not provide at 1 km; ISIMIP's bias-adjusted daily data at 0.5° could test whether bias adjustment copies a reference's flattened extremes into the future (an option after the manuscript outline).

## What changed since version 2

From the second reading ([feedback log](feedback/highres_report_iteration2_v2.md)), its five points and the adjustments agreed after it. Version 2's own changes from version 1 are listed in [version 2](../reports/highres_report_iteration2_v2_2026-12-31.pdf).

- **How CHELSA is built:** the two steps with their formulas, a figure from data, and a table that traces each finding to a step. Checked first against the papers and CHELSA's files; the structure checks on our data were made after seeing the results and carry no verdict.
- **Order of places:** a new measure, the rank correlation of 30-year means across stations. It qualifies layer 1's statement on ranking Dutch places.
- **BIO2 and BIO3:** explained by construction instead of "not tested".
- **What the errors mean for users:** a new section of reasoning, with a worked +2 °C example and CHELSA's future layers set against its present-day error and against all CMIP6 models.
- **Figures:** the method figure is R4; the former R4–R6 are now R5–R7.
- **An independent reader's points** applied ([list](feedback/iteration2-v3-reader.md)). At the maintainer's request, X-A's height step was repeated with the standard 6.5 °C per km, because Session 17's rates were fitted to CHELSA: 79–104% instead of 81–103%; X-A2 stays as scored, with the dependence noted.

**Unchanged:** every score of version 2.

## Limits

- **Circularity.** E-OBS contains all our Dutch stations and 47 of 48 German ones, and the KNMI maps are built from many Dutch ones. Their errors there are lower bounds. CHELSA's monthly precipitation is corrected to GPCC gauges, which probably include some of our stations; this was not checked, so CHELSA's annual precipitation may be partly circular too.
- **Total precipitation only.** Stations and products give rain and snow together; a split would need outside snow information.
- **Decisions after seeing results.** The faulty years, the core of six, the limits' rule and scaling, the spread scale and the correlation were all decided after scoring began; each is recorded with its reason ([decisions](decisions.md), [core protocol](core-protocol.md)). In layer 3, two coding errors were fixed before any interpretation.
- **Reasoning about use and the future.** The section on what the errors mean for users reasons from our results and from how the products are built; its use table and the future comparisons are not tested. The structure checks of CHELSA (the daily range, the precipitation factor) were made after seeing the results.
- **Predictions are not independent.** The 17 explaining predictions use the same stations and were not corrected for multiple testing.
- **Robustness checks** (planned; [table](../results/iteration-2/explaining-robustness.csv)):
  - **Wet-day threshold.** At 0.1 mm instead of 1 mm, CHELSA's excess of wet days grows from 1.25–1.45 to 1.50–1.76 times the stations'.
  - **Dates of extremes.** CHELSA's hottest day falls within one day of the station's in 51–82% of years (ERA5 52–81%); the coldest night in 44–64% (45–65%), the wettest day in 33–45% (28–38%).
  - The limits' sensitivity to the percentile is in [layer 3](#exposure-metrics).

## For discussion

1. CHELSA's present error in precipitation is as large as the projected change, while for mean temperature it is small. Should the manuscript lead with this contrast, and how far should it go beyond the stations' evidence into projections?
2. Under warming, CHELSA undercounts new hot days with a station-based limit and overcounts them with its own percentile. Which practice should the manuscript recommend, if either?
3. CHELSA orders places well (rank correlation mostly 0.8–0.95) while its errors are large against the spread between places in the Netherlands. Which of the two should lead for a species distribution modeller?
4. The five ESMs behind CHELSA's future layers lean dry in the Mediterranean and miss the wetter models in Western and Central Europe. Is this worth a recommendation to users, or outside the study's scope?
5. What is the main message, in one sentence, before the manuscript is outlined?

## References

- Beck HE, Wood EF, McVicar TR, et al. (2020). Bias correction of global high-resolution precipitation climatologies using streamflow observations from 9372 catchments. *Journal of Climate* 33: 1299–1315. [doi:10.1175/JCLI-D-19-0332.1](https://doi.org/10.1175/JCLI-D-19-0332.1)
- Brun P, Zimmermann NE, Hari C, Pellissier L, Karger DN (2022). Global climate-related predictors at kilometer resolution for the past and future. *Earth System Science Data* 14: 5573–5603. [doi:10.5194/essd-14-5573-2022](https://doi.org/10.5194/essd-14-5573-2022)
- Fick SE, Hijmans RJ (2017). WorldClim 2: new 1-km spatial resolution climate surfaces for global land areas. *International Journal of Climatology* 37: 4302–4315. [doi:10.1002/joc.5086](https://doi.org/10.1002/joc.5086)
- Karger DN, Conrad O, Böhner J, et al. (2017). Climatologies at high resolution for the earth's land surface areas. *Scientific Data* 4: 170122. [doi:10.1038/sdata.2017.122](https://doi.org/10.1038/sdata.2017.122)
- Iturbide M, Gutiérrez JM, Alves LM, et al. (2020). An update of IPCC climate reference regions for subcontinental analysis of climate model data: definition and aggregated datasets. *Earth System Science Data* 12: 2959–2970. [doi:10.5194/essd-12-2959-2020](https://doi.org/10.5194/essd-12-2959-2020)
- Karger DN, Wilson AM, Mahony C, Zimmermann NE, Jetz W (2021). Global daily 1 km land surface precipitation based on cloud cover-informed downscaling. *Scientific Data* 8: 307. [doi:10.1038/s41597-021-01084-6](https://doi.org/10.1038/s41597-021-01084-6)
- Karger DN, Lange S, Hari C, Reyer CPO, et al. (2023a). CHELSA-W5E5: daily 1 km meteorological forcing data for climate impact studies. *Earth System Science Data* 15: 2445–2464. [doi:10.5194/essd-15-2445-2023](https://doi.org/10.5194/essd-15-2445-2023)
- Karger DN, Chauvier Y, Zimmermann NE (2023b). chelsa-cmip6 1.0: a python package to create high resolution bioclimatic variables based on CHELSA ver. 2.1 and CMIP6 data. *Ecography* 2023: e06535. [doi:10.1111/ecog.06535](https://doi.org/10.1111/ecog.06535)
- Lange S (2021). *ISIMIP3b bias adjustment fact sheet.* Inter-Sectoral Impact Model Intercomparison Project. [isimip.org](https://www.isimip.org/documents/413/ISIMIP3b_bias_adjustment_fact_sheet_Gnsz7CO.pdf)
- Willmott CJ, Matsuura K (2005). Advantages of the mean absolute error (MAE) over the root mean square error (RMSE) in assessing average model performance. *Climate Research* 30: 79–82. [doi:10.3354/cr030079](https://doi.org/10.3354/cr030079)

The products' own papers are listed with the [product table](iteration-2-products.md).
