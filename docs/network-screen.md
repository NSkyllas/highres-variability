# Session 6 preparation · Observation networks first

[Session 6 results](session-6.md) supersede the Swiss metadata screen with a daily completeness audit.

**No region has been selected.** Additional regions must demonstrate observational support at least comparable to the Netherlands for the variables and scales under study. This is a prerequisite for inclusion. A fine national grid or a large total station count cannot establish it.

## Dutch benchmarks

[Network summary](../results/session-5/networks.csv) · [Austrian completeness screen](../results/session-5/austria.csv)

| Network | Sites | Median nearest neighbour | 90th percentile | Pairs within 10 km |
|---|---:|---:|---:|---:|
| Dutch automatic, four variables | 29 | 32.8 km | 39.0 km | 0 |
| Dutch manual precipitation | 293 | 7.8 km | 10.9 km | 210 |
| Austrian combined records | 173 | 12.9 km | 21.4 km | 27 |
| Austrian combined records with one substation ID | 30 | 32.5 km | 50.7 km | 0 |
| Swiss automatic inventory only | 89 | 13.2 km | 20.9 km | 12 |

Dutch and Austrian counts require at least 20 complete years in 1990–2019 for mean, minimum and maximum temperature plus precipitation, or precipitation alone for manual gauges. Distances use great-circle separation from catalogue positions. Pair counts here do not require simultaneous complete years or shared ERA5 cells. They differ from [Session 3 paired validation](session-3.md). Nearest-neighbour distances describe spacing between stations. They cannot detect an unsampled valley or mountain range.

## Preliminary feasibility

- **Austria.** [GeoSphere Austria daily observations](https://data.hub.geosphere.at/en/dataset/klima-v2-1d) and [SPARTACUS v3](https://data.hub.geosphere.at/en/dataset/spartacus-v3-1d-1km) are available under CC BY 4.0. Credit GeoSphere Austria for the derived Austrian table. We checked daily presence across 183 candidate combined records. The API encodes no precipitation as −1 and trace amounts as zero. Among the 173 eligible series, 84 had 30 complete years. Only 11 were above 1,500 m, including four above 2,000 m. Substation changes require location and instrument histories. A single ID cannot establish homogeneity either. The 1 km SPARTACUS surface uses station inputs. Prefer TM24 to the midpoint TM for comparison with daily means. Reconcile 06 UTC precipitation and evening temperature boundaries before matching. The current screen does not establish Dutch-equivalent gauge coverage.
- **Switzerland.** Source: MeteoSwiss. The [automatic station inventory](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a1-automatic-weather-stations) has 89 stations with nominal coverage of all four parameters throughout 1990–2019. This uses start and end metadata alone. Daily gaps, station moves and precipitation-only sites remain to be checked. [Spatial analyses and redistribution terms](https://opendatadocs.meteoswiss.ch/c-climate-data/c3-ground-based-climate-data) require source attribution. Check product versions, measurement windows and grid coverage before acquisition.
- **Norway.** The [Frost API](https://frost.met.no/howto.html) requires a registered client and supplies licence information per response. No station count or eligibility is claimed. [seNorge](https://essd.copernicus.org/articles/11/1531/2019/) provides an observation-based reference. Check matching releases for [precipitation](https://zenodo.org/records/6965906), [minimum](https://zenodo.org/records/8254466) and [maximum temperature](https://zenodo.org/records/8254492). Check the licence of each release, including the NLOD or CC BY 4.0 options for MET Norway precipitation. Separate coastal and inland exposure and investigate snowfall undercatch.

## Before accepting a region

1. Restrict comparisons to similarly sized land areas and matched periods. Require comparable complete records and simultaneous pair-years for each target variable. Include the dedicated rain-gauge network.
2. Compare median and upper-tail distance from **land cells** to active stations, density per land area, near pairs and same-cell contrasts against the Netherlands. Stratify by season, elevation, terrain position and coast distance. Check high elevations explicitly.
3. Audit quality flags, observation hours, homogenisation, relocations and grid-versus-station elevation mismatch. Check access to held-out valleys or watersheds. Overlap between grids and station inputs limits independent evaluation.
4. Only then select a region. Start with station extractions. Four 30-year daily float32 fields require about 17.5 GB per 100,000 land cells per product before compression, duplicate caches or intermediate files. A station-only pilot is much smaller.

Run `python -m src.highres_variability.region_screen` to reproduce the preliminary tables. Live inventories may change. The station files are cached locally outside Git.
