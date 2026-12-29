# Responsible Charge Protocol

How a licensed engineer takes over plans that an owner, a contractor or an AI drew, and what a machine may do along
the way. Version 0.1, December 2026. Written for structural plans, with Florida and Texas first.

## The short version

The client's plans tell you what they want to build. Treat them as the brief. Design the job yourself, keep the file
that shows it, and seal only your own set.

Your set may come out almost the same as theirs. That is fine. The boards ask who made the engineering decisions, and
when. None of the rules we read asks for a number of changes.

## What "independently" means

Three tests. The wording is ours, built on [the rules](rules.md).

1. **Source.** Every engineering value on your sheets comes from your own file: your code research, loads, site
   information and calculations. The client's value is something to compare with. It is never where yours came from.
2. **Delete.** Take the client's set away. Your file still gives the design and the reasons for it.
3. **Question.** With the client's set closed, you can explain the main decisions and what else you considered.

Two engineers sizing the same beam often pick the same beam. When your answer matches the client's, log it as the same
and give your own reason.

## What is not enough by itself

| Doing only this | Why it falls short |
|---|---|
| Redrawing the set in your title block | It shows who drafted the sheets. Florida and NCEES let an engineer who takes over sealed work skip the redrawing, but not the engineering. |
| Running the client's numbers again | The same inputs carry the same mistakes. Start from your own loads and site information. |
| Reviewing the finished plans, however carefully | Texas tells its engineers that review plus a seal is not enough. Missouri's rule does not count work as supervised when the engineer was hired only to review and approve it. NSPE says review after the fact is not responsible charge. |
| Internal QA/QC | It checks a design. Someone has to make the design first. |
| Having a second AI check the first | The boards put that checking on the engineer. |

## The ten decisions that have to be yours

For a structural set. The list is our recommendation, not a board's. It follows what Florida's rule says an engineer has to
choose: criteria, methods, materials and alternatives.

| Your basis | Your design |
|---|---|
| 1. Code, edition and criteria | 6. Gravity load path |
| 2. Loads: wind, snow, seismic, flood, live, dead | 7. Lateral and uplift system |
| 3. Ground: bearing, expansive soil, water | 8. Members |
| 4. Existing conditions | 9. Connections |
| 5. Materials and product approvals | 10. Foundation |

A basis item records the value, where you got it, your name and the date. A design decision records what you chose,
what else you considered, why, the calculation behind it, and what the client's set showed. If one does not apply, say
why.

## The eight steps

1. **Qualify the job.** You are licensed in that state and competent in this work. Find out whether another engineer
   sealed the plans. If one did, that state's successor rules apply too, including notice to that engineer.
2. **Contract for design**, not for "review and stamp". Talk with the client yourself, and put in writing that you
   decide the engineering. See [Contract and client wording](engagement.md).
3. **Freeze what they sent.** Keep the files as they arrived, fingerprint them, and note who or what drew them.
4. **Set your basis** (1 to 5) from your own sources. Do it before you study the client's calculations, so their
   numbers do not steer yours.
5. **Decide and calculate** (6 to 10). Every calculation starts from your basis and gets a second check by another
   method.
6. **Compare and log.** Put the two sets side by side: same, changed, added or removed, with your reason for each. A
   match needs a reason as much as a change does.
7. **Draw your own set** from your decisions. Florida and Texas want each decision made or approved before it takes
   effect. We read that as before it goes on the final sheets. This is also where redrawing earns its place: it keeps
   your documents separate from the client's and under your control.
8. **Check, then decide.** Someone else checks the set, where you have someone. You explain three decisions with the
   client's set closed. The gate confirms that the record is complete and that the checked files have not changed. Then
   you seal the set, or you do not. Keep the file.

## Who does what

| A machine may | Only the engineer may |
|---|---|
| List and fingerprint the client's files | Decide to take the job |
| List what the client's set shows | Set or accept a basis value |
| Look up criteria and give the source | Make, change or approve a design decision |
| Run calculations from the engineer's basis and show the inputs | Say that a result is right |
| Compare the two sets | Give the reason for a match or a change |
| Draft record entries, and sheets from decided values | Put a name and date on an entry |
| Run the gate | Seal, sign or call a set approved |

A machine may type the engineer's name and date only to copy down an answer the engineer has already given for that
entry.

## When to say no

- The client wants a seal on their own sheets as they are.
- You are not licensed in that state, or your firm may not practice there.
- The work is outside what you are competent in.
- You cannot get reliable information about the site.
- Another engineer sealed the plans, and the client will not let you notify them.
- The client will not let you change the engineering.

## Running it at volume

- Spend the engineer's time on the ten decisions. Let machines do the listing, comparing, drafting and record keeping.
- Log the engineer's hours on each job. No rule we read limits how many sets one engineer may seal. If the hours could
  not have covered the decisions, stop taking work until they can.
- Pull one finished job in ten and have another engineer explain it from the file alone. If the file cannot explain a
  decision, fix the process and not only the file.
- Keep job records private. Nothing from a real job belongs in a public repository.

## What this does not do

- It is not legal advice and not a safe harbor. No board has reviewed it.
- The gate checks that a record is complete and in order. It cannot tell whether the record is true. If a machine
  fills in the engineer's entries without the engineer, the record is false, and a false record is worse than none.
- Rules change. The gate stops when a state's rules were last read more than a year ago.

## Use it

```bash
python scripts/gate.py --new record.json          # start a record for the job
python scripts/gate.py record.json                # see where the job stands
python scripts/gate.py record.json --fingerprint  # fill in the file fingerprints, then check
```

The gate looks at three stages in order: take the job, draw the sheets, and the engineer's decision on the seal. It
needs Python 3 and nothing else. A filled-in record for a made-up job is in
[`assets/example/`](../assets/example/record.json): the owner's plan was nearly right, and three of the five design
decisions came out the same.
