# Wind components and cladding kit

Part of [Oasis-Blueprints](../README.md). A separate kit beside the drawing skill, like the
[panel schedule kit](../panel-schedule-kit/README.md): it does not need the skill, and the skill does not use it yet.

This kit works out ASCE 7-22 components and cladding (C&C) wind pressures and puts them on a sheet as three panels:
the wind design parameters, the zone drawing (roof plan and wall elevation) and the ASD pressure table with its basis.
Everything is computed in the page from one small block of data, so the table, the drawing and the basis line always
agree, and changing an input updates all three.

![sample sheet](example/wind-sheet.png)

## Files

| File | What it is |
|---|---|
| `cc-wind.js` | The calculation engine (`CCWind`). Walls: Fig. 30.3-1 (h ≤ 60 ft) and Fig. 30.4-1 (h > 60 ft). Roofs, h ≤ 60 ft: gable and hip, 0° to 45°, Figs. 30.3-2A to 2G. No dependencies; runs in a browser and in Node. |
| `cc-wind-diagram.js` | The zone drawings as SVG (`CCWindDiagram`): roof plan per figure, wall elevation, legend text. |
| `cc-wind-panels.js` | The three sheet panels (`CCWindKit.render(spec)`, `CCWindKit.mount(spec, elements)`). |
| `example/sample_wind.json` | A sample building, placeholders only |
| `example/build_example.py` | Builds `example/wind-sheet.html` from the sample |
| `test/cc-wind.test.js` | 293 verification checks. `node test/cc-wind.test.js` |
| `test/cc-wind-diagram.test.js` | 48 checks that read the zone drawing back from its SVG and compare it with the plan of the figure. `node test/cc-wind-diagram.test.js` |

## Run the example

```
python example/build_example.py
```

This writes `example/wind-sheet.html`, one self-contained file. Open it in a browser.

## Data

```json
{
  "code": "Your adopted building code and edition",
  "riskCategory": "II",
  "V": 140,
  "exposure": "B",
  "enclosure": "enclosed",
  "roof": { "type": "gable", "pitch": 3 },
  "eaveHeight": 10, "ridgeHeight": 16,
  "plan": { "width": 24, "length": 36 },
  "areas": [10, 20, 50],
  "sources": { "plan": "Floor plan" }
}
```

- **Roof:** `type` is `gable` or `hip`; give `pitch` (rise in 12) or `theta` (degrees), as a number. At 7° or less the
  low-slope figure is used for both, so `type` may be left out there; above 7° it is needed.
- **Height:** give `eaveHeight` and `ridgeHeight`, or `h` directly. With a slope of 10° or less, h is the eave height;
  above 10° it is the mean of the two, so the ridge height (or `h`) is needed.
- **Optional:** `Kzt`, `elevation` (ft, sets K<sub>e</sub>) or `Ke`, `Kd`, `openingProtection`, `zoneNote`,
  `walls_only`, and `plan.note`. `sources` fills the right-hand column of the parameters table; anything not listed
  reads "Engineer".
- **`kzMinHeight`:** K<sub>h</sub> is taken at z = 15 ft for anything lower, in every exposure, as Table 26.10-1 says.
  An engineer who wants the older, more conservative 30 ft floor in Exposure B can set `"kzMinHeight": 30`; the basis
  line then says so.
- **Missing wind speed, exposure, enclosure, height, plan or roof slope** (and, above 7°, roof type; above 10°, ridge
  height or `h`): the panels print a red open item and no pressures. The kit does not fill in a wind speed, it does
  not read a missing or non-numeric slope as a flat roof, and it does not take a building to be enclosed because the
  spec is silent. `Kzt`, `Ke` and `Kd` do keep their usual defaults (1.0, 1.0, 0.85); the basis line prints them.
  A `walls_only` sheet may leave the roof slope out: its wall pressures are then computed without the 10% reduction
  for a roof slope of 10° or less.
- **A case the engine does not cover** (a monoslope roof over 3°, a roof type other than gable or hip, a slope over
  45°, roof zones above 60 ft without `walls_only`): the panels print "Not covered by this kit" and the reason, and no
  pressures.
- **Narrow roofs:** a roof zone gets a row and a legend entry only if it has area on the roof. A low-slope roof 1.2 h
  wide or less has no Zone 1, because the 0.6 h edge strips meet; the pressures panel says so. `CCWind.roof()` still
  returns a pressure for every zone of the figure, with `zonesPresent` saying which of them exist on the roof.

## Use it in a page

```html
<script src="cc-wind.js"></script><script src="cc-wind-diagram.js"></script><script src="cc-wind-panels.js"></script>
<script>
  CCWindKit.mount(spec, { parameters: el1, zones: el2, pressures: el3 });   // call again after spec changes
</script>
```

`CCWindKit.render(spec)` returns the three HTML strings and the scoped stylesheet instead, for a build step.
`CCWind.walls({...})` and `CCWind.roof({...})` return the numbers alone: GC<sub>p</sub>, strength and ASD pressure per
zone, zone widths, the figure used, and whether the 16 psf minimum governed.

## Method

- K<sub>h</sub> = 2.41 (z / z<sub>g</sub>)<sup>2/α</sup>, z not less than 15 ft (Table 26.10-1). K<sub>e</sub> = e<sup>−0.0000362 z<sub>e</sub></sup>.
- q<sub>h</sub> = 0.00256 K<sub>h</sub> K<sub>zt</sub> K<sub>e</sub> V² (Eq. 26.10-1; K<sub>d</sub> is not in q).
- h ≤ 60 ft: p = q<sub>h</sub> K<sub>d</sub> [(GC<sub>p</sub>) − (GC<sub>pi</sub>)], Eq. 30.3-1. Walls reduced 10% when the roof slope is 10° or less.
- h > 60 ft, walls: Eq. 30.4-1, positive pressure with q<sub>z</sub>, negative and internal with q<sub>h</sub>.
- Not less than 16 psf in either direction, at strength level (Sec. 30.2.2), then ASD = 0.6 × strength.
- Zone width a: lesser of 10% of the least horizontal dimension and 0.4 h, not less than 4% of it or 3 ft. The
  low-slope roof figure is laid out from h (0.6 h edge, 0.6 h × 0.2 h corners, Zone 1′ beyond 1.2 h).

## How the numbers were checked

Every GC<sub>p</sub> line was checked against the printed ASCE 7-22 figures (Figs. 30.3-1 and 30.3-2A to 2G) and against the equations in the commentary (Tables C30.3-1 to C30.3-9, as corrected by ASCE 7-22 Errata 1 of 20 September 2024). The gable and hip lines above 7° (Figs. 30.3-2B to 2G) were also checked by back-calculating the 2024 IRC Table R301.2.1(1); the test file reproduces 67 printed IRC values to within 0.1 psf across those figures. That table covers 10 to 100 sq ft only, so it does not confirm where a line ends beyond 100 sq ft.

The 2024 IRC table is **not** a check on Fig. 30.3-2A. Its "Gable roof 0 to 7 degrees" block reaches the figure's 500 sq ft values at 100 sq ft, so above 10 sq ft it prints less uplift than Fig. 30.3-2A and Table C30.3-2 give (Zone 3 at 100 sq ft and 180 mph: −46.8 psf printed, −68.7 psf from the figure). The kit follows the figure, and a test fails if the low-slope lines are changed to match the IRC block.

The zone layouts were checked against the plan views in the same figures: the low-slope layout set by h; the gable layout up to 27° (rake strips and a 2a ridge band in Zone 2, Zone 3 at the ridge ends); the gable layout above 27° (rake strips in Zone 2, a x a corners in Zone 3, ridge in Zone 1); and the single hip layout (Zone 3 along the eaves, Zone 2 a each side of the hips and ridge).

One figure was not among the pages checked: Fig. 30.4-1, walls of buildings over 60 ft. Its values are the long-standing ones (+0.9 to +0.6, Zone 4 −0.9 to −0.7, Zone 5 −1.8 to −1.0, 20 to 500 sq ft). **Open:** ASCE 7-22 Errata 1 replaces the graph of Fig. 30.4-1, and in the replacement these wall lines leave their flat value at 10 sq ft, not 20. The kit's values are the larger ones between 10 and 500 sq ft. The engineer should confirm the figure before a sheet for a building over 60 ft is issued.

## Notes

- Not covered: roof overhangs, parapets, monoslope roofs over 3°, open buildings, roof zones above 60 ft, rooftop
  equipment, tornado loads.
- The drawing is one rectangle in proportion to the plan dimensions. It shows where the zones are, not the building.
- Class names are scoped (`.ccw`, `.ccz`) so the panels can be embedded in another page.
- The sample data is generic. Use your own job data locally; `tests/test_no_job_data.py` scans this folder.
- The kit calculates what it is given. Wind speed, exposure, risk category, enclosure and the effective wind areas
  come from the engineer, who checks the result before the sheet is issued.

## License

MIT, like the rest of [Oasis-Blueprints](../LICENSE).
