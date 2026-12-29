#!/usr/bin/env python3
# Oasis-Blueprints · https://github.com/oasiseng/Oasis-Blueprints · MIT License, Copyright (c) 2026 Oasis Engineering, LLC
"""gate.py - is this job ready for the engineer to decide on the seal?

    python gate.py --new record.json              # start a record from the template
    python gate.py record.json                    # where the job stands, stage by stage
    python gate.py record.json --stage take       # stop after one stage: take, draw or seal
    python gate.py record.json --fingerprint      # fill in the blank sha256 fields, then check
    python gate.py --rules rules.md               # write the rules page (references/rules.md is this output)

Three stages, in order. A stage is looked at only when the ones before it are ready.
  take   the engineer can take this job, and it is set up as design work
  draw   the engineer's own basis, decisions and calculations are in place, so the sheets can be drawn
  seal   the sheets were checked and have not changed since, so the engineer can decide

Exit code 0: ready. 2: something is open. 1: the record cannot be read.
Standard library only, no network. It writes a file only with --new or --rules, and changes one only with --fingerprint.

It checks that the record is complete and in order. It cannot tell whether the record is true or the design is
adequate, and it never calls a set approved or sealed. That decision is the engineer's.
"""
import argparse, datetime, hashlib, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
STAGES = {"take": "Take the job", "draw": "Draw the sheets", "seal": "Engineer decides on the seal"}
BASIS = {"code": "code and criteria", "loads": "loads", "ground": "ground", "existing": "existing conditions", "materials": "materials"}
DECISIONS = {"gravity": "gravity load path", "lateral": "lateral and uplift system", "members": "members",
             "connections": "connections", "foundation": "foundation"}
RESULTS = ("same", "changed", "added", "removed")
STALE_DAYS = 365     # rules older than this have to be read again before the gate relies on them
# Two tripwires on the wording: a source that is the client's own engineering, and a reason that leans on it. They catch
# the common phrasings and nothing more.
THEIRS = r"\b(?:client|owner|homeowner|contractor|builder)(?:'s|s')?\b"
WORK = r"\b(?:set|plans?|drawings?|sheets?|calcs?|calculations?|submittal)\b"
FROM_THEIR_SET = re.compile(THEIRS + r"[^.;,]{0,40}" + WORK + r"|\b(?:submitted|incoming)\b[^.;,]{0,25}" + WORK, re.I)
LEANS_ON_THEM = re.compile(r"\b(?:match(?:es|ed|ing)?|same as|agrees? with|consistent with|as shown (?:on|in|by)|taken from|copied from)\b[^.;]{0,20}"
                           + THEIRS + r"|\bper\b[^.;]{0,20}" + THEIRS + r"[^.;,]{0,15}" + WORK, re.I)
NOTHING = {"none", "n/a", "na", "no", "-", "no alternatives", "none considered"}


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


class Gate:
    def __init__(self, record, folder, rules, today):
        self.r, self.folder, self.today = record, folder, today
        self.packs = {p["id"]: p for p in rules["packs"]}
        self.state = text(self.part("project").get("state")).upper()
        self.pack = self.packs.get(self.state) if self.state != "US" else None
        self.found = {s: [] for s in STAGES}
        self.stage = "take"

    # -- reporting
    def part(self, name):
        value = self.r.get(name)
        return value if isinstance(value, dict) else {}

    def rows(self, name, inside=None):
        value = (self.part(inside) if inside else self.r).get(name)
        return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []

    def stop(self, message, key=None):
        self.found[self.stage].append(("STOP", message, self.source(key) if key else "This protocol's own step, not a rule."))

    def note(self, message):
        self.found[self.stage].append(("NOTE", message, ""))

    def source(self, key):
        """Where a requirement comes from: this state's text, else national guidance, else a state that does ask for it."""
        def cited(pack):
            hit = ((pack or {}).get("rules") or {}).get(key)
            return "%s %s" % (hit[0]["cite"], hit[0]["url"]) if hit else ""
        if cited(self.pack):
            return cited(self.pack)
        if cited(self.packs.get("US")):
            return "National guidance, not this state's law: " + cited(self.packs["US"])
        other = next((p for p in self.packs.values() if cited(p)), None)
        here = (self.pack or {}).get("name", "this state")
        return "No source on file for %s. %s asks for it: %s" % (here, other["name"], cited(other)) if other else "This protocol's own step, not a rule."

    def need(self, where, item, fields, key=None):
        """Stop once for all the blank fields of one item. -> True when none is blank."""
        blank = [f for f in fields if not text(item.get(f))]
        if blank:
            self.stop("%s: fill in %s." % (where, ", ".join(blank)), key)
        return not blank

    def need_date(self, where, value, key=None):
        d = day(value)
        if not d:
            self.stop("%s: give the date as YYYY-MM-DD." % where, key)
        return d

    def need_files(self, where, files, key=None):
        files = [f for f in files if text(f.get("path"))]
        if not files:
            self.stop("%s: name the files." % where, key)
        for f in files:
            path = os.path.join(self.folder, text(f["path"]))
            if not os.path.isfile(path):
                self.stop("%s: %s is not there." % (where, f["path"]), key)
            elif not text(f.get("sha256")):
                self.stop("%s: %s has no fingerprint yet. Run --fingerprint." % (where, f["path"]), key)
            elif text(f["sha256"]).lower() != sha256(path):
                self.stop("%s: %s changed after it was recorded. If the change is meant, clear its sha256, run "
                          "--fingerprint and repeat the check." % (where, f["path"]), key)

    def need_engineer(self, where, item, key):
        name = text(self.part("engineer").get("name"))
        if text(item.get("by")) and text(item["by"]).casefold() != name.casefold():
            self.stop("%s: decided by %s. It has to be the engineer in charge, %s." % (where, item["by"], name or "not named yet"), key)

    # -- stage 1
    def take(self):
        e, c, g = self.part("engineer"), self.part("clientSet"), self.part("engagement")
        if not self.state:
            self.stop("Name the project's state.")
        elif not self.pack:
            self.stop("There are no rules on file for %s. Read that board's rules on responsible charge and sealing, add them to "
                      "assets/rules.json, then run this again." % self.state)
        else:
            checked = day(self.pack.get("checked"))
            if not checked or (self.today - checked).days > STALE_DAYS:
                self.stop("The %s rules were last read on %s. Read them again and update assets/rules.json." % (self.pack["name"], checked))
        self.need("Engineer", e, ("name", "licenseNumber"), "license")
        if self.pack and text(e.get("licenseState")).upper() != self.state:
            self.stop("The license is for %s and the project is in %s." % (text(e.get("licenseState")) or "a blank state", self.state), "license")
        expires = self.need_date("License expiry", e.get("licenseExpires"), "license")
        if expires and expires < self.today:
            self.stop("The license expired on %s." % expires, "license")
        if "firmRegistration" in (self.pack or {}).get("requires", ()):
            self.need("Engineer", e, ("firmRegistration",), "license")
        self.need("Engineer", e, ("competence",), "competence")

        self.need("Client's set", c, ("preparedBy",))
        self.need_date("Client's set, received", c.get("received"))
        self.need_files("Client's set", self.rows("files", "clientSet"))
        if c.get("permissionToUse") is not True:
            self.stop("Client's set: confirm that the client may give you these plans and let you use them (permissionToUse).")
        if c.get("sealedByEngineer") not in (True, False):
            self.stop("Client's set: say whether another engineer sealed any of it (sealedByEngineer).", "sealedByOther")
        elif c["sealedByEngineer"]:
            prior = c.get("priorEngineer") if isinstance(c.get("priorEngineer"), dict) else {}
            if self.need("Prior engineer", prior, ("name", "how"), "sealedByOther"):
                self.need_date("Prior engineer, notified", prior.get("notified"), "sealedByOther")
            self.note("Another engineer sealed this set, so the successor rules apply too. Read them in references/rules.md.")

        if text(g.get("scope")).lower() != "design":
            self.stop("The scope is \"%s\". Take the job as its designer (scope: design), or decline it." % text(g.get("scope")), "designScope")
        self.need_date("Agreement, signed", g.get("signed"))
        self.need_date("First direct contact with the client", g.get("clientContact"), "clientContact")
        if g.get("authorityToChange") is not True:
            self.stop("The agreement has to leave every engineering decision to the engineer (authorityToChange).", "authority")
        if not text(g.get("aiDisclosure")):
            self.note("Nothing is recorded about telling the client that AI tools are used. It is good practice, and a contract may require it.")

    # -- stage 2
    def complete(self, where, item, fields, key):
        """A basis item or a decision: filled in, or marked as not applying, by the engineer and dated. -> its date."""
        if text(item.get("notApplicable")):
            fields = ()
        self.need(where, item, tuple(fields) + ("by",), key)
        self.need_engineer(where, item, key)
        return self.need_date(where, item.get("date"), key)

    def draw(self):
        contact = day(self.part("engagement").get("clientContact"))
        basis, settled = self.rows("basis"), []
        for topic, name in BASIS.items():
            items = [b for b in basis if b.get("topic") == topic]
            if not items:
                self.stop("Basis: nothing is recorded for %s." % name, "alternatives")
            for b in items:
                where = "Basis, %s" % name
                d = self.complete(where, b, ("value", "source"), "alternatives")
                if d:
                    settled.append(d)
                if d and contact and d < contact:
                    self.stop("%s: dated %s, before the first contact with the client on %s." % (where, d, contact), "clientContact")
                if FROM_THEIR_SET.search(text(b.get("source"))):
                    if topic == "existing":
                        self.note("%s: part of this comes from the client's drawings. Say how it was verified." % where)
                    else:
                        self.stop("%s: the source is the client's own set. Name yours." % where, "knowledge")
        basis_done = max(settled) if settled else None

        calcs = {text(c.get("id")): c for c in self.rows("calcs") if text(c.get("id"))}
        decisions, seen = self.rows("decisions"), set()
        for topic, name in DECISIONS.items():
            if not any(d.get("topic") == topic for d in decisions):
                self.stop("Decisions: nothing is recorded for %s." % name, "decideFirst")
        for n, x in enumerate(decisions, 1):
            ident = text(x.get("id")) or "number %d" % n
            where = "%s (%s)" % (ident, text(x.get("topic")) or "no topic")
            if ident in seen:
                self.stop("%s: this id is used twice." % where)
            seen.add(ident)
            d = self.complete(where, x, ("decision", "alternatives", "why"), "decideFirst")
            if d and basis_done and d < basis_done:
                self.stop("%s: decided on %s, before the basis was settled on %s. Look at it again." % (where, d, basis_done), "decideFirst")
            if text(x.get("notApplicable")):
                continue
            if text(x.get("alternatives")).lower().rstrip(".") in NOTHING:
                self.stop("%s: say what else you considered. If there was only one way to do it, say why." % where, "alternatives")
            if LEANS_ON_THEM.search(text(x.get("why"))):
                self.stop("%s: the reason leans on the client's set. Say why it works from your own file." % where, "knowledge")
            if x.get("result") not in RESULTS:
                self.stop("%s: set result to one of %s." % (where, ", ".join(RESULTS)))
            elif x["result"] != "added" and not text(x.get("clientValue")):
                self.stop("%s: say what the client's set shows (clientValue)." % where)
            if text(x.get("calc")) not in calcs and not text(x.get("noCalc")):
                self.stop("%s: point to a calculation (calc), or say why none is needed (noCalc)." % where, "records")
        for ident, c in calcs.items():
            self.need("Calculation %s" % ident, c, ("covers", "method", "crossCheck"), "software")
            self.need_files("Calculation %s" % ident, [c], "records")
        compared = [x for x in decisions if x.get("result") in RESULTS]
        if compared and all(x["result"] == "same" for x in compared):
            self.note("Every decision matches the client's set. That is allowed. Make sure each reason would stand without it.")

    # -- stage 3
    def seal(self):
        s, q = self.part("sheets"), self.part("qc")
        drawn = self.need_date("Sheets, drawn", s.get("drawn"), "decideFirst")
        decisions = self.rows("decisions")
        for x in decisions:
            d = day(x.get("date"))
            if d and drawn and d > drawn:
                self.stop("%s: decided on %s, after the sheets were drawn on %s." % (text(x.get("id")), d, drawn), "decideFirst")
        self.need_files("Sheets", self.rows("files", "sheets"), "records")
        if text(s.get("projectFile")):
            self.open_items(text(s["projectFile"]))
        for n, a in enumerate(self.rows("ai"), 1):
            self.need("AI use %d" % n, a, ("tool", "usedFor", "verifiedHow"), "software")

        self.need("QC", q, ("by",))
        checked = self.need_date("QC", q.get("date"))
        if checked and drawn and checked < drawn:
            self.stop("QC: done on %s, before the sheets were drawn on %s." % (checked, drawn))
        if text(q.get("by")) and text(q["by"]).casefold() == text(self.part("engineer").get("name")).casefold() and not text(q.get("soloReason")):
            self.stop("QC: the engineer checked their own work. Have someone else check it, or say how it was done (soloReason).")
        ids = {text(x.get("id")) for x in decisions if not text(x.get("notApplicable"))}
        explained = {text(i) for i in q.get("explained") or []} & ids
        if len(explained) < min(3, len(ids)):
            self.stop("QC: have the engineer explain three decisions with the client's set closed, and list their ids (explained).", "knowledge")
        for f in self.rows("findings", "qc"):
            if text(f.get("finding")) and not text(f.get("closed")):
                self.stop("QC: still open: %s" % text(f["finding"]))

    def open_items(self, name):
        """An Oasis-Blueprints project file: no unanswered open item and no blank criterion."""
        try:
            p = load(os.path.join(self.folder, name))
        except (OSError, ValueError):
            return self.stop("Sheets: the project file %s cannot be read." % name)
        waiting = [text(o.get("title")) or text(o.get("key")) for o in p.get("openItems") or [] if not text(o.get("answer"))]
        waiting += [text(c.get("k")) or "design criterion" for c in p.get("criteria") or [] if isinstance(c, dict) and not text(c.get("v"))]
        if waiting:
            self.stop("Sheets: %d open item%s in %s: %s." % (len(waiting), "" if len(waiting) == 1 else "s", name, ", ".join(waiting)), "decideFirst")

    # -- run
    def fingerprint(self):
        """Fill the blank sha256 fields of the files that exist. -> the paths filled in. One that is there is never changed."""
        done = []
        for f in self.rows("files", "clientSet") + self.rows("calcs") + self.rows("files", "sheets"):
            path = os.path.join(self.folder, text(f.get("path")))
            if text(f.get("path")) and not text(f.get("sha256")) and os.path.isfile(path):
                f["sha256"] = sha256(path)
                done.append(text(f["path"]))
        return done

    def run(self, last="seal"):
        """-> (ready, text). Looks at the stages in order and goes no further than the first one with a STOP."""
        p = self.part("project")
        out = [" · ".join(x for x in ("%s %s" % (text(p.get("number")), text(p.get("title"))), (self.pack or {}).get("name", self.state)) if x.strip())]
        ready = True
        for n, (stage, title) in enumerate(STAGES.items(), 1):
            if not ready:
                out.append("%d. %s: waiting on step %d" % (n, title, n - 1))
                continue
            self.stage = stage
            getattr(self, stage)()
            stops = sum(1 for level, _, _ in self.found[stage] if level == "STOP")
            out.append("%d. %s: %s" % (n, title, "%d open" % stops if stops else "ready"))
            for level, message, source in self.found[stage]:
                out.append("   %s  %s" % (level, message))
                if source:
                    out.append("         %s" % source)
            ready = not stops
            if stage == last:
                break
        if ready and last == "seal":
            out += ["", "Ready for the engineer. The record is complete and in order. Whether to seal is the engineer's decision.",
                    "This script cannot tell whether the record is true or the design is adequate."]
        return ready, "\n".join(out)


def rules_page(rules):
    """The rules as a Markdown page. references/rules.md is this text, so there is one copy to keep current."""
    out = ["# What the rules say", ""]
    for line in rules["intro"]:
        out += [line, ""]
    for pack in rules["packs"]:
        out += ["## %s" % pack["name"], "", pack["summary"], "", "%s. %s Last read %s." % (pack["board"], pack["edition"], pack["checked"]), "",
                "| What the gate asks | What the source says | Source |", "|---|---|---|"]
        for key, asks in rules["requirements"].items():
            for s in pack["rules"].get(key, []):
                out.append("| %s | %s | %s: [%s](%s) |" % (asks, s["says"], s["kind"].capitalize(), s["cite"], s["url"]))
            if key in pack.get("notFound", {}):
                out.append("| %s | %s | None found |" % (asks, pack["notFound"][key]))
        out.append("")
        if pack.get("notChecked"):
            out += ["**Not checked:** %s." % "; ".join(pack["notChecked"]), ""]
        if pack.get("ask"):
            out += ["**To ask the board:** %s" % pack["ask"], ""]
    out += ["## Add or update a state", "",
            "Edit `assets/rules.json`, set `checked` to the day you read the sources, then rebuild this page:", "",
            "```bash", "python scripts/gate.py --rules references/rules.md", "```", "",
            "The gate stops when a state has no pack, or when its pack is more than a year old.", ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Check a responsible charge record before the engineer decides on the seal.")
    ap.add_argument("record", nargs="?", help="the job's record (JSON)")
    ap.add_argument("--stage", choices=list(STAGES), default="seal", help="stop after this stage")
    ap.add_argument("--fingerprint", action="store_true", help="fill in blank sha256 fields in the record first")
    ap.add_argument("--new", metavar="FILE", help="start a record from the template")
    ap.add_argument("--rules", metavar="FILE", help="write the rules page (Markdown); - prints it")
    ap.add_argument("--today", help="check as of this date (YYYY-MM-DD)")
    a = ap.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rules = load(os.path.join(ASSETS, "rules.json"))
    if a.rules:
        if a.rules == "-":
            return print(rules_page(rules), end="")
        with open(a.rules, "w", encoding="utf-8", newline="\n") as f:
            f.write(rules_page(rules))
        return print("Wrote %s" % a.rules)
    if a.new:
        if os.path.exists(a.new):
            sys.exit("%s is already there." % a.new)
        shutil.copyfile(os.path.join(ASSETS, "record.template.json"), a.new)
        return print("Started %s. Fill it in, then run: python gate.py %s" % (a.new, a.new))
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
    job = Gate(record, os.path.dirname(os.path.abspath(a.record)), rules, today)
    if a.fingerprint:
        done = job.fingerprint()
        if done:
            with open(a.record, "w", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
        print("Fingerprinted: %s\n" % (", ".join(done) or "nothing new"))
    ready, report = job.run(a.stage)
    print(report)
    sys.exit(0 if ready else 2)


if __name__ == "__main__":
    main()
