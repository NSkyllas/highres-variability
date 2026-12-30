# Session 6 · Can an Alpine network support the same tests?

[Illustrated report](../reports/highres_report_session6_v1_2026-12-20.pdf) · [Coverage summary](../results/session-6/summary.csv) · [Annual support](../results/session-6/annual.csv) · [Elevation bands](../results/session-6/elevation.csv) · [Terrain sensitivity](../results/session-6/terrain.csv) · [Station-year availability](../results/session-6/sites.csv)

## Decision

**Keep the Netherlands as the reference.** The Swiss 500–999 m elevation band merits a station-history review. Neither whole country has demonstrated Dutch-equivalent coverage across terrain. We have not started a new regional climate-product comparison.

| Network | Eligible sites | All 30 years | Sites per 10,000 km² | 90th percentile distance from land | Same-cell pairs |
|---|---:|---:|---:|---:|---:|
| Netherlands, four variables | 29 | 12 | 8.3 | 29.84 km | 0 |
| Switzerland, four variables | 86 | 54 | 21.0 | 17.52 km | 21 |
| Austria, combined climate records | 173 | 84 | 20.6 | 18.27 km | 53 |
| Netherlands, rainfall | 322 | 275 | 91.7 | 8.08 km | 455 |
| Switzerland, rainfall | 406 | 278 | 99.2 | 8.18 km | 844 |
| Austria, rainfall in combined archive | 173 | 91 | 20.6 | 18.20 km | 53 |

**Elevation changes the conclusion.** With at least one active four-variable station within 25 km and 250 m vertically, the fraction of land-years covered was 81.0% in the Netherlands, 60.4% in Switzerland and 69.8% in Austria. Above or at 1,500 m the Swiss and Austrian figures fell to 31.1% and 23.2%. Combined Austrian series can span station changes. Keeping only the 30 eligible records with one substation ID lowers Austrian national coverage to 24.0%. This sensitivity does not establish that all combined records are unusable.

**Swiss foothills.** At 500–999 m, Switzerland reached 82.9% under the illustrative rule, and the 90th percentile distance to a working precipitation gauge was 6.92 km. All eligible stations can support a land point, including those outside its elevation band. Only 19 four-variable stations themselves sit in this band. Coverage falls to 50.6% with a 100 m vertical tolerance and rises to 97.7% at 500 m. The band was identified after inspecting coverage. These numbers justify further screening, not an unrestricted claim about the Alps.

**Next decision.** Identify contiguous catchments before examining climate-product errors. Check whether station moves, observation windows and snow undercatch change comparability. Repeat the coverage analysis after withholding validation catchments. If gaps persist, restrict the domain or leave it out. A full-period station series can still have changes in measurement practice.

## What counts as comparable?

The Netherlands is the observational benchmark. Test the four-variable network and precipitation network separately. Require at least 20 complete years per station between 1990 and 2019, and assess distance from land to an active station, density per land area and near pairs with simultaneous coverage. A country average can conceal weak representation of high terrain. Review elevation, station moves, observation times, quality flags and independence before selecting a domain.

## Daily records

- The Dutch reference uses KNMI [automatic observations](https://www.knmi.nl/nederland-nu/klimatologie/daggegevens) and [manual gauges](https://www.knmi.nl/nederland-nu/klimatologie/monv/reeksen) on the existing land mask. Manual gauge days are labelled by interval start, as in [Session 3](session-3.md). The combined precipitation assessment adds automatic records to the manual network. Station identifiers belong to separate namespaces.
- Source: MeteoSwiss. We retrieved historical daily files for [automatic weather stations](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a1-automatic-weather-stations), [manual precipitation stations](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a5-manual-precipitation-stations) and [automatic precipitation stations](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a2-automatic-precipitation-stations). We screened metadata for precipitation observations beginning by 1 January 2000 and ending no earlier than 31 December 2009, including open records. This is a necessary range for 20 complete calendar years. We checked dates in each daily file, excluding Liechtenstein. The [parameter catalogue](https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/ogd-smn_meta_parameters.csv) defines tre200d0, tre200dn, tre200dx and rre150d0. Precipitation covers 06–06 UTC. Multiple observations on one date contribute one value per variable when consistent. Conflicts invalidate that variable for the day. Where a Swiss code appears in multiple rainfall archives, retain the record with the most complete years, breaking ties by network name. Never join fragments across archives.
- Source: GeoSphere Austria, [daily climate records](https://data.hub.geosphere.at/en/dataset/klima-v2-1d). We reused the [preliminary Austrian data](network-screen.md) and recomputed usable years per variable group. The station table records the number of substation identifiers in a combined series. One ID does not guarantee a homogeneous record. The separate Austrian hydrological gauge network has yet to be harmonised. Consequently this screen cannot establish the quality of the entire Austrian precipitation network.
- Norway needs a comparable audit. The [Frost service](https://frost.met.no/authentication.html) requires a registered client. No Norwegian coverage value has been inferred from its gridded datasets.

A complete year contains a finite value on every calendar day, including leap day. Four-variable coverage requires daily mean, minimum and maximum air temperature and precipitation together. Rainfall coverage requires precipitation alone. We count each location in the years that qualify. The records evaluate availability, without certifying homogeneity, instrumental quality or independence from gridded products. Outside Austria, the segments field is a placeholder for one input series, not a station-history assessment.

## Spatial and temporal support

Sample land at 2 km spacing in the European equal-area projection EPSG:3035, using Natural Earth 1:10m country polygons and excluding mapped lakes. Each centre represents approximately 4 km². Area is approximate. Use the same spatial sampling rule and area-normalised density in each country. Austria covers a larger footprint, so absolute counts alone are insufficient.

Compute great-circle distance to the nearest eligible, complete station separately in each year. Median and upper-tail distances pool land samples and years with equal weight. The maps show the median across years at each point. Station-to-station distances (nn50 and nn90) instead use all eligible sites regardless of year. Pairs require at least 20 simultaneous years and at least 100 m separation. Same-cell pairs share the nearest 0.25° ERA5 centre. Pair counts describe opportunities for evaluation and include shared stations.

Use [Copernicus GLO-90 surface elevations](../results/session-3/grid/README.md) at the sampled centres. Heights near structures can differ from bare earth. The terrain test searches **all** eligible sites within 10 or 25 km in each year, asking whether any are within 100, 250 or 500 m vertically. Report the fraction of land-years meeting both conditions and the area with at least 20 supported years. Different stations may contribute over time. These are sensitivity tests, not ecological cutoffs. The nearest horizontal station's absolute elevation mismatch is a separate diagnostic. Dutch manual gauge elevations are unavailable in this inventory.

## Reproduction

Use the Dutch caches from Sessions 1–3 and Austrian daily files from the preliminary network screen. Keep raw records outside Git. Run one stage at a time with a 768 MiB memory cap, one BLAS thread and at least 2 GiB available memory before heavy work. The workflow resumes from completed station and elevation files.

```sh
python -m src.highres_variability.swiss
python -m src.highres_variability.coverage_sites
python -m src.highres_variability.coverage_land
python -m src.highres_variability.coverage_score
python -m src.highres_variability.terrain_support
python -m src.highres_variability.session_six_report
```
