"""Exercise the public example and the standalone, offline ChatGPT workflow."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples" / "window-opening"
SAMPLE = EX / "starter" / "sample.json"
REFERENCE = EX / "window-opening-homeowner-draft.html"


def project(html):
    return json.loads(re.search(r'id="project">(.*?)</script>', html, re.S)[1])


class WindowStarter(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def run_node(self, *args):
        subprocess.run(["node", EX / "build_starter.js", *args], cwd=self.work, check=True)

    def test_example_rebuilds_using_its_own_template(self):
        original = REFERENCE.read_text(encoding="utf-8")
        cache = EX / "windkit" / "wind.json"
        before = cache.read_bytes()
        out = self.work / "rebuilt.html"
        subprocess.run([sys.executable, EX / "build_example.py", out], cwd=self.work, check=True)
        actual = out.read_text(encoding="utf-8")
        self.assertEqual(cache.read_bytes(), before)
        self.assertEqual(project(actual)["geometry"]["sheets"].keys(), project(original)["geometry"]["sheets"].keys())
        self.assertEqual(re.search(r"^const DWG_SHEETS = .*", actual, re.M)[0],
                         re.search(r"^const DWG_SHEETS = .*", original, re.M)[0])

    def test_offline_page_and_export(self):
        tool = self.work / "starter.html"
        self.run_node(tool)
        cli = self.work / "draft.html"
        self.run_node(cli, SAMPLE)
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1360, "height": 900})
            errors = []
            page.on("pageerror", lambda err: errors.append(str(err)))
            page.context.set_offline(True)
            page.goto(tool.as_uri())
            page.click("#sample")
            page.wait_for_function("document.querySelector('#result').textContent.includes('ready') || document.querySelector('.error')")
            self.assertEqual(errors, [])
            self.assertIn("Layout OK", page.inner_text("#result"))
            with page.expect_download() as dl:
                page.click("#download")
            saved = self.work / "saved.html"
            dl.value.save_as(saved)
            html = saved.read_text(encoding="utf-8")
            self.assertEqual(html, cli.read_text(encoding="utf-8"))
            self.assertIn("141 mph", html)
            self.assertNotIn("EX-003", html)
            # Preserve the complete original stylesheet, including font bytes.
            original = REFERENCE.read_text(encoding="utf-8")
            self.assertEqual(html.split("</style>")[0].split("<style>")[1],
                             original.split("</style>")[0].split("<style>")[1])

            def build(data):
                page.fill("#data", json.dumps(data))
                self.assertTrue(page.is_hidden("#download"))
                page.click("#build")
                page.wait_for_function("document.querySelector('#result').textContent.includes('ready') || document.querySelector('.error')")
                return page.inner_text("#result")

            data = json.loads(SAMPLE.read_text(encoding="utf-8"))
            data["openings"][1]["id"] = "01"
            self.assertIn("duplicate", build(data))
            data["openings"][1]["id"] = "06"
            data["openings"][1]["leftAdd"] = 99
            self.assertIn("leftAdd", build(data))
            data["openings"][1]["leftAdd"] = 0
            data["openings"][1]["offset"] = 580
            self.assertIn("offset", build(data))
            data["openings"][1]["offset"] = 72
            data["openings"][1].update(width=97.125, unitWidth=97.125)
            data["openings"][0]["room"] = "Study"
            data["address"] = None
            data["notes"] = "</script><script>throw Error('unsafe')</script> $&"
            data["wind"]["exposure"] = None
            data["permit"] = ""
            data["openings"][0]["leftAdd"] = None
            self.assertIn("Layout OK", build(data))
            with page.expect_download() as dl:
                page.click("#download")
            changed = dl.value.path().read_text(encoding="utf-8")
            for stale in ("123 Example St", "Living room", 'NEW 2\\" MIN.', '4\\" WIDE ACCESS', "<script>throw"):
                self.assertNotIn(stale, changed)
            cover = project(changed)["geometry"]["sheets"]["S0.0"]["panels"]
            self.assertIn("No nominal clearance at 06", cover[7]["html"])
            self.assertIn("exposure", cover[8]["html"])
            self.assertNotIn("<table", cover[8]["html"])
            frame = page.frame_locator("#canvas iframe")
            self.assertEqual(frame.get_by_text("Position TBC", exact=True).count(), 1)
            page.fill("#data", "Here is the JSON:\n```json\n" + SAMPLE.read_text(encoding="utf-8") + "\n```\nPaste it in the starter.")
            page.click("#build")
            page.wait_for_function("document.querySelector('#result').textContent.includes('ready') || document.querySelector('.error')")
            self.assertIn("Layout OK", page.inner_text("#result"))
            data = {"openings": [{"kind": "new", "id": "X", "room": "Study", "width": 36, "height": 16}]}
            self.assertIn("Layout OK", build(data))

            # Exercise the exported file, including native scale checks and title drawer.
            page.goto(saved.as_uri())
            page.wait_for_function("window.__ready")
            self.assertEqual(errors, [])
            self.assertEqual(page.evaluate("window.__errors"), [])
            self.assertEqual(page.evaluate("window.__audit"), [])
            self.assertEqual(page.locator(".sheet").evaluate_all("s => s.map(x => x.dataset.sheet)"),
                             ["S0.0", "A1.0", "S1.0"])
            # The audit cannot see this: the wind tables must stay note-sized, not take the title block's styles.
            sizes = page.locator(".ccw th, .ccw td").evaluate_all("c => c.map(x => parseFloat(getComputedStyle(x).fontSize) * .75)")
            self.assertGreater(len(sizes), 20)
            self.assertLess(max(sizes), 13)
            self.assertEqual(page.locator("svg.sk").count(), 10)
            self.assertEqual(page.locator("svg.cadv").count(), 4)
            self.assertEqual(page.locator(".tb-open b").all_text_contents(), ["9"] * 3)
            page.click('[data-a="edit"]')
            self.assertEqual(page.locator('[data-path="status"]').count(), 0)
            self.assertEqual(page.locator('[data-path="project.address"]').count(), 1)
            pdf = page.pdf(prefer_css_page_size=True, print_background=True)
            self.assertEqual(len(re.findall(rb"/Type\s*/Page\b", pdf)), 3)
            self.assertRegex(pdf, rb"/MediaBox\s*\[0 0 2592 1728\]")
            browser.close()
