# Draft note to the CHELSA authors

Not sent. For the maintainer to check, sign and send, for example to the corresponding author of the [2023 paper](https://doi.org/10.5194/essd-15-2445-2023). The two linked tables can be attached.

---

**Subject:** CHELSA-daily v2.1: implausible mountain temperatures, 3 September–22 December 2016

Dear Dr Karger and colleagues,

Thank you for making CHELSA-daily and its code openly available. While comparing v2.1 with weather stations, we found what looks like a processing fault in the daily temperature files, and we would like to check it with you.

**What we see**

On 107 days between 3 September and 22 December 2016, the height adjustment in mountains is about twice its usual size. Valleys are too warm and summits too cold. The days are 3, 7 and 8 September, and every day from 10 September to 22 December. 4, 5, 6 and 9 September look normal, as do the days before and after this period.

The same pattern appears on eight days in 2002: 21 and 27–30 November, and 4, 7 and 8 December.

**Example: `CHELSA_tas_15_10_2016_V.2.1.tif`**

| Station | Location | Height | CHELSA | Station |
|---|---|---:|---:|---:|
| Visp | 46.303 N, 7.843 E | 639 m | 24.4 °C | 11.4 °C |
| Sion | 46.219 N, 7.330 E | 482 m | 24.6 °C | 11.8 °C |
| Säntis | 47.249 N, 9.343 E | 2,501 m | −8.8 °C | 1.6 °C |

**How we checked**

- We read the files again from your server on 22 December 2026, so this is not an error in our copies.
- At 86 Swiss stations, the difference between CHELSA and ERA5 changes by 12.8 °C per km of height on the affected days. In other years it is about 5.5 °C per km.
- ERA5 itself shows no unusual errors at these stations.
- `tas`, `tasmin` and `tasmax` are affected equally at the Swiss stations. We saw no sign of the fault in `pr`.
- It does not seem to be regional. We compared the local temperature pattern in `tas` with normal days in half-degree boxes in the Alps, Rocky Mountains, Andes, Himalaya and Caucasus. The same dates stand out in all five.
- The lapse rate file (`tz`) for 15 October 2016 looks normal in Switzerland, at about −5.4 to −6.5 K per km.

This may mean that the height adjustment was applied twice, or with a different reference elevation. That is only a guess, as we cannot see how the files were produced.

**Why it matters**

At our Swiss stations, leaving out 2016 roughly halves the excess in year-to-year temperature variability. Other uses of temperature in mountains in late 2016 could be affected as well.

**Our questions**

1. Can you confirm the problem, and do you know the cause?
2. Are other variables, dates or products based on these files affected?
3. Do you plan to correct the files? If so, how will the new version be marked?

We are happy to share the list of dates and our checks, and to test corrected files.

Kind regards,

[Name]
[Affiliation]

---

**Attachments:** [affected dates and size of the pattern in five regions, 2016](../results/synthesis-a/published-daily.csv) · [the same for 2002](../results/synthesis-a/published-daily-2002.csv)
