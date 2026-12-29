"""Line colours of the kit (PAL.line, View.run): readable, kept apart from the status colours, and written down in the
sheet standard. Needs Node, no browser.

Run from the repository root: python -m unittest tests.test_line_colors -v
"""
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "oasis-blueprints"
KIT = SKILL / "assets" / "kit" / "kit.js"
STANDARD = SKILL / "references" / "sheet-standard.md"
GUIDE = SKILL / "references" / "writing-views.md"
POOL = ROOT / "examples" / "sheet-sets" / "swimming-pool" / "pool.js"


def node(expression):
    """Load the kit in Node and return (exit code, the value of the expression, what it printed as an error)."""
    code = KIT.read_text(encoding="utf-8") + "\n;process.stdout.write(JSON.stringify(%s));\n" % expression
    done = subprocess.run(["node", "-"], input=code, capture_output=True, text=True, encoding="utf-8")
    return done.returncode, json.loads(done.stdout) if done.returncode == 0 else None, done.stderr


def kit(expression):
    code, value, error = node(expression)
    if code:
        raise AssertionError(error)
    return value


def contrast_on_white(colour):
    """WCAG contrast ratio of a #rrggbb colour against white paper."""
    part = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in part]
    return 1.05 / (0.2126 * r + 0.7152 * g + 0.0722 * b + 0.05)


class LineColours(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pal = kit("PAL")
        cls.lines = cls.pal["line"]

    def test_every_line_reads_on_white_paper(self):
        for kind, line in self.lines.items():
            with self.subTest(kind):
                self.assertGreaterEqual(contrast_on_white(line["c"]), 4.5)

    def test_no_line_takes_a_status_colour(self):
        status = {v for v in self.pal.values() if isinstance(v, str)}
        for kind, line in self.lines.items():
            with self.subTest(kind):
                self.assertFalse(status & {line["c"], line["tint"], line["solid"]})

    def test_lines_that_share_a_sheet_are_told_apart_with_and_without_colour(self):
        # the bonding wire is copper like the suction line, and is drawn on the electrical sheet only
        piping = {k: v for k, v in self.lines.items() if k != "bond"}
        self.assertEqual(len({v["c"] for v in piping.values()}), len(piping))
        self.assertEqual(len({(v["w"], tuple(v.get("dash", ()))) for v in piping.values()}), len(piping))

    def test_the_standard_and_the_guide_list_every_line(self):
        rows = [r for r in STANDARD.read_text(encoding="utf-8").splitlines() if r.startswith("|")]
        guide = GUIDE.read_text(encoding="utf-8")
        for kind, line in self.lines.items():
            with self.subTest(kind):
                self.assertTrue(any("`%s`" % kind in r and "`%s`" % line["c"] in r for r in rows))
                self.assertIn("`%s`" % kind, guide)

    def test_run_draws_the_line_on_a_white_edge(self):
        svg = kit("new View(48, 't').run([[0, 0], [120, 0], [120, 60]], 'vacuum').svg()")
        edge, line = svg.index("stroke:#fff"), svg.index("stroke:" + self.lines["vacuum"]["c"])
        self.assertLess(edge, line)
        self.assertIn("stroke-dasharray:", svg[line:])
        self.assertNotIn("stroke-dasharray:", svg[:line])
        self.assertEqual(svg.count('points="0,0 120,0 120,-60"'), 2)
        self.assertEqual(kit("new View(48, 't').run([[0, 0], [120, 60]], 'vacuum').bb"), [0, 0, 120, 60])

    def test_run_takes_a_line_of_your_own_and_names_the_ones_it_knows(self):
        svg = kit("new View(48, 't').run([[0, 0], [9, 0]], { c: '#334155', w: 2 }, { edge: false }).svg()")
        self.assertIn("stroke:#334155", svg)
        self.assertNotIn("stroke:#fff", svg)
        code, _, error = node("new View(48, 't').run([[0, 0], [9, 0]], 'gas')")
        self.assertNotEqual(code, 0)
        self.assertIn('no line called "gas"', error)
        self.assertIn("suction, vacuum, return", error)

    def test_the_pool_example_takes_its_lines_from_the_kit(self):
        pool = POOL.read_text(encoding="utf-8")
        for kind in self.lines:
            with self.subTest(kind):
                self.assertIn("PAL.line." + kind, pool)


if __name__ == "__main__":
    unittest.main()
