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


## Round on the iteration 2 report, version 2

1. **A sparring partner, not an assistant** (raised by the maintainer on 2026-12-31, after point 2, on CHELSA's formulas, got a "yes, with caveats" and the papers were read to support the idea, not to test it). The existing rule in science-review ("Push back when you honestly disagree") failed twice (v1 points 9–12, v2 point 2): it waits for disagreement to appear, covers only feedback rounds, and its absence cannot be seen. Four changes:

   a. Into science-philosophy, in the maintainer's voice, for all work:

   > - **I want a sparring partner, not an assistant.** Before you agree with an idea, mine or your own, look for the strongest case against it, and say it even when you end up agreeing. Agreement I could have had without asking is worth nothing to me.

   b. Into science-review, replacing "Push back when you honestly disagree", and pointed to from science-session (planning) so it also covers ideas outside a feedback round:

   > **Weigh every proposal before working on it.** A proposal is any idea that would change the work: a feedback point, the maintainer's idea in a session, your own plan. Before any work on it, answer three questions: what it costs (length, time, scope, risk), the strongest case against it or where it would mislead, and whether a cheaper or better option exists. Answer with the verdict first, in one of four forms: agree, agree with changes, disagree, unsure. Then the case against. "Nothing serious against" is allowed, as an explicit line; never leave the case against out. A "yes, with caveats" counts as agreement with changes only if the caveats change what is done. Keep it short: an objection invented to fill the section costs the maintainer's time and weakens the real ones. Then follow the maintainer's decision and log it.

   c. Into science-review, next to the rule above:

   > **Search to test, not to confirm.** When reading sources about a proposal, look also for what speaks against it: which findings it does not explain, where the method differs, which version it really describes.

   d. Into science-analysis, "how strongly to state": the same standard for the agent's own interpretations. An explanation matched to a finding after the fact is a hypothesis until tested, and is labelled so.

2. **Speculation is welcome in the discussion of a report** (maintainer, 2026-12-31, point 3). Into science-story, the "Writing a report" list (report part; manuscript only if the maintainer says so):

   > - **Let the discussion speculate.** A report's discussion may hold reasoned, untested paragraphs (what an error would do to a projection, a threshold or a model) when they help the maintainer think. Label them as reasoning, keep facts in them sourced, and never let them carry a verdict. Strictness belongs to results, not to every paragraph.

   And into science-story's manuscript part (the maintainer asked for both, 2026-12-31):

   > - **Let the Discussion speculate, briefly.** A manuscript's Discussion may hold reasoned, untested implications (what the errors would do to projections, thresholds or models) when they matter to readers. Frame them as implications ("would", "suggests"), ground each step in a cited source or in the study's own results, keep them shorter than in a report, and never state them in the Abstract or Conclusions as findings.
