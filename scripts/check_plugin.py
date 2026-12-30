#!/usr/bin/env python3
"""Check plugin/ against the Claude plugin directory's published pre-submission rules.

    python scripts/check_plugin.py

Covers the rules that can be checked from the files alone: the layout, the manifest and name, the README and
license, the file limits, and the things that hold a version for manual review. It does not replace the portal's
own Validate button or `claude plugin validate --strict ./plugin`; run those too.
Source of the rules: https://claude.com/docs/plugins/pre-submission-checklist
"""
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugin"
IMAGE_OR_FONT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".woff", ".woff2", ".ttf", ".otf"}
TEXT = {".md", ".txt", ".json", ".js", ".py", ".css", ".html", ".yaml", ".yml", ".svg", ""}
SYSTEM = {".DS_Store", "Thumbs.db", "desktop.ini", "__MACOSX"}
RESERVED = {"claude", "anthropic", "official", "plugin", "mcp", "test"}
DEVICE = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\..*)?$", re.I)
LAUNCHER = re.compile(r"\b(npx|bunx|pnpm dlx|yarn dlx|uvx|pipx run|uv run)\b")


def check(plugin=PLUGIN):
    """-> (blocking, held): two lists of messages."""
    block, held = [], []
    files = [p for p in plugin.rglob("*") if p.is_file()]
    rel = lambda p: p.relative_to(plugin).as_posix()
    manifest_path = plugin / ".claude-plugin" / "plugin.json"
    if not manifest_path.is_file():
        return ["no .claude-plugin/plugin.json"], held
    m = json.loads(manifest_path.read_text(encoding="utf-8"))

    name = m.get("name", "")
    if not re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,62}[a-z0-9])?", name):
        block.append("name must be lowercase letters, digits and hyphens, up to 64 characters: %r" % name)
    if name in RESERVED:
        block.append("name is a reserved word: %r" % name)
    for key in ("description", "author", "version"):
        if not m.get(key):
            block.append("plugin.json has no %s" % key)       # a warning in the portal; treated as required here
    for key in ("displayName",):
        if m.get(key) and not m[key].isascii():
            block.append("%s must be in one writing system without look-alike letters" % key)
    if not (m.get("author") or {}).get("name", "").isascii():
        block.append("author.name must be in one writing system")
    for key in ("hooks", "mcpServers", "commands", "agents", "skills"):
        value = m.get(key)
        for path in ([value] if isinstance(value, str) else value if isinstance(value, list) else []):
            if isinstance(path, str) and (path.startswith("/") or ".." in Path(path).parts):
                block.append("plugin.json %s points outside the plugin folder: %s" % (key, path))

    readme = next((plugin / n for n in ("README.md", "README", "readme.md") if (plugin / n).is_file()), None)
    if not readme:
        block.append("README missing")
    else:
        prose = re.sub(r"```.*?```", " ", readme.read_text(encoding="utf-8"), flags=re.S)
        if len(prose.split()) < 40:
            block.append("README too short: under 40 words outside code blocks")
    if not (plugin / "LICENSE").is_file() and not m.get("license"):
        block.append("License missing")

    lowered = {}
    for p in files:
        r = rel(p)
        for part in Path(r).parts:
            if part in SYSTEM:
                block.append("system file: " + r)
            if ":" in part or part.endswith((".", " ")) or DEVICE.match(part):
                block.append("name not valid on Windows and macOS: " + r)
        if lowered.setdefault(r.lower(), r) != r:
            block.append("two names differ only by capitalization: %s, %s" % (lowered[r.lower()], r))
        if p.is_symlink():
            block.append("symbolic link: " + r)
        size, suffix = p.stat().st_size, p.suffix.lower()
        if size > 5 * 1024 * 1024:
            block.append("file over 5 MiB: " + r)
        if suffix in IMAGE_OR_FONT:
            continue
        if suffix not in TEXT:
            held.append("not text, an image or a font: " + r)
        elif size > 256 * 1024:
            held.append("text file over 256 KiB: " + r)
        if p.name in (".npmrc", "bunfig.toml", "uv.toml"):
            held.append("package-manager configuration: " + r)
        if p.name in ("package-lock.json", "npm-shrinkwrap.json", "bun.lock", "bun.lockb") and p.parent == plugin:
            held.append("lockfile install: " + r)
        if p.suffix in (".mcpb", ".dxt"):
            held.append("bundled MCP server: " + r)
    if len(files) > 512:
        held.append("more than 512 files: %d" % len(files))
    if (plugin / ".gitattributes").exists() or (ROOT / ".gitattributes").exists():
        text = "".join(p.read_text() for p in (plugin / ".gitattributes", ROOT / ".gitattributes") if p.exists())
        if re.search(r"export-ignore|export-subst|filter=", text):
            block.append(".gitattributes uses export-ignore, export-subst or a filter")

    for cfg in ("hooks/hooks.json", ".mcp.json"):
        path = plugin / cfg
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            try:
                json.loads(text)
            except ValueError:
                block.append(cfg + " is not valid JSON")
            if LAUNCHER.search(text):
                held.append(cfg + " runs a package launcher")

    for p in files:
        if p.name == "SKILL.md" or p.parent.name in ("agents", "commands") and p.suffix == ".md" and p.parent.parent == plugin:
            text = p.read_text(encoding="utf-8")
            front = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
            if not front:
                block.append("no front matter: " + rel(p))
            elif not re.search(r"^description:\s*\S", front.group(1), flags=re.M):
                block.append("front matter has no text description: " + rel(p))
    for skill in (plugin / "skills").iterdir() if (plugin / "skills").is_dir() else []:
        if skill.is_dir() and not (skill / "SKILL.md").is_file():
            block.append("skill folder without SKILL.md: " + rel(skill))
    return block, held


COMMUNITY = {".md", ".txt", ".json", ".yaml", ".yml", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ""}


def verified_only(plugin=PLUGIN):
    """Files the directory accepts only from a Verified organization: anything that is not Markdown, text, JSON, YAML or
    a PNG, JPEG, GIF, WebP or ICO image, and any file that starts with #!. -> {reason: [paths]}"""
    out = {}
    for p in sorted(plugin.rglob("*")):
        if not p.is_file():
            continue
        r = p.relative_to(plugin).as_posix()
        if p.suffix.lower() not in COMMUNITY:
            out.setdefault(p.suffix.lower() + " files", []).append(r)
        elif p.read_bytes()[:2] == b"#!":
            out.setdefault("files that start with #!", []).append(r)
    return out


INSTALL_LINE = re.compile(r"\b(pip3? install|python3? -m pip|npm (i|install)\b|pnpm (add|install)|yarn add|brew install|apt(-get)? install|"
                          r"winget install|choco install|cargo install|go install|gem install|curl [^|]*\|\s*(ba)?sh|playwright install)", re.I)
FORBIDDEN_NAMES = {"claude.md", "claude.local.md", "agents.md", "requirements.txt", "package.json", "package-lock.json",
                   "pnpm-workspace.yaml", "hooks.json", ".lsp.json", "monitors.json", ".mcp.json"}


IMAGE_NAME = re.compile(r"[\w-]{1,40}\.(png|jpe?g|gif|webp|svg|ico|bmp|tiff?|avif|woff2?|ttf|otf)\b", re.I)
COMMUNITY_TEXT = 500 * 1024      # all files other than images, together
# The directory also refuses a version when it cannot finish searching the text for commands and web addresses. It gives
# no number: 478 KiB was refused for it. This is our own limit, with room below that.
SEARCHABLE_TEXT = 220 * 1024
# Words and forms the directory's check matches in any file, harmless or not
FLAGGED = re.compile(
    r"\b(un)?install\w*|\bdownload\w*|\b(npm|npx|pnpm|yarn|bun|pip3?|pipx|uvx?|poetry|conda|brew|homebrew|apt-get|yum|dnf|cargo|winget|choco|git|sudo|"
    r"bash|zsh|powershell|curl|wget|chmod|ssh|docker|python3?|setup|credentials?|hooks?|mcp|subagents?)\b|\bdata:|&#|&[a-z]+;|<https?:|"
    r"#[0-9a-f]{6}`|`[A-Za-z]\w*\.(?!json|md)\w+`|\.(sh|py|js|env|toml|ya?ml)\b|\b(claude|agents)\.md\b|(?<![\w-])--[a-z]", re.I)
# Ordinary words that are also a command, even across a line break: "the Claude plugin directory", "sentence case in panels",
# and "dash", which is a shell
SPLIT_COMMAND = re.compile(r"\bclaude\s+(plugin|mcp)\b|\bcase\s+in\b|\b(da|k|c|tc)sh\b", re.I)
# Addresses are accepted in a new plugin, but once it is live they stop an update unless only these files hold them
ADDRESS = re.compile(r"https?://|\bwww\.|\b[a-z0-9-]+\.(com|org|net|io|dev|ai)\b", re.I)
ADDRESS_FILES = {"README.md", "LICENSE", ".claude-plugin/plugin.json"}
# Once the plugin is live an update may hold no code block, and only the README may name the files and fields with links
CODE_BLOCK = re.compile(r"^\s*(```|~~~)|<(pre|code)\b", re.I)
LINK_NAMES = re.compile(r"\b(readme|changelog|homepage|repository)\b", re.I)
CODE_LIKE = re.compile(r"\(\?[<:=!]|\\\\[a-zA-Z.]|\$\{|\$\(|&& ")


def text_size(plugin):
    return sum(p.stat().st_size for p in plugin.rglob("*")
               if p.is_file() and p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"))


def community(plugin):
    """What the directory refuses from an organization that is not Verified, as far as files alone can show.
    -> list of messages; empty means the folder holds only what such an organization may ship."""
    out = ["%s: %s" % (reason, ", ".join(paths[:5]) + (" ..." if len(paths) > 5 else "")) for reason, paths in verified_only(plugin).items()]
    if text_size(plugin) > COMMUNITY_TEXT:
        out.append("more than 500 KiB of text: %.0f KiB" % (text_size(plugin) / 1024))
    elif text_size(plugin) > SEARCHABLE_TEXT:
        out.append("more text than our own limit of %d KiB, so the directory may not finish searching it: %.0f KiB"
                   % (SEARCHABLE_TEXT / 1024, text_size(plugin) / 1024))
    for p in sorted(plugin.rglob("*")):
        r = p.relative_to(plugin).as_posix()
        if p.is_dir():
            if p.name == ".claude-plugin" and p.parent != plugin:
                out.append("a .claude-plugin folder that is not the plugin's own: " + r)
            if r in (".claude/skills", ".claude/commands", ".claude/agents", ".claude/rules") or p.name == "egress":
                out.append("folder not accepted: " + r)
            continue
        if p.name.lower() in FORBIDDEN_NAMES:
            out.append("file name not accepted: " + r)
        if p.parent.name == ".claude-plugin" and p.name != "plugin.json" and p.suffix.lower() not in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
            out.append("only plugin.json and an image belong in .claude-plugin: " + r)
        if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"):
            out.append("image, which the automated review refuses in a new plugin: " + r)
            if b"PK\x03\x04" in p.read_bytes():
                out.append("image looks like it holds a zip archive: " + r)
            continue
        data = p.read_bytes()
        if b"\x00" in data:
            out.append("NUL byte in a text file: " + r)
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            out.append("not UTF-8: " + r)
            continue
        for found in SPLIT_COMMAND.finditer(text):
            out.append("words the directory reads as a command: %s:%d %s" % (r, text.count("\n", 0, found.start()) + 1, " ".join(found.group(0).split())))
        for n, line in enumerate(text.splitlines(), 1):
            if IMAGE_NAME.search(line):
                out.append("text names an image or font file, which the automated review refuses in a new plugin: %s:%d %s" % (r, n, IMAGE_NAME.search(line).group(0)))
            if FLAGGED.search(line):
                out.append("word or form the directory reads as a command: %s:%d %s" % (r, n, FLAGGED.search(line).group(0)))
            if ADDRESS.search(line) and r not in ADDRESS_FILES:
                out.append("web address outside the README and plugin.json: %s:%d %s" % (r, n, ADDRESS.search(line).group(0)))
            if CODE_BLOCK.search(line):
                out.append("code block, which stops an update to a live plugin: %s:%d" % (r, n))
            if LINK_NAMES.search(line) and r not in ADDRESS_FILES:
                out.append("names a file or field that holds links: %s:%d %s" % (r, n, LINK_NAMES.search(line).group(0)))
            if CODE_LIKE.search(line):
                out.append("search pattern or shell variable in text: %s:%d" % (r, n))
            if INSTALL_LINE.search(line):
                out.append("install or download command shown in text (link to the tool's own instructions instead): %s:%d" % (r, n))
    return out


if __name__ == "__main__":
    if "--community" in sys.argv:
        folder = Path(sys.argv[sys.argv.index("--community") + 1])
        block, held = check(folder)
        refused = community(folder)
        for line in block:
            print("BLOCKS  ", line)
        for line in held:
            print("HELD    ", line)
        for line in refused:
            print("REFUSED ", line)
        n = sum(1 for p in folder.rglob("*") if p.is_file())
        print("text: %.0f of 500 KiB" % (text_size(folder) / 1024))
        print("%s: %d files. %d blocking, %d held, %d refused from an organization that is not Verified." % (folder, n, len(block), len(held), len(refused)))
        sys.exit(1 if block or held or refused else 0)
    block, held = check()
    restricted = verified_only()
    if restricted:
        print("VERIFIED ORGANIZATION REQUIRED. The directory refuses these from an organization that is not Verified:")
        for reason, paths in restricted.items():
            print("  %3d %s" % (len(paths), reason))
        print("  Request it in the developer portal: Help and appeals, then Request verified.")
    for line in block:
        print("BLOCKS  ", line)
    for line in held:
        print("HELD    ", line)
    n = sum(1 for p in PLUGIN.rglob("*") if p.is_file())
    print("plugin/: %d files. %d blocking, %d that hold a version for manual review." % (n, len(block), len(held)))
    sys.exit(1 if block or held else 0)
