"""The wind components and cladding kit (wind-cc-kit/). Needs Node; skipped without it. Needs no browser.

Runs the kit's verification cases, renders the sample, and checks that the built sample page is current.
Run from the repository root: python -m unittest tests.test_wind_cc_kit -v
"""
from pathlib import Path
import json
import shutil
import subprocess
import unittest

KIT = Path(__file__).resolve().parents[1] / "wind-cc-kit"
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node is not installed")
class WindKit(unittest.TestCase):
    def node(self, script):
        return subprocess.run([NODE, "-e", script], cwd=KIT, capture_output=True, text=True)

    def test_verification_cases(self):
        r = subprocess.run([NODE, str(KIT / "test" / "cc-wind.test.js")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_sample_renders_and_agrees_with_the_engine(self):
        r = self.node("const K=require('./cc-wind-panels.js'),s=require('./example/sample_wind.json'),o=K.render(s),c=o.result;"
                      "console.log(JSON.stringify({kh:c.site.Kh,z3:c.roofs[0].zones.z3.asd,html:o.pressures,zones:o.zones.length,par:o.parameters.length}))")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertAlmostEqual(out["kh"], 0.573, places=3)          # Exposure B below 30 ft: z = 15 ft, not 30 ft
        self.assertIn("%.1f" % abs(out["z3"]), out["html"])           # the table prints what the engine computed
        self.assertIn("Eq. 30.3-1", out["html"])
        self.assertGreater(out["zones"], 500)
        self.assertGreater(out["par"], 500)

    def test_missing_input_is_an_open_item_not_a_guess(self):
        r = self.node("const K=require('./cc-wind-panels.js'),s=Object.assign({},require('./example/sample_wind.json'));delete s.V;"
                      "const o=K.render(s);console.log(JSON.stringify([o.pressures,o.parameters]))")
        self.assertEqual(r.returncode, 0, r.stderr)
        pressures, parameters = json.loads(r.stdout)
        self.assertIn("Open item", pressures)
        self.assertNotIn("psf (0.6", pressures)
        self.assertIn("Not set", parameters)

    def test_built_sample_is_current(self):
        built = (KIT / "example" / "wind-sheet.html").read_text(encoding="utf-8")
        for name in ("cc-wind.js", "cc-wind-diagram.js", "cc-wind-panels.js"):
            self.assertIn((KIT / name).read_text(encoding="utf-8"), built, name + " changed: run python wind-cc-kit/example/build_example.py")

    # ---- Review 08 regression cases ----------------------------------------------------------------------------

    def render(self, edit):
        """Render the sample after `edit` (JavaScript that changes the spec `s`); returns the panels as text."""
        r = self.node("const K=require('./cc-wind-panels.js'),s=JSON.parse(JSON.stringify(require('./example/sample_wind.json')));" + edit +
                      ";let o;try{o=K.render(s)}catch(e){console.log(JSON.stringify({threw:e.message}));process.exit(0)}"
                      "const t=h=>h.replace(/<style[\\s\\S]*?<\\/style>/g,'').replace(/<svg[\\s\\S]*?<\\/svg>/g,' ').replace(/<[^>]+>/g,' ').replace(/\\s+/g,' ');"
                      "console.log(JSON.stringify({pressures:t(o.pressures),parameters:t(o.parameters),zones:t(o.zones),open:o.result.open,unsupported:o.result.unsupported}))")
        self.assertEqual(r.returncode, 0, r.stderr)
        out = json.loads(r.stdout)
        self.assertNotIn("threw", out, "render() must not throw: the sheet would be left with three empty panels")
        return out

    def test_zone_drawing_cases(self):
        r = subprocess.run([NODE, str(KIT / "test" / "cc-wind-diagram.test.js")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_roof_slope_is_an_open_item_not_a_flat_roof(self):
        # No pitch, no roof block, or a slope typed as text: each used to print pressures (for a flat roof, or for the
        # 27 to 45 degree gable figure) with the roof attributed to the engineer.
        for edit in ("s.roof={type:'gable'}", "delete s.roof", "s.roof={type:'gable',pitch:'3:12'}",
                     "s.roof={type:'gable',theta:'14 deg'}", "s.roof={type:'hip',theta:'14 deg'}", "s.roof={type:'gable',pitch:null}"):
            out = self.render(edit)
            self.assertIn("Open item", out["pressures"], edit)
            self.assertIn("roof slope", out["pressures"], edit)
            self.assertNotIn("psf (0.6", out["pressures"], edit)
            self.assertNotIn("NaN", out["pressures"] + out["parameters"], edit)
            self.assertNotIn("Low slope", out["parameters"], edit)
            # "Not set" marks what is not known: the roof, and the mean roof height that depends on its slope. The
            # enclosure, which is in the sample, is still shown.
            self.assertEqual(out["parameters"].count("Not set"), 2, edit)
            self.assertIn("Mean roof height Not set", out["parameters"], edit)
            self.assertIn("Enclosure Enclosed", out["parameters"], edit)
            self.assertEqual(out["open"], ["roof slope (roof.pitch or roof.theta, as a number)"], edit)

    def test_slope_of_zero_is_still_a_slope(self):
        out = self.render("s.roof={type:'gable',pitch:0}")                 # control: a real flat roof
        self.assertEqual(out["open"], [])
        self.assertIn("Fig. 30.3-2A", out["pressures"])
        self.assertIn("Low slope, 0:12", out["parameters"])

    def test_roof_shape_and_ridge_height_are_not_assumed(self):
        out = self.render("s.roof={pitch:3}")                              # 14 degrees with no shape: gable and hip differ
        self.assertIn("roof type", out["pressures"])
        self.assertNotIn("psf (0.6", out["pressures"])
        out = self.render("delete s.ridgeHeight")                          # 14 degrees: the eave height is not the mean roof height
        self.assertIn("ridge height or mean roof height", out["pressures"])
        self.assertNotIn("psf (0.6", out["pressures"])
        out = self.render("delete s.ridgeHeight;s.roof={type:'gable',pitch:2}")   # control: 9.5 degrees, eave height is h
        self.assertEqual(out["open"], [])
        self.assertIn("h = 10 ft", out["parameters"])

    def test_walls_only_without_a_slope_takes_no_wall_reduction(self):
        # V = 140 mph, Exposure B, h = 13 ft (Kh at 15 ft = 0.573): qh = 0.00256 x 0.573 x 140^2 = 28.76 psf.
        # Zone 5 at 10 SF, ASD: 0.6 x 28.76 x 0.85 x (-1.4 - 0.18) = -23.2 psf. With the 10% reduction of Fig. 30.3-1
        # it would be 0.6 x 28.76 x 0.85 x (-1.26 - 0.18) = -21.1 psf, which needs a roof slope known to be 10 degrees or less.
        out = self.render("delete s.roof;delete s.eaveHeight;delete s.ridgeHeight;s.h=13;s.walls_only=true")
        self.assertEqual(out["open"], [])
        self.assertIn("Zone 5, wall corners, negative \u221223.2", out["pressures"])
        self.assertNotIn("Low slope", out["parameters"])
        self.assertNotIn("Not set", out["parameters"])
        out = self.render("s.roof={type:'gable',pitch:2};delete s.eaveHeight;delete s.ridgeHeight;s.h=13;s.walls_only=true")   # control: 9.5 degrees
        self.assertIn("Zone 5, wall corners, negative \u221221.1", out["pressures"])

    def test_missing_enclosure_is_an_open_item_not_an_enclosed_building(self):
        # "Enclosed" has the smallest internal pressure of the three classes. It used to be filled in, and credited to
        # the engineer in the parameters panel, when the spec said nothing.
        out = self.render("delete s.enclosure")
        self.assertIn("Open item", out["pressures"])
        self.assertIn("enclosure", out["pressures"])
        self.assertNotIn("psf (0.6", out["pressures"])
        self.assertNotIn("Enclosed", out["parameters"])
        out = self.render("s.enclosure='partiallyEnclosed'")               # control: the stated class is used
        self.assertEqual(out["open"], [])
        self.assertIn("0.55", out["parameters"])

    def test_narrow_low_slope_roof_prints_no_zone_1(self):
        # 20 ft wide with h = 30 ft: the 0.6 h = 18 ft Zone 2 strips meet, so the figure's Zone 1 is not on this roof.
        narrow = "s.V=160;s.exposure='C';s.roof={type:'gable',theta:3};delete s.eaveHeight;delete s.ridgeHeight;s.h=30;s.areas=[10];s.plan={width:20,length:60}"
        out = self.render(narrow)
        self.assertEqual(out["open"], [])
        self.assertNotIn("Zone 1,", out["pressures"])
        self.assertNotIn("61.6", out["pressures"])                         # the Zone 1 value, ASD
        self.assertIn("Zone 2, edge strip, uplift \u221281.3", out["pressures"])
        self.assertIn("Zone 3, corners, uplift \u2212110.8", out["pressures"])
        self.assertIn("no Zone 1", out["pressures"])
        self.assertNotIn("Zone 1 ", out["zones"])                          # legend
        out = self.render(narrow.replace("width:20,length:60", "width:50,length:100"))   # control: 50 ft is wider than 1.2 h
        self.assertIn("Zone 1, field, uplift \u221261.6", out["pressures"])
        self.assertIn("Zone 1 ", out["zones"])

    def test_what_the_engine_does_not_cover_is_said_on_the_sheet(self):
        for edit, why in (("s.roof={type:'monoslope',theta:5}", "Monoslope"), ("s.roof={type:'monoslope',theta:12}", "Monoslope"),
                          ("s.roof={type:'Hip',pitch:3}", "roofType"), ("s.roof={type:'gable',theta:46}", "between 0 and 45"),
                          ("s.roof={type:'gable',pitch:-3}", "between 0 and 45"), ("delete s.eaveHeight;delete s.ridgeHeight;s.h=61", "60 ft")):
            out = self.render(edit)
            self.assertIn("Not covered by this kit", out["pressures"], edit)
            self.assertIn(why, out["pressures"], edit)
            self.assertNotIn("psf (0.6", out["pressures"], edit)
        out = self.render("s.roof={type:'monoslope',theta:3}")              # control: a monoslope roof up to 3 degrees is Fig. 30.3-2A
        self.assertEqual(out["unsupported"], [])
        self.assertIn("Fig. 30.3-2A", out["pressures"])
        out = self.render("delete s.eaveHeight;delete s.ridgeHeight;s.h=61;s.walls_only=true")   # control: walls over 60 ft
        self.assertEqual(out["unsupported"], [])
        self.assertIn("Fig. 30.4-1", out["pressures"])


if __name__ == "__main__":
    unittest.main()
