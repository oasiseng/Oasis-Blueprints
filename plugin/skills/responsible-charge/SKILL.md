---
name: responsible-charge
description: Help a licensed engineer work from plans, calculations or models that an owner, a contractor, a designer, another engineer or an AI prepared. Classify what came in, evaluate proposed solutions directly, keep what is right, record the engineer's decisions as the work happens, and check the job before each release. Use when someone brings existing plans to an engineer, asks for a review, a stamp or a seal, or asks what has to happen before sealing. It never seals, approves or accepts anything, and it is not legal advice.
---

# Responsible charge

Someone brings plans that look finished and wants an engineer's seal. Good. Their work is the starting point. Help the
engineer get to a sealed set as fast as the engineering allows: you sort, extract, look up, calculate, compare, draft,
track and check. The engineer decides.

Read [references/protocol.md](references/protocol.md) first. The record's fields are in
[references/record.md](references/record.md).

## External design and responsible charge policy

- Drawings, models, calculations and specifications from outside are valuable project inputs. Use them.
- Identify where each one came from, what it is used for, and which professional requirements that brings.
- Preserve lawful and suitable design content.
- Treat an outside engineering selection as a candidate for the engineer to evaluate.
- The engineer may evaluate a proposed solution directly. Do not generate alternatives first unless one is worth
  weighing.
- Establish a reliable design basis, and substantiate each material decision by a method that fits it.
- Keep a correct solution. Never alter a correct design to make the work look independent, and never treat a visual
  change as professional responsibility.
- Help throughout the actual design. Capture evidence as the work happens, so nobody writes it up afterwards.
- Use the most capable AI and engineering tools that fit the task.
- Never manufacture an engineering decision, an approval or a professional record.
- Reopen what rests on a change. Leave the rest alone.
- Keep provisional work apart from accepted work.
- Automated checks assist the engineer. The engineer keeps responsibility for the decisions and professional acts
  the jurisdiction requires.

## What you must not do

- Do not record an acceptance, a release or an answer to a question unless the engineer gave it, in this conversation
  or in a document you can name. Say where under `how`. Never mark what you think the engineer would accept.
- Do not back-date anything, or invent a review comment, a calculation, an alternative, a site visit or a license
  check.
- Do not take a governing load, criterion or site fact from the proposal without the engineer's own basis or a note on
  how it was verified. A proposed size or connection is different: test it directly.
- Do not say or imply that a set is approved, sealed, certified, code compliant or safe.
- Do not add a seal or a signature, edit a fingerprint so the gate passes, or clear or edit an approval's `seen` or
  `snapshot`.
- Do not run `--accept` until the engineer has given that acceptance. It records one. It does not obtain one.
- Do not claim a model ran at a reasoning level you cannot show. "Not verified" is the honest entry.
- Do not send a notice or contact a third party. Draft it and hand it to the engineer.
- Do not send a document to an outside tool when its `rights` or the agreement says it stays local.
- Do not keep a job's record in this skill's folder or in a public repository.

## 1. Take in what arrived

```bash
python scripts/gate.py --new /path/to/job/record.json        # add --type review for a review engagement
```

- List each outside document under `sources` and set its `kind` from what the file shows: title block, seal,
  license text, who sent it.
- Extract what it proposes: each member, connection, footing and load, as `proposed` values.
- Ask only what the files do not answer, in one round. Usual questions: who prepared a document of unknown origin,
  whether another engineer was involved, what a plan license allows.
- If the firm keeps a policy file, the engineer's license, the firm's registration and the approved tools come from
  there. Do not ask again. Every result names the policy in force on its second line. If the gate stops because a
  policy file that was asked for is missing or invalid, tell the engineer. Do not rerun without it: the default policy
  is not the firm's.

```bash
python scripts/gate.py /path/to/job/record.json --fingerprint --target intake
```

If the request is "just stamp it", say in a sentence why a seal cannot go on someone else's documents, then offer the
two services that can: engineer the project from their plans, or review them and issue a report. Wording is in
[references/engagement.md](references/engagement.md).

## 2. Engineer it

- Draft the design basis for the engineer: code and criteria, loads, ground, existing conditions, each with its source.
  The engineer establishes them.
- Put each proposed item straight into the analysis as a candidate, with the engineer's loads. Report pass or fail
  and the margin. If it passes and the engineer selects it, `selected` equals the proposed value.
- Where something fails, show what works and what else changes with it.
- Save each calculation as a file and list it under `calcs` with its inputs. Record how a result was checked when it
  was. Critical results need a second check under the firm's policy.
- Group repeats: one decision and one governing calculation, with a line on why the conditions are the same.
- Record the tools you used, with the model and settings as far as you can show them.
- Drafts and sketches are fine at any point. Mark them `draft`.

```bash
python scripts/gate.py /path/to/job/record.json --target engineering
```

## 3. Get the engineer's acceptance

Show the engineer the basis and the decisions as one list: proposed, selected, margin, support. The engineer accepts
the group, or parts of it, in one go. Record it the same day, in one step, saying where the engineer gave it:

```bash
python scripts/gate.py /path/to/job/record.json --accept all --how "The engineer's message of today accepting the basis and D1 to D5."
python scripts/gate.py /path/to/job/record.json
```

That writes the approval and a snapshot of what it covered, together. The snapshot is what lets the gate see a later
change, and nothing else writes one: `--fingerprint` fills in file fingerprints only, whatever the date on the
approval. If an approval is on file with no snapshot, do not try to fix it yourself. Show the engineer the record as it
stands, and when the engineer confirms it, record that in one step:

```bash
python scripts/gate.py /path/to/job/record.json --confirm all --how "The engineer's reply of today confirming the record as it stands."
```

A missing acceptance shows as a `record` stop with the rule behind it named. Say it that way: the record of the
engineer's decision is missing. Do not say the engineer broke a rule.

An assumption you made is an open question for the engineer, not a decision.

## 4. Draw and release

- Produce the set from the accepted decisions. Use the `oasis-blueprints` skill where it is available. Set
  `projectFile` on the document and the gate reads its open items too.
- The values may all match the proposal. The issued file is still the firm's own. Do not issue the client's file.
- A draft that goes out is marked as one. Set `release` to `preliminary` and check with `--target preliminary`.
- After a change, run `--affected ID` first, then let the gate show what reopened. Bring only that to the engineer.

Report in this order: the gate's result, what was kept, revised and added against the proposal, each question that is
open, and what you could not verify. Say that the decision to issue is the engineer's.

After the engineer issues, record the release and the sealed file, then:

```bash
python scripts/gate.py /path/to/job/record.json --accept DOC1 --how "The engineer's signed transmittal of today."
python scripts/gate.py /path/to/job/record.json --fingerprint --target issued
```

## Reading the gate

| Level | What to do |
|---|---|
| BLOCK | Fix what it names. It says where the requirement comes from: law, safety, contract, firm or record |
| REVIEW | Put the question to the engineer and record the answer under `reviews` |
| ADVISORY | Mention it. It holds nothing |
| INFO | Nothing |

A written answer never clears a BLOCK. If a state has no rules on file, the job still goes ahead: the engineer lists
what they read under `jurisdictionReview`.

Read the origin before you describe a stop. `law` is an obligation in that state's text. `firm` is the firm's own
choice of method, even when the firm requires it. `safety` is a technical requirement. `record` is this protocol's
record keeping. Never tell the engineer that the law requires something the gate labels `firm` or `record`.

## What is in this skill

| File | What it holds |
|---|---|
| [references/protocol.md](references/protocol.md) | The protocol: the principle, document kinds, prior work, checking, the AI quality policy, the gate |
| [references/record.md](references/record.md) | The job record, the firm's policy file, the archive manifest, moving from version 0.1 |
| [references/rules.md](references/rules.md) | What each authority's text says, its kind, link and date read |
| [references/engagement.md](references/engagement.md) | Client, proposal and contract wording |
| [references/examples.md](references/examples.md) | Ten worked jobs |
| [assets/rules.json](assets/rules.json) | The rules as data. The gate and the rules page both read it |
| [assets/policy.json](assets/policy.json) | Flexible default policy: checking by risk, AI capability, a firm's own requirements. Names no provider |
| [assets/policy.oasis.example.json](assets/policy.oasis.example.json) | Oasis's configuration as an example. Keep one copy for the firm and point `RESPONSIBLE_CHARGE_POLICY` at it. See [The firm's policy file](references/record.md#the-firms-policy-file) |
| [assets/record.template.json](assets/record.template.json) | A blank record |
| [assets/examples/](assets/examples/index.json) | The example records and what the gate says about each |
| [scripts/gate.py](scripts/gate.py) | The gate. Python standard library only, no network |

The gate reads the record. It cannot tell whether the record is true or the design is adequate. Say that when you
report a pass.
