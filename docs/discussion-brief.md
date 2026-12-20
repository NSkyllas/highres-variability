# High-resolution climate variability for ecology

This brief predates the completed 30-year comparison. **Temperature quality warning.** The [Session 2 audit](session-2.md) identified suspect CHELSA grids in 2007 and minimum–maximum inversions in 1991 and 2002. The original maps remain unchanged. Check the flagged dates before using cold extremes.

*Research discussion brief · Nomikos Skyllas · 20 December 2026 · Netherlands pilot*

## The question I want to discuss

When two sites have similar average climate, can we reliably distinguish their year-to-year variability, extremes and timing of ecologically important events? How much does statistical downscaling improve that distinction compared with the coarser climate data it starts from?

I want to develop a reproducible set of spatial climate summaries that ecologists can interpret and validate. The first experiment uses CHELSA daily v2.1 in the European Netherlands over 1990–2019. A useful outcome would be guidance on which variables can support which ecological questions, with maps and diagnostics to back it up. A finding that a particular quantity is unreliable at a particular scale is valuable too.

My starting concern was that ecologists often use high-resolution climate products for their long-term means, while variability and extremes receive less attention. Whether CHELSA represents those properties well is an empirical question. The initial results suggest the answer differs considerably between variables and even between two ways of summarising the same events.

## Where this comes from

My PhD thesis, [Climate models and Arctic migratory birds](https://doi.org/10.33612/diss.1566565134), connects climate processes with ecological constraints across scales. This project follows four ideas from it.

- **Chapter 1.** Selecting readily available climate predictors can quietly determine which biological mechanisms we consider. Start with the process, the relevant space and time, and the adjustment available to the organism.
- **Chapter 4.** A shift in the timing of peak forage quality matters relative to the historical variation at that site and the timing flexibility of the birds. A shift in days, local interannual SD and an animal’s capacity to respond are distinct quantities.
- **Chapter 5.** Snow dynamics define the outer limits of a productive season. Heavy rain can interrupt the opportunities inside it. A longer season can still contain fewer suitable intervals for chick development.
- **Chapter 6.** A climate record can describe the conditions under which a strategy is feasible. Claims about the strategy an animal adopts or the effect on survival or reproduction require additional evidence. The thesis also raises a trade-off between physically traceable climate fields and local spatial detail. This project tests when the extra detail changes an inference in a useful way.

I prefer physically interpretable quantities first. Report temperature in °C, precipitation in mm, timing and duration in days, and year-to-year SD in the original units. Show annual values and distributions alongside means. For a meaningful change between periods, show the absolute change and then its size relative to historical local SD. That ratio has no automatic interpretation as a limit to adaptation. Introduce a new statistic when it addresses a specific ecological or validation problem.

## Study design and data

The Netherlands is a manageable first case with long station records and a marked coastal gradient. Its relatively flat terrain limits how far we can generalise to mountains or the Arctic. The pilot has no focal species or demographic observations yet.

- **CHELSA daily v2.1.** Daily mean, minimum and maximum near-surface air temperature and total precipitation, including snow water equivalent. These are air temperatures, distinct from land-surface skin temperature. The baseline contains 10,957 days per field, 43,828 daily subsets and 66,509 land cells. The native 30 arc-second grid is approximately 0.93 km north–south by 0.57 km east–west at 52° N. Cell centres inside the European Netherlands are retained, excluding mapped lakes.
- **KNMI.** Daily Dutch station observations provide a point reference. Five sites also support an hourly check of day boundaries. We compare stations with their containing CHELSA cell. We require complete periods and generally at least 20 eligible years per station for the baseline. Station availability differs by variable. Point measurements, changing station locations, coastal exposure, grid averaging and possible use of observations upstream constrain the inference.
- **ERA5.** We reconstruct a documented CHELSA input route on a 0.25° grid. Use hourly analyses for mean 2 m temperature, hourly forecast interval minima and maxima for extremes, and integrated forecast precipitation rates. A minimum of hourly snapshots can miss the coldest moment between observations. We lack a production manifest establishing precisely which input revision and processing path generated each published CHELSA raster.

For each grid cell, first calculate one quantity per year, then calculate its mean and interannual spread over years. For example, find the longest run of days with less than 1 mm precipitation separately in each calendar year. Its mean describes typical annual exposure. Its SD describes how much the length of that spell varies among years. Neither tells us when the spell happens. Spells are bounded by calendar years in this analysis.

The 51 GeoTIFFs include annual and seasonal summaries, extremes, threshold counts, interannual variation and sensitivity checks. A frost day has minimum temperature below 0 °C. Other measures include hottest day, coldest night, summer days above 25 °C, annual precipitation, wettest day and dry-spell duration. Report precipitation SD in mm alongside the coefficient of variation. Separate year-to-year spread at a site, spatial differences among sites, uncertainty from sampling years and disagreement among climate products.

## What we have found

### 1. Similar means can conceal different exposures

Among 10,252 cells averaging 850 to under 860 mm precipitation annually, the central 90% of local SDs of the longest annual dry spell ranged from 4.68 to 7.86 days. Among 7,282 cells averaging 10.5 to under 10.6 °C, the corresponding range of frost-day count SD was 14.46 to 18.85 days.

Across cells, the spatial rank correlation between annual precipitation and dry-spell SD was 0.06. Mean temperature and temperature SD were strongly associated (−0.87). Including both in an ecological model may add little independent information in some settings. Matching a single mean does not control geography, land cover or other climate variables. Neighbouring cells share weather and inputs.

### 2. Tracking years, estimating absolute exposure and reproducing variability are different tests

These are medians across eligible KNMI stations over 1990–2019. Bias is the station mean of CHELSA minus KNMI, r is the within-station Pearson correlation across years, and the SD ratio is CHELSA SD divided by observed SD. Each column has its own median.

| Annual quantity | Stations | Bias | Temporal r | SD ratio |
|---|---:|---:|---:|---:|
| Mean air temperature | 31 | +0.17 °C | 0.99 | 0.97 |
| Hottest day | 31 | −1.91 °C | 0.90 | 0.98 |
| Frost days | 31 | −11.93 days | 0.94 | 1.05 |
| Precipitation total | 29 | +53.57 mm | 0.94 | 0.97 |
| Longest dry spell | 29 | −2.93 days | 0.75 | 0.88 |
| Wettest day | 29 | −9.04 mm | 0.49 | 0.58 |

CHELSA tracks relatively cold years well while undercounting frost days. It estimates higher annual precipitation while underestimating the wettest day and much of its variability. Near the coast, the median annual frost bias was −16.54 days versus −10.61 inland using a 20 km boundary. This descriptive difference warrants further investigation.

### 3. A good frost count can coexist with a poor last-frost date

At the same 30 stations and in matched January–June periods, median temporal r was **0.95 for frost counts and 0.23 for the date of the final frost**. The final frost was 16.4 days early at the median station, with a median RMSE of 24.3 days. One missed cold night can shift the date by weeks with little effect on the count.

Dates are offsets from 1 March to handle leap years. Eleven of 863 otherwise eligible station-years at 31 sites had frost in observations and none in CHELSA. We count those misses separately. Date correlations require a frost in both records and at least 20 paired years per station. The date describes exposure retrospectively. It is not necessarily a cue available to an organism deciding when to act.

This distinction is central to the project. A study of annual cold exposure and one of frost after leaf-out could reach very different judgments about the same temperature product. A biological test would need actual or independently validated leaf-out dates and a defensible damage threshold.

### 4. Much of the frost deficit is already visible at the ERA5 scale

For each matched station and year we calculate the exposure independently in KNMI, ERA5 and CHELSA. The signed difference CHELSA − KNMI equals (ERA5 − KNMI) + (CHELSA − ERA5). The second component includes spatial processing, corrections and differences in timing. This decomposition alone cannot identify a causal effect of the downscaling algorithm. Absolute error, correlation and SD require separate comparisons.

The frozen Session 1 analysis covers 1990–2006 and 2017–2019 for minima. Across 586 complete station-years at 35 sites, using bilinear ERA5 sampling and midnight UTC, ERA5 averaged 12.63 fewer frost days per year than KNMI and CHELSA 12.81 fewer. These are equally weighted averages of station means over a different sample from the 30-year medians above.

In a balanced panel of 12 stations over those 20 springs, the two grids agreed on the exact final frost date in 229 of 240 station-years. ERA5 matched KNMI exactly in 68 cases and CHELSA in 70. Agreement between products with shared inputs can give false reassurance.

We tested nearest and bilinear sampling and alternative day boundaries. Across all 20 years, the closest ERA5 match to CHELSA minima was obtained by grouping hourly intervals ending at 00 through 23 UTC on the labelled day. The first interval therefore begins at 23 UTC on the previous day. The published 06–06 UTC definition gave a different result. Changing the boundary reverses the sign of the small average difference in frost counts between products. Agreement with CHELSA and skill against observations must be evaluated separately.

The three-year 2017–2019 comparison suggests a different pattern for dry spells. Under midnight bilinear matching, mean annual dry-spell bias was −7.23 days for ERA5 and −4.07 for CHELSA. This is preliminary. CHELSA precipitation includes GPCC correction and three years cannot establish long-term skill.

### 5. How reliable are the spatial patterns?

Changing the dry threshold from 0.5 to 1 to 2 mm changed the median typical annual longest dry spell from 15.1 to 18.5 to 23.3 days. Removing a linear trend reduced the median SD of annual mean temperature from 0.670 to 0.625 °C. Winter temperature SD was 1.58 °C versus 0.79 °C in summer.

For 666 sampled cells we resampled annual records 2,000 times with common circular year blocks across sites. With three-year blocks, the median width of the central 95% resampled range was 4.44 days for dry-spell SD and 9.04 days for frost-day SD. These ranges show sensitivity to the sampled years. To determine whether two locations can be distinguished, estimate their paired difference in each resample. Pointwise ranges cannot answer that question. Trends and the circular treatment of years also limit interpretation.

## Current status and next research decisions

The 30-year CHELSA baseline, station validation and maps are complete. Session 2 has secured hourly air temperature and an alternative total-precipitation series for the missing years through Copernicus cloud access. The alternative precipitation field changed the 1 mm classification in 2 of 7,980 January 2017 cell-days compared with integrated forecast rates. Keep the sources distinct. Additional forecast minima and maxima are downloading. The extended analysis remains pending. The 20-year results above are the published comparison.

The next validation should ask whether downscaling improves local contrasts within the same coarse ERA5 cell. Compare nearby station pairs with common years, report the observed difference and the difference estimated by each product, and quantify uncertainty using paired years. Check how many genuinely informative pairs the Dutch network supports before drawing conclusions about fine spatial detail. If support is weak, consider a denser network or a second region with contrasting terrain.

A second direction is product sensitivity. Candidates include KNMI grids, EMO-1, E-OBS, KNMI gauge-adjusted radar for rainfall, CERRA and other downscaled products. WorldClim historical monthly weather can inform annual and seasonal comparisons. Monthly data cannot recover daily spell sequences or frost dates. Compare common periods, common spatial support and consistent day definitions, alongside native-resolution results. Shared stations and forcing make product disagreement an incomplete measure of uncertainty. These alternatives have been reviewed, with comparison downloads deferred.

A third direction is to test one biological application. For example, compare frost after an observed spring transition or the probability of finding a sufficiently long uninterrupted interval inside a season. Define exposure, timing flexibility and failure criteria with a domain expert. Compare fixed calendar windows with windows that move between years. Keep the application separate from any untested claim about fitness.

## What I would like ChatGPT to challenge

1. Which is the strongest research contribution here, a validated set of exposure layers, a test of the added value of downscaling, or a demonstration that climate product choice changes an ecological inference?
2. What design would establish whether fine-scale spatial differences are real when the station network is sparse, sites share weather and some observations may enter the products?
3. How can we distinguish predictable geographical patterns in variability from differences caused by sampling only 30 years? What paired comparisons or independent checks would be most convincing?
4. How should we handle years with no frost, missed events and false alarms so that restricting date comparisons to paired events does not conceal failure?
5. Which single ecological application would best connect the results to the thesis while requiring the fewest unsupported assumptions?
6. What result would falsify the claim that downscaling adds useful ecological information? What minimum evidence would justify extending the analysis beyond the Netherlands?

Please separate established findings from hypotheses, identify the most serious threats to inference, and propose a focused paper with a primary question, a small number of figures and a feasible validation design. Keep the familiar physical variables and statistics unless a new method solves a clearly stated problem.

## Project material

- [Repository and README](https://github.com/NSkyllas/highres-variability/tree/pilot)
- [Three-page illustrated report](https://github.com/NSkyllas/highres-variability/blob/pilot/reports/session-1.pdf)
- [Dutch baseline and validation](https://github.com/NSkyllas/highres-variability/blob/pilot/docs/results.md)
- [ERA5 comparison](https://github.com/NSkyllas/highres-variability/blob/pilot/docs/era5-results.md)
- [Thesis notes](https://github.com/NSkyllas/highres-variability/blob/pilot/docs/thesis-notes.md)
- [Research practice](https://github.com/NSkyllas/highres-variability/blob/pilot/docs/research-practice.md)
