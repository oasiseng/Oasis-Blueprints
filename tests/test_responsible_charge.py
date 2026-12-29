"""The responsible-charge skill, version 2.0: its gate, its rules file, its examples and its pages. Needs no browser.

The gate can be wrong in two directions, and both are defects. It must never call a record ready when something required
is missing, and it must never hold up legitimate engineering. Each case below starts from one of the worked examples,
changes one thing, and says which way the gate has to answer.

Version 0.1 tests that enforced a rule nobody could cite were rewritten, not kept. The reasons are in the class
`WhatChangedFromVersion01`.

Run from the repository root: python -m unittest tests.test_responsible_charge -v
"""
import datetime, inspect, json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "responsible-charge"
GATE = SKILL / "scripts" / "gate.py"
EXAMPLES = SKILL / "assets" / "examples"
TODAY = "2026-12-29"
RULES = json.loads((SKILL / "assets" / "rules.json").read_text(encoding="utf-8"))
INDEX = json.loads((EXAMPLES / "index.json").read_text(encoding="utf-8"))
ENGINEER = "A. Engineer, PE"
REAL = datetime.date.today().isoformat()       # snapshots are taken on the actual date only, so a few tests need it
OASIS = SKILL / "assets" / "policy.oasis.example.json"
NEVER_SAID = ("legally compliant", "engineering certified", "guaranteed safe", "approved by the engineer", "authorized for sealing")

sys.path.insert(0, str(GATE.parent))
import gate as module  # noqa: E402


def run(*args, today=TODAY, script=GATE, central=None, split=False):
    """Run the gate. `central` sets the firm-wide policy variable; a developer's own setting never reaches a test."""
    env = {k: v for k, v in os.environ.items() if k != module.POLICY_ENV}
    if central:
        env[module.POLICY_ENV] = str(central)
    r = subprocess.run([sys.executable, str(script), *map(str, args), *(["--today", today] if today else [])],
                       capture_output=True, text=True, encoding="utf-8", env=env)
    return (r.returncode, r.stdout, r.stderr) if split else (r.returncode, r.stdout + r.stderr)


class Job(unittest.TestCase):
    """A copy of one worked example in its own folder."""
    example, name = "a-perfect-owner-design", "record.json"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="responsible-charge-")
        self.addCleanup(self.temp.cleanup)
        self.use(self.example, self.name)

    def use(self, example, name="record.json"):
        self.folder = Path(self.temp.name) / example
        if self.folder.exists():
            shutil.rmtree(self.folder)
        shutil.copytree(EXAMPLES / example, self.folder)
        self.path = self.folder / name
        self.r = json.loads(self.path.read_text(encoding="utf-8"))
        return self.r

    def item(self, ident):
        for part in ("sources", "inputs", "calcs", "decisions", "tools", "documents", "approvals", "findings"):
            for x in self.r.get(part, []):
                if x.get("id") == ident:
                    return x
        raise KeyError(ident)

    def save(self):
        self.path.write_text(json.dumps(self.r), encoding="utf-8")

    def text(self, *args, **kw):
        self.save()
        return run(self.path, *args, **kw)

    def report(self, target="final", *args, **kw):
        self.save()
        code, out = run(self.path, "--target", target, "--json", *args, **kw)
        self.assertNotIn("Traceback", out)
        data = json.loads(out)
        self.assertEqual(code, 0 if data["ready"] else 2, out)
        return data

    def codes(self, data, *levels):
        return [f["code"] for f in data["findings"] if not levels or f["level"] in levels]

    def passes(self, target="final", **kw):
        data = self.report(target, **kw)
        held = [(f["level"], f["code"], f["what"]) for f in data["findings"] if f["level"] in ("BLOCK", "REVIEW")]
        self.assertTrue(data["ready"], held)
        self.assertEqual(data["statement"], module.DONE[target])
        return data

    def caught(self, code, level="BLOCK", origin=None, target="final", **kw):
        data = self.report(target, **kw)
        self.assertFalse(data["ready"], "the gate let this through")
        hits = [f for f in data["findings"] if f["code"] == code and f["level"] == level]
        self.assertTrue(hits, "expected %s %s, got %s" % (level, code, [(f["level"], f["code"]) for f in data["findings"] if f["level"] != "INFO"]))
        for f in [f for f in data["findings"] if f["level"] == "BLOCK"]:
            self.well_formed(f)
        if origin:
            self.assertEqual(hits[0]["origin"], origin, hits[0])
        return hits[0]

    def well_formed(self, f):
        """Every block says what is wrong, why it matters, where it comes from, what it affects and how to fix it."""
        self.assertIn(f["origin"], ("law", "safety", "contract", "firm", "record"), f)
        for key in ("what", "why", "fix"):
            self.assertTrue(f[key].strip(), (key, f))
        if f["origin"] == "law":
            self.assertTrue(f["authority"].strip(), f)
        self.assertNotIn("consult a professional", (f["what"] + f["fix"]).lower())


# ------------------------------------------------------------------ the examples

class Examples(unittest.TestCase):
    def test_every_example_says_what_the_index_expects(self):
        self.assertEqual(sorted({e["example"] for e in INDEX["examples"]}), list("ABCDEFGHIJ"))
        for e in INDEX["examples"]:
            with self.subTest(e["record"]):
                code, out = run(EXAMPLES / e["record"], "--target", e["target"], "--json", today=INDEX["today"])
                data = json.loads(out)
                codes = [f["code"] for f in data["findings"]]
                self.assertEqual(data["ready"], e["ready"], [(f["level"], f["code"], f["what"]) for f in data["findings"] if f["level"] != "INFO"])
                self.assertEqual(code, 0 if e["ready"] else 2)
                for c in e["expect"]:
                    self.assertIn(c, codes)
                for c in e["never"]:
                    self.assertNotIn(c, codes)

    def test_the_examples_are_built_from_the_script(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_rc_examples.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_the_gate_never_claims_more_than_it_checked(self):
        for e in INDEX["examples"]:
            for target in module.ORDER:
                with self.subTest(e["record"], target=target):
                    code, out = run(EXAMPLES / e["record"], "--target", target, today=INDEX["today"])
                    self.assertIn(code, (0, 2), out)
                    self.assertIn("cannot tell whether the record is true or the design is adequate", out)
                    for phrase in NEVER_SAID + ("is sealed", "is certified", "compliant"):
                        self.assertNotIn(phrase, out.lower())
        code, out = run(EXAMPLES / "a-perfect-owner-design" / "record.json")
        self.assertIn("Required workflow checks completed. Ready for responsible professional review and issuance decision.", out)

    def test_examples_hold_no_design_values(self):
        for path in EXAMPLES.rglob("*"):
            if path.is_file():
                self.assertIsNone(re.search(r"\b\d+(\.\d+)?\s?(psf|psi|ksi|plf|kips?|mph|lbs?|in\.|ft)\b|\b\dx\d+\b", path.read_text(encoding="utf-8")), path)


# ------------------------------------------------------------------ legitimate work the gate must let through

class LegitimateWork(Job):
    def test_a_design_that_matches_the_proposal_in_every_value(self):
        data = self.passes()
        self.assertEqual(self.codes(data, "BLOCK", "REVIEW", "ADVISORY"), [], "a match is not a warning")
        outcome = next(f for f in data["findings"] if f["code"] == "OUTCOME")
        self.assertEqual(outcome["level"], "INFO")
        self.assertIn("All 5 selections match what was proposed", outcome["what"])
        self.assertTrue(all(state == "accepted" for state in data["items"].values()), data["items"])

    def test_the_proposed_beam_is_checked_directly_and_kept(self):
        d = self.item("D3")
        self.assertEqual(d["selected"], d["proposed"]["value"])
        self.assertEqual(self.passes()["items"]["D3"], "accepted")

    def test_wording_about_the_client_never_stops_anything(self):
        for why in ("The client's proposed beam satisfies the independently calculated requirements.",
                    "It matches the owner's plans, and it passes with our loads (C2).",
                    "Sized per the owner's drawings and confirmed in C2."):
            with self.subTest(why=why):
                self.item("D3")["rationale"] = why
                self.passes()

    def test_a_verified_fact_from_the_owners_plans_is_reused(self):
        self.assertEqual(self.item("I6")["from"], "S1")
        self.assertNotIn("INPUT-PROPOSED", self.codes(self.passes()))

    def test_licensed_content_is_reused(self):
        self.use("c-purchased-stock-plans", "licensed.json")
        self.assertIn("RIGHTS", self.codes(self.passes(), "INFO"))

    def test_a_sealed_soils_report_is_relied_on_without_successor_steps(self):
        self.use("e-florida-supporting-documents")
        data = self.passes()
        self.assertNotIn("PRIOR-NOTICE", self.codes(data))
        self.assertNotIn("PRIOR-FL", self.codes(data))
        self.assertIn("61G15-27.001(3)", next(f for f in data["findings"] if f["code"] == "PRIOR-RELIANCE")["authority"])

    def test_one_decision_covers_forty_connections(self):
        self.use("g-repeated-standard-connection")
        self.assertEqual(self.item("D4")["appliesTo"]["count"], 40)
        self.assertEqual(len([d for d in self.r["decisions"] if d["topic"] == "connections"]), 1)
        self.passes()

    def test_one_acceptance_covers_a_whole_group(self):
        self.assertEqual(len([a for a in self.r["approvals"] if a["type"] == "acceptance"]), 1)
        self.assertEqual(len(self.item("A1")["covers"]), 11)
        self.passes()

    def test_one_calculation_supports_several_decisions(self):
        self.assertEqual([d["id"] for d in self.r["decisions"] if "C2" in d["calcs"]], ["D1", "D3", "D4", "D5"])
        self.passes()

    def test_a_solo_engineer_needs_no_second_engineer(self):
        self.r["findings"] = []
        self.assertEqual(self.item("C2")["verification"]["by"], ENGINEER)
        self.passes()

    def test_a_draft_may_go_out_before_the_decisions_are_accepted(self):
        self.r["approvals"] = []
        self.r["documents"].append({"id": "DOC0", "path": "issued-set.txt", "sha256": self.item("DOC1")["sha256"], "kind": "drawings",
                                    "status": "draft", "release": "preliminary", "preliminaryNote": True})
        self.passes("preliminary")
        self.passes("engineering")
        self.caught("ACCEPT", target="final")

    def test_a_revised_design_passes_once_it_is_accepted_again(self):
        self.use("h-material-design-change", "resolved.json")
        data = self.passes()
        self.assertEqual(data["items"]["D3"], "accepted")

    def test_a_validated_template_counts_as_the_check(self):
        self.use("g-repeated-standard-connection")
        self.assertEqual(self.item("C3")["verification"]["method"], "validated-template")
        self.assertNotIn("VERIFY", self.codes(self.passes()))

    def test_a_high_capability_ai_workflow_raises_nothing(self):
        data = self.passes()
        self.assertFalse([c for c in self.codes(data) if c.startswith("AI-")])

    def test_a_model_with_no_reasoning_setting_is_fine(self):
        for reasoning in ({"equivalent": "No adjustable setting. Each result is checked by a second run with separately entered loads."}, {}, {"setting": "max"}):
            with self.subTest(reasoning=reasoning):
                self.item("T1")["reasoning"] = reasoning
                data = self.passes()
                self.assertNotIn("AI-CLAIM", self.codes(data))
                self.assertNotIn("AI-MIN", self.codes(data))

    def test_engineering_without_ai(self):
        self.r["tools"] = []
        self.item("C2").pop("tool")
        self.assertIn("No software or AI tool is on record", json.dumps(self.passes()))

    def test_every_kind_of_check_is_accepted(self):
        self.r["tools"].append({"id": "T3", "kind": "ai", "tool": "Second assistant", "provider": "Another provider", "model": "another", "tier": "reasoning",
                                "processing": "local", "reasoning": {"setting": "high"}})
        ways = {"hand": {"by": ENGINEER, "evidence": "Last page of calc-C2.txt."},
                "software": {"evidence": "Frame model run kept with the job."},
                "alternate-method": {"by": ENGINEER, "evidence": "Checked by span tables."},
                "benchmark": {"evidence": "C1"},
                "independent-ai": {"tool": "T3", "evidence": "Second run with separately entered loads, kept with the job."},
                "engineer-review": {"by": ENGINEER},
                "independent-review": {"by": "B. Checker, PE"}}
        for method, more in ways.items():
            with self.subTest(method=method):
                self.item("C2")["verification"] = dict(method=method, **more)
                self.passes()

    def test_a_review_that_ends_in_the_engineers_own_report(self):
        self.use("j-review-only-engagement")
        data = self.passes()
        self.assertIn("REVIEW-SCOPE", self.codes(data, "INFO"))
        self.assertNotIn("DEC-TOPIC", self.codes(data))

    def test_a_restyled_sheet_reopens_no_engineering(self):
        self.use("i-cosmetic-drawing-revision")
        data = self.report()
        self.assertEqual(self.codes(data, "BLOCK", "REVIEW"), ["RELEASE-STALE"])
        self.assertTrue(all(state == "accepted" for state in data["items"].values()), data["items"])
        self.assertIn("document review only", data["findings"][0]["fix"])

    def test_a_state_with_no_rules_package_is_not_a_dead_end(self):
        self.r["project"]["state"] = "GA"
        self.r["engineer"]["licenseState"] = "GA"
        self.passes("intake")
        self.passes("engineering")
        self.caught("J-REVIEW", "REVIEW", target="final")
        self.r["jurisdictionReview"] = {"authorities": [{"cite": "The Georgia board's rules on responsible charge and sealing", "readOn": "2026-11-01"}],
                                        "by": ENGINEER, "date": "2026-11-01"}
        data = self.passes()
        self.assertFalse([f for f in data["findings"] if f["level"] == "BLOCK" and f["origin"] == "law"], "no law is cited for a state with no rules on file")

    def test_advice_never_holds_a_job(self):
        self.r["findings"].append({"id": "F9", "severity": "minor", "finding": "A leader on the detail sheet crosses a dimension.", "status": "open"})
        self.item("T1")["reasoning"] = {"setting": "low"}
        self.r["engagement"].pop("signed")
        data = self.passes()
        self.assertEqual(sorted(self.codes(data, "ADVISORY")), ["AGREEMENT", "AI-MIN", "FINDING"])

    def test_an_engineer_called_claude_or_ai_is_a_person(self):
        for name in ("Claude Dupont, PE", "Ai Tanaka, PE", "Gemini Okafor, PE"):
            with self.subTest(name=name):
                self.use(self.example)
                self.r["engineer"]["name"] = name
                for a in self.r["approvals"]:
                    a["by"] = name
                self.item("C2")["verification"]["by"] = name
                self.passes()

    def test_a_job_with_no_structural_topics(self):
        self.use("b-partly-correct-design")
        self.r["decisions"] = [dict(self.item("D4"), topic="wind", component="Roof covering attachment")]
        self.item("A1")["covers"] = [c for c in self.item("A1")["covers"] if c not in ("D1", "D2", "D3", "D5")]
        self.caught("DEC-TOPIC", "REVIEW")
        self.r["scope"]["topics"] = []
        self.passes()

    def test_nothing_stops_intake(self):
        new = self.folder / "new.json"
        self.assertEqual(run("--new", new)[0], 0)
        code, out = run(new, "--target", "intake")
        self.assertEqual(code, 0, out)
        self.assertNotEqual(run("--new", new)[0], 0, "an existing record is never replaced")
        self.assertEqual(run(new)[0], 2)

    def test_the_issued_file_may_carry_a_signature(self):
        data = self.passes("issued")
        self.assertNotEqual(self.item("DOC1")["sealed"]["sha256"], self.item("DOC1")["sha256"])
        self.assertIn("DOC-SEALED", self.codes(data, "INFO"))
        self.assertIn("three years", next(f for f in data["findings"] if f["code"] == "RETAIN")["what"])

    def test_the_firm_file_holds_what_never_changes(self):
        for key in ("licenseState", "licenseNumber", "licenseExpires", "competence", "firmRegistration"):
            self.r["engineer"].pop(key)
        (self.folder / "policy.json").write_text(json.dumps({
            "name": "Test firm", "firm": {"qualification": {"FL": "Qualified business organization."}},
            "engineers": [{"name": ENGINEER, "licenses": {"FL": {"number": "00000", "expires": "2027-02-28"}}, "competence": "Residential structures."}]}), encoding="utf-8")
        self.assertEqual(self.codes(self.passes(), "BLOCK", "REVIEW", "ADVISORY"), [])


# ------------------------------------------------------------------ what the gate must catch

class WhatMustBeCaught(Job):
    def test_sheets_with_no_engineering_behind_them(self):
        for d in self.r["decisions"]:
            d["calcs"], d["evidence"] = [], []
        self.caught("DEC-SUPPORT", origin="safety")
        self.r["decisions"], self.r["approvals"] = [], []
        self.caught("DEC-NONE", origin="safety")

    def test_a_seal_on_someone_elses_documents(self):
        self.r["engagement"]["type"] = "review and stamp"
        f = self.caught("E-TYPE", origin="law", target="engineering")
        self.assertIn("471.033(1)(j)", f["authority"])
        self.assertIn("engagement.type review", f["fix"])
        self.use(self.example)
        shutil.copyfile(self.folder / "owner-plans.txt", self.folder / "issued-set.txt")
        self.item("DOC1")["sha256"] = self.item("S1")["sha256"]
        self.caught("DOC-SOURCE", origin="law")

    def test_an_edited_copy_of_the_owners_sheets(self):
        self.item("DOC1")["derivedFrom"] = "S1"
        f = self.caught("DOC-SOURCE", "REVIEW", origin="law")
        self.assertIn("a fair question for the board", f["why"])
        self.r["reviews"] = [{"code": "DOC-SOURCE", "item": "DOC1", "by": ENGINEER, "date": "2026-11-16",
                              "rationale": "Every sheet was rebuilt in our template from the accepted decisions and read back against C1 and C2."}]
        self.passes()

    def test_a_license_that_does_not_cover_the_job(self):
        for change, said in ((dict(licenseExpires="2026-02-28"), "expired on 2026-02-28"), (dict(licenseState="TX"), "license on record is for TX"),
                             (dict(licenseNumber=""), "No license number")):
            with self.subTest(change=change):
                self.use(self.example)
                self.r["engineer"].update(change)
                self.assertIn(said, self.caught("E-LICENSE", origin="law", target="engineering")["what"])

    def test_a_texas_firm_with_no_registration(self):
        self.use("f-texas-prior-unsealed-work")
        self.r["engineer"].pop("firmRegistration")
        self.assertIn("1001.405", self.caught("E-FIRM", origin="law", target="engineering")["authority"])

    def test_a_license_term_that_forbids_the_use(self):
        self.use("c-purchased-stock-plans", "restricted.json")
        f = self.caught("RIGHTS", origin="contract")
        self.assertIn("No changes allowed", f["what"])
        self.item("S1")["rights"]["resolution"] = "The plan seller gave written permission to change the plan for this lot, email kept with the job."
        self.passes()
        self.item("S1")["rights"] = {}
        self.assertIn("what its license allows", self.caught("RIGHTS", "REVIEW", origin="contract")["what"])

    def test_a_document_nobody_can_place(self):
        self.item("S1")["kind"] = "unknown"
        self.item("S1").pop("use")
        self.caught("SRC-KIND", "REVIEW")
        self.item("S1").update(kind="contractor-drawing", use=["candidate"], rights={"basis": "owner-created"})
        self.r["engagement"]["clientRepresentsRights"] = None
        self.assertIn("do not agree", self.caught("RIGHTS", "REVIEW")["why"])

    def test_a_load_path_with_a_gap(self):
        self.r["decisions"] = [d for d in self.r["decisions"] if d["id"] != "D2"]
        self.item("A1")["covers"].remove("D2")
        self.assertIn("lateral and uplift system", self.caught("DEC-TOPIC", "REVIEW", origin="safety")["what"])
        self.use(self.example)
        self.item("D3")["selected"] = ""
        self.caught("DEC-OPEN", origin="safety")

    def test_a_selection_with_nothing_behind_it(self):
        self.item("D5")["calcs"] = []
        f = self.caught("DEC-SUPPORT")
        self.assertIn("Agreement with the proposal is not support", f["why"])
        self.assertEqual(f["scope"][:1], ["D5"])

    def test_a_governing_load_copied_from_the_proposal(self):
        self.item("I2").update({"from": "S2", "basis": ""})
        f = self.caught("INPUT-PROPOSED", origin="safety")
        self.assertTrue(f["authority"].startswith("Technical requirement"), f["authority"])
        self.assertIn("18.011(1)(a)2.", f["authority"])
        self.assertIn("A matching value is fine", f["fix"])
        self.use(self.example)
        self.item("I4")["basis"] = ""
        self.caught("INPUT-BASIS", origin="safety")
        self.use(self.example)
        self.r["inputs"] = [x for x in self.r["inputs"] if x["topic"] != "code"]
        self.caught("INPUT-TOPIC", "REVIEW")

    def test_a_missing_notice_to_the_earlier_engineer(self):
        self.use("d-florida-successor", "before-notice.json")
        f = self.caught("PRIOR-NOTICE", origin="law")
        self.assertIn("61G15-27.001(2)", f["authority"])
        self.assertIn("Consent is not", f["why"])
        self.passes("engineering")
        self.use("f-texas-prior-unsealed-work", "before-notice.json")
        f = self.caught("PRIOR-NOTICE", origin="law", target="engineering")
        self.assertIn("137.33(i)", f["authority"])
        self.assertIn("sealed or not", f["what"])

    def test_a_notice_is_drafted_and_never_sent(self):
        self.use("d-florida-successor", "before-notice.json")
        before = self.path.read_bytes()
        code, out = run(self.path, "--notice", "S1")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("DRAFT. Not sent."))
        self.assertIn("C. Prior, PE", out)
        self.assertEqual(self.path.read_bytes(), before)

    def test_another_engineers_design_filed_as_a_supporting_document(self):
        self.use("d-florida-successor")
        self.item("S1")["use"] = ["reliance"]
        f = self.caught("PRIOR-CLASS", origin="record", target="engineering")
        self.assertIn("adopting or building on it", f["why"])

    def test_the_title_block_of_the_first_engineer(self):
        self.use("d-florida-successor")
        self.item("DOC1")["priorIdentificationRemoved"] = False
        self.assertIn("471.025(4)", self.caught("PRIOR-TITLE", origin="law")["authority"])

    def test_a_protected_document_sent_to_an_outside_tool(self):
        self.item("S1")["rights"] = {"basis": "permission", "noExternalTools": True}
        self.caught("DATA-SOURCE", origin="contract", target="engineering")
        self.use(self.example)
        self.r["engagement"]["noExternalTools"] = True
        self.caught("DATA", origin="contract", target="engineering")
        self.use(self.example)
        self.item("T1").pop("dataTerms")
        f = self.caught("DATA", "REVIEW", origin="law", target="engineering")
        self.assertIn("61G15-19.001(6)(q)", f["authority"])

    def test_an_acceptance_the_engineer_did_not_give(self):
        for change, said in ((dict(by="AI assistant"), "in the name of a tool"), (dict(by="B. Somebody"), "the engineer in charge is"),
                             (dict(how=""), "does not say how"), (dict(inferred=True), "marked as supposed"), (dict(date="2027-06-01"), "has not come yet"),
                             (dict(date="soon"), "no date")):
            with self.subTest(change=change):
                self.use(self.example)
                self.item("A1").update(change)
                f = self.caught("APPROVAL", origin="record")
                self.assertIn(said, f["what"])
                self.caught("ACCEPT", origin="record")

    def test_a_fabricated_acceptance_is_never_fingerprinted(self):
        self.item("A1").update(by="AI assistant")
        self.item("A1").pop("seen")
        self.text("--fingerprint")
        self.assertNotIn("seen", json.loads(self.path.read_text(encoding="utf-8"))["approvals"][0])

    def test_a_supposed_acceptance_is_pointed_out(self):
        self.item("A1")["how"] = "The engineer would probably approve these, as on the last job."
        self.assertIn("APPROVAL-WORDING", self.codes(self.report(), "ADVISORY"))

    def test_decisions_nobody_accepted(self):
        self.r["approvals"] = []
        f = self.caught("ACCEPT", origin="record")
        self.assertIn("18.011(1)(a)1.", f["authority"])
        self.assertIn("DOC1", f["scope"])
        self.passes("engineering")

    def test_a_change_after_acceptance_reopens_what_rests_on_it(self):
        self.item("I2")["value"] = "A higher wind speed after the map was corrected."
        f = self.caught("STALE", origin="record")
        self.assertIn("18.011(1)(a)1.", f["authority"])
        self.assertIn("I2 changed after A1", f["what"])
        self.assertEqual(sorted(i for i in f["scope"] if i[0] in "ID" and not i.startswith("DOC")), ["D1", "D2", "D3", "D4", "D5", "I2"])

    def test_a_targeted_change_leaves_the_rest_alone(self):
        self.use("h-material-design-change")
        data = self.report()
        self.assertEqual({i for i, state in data["items"].items() if state == "reopened"}, {"I3", "D1", "D3", "D4", "D5"})
        self.assertEqual({i for i, state in data["items"].items() if state == "accepted"}, {"I1", "I2", "I4", "I5", "I6", "D2"})
        code, out = run(self.path, "--affected", "I3")
        self.assertIn("A change to I3 reopens: C2, D1, D3, D4, D5, DOC1.", out)
        self.assertIn("Everything else stands", out)

    def test_a_changed_calculation(self):
        (self.folder / "calc-C2.txt").write_text("Rerun with a different span.", encoding="utf-8")
        f = self.caught("CALC-FILE", origin="record")
        self.assertIn("changed after it was recorded", f["what"])
        self.item("C2")["sha256"] = ""
        self.text("--fingerprint")
        self.r = json.loads(self.path.read_text(encoding="utf-8"))
        data = self.report()
        self.assertIn("C2 changed after A1", next(f for f in data["findings"] if f["code"] == "STALE")["what"])
        self.assertEqual(data["items"]["D2"], "accepted", "the lateral path does not rest on C2")
        self.assertEqual(data["items"]["D3"], "reopened")

    def test_a_released_set_that_no_longer_shows_the_same_decisions(self):
        self.r["decisions"] = [d for d in self.r["decisions"] if d["id"] != "D5"]
        self.r["scope"]["topics"].remove("foundation")
        f = self.caught("RELEASE-STALE", origin="record")
        self.assertIn("D5 changed, added or removed", f["what"])
        self.assertNotIn("document review only", f["fix"])

    def test_an_open_review_finding(self):
        self.r["findings"].append({"id": "F3", "severity": "material", "finding": "The ledger fasteners are not shown at the door opening.", "affects": ["D2"], "status": "open"})
        self.assertEqual(self.caught("FINDING", origin="safety")["scope"], ["D2"])

    def test_references_that_lead_nowhere(self):
        self.item("D3")["calcs"] = ["C9"]
        self.caught("DEC-REF", origin="record")
        self.use(self.example)
        self.item("C2")["inputs"].append("I9")
        self.caught("CALC-REF", origin="record")
        self.use(self.example)
        self.item("A1")["covers"].append("D9")
        self.caught("APPROVAL-REF", origin="record")
        self.use(self.example)
        self.item("D2")["id"] = "D1"
        self.caught("ID", origin="record", target="intake")

    def test_evidence_that_is_missing_or_altered(self):
        for name, code, target in (("calc-C1.txt", "CALC-FILE", "final"), ("owner-plans.txt", "SRC-FILE", "engineering"), ("issued-set.txt", "DOC-FILE", "final")):
            with self.subTest(name):
                self.use(self.example)
                keep = (self.folder / name).read_bytes()
                (self.folder / name).write_text("Altered.", encoding="utf-8")
                self.assertIn("changed after it was recorded", self.caught(code, origin="record", target=target)["what"])
                (self.folder / name).unlink()
                self.assertIn("is not there", self.caught(code, origin="record", target=target)["what"])
                (self.folder / name).write_bytes(keep)

    def test_a_check_that_cannot_be_shown(self):
        cases = (({"method": "hand"}, "points to nothing"),
                 ({"method": "independent-ai", "tool": "T1", "evidence": "Second run."}, "is the tool that produced it"),
                 ({"method": "independent-ai", "tool": "T7", "evidence": "Second run."}, "not in the record"),
                 ({"method": "independent-review", "by": "GPT reviewer"}, "It is not a professional review"),
                 ({"method": "benchmark", "evidence": "C9"}, "which is not in the record"),
                 ({"method": "looked fine"}, "is not one the gate knows"))
        for verification, said in cases:
            with self.subTest(verification=verification):
                self.item("C2")["verification"] = verification
                self.assertIn(said, self.caught("VERIFY-CLAIM", origin="record")["what"])

    def test_two_runs_of_one_model_are_not_independent(self):
        self.r["tools"].append({"id": "T3", "kind": "ai", "tool": "Second session", "tier": "reasoning", "processing": "local"})
        self.item("C2")["verification"] = {"method": "independent-ai", "tool": "T3", "evidence": "Second run kept with the job."}
        self.assertIn("VERIFY-COMMON", self.codes(self.passes(), "ADVISORY"))

    def test_a_critical_result_with_no_second_check(self):
        self.item("C2").pop("verification")
        f = self.caught("VERIFY", origin="firm")
        self.assertIn("Not a legal requirement", f["authority"])
        self.item("D3")["risk"] = "standard"
        data = self.passes()
        self.assertIn("VERIFY", self.codes(data, "ADVISORY"))

    def test_a_capability_the_record_cannot_back_up(self):
        self.item("T1")["reasoning"] = {"setting": "max", "verified": True}
        f = self.caught("AI-CLAIM", origin="record")
        self.assertIn("Unverified is an honest answer", f["fix"])

    def test_a_tool_named_as_the_engineer(self):
        self.r["engineer"]["name"] = "AI assistant"
        self.assertIn("which is a tool", self.caught("E-NAME", origin="record", target="engineering")["what"])

    def test_an_acceptance_cannot_be_widened_afterwards(self):
        self.r["decisions"].append(dict(self.item("D5"), id="D6", component="Added later"))
        self.item("A1")["covers"].append("D6")
        self.assertIn("D6", self.caught("APPROVAL-ADDED", origin="record")["what"])

    def test_a_record_that_is_all_shape_and_no_content(self):
        for d in self.r["decisions"]:
            d.update(selected="OK", calcs=[], evidence=[], rationale="")
        self.caught("BOILERPLATE", origin="record")
        new = self.folder / "blank.json"
        run("--new", new)
        code, out = run(new)
        self.assertEqual(code, 2, out)
        self.assertNotIn("Traceback", out)

    def test_a_legal_duty_is_not_waved_away(self):
        self.use("d-florida-successor", "before-notice.json")
        self.r["reviews"] = [{"code": "PRIOR-NOTICE", "item": "S1", "by": ENGINEER, "date": "2026-11-04", "rationale": "The first engineer has retired, so notice serves no purpose."}]
        f = self.caught("PRIOR-NOTICE", origin="law")
        self.assertIn("It does not clear it", f["note"])

    def test_a_question_needs_the_engineers_own_answer(self):
        self.item("DOC1")["derivedFrom"] = "S1"
        for answer in ({"by": "AI assistant", "date": "2026-11-16", "rationale": "The sheets look fine to me."},
                       {"by": ENGINEER, "date": "2026-11-16", "rationale": "ok"}, {"by": ENGINEER, "rationale": "Checked every sheet against C1 and C2."}):
            with self.subTest(answer=answer):
                self.r["reviews"] = [dict(code="DOC-SOURCE", item="DOC1", **answer)]
                self.assertIn("does not settle it", self.caught("DOC-SOURCE", "REVIEW")["fix"])

    def test_a_grouped_decision_still_has_to_fit_the_project(self):
        self.use("g-repeated-standard-connection")
        self.item("D4")["appliesTo"].pop("applicability")
        self.caught("APPLIES", "REVIEW", origin="safety")
        self.use("g-repeated-standard-connection")
        self.item("C3").pop("applicability")
        self.caught("APPLIES", "REVIEW", origin="safety")

    def test_a_draft_that_leaves_unmarked(self):
        self.r["documents"].append({"id": "DOC0", "path": "issued-set.txt", "sha256": self.item("DOC1")["sha256"], "release": "preliminary"})
        self.assertIn("61G15-23.001(2)(b)", self.caught("DOC-PRELIM", origin="law", target="preliminary")["authority"])

    def test_an_issue_with_no_release_on_record(self):
        self.r["approvals"] = [a for a in self.r["approvals"] if a["type"] != "release"]
        f = self.caught("RELEASE", origin="record", target="issued")
        self.assertIn("No statute prescribes this record", f["authority"])
        self.use(self.example)
        self.item("DOC1")["sealed"]["of"] = "0" * 64
        self.assertIn("not tied to the document that was reviewed", self.caught("DOC-SEALED", origin="record", target="issued")["what"])

    def test_missouri_asks_for_direct_contact(self):
        self.r["project"]["state"] = "MO"
        self.r["engineer"]["licenseState"] = "MO"
        self.assertIn("13.010(4)(A)", self.caught("E-CONTACT", origin="law")["authority"])
        self.r["engagement"]["clientContact"] = "2026-10-30"
        self.passes()
        self.r["project"]["state"] = "FL"
        self.r["engineer"]["licenseState"] = "FL"
        self.r["engagement"].pop("clientContact")
        self.assertNotIn("E-CONTACT", self.codes(self.passes()), "one state's rule is not carried into another")

    def test_no_authority_to_change_the_design(self):
        self.r["engagement"]["authorityToChange"] = False
        self.assertIn("18.011(1)(c)2.", self.caught("E-AUTHORITY", origin="law", target="engineering")["authority"])


# ------------------------------------------------------------------ law, guidance and firm policy stay apart

class LawGuidanceAndPolicy(Job):
    KINDS = set(RULES["authorityTypes"])

    def test_every_rule_can_be_traced(self):
        self.assertEqual([j["id"] for j in RULES["jurisdictions"]][:2], ["FL", "TX"])
        ids = [x["id"] for x in RULES["rules"]]
        self.assertEqual(len(ids), len(set(ids)))
        places = {j["id"] for j in RULES["jurisdictions"]}
        for j in RULES["jurisdictions"]:
            datetime.date.fromisoformat(j["checked"])
            for key in ("name", "board", "edition", "summary"):
                self.assertTrue(j[key].strip(), (j["id"], key))
        for x in RULES["rules"]:
            with self.subTest(x["id"]):
                self.assertIn(x["jurisdiction"], places)
                self.assertIn(x["requirement"], RULES["requirements"])
                self.assertIn(x["authority"], self.KINDS)
                self.assertIn(x["enforcement"], ("block", "record", "review", "advisory", "info"))
                self.assertTrue(x["url"].startswith("https://"), x["url"])
                self.assertTrue(x["cite"].strip() and x["means"].strip())
                datetime.date.fromisoformat(x["verified"])
                for key in ("effective", "appliesWhen", "evidence", "exceptions", "gate", "limits"):
                    self.assertIn(key, x)

    def test_only_binding_authority_may_stop_the_gate(self):
        for x in RULES["rules"]:
            if x["enforcement"] in ("block", "record"):
                self.assertTrue(RULES["authorityTypes"][x["authority"]]["binding"], x["id"])
        self.assertFalse([x["id"] for x in RULES["rules"] if x["jurisdiction"] == "US" and x["enforcement"] != "advisory"], "national guidance is advice everywhere")

    def test_an_obligation_the_gate_can_only_see_through_the_record_is_marked_that_way(self):
        """Deciding or approving is the law's. The gate sees the record of it, so those rules read 'Stops as record', never 'Stops as law'."""
        decide = [x for x in RULES["rules"] if x["requirement"] == "decideFirst" and RULES["authorityTypes"][x["authority"]]["binding"]]
        self.assertEqual(sorted(x["id"] for x in decide), ["FL-DECIDE", "MO-DECIDE", "OR-DECIDE", "TX-DECIDE"])
        self.assertEqual({x["enforcement"] for x in decide}, {"record"})
        page = (SKILL / "references" / "rules.md").read_text(encoding="utf-8")
        for x in decide:
            row = next(line for line in page.splitlines() if line.startswith("| `%s` |" % x["id"]))
            self.assertTrue(row.rstrip().endswith("| Stops as record |"), row[-60:])

    def test_guidance_marked_as_law_is_turned_back_into_advice(self):
        copy_ = Path(self.temp.name) / "skill"
        shutil.copytree(SKILL, copy_)
        rules = json.loads((copy_ / "assets" / "rules.json").read_text(encoding="utf-8"))
        for x in rules["rules"]:
            if x["id"] in ("FL-AI-COLUMN", "US-NSPE-AI", "TX-SOFTWARE"):
                x["enforcement"] = "block"
        (copy_ / "assets" / "rules.json").write_text(json.dumps(rules), encoding="utf-8")
        self.save()
        code, out = run(self.path, "--json", script=copy_ / "scripts" / "gate.py")
        data = json.loads(out)
        self.assertTrue(data["ready"], out)
        note = next(f for f in data["findings"] if f["code"] == "RULES-DATA")
        self.assertEqual(note["level"], "ADVISORY")
        self.assertIn("FL-AI-COLUMN", note["what"])

    def test_a_firm_requirement_is_labelled_as_the_firms(self):
        self.r["engagement"].pop("signed")
        self.assertIn("AGREEMENT", self.codes(self.passes(), "ADVISORY"))
        policy = json.loads((SKILL / "assets" / "policy.json").read_text(encoding="utf-8"))
        policy["requirements"]["AGREEMENT"] = "block"
        (self.folder / "policy.json").write_text(json.dumps(policy), encoding="utf-8")
        f = self.caught("AGREEMENT", origin="firm", target="engineering")
        self.assertIn("Not a legal requirement", f["authority"])

    def test_the_ai_policy_is_a_firm_setting_and_names_no_model(self):
        policy = (SKILL / "assets" / "policy.json").read_text(encoding="utf-8")
        self.assertEqual(json.loads(policy)["ai"]["minimumReasoning"], "high")
        self.assertIsNone(re.search(r"gpt|claude|gemini|opus|sonnet|o\d\b", policy + GATE.read_text(encoding="utf-8").split("MACHINE = ")[0], re.I))
        self.item("T1")["reasoning"] = {"setting": "medium"}
        f = next(f for f in self.passes()["findings"] if f["code"] == "AI-MIN")
        self.assertEqual((f["level"], f["origin"]), ("ADVISORY", "firm"))
        self.assertIn("not proof that a result is right", f["why"])

    def test_rules_that_were_read_long_ago(self):
        self.r["engineer"]["licenseExpires"] = "2099-12-31"
        self.passes(today="2027-12-29")
        f = self.caught("J-STALE", "REVIEW", today="2027-12-30")
        self.assertIn("last read on 2026-12-29", f["what"])
        self.r["reviews"] = [{"code": "J-STALE", "item": "", "by": ENGINEER, "date": "2027-12-30", "rationale": "Read the current statute and rule text today. No change that affects this job."}]
        self.passes(today="2027-12-30")

    def test_the_page_is_built_from_the_data(self):
        code, out = run("--rules", "-", today=None)
        self.assertEqual(code, 0, out)
        self.assertEqual(out, (SKILL / "references" / "rules.md").read_text(encoding="utf-8"),
                         "run: python skills/responsible-charge/scripts/gate.py --rules skills/responsible-charge/references/rules.md")
        self.assertIn("(not law)", out)

    def test_links_inside_the_skill(self):
        for page in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", page.read_text(encoding="utf-8")):
                self.assertTrue((page.parent / link).exists(), "%s: %s" % (page.name, link))

    def test_the_protocol_the_gate_and_the_template_agree(self):
        template = json.loads((SKILL / "assets" / "record.template.json").read_text(encoding="utf-8"))
        self.assertEqual(template["schema"], module.SCHEMA)
        self.assertEqual(template["scope"]["topics"], list(module.TOPICS))
        protocol = " ".join((SKILL / "references" / "protocol.md").read_text(encoding="utf-8").split())
        for level in module.LEVELS:
            self.assertIn(level, protocol)
        for target in module.ORDER:
            self.assertIn("`%s`" % target, protocol)
        for kind in module.KINDS.values():
            self.assertIn(kind[0], protocol)
        self.assertIn(module.DONE["final"], protocol)


# ------------------------------------------------------------------ Texas: notice immediately on accepting the engagement

class TexasNoticeTiming(Job):
    example = "f-texas-prior-unsealed-work"

    def test_notice_on_the_day_of_acceptance(self):
        self.assertEqual(self.item("S1")["prior"]["notified"], self.r["engagement"]["accepted"])
        self.assertNotIn("PRIOR-TIMING", self.codes(self.passes()))

    def test_any_delay_is_put_to_the_engineer_and_no_number_of_days_is_invented(self):
        for sent, said in (("2026-11-03", "1 day after"), ("2026-11-04", "2 days after"), ("2026-11-20", "18 days after")):
            with self.subTest(sent=sent):
                self.use(self.example)
                self.item("S1")["prior"]["notified"] = sent
                f = self.caught("PRIOR-TIMING", "REVIEW", origin="law")
                self.assertIn(said, f["what"])
                self.assertIn("gives no period of days", f["why"])
                self.assertIn("137.33(i)", f["authority"])
                self.passes("engineering")              # the notice exists, so nothing stops the engineering
                self.r["reviews"] = [{"code": "PRIOR-TIMING", "item": "S1", "by": ENGINEER, "date": "2026-11-21",
                                      "rationale": "Accepted late on a Friday. The notice went out with the next business day's mail."}]
                self.passes()
        source = GATE.read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"late\s*>\s*\d|days\s*>\s*\d|grace", source), "no threshold of days in the gate")

    def test_no_acceptance_date_means_no_comparison(self):
        self.r["engagement"].pop("accepted")
        self.r["engagement"].pop("signed")
        data = self.passes()
        note = next(f for f in data["findings"] if f["code"] == "PRIOR-NOTICE")
        self.assertIn("the timing was not compared", note["what"])
        self.assertNotIn("PRIOR-TIMING", self.codes(data))

    def test_the_duty_shows_at_intake_and_holds_the_engineering(self):
        self.use(self.example, "before-notice.json")
        data = self.passes("intake")
        due = next(f for f in data["findings"] if f["code"] == "PRIOR-DUE")
        self.assertEqual(due["level"], "ADVISORY")
        self.assertIn("due immediately when the engagement is accepted", due["what"])
        f = self.caught("PRIOR-NOTICE", origin="law", target="engineering")
        self.assertIn("The engagement was accepted on 2026-11-02", f["what"])

    def test_florida_is_not_given_the_texas_rule(self):
        self.use("d-florida-successor")
        self.item("S1")["prior"]["notified"] = "2026-11-12"          # before sealing, which is what Florida asks
        self.r["engagement"]["accepted"] = "2026-11-02"
        self.assertNotIn("PRIOR-TIMING", self.codes(self.passes()))


# ------------------------------------------------------------------ an acceptance is tied to what the engineer saw

class ApprovalSnapshots(Job):
    def forget(self, ident="A1"):
        self.item(ident).pop("seen")
        self.item(ident).pop("snapshot")

    def after(self):
        return json.loads(self.path.read_text(encoding="utf-8"))["approvals"]

    HOW = "The engineer's reply confirming the record as it stands, kept with the job."

    def test_fingerprint_never_ties_an_earlier_acceptance_to_the_record_as_it_stands(self):
        self.forget()
        self.item("I2")["value"] = "A higher wind speed, entered after the acceptance."
        code, out = self.text("--fingerprint", today=None)
        self.assertIn("No snapshot for A1. --fingerprint never takes one", out)
        self.assertNotIn("seen", self.after()[0])
        code, out = self.text("--fingerprint", today=self.item("A1")["date"])      # pretending it is still that day does not work either
        self.assertNotIn("seen", self.after()[0])
        f = self.caught("APPROVAL-SEEN", origin="record")
        self.assertIn("dated 2026-11-10, has no snapshot", f["what"])
        self.assertIn("--confirm A1", f["fix"])
        self.assertNotIn("ACCEPT", self.codes(self.report()), "one finding, with the way to establish it, not a second one")

    def test_an_approval_from_this_morning_gets_no_snapshot_of_this_afternoons_record(self):
        """The same-day case. An approval dated today and a changed record: --fingerprint must not join the two."""
        self.forget()
        self.item("A1")["date"] = REAL
        self.item("I2")["value"] = "A higher wind speed, entered after the engineer's approval this morning."
        code, out = self.text("--fingerprint", today=None)
        self.assertIn("No snapshot for A1", out)
        a = self.after()[0]
        self.assertNotIn("seen", a)
        self.assertNotIn("snapshot", a)
        f = self.caught("APPROVAL-SEEN", origin="record", today=None)
        self.assertIn("--confirm A1", f["fix"])
        self.assertNotIn("Run --fingerprint", f["fix"])

    def test_a_confirmation_typed_into_the_record_takes_no_snapshot_either(self):
        self.forget()
        self.item("A1")["confirmed"] = {"date": REAL, "how": self.HOW}
        self.item("I2")["value"] = "Changed after the confirmation was typed in."
        self.text("--fingerprint", today=None)
        self.assertNotIn("seen", self.after()[0], "a confirmation and its snapshot are written together or not at all")
        self.caught("APPROVAL-SEEN", origin="record", today=None)

    def test_fingerprint_writes_file_fingerprints_and_nothing_else(self):
        source = inspect.getsource(module.Gate.fingerprint)
        self.assertNotIn('["seen"]', source)
        self.assertNotIn('["snapshot"]', source)
        self.assertNotIn("approvals", source.split('"""')[2], "the function does not look at approvals at all")
        writers = [name for name, fn in inspect.getmembers(module.Gate, inspect.isfunction) if re.search(r'\["snapshot"\]\s*=|"snapshot":\s*\{', inspect.getsource(fn))]
        self.assertEqual(sorted(writers), ["accept", "confirm"], "a snapshot is written only with the acceptance or the confirmation it belongs to")

    def test_confirm_records_the_confirmation_and_its_snapshot_in_one_step(self):
        self.forget()
        self.item("I2")["value"] = "A higher wind speed, entered after the acceptance."
        self.save()
        code, out = run(self.path, "--confirm", "A1", "--how", self.HOW, today=None)
        self.assertEqual(code, 0, out)
        self.assertIn("Confirmed A1 as the record stands on %s" % REAL, out)
        self.assertIn("It did not witness it", out)
        a = self.after()[0]
        self.assertEqual(a["snapshot"], {"taken": REAL, "basis": "confirmation"})
        self.assertEqual(a["confirmed"], {"date": REAL, "how": self.HOW})
        self.assertEqual(a["date"], "2026-11-10", "the acceptance keeps its own date")
        self.assertGreaterEqual(len(a["seen"]), 11, "one confirmation covers the whole group")
        self.r = json.loads(self.path.read_text(encoding="utf-8"))
        data = self.report(today=None)
        self.assertFalse({"APPROVAL-SEEN", "ACCEPT", "STALE"} & set(self.codes(data)))
        self.assertIn("APPROVAL-CONFIRMED", self.codes(data, "INFO"))
        self.assertEqual(data["items"]["D2"], "accepted")
        self.item("I2")["value"] = "Changed again, after the confirmation."
        self.caught("STALE", origin="record", today=None)

    def test_one_confirmation_covers_every_approval_that_is_waiting(self):
        a1 = self.item("A1")
        self.forget()
        a1["covers"] = ["I1", "I2", "I3", "I4", "I5", "I6"]
        self.r["approvals"].insert(1, {"id": "A1b", "type": "acceptance", "by": ENGINEER, "date": REAL, "how": "The engineer's note this morning.",
                                       "covers": ["D1", "D2", "D3", "D4", "D5"]})
        self.save()
        code, out = run(self.path, "--confirm", "all", "--how", self.HOW, today=None)
        self.assertEqual(code, 0, out)
        self.assertIn("Confirmed A1, A1b", out)
        self.r = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertFalse({"APPROVAL-SEEN", "ACCEPT"} & set(self.codes(self.report(today=None))))
        self.assertIn("Nothing is waiting", run(self.path, "--confirm", "all", "--how", self.HOW, today=None)[1])

    def test_confirm_refuses_what_it_cannot_stand_behind(self):
        self.forget()
        self.save()
        before = self.path.read_bytes()
        for args, said in ((("--confirm", "all"), "--how"),
                           (("--confirm", "all", "--how", self.HOW, "--today", "2026-11-10"), "actual date"),
                           (("--confirm", "A9", "--how", self.HOW), "No approval on file with this id: A9"),
                           (("--confirm", "A2", "--how", self.HOW), "A2 already has its snapshot"),
                           (("--accept", "all", "--confirm", "all", "--how", self.HOW), "one at a time")):
            with self.subTest(args=args):
                code, out = run(self.path, *args, today=None)
                self.assertNotEqual(code, 0, out)
                self.assertIn(said, out)
                self.assertEqual(self.path.read_bytes(), before, "a refused confirmation writes nothing")
        self.item("A1")["by"] = "AI assistant"
        self.save()
        code, out = run(self.path, "--confirm", "A1", "--how", self.HOW, today=None)
        self.assertIn("A1 cannot be confirmed: it is given in the name of a tool", out)
        self.assertNotIn("seen", self.after()[0])

    def test_a_fresh_acceptance_supersedes_an_approval_that_never_got_a_snapshot(self):
        self.forget()
        self.save()
        code, out = run(self.path, "--accept", "all", "--how", "The engineer's message accepting the basis and D1 to D5 as they stand, kept with the job.", today=None)
        self.assertEqual(code, 0, out)
        self.r = json.loads(self.path.read_text(encoding="utf-8"))
        data = self.report(today=None)
        self.assertFalse({"APPROVAL-SEEN", "ACCEPT"} & set(self.codes(data)), "the documented remedy clears the stop")
        self.assertIn("APPROVAL-SUPERSEDED", self.codes(data, "INFO"))

    def test_accept_records_a_group_and_its_snapshot_in_one_step(self):
        self.r["approvals"] = []
        self.save()
        code, out = run(self.path, "--accept", "all", "--how", "The engineer's message accepting the basis and D1 to D5, kept with the job.", today=None)
        self.assertEqual(code, 0, out)
        self.assertIn("Recorded A1: acceptance by %s on %s" % (ENGINEER, REAL), out)
        self.assertIn("It did not witness it", out)
        a = self.after()
        self.assertEqual(len(a), 1)
        self.assertEqual(a[0]["covers"], ["I1", "I2", "I3", "I4", "I5", "I6", "D1", "D2", "D3", "D4", "D5"])
        self.assertEqual(a[0]["snapshot"], {"taken": REAL, "basis": "acceptance"})
        code, out = run(self.path, "--accept", "DOC1", "--how", "The engineer's signed transmittal, kept with the job.", today=None)
        self.assertEqual(self.after()[1]["type"], "release")
        self.r = json.loads(self.path.read_text(encoding="utf-8"))
        data = self.report("issued", today=None)
        self.assertFalse({"ACCEPT", "RELEASE", "APPROVAL-SEEN"} & set(self.codes(data)))
        self.assertIn("Nothing is open", run(self.path, "--accept", "all", "--how", "Again.", today=None)[1])

    def test_accept_refuses_what_it_cannot_stand_behind(self):
        self.r["approvals"] = []
        self.r["decisions"].append({"id": "D6", "topic": "members", "component": "Undecided", "proposed": {"value": "Something.", "from": "S1"}, "selected": ""})
        self.save()
        before = self.path.read_bytes()
        for args, said in ((("--accept", "all"), "--how"),
                           (("--accept", "all", "--how", "A message.", "--today", "2026-11-10"), "actual date"),
                           (("--accept", "D9", "--how", "A message."), "Not in the record: D9"),
                           (("--accept", "D1", "DOC1", "--how", "A message."), "Record the two separately"),
                           (("--accept", "D6", "--how", "A message."), "no selection yet")):
            with self.subTest(args=args):
                code, out = run(self.path, *args, today=None)
                self.assertNotEqual(code, 0, out)
                self.assertIn(said, out)
                self.assertEqual(self.path.read_bytes(), before, "a refused acceptance writes nothing")
        self.r["engineer"]["name"] = "AI assistant"
        self.save()
        self.assertIn("nobody to record an acceptance for", run(self.path, "--accept", "D1", "--how", "A message.", today=None)[1])

    def test_a_snapshot_that_was_edited_afterwards(self):
        self.item("A1")["snapshot"]["taken"] = "2026-11-25"
        self.assertIn("not taken on the day of the acceptance", self.caught("APPROVAL-SEEN", origin="record")["what"])
        self.use(self.example)
        self.item("A1").pop("snapshot")
        self.assertIn("no date", self.caught("APPROVAL-SEEN", origin="record")["what"])
        self.use(self.example)
        self.item("A1")["snapshot"] = {"taken": "2026-11-25", "basis": "confirmation"}
        self.caught("APPROVAL-SEEN", origin="record")

    def test_the_way_out_is_the_same_whatever_the_date_on_the_approval(self):
        fixes = []
        for date in ("2026-11-10", TODAY):
            self.use(self.example)
            self.forget()
            self.item("A1")["date"] = date
            fixes.append(self.caught("APPROVAL-SEEN", origin="record")["fix"])
        self.assertEqual(fixes[0], fixes[1])
        self.assertNotIn("--fingerprint", fixes[0])


# ------------------------------------------------------------------ the law, and one firm's way of meeting it

class TheLawAndTheFirmsMethod(Job):
    EXPLICIT = {"E-LICENSE", "E-FIRM", "E-TYPE", "E-AUTHORITY", "E-CONTACT", "PRIOR-NOTICE", "PRIOR-TITLE", "PRIOR-OTHER",
                "DOC-PRELIM", "DOC-SOURCE", "DATA"}

    def oasis(self):
        shutil.copyfile(OASIS, self.folder / "policy.json")

    def test_only_explicit_obligations_can_stop_as_law(self):
        source = GATE.read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'self\.add\("BLOCK", "law"', source), [], "a stop as law always goes through the rules data")
        self.assertEqual(set(re.findall(r'self\.legal\(\s*"\w+", "([A-Z-]+)"', source)), self.EXPLICIT)

    def test_the_same_file_as_the_clients_is_the_law_and_the_remedy_is_the_firms_choice(self):
        shutil.copyfile(self.folder / "owner-plans.txt", self.folder / "issued-set.txt")
        self.item("DOC1")["sha256"] = self.item("S1")["sha256"]
        f = self.caught("DOC-SOURCE", origin="law")
        self.assertIn("What the law asks: the issued documents are prepared by you or under your responsible charge", f["fix"])
        self.assertIn("How that is done is the firm's choice", f["fix"])

    def test_an_edited_copy_is_a_question_under_the_law_in_every_state(self):
        self.item("DOC1")["derivedFrom"] = "S1"
        self.assertIn("471.033(1)(j)", self.caught("DOC-SOURCE", "REVIEW", origin="law")["authority"])
        self.r["project"]["state"] = "MO"
        self.r["engineer"]["licenseState"] = "MO"
        self.r["engagement"]["clientContact"] = "2026-10-30"
        f = self.caught("DOC-SOURCE", "REVIEW", origin="law")
        self.assertIn("13.010(4)(B)", f["authority"])
        self.assertIn("the text leaves little room", f["why"])
        self.assertNotIn("DOC-SOURCE", self.codes(self.report(), "BLOCK"))

    def test_producing_the_set_anew_is_oasis_policy_and_says_so(self):
        self.item("DOC1")["derivedFrom"] = "S1"
        self.oasis()
        f = self.caught("OWN-DOCUMENTS", origin="firm")
        self.assertIn("Not a legal requirement", f["authority"])
        self.assertIn("471.033(1)(j)", f["authority"], "the obligation behind the policy is named beside it")
        self.assertIn("It is not the only lawful way, and no statute requires it", f["why"])
        self.assertNotIn("DOC-SOURCE", self.codes(self.report()), "the firm's rule and the legal question are not both raised")
        self.r["reviews"] = [{"code": "OWN-DOCUMENTS", "item": "DOC1", "by": ENGINEER, "date": "2026-11-16", "rationale": "Checked every sheet line by line."}]
        self.assertIn("It does not clear it", self.caught("OWN-DOCUMENTS", origin="firm")["note"])

    def test_the_firms_policy_leaves_the_lawful_successor_procedure_alone(self):
        self.use("d-florida-successor")
        self.assertEqual(self.item("DOC1")["derivedFrom"], "S1")
        self.oasis()
        data = self.passes()
        self.assertNotIn("OWN-DOCUMENTS", self.codes(data))
        self.assertIn("PRIOR-FL", self.codes(data, "INFO"))

    def test_the_missouri_successor_cases_are_a_question(self):
        self.use("d-florida-successor")
        self.r["project"]["state"] = "MO"
        self.r["engineer"]["licenseState"] = "MO"
        self.r["engagement"]["clientContact"] = "2026-10-30"
        f = self.caught("PRIOR-MO", "REVIEW", origin="law")
        self.assertIn("13.010(4)(E)", f["authority"])
        self.item("S1")["prior"]["successorBasis"] = "The first engineer has retired and cannot be reached."
        self.assertNotIn("PRIOR-MO", self.codes(self.report()))

    def test_safety_checks_are_labelled_safety(self):
        self.item("D5")["calcs"] = []
        f = self.caught("DEC-SUPPORT", origin="safety")
        self.assertIn("No rule prescribes how it is recorded", f["authority"])

    def test_a_missing_acceptance_record_stops_as_record_and_names_the_law_behind_it(self):
        """The obligation to decide is the law's. What the gate can see is that the record of it is missing."""
        for state, cite in (("FL", "61G15-18.011(1)(a)1."), ("TX", "131.2(12)"), ("MO", "13.010(4)(B)")):
            with self.subTest(state=state):
                self.use(self.example)
                self.r["project"]["state"] = state
                self.r["approvals"] = []
                data = self.report()
                f = next(x for x in data["findings"] if x["code"] == "ACCEPT")
                self.assertEqual((f["level"], f["origin"]), ("BLOCK", "record"))
                self.assertIn("No rule prescribes its form", f["authority"])
                self.assertIn("The obligation behind it:", f["authority"])
                self.assertIn(cite, f["authority"])
                self.assertIn("The gate does not say the engineer has not decided", f["why"])
                self.assertIn("No professional acceptance is on record", f["what"])
        self.use(self.example)
        self.item("I2")["value"] = "A higher wind speed after the map was corrected."
        f = self.caught("STALE", origin="record")
        self.assertIn("The obligation behind it:", f["authority"])
        self.assertIn("no acceptance is on record for it as it stands", f["why"])

    def test_a_missing_acceptance_record_cites_no_law_where_none_is_on_file(self):
        self.r["project"]["state"] = "WY"
        self.r["approvals"] = []
        f = next(x for x in self.report()["findings"] if x["code"] == "ACCEPT")
        self.assertEqual((f["level"], f["origin"]), ("BLOCK", "record"))
        self.assertNotIn("Rule:", f["authority"])
        self.assertNotIn("Statute:", f["authority"])

    def test_every_example_reads_the_same_under_the_oasis_policy(self):
        for e in INDEX["examples"]:
            with self.subTest(e["record"]):
                code, out = run(EXAMPLES / e["record"], "--target", e["target"], "--json", "--policy", OASIS, today=INDEX["today"])
                data = json.loads(out)
                self.assertEqual(data["ready"], e["ready"], [(f["level"], f["code"]) for f in data["findings"] if f["level"] != "INFO"])


# ------------------------------------------------------------------ which policy is in force

class PolicyIntegrity(Job):
    """A policy that was asked for is the policy that runs, or nothing runs. The result always names the one in force."""

    def write(self, name, value):
        path = self.folder / name
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")
        return path

    def edited_copy(self):
        self.item("DOC1")["derivedFrom"] = "S1"
        self.save()

    def refused(self, said, *args, central=None):
        before = self.path.read_bytes()
        code, out, err = run(self.path, *args, central=central, split=True)
        self.assertEqual(code, 1, out + err)
        self.assertEqual(out, "", "no result is printed under a policy that was not the one asked for")
        self.assertIn(said, err)
        self.assertIn("Nothing was checked", err)
        self.assertNotIn("Traceback", err)
        self.assertEqual(self.path.read_bytes(), before)

    def test_a_named_policy_that_is_missing_stops_the_run(self):
        self.edited_copy()
        missing = self.folder / "firm-policy.json"
        for extra in ((), ("--json",), ("--fingerprint",), ("--manifest",), ("--affected", "I2"), ("--accept", "all", "--how", "A message.")):
            with self.subTest(extra=extra):
                self.refused("is not there", "--policy", missing, *extra)
        self.assertIn("does not fall back to the default policy", run(self.path, "--policy", missing)[1])

    def test_a_named_policy_that_cannot_be_read_or_used_stops_the_run(self):
        good = json.loads(OASIS.read_text(encoding="utf-8"))
        cases = (("{ not json", "cannot be read"),
                 ([1, 2], "it is not a JSON object"),
                 (dict(good, schema="responsible-charge-policy/1.0"), "its schema is"),
                 (dict(good, requirements="strict"), "\"requirements\" has to be an object"),
                 (dict(good, requirements={"OWN-DOCUMENT": "block"}), "which is not one of the firm's requirements"),
                 (dict(good, requirements={"OWN-DOCUMENTS": "blok"}), "requirements.OWN-DOCUMENTS is \"blok\""),
                 (dict(good, verification={"critical": "always"}), "verification.critical is \"always\""),
                 (dict(good, ai=dict(good["ai"], minimumReasoning="very high")), "ai.minimumReasoning is \"very high\""),
                 (dict(good, ai=dict(good["ai"], critical="best")), "ai.critical is \"best\""))
        for content, said in cases:
            with self.subTest(said=said):
                self.refused(said, "--policy", self.write("firm-policy.json", content))
                self.refused(said, central=self.write("firm-policy.json", content))

    def test_a_directory_is_not_a_policy_file(self):
        self.refused("is not there", "--policy", self.folder)

    def test_with_no_policy_asked_for_the_public_default_runs_and_is_named(self):
        self.edited_copy()
        data = self.report()
        self.assertEqual(data["policy"]["name"], "Default policy")
        self.assertEqual(data["policy"]["source"], "default")
        self.assertEqual(Path(data["policy"]["path"]).resolve(), (SKILL / "assets" / "policy.json").resolve())
        self.assertNotIn("OWN-DOCUMENTS", self.codes(data), "the firm's own-documents rule is off in the public default")
        self.assertIn("\nPolicy: Default policy (default)\n", self.text()[1])

    def test_the_named_policy_is_the_one_in_force_and_the_result_says_so(self):
        self.edited_copy()
        data = self.report("final", "--policy", OASIS)
        self.assertEqual((data["policy"]["name"], data["policy"]["source"]), ("Oasis Engineering firm policy (example)", "--policy"))
        self.assertIn("OWN-DOCUMENTS", self.codes(data))
        self.assertIn("Policy: Oasis Engineering firm policy (example) (--policy)", self.text("--policy", OASIS)[1])

    def test_one_central_setting_covers_every_job_without_copying_a_file(self):
        """Oasis's workflow: the firm's file lives in one place and RESPONSIBLE_CHARGE_POLICY points at it."""
        firm = Path(self.temp.name) / "oasis-policy.json"
        shutil.copyfile(OASIS, firm)
        for example in ("a-perfect-owner-design", "b-partly-correct-design"):
            with self.subTest(example=example):
                self.use(example)
                self.assertFalse((self.folder / "policy.json").exists())
                self.save()
                code, out = run(self.path, "--json", central=firm)
                data = json.loads(out)
                self.assertEqual((data["policy"]["name"], data["policy"]["source"]), ("Oasis Engineering firm policy (example)", module.POLICY_ENV))
                self.assertEqual(Path(data["policy"]["path"]), firm.resolve())
        self.use("a-perfect-owner-design")
        self.edited_copy()
        code, out = run(self.path, "--json", central=firm)
        hit = next(f for f in json.loads(out)["findings"] if f["code"] == "OWN-DOCUMENTS")
        self.assertEqual((hit["level"], hit["origin"]), ("BLOCK", "firm"))
        self.refused("is not there", central=Path(self.temp.name) / "moved-away.json")

    def test_the_order_is_flag_then_central_then_beside_the_record_then_default(self):
        mine = self.write("policy.json", {"schema": "responsible-charge-policy/2.0", "name": "Job policy"})
        firm = Path(self.temp.name) / "firm.json"
        firm.write_text(json.dumps({"name": "Firm policy"}), encoding="utf-8")
        other = Path(self.temp.name) / "other.json"
        other.write_text(json.dumps({"name": "Other policy"}), encoding="utf-8")
        self.save()
        for args, central, name, source in ((("--policy", other), firm, "Other policy", "--policy"), ((), firm, "Firm policy", module.POLICY_ENV),
                                            ((), None, "Job policy", "policy.json beside the record")):
            with self.subTest(name=name):
                using = json.loads(run(self.path, "--json", *args, central=central)[1])["policy"]
                self.assertEqual((using["name"], using["source"]), (name, source))
                self.assertEqual("setAside" in using, name != "Job policy", "a job file that was passed over is named, never silently dropped")
        self.assertIn("The policy.json beside the record was not used.", run(self.path, central=firm)[1])
        mine.unlink()
        self.assertEqual(json.loads(run(self.path, "--json")[1])["policy"]["source"], "default")

    def test_a_broken_policy_beside_the_record_is_not_skipped(self):
        self.write("policy.json", "{ not json")
        self.refused("cannot be read")
        self.write("policy.json", {"requirements": {"VERIFY": "sometimes"}})
        self.refused("requirements.VERIFY is \"sometimes\"")

    def test_a_policy_without_a_name_is_shown_by_its_file(self):
        self.save()
        using = json.loads(run(self.path, "--json", "--policy", self.write("firm-policy.json", {}))[1])["policy"]
        self.assertEqual(using["name"], "unnamed (firm-policy.json)")

    def test_both_shipped_policies_are_valid(self):
        for path in (SKILL / "assets" / "policy.json", OASIS):
            self.assertEqual(module.policy_fault(json.loads(path.read_text(encoding="utf-8"))), "", path.name)
            self.assertEqual(set(json.loads(path.read_text(encoding="utf-8"))["requirements"]), set(module.FIRM_CODES))

    def test_every_firm_requirement_in_the_gate_is_one_a_policy_can_name(self):
        source = GATE.read_text(encoding="utf-8")
        used = set(re.findall(r'self\.firm(?:_add)?\(\s*"([A-Z-]+)"', source))
        self.assertEqual(used, set(module.FIRM_CODES))


# ------------------------------------------------------------------ the AI quality policy: public defaults and the Oasis example

class AiQualityPolicy(Job):
    def oasis(self, change=None):
        policy = json.loads(OASIS.read_text(encoding="utf-8"))
        if change:
            change(policy)
        (self.folder / "policy.json").write_text(json.dumps(policy), encoding="utf-8")

    def test_the_public_defaults_stay_flexible(self):
        public = json.loads((SKILL / "assets" / "policy.json").read_text(encoding="utf-8"))
        self.assertEqual(public["requirements"]["AI-MIN"], "advisory")
        self.assertEqual(public["requirements"]["AI-CRITICAL"], "off")
        self.assertEqual(public["requirements"]["OWN-DOCUMENTS"], "off")
        self.assertEqual(self.item("T1")["reasoning"]["setting"], "high")
        self.assertEqual(self.item("D3")["risk"], "critical")
        self.assertFalse([c for c in self.codes(self.passes()) if c.startswith("AI-")])

    def test_the_oasis_example_sets_high_as_the_minimum_and_names_no_provider(self):
        text = OASIS.read_text(encoding="utf-8")
        policy = json.loads(text)
        self.assertEqual(policy["ai"]["minimumReasoning"], "high")
        self.assertEqual(policy["ai"]["critical"], "highest-practical")
        self.assertEqual((policy["requirements"]["AI-MIN"], policy["requirements"]["AI-CRITICAL"], policy["requirements"]["OWN-DOCUMENTS"]), ("review", "advisory", "block"))
        self.assertIsNone(re.search(r"gpt|claude|gemini|opus|sonnet|openai|anthropic|google|\bo\d\b", text, re.I))

    def test_below_the_minimum_is_a_question_for_the_engineer(self):
        self.oasis()
        self.item("T1")["reasoning"] = {"setting": "medium"}
        f = self.caught("AI-MIN", "REVIEW", origin="firm")
        self.assertIn("Not a legal requirement", f["authority"])
        self.assertIn("or an equivalent", f["what"])
        self.r["reviews"] = [{"code": "AI-MIN", "item": "T1", "by": ENGINEER, "date": "2026-11-10",
                              "rationale": "A table lookup. Every value was read back against the published table."}]
        self.passes()

    def test_an_equivalent_validated_workflow_meets_both_lines(self):
        self.oasis()
        self.item("T1")["reasoning"] = {"setting": "low", "equivalent": "A validated deterministic solver does the analysis. The model only fills in its inputs, and each is read back."}
        data = self.passes()
        self.assertFalse({"AI-MIN", "AI-CRITICAL"} & set(self.codes(data)))
        self.assertIn("AI-CONFIG", self.codes(data, "INFO"))

    def test_safety_critical_work_prefers_the_highest_practical_setting(self):
        self.oasis()
        note = next(f for f in self.passes()["findings"] if f["code"] == "AI-CRITICAL")
        self.assertEqual((note["level"], note["origin"]), ("ADVISORY", "firm"))
        self.assertIn("D3", note["what"])
        self.assertIn("no level is fixed here", note["why"])
        for reasoning in ({"setting": "max"}, {"setting": "high", "highestPractical": True}):
            with self.subTest(reasoning=reasoning):
                self.item("T1")["reasoning"] = reasoning
                self.assertNotIn("AI-CRITICAL", self.codes(self.passes()))
        self.item("T1")["reasoning"] = {"setting": "high"}
        self.item("D3")["risk"] = "standard"
        self.assertNotIn("AI-CRITICAL", self.codes(self.passes()), "only critical work asks for it")

    def test_a_level_added_later_takes_its_place_on_the_ladder(self):
        self.oasis(lambda p: p["ai"]["levels"].append("next"))
        self.item("T1")["reasoning"] = {"setting": "next"}
        self.assertFalse([c for c in self.codes(self.passes()) if c.startswith("AI-")])
        self.item("T1")["reasoning"] = {"setting": "max"}
        self.assertIn("AI-CRITICAL", self.codes(self.passes(), "ADVISORY"), "what was the top setting is no longer the highest practical one")

    def test_a_firm_may_fix_a_level_for_critical_work(self):
        self.oasis(lambda p: p["ai"].update(critical="xhigh"))
        self.item("T1")["reasoning"] = {"setting": "xhigh"}
        self.assertNotIn("AI-CRITICAL", self.codes(self.passes()))


# ------------------------------------------------------------------ fingerprints, files and odd input

class Mechanics(Job):
    def test_only_blank_fingerprints_are_filled_in(self):
        self.item("C1")["sha256"] = ""
        self.item("DOC1")["sha256"] = "0" * 64
        code, out = self.text("--fingerprint")
        after = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertIn("Fingerprinted: calc-C1.txt", out)
        self.assertEqual(len(after["calcs"][0]["sha256"]), 64)
        self.assertEqual(after["documents"][0]["sha256"], "0" * 64, "a wrong fingerprint is reported, never repaired")
        self.assertEqual(code, 2)
        self.assertIn("issued-set.txt changed after it was recorded", out)

    def test_the_record_is_left_alone_otherwise(self):
        self.save()
        before = self.path.read_bytes()
        for args in ((), ("--json",), ("--manifest",), ("--affected", "I2"), ("--target", "issued")):
            run(self.path, *args)
        self.assertEqual(self.path.read_bytes(), before)

    def test_an_acceptance_fingerprint_is_never_refreshed(self):
        self.item("I2")["value"] = "Changed."
        self.text("--fingerprint")
        self.assertEqual(json.loads(self.path.read_text(encoding="utf-8"))["approvals"][0]["seen"], self.item("A1")["seen"])

    def test_a_file_kept_elsewhere(self):
        s = self.item("S1")
        s["location"] = "Project storage, incoming folder"
        s.pop("path")
        self.passes()
        s["sha256"] = ""
        self.assertIn("SRC-FILE-REF", self.codes(self.passes(), "ADVISORY"))

    def test_the_manifest_lists_what_was_issued(self):
        self.save()
        code, out = run(self.path, "--manifest")
        m = json.loads(out)
        self.assertEqual(m["documents"][0]["sealed"]["date"], "2026-11-17")
        self.assertEqual(len(m["sources"]), 3)
        self.assertTrue(all(d["state"] == "accepted" for d in m["decisions"]))

    def test_open_items_on_a_blueprints_set(self):
        project = json.loads((ROOT / "skills/oasis-blueprints/assets/samples/deck/project.json").read_text(encoding="utf-8"))
        name = self.folder / "project.json"
        name.write_text(json.dumps(project), encoding="utf-8")
        self.item("DOC1")["projectFile"] = "project.json"
        self.assertIn("open items in project.json", self.caught("DOC-OPEN", origin="record")["what"])
        for o in project["openItems"]:
            o["answer"] = "See D3."
        for c in project["criteria"]:
            c["v"] = c["v"] or "See C1."
        name.write_text(json.dumps(project), encoding="utf-8")
        self.passes()
        self.item("DOC1")["projectFile"] = "gone.json"
        self.caught("DOC-PROJECT", origin="record")

    def test_odd_shapes_stop_without_failing(self):
        for name, value in (("inputs", None), ("decisions", "all fine"), ("engineer", []), ("sources", None), ("approvals", 3), ("calcs", {}),
                            ("documents", []), ("engagement", "design"), ("tools", [1, 2]), ("reviews", {}), ("scope", [])):
            with self.subTest(part=name):
                self.use(self.example)
                self.r[name] = value
                for target in module.ORDER:
                    code, out = self.text("--fingerprint", "--target", target)
                    self.assertIn(code, (0, 2), out)
                    self.assertNotIn("Traceback", out)

    def test_unreadable_record(self):
        self.path.write_text("not json", encoding="utf-8")
        self.assertEqual(run(self.path)[0], 1)
        self.path.write_text("[]", encoding="utf-8")
        self.assertEqual(run(self.path)[0], 1)

    def test_the_report_as_json(self):
        data = self.report()
        self.assertEqual(data["schema"], "responsible-charge-report/2.0")
        self.assertEqual(set(data["counts"]), {"block", "review", "advisory", "info"})
        for f in data["findings"]:
            self.assertEqual(set(f) - {"settled", "note"}, {"level", "origin", "code", "item", "what", "why", "authority", "scope", "fix", "at"})


# ------------------------------------------------------------------ records from version 0.1

V01 = {
    "schema": "responsible-charge/0.1",
    "project": {"number": "EX-001", "title": "Covered porch", "state": "FL", "jurisdiction": "Anytown"},
    "engineer": {"name": ENGINEER, "licenseState": "FL", "licenseNumber": "00000", "licenseExpires": "2027-02-28", "firmRegistration": "", "competence": "Residential framing."},
    "clientSet": {"preparedBy": "The owner", "aiTools": "An AI assistant", "received": "2026-10-28", "permissionToUse": True,
                  "files": [{"path": "owner-plans.txt", "sha256": ""}], "sealedByEngineer": False, "priorEngineer": {"name": "", "notified": "", "how": ""}},
    "engagement": {"scope": "design", "signed": "2026-11-02", "clientContact": "2026-10-30", "authorityToChange": True, "aiDisclosure": ""},
    "basis": [{"topic": t, "value": "Value for %s." % t, "source": "Our own source.", "by": ENGINEER, "date": "2026-11-05"} for t in ("code", "loads", "ground", "existing", "materials")],
    "decisions": [{"id": "D%d" % n, "topic": t, "decision": "Decision for %s." % t, "alternatives": "One other way.", "why": "It passes.", "calc": "C1",
                   "clientValue": "The same.", "result": "same", "by": ENGINEER, "date": "2026-11-10"}
                  for n, t in enumerate(("gravity", "lateral", "members", "connections", "foundation"), 1)],
    "calcs": [{"id": "C1", "covers": "Everything", "method": "By hand", "crossCheck": "Worked again another way.", "path": "calc-C1.txt", "sha256": ""}],
    "ai": [{"tool": "AI assistant", "usedFor": "Drafting", "verifiedHow": "Read back."}],
    "sheets": {"drawn": "2026-11-16", "projectFile": "", "files": [{"path": "issued-set.txt", "sha256": ""}]},
    "qc": {"by": "B. Checker, PE", "date": "2026-11-17", "soloReason": "", "explained": ["D2", "D4", "D5"], "findings": [{"finding": "A note was wrong.", "closed": "Corrected."}]},
}


class OldRecords(Job):
    def setUp(self):
        super().setUp()
        self.old = self.folder / "old.json"
        self.old.write_text(json.dumps(V01), encoding="utf-8")

    def test_an_old_record_is_recognized_and_not_checked_as_new(self):
        code, out = run(self.old)
        self.assertEqual(code, 2)
        self.assertIn("--migrate", out)

    def test_everything_is_kept_and_nothing_becomes_an_acceptance(self):
        before = self.old.read_bytes()
        new = self.folder / "new.json"
        code, out = run("--migrate", self.old, "--out", new, today=None)
        self.assertEqual(code, 0, out)
        self.assertIn("They are NOT acceptances in 2.0", out)
        self.assertEqual(self.old.read_bytes(), before, "the old record is not changed")
        r = json.loads(new.read_text(encoding="utf-8"))
        self.assertEqual(r["schema"], module.SCHEMA)
        self.assertEqual(r["approvals"], [])
        self.assertEqual([len(r[k]) for k in ("sources", "inputs", "calcs", "decisions", "documents", "findings")], [1, 5, 1, 5, 1, 1])
        self.assertEqual(r["decisions"][0]["legacy"]["by"], ENGINEER)
        self.assertEqual(r["legacy"]["qc"]["explained"], ["D2", "D4", "D5"])
        run(new, "--fingerprint")
        self.path, self.r = new, json.loads(new.read_text(encoding="utf-8"))
        self.caught("ACCEPT")
        missing = sorted({f["code"] for f in self.report()["findings"] if f["level"] in ("BLOCK", "REVIEW")})
        self.assertEqual(missing, ["ACCEPT", "SRC-KIND"], "only what is materially missing is asked for")
        self.assertNotEqual(run("--migrate", self.old, "--out", new, today=None)[0], 0, "an existing file is never replaced")

    def test_a_migrated_record_is_accepted_in_one_step(self):
        new = self.folder / "new.json"
        run("--migrate", self.old, "--out", new, today=None)
        self.path, self.r = new, json.loads(new.read_text(encoding="utf-8"))
        self.item("S1").update(kind="owner-ai-drawing")
        self.save()
        code, out = run(new, "--accept", "all", "--how", "The engineer went through the migrated record and accepted it, note kept with the job.", today=None)
        self.assertEqual(code, 0, out)
        self.r = json.loads(new.read_text(encoding="utf-8"))
        self.assertEqual(len(self.r["approvals"]), 1, "one acceptance for the whole group")
        self.assertEqual(len(self.r["approvals"][0]["covers"]), 10)
        data = self.report(today=None)
        self.assertNotIn("ACCEPT", self.codes(data))
        self.assertTrue(all(state == "accepted" for state in data["items"].values()), data["items"])


class WhatChangedFromVersion01(Job):
    """Each of these was a STOP in version 0.1. None rests on a rule we could cite, so none holds a job now."""

    def test_no_order_of_dates_is_enforced_between_drawing_and_deciding(self):
        self.item("A1")["date"] = self.item("A1")["snapshot"]["taken"] = "2026-11-30"     # accepted after the sheets were first drawn
        self.passes()

    def test_no_explanation_of_three_decisions_is_asked_for(self):
        self.assertNotIn("explained", json.dumps(self.r))
        self.passes()

    def test_a_decision_needs_no_alternative_on_record(self):
        for d in self.r["decisions"]:
            d.pop("alternatives", None)
        data = self.passes()
        self.assertIn("ALTERNATIVES", self.codes(data, "ADVISORY"))

    def test_a_routine_calculation_needs_no_second_calculation(self):
        self.assertNotIn("verification", self.item("C1"))
        self.passes()

    def test_the_client_need_not_be_met_before_the_basis_is_set_outside_missouri(self):
        self.assertNotIn("clientContact", self.r["engagement"])
        self.passes()

    def test_the_engineer_may_start_from_the_proposal(self):
        self.assertEqual(self.item("D1")["proposed"]["from"], "S1")
        self.assertIn("Checking each proposed size", self.item("T1")["usedFor"])
        self.passes()


if __name__ == "__main__":
    unittest.main()
