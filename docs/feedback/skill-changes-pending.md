# Skill changes waiting for the end of the feedback round

Feedback that changes a skill is collected here during a feedback round and applied in one shared-skills PR (NSkyllas/agent-baseline) when the maintainer closes the round. Feedback on a report goes to the report part of the skills (science-story, "Reports and manuscripts"); to the manuscript part only when the maintainer says so. Delete each entry once it is merged.

## Round on the iteration 2 report, version 1

1. **Explain a measure where it first appears** (feedback point 9). Into science-story, after "Make slides only when the maintainer asks for a presentation.", as the first item of a new list "Writing a report":

   > Writing a report. The maintainer's feedback on reports that concerns how to write them collects here.
   >
   > - **Explain a measure where it first appears.** Assume a reader with little statistical background. Where a report first uses a statistical measure (an error, a ratio, a correlation, an interval, a test), say in plain words what it measures, give its formula when that helps, and say why it was chosen over the usual alternative. For example: "the mean absolute error, the average of |product − station| over stations, is the error at a typical station; RMSE would let a few stations set the score". Later mentions use the name only.

   Drafted on branch `science-review-explain-measures` (PR #12, closed to be batched).

2. **Open each section with what the findings mean** (feedback point 10, agreed; depth as in the layer 1 draft, roughly five times the v1 openings). Into the same "Writing a report" list:

   > - **Open each section with what the findings mean.** After a section title, before the first table, write a paragraph that interprets: the finding in one sentence, then what it means for someone using the data, which explanation the report tests (and where) and which is only a possibility, labelled so. More words, not more numbers: the numbers stay in the tables. One such paragraph per section and per analysis.

3. **Motivate each kind of main product where it is introduced** (feedback point 12, agreed). Into the same "Writing a report" list:

   > - **Motivate each kind of main product where it is introduced.** Before a new kind of dataset is used (a 30-year climatology, a monthly or daily series, a reanalysis, a grid built from stations), say how ecologists use it and why it is in this study. One or two sentences with a source.

4. **Explain measures and products in one place** (feedback point 13, agreed; changes the wording of items 1 and 3 above). Items 1 and 3 are met by one short section near the start of a report, "How to read this report": one sentence per measure (formula where it helps, why it was chosen) and per kind of product (how ecologists use it, why it is in the study). Later sections use the names and refer back. When applying, merge items 1, 3 and 4 into one rule of that form.

5. **Say what was measured: precipitation, not rain** (feedback point 17, agreed). Into the "Writing a report" list:

   > - **Name what was measured.** Products and gauges give total precipitation, rain and snow together; call it precipitation, defined once, and use "rain" only where liquid water is meant. When a study needs rain alone, say where the snow split comes from.

6. **Check how the agreed points interact before changing anything** (raised by the maintainer after the round closed). Into science-review, "Report round", a step between Sort and Plan:

   > 3. **Check interactions.** Before planning, go through the agreed points in pairs: does one change the meaning, the data or the result of another (a new threshold on a measure that another point redefines, a recount that would change a scored prediction, two sections that now say the same)? Write each interaction and its proposed adjustment in the feedback log, and let the maintainer decide those that are choices.

   (Renumber the later steps.) This concerns the feedback process, so it goes to science-review, not to the report-writing list.

