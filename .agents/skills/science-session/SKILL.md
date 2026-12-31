---
name: science-session
description: How to start, run and close one piece of research (a session, phase or experiment). Use when planning an analysis, before scoring or testing anything, and when reporting a session as finished.
---

# Science session

Read the `science-philosophy` skill once at the start. Load the others only when the work reaches them: `science-data` for files, `science-analysis` for tests, `science-story` for writing, `science-review` before handover, and the field skill for the subject.

The plan, its numbering and any extra steps are in the `project` skill. This skill holds what applies to every session.

## Skills are shared

Every change to how research is done goes to the shared skills in the baseline named in `.agents/settings.yml`, as a PR there, so that every science repo, present and future, gets it. This holds also when the change came up in one repo. The `project` skill holds only that repo's facts: its plan, paths, commands, data, machines and gotchas. When a rule seems to belong to one repo only, write it generally in the baseline anyway, or ask the maintainer.

## Messages in chat

- Keep messages shorter than the report text.
- Explain more for pivotal decisions with large consequences.
- The maintainer will ask when something is unclear.

## Starting a new project

Agree one page with the maintainer before downloading or coding: the question, who will use the answer and for what, the data available and who owns them, what is out of scope, and what would count as done. Split the work into sessions from there.

## 1. Before starting

- Read the research plan and the results this session builds on. Write down which relevant numbers are already known.
- Look for what is already published: reviews, the papers behind the data and methods, and work that disagrees. Read the passage that supports a claim before citing it. Never cite from memory or from a search summary, and say when only the abstract was read.
- State the question in one sentence, and what answer would change a conclusion.
- Say for each part whether it is a **test** (question and rule fixed beforehand) or **exploratory** (looking for patterns). Both are fine. Presenting one as the other is not.
- Raise scope changes, large downloads and choices that need the maintainer now, not halfway.
- Weigh every proposal, the maintainer's or your own, before working on it (`science-review`, "Weigh every proposal").
- Explain in plain language each choice that could change a conclusion, with the options. Check that it is understood before asking for approval.

## 2. Fix the rules before scoring

For every test, write a protocol and commit it before any new score is calculated. It holds:

- the question, data, exclusions and minimum sample;
- the measures, the simple alternatives to beat and the source of uncertainty;
- the labels or thresholds that decide the outcome, each with its reason;
- for each claim that explains a result (why a product errs, what causes a pattern): a prediction, why it is expected and exactly when it holds;
- which expected results are already partly known.

Predictions are for explanations. A result that describes (how large an error is, how a product compares) is reported as an estimate with its uncertainty, without a Held or Failed verdict, and known results are context, not tests. Never sum predictions into a score: they differ in weight and are not independent.

Afterwards, list every deviation in a section "Changes after scoring", with its reason. Never edit the original rule silently.

## 3. While working

- Test code on made-up data with a known answer before using it on real data.
- When a result looks surprising, check the calculation first and the explanation second.
- Checks added after seeing results are welcome. Label them exploratory.

## 4. Check before reporting

- Recalculate key numbers by a second, independent route. Investigate every mismatch, including one caused by the check itself.
- Confirm units, dates, alignment, missing data and sample sizes.
- Repeat the main result without doubtful data.
- Run the project's tests and checks.

## 5. Discuss before concluding

**Do not decide or interpret for the maintainer before they understand the results.**

- Show the results and how they came about, in plain language and without a verdict on what they mean.
- Offer interpretations as proposals, with what supports and weakens each.
- Let the maintainer ask and disagree. Only then write conclusions as settled.
- When a text must exist before that discussion, mark its interpretations as proposed.
- List smaller choices made along the way, so that they can be judged too.

## 6. Close the session

- Compare the promised outputs with the files, tests and evidence delivered.
- Report predictions that failed as failed, even when a later check explains them.
- Record decisions that affect results, open items and limits. Update the plan and log in the same commit.
- Do not change the plan's scope or numbering, or an agreed result, without the maintainer.
- Pass any text the maintainer will read through the `science-review` skill.
- Tell the maintainer what was found, how sure it is, what failed and what comes next.
