# Parameter register · Session 17

Every limit or choice that can change a Session 17 result. The text under *In code* must appear in that file, and a test checks this. *Anchor* is a source, our data, or a judgement. Earlier sessions keep their choices in their own guides.

Counts of changed answers come from [`limits.csv`](../results/session-17/limits.csv). They were calculated after the results were known.

| Choice | Value | File | In code | Anchor | Tested, and what changed |
|---|---|---|---|---|---|
| Year left out | 2016 | `sixteen.py` | `FAULT` | Our data: [fault in CHELSA](without-2016.md) | With 2016, errors barely change ([Session 16](session-16.md#6-limits)) |
| Years left out in the check | 1991, 2002, 2007 | `sixteen.py` | `FLAGGED` | Our data: flagged days in earlier sessions | They are the check: 3 of 47 error sizes change, counting the station check too |
| Shifted stations | Sudden shift of at least 0.5 °C | `sixteen.py` | `.abs() >= 0.5` | Judgement | Results repeated without these stations |
| Least evidence | 20 stations and 8 blocks | `seventeen.py` | `len(np.unique(block)) < 8` | Judgement | Not tested |
| Least years | 20 per station | `sixteen.py` | `good.sum(1) < 20` | Judgement | Not tested |
| Station blocks | 50 km | `sixteen.py` | `, 50)` | Judgement: nearby stations share weather | Not tested |
| Uncertainty interval | 95%, 2,000 resamples | `seventeen.py` | `CI = [0.025, 0.975]` | Convention | Not tested |
| Small and moderate error | 0.5 and 1 times the normal variation between years | `seventeen.py` | `SMALL, LARGE = 0.5, 1.0` | Scale from the thesis (pp. 84–91), limits are a judgement agreed with the maintainer | 0.4 or 0.6 changes 2–3 of 47. 0.8 or 1.2 changes 6–8 |
| Good match between years | Correlation of at least 0.7 | `seventeen.py` | `cor >= 0.7` | Judgement: about half of the variation shared | 0.6 or 0.8 changes 24–28 of 212 |
| Hot-day limit of a place | Hottest 1 in 10 days, April–September | `seventeen.py` | `np.nanquantile(x[..., warm], 0.9, axis=-1)` | Judgement | Not tested |
| Hot-day and heavy-rain limits, iteration 2 | 95th percentile of daily maximum, and of daily precipitation on all days, both April–September (from 30 December 2026; all days rather than wet days since interaction I1) | `core.py` | `np.nanpercentile(x[:, :, 2][..., sel], q, axis=-1)` | Judgement agreed with the maintainer: one rule for both; 30 years cannot support a monthly 99th | 90th and 99th percentiles, and the whole year, as sensitivity |
| Scale of the limits' errors, iteration 2 | The limit's own SD between years at the station (percentile within each year; at least 20 years) | `core.py` | `np.nanstd(per_year, -1, ddof=1)` | Judgement agreed with the maintainer, 30 December 2026: the SD of the hottest or wettest day did not fit a limit of about 11 mm | Previous rule (SD of TXx and Rx1day) gave the precipitation limit 0.0–0.2 |
| Fixed hot day | 25 °C | `seventeen.py` | `np.full(q.shape, 25.0)` | Convention: a “summer day” in climate statistics | Compared with the local limit |
| Hot spell | 5 days | `seventeen.py` | `at least five days` | Judgement | Not tested |
| Strength of the monthly model's penalty | 0.1 | `seventeen_monthly.py` | `penalty=0.1` | Judgement | Not tested. A model with 8 values instead of 36 was tested |
| Monthly data needed or enough | Below 50%, above 80% explained | `seventeen_checks.py` | `need(0.5, 0.8)` | Judgement | Other limits change 6–16 of 117 |
| Seasons | Three months, December with January and February of the same year | `seventeen_seasonal.py` | `[[11, 0, 1], [2, 3, 4], [5, 6, 7], [8, 9, 10]]` | Convention, kept within the calendar year like the measures | Not tested |
| Height correction of the reanalyses | 6.5 °C per km | `seventeen_reanalysis.py` | `RATE = 0.0065` | Source: standard atmosphere | Without it, 6 of 52 owners of errors change |
| Error shared by all reanalyses | Same direction, and the smallest at least half of ERA5's | `seventeen_reanalysis.py` | `share=0.5` | Judgement | 0.4 or 0.6 changes 2–4 of 52 |
| Error of ERA5 alone | At least twice the others' average | `seventeen_reanalysis.py` | `times=2` | Judgement | 1.5 or 3 changes 1–4 of 52 |
| Distance to a KNMI map cell | At most 3 km | `seventeen_reference.py` | `distance > 3` | Judgement: keeps the cell local | Not tested |
