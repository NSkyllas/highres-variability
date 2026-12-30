# Iteration 2 · Results report, version 2, for discussion

[Report as PDF](../reports/highres_report_iteration2_v2_2026-12-31.pdf) · [Version 1](../reports/highres_report_iteration2_v1_2026-12-30.pdf) and [its feedback](feedback/highres_report_iteration2_v1.md) · Protocols: [layer 1](core-protocol.md), [layer 2](bioclim-protocol.md), [layer 3](weather-protocol.md), [explaining analyses](explaining-protocol.md) · [Parameters](parameters.md) · [Products](iteration-2-products.md) · [All tables](../results/iteration-2/)

**Draft of 31 December 2026, for the maintainer's reading.** It shows what iteration 2 calculated and found, without settled conclusions. Version 2 applies the 19 points of the first reading and the adjustments agreed after it; the section [What changed since version 1](#what-changed-since-version-1) lists them.

## What iteration 2 is and how to read it

### The question and the three layers

Ecologists use climate products such as CHELSA in place of weather stations, because stations are few and products cover every square kilometre. Iteration 2 asks how far that substitution can be trusted: how large CHELSA's errors are at the stations, which quantities they affect, and why they look as they do. Iteration 1 (Sessions 1–17, each one question) found its answers on slightly different stations and years. Iteration 2 recalculates what the manuscript needs on one common basis, in three layers of decreasing detail.

1. **Layer 1, the core set:** six yearly measures that a typical study would use, scored in detail.
2. **Layer 2, the 19 bioclimatic variables,** the standard set in species distribution models, in less detail.
3. **Layer 3, the daily weather beneath the core:** first the daily distributions (how often it rains, how much falls on a wet day, how one day follows another), then three exposure metrics built from days (frost days and two local limits).

The layers describe errors. A fourth section, [Why CHELSA's errors look as they do](#why-chelseas-errors-look-as-they-do), tests explanations for them with predictions written before scoring.

### Regions, stations and period

Every product is compared with weather stations in four regions, 1990–2019. Each region was chosen for a reason:

| Region | Stations | Why it is in the study |
|---|---:|---|
| The Netherlands | 25–26 | A small, flat and therefore easy first test, with a dense, well-kept station network and official daily maps (KNMI) |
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

**Layer 3, exposure metrics.** Frost days (daily minimum below 0 °C), the **hot-day limit** (95th percentile of April–September daily maxima, the temperature exceeded on 5% of summer-half days) and the **heavy-precipitation limit** (95th percentile of all April–September daily totals). A **wet day** has at least 1 mm, the usual convention in climate indices; 0.1 mm is a robustness check. The core of six and the limits' rule were decided after the first reading of version 1, with results known ([What changed](#what-changed-since-version-1)).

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

**Error against the spread between places** (added after the first reading). A 1 km product promises to tell nearby places apart. For the mean, the error is therefore also divided by the spread of the stations' 30-year means across the region (their SD). Below 1, the product's error is smaller than the typical difference between places, so it can rank them; above 1, it cannot.

**SD ratio** = product SD ÷ station SD, the median over stations. 1 means the product varies between years as much as the station; 0.6 means its years are too alike.

**Change between halves** = (mean of 2005–2019 − mean of 1990–2004) ÷ SD, the change over the period in units of normal year-to-year variation. The product's error in it is scored like the mean. The trend per decade gives the same picture and is kept only as a sensitivity check.

**Correlation of annual values** (added after the first reading). For each station, the Pearson correlation between the product's and the station's 30 yearly values,

> r = Σ (pᵢ − p̄)(sᵢ − s̄) ÷ √[Σ (pᵢ − p̄)² · Σ (sᵢ − s̄)²],

then the median over stations. r = 1 means the product gets the good and bad years right; r = 0 means its years are unrelated to the station's. It matters to anyone who links a species to particular years. A product can have a large bias and still r = 1.

**Intervals.** Stations close together share weather, so they are not independent. Intervals are 95% intervals from 2,000 resamples of 50 km blocks of stations (block size a judgement): whole blocks are drawn with replacement, and the summary is recalculated each time.

**Predictions.** Only the explaining analyses carry predictions, written before scoring and judged held or failed. The layers report estimates with intervals and no verdicts; their predictions stay in the protocols as a record.

## Layer 1 · How large are CHELSA's errors?

**CHELSA gets the year-to-year rhythm of temperature right, but its long-term level is off for heat extremes everywhere and for most measures in the mountains and the south.**

**What we found.** In the flat Netherlands and Germany, CHELSA's mean temperature is off by less than a third of a normal difference between years. A user would hardly notice. The hottest day is not: in every region, CHELSA's typical hottest day of the year is 1.6–2.3 °C cooler than the stations'. That is about one ordinary year-to-year swing, or more. For precipitation, CHELSA's annual totals are close except in Switzerland (9% too high), but its wettest day falls 9–23 mm short and its longest dry spell is 3–5 days too short, in every region.

**What it means for an ecologist.** A study of heat stress built on CHELSA would underestimate exposure every summer, systematically and not at random. In Switzerland and France the mean itself is off by more than one year's swing. CHELSA still does much better than ERA5 there (1.57 against 5.71 in Switzerland), so its correction for height works, but it does not close the gap. In the Netherlands, where places differ little, even small errors are as large as the differences between places, so CHELSA cannot reliably rank Dutch places by their hottest day or wettest day.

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

**Why.** BIO2 is built from the coldest and warmest parts of the day, where layer 1 found CHELSA's largest errors (the hottest day too cool, the coldest night too warm in three regions). The underlying cause is not tested here.

Tables: [scores](../results/iteration-2/bioclim-scores.csv), [averages and years](../results/iteration-2/bioclim-averages-vs-years.csv). Figure R2 shows every variable in every region.

- **Temperature levels** (BIO1, 5, 6, 10, 11) are small to moderate in the Netherlands and Germany; the highest is the maximum temperature of the warmest month (BIO5), 0.74 in both the Netherlands and Germany.
- **Quarters.** In the Netherlands, BIO8 and BIO9 (temperature of the wettest and driest quarter) pick a different quarter from the station in 20–22% of years, because the quarters of a flat, maritime climate differ little.

![CHELSA's error in the 1990–2019 average of each bioclimatic variable](../results/iteration-2/figure-r2-bioclim.png)

*Figure R2 · CHELSA's error in the 1990–2019 average of each bioclimatic variable, scaled by the station's SD between years and coloured by label.*

**Side check (planned).** Our definitions agree with the official CHELSA V2.1 and WorldClim 2.1 layers: BIO4 matches once theirs is divided by 100 (5.38 against 5.34 °C in the Netherlands), and BIO16–19 are sums in both ([table](../results/iteration-2/bioclim-side-check.csv)).

## Layer 3 · The daily weather and the exposure metrics

**Products have too many wet days with too little on each, the two errors cancel in the annual total, and the exposure metrics built from days inherit layer 1's errors: too few frost days where the coldest night is too warm, a hot-day limit 1.6–2.1 °C too low, and a heavy-precipitation limit that falls further short the further into the tail it is set.**

**What we found.** CHELSA has 29–56 more wet days per year than the stations, and less precipitation on each. The day-level errors explain the yearly ones: the stations where CHELSA's coldest night is worst are those where its coldest 1% of winter nights is worst. The exposure metrics follow. Frost days are too few in the Netherlands (10.6 a year) and too many in Switzerland (12.7), as the coldest night is too warm or too cold. The hot-day limit is 1.6–2.1 °C too low in every region. The heavy-precipitation limit is 0.6–3.0 mm too low at the 95th percentile and 5–9 mm too low at the 99th.

**What it means for an ecologist.** Any count of days above or below a threshold inherits the product's error in that tail. A study that counts heat-stress days above a station-based threshold would underestimate them in CHELSA; one that sets the threshold from CHELSA itself (its own 95th percentile) avoids the level error but still faces flattened extremes. A study of insect flight or pollination that needs dry days would find too few, because drizzle days replace them. Daily precipitation in CHELSA is a reasonable monthly total spread over too many days.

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

CHELSA's error in frost days is about the same as for the coldest night in every region (layer 1). For the heavy-precipitation limit, ERA5 is closer than CHELSA in three regions, possibly because ERA5 is wetter overall (annual precipitation 8–30% above the stations), which would lift its percentile; this was not tested.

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

**How it was tested.** CHELSA's error is split into three parts. ERA5's error comes first. Then a middle step: for temperature, ERA5 moved to the station's height with one lapse rate per month (Session 17's, which were fitted to CHELSA); for precipitation, ERA5's daily values scaled to CHELSA's monthly totals. The rest is what CHELSA does beyond that step. A cell is "added by CHELSA" when CHELSA's error is larger than ERA5's and the interval of the difference excludes zero.

![Error in the 30-year mean of ERA5, of the middle step, and of CHELSA](../results/iteration-2/figure-r4-height.png)

*Figure R4 · Error in the 30-year mean of ERA5, of the middle step and of CHELSA. Top: temperature, with ERA5 moved to the station's height. Bottom: precipitation, with ERA5 scaled to CHELSA's monthly totals. Annual precipitation is not shown, because scaled ERA5 equals CHELSA by construction. Linear axis; the arrow marks a value beyond 3.*

- **Temperature.** The height step reaches 81–103% of CHELSA's gain over ERA5 in mean temperature, hottest day and coldest night, wherever CHELSA gains. CHELSA − ERA5 follows the height difference between ERA5's surface and the station almost exactly: 5.9, 5.0 and 5.8 °C per km in Switzerland, Germany and France (R² 0.97–0.99). CHELSA's daily lapse rates add no year-to-year variation beyond the fixed step, even where the height gap exceeds 500 m (X-A3, +0.004). Nor does CHELSA miss valley cold air as expected (X-A5): at Swiss stations 300 m or more below ERA5's surface, its coldest night is 3.5 °C too cold, like the height step, where ERA5 is 8.6 °C too cold.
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

Figure R5 compares the maps with CHELSA at the 25 Dutch stations, on the years both share, so CHELSA's values differ slightly from layer 1 (mean temperature 0.23 against 0.29). The maps' errors are 0.04–0.12 for every measure except annual precipitation (0.42). Their bias is not a smaller copy of CHELSA's, as predicted (X-B2): it is close to zero for frost days, the wettest day and dry spells (scaled bias +0.02, −0.02 and −0.07, against CHELSA's −0.56, −0.78 and −0.37).

![Error at the 25 Dutch stations: the official KNMI 1 km maps against CHELSA](../results/iteration-2/figure-r5-knmi.png)

*Figure R5 · Error at the 25 Dutch stations: the official KNMI 1 km maps against CHELSA.*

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

Figure R6 shows all three measures and both SDs for every product.

![Share of real differences between nearby stations that each product recovers](../results/iteration-2/figure-r6-local.png)

*Figure R6 · Share of real differences between nearby stations that each product recovers. Grey numbers: real differences.*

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
| X-A2 | Height step reaches ≥ 80% of CHELSA's gain in the three temperature measures | Held | 81–103% | Close (81%) |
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

## What changed since version 1

From the first reading ([feedback log](feedback/highres_report_iteration2_v1.md)), points 1–19 and the adjustments I1–I18 agreed after it.

**Methods, decided after seeing the results:**

- **A core of six measures** (point 2). Frost days and the two local limits moved to layer 3 as exposure metrics; frost days followed the coldest night in every region.
- **Predictions only for the explanations** (point 1). The tally "19 of 39 held" is gone; the layers report estimates with intervals.
- **Change between halves, the trend as a sensitivity check** (point 3). Both gave the same picture.
- **One rule for both limits** (points 4, I1, I18): the 95th percentile of all April–September days, with the 90th, 99th and the whole year as checks. Version 1 used the 90th percentile for heat and the 95th of wet days for heavy precipitation; a percentile of wet days falls whenever a product has more light-rain days, which mixed two errors. Each limit is now scaled by its own SD between years. A precipitation limit below 1 mm counts as missing. Version 1's limit maps are kept but not updated.
- **The error measure** (point 8): reasons written out; physical units beside every scaled error; the error against the spread between places; the correlation of annual values. No RMSE.
- **Layer 3's links** keep only the six core measures (I2).
- **A check of the wet bias in winter and at height** (point 18), exploratory and inconclusive.

**Report:** one opening section on how to read it (points 9, 12, 13, I6); reasons for the regions (point 7) and a product table with time steps and roles (points 5, 11); interpretive openings for every section and explanation (point 10); linear axes in Figures R1 and R4 (point 14); wet days in days per year (point 15); a precipitation row in Figure R4 (point 16); "precipitation" throughout (point 17); the explanations as their own section, with X-E's robustness checks moved to Limits (point 19).

**Unchanged:** every score of version 1 that no point touched is identical; the layer-2 and explaining analyses were not recalculated.

## Limits

- **Circularity.** E-OBS contains all our Dutch stations and 47 of 48 German ones, and the KNMI maps are built from many Dutch ones. Their errors there are lower bounds. CHELSA's monthly precipitation is corrected to GPCC gauges, which probably include some of our stations; this was not checked, so CHELSA's annual precipitation may be partly circular too.
- **Total precipitation only.** Stations and products give rain and snow together; a split would need outside snow information.
- **Decisions after seeing results.** The faulty years, the core of six, the limits' rule and scaling, the spread scale and the correlation were all decided after scoring began; each is recorded with its reason ([decisions](decisions.md), [core protocol](core-protocol.md)). In layer 3, two coding errors were fixed before any interpretation.
- **Predictions are not independent.** The 17 explaining predictions use the same stations and were not corrected for multiple testing.
- **Robustness checks** (planned; [table](../results/iteration-2/explaining-robustness.csv)):
  - **Wet-day threshold.** At 0.1 mm instead of 1 mm, CHELSA's excess of wet days grows from 1.25–1.45 to 1.50–1.76 times the stations'.
  - **Dates of extremes.** CHELSA's hottest day falls within one day of the station's in 51–82% of years (ERA5 52–81%); the coldest night in 44–64% (45–65%), the wettest day in 33–45% (28–38%).
  - The limits' sensitivity to the percentile is in [layer 3](#exposure-metrics).

## For discussion

1. X-A says that CHELSA is ERA5 moved to the right height and rescaled to the right monthly precipitation, and X-B that a grid built from dense stations keeps extremes. Is it fair to say that CHELSA's errors in extremes are inherited from ERA5, not a cost of gridding?
2. In the Netherlands, CHELSA's errors are small against the variation between years but large against the differences between places. Which scale should lead in the manuscript, and for which reader?
3. CHELSA gets the right years for temperature and annual precipitation, but not for the wettest day (correlation about 0.5). How should this be put to an ecologist who links a species to particular years?
4. The heavy-precipitation limit's small error at the 95th percentile partly reflects drizzle and flattened extremes cancelling. Should the manuscript use the 95th percentile, or report the 90th and 99th side by side?
5. What is the main message, in one sentence, before the manuscript is outlined?

## References

- Fick SE, Hijmans RJ (2017). WorldClim 2: new 1-km spatial resolution climate surfaces for global land areas. *International Journal of Climatology* 37: 4302–4315. [doi:10.1002/joc.5086](https://doi.org/10.1002/joc.5086)
- Karger DN, Conrad O, Böhner J, et al. (2017). Climatologies at high resolution for the earth's land surface areas. *Scientific Data* 4: 170122. [doi:10.1038/sdata.2017.122](https://doi.org/10.1038/sdata.2017.122)
- Willmott CJ, Matsuura K (2005). Advantages of the mean absolute error (MAE) over the root mean square error (RMSE) in assessing average model performance. *Climate Research* 30: 79–82. [doi:10.3354/cr030079](https://doi.org/10.3354/cr030079)

The products' own papers are listed with the [product table](iteration-2-products.md).
