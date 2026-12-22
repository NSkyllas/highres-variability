# Architecture

Session 17, 22 December 2026.

## Analysis flow

The project runs Python modules from the repository root. Downloaders and extraction scripts cache daily data locally. Analysis modules derive native CHELSA grids and station comparisons. Reports use derived tables and local arrays. The [roadmap](roadmap.md) links session-specific methods.

| Responsibility | Code |
|---|---|
| Data root and daily downloads | `src/highres_variability/download.py` |
| Matched station inputs and product order | `src/highres_variability/product_scores.py` |
| Packed annual arrays and land mask | `src/highres_variability/ten_cache.py` |
| Annual climate indicators | `src/highres_variability/ten_metrics.cpp` |
| Yearly series and QA | `src/highres_variability/twelve_export.py` |
| Event detection and window aggregation | `src/highres_variability/thirteen.cpp` |
| Python interface and event definitions | `src/highres_variability/thirteen.py` |
| Indexed events and NetCDF export | `src/highres_variability/thirteen_archive.py` |
| Read one event series | `src/highres_variability/thirteen_extract.py` |
| Joint conditions, event order and windows | `src/highres_variability/fourteen.cpp`, `fourteen.py` |
| Input swaps, shuffled years and chance detection | `src/highres_variability/fourteen_scores.py` |
| Similar-average pairs, matching and pair statistics | `src/highres_variability/fifteen.py` |
| Pairs across the two countries | `src/highres_variability/fifteen_cross.py` |
| Repeatability, recovery and event detection by chance | `src/highres_variability/fifteen_scores.py` |
| Checks of the CHELSA method and their explanations | `src/highres_variability/synthesis_a.py` |
| Effect of the 2016 fault, and a check of the published files | `src/highres_variability/synthesis_a_impact.py`, `synthesis_a_remote.py` |
| Swiss temperature results without 2016, tables and maps | `src/highres_variability/without_2016.py`, `without_2016_maps.py` |
| Station audit and land coverage of new regions | `src/highres_variability/sixteen_sites.py` |
| Product values read remotely at station points | `src/highres_variability/sixteen_archive.py` |
| Method and transfer tests across four regions | `src/highres_variability/sixteen.py`, `sixteen_checks.py` |
| Labels, uncertainty and error sources of Session 17 | `src/highres_variability/seventeen.py`, `seventeen_monthly.py`, `seventeen_seasonal.py`, `seventeen_owner.py`, `seventeen_reanalysis.py`, `seventeen_report.py` |
| A4 PDFs of reports and guides, printed by Chrome or Chromium | `src/highres_variability/a4.py` |
| Reanalyses against each other and the stations | `src/highres_variability/reanalysis_archive.py`, `seventeen_reanalysis.py` |
| Dutch stations beside the KNMI maps, and archive checks | `src/highres_variability/seventeen_reference.py`, `session_four_check.py` |

## Data and processes

The native scanner reads batches of land cells in mask order. Station rows alternate products within each station. Python passes contiguous daily arrays to a locally compiled C++ library. HDF5 stores a separate event table per family. Two adjacent offsets delimit one series. The same series index addresses the NetCDF window summaries. The archives use one writer per country or station panel. Temporary files are renamed after closing. Keep each heavy process under a memory limit.

The local data directory holds downloaded files, compiler output and large analysis archives. Credentials stay outside the repository. Only aggregate results, source, tests, documentation and reports belong in Git.
