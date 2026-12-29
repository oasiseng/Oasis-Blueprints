# The job record

One JSON file per job, kept with the job and never in a public repository. Tools fill most of it. The engineer
supplies the decisions. `python scripts/gate.py --new record.json` starts one.

The record is the engineering file's index. Doing the work fills it in: a calculation is its own evidence, a decision
is reused as a design input, a review finding is the review's documentation, and an issued sheet is traced to what
stands behind it. Nothing is written up a second time to prove that engineering happened.

## What is in it

| Part | Holds | Filled by |
|---|---|---|
| `project`, `engineer` | The job and the engineer in charge. License and firm details can live once in the firm's `policy.json` | Tool, once |
| `engagement` | `type`: `design`, `review` or `consulting`. Optional: `signed`, `accepted`, `clientRepresentsRights`, `authorityToChange`, `noExternalTools`, `dataConsent`, `clientContact` | Tool, from the agreement |
| `scope` | `topics` the job covers, and `notApplicable` reasons | Engineer |
| `sources` | Each outside document: `kind`, `use`, file and fingerprint, `rights`, and `prior` when another professional prepared it | Tool. It asks only what the file does not show |
| `inputs` | The design basis: `topic`, `value`, `basis`, and `from` and `verification` when the value came from a source | Tool drafts, engineer establishes |
| `calcs` | Each calculation file, its `inputs`, the `tool` that produced it and its `verification` | Tool |
| `decisions` | `component`, `proposed`, `selected`, what it rests on (`basis`, `calcs`, `evidence`), `risk`, `appliesTo` for repeats | Tool drafts, engineer decides |
| `tools` | Software and AI used: `kind`, `tier`, `reasoning`, `processing`, `dataTerms` | Tool |
| `findings` | Review findings: `severity`, `affects`, `status`, `resolution` | Whoever reviews |
| `approvals` | The engineer's acceptances and release authorizations | Recorded from what the engineer gave |
| `documents` | What is released: file, fingerprint, `release`, `status`, `derivedFrom`, `sealed` | Tool |
| `reviews` | The engineer's written answers to the gate's questions | Engineer |
| `revisions` | A log of changes, for people. The gate works from fingerprints | Tool |
| `jurisdictionReview` | For a state with no rules on file: what the engineer read | Engineer |

## How the parts connect

```text
SourceDocument ──► DesignIntent
      │
      ├──► VerifiedInput / DesignBasis ──► Calculation ──┐
      │                                                  ▼
      └──► proposed value ─────────────► EngineeringDecision ──► DrawingReference ──► IssuedDocument
                                               ▲      ▲                                    ▲
                                    ReviewFinding   ProfessionalApproval ──────────────────┘
                                                          (acceptance, then release)        Revision reopens what rests on a change
```

Every item has a short id: `S1` a source, `I1` an input, `C1` a calculation, `D1` a decision, `T1` a tool, `F1` a
finding, `A1` an approval, `DOC1` a document. Items point to each other by id, and those links are the dependencies.

## A decision

```json
{
  "id": "D3", "topic": "members", "component": "Front beam and rafters", "risk": "critical",
  "proposed": { "value": "Beam and rafter sizes as shown on the owner's plans.", "from": "S1" },
  "selected": "Beam and rafter sizes as shown on the owner's plans.",
  "basis": ["I3", "I6"], "calcs": ["C2"],
  "alternatives": "The next lighter beam fails deflection.",
  "rationale": "Strength and deflection pass with the loads in C2.",
  "drawingRefs": ["S-2, detail 3"]
}
```

- `selected` equal to `proposed.value` is a kept proposal. The gate reports it as information.
- Support is one of `calcs`, `evidence` (a source it rests on, such as a product approval) or `noCalc` (the reason
  none is needed).
- `appliesTo` covers repeats: `{ "count": 40, "where": "...", "applicability": "why one decision fits them all" }`.
- `rationale`, `alternatives` and `drawingRefs` may be edited without reopening anything.

## An acceptance

```json
{
  "id": "A1", "type": "acceptance", "by": "A. Engineer, PE", "date": "2026-11-10",
  "how": "The engineer's message of 2026-11-10 accepting the basis and decisions D1 to D5, kept with the job.",
  "covers": ["I1", "I2", "I3", "D1", "D2", "D3", "D4", "D5"]
}
```

- `by` is the engineer in charge. A tool's name is refused.
- `how` says where the engineer gave it: a message, a signed sheet, a commit, a meeting note. An assistant may record
  an acceptance the engineer gave in conversation, and says so here. It never supposes one.
- `seen` is the snapshot: the fingerprints of everything the acceptance covered. `snapshot` says when it was taken.
  It is filled once and never refreshed. When a covered item or anything under it changes, the acceptance stops
  covering it and the item shows as reopened.
- A later approval that covers the same item replaces the earlier one for that item.
- `type: "release"` covers documents: the engineer's authorization to issue those exact files.

The snapshot is written in the same step as the acceptance, by one command:

```bash
python scripts/gate.py record.json --accept all --how "The engineer's message of today accepting the basis and D1 to D5."
python scripts/gate.py record.json --accept DOC1 --how "The engineer's signed transmittal."     # a release
```

`all` takes every governing input and decision that is open or reopened. Ids may be listed instead. The date is the
actual date and cannot be set.

Nothing else writes a snapshot. `--fingerprint` fills in file fingerprints and leaves approvals alone, whether an
approval is dated last month or today. An approval given at nine and a record changed at three are not the same thing,
and a snapshot taken at three would say they were.

An approval that is on file with no snapshot (typed in by hand, or carried over from another system) is reported, and
the way through is the engineer's confirmation of the record as it stands, once, for the whole group:

```bash
python scripts/gate.py record.json --confirm all --how "The engineer's reply of today confirming the record as it stands."
python scripts/gate.py record.json --confirm A1 --how "..."      # or one approval
```

That writes `confirmed` (the date and where the engineer gave it) and the snapshot together. The snapshot is dated to
the confirmation and marked as one, and the acceptance keeps its own date. A fresh `--accept` does the same job: the
older approval then shows as superseded and holds nothing up. An approval that has its snapshot is never confirmed
again. If the engineering changed, that takes a new acceptance. `--accept` and `--confirm` use the actual date and
refuse `--today`, which is for checking a record as of a date.

A record file can be edited by anyone who can open it. It is evidence, not proof. Keep it under version control,
and point `how` at something harder to change.

## A source

```json
{
  "id": "S1", "path": "owner-plans.pdf", "sha256": "", "title": "Owner's porch plans",
  "kind": "owner-ai-drawing", "use": ["intent", "candidate"], "aiAssisted": true, "received": "2026-10-28"
}
```

- `kind` is one of: `owner-sketch`, `owner-concept`, `owner-ai-drawing`, `owner-ai-calculation`,
  `contractor-drawing`, `drafting-service`, `stock-plan`, `licensed-template`, `manufacturer-drawing`,
  `product-approval`, `manufacturer-data`, `unsealed-engineering`, `sealed-engineering`, `architectural`,
  `geotechnical`, `survey`, `permitted-documents`, `construction-record`, `unknown`.
- `use` is any of `intent`, `facts`, `candidate`, `reliance`, `adoption`, `existing`. Leave it out to take the kind's
  usual use.
- `rights`: `basis` (`owner-created`, `licensed`, `permission`, `public`, `restricted`), `terms`, `resolution`,
  `noExternalTools`.
- `prior`: `name`, `state`, `licensed`, `sealed`, `notified`, `how`, and in Missouri `successorBasis`.
- A large file may stay where it is stored: give `location` and `sha256` and leave `path` out.
- The original is kept untouched. Reused sheets are a new document with `derivedFrom`.

## A calculation and its check

```json
{
  "id": "C2", "covers": "Gravity loads, beam, rafters, connections and footings", "method": "Spreadsheet",
  "path": "calc-C2.pdf", "sha256": "", "inputs": ["I1", "I2", "I3"], "tool": "T1",
  "verification": { "method": "hand", "by": "A. Engineer, PE", "evidence": "The beam worked by hand, last page." }
}
```

`verification.method` is one of `hand`, `software`, `alternate-method`, `benchmark`, `validated-template`,
`independent-ai`, `engineer-review`, `independent-review`. A claimed check has to point at something.

## A document and its release

```json
{
  "id": "DOC1", "path": "S-set.pdf", "sha256": "", "kind": "drawings", "release": "final", "status": "sealed",
  "sealed": { "date": "2026-11-17", "path": "S-set-signed.pdf", "sha256": "", "of": "fingerprint of S-set.pdf" }
}
```

- `release` is `preliminary` or `final`. A preliminary document sets `preliminaryNote` once the note is on the
  sheets.
- `implements` lists the decisions a document shows. Left out, it means all of them.
- `projectFile` names an Oasis-Blueprints project file. The gate then reads its open items too.
- With Florida's electronic signing, the file does not change and its fingerprint is the SHA code that goes on the
  signature report. With a digital signature the file changes, and `sealed.of` ties it to the reviewed file.

## The firm's policy file

The policy file holds what does not change from job to job. The gate looks for it in this order and uses the first
it finds:

1. `--policy FILE` on the command line.
2. The file named by the environment variable `RESPONSIBLE_CHARGE_POLICY`.
3. `policy.json` beside the record.
4. The public default shipped in [`assets/policy.json`](../assets/policy.json).

Every result names the policy in force: the second line of the printed result (`Policy: name (where it came from)`)
and `policy` in the JSON result, with its name, source and path.

A policy that was asked for is the policy that runs, or nothing runs. If the file named by `--policy` or by the
variable is missing, cannot be read, or holds a setting the gate does not know (a misspelt requirement, a level that
is not `block`, `review`, `advisory` or `off`, a reasoning level that is not on the ladder), the gate stops with exit
code 1 and says why. It does not fall back to the default. A `policy.json` beside the record that cannot be used
stops the run the same way. The public default applies only when no policy was asked for and none is beside the
record, and the result says `default`.

### One policy for the whole firm

Keep one policy file for the firm and point the variable at it. No file is copied into a job folder.

Set it once on each workstation, or in the environment the agent runs in. On macOS or Linux, in the shell profile:

```bash
export RESPONSIBLE_CHARGE_POLICY="$HOME/oasis/responsible-charge-policy.json"
```

On Windows, once, in a command prompt:

```bat
setx RESPONSIBLE_CHARGE_POLICY "%USERPROFILE%\oasis\responsible-charge-policy.json"
```

Start from [`assets/policy.oasis.example.json`](../assets/policy.oasis.example.json), fill in the firm and its
engineers, and keep the file under version control with the firm's other standards. Every job then runs under it, and
every result says so. If the file is moved or damaged, the gate stops instead of running under the public default.
When the firm's file is in force and a job folder also holds a `policy.json`, the firm's file wins and the result
says the job's file was not used. To check one job under a different policy, name it with `--policy`.

### What it holds

- `engineers`: each engineer's licenses by state and a line on competence.
- `firm`: registrations and qualification by state.
- `tools`: approved tool setups with their data terms. A job's tool points at one with `config`.
- `verification`: what each risk level asks for.
- `ai`: `minimumReasoning`, the floor for substantive AI engineering analysis. `critical`, what complex and
  safety-critical reasoning asks for: `highest-practical`, or a level. `levels`, the ladder, in order of capability.
  Add a level when a provider adds one.
- `requirements`: the firm's own rules, each set to `block`, `review`, `advisory` or `off`. They show as firm
  policy, never as law. `VERIFY` a second check on critical results. `OWN-DOCUMENTS` the issued set is produced by
  the firm from the accepted decisions. `AI-MIN` and `AI-CRITICAL` the two lines above. `AGREEMENT`, `AI-DISCLOSURE`
  and `INDEPENDENT-REVIEW` as named.

- `retention.firmYears`: how long the firm keeps a job. The legal minimum is shown beside it and nothing is deleted
  when it passes.

[`assets/policy.oasis.example.json`](../assets/policy.oasis.example.json) is Oasis's own configuration as an example:
own-document production required, high reasoning or an equivalent as the minimum, the highest practical setting
preferred for critical work. A tool records an equivalent validated workflow as `reasoning.equivalent`, and that it
ran at the highest practical setting as `reasoning.highestPractical`.

## The archive manifest

`python scripts/gate.py record.json --manifest` prints what the archive should hold: every source, calculation and
document with its fingerprint, the basis and decisions with their state, the findings, the approvals, the sealed
files and the revisions. It refers to files where they are stored and copies nothing.

## Records from version 0.1

```bash
python scripts/gate.py --migrate old-record.json --out record.json
```

- Everything in the old record is kept. The old file is not changed.
- The client's files become one source each. Its kind is left for you to set.
- The basis becomes inputs, the decisions keep their text, and `clientValue` becomes the proposed value.
- Names and dates on the old items are kept under `legacy` as history. They are not turned into acceptances. The
  engineer accepts the migrated record with one approval.
- The old QC entries are kept under `legacy` and nothing is asked for in their place.
