"""Rewrite the drawing pages of this example inside ../cadset.js from pdraw.py.

Every drawing of the set (site plan, plans, elevations, details, roof wind zones) is drawn by pdraw.py with the
small kit in det.py, as SVG in paper inches. cadset.js keeps them as pages of its CAD sheet data (DWG_SHEETS, the
last line of the file), one page per drawing, named "S" + the drawing's function name. The panels in
../project.json place them by page and crop. The A0.0 symbols legend ("hA00") is CAD sheet data and is not touched.

python examples/sheet-sets/detached-patio-cover/source/make_pages.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pdraw

NAMES = ('site_plan', 'fdn_plan', 'roof_framing', 'elev_front', 'elev_side', 'det_footing', 'det_spread', 'det_beam_post',
         'det_rafter', 'det_diaphragm', 'roof_wind_zones')
JS = os.path.join(HERE, '..', 'cadset.js')
KEY = 'const DWG_SHEETS = '

src = open(JS, encoding='utf-8').read()
i = src.index(KEY) + len(KEY); pages, end = json.JSONDecoder().raw_decode(src[i:])
for k in NAMES:
    svg, w, h = getattr(pdraw, k)()
    pages['S' + k] = {'name': k, 'box': [0, 0, 36, 24], 'groups': [], 'svg': svg}
out = src[:i] + json.dumps(pages, ensure_ascii=False, separators=(',', ':')) + src[i + end:]
open(JS, 'w', encoding='utf-8', newline='\n').write(out)
print('wrote', len(NAMES), 'drawing pages into cadset.js')
