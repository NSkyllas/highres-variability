# Research log

## 19 December 2026 · Netherlands benchmark

On four threads the January 2017 trial retrieved all 124 daily subsets in
4.21 s with 15,816,157 bytes of successful HTTP response bodies. The cache
occupied 3.4 MiB. Linear extrapolation suggests about 5.6 GB of transfer
for 30 years, subject to seasonal compression and network variability.
All 193,536 raw cells for 1 January mean temperature matched a Rasterio
window from the full global TIFF. The native grid includes sea cells.
The KNMI service rejected a single all-station 30-year query. A one-year
request succeeded.
