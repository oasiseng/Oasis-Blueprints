# Changelog

Versions follow `plugin/.claude-plugin/plugin.json`. Each entry says what changed for someone using the skill.

## Unreleased

- New `release_check.py`, run by `print.py` on every set issued for permit or released for construction. It fails when
  the PDF holds anything a reader cannot see (hidden, covered or off-sheet text, notes, attachments, scripts, form
  fields, extra metadata, local file paths). Over 10 MB it names the heaviest sheets and saves a light copy with them
  as images, after comparing each one with the original. It refuses a PDF that is already signed. A set released for
  construction does not pass without this check. It needs PyMuPDF and Pillow.

## 0.5.0 - 2026-12-29

- New skill, `responsible-charge`, version 2.0: how a licensed engineer gets from plans that an owner, a contractor,
  another engineer or an AI prepared to sealed documents. A client may bring a complete proposed design. The engineer
  sets the design basis, evaluates each proposed item directly, keeps what is right, and issues documents prepared under
  their own control. A set that matches the proposal in every value is a normal result and raises no warning. (Version
  0.1 was merged in pull request 53 and never released. This replaces it.)
  - `gate.py` reports each finding as BLOCK, REVIEW, ADVISORY or INFO. Every BLOCK names its origin (law, safety,
    contract, firm policy or the record) and says what is wrong, why, which authority applies, what it affects and how
    to fix it. A REVIEW is a question the engineer settles with a short written answer. It checks one step at a time
    (`intake`, `engineering`, `preliminary`, `final`, `issued`), prints JSON with `--json`, and never calls a set
    approved, compliant or sealed.
  - The rules file gives every rule an id, its kind of authority, citation, link, date read, effective date, when it
    applies and what the gate does with it. Only a statute, rule, adopted code or contract can stop the gate as law.
    Board guidance, ethics opinions and model rules are shown as advice. A rule from one state is never applied in
    another, and a state with no rules on file is handled by the engineer's own review instead of a stop.
  - Read again from current sources: Florida (2026 statutes; the Board's rule compilation as of October 5, 2026,
    including the June 2026 amendment to the responsible charge definition), Texas (the Board's handbook effective
    December 10, 2026) and Missouri (20 CSR 2030-13.010 as amended effective August 30, 2026). Florida's rule that
    relying on a sealed soils report or survey is not adopting it, and Texas's rule that building on another license
    holder's work needs written notice whether or not that work was sealed, are now both in the gate.
  - Outside documents are classified one by one (owner sketch, AI drawing, stock plan, product approval, another
    engineer's sealed or unsealed work, and so on) and each kind has its own path. AI involvement changes nothing.
    Document rights are tracked apart from engineering rules.
  - One acceptance by the engineer covers a whole group of decisions. Each accepted item is fingerprinted with
    everything it rests on, so a change reopens what depends on it and nothing else: `--affected` lists it. A
    restyled sheet asks for a document review and reopens no calculation.
  - A firm policy file (`assets/policy.json`) holds what does not change per job: licenses, approved tools, checking
    by risk level, and an AI quality policy that asks for high reasoning or better on engineering analysis and names
    no model. It is labelled as firm policy everywhere it shows. `assets/policy.oasis.example.json` shows Oasis's own
    configuration: the issued set produced by the firm, high reasoning or an equivalent as the minimum, and the
    highest practical setting preferred for safety-critical work. An equivalent validated workflow stands in for a
    setting, and a level a provider adds later goes on the ladder in the policy file.
  - Which policy runs is never a guess. The gate looks for `--policy FILE`, then the file named by the environment
    variable `RESPONSIBLE_CHARGE_POLICY`, then `policy.json` beside the record, then the public default. A firm sets
    the variable once and every job runs under the firm's file, with nothing copied into job folders. A policy that
    was asked for and is missing, unreadable or invalid stops the run with exit code 1: the gate does not fall back to
    the default. A misspelt requirement or level counts as invalid. Every result names the policy in force, on its
    second line and under `policy` in the JSON.
  - A stop is labelled law only for an obligation the text states. A firm's way of meeting it is labelled firm
    policy, a technical requirement is labelled safety, and the protocol's own record keeping is labelled record.
    Producing the issued set anew is Oasis policy. Under the default, sheets edited from a client's file are a
    question for the engineer in every state, and another engineer's sealed sheets go through the successor
    procedure untouched by that policy. A missing acceptance stops as record, with the rule behind it named: the
    obligation to make or approve each decision is the law's, and what the gate can see is that the record of it is
    missing.
  - An acceptance is tied to a snapshot of what it covered. `--accept` writes the acceptance and its snapshot in one
    step, for a whole group, and nothing writes a snapshot afterwards. `--fingerprint` fills in file fingerprints
    only, so an approval given in the morning is never tied to a record changed in the afternoon. An approval on file
    with no snapshot takes the engineer's confirmation of the record as it stands, once for the group: `--confirm`
    writes the confirmation and its snapshot together. A fresh acceptance supersedes it just as well.
  - Texas: the gate shows the notice duty at intake, holds the engineering step until the notice is on record, and
    puts any gap between acceptance and notice to the engineer. It names no number of days, because the rule names
    none.
  - Ten generated examples (`assets/examples/`, A to J), an archive manifest (`--manifest`), a notice draft for an
    earlier engineer (`--notice`, never sent), and `--migrate` for version 0.1 records. Migration keeps everything and
    turns nothing into an acceptance.
  - No longer required, because no rule we could cite asks for it: an alternative on every decision, a second
    calculation for every calculation, a second person's QC or a reason for its absence, three decisions explained
    aloud, a fixed order of dates between drawing and deciding, first client contact before the basis (outside
    Missouri), and reasons that avoid mentioning the client's set.
  - The protocol is not legal advice and no board has reviewed it.
- The drawing skill treats plans that someone else prepared as valuable inputs: their engineering selections come in
  as open items for the engineer to evaluate, and a correct one is kept word for word once accepted.
- Documentation site: "Bring your own plans" for owners and builders, "AI-enabled engineering", the job record and
  the ten examples.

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
