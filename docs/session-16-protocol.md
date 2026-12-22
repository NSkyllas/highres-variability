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
