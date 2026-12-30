# Swiss temperature without 2016 · Sessions 7–15

[Illustrated comparison](../reports/highres_report_without-2016_v1_2026-12-22.pdf) · [All recalculated tables](../results/without-2016/) · [The fault](synthesis-a.md#1-the-2016-fault) · [Draft note to the CHELSA authors](note-to-chelsa-authors.md)

**Three conclusions change. CHELSA is no longer clearly worse than ERA5 for year-to-year temperature variability, it no longer loses to a fixed monthly correction, and the bright pattern along Swiss valleys in its autumn variability map disappears. Averages, frost, heat, events and joint conditions stay almost the same.**

CHELSA mountain temperatures are wrong on 107 days from 3 September to 22 December 2016. We removed the whole of 2016 from stations and all products and ran the original scoring code again. The original results are unchanged.

## Which version to use

| Result | Use |
|---|---|
| Swiss temperature, including frost, heat and variability | **Without 2016** |
| Dutch results | Original |
| Rain in both countries | Original |

The recalculated tables also contain Dutch and rain rows. Those results had no visible fault, so keep using the originals.

## What changed

“Middle” means the 19 Swiss stations at 500–999 m. Brackets are 95% intervals.

| Session | Result | Original | Without 2016 | Conclusion |
|---|---|---:|---:|---|
| 7, 8 | Temperature SD, middle, CHELSA (observed 0.61, then 0.62 °C) | 0.75 °C | 0.67 °C | **Changes** |
| 7, 8 | Error in that SD, CHELSA and ERA5 | 0.19 and 0.09 °C | 0.10 and 0.09 °C | **Changes.** About equal |
| 7 | ERA5's advantage in that SD | 0.094 (0.000 to 0.243) °C | 0.004 (−0.003 to 0.012) °C | **Changes.** No clear difference |
| 8 | Warmest tenth of years found, middle, CHELSA | 60% | 67% | **Changes.** Now joint best with AgERA5 |
| 8 extension | Skill between neighbours within 25 km | −0.62 | −0.04 | **Changes.** Same as ERA5, still no skill |
| 8 extension | SD of the difference between neighbours, CHELSA (observed 0.28 °C) | 0.21 °C | 0.08 °C | **Changes.** Local contrast is too weak |
| 9 | SD gain of CHELSA over a fixed correction, middle | −0.122 (−0.312 to 0.003) °C | 0.000 (−0.006 to 0.007) °C | **Changes.** No loss and no gain |
| 9 | Annual error gain over a fixed correction, middle | −0.062 (−0.203 to 0.001) °C | −0.005 (−0.015 to 0.003) °C | Confirms that daily CHELSA adds nothing here |
| 10 | Autumn temperature SD map, highest 5% of land | above 1.85 °C | above 1.34 °C | **Changes** |
| 10 | Annual temperature SD map, highest 5% of land | above 0.89 °C | above 0.81 °C | **Changes** |
| 10 | Rank correlation of that SD with relief, 85 stations | 0.80 | 0.73 | Weaker, still strong |
| 10, 12 | Error in SD after removing the trend, CHELSA (ERA5 0.05 °C) | 0.08 °C | 0.05 °C | **Changes.** Equal to ERA5 |
| 10 | Rating of the annual SD map | Higher error | Higher error | Same |
| 11 | April frost probability, CHELSA minus observed | +7.3 points | +7.5 points | Same |
| 12 | Warmest tenth of years found, all Swiss stations | 65% | 73% | Better |
| 13 | Frost spells detected | 60% | 60% | Same |
| 13 | Heatwaves that were false alarms | 20% | 13% | Better |
| 14 | Hot days in dry spells, CHELSA minus observed | −10.1 days | −10.3 days | Same |
| 14 | Two-week favourable windows, CHELSA minus observed | −33 points | −34 points | Same |
| 15 | CHELSA verdicts, same pairs | – | 23 of 24 the same | Temperature SD becomes “too little data” |
| 15 | CHELSA verdicts, pairs matched again | – | 22 of 24 the same | Swiss 14-day window also moves, from “too little data” to “real but missed” |

The 14-day verdict changes only when pairs are matched again. It was close to a limit, so we do not read it as an effect of the fault. The Dutch verdicts are all unchanged.

**The main message of Session 15 holds.** CHELSA convincingly recovers two Dutch differences and none in Switzerland. Without 2016 there is too little evidence that differences in Swiss temperature SD are lasting, so **7 of 12** Swiss measures show lasting differences on the original pairs, not 8.

## What still holds against CHELSA

Swiss year-to-year temperature variability remains slightly too large (0.67 against 0.62 °C at middle stations), and so does the warming trend (0.45 against 0.34 °C per decade). ERA5 has nearly the same errors, so CHELSA inherits them.

## Maps

New Swiss temperature maps cover the year, seasons and months. They are stored locally in `$HIGHRES_DATA/without-2016/CHE/`, because the originals are local too. [Bands](../results/without-2016/maps-catalogue.csv) · [Old and new values](../results/without-2016/maps.csv) · [Product spread](../results/without-2016/extension-8/maps.csv)

Autumn maps change most. Winter maps leave out December 2016 as well, so they lose two winters.

## Limits

- **2002 is still included.** The same fault affects eight days in November and December 2002. That year was already on our warning list, and the earlier checks without 1991, 2002 and 2007 cover it. Autumn 2002 extremes need the same caution.
- **Not recalculated:** the maps of Sessions 11, 13 and 14, and side checks in Sessions 7 and 8 (official Swiss grids, spatial folds, CHELSA-W5E5). Do not use October maps from Session 11 or late-2016 event dates in Swiss mountains.
- Daily anomaly maps use a normal seasonal cycle that still contains 2016. This has a small effect on other years.
- Removing a year also changes the period, so small differences are not all due to the fault. ERA5 shows how large that effect is.

## Reproduce

```sh
python -m src.highres_variability.without_2016 7 8 8x 9 10 11 13 14 15
python -m src.highres_variability.without_2016_maps
python -m src.highres_variability.without_2016_report
```

`10` also repeats Session 12. New files go to `results/without-2016/` and `$HIGHRES_DATA/without-2016/`.
