# Swimming pool

An eight-sheet draft set for a new in-ground pool behind an existing house: 25 x 10 ft of shotcrete, 3'-6" to 4'-0"
deep, with a 10 x 4 ft tanning ledge, a concrete deck, an equipment pad, a removable child fence across the patio
and a screen enclosure by others. The coping sits 5 ft off the house. Ten open items for the engineer show in red.

![Piping](preview-piping.png)
![Equipment and pump](preview-equipment.png)

## Free tool: Backyard pool designer

[![Backyard pool designer: a pool cut open, with four people standing in it and handles to drag its floor and wall](pool-designer.png)](https://claude.ai/artifact/McGGMDVBDEHBCsmiZ4HES7)

**[Open the Backyard pool designer](https://claude.ai/artifact/McGGMDVBDEHBCsmiZ4HES7).** It is free and runs in the browser. Start from one of seven pools, then drag
the floor, the walls or the people, and see who can stand and who has to swim. It adds up the gallons, the digging and
the heat to warm the water, in feet or meters. It opens on a pool as deep as this one. It helps to pick a shape and a
depth before anything is drawn. It does not design the shell.

## The sheets

| Sheet | What is on it | Preview |
|---|---|---|
| P0.0 | Scope, job notes, design criteria, open items, general notes, sheet index | [cover](preview-cover.png) |
| P1.0 | Site plan, a section from the house to the rear lot line, setting out, deck joint, what each permit covers, areas | [site plan](preview-site.png) |
| P2.0 | Pool plan, a section each way, bond beam, wall and floor, ledge and steps, reinforcing | [pool plan](preview-shell.png) |
| P3.0 | Barrier plan, child fence, screen wall and door, fence post, the doors and windows on the pool side and how each is protected | [child barrier](preview-barrier.png) |
| P4.0 | Piping plan, how the water moves, fixtures, main drain and groundwater, pipe sizes, volume and flow | [piping](preview-piping.png) |
| P5.0 | Equipment pad in plan and from the pool side, valves, pump curve with the duty point, head and flows, makes and models, anchors | [equipment and pump](preview-equipment.png) |
| P6.0 | Skimmer, wall inlets, vacuum fitting, lights, bubbler and automatic filler: where each one sits and how it is built into the shell | [pool fittings](preview-fittings.png) |
| P7.0 | Bonding plan with the distances from the water, one-line diagram, bonding wire detail, what gets bonded, lights | [electrical](preview-electrical.png) |

Each field sheet also has a picture and the build steps for its trade.

Blue is new work and grey is the house, as in every set. The pipes and wires have colours of their own, the same on every
sheet: orange-brown suction, ochre vacuum, green return, blue water features, plum fill and overflow, purple 12 V conduit
and a copper bonding wire. The key is on P4.0, and each line has a label or its own dash too. On P3.0 green keeps a child
out and orange still needs protecting.

## What is here

| File | What it is |
|---|---|
| `project.json` | The project file: geometry, notes, tables, pump curve, steps and open items |
| `pool.js` | Job type `pool`: seven views drawn from one geometry, one cover |
| `example.json` | The sheet used for the gallery thumbnail |

## Build it

From the repository root:

```bash
python skills/oasis-blueprints/scripts/build.py examples/sheet-sets/swimming-pool/project.json swimming-pool.html
python skills/oasis-blueprints/scripts/print.py swimming-pool.html swimming-pool.pdf
```

`build.py` finds `pool.js` beside the project file. `print.py` runs the layout audit and writes the PDF.

## Change it

Every view is drawn from `geometry` in `project.json`. Units are inches. x runs east and y north from the west end of
the rear wall of the house, and z runs up from the top of the deck.

- `pool.clear` is the distance from the house wall to the coping. Change it and the pool, the pipes and the bonding wire
  move on every sheet. Move `deck.north` with it, or the deck behind the pool gets narrower.
- `pool` also holds the length, width, depths, ledge, seat, steps, shell and gravel. `deck`, `pad`, `fence`, `house`,
  `lot` and `setback` place the rest. Areas, volume, dimensions and distances from the water are worked out from these.
- `pad` places the heater, filter, pump and salt cell: `s` is inches from the north end of the pad, `t` is inches back
  from its pool side edge. The valves and the pipes follow them.
- `fittings` holds how far below the water the inlets, lights, vacuum fitting and filler sit.
- `pump` holds the pump curves as flow and head points, the duty, the head breakdown and the flow for each use. `units`,
  `valves` and `fittings` are the tables of the equipment and fittings sheets.
- `geometry.steel` and the `pipes`, `equipment`, `circuits` and `feeder` tables hold the engineer's values as text.
- The colour, weight and dash of each pipe and wire come from `PAL.line` in the kit, so they match in any other set.
- A pool that outgrows a view takes a smaller scale on that sheet: `"sheetData": { "shell": { "scales": { "plan": 48 } } }`.
  The layout audit names the views that need it.
- Numbers written in words (the headline, facts, scope and notes) do not follow the geometry. Edit them too.

## What is real and what is not

It started as a real job.

- **Placeholders:** firm block, address, city and zip, project number (`EX-008`), drafter and engineer. The house, the
  lot, the street and the setbacks are invented. The child fence has no make or model.
- **Kept as issued:** sizes, reinforcing, flows, head and circuits, and the equipment the pool designer picked, by make
  and model. It is there to show what a complete sheet needs. It is not a recommendation.
- **Laid out again for this lot:** the pipe runs and the pad. The straight pipe on the longest path here loses about
  1.8 ft, under the 2.0 ft in the issued head, so the pump duty still covers it.
- **From the makers' manuals:** the size of each unit, the clear space around it, and its flow limits. The heater and the
  salt cell need 30 gpm, more than the 20.9 gpm filter flow, so the sheet says so. The pump curve is redrawn from points
  read off the maker's chart, to about 1 ft. Pick a pump from the maker's own chart.
- **Drawings:** every detail is drawn by `pool.js`. None is copied from a maker or from the original set.

## Known limits

- One pool shape: a rectangle, parallel to the house, with the ledge on the house side of the shallow end and the seat
  across the deep end.
- One pad layout: heater, filter and pump in a row, with the pump and the panels at the house end.
- Note positions are written for a pool of about this size. Look at every sheet after a change: two notes can meet
  without the audit seeing it.
- The kit draws and checks layout. It does not check the shell, the hydraulics or the distances the codes ask for.
- The code references are Florida's: Florida Building Code, 9th Edition (2026), and NFPA 70-2023.

A set is a draft until a licensed engineer seals it. This example is not a design for any site.
