# Oasis-Blueprints

Engineering and construction drawings as HTML. No CAD, no DWG.

Building departments ask for a PDF, not a DWG. So the drawing can be a web page: one self-contained HTML
file per job, 24 × 36 in sheets, every view at a stated true scale, printed to PDF by any browser.
Oasis-Blueprints is an Agent Skill, packaged as a Claude plugin, that draws that set from a described job,
with your own company and logo in the title block.

**Documentation:** [docs.oasisengineering.com](https://docs.oasisengineering.com/): guides, reference and the examples gallery.

![Field sheet of the sunroom repair example](examples/sheet-sets/sunroom-repair/preview-field.png)

## Start here

<!-- Try it in the browser: https://oasisengineering.com/blueprints/try/ (add this line once the page is confirmed live) -->
- **Use ChatGPT for a window draft** with the [browser starter](https://docs.oasisengineering.com/ref/examples/window-opening/starter.html) and [walkthrough](https://docs.oasisengineering.com/guides/homeowner-window/). No installation needed.
- **Install it** as a Claude plugin or as a skill in your assistant: see [Use it](#use-it).
- **Build a set by hand** with Python and nothing else: see [By hand](#use-it).
- **See what it makes** first: the finished sets under [Examples](#examples).

## Find your way around

| You want | Go to |
|---|---|
| The skill: workflow, drawing kit, job types | [`skills/oasis-blueprints/`](skills/oasis-blueprints/SKILL.md) |
| Finished example sets | [`examples/sheet-sets/`](examples/sheet-sets/) and [Examples](#examples) below |
| Standard details the kit can draw | [Detail library](library/details/README.md) |
| What a set of each project type usually contains | [Drawing map](library/drawing-map/types/README.md) |
| How those three line up | [Libraries](library/README.md) |
| Engineering from plans that an owner, a contractor or an AI prepared | [Responsible Charge Protocol](skills/responsible-charge/references/protocol.md) |
| An electrical panel schedule and riser for a house, ADU or tiny home | [Panel schedule kit](panel-schedule-kit/README.md) |
| Wind pressures on windows, doors, walls and roofing, with the zone drawing | [Wind components and cladding kit](wind-cc-kit/README.md) |
| A narrated HTML + MP4 video made from a drawing set (PDF or HTML) | [Sheet video](#videos-from-a-drawing-set) |
| **Free tool:** pick a pool shape and depth before anything is drawn, and see who can stand in it | [Backyard pool designer](https://claude.ai/artifact/McGGMDVBDEHBCsmiZ4HES7), in the browser |

## What a set looks like

- **Cover** for the office and the plan reviewer: the job in one sentence, scope, notes, design criteria
  and the list of open items.
- **Field sheet** for the person building it: a picture of the finished job, numbered steps with a small
  picture each, a plan, a section and the connection details.
- **Colour is meaning**: blue is new work, grey is existing, red is waiting on the engineer, orange is a hold.
  Where pipes or wires share a sheet, each line also has its own colour, with a key.

## The rule it is built around

**The model is the drafter, not the engineer.** It never supplies a member size, anchor, footing or load
on its own. Anything the user did not give becomes an open item, shows red on the sheets, is counted in
the title block, and blocks the set from being issued until the engineer of record answers it. The built
HTML has an **Edit** button for typing those answers, filling the title block and swapping the logo, then
**Print / Save as PDF**.

The kit draws and checks layout. It does not design or check structure, and a set is a draft until a
licensed engineer closes the open items and seals it.

## Examples

Open the live sets in a browser. The project files that produced them are in `examples/sheet-sets/`.

`examples/` holds the showcase sets. `skills/oasis-blueprints/assets/samples/` holds the minimal samples
bundled with the skill, which the tests also use; they are not the same sets. To add an example, see
[CONTRIBUTING.md](CONTRIBUTING.md).

- **Sunroom repair** is a finished set, released for construction, with three sheets: a cover (scope,
  design criteria, property record and general notes), a site plan, and a framing sheet with the plan,
  section and redrawn details. Its own drawing code, `sunroom.js`, sits beside its project file. Names,
  address, permit numbers and the lot are placeholders.
- **Site plan** is a finished two-sheet set for a detached accessory building in the corner of a lot: a
  cover with the scope, project information, site notes and general notes, and one sheet with the site plan
  drawn from a survey, an enlarged plan with proposed grades, a section through the side-yard swale, a
  typical swale section, a stormwater check and the building footprint. It shows a building placed by two
  setbacks, a gravel driveway with a cross slope, a swale sized against the roof area and a shed relocated
  by the owner. Its drawing code, `siteplan.js`, sits beside its project file. The lot, streets, names and
  numbers are placeholders.
- **Residential set from CAD** is a 14-sheet set for a new house (cover, civil, architectural, electrical,
  structural) whose linework is redrawn from CAD plots. Names, address, parcel and elevations are placeholders,
  and the site plans, maps and third-party details are left out.
- **Detached patio cover** is a finished six-sheet set for a new detached structure, a freestanding open patio
  cover beside a pool, with a site plan, structural notes and wind design, plans, elevations and details. Its
  drawings are drawn by script (`source/pdraw.py`) and placed by the `cadset` job type. The address, names and lot
  are placeholders.
- **Detached ADU** is a 23-sheet draft set for a small accessory dwelling, with mechanical and plumbing
  sheets as well. It is published as a pre-drawn HTML copy; its project file follows when the job is final.
  Names, address and parcel are placeholders, and the site plan, maps and rendering are left out.
- **Manufactured home foundation** is a draft four-sheet set for a multi-section HUD-code home: a cover, a site
  plan, a foundation sheet (pier plan, two sections, four details and an illustrated construction sequence) and an
  entry deck sheet. It uses the `manufactured-home` job type, which ships with the kit. It started as a real job;
  the lot, address, names and home model are placeholders, and the loads, anchorage and design criteria are left
  as open items for the engineer.
- **Swimming pool** is a draft eight-sheet set for an in-ground shotcrete pool behind a house: a cover, a site plan, the
  pool shell with its steel, the child barrier, the piping, the equipment pad with its pump curve, the pool fittings and
  the electrical and bonding sheet, each with its own build steps. Its drawing code, `pool.js`, sits beside its project
  file and draws every sheet from one geometry, so the pool moves or changes size on all of them. Each pipe and wire keeps
  one colour on every sheet. The house, the lot and the names are placeholders. The equipment is real, by make and model.
  The free [Backyard pool designer](https://claude.ai/artifact/McGGMDVBDEHBCsmiZ4HES7) goes with it.
- **Freestanding deck** is a draft. It is the example that shows open items in red: the values the
  engineer still owes, counted in the title block and blocking the set from being issued.

| Example | Job type | Open it |
|---|---|---|
| Sunroom repair | `sunroom` (existing + new, imperial), 3 sheets, finished | [Live sheet set](https://oasisengineering.com/blueprints/examples/sunroom-repair/) · [PDF](https://oasisengineering.com/blueprints/examples/sunroom-repair/sheet-set.pdf) · [`project.json`](examples/sheet-sets/sunroom-repair/project.json) |
| Site plan | `siteplan` (survey extract + one new building, decimal feet), 2 sheets, finished | [`project.json`](examples/sheet-sets/site-plan/project.json) · [`siteplan.js`](examples/sheet-sets/site-plan/siteplan.js) · [cover](examples/sheet-sets/site-plan/preview-cover.png) · [site plan sheet](examples/sheet-sets/site-plan/preview-site.png) |
| Residential set from CAD | `cadset` (CAD linework in kit panels, native notes and tables), 14 sheets | [About and how to build](examples/sheet-sets/residential-set/README.md) · [`project.json`](examples/sheet-sets/residential-set/project.json) · [cover](examples/sheet-sets/residential-set/preview-cover.png) |
| Detached patio cover | `cadset` (drawings from `source/pdraw.py` in kit panels, native notes and tables), 6 sheets, finished | [About and how to build](examples/sheet-sets/detached-patio-cover/README.md) · [`project.json`](examples/sheet-sets/detached-patio-cover/project.json) · [cover](examples/sheet-sets/detached-patio-cover/preview-cover.png) · [plans](examples/sheet-sets/detached-patio-cover/preview-framing.png) |
| Detached ADU | pre-drawn copy of a full small-building set (civil, architectural, mechanical, plumbing, electrical, structural), 23 sheets, draft | [About](examples/sheet-sets/adu/README.md) · [`sheet-set.html`](examples/sheet-sets/adu/sheet-set.html) · [cover](examples/sheet-sets/adu/preview-cover.png) |
| Detail library | `library` (sheets of standard details only), 12 sheets | [`project.json`](examples/sheet-sets/detail-library/project.json) · [sheet pictures](library/details/typical/sheets/) |
| Manufactured home foundation | `manufactured-home` (site, foundation and deck sheets from one project file), 4 sheets, draft with open items | [`project.json`](examples/sheet-sets/manufactured-home/project.json) · [cover](examples/sheet-sets/manufactured-home/preview-cover.png) · [site plan](examples/sheet-sets/manufactured-home/preview-site.png) · [foundation](examples/sheet-sets/manufactured-home/preview-foundation.png) · [entry decks](examples/sheet-sets/manufactured-home/preview-deck.png) |
| Swimming pool | `pool` (site, shell, barrier, piping, equipment, fittings and electrical sheets from one project file), 8 sheets, draft with open items | [About and how to build](examples/sheet-sets/swimming-pool/README.md) · [`project.json`](examples/sheet-sets/swimming-pool/project.json) · [`pool.js`](examples/sheet-sets/swimming-pool/pool.js) · [cover](examples/sheet-sets/swimming-pool/preview-cover.png) · [pool plan](examples/sheet-sets/swimming-pool/preview-shell.png) · [child barrier](examples/sheet-sets/swimming-pool/preview-barrier.png) · [piping](examples/sheet-sets/swimming-pool/preview-piping.png) · [equipment and pump](examples/sheet-sets/swimming-pool/preview-equipment.png) |
| Freestanding deck | `deck` (all new, inches or millimeters), draft with open items | [Live sheet set](https://oasisengineering.com/blueprints/examples/deck/) · [PDF](https://oasisengineering.com/blueprints/examples/deck/sheet-set.pdf) · [`project.json`](examples/sheet-sets/deck/project.json) |

![Cover of the sunroom repair example](examples/sheet-sets/sunroom-repair/preview-cover.png)

![Site plan of the sunroom repair example](examples/sheet-sets/sunroom-repair/preview-site.png)

![Site plan sheet of the site plan example](examples/sheet-sets/site-plan/preview-site.png)

## Use it

- **As a Claude plugin.** The plugin is the [`plugin/`](plugin/README.md) folder: the skills, the agent, and the detail
  library. In Claude Code: `/plugin install oasis-blueprints --marketplace oasiseng/Oasis-Blueprints`. Then ask for a
  drawing set and describe the job.
- **From the Claude directory, to plan first.** The
  [directory listing](https://claude.ai/customize/plugins/id/89cb117e-e467-4faf-b1f5-fb1c1a670f24%40anthropic-plugin-directory?via=directory)
  (you need to be signed in to Claude) is the plan and review edition. It works out the sheets, the details and the
  open questions, or checks a set you have. It does not draw. When a plan is ready it offers to prepare the project
  file, and the full plugin above draws the sheets from it.
- **As a skill.** Download `oasis-blueprints.zip` from the [latest release](https://github.com/oasiseng/Oasis-Blueprints/releases/latest)
  or from [oasisengineering.com/blueprints](https://oasisengineering.com/blueprints/), and upload it where your assistant manages skills. The same folder loads in other assistants that
  support Agent Skills, including ChatGPT. The release ZIP includes the detail libraries, drawing map,
  and type map under `assets/library/`; no repository checkout or runtime download is needed.
- **As a local Codex skill.** Extract the release ZIP and copy its `oasis-blueprints` folder to `$CODEX_HOME/skills/oasis-blueprints`
  (or `~/.codex/skills/oasis-blueprints` when `CODEX_HOME` is unset), retaining its assets, scripts,
  references, and licenses. Invoke `$oasis-blueprints` with the project sources and requested sheets.
- **By hand.** Python 3 standard library only:

  ```bash
  cd skills/oasis-blueprints
  python scripts/build.py assets/samples/deck/project.json deck.html
  python scripts/print.py deck.html deck.pdf --png preview-     # optional: needs Playwright + Chromium
  ```

Start with [`skills/oasis-blueprints/SKILL.md`](skills/oasis-blueprints/SKILL.md). A new kind of job is one
JavaScript file of about 150 lines: see
[`references/writing-views.md`](skills/oasis-blueprints/references/writing-views.md).

Supply `--brand my-brand.json` when you have a company file. PDF export needs Playwright and Chromium
in the Python environment used to run the script:

```bash
python -m pip install playwright
python -m playwright install chromium
python -m unittest discover -s tests -v
```

The tests exercise example exports, actual drawing scale in inches and millimetres, blank-criteria
issue checks, local paths containing reserved URL characters, and saving/reopening browser edits.
They validate drafting behavior, not structural adequacy or engineer approval.

## Engineering from plans you already have

Owners, builders and contractors now arrive with detailed plans and calculations, often made with AI. We welcome them.
The **responsible-charge** skill is how an engineer turns that work into sealed documents quickly and properly. The
engineer sets the design basis, checks each proposed item directly, keeps what is right, changes what is not, and issues
documents prepared under their own control. If the plans are right, the sealed set shows the same sizes, and nothing is
changed for the sake of looking different.

- [The protocol](skills/responsible-charge/references/protocol.md): the core principle, what independent engineering
  means, how each kind of outside document is used, another engineer's work, checking in proportion to risk, the AI
  quality policy, and what a machine may and may not do.
- [What the rules say](skills/responsible-charge/references/rules.md): Florida and Texas first, then Missouri, Oregon and
  national guidance. Every line names its kind of authority, its link and the date it was read. Law, guidance and
  firm policy are kept apart.
- [The job record](skills/responsible-charge/references/record.md): one file per job that fills in as the work is done,
  with one acceptance by the engineer for a whole group of decisions.
- [Client, proposal and contract wording](skills/responsible-charge/references/engagement.md), including an answer to
  "can you just stamp my plans?"
- [Ten worked examples](skills/responsible-charge/references/examples.md), from a perfect owner design to a successor
  engineer, a design change and a review-only job.
- A gate that says what stands between a job and its next step. Python standard library only:

  ```bash
  cd skills/responsible-charge
  python scripts/gate.py assets/examples/a-perfect-owner-design/record.json --today 2026-12-29
  python scripts/gate.py assets/examples/h-material-design-change/record.json --today 2026-12-29
  ```

Each finding is a BLOCK, a REVIEW question, an ADVISORY or INFO, and each BLOCK says whether it comes from law, safety,
a contract, the firm's policy or the record itself. A design that matches the proposal is information, not a warning.
The gate reads the record. It cannot tell whether the record is true or the design is adequate, and it never calls a
set approved, compliant or sealed. The protocol is not legal advice, and no board has reviewed it.

## Videos from a drawing set

The plugin also has a video skill, **sheet-video**: give it a drawing set (a PDF, or an HTML set) and a script,
and it makes a narrated, captioned video in your own branding, as one self-contained HTML player and a
1080p MP4. It highlights the real sheets (zooms, rings, tints, flow arrows, pipes drawing on), reads the
narration with a local neural voice, puts an original music bed underneath, and checks every frame
before it hands the video over. Good for a project walkthrough behind a QR code on the plans, a
review video for the city or the owner, or a product explainer.

**Install it once** in Claude Code:

```bash
claude plugin marketplace add oasiseng/oasis-blueprints
claude plugin install oasis-blueprints@oasis-blueprints
```

(or, inside a session, `/plugin marketplace add oasiseng/oasis-blueprints`, then `/plugin install oasis-blueprints@oasis-blueprints`).

**Make a video** with the `sheet-video` agent, which runs on Claude Opus 5.5 at high effort:

```bash
claude --agent oasis-blueprints:sheet-video
```

Then ask, for example: *"Make a project video from plans.pdf and script.md."* On first use it installs
what it needs (Python packages, Chromium, the voice model; ffmpeg must already be installed), asks for
your company name, logo, tagline, website and colours, and saves them to `~/.sheet-video/brand.json` so
every later video uses them. Without a script, it drafts one with you from
[`references/brief-template.md`](skills/sheet-video/references/brief-template.md). It checks the script
against the sheets and asks about anything that does not match before building.

Everything is in [`skills/sheet-video/`](skills/sheet-video/SKILL.md): the workflow, the scripts (each runs on its own,
`--help` explains it), the player, the music, and a four-scene example on the site plan set
(`assets/example/`). The voice is [Kokoro](https://github.com/thewh1teagle/kokoro-onnx) (Apache 2.0) running
locally; the fonts are Barlow (SIL OFL); the music is synthesized by the skill. Listen to every video before
you publish it: the model that builds it cannot hear it.

## Detail library

Standard construction details (slabs, footings, masonry walls, wood framing, roof framing) converted from
CAD into data, so the kit draws them on a sheet at true scale with the same pens and fonts as the rest of
the set. Each detail is one JSON file with an 8-character id. A collection is a folder under
`library/details/` with its own `index.json`: `typical`, with 72 details; `site`, with the two that came
out of the site plan example (a typical swale section and the site plan general notes); and `residential`,
with ten from the residential set example (slab on grade, control joint, footings with and without a stem
wall, cold-formed steel header and jamb details). A project lists the
ids it needs on a sheet of type `details`.

**A library detail is the engineer's drawing, not the drafter's.** It goes on a set only when the engineer
of record says it applies, and nothing inside it (sizes, notes) is edited. The details in `typical` were
converted by machine and are marked "checked by the engineer: not yet" in its index until each has been
compared with its source. The two in `site` were redrawn from a finished set, with the street and survey
names taken out, and carry the same "not yet" mark in [`site/index.json`](library/details/site/index.json)
([sheet picture](library/details/site/sheets/sheet-01.png)). The ten in `residential` were converted from
that set's CAD plots and are also marked "not yet" in
[`residential/index.json`](library/details/residential/index.json)
(sheet pictures [1](library/details/residential/sheets/sheet-01.png) ·
[2](library/details/residential/sheets/sheet-02.png)).

![First sheet of the typical details](library/details/typical/sheets/sheet-01.png)

The full list, with every sheet, is in [`library/details/README.md`](library/details/README.md).

## Drawing map

What a standard set contains, by project type: the sheets in their usual order, the details and the note
blocks, each with how often it appears. It is counted from 30 residential permit sets, with names, addresses
and firms removed. Every type has a page for people and the same content as data for the skill.

![The usual set for a one-story wood-framed house, sheet by sheet](library/drawing-map/types/new-sfr-1-story__wood.png)

**The map counts what past sets contained. It does not say what a new job requires.** Most types rest on one
to three sets so far and are marked thin. Start at [every type](library/drawing-map/types/README.md);
[Libraries](library/README.md) shows how a project type leads to sheets and details.

## Panel schedule kit

An electrical sheet for a single-family house, ADU or tiny home: a panel schedule drawn like the panel itself (odd
circuits on the left, even on the right, breakers on a centre bus, each row tagged Leg A or Leg B), a matching riser
diagram and panel notes, from one JSON file. Plain HTML and SVG on a 36 × 24 in sheet, Python standard library only.
It is a separate kit beside the skill, not a job type yet.

![Sample panel schedule sheet](panel-schedule-kit/example/panel-sheet.png)

Start at [`panel-schedule-kit/README.md`](panel-schedule-kit/README.md); the styling rules are in
[`DESIGN.md`](panel-schedule-kit/DESIGN.md). Like the rest of the kit, it draws and lays out what it is given: the
loads, breaker sizes, wire sizes and protection come from the person responsible for the design.

## Wind components and cladding kit

ASCE 7-22 components and cladding wind pressures as three sheet panels: the wind design parameters, the roof and wall
zone drawing, and the ASD pressure table with its basis. Gable and hip roofs from flat to 45°, walls at any height.
The numbers are computed in the page from one block of data, so the table and the drawing cannot disagree.

![Sample wind sheet](wind-cc-kit/example/wind-sheet.png)

Start at [`wind-cc-kit/README.md`](wind-cc-kit/README.md). It calculates what it is given: the wind speed, exposure and
enclosure come from the engineer, and so do the roof slope and shape. The README says how each coefficient line was
checked and which items are still open.

## What the plugin runs, sends and fetches

The drawing skill runs two Python scripts that ship in this repository, on the machine where the assistant runs code:

- `scripts/build.py` reads your project file, your optional company file and logo, and the kit files that
  ship with the skill, and writes one HTML file. Python standard library only.
- `scripts/print.py` is optional. If Playwright and Chromium are already installed, it opens that HTML in
  headless Chromium to save the PDF, run the layout check and write preview images. It installs nothing.

The responsible-charge skill runs one script, `scripts/gate.py`. It reads the job record you name, the files that
record lists and an optional firm policy file (named on the command line, by the environment variable
`RESPONSIBLE_CHARGE_POLICY`, or kept beside the record), and prints what is open and which policy was in force. It
writes a file only when you ask for a new record, a converted record or the rules page, and changes a record only to
fill in file fingerprints or to record an acceptance or a confirmation you tell it the engineer gave. It never sends a
notice.

These two skills send nothing and fetch nothing: no network calls, no credentials, no hooks, no MCP servers
and no telemetry. The video skill is different in one way: its one-time setup installs six Python packages from
PyPI and Playwright's Chromium, and downloads the Kokoro voice model (about 340 MB) from the kokoro-onnx project's
GitHub release, checked against a pinned SHA-256. After that it runs on your machine and uploads nothing.
[`plugin/README.md`](plugin/README.md) lists every script and what it touches. The bundled Barlow fonts (SIL Open Font License) are copied into the output HTML so a
sheet looks the same on every machine, and the output HTML makes no network requests either. The source
note in each built HTML is static text: its two links are followed only if a person clicks them.

A person stays in the loop by design: every set is a draft with its unanswered engineering questions
shown in red, and it cannot be marked as issued until a licensed engineer has answered each one.

## Privacy

The plugin collects nothing and sends nothing to Oasis Engineering: [PRIVACY.md](PRIVACY.md).

## License and attribution

MIT License, Copyright (c) 2026 Oasis Engineering, LLC. It covers the skill, the kit, the examples and the
libraries. Anyone may fork it, change it and put their own company in the title block.

The license notice stays with any copy of the kit. Each kit file starts with it, so each built HTML carries
it. Each built HTML also has a source note in its head and one line at the foot of the Edit panel. None of
that prints, appears in the PDF or makes a request. Drawings made with the kit belong to whoever prepared
them. The public examples show a credit line in the bottom margin; your own drawings do not unless you set
`"credit": true` in the project file.

To add an example set or change the kit, see [CONTRIBUTING.md](CONTRIBUTING.md). Changes by version are in
[CHANGELOG.md](CHANGELOG.md).

## Repository layout

- `skills/oasis-blueprints/`: the drawing skill: workflow, drawing kit, job types, fonts, and the minimal
  samples in `assets/samples/`
- `skills/responsible-charge/`: the protocol for engineering from plans someone else prepared, the rules behind it, the
  job record, ten examples, and the gate
- `examples/sheet-sets/`: the showcase sets (project file, previews, and for the sunroom and the site plan their own
  drawing code); the built sets are linked above
- `library/details/`: the detail library, one folder per collection
- `library/drawing-map/`: the drawing map and the tool that builds it
- `library/type-map.json`: how job types, project types, sheet kinds and detail categories line up
- `panel-schedule-kit/`: the panel schedule and riser diagram kit, with a sample sheet
- `wind-cc-kit/`: the wind components and cladding kit, with a sample sheet
- `docs-site/`: the documentation site (Starlight), built from the reference files and the examples and published on every push to `main`
- `tests/`: drafting regression tests and the check that no real job data is in the repository
- `.github/workflows/`: runs the tests on every pull request, and builds the skill zip for a release
- `CONTRIBUTING.md`, `CHANGELOG.md`: how to add an example, and what changed in each version
- `plugin/`: the publishable plugin folder (manifest, README, skills, agent, libraries), built by `scripts/build_plugin.py`
- `.claude-plugin/marketplace.json`: lists `plugin/`, so the repository works as a plugin marketplace
- `clawhub/oasis-blueprints/`: the drawing skill as a ClawHub skill folder (MIT-0 there), built by `scripts/build_clawhub.py`
- `directory-edition/`: the code-free plan and review edition listed in the Claude plugin directory, published to the `claude-directory` branch
