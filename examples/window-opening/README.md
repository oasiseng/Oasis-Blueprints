# Example: window opening modifications (homeowner draft)

A three-sheet set for widening two window openings and adding one new opening in an existing
one-story 8" concrete block house. It is drawn the way a homeowner would bring it to an engineer:
the layout, the dimensions and the details are complete, and everything the engineer decides or
confirms is in red and listed as an open item on the first sheet.

| Sheet | What is on it |
| --- | --- |
| S0.0 | Scope of work, site plan, wind parameters, components and cladding zones and pressures, opening schedule, product approvals, open items, structural notes |
| A1.0 | Floor plan, existing and proposed elevation of each opening, window jamb / head / sill |
| S1.0 | Structural elevation of each opening, new jamb reinforcing, drilled and epoxied dowel, sequence of work |

Previews: `preview-cover.png`, `preview-plan-elevations.png`, `preview-opening-details.png`.

## Use it with ChatGPT

[Open the window starter](https://docs.oasisengineering.com/ref/examples/window-opening/starter.html) in a browser. Choose **Try example** to
check the three sheets before using your own data. **Copy prompt**, paste it in chat with your
measurements, check the returned table and paste the final JSON into the starter. **Draw three sheets**
runs the layout audit. Save the HTML and measurements separately. Open the saved HTML and use
**Print / Save as PDF** at 100% on 36 × 24 inch paper. For changes, revise the measurements and rebuild.

The starter runs locally in the browser. The drawing step needs no account, repository access,
Python, Node or chat code execution. Files you give a chat assistant go to that service.
Keep private projects outside this public repository.

### What fits

One-story, 8-inch block houses with one to three new openings or widenings that retain the
existing sill and head. Use [the input prompt](starter/prompt.txt) for field definitions and
[fictional practice data](starter/sample.json) for a complete example. A rectangular footprint
and exterior offsets allow a measured perimeter plan. Other cases show separate wall fragments
or list unplaced openings. Interior partitions and survey geometry are not inferred.

Window sizes and masonry sizes are separate. The starter flags nonpositive nominal clearance.
A positive difference does not establish fit. Wall pressures use the repository wind kit for
ASCE 7-22, Risk Category II. It leaves pressures open for missing required inputs. It does not
assign design pressures to specific products. Red items and detail concepts require engineering
review. The layout badge checks presentation only.

### Reproduce the builds

From the repository root, use Node with no package install. Choose new output paths.

```sh
node examples/window-opening/build_starter.js starter.html
node examples/window-opening/build_starter.js draft.html examples/window-opening/starter/sample.json
python skills/oasis-blueprints/scripts/print.py draft.html draft.pdf --png preview-
```

The last line is optional and uses Playwright and Chromium. The first command builds the same
single-file tool as the docs site. The second accepts any input matching the prompt. Both use
the published example HTML for the embedded fonts, sheet grid, editor, title block, CAD details,
drawing primitives and audit. The measured views in `starter/views.js` run on the template's
`View` class. Only concept details are carried across. The example's other drawings, schedule,
specifications and project metadata are discarded.

## What is made up and what is real

The house, the lot, the address (123 Example St) and the opening sizes are made up. There is no
real owner, firm, permit or survey in this example.

The wind speed is a real look-up, to show how an owner gets it: ASCE Hazard Tool
(https://ascehazardtool.org), ASCE/SEI 7-22, Risk Category II, at a public address in Tampa
(Tampa City Hall): **141 mph**. Exposure C is the owner's choice. Both are
red on the set: the engineer confirms them.

## What is red (for the engineer)

Wind speed and exposure, the wind pressures computed from them, the existing tie beam as the
lintel, the new jamb bar size, lap and grout, the dowel embedment and adhesive, the existing
construction, the window product approval numbers, and the site plan.

A homeowner draft is not engineered and is not for permit or construction until an engineer has
completed the red items, checked the rest and sealed the set.

## Files

- `window-opening-homeowner-draft.html` / `.pdf`: the set.
- `build_example.py`: builds the set. `python3 build_example.py out.html` from this directory (Python 3 and Node). It defaults to the bundled HTML. The older `python3 build_example.py compatible-template.html out.html` form still works.
- `bdraw_ex.py`: the drawings (floor plan, elevations, details, site plan). `det.py`: the drawing kit.
- `windkit/`: the wind components-and-cladding kit. The owner's inputs are in `windkit/wind_spec.json`.
- `s00_notes.html`: the general structural notes.
- `STARTER_PROMPT.md`: the prompt a homeowner pastes into a new chat to start their own draft from this example.

## Editing the fictional showcase by hand (maintainers)

1. Measure: overall house size, each opening (existing width, wanted width, height, sill height), which wall it is on.
2. Look up your wind speed at https://ascehazardtool.org (ASCE/SEI 7-22, Risk Category II for a house).
3. Update `OP` and `plan()` in `bdraw_ex.py`, `windkit/wind_spec.json` and the hardcoded scope, schedule, titles, notes and product references in `build_example.py` together. Use the starter for actual homeowner input.
4. Rebuild, review every sheet, and take the set to your engineer with the red items open.
