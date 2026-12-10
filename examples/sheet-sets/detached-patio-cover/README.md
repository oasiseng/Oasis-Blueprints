# Detached patio cover

A six-sheet set for a freestanding 18 ft x 20 ft open patio cover beside a pool: six wood posts on concrete
footings, two beam lines, rafters at 12 in and a low-slope metal roof. Cover, site plan, structural notes and wind
design, foundation and roof framing plans, elevations, and details with the roof uplift schedule. It is a finished
set, released for construction, published as an example of a small new detached structure.

![Cover](preview-cover.png)
![Foundation and roof framing plans](preview-framing.png)

| Sheet | What is on it | Preview |
|---|---|---|
| A0.0 | Scope, design criteria, project information, abbreviations, symbols, general and construction notes, sheet index | [cover](preview-cover.png) |
| C1.0 | Site plan of an example lot, site data, site notes | [site plan](preview-site.png) |
| S0.0 | Design loads, wind design data (120 mph, exposure C), roof wind zones, roof components and cladding pressures, structural notes | [structural notes](preview-notes.png) |
| S1.0 | Foundation plan, roof framing plan, framing schedule | [plans](preview-framing.png) |
| S1.1 | Front and side elevations | [elevations](preview-elevations.png) |
| S2.0 | Post footing, spread footing option, beam to post, rafter to beam and roof diaphragm details; wind design and roof uplift schedule | [details](preview-details.png) |

## What is here

| File | What it is |
|---|---|
| `project.json` | The project file: sheets, panels, notes and tables, placeholders |
| `cadset.js` | Job type `cadset`, a copy of the one in `residential-set/`. The sheet data on its last line holds one page per drawing (SVG from `source/pdraw.py`) and the A0.0 symbols legend |
| `source/pdraw.py` | The drawings: site plan, plans, elevations, details and roof wind zones, in model inches |
| `source/det.py` | The small drawing kit `pdraw.py` uses: lumber, concrete, leaders, dimensions, hatches |
| `source/make_pages.py` | Writes the drawings from `pdraw.py` into the sheet data in `cadset.js` |

## Build it

From the repository root:

```bash
python examples/sheet-sets/detached-patio-cover/source/make_pages.py      # only after changing a drawing
python skills/oasis-blueprints/scripts/build.py examples/sheet-sets/detached-patio-cover/project.json detached-patio-cover.html
python skills/oasis-blueprints/scripts/print.py detached-patio-cover.html detached-patio-cover.pdf
```

## What is a placeholder

- Address, city and zip (`123 Example St, Anytown, FL 00000`), jurisdiction, project number (`EX-002`) and permit
  number (`PERMIT-000000`).
- Owner, contractor, firm block, drafter and checker.
- The lot on C1.0 is invented, as are its dimensions and setbacks. There is no flood information.
- The 811 mark is a text box.

## Known limits

- The drawings are SVG drawn by script, not CAD: a changed member or dimension is changed in `pdraw.py` and the
  pages are written again with `make_pages.py`.
- The roof pressures are components and cladding for roof zones 1, 2 and 3 only; overhang pressures are not
  tabulated.

A set is a draft until a licensed engineer seals it. This example is not a design for any site.
