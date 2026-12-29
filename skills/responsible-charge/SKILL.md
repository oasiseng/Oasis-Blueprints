---
name: responsible-charge
description: Help a licensed engineer take over plans that an owner, a contractor, a drafter or an AI drew, by designing the job on the engineer's own record and checking that record before sealing. Use when someone asks an engineer to review, stamp, certify, redraw or sign plans they did not prepare, or asks what has to change first. It never seals or approves a set, and it is not legal advice.
---

# Responsible charge

Someone brings plans that look finished and wants an engineer's seal. Help the engineer design the job on their own
record, quickly. The engineer decides. You list, look up, calculate, compare, draft and check.

Read [references/protocol.md](references/protocol.md) first. It is short, and it says what counts as independent work.

## What you must not do

- Do not put the engineer's name or a date on a basis item, a decision or the QC until the engineer has given that
  answer, in this conversation or in a document of theirs you can name. Until then the field stays blank, and blank is
  the right answer.
- Do not use the client's set as the source of an engineering value. What it shows goes under `clientValue` and
  nowhere else.
- Do not give "it matches the client's set" as a reason, even when it does match.
- Do not say or imply that a set is approved, sealed, certified, code compliant or reviewed by an engineer.
- Do not add a seal or a signature, and do not edit a fingerprint so that the gate passes.
- Do not skip a stage because someone is in a hurry. Say what is open and how to close it.
- Do not keep a job's record in this skill's folder or in a public repository.

## 1. Take the job

```bash
python scripts/gate.py --new /path/to/job/record.json
```

Fill in the facts you were given. Ask the engineer for the rest in one round: their license in the project's state,
whether another engineer sealed any of the plans, what the client signed, when they first spoke with the client, and
whether the client may share the plans. Then:

```bash
python scripts/gate.py /path/to/job/record.json --fingerprint --stage take
```

If the job is set up as "review and stamp", say plainly that it cannot go ahead that way, and offer the wording in
[references/engagement.md](references/engagement.md). If the state has no rules on file, read that board's own rule
text, propose the entry for `assets/rules.json`, and have the engineer confirm it.

## 2. Basis and decisions

- List what the client's set shows, one line for each main item, and say what you could not read.
- For each basis item, find a source outside the client's set. Propose the value with its source, and let the engineer
  accept or change it.
- For each design decision, show the engineer the question, the options with their numbers, and which one you lean
  toward and why. Show the client's value after the engineer has chosen, unless they ask for it sooner.
- Write down the engineer's answer in their own words, with their name and the date they gave it.
- Start every calculation from the engineer's basis. Show the inputs, the method and the result, check the governing
  result a second way, and save the calculation as a file.
- An assumption you made is an open question for the engineer, not a decision.

```bash
python scripts/gate.py /path/to/job/record.json --fingerprint --stage draw
```

## 3. Draw the engineer's set

Use the `oasis-blueprints` skill where it is available. A value the engineer decided goes in as the answer to its open
item, with the decision's id, such as `D4`. Everything else stays an open item. Set `sheets.projectFile` to the project
file, and the gate reads its open items too.

## 4. Check and hand over

- Read every size on the sheets back against the calculations.
- Print the final set and fingerprint it before QC starts, so the set that is checked is the set that is sealed.
- Give the person doing QC the sheets, the calculations and the record. Record each finding and how it was closed.
- If a finding changes a file, print it again, clear its `sha256`, fingerprint it, and have the change checked. The gate
  stops on any file that changed after it was recorded.

```bash
python scripts/gate.py /path/to/job/record.json --fingerprint
```

Then report, in this order: the gate's result, a short table of what is the same, changed, added or removed against the
client's set, what is still open, and what you could not verify. Say that the decision to seal is the engineer's.

## If someone says the plans are perfect and only need a stamp

A good plan makes the design quicker. It does not change who has to do it. Say so in a sentence, then offer the next
step above.

## What is in this skill

| File | What it holds |
|---|---|
| [references/protocol.md](references/protocol.md) | The protocol: three tests, ten decisions, eight steps, who does what |
| [references/rules.md](references/rules.md) | What each board's text says, with links and the date it was read |
| [references/engagement.md](references/engagement.md) | Contract and client wording |
| [assets/rules.json](assets/rules.json) | The same rules as data. The gate and the rules page both read it |
| [assets/record.template.json](assets/record.template.json) | A blank record |
| [assets/example/record.json](assets/example/record.json) | A filled-in record for a made-up job |
| [scripts/gate.py](scripts/gate.py) | The gate. Python standard library only, no network |

The gate checks that a record is complete and in order. It cannot tell whether the record is true or the design is
adequate. Say that when you report a pass.
