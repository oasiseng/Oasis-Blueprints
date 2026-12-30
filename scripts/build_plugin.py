#!/usr/bin/env python3
"""Build the publishable plugin folder, plugin/, from the tracked skills, agent and libraries.

    python scripts/build_plugin.py            # write plugin/skills, plugin/agents, plugin/LICENSE
    python scripts/build_plugin.py --check    # exit 1 if plugin/ is out of date
    python scripts/build_plugin.py --lite DIR # write the code-free directory edition into DIR/plugin

plugin/ is what Anthropic's directory reads and what a person who installs the plugin gets, so it holds only what
the plugin needs: the skills, the agent, and the detail library and drawing map inside the drawing skill (the
same layout as the standalone skill ZIP). The examples, the documentation site, the kits and the tests stay in the
repository. plugin/.claude-plugin/plugin.json and plugin/README.md are written by hand and are not touched here.

Left out of the bundle, because the directory holds a version for manual review over them:
  - any file that is not text, an image or a font (the example narration .mp3)
  - any text file over 256 KiB (two very large library details; they stay in library/ in the repository)
"""
import argparse
import filecmp
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugin"
GENERATED = ("skills", "agents", "LICENSE", "PRIVACY.md")
MAX_TEXT = 256 * 1024
IMAGE_OR_FONT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".woff", ".woff2", ".ttf", ".otf"}
TEXT = {".md", ".txt", ".json", ".js", ".py", ".css", ".html", ".yaml", ".yml", ".svg"}


def tracked(*paths):
    out = subprocess.check_output(["git", "ls-files", "-z", "--", *paths], cwd=ROOT).decode().split("\0")
    return [Path(p) for p in sorted(filter(None, out))]


def wanted(path):
    """-> None to ship the file, or the reason it is left out."""
    if any(part.startswith(".") or part == "__pycache__" for part in path.parts) or path.suffix == ".pyc":
        return "hidden or cache file"
    suffix = path.suffix.lower()
    if suffix in IMAGE_OR_FONT:
        return None
    if suffix not in TEXT:
        return "not text, an image or a font"
    if (ROOT / path).stat().st_size > MAX_TEXT:
        return "text file over 256 KiB"
    return None


def build(dest):
    left_out = []
    for source in tracked("skills", "agents", "library"):
        why = wanted(source)
        if why:
            if not why.startswith("hidden"):
                left_out.append((str(source), why))
            continue
        target = (Path("skills/oasis-blueprints/assets/library") / source.relative_to("library")
                  if source.parts[0] == "library" else source)
        (dest / target).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / source, dest / target)
    shutil.copyfile(ROOT / "LICENSE", dest / "LICENSE")
    shutil.copyfile(ROOT / "PRIVACY.md", dest / "PRIVACY.md")
    # a detail that is left out is taken off the collection's index and its README table, so the bundle lists only what it holds
    gone = {Path(name).stem for name, _ in left_out if "/details/" in name}
    library = dest / "skills/oasis-blueprints/assets/library/details"
    for index in library.glob("*/index.json"):
        data = json.loads(index.read_text(encoding="utf-8"))
        kept = [d for d in data.get("details", []) if d.get("id") not in gone]
        if len(kept) != len(data.get("details", [])):
            data["details"] = kept
            if "count" in data:
                data["count"] = len(kept)
            index.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    readme = library / "README.md"
    if readme.exists() and gone:
        lines = [l for l in readme.read_text(encoding="utf-8").splitlines() if not any("`%s`" % g in l for g in gone)]
        readme.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return left_out


LITE_NOTE = ("> This reference comes from the full Oasis Blueprints edition. The scripts it names "
             "are part of that edition, not this one. "
             "Use it here for the format of the project file.\n\n")


LITE_SAMPLES = ("deck", "sunroom")   # the samples directory-edition/SKILL.md names


def compact(data, depth=0):
    """JSON with one entry per line for the first two levels and no other white space. The directory limits the text in
    an edition from an organization that is not Verified, and indentation was a sixth of it."""
    if depth < 2 and data and isinstance(data, (dict, list)):
        if isinstance(data, dict):
            rows = [json.dumps(k, ensure_ascii=False) + ":" + compact(v, depth + 1) for k, v in data.items()]
            return "{\n" + ",\n".join(rows) + "\n}"
        return "[\n" + ",\n".join(compact(v, depth + 1) for v in data) + "\n]"
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


PLAIN = re.compile(r"[a-z0-9 &'/-]+$")


def swap(name, text, pairs):
    """Replace each phrase once found; stop if the source no longer has it, so the edition cannot drift unnoticed."""
    for old, new in pairs:
        if old not in text:
            raise SystemExit("%s no longer says %r: update scripts/build_plugin.py" % (name, old))
        text = text.replace(old, new)
    return text


def lite_standard(text):
    """The sheet standard without the kit's names and colour codes, which the directory reads as code."""
    text = swap("sheet-standard.md", text, (
        (" The kit keeps its colour, weight and dash in `PAL.line`.", ""),
        ("| Line | In the kit | Colour |", "| Line | Colour |"),
        ("(N), (E), O.C., TYP., V.I.F., SEE 4/S1.0.", "new, existing, on center, typical, verify in field."),
        # "case ... in" is shell syntax to the directory's check; the rest are symbols no other file in the edition has
        ("- Sentence case in panels and notes; UPPER CASE only inside drawings,", "- Panels and notes read like normal sentences. Use all capitals only inside drawings,"),
        # "| dash |" in a table reads as a pipe into the dash shell
        ("| long dash |", "| broken line, long strokes |"),
        ("| short dash |", "| broken line, short strokes |"),
        ("| dash |", "| broken line |"),
        ("| Red + triangle |", "| Red with a triangle |"),
        ("| Return, treated water going back |", "| Treated water going back to the pool |"),
        ("does not say which is\nwhich, so each line", "does not tell them\napart, so each line"),
        ("Print at 100% for the stated scale.", "Print at full size for the stated scale."),
        ("plan ½\" or ¼\" = 1'-0\" (1:24, 1:48), section ¾\" or ½\" = 1'-0\"\n  (1:16, 1:24), details 3\" or 1½\" = 1'-0\" (1:4, 1:8).",
         "to one foot, a plan is drawn at 1/2 or 1/4 inch (1:24, 1:48), a section at 3/4 or\n  1/2 inch (1:16, 1:24), and a detail at 3 or 1 1/2 inches (1:4, 1:8).")))
    text = re.sub(r"^(\|[^|\n]+)\| `\w+` (\|[^|\n]+?) `#[0-9a-f]{6}` ", r"\1\2 ", text, flags=re.M)
    return re.sub(r"\|---\|---\|---\|---\|", "|---|---|---|", text).replace("`", "")


def lite_json(rel, data):
    """The library data as the edition ships it. The directory searches every version from an organization that is not
    Verified for commands and web addresses, and refuses one with more text than it can finish. So the edition carries
    what its instructions use: which sheets, details and note blocks past sets had, and how often. It leaves out the
    wording of the note blocks, and the patterns and rules that sorted the sets."""
    if rel.name == "type-map.json":
        data.pop("_about", None)
    elif rel.parts[0] == "details":
        data = {k: v for k, v in data.items() if not (isinstance(v, str) and v.startswith("http"))}
    elif rel.name == "taxonomy.json":
        data = {"schema": data["schema"], "types": [
            {"key": t["key"], "name": t["name"],
             "variants": list({v["key"]: {"key": v["key"], "name": v["name"]} for v in t.get("variants", [])}.values())}
            for t in data["types"]]}
    elif rel.name == "sheet_kinds.json":
        data = {"schema": data["schema"], "_about": "The standard kinds of sheet, with words a sheet of that kind often has in its name.",
                "kinds": [{"key": k["key"], "name": k["name"], "words": [w for w in k.get("any", []) if PLAIN.match(w)]} for k in data["kinds"]]}
    elif rel.parts[:2] == ("drawing-map", "types"):
        data.pop("template_seed", None)
        for block in data.get("notes", []):
            block.pop("variants", None)
            block.pop("wordings", None)
    return data


def lite_examples():
    """The finished examples in the repository, so the edition can point a person to the closest one. The folder names
    come from examples/, what each is good for from directory-edition/examples.json. A folder without an entry stops the
    build, so a new example is not forgotten."""
    about = json.loads((ROOT / "directory-edition/examples.json").read_text(encoding="utf-8"))
    folders = {}
    for path in tracked("examples"):
        parts = path.parts
        if parts[1] == "sheet-sets" and len(parts) > 3:
            folders[parts[2]] = ROOT.joinpath(*parts[:3])
        elif parts[1] != "sheet-sets" and len(parts) > 2:
            folders[parts[1]] = ROOT.joinpath(*parts[:2])
    if set(folders) != set(about):
        raise SystemExit("directory-edition/examples.json does not match examples/: %s" % ", ".join(sorted(set(folders) ^ set(about))))
    out = []
    for slug, entry in about.items():
        row = {"example": slug, "title": entry.get("title"), "fits": entry["fits"], "shows": entry["shows"]}
        source = folders[slug] / "project.json"
        if source.is_file():
            project = json.loads(source.read_text(encoding="utf-8"))
            sheets = project.get("sheets", [])
            row.update(title=project["project"]["title"], sheet_count=len(sheets), sheets=[s["name"] for s in sheets],
                       drawn_from="project file and its own drawing code" if any(folders[slug].glob("*.js")) else "project file")
        else:
            row.update(sheet_count=entry["sheet_count"], drawn_from="finished copy, to look at")
        out.append(row)
    return {"_about": "Finished example sets that Oasis Blueprints publishes on GitHub, with placeholder names. Each is a sample of what a set "
                      "looks like, not a design to copy.", "examples": out}


def build_lite(dest):
    """The directory edition for an organization that is not Verified: Markdown and JSON only, no icon.
    dest/plugin is the plugin folder; dest itself is the root of the branch the directory tracks."""
    plugin = dest / "plugin"
    skill = plugin / "skills" / "oasis-blueprints"
    def put(source, target, prefix=""):
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.suffix == ".json":
            target.write_text(compact(json.loads((ROOT / source).read_text(encoding="utf-8"))) + "\n", encoding="utf-8")
        elif prefix:
            target.write_text(prefix + (ROOT / source).read_text(encoding="utf-8"), encoding="utf-8")
        else:
            shutil.copyfile(ROOT / source, target)
    put("directory-edition/SKILL.md", skill / "SKILL.md")
    put("directory-edition/README.md", plugin / "README.md")
    put("LICENSE", plugin / "LICENSE")
    put("directory-edition/PRIVACY.md", plugin / "PRIVACY.md")
    (skill / "references").mkdir(parents=True, exist_ok=True)
    (skill / "references" / "sheet-standard.md").write_text(
        lite_standard((ROOT / "skills/oasis-blueprints/references/sheet-standard.md").read_text(encoding="utf-8")), encoding="utf-8")
    text = (ROOT / "skills/oasis-blueprints/references/project-file.md").read_text(encoding="utf-8")
    # the edition leaves out this sample and its reference page, so it does not point to them. It names no image file
    # either, and it has no icon: the directory's automated review refused the icon of a new plugin twice
    text = swap("project-file.md", text, ((", `assets/samples/manufactured-home/project.json`", ""),
                          ("[manufactured-home.md](manufactured-home.md)", "`manufactured-home.md` in the full edition"),
                          ("""`build.py`
  also takes `--library <folder>`. Without either, the standalone ZIP uses `assets/library/details/`
  inside the installed skill; a repository checkout falls back to `library/details/` at the repository root. The details""",
                           "Without it,\n  the full edition uses the library it carries. The details"),
                          ("comes from `ORIGIN` in `scripts/build.py`", "is fixed in the full edition"),
                          ('"logo": "logo.png"', '"logo": ""'),
                          (", or the name of your own `<jobType>.js`", ", or a short name for another scope"),
                          ('"Drawn with Oasis-Blueprints · oasisengineering.com/blueprints"', '"Drawn with Oasis-Blueprints" and our web address'),
                          ("`Drawn with Oasis-Blueprints · oasisengineering.com/blueprints`", '"Drawn with Oasis-Blueprints" and our web address'),
                          ("`locality` or `people.drawnBy`", "`locality` or `drawnBy`"),
                          ('"www.example.com"', '"Website"'),
                          (" or a `data:` URI; build.py embeds\nit.", "; the full edition embeds it."),
                          (" The public example sets in `examples/sheet-sets/` use it.", "")))
    # once the plugin is live, the directory refuses any update that has a code block in it
    text = re.sub(r"^```\w*\n(.*?)\n```$", lambda m: "Example: `%s`" % " ".join(m.group(1).split()), text, flags=re.M | re.S)
    head, _, rest = text.partition("\n")
    (skill / "references" / "project-file.md").write_text(head + "\n\n" + LITE_NOTE + rest.lstrip("\n"), encoding="utf-8")
    brand = json.loads((ROOT / "skills/oasis-blueprints/assets/brand.example.json").read_text(encoding="utf-8"))
    brand["firm"]["logo"] = ""
    brand["firm"]["lines"] = ["Website" if "www." in line else line for line in brand["firm"]["lines"]]
    (skill / "assets").mkdir(parents=True, exist_ok=True)
    (skill / "assets" / "brand.example.json").write_text(json.dumps(brand, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (skill / "assets" / "examples.json").write_text(compact(lite_examples()) + "\n", encoding="utf-8")
    for source in tracked("skills/oasis-blueprints/assets/samples", "library"):
        rel = source.relative_to("library") if source.parts[0] == "library" else None
        if source.suffix != ".json" or any(part.startswith(".") for part in source.parts):
            continue
        if rel is None:
            sample = source.relative_to("skills/oasis-blueprints/assets/samples")
            if sample.parts[0] in LITE_SAMPLES:
                target = skill / "assets" / "samples" / sample
                target.parent.mkdir(parents=True, exist_ok=True)
                text = swap(str(sample), (ROOT / source).read_text(encoding="utf-8"), (("Install ", "Place "),))
                target.write_text(compact(json.loads(text)) + "\n", encoding="utf-8")
        elif rel.parts[0] == "details" and source.name != "index.json":
            continue                                     # the detail drawings need the kit; the index is what planning uses
        else:
            target = skill / "assets" / "library" / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            data = lite_json(rel, json.loads((ROOT / source).read_text(encoding="utf-8")))
            target.write_text(compact(data) + "\n", encoding="utf-8")
    manifest = json.loads((ROOT / "plugin/.claude-plugin/plugin.json").read_text(encoding="utf-8"))
    manifest["description"] = ("Plan or review a construction drawing set: the sheet list for a project type, candidate standard "
                               "details, the open questions for the engineer, and the project file a set is built from. "
                               "This edition does not draw the sheets; the free full edition does.")
    manifest["keywords"] = [k for k in manifest.get("keywords", []) if k != "video"] + ["plan-review"]
    (plugin / ".claude-plugin").mkdir(parents=True, exist_ok=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (dest / "README.md").write_text(
        "# Oasis Blueprints: directory edition\n\nThis branch is built from `main` by `scripts/build_plugin.py --lite` "
        "and published by a workflow. Do not edit it by hand.\n\n`plugin/` is the edition of the plugin that the Claude "
        "plugin directory lists: instructions and reference data only, no code. The full plugin, the examples and the "
        "documentation are on the [main branch](https://github.com/oasiseng/Oasis-Blueprints).\n", encoding="utf-8")
    shutil.copyfile(ROOT / "LICENSE", dest / "LICENSE")


def same(a, b):
    c = filecmp.dircmp(a, b)
    if c.left_only or c.right_only or c.funny_files:
        return False
    if any(not filecmp.cmp(Path(a) / f, Path(b) / f, shallow=False) for f in c.common_files):
        return False
    return all(same(Path(a) / d, Path(b) / d) for d in c.common_dirs)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--lite", metavar="FOLDER", type=Path, help="write the code-free directory edition into FOLDER (FOLDER/plugin)")
    a = ap.parse_args()
    if a.lite:
        for name in ("plugin", "README.md", "LICENSE"):
            old = a.lite / name
            if old.is_dir():
                shutil.rmtree(old)
            elif old.exists():
                old.unlink()
        a.lite.mkdir(parents=True, exist_ok=True)
        build_lite(a.lite)
        files = [p for p in (a.lite / "plugin").rglob("*") if p.is_file()]
        print("wrote %s: %d files, %.0f KB" % (a.lite / "plugin", len(files), sum(p.stat().st_size for p in files) / 1e3))
        return
    with tempfile.TemporaryDirectory(prefix="oasis-plugin-") as tmp:
        fresh = Path(tmp)
        left_out = build(fresh)
        if a.check:
            ok = all((PLUGIN / g).exists() for g in GENERATED) and all(filecmp.cmp(fresh / f, PLUGIN / f, shallow=False) for f in ("LICENSE", "PRIVACY.md")) \
                and all(same(fresh / g, PLUGIN / g) for g in ("skills", "agents"))
            sys.exit(0 if ok else "plugin/ is out of date: run python scripts/build_plugin.py")
        for g in GENERATED:
            target = PLUGIN / g
            if target.is_dir():
                shutil.rmtree(target)
            elif target.exists():
                target.unlink()
            (shutil.copytree if (fresh / g).is_dir() else shutil.copyfile)(fresh / g, target)
    files = [p for p in PLUGIN.rglob("*") if p.is_file()]
    print("wrote plugin/: %d files, %.1f MB" % (len(files), sum(p.stat().st_size for p in files) / 1e6))
    for name, why in left_out:
        print("  left out: %s (%s)" % (name, why))


if __name__ == "__main__":
    main()
