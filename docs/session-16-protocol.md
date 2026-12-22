# Session 16 protocol

Part A was committed before land coverage, station quality or any product score was calculated for the new regions. Approximate station counts were already known from the feasibility check (34 French and about 60 German stations with four variables), so Part A is not blind to density. Part B is committed before scoring.

## Question

Do the findings from the Netherlands and Switzerland hold in other climates and terrain?

## Candidate regions

- **FRM, Mediterranean France.** Alpes-Maritimes, Aude, Bouches-du-Rhône, Gard, Hérault, Pyrénées-Orientales, Var and Vaucluse. Corsica is excluded as a separate island.
- **DEC, central-eastern Germany.** Saxony, Saxony-Anhalt and Thuringia.

Regions follow administrative limits, chosen before looking at products. Sweden, Norway, Austria and Spain are recorded as gaps, with reasons.

## Part A · Which regions qualify?

**Records.** Daily mean, minimum and maximum temperature and precipitation, 1990–2019. A year is complete when every calendar day has a value. A station needs 20 complete years. French values marked doubtful (code 2) and values failing basic checks (minimum above maximum, impossible values) count as missing. Records are never joined across station numbers. French daily means must be the recorded mean of hourly temperatures.

**Benchmark.** The Dutch network of [Session 6](session-6.md), measured by the same code: 8.3 four-variable stations and 91.7 rain stations per 10,000 km², and 90% of land within 29.8 and 8.1 km of one.

| Rule | Four variables | Rain only |
|---|---|---|
| Stations per 10,000 km² | at least 90% of the Dutch value | same |
| 90th percentile of distance from land to a station | at most 110% of the Dutch value | same |
| Stations | at least 20 | at least 20 |

- **Decision.** A region meeting the four-variable rules enters the station analyses. A region failing only the rain rules enters without the dense-gauge analyses of Sessions 3–5. If the whole region fails, repeat the test once for land and stations below 500 m. If that passes, the region enters as lowland only. Otherwise it is dropped and recorded as a gap.
- **Terrain.** Report the share of land with a station within 25 km and 250 m of its height, by elevation band. No results are given for bands with fewer than five stations.
- **Quality.** Compare each station's yearly mean, minimum and maximum temperature with its three nearest neighbours and test for one sudden shift (standard normal homogeneity test, 95% level). Run the same check in the Netherlands and Switzerland. Report shares, recorded station moves and changes in observation hours. Repeat the main scores without flagged stations. Flags do not remove a station from the main results.

### Outcome of Part A

- **Central-eastern Germany qualifies.** 48 four-variable stations, 8.7 per 10,000 km², 90% of land within 28.9 km. It fails the rain-only rules (54 per 10,000 km², 11.7 km).
- **Mediterranean France fails with four variables.** It has 34 stations and enough density (8.2), but they are unevenly spread. 90% of land lies within 41.8 km, against a limit of 32.8. Below 500 m the distance is 34.9 km, which also fails.
- **Mediterranean France passes with minimum, maximum and rain.** 171 stations, 41 per 10,000 km², 90% of land within 14.8 km. This separate test was agreed before the audit. France therefore enters only through it, and its recorded daily means are not scored.
- **Gauges.** France also fails the rain-only rules (73 per 10,000 km², 10.9 km). The dense-gauge analyses of Sessions 3–5 are not repeated in either region.

## Part B · Scoring

Written while the product data were downloading and before any product value at a new station had been looked at. Results for the Netherlands and Switzerland were known.

### Data

- **Products.** CHELSA Daily v2.1 (pixel containing the station), ERA5 (interpolated to that pixel), ERA5-Land and AgERA5 (nearest cell) and E-OBS 33.0e (nearest cell), all as in Sessions 8–15. ERA5 minima and maxima come from the hourly forecast intervals.
- **Germany.** All twelve [Session 15 measures](session-15-protocol.md#twelve-measures).
- **France.** The eight measures that need no daily mean: rainfall SD, frost days, warm days, wettest day, longest dry spell, dry persistence, longest frost spell, and hot, dry days. Where a mean temperature is needed for matching stations or for SD across years, use the midpoint of minimum and maximum in stations and products alike. It is never presented as the recorded mean.
- **Years.** Leave out 2016 in every region and source because of the CHELSA fault. Results with 2016 are a sensitivity test. A year counts when it is complete at the station and in the products compared, with at least 20 years per station.
- **Two tables.** The five-product table needs a value from every product. ERA5-Land has no data over sea cells, so coastal stations can drop out. The CHELSA–ERA5 table needs only those two and keeps them. Report how many stations each table has.
- **Uncertainty.** Resample 50 km blocks of stations and three-year blocks of years, as before.

### Predictions from the CHELSA method

Height gap means the average height of the surrounding ERA5 cell minus the station height. Flat means a gap within 100 m, large means at least 300 m. Tests need at least five stations.

| | Prediction | Why | It holds if |
|---|---|---|---|
| M1 | On flat land CHELSA minima and maxima nearly equal ERA5 | Little height correction | Median absolute mean difference ≤0.3 °C |
| M2 | With a large gap CHELSA improves average temperature | Height correction | Error at least 25% below ERA5, interval excludes zero |
| M3 | CHELSA rains on the same days as ERA5 | Rain is rescaled, not moved | Agreement ≥90%, and ≤5% of dry ERA5 days made wet |
| M4 | Dry spells of 14 days are too rare in both, by similar amounts | Inherited drizzle | Both below stations, shortfalls within 25% of each other |
| M5 | Flat stations share ERA5's frost-day errors | No cold pools or soils added | Same sign of the average error, correlation ≥0.8 between stations |
| M6 | Days with at least 20 mm are too rare in CHELSA | Heavy local rain is not resolved, gauges correct months only | CHELSA below stations, interval excludes zero |
| M7 | CHELSA improves total annual rain | Monthly gauge correction | Error at least 25% below ERA5, interval excludes zero |
| M8 | CHELSA does not improve temperature variability between years | The height correction hardly changes from year to year | Error in SD at least 90% of ERA5's |
| M9 | On flat land within 10 km of the French coast CHELSA adds nothing for warm days | No coastal process | Error at least 90% of ERA5's |
| M10 | The 2016 fault appears in France where the gap is large, and not in rain | Fault in whole daily files | Height correction in the 107 days at least 1.5 times that of the same dates in 2015 and 2017. Rain factor within its usual range |

### Expectations carried over from Sessions 1–15

| | Expectation | It holds if |
|---|---|---|
| T1 | Products keep their order | Mean rank correlation over measures ≥0.6 between an old and a new region |
| T2 | The best product in the old regions is a safe choice in the new ones | Its error is within 10% of the lowest, for each measure. E-OBS is left out of the choice because it uses many of the stations |
| T3 | Similar averages hide lasting differences in frost, warm days and hot, dry days | Session 15 rules: repeatable, adjusted p below 0.05 |
| T4 | CHELSA recovers warm days and hot, dry days in German pairs, as in the Dutch lowland, and convincingly recovers nothing in France, as in Switzerland | Session 15 labels |
| T5 | A model from averages trained in the Netherlands and Switzerland works elsewhere | Its error in a new region is within 25% of one trained inside that region |
| T6 | Events are detected above chance at rates like the old regions | CHELSA detection of each Session 13 event within 10 points of the Dutch–Swiss range |

### Rules for reading the results

- Two new regions are two cases. They cannot establish a general law. A result found in all four regions is called consistent, not universal.
- Results between regions are kept apart from contrasts within a region. Differences between national networks in instruments, siting and observation hours cannot be separated from climate.
- Each explanation receives the label confirmed, consistent but untested, contradicted, or not explained by the method.

### Sensitivity

With 2016, without 1991, 2002 and 2007, without stations showing a sudden shift of at least 0.5 °C, the stricter and looser pair tolerances of Session 15, and a German comparison before and after the change of observation hours in 2001.

## Changes after scoring

- No prediction, measure, tolerance or label was changed.
- Added three exploratory checks, which change no verdict: the height ERA5 uses instead of a terrain average, average errors in daily minimum and maximum, and contrasts between regional averages.
- Five CHELSA files from January to March 2007 (minimum on 21 January, 28 February, 2 and 28 March, maximum on 21 January) have another internal layout and were read with a standard reader.
- Dutch height gaps, left blank in Session 7, were calculated with the same code.
