---
name: science-climate-ecology
description: Choosing, checking and interpreting climate and weather data for ecological questions, and handling animal tracks. Use when a project works with climate products, weather stations, phenology, species exposure or tracking data, before choosing variables or downloading anything.
---

# Climate and ecology

Page numbers refer to [the maintainer's thesis](https://pure.rug.nl/ws/files/1566565137/Complete_thesis.pdf). Rules without a page come from the projects that followed it. General rules on testing are in `science-analysis`, and on files and downloads in `science-data`.

The maintainer's earlier results are in `~/GIT/research-knowledge/findings/`, one file per paper or thesis chapter. Check there before stating or reusing any of them; cite the item ID and check the page in the source before it goes into a text. Items marked `draft` are unchecked.

The literature the maintainer collected (about 650 papers, sorted by theme) has a full-text search: `python3 ~/library/tools/search.py '<words>'`, with `--help` for the syntax. Use it to find papers and pages before searching the web or answering from memory, then read the passage in the PDF it names. If keyword search finds little, try `--meaning` with a plain sentence: it also matches by meaning (other words for the same thing), takes a few seconds, and is less precise, so keep keywords as the default. Page numbers there are PDF pages, not printed ones. The maintainer's own papers are marked ★ with their findings file: for those, use the findings items above. The PDFs are copyrighted: quote and cite them, never copy them into a repo.

## Begin with the organism

- Write one sentence naming the organism or system, the process, where and when it happens, and what it can adjust (pp. 139–141). Without a species or observations, call the work a climate diagnostic.
- Keep three things apart: the **conditions** it meets, the **strategy** it adopts, and the **outcome**, such as breeding success or survival (pp. 135–144). Weather data alone support only the first.
- The same weather can help one life stage and harm another (pp. 107–108, 115–117). Name the stage.
- A window that looks favourable afterwards was not necessarily predictable for the animal at the time.
- Agree with someone who knows the species which timing shifts are possible, before tuning thresholds.

## Choose variables for the process

- Do not start from the 19 standard bioclimatic variables because they are available. They can decide which mechanisms you are able to see (pp. 12–14).
- Prefer a few interpretable measures over a long list of indices.
- Ask three questions of the same daily record: what conditions occur, how much exposure builds up, and in what order events come. Averages answer only part of the first.
- Finer is not automatically better. Use the scale at which the organism meets the constraint, and show that extra detail improves agreement with observations (pp. 15–17, 142).

| Question | Usual measure | Keep in mind |
|---|---|---|
| What conditions occur? | Temperature in °C, precipitation in mm, daily minima and maxima | Rain and snow separately when phase matters |
| When is there an opportunity? | Day of year of start and end, duration in days | Define it from an observed or physical transition. Show a fixed calendar window beside a moving one |
| How variable is it? | SD between years at one place, in original units, beside the mean | Keep it apart from variation between places or products. Show the trend |
| How large is a change? | Shift in days, °C or mm, then divided by the local SD between years (pp. 84–91) | One SD is a scale. It is no limit to adaptation and no significance test |
| When do extremes matter? | Frequency, timing, intensity, persistence and clustering | Show absolute and local thresholds. Report counts and rates, since longer windows contain more events |

**Thresholds do not travel.** A value fitted to one species or region needs a new reason elsewhere. A fixed threshold can also lose its meaning in another climate, so test one relative to the local climate beside it.

## Check climate data before using them

1. **Origin.** Read how the product was made. List its inputs and what it shares with the others. Products built on the same reanalysis are one source of weather. See `.agents/skills/science-climate-ecology/references/products.md`.
2. **Real detail.** Grid size is not resolution. Find out what adds the fine detail, such as height, wind or gauges, and which variables it affects.
3. **Height.** Compare the station with the product's own surface height, not with a terrain map. Coasts and valleys need the same care.
4. **Time.** Check the day boundary, time zone, whether a time stamp marks the start or end of an interval, and whether a daily extreme comes from readings or intervals. Test shifts of one step against observations.
5. **Units and names.** Check rates against totals, kelvin against °C, and corrected against uncorrected rain.
6. **Faults and breaks.** Look for sudden changes by date, year and region. Station records have moves and changed observation hours too.
7. **Interpolation.** Interpolated fields smooth extremes and spread rain over more days.

**Validate the thing you will use.** A good average or correlation says nothing certain about a date, spell, extreme or favourable window. Score those directly against observations. For windows, report both false alarms and missed hazards.

**Judge separately** whether a product gets the amount, the ranking of places and the ranking of years right. These often differ.

Observations used to build a product cannot validate it independently. Say so when it is possible or unknown.

## Animal tracks

- The animal is the unit of replication, not the position. Keep individuals together when resampling or leaving data out.
- Check deployment and capture dates first. Positions before release can look like behaviour.
- State how gaps are treated, and test whether results depend on it.
- Give every movement rule (stopover, departure, arrival, home area) a reason from the data or the literature, and test a range.
- Match weather to the real position, height and hour. Record any snapping to a grid.
- **A quantity computed from weather inherits its error.** Airspeed comes from ground speed and wind, so wind errors alone can imitate compensation. Simulate an animal that does not respond before claiming that one does.
- Do not assume straight-line responses. Look at the shape first.
- Unpublished tracks belong to collaborators. Never commit or send them without permission.
