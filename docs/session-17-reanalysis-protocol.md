# Session 17, Part B protocol · How uncertain is ERA5 itself?

Added at the maintainer's request on 22 December 2026, after Part A's labels were scored but before any other reanalysis was compared with the stations. ERA5's own errors were therefore known; those of the others were not. Changes after scoring are listed at the end.

## Question

CHELSA, ERA5-Land, AgERA5 and TerraClimate all start from ERA5. How different would the answers be with another reanalysis underneath, and which errors belong to ERA5 rather than to coarse weather models in general?

## Global reanalyses and choice

| Reanalysis | Producer | Grid here | Choice |
|---|---|---|---|
| ERA5 | ECMWF | 0.25° | Reference |
| **MERRA-2** | NASA | 0.5° × 0.625° | Used. Daily UTC values from [NASA POWER](https://power.larc.nasa.gov/) |
| **JRA-3Q** | Japan Meteorological Agency | 0.375° | Used. Hourly extremes and rain from [NCAR](https://gdex.ucar.edu/datasets/d640000/) |
| **ERA5 ensemble** | ECMWF | 0.5°, 10 members, 3-hourly | Used for nine years: 1990, 1993, 1996, 1999, 2003, 2006, 2009, 2012, 2015 |
| CFSR and CFSv2 | NCEP | 0.3–0.5°, then 0.2° | Left out. The system and grid change in 2011, and only whole global files are offered, far above 5 GB |
| CRA-40 | China Meteorological Administration | about 34 km | Left out. Ends in 2018 and needs a registered account |
| 20CRv3 | NOAA | about 75 km | Left out. Uses only surface observations and ends before 2019 |

**They are not independent.** All three use largely the same satellites, balloons and surface pressure. Agreement does not prove they are right, so their spread is a lower bound on uncertainty. MERRA-2's rain is not pure model rain: it is adjusted to gauges, fully at 42.5° N and fading to nothing at 62.5° N.

## Treatment

- Same stations, years and measures as Part A. Every series is interpolated to the station between the four nearest cells and uses 00–24 UTC days, as ERA5 was.
- **Raw.** Each reanalysis as delivered.
- **Same height.** Temperatures moved to station height with one rate, 6.5 °C per km, from each model's own surface height. This keeps coarse terrain from counting as weather uncertainty.
- **CHELSA's foundation replaced.** The fixed-step series of Part A (monthly height slopes, CHELSA's monthly rain totals on the reanalysis's days) is rebuilt on MERRA-2 and JRA-3Q. It is a diagnostic and not a product. It shows how much of the choice survives the kind of processing CHELSA applies.

## Results to report

For each measure and region:

1. Error and bias of each reanalysis at the same height, and paired differences from ERA5 with 2,000 resamples of station blocks.
2. **Foundation spread.** The range of the three regional means, raw, at the same height and after replacing the foundation. Compared with the range among the four ERA5-based products and with their shared error.
3. **Whose error is it?** *Common* when all three err in the same direction and the smallest error is at least half of ERA5's. *Specific to ERA5* when ERA5's error is at least twice the average absolute error of the other two. *Mixed* otherwise. Not judged when ERA5's error is below the half 95% range from station sampling.
4. Correlation of yearly departures with stations.
5. **ERA5's own ensemble.** The SD among members of the regional mean and of station values, against the foundation spread and ERA5's actual error in the same nine years. ECMWF states that the ensemble covers random and not systematic errors and is generally too narrow. Three-hourly rain and the coarser grid make its level differ from ERA5's, so only the spread is used.

## Predictions

| | Prediction | Why | It holds if |
|---|---|---|---|
| R1 | Too many wet days and too few long dry spells are common to all three | Coarse models spread rain over cells | Same sign for all three in all four regions |
| R2 | ERA5 follows yearly temperature best | It uses station temperatures in its land analysis and has the finest grid. MERRA-2 does not use them | Highest mean correlation in each region |
| R3 | All three weaken the wettest day, MERRA-2 most | Coarsest grid | Negative in all regions, and largest for MERRA-2 in at least three |
| R4 | The four ERA5-based products hide the foundation's uncertainty | They share one source | Same-height range among reanalyses larger than the range among the four products in at least two-thirds of cases |
| R5 | CHELSA's processing removes most of the choice for averages but not for dry spells | Height and monthly totals are fixed, days are not | Range of average temperature falls by at least half from raw to replaced foundation in Switzerland and France, and that of 14-day dry spells by less than half |
| R6 | ERA5's ensemble is far too narrow as an error estimate | It leaves out systematic error | Member SD of the regional mean below a third of ERA5's absolute error in at least 80% of cases |

## Changes and deviations

**Before scoring, 22 December 2026**

- **13 of the 17 measures.** Temperature SD, daily temperature change, frost after warming and the 14-day window need a daily mean, which was not downloaded for JRA-3Q. They are left out for all three reanalyses.
- **Average temperature** is the midpoint of daily minimum and maximum, for stations and products alike.
- **Interim look at MERRA-2.** At the maintainer's request, ERA5 and MERRA-2 are compared before JRA-3Q and the ensemble have arrived. It uses the same code, and its tables end in `-interim`. No rule or prediction changes because of what it shows. With two reanalyses the range is that of a pair, and "whose error is it?" cannot be answered. Predictions R1–R6 are judged only when all data are in.

**After the interim look at MERRA-2, before calculating what follows, 22 December 2026**

The maintainer asked for a simple comparison: how far products and reanalyses are off, how uncertain that is, whose error it is, and whether CHELSA would improve on another reanalysis. Mechanisms of the reanalyses are not analysed further. ERA5's and CHELSA's average errors, and the interim MERRA-2 scores, were already known when these rules were written. The assignment is therefore descriptive and not a test. The Japanese results are not known yet.

*Whose error?* Compare the average station error of ERA5 as delivered with that of CHELSA, at the same stations and years, with 2,000 resamples of station blocks. This is done for the amount and for departures by year.

| Label | Rule |
|---|---|
| **Small error** | Amount only: CHELSA's average station error is at most 10% of the observed value (0.5 °C for temperature) |
| **Added by CHELSA** | CHELSA's error is larger, with an interval above zero. Or its average error has the opposite sign to ERA5's and exceeds the station sampling uncertainty |
| **ERA5's, partly repaired** | CHELSA's error is smaller, with an interval below zero |
| **ERA5's, passed on** | No clear difference |

*Would another foundation help?* Compare the rebuilt series on another reanalysis with the same series on ERA5. It is **better** or **worse** when the interval of the difference excludes zero and the error changes by at least 10%. Otherwise it makes **no clear difference**. Yearly and monthly rain totals cannot be tested, because the rebuilt series takes them from CHELSA. The rebuilt series imitates CHELSA without its daily lapse rates and daily wind effects. Its distance from the real CHELSA on ERA5 is reported beside the result.

The 10% limits are judgements by the agent, for the maintainer to accept or change.

**Narrowed by the maintainer, 22 December 2026**

The test of CHELSA on another reanalysis is withdrawn, after an interim look at MERRA-2 only. Its table is removed, and prediction R5 is no longer judged. The history keeps both. What such a product might look like is left for discussion, without a calculation.

Part B now compares the reanalyses with each other and with the stations, at station height. For each measure and region it reports:

- the difference between each pair, with 2,000 resamples of station blocks;
- how closely their yearly ups and downs agree;
- their range in the regional average, beside the uncertainty from the choice of stations;
- **what the range misses**: the typical difference between reanalyses divided by their typical error, the share of stations whose observed value lies within their range, and the share where all err to the same side.

The error assignment between ERA5 and CHELSA stays, and so does ERA5's own ensemble.

**ERA5's ensemble left out, 22 December 2026.** The maintainer cancelled this download before any file arrived. Part B uses ERA5, MERRA-2 and JRA-3Q only. Prediction R6 and result 5 are withdrawn and were never scored.

**A first complete comparison without 2019, 22 December 2026.** Written before any Japanese score was calculated. December 2019 of JRA-3Q is late because the server limits requests. At the maintainer's request the comparison starts without it. The year 2019 is left out for the stations and all three reanalyses alike, and tables end in `-to-2018`. The range among the four ERA5-based products still comes from Part A, which includes 2019. Everything is repeated with 2019 when the files arrive. Rules and predictions R1–R4 stay the same.

**Repeated with 2019, 22 December 2026.** All JRA-3Q files arrived. The owner of the error stays the same in all 52 cases. Prediction R2 now fails in two regions (Switzerland and Germany) instead of three, with differences in correlation of at most 0.007. The interim tables and those without 2019 are removed, and the history keeps them.
