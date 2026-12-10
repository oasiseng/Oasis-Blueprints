"""Detached patio cover, 18' x 20': example sheet set. Drawings. Model inches.
Plan: x along the 20 ft length (grid A, B, C at 0, 10', 20'), y across (grid 2 at y = 0, the low side; grid 1 at 16'-0", the high side).
Roof 22'-0" x 18'-0" (12" overhang all around), 1/2:12 from grid 1 down to grid 2. Heights are above the paver deck."""
import math
from det import D, INK, MUT, RED, HAT, BLU, TINT, TINT2, GRAIN
GX = (0.0, 120.0, 240.0); GY = (0.0, 192.0); OH = 12.0
PW = 5.5                      # 6x6 post
BD, RDp = 11.25, 9.25         # 2x12 beam, 2x10 rafter
SL = 0.5 / 12
ZB = 108.0                    # top of the low beam = underside of the rafters at grid 2: 9'-0"
zr = lambda y: ZB + y * SL    # underside of the rafters at y
FT_D, FT_H, EMB = 18.0, 36.0, 30.0
EXF, PAV = '#e3e7ee', '#f3f5f8'
def ft(v):
    v = round(v * 2) / 2; f_, i = divmod(v, 12); s_ = ('%g' % i).replace('.5', ' 1/2')
    return ('%s"' % s_) if f_ == 0 else ("%d'-%s\"" % (f_, s_))
def bub(d, x, y, t, r=7): d.ci(x, y, r, w=.012, fill='#fff'); d.tx(x, y - 2.6, t, a='middle', b=700, sz=.12)
def north(d, x, y, r):
    d.ci(x, y, r, w=.012, fill='#fff'); d.pl([(x, y + r * .8), (x - r * .35, y - r * .55), (x, y - r * .3), (x + r * .35, y - r * .55)], w=.008, fill=INK, close=True); d.tx(x, y + r * 1.25, 'N', a='middle', b=700, sz=.13)
def grid(d, y_lo, y_hi, x_lo, x_hi, tb=True):
    for x, t in zip(GX, 'ABC'):
        d.pl([(x, y_lo), (x, y_hi)], w=.006, c=MUT, dash='.3 .05 .05 .05'); bub(d, x, y_hi + 7, t)
    for y, t in zip(GY, '21'):
        d.pl([(x_lo, y), (x_hi, y)], w=.006, c=MUT, dash='.3 .05 .05 .05'); bub(d, x_hi + 7, y, t)

# ---------------------------------------------------------------- C1.0 site plan (an example lot, not a real one)
LW, LD = 150 * 12.0, 220 * 12.0                    # lot 150' x 220'
HS = (42 * 12.0, 70 * 12.0, 106 * 12.0, 118 * 12.0)  # house 64' x 48'
POOL = (58 * 12.0, 134 * 12.0, 92 * 12.0, 150 * 12.0)  # pool 34' x 16'
DECK = (50 * 12.0, 126 * 12.0, 132 * 12.0, 162 * 12.0)
CV = (104 * 12.0, 136 * 12.0)                      # the cover: grid A/2 corner; 20' runs along y here
def site_plan():
    d = D(192, 'sp', 1.25)
    d.pl([(0, 0), (LW, 0), (LW, LD), (0, LD)], w=.016, dash='.3 .06 .06 .06', close=True)
    d.rc(-60 * 12, -40 * 12, LW + 60 * 12, -12 * 12, w=.006, c=MUT, fill='#f1f3f6'); d.tx(LW / 2, -29 * 12, 'EXAMPLE STREET', a='middle', b=600, sz=.13, c=MUT)
    d.pl([(64 * 12, -12 * 12), (64 * 12, 70 * 12)], w=.008, c=MUT); d.pl([(82 * 12, -12 * 12), (82 * 12, 70 * 12)], w=.008, c=MUT); d.tx(73 * 12, 28 * 12, '(E) DRIVEWAY', a='middle', c=MUT, rot=90)
    d.rc(*HS, w=.014, c=MUT, fill=EXF); d.tx((HS[0] + HS[2]) / 2, (HS[1] + HS[3]) / 2 + 20, '(E) RESIDENCE', a='middle', b=600, sz=.13); d.tx((HS[0] + HS[2]) / 2, (HS[1] + HS[3]) / 2 - 60, 'NO CHANGE', a='middle', c=MUT)
    d.rc(DECK[0], HS[3], DECK[2], DECK[3], w=.008, c=MUT, fill=PAV); d.tx(DECK[0] + 40, DECK[3] - 70, '(E) PAVER POOL DECK', c=MUT)
    d.rc(*POOL, w=.012, c=MUT, fill='#dfeaf7'); d.tx((POOL[0] + POOL[2]) / 2, (POOL[1] + POOL[3]) / 2 - 20, '(E) POOL', a='middle', c=MUT, b=600)
    x0, y0 = CV; x1, y1 = x0 + 192, y0 + 240
    d.rc(x0 - OH, y0 - OH, x1 + OH, y1 + OH, w=.008, c=BLU, fill='none', dash='.08 .05'); d.rc(x0, y0, x1, y1, w=.02, c=BLU, fill=TINT)
    for px in (x0, x1):
        for py in (y0, y0 + 120, y1): d.rc(px - 6, py - 6, px + 6, py + 6, w=.008, c=BLU, fill=BLU)
    R = LW + 30 * 12
    d.ld((x1 - 30, y1 - 40), (R, y1 + 15 * 12), ["(N) DETACHED PATIO COVER, 18'-0\" x 20'-0\" (360 SQ FT),", 'OPEN ON ALL SIDES, ON THE (E) PAVER POOL DECK. S1.0'], 'r')
    d.ld((x1 + OH, y0 + 60), (R, y0 + 2 * 12), ['ROOF LINE, 12" OVERHANG'], 'r')
    d.ld(((POOL[2] + x0) / 2, y0 + 150), (R, y0 - 14 * 12), ["12'-0\" CLEAR, POOL EDGE TO THE POSTS"], 'r')
    d.dim((x1, y1 - 60), (LW, y1 - 60), 0, ft(LW - x1)); d.dim((x0 + 96, y1), (x0 + 96, LD), 0, ft(LD - y1)); d.dim((x0 + 96, HS[3]), (x0 + 96, y0), 0, ft(y0 - HS[3]))
    d.dim((0, LD), (LW, LD), 14 * 12, "150'-0\""); d.dim((0, 0), (0, LD), 14 * 12, "220'-0\"")
    d.dim((HS[0], HS[1] + 60), (0, HS[1] + 60), 0, ft(HS[0])); d.dim((HS[0] + 100, 0), (HS[0] + 100, HS[1]), 0, ft(HS[1]))
    d.tx(LW / 2, LD + 5 * 12, 'REAR LOT LINE', a='middle', c=MUT); d.tx(-5 * 12, LD / 2 + 300, 'SIDE LOT LINE', a='middle', c=MUT, rot=90); d.tx(LW + 5 * 12, LD / 2 - 500, 'SIDE LOT LINE', a='middle', c=MUT, rot=90)
    north(d, -40 * 12, LD - 20 * 12, 8 * 12)
    return d.out()

# ---------------------------------------------------------------- S1.0 plans
def footing_plan(d):
    for x in GX:
        for y in GY: d.ci(x, y, FT_D / 2, w=.014, c=BLU, fill=TINT); d.rc(x - PW / 2, y - PW / 2, x + PW / 2, y + PW / 2, w=.014, c=BLU, fill=BLU)
def fdn_plan():
    d = D(32, 'fp', 1.12)
    d.rc(-34, -40, 274, 232, w=.006, c=MUT, fill=PAV); d.tx(120, 104, '(E) PAVER POOL DECK TO REMAIN', a='middle', c=MUT, b=600); d.tx(120, 90, 'CUT AND RESET THE PAVERS AT EACH NEW FOOTING', a='middle', c=MUT)
    grid(d, -46, 244, -40, 280); footing_plan(d)
    d.dim((0, -40), (120, -40), -16, "10'-0\""); d.dim((120, -40), (240, -40), -16, "10'-0\""); d.dim((0, -40), (240, -40), -32, "20'-0\""); d.dim((-34, 0), (-34, 192), 14, "16'-0\"")
    L = -60
    d.ld((GX[0] - 7, GY[1] + 5), (L, 232), ['(N) 18" DIA. x 36" DEEP', 'CONCRETE FOOTING WITH', '(2) #4 EACH WAY, UNDER', 'EACH POST. 1 / S2.0'], 'l')
    d.ld((GX[0] - 1, GY[0] + 1), (L, 36), ['(N) 6x6 P.T. SP No.2 POST', 'ABOVE, EMBEDDED IN THE', 'FOOTING. TYP. OF 6'], 'l')
    return d.out()
def roof_framing():
    d = D(32, 'rf', 1.12)
    d.rc(-OH, -OH, 240 + OH, 192 + OH, w=.02, c=BLU, fill='#f4f8ff')
    grid(d, -40, 232, -40, 280)
    n = int(264 / 12)
    for i in range(n + 1):
        x = -OH + i * 12; x = min(max(x, -OH + .75), 252 - .75); d.pl([(x, -OH + 1.5), (x, 204 - 1.5)], w=.009, c=BLU)
    for y in (-OH, 204): d.pl([(-OH, y), (252, y)], w=.02, c=BLU)
    for y in GY: d.rc(-OH, y - 2.75, 252, y + 2.75, w=.014, c=BLU, fill=TINT2)
    for x in GX:
        for y in GY: d.rc(x - PW / 2, y - PW / 2, x + PW / 2, y + PW / 2, w=.01, c=INK, fill='#fff'); d.pl([(x - PW / 2, y - PW / 2), (x + PW / 2, y + PW / 2)], w=.006); d.pl([(x - PW / 2, y + PW / 2), (x + PW / 2, y - PW / 2)], w=.006)
    d.pl([(150, 150), (150, 60)], w=.012); d.pl([(150, 60), (146, 70), (154, 70)], w=.008, fill=INK, close=True); d.tx(156, 100, 'SLOPE 1/2 : 12', c=INK, b=600)
    d.dim((-OH, -OH), (0, -OH), -14, "1'-0\""); d.dim((0, -OH), (120, -OH), -14, "10'-0\""); d.dim((120, -OH), (240, -OH), -14, "10'-0\""); d.dim((240, -OH), (252, -OH), -14, "1'-0\""); d.dim((-OH, -OH), (252, -OH), -30, "22'-0\"")
    d.dim((-OH, -OH), (-OH, 0), 14, "1'-0\""); d.dim((-OH, 0), (-OH, 192), 14, "16'-0\""); d.dim((-OH, 192), (-OH, 204), 14, "1'-0\""); d.dim((-OH, -OH), (-OH, 204), 30, "18'-0\"")
    L = -56
    d.ld((60, GY[1]), (L, 240), ['(N) BEAM: (2) 2x12 SP No.2,', 'ONE EACH FACE OF THE POSTS,', 'ALONG GRIDS 1 AND 2. 3 / S2.0'], 'l')
    d.ld((48.75, 120), (L, 150), ['(N) RAFTERS: 2x10 SP No.2', '@ 12" O.C., SIMPSON H10S AT', 'EACH BEAM. 4 / S2.0'], 'l')
    d.ld((80, -OH), (L, -62), ['(N) FASCIA: 2x10 SP No.2,', 'ALL AROUND'], 'l')
    d.ld((40, 44), (L, 78), ['(N) ROOF SHEATHING: 19/32" APA', 'RATED, 10d @ 6" O.C. AT PANEL', 'EDGES AND 6" O.C. IN THE FIELD.', '26 GA. METAL R-PANEL OVER'], 'l')
    d.ld((GX[0], GY[0]), (L, 14), ['(N) 6x6 P.T. SP No.2 POST', 'BELOW, TYP. OF 6'], 'l')
    return d.out()

# ---------------------------------------------------------------- S1.1 elevations
def ground(d, x0, x1):
    d.pl([(x0, 0), (x1, 0)], w=.02); d.rc(x0, -2.5, x1, 0, w=.006, c=MUT, fill=PAV); d.soil([(x0, -2.5), (x1, -2.5)])
def footing(d, x, lbl=False):
    d.hr('conc', x - FT_D / 2, -FT_H, x + FT_D / 2, 0, w=.012); d.rc(x - PW / 2, -EMB, x + PW / 2, 0, w=.01, c=BLU, fill=TINT)
def lev(d, x, z, t):
    d.pl([(x, z), (x + 34, z)], w=.008); d.pl([(x + 4, z), (x + 9, z + 6), (x + 14, z)], w=.008, fill='#fff', close=True); d.tx(x + 18, z + 3, t, sz=.1, b=600)
def elev_front():
    """looking at grid 2 (the low side): posts A, B, C"""
    d = D(24, 'ef', 1.12); z0 = ZB - BD
    ground(d, -60, 300)
    for x in GX: footing(d, x); d.wd(x - PW / 2, 0, x + PW / 2, ZB)
    d.wd(-OH, z0, 252, ZB, g='h', fill=TINT2)
    zt = zr(-OH) + RDp
    d.rc(-OH - 1.5, zr(-OH), 252 + 1.5, zt, w=.014, c=BLU, fill=TINT)                                   # fascia at the low eave
    d.rc(-OH - 2.5, zt, 252 + 2.5, zt + 1.9, w=.012, c=BLU, fill='#fff')                                # sheathing and roofing edge
    zh = zr(204) + RDp + 1.9; d.pl([(-OH - 2.5, zt + 1.9), (-OH - 2.5, zh), (252 + 2.5, zh), (252 + 2.5, zt + 1.9)], w=.01, c=BLU, fill='#f4f8ff')   # the roof rising behind
    for i in range(1, 22): d.pl([(-OH + i * 12, zt + 1.9), (-OH + i * 12, zh)], w=.004, c=GRAIN)
    for x, t in zip(GX, 'ABC'): d.pl([(x, zh + 6), (x, zh + 22)], w=.006, c=MUT, dash='.3 .05 .05 .05'); bub(d, x, zh + 29, t)
    d.dim((0, -FT_H), (120, -FT_H), -14, "10'-0\""); d.dim((120, -FT_H), (240, -FT_H), -14, "10'-0\"")
    lev(d, 262, 0, 'PAVER DECK +0\'-0"'); lev(d, 262, ZB, 'UNDERSIDE OF RAFTERS AT GRID 2 +9\'-0"'); lev(d, 262, zh, 'TOP OF ROOF AT THE HIGH EDGE +' + ft(zh))
    L = -76
    d.ld((60, ZB - 5), (L, ZB + 6), ['(N) BEAM: (2) 2x12 SP No.2,', 'THROUGH-BOLTED TO EACH POST. 3 / S2.0'], 'l')
    d.ld((GX[0], 60), (L, 66), ['(N) 6x6 P.T. SP No.2 POST'], 'l')
    d.ld((GX[0] - 6, -20), (L, -22), ['(N) 18" DIA. x 36" DEEP', 'CONCRETE FOOTING. 1 / S2.0'], 'l')
    d.ld((40, zt - 4), (L, zh + 8), ['(N) 2x10 FASCIA; 26 GA. METAL R-PANEL', 'ROOFING ON 19/32" SHEATHING'], 'l')
    return d.out()
def elev_side():
    """looking along the beams: grid 2 (low) on the left, grid 1 (high) on the right"""
    d = D(24, 'es', 1.12)
    ground(d, -60, 262)
    for y in GY:
        footing(d, y); d.wd(y - PW / 2, 0, y + PW / 2, zr(y)); d.X(y - PW / 2 - 1.5, zr(y) - BD, y - PW / 2, zr(y)); d.X(y + PW / 2, zr(y) - BD, y + PW / 2 + 1.5, zr(y))
    a, b = -OH, 204
    d.wdp([(a, zr(a)), (b, zr(b)), (b, zr(b) + RDp), (a, zr(a) + RDp)])
    d.pl([(a - 1.5, zr(a) + RDp), (b + 1.5, zr(b) + RDp), (b + 1.5, zr(b) + RDp + 1.9), (a - 1.5, zr(a) + RDp + 1.9)], w=.012, c=BLU, fill='#fff', close=True)
    for e in (a, b): d.X(e - (1.5 if e == a else 0), zr(e), e + (0 if e == a else 1.5), zr(e) + RDp)
    for y, t in zip(GY, '21'): d.pl([(y, zr(b) + RDp + 8), (y, zr(b) + RDp + 24)], w=.006, c=MUT, dash='.3 .05 .05 .05'); bub(d, y, zr(b) + RDp + 31, t)
    d.pl([(96, zr(96) + RDp + 9), (120, zr(96) + RDp + 9), (120, zr(96) + RDp + 10)], w=.008); d.tx(108, zr(96) + RDp + 11, '12', a='middle', sz=.09); d.tx(123, zr(96) + RDp + 6, '1/2', sz=.09)
    d.dim((0, -FT_H), (192, -FT_H), -14, "16'-0\""); d.dim((a, -FT_H), (0, -FT_H), -14, "1'-0\""); d.dim((192, -FT_H), (b, -FT_H), -14, "1'-0\""); d.dim((a, -FT_H), (b, -FT_H), -30, "18'-0\"")
    lev(d, 262, 0, 'PAVER DECK +0\'-0"'); lev(d, 262, zr(b) + RDp + 1.9, 'TOP OF ROOF +' + ft(zr(b) + RDp + 1.9))
    L = -76
    d.ld((60, zr(60) + 4), (L, zr(204) + RDp + 14), ['(N) RAFTERS: 2x10 SP No.2 @ 12" O.C.,', 'SLOPE 1/2 : 12'], 'l')
    d.ld((-PW / 2 - .75, ZB - 5), (L, ZB - 6), ['(N) BEAM: (2) 2x12 SP No.2, ONE EACH', 'FACE OF THE POST. 3 / S2.0'], 'l')
    d.ld((0, ZB + 1), (L, ZB + 22), ['SIMPSON H10S AT EACH RAFTER,', 'EACH BEAM. 4 / S2.0'], 'l')
    d.ld((GY[0], 50), (L, 52), ['(N) 6x6 P.T. SP No.2 POST'], 'l')
    d.ld((GY[0] - 6, -20), (L, -22), ['(N) 18" DIA. x 36" DEEP', 'CONCRETE FOOTING. 1 / S2.0'], 'l')
    return d.out()

# ---------------------------------------------------------------- S2.0 details (1 1/2" = 1'-0")
COAT, STL = '#3a4254', '#2b3550'
def earth(d, x0, y0, x1, y1): d.hat('earth', [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], w=0, c='none')
def pavers(d, x0, x1, top=0.0):
    """pavers on a sand bed, seen in section"""
    d.rc(x0, top - 3.4, x1, top - 2.4, w=.004, c=MUT, fill='#eceff3')
    n = max(1, int(round(abs(x1 - x0) / 8.0))); w = (x1 - x0) / n
    for k in range(n): d.rc(x0 + k * w + .12, top - 2.4, x0 + (k + 1) * w - .12, top, w=.008, c=MUT, fill='#e3e7ee')
def bolt(d, x0, x1, z, r=.55):
    """through bolt seen from the side: shank, washers, head and nut"""
    d.pl([(x0 - 1.3, z), (x1 + 1.5, z)], w=.02, c=STL)
    for x, s_ in ((x0, -1), (x1, 1)):
        d.rc(x + s_ * .0, z - 1.0, x + s_ * .22, z + 1.0, w=.006, c=STL, fill='#fff'); d.rc(x + s_ * .22, z - .7, x + s_ * .85, z + .7, w=.008, c=STL, fill=STL)
def nail_dots(d, pts, r=.16):
    for x, y in pts: d.ci(x, y, r, w=.004, c=STL, fill=STL)
def det_footing():
    d = D(8, 'd1', 1.0); R_ = 9.0
    earth(d, -28, -41, 28, -3.4); d.rc(-R_, -36, R_, 0, w=0, c='none', fill='#fff')
    pavers(d, -28, -R_); pavers(d, R_, 28)
    d.hr('conc', -R_, -36, R_, 0, w=.02)
    d.rc(-PW / 2, -EMB, PW / 2, 0, w=.012, c=BLU, fill=TINT); d.pl([(-PW / 2, 0), (-PW / 2, -EMB), (PW / 2, -EMB), (PW / 2, 0)], w=.035, c=COAT)
    d.wd(-PW / 2, 0, PW / 2, 14); d.brk(14, -PW / 2 - 1.5, PW / 2 + 1.5, horiz=True)
    for z in (-33.0, -32.3): d.pl([(-6, z), (6, z)], w=.028, c=STL)
    for x in (-4.5, 4.5): d.ci(x, -31.5, .3, w=.004, c=STL, fill=STL)
    d.brk(-28, -41, -3.4); d.brk(28, -41, -3.4)
    d.dim((-R_, -41), (R_, -41), -4, '1\'-6" DIA.'); d.dim((-R_ - 14, -36), (-R_ - 14, 0), 1, "3'-0\""); d.dim((PW / 2 + 3, -EMB), (PW / 2 + 3, 0), -1, '2\'-6" EMBED'); d.dim((R_ + 10, -36), (R_ + 10, -33), -1, '3" CLR.', out=True)
    R = 36
    d.ld((PW / 2 - 1, 9), (R, 11), ['6x6 P.T. POST'], 'r'); d.ld((PW / 2, -10), (R, -2), ['FIBERED ROOF COATING AROUND', 'THE EMBEDDED P.T. POST'], 'r')
    d.ld((R_ - 2, -22), (R, -20), ['18" DIA. x 36" DEEP CONCRETE', 'FOOTING, 3,000 PSI'], 'r'); d.ld((5, -32.6), (R, -37), ['(2) #4 EACH WAY, 3" CLEAR'], 'r')
    d.ld((-18, -1.2), (-34, 9), ['(E) PAVERS, CUT AND', 'RESET AT THE FOOTING'], 'l'); d.ld((-20, -22), (-34, -24), ['UNDISTURBED OR', 'COMPACTED SOIL'], 'l')
    return d.out()
def det_spread():
    d = D(8, 'd2', 1.0); h = 12.0
    earth(d, -30, -29, 30, 0); d.rc(-h, -24, h, 1, w=0, c='none', fill='#fff'); d.pl([(-30, 0), (-h, 0)], w=.02); d.pl([(h, 0), (30, 0)], w=.02)
    d.hr('conc', -h, -24, h, 1, w=.02)
    for z, s_ in ((-21.0, 1), (-2.0, -1)):
        d.pl([(-9, z), (9, z)], w=.028, c=STL)
        for x in (-7.5, -2.5, 2.5, 7.5): d.ci(x, z + s_ * .85, .33, w=.004, c=STL, fill=STL)
    d.wd(-PW / 2, 2, PW / 2, 18); d.brk(18, -PW / 2 - 1.5, PW / 2 + 1.5, horiz=True)
    d.rc(-PW / 2 - .12, 1, PW / 2 + .12, 2, w=.01, c=STL, fill='#cfd5de')                                    # standoff base
    for s_ in (-1, 1): d.rc(s_ * (PW / 2), 2, s_ * (PW / 2 + .14), 9.5, w=.008, c=STL, fill=STL); nail_dots(d, [(s_ * (PW / 2 + .07), z) for z in (3.5, 5.5, 7.5)], r=.2)
    d.pl([(0, 3.2), (0, -10)], w=.03, c=STL); d.rc(-.9, 2, .9, 2.5, w=.006, c=STL, fill='#fff'); d.rc(-.6, 2.5, .6, 3.2, w=.006, c=STL, fill=STL); d.rc(-1.0, -10.3, 1.0, -9.9, w=.006, c=STL, fill=STL)
    d.brk(-30, -29, 0); d.brk(30, -29, 0)
    d.dim((-h, -29), (h, -29), -4, "2'-0\" SQUARE"); d.dim((-h - 14, -24), (-h - 14, 1), 1, "2'-0\""); d.dim((h + 10, -24), (h + 10, -21), -1, '3" CLR.', out=True)
    R = 38
    d.ld((PW / 2 - 1, 14), (R, 16.5), ['6x6 P.T. POST'], 'r'); d.ld((PW / 2 + .14, 6), (R, 9.5), ['SIMPSON ABU66Z POST BASE'], 'r')
    d.ld((0, -6), (R, 2), ['5/8" ALL-THREAD ROD, DRILLED AND', 'EPOXIED 10" INTO THE CONCRETE,', 'OR CAST IN PLACE WITH A', 'CAPTURED 2" SQUARE WASHER'], 'r')
    d.ld((8, -21), (R, -20), ['24" SQUARE x 24" DEEP CONCRETE', 'FOOTING WITH (4) #5 EACH WAY,', 'TOP AND BOTTOM'], 'r')
    d.ld((-h + 1, 1), (-34, 12), ['TOP OF FOOTING', '1" MIN. ABOVE GRADE'], 'l'); d.ld((-22, -14), (-34, -16), ['UNDISTURBED OR', 'COMPACTED SOIL'], 'l')
    return d.out()
def det_beam_post():
    d = D(8, 'd3', 1.0); z1 = 30.0; z0 = z1 - BD; b1, b2 = z0 + 3.0, z1 - 3.0
    # section through the beam
    d.wd(-PW / 2, 0, PW / 2, z1); d.brk(0, -PW / 2 - 1.5, PW / 2 + 1.5, horiz=True)
    d.X(-PW / 2 - 1.5, z0, -PW / 2, z1, w=.02); d.X(PW / 2, z0, PW / 2 + 1.5, z1, w=.02)
    for z in (b1, b2): bolt(d, -PW / 2 - 1.5, PW / 2 + 1.5, z)
    d.wdp([(-11, z1), (11, z1), (11, z1 + 4.5), (-11, z1 + 4.5)], w=.01); d.brk(z1 + 4.5, -11, 11, horiz=True); d.tx(0, z1 + 6.5, 'RAFTER', a='middle', c=MUT, sz=.085)
    # elevation
    ox = 44.0
    d.wd(ox - PW / 2, 0, ox + PW / 2, z0); d.brk(0, ox - PW / 2 - 1.5, ox + PW / 2 + 1.5, horiz=True)
    d.wd(ox - 22, z0, ox + 22, z1, g='h', fill=TINT2); d.brk(ox - 22, z0 - 1.5, z1 + 1.5); d.brk(ox + 22, z0 - 1.5, z1 + 1.5)
    for sx in (-1, 1): d.pl([(ox + sx * PW / 2, z0), (ox + sx * PW / 2, z1)], w=.008, c=BLU, dash='.06 .04')
    for z in (b1, b2): d.ci(ox, z, 1.0, w=.008, c=STL, fill='#fff'); d.pl([(ox + .7 * math.cos(math.radians(a)), z + .7 * math.sin(math.radians(a))) for a in range(0, 360, 60)], w=.008, c=STL, fill=STL, close=True)
    d.tx(0, -6, 'SECTION', a='middle', c=MUT, b=600); d.tx(ox, -6, 'ELEVATION', a='middle', c=MUT, b=600)
    R = ox + 30
    d.ld((ox + 16, z1 - 3), (R, z1 + 4), ['BEAM PER PLAN: (2) 2x12 SP No.2,', 'ONE EACH FACE OF THE POST'], 'r')
    d.ld((ox + 1, b1), (R, z0 + 2), ['(2) 1/2" DIA. THROUGH BOLTS', 'WITH WASHERS'], 'r')
    d.ld((ox + PW / 2, 8), (R, 9), ['POST PER PLAN:', '6x6 P.T. SP No.2'], 'r')
    return d.out()
def det_rafter():
    d = D(8, 'd4', 1.0); zb = 0.0
    xr = PW / 2 + 1.5
    d.wd(-PW / 2, -26, PW / 2, zb - BD); d.brk(-26, -PW / 2 - 1.5, PW / 2 + 1.5, horiz=True)
    for sx in (-1, 1): d.pl([(sx * PW / 2, zb - BD), (sx * PW / 2, zb)], w=.008, c=BLU, dash='.06 .04')
    d.X(-xr, zb - BD, -PW / 2, zb, w=.02); d.X(PW / 2, zb - BD, xr, zb, w=.02)
    for z in (zb - BD + 3, zb - 3): bolt(d, -xr, xr, z)
    a, b = -xr - OH, 30.0; z = lambda x: zb + (x + xr) * SL
    d.wdp([(a, z(a)), (b, z(b)), (b, z(b) + RDp), (a, z(a) + RDp)]); d.brk(b, z(b) - 1.5, z(b) + RDp + 3)
    d.X(a - 1.5, z(a), a, z(a) + RDp, w=.02)                                                              # fascia
    d.pl([(a - 1.5, z(a) + RDp), (b, z(b) + RDp), (b, z(b) + RDp + .6), (a - 1.5, z(a) + RDp + .6)], w=.01, c=BLU, fill='#f4f8ff', close=True)   # sheathing
    t0 = RDp + .6
    d.pl([(a - 2.6, z(a) + t0), (b, z(b) + t0), (b, z(b) + t0 + 1.25), (a - 2.6, z(a) + t0 + 1.25)], w=.01, c=STL, fill='#e9edf2', close=True)   # roofing panel, along the ribs
    d.pl([(a - 2.6, z(a) + t0 + .2), (b, z(b) + t0 + .2)], w=.02, c=STL)
    d.pl([(a - 2.6, z(a) + t0 + .1), (a - 2.6, z(a) + RDp - 2.2), (a - 2.0, z(a) + RDp - 2.8)], w=.014, c=STL)                                      # drip edge
    # hurricane tie on the inside face of the beam, up the side of the rafter
    d.pl([(xr, zb - 5.5), (xr + .16, zb - 5.5), (xr + .16, zb + 6.5), (xr - 1.3, zb + 6.5), (xr - 1.3, zb + .2), (xr, zb + .2)], w=.008, c=STL, fill='#b9c2d0', close=True)
    nail_dots(d, [(xr + .08, zb - 1.5), (xr + .08, zb - 3.2), (xr + .08, zb - 4.8), (xr - .6, zb + 2), (xr - .6, zb + 3.6), (xr - .6, zb + 5.2)], r=.17)
    nail_dots(d, [(a - .75, z(a) + 2.5), (a - .75, z(a) + 6.7)], r=.2)
    d.pl([(8, z(8) + t0 + 4), (20, z(8) + t0 + 4), (20, z(8) + t0 + 4.5)], w=.008); d.tx(14, z(8) + t0 + 4.7, '12', a='middle', sz=.085); d.tx(21, z(8) + t0 + 3.1, '1/2', sz=.085)
    d.dim((a, zb - BD - 5), (-xr, zb - BD - 5), -1, '1\'-0" OVERHANG')
    R = 40
    d.ld((24, z(24) + t0 + .8), (R, z(b) + t0 + 9), ['26 GA. METAL R-PANEL ROOFING,', 'FASTENED FOR THE ROOF UPLIFT SCHEDULE'], 'r')
    d.ld((26, z(26) + RDp + .3), (R, z(b) + 9), ['19/32" ROOF SHEATHING,', 'EDGE NAILING PER PLAN'], 'r')
    d.ld((24, z(24) + 4), (R, z(b) + 1), ['RAFTER PER PLAN:', '2x10 SP No.2 @ 12" O.C.'], 'r')
    d.ld((xr + .16, zb + 3), (R, -8), ['SIMPSON H10S HURRICANE TIE', 'AT EACH RAFTER'], 'r')
    d.ld((xr - .75, zb - 8), (R, -17), ['DROP BEAM PER PLAN,', 'THROUGH-BOLTED TO THE POST'], 'r')
    d.ld((a - .75, z(a) + 4.6), (a - 12, z(a) + 15), ['2x10 FASCIA WITH (2) 16d', 'NAILS AT EACH RAFTER'], 'l')
    d.ld((a - 2.6, z(a) + RDp - 1.5), (a - 12, z(a) - 2), ['DRIP EDGE'], 'l')
    return d.out()
def det_diaphragm():
    """typical horizontal diaphragm, plan view, not to scale"""
    d = D(23, 'd5', 1.0); W_, H_ = 96.0, 96.0
    d.rc(0, 0, W_, H_, w=.02, c=BLU, fill='#f4f8ff')
    for x in range(0, int(W_) + 1, 12): d.pl([(x, -5), (x, H_ + 5)], w=.006, c=GRAIN, dash='.08 .05')
    d.pl([(0, 48), (W_, 48)], w=.012, c=BLU)
    for x in (48,): d.pl([(x, 0), (x, 48)], w=.012, c=BLU)
    pass
    pts = []
    for x in range(0, int(W_) + 1, 12):
        for y in range(3, int(H_), 6): pts.append((min(max(x, .8), W_ - .8), y))
    nail_dots(d, pts, r=.5)
    for y in (0.8, 47.2, 48.8, 95.2): nail_dots(d, [(x, y) for x in range(3, int(W_), 6)], r=.5)
    d.dim((0, H_ + 5), (96, H_ + 5), 7, "8'-0\" SHEET"); d.dim((W_, 48), (W_, 96), -7, "4'-0\"")
    R = W_ + 22
    d.ld((78, 47.2), (R, 66), ['EDGE NAILING (E.N.): 10d @ 6" O.C.'], 'r'); d.ld((84, 21), (R, 44), ['FIELD NAILING (F.N.): 10d @ 6" O.C.'], 'r')
    d.ld((81, .8), (R, 20), ['BOUNDARY NAILING (B.N.) AT THE PERIMETER,', 'SAME AS THE EDGE NAILING, U.O.N.'], 'r')
    d.ld((24, 72), (-18, 80), ['4\'-0" x 8\'-0" SHEATHING, FACE GRAIN', 'PERPENDICULAR TO THE RAFTERS,', 'IN A STAGGERED JOINT PATTERN'], 'l')
    d.ld((36, -3.5), (-18, 8), ['RAFTERS BELOW', '@ 12" O.C.'], 'l'); d.ld((48, 30), (-18, 40), ['EDGE OF SHEET, TYP.'], 'l')
    return d.out()

# ---------------------------------------------------------------- S0.0 roof wind zones (components and cladding)
def roof_wind_zones():
    """roof plan with the components-and-cladding zones, a = 3'-0", at the roof framing plan scale"""
    d = D(32, 'wz', 1.12); A_ = 36.0; x0, y0, x1, y1 = -OH, -OH, 240 + OH, 192 + OH
    Z1, Z2, Z3 = '#f4f8ff', '#d6e3fb', '#a9c4f3'
    d.rc(x0, y0, x1, y1, w=0, c='none', fill=Z1)
    for (a, b, c_, e) in ((x0 + A_, y0, x1 - A_, y0 + A_), (x0 + A_, y1 - A_, x1 - A_, y1), (x0, y0 + A_, x0 + A_, y1 - A_), (x1 - A_, y0 + A_, x1, y1 - A_)): d.rc(a, b, c_, e, w=.006, c=BLU, fill=Z2)
    for (a, b) in ((x0, y0), (x1 - A_, y0), (x0, y1 - A_), (x1 - A_, y1 - A_)): d.rc(a, b, a + A_, b + A_, w=.006, c=BLU, fill=Z3)
    d.rc(x0, y0, x1, y1, w=.02, c=BLU)
    grid(d, -40, 232, -40, 280)
    def zb(x, y, t): d.ci(x, y, 7.5, w=.012, c=BLU, fill='#fff'); d.tx(x, y - 2.8, t, a='middle', b=700, sz=.13, c=BLU)
    zb(120, 96, '1')
    for x, y in ((120, y0 + A_ / 2), (120, y1 - A_ / 2), (x0 + A_ / 2, 96), (x1 - A_ / 2, 96)): zb(x, y, '2')
    for x, y in ((x0 + A_ / 2, y0 + A_ / 2), (x1 - A_ / 2, y0 + A_ / 2), (x0 + A_ / 2, y1 - A_ / 2), (x1 - A_ / 2, y1 - A_ / 2)): zb(x, y, '3')
    d.pl([(150, 150), (150, 120)], w=.012); d.pl([(150, 120), (146, 130), (154, 130)], w=.008, fill=INK, close=True); d.tx(156, 140, 'SLOPE 1/2 : 12', c=INK, b=600)
    d.dim((x0, y0), (x0 + A_, y0), -14, "a = 3'-0\""); d.dim((x1 - A_, y0), (x1, y0), -14, "a = 3'-0\""); d.dim((x0, y0), (x1, y0), -30, "22'-0\" ROOF")
    d.dim((x0, y0), (x0, y0 + A_), 14, "a"); d.dim((x0, y1 - A_), (x0, y1), 14, "a"); d.dim((x0, y0), (x0, y1), 30, "18'-0\" ROOF")
    return d.out()
