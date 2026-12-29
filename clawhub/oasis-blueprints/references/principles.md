# Principles

A drawing set is a compressed message. The builder rebuilds the structure from it, so the best set is the
shortest one that still lets them do that without guessing. Every sheet has two parts:

- **The model.** Standards, typical details, the job type, the firm's conventions. Written once, reused.
- **The residual.** What is specific to this job. Written every time.

Each thing moved into the model is a thing the next job does not have to say again. That is where the time
goes, and where the savings come from.

Read these before writing a job type, a detail or a project file.

## 1. One source, many views

Every number lives in exactly one place: the project file or the calculation it comes from. Sheets, notes,
tables and reports are derived from it. Two copies of one fact will drift apart; a generator cannot.

*Example:* a spec table that says 40 × 30 in beside an elevation dimensioned 41 × 32-5/8 in. Both were
typed by hand and they disagree.

## 2. Spend ink on surprises

What is typical goes by reference to a standard or a library detail. What is unusual about this job is
drawn large, near the view it affects. A page of boilerplate is not thoroughness; it hides the one line
that matters.

*Example:* a general-notes sheet with termite treatment and masonry bracing, while the one unusual fact, a
factory mounting hole 1/16 in larger than the anchor's fixture hole, appears nowhere.

## 3. Layer the detail

Headline, then key facts, then views, then details, then calculation. A reader can stop at any layer and
still have the right picture. The headline says the whole job in one sentence a homeowner would follow.

## 4. Status lives in the colour

Blue is new, grey is existing, red is waiting on the engineer, orange is a hold. A glance tells what is
verified, what is assumed and what is open. Every red item carries an open-item number, keyed to the view
it affects.

Where several pipes or wires share a sheet, each one also has a line colour that says what it carries, with a
label or a key beside it. Red and the hold orange are never used for a line.

## 5. Show what controls the answer

Most results hinge on two or three inputs. Name them, and show how the result moves when they move. A
sensitivity table is often the most useful part of a calculation.

*Example:* an anchorage check that passes at 5 in edge distance and fails at 2-1/2 in. The edge distance
is the design, so it is dimensioned and flagged, not buried.

## 6. Simple, but never by dropping conditions

Compress the wording, never the meaning. Limits, embedments, edge distances, load combinations and "not
for construction" keep every condition attached. A shorter note that drops a condition is not simpler; it
is wrong.

## 7. The job type is the law, the project file is the initial conditions

A small program plus a small file regenerates the whole set. If a new job needs a change to the job type,
make the job type more general rather than adding a one-off. When the second and third job of a kind come
through, they should cost a fraction of the first.

## 8. Show the record

Every governing input carries its source, revision, units and status. A set that shows where its numbers
came from, what is still open and which inputs control the result is easier to review, check and defend
than one that only looks finished.
