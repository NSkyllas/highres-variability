# Session 3 · Can a finer grid recover nearby differences?

## Feasibility before scoring

![Dutch station coverage](../results/session-3/network.png)

Credit for daily weather and gauge observations goes to the Royal Netherlands Meteorological Institute (KNMI). The [manual gauges](https://www.knmi.nl/nederland-nu/klimatologie/monv/reeksen) and [automatic stations](https://www.knmi.nl/nederland-nu/klimatologie/daggegevens) use separate identifier systems. We joined the former by station number to a [pinned Hydropandas coordinate table](https://github.com/ArtesiaWater/hydropandas/blob/909af432a60983ac0504d56f2c5249b76f4c5468/hydropandas/data/knmi_neerslagstation.json). All 354 gauge IDs matched. Of 335 on the CHELSA land mask, 293 had 20 complete years. Exact duplicate daily rows for 733 and 977 were counted once. Conflicting duplicate observations would fail the import. The gauge at 977 is associated with two names. See [gauge metadata](../results/session-3/gauges.csv) and [automatic station coverage](../results/session-3/automatic.csv).

A cell is the region nearest a 0.25° ERA5 grid centre, assigning exact ties to the lower coordinate. Distances are great-circle distances. Require 20 shared complete years in 1990–2019 for each metric. The [pair inventory](../results/session-3/pairs.csv) includes common years, approximate distance to a cell edge and coastal status. The [support table](../results/session-3/support.csv) gives cumulative counts. Gauges are restricted to the same cell. The automatic network includes different cells up to 50 km.

- Annual precipitation and longest dry spell have 375 same-cell gauge pairs from 271 stations in 81 cells, spanning 2.70–26.89 km. Only six pairs fall within 5 km. Cells can share weather and are not independent replicates.
- No automatic pair shares a cell for 20 years. Stations 210 and 215 share just 2015. The nearest eligible pair is 19.49 km apart. Temperature and frost comparisons will test broader gradients.
- The [12-site pilot](../results/session-3/pilot.csv) was selected before pair scoring. Require 20 years for all five quantities and choose six sites within 20 km of the coast and six farther inland. In each group start near the overall centre in standardised longitude, latitude, mean air temperature and annual precipitation. Add the site farthest from its closest selected neighbour. This diagnostic panel has previously been used in validation. Reserve other stations for later evaluation and avoid claiming independent validation of choices informed by earlier results.

Primary comparisons will use annual differences at the same sites and dates, nearest and bilinear ERA5, and CHELSA. Weight same-cell gauge groups equally and resample common years together. Recheck the results with alternate observation windows, a cell-edge buffer, and exclusions for the temperature flags.
