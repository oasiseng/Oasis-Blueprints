# The sheet standard

The aim is a set a homeowner, a framer and a plan reviewer can each follow without help, the way a
good assembly manual works: picture first, then steps, then the measured drawings.

## Who each sheet is for

**Cover (S0.0): the office and the plan reviewer.** The job in one sentence, a picture, how to read
the set, scope (new / existing / not in this set), design criteria, sheet index, job notes, and the
open items. A band at the bottom is reserved for the engineer's own general notes.

**Field sheet (S1.0): the person building it.** Headline and up to six key facts across the top.
Left: the picture with labels. Middle: plan above, section below. Right: the steps, each with a small
picture showing only what that step adds. Bottom: the connection details at large scale.

**Reserved sheets** hold a number for something that comes from elsewhere (a site plan, a survey).

## Colour is meaning

| Colour | Means | Never use it for |
|---|---|---|
| Blue | New work under this permit | emphasis |
| Grey | Existing, stays | new work |
| Red + triangle | The engineer still owes this. Do not build from it | warnings in general |
| Orange | Hold point: stop and ask. Also temporary work (shoring) | new work |
| ± | Scanned, scaled or assumed. Verify in field | |

The same code is used on every view, in the picture, in the facts and in the notes, and the legend
states it on both sheets. A user's accent colour only tints their wordmark.

### Line colours: what a pipe or a wire carries

Status comes first. But where several lines share one trench, "all new, all blue" does not say which is
which, so each line takes a colour of its own. The kit keeps its colour, weight and dash in `PAL.line`.

| Line | In the kit | Colour | Drawn as |
|---|---|---|---|
| Suction, on its way to a pump | `suction` | orange-brown `#b45309` | solid, the heaviest |
| Vacuum | `vacuum` | ochre `#8a6d1d` | long dash |
| Return, treated water going back | `return` | green `#0b7a4b` | solid |
| Water features: jets, bubblers, fountains | `feature` | steel blue `#2563a8` | dash |
| Fill and overflow | `fill` | plum `#7f3b66` | solid, thin |
| Low-voltage conduit | `lowvolt` | purple `#6d3fb5` | short dash |
| Bare copper bonding wire | `bond` | copper `#b45309` | solid, on the electrical sheet only |

- A line keeps its colour on every view: plan, section, diagram, picture and steps.
- Colour never works alone. Give every line a label or a key on the sheet. In a grey print, and to a
  colour-blind reader, several of these look alike.
- Equipment stays blue, because it is new work. The mark of a fitting on a plan takes the colour of its
  line. Existing lines stay grey.
- Red stays the engineer's and the hold orange stays the hold's. No line takes either.
- A sheet with one kind of line needs none of this. Blue is enough.

On a child barrier sheet, green marks what keeps a child out and orange marks an opening that still needs
protecting. Say so in the caption. The swimming pool example uses both.

## Words

- Headline: one short sentence, plain words, the whole job. "New rafters, new columns, same sunroom."
- Say what to do, not what was considered. One action per step, in build order.
- Sentence case in panels and notes; UPPER CASE only inside drawings, where it is the drafting
  convention and stays legible at half size.
- Use the trade's ordinary abbreviations inside drawings only: (N), (E), O.C., TYP., V.I.F., SEE 4/S1.0.
- Name things the same way everywhere. If the plan says "column", the detail does not say "post".
- Numbers carry units. Dimensions that are not confirmed carry ±.
- Do not write an engineering requirement the user did not give. Write the open item instead.

## Scale and size

- Sheets are 24 × 36 in landscape. Print at 100% for the stated scale. An 11 × 17 print is
  reduced to fit, not exactly half size; verify legibility and do not use its original scale labels.
- Every measured view states its scale and carries a graphic scale bar; each sheet has a 1 in check
  square. The picture is labelled "Isometric · not to scale".
- Usual imperial scales: plan ½" or ¼" = 1'-0" (1:24, 1:48), section ¾" or ½" = 1'-0"
  (1:16, 1:24), details 3" or 1½" = 1'-0" (1:4, 1:8). Metric ratios such as 1:25 and 1:50
  are separate scales, not equivalents of those imperial labels. The plan is the largest view.

## Open items and status

- An open item is one question with one owner: what is needed, specifically, and who answers it.
- Each open item shows three ways: in the red list on the cover, as a red count in every title block,
  and in red at the place on the drawing where it applies.
- The status band reads "Draft · for engineer review · not for construction" until the status is
  changed, and the audit refuses `permit` or `construction` while any item is open.
- The title block keeps a blank box for the engineer of record's seal, signature and date. The kit
  never fills it.

## Before you deliver

1. Audit clean (no overflow, every view at its stated scale).
2. Previews looked at: no overlaps, every leader lands on what it names.
3. Every value on the sheets traces to something the user gave. Everything else is an open item.
4. The user's company is in the title block, and nobody else's.
