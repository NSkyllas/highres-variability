# Synthesis A · Why CHELSA behaves as it does

[Illustrated report](../reports/highres_report_synthesis-a_v1_2026-12-22.pdf) · [Method guide](chelsa-method.md) · [Protocol, written before testing](synthesis-a-protocol.md) · [All tables](../results/synthesis-a/)

**Most CHELSA errors we found were already in ERA5. CHELSA shifts temperature with height and corrects monthly rain, and it changes little else. While testing this we also found a serious fault in the published CHELSA temperatures for mountains, from 3 September to 22 December 2016. It explains about half of the excess Swiss temperature variability we reported earlier.**

The original results of Sessions 1–15 are unchanged. This page explains them and shows how much the fault matters.

## 1. The 2016 fault

CHELSA warms places below the ERA5 surface and cools places above it. At Swiss stations this normally amounts to 5.5 °C per km. On 107 of the 111 days from 3 September to 22 December 2016 it is 12.8 °C per km on average, over twice the normal size. The other four days, 4–6 and 9 September, look normal.

| Mean error, 3 September–22 December | Usual in 2013–2015 and 2017–2019 | 2016 |
|---|---:|---:|
| CHELSA, stations at least 300 m below the ERA5 surface | +0.2 to +0.6 °C | **+6.6 °C** |
| CHELSA, stations at least 300 m above it | −1.1 to −0.2 °C | **−6.0 °C** |
| CHELSA, Netherlands | +0.2 to +0.3 °C | +0.3 °C |
| ERA5, stations at least 300 m below its surface | −4.3 to −3.8 °C | −4.0 °C |

**It is in the published files.** We read the originals again from the CHELSA server, and they match our copies. On 15 October 2016 Visp has 24.4 °C in the file and 11.4 °C at the station.

**It is not only Switzerland.** We read every published mean-temperature file from 25 August to 31 December 2016 in the Alps, Rocky Mountains, Andes, Himalaya and Caucasus. In all five places the same 107 days stand out, with a local temperature pattern 1.6 to 2.2 times its normal size (medians). On the other 22 days it is 0.9 to 1.0 times, and the two groups do not overlap anywhere. This points to a fault in the production of whole daily files. [Daily check](../results/synthesis-a/published-daily.csv)

**The cause is unknown.** Daily mean, minimum and maximum are affected equally. The published lapse rate for 15 October 2016 looks normal, so the problem seems to arise when the height correction is applied. Rain is made by a different step, and we saw no sign of the fault in it.

Eight days between 21 November and 8 December 2002 show the same jump in all five places. [Check](../results/synthesis-a/published-daily-2002.csv) Seven days in January–March 2007 are flagged for the maximum temperature. Those years were already on our warning list. 2016 was not. [All 122 days](../results/synthesis-a/suspect-days.csv)

### What it changes in earlier results

| Result | As reported or repeated with 2016 | Without 2016 | Affected? |
|---|---|---|---|
| Swiss temperature SD, 86 stations (observed 0.61, then 0.62 °C) | 0.73 °C | 0.68 °C | **Yes.** The excess halves. ERA5 has the same 0.68 |
| Error in that SD at 500–999 m (Sessions 7–9) | CHELSA 0.19, ERA5 0.09 °C | CHELSA 0.10, ERA5 0.09 °C | **Yes.** CHELSA is no longer clearly worse than ERA5 |
| Neighbouring Swiss stations in unusual years (Session 8 extension) | Skill −0.70 | −0.07, as in ERA5 | **Yes.** Poor skill becomes no skill |
| Swiss warming per decade (observed 0.33, then 0.34 °C) | 0.50 °C | 0.47 °C | Slightly. ERA5 also gives 0.48 without 2016 |
| Swiss SD map, highest 5% of land (Session 10) | above 0.89 °C | above 0.81 °C | **Yes**, locally. The national median barely moves |
| Mean temperature, frost days, days ≥25 °C | – | Averages over 86 Swiss stations move by at most 0.03 °C or 0.4 days | No |
| Session 15 verdicts, 12 measures in two countries | – | 23 of 24 unchanged | Swiss temperature SD becomes “too little data” |
| Dutch results and all rain results | – | No visible fault | No |

Rows two and three use this project's common station table, so they differ slightly from the original reports. The [version without 2016](without-2016.md) recalculates the affected results of Sessions 7–15 with their original code. Daily event matching, thresholds and maps for autumn 2016 in Switzerland should be treated as unreliable. [Stations](../results/synthesis-a/impact-stations.csv) · [Neighbours](../results/synthesis-a/impact-neighbours.csv) · [Verdicts](../results/synthesis-a/impact-session-15.csv) · [Maps](../results/synthesis-a/impact-maps.csv)

## 2. Does our archive behave like the published method?

Mostly. Three of the five checks missed a limit we had set in advance, two of them narrowly.

| Check | Limit | All years | Without 2016 | Result |
|---|---|---:|---:|---|
| F1 · Same correction for minimum, mean and maximum, on average | ≤0.3 °C apart | 0.07 and 0.02 °C | 0.07 and 0.02 °C | Pass |
| F1 · Same correction day by day (minimum, maximum) | r ≥0.8 | 0.84 and 0.72 | 0.72 and 0.55 | **Fail** |
| F2 · Correction follows height | R² ≥0.9 | 0.87 | 0.87 | **Fail, narrowly** |
| F2 · Size of the correction | 4–8 °C per km | 5.6 | 5.6 | Pass |
| F2 · Almost no correction in the Netherlands | ≤0.3 °C | 0.01–0.06 °C | 0.01–0.06 °C | Pass |
| F3 · Weaker in winter than in April–September | lower | 5.3 and 5.8 | 5.3 and 5.7 | Pass |
| F4 · Same rain days as ERA5 | ≥90% | 96% and 95% | 96% and 95% | Pass |
| F4 · Dry ERA5 days made wet | ≤5% | 0% | 0% | Pass |
| F5 · Rain factor steady within a month, Netherlands | ≤10% | 12% | 11% | **Fail, narrowly** |

Our ERA5 comparison is not CHELSA's exact input. We use another interpolation, possibly other day limits, and the average height around each station. These may explain the misses, but we did not test that. Under our own rule, explanations that need a failed check are not called confirmed below.

## 3. Three tests

**Cold air in valleys · mostly not supported.** We expected valley stations to become too warm on nights when it is colder below than above. We found no such change in CHELSA (−0.2 °C, 95% interval −1.2 to +0.8). Few nights qualify, 1.3% from October to March, so the test is weak. High stations did behave as predicted. On those nights CHELSA minima there are 8.6 °C too cold, against 3.0 °C on other nights. ERA5 shows an even larger change (−7.2 °C against −5.6 °C in CHELSA), so the height correction softens the error and does not cause it. Selecting nights by observed temperature may enlarge these errors. [Table](../results/synthesis-a/valley-cold-air-without-2016.csv)

**Too much variability from year to year · expectation contradicted.** We expected daily lapse rates to cause the excess.

| Stations at least 300 m below the ERA5 surface | Temperature SD, all years | Without 2016 |
|---|---:|---:|
| Observed | 0.59 °C | 0.59 °C |
| CHELSA | 0.85 °C | 0.73 °C |
| ERA5 with a fixed monthly correction | 0.72 °C | 0.72 °C |

The 2016 fault causes about half of the excess here. The rest is in ERA5. Changing lapse rates add almost nothing. Above the ERA5 surface they may help a little. There the yearly correction follows the observed differences (r = 0.39 without 2016) and reduces the error from 0.32 to 0.29 °C. That is only 12 stations, without an interval.

**Dry spells and heavy rain · mostly from ERA5.**

| Per year | Observed | ERA5 | + monthly gauge totals | CHELSA |
|---|---:|---:|---:|---:|
| Dry spells of at least 14 days, Netherlands | 2.8 | 1.8 | 2.0 | 1.9 |
| Dry spells of at least 14 days, Switzerland | 2.7 | 1.0 | 1.3 | 1.2 |
| Wet days, Switzerland | 124 | 188 | 177 | 182 |
| Days with ≥20 mm, Switzerland | 15.3 | 15.0 | 12.0 | 11.8 |
| Total, Switzerland (mm) | 1,227 | 1,561 | 1,369 | 1,369 |

- ERA5 rains too often, so long dry spells are already broken before CHELSA starts.
- The gauge step fixes much of the total by reducing every rain day. It therefore repairs few dry spells and removes about three heavy days a year in Switzerland.
- ERA5 had the right number of heavy Swiss days partly by being too wet overall.
- The last step adds 4 wet days in the Netherlands and 5 in Switzerland. We expected almost none in the Netherlands, so terrain is not the whole reason.

## 4. Session by session

**Confirmed** means a check or test here supports the explanation. **Consistent** means the method predicts it but our evidence does not settle it.

| Session | What we found | Why | Label |
|---|---|---|---|
| [1](results.md), [2](session-2.md) | Dutch temperature is accurate, with too few frost days | Flat land gets almost no height correction, so CHELSA repeats ERA5, including its missing frosts | Confirmed |
| [2](session-2.md) | One wrong date, 9 March 2007, spoils the coldest night | Faulty published data. The normal method would not produce it | Not explained by the method |
| [2](session-2.md) | Wettest days are too weak | Already weak in ERA5. The gauge step works on monthly totals | Confirmed |
| [3](session-3.md) | Some local contrast in annual rain, none in dry spells | Gauges adjust monthly totals and leave the rain days of ERA5 | Consistent |
| [3 extension](session-3-extension.md) | Dutch CHELSA and interpolated ERA5 temperatures differ by 0.02 °C | The height correction is tiny there | Confirmed |
| [4](session-4.md) | Frost-free season about a month too long in both products | Inherited from ERA5 | Confirmed for frost counts, consistent for dates |
| [5](session-5.md) | Rain falls on too many days | ERA5 drizzle is kept | Confirmed |
| [6](session-6.md) | Station network audit | No product involved | Not applicable |
| [7](session-7.md) | Swiss averages improve greatly, variability does not | The height correction fixes averages. Half of the excess variability is the 2016 fault and the rest is in ERA5 | Average: consistent. Variability: not explained by the method |
| [8](session-8.md), [extension](session-8-extension.md) | CHELSA is best for mean temperature, worst for its variability, and poor between neighbours | As above. Poor neighbour skill is mostly the 2016 fault | Not explained by the method |
| [9](session-9.md) | A fixed monthly correction does as well as daily CHELSA for temperature, while daily CHELSA helps for rain | Changing lapse rates add little. The gauge step corrects each month separately | Confirmed for temperature, consistent for rain |
| [10](session-10.md) | Swiss temperature variability is high in rugged terrain | Part of the pattern is the 2016 fault, which grows with height difference | Not explained by the method |
| [11](session-11.md) | April frost too rare in the Netherlands, too common in Switzerland | Dutch error from ERA5. In Switzerland one lapse rate also serves the minimum | Dutch: confirmed for frost counts. Swiss: consistent |
| [12](session-12.md) | Warm years are found, very wet days are not | The sequence of years comes from ERA5, and heavy local rain is not resolved | Consistent |
| [13](session-13.md) | Dry spells end too early, heavy rain is missed | ERA5 rains too often. The gauge step then lowers heavy days in Switzerland | Confirmed |
| [14](session-14.md) | Two-week windows are missed because of rain, late frost because of minima | Same rain and frost errors, already in ERA5 | Confirmed for rain, consistent for frost |
| [15](session-15.md) | In the Netherlands ERA5 does as well as CHELSA. Few Swiss contrasts are recovered | CHELSA adds height and wind effects. Soil, shelter, lakes and cold pools add nothing | Dutch: confirmed. Swiss: consistent |

## 5. Text for the paper's discussion

> CHELSA Daily v2.1 adjusts ERA5 temperature with one daily lapse rate, derived between 850 and 950 hPa, and distributes ERA5 precipitation with a wind-dependent terrain factor before a monthly gauge correction (Karger et al., 2017, 2021, 2023). The method therefore improves long-term means where the terrain departs from the ERA5 surface, but it has little scope to change the sequence of days. Our station comparison agrees. The shortfall in long dry spells was already present in ERA5 (1.0 against 2.7 spells of at least 14 days per year in Switzerland) and changed little in CHELSA (1.2). Replacing the varying temperature correction with a fixed monthly one gave nearly the same interannual variability once 2016 was excluded. The authors have noted that a mean lapse rate is unsuited to nocturnal inversions and that convective precipitation is not resolved. We also identified implausible temperatures in mountains from 3 September to 22 December 2016, which inflated estimates of interannual variability.

References are listed [here](references.md#chelsa).

## 6. Limits

- We read the code and compared its predictions with data. We did not run the model, and the released code may differ from the version that made our files.
- The gauge step is known only from the model page.
- ERA5, CHELSA and stations share some observations, and a station does not represent a whole grid cell.
- Everything shown “without 2016” was added after we found the fault. The planned results with all years are in the same folder.

## Reproduce

```sh
python -m src.highres_variability.synthesis_a
python -m src.highres_variability.synthesis_a_impact
python -m src.highres_variability.synthesis_a_remote
python -m src.highres_variability.synthesis_a_report
```
