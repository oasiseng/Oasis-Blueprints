# Changelog

Versions follow `plugin/.claude-plugin/plugin.json`. Each entry says what changed for someone using the skill.

## Unreleased

- New skill, `responsible-charge`: what a licensed engineer has to do before sealing a job that arrives as plans an owner,
  a contractor or an AI drew. It holds a short protocol (three tests for independent work, ten decisions that have to be
  the engineer's, eight steps, who does what), what the boards' own text says in Florida, Texas, Missouri and Oregon with
  links and the date read, contract and client wording, and `gate.py`, which checks the job's record. The gate stops when
  the job is set up as "review and stamp", when a decision was made after the sheets were drawn, when a source or a reason
  leans on the client's set, when an open item is left on the sheets, or when a file changed after it was checked. It never
  calls a set approved or sealed. Version 0.1; no board has reviewed it.
- The drawing skill treats plans that someone else drew as the brief: their engineering values come in as open items
  until the engineer decides them.

- Window openings now have a browser starter and matching Node command. ChatGPT or another assistant
  can prepare measurements for the same three-sheet template, with a layout check before download.
  The example also rebuilds from its own public HTML without rewriting the tracked wind results.

- New example, `examples/sheet-sets/swimming-pool/`: a draft eight-sheet set for an in-ground shotcrete pool (cover,
  site plan, pool shell and steel, child barrier, piping, equipment and pump, pool fittings, electrical and bonding), with
  the engineer's questions open. Its own job type, `pool.js`, draws every sheet from one geometry: change the distance to
  the house or the size of the pool and all the views follow. The pump curve is drawn from points in the project file. It
  started as a real job and was anonymized: the house, the lot and the names are placeholders, and the equipment is named
  as it was picked. Each pipe and wire has one colour on every sheet, with the key on P4.0, and on the barrier sheet green
  keeps a child out and orange still needs protecting. Its README links a free tool, the Backyard pool designer.
- The kit has line colours for pipes, conduits and wires. `PAL.line` holds the colour, weight and dash of seven of them,
  `v.run(points, kind)` draws one on a plan, and the sheet standard says when to use them. Blue, grey, red and the hold
  orange keep their meaning. A set that does not call `v.run` prints exactly as before.
- New example, `examples/sheet-sets/detached-patio-cover/`: a finished six-sheet set for a freestanding patio cover
  (cover, site plan, structural notes and wind design, plans, elevations, details), built with the `cadset` job type
  from drawings made by script.
- New job type, `manufactured-home`: a permanent pier foundation, a site plan and freestanding entry decks for a
  multi-section HUD-code manufactured home. It draws three field sheets from one project file, each with its own
  view (`sheets[].view`: `site`, `foundation`, `deck`) and, through `sheetData`, its own summary, facts and
  construction steps. The site plan is laid out from the lot, the home and the services, so it works for other lots
  of about the same size. Data reference: `references/manufactured-home.md`. Sample:
  `assets/samples/manufactured-home/`; example: `examples/sheet-sets/manufactured-home/` (a draft, with the
  engineer's questions open). It started as a real job and was anonymized: the lot, the address, the names and the
  home model are placeholders, and the engineering values are left to the engineer.
- Fixed: a detail marked `nts: true` (a table, a legend) printed a scale and a scale bar. It now says "Not to
  scale", as extras already did. 1:64 now prints as 3/16" = 1'-0".
- Fixed: the `sunroom` section drew the slab, decking and roofing to fixed lengths (152 and 145 in), so a roof
  deeper or shallower than the sample's 144 in showed roofing that stopped short of, or ran past, the rafters.
  They now follow `geometry.roofD`. The sample draws exactly as before.
- Wind components and cladding kit (`wind-cc-kit/`, engine 1.2.0, drawing 1.1.0, panels 1.1.0). The sample sheet
  draws exactly as before.
  - Fixed: a low-slope roof 1.2 h wide or less has no Zone 1, but the sheet printed a Zone 1 "field" row for it,
    about a quarter less uplift than the Zone 2 value that applies across such a roof. A zone with no area on the
    roof now gets no row and no legend entry, and the pressures panel says which zones are missing.
  - Fixed: the low-slope zone drawing cut the Zone 3 corner legs along the long edges to half the roof width (10 ft
    instead of 18 ft on a 60 x 20 ft roof with h = 30 ft), under a dimension line labelled 0.6h = 18 ft.
  - Fixed: a spec with no roof pitch, or with the slope typed as text, printed pressures for a flat roof (or for the
    27 to 45 degree gable figure) with the roof attributed to the engineer. A missing or non-numeric slope is now an
    open item, as are the roof type above 7 degrees and the ridge height above 10 degrees. A missing `enclosure` is
    an open item too: it used to be filled in as "enclosed", the class with the smallest internal pressure. A
    `walls_only` sheet may still leave the slope out, and its wall pressures then take no 10% reduction (they used
    to take it as if the roof were flat).
  - Fixed: a case the engine does not cover (a monoslope roof over 3 degrees, a roof over 60 ft) left the three
    panels empty, or between 3 and 7 degrees printed the low-slope figure without comment. The panels now say what
    is not covered.
- Documentation site: a guide for homeowners and DIY builders, "Homeowner draft: widen a window opening", step by
  step with the window opening example and its sample files; the window example is in the gallery. The gallery also publishes an example folder
  outside `examples/sheet-sets/` whose `example.json` names a set it ships already built.
- Window starter: the wind pressure table prints at note size (it took the title block's size), an existing opening
  whose position is unknown is marked "Position TBC", and an answer with blank text fields or a sentence around the
  JSON is accepted.

## 0.4.0 - 2026-11-23

- **The plugin now lives in `plugin/`**, a folder that holds only what an installed copy needs: the two skills, the
  agent, and the detail library and drawing map inside the drawing skill. It is built by `scripts/build_plugin.py`
  and checked against the Claude plugin directory's pre-submission rules by `scripts/check_plugin.py` and
  `tests/test_plugin_bundle.py`. The repository root is no longer the plugin folder, so the examples, the
  documentation site, the kits and the tests are no longer part of an install. The marketplace entry points at
  `./plugin`; the install commands do not change.
- A plugin install now includes the detail library and drawing map (before, only the standalone ZIP did).
- `plugin/README.md` states everything the plugin runs, sends and fetches, including the video skill's one-time
  setup (six Python packages from PyPI, Playwright's Chromium, and the Kokoro voice model).
- The voice model download is now checked against a pinned SHA-256, and a file that does not match is deleted.
- New **plan and review edition** for the Claude plugin directory (`directory-edition/`, built by
  `scripts/build_plugin.py --lite`, published to the branch `claude-directory`): instructions and reference data
  only, no code. It proposes the sheet list and candidate details for a project type, writes the project file, and
  reviews an existing set for gaps. It does not draw sheets and says so; it points to the full edition.

- New skill, **sheet-video** (`skills/sheet-video/`): a narrated, captioned video from a drawing set (PDF or
  HTML) and a script, as a self-contained HTML player and a 1080p MP4, in the user's branding (`brand.json`,
  saved once in `~/.sheet-video/`). Scripts capture PDF or HTML sets with searchable text positions, cut crops,
  speak the narration with a local Kokoro voice, time scenes and captions from the voice, render an original
  music bed, mix to -16 LUFS, build the player, check every frame and export the MP4. Includes a four-scene
  example on the site plan set and a test that builds and plays it.
- New agent, `sheet-video` (`agents/sheet-video.md`): runs the skill on Claude Opus 5.5 at high effort
  (`claude --agent oasis-blueprints:sheet-video`).
- The repository is now also a plugin marketplace (`.claude-plugin/marketplace.json`): install with
  `claude plugin marketplace add oasiseng/oasis-blueprints` and `claude plugin install oasis-blueprints@oasis-blueprints`.

- Panel schedule kit (`panel-schedule-kit/`): an electrical panel schedule laid out like the panel, a matching
  riser diagram and panel notes for a house, ADU or tiny home, from one JSON file, with a sample 200 A, 40-space
  sheet. A separate kit beside the skill; the job-data test now scans it too. It has its own pages on the
  documentation site (Kits), generated from its README and DESIGN.md, and its sample sheet is rebuilt there on
  every push.

- Documentation site at docs.oasisengineering.com (`docs-site/`, Starlight): guides, concepts, the reference pages
  generated from the files the skill ships, and an examples gallery that builds, prints and audits every folder in
  `examples/sheet-sets/` and writes `examples.json`. It is rebuilt and published on every push to `main`, after
  `scripts/check_examples.py` checks that the examples carry placeholders only.

- The site plan example is now the finished set: the building sits in the corner of the lot at 6 ft and
  5 ft setbacks, with a full-width gravel driveway and cross slope, a swale between the wall and the fence
  that runs to the street, a relocated shed, and a picture seen from the south-west. Status is released for
  construction, like the sunroom example.

- Standalone skill releases now include the detail libraries, drawing map, and type map under
  `assets/library/`. Packaging tests build and export from the extracted ZIP without a repository
  checkout, and the release workflow validates the exact archive before publishing.

- Optional credit line: `"credit": true` in a project file prints "Drawn with Oasis-Blueprints ·
  oasisengineering.com/blueprints" in small grey text in the bottom margin of every sheet, outside the border.
  Off by default. The public example sets use it; the samples bundled with the skill do not.
- New example: a 14-sheet residential set whose linework comes from CAD, with its own job type `cadset`
  beside the project file. Anonymized; the site plans, maps and third-party details are left out.
- Detail library: the `residential` collection, ten details from the residential set example (slabs, control
  joint, footings, header and jamb details), converted from its CAD plots and not yet checked by the engineer.
- New example: a 23-sheet draft set for a detached ADU, as a pre-drawn HTML copy. Anonymized; the site plan,
  maps and rendering are left out.
- The examples gallery also publishes a pre-drawn set: a folder with `sheet-set.html` and no `project.json`
  is copied as it is, printed to PDF, checked for overflowing text, and shown as view-only. The detached ADU
  example is the first.
- Documentation site: a new home page (what it does, the four steps, the drafter-not-engineer rule, how each
  example was made), and each gallery card says whether a set is drawn by a kit job type, by job-specific code,
  or is a pre-drawn copy.
- Home page: why the project exists (plans as a product people use, not only a permit document) and an
  accessible-first drawing standard.
- Drafter, not engineer: a section on AI limitations and professional responsibility.
- Documentation site: the wind components and cladding kit has its own page under Kits, with a sample sheet
  rebuilt on every push (HTML, PDF, picture), a card in the gallery's Kits row and a link on the home page.

## 0.3.0 - 2026-11-14

### Kit

- Cover: optional property column (`property`) and a general notes band (`generalNotes`); summary keys
  `notesTitle`, `notesSize`, `generalNotesTitle`, `generalNotesColumns`, `generalNotesSize`, `coverTop`.
- New sheet type `figures`, for reference details supplied as images.
- New sheet type `details` and job type `library`: sheets of standard details drawn from the detail library.
  A detail that is missing from the library shows in red and fails the layout audit.
- `field.extras`: a row of small extra views under the picture on the field sheet.
- A job file may add its own sheet types through `SHEET_TYPES`.
- Status `construction` shows a "Released for construction" band; an issued set with nothing open drops the
  open-items column.
- Fixed: the isometric picture was a mirror image of the job.
- Fixed: the sunroom views ignored `scales` in the project file. They now draw at the scale given.
- Every built HTML carries a source and license note in its head and in the Edit panel. It is never printed.

### Libraries

- Detail library (`library/details/`): the `typical` collection, 72 details converted from CAD.
- Detail library: the `site` collection, with a typical swale section and the site plan general notes.
- Drawing map (`library/drawing-map/`): what a standard set of each project type contains, counted from 30
  residential permit sets, with a page and a picture for each type.
- Type map (`library/type-map.json`): how job types, project types, sheet kinds and detail categories line up.

### Examples

- The sunroom repair example is now a finished three-sheet set: cover, site plan and framing sheet.
- New example: a 12-sheet set of the typical details.
- New example: a two-sheet site plan for a detached accessory building, drawn from a survey extract, with
  its own job type `siteplan` beside the project file (site plan, enlarged plan, side-yard section, swale
  section, stormwater check, building footprint).
- The samples bundled with the skill are now in `assets/samples/` (`deck`, `sunroom`). The folder was
  called `examples` before, the same word as the showcase sets.

### Repository

- The license names Oasis Engineering, LLC as the copyright holder.
- The Project Context Protocol material and the wind-calculation playbooks moved out of this repository.
- `CONTRIBUTING.md`: how to add an example and anonymize a real job. A test checks that no real job data is
  in the repository.
- Tests run on every pull request; a tagged version builds the skill zip and attaches it to a release.

## 0.2.0

First public version: the drawing kit, the `deck` and `sunroom` job types, the in-browser Edit panel, PDF
export with a layout audit, and the plugin manifest.
