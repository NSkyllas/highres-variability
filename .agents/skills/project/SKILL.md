---
name: project
description: What this project is and how it's built — its commands (install, checks, run, updates, audit), its security questions, how it's released, and its gotchas. Read it with the guidelines skill before any work in this repo; the other skills point here for the project's own details.
---

# highres-variability

The research plan is in `docs/roadmap.md`. See `docs/results.md` for the Dutch baseline and `docs/era5.md` for the forcing comparison.

## How work goes here

Use the solo workflow in this section where it differs from the guidelines.

- Track follow-ups in `docs/roadmap.md` and record decisions affecting results
  in `docs/decisions.md`. Create these files when needed. Skip issues and PRs.
- Small requested changes go directly to `main`. For larger analysis changes,
  use `git worktree add .worktrees/<branch> -b <branch> main` and merge
  after the maintainer has reviewed the results.
- Run the checks before committing. Ask before rewriting history, overwriting
  work, committing data, or changing agreed results.
- The remote is `git@github.com:NSkyllas/highres-variability.git`.

## Session alignment

Read the official 18-session plan in `docs/roadmap.md` before starting a research session. At the end of every session, reopen it and follow “Required review after every session”. Check actual deliverables, log the review in `docs/log.md`, update roadmap status and open items, and report alignment and the next numbered objective to the user. Keep analysis, calculation and validation of existing climate products as the scope. Do not develop or improve downscaling methods.

From Session 16 onward, explain results through the products' own methods. Read `docs/chelsa-method.md` before planning, state what the method predicts before scoring, and add a short “Why?” section to the session guide. Label each explanation confirmed, consistent but untested, contradicted, or not explained by the method. Cite the original papers and code.

Follow the `fresh-eyes` skill for every report or guide from Session 17 onward, including the independent reader before handover.

## Setup

The checks use Git, a POSIX shell, jq and Mike Farah’s yq. Notebook validation uses Python 3.

## Checks

Run from the repository root.

- `sh .agents/skills/project/check.sh` checks the 50 MiB file limit, notebook
  JSON and format version, and excludes raw .nc, .grib and .grb files.
- `sh .agents/skills/guidelines/check-settings.sh` validates the settings.
- `sh .agents/skills/housekeeping/check-skill-refs.sh --references` checks links
  between skill documents.

## Run

Run the Python 3.12 modules from the repository root as documented in the README. Use `python -m pytest -q` for the offline tests.

## Upkeep

Python dependency versions are pinned in `requirements.txt`.

## Security

Keep credentials, raw data and unpublished exports out of Git.

## Architecture

Shared skills live under `.agents/skills/`. Edit project-specific instructions
in the project skill. Document the analysis structure as it develops.

## Gotchas

The Claude skills directory is a symlink. Edit the original files.

The laptop has 7 GB of RAM. Run every script that opens the large archives, quick checks included, under
`systemd-run --user --scope -p MemoryMax=1500M -p MemorySwapMax=0`. Without it, systemd-oomd can kill the whole agent session.

## Scientific approach

Read `docs/research-practice.md` before designing analyses or interpreting results.
Use the author's thesis methods as the starting point. Keep physical units,
timing, interannual variability and uncertainty explicit. Introduce new
statistics gradually when they answer a specific unresolved question.
