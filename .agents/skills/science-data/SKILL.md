---
name: science-data
description: Keeping the chain from raw data to result traceable, repeatable and small enough for the computer. Use before downloading, processing, deleting or sharing data, and when adding a script that produces a result.
---

# Science data

**First version, frozen on 22 December 2026 to be tried in use. Not yet corrected line by line.** Anyone should be able to follow a number back to its source. How to judge whether data are good enough is in `science-analysis` and the field skill.

## Record the source

Keep one list of datasets in the project, one row each:

- name, version, provider, and DOI or link;
- download date, period, area, variables and units;
- licence, how to cite it, and whether it may be shared;
- where it is stored, and the script or steps that fetched it.

## Keep the chain

- Never change raw files. Write processed data somewhere else.
- One script takes raw data to processed data, and one takes processed data to each table or figure. No manual steps. If one is unavoidable, write it down.
- Each result names its script and inputs. Commit small result tables with the code.
- Record what was removed, filled or corrected, how many values that affected, and why.
- Pin software versions and fix random seeds.

Before a project or paper closes, rerun at least one main result from the stored data and compare it.

## Large data, small computer

- Estimate the size first. Read points or one region instead of whole files. The `project` skill holds the limits agreed with the maintainer.
- Try one file and check its values with a second reader before the full run.
- Process in blocks, one heavy job at a time, under a memory limit. Write to disk and not to a RAM-backed `/tmp`.
- Save finished pieces, so that an interrupted run can continue.
- Keep only what the project needs. Ask before deleting anything you did not create. Record what was removed and how to get it back.

## Share safely

- Keep credentials, raw data and unpublished data out of Git.
- Check the licence before sharing anything derived from a dataset.
- Data from collaborators, and exact locations of sensitive species, need the owner's permission.
- Publishing or sending data is the maintainer's decision.
