"""Example: window opening modifications in an existing 8" concrete block house. Drawings, model inches.
A homeowner's draft for the engineer: the layout, the dimensions and the details are drawn; everything the engineer decides or confirms is in red.
The house, the lot and the opening sizes are made up."""
import math, itertools
from det import D, INK, MUT, RED, HAT, BLU, TINT, TINT2, GRAIN
HEAD, TB = 80.0, 96.0                       # underside and top of the tie beam above the slab
OP = {'01': dict(name='LIVING ROOM', room='Living room', W=160.0, x0=28.0, x1=124.0, e0=52.0, e1=124.0, h=48.0, lites=3, jambs='lr', win='HORIZONTAL ROLLER (XOX)'),
      '02': dict(name='KITCHEN', room='Kitchen', W=144.0, x0=36.0, x1=108.0, e0=36.0, e1=84.0, h=36.0, lites=2, jambs='lr', win='HORIZONTAL ROLLER (XO)'),
      '03': dict(name='BATH', room='Bath', W=120.0, x0=42.0, x1=78.0, e0=None, e1=None, h=18.0, lites=1, jambs='lr', win='FIXED')}
def fi(v):
    f_, i = divmod(round(v * 8) / 8, 12); w = int(i); fr = {0: '', .125: ' 1/8', .25: ' 1/4', .375: ' 3/8', .5: ' 1/2', .625: ' 5/8', .75: ' 3/4', .875: ' 7/8'}[round(i - w, 3)]
    return "%d'-%d%s\"" % (f_, w, fr)
def inch(v):
    w = int(v); fr = {0: '', .125: ' 1/8', .25: ' 1/4', .375: ' 3/8', .5: ' 1/2', .625: ' 5/8', .75: ' 3/4', .875: ' 7/8'}[round(v - w, 3)]; return '%d%s"' % (w, fr)
def _x(p1, p2, p3, p4):
    def o(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, p3) * o(p1, p2, p4) < 0 and o(p3, p4, p1) * o(p3, p4, p2) < 0
def lead(d, items, side, x, lo, hi, others=()):
    step = .105 * d.ts * 1.22 * d.d; n = len(items); hs = [len(it[1]) * step for it in items]
    gap = min(4.5 * step, max(.9 * step, (hi - lo - sum(hs)) / max(1, n - 1))); tot = sum(hs) + gap * (n - 1)
    ex = x - .21 * d.d if side == 'r' else x + .21 * d.d; best = None
    for perm in itertools.permutations(range(n)):
        ctr = sum(items[k][0][1] for k in perm) / n; top = min(hi, max(lo + tot, ctr + tot / 2)); y = top; segs = []; cost = 0
        for k in perm:
            segs.append(((ex, y + .04 * d.d), items[k][0], k, y)); cost += abs(y - hs[k] / 2 - items[k][0][1]); y -= hs[k] + gap
        cr = sum(1 for a in range(n) for b_ in range(a + 1, n) if _x(segs[a][0], segs[a][1], segs[b_][0], segs[b_][1])) + sum(1 for sg in segs for o in others if _x(sg[0], sg[1], o[0], o[1]))
        if best is None or (cr, cost) < best[0]: best = ((cr, cost), segs)
    for (p0, tg, k, y) in best[1]: d.ld(tg, (x, y), items[k][1], side, **({'c': items[k][2]} if len(items[k]) > 2 else {}))
    if best[0][0]: print('CROSSING', d.p, side, best[0][0])
    return [(sg[0], sg[1]) for sg in best[1]]
# ---------------------------------------------------------------- floor plan (partial)
def plan():
    d = D(48, 'pl', 1.0); F = 12.0; W, H = 50 * F, 34 * F; T = 8.0
    wall = lambda x0, y0, x1, y1: d.rc(x0, y0, x1, y1, w=.012, c=INK, fill='#c9ced6')
    wall(0, H - T, W, H); wall(0, 0, T, H); wall(0, 0, W, T); wall(W - T, 0, W, H)
    def opening(x0, y0, x1, y1, new, tag=None, lab=None, side='t'):
        d.rc(x0, y0, x1, y1, w=.02 if new else .008, c=BLU if new else MUT, fill='#eaf1ff' if new else '#fff')
        if tag:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; ox, oy = {'t': (0, 34), 'b': (0, -34), 'l': (-40, 0)}[side]
            d.ci(cx + ox, cy + oy, 11, w=.016, c=BLU, fill='#fff'); d.tx(cx + ox, cy + oy - 3.5, tag, a='middle', b=700, sz=.12, c=BLU); d.pl([(cx + ox * .32, cy + oy * .32), (cx + ox * .68, cy + oy * .68)], w=.01, c=BLU)
            d.tx(cx + ox * 1.0 + (0 if side != 'l' else -16), cy + oy * 1.55 + (0 if side != 'l' else -5), lab, a='middle' if side != 'l' else 'end', b=700, sz=.085, c=BLU)
    opening(18 * F, 0, 26 * F, T, True, '01', 'LIVING ROOM: WIDEN TO 96"', 'b'); opening(38 * F, H - T, 44 * F, H, True, '02', 'KITCHEN: WIDEN TO 72"', 't'); opening(0, 4 * F, T, 7 * F, True, '03', 'BATH: NEW 36" x 18"', 'l')
    for (x0, y0, x1, y1) in ((30 * F, 0, 33 * F, T), (38 * F, 0, 44 * F, T), (4 * F, H - T, 10 * F, H), (18 * F, H - T, 30 * F, H), (W - T, 6 * F, W, 10 * F), (W - T, 22 * F, W, 26 * F), (0, 20 * F, T, 26 * F)): opening(x0, y0, x1, y1, False)
    for (x0, y0, x1, y1) in ((14 * F, T, 14 * F, 9 * F), (14 * F, 12 * F, 14 * F, H - T), (T, 12 * F, 14 * F, 12 * F), (34 * F, 16 * F, 34 * F, H - T), (34 * F, 16 * F, 40 * F, 16 * F), (43 * F, 16 * F, W - T, 16 * F), (34 * F, T, 34 * F, 13 * F)):
        d.pl([(x0, y0), (x1, y1)], w=.02, c=MUT)
    for t, x, y in (('BEDROOM', 7, 23), ('BATH', 7, 6), ('LIVING ROOM', 24, 9), ('DINING', 24, 25), ('KITCHEN', 42, 25), ('BEDROOM', 42, 8)): d.tx(x * F, y * F, t, a='middle', c=MUT, b=600, sz=.085)
    d.dim((0, H), (W, H), 62, "50'-0\""); d.dim((0, 0), (0, H), 66, "34'-0\"")
    d.tx(W / 2, -64, 'FRONT (STREET)', a='middle', c=MUT, b=600)
    return d.out()
# ---------------------------------------------------------------- wall elevations
def _win(d, x0, y0, x1, y1, lites, c=INK, fill='#eaf1ff'):
    d.rc(x0, y0, x1, y1, w=.022, c=c, fill=fill); d.rc(x0 + 2, y0 + 2, x1 - 2, y1 - 2, w=.008, c=c)
    for k in range(1, lites): xm = x0 + (x1 - x0) * k / lites; d.pl([(xm, y0), (xm, y1)], w=.016, c=c)
def elev(key, prop):
    """exterior wall elevation as it looks: stucco wall, window. prop False = existing, True = after the work"""
    o = OP[key]; d = D(40, 'e%s%d' % (key, prop), 1.0); W = o['W']; sill = HEAD - o['h']
    d.pl([(-14, -10), (W + 14, -10)], w=.02); d.rc(0, -10, W, TB + 6, w=.014, c=INK, fill='#f4f1ea')
    d.pl([(-10, TB + 6), (W + 10, TB + 6), (W + 10, TB + 12), (-10, TB + 12)], w=.014, close=True, fill='#e3e7ee'); d.pl([(0, 0), (W, 0)], w=.006, c=MUT, dash='.08 .05')
    if prop:
        _win(d, o['x0'], sill, o['x1'], HEAD, o['lites'], c=BLU); d.dim((o['x0'], sill), (o['x1'], sill), -12, inch(o['x1'] - o['x0']) + ' NEW'); d.dim((o['x1'], sill), (o['x1'], HEAD), -10, inch(o['h'])); d.dim((o['x1'], 0), (o['x1'], sill), -10, inch(sill) + ' SILL')
    elif o['e0'] is not None:
        _win(d, o['e0'], sill, o['e1'], HEAD, 2, c=INK, fill='#fff'); d.dim((o['e0'], sill), (o['e1'], sill), -12, inch(o['e1'] - o['e0']) + ' EXISTING, APPROX.')
        d.rc(o['x0'], sill, o['x1'], HEAD, w=.012, c=RED if False else BLU, fill='none', dash='.08 .05')
    else:
        d.rc(o['x0'], sill, o['x1'], HEAD, w=.012, c=BLU, fill='none', dash='.08 .05'); d.tx((o['x0'] + o['x1']) / 2, sill - 9, 'NEW OPENING HERE', a='middle', c=BLU, b=600, sz=.075)
    d.tx(W / 2, TB - 8, '8" C.M.U. WITH STUCCO FINISH' + ('' if prop else ', EXISTING'), a='middle', c=MUT, sz=.075)
    return d.out()
def selev(key):
    """structural elevation of the wall at one opening: tie beam, block coursing, masonry to remove, new grouted cells with a vertical bar"""
    o = OP[key]; d = D(24, 's' + key, 1.05); W = o['W']; sill = HEAD - o['h']; x0, x1 = o['x0'], o['x1']
    d.hr('earth', -6, -18, W + 6, -8, w=0, c='none'); d.hr('conc', -4, -8, W + 4, 0, w=.014)
    for r in range(10):                                                                   # block coursing, running bond
        y = r * 8; d.pl([(0, y), (W, y)], w=.006, c=MUT); off = 0 if r % 2 == 0 else 8; x = off
        while x < W: d.pl([(x, y), (x, y + 8)], w=.005, c=MUT); x += 16
    d.rc(0, 0, W, HEAD, w=.016, c=INK); d.hr('conc', 0, HEAD, W, TB, w=.018)
    for yb in (HEAD + 3, TB - 3): d.pl([(2, yb), (W - 2, yb)], w=.02, c=INK, dash='.14 .07')
    d.rc(x0, sill, x1, HEAD, w=.03, c=BLU, fill='#fff')
    if o['e0'] is not None:
        rem = [(x0, o['e0'])] if o['e0'] > x0 + .1 else []; rem += [(o['e1'], x1)] if o['e1'] < x1 - .1 else []
        d.rc(o['e0'], sill, o['e1'], HEAD, w=.012, c=MUT, fill='none', dash='.1 .06')
    else: rem = [(x0, x1)]
    for a, b in rem: d.hr('cmu', a, sill, b, HEAD, w=.012, c=RED); d.tx((a + b) / 2, (sill + HEAD) / 2 - 2, 'REMOVE', a='middle', c=RED, b=700, sz=.075)
    cells = [x0 - 8, x1]
    for cx in cells: d.hr('dots', cx, 0, cx + 8, HEAD, w=.014, c=BLU); d.pl([(cx + 4, -4), (cx + 4, HEAD + 6)], w=.035, c=BLU)
    d.dim((x0, -8), (x1, -8), -22, inch(x1 - x0) + (' NEW MASONRY OPENING' if x1 - x0 > 60 else ' NEW'))
    if o['e0'] is not None: d.dim((o['e0'], -8), (o['e1'], -8), -10, inch(o['e1'] - o['e0']) + ' EXISTING, APPROX.')
    xs = (max(x0, o['e0']) + min(x1, o['e1'])) / 2 - 10 if o['e0'] is not None else x0 + 7              # chain of heights, inside the wall: slab to sill, opening, tie beam
    d.dim((xs, 0), (xs, sill), .01, inch(sill) + ' SILL'); d.dim((xs, sill), (xs, HEAD), .01, inch(o['h'])); d.dim((0, 0), (0, TB), 14, "8'-0\" NOMINAL")
    R = W + 34; its = [((W * .55, HEAD + 8), ['EXISTING CONCRETE TIE BEAM, TO REMAIN. DO NOT', 'CUT. SIZE AND BARS TO BE FIELD VERIFIED'], RED),
        ((x1 - 5, HEAD - .5), ['OPENING HEAD AT THE UNDERSIDE OF THE', 'TIE BEAM, AS EXISTING']),
        ((cells[-1] + 4, HEAD * .3), ['NEW VERTICAL BAR IN A GROUTED CELL AT', 'EACH NEW JAMB: SEE 4 AND 5 / S1.0']),
        ((x1 - 5, sill), ['SILL HEIGHT AS EXISTING. EXTEND THE SILL', 'TO THE NEW WIDTH'] if o['e0'] is not None else ['NEW SILL: SEE THE SILL DETAIL, A1.0']),
        ((W * .8, -5), ['EXISTING FOOTING / THICKENED SLAB EDGE:', 'TO BE FIELD VERIFIED'], RED)]
    lead(d, its, 'r', R, -20, TB + 10)
    return d.out()
# ---------------------------------------------------------------- details
def det_jamb_plan():
    """plan at a new jamb: the grouted cell with its bar, the channel cut from the outside, the window buck"""
    d = D(10, 'jp', 1.05)
    d.hr('cmu', -22, 0, 0, 7.625, w=.016); d.rc(-22, -.75, 0, 0, w=.01, fill='#f4f1ea'); d.rc(-22, 7.625, 0, 8.6, w=.008, fill='#f3f5f8')
    d.hr('conc', -6.6, 1.25, -1.25, 6.4, w=.014, c=BLU); d.ci(-3.9, 3.8, .45, w=0, fill=BLU)
    d.hr('dots', -6.0, -.75, -2.0, 1.25, w=.014, c=RED)
    d.brk(-22, -1.5, 9.4); d.rc(.25, 2.0, 6, 5.5, w=.02, c=BLU, fill='#fff'); d.brk(6, 1.6, 5.9); d.pl([(0, -.75), (0, 8.6)], w=.02)
    d.tx(8, -1.6, 'OPENING', a='middle', c=MUT, b=600, sz=.09); d.tx(-11, -4.2, 'OUTSIDE', a='middle', c=MUT, sz=.08); d.tx(-11, 10.6, 'INSIDE', a='middle', c=MUT, sz=.08)
    r = lead(d, [((-3.9, 3.8), ['VERTICAL BAR CENTRED IN THE FIRST CELL', 'NEXT TO THE OPENING. SIZE BY THE ENGINEER'], RED), ((-2.6, 5.4), ['FILL THE CELL SOLID WITH GROUT, SLAB TO', 'TIE BEAM. STRENGTH BY THE ENGINEER'], RED), ((1.2, 3.0), ['WINDOW FRAME SET DIRECTLY IN THE MASONRY', 'OPENING, SEE THE JAMB DETAIL ON A1.0'])], 'r', 16, -4, 13)
    lead(d, [((-4.0, .2), ['CUT A 4" WIDE ACCESS CHANNEL IN THE OUTSIDE', 'FACE SHELL, FULL HEIGHT, TO PLACE THE BAR', 'AND THE GROUT. FORM, GROUT FLUSH, PATCH', 'THE STUCCO TO MATCH']), ((-16, 4), ['EXISTING 8" C.M.U. WALL'])], 'l', -25, -4, 13, r)
    return d.out()
def det_jamb_sec():
    """vertical section through a new jamb cell: dowels drilled and epoxied into the footing and into the tie beam, lapped bar, grout"""
    d = D(12, 'js', 1.05)
    d.hr('earth', -26, -16, 30, -8, w=0, c='none'); d.hat('conc', [(-7, 0), (-7, -8), (9, -8), (13, -4), (30, -4), (30, 0)], w=.016); d.brk(30, -5, 1)
    d.hr('dots', -3.8, 0, 3.8, HEAD, w=.014, c=BLU); d.pl([(-3.8, 0), (-3.8, HEAD)], w=.016); d.pl([(3.8, 0), (3.8, HEAD)], w=.016)
    d.hr('conc', -3.8, HEAD, 3.8, TB, w=.018); d.ci(-1.6, HEAD + 3, .4, w=0, fill=INK); d.ci(1.6, TB - 3, .4, w=0, fill=INK)
    d.pl([(-.8, -4), (-.8, 30)], w=.04, c=BLU); d.pl([(.8, HEAD + 6), (.8, HEAD - 30)], w=.04, c=BLU); d.pl([(0, 1), (0, HEAD - 1)], w=.04, c=BLU)
    d.rc(-4.6, 0, -3.8, HEAD, w=.008, fill='#f4f1ea')
    d.dim((-9, 0), (-9, -4), .01, 'EMBED.', out=True, c=RED); d.pl([(-9, -4), (-.8, -4)], w=.005, c=MUT); d.dim((6, HEAD), (6, HEAD + 6), -3, 'EMBED.', out=True, c=RED); d.dim((7, 0), (7, 30), -4, 'LAP', c=RED); d.dim((7, HEAD - 30), (7, HEAD), -4, 'LAP', c=RED)
    r = lead(d, [((.8, HEAD + 4), ['DOWEL DRILLED AND EPOXIED INTO THE UNDERSIDE OF THE', 'EXISTING TIE BEAM. EMBEDMENT BY THE ENGINEER.', 'LOCATE THE BEAM BARS FIRST; DO NOT CUT OR NICK THEM'], RED),
        ((.8, HEAD - 20), ['LAP WITH THE CENTRE BAR: LENGTH BY THE ENGINEER'], RED), ((0, 40), ['VERTICAL BAR CENTRED IN THE CELL: SIZE AND GRADE', 'BY THE ENGINEER'], RED),
        ((2.5, 30), ['CELL FILLED SOLID WITH GROUT, PLACED IN LIFTS AND RODDED.', 'CLEAN-OUT AT THE BOTTOM. STRENGTH BY THE ENGINEER'], RED),
        ((-.8, 10), ['LAP WITH THE BOTTOM DOWEL: LENGTH BY THE ENGINEER'], RED),
        ((-.8, -3), ['DOWEL DRILLED AND EPOXIED INTO THE EXISTING FOOTING /', 'THICKENED SLAB EDGE. EMBEDMENT BY THE ENGINEER'], RED),
        ((25, -.6), ['EXISTING SLAB'])], 'r', 40, -22, TB + 6)
    lead(d, [((-3, HEAD + 10), ['EXISTING TIE BEAM: SIZE AND', 'BARS TO BE FIELD VERIFIED'], RED), ((-4.2, 45), ['STUCCO PATCHED OVER THE', 'ACCESS CHANNEL']), ((-6, -1.5), ['EXISTING FOOTING / THICKENED', 'SLAB EDGE: SIZE TO BE', 'FIELD VERIFIED'], RED)], 'l', -30, -20, TB + 4, r)
    return d.out()
def det_epoxy():
    """drilled and epoxied dowel, enlarged"""
    d = D(6, 'ep', 1.05)
    d.hr('conc', -9, -8, 9, 0, w=.016); d.rc(-.375, -4, .375, 0, w=.012, fill='#fff'); d.rc(-.3125, -3.85, .3125, 7, w=.016, c=BLU, fill=TINT)
    d.brk(7, -1.4, 1.4, horiz=True); d.dim((-4, -4), (-4, 0), 2.5, 'EMBED.', c=RED)
    lead(d, [((.31, 4), ['DOWEL: SIZE AND GRADE BY THE ENGINEER'], RED), ((.34, -2), ['EPOXY ADHESIVE WITH AN ICC-ES EVALUATION REPORT,', 'PRODUCT, HOLE DIAMETER AND EMBEDMENT BY THE', 'ENGINEER. INSTALLED TO THE MANUFACTURER\'S', 'INSTRUCTIONS: HOLE BLOWN AND BRUSHED CLEAN, DRY,', 'FILLED FROM THE BOTTOM'], RED), ((7, -5.5), ['EXISTING CONCRETE: FOOTING / THICKENED SLAB', 'EDGE OR TIE BEAM'])], 'r', 10, -9, 8)
    return d.out()

# ---------------------------------------------------------------- window jamb / head / sill, direct set in the masonry (no wood buck)
STUC, GYP = '#f4f1ea', '#f3f5f8'
class _O:
    """the detail kit, shifted: several small details in one drawing"""
    def __init__(s, d, ox, oy=0): s.D = d; s.ox = ox; s.oy = oy; s.ts = d.ts; s.d = d.d; s.p = d.p
    def _q(s, p): return (p[0] + s.ox, p[1] + s.oy)
    def pl(s, pts, **k): s.D.pl([s._q(p) for p in pts], **k)
    def rc(s, x0, y0, x1, y1, **k): s.D.rc(x0 + s.ox, y0 + s.oy, x1 + s.ox, y1 + s.oy, **k)
    def ci(s, x, y, r, **k): s.D.ci(x + s.ox, y + s.oy, r, **k)
    def hat(s, kind, pts, **k): s.D.hat(kind, [s._q(p) for p in pts], **k)
    def hr(s, kind, x0, y0, x1, y1, **k): s.D.hr(kind, x0 + s.ox, y0 + s.oy, x1 + s.ox, y1 + s.oy, **k)
    def tx(s, x, y, t, **k): s.D.tx(x + s.ox, y + s.oy, t, **k)
    def ld(s, tgt, at, lines, side='r', **k): s.D.ld(s._q(tgt), s._q(at), lines, side, **k)
    def brk(s, x, y0, y1, horiz=False):
        if horiz: s.D.brk(x + s.oy, y0 + s.ox, y1 + s.ox, True)
        else: s.D.brk(x + s.ox, y0 + s.oy, y1 + s.oy)
def _wframe(o, y0, y1, up):
    """new window frame, 3 1/2" deep, 1/4" off the masonry, with its shim, anchor and sealant. up: frame above the masonry (sill)"""
    o.rc(2.2, y0, 5.7, y1, w=.022, c=BLU, fill='#fff'); e, f_ = (y0, y1) if up else (y1, y0); sg = 1 if up else -1
    o.pl([(2.5, f_), (2.5, e + sg * 1.5), (3.6, e + sg * 1.5), (3.6, e + sg * .6), (5.4, e + sg * .6)], w=.012, c=BLU)
    for gx in (4.3, 4.7): o.pl([(gx, e + sg * 2.4), (gx, f_)], w=.01, c=BLU)
    o.brk(f_, 1.9, 6.0, horiz=True); m = e - sg * .25
    o.rc(3.3, min(m, e), 4.5, max(m, e), w=.008, c=BLU, fill=TINT)
    o.pl([(3.0, e + sg * .6), (3.0, m - sg * 2.6)], w=.035, c=INK); o.pl([(2.7, e + sg * .6), (3.3, e + sg * .6)], w=.035, c=INK); o.ci(2.0, e - sg * .1, .26, w=0, fill=INK)
import textwrap
def _w(t, n=26): return textwrap.wrap(t, n)
def win_details():
    d = D(5, 'wd', 1.15); LX, RX = -5, 13; APP = 'FLORIDA PRODUCT APPROVAL'; N = 27; cw = .105 * d.ts * .58 * d.d; TW = N * cw + 1.2
    # ---- jamb, plan: wall above, opening below, outside to the left
    o = _O(d, 0)
    o.rc(-.75, 0, 0, 14, w=.01, fill=STUC); o.hr('cmu', 0, 0, 7.625, 14, w=.016); o.rc(7.625, 0, 9.0, 14, w=.01, fill=GYP); o.pl([(8.375, 0), (8.375, 14)], w=.006, c=MUT)
    o.hr('conc', 1.3, 1.6, 6.3, 9.4, w=.012, c=BLU); o.ci(3.8, 5.5, .45, w=0, fill=BLU); o.brk(14, -1.2, 9.4, horiz=True)
    o.rc(-.75, -.75, 2.2, 0, w=.01, fill=STUC); o.rc(5.7, -.75, 9.0, 0, w=.01, fill=GYP); _wframe(o, -9, -.25, False)
    o.tx(-1.2, 15.4, 'OUTSIDE', a='end', c=MUT, sz=.085); o.tx(9.4, 15.4, 'INSIDE', c=MUT, sz=.085); o.tx(4, -13.5, 'JAMB (PLAN)', sz=.12, a='middle', b=700)
    r = lead(o, [((8.7, 9), _w('EXISTING FURRING AND GYPSUM BOARD, PATCHED TO THE FRAME', N)), ((3.0, 1.4), _w('ANCHOR THROUGH THE FRAME INTO THE MASONRY: TYPE, SIZE, SPACING, EMBEDMENT AND EDGE DISTANCE AS THE ' + APP + ' REQUIRES', N)),
        ((4.4, -.12), _w('LOAD-BEARING SHIM AT EACH ANCHOR, AS THE PRODUCT APPROVAL ALLOWS', N)), ((5.3, -6), _w('IMPACT WINDOW FRAME SET DIRECTLY IN THE MASONRY OPENING. NO WOOD BUCK', N))], 'r', RX, -12, 15)
    lead(o, [((2.2, 7.5), _w('NEW GROUTED CELL WITH A VERTICAL BAR AT THE NEW JAMBS, SEE S1.0', N)), ((-.4, 4), _w('EXISTING STUCCO ON 8" C.M.U., PATCHED AND RETURNED TO THE FRAME', N)), ((2.0, -.15), ['SEALANT, CONTINUOUS'])], 'l', LX, -9, 14, r)
    # ---- head, section: the tie beam is the head, trusses bear on it
    ox = RX + TW + TW - LX + 2.5; o = _O(d, ox)
    o.rc(-.75, 0, 0, 16, w=.01, fill=STUC); o.hr('conc', 0, 0, 7.625, 16, w=.02); o.rc(7.625, 0, 9.0, 16, w=.01, fill=GYP); o.pl([(8.375, 0), (8.375, 16)], w=.006, c=MUT)
    for by in (2.6, 13.4): o.ci(3.8, by, .42, w=0, fill=INK)
    o.pl([(-4, 15.27), (12.5, 20.77), (12.5, 24.4), (-4, 18.9)], w=.014, fill='#fff', close=True); o.rc(0, 16, 12.5, 19.5, w=.014, fill='#fff'); o.brk(12.5, 15.4, 25); o.brk(-4, 14.7, 19.5)
    o.rc(-.75, -.75, 2.2, 0, w=.01, fill=STUC); o.rc(5.7, -.75, 9.0, 0, w=.01, fill=GYP); _wframe(o, -9, -.25, False)
    o.tx(4, -13.5, 'HEAD (SECTION)', sz=.12, a='middle', b=700)
    r = lead(o, [((10.5, 17.7), _w('EXISTING ROOF TRUSSES BEAR ON THE TIE BEAM', N)), ((8.7, 9), _w('EXISTING FURRING AND GYPSUM BOARD', N)), ((3.0, 1.4), _w('ANCHOR INTO THE TIE BEAM AS THE ' + APP + ' REQUIRES. LOCATE THE BEAM BARS BEFORE DRILLING', N)),
        ((4.4, -.12), ['SHIM']), ((5.3, -6), ['IMPACT WINDOW FRAME'])], 'r', RX + 1.5, -12, 23)
    lead(o, [((1.6, 8), _w('EXISTING CONCRETE TIE BEAM: THE HEAD OF THE OPENING. SEE THE BOXED NOTE', N)), ((-.4, 3.0), _w('EXISTING STUCCO, PATCHED', N)), ((2.0, -.15), ['SEALANT, CONTINUOUS'])], 'l', LX, -9, 14, r)
    # ---- sill, section
    ox = ox + RX + 1.5 + TW + TW - LX + 2.5; o = _O(d, ox)
    o.rc(-.75, -9, 0, 0, w=.01, fill=STUC); o.hr('cmu', 0, -9, 7.625, 0, w=.016); o.rc(7.625, -9, 9.0, 0, w=.01, fill=GYP); o.pl([(8.375, -9), (8.375, 0)], w=.006, c=MUT); o.brk(-9, -1.2, 9.4, horiz=True)
    o.hat('conc', [(-3.0, 1.3), (-.4, 2.6), (7.625, 2.6), (7.625, 0), (-3.0, 0)], w=.018); o.rc(6.0, 2.6, 10.6, 3.4, w=.014, fill='#fff'); _wframe(o, 2.85, 11, True)
    o.tx(4, -13.5, 'SILL (SECTION)', sz=.12, a='middle', b=700)
    r = lead(o, [((5.3, 8), ['IMPACT WINDOW FRAME']), ((9.6, 3.0), _w('INTERIOR STOOL: EXISTING, EXTENDED TO MATCH', N)), ((3.0, 1.4), _w('ANCHOR INTO THE SILL AS THE ' + APP + ' REQUIRES', N)), ((8.7, -5), _w('EXISTING FURRING AND GYPSUM BOARD', N))], 'r', RX, -11, 14)
    lead(o, [((2.0, 2.95), ['SEALANT, CONTINUOUS']), ((-1.4, 1.5), _w('CONCRETE SILL, SLOPED OUT. EXISTING AT OPENINGS 01 AND 02, EXTENDED TO THE NEW WIDTH TO MATCH. NEW 2" MIN. POURED OR PRE-CAST SILL AT OPENING 03', N)), ((-.4, -5), _w('EXISTING STUCCO ON 8" C.M.U.', N))], 'l', LX, -11, 14, r)
    # ---- boxed note: the tie beam is field verified
    M = 31; bx = ox + RX + TW + 3; st = .105 * d.ts * 1.3 * d.d
    rows = [('TIE BEAM: ENGINEER TO CHECK', .125)] + [(l, .105) for l in _w('THE EXISTING TIE BEAM IS SHOWN AS THE LINTEL OVER THE WIDER OPENINGS. ITS SIZE AND ITS BARS ARE NOT VERIFIED.', M)]
    rows += [('', .105)] + [(l, .105) for l in _w('THE ENGINEER CONFIRMS THAT IT CAN SPAN THE NEW WIDTH, OR DESIGNS A NEW LINTEL.', M)] + [('', .105)] + [(l, .105) for l in _w('DO NOT CUT MASONRY UNTIL THIS IS CONFIRMED.', M)]
    hgt = sum(st * (1.25 if z > .11 else 1) * (.5 if not l else 1) for l, z in rows) + 2.4; top = 5 + hgt / 2; y = top - 1.9; wd_ = M * cw + 2.6
    d.rc(bx, top - hgt, bx + wd_, top, w=.045, c=RED, fill='#fff')
    for l, z in rows:
        if l: d.tx(bx + 1.3, y, l, sz=z, b=700, c=RED)
        y -= st * (1.25 if z > .11 else 1) * (.5 if not l else 1)
    return d.out()
# ---------------------------------------------------------------- site plan (model feet), a made-up lot
def site_plan(tw=None, th=None):
    d = D(30, 'sp', 1.0); LW, LD = 75.0, 125.0; HX, HY = 12.5, 30.0
    d.rc(0, 0, LW, LD, w=.022, c=INK, fill='#fbfaf6', dash='.28 .05 .05 .05'); d.rc(HX, HY, HX + 50, HY + 34, w=.022, c=INK, fill='#d5dae2')
    d.rc(HX + 34, 0, HX + 46, HY, w=.008, c=MUT, fill='#eef1f6'); d.tx(HX + 40, 13, 'DRIVE', a='middle', c=MUT, b=600, sz=.06)
    d.tx(HX + 25, HY + 18, 'EXISTING RESIDENCE', a='middle', b=700, sz=.09); d.tx(HX + 25, HY + 13.5, 'ONE STORY, 8" C.M.U.', a='middle', c=MUT, b=600, sz=.075)
    for tag, (x0, y0, x1, y1), (tx_, ty_) in (('01', (18, 0, 26, 0), (22, -9)), ('02', (38, 34, 44, 34), (41, 43)), ('03', (0, 4, 0, 7), (-8.5, 5.5))):
        d.pl([(HX + x0, HY + y0), (HX + x1, HY + y1)], w=.05, c=BLU); mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        d.pl([(HX + mx + (tx_ - mx) * .12, HY + my + (ty_ - my) * .12), (HX + mx + (tx_ - mx) * .58, HY + my + (ty_ - my) * .58)], w=.01, c=BLU)
        d.ci(HX + tx_, HY + ty_, 3.6, w=.016, c=BLU, fill='#fff'); d.tx(HX + tx_, HY + ty_ - 1.2, tag, a='middle', b=700, sz=.095, c=BLU)
    d.dim((0, 0), (LW, 0), -7, "75'-0\""); d.dim((0, 0), (0, LD), 7, "125'-0\""); d.dim((HX + 8, 0), (HX + 8, HY), 0.01, "30'-0\""); d.dim((0, HY + 26), (HX, HY + 26), .01, "12'-6\"")
    d.tx(LW / 2, -21, 'EXAMPLE STREET', a='middle', b=700, sz=.11, c=MUT)
    ax, ay = LW - 10, LD - 22; d.pl([(ax, ay), (ax, ay + 13)], w=.02); d.pl([(ax, ay + 13), (ax - 1.5, ay + 9.4), (ax + 1.5, ay + 9.4)], w=.012, fill=INK, close=True); d.tx(ax, ay + 15, 'N', a='middle', b=700, sz=.11)
    if tw:
        b = d.b; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; w_, h_ = tw - .28, th - .28
        assert b[2] - b[0] <= w_ and b[3] - b[1] <= h_, (b[2] - b[0], b[3] - b[1], w_, h_); d.b = [cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2]
    return d.out()
