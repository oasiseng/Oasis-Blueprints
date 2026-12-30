# Oasis Blueprints (plan and review edition)

Plan a construction drawing set with Claude before anyone draws it, or check a plan set you already have. Made by
Oasis Engineering, a licensed engineering firm, for engineers, contractors,
drafters and owners.

**This edition does not draw the sheets.** It holds no code: only instructions and reference data. The full
edition, which draws true-scale sheets as HTML and PDF from the project file this edition writes, is free and
open source: see "The full edition" below.

## What it does

| You ask | You get |
|---|---|
| "What sheets does a permit set for a detached ADU need?" | A proposed sheet index for that project type, with how common each sheet was across past permit sets |
| "Plan the drawings for a 12 by 16 ft deck." | The sheet list, candidate standard details, and every question the engineer still has to answer |
| "Write the project file for this job." | A `project.json` in the Oasis Blueprints format, ready for the full edition to build from |
| "Yes, get it ready to draw." | The project file, the questions to answer first, and a request to paste into the full edition, which draws the sheets |
| "Review this plan set. What is missing?" | A completeness check against the sheet standard and against what sets of that type usually contain |

## What is inside

One skill, `oasis-blueprints`, with:

- the sheet standard: what each sheet is for, what the colours mean, how notes are worded
- the project file reference and two sample project files
- a drawing map: what past permit sets of each project type contained (sheets, details, note blocks), as counts
- an index of the finished example sets in the repository, to show the one closest to your job
- the index of the standard detail library: title, category, scale, and whether the engineer has checked each one

The drawing map counts what past sets contained. It is evidence, not a code requirement.

## What a plan from this plugin is, and is not

Every plan is a **draft**. The plugin organizes what it is given; it does not do the engineering. It does not
choose member sizes, connections, footings or loads. Anything it was not given is listed as an open item for a
licensed engineer to answer. A completeness review is not a structural or code review.

## What the plugin runs, sends and fetches

Nothing. This edition holds instructions and reference data, no code. It contacts no server and asks for no sign-in.

## Privacy

The plugin collects nothing and sends nothing to Oasis Engineering. Full statement:
[Privacy](https://github.com/oasiseng/Oasis-Blueprints/blob/claude-directory/plugin/PRIVACY.md)
(also in this folder as `PRIVACY.md`).

## The full edition

This edition plans the set; the full edition draws it. When a plan is ready, Claude offers to prepare the job for the
full edition and does so only if you say yes. You then add the full edition yourself, give it the project file, and get
true-scale draft sheets as HTML and PDF. It also has the drawing code, the standard details as drawings, and worked
examples: a deck, a sunroom, a site plan, a pool and a manufactured home foundation among them.

Source, examples and documentation: [repository](https://github.com/oasiseng/Oasis-Blueprints) and
[documentation site](https://docs.oasisengineering.com). This edition is built from that repository.

## License

MIT License, Copyright (c) 2026 Oasis Engineering, LLC.
