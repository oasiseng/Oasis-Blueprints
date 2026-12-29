"""The responsible-charge skill: its gate, its rules file and its pages. Needs no browser.

The gate has one job: never call a record ready when it is not. Each case below breaks the worked example in one way and
expects the gate to stop there and say why.
Run from the repository root: python -m unittest tests.test_responsible_charge -v
"""
import copy, datetime, json, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "responsible-charge"
GATE = SKILL / "scripts" / "gate.py"
TODAY = "2026-12-29"
RULES = json.loads((SKILL / "assets" / "rules.json").read_text(encoding="utf-8"))
EXAMPLE = json.loads((SKILL / "assets" / "example" / "record.json").read_text(encoding="utf-8"))


def gate(*args, today=TODAY):
    r = subprocess.run([sys.executable, str(GATE), *map(str, args), *(["--today", today] if today else [])],
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


class Job(unittest.TestCase):
    """A copy of the worked example in its own folder."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="responsible-charge-")
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        for f in (SKILL / "assets" / "example").glob("*.txt"):
            shutil.copy(f, self.folder)
        self.record = copy.deepcopy(EXAMPLE)
        self.path = self.folder / "record.json"

    def run_gate(self, *args, **kw):
        self.path.write_text(json.dumps(self.record), encoding="utf-8")
        return gate(self.path, *args, **kw)

    def stops(self, expected, step, **kw):
        code, out = self.run_gate(**kw)
        self.assertEqual(code, 2, out)
        self.assertIn(expected, out)
        self.assertRegex(out, r"(?m)^%d\. .*: \d+ open$" % step)
        self.assertNotIn("Ready for the engineer", out)
        return out


class GateReady(Job):
    def test_the_example_is_ready_and_the_gate_claims_no_more(self):
        code, out = self.run_gate()
        self.assertEqual(code, 0, out)
        self.assertIn("Ready for the engineer", out)
        self.assertIn("cannot tell whether the record is true or the design is adequate", out)
        for word in ("approved", "certified", "compliant", "is sealed"):
            self.assertNotIn(word, out.lower())

    def test_a_plan_that_comes_out_all_the_same_can_pass(self):
        for d in self.record["decisions"]:
            d["result"], d["clientValue"] = "same", "The same."
        code, out = self.run_gate()
        self.assertEqual(code, 0, out)
        self.assertIn("Every decision matches the client's set. That is allowed.", out)

    def test_a_topic_can_be_marked_as_not_applying(self):
        self.record["decisions"][4] = {"id": "D5", "topic": "foundation", "notApplicable": "No new footing. The load goes to the existing wall, see D1.",
                                       "by": EXAMPLE["engineer"]["name"], "date": "2026-11-10"}
        self.record["qc"]["explained"] = ["D1", "D2", "D4"]
        code, out = self.run_gate()
        self.assertEqual(code, 0, out)

    def test_reasons_may_mention_what_the_client_wants(self):
        for why in ("The owner wants no post in the opening, and this beam makes the span (C2).",
                    "Per the owner's request for an open plan, no interior wall is used (C1).",
                    "The strap matches the rafter width and passes for uplift (C2).",
                    "The lighter strap on the owner's sheet falls short of our uplift (C1)."):
            with self.subTest(why=why):
                self.record["decisions"][2]["why"] = why
                code, out = self.run_gate()
                self.assertEqual(code, 0, out)


class GateStops(Job):
    def test_blank_record_stops_without_failing(self):
        new = self.folder / "new.json"
        self.assertEqual(gate("--new", new)[0], 0)
        code, out = gate(new)
        self.assertEqual(code, 2, out)
        self.assertNotIn("Traceback", out)
        self.assertIn("2. Draw the sheets: waiting on step 1", out)
        self.assertNotEqual(gate("--new", new)[0], 0, "an existing record is never replaced")

    def test_odd_shapes_stop_without_failing(self):
        for name, value in (("basis", None), ("decisions", "all fine"), ("engineer", []), ("clientSet", None), ("qc", 3), ("calcs", {}), ("sheets", [])):
            with self.subTest(part=name):
                self.record = copy.deepcopy(EXAMPLE)
                self.record[name] = value
                code, out = self.run_gate("--fingerprint")
                self.assertEqual(code, 2, out)
                self.assertNotIn("Traceback", out)

    def test_step_1_the_job(self):
        cases = [
            ("review only", lambda r: r["engagement"].update(scope="review and stamp"), "Take the job as its designer"),
            ("license in another state", lambda r: r["project"].update(state="OR"), "The license is for FL and the project is in OR"),
            ("expired license", lambda r: r["engineer"].update(licenseExpires="2026-02-28"), "The license expired on 2026-02-28"),
            ("Texas firm without a number", lambda r: (r["project"].update(state="TX"), r["engineer"].update(licenseState="TX")), "fill in firmRegistration"),
            ("no authority to change", lambda r: r["engagement"].update(authorityToChange=False), "leave every engineering decision to the engineer"),
            ("no direct contact", lambda r: r["engagement"].update(clientContact=""), "First direct contact with the client"),
            ("no permission to use the plans", lambda r: r["clientSet"].update(permissionToUse=None), "permissionToUse"),
            ("seal not checked", lambda r: r["clientSet"].update(sealedByEngineer=None), "say whether another engineer sealed"),
            ("sealed by another, not notified", lambda r: r["clientSet"].update(sealedByEngineer=True), "Prior engineer: fill in name, how"),
            ("no rules for the state", lambda r: (r["project"].update(state="GA"), r["engineer"].update(licenseState="GA")), "There are no rules on file for GA"),
            ("national guidance is not a state", lambda r: (r["project"].update(state="US"), r["engineer"].update(licenseState="US")), "There are no rules on file for US"),
        ]
        for name, change, expected in cases:
            with self.subTest(name):
                self.record = copy.deepcopy(EXAMPLE)
                change(self.record)
                self.stops(expected, 1)

    def test_step_2_the_engineering(self):
        def decision(n, **kw):
            return lambda r: r["decisions"][n].update(kw)
        def basis(n, **kw):
            return lambda r: r["basis"][n].update(kw)
        cases = [
            ("loads taken from the client", basis(1, source="The owner's structural calculations, sheet S1"), "the source is the client's own set"),
            ("submitted set as source", basis(1, source="Read from the submitted plans"), "the source is the client's own set"),
            ("a basis topic missing", lambda r: r["basis"].pop(2), "nothing is recorded for ground"),
            ("a decision topic missing", lambda r: r["decisions"].pop(1), "nothing is recorded for lateral and uplift system"),
            ("decided by the machine", decision(2, by="AI assistant"), "decided by AI assistant. It has to be the engineer in charge"),
            ("nobody has decided", decision(2, by=""), "fill in by"),
            ("decided before the basis", decision(0, date="2026-11-04"), "before the basis was settled on 2026-11-05"),
            ("the basis changed later", basis(2, date="2026-11-12"), "Look at it again"),
            ("reason leans on the client", decision(2, why="It matches the client's beam and looks fine."), "the reason leans on the client's set"),
            ("reason leans on the client, per", decision(2, why="Sized per the owner's plans."), "the reason leans on the client's set"),
            ("no alternatives", decision(3, alternatives="None."), "say what else you considered"),
            ("no comparison", decision(3, result=""), "set result to one of"),
            ("client value missing", decision(3, clientValue=""), "say what the client's set shows"),
            ("no calculation", decision(3, calc=""), "point to a calculation"),
            ("calculation that is not there", decision(3, calc="C9"), "point to a calculation"),
            ("calculation without a second check", lambda r: r["calcs"][0].update(crossCheck=""), "fill in crossCheck"),
            ("work before the first contact", lambda r: r["engagement"].update(clientContact="2026-11-04"), "before the first contact with the client"),
            ("two decisions with one id", decision(1, id="D1"), "this id is used twice"),
        ]
        for name, change, expected in cases:
            with self.subTest(name):
                self.record = copy.deepcopy(EXAMPLE)
                change(self.record)
                self.stops(expected, 2)

    def test_step_3_the_set(self):
        cases = [
            ("decided after the sheets", lambda r: r["sheets"].update(drawn="2026-11-09"), "after the sheets were drawn"),
            ("checked before the sheets", lambda r: r["qc"].update(date="2026-11-12"), "before the sheets were drawn"),
            ("nobody checked", lambda r: r["qc"].update(by=""), "QC: fill in by"),
            ("the engineer checked their own work", lambda r: r["qc"].update(by=r["engineer"]["name"]), "the engineer checked their own work"),
            ("nothing explained", lambda r: r["qc"].update(explained=["D2", "D9"]), "explain three decisions"),
            ("an open finding", lambda r: r["qc"]["findings"].append({"finding": "Footing note is cut off", "closed": ""}), "still open: Footing note is cut off"),
            ("AI output nobody verified", lambda r: r["ai"][1].update(verifiedHow=""), "AI use 2: fill in verifiedHow"),
            ("no sheets", lambda r: r["sheets"].update(files=[]), "Sheets: name the files"),
        ]
        for name, change, expected in cases:
            with self.subTest(name):
                self.record = copy.deepcopy(EXAMPLE)
                change(self.record)
                self.stops(expected, 3)

    def test_a_file_that_changed_after_the_check(self):
        for name, step in (("client-set.txt", 1), ("calc-C2.txt", 2), ("issued-set.txt", 3)):
            with self.subTest(name):
                keep = (self.folder / name).read_bytes()
                (self.folder / name).write_text("A new print", encoding="utf-8")
                self.stops("%s changed after it was recorded" % name, step)
                (self.folder / name).write_bytes(keep)
        (self.folder / "issued-set.txt").unlink()
        self.stops("issued-set.txt is not there", 3)

    def test_rules_that_are_too_old(self):
        self.record["engineer"]["licenseExpires"] = "2099-12-31"
        self.assertEqual(self.run_gate(today="2027-12-29")[0], 0)
        self.stops("rules were last read on 2026-12-29. Read them again", 1, today="2027-12-30")

    def test_open_items_on_a_blueprints_set(self):
        project = json.loads((ROOT / "skills/oasis-blueprints/assets/samples/deck/project.json").read_text(encoding="utf-8"))
        name = self.folder / "project.json"
        name.write_text(json.dumps(project), encoding="utf-8")
        self.record["sheets"]["projectFile"] = "project.json"
        self.stops("open items in project.json", 3)
        for o in project["openItems"]:
            o["answer"] = "See D3."
        name.write_text(json.dumps(project), encoding="utf-8")
        self.stops("Soil bearing pressure", 3)                       # a blank criterion is an open item too
        for c in project["criteria"]:
            c["v"] = c["v"] or "See C1."
        name.write_text(json.dumps(project), encoding="utf-8")
        self.assertEqual(self.run_gate()[0], 0)
        self.record["sheets"]["projectFile"] = "gone.json"
        self.stops("the project file gone.json cannot be read", 3)

    def test_unreadable_record(self):
        self.path.write_text("not json", encoding="utf-8")
        self.assertEqual(gate(self.path)[0], 1)
        self.path.write_text("[]", encoding="utf-8")
        self.assertEqual(gate(self.path)[0], 1)


class Fingerprints(Job):
    def test_only_blank_ones_are_filled_in(self):
        self.record["calcs"][0]["sha256"] = ""
        self.record["sheets"]["files"][0]["sha256"] = "0" * 64
        code, out = self.run_gate("--fingerprint")
        after = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertIn("Fingerprinted: calc-C1.txt", out)
        self.assertEqual(after["calcs"][0]["sha256"], EXAMPLE["calcs"][0]["sha256"])
        self.assertEqual(after["sheets"]["files"][0]["sha256"], "0" * 64, "a wrong fingerprint is reported, never repaired")
        self.assertEqual(code, 2)
        self.assertIn("issued-set.txt changed after it was recorded", out)

    def test_the_record_is_left_alone_otherwise(self):
        self.run_gate()
        before = self.path.read_bytes()
        gate(self.path)
        self.assertEqual(self.path.read_bytes(), before)

    def test_one_stage_at_a_time(self):
        self.record["qc"] = {}
        self.assertEqual(self.run_gate("--stage", "draw")[0], 0)
        self.assertEqual(self.run_gate("--stage", "seal")[0], 2)


class Rules(unittest.TestCase):
    KINDS = {"statute", "rule", "board guidance", "position statement", "model rule", "ethics opinion"}

    def test_every_line_can_be_traced(self):
        self.assertEqual([p["id"] for p in RULES["packs"]][:2], ["FL", "TX"])
        for p in RULES["packs"]:
            datetime.date.fromisoformat(p["checked"])
            for key in ("name", "board", "edition", "summary"):
                self.assertTrue(p[key].strip(), (p["id"], key))
            for key in list(p["rules"]) + list(p.get("notFound", {})):
                self.assertIn(key, RULES["requirements"], p["id"])
            for key, lines in p["rules"].items():
                self.assertTrue(lines, (p["id"], key))
                for line in lines:
                    self.assertIn(line["kind"], self.KINDS)
                    self.assertTrue(line["url"].startswith("https://"), line["url"])
                    self.assertTrue(line["cite"].strip() and line["says"].strip())

    def test_the_page_is_built_from_the_data(self):
        code, out = gate("--rules", "-", today=None)
        self.assertEqual(code, 0, out)
        self.assertEqual(out, (SKILL / "references" / "rules.md").read_text(encoding="utf-8"),
                         "run: python skills/responsible-charge/scripts/gate.py --rules skills/responsible-charge/references/rules.md")

    def test_links_inside_the_skill(self):
        for page in [SKILL / "SKILL.md", *(SKILL / "references").glob("*.md")]:
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", page.read_text(encoding="utf-8")):
                self.assertTrue((page.parent / link).is_file(), "%s: %s" % (page.name, link))

    def test_the_protocol_and_the_gate_ask_for_the_same_things(self):
        sys.path.insert(0, str(GATE.parent))
        try:
            import gate as module
        finally:
            sys.path.pop(0)
        self.assertEqual(len(module.BASIS) + len(module.DECISIONS), 10)
        template = json.loads((SKILL / "assets" / "record.template.json").read_text(encoding="utf-8"))
        self.assertEqual([b["topic"] for b in template["basis"]], list(module.BASIS))
        self.assertEqual([d["topic"] for d in template["decisions"]], list(module.DECISIONS))
        protocol = (SKILL / "references" / "protocol.md").read_text(encoding="utf-8")
        for n in range(1, 11):
            self.assertRegex(protocol, r"\| %d\. " % n)


if __name__ == "__main__":
    unittest.main()
