# highres-variability

[**Official 18-session plan and current status**](docs/roadmap.md) · [Analysis architecture](docs/architecture.md)

[**Session 17 what CHELSA can be trusted for (PDF, draft)**](reports/highres_report_session17_v1_2026-12-22.pdf) · [Technical guide (PDF)](reports/highres_guide_session17_v1_2026-12-22.pdf) · [Guide with links](docs/session-17.md) · [Parameters](docs/parameters.md) · [Datasets](docs/datasets.md)

[**Session 16 beyond two countries (PDF)**](reports/highres_report_session16_v1_2026-12-22.pdf) · [Results](docs/session-16.md) · [Tests](results/session-16/transfer-tests.csv)

[**Synthesis A why CHELSA behaves as it does (PDF)**](reports/highres_report_synthesis-a_v1_2026-12-22.pdf) · [Results by session](docs/synthesis-a.md) · [Method guide](docs/chelsa-method.md) · [**Swiss temperature without 2016**](docs/without-2016.md)

[**Session 15 what averages hide (PDF)**](reports/highres_report_session15_v1_2026-12-22.pdf) · [Results and map guidance](docs/session-15.md) · [Scores](results/session-15/scores.csv)

[**Session 14 joint conditions and opportunities (PDF)**](reports/highres_report_session14_v1_2026-12-22.pdf) · [Results and data guide](docs/session-14.md) · [Validation](results/session-14/scores.csv)

[**Session 13 event distributions (PDF)**](reports/highres_report_session13_v1_2026-12-22.pdf) · [Results and data guide](docs/session-13.md) · [Event matching](results/session-13/scores.csv)

[**Session 12 exposure distributions (PDF)**](reports/highres_report_session12_v1_2026-12-21.pdf) · [Results and data guide](docs/session-12.md) · [Map catalogue](results/session-12/catalogue.csv)

[**Session 11 weather distributions (PDF)**](reports/highres_report_session11_v1_2026-12-21.pdf) · [Results and data guide](docs/session-11.md) · [Catalogue](results/session-11/catalogue.csv)

[**Session 10 ecological climate atlas (PDF)**](reports/highres_report_session10_v1_2026-12-21.pdf) · [Results and GIS guide](docs/session-10.md) · [Layer catalogue](results/session-10/catalogue.csv)

[**Session 9 illustrated report (PDF)**](reports/highres_report_session9_v1_2026-12-21.pdf) · [What does daily downscaling add?](docs/session-9.md)

[**Session 8 extension (PDF)**](reports/highres_report_session8-extension_v1_2026-12-21.pdf) · [What does downscaling add?](docs/session-8-extension.md)

[**Session 8 illustrated report (PDF)**](reports/highres_report_session8_v1_2026-12-21.pdf) · [Climate product sensitivity and uncertainty](docs/session-8.md)

[**Session 7 illustrated report (PDF)**](reports/highres_report_session7_v1_2026-12-20.pdf) · [Swiss terrain, variability and ecological exposure](docs/session-7.md)

[**Session 6 illustrated report (PDF)**](reports/highres_report_session6_v1_2026-12-20.pdf) · [Dutch, Swiss and Austrian station coverage](docs/session-6.md)

[**Session 5 illustrated report (PDF)**](reports/highres_report_session5_v1_2026-12-20.pdf) · [Daily variability, persistence and ecological timing](docs/session-5.md)

[**Session 4 report (PDF)**](reports/highres_report_session4_v1_2026-12-22.pdf) · [Seasonal exposure, spatial scale and the official KNMI maps](docs/session-4.md)

[**Session 3 extension (PDF)**](reports/highres_report_session3-extension_v1_2026-12-20.pdf) · [Daily ERA5 on the CHELSA grid and KNMI gridded observations](docs/session-3-extension.md)

[**Session 3 illustrated report (PDF)**](reports/highres_report_session3_v1_2026-12-20.pdf) · [Spatial validation and station network](docs/session-3.md)

[**Session 2 illustrated report (PDF)**](reports/highres_report_session2_v1_2026-12-20.pdf) · [Matched station results and methods](docs/session-2.md)

**Temperature quality warning.** The [Session 2 audit](docs/session-2.md) identified suspect CHELSA grids in 2007 and minimum–maximum inversions in 1991 and 2002. [Synthesis A](docs/synthesis-a.md#1-the-2016-fault) found a larger fault in mountains from 3 September to 22 December 2016. The original maps remain unchanged. Check the flagged dates before using cold extremes or Swiss temperature variability.

[Session 2 · ERA5 temperature extremes and validation, 1990–2019](docs/earthhub.md)

[**Session 1 illustrated report (PDF)**](reports/highres_report_session1_v1_2026-12-20.pdf) · [Roadmap](docs/roadmap.md)

**How reliably can we estimate the conditions, exposures and opportunities that matter to organisms?**

The [official 18-session roadmap](docs/roadmap.md) tracks progress and the required review after each session. The [distribution framework](docs/distribution-framework.md) covers daily weather, annual and seasonal exposure, individual events, and joint conditions and opportunity windows.

Two sites can receive the same annual rainfall, yet one may experience a predictable summer dry spell while the other alternates between wet summers and prolonged drought. For an ecologist studying seedling survival, the duration and timing of those dry spells may matter more than the annual total.

This project derives per-pixel measures of temperature and precipitation variability, extremes and persistence from [CHELSA daily v2.1](https://www.chelsa-climate.org/datasets/chelsa_daily). The first study area is the European Netherlands, on CHELSA’s native 30 arc-second grid (roughly 1 km).

**The 1990–2019 Netherlands baseline is available.** Read the
[results and caveats](docs/results.md), download the [GeoTIFFs and station
diagnostics](results/1990-2019), or see the [research roadmap](docs/roadmap.md).

![Netherlands climate atlas](results/1990-2019/atlas.png)

## Can we use these maps to estimate the last frost?

Across 30 Dutch stations, CHELSA tracked year-to-year variation in
January–June frost counts much better than the date of the last frost
(median station correlations of 0.95 and 0.23). A cold spring can stand
out clearly even if the product misses a single late frost that matters
for young plants. See the [station analysis](docs/results.md#does-getting-the-count-right-imply-getting-the-date-right).

The [20-year comparison with ERA5](docs/era5-results.md#annual-frost-counts-across-20-years)
shows that both products underestimated annual frost counts by about
13 days relative to KNMI using a midnight UTC boundary for ERA5.

## The first eight maps

For each land pixel, we calculate one value per year and then summarize the annual series over 1990–2019. The 2017–2019 subset supports pipeline testing and a preliminary ERA5 comparison.

| Question | Temperature | Precipitation |
| --- | --- | --- |
| What is typical? | Mean of annual mean air temperatures (°C) | Mean annual precipitation (mm) |
| How much do years differ? | Standard deviation of annual means (°C) | Coefficient of variation of annual totals (%) |
| How severe is a typical year’s extreme? | Mean of annual highest daily maxima (°C) | Mean of annual longest dry spells (days) |
| How much do annual exposures vary? | Standard deviation of annual frost-day counts (days) | Standard deviation of annual longest dry spells (days) |

A frost day has a minimum air temperature below 0 °C. A dry day receives less than 1 mm of precipitation.

## How to interpret the maps

The grid spacing describes where estimates are available. How well they capture local frost, heavy rain and persistent dry spells is an empirical question. We compared individual metrics with [KNMI station observations](https://www.knmi.nl/kennis-en-datacentrum/achtergrond/data-ophalen-vanuit-een-script) before recommending them for ecological use.

The [variable guide](docs/variables.md) lists all 51 GeoTIFFs, their units and time windows. The daily cache stays outside Git. See the [roadmap](docs/roadmap.md) for the data sources, methods and milestones.

## Reproduce the development run

Use Python 3.12 from the repository root. Set `HIGHRES_DATA` to an external
cache directory or use the default `~/data/highres`. The source step retrieves
KNMI station observations for 1990–2019 and Natural Earth boundaries.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.highres_variability.sources
python -m src.highres_variability.download 2017-01-01 2019-12-31
python -m src.highres_variability.process 2017 2018 2019
python -m src.highres_variability.maps --start 2017
python -m src.highres_variability.validate --start 2017
```

Source credit goes to [Karger (2025), CHELSA-daily](https://doi.org/10.16904/envidat.687),
the [CHELSA model authors](https://doi.org/10.1038/sdata.2017.122),
[KNMI](https://www.daggegevens.knmi.nl/klimatologie/daggegevens) and
[Natural Earth](https://www.naturalearthdata.com/).

## ERA5 comparison

The [forcing comparison](docs/era5.md) traces temperature and precipitation
differences from ERA5 through CHELSA to KNMI, including the forecast fields,
day boundaries and limits of attributing bias to downscaling.

## Reproduce the baseline

After environment setup and the source step above, use Bash to run the full period.
The downloader skips cached files. Output paths are relative to the repository root.

```bash
python -m src.highres_variability.download 1990-01-01 2019-12-31
python -m src.highres_variability.process {1990..2019}
for module in maps validate windows figures sensitivity coast robustness frost audit; do
    python -m "src.highres_variability.$module" || break
done
```

See [calculation choices](docs/decisions.md) and the [research log](docs/log.md).

## Other climate products

The [dataset shortlist and uncertainty protocol](docs/comparison-datasets.md)
compares national grids, European station products, radar and reanalyses.
It distinguishes sensitivity to product choice from finite-record and
interpolation uncertainty. These candidates have not been downloaded.

The [downscaling comparison](docs/downscaled-products.md) distinguishes
WorldClim historical weather from its normals and evaluates ClimateEU,
TerraClimate and daily alternatives for each ecological question.

See the [project references](docs/references.md) for the doctoral thesis.

[How this work relates to the thesis](docs/thesis-notes.md) explains why
we should test whether downscaling improves estimates of exposure during
a sensitive life stage.

[Research practice](docs/research-practice.md) sets out this project's
choices of variables and tests. The general rules are in the `science-*`
skills under `.agents/skills/`.

[ERA5 pilot results](docs/era5-results.md) compare daily windows and the origin of the frost-day bias.
