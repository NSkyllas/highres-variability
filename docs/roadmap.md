# Official research roadmap · 18 sessions

**How much do climate averages leave out, and how reliably do existing climate products capture the variability, extremes and sequences that matter to ecology?**

**Now · Session 17, multi-product uncertainty and synthesis.** The [draft](session-17.md) waits for the maintainer's reading. [Session 16](session-16.md) is complete. The main findings hold in central-eastern Germany and Mediterranean France, while rules based on averages and local recovery by products do not carry over. Sessions 1–10 established the baseline and validation methods. Earlier work on distributions counts toward Sessions 11–14 wherever it meets their criteria. Extensions to Sessions 3 and 8 stay within their original numbers.

We calculate, analyse and validate existing climate products. We do not develop or improve downscaling methods. Keep the work species-independent and distinguish climate exposure from biological outcomes. Use the [distribution framework](distribution-framework.md), [research practice](research-practice.md) and [thesis notes](thesis-notes.md) to guide definitions. Start with the Netherlands and Switzerland over 1990–2019.

## Sessions 1–10 · Evidence to date

| Session | Work and evidence | Status |
|---|---|---|
| 1 | [Dutch CHELSA baseline](results.md) and the original eight maps | Complete |
| 2 | [ERA5 comparison and quality audit](session-2.md) | Complete |
| 3 | [Spatial validation](session-3.md) and [interpolated ERA5 comparison](session-3-extension.md) | Complete |
| 4 | [Ecological exposure and spatial support](session-4.md) | Complete. The official KNMI maps are a second check beside the stations. |
| 5 | [Dutch weather sequences, timing and opportunity windows](session-5.md) | Complete as a pilot |
| 6 | [Observational network audit](session-6.md) | Complete |
| 7 | [Swiss terrain and transferability](session-7.md) | Complete |
| 8 | [Multi-product sensitivity](session-8.md) and [alternative products](session-8-extension.md) | Complete within documented coverage |
| 9 | [Variability components and spatial synchrony](session-9.md) | Complete |
| 10 | [Native-grid climate atlas, matched locations and validation](session-10.md) | Complete as a first version |

## Sessions 11–14 · Distribution framework

Keep dates, locations, product identifiers, sampling units, coverage and quality flags linked across all four analyses. Compare matched observations and product estimates. Report uncertainty in estimated distributions separately from the spread of weather itself.

### 11. Type I · Weather distributions

**Complete.** [Results and methods](session-11.md) · [Illustrated report](../reports/highres_report_session11_v1_2026-12-21.pdf) · [Catalogue](../results/session-11/catalogue.csv) · [Held-out checks](../results/session-11/heldout.csv)

Estimate daily temperature and precipitation distributions by calendar day. Compare centred 15-, 31- and 61-day windows. Separate precipitation occurrence from wet-day intensity. Deliver seasonal curves, empirical quantiles, threshold probabilities, sample and year counts, uncertainty and held-out station checks. Document calendar boundaries, leap days and flagged dates.

### 12. Type II · Exposure distributions

**Complete.** [Results and methods](session-12.md) · [Illustrated report](../reports/highres_report_session12_v1_2026-12-21.pdf) · [Map catalogue](../results/session-12/catalogue.csv) · [Common-year validation](../results/session-12/validation.csv)

Native CHELSA grids cover both countries. Other products are represented at station locations. All existing summary bands passed reconciliation.

Reuse the Session 10 atlas. Preserve one value per year or season, pixel and product in an accessible multidimensional dataset. Add empirical distributions, medians, tails, ranges and exceedance counts to existing means, SD, precipitation CV, trends and detrended SD. Reconcile results with existing maps and validate on common years.

### 13. Type III · Event distributions

**Complete.** [Results and methods](session-13.md) · [Illustrated report](../reports/highres_report_session13_v1_2026-12-22.pdf) · [Event matching](../results/session-13/scores.csv) · [Distributions](../results/session-13/distributions.csv)

Native CHELSA catalogues cover both countries. Other products are represented at station locations. [Session 15](session-15.md#6-how-often-are-events-detected-by-chance) adds the detection expected by chance.

Catalogue individual frost, heat, precipitation and dry-spell events. Retain onset, end, duration, severity, waiting time, interruptions, cross-year events and incomplete follow-up. Distinguish no event from missing records. Validate both the distributions and agreement on actual dates. Report seasonal summaries alongside individual event records.

### 14. Type IV · Joint distributions and climatic opportunities

**Complete.** [Results and methods](session-14.md) · [Illustrated report](../reports/highres_report_session14_v1_2026-12-22.pdf) · [Validation](../results/session-14/scores.csv) · [Input swaps](../results/session-14/swaps.csv)

Native CHELSA fields cover both countries. Other products are represented at station locations. Thresholds are general diagnostics without a species calibration.

Preserve paired dates across variables and the sequence of days. Evaluate compound exposures, frost after warming, rain after drought and uninterrupted 7-, 14- and 21-day windows. Compare fixed and moving windows, total suitable days, interruptions and qualifying runs. Document threshold sensitivity and distinguish overlapping starts from distinct spells.

## Sessions 15–18 · Validation, transfer and synthesis

### 15. Observational validation of information beyond averages

**Complete.** [Results and methods](session-15.md) · [Illustrated report](../reports/highres_report_session15_v1_2026-12-22.pdf) · [Protocol](session-15-protocol.md) · [Map guidance](../results/session-15/map-guidance.csv)

Few pairs share no station (12 Dutch, 23 Swiss) or lie within 50 km (22 and 27), which limits local conclusions. An [extension](session-15.md#8-extension--pairs-across-the-two-countries) compares Dutch with Swiss stations, where only 17 pairs qualify.

Match stations using observed temperature and precipitation means over common years. Quantify observed differences in variability, extremes and persistence. Test whether products recover their magnitude, sign and timing. Report uncertainty, sensitivity to matching criteria and limits imposed by station density.

### Synthesis A · Why CHELSA behaves as it does

**Complete. A supplement between Sessions 15 and 16, outside the numbering.** [Results by session](synthesis-a.md) · [Illustrated report](../reports/highres_report_synthesis-a_v1_2026-12-22.pdf) · [Method guide](chelsa-method.md) · [Protocol](synthesis-a-protocol.md)

Most errors were already in ERA5. The work also found a fault in CHELSA mountain temperatures from 3 September to 22 December 2016. The original results of Sessions 7–15 stay as published. **For Swiss temperature, use the [version without 2016](without-2016.md)**, also in the paper.

Read Sessions 1–15 through the published CHELSA method and code. Write a method guide, test whether the code's fingerprints appear in our station data, and label each explanation as confirmed, consistent but untested, contradicted, or not explained by the method. Test valley cold air, variability from changing lapse rates, and the origin of dry-spell errors, with predictions written first. Original session results stay unchanged. This explains an existing product and develops no downscaling.

### 16. Geographical expansion

**Complete.** [Results and methods](session-16.md) · [Illustrated report](../reports/highres_report_session16_v1_2026-12-22.pdf) · [Protocol](session-16-protocol.md)

Central-eastern Germany qualifies with four variables. Mediterranean France qualifies only with minimum, maximum and rain. **Gaps.** Dense-gauge analyses were not repeated, because neither region has enough gauges. Four measures that need daily means are untested in a Mediterranean climate. Sweden, Norway, Spain and Austria were not assessed further. Results are at stations only, without new maps.

Screen additional climatic and terrain gradients. Require observational networks comparable to the Netherlands in coverage, record quality and continuity before selecting regions. Document eligibility and repeat the same analyses in qualifying regions. Record gaps if no candidate qualifies.

**Use of the CHELSA papers and code.** Before scoring, write down where the [published method](chelsa-method.md) should help or fail in each region, then test those predictions against stations. Check every region for the 2016 temperature fault first.

### 17. Multi-product uncertainty and synthesis

**Draft ready for the maintainer's reading.** [Report](../reports/highres_report_session17_v1_2026-12-22.pdf) · [Technical guide](../reports/highres_guide_session17_v1_2026-12-22.pdf), both A4. The session closes after their feedback.

Compare all supported distribution types across products, regions, terrain and time windows. Separate sampling uncertainty, observational limitations, product disagreement and shared forcing. Deliver metric-specific recommendations with explicit limits on interpretation.

**Use of the CHELSA papers and code.** Separate errors inherited from ERA5 from those CHELSA adds. Read the published methods of the other products in the same way, so that shared inputs are not mistaken for agreement. Use the [Swiss temperature version without 2016](without-2016.md).

**Follow-up from Session 16.** Use ERA5's own surface height when separating the height correction from other errors. Test event thresholds relative to the local climate beside fixed ones, since 25 °C is ordinary in a Mediterranean summer.

**Follow-up kept from Session 15.** Test how much of what annual averages hide can be predicted from monthly data, and when daily data adds more. Use WorldClim historical weather and TerraClimate (1990–2019, already stored locally) as a separate monthly group. Compare them directly only on temperature and rainfall SD and on monthly measures, because they contain no daily data. Fix the rules before scoring.

**Sources of error to report side by side.** Errors inherited from ERA5, errors CHELSA adds or repairs, differences between ERA5, MERRA-2 and JRA-3Q, and the effect of turning observations into a 1 km grid, from the Dutch KNMI maps. Stations are the main reference everywhere.

**Discuss before concluding.** From 22 December 2026, results are explained to the maintainer first. Conclusions are written as settled only after they have understood and agreed. This includes the comparison of reanalyses.

### Bioclim supplement · The 19 bioclimatic variables

**Protocol written, nothing calculated.** [Protocol](bioclim-protocol.md). A supplement between Sessions 17 and 18, outside the numbering and outside the [core set](core-set.md).

Calculate the 19 bioclimatic variables from stations, CHELSA, ERA5, TerraClimate and WorldClim historical weather in all four regions. Score the 1990–2019 averages against stations, and use yearly values to show what the averages hide. **Resumed on 29 December 2026.** The maintainer moved the iteration-2 calculations ahead of GeeseWind and of Session 18, and asked for all of them, which approves this protocol. It is calculated as layer 2 of iteration 2.

### 18. Comprehensive reading report

**Planned. Scope changed by the maintainer on 22 December 2026.** Write one long report that lets the maintainer take their time, follow the whole project and understand exactly what was done, what was found and why. It is a text to learn from and not a manuscript, so completeness and clarity come before brevity.

**Contents**

- The question, the data and the regions, with every term explained before it is used.
- Each session in order: the question, what was already known, the method and its reasons, results with figures, failures and corrections, and what it changed.
- How CHELSA, ERA5 and the other products work, and why the errors look as they do.
- What averages leave out, what products recover, what holds elsewhere and how certain each claim is, with its evidence label.
- Worked examples that follow one station from daily values to a result.
- Decisions, dead ends, predictions that failed and open questions.
- **Choices for the maintainer to judge.** Thresholds, labels and explanations that the agent chose during Sessions 1–17 and that were approved only as part of a plan. They are open, not settled.
- Appendices: parameter register, glossary, data inventory with licences, and an index from each claim to its table and code.

**Core set.** Build the report around the [core set](core-set.md). Earlier measures appear as extensions of it.

**Order of work.** Follow the [science-review rules](../.agents/skills/science-review/SKILL.md).

1. Build the parameter register and compare the methods with the code, before writing.
2. Agree the outline with the maintainer.
3. Write, then trace every number to its table.
4. Have an independent reader check the PDF and fix the findings.
5. Hand it over for a slow first read. Log the maintainer's questions in `docs/feedback/` and change nothing until they say so.
6. Revise together over several feedback rounds. Each round ends with a new version and a list of what changed.
7. The session is complete only when the maintainer says they understand the work and agree with its interpretations.

Each chapter opens with the story, then shows the chain from raw data to conclusion, then points to tables and code. Interpretations stay marked as proposed until agreed.

Say plainly which questions and rules were written before the results. Written protocols exist only for some sessions.

**Use of the CHELSA papers and code.** Base the account of CHELSA on the [method guide](chelsa-method.md) and the explanations on [Synthesis A](synthesis-a.md). Cite the papers and the code version, and keep each explanation's evidence label.

### After Session 18 · Iteration 2, manuscript and analysis in three layers

**Planned on 29 December 2026. Calculations started the same day and finished on 30 December;** [report for discussion](iteration-2.md). Feedback round on version 1 held and closed on 30 December ([log](feedback/highres_report_iteration2_v1.md)); nineteen points agreed. Recalculations done on 30 December; [version 2](../reports/highres_report_iteration2_v2_2026-12-31.pdf) written on 31 December with points 1–19 and the independent reader's points applied ([reader](feedback/iteration2-v2-reader.md)). Version 3 written on 31 December with the second reading's five points ([log](feedback/highres_report_iteration2_v2.md), [PDF](../reports/highres_report_iteration2_v3_2026-12-31.pdf)). Reading of version 3 open ([log](feedback/highres_report_iteration2_v3.md)): seventeen points so far, open until the maintainer has read all of version 3; points 6–8 (noise tests for X-C and X-D, the Dutch manual gauges) come before the manuscript outline (paused at the maintainer's request). The calculations ran before Session 18, at the maintainer's request. Protocols: [layer 1](core-protocol.md), [layer 2](bioclim-protocol.md), [layer 3](weather-protocol.md). Why CHELSA behaves as it does: [explaining analyses](explaining-protocol.md), a section of their own after the three layers (feedback point 19). Station data are copied here from the ThinkPad in batches; maps are calculated on the ThinkPad, where the grids are. Options after the manuscript outline, each with its own protocol: a virtual-species test in Switzerland (point 1) and a test of whether bias adjustment copies a reference's distribution into the future, on ISIMIP3b historical runs against W5E5 and stations (point 4). Sessions 1–18 are iteration 1. Iteration 2 builds the manuscript, and the analysis behind it, in three layers with decreasing detail.

1. **Core.** The [core set](core-set.md), six annual measures since 30 December 2026, with the full analysis: all products, regions and methods, recalculated on one common basis (stations, years, 2016 rule). Add the monthly errors of minimum and maximum temperature and precipitation as a diagnostic, since layer 2 depends on them.
2. **Bioclim.** The [bioclim supplement](bioclim-protocol.md) in less detail. Its main point is what 30-year averages hide from year to year. Where its errors come from goes in one table.
3. **Daily weather beneath the core.** Distributions of daily minimum and maximum temperature, and of rain split into how often it rains and how much falls on a wet day, with the daily mean where it exists. Use departures from the seasonal cycle, or one distribution per season, compared at fixed percentiles (1, 5, 50, 95, 99): width is variability, tails are extremes. This is the layer of the exposure metrics: frost days and the hot-day and heavy-rain limits, moved here from the core on 30 December 2026, and threshold counts such as wet days and days of at least 20 mm, all points on these curves. Order adds what distributions cannot show: the lag-one autocorrelation of daily temperature departures, the chance that a wet day follows a wet day, and frost after warming as one ecological example. Session 11's calendar-day distributions are the starting point. Other measures from Sessions 11–17 stay in their session reports.

Layers 2 and 3 both build on the same daily inputs as layer 1. Layer 1 says what is wrong, layer 3 why: the core's annual metrics are built from the daily distributions and their order. Whether a layer-2 error is inherited or new is tested against the one core metric it matches, fixed before scoring, because 20–100 stations per region cannot support more predictors. A grid cell has narrower distributions than a station, most of all for rain, so part of a tail difference is expected ([Session 4](session-4.md)).

**Two summary figures.**

- **How the metrics are made.** Daily minimum temperature at one station, chosen by a rule fixed in advance (for example the median error), with the station, ERA5 and CHELSA distributions overlaid. Mark the 0 °C line with the frost share shaded, the coldest night and the width. A second panel shows the 30 yearly frost-day counts per source with mean ± SD, since a pooled distribution cannot show variation between years. The hot-day limit comes from daily maximum, April–September, so it needs a mirror panel or a note.
- **Where they go wrong.** A grid rather than a chain, because errors do not simply grow along it: CHELSA repairs some ERA5 errors and adds others. Columns: station (with its own sampling and exposure uncertainty, not zero), KNMI map, ERA5 (with the spread of MERRA-2 and JRA-3Q), CHELSA, monthly products. Rows by variable: temperature, rain amount, rain frequency, then joint conditions and order, with the bioclimatic variables placed in these groups. The first sketch (29 December 2026) ordered them by complexity, but errors did not follow complexity: wet days, a simple count, was the worst row almost everywhere. Cells: error as a fraction of normal year-to-year variation, coloured by the Session 17 labels. This is the thesis's cascade of uncertainty, shown so that an ecologist sees which uses are safe. Much of it can come from the Session 17 result tables.
- **Figures, from real data (29 December 2026).** `src/highres_variability/iteration2_figures.py` writes [Figure 1](../results/iteration-2/figure-1-metrics.png) at Rotterdam Airport, the Dutch station chosen by the rule in the [weather protocol](weather-protocol.md), and [Figure 2](../results/iteration-2/figure-2-cascade.png) from layers 1 and 2, with wet days from Session 17. They replace the sketches. E-OBS contains 29 of our 29 Dutch and 47 of 48 German reference stations ([match](../results/iteration-2/eobs-stations-summary.csv)), so its error there is circular and is shown faded; a second E-OBS column scores it only at Swiss and French stations more than 5 km from any E-OBS station. Still missing from Figure 2: station uncertainty and a yearly KNMI-map column.

**Kept in mind.** Session 18 stays chronological, a text to learn from. The layers are the structure of the manuscript. Iteration 2 recalculates and does not only rearrange. Every added measure must earn its place.

**Also in iteration 2.** Assemble the public dataset of versioned GeoTIFFs, multidimensional series, event catalogues, definitions, quality flags, uncertainty and provenance. Review licences and attribution before release.

**Papers to download by hand.** No open copy could be fetched by script. The maintainer downloads them on the Mac for the library (`~/library`, theme 07).

- Bioclimatic supplement: Booth et al. 2014 (bioclim history); Hijmans et al. 2005 (WorldClim). Fick & Hijmans 2017 is now in the library.
- E-OBS and gridding: Hofstra et al. 2009, JGR 114, D21101, doi:10.1029/2009JD011799 (the most relevant: E-OBS's own uncertainty underestimates the error at withheld stations); Hofstra, New & McSweeney 2010, Clim Dyn 35, doi:10.1007/s00382-009-0698-1 (station density and distributions); Bandhauer et al. 2022, IJC 42:727, doi:10.1002/joc.7269 (open access, but blocked for scripts); Klein Tank et al. 2002, IJC 22:1441, doi:10.1002/joc.773 (ECA&D).
- Official papers of the products in the [product table](iteration-2-products.md) (30 December 2026; ERA5-Land, JRA-3Q, the GEOS-5 model paper, CRU TS 4 and the KNMI precipitation-grid report were fetched). Gelaro et al. 2017 (MERRA-2) and Beck et al. 2020 (CHELSA's gauge-loss correction) were blocked for scripts; the maintainer downloaded them and they are in the library. Not found: the TerraClimate v1.1 paper (Abatzoglou, Hegewisch, Yin and Kalashnikov 2026, Sci. Data), cited in the files' metadata but not yet in Crossref. AgERA5 has no paper; its documentation is on the CDS page. The JRA-3Q PDF has no text layer, so the library cannot search inside it.
- Papers on how the choice of climate data changes species distribution models (31 December 2026, v2 feedback point 1). In the library: Datta et al. 2020, Bobrowski et al. 2021, Lembrechts et al. 2019, Doğan & Yılmaz 2026, Hemp & Hemp 2024, Dubos et al. 2021 (preprint), and, downloaded by the maintainer, Morales-Barbero & Vega-Álvarez 2019, Cerasoli et al. 2022, Booth 2022, Arenas-Castro et al. 2022, Broennimann & Guisan 2026, plus Bazzato et al. 2025 (an SDM application, theme 03). Still missing: Bobrowski et al. 2017, Ecol. Model., doi:10.1016/j.ecolmodel.2017.05.021; Baker et al. 2016, Glob. Change Biol., doi:10.1111/gcb.13273 (accepted version open); Abdulwahab et al. 2022, Ecol. Model., doi:10.1016/j.ecolmodel.2022.110042 (accepted version open); Rodríguez-Rey et al. 2024, Ecol. Inform., doi:10.1016/j.ecoinf.2023.102387 (open); Jiménez-Valverde et al. 2021, Biodivers. Conserv., doi:10.1007/s10531-020-02075-6 (open); Bedia et al. 2013, Glob. Planet. Change, doi:10.1016/j.gloplacha.2013.04.005; Soria-Auza et al. 2010, Ecol. Model., doi:10.1016/j.ecolmodel.2010.01.004.
- Validation of downscaling (31 December 2026, v3 reading point 12): Maraun et al. 2015, Earth's Future 3:1–14, doi:10.1002/2014EF000259 (VALUE framework, open access); Gutiérrez et al. 2019, Int. J. Climatol. 39:3750–3785, doi:10.1002/joc.5462 (VALUE intercomparison); Keserci 2026, Int. J. Climatol. 46:e70276, doi:10.1002/joc.70276; Monache et al. 2024, Ecol. Inform. 82:102674, doi:10.1016/j.ecoinf.2024.102674; Cannon et al. 2015, J. Climate 28:6938–6959, doi:10.1175/JCLI-D-14-00754.1 (quantile delta mapping); the LLNL/DOE report "Validation of LOCA2 and STAR-ESDM statistically downscaled products" v2, December 2024 (logged as Ullrich 2023 in point 12; author and year to confirm from the PDF), https://eesm.science.energy.gov/sites/default/files/2024-12/ValidationDownscaledProducts%20v2_0.pdf (blocked for scripts).
- Full-distribution downscaling (1 January 2027, v3 reading point 16): Rampal et al. 2025, J. Adv. Model. Earth Syst. 17:e2024MS004668, doi:10.1029/2024MS004668 (open access, blocked for scripts); Cannon 2017, Clim. Dyn. 50:31–49, doi:10.1007/s00382-017-3580-6 (MBCn). Beck et al. 2022, BAMS 103:E710–E732, doi:10.1175/BAMS-D-21-0145.1 (MSWX); Peleg et al. 2017, J. Adv. Model. Earth Syst. 9:1595–1627, doi:10.1002/2016MS000854 (AWE-GEN-2d, open access, blocked for scripts). Daust & Monahan 2025 and Schillinger et al. 2026 are in the library as preprints; the published versions would replace them.
- Cited by the two AI reports on how CHELSA and WorldClim are used (in the library, theme 07; 18 of their papers were fetched on 29 December 2026). Open access but blocked for scripts: Fortini et al. 2023, Climatic Change 176:169, doi:10.1007/s10584-023-03623-z (bias of global downscaled products, Hawaiʻi); Shin et al. 2025, BMC Ecol Evol 25:105, doi:10.1186/s12862-025-02442-3 (PMC12522742); Merkenschlager et al. 2023, Ecol Evol, doi:10.1002/ece3.10553 (PMC10534195; bioclim from ERA5-Land vs WorldClim, the closest study to layer 2); Booth 2022, Austral Ecol 47:1506, doi:10.1111/aec.13234 (checking bioclim variables that mix temperature and rain); Kriticos et al. 2012, MEE, doi:10.1111/j.2041-210X.2011.00134.x (CliMond). Paywalled: Bobrowski & Schickhoff 2017, Ecol Model 359:92, doi:10.1016/j.ecolmodel.2017.05.021; Abdulwahab et al. 2022, Ecol Model 471:110042, doi:10.1016/j.ecolmodel.2022.110042; Jara & Lampe-Huenul 2025, QSR, doi:10.1016/j.quascirev.2025.109414 (least relevant).

### Idea for later · Do the errors matter for phenology? (not planned)

From the validation literature (biological proxies, Manvailer & Hamann 2024; v3 reading, 31 December 2026). Test whether CHELSA's errors matter ecologically with observed phenology: leaf-out and flowering dates from the PEP725 network in the Netherlands, Germany and Switzerland, modelled with growing-degree days or a chilling-forcing model from station weather and from CHELSA at the same sites; compare fit and predicted dates. Cheaper than the virtual-species test (point 1 of version 2) and with real organisms. Cautions: PEP725 sites rarely coincide with weather stations (distance rule needed); phenology models absorb constant biases when fitted per product, so the test must transfer (fit on stations, predict with CHELSA) as well as refit; data licence to check. An option after the manuscript outline, beside the virtual-species and ISIMIP3b tests.

### Idea for later · Distribution-based downscaling (evaluation here, building a new project; not planned)

**Scope (maintainer, 1 January 2027).** Evaluating full-distribution products and methods belongs to this project, which is validation; building one (the Swiss pilot, quantile mapping, MBCn, distributional regression) is a new project. Timing: only CHELSAcerra and CERRA (v3 point 17) go into the current manuscript; scoring the other products is a later iteration of this project, after the manuscript, so the paper stays on CHELSA.

Raised in an outside reading of version 3 (ChatGPT, 31 December 2026). Iteration 2 shows that CHELSA downscales the mean climate but keeps ERA5's daily distributions, order and year-to-year variation. A product that models each part separately (chance of rain, wet-day amount, heavy-rain tail, spells, temperature mean, spread and daily range, spatial dependence) from stations, terrain and the reanalysis, with uncertainty, could repair that; a weather generator would be its application. Possible papers: (1) this evaluation, (2) the method with independent validation, (3) a global 1 km product. Cautions before any plan: station-based models are weakest where they are needed (mountains, tropics, sparse networks), and X-B suggests interpolation already works where stations are dense; check the literature on stochastic weather generators, spatial models of extremes and distributional regression for novelty. Literature checked on 1 January 2027 (v3 reading point 16): the methods exist, so the novelty is narrower than first framed. Stochastic and generative downscaling (Daust & Monahan 2025; Rampal et al. 2025; Schmidt et al. 2025; Schillinger et al. 2026, EnScale), multivariate bias correction (Cannon 2017, MBCn) and a station-based stochastic model at points (Wouters et al. 2026, EXSoDOS) all target the full distribution; none is a released, gridded archive anchored to observations. A paper here would contribute that product and its validation, more engineering than method. A smaller option: use our layer-3 measures as a benchmark for such products. A decision for the maintainer's research line, after the manuscript.

**First step of the new project, if taken: a Swiss pilot (added 1 January 2027; not planned).** Question: can stations fix CHELSA's daily distribution at places without a station, or does representativeness cap it? Method: at each station, CHELSA's error in each quantile (by season) against the station; leave one station out, carry its neighbours' quantile errors to it by distance or by regression on height, apply the correction to CHELSA there, and score with layer 3's measures (spread, tails, wet-day frequency, dry spells) against raw CHELSA. Thin the network on purpose to see how skill falls with distance, because leave-one-out in a dense network overstates skill where users need it. Prediction, to be written in the session plan before scoring: temperature quantiles transfer over 20–50 km and clearly beat CHELSA; precipitation tails do not transfer beyond about 10 km; the order of days and years does not improve at all, because no statistical correction changes what comes from the parent (what a better parent does is v3 point 17, CHELSAcerra). Bound: the nugget of v3 point 3's correlogram is the floor no station-based method can beat. Cost: 2–3 sessions. Against: the method is incremental (WorldClim and CHELSA's GPCC correction already interpolate station corrections for means), so the contribution is where the limit lies, not the method; it matters for exposure and extremes, not for species models on 30-year means; it follows layer 3's findings rather than leading them. Background: how full distributions are downscaled (quantile mapping and its relatives, multivariate correction, analogues, statistical models with noise, weather generators, regional models and generative ML) all needs a fine-scale reference for the distribution; at 1 km that exists only at stations, radar or convection-permitting models. Bias adjustment to CHELSA as reference (Dobson et al. 2026) therefore gives ERA5's distribution at 1 km. Scoring products that claim the distribution (CHELSAcerra, CERRA, ERA5-driven EURO-CORDEX and convection-permitting runs, the 0.25° archives over their past period) is the cheaper companion, in line with the benchmark option above.

**Future steps (not planned; step 1 in this project, steps 2–3 a new project, see Scope above).** Of the six families of full-distribution downscaling, we could build three and score one; analogues (need decades of fine daily grids; the national grids are built from our stations and resolve 15–20 km) and weather generators (synthetic series not tied to real days; their spatial part is step 3 again) are not worth doing. A ladder, each step deciding whether the next is worth it:
1. Score what exists (regional models and ML, built by others): CHELSAcerra and CERRA (v3 point 17, inside this project), then ERA5-driven EURO-CORDEX, convection-permitting Alpine runs and the 0.25° archives over their past period. 1–3 sessions. Only this step belongs to this project: CHELSAcerra and CERRA in the current manuscript, the rest in a later iteration.
2. Quantile mapping, the Swiss pilot above (2–3 sessions; public code: xclim's bias adjustment, ibicus, ISIMIP3BASD), with MBCn for several variables together as an add-on (+1 session) if the hot-and-dry share (v3 point 13) matters; score the order in time too, since multivariate correction can damage it (François et al. 2020).
3. Distributional regression with noise, only if step 2's corrections carry across distance: each parameter (mean, spread, chance of rain, wet-day amount) from terrain and ERA5's day, noise added; tied to real days through ERA5, so the measures of order still apply; few predictors with 20–100 stations per region. 3–4 sessions; the core of paper (2) of this idea.
Against the ladder: steps 2 and 3 depend on station density, high in our four regions, so success would overstate what is possible where ecologists need it (mountains with few stations, the tropics); thinning the network covers part of it, and a paper would state that the method is tested in rich networks only. If quantile errors do not carry beyond the nugget of v3 point 3's correlogram, the line stops after step 2.

## Required review after every session

Before marking a session complete, reopen this roadmap and compare its promised outputs with the files, tests and evidence delivered. Record the following in the [session log](log.md) and update this roadmap in the same closeout commit.

- What was completed, with links to evidence and any limitations.
- What remains open, why, and which session will address it. Keep incomplete work visible.
- Whether the work still serves the research question and respects the project scope.
- Which numbered session comes next and whether its planned objective still fits the evidence.

Summarise the review to the user. Preserve the approved numbering and scope unless the user approves a change. Record decisions affecting interpretation in the [decision log](decisions.md).

## Dutch pilot reference

### Study design

Start with the European Netherlands to preserve a 30-year sample while keeping downloads and local processing manageable. Extract a bounding box on the native grid, then mask to Dutch land and document the coastline and island treatment.

Use the [CHELSA daily v2.1 catalogue](https://www.chelsa-climate.org/datasets/chelsa_daily) for variable definitions and the [daily archive](https://zhc-c.s3.cloud.switch.ch/chelsainput/chelsa-daily.html) for file discovery.

| Input | Daily quantity | Analysis unit |
| --- | --- | --- |
| `tas` | Mean near-surface air temperature | °C |
| `tasmin` | Minimum near-surface air temperature | °C |
| `tasmax` | Maximum near-surface air temperature | °C |
| `pr` | GPCC bias-corrected precipitation, including snow water equivalent | mm/day |

Use air temperature at approximately 2 m. Keep uncorrected `prec` out of the series. The initial archive inventory found daily filenames for all four variables in 1990–2019 and no files under the 2020 `pr` prefix. Recheck coverage before extending the baseline.

### Calculation rules

Calculate each annual statistic at each pixel before summarizing across years. Use the sample standard deviation across valid years. Express the precipitation coefficient of variation as 100 times the standard deviation divided by the mean annual total. Flag a zero denominator as undefined. Avoid a Celsius temperature coefficient of variation because its value depends on the temperature scale’s arbitrary zero.

For the first maps, count days with `tasmin < 0 °C` and find the longest run of days with `pr < 1 mm/day` within each calendar year. Split runs at 1 January for this annual measure. Preserve continuity across processing chunks. Missing values cannot establish a dry day or a frost-free day.

Start with complete years for each metric and retain the valid-year count. Before mapping, document the minimum number of valid years, how incomplete records affect comparisons, and how to handle near-zero precipitation means. Record decisions affecting results in `docs/decisions.md`.

Report raw variability alongside a detrended sensitivity analysis. Fit a linear trend against calendar year at each pixel and calculate residual standard deviation with two fitted parameters. Keep the trend estimate so users can distinguish long-term change from year-to-year fluctuations.

### Validation design

Match [KNMI daily observations](https://www.knmi.nl/kennis-en-datacentrum/achtergrond/data-ophalen-vanuit-een-script) to their containing grid cells over common valid dates. Check station moves, observation windows, trace precipitation and quality flags. Test the documented 06 UTC boundary against alternatives using the [observed alignment and quality flags](session-2.md). Document any mismatch that cannot be reconciled.

Compare daily distributions and tails, annual means and totals, interannual spread, frost frequency, heavy rainfall and dry-spell duration. Report bias and absolute errors in physical units, agreement in annual anomalies and uncertainty across years. Examine coastal and inland stations separately. Discuss point-to-grid differences and possible overlap between station observations and source data.

### Candidate extensions

| Family | Measures to evaluate |
| --- | --- |
| Interannual spread | Interquartile ranges and standard deviations for calendar months, seasons, growing seasons and user-defined biological windows |
| Temperature extremes | Coldest night, warm days, cold nights, ice days, summer days, tropical nights, diurnal range and warm or cold spell duration |
| Precipitation extremes | Maximum one- and five-day totals, wet spells, wet-day intensity and frequency, counts above fixed thresholds and precipitation on very wet days |
| Within-season variability | Standard deviation and lag-one autocorrelation of daily anomalies, mean absolute successive differences, precipitation concentration and dry-spell distributions |
| Ecological timing and compound events | Growing degree days, growing season length, first and last frost, frost-free period, false springs and simultaneous heat and drought |

Use established ETCCDI definitions where applicable. Specify percentile reference periods, calendar windows, leap-day treatment and spell boundaries before implementation. For daily temperature anomalies, subtract a smoothed day-of-year climatology to separate weather fluctuations from the seasonal cycle.
