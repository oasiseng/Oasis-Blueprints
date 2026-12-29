#!/usr/bin/env python3
# Oasis-Blueprints · https://github.com/oasiseng/Oasis-Blueprints · MIT License, Copyright (c) 2026 Oasis Engineering, LLC
"""gate.py - where does this job stand, and what is in the way of the engineer's next step?

    python gate.py --new record.json                  # start a record (add --type review for a review engagement)
    python gate.py record.json                        # check for the final issuance decision
    python gate.py record.json --target engineering   # intake, engineering, preliminary, final or issued
    python gate.py record.json --fingerprint          # fill in blank file fingerprints, then check
    python gate.py record.json --accept all --how "..."   # record an acceptance the engineer gave, with its snapshot
    python gate.py record.json --confirm all --how "..."  # an approval already on file: record the engineer's confirmation of the record as it stands
    python gate.py record.json --policy firm.json     # check under a named policy file (or set RESPONSIBLE_CHARGE_POLICY once)
    python gate.py record.json --json                 # the same result as JSON
    python gate.py record.json --affected I2          # what a change to I2 would reopen
    python gate.py record.json --notice S2            # draft the notice to an earlier engineer (never sent)
    python gate.py record.json --manifest             # the archive manifest for the job, as JSON
    python gate.py --migrate old.json --out new.json  # carry a version 0.1 record into 2.0
    python gate.py --rules rules.md                   # write the rules page (references/rules.md is this output)

Every finding has a level and says where it comes from.
  BLOCK     a requirement that applies and is not met. Origin: law, safety, contract, firm or record.
  REVIEW    a question for the engineer. A short written answer in "reviews" settles it. Open ones hold the release.
  ADVISORY  a recommendation. Never holds anything.
  INFO      what was found, kept, matched or done.

Exit code 0: nothing in the way at this target. 2: something is. 1: the record or a policy file that was asked for cannot be used.
Standard library only, no network. It writes a file only with --new, --migrate or --rules, and changes a record only with
--fingerprint, --accept or --confirm.

An acceptance is tied to a snapshot of what it covered. The snapshot is taken in the same step that records the acceptance
(--accept) or the engineer's confirmation of the record as it stands (--confirm), and at no other time. --fingerprint fills
in file fingerprints only. It never takes a snapshot, whatever the date on the approval.

The policy file holds the firm's own choices. It is looked for in this order: --policy FILE, the file named by the
environment variable RESPONSIBLE_CHARGE_POLICY, policy.json beside the record, the default shipped with the skill. A file
that was asked for and cannot be used stops the run. The gate never falls back to the default without saying so.

The gate helps the engineer run the job. It is not a board, a legal opinion, a certification, a seal or a promise that a
design is safe. It reads the record. It cannot tell whether the record is true.
"""
import argparse, datetime, hashlib, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
SCHEMA = "responsible-charge/2.0"
TARGETS = {"intake": "Intake", "engineering": "Engineering", "preliminary": "Preliminary release",
           "final": "Final issuance decision", "issued": "Issued and archived"}
ORDER = list(TARGETS)
LEVELS = ("BLOCK", "REVIEW", "ADVISORY", "INFO")
DONE = {"intake": "Intake checks completed. The documents are organized and work can start.",
        "engineering": "Engineering checks completed. Nothing here stops the engineering work.",
        "preliminary": "Preliminary release checks completed. Whether to release the draft is the engineer's decision.",
        "final": "Required workflow checks completed. Ready for responsible professional review and issuance decision.",
        "issued": "Issuance record checks completed. The file shows what was released and what stands behind it."}
LIMIT = "The gate read the record. It cannot tell whether the record is true or the design is adequate."
STALE_DAYS = 365
POLICY_ENV = "RESPONSIBLE_CHARGE_POLICY"
FIRM_CODES = ("VERIFY", "OWN-DOCUMENTS", "AI-MIN", "AI-CRITICAL", "AGREEMENT", "AI-DISCLOSURE", "INDEPENDENT-REVIEW")
FIRM_LEVELS = ("block", "review", "advisory", "off")

# What a source document can be, the use it normally has, and the group that decides its workflow.
KINDS = {
    "owner-sketch": ("Owner sketch", "intent", "owner"),
    "owner-concept": ("Owner-generated concept", "intent", "owner"),
    "owner-ai-drawing": ("Owner-generated AI drawing", "candidate", "owner"),
    "owner-ai-calculation": ("Owner-generated AI calculation", "candidate", "owner"),
    "contractor-drawing": ("Contractor-prepared drawing", "candidate", "third"),
    "drafting-service": ("Third-party drafting service", "candidate", "third"),
    "stock-plan": ("Purchased stock plan", "candidate", "licensed"),
    "licensed-template": ("Licensed design template", "candidate", "licensed"),
    "manufacturer-drawing": ("Manufacturer drawing", "reliance", "support"),
    "product-approval": ("Product approval", "reliance", "support"),
    "manufacturer-data": ("Manufacturer engineering data", "reliance", "support"),
    "unsealed-engineering": ("Unsealed work by another engineer", "candidate", "prior"),
    "sealed-engineering": ("Sealed work by another engineer", "adoption", "prior"),
    "architectural": ("Architectural work", "reliance", "support"),
    "geotechnical": ("Geotechnical report", "reliance", "support"),
    "survey": ("Survey", "reliance", "support"),
    "permitted-documents": ("Existing permitted documents", "existing", "record"),
    "construction-record": ("Existing construction record", "existing", "record"),
    "unknown": ("Unknown or mixed origin", "", "unknown"),
}
USES = {"intent": "design intent", "facts": "facts to verify", "candidate": "a proposed solution to evaluate",
        "reliance": "a supporting document relied on", "adoption": "engineering work being adopted",
        "existing": "existing construction being evaluated"}
TOPICS = {"gravity": "gravity load path", "lateral": "lateral and uplift system", "members": "members",
          "connections": "connections", "foundation": "foundation"}
ENGAGEMENTS = {"design": "design", "review": "review and report", "consulting": "consulting, nothing sealed"}
RISKS = ("routine", "standard", "critical")
VERIFY = {"hand": "independent hand calculation", "software": "engineering software comparison",
          "alternate-method": "alternate analytical method", "benchmark": "benchmark against a known solution",
          "validated-template": "validated calculation template", "independent-ai": "independent AI-assisted calculation",
          "engineer-review": "targeted review by the engineer", "independent-review": "independent professional review"}
# A name that describes software, not a person. Kept narrow on purpose: people share names with products, so a
# product name counts only when the record lists it as a tool.
MACHINE = re.compile(r"\b(?:a\.?i\.? (?:assistant|agent|model|tool|system|reviewer)|assistant|chatbot|chatgpt|gpt|llm|language model)\b", re.I)
# Screening only. A match never stops anything.
GUESSED = re.compile(r"\b(?:assum\w*|presum\w*|impli\w*|would (?:probably |likely )?(?:approve|accept|agree)|no objection|by default)\b", re.I)
THEIR_SET = re.compile(r"\b(?:client|owner|homeowner|contractor|builder)(?:'s|s')?\b[^.;,]{0,40}\b(?:set|plans?|drawings?|sheets?|calcs?|calculations?)\b", re.I)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def text(value):
    return str(value if value is not None else "").strip()


def day(value):
    """-> a date, or None when blank or not written as YYYY-MM-DD."""
    try:
        return datetime.date.fromisoformat(text(value))
    except ValueError:
        return None


def many(value):
    """A field that may hold one id or a list of them -> a list of non-blank strings."""
    if isinstance(value, (list, tuple)):
        return [text(v) for v in value if text(v)]
    return [text(value)] if text(value) else []


def names(ids):
    return ", ".join(ids)


class Gate:
    def __init__(self, record, folder, rules, policy=None, today=None):
        self.r, self.folder, self.today = record, folder, today or datetime.date.today()
        self.rules, self.policy = rules, policy if isinstance(policy, dict) else {}
        self.types = rules.get("authorityTypes", {})
        self.places = {j["id"]: j for j in rules.get("jurisdictions", [])}
        self.state = text(self.part("project").get("state")).upper()
        self.place = self.places.get(self.state) if self.state != "US" else None
        self.out, self.seen_keys, self.target = [], set(), "final"
        self.engineer = self.engineer_facts()
        self.settled = {}
        for x in self.rows("reviews"):
            if text(x.get("code")):
                self.settled[(text(x["code"]), text(x.get("item")))] = x
        self.index()

    # -- reading the record
    def part(self, name, inside=None):
        value = (inside if inside is not None else self.r).get(name)
        return value if isinstance(value, dict) else {}

    def rows(self, name, inside=None):
        value = (inside if inside is not None else self.r).get(name)
        return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []

    def setting(self, *path, default=None):
        value = self.policy
        for key in path:
            value = value.get(key) if isinstance(value, dict) else None
        return default if value is None else value

    def engineer_facts(self):
        """The engineer as the record gives them, with blanks filled from the firm's policy file, so nothing is typed twice."""
        e = dict(self.part("engineer"))
        firm = self.setting("firm", default={})
        for known in self.setting("engineers", default=[]) or []:
            if isinstance(known, dict) and text(known.get("name")).casefold() == text(e.get("name")).casefold() and text(e.get("name")):
                lic = (known.get("licenses") or {}).get(self.state) or {}
                e.setdefault("licenseState", self.state if lic else "")
                for mine, theirs in (("licenseNumber", "number"), ("licenseExpires", "expires")):
                    if not text(e.get(mine)):
                        e[mine] = lic.get(theirs, "")
                if not text(e.get("licenseState")) and lic:
                    e["licenseState"] = self.state
                if not text(e.get("competence")):
                    e["competence"] = known.get("competence", "")
        if not text(e.get("firmRegistration")) and isinstance(firm, dict):
            e["firmRegistration"] = (firm.get("registrations") or {}).get(self.state, "")
        return e

    def index(self):
        """Every item with an id, by id. A repeated id is reported once."""
        self.items, self.repeated = {}, []
        for kind, name in (("source", "sources"), ("input", "inputs"), ("calc", "calcs"), ("decision", "decisions"),
                           ("document", "documents"), ("tool", "tools")):
            for x in self.rows(name):
                ident = text(x.get("id"))
                if not ident:
                    continue
                if ident in self.items:
                    self.repeated.append(ident)
                self.items[ident] = (kind, x)

    def of(self, kind, live=True):
        return [(i, x) for i, (k, x) in self.items.items() if k == kind and not (live and text(x.get("status")).lower() == "superseded")]

    # -- rules
    def binding(self, rule):
        return bool(self.types.get(rule.get("authority"), {}).get("binding"))

    def lookup(self, req):
        """-> (the strongest binding rule for this state, the first guidance for this state or nationally)."""
        here = [x for x in self.rules.get("rules", []) if x.get("requirement") == req and x.get("jurisdiction") == self.state]
        law = next((x for x in here if self.binding(x)), None)
        guide = next((x for x in here if not self.binding(x)), None) or next(
            (x for x in self.rules.get("rules", []) if x.get("requirement") == req and x.get("jurisdiction") == "US"), None)
        return law, guide

    def cite(self, req):
        """The source for a requirement in this state, as text, or '' when none is on file."""
        law, guide = self.lookup(req)
        return self.source_of(law) if law else ("Not law here. " + self.source_of(guide)) if guide else ""

    def related(self, lead, req):
        """An authority line for a check that is the protocol's or the firm's own: what it is, then the law it serves."""
        cite = self.cite(req)
        return lead + ((" The obligation behind it: " + cite) if cite else "")

    def source_of(self, rule):
        label = self.types.get(rule.get("authority"), {}).get("label", rule.get("authority", ""))
        return "%s: %s %s" % (label, rule.get("cite", ""), rule.get("url", ""))

    # -- findings
    def add(self, level, origin, code, what, why="", fix="", at="final", scope=(), item="", authority=""):
        key = (code, item)
        if key in self.seen_keys:
            return
        self.seen_keys.add(key)
        settled = self.settled.get(key)
        f = {"level": level, "origin": origin, "code": code, "item": item, "what": what, "why": why, "authority": authority,
             "scope": list(scope), "fix": fix, "at": at}
        if settled is not None:
            if level == "REVIEW":
                bad = self.resolution(settled)
                if bad:
                    f["fix"] = "The answer on file does not settle it: %s %s" % (bad, fix)
                else:
                    f.update(level="INFO", what="%s Settled by %s on %s: %s" % (what, text(settled.get("by")), text(settled.get("date")), text(settled.get("rationale"))),
                             fix="", settled=True)
            elif level == "BLOCK":
                f["note"] = "A written answer is on file for this item. It does not clear it: this is a requirement, not a judgment call."
        self.out.append(f)

    def resolution(self, x):
        """Why a written answer to a REVIEW item does not count, or '' when it does."""
        if text(x.get("by")).casefold() != text(self.engineer.get("name")).casefold() or not text(x.get("by")):
            return "it has to come from the engineer in charge."
        if self.machine(x.get("by")):
            return "it names a tool, not the engineer."
        if not day(x.get("date")):
            return "give its date as YYYY-MM-DD."
        if len(text(x.get("rationale"))) < 12:
            return "give the reason in a sentence."
        return ""

    def legal(self, req, code, what, why, fix, at="final", scope=(), item="", fallback=None):
        """A finding whose force depends on what the law of this state says. Guidance never becomes a requirement."""
        law, guide = self.lookup(req)
        if law:
            level = {"block": "BLOCK", "review": "REVIEW", "advisory": "ADVISORY", "info": "INFO"}.get(law.get("enforcement"), "REVIEW")
            return self.add(level, "law", code, what, why, fix, at, scope, item, self.source_of(law))
        if fallback:
            note = ("No rule on file for %s. " % (self.state or "this state")) + (("Guidance: " + self.source_of(guide)) if guide else "This is the protocol's own check.")
            return self.add(fallback[0], fallback[1], code, what, why, fix, at, scope, item, note)
        if guide:
            return self.add("ADVISORY", "guidance", code, what, why, fix, at, scope, item,
                            "Not law in %s. %s" % ((self.place or {}).get("name", self.state or "this state"), self.source_of(guide)))
        self.add("INFO", "law", code, what + " No rule is on file for %s, so this was not checked as law." % (self.state or "this state"),
                 at=at, scope=scope, item=item)

    def firm(self, code, default):
        """The level the firm's policy file gives one of its own requirements: block, review, advisory or off."""
        return text(self.setting("requirements", code, default=default)).lower()

    def firm_add(self, code, default, what, why, fix, at="final", scope=(), item=""):
        level = self.firm(code, default)
        if level in ("block", "review", "advisory", "info"):
            self.add(level.upper(), "firm", code, what, why, fix, at, scope, item, "Firm policy (%s). Not a legal requirement." % (self.policy.get("name") or "policy file"))

    def machine(self, name):
        name = text(name)
        tools = {text(t.get(k)).casefold() for _, t in self.of("tool") for k in ("tool", "model", "id") if text(t.get(k))}
        return bool(name) and (name.casefold() in tools or bool(MACHINE.search(name)))

    def file(self, where, x, origin_code, at, scope=()):
        """A listed file: there, fingerprinted and unchanged. A file kept elsewhere is taken on its recorded fingerprint."""
        ident = text(x.get("id")) or where
        if text(x.get("location")) and not text(x.get("path")):
            if not text(x.get("sha256")):
                self.add("ADVISORY", "record", origin_code + "-REF", "%s is kept at %s with no fingerprint on record." % (where, x["location"]),
                         "A fingerprint lets anyone confirm later that the stored file is the one that was used.", "Add its sha256.", at, scope, ident)
            return True
        if not text(x.get("path")):
            self.add("BLOCK", "record", origin_code, "%s names no file." % where, "The record points to evidence that is not there.",
                     "Give its path, or the place it is stored (location) and its fingerprint.", at, scope, ident)
            return False
        path = os.path.join(self.folder, text(x["path"]))
        if not os.path.isfile(path):
            self.add("BLOCK", "record", origin_code, "%s: %s is not there." % (where, x["path"]), "Required evidence is missing.",
                     "Put the file back, or correct the path.", at, scope, ident)
        elif not text(x.get("sha256")):
            self.add("BLOCK", "record", origin_code, "%s: %s has no fingerprint yet." % (where, x["path"]),
                     "Without a fingerprint a later change to the file cannot be seen.", "Run the gate with --fingerprint.", at, scope, ident)
        elif text(x["sha256"]).lower() != sha256(path):
            self.add("BLOCK", "record", origin_code, "%s: %s changed after it was recorded." % (where, x["path"]),
                     "What is on file is no longer what was recorded, so anything that relied on it is in doubt.",
                     "If the change is meant, clear its sha256 and run --fingerprint. Items that depend on it reopen for the engineer.", at, scope, ident)
        else:
            return True
        return False

    # -- dependencies: one fingerprint per item that changes when the item or anything it rests on changes
    def needs(self, ident):
        kind, x = self.items[ident]
        if kind == "input":
            return many(x.get("dependsOn"))
        if kind == "calc":
            return many(x.get("inputs"))
        if kind == "decision":
            return many(x.get("basis")) + many(x.get("calcs")) + many(x.get("dependsOn")) + many(x.get("evidence"))
        if kind == "document":
            return many(x.get("implements")) or [i for i, _ in self.of("decision")]
        return []

    def digest(self, ident, trail=()):
        if ident not in self.items:
            return "missing"
        if ident in trail:
            return "loop"
        kind, x = self.items[ident]
        if kind == "input":
            core = [text(x.get("value")), text(x.get("unit"))]
        elif kind == "decision":
            applies = self.part("appliesTo", x)
            core = [text(x.get("selected")), text(applies.get("count")), text(applies.get("where"))]
        else:
            core = [text(x.get("sha256")).lower()]
        below = sorted(set(self.needs(ident)))
        blob = json.dumps([kind, core, [[d, self.digest(d, trail + (ident,))] for d in below]], ensure_ascii=False)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:24]

    def closure(self, ident, found=None):
        found = found if found is not None else []
        if ident in self.items and ident not in found:
            found.append(ident)
            for d in self.needs(ident):
                self.closure(d, found)
        return found

    def dependents(self, ident):
        """Everything that rests on this item, directly or not."""
        hit, grew = {ident}, True
        while grew:
            grew = False
            for other in self.items:
                if other not in hit and hit & set(self.needs(other)):
                    hit.add(other)
                    grew = True
        return [i for i in self.items if i in hit and i != ident]

    def snapshot_fault(self, a):
        """Why an approval's snapshot does not establish what it covered: missing, undated or mismatch. '' when it does.

        A snapshot counts when it carries the date of the acceptance, or of the engineer's recorded confirmation of the record
        as it then stood. --accept and --confirm write the approval or the confirmation and its snapshot together, so the
        two cannot drift apart. Anything else could tie an earlier acceptance to a later state of the engineering."""
        if not (isinstance(a.get("seen"), dict) and a["seen"]):
            return "missing"
        snap, confirmed = self.part("snapshot", a), self.part("confirmed", a)
        taken = day(snap.get("taken"))
        if not taken:
            return "undated"
        if text(snap.get("basis")) == "confirmation":
            return "" if taken == day(confirmed.get("date")) and text(confirmed.get("how")) else "mismatch"
        return "" if taken == day(a.get("date")) else "mismatch"

    def acceptance(self, ident, kind="acceptance"):
        """-> (state, approval, what changed). state is accepted, reopened or open. The latest established approval that covers the item counts."""
        last = None
        for a in self.rows("approvals"):
            if (text(a.get("type") or "acceptance") == kind and ident in many(a.get("covers")) and not self.approval_fault(a)
                    and not self.snapshot_fault(a)):
                last = a
        if last is None:
            return "open", None, []
        seen = last.get("seen") if isinstance(last.get("seen"), dict) else {}
        if not seen.get(ident):
            return "open", last, []
        if seen[ident] == self.digest(ident):
            return "accepted", last, []
        changed = [d for d in self.closure(ident) if d in seen and seen[d] != self.digest(d)
                   and all(seen.get(n) == self.digest(n) for n in self.needs(d) if n in seen)]
        return "reopened", last, changed or [ident]

    def approval_fault(self, a):
        """Why an approval does not count, or ''. An approval is something the engineer did, never something a tool supposed."""
        who = text(a.get("by"))
        if not who:
            return "it does not say who gave it."
        if self.machine(who):
            return "it is given in the name of a tool (%s). Only the engineer in charge can accept engineering work." % who
        if who.casefold() != text(self.engineer.get("name")).casefold():
            return "it is given by %s, and the engineer in charge is %s." % (who, text(self.engineer.get("name")) or "not named")
        when = day(a.get("date"))
        if not when:
            return "it has no date written as YYYY-MM-DD."
        if when > self.today:
            return "it is dated %s, which has not come yet." % when
        if a.get("inferred") is True or a.get("explicit") is False:
            return "it is marked as supposed, not given. A tool's guess about what the engineer would accept is not an acceptance."
        if not text(a.get("how")):
            return "it does not say how the engineer gave it (a message, a signed sheet, a commit, a meeting note)."
        return ""

    # -- the checks
    def check(self):
        if self.repeated:
            self.add("BLOCK", "record", "ID", "These ids are used more than once: %s." % names(sorted(set(self.repeated))),
                     "References to them cannot be followed.", "Give each item its own id.", "intake")
        self.jurisdiction()
        self.who()
        self.engagement()
        self.sources()
        self.tools()
        if self.kind in ("design", "review"):
            self.inputs()
            self.calcs()
            self.decisions()
            self.approvals()
            self.findings()
            self.documents()
            self.issued()
        self.summary()

    def jurisdiction(self):
        if not self.state:
            return self.add("BLOCK", "record", "J-STATE", "The record does not name the project's state.",
                            "Licensing, sealing and successor rules are set state by state.", "Fill in project.state.", "engineering")
        if not self.place:
            review = self.part("jurisdictionReview")
            cited = [a for a in self.rows("authorities", review) if text(a.get("cite"))]
            done = cited and text(review.get("by")).casefold() == text(self.engineer.get("name")).casefold() and day(review.get("date"))
            if done:
                self.add("INFO", "law", "J-REVIEW", "No rules package for %s. The engineer's own review of %s is on file (%s), dated %s." % (
                    self.state, self.state, "; ".join(text(a["cite"]) for a in cited), text(review["date"])))
            else:
                self.add("REVIEW", "law", "J-REVIEW", "There is no rules package for %s." % self.state,
                         "The gate cannot cite %s law. The job can go ahead on the engineer's own reading of it." % self.state,
                         "Read that board's rules on responsible charge, sealing and successor engineers. List what you read under "
                         "jurisdictionReview.authorities, with your name and the date. No rules package has to be written first.", "final")
            return
        checked = day(self.place.get("checked"))
        if not checked or (self.today - checked).days > STALE_DAYS:
            self.add("REVIEW", "law", "J-STALE", "The %s rules were last read on %s." % (self.place["name"], checked),
                     "Rules change. A citation the gate shows may be out of date.",
                     "Read them again and update assets/rules.json, or confirm here that you checked the current text.", "final")

    def who(self):
        e, at = self.engineer, "engineering"
        if not text(e.get("name")):
            return self.add("BLOCK", "record", "E-NAME", "The record does not name the engineer in charge.",
                            "Every acceptance in the record is matched to that name.", "Fill in engineer.name.", at)
        if self.machine(e.get("name")):
            self.add("BLOCK", "record", "E-NAME", "The engineer in charge is given as %s, which is a tool." % e["name"],
                     "Responsible charge belongs to a licensed person.", "Name the licensed engineer.", at)
        problem = ""
        if not text(e.get("licenseNumber")):
            problem = "No license number is on record for %s." % e["name"]
        elif text(e.get("licenseState")).upper() != self.state and not text(e.get("authority")):
            problem = "The license on record is for %s and the project is in %s." % (text(e.get("licenseState")) or "no state", self.state)
        elif not day(e.get("licenseExpires")):
            problem = "The license expiry is not on record as YYYY-MM-DD."
        elif day(e["licenseExpires"]) < self.today:
            problem = "The license expired on %s." % day(e["licenseExpires"])
        if problem:
            self.legal("license", "E-LICENSE", problem, "Engineering for a project in %s takes an active license there." % (self.state or "a state"),
                       "Record the license, or the temporary permit or other authority you practice under (engineer.authority). "
                       "The firm's policy file can hold it once for every job.", at, fallback=("BLOCK", "record"))
        elif text(e.get("authority")) and text(e.get("licenseState")).upper() != self.state:
            self.add("INFO", "law", "E-LICENSE", "Practicing in %s under: %s." % (self.state, text(e["authority"])), at=at)
        if "firmRegistration" in (self.place or {}).get("requires", ()) and not text(e.get("firmRegistration")):
            self.legal("firm", "E-FIRM", "No firm registration number is on record for %s." % self.place["name"],
                       "A firm, a sole practitioner included, may not offer engineering there until it is registered.",
                       "Add it once to the firm's policy file (firm.registrations), or to engineer.firmRegistration.", at)
        elif self.state == "FL" and not text(e.get("firmRegistration")) and not text(self.setting("firm", "qualification", "FL", default="")):
            self.add("ADVISORY", "law", "E-FIRM", "Nothing is on record about how the firm is qualified in Florida.",
                     "A business organization that offers engineering has to be qualified by a licensed engineer. An individual practicing in their own name does not.",
                     "Note it once in the firm's policy file (firm.qualification.FL).", at, authority=self.source_of(self.lookup("firm")[0]) if self.lookup("firm")[0] else "")
        if not text(e.get("competence")):
            law, guide = self.lookup("competence")
            self.add("ADVISORY", "law" if law else "guidance", "E-COMPETENCE", "Nothing is recorded about the engineer's competence in this kind of work.",
                     "Competence is the engineer's own judgment. A line in the firm's policy file covers every job of the same kind.",
                     "Optional: add engineer.competence, or the engineer's entry in the policy file.", at,
                     authority=self.source_of(law or guide) if (law or guide) else "")

    def engagement(self):
        g, at = self.part("engagement"), "engineering"
        self.kind = text(g.get("type")).lower()
        if self.kind not in ENGAGEMENTS:
            stamp = self.kind in ("stamp", "seal", "review and stamp", "review-and-stamp", "certify", "plan stamp")
            what = ("The engagement is recorded as \"%s\": a seal on documents someone else prepared." % g.get("type") if stamp else
                    "The engagement type is \"%s\". The gate knows design, review and consulting." % text(g.get("type")))
            why = ("A seal says the document was prepared by the engineer or under the engineer's control. Looking over someone else's finished "
                   "documents does not make that true." if stamp else "The type decides which checks apply.")
            fix = ("Two legitimate services are close to it. Design: evaluate the plans, keep what is right, and issue your own documents "
                   "(engagement.type design). Review: evaluate the plans and issue your own report, with no seal on theirs (engagement.type review).")
            if stamp:
                self.legal("ownWork", "E-TYPE", what, why, fix, at, fallback=("BLOCK", "record"))
            else:
                self.add("BLOCK", "record", "E-TYPE", what, why, "Set engagement.type to design, review or consulting.", at)
            self.kind = ""
            return
        if g.get("authorityToChange") is False and self.kind == "design":
            self.legal("authority", "E-AUTHORITY", "The agreement does not let the engineer change the engineering.",
                       "Responsible charge means being in charge of the engineering decisions, including the ones the client would rather keep.",
                       "Change the agreement so the engineering decisions are the engineer's, or take the job as a review with your own report.",
                       at, fallback=("BLOCK", "record"))
        if self.kind == "design" and not day(g.get("clientContact")):
            law, _ = self.lookup("clientContact")
            if law:
                self.legal("clientContact", "E-CONTACT", "No date of direct contact with the client is on record.",
                           "In this state, documents count as prepared under the engineer's supervision only when the firm dealt with the client directly.",
                           "Record the date under engagement.clientContact.", "final")
        if not day(g.get("signed")):
            self.firm_add("AGREEMENT", "advisory", "No signed agreement date is on record.",
                          "A written scope is the simplest proof of what the engineer was engaged to do.",
                          "Optional: record engagement.signed.", at)
        if not text(g.get("aiDisclosure")):
            self.firm_add("AI-DISCLOSURE", "off", "Nothing is recorded about telling the client that AI tools are used.",
                          "No rule on file requires it. A contract or the firm's own policy may.", "Record engagement.aiDisclosure.", at)

    def use_of(self, s):
        uses = many(s.get("use"))
        kind = text(s.get("kind")).lower()
        return uses or ([KINDS[kind][1]] if kind in KINDS and KINDS[kind][1] else [])

    def group_of(self, s):
        return KINDS.get(text(s.get("kind")).lower(), KINDS["unknown"])[2]

    def sources(self):
        outside = [i for i, t in self.of("tool") if text(t.get("processing")).lower() == "external"]
        if not self.of("source") and self.kind == "design":
            self.add("INFO", "record", "SRC", "No outside documents are on record. This reads as original work.", at="intake")
        for ident, s in self.of("source"):
            kind = text(s.get("kind")).lower()
            label, _, group = KINDS.get(kind, KINDS["unknown"])
            uses = self.use_of(s)
            self.file("Source %s" % ident, s, "SRC-FILE", "engineering", [ident])
            if kind not in KINDS or kind == "unknown" or not uses:
                self.add("REVIEW", "record", "SRC-KIND", "%s: it is not clear who prepared this document or what it is used for." % ident,
                         "The origin of a document decides how it may be used: as intent, as a proposal to evaluate, as a supporting document, or as another engineer's work.",
                         "Ask the client who prepared it and whether a licensed professional was involved. Then set its kind and use.", "final", [ident], ident)
            else:
                self.add("INFO", "record", "SRC", "%s: %s, used as %s.%s" % (ident, label, " and ".join(USES.get(u, u) for u in uses),
                         " An AI tool helped prepare it. That changes nothing about how it is handled." if s.get("aiAssisted") else ""), at="intake", item=ident)
            self.rights(ident, s, group, uses)
            self.prior(ident, s, kind, group, uses)
            if self.part("rights", s).get("noExternalTools") is True and outside:
                self.add("BLOCK", "contract", "DATA-SOURCE", "%s may not be processed by outside software, and %s runs outside the firm." % (ident, names(outside)),
                         "The permission that came with the document does not cover it.",
                         "Use a local tool for this document, or get permission and record it.", "engineering", [ident] + outside, ident)

    def rights(self, ident, s, group, uses):
        """Permission to use the document's design content. Proportionate: facts and supporting documents raise no question."""
        if group in ("support", "record") or not set(uses) & {"intent", "candidate", "adoption"}:
            return
        r, at = self.part("rights", s), "preliminary"
        basis = text(r.get("basis")).lower()
        if basis == "restricted":
            if text(r.get("resolution")):
                return self.add("INFO", "contract", "RIGHTS", "%s: use is restricted (%s). Handled this way: %s" % (ident, text(r.get("terms")).rstrip(".") or "terms on file", text(r["resolution"])), at=at, item=ident)
            return self.add("BLOCK", "contract", "RIGHTS", "%s: its terms do not allow this use%s." % (ident, (": " + text(r["terms"]).rstrip(".")) if text(r.get("terms")) else ""),
                            "Engineering rules and copyright are separate. Redrawing a protected design does not clear the right to use it.",
                            "Get the specific permission from whoever holds the rights, or work only from the owner's own requirements and site facts and "
                            "do not reproduce the protected sheets. Record which under rights.resolution.", at, [ident], ident)
        if basis in ("licensed", "permission", "public", "owner-created"):
            if basis == "owner-created" and group != "owner":
                return self.add("REVIEW", "contract", "RIGHTS", "%s is recorded as the owner's own work, and also as %s." % (ident, KINDS.get(text(s.get("kind")).lower(), KINDS["unknown"])[0].lower()),
                                "The two do not agree, and a client's statement does not settle it when the file says otherwise.",
                                "Find out who prepared it, then correct the kind or the rights basis.", at, [ident], ident)
            if basis == "licensed" and not text(r.get("terms")):
                return self.add("REVIEW", "contract", "RIGHTS", "%s is licensed, but what the license allows is not on record." % ident,
                                "A plan license often allows one building and limits changes.",
                                "Read the license and note under rights.terms whether it allows changes and construction for this project.", at, [ident], ident)
            return self.add("INFO", "contract", "RIGHTS", "%s: permission on record (%s%s)." % (ident, basis, (": " + text(r["terms"]).rstrip(".")) if text(r.get("terms")) else ""), at=at, item=ident)
        if group == "owner":
            if self.part("engagement").get("clientRepresentsRights") is True:
                return self.add("INFO", "contract", "RIGHTS", "%s: the owner states in the agreement that this is their own work and may be used. Nothing more is needed." % ident, at=at, item=ident)
            return self.add("ADVISORY", "contract", "RIGHTS", "%s: nothing says the owner made this and may share it." % ident,
                            "For an owner's own design, one sentence in the agreement is enough.",
                            "Set engagement.clientRepresentsRights once for the project.", at, [ident], ident)
        asks = {"licensed": "what its license allows for this project", "third": "whether the client may share it and let it be changed",
                "prior": "whether the earlier engineer's agreement with the client limits its reuse", "unknown": "who prepared it and whether the client may share it"}
        self.add("REVIEW", "contract", "RIGHTS", "%s: one permission is not settled: %s." % (ident, asks.get(group, asks["unknown"])),
                 "Engineering rules and copyright are separate. This is the only document-rights question open on this source.",
                 "Ask the client, then record rights.basis (licensed, permission, public or restricted) and a line of terms.", at, [ident], ident)

    def prior(self, ident, s, kind, group, uses):
        """Another licensed professional's work: adopted, built on, or simply relied on. Each state draws the lines differently."""
        p = self.part("prior", s)
        professional = group == "prior" or p.get("licensed") is True or p.get("sealed") is True
        if not professional and not (group == "support" and p):
            return
        sealed = kind == "sealed-engineering" or p.get("sealed") is True
        taken = [i for i, d in self.of("decision") if text(self.part("proposed", d).get("from")) == ident]
        derived = [i for i, d in self.of("document") if text(d.get("derivedFrom")) == ident]
        building = bool(set(uses) & {"adoption", "candidate"})
        engineering = group == "prior"
        who = text(p.get("name")) or "the earlier engineer"
        notified = day(p.get("notified")) and text(p.get("how"))
        scope = [ident] + taken + derived
        if not engineering:
            if not building:
                self.add("INFO", "law", "PRIOR-RELIANCE", "%s is a sealed supporting document that is relied on, not adopted. It stays its author's work. No successor steps and no notice apply." % ident,
                         at="intake", item=ident, authority=self.cite("reliance"))
            return
        if not building and (taken or derived):
            return self.add("BLOCK", "record", "PRIOR-CLASS",
                            "%s is another engineer's design for this work. It is recorded as %s, but %s take%s from it." % (
                                ident, " and ".join(USES.get(u, u) for u in uses) or "unclassified", names(taken + derived), "s" if len(taken + derived) == 1 else ""),
                            "Using another engineer's design as the starting point for yours is adopting or building on it, not relying on a supporting document. The steps that follow depend on which it is.",
                            "Set its use to adoption (or candidate), and follow the steps that brings.", "engineering", scope, ident,
                            self.cite("successor" if sealed or self.state != "TX" else "priorNotice"))
        if not building:
            return self.add("INFO", "law", "PRIOR-RELIANCE", "%s is on file for reference only. No notice is needed for that." % ident, at="intake", item=ident)
        if self.state == "FL":
            if not sealed:
                return self.add("ADVISORY", "guidance", "PRIOR-NOTICE", "%s is unsealed work by another engineer. Florida's successor rule covers sealed documents, so notice to %s is recommended, not required." % (ident, who),
                                "A short note avoids a dispute, and the earlier engineer's contract or copyright may still matter.",
                                "Optional: send a courtesy note. --notice %s drafts one." % ident, "final", scope, ident)
            self.add("INFO", "law", "PRIOR-FL", "%s: sealed work by another engineer is being adopted, so the successor path applies. The record has to cover all of the adopted work as your own. The sheets need not be redrawn." % ident,
                     at="intake", item=ident, authority=self.cite("successor"))
            if not notified:
                self.legal("priorNotice", "PRIOR-NOTICE", "%s: no notice to %s is on record." % (ident, who),
                           "Before sealing reused work, the successor notifies the original engineer by certified letter or another verifiable message. Notice is required. Consent is not.",
                           "Run --notice %s for a draft, have it sent by someone authorized, then record prior.notified and prior.how." % ident, "final", scope, ident)
            for d in derived:
                if self.items[d][1].get("priorIdentificationRemoved") is not True:
                    self.legal("successor", "PRIOR-TITLE", "%s reuses sheets from %s, and nothing confirms the first engineer's title block, seal and signature were removed." % (d, ident),
                               "The reused sheets go out under the successor's own title block. The untouched original stays in the file.",
                               "Remove them from the issued sheets, then set priorIdentificationRemoved on %s." % d, "final", [d, ident], d)
        elif self.state == "TX":
            if text(p.get("state")) and text(p.get("state")).upper() != "TX":
                return self.add("ADVISORY", "guidance", "PRIOR-NOTICE", "%s: %s is licensed in %s. The Texas rule speaks of another license holder, so notice is recommended here." % (ident, who, p["state"]),
                                "", "Optional: --notice %s drafts one." % ident, "final", scope, ident)
            accepted = day(self.part("engagement").get("accepted")) or day(self.part("engagement").get("signed"))
            if not notified:
                if self.target == "intake":        # the duty attaches when the engagement is accepted, so intake says it is coming
                    self.add("ADVISORY", "law", "PRIOR-DUE", "%s is work by another license holder. Written notice to %s is due immediately when the engagement is accepted." % (ident, who),
                             "The rule ties the notice to accepting the engagement, not to sealing.",
                             "Have the notice ready: --notice %s drafts it." % ident, "intake", scope, ident, self.cite("priorNotice"))
                self.legal("priorNotice", "PRIOR-NOTICE", "%s: you are building on work by another license holder%s, and no written notice to %s is on record%s." % (
                    ident, "" if sealed else ", sealed or not", who, (". The engagement was accepted on %s" % accepted) if accepted else ""),
                           "The second engineer notifies the first in writing immediately on accepting the engagement, and then answers for the changes and their effects.",
                           "Run --notice %s for a draft, have it sent now by someone authorized, then record prior.notified and prior.how." % ident, "engineering", scope, ident)
            else:
                sent = day(p["notified"])
                self.add("INFO", "law", "PRIOR-NOTICE", "%s: written notice to %s on %s (%s).%s" % (
                    ident, who, text(p["notified"]), text(p["how"]),
                    "" if accepted else " The date the engagement was accepted is not on record, so the timing was not compared."),
                         at="engineering", item=ident, authority=self.cite("priorNotice"))
                if accepted and sent > accepted:        # any delay is put to the engineer. The rule sets no number of days, and neither does the gate
                    days = (sent - accepted).days
                    self.add("REVIEW", "law", "PRIOR-TIMING", "%s: the notice to %s went out %d day%s after the engagement was accepted on %s." % (
                        ident, who, days, "" if days == 1 else "s", accepted),
                             "The rule says the notice is given immediately on accepting the engagement. It gives no period of days, so the gate does not judge whether this met it.",
                             "Have the engineer record what happened and why. The answer stays with the job.", "final", scope, ident, self.cite("priorNotice"))
        elif self.state == "MO":
            if sealed and not text(p.get("successorBasis")):
                self.add("REVIEW", "law", "PRIOR-MO", "%s: which of the rule's three cases lets you take over this sealed work?" % ident,
                         "A successor may take responsible charge when the first engineer is unavailable, when the work is a site adaptation of a standard design, or when it was sealed by an engineer licensed elsewhere.",
                         "Record which applies under prior.successorBasis, or answer here.", "final", scope, ident, self.cite("successor"))
            self.add("ADVISORY", "guidance", "PRIOR-NOTICE", "%s: the Missouri rule on file does not ask for notice to %s. A courtesy note is recommended." % (ident, who),
                     "", "Optional: --notice %s drafts one." % ident, "final", scope, ident)
        else:
            self.legal("successor", "PRIOR-OTHER", "%s: you are building on another engineer's work." % ident,
                       "Most states set conditions for that: a complete design file of your own, and in some, notice to the first engineer.",
                       "Check this state's successor rule and note it in your jurisdiction review.", "final", scope, ident)
        if notified and self.state == "FL":
            self.add("INFO", "law", "PRIOR-NOTICE", "%s: notice to %s on %s (%s)." % (ident, who, text(p["notified"]), text(p["how"])), at="final", item=ident)

    def tools(self):
        floor = text(self.setting("ai", "minimumReasoning", default="high")).lower()
        ladder = [text(x).lower() for x in self.setting("ai", "levels", default=["minimal", "low", "medium", "high", "xhigh", "max"])]
        best = text(self.setting("ai", "critical", default="highest-practical")).lower()
        approved = {text(t.get("id")) for t in self.setting("tools", default=[]) or [] if isinstance(t, dict)}
        banned = self.part("engagement").get("noExternalTools") is True
        critical = {}       # tool -> the critical decisions its calculations support
        for cid, c in self.of("calc"):
            users = [i for i, d in self.of("decision") if cid in many(d.get("calcs")) and text(d.get("risk")).lower() == "critical"]
            if users and text(c.get("tool")):
                critical.setdefault(text(c["tool"]), []).extend(users)
        for ident, t in self.of("tool"):
            ai = text(t.get("kind")).lower() == "ai"
            outside = text(t.get("processing")).lower() == "external"
            if outside and banned:
                self.add("BLOCK", "contract", "DATA", "%s runs outside the firm, and the agreement does not allow that for this project." % ident,
                         "The client's information may not leave the firm under this agreement.",
                         "Use a local tool, or agree a change with the client and record it.", "engineering", [ident], ident)
            elif outside and not (text(t.get("dataTerms")) or text(t.get("config")) in approved or self.part("engagement").get("dataConsent") is True):
                self.legal("confidentiality", "DATA", "%s sends project information outside the firm, and nothing is recorded about how it is protected." % ident,
                           "The client's information stays confidential. An approved tool setup, recorded once for the firm, answers this for every job.",
                           "Point the tool at an approved setup in the firm's policy file (tools[].config), note its data terms (dataTerms), or record the client's consent (engagement.dataConsent).",
                           "engineering", [ident], ident)
            if not ai or text(t.get("tier")).lower() != "reasoning":
                continue
            r = self.part("reasoning", t)
            setting = text(r.get("setting")).lower()
            if r.get("verified") is True and not text(r.get("evidence")):
                self.add("BLOCK", "record", "AI-CLAIM", "%s is recorded as run at \"%s\" reasoning and verified, with nothing to show it." % (ident, setting or "an unstated"),
                         "A capability the record cannot back up is a false statement in a professional file.",
                         "Name the evidence (a run log, the request settings, the provider's record), or set verified to false. Unverified is an honest answer.", "final", [ident], ident)
            elif text(r.get("equivalent")):      # an equivalent validated workflow stands in for a setting, at any level
                self.add("INFO", "firm", "AI-CONFIG", "%s: equivalent workflow on record in place of a reasoning setting: %s" % (ident, text(r["equivalent"])), at="final", item=ident)
            elif setting and setting in ladder and floor in ladder and ladder.index(setting) < ladder.index(floor):
                self.firm_add("AI-MIN", "advisory", "%s ran at \"%s\" reasoning. The firm's default minimum for engineering analysis is \"%s\" or an equivalent." % (ident, setting, floor),
                              "Reasoning effort is a quality setting, not proof that a result is right. The check on the result is what counts.",
                              "Rerun the analysis at the higher setting, record the equivalent validated workflow (reasoning.equivalent), or have the engineer say why this setting was enough.",
                              "final", [ident], ident)
            elif not setting:
                self.add("INFO", "firm", "AI-CONFIG", "%s: the reasoning setting is not on record, so it is reported as not verified. Its results stand on the checks recorded for them." % ident, at="final", item=ident)
            enough = (ladder.index(setting) >= ladder.index(best)) if (setting in ladder and best in ladder) else (setting in ladder and setting == ladder[-1])
            if ident in critical and not (text(r.get("equivalent")) or r.get("highestPractical") is True or enough):
                self.firm_add("AI-CRITICAL", "off", "%s supports a critical decision (%s) and is not recorded at the highest practical reasoning setting." % (ident, names(sorted(set(critical[ident])))),
                              "For complex, unusual and safety-critical problems the firm prefers the most capable setting that is practical. What is practical changes as models improve, so no level is fixed here.",
                              "Rerun at the highest practical setting, say that this was it (reasoning.highestPractical), or record the equivalent validated workflow (reasoning.equivalent).",
                              "final", [ident] + sorted(set(critical[ident])), ident + "c")

    def inputs(self):
        used = {i for _, c in self.of("calc") for i in many(c.get("inputs"))} | {i for _, d in self.of("decision") for i in many(d.get("basis"))}
        live = self.of("input")
        if self.kind == "design" and self.of("decision") and not live:
            self.add("BLOCK", "safety", "INPUT-NONE", "Decisions are recorded with no design basis under them.",
                     "A size or a connection cannot be shown adequate without the criteria and loads it was checked against.",
                     "Record the inputs the engineer established: code and criteria, loads, and the site facts that govern.", "final")
        for ident, x in live:
            if ident not in used or text(x.get("topic")).lower() == "intent":
                continue        # design intent is the owner's to state. It is not an engineering conclusion.
            src = text(x.get("from"))
            if not text(x.get("value")):
                self.add("BLOCK", "safety", "INPUT-VALUE", "%s (%s) governs a calculation or a decision and has no value." % (ident, text(x.get("name")) or text(x.get("topic"))),
                         "The engineering that depends on it cannot be checked.", "Have the engineer establish it.", "final", [ident] + self.dependents(ident), ident)
            elif src in self.items and self.items[src][0] == "source" and not (
                    set(self.use_of(self.items[src][1])) & {"reliance", "facts", "existing"} or text(x.get("verification"))):
                self.add("BLOCK", "safety", "INPUT-PROPOSED", "%s (%s) is taken from %s, a proposal, and nothing shows the engineer established it." % (
                    ident, text(x.get("name")) or text(x.get("topic")), src),
                           "A proposed value is something to judge before it goes into the work. A governing load or criterion copied from the proposal carries the proposal's mistakes into every check that uses it.",
                           "Establish the value from your own source and record it under basis, or say how you verified the proposed one (verification). "
                           "If it checks out, keep it. A matching value is fine.", "final", [ident] + self.dependents(ident), ident,
                         self.related("Technical requirement: a governing input has a basis the engineer can show. No rule prescribes how it is recorded.", "recommendations"))
            elif src in self.items and self.items[src][0] == "source" and not text(x.get("verification")) and self.group_of(self.items[src][1]) not in ("support", "prior") \
                    and not set(self.use_of(self.items[src][1])) & {"reliance"}:
                self.add("ADVISORY", "safety", "INPUT-FACT", "%s (%s) is a fact taken from %s with no note on how it was checked." % (ident, text(x.get("name")) or text(x.get("topic")), src),
                         "Facts from a client's document can be reused. How reliable they are is the engineer's to judge.",
                         "Optional: one line under verification (measured on site, matches the survey, photo on file).", "final", [ident], ident)
            elif not text(x.get("basis")) and not text(x.get("verification")):
                self.add("BLOCK", "safety", "INPUT-BASIS", "%s (%s) governs a calculation or a decision and gives no basis." % (ident, text(x.get("name")) or text(x.get("topic"))),
                         "A governing assumption nobody can trace is not verified.",
                         "Say where it comes from: the code section, the measurement, the report.", "final", [ident] + self.dependents(ident), ident)
            elif THEIR_SET.search(text(x.get("basis"))) and not src:
                self.add("ADVISORY", "record", "INPUT-LINK", "%s: the basis reads as if it comes from the client's documents." % ident,
                         "That may be fine. Linking it shows how the value was established.",
                         "Optional: name the source under from, and how it was verified.", "final", [ident], ident)
        if self.kind == "design" and self.of("decision") and live:
            have = {text(x.get("topic")).lower() for _, x in live}
            for topic, name in (("code", "the governing code and criteria"), ("loads", "the design loads")):
                if topic not in have:
                    self.add("REVIEW", "safety", "INPUT-TOPIC", "No input is recorded for %s." % name,
                             "Every structural check starts from them.",
                             "Add the input, or say why the job does not need one.", "final", item=topic)

    def calcs(self):
        policy = {"critical": text(self.setting("verification", "critical", default="required")).lower(),
                  "standard": text(self.setting("verification", "standard", default="recommended")).lower(),
                  "routine": text(self.setting("verification", "routine", default="none")).lower()}
        for ident, c in self.of("calc"):
            users = [i for i, d in self.of("decision") if ident in many(d.get("calcs"))]
            risk = max([text(self.items[u][1].get("risk") or "standard").lower() for u in users] or ["standard"], key=lambda r: RISKS.index(r) if r in RISKS else 1)
            scope = [ident] + users
            self.file("Calculation %s" % ident, c, "CALC-FILE", "final", scope)
            for i in many(c.get("inputs")):
                if i not in self.items or self.items[i][0] != "input":
                    self.add("BLOCK", "record", "CALC-REF", "%s names input %s, which is not in the record." % (ident, i),
                             "The calculation's inputs cannot be traced.", "Correct the id, or add the input.", "final", scope, ident + i)
            tool = self.items.get(text(c.get("tool")), (None, {}))[1]
            by_ai = text(tool.get("kind")).lower() == "ai"
            v = self.part("verification", c)
            method = text(v.get("method")).lower()
            template = self.part("template", c)
            if method:
                problem = ""
                if method not in VERIFY:
                    problem = "the method \"%s\" is not one the gate knows (%s)." % (method, names(VERIFY))
                elif method == "independent-ai":
                    other = self.items.get(text(v.get("tool")), (None, None))
                    if other[0] != "tool":
                        problem = "it names a second AI tool (%s) that is not in the record." % (text(v.get("tool")) or "none")
                    elif text(v.get("tool")) == text(c.get("tool")):
                        problem = "the checking tool is the tool that produced it. That repeats the calculation. It does not check it."
                    elif not text(v.get("evidence")):
                        problem = "it points to no output from the second tool."
                    elif (text(other[1].get("model")), text(other[1].get("provider"))) == (text(tool.get("model")), text(tool.get("provider"))):
                        self.add("ADVISORY", "safety", "VERIFY-COMMON", "%s was checked by the same model that produced it." % ident,
                                 "Two runs that share inputs, sources and logic can share the same mistake.",
                                 "For a result that governs, check the inputs separately or use a different method.", "final", scope, ident)
                elif method == "validated-template":
                    if not (text(template.get("id")) and text(template.get("validation"))):
                        problem = "the template and how it was validated are not named (template.id, template.validation)."
                    elif not text(c.get("applicability")):
                        self.add("REVIEW", "safety", "APPLIES", "%s uses a validated template, and nothing says why this project is inside what the template covers." % ident,
                                 "A familiar calculation is still wrong when the project falls outside its limits.",
                                 "One line under applicability: spans, loads, materials and conditions are within the template's range.", "final", scope, ident)
                elif method in ("engineer-review", "independent-review"):
                    if not text(v.get("by")):
                        problem = "it does not say who reviewed it."
                    elif self.machine(v.get("by")):
                        problem = "the reviewer is given as %s, a tool. An AI check is useful and is recorded as independent-ai. It is not a professional review." % v["by"]
                elif not (text(v.get("evidence")) or text(v.get("by"))):
                    problem = "it points to nothing: no file, no calculation id and no name."
                ref = text(v.get("evidence"))
                if not problem and re.fullmatch(r"[A-Z]+\d+", ref) and ref not in self.items:
                    problem = "it points to %s, which is not in the record." % ref
                if problem:
                    self.add("BLOCK", "record", "VERIFY-CLAIM", "%s is recorded as verified, but %s" % (ident, problem),
                             "A check that cannot be shown did not happen as far as the file can tell.",
                             "Record the check that was done, or remove the claim.", "final", scope, ident)
            elif policy.get(risk, "none") == "required":
                self.firm_add("VERIFY", "block", "%s supports a critical decision (%s) and has no second check on record." % (ident, names(users)),
                              "For governing members, critical load paths and controlling connections, the firm checks the result a second way.",
                              "Record the check under verification. Any of these counts: %s." % "; ".join(VERIFY.values()), "final", scope, ident)
            elif by_ai and policy.get(risk, "none") != "none":
                self.add("ADVISORY", "firm", "VERIFY", "%s came from an AI tool (%s) and has no check on record beyond the engineer's acceptance." % (ident, text(c.get("tool"))),
                         "The engineer answers for what software produces. For work at this risk level the engineer's own review may be the whole check.",
                         "Optional: record how the result was checked.", "final", scope, ident, self.cite("software"))
            if not text(c.get("covers")) or not text(c.get("method")):
                self.add("ADVISORY", "record", "CALC-INDEX", "%s does not say what it covers or by what method." % ident, "", "A tool can fill this in from the file.", "final", [ident], ident)

    def decisions(self):
        live = self.of("decision")
        design = self.kind == "design"
        if design:
            listed = self.part("scope").get("topics")
            wanted = [t.lower() for t in many(listed)] if isinstance(listed, list) else list(TOPICS)    # an empty list means none apply
            away = self.part("scope").get("notApplicable") if isinstance(self.part("scope").get("notApplicable"), dict) else {}
            for topic in wanted:
                if topic in TOPICS and not any(text(d.get("topic")).lower() == topic for _, d in live) and not text(away.get(topic)):
                    self.add("REVIEW", "safety", "DEC-TOPIC", "Nothing is decided for the %s." % TOPICS[topic],
                             "A load path is only complete when every part of it was looked at. This one is in the scope and has no decision.",
                             "Record the decision, take the topic out of scope.topics, or give the reason it does not apply (scope.notApplicable).", "final", item=topic)
            outside = [TOPICS[t] for t in TOPICS if t not in wanted]
            if outside:
                self.add("INFO", "record", "SCOPE", "Outside the scope as recorded: %s." % ", ".join(outside), at="final")
        kept = changed = added = 0
        texts = []
        for ident, d in live:
            where = "%s (%s)" % (ident, text(d.get("component")) or text(d.get("topic")) or "no component")
            proposed = self.part("proposed", d)
            docs = [i for i, x in self.of("document") if ident in self.needs(i)]
            scope = [ident] + docs
            if not text(d.get("selected")):
                self.add("BLOCK", "safety", "DEC-OPEN", "%s is still a proposal. No selection is recorded." % where,
                         "Nothing can be issued for a part of the structure that has not been decided.",
                         "Evaluate the proposal directly. If it is suitable, select it. If not, select what is.", "final", scope, ident)
                continue
            texts.append(text(d.get("selected")))
            if text(proposed.get("value")):
                same = (text(d.get("outcome")).lower() == "retained") or text(proposed["value"]).casefold() == text(d["selected"]).casefold()
                kept, changed = kept + same, changed + (not same)
            else:
                added += 1
            calcs, evidence = many(d.get("calcs")), many(d.get("evidence"))
            for c in calcs:
                if c not in self.items or self.items[c][0] != "calc":
                    self.add("BLOCK", "record", "DEC-REF", "%s points to calculation %s, which is not in the record." % (where, c),
                             "The support for the selection cannot be found.", "Correct the id, or add the calculation.", "final", scope, ident + c)
            for b in many(d.get("basis")) + evidence + many(d.get("dependsOn")):
                if b not in self.items:
                    self.add("BLOCK", "record", "DEC-REF", "%s points to %s, which is not in the record." % (where, b),
                             "The basis for the selection cannot be found.", "Correct the id.", "final", scope, ident + b)
            if not ([c for c in calcs if c in self.items] or [e for e in evidence if e in self.items] or text(d.get("noCalc"))):
                self.add("BLOCK", "safety", "DEC-SUPPORT", "%s is selected with nothing behind it: no calculation, no supporting document and no stated reason why none is needed." % where,
                           "A selection is supported by a calculation, by a document it rests on (a product approval, a prescriptive table), or by a reason. Agreement with the proposal is not support.",
                           "Point to the calculation (calcs) or the document (evidence), or say why none is needed (noCalc).", "final", scope, ident,
                         self.related("Technical requirement: a selection can be shown adequate. No rule prescribes how it is recorded.", "recommendations"))
            applies = self.part("appliesTo", d)
            try:
                count = int(text(applies.get("count")) or 1)
            except ValueError:
                count = 1
            if count > 1 and not text(applies.get("applicability")):
                self.add("REVIEW", "safety", "APPLIES", "%s covers %d locations, and nothing says why one decision fits them all." % (where, count),
                         "One decision and one governing calculation can cover every repeat of a detail, once the conditions are shown to be equivalent.",
                         "One line under appliesTo.applicability: what was checked to be the same, and which location governs.", "final", scope, ident)
            if text(d.get("risk")).lower() == "critical":
                self.firm_add("INDEPENDENT-REVIEW", "off", "%s is critical. The firm asks for a second engineer on critical decisions." % where,
                              "", "Record the review as a finding or as the calculation's verification.", "final", scope, ident)
        if len(texts) > 2 and len({t.casefold() for t in texts}) == 1:
            self.add("BLOCK", "record", "BOILERPLATE", "Every decision carries the same text: \"%s\"." % texts[0][:60],
                     "The record has the shape of an engineering file and none of the content.", "Record what was actually decided for each item.", "final")
        if live and design:
            if kept and not changed and not added:
                self.add("INFO", "record", "OUTCOME", "All %d selections match what was proposed. Matching is a result, not a problem." % kept, at="final")
            else:
                self.add("INFO", "record", "OUTCOME", "Selections: %d kept as proposed, %d revised, %d added by the engineer." % (kept, changed, added), at="final")
            law, _ = self.lookup("alternatives")
            if law and not any(text(d.get("alternatives")) for _, d in live):
                self.add("ADVISORY", "law", "ALTERNATIVES", "No decision records an alternative that was weighed.",
                         "Where a real alternative existed, a line saying what it was shows the choice was the engineer's. Where a constraint or an approved assembly left one answer, nothing is needed.",
                         "Optional: add alternatives to the decisions that had one.", "final", authority=self.source_of(law))

    def governing(self):
        """The items an acceptance has to cover: governing inputs, then decisions that have a selection."""
        decided = [i for i, d in self.of("decision") if text(d.get("selected"))]
        used = {i for _, c in self.of("calc") for i in many(c.get("inputs"))} | {i for _, d in self.of("decision") for i in many(d.get("basis"))}
        return [i for i, x in self.of("input") if i in used and text(x.get("topic")).lower() != "intent"] + decided

    def approvals(self):
        named = set()
        for n, a in enumerate(self.rows("approvals"), 1):
            ident = text(a.get("id")) or "approval %d" % n
            fault = self.approval_fault(a)
            covers = many(a.get("covers"))
            named |= set(covers)
            if fault:
                self.add("BLOCK", "record", "APPROVAL", "%s does not count: %s" % (ident, fault),
                         "The record may hold what the engineer decided. It may never hold a decision the engineer did not make.",
                         "Have the engineer give the acceptance, then record who, when and how.", "final", covers, ident)
                continue
            missing = [c for c in covers if c not in self.items]
            if missing or not covers:
                self.add("BLOCK", "record", "APPROVAL-REF", "%s covers %s." % (ident, ("items that are not in the record: " + names(missing)) if missing else "nothing"),
                         "An acceptance has to say what was accepted.", "List the ids it covers.", "final", covers, ident + "ref")
            if GUESSED.search(text(a.get("how"))):
                self.add("ADVISORY", "record", "APPROVAL-WORDING", "%s: the note on how it was given reads like a supposition (\"%s\")." % (ident, text(a.get("how"))[:70]),
                         "Only an instruction the engineer actually gave is an acceptance.",
                         "If the engineer gave it, say where. If not, remove it.", "final", covers, ident + "w")
            added = [c for c in covers if c in self.items and isinstance(a.get("seen"), dict) and a["seen"] and c not in a["seen"]]
            if added:
                self.add("BLOCK", "record", "APPROVAL-ADDED", "%s lists %s, added after it was fingerprinted." % (ident, names(added)),
                         "An acceptance covers what the engineer saw when it was given. It cannot be widened afterwards.",
                         "Take them off %s and record a new approval for them." % ident, "final", added, ident + "a")
            snap = self.snapshot_fault(a)
            kind = text(a.get("type") or "acceptance")
            if snap and covers and not missing and all(self.acceptance(c, kind)[0] == "accepted" for c in covers):
                # A later acceptance, with its own snapshot, covers everything this one did. Nothing rests on this one.
                later = sorted({text(self.acceptance(c, kind)[1].get("id")) for c in covers})
                self.add("INFO", "record", "APPROVAL-SUPERSEDED", "%s has no valid snapshot. Everything it covered is accepted under %s, so nothing rests on it." % (
                    ident, names(later)), at="final", item=ident + "s")
            elif snap:
                what = {"missing": "%s, dated %s, has no snapshot of what it covered." % (ident, text(a.get("date"))),
                        "undated": "%s has a snapshot with no date, so the gate cannot tell when it was taken." % ident,
                        "mismatch": "%s: its snapshot was not taken on the day of the acceptance or of a recorded confirmation." % ident}[snap]
                self.add("BLOCK", "record", "APPROVAL-SEEN", what,
                         "A snapshot ties an acceptance to the exact content the engineer saw. Taken later, it would tie an earlier acceptance to whatever the record holds now.",
                         "Have the engineer confirm the record as it stands now, then record it in one step: --confirm %s --how \"where the engineer confirmed it\". "
                         "One confirmation covers the whole group, and --confirm all covers every approval that is waiting. Or record a fresh acceptance with --accept." % ident,
                         "final", covers, ident + "s")
            elif text(self.part("snapshot", a).get("basis")) == "confirmation":
                self.add("INFO", "record", "APPROVAL-CONFIRMED", "%s was given on %s. Its snapshot was taken on %s, when the engineer confirmed the record as it then stood (%s)." % (
                    ident, text(a.get("date")), text(a["snapshot"]["taken"]), text(a["confirmed"]["how"])), at="final", item=ident + "c")
        # An approval that is on file but has no valid snapshot is reported once, above, with the way to establish it. Its items
        # are not also reported as if nobody had accepted them.
        pending = {c for a in self.waiting() for c in many(a.get("covers"))}
        open_, reopened = [], {}
        for ident in self.governing():
            state, a, why = self.acceptance(ident)
            if state == "open" and ident in pending:
                continue
            if state == "open":
                open_.append(ident)
            elif state == "reopened":
                reopened.setdefault((text(a.get("id")), tuple(why)), []).append(ident)
        if open_:
            docs = [i for i, _ in self.of("document") if set(self.needs(i)) & set(open_)]
            self.add("BLOCK", "record", "ACCEPT", "No professional acceptance is on record for %s." % names(open_),
                     "The engineer makes each engineering decision, or approves a proposed one, before it is implemented. That obligation is the law's, and it sets no form for the decision. "
                     "What is missing here is the record of it, which is this protocol's evidence. The gate does not say the engineer has not decided. One acceptance can cover a whole group the engineer went through.",
                     "When the engineer has accepted them, record it in one step: --accept all --how \"where the engineer gave it\".", "final", open_ + docs,
                     authority=self.related("This protocol's record of the engineer's decision. No rule prescribes its form.", "decideFirst"))
        for (approval, why), ids in reopened.items():
            docs = [i for i, _ in self.of("document") if set(self.closure(i)) & set(ids)]
            self.add("BLOCK", "record", "STALE", "%s changed after %s. Reopened: %s." % (names(why), approval or "the acceptance", names(ids)),
                     "The acceptance on record covered what the engineer saw then. What rests on the changed item is different now, and no acceptance is on record for it as it stands. Everything else stands.",
                     "Have the engineer look at the reopened items again, then record it in one step: --accept %s --how \"where the engineer gave it\". Nothing else needs to be redone." % " ".join(ids),
                     "final", ids + docs, approval + ":" + ",".join(why),
                     self.related("This protocol's record of the engineer's decision. No rule prescribes its form.", "decideFirst"))

    def findings(self):
        for n, f in enumerate(self.rows("findings"), 1):
            ident = text(f.get("id")) or "finding %d" % n
            if text(f.get("status")).lower() == "closed" or text(f.get("resolution")) or not text(f.get("finding")):
                continue
            affects = many(f.get("affects"))
            if text(f.get("severity")).lower() == "minor":
                self.add("ADVISORY", "record", "FINDING", "%s is open and marked minor: %s" % (ident, text(f["finding"])), "", "Close it when convenient.", "final", affects, ident)
            else:
                self.add("BLOCK", "safety", "FINDING", "%s is open: %s" % (ident, text(f["finding"])),
                         "A material review finding left open means a known question about the design is unanswered.",
                         "Resolve it and record how (resolution), or have the engineer mark it minor with a reason.", "final", affects, ident)

    def documents(self):
        docs = self.of("document")
        sources = {text(s.get("sha256")).lower(): i for i, s in self.of("source") if text(s.get("sha256"))}
        final = [(i, d) for i, d in docs if text(d.get("release") or "final").lower() != "preliminary"]
        prelim = [(i, d) for i, d in docs if text(d.get("release")).lower() == "preliminary"]
        if self.target == "preliminary" and not prelim:
            self.add("BLOCK", "record", "DOC-NONE", "No document is marked for preliminary release.", "The gate checks a named draft.",
                     "Add the draft under documents with release set to preliminary.", "preliminary", item="preliminary")
        for ident, d in prelim if self.target == "preliminary" else []:
            self.file("Draft %s" % ident, d, "DOC-FILE", "preliminary", [ident])
            if d.get("preliminaryNote") is not True:
                self.legal("preliminary", "DOC-PRELIM", "%s is going out as a draft, and nothing confirms it is marked as one." % ident,
                           "A draft that leaves the firm says on its face what it is for and what it is not for.",
                           "Put the note on the sheets, then set preliminaryNote on %s." % ident, "preliminary", [ident], ident, fallback=("ADVISORY", "firm"))
        if not final:
            self.add("BLOCK", "record", "DOC-NONE", "No document is named for final release.", "There is nothing to bring to the engineer for an issuance decision.",
                     "List the documents to be issued under documents.", "final", item="final")
        for ident, d in final:
            self.file("Document %s" % ident, d, "DOC-FILE", "final", [ident])
            twin = sources.get(text(d.get("sha256")).lower())
            from_ = text(d.get("derivedFrom"))
            if twin:
                prior = self.group_of(self.items[twin][1]) == "prior"
                self.legal("ownWork", "DOC-SOURCE", "%s is the same file as %s, a document that came from outside." % (ident, twin),
                           "A seal goes on documents prepared by the engineer or under the engineer's responsible charge. This file was prepared by someone else and is unchanged. "
                           "The engineering may match the proposal in every value. Who prepared the document is a separate matter.",
                           "What the law asks: the issued documents are prepared by you or under your responsible charge%s. How that is done is the firm's choice. "
                           "One way that changes no value: produce the set from the accepted decisions with the drawing kit." % (
                               ", or reused under the successor procedure with your own title block" if prior else ""),
                           "final", [ident, twin], ident, fallback=("REVIEW", "law"))
            elif from_ in self.items and self.items[from_][0] == "source" and self.group_of(self.items[from_][1]) != "prior":
                # Reusing another engineer's sealed sheets is the lawful successor procedure and is handled there. This is about sheets
                # an owner, a contractor or a drafter drew before the engagement.
                what = "%s is an edited copy of %s, which was drawn before the engineer was engaged." % (ident, from_)
                if self.firm("OWN-DOCUMENTS", "off") == "block":
                    self.add("BLOCK", "firm", "OWN-DOCUMENTS", what,
                             "This firm issues documents it produced itself from the accepted decisions. That is the firm's chosen way of meeting the responsible charge "
                             "obligation. It is not the only lawful way, and no statute requires it.",
                             "Produce the set from the accepted decisions with the drawing kit. No value has to change.", "final", [ident, from_], ident,
                             self.related("Firm policy (%s). Not a legal requirement." % (self.policy.get("name") or "policy file"), "ownWork"))
                else:
                    strict = self.state == "MO"
                    self.add("REVIEW", "law", "DOC-SOURCE", what,
                             ("In this state, sealed documents count as prepared under the engineer's supervision when the engineer gave the initial design direction and "
                              "was not employed only to review and approve them. Whether sheets drawn earlier by someone else can meet that is the engineer's call, "
                              "and the text leaves little room." if strict else
                              "Sealed documents are prepared under the engineer's responsible charge. Whether sheets someone else drew earlier can be brought under it "
                              "is not answered by the text on file. It is the engineer's call, and a fair question for the board."),
                             "Record how these sheets came under your responsible charge and were checked. Or produce the set from the accepted decisions, which settles it.",
                             "final", [ident, from_], ident, self.cite("decideFirst" if strict else "ownWork"))
            for i in many(d.get("implements")):
                if i not in self.items:
                    self.add("BLOCK", "record", "DOC-REF", "%s says it implements %s, which is not in the record." % (ident, i),
                             "The document cannot be traced to the decisions behind it.", "Correct the id.", "final", [ident], ident + i)
            if text(d.get("projectFile")):
                self.open_items(ident, text(d["projectFile"]))
            state, a, why = self.acceptance(ident, "release")
            if state == "reopened":
                before = {k for k in a["seen"] if k != ident}
                now = set(self.closure(ident)) - {ident}
                engineering = [w for w in why if w != ident] or sorted(before ^ now)
                self.add("BLOCK", "record", "RELEASE-STALE", "%s changed after %s authorized its release%s." % (
                    ident, text(a.get("id")) or "the engineer", (" (%s changed, added or removed)" % names(engineering)) if engineering else ". The engineering under it did not change"),
                         "The document on record is not the one that was authorized.",
                         "Have the engineer review the document again and record a new release. %s" % (
                             "" if engineering else "This is a document review only. No calculation or decision reopens."), "final", [ident], ident)
        if self.kind == "design" and final and not self.of("decision"):
            self.add("BLOCK", "safety", "DEC-NONE", "Documents are named for release and no engineering decision is on record.",
                     "Sheets in the firm's title block show who drew them. They do not show that anyone engineered what they show.",
                     "Record the basis, the decisions and their support, then have the engineer accept them.", "final", [i for i, _ in final])
        if self.kind == "review":
            law, guide = self.lookup("reviewOnly")
            self.add("INFO", "law", "REVIEW-SCOPE", "Review engagement: the engineer issues their own report and puts no seal on the documents reviewed. The report's conclusions are checked like any other decision.", at="final")
            if guide and not law and guide.get("jurisdiction") == self.state:
                self.add("ADVISORY", "guidance", "REVIEW-USE", "In %s the board has told building officials that a review letter does not replace sealed documents." % self.place["name"],
                         "The report is a legitimate service. It may not be accepted where sealed design documents are required.", "Tell the client what the report can be used for.", "final", authority=self.source_of(guide))
            if final and not self.of("decision"):
                self.add("REVIEW", "safety", "REVIEW-BASIS", "The report has no recorded conclusions or support.",
                         "A sealed opinion rests on something: what was reviewed, by what method, with what result.", "Record each conclusion as a decision with its support.", "final")

    def open_items(self, ident, name):
        """An Oasis-Blueprints project file: no unanswered open item and no blank criterion."""
        try:
            p = load(os.path.join(self.folder, name))
        except (OSError, ValueError):
            return self.add("BLOCK", "record", "DOC-PROJECT", "%s: the project file %s cannot be read." % (ident, name),
                            "The sheets' open items cannot be checked without it.", "Correct the path.", "final", [ident], ident + "p")
        waiting = [text(o.get("title")) or text(o.get("key")) for o in p.get("openItems") or [] if not text(o.get("answer"))]
        waiting += [text(c.get("k")) or "design criterion" for c in p.get("criteria") or [] if isinstance(c, dict) and not text(c.get("v"))]
        if waiting:
            self.add("BLOCK", "record", "DOC-OPEN", "%s: %d open item%s in %s: %s." % (ident, len(waiting), "" if len(waiting) == 1 else "s", name, ", ".join(waiting)),
                     "A sheet with an open item still shows something nobody has decided.", "Close each one with the engineer's decision.", "final", [ident], ident + "o")

    def issued(self):
        at = "issued"
        for ident, d in self.of("document"):
            if text(d.get("release") or "final").lower() == "preliminary":
                continue
            state, a, _ = self.acceptance(ident, "release")
            if state != "accepted":
                self.add("BLOCK", "record", "RELEASE", "No current release authorization from the engineer is on record for %s." % ident,
                         "Issuing a document is a professional act. The archive should show that the engineer authorized this exact document.",
                         "After the engineer decides to issue, record it in one step: --accept %s --how \"where the engineer gave it\"." % ident, at, [ident], ident,
                         self.related("This protocol's archive check. No statute prescribes this record.", "ownWork"))
            s = self.part("sealed", d)
            if not s:
                self.add("BLOCK", "record", "DOC-SEALED", "%s: the signed and sealed file is not on record." % ident,
                         "The archive holds the exact document that was issued.", "Record sealed.date and the sealed file (path or location, with its fingerprint).", at, [ident], ident + "s")
                continue
            if not day(s.get("date")):
                self.add("BLOCK", "record", "DOC-SEALED", "%s: the sealing date is not on record as YYYY-MM-DD." % ident, "Retention runs from it.", "Record sealed.date.", at, [ident], ident + "d")
            same = text(s.get("sha256")).lower() == text(d.get("sha256")).lower() and text(s.get("sha256"))
            if not same and text(s.get("of")).lower() != text(d.get("sha256")).lower():
                self.add("BLOCK", "record", "DOC-SEALED", "%s: the sealed file is not tied to the document that was reviewed." % ident,
                         "A digital signature changes a file's fingerprint, which is expected. The record has to say which reviewed file was signed.",
                         "Set sealed.of to the fingerprint of the reviewed document (%s)." % (text(d.get("sha256"))[:12] or "run --fingerprint first"), at, [ident], ident + "o")
            elif not same:
                self.add("INFO", "record", "DOC-SEALED", "%s: the sealed file has its own fingerprint, as a signed file does, and is tied to the reviewed document. The gate checked the link, not the signature." % ident, at=at, item=ident)
            if text(s.get("path")):
                self.file("Sealed %s" % ident, s, "DOC-SEALED-FILE", at, [ident])
            law, _ = self.lookup("records")
            if day(s.get("date")):
                years = self.setting("retention", "firmYears")
                note = (self.place or {}).get("notFound", {}).get("records")
                self.add("INFO", "law" if law else "firm", "RETAIN", "%s sealed %s. %s %s Nothing is deleted when a minimum runs out." % (
                    ident, s["date"], ("Legal minimum on file: %s" % law["means"]) if law else (note or "No retention rule is on file for %s." % self.state),
                    ("Firm policy: keep %s years." % years) if years else "The firm's own retention period is not set in the policy file."), at=at, item=ident + "r",
                         authority=self.source_of(law) if law else "")

    def summary(self):
        ai = [i for i, t in self.of("tool") if text(t.get("kind")).lower() == "ai"]
        if not self.of("tool"):
            self.add("INFO", "record", "TOOLS", "No software or AI tool is on record. Engineering done without them is checked the same way.", at="final")
        elif ai:
            self.add("INFO", "record", "TOOLS", "AI tools on record: %s. A tool's output is evidence. The acceptance is the engineer's." % names(ai), at="final")

    # -- running it
    def run(self, target="final"):
        """-> (ready, findings active at this target, findings that only matter later)."""
        self.target = target
        self.check()
        cut = ORDER.index(target)
        now = [f for f in self.out if ORDER.index(f["at"]) <= cut]
        later = [f for f in self.out if ORDER.index(f["at"]) > cut and f["level"] in ("BLOCK", "REVIEW")]
        now.sort(key=lambda f: LEVELS.index(f["level"]))
        ready = not any(f["level"] in ("BLOCK", "REVIEW") for f in now)
        return ready, now, later

    def fingerprint(self):
        """Fill blank file fingerprints. -> what was filled in.

        It never takes an approval's snapshot. A snapshot is evidence of what the engineer saw, so it is written only in the
        step that records the acceptance (`accept`) or the engineer's confirmation of the current record (`confirm`). An
        approval dated this morning gets no snapshot of the record as it stands this afternoon."""
        done = []
        for kind in ("source", "calc", "document"):
            for ident, x in self.of(kind, live=False):
                spots = [x] + ([x["sealed"]] if isinstance(x.get("sealed"), dict) else [])
                for spot in spots:
                    path = os.path.join(self.folder, text(spot.get("path")))
                    if text(spot.get("path")) and not text(spot.get("sha256")) and os.path.isfile(path):
                        spot["sha256"] = sha256(path)
                        done.append(text(spot["path"]))
        return done

    def waiting(self):
        """The approvals on file that count as the engineer's and have no valid snapshot."""
        return [a for a in self.rows("approvals") if not self.approval_fault(a) and self.snapshot_fault(a)]

    def snapshot(self, ids):
        seen = {}
        for c in ids:
            for i in self.closure(c):
                seen[i] = self.digest(i)
        return seen

    def accept(self, ids, how):
        """Record an acceptance the engineer gave, with its snapshot, in one step. -> (the approval, '') or (None, why not).

        The gate records it. It does not witness it: `how` says where the engineer gave it."""
        name = text(self.engineer.get("name"))
        if not name or self.machine(name):
            return None, "The record does not name a licensed engineer in charge, so there is nobody to record an acceptance for."
        if not text(how):
            return None, "Say where the engineer gave this acceptance with --how (a message, a signed sheet, a commit, a meeting note)."
        if [i.lower() for i in ids] == ["all"]:
            ids = [i for i in self.governing() if self.acceptance(i)[0] != "accepted"]
            if not ids:
                return None, "Nothing is open. Every governing input and decision already has a current acceptance."
        missing = [i for i in ids if i not in self.items]
        if missing:
            return None, "Not in the record: %s." % names(missing)
        kinds = {self.items[i][0] for i in ids}
        if kinds == {"document"}:
            kind = "release"
            blank = [i for i in ids if not text(self.items[i][1].get("sha256"))]
            if blank:
                return None, "%s has no fingerprint yet, so there is no exact file to release. Run --fingerprint first." % names(blank)
        elif kinds <= {"input", "decision"}:
            kind = "acceptance"
            undecided = [i for i in ids if self.items[i][0] == "decision" and not text(self.items[i][1].get("selected"))]
            if undecided:
                return None, "%s has no selection yet, so there is nothing to accept." % names(undecided)
        else:
            return None, "One acceptance covers inputs and decisions, or documents for release. Record the two separately."
        if not isinstance(self.r.get("approvals"), list):
            self.r["approvals"] = []
        taken = {text(a.get("id")) for a in self.rows("approvals")}
        approval = {"id": next("A%d" % n for n in range(1, len(taken) + 2) if "A%d" % n not in taken), "type": kind, "by": name,
                    "date": str(self.today), "how": text(how), "covers": list(ids), "seen": self.snapshot(ids),
                    "snapshot": {"taken": str(self.today), "basis": "acceptance"}}
        self.r["approvals"].append(approval)
        return approval, ""

    def confirm(self, ids, how):
        """Record the engineer's confirmation of the record as it stands for approvals that have no valid snapshot, and take
        their snapshots, in one step. -> (the approvals, '') or (None, why not). Nothing is written unless all of them can be.

        This is the only way an approval already on file gets a snapshot, whether it is dated today or last month. An
        approval that has its snapshot is never touched: if the engineering changed since, that takes a new acceptance."""
        if not text(how):
            return None, "Say where the engineer confirmed the record as it stands with --how (a message, a signed sheet, a commit, a meeting note)."
        rows = {text(a.get("id")): a for a in self.rows("approvals")}
        if [i.lower() for i in ids] == ["all"]:
            chosen = self.waiting()
            if not chosen:
                return None, "Nothing is waiting. Every approval the gate counts already has its snapshot."
        else:
            missing = [i for i in ids if i not in rows]
            if missing:
                return None, "No approval on file with this id: %s." % names(missing)
            chosen = [rows[i] for i in ids]
        for a in chosen:
            ident, covers = text(a.get("id")) or "?", many(a.get("covers"))
            fault = self.approval_fault(a)
            if fault:
                return None, "%s cannot be confirmed: %s" % (ident, fault)
            if not self.snapshot_fault(a):
                return None, ("%s already has its snapshot, taken on %s. It is never changed. If the engineering changed since, "
                              "record a new acceptance with --accept." % (ident, text(self.part("snapshot", a).get("taken"))))
            gone = [c for c in covers if c not in self.items]
            if gone or not covers:
                return None, "%s covers %s, so there is nothing definite to confirm." % (ident, ("items that are not in the record: " + names(gone)) if gone else "nothing")
            undecided = [c for c in covers if self.items[c][0] == "decision" and not text(self.items[c][1].get("selected"))]
            if undecided:
                return None, "%s has no selection yet, so there is nothing to confirm." % names(undecided)
            blank = [c for c in covers if self.items[c][0] == "document" and not text(self.items[c][1].get("sha256"))]
            if blank:
                return None, "%s has no fingerprint yet, so there is no exact file to confirm. Run --fingerprint first." % names(blank)
        for a in chosen:
            a["confirmed"] = {"date": str(self.today), "how": text(how)}
            a["seen"], a["snapshot"] = self.snapshot(many(a.get("covers"))), {"taken": str(self.today), "basis": "confirmation"}
        return chosen, ""

    def manifest(self):
        """What the archive holds for this job: every file with its fingerprint, and what stands behind each issued document."""
        def entry(i, x):
            return {k: v for k, v in (("id", i), ("path", x.get("path")), ("location", x.get("location")), ("sha256", x.get("sha256"))) if v}
        return {"schema": "responsible-charge-manifest/2.0", "project": self.part("project"), "engineer": text(self.engineer.get("name")),
                "sources": [dict(entry(i, s), kind=s.get("kind"), use=self.use_of(s)) for i, s in self.of("source", live=False)],
                "basis": [{"id": i, "name": x.get("name"), "value": x.get("value"), "basis": x.get("basis"), "state": self.acceptance(i)[0]} for i, x in self.of("input")],
                "calculations": [entry(i, c) for i, c in self.of("calc", live=False)],
                "decisions": [{"id": i, "component": d.get("component"), "selected": d.get("selected"), "state": self.acceptance(i)[0]} for i, d in self.of("decision")],
                "findings": self.rows("findings"),
                "approvals": [{k: a.get(k) for k in ("id", "type", "by", "date", "how", "covers")} for a in self.rows("approvals")],
                "documents": [dict(entry(i, d), status=d.get("status"), release=d.get("release") or "final", revision=d.get("revision"), sealed=d.get("sealed"),
                                   implements=self.needs(i)) for i, d in self.of("document", live=False)],
                "revisions": self.rows("revisions")}

    def notice(self, ident):
        if ident not in self.items or self.items[ident][0] != "source":
            return "There is no source %s in the record." % ident
        s, p, e, proj = self.items[ident][1], self.part("prior", self.items[ident][1]), self.engineer, self.part("project")
        law = self.lookup("priorNotice")[0]
        return "\n".join([
            "DRAFT. Not sent. Review it, then have it sent by someone authorized, by a method you can prove.", "",
            "To: %s" % (text(p.get("name")) or "[the earlier engineer, or their successors or assigns]"),
            "Re: %s %s, %s" % (text(proj.get("number")), text(proj.get("title")), text(proj.get("jurisdiction")) or self.state), "",
            "I have been engaged by the owner to provide engineering services for this project. Your documents identified as "
            "\"%s\" were given to me by the owner. I intend to use them in my own work for the project and to issue my own "
            "signed and sealed documents, for which I will take full professional responsibility." % (text(s.get("title")) or text(s.get("path")) or ident), "",
            "This letter is to notify you. It does not ask you to review or approve my work. Please contact me if you have information about the "
            "design that I should know.", "",
            "%s, license %s %s" % (text(e.get("name")), text(e.get("licenseState")), text(e.get("licenseNumber"))), "",
            "Basis for this notice: %s" % (self.source_of(law) if law else "courtesy. No rule on file for %s requires it." % (self.state or "this state"))])


def policy_line(using):
    return "Policy: %s (%s)%s" % (using["name"], using["source"], ". The policy.json beside the record was not used." if using.get("setAside") else "")


def render(job, target, ready, now, later, using=None):
    p = job.part("project")
    head = " · ".join(x for x in ("%s %s" % (text(p.get("number")), text(p.get("title"))), (job.place or {}).get("name", job.state),
                                 ENGAGEMENTS.get(job.kind, ""), "target: %s" % TARGETS[target].lower()) if x.strip())
    out = [head] + ([policy_line(using)] if using else []) + [""]
    for f in now:
        out.append("%-8s %s%s" % (f["level"], "[%s] " % f["origin"] if f["level"] != "INFO" else "", f["what"]))
        for label, key in (("Why", "why"), ("Authority", "authority"), ("Fix", "fix"), ("Note", "note")):
            if f.get(key) and (f["level"] != "INFO" or key == "authority"):
                out.append("         %s: %s" % (label, f[key]))
        if f["scope"] and f["level"] in ("BLOCK", "REVIEW"):
            out.append("         Affects: %s" % names(f["scope"]))
    count = {level: sum(1 for f in now if f["level"] == level) for level in LEVELS}
    out += ["", "%d to resolve, %d for the engineer to answer, %d suggestions." % (count["BLOCK"], count["REVIEW"], count["ADVISORY"])]
    if later:
        out.append("Not needed yet, will be at a later step: %s." % "; ".join(sorted({"%s (%s)" % (f["code"], f["at"]) for f in later})))
    if ready:
        out += ["", DONE[target]]
    out.append(LIMIT)
    return "\n".join(out)


def rules_page(rules):
    """The rules as a Markdown page. references/rules.md is this text, so there is one copy to keep current."""
    types = rules["authorityTypes"]
    out = ["# What the rules say", ""]
    for line in rules["intro"]:
        out += [line, ""]
    out += ["| In the gate | Means |", "|---|---|",
            "| Stops as law | A statute, rule, adopted code or contract that applies and is not met |",
            "| Stops as record | A binding text sets the obligation and no form for meeting it. The gate cannot see whether it was met. It stops when this protocol's record of it is missing, labels the stop record, and names the text |",
            "| Question | A binding text whose application to the job is the engineer's call |",
            "| Advice | Guidance, an ethics opinion, a model rule, or a binding text the gate cannot check |",
            "| Information | Context the gate shows and never acts on |", ""]
    act = {"block": "Stops as law", "record": "Stops as record", "review": "Question", "advisory": "Advice", "info": "Information"}
    for place in rules["jurisdictions"]:
        mine = [x for x in rules["rules"] if x["jurisdiction"] == place["id"]]
        out += ["## %s" % place["name"], "", place["summary"], "", "%s. %s Last read %s." % (place["board"], place["edition"], place["checked"]), "",
                "| Id | Requirement | What the source says | Kind and source | In the gate |", "|---|---|---|---|---|"]
        for key, asks in rules["requirements"].items():
            for x in [m for m in mine if m["requirement"] == key]:
                notes = " ".join(n for n in (("Applies: " + x["appliesWhen"]) if x["appliesWhen"] else "", ("Exception: " + x["exceptions"]) if x["exceptions"] else "",
                                             ("Limit: " + x["limits"]) if x["limits"] else "") if n)
                out.append("| `%s` | %s | %s%s | %s%s: [%s](%s)%s | %s |" % (
                    x["id"], asks, x["means"], (" *" + notes + "*") if notes else "", types[x["authority"]]["label"],
                    "" if types[x["authority"]]["binding"] else " (not law)", x["cite"], x["url"], (". " + x["effective"]) if x["effective"] else "",
                    act[x["enforcement"]] if types[x["authority"]]["binding"] or x["enforcement"] == "info" else "Advice"))
            if key in place.get("notFound", {}):
                out.append("| | %s | %s | None found | |" % (asks, place["notFound"][key]))
        out.append("")
        if place.get("open"):
            out += ["**Open questions:**", ""] + ["- %s" % q for q in place["open"]] + [""]
        if place.get("notChecked"):
            out += ["**Not checked:** %s." % "; ".join(place["notChecked"]), ""]
        if place.get("ask"):
            out += ["**To get the board's own answer:** %s" % place["ask"], ""]
    out += ["## A state that is not here", "",
            "A job in a state with no rules above can still go ahead. The engineer reads that board's rules on responsible charge, sealing and "
            "successor engineers, and lists what was read in the job's record under `jurisdictionReview`. The gate then runs its own checks and "
            "cites no law for that state.", "",
            "## Add or update a state", "",
            "Edit `assets/rules.json`. Give each rule its kind of authority, its citation and link, the date you read it, and what the gate should do "
            "with it. Only a statute, rule, adopted code or contract may be set to stop the gate. Then rebuild this page:", "",
            "```bash", "python scripts/gate.py --rules references/rules.md", "```", "",
            "The gate asks the engineer to confirm the current text when a state's rules were last read more than a year ago.", ""]
    return "\n".join(out)


def check_rules(rules):
    """Guidance marked as a stop is a data error. It is turned back into advice and reported."""
    wrong = []
    for x in rules.get("rules", []):
        if x.get("enforcement") in ("block", "record") and not rules.get("authorityTypes", {}).get(x.get("authority"), {}).get("binding"):
            x["enforcement"] = "advisory"
            wrong.append(x.get("id", "?"))
    return wrong


def migrate(old):
    """A version 0.1 record -> a 2.0 record. Everything is kept. Nothing is turned into an acceptance."""
    def get(d, k):
        return d.get(k) if isinstance(d, dict) else None
    c, g, q, s = (old.get(k) if isinstance(old.get(k), dict) else {} for k in ("clientSet", "engagement", "qc", "sheets"))
    sealed = c.get("sealedByEngineer") is True
    new = {"schema": SCHEMA, "migratedFrom": text(old.get("schema")) or "responsible-charge/0.1",
           "project": old.get("project") or {}, "engineer": old.get("engineer") or {},
           "engagement": {"type": "design" if text(g.get("scope")).lower() == "design" else text(g.get("scope")), "signed": g.get("signed", ""),
                          "clientContact": g.get("clientContact", ""), "authorityToChange": g.get("authorityToChange"),
                          "aiDisclosure": g.get("aiDisclosure", ""), "clientRepresentsRights": True if c.get("permissionToUse") is True else None},
           "sources": [], "inputs": [], "calcs": [], "decisions": [], "tools": [], "findings": [], "approvals": [], "documents": [], "reviews": []}
    for n, f in enumerate(c.get("files") or [], 1):
        if isinstance(f, dict) and text(f.get("path")):
            src = {"id": "S%d" % n, "path": f["path"], "sha256": f.get("sha256", ""), "title": "Client's set",
                   "kind": "sealed-engineering" if sealed else "unknown", "preparedBy": c.get("preparedBy", ""),
                   "aiAssisted": bool(text(c.get("aiTools"))) or None, "received": c.get("received", "")}
            if sealed:
                prior = c.get("priorEngineer") if isinstance(c.get("priorEngineer"), dict) else {}
                src["prior"] = {"name": prior.get("name", ""), "sealed": True, "notified": prior.get("notified", ""), "how": prior.get("how", "")}
            new["sources"].append(src)
    for n, b in enumerate(old.get("basis") or [], 1):
        if isinstance(b, dict):
            new["inputs"].append({"id": "I%d" % n, "topic": b.get("topic", ""), "name": b.get("topic", ""), "value": b.get("value", ""),
                                  "basis": b.get("source", ""), "legacy": {"by": b.get("by", ""), "date": b.get("date", "")}})
    for x in old.get("calcs") or []:
        if isinstance(x, dict):
            calc = {"id": x.get("id", ""), "covers": x.get("covers", ""), "method": x.get("method", ""), "path": x.get("path", ""), "sha256": x.get("sha256", ""),
                    "inputs": [i["id"] for i in new["inputs"]]}
            if text(x.get("crossCheck")):
                calc["legacy"] = {"crossCheck": x["crossCheck"]}
            new["calcs"].append(calc)
    first = get((new["sources"] or [None])[0], "id")
    for x in old.get("decisions") or []:
        if not isinstance(x, dict):
            continue
        d = {"id": x.get("id", ""), "topic": x.get("topic", ""), "component": TOPICS.get(text(x.get("topic")), x.get("topic", "")),
             "selected": x.get("decision", ""), "alternatives": x.get("alternatives", ""), "rationale": x.get("why", ""),
             "calcs": many(x.get("calc")), "basis": [i["id"] for i in new["inputs"]], "legacy": {"by": x.get("by", ""), "date": x.get("date", ""), "result": x.get("result", "")}}
        if text(x.get("clientValue")):
            d["proposed"] = {"value": x["clientValue"], "from": first or ""}
        if text(x.get("result")) == "same":
            d["outcome"] = "retained"
        for key in ("noCalc", "notApplicable"):
            if text(x.get(key)):
                d["noCalc"] = x[key]
        new["decisions"].append(d)
    for n, a in enumerate(old.get("ai") or [], 1):
        if isinstance(a, dict):
            new["tools"].append({"id": "T%d" % n, "kind": "ai", "tool": a.get("tool", ""), "usedFor": a.get("usedFor", ""), "tier": "routine",
                                 "legacy": {"verifiedHow": a.get("verifiedHow", "")}})
    for n, f in enumerate(q.get("findings") or [], 1):
        if isinstance(f, dict) and text(f.get("finding")):
            new["findings"].append({"id": "F%d" % n, "finding": f["finding"], "severity": "material", "resolution": f.get("closed", ""),
                                    "status": "closed" if text(f.get("closed")) else "open"})
    for n, f in enumerate(s.get("files") or [], 1):
        if isinstance(f, dict) and text(f.get("path")):
            doc = {"id": "DOC%d" % n, "path": f["path"], "sha256": f.get("sha256", ""), "kind": "drawings", "status": "reviewed" if text(q.get("by")) else "draft", "release": "final"}
            if text(s.get("projectFile")):
                doc["projectFile"] = s["projectFile"]
            new["documents"].append(doc)
    if q:
        new["legacy"] = {"qc": {k: q.get(k) for k in ("by", "date", "soloReason", "explained") if q.get(k)}, "sheetsDrawn": s.get("drawn", "")}
    carried = sum(1 for x in new["inputs"] + new["decisions"] if text(get(x.get("legacy"), "by")))
    notes = ["Kept: %d sources, %d inputs, %d calculations, %d decisions, %d documents." % tuple(len(new[k]) for k in ("sources", "inputs", "calcs", "decisions", "documents")),
             "%d items carried a name and date in the old record. They are kept under legacy as history. They are NOT acceptances in 2.0." % carried,
             "To finish: have the engineer accept the inputs and decisions (one approval can list them all), set each source's kind, then run --fingerprint."]
    return new, notes


class PolicyError(Exception):
    """A policy file that was asked for, or found beside the record, cannot be used."""


def policy_fault(policy):
    """Why a policy file cannot be used, or ''. A setting the gate would silently ignore is a fault, not a default."""
    if not isinstance(policy, dict):
        return "it is not a JSON object."
    schema = text(policy.get("schema"))
    if schema and not schema.startswith("responsible-charge-policy/2."):
        return "its schema is \"%s\". This gate reads responsible-charge-policy/2.0." % schema
    for key in ("firm", "verification", "ai", "requirements", "retention"):
        if policy.get(key) is not None and not isinstance(policy[key], dict):
            return "\"%s\" has to be an object." % key
    for key in ("engineers", "tools"):
        if policy.get(key) is not None and not isinstance(policy[key], list):
            return "\"%s\" has to be a list." % key
    for code, level in (policy.get("requirements") or {}).items():
        if code not in FIRM_CODES:
            return "requirements names \"%s\", which is not one of the firm's requirements (%s)." % (code, ", ".join(FIRM_CODES))
        if text(level).lower() not in FIRM_LEVELS:
            return "requirements.%s is \"%s\". Use %s." % (code, text(level), ", ".join(FIRM_LEVELS))
    for risk, value in (policy.get("verification") or {}).items():
        if risk not in RISKS or text(value).lower() not in ("required", "recommended", "none"):
            return "verification.%s is \"%s\". Use required, recommended or none for routine, standard and critical." % (risk, text(value))
    ai = policy.get("ai") or {}
    if ai.get("levels") is not None and not (isinstance(ai["levels"], list) and ai["levels"]):
        return "ai.levels has to be a list of reasoning levels, lowest first."
    ladder = [text(x).lower() for x in ai.get("levels") or ["minimal", "low", "medium", "high", "xhigh", "max"]]
    if ai.get("minimumReasoning") is not None and text(ai["minimumReasoning"]).lower() not in ladder:
        return "ai.minimumReasoning is \"%s\", which is not in ai.levels (%s)." % (text(ai["minimumReasoning"]), ", ".join(ladder))
    if ai.get("critical") is not None and text(ai["critical"]).lower() not in ladder + ["highest-practical"]:
        return "ai.critical is \"%s\". Use highest-practical or one of ai.levels (%s)." % (text(ai["critical"]), ", ".join(ladder))
    return ""


def find_policy(named, folder, env=None):
    """-> (the policy, how it was chosen: name, source, path).

    Looked for in this order: --policy, the file named by RESPONSIBLE_CHARGE_POLICY, policy.json beside the record, the
    default shipped with the skill. A file that was asked for and is missing, unreadable or invalid raises PolicyError, and
    so does a policy.json beside the record that cannot be used. Only when nothing was asked for and nothing is beside the
    record does the gate use the default, and the result says so."""
    env = os.environ if env is None else env
    central, beside = text(env.get(POLICY_ENV)), os.path.join(folder, "policy.json")
    if named:
        path, source = named, "--policy"
    elif central:
        path, source = central, POLICY_ENV
    elif os.path.isfile(beside):
        path, source = beside, "policy.json beside the record"
    else:
        path, source = os.path.join(ASSETS, "policy.json"), "default"
    where = "%s (%s)" % (path, source)
    if not os.path.isfile(path):
        raise PolicyError("The policy file %s is not there. Nothing was checked: the gate does not fall back to the default policy when one was asked for." % where)
    try:
        policy = load(path)
    except (OSError, ValueError) as e:
        raise PolicyError("The policy file %s cannot be read: %s. Nothing was checked." % (where, e))
    fault = policy_fault(policy)
    if fault:
        raise PolicyError("The policy file %s cannot be used: %s Nothing was checked." % (where, fault))
    using = {"name": text(policy.get("name")) or "unnamed (%s)" % os.path.basename(path), "source": source, "path": os.path.abspath(path)}
    if source in ("--policy", POLICY_ENV) and os.path.isfile(beside) and not os.path.samefile(path, beside):
        using["setAside"] = os.path.abspath(beside)
    return policy, using


def main():
    ap = argparse.ArgumentParser(description="Check a responsible charge record. The gate assists the engineer. It decides nothing.")
    ap.add_argument("record", nargs="?", help="the job's record (JSON)")
    ap.add_argument("--target", choices=ORDER, default="final", help="check for this step (default: final)")
    ap.add_argument("--fingerprint", action="store_true", help="fill in blank file fingerprints in the record first (never an approval's snapshot)")
    ap.add_argument("--accept", nargs="+", metavar="ID", help="record an acceptance the engineer gave, with its snapshot: ids, or all; document ids record a release")
    ap.add_argument("--confirm", nargs="+", metavar="APPROVAL", help="for an approval on file with no snapshot: record the engineer's confirmation of the record as it stands, with its snapshot: approval ids, or all")
    ap.add_argument("--how", help="with --accept or --confirm: where the engineer gave it")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    ap.add_argument("--policy", metavar="FILE", help="the firm's policy file. Without it: the file named by %s, else policy.json beside the record, else the default shipped. A file that was asked for and cannot be used stops the run" % POLICY_ENV)
    ap.add_argument("--affected", metavar="ID", help="list what rests on this item")
    ap.add_argument("--notice", metavar="ID", help="draft the notice to the engineer who prepared this source")
    ap.add_argument("--manifest", action="store_true", help="print the archive manifest")
    ap.add_argument("--new", metavar="FILE", help="start a record from the template")
    ap.add_argument("--type", choices=list(ENGAGEMENTS), default="design", help="with --new: the engagement type")
    ap.add_argument("--migrate", metavar="FILE", help="convert a version 0.1 record")
    ap.add_argument("--out", metavar="FILE", help="with --migrate: where to write the 2.0 record")
    ap.add_argument("--rules", metavar="FILE", help="write the rules page (Markdown); - prints it")
    ap.add_argument("--today", help="check as of this date (YYYY-MM-DD)")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rules = load(os.path.join(ASSETS, "rules.json"))
    wrong = check_rules(rules)

    def write(path, value):
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False) + "\n")

    if a.rules:
        if a.rules == "-":
            return print(rules_page(rules), end="")
        write(a.rules, rules_page(rules))
        return print("Wrote %s" % a.rules)
    if a.new:
        if os.path.exists(a.new):
            sys.exit("%s is already there." % a.new)
        blank = load(os.path.join(ASSETS, "record.template.json"))
        blank["engagement"]["type"] = a.type
        write(a.new, blank)
        return print("Started %s. Fill in what you know, then run: python gate.py %s --target intake" % (a.new, a.new))
    if a.migrate:
        try:
            old = load(a.migrate)
            assert isinstance(old, dict)
        except (OSError, ValueError, AssertionError) as e:
            sys.exit("The record cannot be read: %s" % (e or "it is not a JSON object"))
        if text(old.get("schema")) == SCHEMA:
            sys.exit("%s is already a 2.0 record." % a.migrate)
        new, notes = migrate(old)
        if a.out:
            if os.path.exists(a.out):
                sys.exit("%s is already there." % a.out)
            write(a.out, new)
            notes.append("Wrote %s. The old record was not changed." % a.out)
        else:
            print(json.dumps(new, indent=2, ensure_ascii=False))
        return print("\n".join(notes), file=sys.stderr if not a.out else sys.stdout)
    if not a.record:
        ap.error("name a record, or use --new")
    today = day(a.today) if a.today else datetime.date.today()
    if not today:
        ap.error("--today has to be YYYY-MM-DD")
    try:
        record = load(a.record)
        assert isinstance(record, dict)
    except (OSError, ValueError, AssertionError) as e:
        sys.exit("The record cannot be read: %s" % (e or "it is not a JSON object"))
    if text(record.get("schema")).endswith("/0.1") or ("clientSet" in record and "sources" not in record):
        print("This is a version 0.1 record. Convert it first: python gate.py --migrate %s --out new.json" % a.record)
        sys.exit(2)
    folder = os.path.dirname(os.path.abspath(a.record))
    try:
        policy, using = find_policy(a.policy, folder)
    except PolicyError as e:
        sys.exit(str(e))
    job = Gate(record, folder, rules, policy, today)
    if a.affected:
        if a.affected not in job.items:
            sys.exit("There is no item %s in the record." % a.affected)
        hit = job.dependents(a.affected)
        return print("A change to %s reopens: %s.\nEverything else stands." % (a.affected, names(hit)) if hit else "Nothing rests on %s." % a.affected)
    if a.notice:
        return print(job.notice(a.notice))
    if a.manifest:
        return print(json.dumps(job.manifest(), indent=2, ensure_ascii=False))
    if a.accept:
        if a.today:
            sys.exit("--accept records an acceptance on the actual date. Leave --today out.")
        if a.confirm:
            sys.exit("Use --accept for a new acceptance or --confirm for an approval already on file, one at a time.")
        job.fingerprint()
        approval, problem = job.accept(a.accept, a.how)
        if problem:
            sys.exit(problem)
        write(a.record, record)
        return print("Recorded %s: %s by %s on %s, covering %s.\nAs given: %s\nThe gate recorded this. It did not witness it." % (
            approval["id"], approval["type"], approval["by"], approval["date"], names(approval["covers"]), approval["how"]))
    if a.confirm:
        if a.today:
            sys.exit("--confirm records a confirmation on the actual date. Leave --today out.")
        job.fingerprint()
        confirmed, problem = job.confirm(a.confirm, a.how)
        if problem:
            sys.exit(problem)
        write(a.record, record)
        return print("Confirmed %s as the record stands on %s. Each keeps its own date.\nAs given: %s\nThe gate recorded this. It did not witness it." % (
            names([text(x.get("id")) or "?" for x in confirmed]), today, text(a.how)))
    done = []
    if a.fingerprint:
        done = job.fingerprint()
        if done:
            write(a.record, record)
    ready, now, later = job.run(a.target)
    if wrong:
        now.append({"level": "ADVISORY", "origin": "record", "code": "RULES-DATA", "item": "", "scope": [], "at": "intake", "authority": "",
                    "what": "The rules file marks guidance as a requirement (%s). The gate treats it as advice." % names(wrong),
                    "why": "Only a statute, a rule, an adopted code or a contract can stop the gate as law.", "fix": "Correct assets/rules.json."})
    if a.json:
        print(json.dumps({"schema": "responsible-charge-report/2.0", "project": job.part("project"), "state": job.state, "engagement": job.kind,
                          "policy": using,
                          "target": a.target, "ready": ready, "statement": DONE[a.target] if ready else "", "limit": LIMIT,
                          "counts": {level.lower(): sum(1 for f in now if f["level"] == level) for level in LEVELS},
                          "findings": now, "later": later,
                          "items": {i: job.acceptance(i)[0] for i, (k, x) in job.items.items()
                                    if k in ("input", "decision") and text(x.get("topic")).lower() != "intent"}}, indent=2, ensure_ascii=False))
    else:
        if a.fingerprint:
            print("Fingerprinted: %s" % (", ".join(done) or "nothing new"))
            waiting = [text(x.get("id")) or "?" for x in job.waiting()]
            if waiting:
                print("No snapshot for %s. --fingerprint never takes one. Use --confirm when the engineer has confirmed the record as it stands, or --accept for a new acceptance." % names(waiting))
            print()
        print(render(job, a.target, ready, now, later, using))
    sys.exit(0 if ready else 2)


if __name__ == "__main__":
    main()
