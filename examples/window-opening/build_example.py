"""Example sheet set: window opening modifications in an existing 8" concrete block house, as a HOMEOWNER DRAFT for the engineer.
python3 build_example.py [template.html] out.html
Three sheets: S0.0 scope, wind pressures (wind-cc-kit) and structural notes; A1.0 floor plan, elevations, window installation; S1.0 opening details.
Drawings: bdraw_ex.py. The layout, the dimensions and the details are drawn; everything the engineer decides or confirms is red and listed as an open item.
No real address, owner, firm, permit or survey: the house and the lot are made up. The wind speed is a real look-up for a public address in Tampa (see README)."""
import sys, json, re, io, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bdraw_ex as T
if len(sys.argv) not in (2, 3):
    sys.exit("usage: python build_example.py [template.html] out.html")
src = sys.argv[1] if len(sys.argv) == 3 else os.path.join(HERE, 'window-opening-homeowner-draft.html')
out = sys.argv[-1]
if os.path.realpath(src) == os.path.realpath(out):
    sys.exit("Choose an output different from the input template.")
H = io.open(src, encoding='utf-8').read()
key = 'const DWG_SHEETS = '; i = H.index(key) + len(key); DW, end = json.JSONDecoder().raw_decode(H[i:])
m = re.search(r'<script type="application/json" id="project">(.*?)</script>', H, re.S); R = json.loads(m.group(1))
# Both the public S0.0 example and the older A0.0 template use the job panel.
sheets = R['geometry']['sheets']
kinds = {p['kind']: p for name in ('A0.0', 'S0.0')
         for p in sheets.get(name, {}).get('panels', []) if p.get('kind')}
if 'job' not in kinds:
    sys.exit("No job panel in template. Omit the template path to use the bundled window set.")
# ---------- wind (wind-cc-kit): the owner's inputs are in windkit/wind_spec.json ----------
# Keep the checkout read-only and independent builds isolated.
wind = subprocess.check_output(['node', os.path.join(HERE, 'windkit', 'gen_wind.js'), '--stdout'])
WND = json.loads(wind); WN_ = WND['nums']; SPEC = json.load(io.open(os.path.join(HERE, 'windkit', 'wind_spec.json'), encoding='utf-8'))
def _ccw(h):
    parts = re.split(r'(<svg.*?</svg>)', h, flags=re.S)
    for i_ in range(0, len(parts), 2): parts[i_] = re.sub(r'class="([^"]*)"', lambda m_: 'class="%s"' % ' '.join(t if t == 'ccw' else 'ccw-' + t for t in m_.group(1).split()), parts[i_])
    return ''.join(parts)
WND['css'] = re.sub(r'\.ccw \.(\w+)', r'.ccw .ccw-\1', WND['css']).replace('td.s{', 'td.ccw-s{')
for k_ in ('parameters', 'zones', 'pressures'): WND[k_] = _ccw(WND[k_])
w10, w20 = WN_['walls'][0], WN_['walls'][1]
# ---------- drawings ----------
DRAW = {'sp': T.site_plan(7.2, 7.06), 'plan': T.plan(), 'wj': T.win_details(), 'jp': T.det_jamb_plan(), 'js': T.det_jamb_sec(), 'ep': T.det_epoxy()}
for k in ('01', '02', '03'):
    DRAW['s' + k] = T.selev(k); DRAW['e%s0' % k] = T.elev(k, 0); DRAW['e%s1' % k] = T.elev(k, 1)
PAGES = {}
for k, (svg, w, h) in DRAW.items(): PAGES['S' + k] = {'name': k, 'box': [0, 0, 36, 24], 'groups': [], 'svg': svg}
def panel(k, num, title, x, y, scale, note=''):
    return {'page': 'S' + k, 'crop': [0, 0, DRAW[k][1], DRAW[k][2]], 'x': round(x, 2), 'y': round(y, 2), 'w': round(DRAW[k][1] + .2, 2), 'h': round(DRAW[k][2] + 1.0, 2), 'num': num, 'title': title, 'noOverlay': True, 'note': note, **({'nts': True} if scale is None else {'scale': scale})}
nx = lambda p: round(p['x'] + p['w'] + .12, 2); ny = lambda p: round(p['y'] + p['h'] + .12, 2)
cn = lambda rows: ''.join('<p>%s</p>' % r for r in rows)
red = lambda t: '<span style="color:var(--eor)">%s</span>' % t
ul = lambda items, fs=None: '<ul style="margin:0;padding-left:1.2em%s">' % (';font-size:%spt' % fs if fs else '') + ''.join('<li style="margin-bottom:.07in">%s</li>' % t for t in items) + '</ul>'
def tbl(head, rows, fs=11):
    td = 'padding:2.5pt 10pt 2.5pt 0;border-bottom:.5pt solid var(--rule);vertical-align:top'
    return ('<table style="border-collapse:collapse;width:100%%;font-size:%spt;line-height:1.3"><tr>%s</tr>%s</table>' % (fs, ''.join('<th style="text-align:left;padding:0 10pt 3pt 0;border-bottom:1pt solid var(--ink)">%s</th>' % h for h in head),
            ''.join('<tr>%s</tr>' % ''.join('<td style="%s">%s</td>' % (td, c) for c in r) for r in rows)))
TBC = red('<b>TBC</b>')
OPEN = [
 {'key': 'wind', 'title': 'Wind speed and exposure', 'text': 'V = %d mph (ASCE 7-22, Risk Category II) is the owner\'s look-up in the ASCE Hazard Tool, and Exposure %s is the owner\'s choice. Engineer to confirm.' % (SPEC['V'], SPEC['exposure'])},
 {'key': 'press', 'title': 'Wind pressures', 'text': 'The pressures on this sheet are computed from those inputs. Engineer to confirm before the windows are ordered.'},
 {'key': 'tb', 'title': 'Existing tie beam', 'text': 'Shown as the lintel over the wider openings. Size and bars to be field verified; the engineer confirms it can span the new widths or designs a new lintel.'},
 {'key': 'jamb', 'title': 'New jamb reinforcing', 'text': 'Bar size and grade, lap length and grout strength by the engineer.'},
 {'key': 'dowel', 'title': 'Drilled and epoxied dowels', 'text': 'Embedment, hole diameter and adhesive product by the engineer.'},
 {'key': 'exist', 'title': 'Existing construction', 'text': 'Wall, tie beam and footing are drawn as typical for the house. To be verified from the original plans or on site.'},
 {'key': 'prod', 'title': 'Window products', 'text': 'Florida product approval numbers to come from the window supplier\'s quote.'},
 {'key': 'site', 'title': 'Site plan', 'text': 'Drawn from the owner\'s measurements. To be replaced with the survey or the county parcel map.'}]
RES = lambda no, name, what: {'no': no, 'type': 'cad', 'name': name, 'what': what}
P = {k: R[k] for k in ('geometry',) if k in R}
for k in R:
    if k not in P and k not in ('firm', 'project', 'people', 'issue', 'summary', 'scope', 'criteria', 'notes', 'facts', 'steps', 'openItems', 'sheets', 'sheetsHidden', 'status', 'quantities', 'approvals', 'contacts'): P[k] = R[k]
P.update({'status': 'draft',
 'project': {'title': 'Window Opening Modifications', 'subtitle': 'Homeowner draft: two window openings widened and one new window opening in an existing 8" CMU house', 'number': 'EX-003', 'address': '123 Example St', 'locality': 'Tampa, FL 00000', 'permit': '', 'use': 'Example set. A homeowner\'s draft for the engineer: not engineered, not for permit.'},
 'people': {'drawnBy': 'Owner', 'checkedBy': ''},
 'issue': {'copyright': 'Example sheet set.', 'date': '2026-12-19', 'revisions': [], 'internal': []},
 'summary': {'headline': 'Two existing window openings are widened and one small window opening is added in the 8" concrete block walls.',
             'text': 'Living room 96" wide, kitchen 72" wide, bath 36" x 18". A new vertical bar in a grouted cell at each new jamb. Red items are for the engineer.',
             'howToRead': 'S0.0 for the scope, the wind pressures and the notes, A1.0 for where the work is and how the windows go in, S1.0 for the structural work at each opening. Blue is new work. Red is for the engineer to confirm or decide.'},
 'scope': [], 'criteria': [], 'notes': [], 'facts': [], 'steps': [], 'openItems': OPEN, 'sheetsHidden': [],
 'sheets': [RES('S0.0', 'Scope, wind pressures and structural notes', 'Scope of work, site plan, components and cladding pressures, opening schedule, product approvals, open items, structural notes.'),
            RES('A1.0', 'Floor plan, elevations and window installation', 'Where the work is, existing and proposed elevations, window jamb / head / sill.'),
            RES('S1.0', 'Opening details', 'Structural elevation of each opening, new jamb reinforcing, drilled and epoxied dowels.')]})
P['sheets'][0]['type'] = 'cover'
P['firm'] = {'name': 'Your Company', 'wordmark': 'Your Company', 'lines': ['Street address', 'City, State ZIP', 'License no.', 'Phone', 'website']}
G = {}; P['geometry'] = dict(R['geometry']); P['geometry'] = {k: v for k, v in P['geometry'].items() if k not in ('callBeforeYouDig',)}; P['geometry']['sheets'] = G; P['geometry']['textEdits'] = []; P['geometry']['source'] = 'Drawings: bdraw_ex.py.'
# ---------- S0.0 ----------
SCOPE = cn(['<b>WHAT THESE PLANS COVER.</b> The structural changes to three window openings in the existing 8" concrete block exterior walls, and the installation of the windows in those openings (direct set in the masonry, anchorage, sealing, product approvals).',
    '<b>OPENING 01, LIVING ROOM (FRONT).</b> Widen the existing opening from about 72" to 96". Height unchanged.', '<b>OPENING 02, KITCHEN (REAR).</b> Widen the existing opening from about 48" to 72". Height unchanged.',
    '<b>OPENING 03, BATH (LEFT SIDE).</b> New opening 36" wide x 18" high, under the tie beam.',
    '<b>STRUCTURE.</b> The existing concrete tie beam stays and spans the openings, if the engineer confirms it. A new vertical bar in a grouted cell at each new jamb, drilled and epoxied into the footing and into the tie beam. Stucco and interior finishes patched to match.',
    '<b>HOMEOWNER DRAFT.</b> Prepared by the owner for the engineer. Items in red are for the engineer to confirm or decide. Not for permit or construction until an engineer has completed and sealed the set.',
    '<b>NOT IN THIS SCOPE.</b> The roof, and any electrical, plumbing or mechanical work other than protecting or relocating what is found in the walls being cut.'])
SCHED = tbl(['No.', 'Room', 'Masonry opening', 'Window', 'Required pressure (ASD)'], [
    ['01', 'Living room', '96" x 48"', '95 1/2" x 47 1/2" horizontal roller', red('+%.1f / %.1f psf' % (w20['pos'], w20['z5']))], ['02', 'Kitchen', '72" x 36"', '71 1/2" x 35 1/2" horizontal roller', red('+%.1f / %.1f psf' % (w10['pos'], w10['z5']))],
    ['03', 'Bath', '36" x 18"', '35 1/2" x 17 1/2" fixed', red('+%.1f / %.1f psf' % (w10['pos'], w10['z5']))]], 10.5)
SCHED += '<p style="margin:.08in 0 0;font-size:9.5pt">Pressures are for the wall corner zone (zone 5), at 20 sq ft for opening 01 and at 10 sq ft for openings 02 and 03. Windows are set directly in the masonry openings, without wood bucks. The contractor and the window installer are responsible for field verifying all opening requirements and dimensions against the Florida product approval of each window, and for ensuring that each window fits its opening, before masonry is cut and before the windows are ordered or installed.</p>'
PA = tbl(['Opening', 'Type', 'Product', 'FL approval', 'Impact'], [['01', 'Horizontal roller', 'Impact window, from the window supplier\'s quote', TBC, 'Yes'], ['02', 'Horizontal roller', 'Impact window, from the window supplier\'s quote', TBC, 'Yes'], ['03', 'Fixed', 'Impact window, from the window supplier\'s quote', TBC, 'Yes']], 10.5)
PA += '<p style="margin:.08in 0 0;font-size:9.5pt">Each window is rated for the required pressure in the opening schedule and is impact rated (large missile). Installed per the manufacturer\'s approved installation instructions.</p>'
sn0 = io.open(os.path.join(HERE, 's00_notes.html'), encoding='utf-8').read()
def drop(h, a, z): i_ = h.index('<h4>%s</h4>' % a); j_ = h.index('<h4>%s</h4>' % z, i_) if z else len(h); return h[:i_] + h[j_:]
for a_, z_ in (('SHALLOW FOUNDATIONS', 'REINFORCED CONCRETE'), ('STRUCTURAL STEEL', None)): sn0 = drop(sn0, a_, z_)
for a_, z_ in (('<td>V = 141 mph</td>', '<td>V = %d mph</td>' % SPEC['V']), ("<td>Mean Roof Height</td><td>13'</td>", "<td>Mean Roof Height</td><td>%d'</td>" % round(WN_['h'])), ('<tr><td>Gust-Effect Factor</td><td>G= 0.9</td></tr>', ''), ('<td>Exposure</td><td>B</td>', '<td>Exposure</td><td>%s</td>' % SPEC['exposure']),
               ('<tr><td>Deck</td><td>60 psf</td><td>10 psf</td></tr>', ''), ('<tr><td>Attic</td><td>10 psf</td><td>5 psf</td></tr>', ''), ('<tr><td>Floor</td><td>40 psf</td><td>20 psf</td></tr>', '')):
    assert a_ in sn0, a_[:40]; sn0 = sn0.replace(a_, z_)
sn0 += '<h4>THIS PROJECT</h4><ol>' + ''.join('<li>%s</li>' % t for t in [red('Existing construction is taken as 8" C.M.U. walls with stucco, a concrete tie beam at the top of the wall and a concrete footing or thickened slab edge. To be verified from the original plans or on site.'),
    'Shore the roof trusses bearing on the tie beam each side of an opening before any masonry is removed, and keep the shores until the engineer\'s requirements for the new jambs are met. Shoring is designed and installed by the contractor.',
    'Saw-cut the new jamb lines full depth before removing masonry. Do not over-cut into the tie beam or the sill course.',
    red('New vertical bars, grout and epoxy adhesive: sizes, grades, strengths and products by the engineer.'),
    'Existing utilities: before cutting, locate any plumbing vents, piping, wiring or other utilities in the walls to be cut. Protect them or relocate them as required by the Florida Building Code. No damage to them during the work.',
    'Notify the engineer before proceeding if the tie beam, the footing or the existing reinforcing is not as described, or if cracked or hollow masonry is found at a jamb.']) + '</ol>'
SNS = ('<style>.sn6 h4{font:700 9.5pt/1.1 "Barlow Semi Condensed",sans-serif;letter-spacing:.09em;text-transform:uppercase;color:#fff;background:#16213a;padding:.04in .08in;margin:.09in 0 .05in;break-after:avoid}.sn6 h4:first-child{margin-top:0}'
       '.sn6 ol,.sn6 ul{margin:0;padding-left:1.5em}.sn6 li{margin-bottom:.035in}.sn6 p{margin:.03in 0}.sn6 table{border-collapse:collapse;margin:.04in 0 .05in;break-inside:avoid}.sn6 th,.sn6 td{border:.5pt solid #b9c2d0;padding:1pt 6pt;text-align:left;font-weight:500}.sn6 th{background:#eef1f6;font-weight:700}.sn6 ol.al{list-style:lower-alpha}</style><div class="sn6">' + sn0 + '</div>')
idx_html = '<table style="border-collapse:collapse;width:100%;font-size:12pt;line-height:1.4">' + ''.join('<tr><td style="padding:2pt 10pt 2pt 0;font-weight:700;border-bottom:.5pt solid var(--rule)">%s</td><td style="padding:2pt 0;border-bottom:.5pt solid var(--rule)">%s</td></tr>' % (s['no'], s['name']) for s in P['sheets']) + '</table>'
OPN = ''.join('<p style="break-inside:avoid;margin:0 0 .04in;color:var(--eor)"><b>%d. %s.</b> %s</p>' % (n + 1, o['title'], o['text']) for n, o in enumerate(OPEN))
HOWM = cn(['Drawn by the owner with this sheet framework: the floor plan and the openings from tape measurements, the wind speed from the ASCE Hazard Tool, the details from the framework\'s library.',
           'It is a starting point for the engineer, who completes the red items, checks the rest and seals the set.'])
YB = 14.6
SP = panel('sp', 1, 'Site plan', 6.72, 6.42, '1" = 30\'-0"', 'Example lot. Use your survey or the county parcel map')
G['S0.0'] = {'panels': [{**kinds['job'], 'x': 0, 'y': 0, 'w': 6.6, 'h': 3.0}, {'html': SCOPE, 'cls': 'cn', 'size': 10.6, 'title': 'Scope of work', 'x': 0, 'y': 3.12, 'w': 6.6, 'h': 6.0},
    {'html': HOWM, 'cls': 'cn', 'size': 10.6, 'title': 'How this draft was made', 'x': 0, 'y': 9.24, 'w': 6.6, 'h': 2.7},
    {'html': idx_html, 'title': 'Sheet index', 'x': 0, 'y': 12.06, 'w': 6.6, 'h': round(YB - 12.18, 2)},
    {'html': WND['css'] + WND['parameters'], 'title': 'Wind design parameters', 'x': 6.72, 'y': 0, 'w': 7.4, 'h': 6.3}, SP,
    {'html': WND['zones'], 'title': 'Components and cladding zones', 'x': 14.24, 'y': 0, 'w': 7.6, 'h': 8.3},
    {'html': SCHED, 'title': 'Opening schedule and required pressures', 'x': 14.24, 'y': 8.42, 'w': 7.6, 'h': round(YB - 8.54, 2)},
    {'html': WND['css'] + WND['pressures'], 'title': 'Components and cladding design pressures (ASD)', 'x': 21.96, 'y': 0, 'w': 9.84, 'h': 7.9},
    {'html': PA, 'title': 'Florida product approvals: windows', 'x': 21.96, 'y': 8.02, 'w': 9.84, 'h': 2.9},
    {'html': OPN, 'cls': 'cn', 'size': 9.6, 'title': 'Open items: for the engineer', 'x': 21.96, 'y': 11.04, 'w': 9.84, 'h': round(YB - 11.16, 2)},
    {'html': SNS, 'columns': 6, 'size': 8.4, 'title': 'Structural notes', 'x': 0, 'y': YB, 'w': 31.8, 'h': round(22.6 - YB, 2)}]}
# ---------- A1.0 ----------
p1 = panel('plan', 1, 'Floor plan: where the work is', 0, 0, '1/4" = 1\'-0"', 'Interior walls for location only')
E_ = []; x_e = nx(p1); y_e = 0; n_ = 2
for k in ('01', '02', '03'):
    a = panel('e%s0' % k, n_, 'Opening %s, %s: existing' % (k, T.OP[k]['room'].lower()), x_e, y_e, '5/16" = 1\'-0"'); b = panel('e%s1' % k, n_ + 1, 'Opening %s: proposed' % k, nx(a), y_e, '5/16" = 1\'-0"'); E_ += [a, b]; y_e = ny(a); n_ += 2
xn = max(nx(p_) for p_ in E_); yb = round(max(ny(p1), y_e), 2)
wj = panel('wj', 8, 'Window jamb, head and sill', 0, yb, None, 'Direct set in the masonry opening. Typical at the three openings'); wj['h'] = round(22.6 - yb, 2); wj['w'] = 31.8
AN = ul(['The plan is drawn from the owner\'s tape measurements. Positions of the openings along the walls are approximate: field verify.',
    'Openings 01 and 02 widen to one side. Opening 03 is new. Heads stay at the underside of the tie beam; sills of 01 and 02 stay where they are.',
    'Windows are set directly in the masonry openings, without wood bucks: anchored and shimmed as the Florida product approval of each window requires, continuous sealant at the frame.',
    'Sills of openings 01 and 02 extended to the new width to match. New sill at opening 03: 2" min. poured or pre-cast concrete sill, sloped out.', 'Stucco patched to match at the new jambs, heads and sills; interior drywall and trim patched.'])
G['A1.0'] = {'panels': [p1] + E_ + [{'html': AN, 'cls': 'cn', 'size': 10.5, 'title': 'Plan and elevation notes', 'x': xn, 'y': 0, 'w': round(31.8 - xn, 2), 'h': round(yb - .12, 2)}, wj]}
# ---------- S1.0 ----------
s1 = panel('s01', 1, 'Opening 01, living room', 0, 0, '1/2" = 1\'-0"', 'Seen from outside'); s2 = panel('s02', 2, 'Opening 02, kitchen', nx(s1), 0, '1/2" = 1\'-0"', 'Seen from outside'); y2 = round(max(ny(s1), ny(s2)), 2)
js = panel('js', 4, 'New jamb reinforcing', 0, y2, '1" = 1\'-0"', 'Section through the grouted cell'); s3 = panel('s03', 3, 'Opening 03, bath', nx(js), y2, '1/2" = 1\'-0"', 'Seen from outside')
jp = panel('jp', 5, 'New jamb, plan', nx(js), ny(s3), '1 1/4" = 1\'-0"'); ep = panel('ep', 6, 'Drilled and epoxied dowel', nx(jp), ny(s3), '2" = 1\'-0"')
SEQ = ul(['1. Field verify the openings against the window units and their product approvals. Locate the tie beam bars with a rebar locator at each opening and report them to the engineer. Locate existing utilities in the walls to be cut.', '2. Shore the trusses each side of the opening.', '3. Saw-cut and remove the masonry shown REMOVE.',
    '4. At each new jamb: cut the access channel, drill and epoxy the two dowels, place the bar, grout the cell solid.', '5. Extend the sills (openings 01 and 02) and form the new sill (opening 03). Patch the stucco.', '6. Remove the shores when the engineer\'s requirements for the new jambs are met. Then install the windows.'], 10.5)
TBT = tbl(['Opening', 'Existing clear width', 'New clear width'], [[k, T.inch(T.OP[k]['e1'] - T.OP[k]['e0']) if T.OP[k]['e0'] is not None else 'none', T.inch(T.OP[k]['x1'] - T.OP[k]['x0'])] for k in ('01', '02', '03')], 10.5)
TBT += '<p style="margin:.1in 0 0;font-size:10.5pt;font-weight:700;color:var(--eor);border:1.5pt solid var(--eor);padding:.06in .09in">ENGINEER TO CHECK. The existing tie beam is shown as the lintel over these widths. Its size and bars are to be field verified. The engineer confirms it can span them or designs a new lintel. Do not cut masonry until this is confirmed.</p>'
xr = nx(s2); xt = nx(s3)
G['S1.0'] = {'panels': [s1, s2, js, s3, jp, ep, {'html': SEQ, 'cls': 'cn', 'size': 10.5, 'title': 'Sequence of work', 'x': xr, 'y': 0, 'w': round(31.8 - xr, 2), 'h': round(y2 - .12, 2)},
    {'html': TBT, 'title': 'Existing tie beam as the lintel', 'x': xt, 'y': y2, 'w': round(31.8 - xt, 2), 'h': s3['h']}]}
for no, g in G.items():
    for p_ in g['panels']:
        if 'x' in p_ and (p_['x'] + p_['w'] > 31.81 or p_['y'] + p_['h'] > 22.61 or p_['w'] < 1 or p_['h'] < 1): print('OVER', no, p_.get('title'), p_['x'], p_['y'], p_['w'], p_['h'])
# ---------- write ----------
H = H[:i] + json.dumps(PAGES, ensure_ascii=False, separators=(',', ':')) + H[i + end:]
m = re.search(r'<script type="application/json" id="project">(.*?)</script>', H, re.S)
H = H[:m.start(1)] + json.dumps(P, ensure_ascii=False).replace('</', '<\\/') + H[m.end(1):]
if '<div class="tb-qr">' in H:
    a = H.index('<div class="tb-qr">')
    H = H[:a] + H[H.index('<div class="tb-proj">', a):]
if not any(code in H for code in ('<b>IRC edition as adopted: TBD</b>', '<b>Florida Building Code, 8th Edition (2023)</b>')):
    sys.exit("Unexpected code block. Use the bundled window set as template.")
H = H.replace('<b>IRC edition as adopted: TBD</b>', '<b>Florida Building Code, 8th Edition (2023)</b>')
H = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="Example sheet set: window opening modifications, homeowner draft. S0.0, A1.0, S1.0">', H, count=1)
H = re.sub(r'<meta name="(author|copyright|generator)" content="[^"]*">', '', H)
H = H.replace('The Oasis-Blueprints DWG converter', 'The DWG converter')
H = re.sub(r'<title>[^<]*</title>', '<title>Window Opening Modifications · example homeowner draft</title>', H, count=1)
io.open(out, 'w', encoding='utf-8', newline='\n').write(H); print('wrote', out, len(H) // 1024, 'KB')
