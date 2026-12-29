#!/usr/bin/env python3
"""Build the responsible-charge examples: ten made-up jobs, A to J, each a small folder with a record the gate can run.

    python scripts/build_rc_examples.py            # write skills/responsible-charge/assets/examples/ and references/examples.md
    python scripts/build_rc_examples.py --check    # exit 1 if that folder is out of date
    python scripts/build_rc_examples.py DIR        # write into DIR instead

The examples are generated so their fingerprints are always right. Every job is invented and holds no design values:
sizes are "as set out in C2", never a number. index.json lists each record with what the gate is expected to say, and
tests/test_responsible_charge.py runs them all.
"""
import copy, filecmp, json, shutil, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "responsible-charge"
sys.path.insert(0, str(SKILL / "scripts"))
import gate  # noqa: E402

ENGINEER = "A. Engineer, PE"
RULES = json.loads((SKILL / "assets" / "rules.json").read_text(encoding="utf-8"))
PAGE = SKILL / "references" / "examples.md"
POLICY = json.loads((SKILL / "assets" / "policy.json").read_text(encoding="utf-8"))
FILES = {
    "owner-plans.txt": "Stands in for the plans the owner prepared with an AI assistant. Made up for this example.\n",
    "owner-calcs.txt": "Stands in for the calculations the owner's AI assistant produced. Made up for this example.\n",
    "connector-approval.txt": "Stands in for the product approval of the connectors. Made up for this example.\n",
    "calc-C1.txt": "Stands in for the engineer's wind load and lateral path calculation. Made up for this example.\n",
    "calc-C2.txt": "Stands in for the engineer's gravity, member, connection and footing calculation. Made up for this example.\n",
    "issued-set.txt": "Stands in for the engineer's own set, drawn from the accepted decisions. Made up for this example.\n",
}


def base():
    """A homeowner's complete AI-assisted porch design, engineered in Florida. Every selection comes out as proposed."""
    return {
        "schema": gate.SCHEMA,
        "about": "",
        "project": {"number": "EX-001", "title": "Covered porch", "state": "FL", "jurisdiction": "Anytown"},
        "engineer": {"name": ENGINEER, "licenseState": "FL", "licenseNumber": "00000", "licenseExpires": "2027-02-28",
                     "firmRegistration": "Practices in the engineer's own name.",
                     "competence": "Residential wood framing and masonry, including covered porches in this wind region."},
        "engagement": {"type": "design", "signed": "2026-11-02", "clientRepresentsRights": True, "authorityToChange": True},
        "scope": {"topics": ["gravity", "lateral", "members", "connections", "foundation"]},
        "sources": [
            {"id": "S1", "path": "owner-plans.txt", "sha256": "", "title": "Owner's porch plans", "kind": "owner-ai-drawing",
             "use": ["intent", "candidate"], "preparedBy": "The owner", "aiAssisted": True, "received": "2026-10-28"},
            {"id": "S2", "path": "owner-calcs.txt", "sha256": "", "title": "Owner's calculations", "kind": "owner-ai-calculation",
             "preparedBy": "The owner", "aiAssisted": True, "received": "2026-10-28"},
            {"id": "S3", "path": "connector-approval.txt", "sha256": "", "title": "Connector product approval", "kind": "product-approval",
             "received": "2026-11-06"},
        ],
        "inputs": [
            {"id": "I0", "topic": "intent", "name": "What the owner wants", "value": "An open porch on the back of the house with no post in the opening.", "from": "S1"},
            {"id": "I1", "topic": "code", "name": "Code and criteria", "value": "The building code edition and local amendments in force on the permit date.",
             "basis": "The city building department's page, read 2026-11-03."},
            {"id": "I2", "topic": "loads", "name": "Wind loads", "value": "Wind speed, exposure and enclosure for the address, as set out in C1.",
             "basis": "Wind speed looked up for the address. Exposure and enclosure judged on site, 2026-11-05."},
            {"id": "I3", "topic": "loads", "name": "Roof dead and live loads", "value": "Asphalt shingle roofing on sheathing. Dead and live loads as set out in C2.",
             "basis": "Roofing weight from the manufacturer's data. Live load from the code."},
            {"id": "I4", "topic": "ground", "name": "Bearing", "value": "Sandy soil, no fill found. Presumptive bearing from the code.",
             "basis": "Hand auger at two corners, 2026-11-05."},
            {"id": "I5", "topic": "existing", "name": "House wall", "value": "Block wall with a bond beam at the porch, on a continuous footing.",
             "basis": "Site visit, 2026-11-05: photos, measurements and one core at the bond beam."},
            {"id": "I6", "topic": "geometry", "name": "Spans and spacing", "value": "As drawn on the owner's plans.", "from": "S1",
             "verification": "Measured on site, 2026-11-05. The drawn spans match."},
        ],
        "calcs": [
            {"id": "C1", "covers": "Wind loads, uplift and the lateral path into the house wall", "method": "By hand from the design basis",
             "path": "calc-C1.txt", "sha256": "", "inputs": ["I1", "I2", "I5"]},
            {"id": "C2", "covers": "Gravity loads, beam, rafters, connections and footings", "method": "Spreadsheet, with an AI assistant checking each proposed size",
             "path": "calc-C2.txt", "sha256": "", "inputs": ["I1", "I2", "I3", "I4", "I6"], "tool": "T1",
             "verification": {"method": "hand", "by": ENGINEER, "evidence": "The beam and one footing worked by hand, last page of calc-C2.txt."}},
        ],
        "decisions": [
            {"id": "D1", "topic": "gravity", "component": "Roof support", "proposed": {"value": "A new beam at the front and the house wall at the back.", "from": "S1"},
             "selected": "A new beam at the front and the house wall at the back.", "basis": ["I3", "I5"], "calcs": ["C2"],
             "alternatives": "A free-standing frame on four posts. It leaves the wall alone and adds two footings for no gain.",
             "rationale": "The wall and its footing have room for the added load."},
            {"id": "D2", "topic": "lateral", "component": "Uplift and side load path", "proposed": {"value": "Down the posts to the footings, and through the ledger into the bond beam.", "from": "S1"},
             "selected": "Down the posts to the footings, and through the ledger into the bond beam.", "basis": ["I2", "I5"], "calcs": ["C1"],
             "rationale": "Both paths carry the wind loads in C1, and the bond beam is where the ledger needs it."},
            {"id": "D3", "topic": "members", "component": "Front beam and rafters", "risk": "critical", "proposed": {"value": "Beam and rafter sizes as shown on the owner's plans.", "from": "S1"},
             "selected": "Beam and rafter sizes as shown on the owner's plans.", "basis": ["I3", "I6"], "calcs": ["C2"],
             "alternatives": "The next lighter beam fails deflection. The next deeper one lowers the opening for no gain.",
             "rationale": "Strength and deflection pass with the loads in C2."},
            {"id": "D4", "topic": "connections", "component": "Rafter straps and post caps", "proposed": {"value": "The strap and post cap named on the owner's plans.", "from": "S1"},
             "selected": "The strap and post cap named on the owner's plans.", "basis": ["I2", "I3"], "calcs": ["C2"], "evidence": ["S3"],
             "rationale": "The approved capacity in S3 exceeds the uplift in C1."},
            {"id": "D5", "topic": "foundation", "component": "Post footings", "proposed": {"value": "Two spread footings, sized as on the owner's plans.", "from": "S1"},
             "selected": "Two spread footings, sized as on the owner's plans.", "basis": ["I2", "I4"], "calcs": ["C2"],
             "rationale": "Uplift sets the footing weight. The proposed footings pass for uplift and bearing."},
        ],
        "tools": [
            {"id": "T1", "kind": "ai", "tool": "AI assistant", "tier": "reasoning", "usedFor": "Checking each proposed size against the engineer's loads, and drafting this record.",
             "reasoning": {"setting": "high", "verified": True, "evidence": "Request settings saved with the run log of 2026-11-09."},
             "processing": "external", "dataTerms": "Firm account. Project files are not used for training and are deleted on the provider's schedule."},
            {"id": "T2", "kind": "software", "tool": "Drawing kit", "tier": "routine", "usedFor": "Drawing the sheets from the accepted decisions.", "processing": "local"},
        ],
        "findings": [
            {"id": "F1", "severity": "minor", "finding": "The strap note on the first print did not name the strap.", "affects": ["D4"],
             "status": "closed", "resolution": "Corrected and printed again before the set was fingerprinted."},
        ],
        "approvals": [
            {"id": "A1", "type": "acceptance", "by": ENGINEER, "date": "2026-11-10",
             "how": "The engineer's message of 2026-11-10 accepting the basis and decisions D1 to D5, kept with the job.",
             "covers": ["I1", "I2", "I3", "I4", "I5", "I6", "D1", "D2", "D3", "D4", "D5"]},
        ],
        "documents": [
            {"id": "DOC1", "path": "issued-set.txt", "sha256": "", "kind": "drawings", "status": "reviewed", "release": "final", "revision": "0"},
        ],
        "reviews": [],
    }


class Builder:
    def __init__(self, out):
        self.out, self.index = Path(out), []

    def stamp(self, folder, record):
        """Fill blank file fingerprints, and give each new approval the snapshot it would have had.

        On a real job the snapshot is written in the same step as the acceptance (`--accept`), and never afterwards. These
        jobs are invented, so the builder stands in for that step, as of the day each approval is dated. Each example is
        built in order, so a snapshot holds the record as it was when that approval was added."""
        gate.Gate(record, str(folder), copy.deepcopy(RULES), POLICY, gate.day("2026-12-29")).fingerprint()
        for a in record.get("approvals", []):
            if not a.get("seen"):
                job = gate.Gate(record, str(folder), copy.deepcopy(RULES), POLICY, gate.day(a["date"]))
                a["seen"], a["snapshot"] = job.snapshot(a["covers"]), {"taken": a["date"], "basis": "acceptance"}
        return record

    def put(self, letter, name, title, shows, records, files):
        folder = self.out / ("%s-%s" % (letter.lower(), name))
        folder.mkdir(parents=True, exist_ok=True)
        for file, content in files.items():
            (folder / file).write_text(content, encoding="utf-8", newline="\n")
        for file, about, target, ready, expect, never, make in records:
            record = make(folder)
            record["about"] = about
            (folder / file).write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
            self.index.append({"example": letter, "title": title, "shows": shows, "record": "%s/%s" % (folder.name, file), "about": about,
                               "target": target, "ready": ready, "expect": expect, "never": never})

    def build(self):
        stamp = self.stamp

        # A: a complete owner design that is right
        def a(folder):
            r = stamp(folder, base())
            r["approvals"].append({"id": "A2", "type": "release", "by": ENGINEER, "date": "2026-11-17",
                                   "how": "The engineer's signed transmittal of 2026-11-17, kept with the job.", "covers": ["DOC1"]})
            stamp(folder, r)
            r["documents"][0].update(status="sealed", sealed={"date": "2026-11-17", "path": "issued-set-signed.txt", "sha256": "", "of": r["documents"][0]["sha256"],
                                                               "method": "digital signature"})
            return stamp(folder, r)
        self.put("A", "perfect-owner-design", "A complete owner design that is right",
                 "Every selection matches the owner's proposal. Nothing is redesigned and nothing warns about the match.",
                 [("record.json", "A made-up job. The owner brought a complete AI-assisted design. The engineer set the basis, checked every proposed item and kept all of them.",
                   "issued", True, ["OUTCOME", "DOC-SEALED"], ["STALE", "ACCEPT"], a)],
                 dict(FILES, **{"issued-set-signed.txt": "Stands in for the signed and sealed file. A signature changes a file, so its fingerprint differs.\n"}))

        # B: mostly right, connections not
        def b(folder):
            r = base()
            r["decisions"][1].pop("proposed")
            r["decisions"][1]["rationale"] = "The owner's plans showed no uplift path. Both paths carry the wind loads in C1."
            r["decisions"][3].update(proposed={"value": "A lighter strap at every rafter.", "from": "S1"}, selected="A heavier strap at every rafter, and a post cap with through bolts.",
                                     outcome="revised", rationale="The lighter strap falls short of the uplift in C1. The heavier one passes and installs from one side.")
            r["findings"].append({"id": "F2", "severity": "material", "finding": "The owner's strap does not carry the uplift at the end rafters.", "affects": ["D4"],
                                  "status": "closed", "resolution": "D4 revised to the heavier strap. The uplift path in D2 and the footings in D5 were checked again with it."})
            return stamp(folder, r)
        self.put("B", "partly-correct-design", "A design that is mostly right",
                 "Three selections kept, one revised, one added. Only the connections and what they affect were reworked.",
                 [("record.json", "A made-up job. The owner's plan was sound except for the connections. The engineer kept the rest.", "final", True, ["OUTCOME"], ["STALE"], b)], FILES)

        # C: purchased stock plans, with and without the right to change them
        def stock(terms, basis, resolution=""):
            def make(folder):
                r = base()
                r["engagement"]["clientRepresentsRights"] = None
                r["sources"][0].update(title="Purchased porch plan", kind="stock-plan", use=["candidate"], preparedBy="A plan seller", aiAssisted=None,
                                       rights={"basis": basis, "terms": terms, "resolution": resolution})
                r["sources"].pop(1)
                r["inputs"][0].update(value="The porch shown on the purchased plan, built on this lot.")
                return stamp(folder, r)
            return make
        self.put("C", "purchased-stock-plans", "Purchased stock plans",
                 "The same job twice: once with a license that allows changes for this lot, once with one that does not. The gate names the one permission that is missing.",
                 [("licensed.json", "A made-up job. The plan license allows one building on this lot and changes by a licensed engineer.", "final", True, ["RIGHTS"], [],
                   stock("One building on the owner's lot. Changes by a licensed engineer are allowed.", "licensed")),
                  ("restricted.json", "A made-up job. The plan license was issued for another lot and forbids changes.", "final", False, ["RIGHTS"], [],
                   stock("Issued for a different lot. No changes allowed.", "restricted"))], {k: v for k, v in FILES.items() if k != "owner-calcs.txt"})

        # D: Florida successor engineer
        def d(notified):
            def make(folder):
                r = base()
                r["engagement"]["clientRepresentsRights"] = None
                r["sources"] = [{"id": "S1", "path": "prior-sealed-set.txt", "sha256": "", "title": "Sealed porch plans by the first engineer", "kind": "sealed-engineering",
                                 "use": ["adoption"], "received": "2026-10-28",
                                 "rights": {"basis": "permission", "terms": "The owner's agreement with the first engineer lets the owner reuse the plans for this project."},
                                 "prior": {"name": "C. Prior, PE", "state": "FL", "sealed": True, **({"notified": "2026-11-03", "how": "Certified letter, receipt kept with the job."} if notified else {})}},
                                r["sources"][2]]
                r["inputs"][0]["value"] = "Finish the porch the first engineer designed. That engineer has retired."
                r["inputs"][6].update(value="As drawn on the sealed plans.", verification="Measured on site, 2026-11-05. The drawn spans match.")
                for x in r["decisions"]:
                    if "proposed" in x:
                        x["proposed"]["value"] = x["proposed"]["value"].replace("the owner's plans", "the sealed plans")
                    x["selected"] = x["selected"].replace("the owner's plans", "the sealed plans")
                r["documents"][0].update(path="reissued-set.txt", derivedFrom="S1", priorIdentificationRemoved=True)
                return stamp(folder, r)
            return make
        self.put("D", "florida-successor", "Florida: adopting another engineer's sealed plans",
                 "The successor path: all of the first engineer's work is covered by the successor's own record, the first engineer is notified before sealing, and the "
                 "reused sheets carry the successor's title block. The sheets are not redrawn.",
                 [("record.json", "A made-up job. Notice was sent by certified letter before anything was sealed.", "final", True, ["PRIOR-FL", "PRIOR-NOTICE"], ["DOC-SOURCE"], d(True)),
                  ("before-notice.json", "The same job before the notice went out. Run --notice S1 for a draft.", "final", False, ["PRIOR-NOTICE"], [], d(False))],
                 {"prior-sealed-set.txt": "Stands in for the plans the first engineer sealed. Kept untouched. Made up for this example.\n",
                  "reissued-set.txt": "Stands in for the reused sheets under the successor's own title block, with the first engineer's seal removed.\n",
                  **{k: FILES[k] for k in ("connector-approval.txt", "calc-C1.txt", "calc-C2.txt")}})

        # E: Florida supporting documents
        def e(folder):
            r = base()
            r["sources"] = [dict(r["sources"][0], kind="owner-sketch", use=["intent"], title="Owner's sketch", aiAssisted=None, path="owner-sketch.txt"),
                            {"id": "S2", "path": "geotechnical-report.txt", "sha256": "", "title": "Geotechnical report", "kind": "geotechnical", "received": "2026-10-30",
                             "prior": {"name": "G. Soils, PE", "sealed": True}},
                            {"id": "S4", "path": "boundary-survey.txt", "sha256": "", "title": "Boundary survey", "kind": "survey", "received": "2026-10-30",
                             "prior": {"name": "L. Surveyor, PSM", "sealed": True}},
                            r["sources"][2]]
            r["inputs"][4].update(value="Allowable bearing and groundwater depth as given in the geotechnical report.", basis="Geotechnical report S2, sealed by its author.", **{"from": "S2"})
            r["inputs"][6].update(value="Porch footprint from the owner's sketch, set back from the lot line shown on the survey.", verification="Checked against the survey S4 and measured on site.")
            for x in r["decisions"]:
                x.pop("proposed", None)
                x["selected"] = x["selected"].replace(" as shown on the owner's plans", " as sized in C2").replace(" named on the owner's plans", " selected in C2").replace(", sized as on the owner's plans", ", as sized in C2")
            return stamp(folder, r)
        self.put("E", "florida-supporting-documents", "Florida: a sealed soils report and a survey",
                 "A new original design that relies on two sealed documents by other professionals. Relying on them is not adopting them, so no successor steps and no notice apply.",
                 [("record.json", "A made-up job. The engineer designed from an owner's sketch and relied on a sealed geotechnical report and a survey.", "final", True, ["PRIOR-RELIANCE"], ["PRIOR-NOTICE", "PRIOR-FL"], e)],
                 {"owner-sketch.txt": "Stands in for the owner's hand sketch. Made up for this example.\n",
                  "geotechnical-report.txt": "Stands in for a sealed geotechnical report. Made up for this example.\n",
                  "boundary-survey.txt": "Stands in for a sealed boundary survey. Made up for this example.\n",
                  **{k: FILES[k] for k in ("connector-approval.txt", "calc-C1.txt", "calc-C2.txt", "issued-set.txt")}})

        # F: Texas, work another license holder started and never sealed
        def f(notified):
            def make(folder):
                r = base()
                r["project"]["state"] = "TX"
                r["engineer"].update(licenseState="TX", firmRegistration="Registered firm. The number is in the firm's policy file.")
                r["engagement"].update(clientRepresentsRights=None, accepted="2026-11-02")
                r["sources"] = [{"id": "S1", "path": "unsealed-progress-set.txt", "sha256": "", "title": "Progress drawings by the first engineer, never sealed", "kind": "unsealed-engineering",
                                 "received": "2026-10-28", "rights": {"basis": "permission", "terms": "The owner paid for the drawings and may have them completed by another engineer."},
                                 "prior": {"name": "D. Earlier, PE", "state": "TX", "licensed": True, "sealed": False,
                                           **({"notified": "2026-11-02", "how": "Email with read receipt, kept with the job."} if notified else {})}},
                                r["sources"][2]]
                r["inputs"][0]["value"] = "Complete the porch design the first engineer started."
                r["inputs"][6].update(value="As drawn on the progress drawings.")
                for x in r["decisions"]:
                    if "proposed" in x:
                        x["proposed"]["value"] = x["proposed"]["value"].replace("the owner's plans", "the progress drawings")
                    x["selected"] = x["selected"].replace("the owner's plans", "the progress drawings")
                return stamp(folder, r)
            return make
        self.put("F", "texas-prior-unsealed-work", "Texas: finishing work another engineer started",
                 "Another Texas license holder started the design and never sealed it. The lack of a seal changes nothing: written notice goes out as soon as the engagement is accepted.",
                 [("record.json", "A made-up job. Written notice went to the first engineer the day the engagement was accepted.", "final", True, ["PRIOR-NOTICE"], [], f(True)),
                  ("before-notice.json", "The same job before the notice went out. The gate stops the engineering step and names the rule.", "engineering", False, ["PRIOR-NOTICE"], [], f(False))],
                 {"unsealed-progress-set.txt": "Stands in for progress drawings by another license holder, never sealed. Made up for this example.\n",
                  **{k: FILES[k] for k in ("connector-approval.txt", "calc-C1.txt", "calc-C2.txt", "issued-set.txt")}})

        # G: one decision for forty identical connections
        def g(folder):
            r = base()
            r["calcs"].append({"id": "C3", "covers": "Rafter to beam connection, governing location", "method": "The firm's validated connection template",
                               "path": "calc-C3.txt", "sha256": "", "inputs": ["I2", "I3"],
                               "template": {"id": "CONN-01", "validation": "Checked against a hand calculation and the manufacturer's table when the template was adopted."},
                               "verification": {"method": "validated-template", "evidence": "CONN-01"},
                               "applicability": "Rafter size, spacing, span and uplift are inside the template's limits."})
            r["decisions"][3].update(calcs=["C3"], risk="routine", appliesTo={"count": 40, "where": "Every rafter to beam connection, both sides.",
                                     "applicability": "The same rafter, spacing, span and uplift at all forty. The end rafter governs and is the one calculated."})
            return stamp(folder, r)
        self.put("G", "repeated-standard-connection", "One decision for forty identical connections",
                 "A validated standard connection is used forty times under conditions shown to be the same. One decision, one governing calculation, one acceptance.",
                 [("record.json", "A made-up job. Forty connections are covered by one decision and one calculation.", "final", True, ["OUTCOME"], ["APPLIES", "VERIFY"], g)],
                 dict(FILES, **{"calc-C3.txt": "Stands in for the governing connection calculation from the validated template. Made up for this example.\n"}))

        # H: the roofing changes after the design was accepted
        def h(resolved):
            def make(folder):
                r = stamp(folder, base())
                r["inputs"][3]["value"] = "Concrete tile roofing on sheathing. Dead and live loads as set out in C2, revision 1."
                r["revisions"] = [{"id": "R1", "date": "2026-11-20", "kind": "engineering", "change": "The owner changed the roofing from asphalt shingles to concrete tile.", "changed": ["I3"]}]
                if resolved:
                    r["calcs"][1].update(path="calc-C2-rev1.txt", sha256="")
                    r["decisions"][2].update(selected="A deeper front beam, and the rafter size as shown on the owner's plans.", outcome="revised",
                                             rationale="The proposed beam fails deflection under the tile load. The rafters still pass.")
                    r["documents"][0].update(path="issued-set-rev1.txt", sha256="", revision="1")
                    r["approvals"].append({"id": "A2", "type": "acceptance", "by": ENGINEER, "date": "2026-11-24",
                                           "how": "The engineer's message of 2026-11-24 accepting the tile load and the reopened decisions, kept with the job.",
                                           "covers": ["I3", "D1", "D3", "D4", "D5"]})
                    stamp(folder, r)
                return r
            return make
        self.put("H", "material-design-change", "A change that affects gravity loads",
                 "The roofing changes from shingles to tile. The gate reopens the dead load and the four decisions that rest on it, and leaves the lateral path and five inputs alone.",
                 [("record.json", "A made-up job, right after the change. The earlier acceptance no longer covers what rests on the dead load.", "final", False, ["STALE"], ["ACCEPT"], h(False)),
                  ("resolved.json", "The same job after the calculation was rerun and the engineer accepted the reopened items. The beam grew. The rest did not change.", "final", True, ["OUTCOME"], ["STALE"], h(True))],
                 dict(FILES, **{"calc-C2-rev1.txt": "Stands in for the gravity calculation rerun with the tile load. Made up for this example.\n",
                                "issued-set-rev1.txt": "Stands in for the set drawn again with the deeper beam. Made up for this example.\n"}))

        # I: only the look of the sheets changes
        def i(resolved):
            def make(folder):
                r = stamp(folder, base())
                r["approvals"].append({"id": "A2", "type": "release", "by": ENGINEER, "date": "2026-11-17", "how": "The engineer's signed transmittal of 2026-11-17, kept with the job.", "covers": ["DOC1"]})
                stamp(folder, r)
                r["documents"][0].update(path="issued-set-restyled.txt", sha256="", revision="1")
                r["revisions"] = [{"id": "R1", "date": "2026-11-19", "kind": "graphical", "change": "New title block layout and lettering. No engineering content changed.", "changed": ["DOC1"]}]
                stamp(folder, r)
                if resolved:
                    r["approvals"].append({"id": "A3", "type": "release", "by": ENGINEER, "date": "2026-11-20",
                                           "how": "The engineer read the restyled sheets against the accepted decisions and released them, note of 2026-11-20 kept with the job.", "covers": ["DOC1"]})
                    stamp(folder, r)
                return r
            return make
        self.put("I", "cosmetic-drawing-revision", "A change to how the sheets look",
                 "The drafting style changes and the engineering does not. The gate asks for a document review and reopens no calculation or decision.",
                 [("record.json", "A made-up job, right after the sheets were restyled. Every decision is still accepted. Only the release needs a new look.", "final", False, ["RELEASE-STALE"], ["STALE", "ACCEPT"], i(False)),
                  ("resolved.json", "The same job after the engineer reviewed the restyled sheets.", "final", True, [], ["RELEASE-STALE", "STALE"], i(True))],
                 dict(FILES, **{"issued-set-restyled.txt": "Stands in for the same set with a new title block layout. Made up for this example.\n"}))

        # J: a review that ends in the engineer's own report
        def j(folder):
            r = base()
            r["engagement"] = {"type": "review", "signed": "2026-11-02"}
            r.pop("scope")
            r["sources"] = [{"id": "S1", "path": "contractor-drawings.txt", "sha256": "", "title": "Contractor's framing drawings", "kind": "contractor-drawing", "received": "2026-10-28",
                             "rights": {"basis": "permission", "terms": "The owner's contract lets the owner share the drawings for an independent review."}}]
            r["inputs"][0].update(value="The owner wants an independent opinion on the framing before building.")
            r["inputs"][6].update(value="As shown on the contractor's drawings.", verification="Read from the drawings. The site was not measured, and the report says so.")
            r["decisions"] = [
                {"id": "D1", "topic": "conclusion", "component": "Framing members", "selected": "The beam and rafters shown are adequate for the loads in C1 and C2.",
                 "basis": ["I2", "I3", "I6"], "calcs": ["C2"], "rationale": "Strength and deflection pass."},
                {"id": "D2", "topic": "conclusion", "component": "Ledger attachment", "selected": "The ledger attachment shown is not adequate for the uplift in C1. The report recommends a redesign by the project's engineer.",
                 "basis": ["I2", "I5"], "calcs": ["C1"], "rationale": "The fasteners shown fall short of the uplift."},
            ]
            r["calcs"][1].update(inputs=["I1", "I2", "I3", "I6"])
            r["findings"] = []
            r["approvals"][0].update(covers=["I1", "I2", "I3", "I5", "I6", "D1", "D2"], how="The engineer's message of 2026-11-10 accepting the basis and both conclusions, kept with the job.")
            r["documents"] = [{"id": "DOC1", "path": "review-report.txt", "sha256": "", "kind": "report", "status": "reviewed", "release": "final"}]
            return stamp(folder, r)
        self.put("J", "review-only-engagement", "A review that ends in a report",
                 "The client wants an engineer's opinion, not a seal on the contractor's drawings. The engineer issues their own report and takes no responsibility for the drawings.",
                 [("record.json", "A made-up job. The engineer reviewed a contractor's framing drawings and issued a report with two conclusions.", "final", True, ["REVIEW-SCOPE"], ["DOC-SOURCE", "DEC-TOPIC"], j)],
                 {"contractor-drawings.txt": "Stands in for a contractor's framing drawings. Made up for this example.\n",
                  "review-report.txt": "Stands in for the engineer's own review report. Made up for this example.\n",
                  **{k: FILES[k] for k in ("calc-C1.txt", "calc-C2.txt")}})

        self.page = page(self.index)
        (self.out / "index.json").write_text(json.dumps({"schema": "responsible-charge-examples/2.0", "today": "2026-12-29", "examples": self.index}, indent=2, ensure_ascii=False) + "\n",
                                              encoding="utf-8", newline="\n")


def page(index):
    """references/examples.md, written from the same list so the two never disagree."""
    out = ["# Examples", "", "Ten made-up jobs, each a small folder with a record the gate can run. None holds a design value: sizes are "
           "\"as set out in C2\", never a number.", "",
           "```bash", "python scripts/gate.py assets/examples/a-perfect-owner-design/record.json --today 2026-12-29", "```", "",
           "| | Job | Record | What it shows | The gate says |", "|---|---|---|---|---|"]
    for e in index:
        out.append("| %s | %s | [`%s`](../assets/examples/%s) | %s | %s at `%s` |" % (
            e["example"], e["title"], e["record"], e["record"], e["about"],
            "Nothing in the way" if e["ready"] else "Held: " + ", ".join("`%s`" % c for c in e["expect"]), e["target"]))
    out += ["", "The examples are generated in the repository, so their fingerprints are always right. "
            "[`index.json`](../assets/examples/index.json) lists what each record is expected to produce, and the tests run them all.", ""]
    return "\n".join(out)


def same(a, b):
    c = filecmp.dircmp(a, b)
    if c.left_only or c.right_only or c.funny_files:
        return False
    _, mismatch, errors = filecmp.cmpfiles(a, b, c.common_files, shallow=False)
    return not mismatch and not errors and all(same(Path(a) / d, Path(b) / d) for d in c.common_dirs)


def main():
    target = SKILL / "assets" / "examples"
    if "--check" in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            b = Builder(tmp)
            b.build()
            if not target.is_dir() or not same(tmp, target) or not PAGE.is_file() or PAGE.read_text(encoding="utf-8") != b.page:
                sys.exit("skills/responsible-charge/assets/examples is out of date. Run: python scripts/build_rc_examples.py")
        return print("The responsible-charge examples are up to date.")
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else target
    if out == target:
        shutil.rmtree(out, ignore_errors=True)
    b = Builder(out)
    b.build()
    if out == target:
        PAGE.write_text(b.page, encoding="utf-8", newline="\n")
    print("Wrote %d records in %s" % (len(json.loads((out / "index.json").read_text(encoding="utf-8"))["examples"]), out))


if __name__ == "__main__":
    main()
