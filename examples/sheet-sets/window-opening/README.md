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

## What is made up and what is real

The house, the lot, the address (123 Example St) and the opening sizes are made up. There is no
real owner, firm, permit or survey in this example.

The wind speed is a real look-up, to show how an owner gets it: ASCE Hazard Tool
(https://ascehazardtool.org), ASCE/SEI 7-22, Risk Category II, at a public address in Tampa
(315 E Kennedy Blvd, Tampa, FL 33602): **141 mph**. Exposure C is the owner's choice. Both are
red on the set: the engineer confirms them.

## What is red (for the engineer)

Wind speed and exposure, the wind pressures computed from them, the existing tie beam as the
lintel, the new jamb bar size, lap and grout, the dowel embedment and adhesive, the existing
construction, the window product approval numbers, and the site plan.

A homeowner draft is not engineered and is not for permit or construction until an engineer has
completed the red items, checked the rest and sealed the set.

## Files

- `window-opening-homeowner-draft.html` / `.pdf`: the set.
- `build_example.py`: builds the set. `python3 build_example.py <a set .html from this repo, used as the template> out.html`
- `bdraw_ex.py`: the drawings (floor plan, elevations, details, site plan). `det.py`: the drawing kit.
- `windkit/`: the wind components-and-cladding kit. The owner's inputs are in `windkit/wind_spec.json`.
- `s00_notes.html`: the general structural notes.
- `STARTER_PROMPT.md`: the prompt a homeowner pastes into a new chat to start their own draft from this example.

## To make it your own

1. Measure: overall house size, each opening (existing width, wanted width, height, sill height), which wall it is on.
2. Look up your wind speed at https://ascehazardtool.org (ASCE/SEI 7-22, Risk Category II for a house).
3. Change the openings in `bdraw_ex.py` (`OP`), the plan in `plan()`, and the wind inputs in `windkit/wind_spec.json`.
4. Rebuild, review every sheet, and take the set to your engineer with the red items open.
