# Session 15 · What do averages hide, and can products find it?

Why? Read the [explanation from the CHELSA method](synthesis-a.md#4-session-by-session). Swiss temperature results here include a [2016 fault in CHELSA](synthesis-a.md#1-the-2016-fault). Use the [version without 2016](without-2016.md) for those.

[Seven-page report](../reports/highres_report_session15_v1_2026-12-22.pdf) · [Protocol, written before scoring](session-15-protocol.md) · [Product scores](../results/session-15/scores.csv) · [Observed differences](../results/session-15/real.csv) · [Map guidance](../results/session-15/map-guidance.csv)

**Places with nearly the same average temperature and rainfall do differ in lasting ways. We could show this for 6 of 12 measures in the Netherlands and 8 of 12 in Switzerland. CHELSA convincingly recovers two of those six Dutch differences, warm days and hot, dry days, and none of the eight Swiss ones.** Results describe climate exposure. No product was corrected.

A pair differs by at most 0.5 °C in observed mean temperature and 5% in rainfall over at least 20 shared years. That gives 88 Dutch and 84 Swiss [pairs](../results/session-15/pairs.csv), but only 12 and 23 that share no station.

## 1. Which differences are real?

A lasting difference should return when we measure it again, so we compared odd with even years.

| Measure | Netherlands: typical difference | Lasting? | Switzerland: typical difference | Lasting? |
|---|---:|---|---:|---|
| Temperature SD | 0.02 °C | Not shown | 0.05 °C | Yes, borderline |
| Rainfall SD | 15 mm | Not shown | 23 mm | Yes |
| Daily temperature change | 0.10 °C | Yes | 0.12 °C | Yes |
| Frost days | 9.5 | Yes | 9.5 | Yes |
| Days ≥25 °C | 5.5 | Yes | 4.6 | Yes |
| Wettest day | 2.8 mm | Not shown | 2.3 mm | Too little data |
| Longest dry spell | 1.3 days | Too little data | 0.9 days | Yes |
| 7-day dry spells reaching 14 | 2 points | Not shown | 2 points | Too little data |
| Longest frost spell | 0.8 days | Yes | 2.0 days | Yes |
| Frost after warming | 12 points | Yes | 4 points | Not shown |
| Hot, dry days | 3.3 | Yes | 2.8 | Yes |
| 14-day window | 8 points | Not shown | 8 points | Too little data |

Typical means the median absolute difference. “Not shown” carries the protocol label *mostly noise*: the differences occurred, but did not repeat reliably. A map can still describe 1990–2019 correctly there. A small contrast on it should not be read as a lasting feature of the place.

**Example.** De Kooy and Gilze-Rijen differ by 0.1 °C and 2.5% rain. De Kooy has 35 frost days and 10 warm days a year. Gilze-Rijen has 58 and 34.

## 2. How much do averages explain?

We predicted each measure from observed mean temperature and rainfall at stations whose 50 km block was [left out](../results/session-15/averages.csv).

- **Netherlands.** Stations span only 1.3 °C. Averages leave 59% of the lasting variation in frost days unexplained, 72% for warm days, 81% for hot, dry days and 90% for daily temperature change.
- **Switzerland.** Stations span 18 °C. Averages explain 95% of the variation in frost days and 89% in warm days. They explain nothing about the longest dry spell and half of daily temperature change.

Similar-average Swiss pairs differ by [a fifth](../results/session-15/similar-vs-all.csv) as many frost days as Swiss pairs in general. Dutch similar pairs differ about as much as any Dutch pair. **What averages hide therefore depends on the gradient studied.** Along a mountain slope they capture most of frost and heat. Across lowland they miss much of it.

## 3. Do products recover the differences?

A product adds information only if its error is smaller than the error from averages.

| Lasting difference | CHELSA direction right | Error, CHELSA | Error, averages | CHELSA verdict |
|---|---:|---:|---:|---|
| NL warm days | 93% | 2.8 | 9.2 | Recovered |
| NL hot, dry days | 89% | 2.3 | 5.4 | Recovered |
| NL frost days | 80% | 8.5 | 10.9 | Uncertain |
| NL daily temperature change | 93% | 0.12 °C | 0.15 °C | Uncertain, contrasts 1.6 times too large |
| NL frost after warming | 57% | 15 points | 18 points | Uncertain, contrasts far too small |
| NL longest frost spell | 75% | 2.0 | 1.1 | Missed, contrasts twice too large |
| CH warm days | 80% | 7.4 | 8.6 | Uncertain |
| CH hot, dry days | 73% | 4.0 | 4.7 | Uncertain |
| CH rainfall SD | 75% | 30 mm | 40 mm | Uncertain |
| CH daily temperature change | 52% | 0.20 °C | 0.20 °C | Uncertain, no better than guessing the direction |
| CH longest dry spell | 48% | 2.2 | 2.2 | Uncertain, no better than guessing the direction |
| CH frost days | 57% | 18.4 | 11.4 | Missed |
| CH longest frost spell | 60% | 9.6 | 6.0 | Missed |
| CH temperature SD | 54% | 0.14 °C | 0.07 °C | Missed |

Errors are root mean squares, in days unless stated.

- **Other products.** ERA5 and AgERA5 recover the same two Dutch measures and ERA5-Land also recovers daily temperature change. No product recovers a Swiss measure.
- **E-OBS** recovers all six Dutch differences, probably because it uses these stations. This is not independent evidence. It recovers none in Switzerland.
- **Dutch robustness.** De Kooy supplies many of the largest contrasts. [Without it](../results/session-15/exploratory-leave-one-out.csv) both recovered measures still have about half the error of the averages. They also hold for the 12 pairs without shared stations (p at most 0.005).

## 4. Do products find the difference in the right years?

[Mostly no](../results/session-15/timing.csv). The correlation of yearly CHELSA and observed differences is 0.21 for Dutch frost days, 0.44 for warm days and 0.33 for hot, dry days. Swiss values are 0.13 to 0.22 for these. Rainfall SD is the exception, where yearly totals reach 0.67 and 0.57. Products can know which place is usually warmer in summer without knowing in which years the gap widens.

## 5. Why do Swiss frost contrasts fail?

These checks were added after seeing the scores and are exploratory.

- **Products misplace the averages first.** Only 25% of the Swiss pairs are still similar by our rule in CHELSA, and 19% in ERA5. In the Netherlands CHELSA keeps 81%.
- About [68% of CHELSA's error](../results/session-15/exploratory-average-error.csv) in Swiss frost contrasts goes together with its error in the mean temperature contrast. For ERA5 it is 93%.
- **CHELSA does improve on ERA5 here.** Its [error](../results/session-15/exploratory-chelsa-era5.csv) falls from 42 to 18 frost days and from 13 to 7 warm days (adjusted p 0.04 and 0.01). The improvement is real, but not enough to beat observed averages. In the Netherlands we found no measure where CHELSA is clearly better than ERA5.

## 6. How often are events detected by chance?

This closes an open item from [Session 13](session-13.md). We moved product years while keeping the calendar day.

| Event | NL: CHELSA detection | NL: by chance | CH: CHELSA detection | CH: by chance |
|---|---:|---:|---:|---:|
| Dry spell | 79% | 59% | 75% | 61% |
| Wet spell | 79% | 48% | 76% | 52% |
| Frost spell | 61% | 29% | 60% | 42% |
| Warm spell | 63% | 20% | 61% | 33% |
| Heatwave | 43% | 8% | 40% | 16% |
| Day of at least 20 mm | 30% | 1% | 44% | 5% |

**High detection of dry and wet spells is largely expected.** The 30% for Dutch heavy rain looks poor but lies far above chance. [All products](../results/session-15/event-chance.csv) are listed. Detection here pools events over stations with all four variables complete, so it can differ slightly from Session 13.

## 7. Which maps can compare similar places?

| CHELSA map | Netherlands | Switzerland |
|---|---|---|
| Warm days, hot and dry days | Supported for contrasts across the country | Check against stations |
| Frost days, daily temperature change | Check against stations | Do not use for frost. Direction is a guess for daily change |
| Longest frost spell | Do not use | Do not use |
| Frost after warming | Check against stations | No lasting difference shown |
| Rainfall SD | No lasting difference shown | Check against stations |
| Temperature SD | No lasting difference shown | Do not use |
| Dry spells, wettest day, 14-day windows | Untested or not lasting | Untested, or direction is a guess |

This concerns places with nearly equal averages. Swiss maps can still show large changes from valley to summit. “Supported” concerns contrasts. Absolute counts remain too low.

**Nearby places are less certain.** Only 22 Dutch and 27 Swiss pairs lie within 50 km. There CHELSA still ranks Dutch warm days (0.89) and hot, dry days (0.84) well, but neither passes the adjusted test.

## 8. Extension · Pairs across the two countries

The main results use pairs within one country. This extension joins one Dutch and one Swiss station under the same rule. Its [rules](session-15-protocol.md#cross-country-extension--written-before-scoring) were fixed before counting pairs but after the main results were known.

**Only [17 pairs](../results/session-15/cross-country-pairs.csv) qualify, with three Swiss stations (Basel, Chur and Payerne) and three pairs that share no station. By our protocol every measure is therefore *too little data*.** The looser tolerance (1 °C, 10%) gives 76 pairs, 12 Swiss stations and 9 separate pairs. Read the numbers as an illustration.

| [Swiss minus Dutch](../results/session-15/cross-country-split.csv) | Stations, 17 pairs | CHELSA | Stations, 76 pairs | CHELSA |
|---|---:|---:|---:|---:|
| Warm days | +32 | +28 | +29 | +25 |
| Frost days | +24 | +50 | +23 | +42 |
| Hot, dry days | +9 | 0 | +9 | 0 |
| Longest frost spell (days) | +7 | +11 | +6 | +9 |
| Wettest day (mm) | +8 | +4 | +8 | +4 |
| Years with a 14-day window (points) | −23 | −49 | −15 | −43 |

- **Similar annual averages did not mean similar climates.** The Swiss sites have [winters](../results/session-15/cross-country-seasons.csv) 1.9 °C colder and summers 1.7 °C warmer, which cancel over the year. Matching on summer averages leaves no pair and matching on spring averages leaves three.
- **The contrasts are much larger than within a country.** All 17 pairs have more warm days and more frost days on the Swiss side. The typical within-country pair differs by about 5 and 9.5.
- **CHELSA recovers the warm-day contrast.** With 76 pairs it passes the full test, with an error of 6 days against 31 from averages. It also ranks individual pairs well once the mean country difference is removed (0.91).
- **CHELSA misses the hot, dry contrast completely.** Stations show nine more such days in Switzerland and CHELSA none, although this map recovered contrasts within the Netherlands. Its Swiss dry spells are too short (Session 13). **A map that supports comparison within one country can fail between countries.**
- **CHELSA exaggerates the frost contrast** by 19 days with 76 pairs (95% interval 5 to 32). With 17 pairs the interval includes zero. ERA5 is much worse because its Swiss grid cells are far too cold at these sites.

With 76 pairs, most of the squared difference in warm days (94%), frost days (74%) and hot, dry days (72%) is one shared country contrast. It is a comparison of two regions, not 76 independent tests. Differences between KNMI and MeteoSwiss instruments, siting or observation times cannot be separated from climate.

## Is there enough evidence for the central claim?

| Claim | Evidence |
|---|---|
| Similar averages can hide lasting differences | Yes, in both countries, for frost, heat, day-to-day change and hot, dry days |
| Averages are a poor guide in general | No. This holds in the Dutch lowland and for Swiss dry spells. Swiss frost and heat follow averages closely |
| Products reveal what averages hide | Only for warm days and hot, dry days in the Netherlands |
| High resolution is what reveals it | Not shown. ERA5 does equally well in the Netherlands. CHELSA beats ERA5 for Swiss frost and warm days without beating the averages |

The claim the evidence supports is narrower than the original: **averages hide ecologically relevant differences, and existing products recover them only for some measures and regions.**

## Limits and checks

- Pairs share stations and sites are few. A failed test means recovery was not demonstrated, and some “uncertain” verdicts may reflect limited data.
- Lasting differences can come from instruments, exposure or station moves as well as climate. The comparison with averages uses observed station records, which a user without stations would not have.
- The protocol was fixed before scoring, but Sessions 5, 7, 12 and 14 had looked at related contrasts. Swiss temperature SD passes the repeatability test only just (adjusted p 0.04998).
- [Sensitivity](../results/session-15/sensitivity-scores.csv). Both Dutch recoveries hold with stricter and looser matching, summer matching and without 1991, 2002 and 2007. With spring matching the adjusted p against averages is 0.08. The three Swiss misses never become recoveries under any rule. Only 4 Swiss pairs differ by at least 200 m in elevation, so that comparison is not possible.
- In 1,000 simulations without lasting differences, the repeatability test passed 5.0% of Dutch and 2.7% of Swiss cases at the 5% level.
- Yearly values for nine measures were recalculated from daily data with separate pandas code for a sample of pairs and matched.

## Reproduction

`~/data/highres/s15/stations.npz` holds yearly values by station, product and year. The scores need the Session 13 station arrays.

```bash
python -m src.highres_variability.fifteen_scores
python -m src.highres_variability.fifteen_explore
python -m src.highres_variability.fifteen_cross
python -m src.highres_variability.fifteen_report
python -m pytest -q
```
