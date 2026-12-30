"""release_check.py: hidden content fails, a clean sheet passes, a light copy matches, a signed file is left alone."""
import contextlib
import io
from pathlib import Path
import random
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/oasis-blueprints/scripts"))
import release_check  # noqa: E402

try:
    import pymupdf
    from PIL import Image
except ImportError:
    pymupdf = None


@unittest.skipIf(pymupdf is None, "PyMuPDF and Pillow are not installed")
class ReleaseCheck(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.pdf = Path(t.name) / "set.pdf"
        self.doc = pymupdf.open()
        self.page = self.doc.new_page(width=2592, height=1728)
        self.page.insert_text((200, 200), "FLOOR PLAN", fontsize=24)
        self.page.draw_rect((900, 80, 1500, 120), fill=(.09, .13, .23))
        self.page.insert_text((950, 108), "RELEASED FOR CONSTRUCTION", fontsize=18, color=(1, 1, 1))   # white on navy shows

    def run_check(self, **k):
        self.doc.save(self.pdf)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = release_check.check(self.pdf, **k)
        return code, out.getvalue()

    def test_clean_sheet_passes(self):
        code, out = self.run_check()
        self.assertEqual(code, 0, out)

    def test_hidden_content_fails(self):
        def white(): self.page.insert_text((300, 900), "secret words", color=(1, 1, 1))
        def invisible(): self.page.insert_text((300, 900), "secret words", render_mode=3)
        def covered(): self.page.insert_text((300, 900), "secret words"), self.page.draw_rect((290, 880, 420, 910), color=(1, 1, 1), fill=(1, 1, 1))
        def outside(): self.page.insert_text((3000, 900), "secret words")
        def tiny(): self.page.insert_text((300, 900), "secret words", fontsize=.5)
        def path(): self.page.insert_text((300, 900), "/home/someone/job.json")
        def note(): self.page.add_text_annot((300, 900), "secret words")
        def attached(): self.doc.embfile_add("a.json", b"{}")
        def xmp(): self.doc.set_xml_metadata("<x>secret</x>")
        for plant in (white, invisible, covered, outside, tiny, path, note, attached, xmp):
            with self.subTest(plant.__name__):
                self.setUp()
                plant()
                code, out = self.run_check()
                self.assertEqual(code, 2, out)
                self.assertIn("HIDDEN", out)

    def heavy(self):
        rnd = random.Random(1)
        sh = self.page.new_shape()
        for _ in range(90000):
            x, y = rnd.uniform(200, 1500), rnd.uniform(300, 1500)
            sh.draw_line((x, y), (x + rnd.uniform(-6, 6), y + rnd.uniform(-6, 6)))
        sh.finish(width=.5)
        sh.commit()
        self.page.draw_circle((1900, 700), 90, color=(0, 0, 0), fill=(.69, .69, .69))      # gray must not turn black

    def test_light_copy_matches_and_leaves_the_original(self):
        self.heavy()
        code, out = self.run_check(limit_mb=.05)
        self.assertEqual(code, 0, out)
        light = self.pdf.with_name("set-light.pdf")
        self.assertTrue(light.is_file(), out)
        self.assertLess(light.stat().st_size, self.pdf.stat().st_size)
        self.assertIn("FLOOR PLAN", pymupdf.open(self.pdf)[0].get_text())
        gray = pymupdf.open(light)[0].get_pixmap().pixel(1900, 700)
        self.assertTrue(all(abs(v - 176) < 12 for v in gray), gray)
        self.assertEqual(pymupdf.open(light)[0].rect, self.page.rect)

    def test_a_sheet_that_does_not_match_stays_as_drawn(self):
        self.heavy()
        real, release_check.as_images = release_check.as_images, lambda page, target: target.draw_rect((0, 0, 900, 900), fill=(0, 0, 0))
        self.addCleanup(setattr, release_check, "as_images", real)
        code, out = self.run_check(limit_mb=.05)
        self.assertIn("did not match", out)
        self.assertFalse(self.pdf.with_name("set-light.pdf").exists())

    def test_signed_file_is_refused_untouched(self):
        x = self.doc.get_new_xref()
        self.doc.update_object(x, "<</Type/Sig/ByteRange[0 10 20 10]>>")
        self.doc.xref_set_key(self.doc.pdf_catalog(), "TestSig", "%d 0 R" % x)
        self.doc.save(self.pdf)
        before = self.pdf.read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            code = release_check.check(self.pdf)
        self.assertEqual(code, 3)
        self.assertEqual(self.pdf.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
