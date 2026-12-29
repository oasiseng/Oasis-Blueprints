// Oasis-Blueprints · https://github.com/oasiseng/Oasis-Blueprints · MIT License, Copyright (c) 2026 Oasis Engineering, LLC
// pool.js — job-local drawing code for this project (kept beside the project file, not in the installed skill).
// Job type "pool": an in-ground shotcrete pool behind an existing house, with a tanning ledge, deck, equipment pad, screen
// enclosure by others and a removable child fence. It is not based on a kit view: the kit ships none for pools.
// Seven field sheets from one project file, each with its own view, as the manufactured-home view does it:
//   sheets[].view = "site", "shell", "barrier", "piping", "equipment", "fittings", "electric".   P.sheetData[view] = that sheet's summary, facts, steps
//   and, for a pool that outgrows a view, its scales: "scales": { "plan": 48 }.
// All positions come from P.geometry, in inches: x east and y north from the west end of the rear wall of the house, z up
// from the top of the deck. Change "pool.clear" and the pool moves away from the house on every sheet.
// What is particular to this job (see "Job-specific drawing code" in references/writing-views.md):
//   - one rectangular basin with the ledge on the house side at the shallow end, seat at the deep end, pool parallel to the house
//   - one curtain of steel in an 8 in. shell, bars placed from the soil side
//   - each pipe and wire keeps one colour on every sheet (PAL.line in the kit), plus a label or its own dash, so the sheets still read in grey
//   - on the barrier sheet green is what keeps a child out, and orange is an opening that still needs protecting
//   - the schematics (water flow, riser), the pump curve and the tables are drawn "not to scale" in sheet inches
//   - the pad is drawn for one pump, one filter, one heater and one salt cell in a row, with the pump at the house end
//   - note positions suit a pool of about this size. A very different pool needs some of them moved
'use strict';

const INK = PAL.ink, BLUE = PAL.new, GREY = PAL.exist, RED = PAL.eor, UP = s => String(s).toUpperCase();
const TINT = { water: '#cfe3fa', ledge: '#e6f1fd', cope: '#dde2ea', deck: '#f8f7f3', room: '#f7f8fa', patio: '#edeff2', step: '#a9c8f4', lawn: '#f0f5ea' };
// S suction, V vacuum, R return, F water feature, W fill and overflow, E 12 V conduit. M is the water between the pump and valve C: blue, like the units it runs through.
const LINE = { S: PAL.line.suction, V: PAL.line.vacuum, R: PAL.line.return, F: PAL.line.feature, W: PAL.line.fill, E: PAL.line.lowvolt, M: { c: BLUE, w: 2.6, tint: '#bcd3f9', solid: '#3f80e6' } }, COPPER = PAL.line.bond;
const SAFE = { c: '#0b7a4b', tint: '#eef7f1', gate: '#dcefe4', mesh: '#a9d3bf', solid: '#1f9c66' }, OPEN = { c: '#b45309', line: '#d97706', solid: '#e39a3b' };
SCALE_LABEL[120] = '1" = 10\'';
const GAL = 7.48;

// ---- one geometry for every sheet
function poolDerive(P) {
  const g = P.geometry, p = g.pool, h = g.house, G = { g, p, h, lot: g.lot, dk: g.deck, pad: g.pad, sh: p.shell, cp: p.coping };
  G.x0 = p.x0; G.x1 = p.x0 + p.length; G.lx1 = p.x0 + p.ledge.length;                                  // water, west to east. The ledge is at the west end
  G.yc = p.clear; G.yl = p.clear + p.coping; G.y0 = G.yl + p.ledge.width; G.y1 = G.y0 + p.width;       // coping face, ledge water, basin water, far side
  G.xs = p.x0 + p.shallowLen; G.xd = G.xs + p.slopeLen;                                                 // the floor slopes between these
  G.zw = -p.water; G.zl = -p.water - p.ledge.water; G.zs = -p.water - p.shallow; G.zd = -p.water - p.deep; G.toe = G.zl - p.shell;
  G.zf = x => (x <= G.xs ? G.zs : x >= G.xd ? G.zd : G.zs + (G.zd - G.zs) * (x - G.xs) / (G.xd - G.xs));  // floor level at x
  const s = p.step, cx = (G.x0 + G.lx1) / 2; G.st = { x0: cx - s.width / 2, x1: cx + s.width / 2, y1: G.y0 + 2 * s.tread, ym: G.y0 + s.tread, z1: G.zl - s.riser, z2: G.zl - 2 * s.riser };
  G.seat = G.x1 - p.seat; G.zseat = G.zw - p.seatWater;
  const c = p.coping; G.inn = [[G.x0, G.yl], [G.lx1, G.yl], [G.lx1, G.y0], [G.x1, G.y0], [G.x1, G.y1], [G.x0, G.y1]];
  G.out = [[G.x0 - c, G.yc], [G.lx1 + c, G.yc], [G.lx1 + c, G.y0 - c], [G.x1 + c, G.y0 - c], [G.x1 + c, G.y1 + c], [G.x0 - c, G.y1 + c]];
  const area = q => Math.abs(q.reduce((a, r, i) => { const n = q[(i + 1) % q.length]; return a + r[0] * n[1] - n[0] * r[1]; }, 0)) / 2 / 144, A = {};
  A.water = area(G.inn); A.pool = area(G.out); A.cage = (G.dk.east - G.dk.west) * G.dk.north / 144; A.pad = G.pad.width * G.pad.length / 144; A.deck = A.cage - A.pool - A.pad;
  A.house = h.width * h.depth / 144; A.drive = (g.drive.x1 - g.drive.x0) * (-h.depth - g.lot.front) / 144; A.lot = (g.lot.east - g.lot.west) * (g.lot.rear - g.lot.front) / 144; G.A = A;
  G.perim = G.inn.reduce((a, r, i) => { const n = G.inn[(i + 1) % 6]; return a + Math.abs(n[0] - r[0]) + Math.abs(n[1] - r[1]); }, 0) / 12;
  const W = p.width / 12, L1 = p.shallowLen / 12, L2 = p.slopeLen / 12, L3 = p.length / 12 - L1 - L2, a = p.shallow / 12, b = p.deep / 12;
  const seat = (p.deep - p.seatWater) / 12 * W * p.seat / 12, steps = s.width / 12 * s.tread / 12 * ((G.z1s = G.st.z1 - G.zs) + (G.st.z2 - G.zs)) / 12, cove = 0.2146 * (p.radius / 12) ** 2 * 2 * (p.length + p.width) / 12;
  G.gal = Math.round((W * (L1 * a + L2 * (a + b) / 2 + L3 * b) + p.ledge.length * p.ledge.width * p.ledge.water / 1728 - seat - steps - cove) * GAL / 100) * 100;
  // child fence: the open side of the patio, column to column
  const t = h.patio, k = [t.x0]; for (const x of t.columns) k.push(x, x + t.col); k.push(t.x1); G.fy = -t.col / 2; G.runs = []; for (let i = 0; i < k.length; i += 2) G.runs.push([k[i], k[i + 1]]);
  G.gate = [G.runs[1][0], G.runs[1][0] + g.fence.gate]; G.fenceFt = G.runs.reduce((q, r) => q + r[1] - r[0], 0);
  G.dig = z => z - p.shell - p.gravel;
  return G;
}
const num = n => Math.round(n).toLocaleString('en-US');

// ---- small drawing helpers
function raw(v, pts, o = {}, close) {                                  // a line with its own weight (points), colour and dash (points)
  for (const p of pts) v.ext(p[0], p[1]);
  v.out.push(`<${close ? 'polygon' : 'polyline'} points="${pts.map(p => r3(p[0]) + ',' + r3(-p[1])).join(' ')}" style="fill:${o.fill || 'none'};stroke:${o.c || (o.fill ? 'none' : INK)};stroke-width:${r3(v.pt(o.w || 0.8))};${o.dash ? 'stroke-dasharray:' + o.dash.map(d => r3(v.pt(d))).join(' ') + ';' : ''}stroke-linejoin:round;stroke-linecap:${o.cap || 'butt'}"/>`);
}
const box = (v, x0, y0, x1, y1, fill) => raw(v, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], { fill }, true);
const bareH = (v, ...a) => { v.dimH(...a); v.out.pop(); }, bareV = (v, ...a) => { v.dimV(...a); v.out.pop(); };   // a dimension whose text goes somewhere else
function hatch(v, x0, y0, x1, y1, c = GREY, step = 5, w = 0.45) {      // 45 degree lines, step in points
  const s = v.pt(step), H = y1 - y0; for (let t = x0 - H + s; t < x1; t += s) { const a = Math.max(t, x0), b = Math.min(t + H, x1); if (b > a) raw(v, [[a, y0 + a - t], [b, y0 + b - t]], { c, w }); }
}
const fillet = (cx, cz, r, a0, a1, n = 8) => Array.from({ length: n + 1 }, (_, i) => { const a = (a0 + (a1 - a0) * i / n) * Math.PI / 180; return [cx + r * Math.cos(a), cz + r * Math.sin(a)]; });
function northUp(v, x, y, pt = 15) { const r = v.pt(pt); v.circle(x, y, r, 'o2'); v.poly([[x, y + r * 0.86], [x + r * 0.36, y - r * 0.5], [x, y - r * 0.22]], 'dot'); raw(v, [[x, y + r * 0.86], [x - r * 0.36, y - r * 0.5], [x, y - r * 0.22]], { w: 0.6 }, true); v.text('N', x, y + r + v.pt(4), { cls: 'tb', anchor: 'middle' }); }
function flow(v, pts, c = BLUE) { raw(v, pts, { c, w: 1.2 }); const a = pts[pts.length - 2], b = pts[pts.length - 1], t = Math.atan2(b[1] - a[1], b[0] - a[0]), L = v.pt(9), w = v.pt(3.4); raw(v, [[b[0] + L * Math.cos(t) * 0.4, b[1] + L * Math.sin(t) * 0.4], [b[0] - L * 0.6 * Math.cos(t) - w * Math.sin(t), b[1] - L * 0.6 * Math.sin(t) + w * Math.cos(t)], [b[0] - L * 0.6 * Math.cos(t) + w * Math.sin(t), b[1] - L * 0.6 * Math.sin(t) - w * Math.cos(t)]], { fill: c }, true); }
function breakLine(v, x0, y0, x1, y1) { const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, L = Math.hypot(x1 - x0, y1 - y0), ux = (x1 - x0) / L, uy = (y1 - y0) / L, a = v.pt(3), b = v.pt(6); v.poly([[x0, y0], [mx - ux * a, my - uy * a], [mx - ux * a / 2 - uy * b, my - uy * a / 2 + ux * b], [mx + ux * a / 2 + uy * b, my + uy * a / 2 - ux * b], [mx + ux * a, my + uy * a], [x1, y1]], 'o2', false); }
function soilBand(v, x0, x1, z, d = 5) { const s = v.pt(6), h = v.pt(d); raw(v, [[x0, z], [x1, z]], { w: 0.8 }); for (let x = x0 + s * 0.3; x < x1 - s * 0.6; x += s * 1.5) { raw(v, [[x, z], [x - h * 0.8, z - h]], { c: '#a89f8a', w: 0.5 }); raw(v, [[x + s * 0.45, z], [x + s * 0.45 - h * 0.8, z - h]], { c: '#a89f8a', w: 0.5 }); } }
const inkOf = (v, c) => { v.out[v.out.length - 1] = v.out[v.out.length - 1].replace('<text ', `<text style="fill:${c}" `); };   // the colour of the text just written
const gravelLine = (v, pts) => raw(v, pts, { c: '#8a94a6', w: 3.4, dash: [0.4, 4.6], cap: 'round' });

// A table in sheet inches. cols = [[heading, width in inches]...], rows = [[cell...]...]. A cell that starts with "!" is owed by the engineer.
function tableSvg(id, cols, rows, o = {}) {
  const v = new View(1, id), sz = o.size || 12.5, lh = sz / 72 * 1.24, pad = 0.07, W = cols.reduce((a, c) => a + c[1], 0); let y = 0;
  const fit = (s, w, k) => wrap(s, Math.max(6, Math.floor((w - 0.16) / (sz / 72 * k))));
  if (cols.some(c => c[0])) { const h = 0.32; box(v, 0, -h, W, 0, INK); let x = 0; for (const c of cols) { v.text(UP(c[0]), x + 0.08, -h + 0.1, { cls: 'eorX', size: 11 }); x += c[1]; } y = -h; }
  for (const r of rows) { const cells = r.map((s, i) => { if (s && s.badge) return { mark: s, t: ' ' }; const red = String(s)[0] === '!'; return { red, t: fit(red ? String(s).slice(1) : s, cols[i][1] - (red ? 0.18 : 0), i === 0 ? 0.52 : 0.475) }; });
    const n = Math.max(...cells.map(c => c.t.split('\n').length)), H = n * lh + 2 * pad; let x = 0;
    cells.forEach((c, i) => { const ty = y - pad - sz / 72 * 0.82; let tx = x + 0.08; if (c.mark) { badge(v, x + 0.2, y - H / 2, c.mark.badge, c.mark.c); x += cols[i][1]; return; }
      if (c.red) { const w = 0.125, yb = ty - 0.012; v.poly([[tx, yb], [tx + w, yb], [tx + w / 2, yb + w * 0.95]], 'eorT'); v.text('!', tx + w / 2, yb + 0.018, { cls: 'eorX', size: 7.5, anchor: 'middle' }); tx += w + 0.05; }
      v.text(c.t, tx, ty, { cls: c.red ? 'tR' : i === 0 ? 'tb' : 't', size: sz, lh: 1.24 }); x += cols[i][1]; });
    y -= H; raw(v, [[0, y], [W, y]], { c: PAL.rule, w: 0.7 }); }
  return v.svg();
}
// a pipe size from the project's pipe table, as it is written on a drawing: 2½ in. -> 2½"
const sizeOf = (P, key) => { const r = (P.pipes || []).find(p => p.key === key); return r ? r.size.replace(/\s*in\.$/, '"') : ''; };
// an answer in the engineer's words, or a red cell while the item is open
const owed = (P, key, what) => answer(P, key) || '!' + what;

// ---- the plan everything else is drawn on. o: south (how much of the house to draw), east/west (where to crop), cage, fence, pad, pool ('new'), words
function basePlan(v, P, G, o = {}) {
  const { h, dk, pad: d } = G, S = -(o.south || 150), X0 = Math.max(0, o.west == null ? 0 : o.west), X1 = Math.min(h.width, o.east == null ? h.width : o.east), t = h.patio, w = h.wall;
  // deck first, then the house
  const D0 = Math.max(dk.west, o.west == null ? -1e9 : o.west), D1 = Math.min(dk.east, o.east == null ? 1e9 : o.east), DN = Math.min(dk.north, o.north == null ? 1e9 : o.north);
  box(v, D0, 0, D1, DN, TINT.deck); if (!o.crop) raw(v, [[D0, 0], [D0, DN], [D1, DN], [D1, 0]], { c: BLUE, w: 0.9 });
  if (o.house !== false) {
    if (X0 < t.x0) box(v, X0, S, t.x0, 0, TINT.room); if (X1 > t.x1) box(v, t.x1, S, X1, 0, TINT.room);
    const a = Math.max(X0, t.x0), b = Math.min(X1, t.x1), yb = Math.max(S, -t.depth);
    box(v, a, yb, b, 0, TINT.patio); raw(v, [[a, 0], [b, 0]], { c: GREY, w: 0.9 });
    const wall = (x0, y0, x1, y1) => { x0 = Math.max(x0, X0); x1 = Math.min(x1, X1); y0 = Math.max(y0, S); if (x1 > x0 && y1 > y0) v.rect(x0, y0, x1, y1, 'exw', { fill: v.pat('wall') }); };
    const cut = (x0, x1, y0, y1, ops) => { let x = x0; for (const q of ops.filter(q => q.x0 >= x0 && q.x1 <= x1).sort((m, n) => m.x0 - n.x0)) { wall(x, y0, q.x0, y1); x = q.x1; } wall(x, y0, x1, y1); };
    cut(0, t.x0, -w, 0, h.openings); cut(t.x1, h.width, -w, 0, h.openings); wall(0, S, w, -w); wall(h.width - w, S, h.width, -w); wall(t.x0 - w, S, t.x0, -w); wall(t.x1, S, t.x1 + w, -w);
    if (S < -t.depth) cut(t.x0 - w, t.x1 + w, -t.depth - w, -t.depth, [h.slider]);
    for (const q of h.openings) { if (q.x0 < X0 || q.x1 > X1) continue; box(v, q.x0, -w, q.x1, 0, '#fff'); raw(v, [[q.x0, 0], [q.x1, 0]], { c: GREY, w: 0.7 }); raw(v, [[q.x0, -w], [q.x1, -w]], { c: GREY, w: 0.7 });
      if (q.kind === 'window') raw(v, [[q.x0, -w / 2], [q.x1, -w / 2]], { c: GREY, w: 1.1 });
      else { const L = q.x1 - q.x0; raw(v, [[q.x1, 0], [q.x1, L]], { c: GREY, w: 1.6 }); v.arc(q.x1, 0, L, 90, 180, 'o2'); } }
    if (S < -t.depth) { const q = h.slider, m = (q.x0 + q.x1) / 2, y = -t.depth - w; box(v, q.x0, y, q.x1, y + w, '#fff'); raw(v, [[q.x0, y + w], [q.x1, y + w]], { c: GREY, w: 0.7 }); raw(v, [[q.x0, y + w * 0.65], [m, y + w * 0.65]], { c: GREY, w: 1.4 }); raw(v, [[m, y + w * 0.35], [q.x1, y + w * 0.35]], { c: GREY, w: 1.4 }); }
    for (const x of t.columns) if (x >= X0 && x + t.col <= X1) v.rect(x, -t.col, x + t.col, 0, 'exw', { fill: PAL.existSolid });
  }
  if (o.pool !== false) drawPool(v, P, G, o);
  if (o.pad !== false) { v.rect(d.x0, d.y0, d.x0 + d.width, d.y0 + d.length, 'new', { fill: '#fff' }); if (o.padHatch !== false) hatch(v, d.x0, d.y0, d.x0 + d.width, d.y0 + d.length, '#a9c1ee', 7); }
  if (o.cage !== false) cageLine(v, G, o);
  if (o.fence !== false) fenceLine(v, G, o);
}
function drawPool(v, P, G, o = {}) {
  v.poly(G.out, 'new', true, { fill: TINT.cope }); v.poly(G.inn, 'new', true, { fill: TINT.water }); box(v, G.x0, G.yl, G.lx1, G.y0, TINT.ledge); raw(v, [[G.x0, G.y0], [G.lx1, G.y0]], { c: BLUE, w: 0.9 });
  box(v, G.seat, G.y0, G.x1, G.y1, TINT.step); raw(v, [[G.seat, G.y0], [G.seat, G.y1]], { c: BLUE, w: 0.8 });
  box(v, G.st.x0, G.y0, G.st.x1, G.st.y1, TINT.step); raw(v, [[G.st.x0, G.y0], [G.st.x0, G.st.y1], [G.st.x1, G.st.y1], [G.st.x1, G.y0]], { c: BLUE, w: 0.8 }); raw(v, [[G.st.x0, G.st.ym], [G.st.x1, G.st.ym]], { c: BLUE, w: 0.8 });
  if (o.slope !== false) for (const x of [G.xs, G.xd]) raw(v, [[x, G.y0], [x, G.y1]], { c: BLUE, w: 0.7, dash: [6, 3] });
  raw(v, G.inn, { c: BLUE, w: 1.2 }, true);
}
const cageSides = G => { const { dk } = G; return [[dk.west, 0], [dk.west, dk.north], [dk.east, dk.north], [dk.east, 0]]; };
function cagePosts(G) { const q = cageSides(G), out = []; for (let i = 0; i < 3; i++) { const [a, b] = [q[i], q[i + 1]], n = Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 96); for (let k = i ? 1 : 0; k <= n; k++) out.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); } return out; }
function cageLine(v, G, o = {}) {                                      // enclosure by others: shown to fix its line. Its posts are only an example
  raw(v, cageSides(G), { c: o.cageC || INK, w: o.cageW || 1.5, dash: [9, 3.5] }); const s = v.pt(2.6); for (const [x, y] of cagePosts(G)) raw(v, [[x - s, y - s], [x + s, y - s], [x + s, y + s], [x - s, y + s]], { fill: '#fff', c: o.cageC || INK, w: 0.8 }, true);
}
function fenceLine(v, G, o = {}) {
  const y = G.fy, w = o.fenceW || 2.6, r = v.pt(o.fenceR || 2.6);
  for (const [a, b] of G.runs) { const gate = a === G.gate[0]; raw(v, [[gate ? G.gate[1] : a, y], [b, y]], { c: SAFE.c, w });
    if (gate) { const L = G.gate[1] - G.gate[0]; raw(v, [[a, y], [a, y - L]], { c: SAFE.c, w: w * 0.8 }); v.arc(a, y, L, 270, 360, 'o2'); raw(v, [[a, y], [a + L, y]], { c: SAFE.c, w: 0.7, dash: [3, 2.5] }); }
    const s = gate ? G.gate[1] : a, n = Math.max(1, Math.ceil((b - s) / 36 - 0.01)), xs = gate ? [a] : []; for (let i = 0; i <= n; i++) xs.push(s + (b - s) * i / n); for (const x of xs) raw(v, fillet(x, y, r, 0, 360, 12), { fill: '#fff', c: SAFE.c, w: 1 }, true); }
}

// ================================================================== the picture: one scene, drawn with a mode per part
// The kit's isometric looks from +x, +y (the north-east corner of the yard), so the house is behind the pool and the ledge is at its far side.
const ISO = { water: '#8fbdf0', floor: '#dfe5ee', wall: '#c4ccd8', cope: '#5b8fe8', deck: '#dbe7fb', ground: '#e8ece1', dirt: '#d9ceb4', dirt2: '#c9bb99', cage: '#56637a' };
function seg(iso, a, b, c, w = 1.8, dash) { const p = iso.p(...a), q = iso.p(...b), n = k => r3(iso.pt(k)); iso.over.push(`<line x1="${r3(p[0])}" y1="${r3(p[1])}" x2="${r3(q[0])}" y2="${r3(q[1])}" stroke="${c}" stroke-width="${n(w)}" stroke-linecap="round"${dash ? ` stroke-dasharray="${dash.map(n).join(' ')}"` : ''}/>`); }   // a coloured line in a picture
const runSegs = (iso, r, w = 2.2) => { for (let i = 1; i < r[1].length; i++) seg(iso, [...r[1][i - 1], 0.5], [...r[1][i], 0.5], LINE[r[0]].c, 'EW'.includes(r[0]) ? w * 0.6 : w, { F: [7, 3.5], E: [2.6, 2.6], V: [11, 3.2] }[r[0]]); };   // one run of pipeRuns
function rod(iso, a, b, order, c = PAL.steel, w = 1.6) { iso.quad([a, b, [b[0], b[1], b[2] + w], [a[0], a[1], a[2] + w]], c, { order, stroke: c }); }
// o: x0 x1 y0 y1 = the ground shown; house, pit ('dig' | 'steel' | 'shell' | 'done'), deck, cage, fence, pad, water, coping, bond. true or 'new' = this step, 'done' = built before. alarm: 'open' = openings to protect, 'safe' = protected
function poolScene(P, G, o = {}) {
  const iso = new Iso(o.den || 100, o.id || 'iso'), { h, p, dk, pad: d, cp, sh } = G, t = h.patio, X0 = o.x0 == null ? dk.west - 60 : o.x0, X1 = o.x1 == null ? dk.east + 48 : o.x1, Y0 = o.y0 == null ? -130 : o.y0, Y1 = o.y1 == null ? dk.north + 54 : o.y1;
  const S = (a, b, c, e, z0, z1, col, order, x = {}) => iso.solid(a, b, c, e, z0, z1, col, Object.assign({ order }, x)), Q = (q, col, order, x = {}) => iso.quad(q, col, Object.assign({ order }, x));
  const nw = m => m === 'done' ? PAL.existSolid : PAL.newSolid, pit = o.pit || 'done', earth = pit === 'dig' || pit === 'steel', k = earth ? sh + 6 : 0, lk = earth ? cp : 0;   // the dig is wider than the water by the shell and a little room
  const gx = [G.x0 - k - (earth ? 4 : 0), G.lx1 + lk, G.x1 + k + (earth ? 4 : 0)], gy = [G.yl - lk, G.y0 - (earth ? k : 0), G.y1 + k], tk = 4, gc = o.ground || ISO.ground;
  // ---- the inside of the pool or of the dig: floor and the two far faces
  if (pit !== 'none') {
    const dz = earth ? -sh - p.gravel : 0, F = earth ? ISO.dirt : ISO.floor, Wc = earth ? ISO.dirt2 : ISO.wall, zf = x => G.zf(Math.min(Math.max(x, G.x0), G.x1)) + dz, zl = earth ? G.toe : G.zl, by = gy[1], xb = [gx[0], G.xs, G.xd, gx[2]];
    for (let i = 0; i < 3; i++) Q([[xb[i], by, zf(xb[i])], [xb[i + 1], by, zf(xb[i + 1])], [xb[i + 1], gy[2], zf(xb[i + 1])], [xb[i], gy[2], zf(xb[i])]], F, 1, { stroke: shade(F, -0.18) });
    Q([[gx[0], by, zf(gx[0])], [gx[0], gy[2], zf(gx[0])], [gx[0], gy[2], 0], [gx[0], by, 0]], shade(Wc, -0.08), 1.2, { stroke: shade(Wc, -0.3) });                                                    // west face
    Q([[gx[0], by, zf(gx[0])], [G.xs, by, zf(G.xs)], [gx[1], by, zf(gx[1])], [gx[1], by, zl], [gx[0], by, zl]], Wc, 1.2, { stroke: shade(Wc, -0.3) });                                             // under the ledge
    Q([[gx[1], by, zf(gx[1])], [G.xd, by, zf(G.xd)], [gx[2], by, zf(gx[2])], [gx[2], by, 0], [gx[1], by, 0]], Wc, 1.2, { stroke: shade(Wc, -0.3) });                                               // house side of the basin
    Q([[gx[0], gy[0], zl], [gx[1], gy[0], zl], [gx[1], by, zl], [gx[0], by, zl]], F, 1.3, { stroke: shade(F, -0.18) });                                                                             // ledge
    Q([[gx[0], gy[0], zl], [gx[0], by, zl], [gx[0], by, 0], [gx[0], gy[0], 0]], shade(Wc, -0.08), 1.35, { stroke: shade(Wc, -0.3) }); Q([[gx[0], gy[0], zl], [gx[1], gy[0], zl], [gx[1], gy[0], 0], [gx[0], gy[0], 0]], Wc, 1.35, { stroke: shade(Wc, -0.3) });
    if (pit === 'steel') { const c = PAL.newSolid, e = 3;
      for (let x = gx[0] + 12; x < gx[2]; x += 18) { rod(iso, [x, by + e, zf(x) + e], [x, gy[2] - e, zf(x) + e], 1.6, c); rod(iso, [x, by + e, zf(x) + e], [x, by + e, x < gx[1] ? zl : -4], 1.5, c, 0.6); iso.quad([[x, by + e, zf(x)], [x + 1.4, by + e, zf(x)], [x + 1.4, by + e, x < gx[1] ? zl : -4], [x, by + e, x < gx[1] ? zl : -4]], c, { order: 1.5, stroke: c }); }
      for (let y = by + 14; y < gy[2]; y += 20) { for (let i = 0; i < 3; i++) rod(iso, [xb[i], y, zf(xb[i]) + e], [xb[i + 1], y, zf(xb[i + 1]) + e], 1.6, c); iso.quad([[gx[0] + e, y, zf(gx[0])], [gx[0] + e, y + 1.4, zf(gx[0])], [gx[0] + e, y + 1.4, -4], [gx[0] + e, y, -4]], c, { order: 1.5, stroke: c }); }
      for (const z of [-14, -28, -42]) { rod(iso, [gx[0] + e, by + e, z], [gx[0] + e, gy[2] - e, z], 1.55, c); rod(iso, [gx[1], by + e, z], [gx[2] - e, by + e, z], 1.55, c); if (z < zl) rod(iso, [gx[0] + e, by + e, z], [gx[1], by + e, z], 1.55, c); }
      for (let x = gx[0] + 12; x < gx[1]; x += 18) rod(iso, [x, gy[0] + e, zl + 3], [x, by, zl + 3], 1.6, c); for (let y = gy[0] + 10; y < by; y += 14) rod(iso, [gx[0] + e, y, zl + 3], [gx[1] - e, y, zl + 3], 1.6, c); }
    if (!earth) { const c = o.shellAs === 'new' ? shade(PAL.newSolid, 0.35) : '#cbd3df';
      S(G.st.x0, G.st.x1, G.y0, G.st.y1, G.zs, G.st.z2, c, 2); S(G.st.x0, G.st.x1, G.y0, G.st.ym, G.st.z2, G.st.z1, c, 2.1); S(G.seat, G.x1, G.y0, G.y1, G.zd, G.zseat, c, 2.2); }
    if (o.shellAs === 'new') for (const it of iso.items) if (it.order < 1.5) it.color = it.color === ISO.floor ? shade(PAL.newSolid, 0.62) : it.k === 'q' ? shade(PAL.newSolid, 0.42) : it.color;
    if (o.water) for (const q of [[[G.x0, G.yl], [G.lx1, G.yl], [G.lx1, G.y0], [G.x0, G.y0]], [[G.x0, G.y0], [G.x1, G.y0], [G.x1, G.y1], [G.x0, G.y1]]]) Q(q.map(r => [r[0], r[1], G.zw]), ISO.water, 3, { op: 0.62, stroke: 'none' });
  }
  // ---- the ground or the deck around the opening, in bands so the opening stays open
  const bands = (a, b, c, e, z0, z1, col, order, x) => { if (pit === 'none') { S(a, b, c, e, z0, z1, col, order, x); return; }
    const y = [Math.max(c, gy[0]), Math.max(c, gy[1]), Math.min(e, gy[2])], put = (m, n, r, s, q) => { if (n - m > 0.5 && s - r > 0.5) S(m, n, r, s, z0, z1, col, order + q, x); };
    put(a, b, c, y[0], 0); put(a, gx[0], y[0], y[1], 0.01); put(gx[1], b, y[0], y[1], 0.012); put(a, gx[0], y[1], y[2], 0.02); put(gx[2], b, y[1], y[2], 0.022); put(a, b, y[2], e, 0.03); };
  bands(X0, X1, Math.max(Y0, -8), Y1, -tk - 2, o.deck ? -tk : 0, gc, 4, { stroke: shade(gc, -0.12) });
  if (o.deck) { const c = o.deck === 'done' ? '#dfe3e9' : ISO.deck; bands(dk.west, dk.east, 0, dk.north, -tk, 0, c, 4.2, { stroke: shade(c, -0.18) }); }
  if (o.coping) { const c = o.coping === 'done' ? '#b9c0cb' : ISO.cope, z = 1.5, xx = { stroke: shade(c, -0.3) }; S(G.x0 - cp, G.lx1 + cp, G.yc, G.yl, -2, z, c, 4.5, xx); S(G.x0 - cp, G.x0, G.yl, G.y1, -2, z, c, 4.51, xx); S(G.lx1, G.lx1 + cp, G.yl, G.y0 - cp, -2, z, c, 4.52, xx); S(G.lx1, G.x1 + cp, G.y0 - cp, G.y0, -2, z, c, 4.53, xx); S(G.x1, G.x1 + cp, G.y0, G.y1, -2, z, c, 4.54, xx); S(G.x0 - cp, G.x1 + cp, G.y1, G.y1 + cp, -2, z, c, 4.55, xx); }
  if (o.pad) { const c = nw(o.pad); S(d.x0, d.x0 + d.width, d.y0, d.y0 + d.length, 0, 4, shade(c, 0.5), 5); if (o.equip) { const e = nw(o.equip), { heater: H, filter: F, pump: U } = d, y = s => d.y0 + d.length - s, x = t => d.x0 + t; S(x(H.t), x(H.t + H.depth), y(H.s + H.width), y(H.s), 4, 4 + H.height, e, 5.2); drum(iso, x(F.t), y(F.s), F.dia / 2, 4, 4 + F.height - 4, e, { order: 5.3 }); S(x(U.t), x(U.t + U.length), y(U.s) - 4.5, y(U.s) + 4.5, 4, 4 + U.height - 3, e, 5.4); S(d.x0 + 2, d.x0 + d.width - 2, d.y0 - 2.5, d.y0 - 1, 0, 54, shade(e, 0.3), 5.1); S(d.x0 + 4, d.x0 + d.width - 4, d.y0 - 8.5, d.y0 - 2.5, 24, 50, e, 5.05); } }
  // ---- the house: two wings, the patio between them, columns and the beam over them
  if (o.house) { const c = '#d3d8e0', H = o.houseH || 96, st = { stroke: '#aab2bf' }, a = Math.max(X0, 0), b = Math.min(X1, h.width), yb = Math.max(Y0, -h.depth);
    S(a, b, yb, 0, -tk, 0, '#eef0f3', 4.05, st); if (yb < -t.depth) S(t.x0, t.x1, yb, -t.depth, 0, H, c, 6, st); if (a < t.x0) S(a, t.x0, yb, 0, 0, H, c, 6.1, st); if (b > t.x1) S(t.x1, b, yb, 0, 0, H, c, 6.4, st);
    if (yb < -t.depth) Q([[h.slider.x0, -t.depth + 0.5, 0], [h.slider.x1, -t.depth + 0.5, 0], [h.slider.x1, -t.depth + 0.5, 80], [h.slider.x0, -t.depth + 0.5, 80]], '#f4f8fd', 6.05, { stroke: '#8d97a6' });
    for (const q of h.openings) if (q.x0 >= a && q.x1 <= b) { const z = q.kind === 'window' ? 28 : 0, al = { open: OPEN.solid, safe: SAFE.solid }[o.alarm]; Q([[q.x0, 0.5, z], [q.x1, 0.5, z], [q.x1, 0.5, 80], [q.x0, 0.5, 80]], al ? shade(al, 0.3) : '#f4f8fd', 6.5, { stroke: al ? shade(al, -0.3) : '#8d97a6' }); }
    for (const x of t.columns) S(x, x + t.col, -t.col, 0, 0, H - 10, shade(c, -0.08), 6.2, st); S(t.x0, t.x1, -t.col, 0, H - 10, H, c, 6.3, st); }
  if (o.fence) { const c = o.fence === 'done' ? PAL.existSolid : SAFE.solid, H = G.g.fence.height; for (const [m, n] of G.runs) { const s = Math.max(1, Math.ceil((n - m) / 36 - 0.01)); Q([[m, G.fy, 1], [n, G.fy, 1], [n, G.fy, H], [m, G.fy, H]], c, 6.25, { op: 0.32, stroke: c }); for (let i = 0; i <= s; i++) { const x = m + (n - m) * i / s; Q([[x - 0.8, G.fy, 0], [x + 0.8, G.fy, 0], [x + 0.8, G.fy, H + 2], [x - 0.8, G.fy, H + 2]], c, 6.26, { stroke: c }); } } }
  if (o.cage) { const H = 100, a = dk.west, b = dk.east, n = dk.north, L = (q, r) => o.cage === 'new' ? seg(iso, q, r, SAFE.c, 1.5, [4, 2.8]) : iso.line3(q, r, 'roofl'); const X = [], N = Math.round((b - a) / 96), M = Math.round(n / 96); for (let i = 0; i <= N; i++) X.push([a + (b - a) * i / N, n]); for (let i = 0; i < M; i++) X.push([a, n * i / M], [b, n * i / M]); for (const [x, y] of X) L([x, y, 0], [x, y, H]); L([a, 0, H], [a, n, H]); L([a, n, H], [b, n, H]); L([b, n, H], [b, 0, H]); L([a, 0, 36], [a, n, 36]); L([a, n, 36], [b, n, 36]); L([b, n, 36], [b, 0, 36]); }
  if (o.clamps) for (const [x, y] of [[G.x0, (G.y0 + G.y1) / 2], [(G.x0 + G.x1) / 2, G.y1], [G.x1, (G.y0 + G.y1) / 2], [(G.x0 + G.x1) / 2 + 40, G.y0]]) { const [a, b] = iso.p(x, y, 0); iso.over.push(`<circle cx="${r3(a)}" cy="${r3(b)}" r="${r3(iso.pt(4.6))}" fill="${COPPER.c}" stroke="#fff" stroke-width="${r3(iso.pt(1.2))}"/>`); }
  if (o.bond) { const r = 21, z = -tk, L = (a, b) => seg(iso, a, b, COPPER.c, 2, [5, 3]), q = [[G.x0 - r, G.yl - r], [G.lx1 + r, G.yl - r], [G.lx1 + r, G.y0 - r], [G.x1 + r, G.y0 - r], [G.x1 + r, G.y1 + r], [G.x0 - r, G.y1 + r]]; q.forEach((a, i) => { const b = q[(i + 1) % 6]; L([a[0], a[1], z], [b[0], b[1], z]); }); L([G.x1 + r, 150, z], [d.x0, 150, z]); }
  return iso;
}
const sceneDen = (G, o, w) => Math.ceil(((o.x1 - o.x0) + (o.y1 - o.y0)) * 0.866 / w);

// ================================================================== SITE SHEET
function siteBar(v, x, y) { const t = v.pt(5); [0, 1].forEach(i => raw(v, [[x + i * 120, y], [x + (i + 1) * 120, y], [x + (i + 1) * 120, y + t], [x + i * 120, y + t]], { fill: i % 2 ? '#fff' : INK, c: INK, w: 0.7 }, true)); ["0", "10'", "20'"].forEach((s, i) => v.text(s, x + i * 120, y - v.pt(10), { cls: 'tm', anchor: 'middle' })); }
function viewSite(P, G, den) {
  const v = new View(den, 'site'), { lot: L, h, dk, pad: d, g } = G, W = L.west, E = L.east, N = L.rear, S = L.front, st = g.setback;
  // yard, street, driveway, house
  box(v, W, S, E, N, TINT.lawn);
  box(v, W - 40, S - 84, E + 40, S - 36, '#eceef1'); raw(v, [[W - 40, S - 36], [E + 40, S - 36]], { c: PAL.muted, w: 0.7 }); v.text('EXAMPLE STREET', (W + E) / 2 + 60, S - 67, { cls: 'tb', anchor: 'middle' });
  v.rect(g.drive.x0, S - 36, g.drive.x1, -h.depth, 'ex', { fill: '#f1f2f4' }); v.text('(E) DRIVEWAY', (g.drive.x0 + g.drive.x1) / 2, (S - h.depth) / 2, { cls: 'ts', anchor: 'middle' });
  v.rect(0, -h.depth, h.width, 0, 'ex', { fill: '#dfe3e9' }); v.rect(h.patio.x0, -h.patio.depth, h.patio.x1, 0, 'ex', { fill: TINT.patio });
  v.text('(E) HOUSE', h.width / 2, -h.depth * 0.6, { cls: 'th', anchor: 'middle' }); v.text('(E) COVERED PATIO', h.width / 2, -h.patio.depth / 2 - 8, { cls: 'ts', anchor: 'middle' });
  // the new work
  box(v, dk.west, 0, dk.east, dk.north, TINT.deck); drawPool(v, P, G, { slope: false }); v.rect(d.x0, d.y0, d.x0 + d.width, d.y0 + d.length, 'new', { fill: '#fff' }); hatch(v, d.x0, d.y0, d.x0 + d.width, d.y0 + d.length, '#a9c1ee', 5);
  cageLine(v, G); fenceLine(v, G, { fenceW: 2, fenceR: 1.5 }); for (const x of h.patio.columns) box(v, x, -h.patio.col, x + h.patio.col, 0, GREY);
  v.text('(N) POOL', (G.x0 + G.x1) / 2, (G.y0 + G.y1) / 2 - 4, { cls: 'tN', size: 13, anchor: 'middle' });
  // lot lines, setback lines
  raw(v, [[W, S], [E, S], [E, N], [W, N]], { w: 1.8, dash: [16, 3, 3, 3, 3, 3] }, true); raw(v, [[W + st, S], [W + st, N - st], [E - st, N - st], [E - st, S]], { c: PAL.muted, w: 0.7, dash: [5, 4] });
  // dimensions
  v.dimH(W, E, N + 28, N); v.dimV(S, N, W - 40, W); v.dimH(W, 0, -h.depth * 0.42, -h.depth * 0.42); v.dimH(h.width, E, -h.depth * 0.42, -h.depth * 0.42); v.dimV(S, -h.depth, h.width * 0.82, h.width * 0.82);
  const xm = (G.lx1 + G.x1) / 2 - 20; v.dimV(dk.north, N, xm, xm); v.dimH(W, dk.west, dk.north - 26, dk.north - 26); v.dimH(dk.east, E, dk.north - 26, dk.north - 26); v.dimV(0, G.yc, G.x0 - 32, G.x0 - 32);
  // swales and the way in
  for (const x of [W + 34, E - 34]) { flow(v, [[x, 250], [x, -60]]); flow(v, [[x, -210], [x, -520]]); }
  // notes
  const R = E + 40, Lx = W - 70;
  v.note('(N) POOL ENCLOSURE BY OTHERS,\nSEPARATE PERMIT. SHOWN TO\nFIX ITS LINE', dk.east, 226, R, 238, { side: 'r' });
  v.note('(N) EQUIPMENT PAD,\n' + FMT(d.width) + ' × ' + FMT(d.length), d.x0 + d.width, d.y0 + d.length * 0.4, R, 150, { side: 'r', kind: 'N' });
  v.note('KEEP THE SIDE YARD\nSWALES OPEN, BOTH SIDES', E - 34, -10, R, -30, { side: 'r' });
  v.note('CONSTRUCTION ACCESS.\nCLEAR WIDTH ' + FMT(E - h.width), E - 80, -330, R, -250, { side: 'r' });
  const ls = answer(P, 'setback'); v.note(ls ? 'SETBACK LINE, ' + FMT(st) + ':\n' + wrap(UP(ls), 24) : 'SETBACK LINE\nDRAWN AT ' + FMT(st) + '.\nCONFIRM WITH THE\nZONING OFFICE', W + st, N - 120, Lx, N - 50, { side: 'l', kind: ls ? '' : 'R' });
  v.note(FMT(G.yc) + ' CLEAR FROM THE\nHOUSE TO THE COPING', G.x0 - 32, G.yc * 0.5, Lx, 120, { side: 'l', kind: 'N' });
  v.note('(N) CHILD FENCE,\nCOLUMN TO COLUMN', G.runs[0][0] + 20, G.fy, Lx, -10, { side: 'l', kind: 'N' });
  const dr = answer(P, 'drainage'); v.note(dr ? 'DECK WATER:\n' + wrap(UP(dr), 24) : 'WHERE DECK WATER GOES:\nPOINT OF DISCHARGE', W + 34, -400, Lx, -330, { side: 'l', kind: dr ? 'N' : 'R' });
  northUp(v, E + 150, S + 170); siteBar(v, E + 60, S + 50);
  return v.svg();
}
// the shell cut across the ledge or the deep end. x runs from the house (0) to the back of the yard
function crossShell(v, P, G, o = {}) {
  const { p, sh, cp } = G, r = p.radius, b0 = G.y0, b1 = G.y1, zf = o.zf == null ? G.zs : o.zf, conc = v.pat('conc'), lg = o.ledge !== false;
  const near = lg ? [[G.yl, 0], [G.yl, G.zw], [G.yl, G.zl + 6], ...fillet(G.yl + 6, G.zl + 6, 6, 180, 270), [b0, G.zl], [b0, zf]] : [[b0, 0], [b0, zf + r], ...fillet(b0 + r, zf + r, r, 180, 270)];
  const inn = [...near, ...fillet(b1 - r, zf + r, r, 270, 360), [b1, 0]];
  const outFar = [[b1 + cp, 0], [b1 + cp, -p.beam / 2], [b1 + sh, -p.beam], [b1 + sh, zf + r], ...fillet(b1 - r, zf + r, r + sh, 0, -90)];
  const outNear = lg ? [...fillet(b0 + r, zf + r, r + sh, 270, 180), [b0 - sh, G.toe], [G.yc, G.toe], [G.yc, 0]] : [...fillet(b0 + r, zf + r, r + sh, 270, 180), [b0 - sh, -p.beam], [b0 - cp, -p.beam / 2], [b0 - cp, 0]];
  const w = lg ? [[G.yl, G.zw], [G.yl, G.zl + 6], ...fillet(G.yl + 6, G.zl + 6, 6, 180, 270), [b0, G.zl], [b0, zf], ...fillet(b1 - r, zf + r, r, 270, 360), [b1, G.zw]] : [[b0, G.zw], [b0, zf + r], ...fillet(b0 + r, zf + r, r, 180, 270), ...fillet(b1 - r, zf + r, r, 270, 360), [b1, G.zw]];
  gravelLine(v, [...fillet(b0 + r, zf + r, r + sh + p.gravel * 0.55, 195, 270), ...fillet(b1 - r, zf + r, r + sh + p.gravel * 0.55, 270, 345)]);
  v.poly([...inn, ...outFar, ...outNear], 'new', true, { fill: conc }); v.poly(w, 'newF', true, { fill: TINT.water }); raw(v, [[lg ? G.yl : b0, G.zw], [b1, G.zw]], { c: BLUE, w: 1 });
  if (lg && o.steps !== false) { v.rect(b0, zf, G.st.ym, G.st.z1, 'new', { fill: TINT.step }); v.rect(G.st.ym, zf, G.st.y1, G.st.z2, 'new', { fill: TINT.step }); }
}
function deckCut(v, G, y0, y1) { v.rect(y0, -G.dk.thick, y1, 0, 'new', { fill: v.pat('conc') }); }
function levelMark(v, s, x, y, side = 'r') { const a = v.pt(5); raw(v, [[x, y], [x - a, y + a * 1.5], [x + a, y + a * 1.5]], { fill: BLUE }, true); v.text(s, x + (side === 'r' ? 1 : -1) * v.pt(9), y + v.pt(3.5), { cls: 'ts', anchor: side === 'r' ? 'start' : 'end' }); }
function viewSiteSection(P, G, den) {
  const v = new View(den, 'ssec'), { dk, lot, h, p } = G, top = 50, gl = -G.dk.thick;
  // ground, house wall and footing
  soilBand(v, dk.north + 6, lot.rear + 34, gl); v.rect(-h.wall, -12, 0, top, 'exw', { fill: v.pat('wall') }); breakLine(v, -h.wall - 8, top, 8, top); v.rect(-70, -4, -h.wall, 0, 'ex', { fill: v.pat('conc') }); breakLine(v, -70, -10, -70, 6);
  const ft = answer(P, 'footing'); raw(v, [[-16, -12], [8, -12], [8, -24], [-16, -24]], { c: ft ? GREY : RED, w: 1.2, dash: [4, 2.5] }, true);
  deckCut(v, G, 0.6, G.yc - 0.6); crossShell(v, P, G); deckCut(v, G, G.y1 + G.cp + 0.6, dk.north);
  // enclosure by others, lot line
  raw(v, [[dk.north - 2, 0], [dk.north - 2, top], [dk.north + 2, top], [dk.north + 2, 0]], { c: INK, w: 0.9, dash: [6, 3] }); breakLine(v, dk.north - 9, top, dk.north + 9, top);
  raw(v, [[lot.rear, top - 6], [lot.rear, -34]], { w: 1.6, dash: [14, 3, 3, 3] }); v.text('REAR LOT LINE', lot.rear + v.pt(11), 28, { cls: 'ts', anchor: 'middle', rot: 90 });
  // the slope from the footing
  const z1 = G.dig(G.zs), run = (-24 - z1) * 1.5; raw(v, [[8, -24], [8 + run, z1]], { c: GREY, w: 1, dash: [6, 3] }); v.text('1½ : 1', 8 + run * 0.42, -24 + (z1 + 24) * 0.42 - v.pt(13), { cls: 'ts', anchor: 'end' });
  levelMark(v, 'WATER', G.y1 - 34, G.zw, 'l');
  const y = top + 20; v.dimH(0, G.yc, y, top - 20); v.dimH(G.yc, G.y1 + G.cp, y, 6); v.dimH(G.y1 + G.cp, dk.north, y, 6); v.dimH(dk.north, lot.rear, y, top + 6);
  v.note(ft ? '(E) HOUSE FOOTING:\n' + wrap(UP(ft), 44) : '(E) HOUSE FOOTING. DEPTH AND WIDTH\nNOT KNOWN. HAND DIG TO FIND IT', -8, -22, 4, z1 - 9, { side: 'r', kind: ft ? '' : 'R' });
  v.note('(N) ' + dk.thick + '" CONCRETE DECK.\nSLOPE AWAY FROM THE HOUSE', 30, 0, 44, 32, { side: 'r', kind: 'N' });
  v.note('(N) POOL SHELL, SEE ' + G.no.shell, G.y1 - 60, G.zs - 5, G.y1 + 34, z1 - 9, { side: 'r', kind: 'N' });
  v.note('ENCLOSURE BY OTHERS,\nSEPARATE PERMIT', dk.north + 2, 30, dk.north + 22, 34, { side: 'r' });
  return v.svg();
}
function viewSetOut(P, G, den) {
  const v = new View(den, 'setout'), { h } = G, c = G.cp, X0 = G.x0 - c, X1 = G.x1 + c, Y1 = G.y1 + c, y0 = G.y0 - c;
  v.rect(0, -26, h.patio.x0, 0, 'exw', { fill: v.pat('wall') }); v.rect(h.patio.x1, -26, X1 + 40, 0, 'exw', { fill: v.pat('wall') }); raw(v, [[h.patio.x0, 0], [h.patio.x1, 0]], { c: GREY, w: 0.9 }); v.text('(E) REAR WALL OF THE HOUSE', h.width * 0.52, -20, { cls: 'ts', anchor: 'middle' });
  v.poly(G.out, 'new', true, { fill: '#f3f7fe' }); raw(v, G.inn, { c: BLUE, w: 0.8, dash: [4, 2.5] }, true);
  raw(v, [[X0, Y1], [X1, y0]], { c: BLUE, w: 0.7, dash: [8, 3, 2, 3] }); raw(v, [[X0, y0], [X1, Y1]], { c: BLUE, w: 0.7, dash: [8, 3, 2, 3] });
  for (const [x, y] of [[X0, Y1], [X1, Y1], [X1, y0], [X0, y0]]) v.circle(x, y, v.pt(3), 'newS');
  v.dimH(0, X0, 30, 0); v.dimV(0, G.yc, X0 - 26, X0 - 4); v.dimV(0, y0, X1 + 26, X1 + 4); v.dimV(y0, Y1, X1 + 26, X1 + 4); v.dimH(X0, X1, Y1 + 26, Y1);
  v.text('BOTH DIAGONALS ' + FMT(Math.hypot(X1 - X0, Y1 - y0)), (X0 + X1) / 2, (y0 + Y1) / 2 - v.pt(16), { cls: 'tN', anchor: 'middle' });
  v.text('DASHED: EDGE OF WATER', (G.lx1 + X1) / 2 + 10, y0 - v.pt(20), { cls: 'ts', anchor: 'middle' });
  return v.svg();
}
function detailDeckJoint(P, G, den) {
  const v = new View(den, 'dj'), { cp, p, dk } = G, t = dk.thick, conc = v.pat('conc');
  soilBand(v, cp + 0.5, 40, -t - 0.2); v.poly([[0, -1.6], [cp, -1.6], [cp, -p.beam / 2], [G.sh, -p.beam], [G.sh, -22], [0, -22]], 'new', true, { fill: conc }); breakLine(v, -3, -22, G.sh + 3, -22);
  v.rect(-1, -1.6, cp, 0, 'new', { fill: TINT.cope }); v.rect(cp + 0.5, -t, 34, 0, 'new', { fill: conc }); breakLine(v, 34, -t - 2.4, 34, 2.4); box(v, cp, -t, cp + 0.5, 0, INK);
  raw(v, [[-14, G.zw], [0, G.zw]], { c: BLUE, w: 1 }); levelMark(v, 'WATER', -7, G.zw, 'l'); raw(v, [[0, -1.6], [0, -22]], { c: BLUE, w: 2.4 });
  v.dimH(0, cp, 6.4, 0.8); v.dimV(-t, 0, 38, 34.5); v.dimV(G.zw, 0, -5, -1.4);
  v.note('SLIP-RESISTANT COPING', 6, 0, 16, 11.9, { side: 'r', kind: 'N' }); v.note('½" JOINT, POOL-GRADE SEALANT.\nTHE DECK NEVER BEARS ON THE SHELL', cp + 0.25, 0, 17, 6, { side: 'r', kind: 'N' });
  v.note('COMPACTED FILL. BACKFILL IN THIN\nLIFTS AFTER THE PIPES ARE TESTED', 24, -t - 2, 17, -12, { side: 'r' }); v.note('FINISH OVER TWO COATS\nOF WATERPROOFING', 0.1, -15, 17, -18, { side: 'r', kind: 'N' });
  return v.svg();
}
const tablePermits = (P, G) => tableSvg('permits', [['Work', 2.6], ['What it includes', 4.6], ['Permit', 2.6]], P.permits || []);
const tableAreas = (P, G) => { const A = G.A, f = n => num(n) + ' sq ft', hard = A.house + A.drive + A.cage; return tableSvg('areas', [['Area', 5.4], ['', 2.2], ['Share of lot', 1.8]], [
  ['Lot', f(A.lot), ''], ['House, with the covered patio, existing', f(A.house), Math.round(A.house / A.lot * 100) + '%'], ['Driveway, existing', f(A.drive), Math.round(A.drive / A.lot * 100) + '%'],
  ['Pool with its coping, new', f(A.pool), Math.round(A.pool / A.lot * 100) + '%'], ['Deck, new', f(A.deck), Math.round(A.deck / A.lot * 100) + '%'], ['Equipment pad, new', f(A.pad), ''],
  ['Hard surface in all', f(hard), Math.round(hard / A.lot * 100) + '%'], ['Most the local code allows', owed(P, 'setback', 'Local limit'), '']]); };
const SITE = {
  picture: (P, G, o) => { const w = { x0: -60, x1: G.dk.east + 110, y0: -190, y1: G.dk.north + 80 }; return poolScene(P, G, Object.assign({ den: sceneDen(G, w, o.id === 'cov' ? 7.1 : 8.1), house: true, deck: 'new', coping: 'new', water: true, pad: 'new', cage: 'done' }, w, { id: o.id })); },
  labels(P, G, iso) { const L = (s, at, dx, dy, o) => { const q = iso.p(...at); iso.label(s, at, q[0] + dx, q[1] + dy, o); }, { dk, pad: d } = G;
    L('(E) HOUSE, REAR WALL', [G.h.width * 0.92, -40, 96], -30, -70, { side: 'l' }); L('(E) COVERED PATIO', [G.h.patio.x0 + 60, -60, 90], 70, -70, { side: 'r' });
    L(`(N) POOL, ${FMT(G.yc)} CLEAR\nOF THE HOUSE`, [G.x0 - G.cp, G.y0 + 40, 0], 150, -70, { side: 'r', kind: 'N' }); L('(N) CONCRETE DECK', [G.xs + 60, dk.north - 14, 0], 60, 70, { side: 'r', kind: 'N' });
    L('(N) EQUIPMENT PAD', [d.x0 + d.width, d.y0 + 80, 4], -60, 96, { side: 'l', kind: 'N' }); L('ENCLOSURE BY OTHERS', [dk.east, dk.north, 60], -10, 150, { side: 'l' }); },
  stepPicture: (P, G, s, k) => { const w = { x0: 60, x1: G.dk.east + 40, y0: -60, y1: G.dk.north + 50 }, m = { mark: { pit: 'none', house: true }, dig: { pit: 'dig', house: true, fence: 0 }, build: { pit: 'done', shellAs: 'new', house: true }, deck: { pit: 'done', water: true, house: true, deck: 'new', coping: 'done', pad: 'new' } }[s.pic] || {};
    const iso = poolScene(P, G, Object.assign({ den: sceneDen(G, w, 3.0), id: 'ss' + k, houseH: 60 }, w, m)); if (s.pic === 'mark') { const c = G.out.map(q => [q[0], q[1], 0]); c.forEach((a, i) => iso.line3(a, c[(i + 1) % c.length], 'new')); } return iso.svg(); },
  field: { pictureNote: 'Seen from the back corner of the yard', planHeight: 11.2, pictureHeight: 7.6, pictureDen: 100, coverDen: 100,
    plan: { title: 'Site plan', den: 120, draw: viewSite, note: 'Lot and house are invented' }, section: { title: 'House to rear lot line, cut through the ledge', den: 48, draw: viewSiteSection },
    side: { title: 'Setting out from the house', den: 64, draw: viewSetOut },
    details: [{ title: 'Deck, joint and coping', den: 8, draw: detailDeckJoint }, { title: 'What each permit covers', den: 1, draw: tablePermits }, { title: 'Areas', den: 1, draw: tableAreas }] } };

// ================================================================== SHELL SHEET
const dotBar = (v, x, z, r = 2.1) => v.circle(x, z, v.pt(r), 'steel');
const rebar = (v, pts, w = 2.1) => raw(v, pts, { c: PAL.steel, w, cap: 'round' });
function depthTag(v, x, y, depth, what) { v.text(depth, x, y, { cls: 'th', size: 16, anchor: 'middle' }); v.text(what || 'WATER', x, y - v.pt(11.5), { cls: 'ts', anchor: 'middle' }); }
function mainDrain(v, G, x, y, c = BLUE) { raw(v, [[x - 11, y - 4], [x + 11, y - 4], [x + 11, y + 4], [x - 11, y + 4]], { fill: '#fff', c, w: 1.3 }, true); hatch(v, x - 11, y - 4, x + 11, y + 4, c, 3.4); }
function viewShellPlan(P, G, den) {
  const v = new View(den, 'plan'), { p, cp } = G, W = G.dk.west + 8, E = G.x1 + cp + 34, N = G.y1 + cp + 18, ym = (G.y0 + G.y1) / 2, bx = (G.st.x0 + G.st.x1) / 2;
  basePlan(v, P, G, { south: 16, west: W, east: E, north: N, crop: true, cage: false, pad: false, fence: false });
  v.text('(E) HOUSE, REAR WALL', G.h.patio.x1 + 34, -14 - v.pt(8), { cls: 'ts', anchor: 'middle' }); v.text('(E) COVERED PATIO', (G.h.patio.x0 + G.h.patio.x1) / 2, -14 - v.pt(8), { cls: 'ts', anchor: 'middle' });
  // water depths and names
  v.text('POOL ' + FMT(p.length) + ' × ' + FMT(p.width), (G.xs + G.xd) / 2, ym + 34, { cls: 'tN', size: 14, anchor: 'middle' });
  depthTag(v, G.x0 + 26, ym + 10, FMT(p.shallow)); depthTag(v, (G.xd + G.seat) / 2 + 4, ym + 34, FMT(p.deep)); depthTag(v, G.lx1 - 22, (G.yl + G.y0) / 2 - 2, FMT(p.ledge.water));
  v.text('TANNING LEDGE\n' + FMT(p.ledge.length) + ' × ' + FMT(p.ledge.width), G.x0 + 40, (G.yl + G.y0) / 2 + 4, { cls: 'tN', anchor: 'middle' }); v.text('STEP', bx, (G.y0 + G.st.ym) / 2 - v.pt(3), { cls: 'ts', anchor: 'middle' }); v.text('STEP', bx, (G.st.ym + G.st.y1) / 2 - v.pt(3), { cls: 'ts', anchor: 'middle' });
  v.text('SEAT, ' + FMT(p.seat) + ' WIDE', (G.seat + G.x1) / 2 + v.pt(3.4), ym + 14, { cls: 'ts', anchor: 'middle', rot: 90 });
  const dx = G.xd + 28, dy = ym - 18, md = answer(P, 'drain'); mainDrain(v, G, dx, dy);
  // section marks
  const cut = (a, b) => v.line(a[0], a[1], b[0], b[1], 'cutl'); cut([W, ym], [G.x0 - cp - 2, ym]); cut([G.x1 + cp + 2, ym], [E, ym]); v.bubble(E + v.pt(13), ym, REF.section, REF.sheet); cut([bx, 38], [bx, G.yc - 2]); cut([bx, G.y1 + cp + 2], [bx, N]); v.bubble(bx, 38 - v.pt(13), REF.side, REF.sheet);
  // dimensions
  const y = N + 12, y2 = y + v.pt(21); v.dimH(G.x0, G.xs, y, G.y1 + cp, { text: 'SHALLOW END, ' + FMT(p.shallowLen) + ' LONG' }); v.dimH(G.xs, G.xd, y, G.y1 + cp, { text: 'SLOPE, ' + FMT(p.slopeLen) + ' LONG' }); v.dimH(G.xd, G.x1, y, G.y1 + cp, { text: 'DEEP END, ' + FMT(G.x1 - G.xd) + ' LONG' });
  v.dimH(G.x0 - cp, G.x0, y2, y); v.dimH(G.x0, G.x1, y2, y); v.dimH(G.x1, G.x1 + cp, y2, y);
  const x = W - 12; v.dimV(0, G.yc, x, W + 6); v.dimV(G.yc, G.yl, x, G.x0 - cp); v.dimV(G.yl, G.y0, x, G.x0 - cp); v.dimV(G.y0, G.y1, x, G.x0 - cp); v.dimV(G.y1, G.y1 + cp, x, G.x0 - cp);
  // notes in the deck between the pool and the house
  const nx = G.lx1 + cp + 40;
  v.note('(N) ' + cp + '" COPING ON THE BOND BEAM.\nSEE ' + REF.d1 + '/' + REF.sheet, G.xs + 34, G.y0 - 6, nx - 8, 84, { side: 'r', kind: 'N' });
  v.note('(N) STEPS: ' + FMT(p.step.tread) + ' TREADS, ' + FMT(p.step.riser) + ' RISERS, ' + FMT(p.step.width) + ' WIDE.\nCONTRASTING TILE ON EVERY EDGE. SEE ' + REF.d3 + '/' + REF.sheet, G.st.x1, G.y0 + 8, nx - 8, 56, { side: 'r', kind: 'N' });
  v.note(FMT(G.yc) + ' CLEAR, HOUSE TO COPING.\nTHE DIG STAYS OFF THE HOUSE FOOTING', G.lx1 + 2, 28, nx - 8, 28, { side: 'r', kind: 'N' });
  v.note(md ? '(N) MAIN DRAIN:\n' + wrap(UP(md), 20) : 'MAIN DRAIN:\nMODEL AND LISTING', dx - 8, dy - 4, dx - 24, ym - 42, { side: 'l', kind: md ? 'N' : 'R' });
  return v.svg();
}
function viewAlong(P, G, den) {
  const v = new View(den, 'along'), { p, sh, cp } = G, r = p.radius, a = G.x0, b = G.x1, zs = G.zs, zd = G.zd, gl = -G.dk.thick, conc = v.pat('conc'), W = G.dk.west + 4, E = b + cp + 44;
  soilBand(v, W, a - cp - 1, gl - 0.2); soilBand(v, b + cp + 1, E, gl - 0.2);
  const g = p.gravel * 0.55; gravelLine(v, [...fillet(a + r, zs + r, r + sh + g, 195, 270), [G.xs, zs - sh - g], [G.xd, zd - sh - g], ...fillet(b - r, zd + r, r + sh + g, 270, 345)]);
  const floor = [...fillet(a + r, zs + r, r, 180, 270), [G.xs, zs], [G.xd, zd], ...fillet(b - r, zd + r, r, 270, 360)];
  v.poly([[a, 0], ...floor, [b, 0], [b + cp, 0], [b + cp, -p.beam / 2], [b + sh, -p.beam], ...fillet(b - r, zd + r, r + sh, 0, -90), [G.xd, zd - sh], [G.xs, zs - sh], ...fillet(a + r, zs + r, r + sh, 270, 180), [a - sh, -p.beam], [a - cp, -p.beam / 2], [a - cp, 0]], 'new', true, { fill: conc });
  v.poly([[a, G.zw], ...floor, [b, G.zw]], 'newF', true, { fill: TINT.water }); raw(v, [[a, G.zw], [b, G.zw]], { c: BLUE, w: 1 });
  v.poly([[G.seat, G.zseat], [b, G.zseat], ...fillet(b - r, zd + r, r, 360, 270), [G.seat, zd]], 'new', true, { fill: TINT.step });
  deckCut2(v, G, W, a - cp - 0.6); deckCut2(v, G, b + cp + 0.6, E);
  // groundwater standpipe
  const sx = b + cp + 12; raw(v, [[sx - 2.2, -1], [sx - 2.2, G.dig(zd)], [sx + 2.2, G.dig(zd)], [sx + 2.2, -1]], { c: BLUE, w: 1.1, fill: '#fff' }, true); v.rect(sx - 3.4, -1.4, sx + 3.4, 0.4, 'newS'); raw(v, [[sx - 2, G.dig(zd) + 2], [b - 8, G.dig(zd) + 1]], { c: BLUE, w: 1.2, dash: [3, 2] });
  const gw = answer(P, 'soil'), zg = zs + 9; raw(v, [[a - 46, zg], [a - sh - 2, zg]], { c: gw ? BLUE : RED, w: 1, dash: [7, 3] });
  // dimensions
  const x1 = a + 40, x2 = G.xd + 20; v.dimV(G.zw, zs, x1, x1); v.dimV(0, zs, x1 + v.pt(24), x1 + v.pt(24)); v.dimV(G.zw, zd, x2, x2); v.dimV(0, zd, x2 + v.pt(24), x2 + v.pt(24));
  const y = G.dig(zd) - 10; v.dimH(a - sh, a, y, zs - sh); v.dimH(a, G.xs, y, zs - sh); v.dimH(G.xs, G.xd, y, zs - sh - 2); v.dimH(G.xd, b, y, zd - sh); v.dimH(b, b + sh, y, zd - sh);
  v.text('SLOPE ' + Math.round((G.xd - G.xs) / (zs - zd)) + ' TO 1', (G.xs + G.xd) / 2, (zs + zd) / 2 + v.pt(7), { cls: 'ts', anchor: 'middle' }); levelMark(v, 'WATER, ' + FMT(p.water) + ' BELOW THE DECK', (G.xs + G.xd) / 2 - 30, G.zw);
  // notes
  const ty = 17; v.note('(N) SHELL: ' + FMT(sh) + ' SHOTCRETE, ONE CURTAIN\nOF STEEL. SEE ' + REF.d2 + '/' + REF.sheet, a + 58, zs - 4, G.xs - 22, -31, { side: 'r', kind: 'N' });
  v.text('(N) SEAT', (G.seat + b) / 2 + v.pt(3.6), (G.zseat + zd) / 2 + 5, { cls: 'tN', anchor: 'middle', rot: 90 }); v.note('(N) ' + FMT(p.gravel) + ' GRAVEL ON COMPACTED SOIL', G.xs + 40, G.zf(G.xs + 40) - sh - g, G.xs + 30, y - 11, { side: 'l', kind: 'N' });
  v.note('(N) 4" STANDPIPE IN THE GRAVEL,\nCAPPED FLUSH. READ THE WATER\nLEVEL BEFORE EMPTYING THE POOL', sx, 0.4, b + 2, ty + 5, { side: 'l', kind: 'N' });
  v.note(gw ? 'SOIL AND WATER: ' + wrap(UP(gw), 30) : 'GROUNDWATER LEVEL:\nMEASURE IT ON SITE', a - 40, zg, a - 30, y - 4, { side: 'r', kind: gw ? 'N' : 'R' });
  return v.svg();
}
function deckCut2(v, G, x0, x1) { v.rect(x0, -G.dk.thick, x1, 0, 'new', { fill: v.pat('conc') }); breakLine(v, x0 < G.x0 ? x0 : x1, -G.dk.thick - 2, x0 < G.x0 ? x0 : x1, 2); }
function viewAcross(P, G, den) {
  const v = new View(den, 'across'), { p, sh, cp } = G, gl = -G.dk.thick, y0 = G.yc - 26, y1 = G.y1 + cp + 22;
  soilBand(v, y0, G.yc - 1, gl - 0.2); soilBand(v, G.y1 + cp + 1, y1, gl - 0.2); crossShell(v, P, G); v.rect(y0, gl, G.yc - 0.6, 0, 'new', { fill: v.pat('conc') }); breakLine(v, y0, gl - 2, y0, 2); v.rect(G.y1 + cp + 0.6, gl, y1, 0, 'new', { fill: v.pat('conc') }); breakLine(v, y1, gl - 2, y1, 2);
  const xm = G.y1 - 26; v.dimV(G.zw, G.zs, xm, xm); v.dimV(0, G.zs, xm + v.pt(24), xm + v.pt(24)); v.dimV(G.zw, G.zl, G.yl + 26, G.yl + 26); v.dimV(0, G.toe, y0 + 8, G.yc);
  const y = G.dig(G.zs) - 10; v.dimH(G.yc, G.yl, y, G.toe); v.dimH(G.yl, G.y0, y, G.toe - 4); v.dimH(G.y0, G.y1, y, G.zs - sh); bareH(v, G.y1, G.y1 + sh, y, G.zs - sh); v.text(FMT(sh), G.y1 + sh + v.pt(5), y - v.pt(3.4), { cls: 'td' });
  levelMark(v, 'WATER', G.y0 + 46, G.zw); v.text('TO THE HOUSE', y0 - 4, 9, { cls: 'ts', anchor: 'start' }); v.arrow(y0 - 6, 16, y0 + 20, 16); raw(v, [[y0 - 6, 16], [y0 + 22, 16]], { w: 0.8 });
  v.note('(N) TANNING LEDGE, ' + FMT(p.ledge.water) + ' OF WATER', G.yl + 38, G.zl, G.yl + 32, 42, { side: 'r', kind: 'N' }); v.note('(N) STEPS. SEE ' + REF.d3 + '/' + REF.sheet, G.st.ym - 3, G.st.z1, G.y0 + 26, 26, { side: 'r', kind: 'N' });
  v.note('(N) LEDGE WALL\nSTOPS UNDER\nTHE LEDGE', G.yc + 7, G.toe, G.yc - 10, G.toe - 9, { side: 'l', kind: 'N' });
  return v.svg();
}
function detailBeam(P, G, den) {
  const v = new View(den, 'beam'), { p, sh, cp } = G, s = G.g.steel, zb = -28, xb = sh - s.cover;
  soilBand(v, cp + 0.4, 26, -4); for (const z of [-15, -24]) soilBand(v, sh + 1, 22, z);
  v.poly([[0, 0], [cp, 0], [cp, -p.beam / 2], [sh, -p.beam], [sh, zb], [0, zb]], 'new', true, { fill: v.pat('conc') }); breakLine(v, -2, zb, sh + 2, zb); raw(v, [[0, 0], [0, zb]], { c: BLUE, w: 2.4 });
  rebar(v, [[cp - 2.4, -3.6], [xb, -3.6], [xb, zb + 1.4]]); for (const [x, z] of [[9, -2.5], [6.5, -2.5], [xb - 0.95, -2.5], [xb - 0.95, -6.2]]) dotBar(v, x, z); for (const z of [-12.2, -18.2, -24.2]) dotBar(v, xb - 0.95, z);
  raw(v, [[-9, G.zw], [0, G.zw]], { c: BLUE, w: 1 }); levelMark(v, 'WATER', -5, G.zw, 'l');
  v.dimH(0, cp, 4, 0); v.dimH(0, sh, zb - 3.6, zb); v.dimV(-p.beam / 2, 0, cp + 4, cp); v.dimV(-p.beam, -p.beam / 2, cp + 4, cp); bareH(v, xb, sh, -21.6, -21.6); v.text(s.cover + '" CLR', sh + v.pt(4), -21.6 - v.pt(3.4), { cls: 'td' });
  v.note('(N) BOND BEAM BARS:\n' + UP(s.beam), 9, -2.5, 20, 6.6, { side: 'r', kind: 'N' }); v.note('(N) HOOK, ' + UP(s.hook), cp - 3, -3.6, 21, -1.6, { side: 'r', kind: 'N' }); v.note('(N) VERTICAL BARS\n' + UP(s.vertical), xb, -10, 21, -9.4, { side: 'r', kind: 'N' }); v.note('(N) HORIZONTAL BARS\n' + UP(s.horizontal), xb - 0.95, -18.2, 21, -18.2, { side: 'r', kind: 'N' });
  v.note('TILE OR FINISH', 0, -13, -4, -15.5, { side: 'l', kind: 'N' });
  return v.svg();
}
function detailWall(P, G, den) {
  const v = new View(den, 'wall'), { p, sh } = G, s = G.g.steel, r = p.radius, zd = G.zd, top = zd + 34, xb = sh - s.cover, L = -34;
  for (const z of [top - 8, top - 18, zd + 6]) soilBand(v, sh + 1.4, 22, z); gravelLine(v, [[L, zd - sh - 1.6], [-r, zd - sh - 1.6], ...fillet(-r, zd + r, r + sh + 1.6, 270, 330)]); soilBand(v, L, -r + 4, zd - sh - 3.4);
  v.poly([[0, top], [0, zd + r], ...fillet(-r, zd + r, r, 0, -90), [L, zd], [L, zd - sh], ...fillet(-r, zd + r, r + sh, -90, 0), [sh, top]], 'new', true, { fill: v.pat('conc') }); breakLine(v, -3, top, sh + 3, top); breakLine(v, L, zd - sh - 3, L, zd + 3);
  rebar(v, [[xb, top - 1], [xb, zd + r], ...fillet(-r, zd + r, r + xb, 0, -90), [L + 1, zd - xb]]); for (const z of [top - 6, top - 12, top - 18]) dotBar(v, xb - 0.95, z); for (const q of fillet(-r, zd + r, r + xb - 0.95, -18, -70, 2)) dotBar(v, q[0], q[1]); for (const x of [-r - 5, -r - 11, -r - 17]) dotBar(v, x, zd - xb + 0.95);
  raw(v, [[0, top], [0, zd + r], ...fillet(-r, zd + r, r, 0, -90), [L, zd]], { c: BLUE, w: 2.4 });
  v.dimH(0, sh, top + 5, top + 2); bareV(v, zd - sh, zd, L + 8, L + 8); v.text(FMT(sh), L + 8 + v.pt(5), zd - 2.7, { cls: 'td' }); bareH(v, xb, sh, zd + 24.5, zd + 24.5); v.text(s.cover + '" CLR', sh + v.pt(4), zd + 24.5 - v.pt(3.4), { cls: 'td' }); v.text('RADIUS ' + FMT(r), -r - 3, zd + r + 1, { cls: 'ts', anchor: 'end' }); raw(v, [[-r - 2, zd + r + 2], [-r * 0.32, zd + r * 0.32]], { w: 0.6 });
  v.note('(N) VERTICAL ' + UP(s.vertical) + '. RUNS THE SHORT WAY\nACROSS THE FLOOR AS ONE BAR', xb, top - 9, sh + 14, top - 2, { side: 'r', kind: 'N' }); v.note('(N) HORIZONTAL ' + UP(s.horizontal) + '. TURNS EVERY\nCORNER AND LAPS PAST IT', xb - 0.95, top - 18, sh + 14, top - 13, { side: 'r', kind: 'N' });
  const so = answer(P, 'soil'); v.note(so ? 'SOIL: ' + wrap(UP(so), 30) : 'SOIL BEARING ASSUMED:\n' + s.bearing + '. CONFIRM IT', -r + 14, zd - 9, sh + 14, zd + 4, { side: 'r', kind: so ? '' : 'R' }); v.note('(N) ' + FMT(p.gravel) + ' GRAVEL', -r - 6, zd - sh - 1.6, sh + 4, zd - sh - 8, { side: 'r', kind: 'N' });
  return v.svg();
}
function detailLedge(P, G, den) {
  const v = new View(den, 'ledge'), { p, sh } = G, s = G.g.steel, y0 = G.yc, zb = G.zs, conc = v.pat('conc'), r = p.radius, b = G.y0, E = b + 47, xb = s.cover;
  soilBand(v, y0 - 13, y0 - 0.6, -4); gravelLine(v, [...fillet(b + r, zb + r, r + sh + 1.6, 195, 270), [E, zb - sh - 1.6]]); gravelLine(v, [[y0 + 6, G.toe - 1.6], [b - sh - 2, G.toe - 1.6]]);
  v.poly([[y0, 0], [G.yl, 0], [G.yl, G.zl + 6], ...fillet(G.yl + 6, G.zl + 6, 6, 180, 270), [b, G.zl], [b, zb], [E, zb], [E, zb - sh], ...fillet(b + r, zb + r, r + sh, 270, 180), [b - sh, G.toe], [y0, G.toe]], 'new', true, { fill: conc }); breakLine(v, E, zb - sh - 3, E, zb + 3);
  v.poly([[G.yl, G.zw], [G.yl, G.zl + 6], ...fillet(G.yl + 6, G.zl + 6, 6, 180, 270), [b, G.zl], [b, zb], [E, zb], [E, G.zw]], 'newF', true, { fill: TINT.water }); raw(v, [[G.yl, G.zw], [E, G.zw]], { c: BLUE, w: 1 });
  v.rect(b, zb, G.st.ym, G.st.z1, 'new', { fill: TINT.step }); v.rect(G.st.ym, zb, G.st.y1, G.st.z2, 'new', { fill: TINT.step }); for (const [y, z] of [[b, G.zl], [G.st.ym, G.st.z1], [G.st.y1, G.st.z2]]) v.rect(y - 2.4, z - 1.1, y, z, 'newS');
  rebar(v, [[G.yl - 3, -3.6], [y0 + xb, -3.6], [y0 + xb, G.toe + xb], [b - sh + xb, G.toe + xb], [b - sh + xb, zb + r], ...fillet(b + r, zb + r, r + sh - xb, 180, 270), [E - 1, zb - sh + xb]], 1.8);
  v.dimV(G.zw, G.zl, G.yl + 20, G.yl + 20); bareV(v, G.toe, G.zl, G.yl + 32, G.yl + 32); v.text(FMT(sh), G.yl + 32 + v.pt(5), G.zl - 3.2, { cls: 'td' }); v.dimH(b, G.st.ym, G.zw + 10, G.zl + 4); v.dimH(G.st.ym, G.st.y1, G.zw + 10, G.st.z1 + 4); const xr = G.st.y1 + 12; v.dimV(G.st.z1, G.zl, xr, G.st.ym + 2); v.dimV(G.st.z2, G.st.z1, xr, G.st.y1 + 2); v.dimV(zb, G.st.z2, xr, G.st.y1 + 2); v.dimV(G.toe, 0, y0 - 8, y0);
  v.note('(N) 2" × 2" CONTRASTING NON-SLIP TILE\nON EVERY EDGE', b - 1.2, G.zl, b - 14, 21, { side: 'l', kind: 'N' }); v.note('(N) SAME BARS BOTH WAYS\nAS THE WALLS, SEE ' + REF.d2, G.yl + 12, G.toe + xb, y0 + 18, zb + 2, { side: 'l', kind: 'N' });
  return v.svg();
}
const tableBars = (P, G) => { const s = G.g.steel; return tableSvg('bars', [['Where', 4.45], ['Bars', 3.0]], [['Walls and floor, vertical and the short way', s.vertical], ['Walls and floor, horizontal and the long way', s.horizontal], ['Bond beam', s.beam], ['Hook at the bond beam', s.hook], ['End walls, vertical bars into the floor', s.endHook], ['Cover on the soil side', s.cover + '" clear'], ...s.laps.map(l => ['Lap splice, ' + l[0], l[1]])]); };
const SHELL_STEPS = { dig: { pit: 'dig' }, steel: { pit: 'steel' }, shoot: { pit: 'done', shellAs: 'new' }, finish: { pit: 'done', water: true, coping: 'new', deck: 'new' } };
const SHELL = {
  picture: (P, G, o) => { const w = { x0: G.dk.west - 24, x1: G.x1 + G.cp + 62, y0: -14, y1: G.y1 + G.cp + 52 }; return poolScene(P, G, Object.assign({ water: true, coping: 'new', deck: 'new', fence: false }, w, { id: o.id, den: sceneDen(G, w, o.id === 'cov' ? 7.0 : 8.2) })); },
  labels(P, G, iso) { const L = (s, at, dx, dy, o) => { const q = iso.p(...at); iso.label(s, at, q[0] + dx, q[1] + dy, o); }, { p } = G, bx = (G.st.x0 + G.st.x1) / 2;
    L('(N) TANNING LEDGE,\n' + FMT(p.ledge.water) + ' OF WATER', [G.x0 + 40, G.yl + 20, G.zw], -40, -100, { side: 'l', kind: 'N' }); L('(N) STEPS', [bx, G.y0 + 12, G.st.z1], 60, -128, { side: 'r', kind: 'N' }); L('(N) ' + G.cp + '" COPING', [G.x0 - 6, G.y1 - 20, 1.5], 40, -56, { side: 'r', kind: 'N' });
    L('SHALLOW END ' + FMT(p.shallow), [G.x0 + 50, G.y1 - 20, G.zw], 116, 66, { side: 'r' }); L('DEEP END ' + FMT(p.deep), [G.xd + 22, G.y1 - 24, G.zw], 60, 120, { side: 'r' }); L('(N) SEAT', [G.seat + 6, G.y0 + 20, G.zseat], -96, 100, { side: 'l', kind: 'N' }); },
  stepPicture: (P, G, s, k) => { const w = { x0: G.x0 - 52, x1: G.x1 + 52, y0: G.yc - 32, y1: G.y1 + 46 }; return poolScene(P, G, Object.assign({ den: sceneDen(G, w, 3.05), id: 'st' + k }, w, SHELL_STEPS[s.pic] || SHELL_STEPS.finish)).svg(); },
  field: { pictureNote: 'Deck cut back. The house is behind the pool', planHeight: 10.75, pictureHeight: 8.3,
    plan: { title: 'Pool plan', den: 32, draw: viewShellPlan }, section: { title: 'Section along the pool, looking north', den: 32, draw: viewAlong }, side: { title: 'Section across the ledge, looking west', den: 32, draw: viewAcross },
    details: [{ title: 'Bond beam', den: 8, draw: detailBeam }, { title: 'Wall and floor', den: 12, draw: detailWall }, { title: 'Ledge and steps', den: 16, draw: detailLedge }, { title: 'Reinforcing', den: 1, draw: tableBars }] } };

// ================================================================== BARRIER SHEET
function badge(v, x, y, n, c = INK) { raw(v, fillet(x, y, v.pt(9), 0, 360, 24), { fill: c, c: '#fff', w: 1 }, true); v.text(n, x, y - v.pt(3.9), { cls: 'eorX', size: 11, anchor: 'middle' }); }
const guard = (P, q) => q.behind || answer(P, 'openings') ? SAFE : OPEN;   // an opening is green behind the fence, or once the engineer has said how it is protected
function viewBarrier(P, G, den) {
  const v = new View(den, 'bar'), { h, dk } = G, t = h.patio, S = 150; basePlan(v, P, G, { south: S, cage: false, fence: false, slope: false });
  const thick = pts => raw(v, pts, { c: SAFE.c, w: 4 }), ops = h.openings.slice().sort((a, b) => a.x0 - b.x0);
  let x = dk.west; for (const q of ops.filter(q => q.x1 <= t.x0)) { thick([[x, 0], [q.x0, 0]]); x = q.x1; } thick([[x, 0], [t.x0, 0]]); x = t.x1; for (const q of ops.filter(q => q.x0 >= t.x1)) { thick([[x, 0], [q.x0, 0]]); x = q.x1; } thick([[x, 0], [dk.east, 0]]);
  cageLine(v, G, { cageW: 3, cageC: SAFE.c }); fenceLine(v, G, { fenceW: 4, fenceR: 3 });
  for (const q of h.openings) { const k = guard(P, q); raw(v, [[q.x0, 0], [q.x1, 0]], { c: k.line || k.c, w: 4.4 }); badge(v, (q.x0 + q.x1) / 2, -h.wall - v.pt(13), q.id, k.c); } const s = h.slider; badge(v, s.x0 - 16, -t.depth + v.pt(12), s.id, guard(P, s).c);
  v.text('POOL', (G.x0 + G.x1) / 2, (G.y0 + G.y1) / 2 - 4, { cls: 'tN', size: 14, anchor: 'middle' }); v.text('(E) COVERED PATIO', (t.x0 + t.x1) / 2 + 30, -t.depth + 14, { cls: 'tb', anchor: 'middle' }); v.text('(E) BEDROOM', t.x0 / 2, -98, { cls: 'ts', anchor: 'middle' }); v.text('(E) KITCHEN', (t.x1 + h.width) / 2, -98, { cls: 'ts', anchor: 'middle' });
  // distances
  const xd = G.x0 + 12; v.dimV(G.fy, G.yl, xd, xd); for (const [a, b] of G.runs) v.dimH(a, b, -t.col - 26, G.fy - (a === G.gate[0] ? 40 : 4), { text: FMT(b - a) });
  // notes
  v.note('POOL ENCLOSURE BY OTHERS, SEPARATE PERMIT. IT CLOSES THE POOL OFF FROM\nTHE YARD: ' + FMT(48) + ' MIN. HIGH, NO GAP OVER 2" AT THE BOTTOM, NO HOLE THAT PASSES A 4" BALL', G.x0 - 8, dk.north, G.x0, dk.north + 24, { side: 'r' });
  v.note('SCREEN DOOR ON THIS\nSIDE. IT LEADS AWAY\nFROM THE HOUSE', dk.west - 20, 186, dk.west - 12, 222, { side: 'l' }); raw(v, [[dk.west, 150], [dk.west, 186]], { c: '#fff', w: 5 }); raw(v, [[dk.west, 186], [dk.west - 36, 186]], { c: SAFE.c, w: 2.4 }); v.arc(dk.west, 186, 36, 180, 270, 'o2');
  v.note('(N) REMOVABLE CHILD FENCE, ' + FMT(G.g.fence.height) + ' MIN. HIGH.\n' + FMT(G.fenceFt) + ' IN THREE RUNS, COLUMN TO COLUMN', G.runs[1][1] - 18, G.fy, G.runs[1][1] - 14, 34, { side: 'r', kind: 'N' });
  v.note('GATE SWINGS TOWARD THE PATIO', G.gate[0] + 3, G.fy - 28, G.gate[0] - 24, -72, { side: 'r', kind: 'N' });
  const b = answer(P, 'openings'); v.note(b ? 'OPENINGS 1 AND 2: ' + wrap(UP(b), 34) : 'OPENINGS 1 AND 2 ARE ON THE POOL SIDE\nOF THE FENCE. HOW ARE THEY PROTECTED?', ops[1].x1 - 4, -h.wall, h.width - 22, -46, { side: 'l', kind: b ? 'N' : 'R' });
  northUp(v, h.width - 24, dk.north - 10);
  return v.svg();
}
function viewFence(P, G, den) {                                        // seen from the pool: west is on the right
  const v = new View(den, 'fen'), { h } = G, t = h.patio, X = x => t.x1 - x, H = G.g.fence.height, top = 64;
  v.rect(-30, -5, X(t.x0) + 30, 0, 'ex', { fill: v.pat('conc') });
  for (const [a, b, s] of [[-30, 0, 'HOUSE WALL'], [X(t.x0), X(t.x0) + 30, 'HOUSE WALL']]) { v.rect(a, 0, b, top, 'exw', { fill: v.pat('wall') }); v.text(s, (a + b) / 2 + v.pt(3.5), top / 2, { cls: 'ts', anchor: 'middle', rot: 90 }); }
  for (const c of t.columns) { v.rect(X(c + t.col), 0, X(c), top, 'ex'); v.text('(E) COLUMN', (X(c + t.col) + X(c)) / 2 + v.pt(3.5), top / 2, { cls: 'ts', anchor: 'middle', rot: 90 }); }
  for (const [a, b] of G.runs) { const spans = a === G.gate[0] ? [[a, G.gate[1], 1], [G.gate[1], b, 0]] : [[a, b, 0]];
    for (const [m, n, gate] of spans) { const k = gate ? 1 : Math.max(1, Math.ceil((n - m) / 36 - 0.01)); raw(v, [[X(n), 1], [X(m), 1], [X(m), H + 1], [X(n), H + 1]], { fill: gate ? SAFE.gate : SAFE.tint, c: SAFE.c, w: 1.1 }, true); for (let x = X(n) + 2.4; x < X(m) - 1; x += 2.4) raw(v, [[x, 2], [x, H]], { c: SAFE.mesh, w: 0.35 }); for (let i = 0; i <= k; i++) { const x = X(m + (n - m) * i / k); raw(v, [[x, -3.4], [x, H + 3]], { c: SAFE.c, w: 2.6 }); } } }
  const gx = X((G.gate[0] + G.gate[1]) / 2); v.text('GATE', gx, H / 2, { cls: 'tb', anchor: 'middle' }); inkOf(v, SAFE.c); raw(v, [[X(G.gate[1]), -3.4], [X(G.gate[1]), 62]], { c: SAFE.c, w: 2.6 }); box(v, X(G.gate[1]) - 0.4, 54, X(G.gate[1]) + 4, 60, SAFE.c);   // the latch post stands up past the mesh
  v.dimV(1, H + 1, X(G.runs[2][0]) - 14, X(G.runs[2][0]) - 14); const y = -22; const pts = [t.x1, ...t.columns.slice().reverse().flatMap(c => [c + t.col, c]), t.x0].map(X); for (let i = 1; i < pts.length; i++) v.dimH(pts[i - 1], pts[i], y, -5);
  v.note('(N) SELF-CLOSING, SELF-LATCHING. RELEASE ' + FMT(54) + ' MIN.\nABOVE THE SLAB, OR OUT OF A CHILD\'S REACH', X(G.gate[1]) + 3, 58, X(G.gate[1]) - 14, 76, { side: 'l', kind: 'N' });
  v.note('(N) HOOK EACH END TO THE WALL OR COLUMN.\nNO GAP OVER 4". ONE END NEEDS A TOOL TO TAKE OFF', X(t.x0) - 0.4, 34, X(t.x0) + 6, 76, { side: 'r', kind: 'N' });
  v.note('(N) 1" MAX. GAP TO THE SLAB', X(G.runs[2][1]) + 14, 1, X(G.runs[2][1]) + 18, y - 16, { side: 'r', kind: 'N' }); v.note('(N) POSTS ' + FMT(36) + ' APART AT MOST, OR AS TESTED', X(G.gate[1]) - 30, -3, X(G.gate[1]) - 8, y - 16, { side: 'r', kind: 'N' });
  return v.svg();
}
function detailScreen(P, G, den) {
  const v = new View(den, 'scr'), H = 90, mesh = (a, b, c, d) => { for (let x = a + 3; x < b; x += 3) raw(v, [[x, c], [x, d]], { c: '#d5dbe4', w: 0.35 }); for (let z = c + 3; z < d; z += 3) raw(v, [[a, z], [b, z]], { c: '#d5dbe4', w: 0.35 }); }, bar = (a, c, b, d) => v.rect(a, c, b, d, 'o', { fill: '#fff' });
  v.rect(-12, -4, 156, 0, 'new', { fill: v.pat('conc') }); for (const [a, b] of [[0, 54], [58, 96], [100, 144]]) mesh(a, b, 2, 86); for (const x of [-3, 54, 97, 144]) bar(x, 0, x + 3, H); bar(-3, 88, 147, 91); for (const [a, b] of [[0, 54], [100, 144]]) { bar(a, 1.5, b, 4); bar(a, 36, b, 38); }
  bar(57.5, 1.5, 60, 86); bar(94, 1.5, 96.5, 86); bar(60, 83.5, 94, 86); bar(60, 1.5, 94, 14); bar(60, 36, 94, 38); box(v, 61, 54, 64, 59, SAFE.c);
  v.dimV(0, 48, 27, 27, { text: FMT(48) + ' MIN.' }); raw(v, [[0, 48], [54, 48]], { c: SAFE.c, w: 1.3, dash: [6, 3] }); v.dimV(0, 54, 78, 78, { text: FMT(54) + ' MIN.' }); raw(v, [[61, 54], [86, 54]], { c: SAFE.c, w: 1.3, dash: [6, 3] });
  v.note('RELEASE', 64, 57, 68, 70, { side: 'r' }); v.note('2" MAX. GAP', 122, 0.8, 112, -16, { side: 'r' }); v.text('NO OPENING\nPASSES A\n4" BALL', 122, 66, { cls: 'tb', anchor: 'middle' }); v.text('THE DOOR CLOSES AND LATCHES BY ITSELF, AND OPENS AWAY FROM THE POOL', 72, 98, { cls: 'ts', anchor: 'middle' });
  return v.svg();
}
function detailPost(P, G, den) {                                       // post at the patio edge. Pool on the left
  const v = new View(den, 'post'), t = G.h.patio, c = t.col / 2; v.rect(-15, -4, -0.5, 0, 'new', { fill: v.pat('conc') }); breakLine(v, -15, -7, -15, 3); v.poly([[0, 0], [30, 0], [30, -4], [10, -4], [10, -16], [0, -16]], 'ex', true, { fill: v.pat('conc') }); breakLine(v, 30, -7, 30, 3); box(v, -0.5, -4, 0, 0, INK);
  v.rect(c - 0.9, -3.4, c + 0.9, 0, 'o2', { fill: '#fff' }); raw(v, [[c - 0.5, -3], [c + 0.5, -3], [c + 0.5, 15], [c - 0.5, 15]], { fill: SAFE.gate, c: SAFE.c, w: 1.3 }, true); breakLine(v, c - 2.4, 15, c + 2.4, 15);
  v.dimH(0, c, -20, -16); v.note('(N) POST AND MESH', c - 0.5, 9, -2, 11, { side: 'l', kind: 'N' }); v.note('(N) CORE DRILL. NON-METAL SLEEVE, 3" MIN.\nDEEP. CAP IT WHEN THE FENCE IS DOWN', c + 0.9, -1.4, 13, 6.4, { side: 'r', kind: 'N' }); v.text('(N) DECK', -14, 2.2, { cls: 'tN' }); v.text('(E) PATIO SLAB', 29, -7.4, { cls: 't', anchor: 'end' });
  v.note('(E) SLAB EDGE: CHECK ITS DEPTH\nBEFORE DRILLING', 5, -15, 12, -18, { side: 'r' });
  return v.svg();
}
const tableOpenings = (P, G) => tableSvg('ops', [['', 0.45], ['Opening', 2.5], ['Pool side of the fence?', 2.15], ['How a child is kept out', 3.1]], [...G.h.openings, G.h.slider].map(q => [{ badge: q.id, c: guard(P, q).c }, q.name, q.behind ? 'Only with the fence down' : 'Yes, always', q.behind ? 'Child fence, and the choice in ' + REF.d3 : owed(P, 'openings', 'Pick one from ' + REF.d3)]));
const tableWays = (P, G) => tableSvg('ways', [['', 0.4], ['Way', 3.0], ['What it takes', 6.3]], [['1', 'Exit alarms', 'Listed to UL 2017, on every door and window that opens to the pool'], ['2', 'Self-closing doors', 'Self-closing and self-latching, with the release 54 in. or more above the floor'], ['3', 'Pool alarm', 'To ASTM F2208, on whenever the pool is not in use. It covers every opening, with the fence up or down'], ['', 'This job uses', owed(P, 'openings', 'Owner and engineer to pick')]]);
const BARRIER = {
  picture: (P, G, o) => { const w = { x0: -30, x1: G.dk.east + 86, y0: -170, y1: G.dk.north + 50 }; return poolScene(P, G, Object.assign({ den: sceneDen(G, w, 8.2), house: true, deck: 'done', coping: 'done', water: true, pad: 'done', fence: 'new', cage: 'new', alarm: answer(P, 'openings') ? 'safe' : 'open' }, w, { id: o.id })); },
  labels(P, G, iso) { const L = (s, at, dx, dy, o) => { const q = iso.p(...at); iso.label(s, at, q[0] + dx, q[1] + dy, o); }, { h, dk } = G, w = h.openings;
    L('1  ENCLOSURE BY OTHERS', [dk.east, dk.north * 0.6, 70], -30, 160, { side: 'l' }); L('2  (N) CHILD FENCE', [G.runs[1][1] - 20, G.fy, 40], 150, -150, { side: 'r', kind: 'N' }); L('3  DOORS AND WINDOWS\nON THE POOL SIDE', [w[1].x0 + 10, 0, 70], -10, -150, { side: 'l' }); },
  stepPicture: (P, G, s, k) => { const w = { x0: 60, x1: G.dk.east + 30, y0: -150, y1: G.dk.north + 26 }, m = { yard: { cage: 'new', alarm: 'open' }, patio: { cage: 'done', fence: 'new', alarm: 'open' }, doors: { cage: 'done', fence: 'done', alarm: 'safe' }, water: { cage: 'done', fence: 'done', water: true } }[s.pic] || {}; return poolScene(P, G, Object.assign({ den: sceneDen(G, w, 3.05), id: 'bs' + k, house: true, deck: 'done', coping: 'done', pad: 'done' }, w, m)).svg(); },
  field: { pictureNote: 'Green keeps a child out. Orange still needs protecting', planHeight: 10.35, pictureHeight: 8.4,
    plan: { title: 'Barrier plan', den: 48, draw: viewBarrier }, section: { title: 'Child fence, seen from the pool', den: 32, draw: viewFence }, side: { title: 'Doors and windows toward the pool', den: 1, draw: tableOpenings },
    details: [{ title: 'Screen wall and door, as a barrier', den: 24, draw: detailScreen, note: 'Structure by others' }, { title: 'Fence post at the patio', den: 8, draw: detailPost }, { title: 'Three ways to protect an opening', den: 1, draw: tableWays }] } };

// ================================================================== PIPING SHEET
function pipe(v, pts, k, arrows = []) { v.run(pts, LINE[k]); for (const [i, t, back] of arrows) { const a = pts[i], b = pts[i + 1], q = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], s = back ? -1 : 1, th = Math.atan2((b[1] - a[1]) * s, (b[0] - a[0]) * s), L = v.pt(9), w = v.pt(4); raw(v, [[q[0] + L * 0.6 * Math.cos(th), q[1] + L * 0.6 * Math.sin(th)], [q[0] - L * 0.5 * Math.cos(th) - w * Math.sin(th), q[1] - L * 0.5 * Math.sin(th) + w * Math.cos(th)], [q[0] - L * 0.5 * Math.cos(th) + w * Math.sin(th), q[1] - L * 0.5 * Math.sin(th) - w * Math.cos(th)]], { fill: LINE[k].c, c: '#fff', w: 0.6 }, true); } }
// Every fixture and run. The pad is on the deep end side; runs to the ledge pass between the coping and the house.
// G.zone is the strip beside the pad where the lines cross below the deck. The pad plan on the equipment sheet draws what happens inside it.
function pipeRuns(G, P, through) {                                     // through: for the pictures, carry every line on to the pad
 
  const { pad: d, cp } = G, q = k => P ? sizeOf(P, k) : '', y0 = G.y0, y1 = G.y1, bx = (G.st.x0 + G.st.x1) / 2, U = d.pump, py = s => d.y0 + d.length - s, zx = through ? d.x0 : d.x0 - 38, zn = d.y0 + d.length + (through ? -50 : 9), at = x => through ? [[d.x0, zn], [x, zn]] : [[x, zn]], no = y1 + cp + 8, nj = y1 + cp + 17;
  const F = { MD: [G.xd + 28, (y0 + y1) / 2 - 18], SK: [G.xd + 34, y0], V: [G.xd - 14, y0], W1: [G.xs + 54, y0], W2: [G.x0 + 60, y1], W3: [G.xd - 6, y1], W4: [G.x0, y1 - 44], WB: [bx, (G.yl + y0) / 2 - 2], L1: [G.xs + 20, y0], L2: [G.xd + 4, y0], J1: [G.xs - 24, y1 + cp + 17], J2: [G.xs + 60, y1 + cp + 17], AF: [G.x0, y0 + 26] };
  const sk = py(U.s - 7), va = py(U.s + 7), wi = py(U.s + 15), bu = py(U.s + 23), co = i => bu - 9 - i * 8, fx = d.x0 - 24, jx = d.x0 - 17, wx = G.dk.west + 20, dr = Math.min(F.MD[1], py(6)), dx = G.x1 + cp + 4;   // dr: where the drain line meets the pad
  return { F, dr, zone: { x0: d.x0 - 38, x1: d.x0, y0: d.y0 - 15, y1: zn }, R: [
    ['S', dr < F.MD[1] ? [F.MD, [dx, F.MD[1]], [dx, dr], [zx, dr]] : [F.MD, [zx, F.MD[1]]], [[0, 0.8]], q('drain') + ' MAIN DRAIN', null], ['S', [F.SK, [F.SK[0], sk], [zx, sk]], [[1, 0.72]], q('skimmer') + ' SKIMMER', [zx - 23, sk + 8.6]], ['V', [F.V, [F.V[0], va], [zx, va]], [[1, 0.92]], q('vacuum') + ' VACUUM', [zx - 52, va]],
    ['R', [[zx, wi], [F.W1[0], wi], F.W1], [[0, 0.08]], q('return') + ' RETURN', [zx - 52, wi]], ['F', [[zx, bu], [G.lx1 + cp + 12, bu], [G.lx1 + cp + 12, F.WB[1]], F.WB], [[0, 0.08]], q('bubbler') + ' BUBBLER', [zx - 52, bu]],
    ['R', [...at(fx), [fx, no], [G.x0 - cp - 12, no], [G.x0 - cp - 12, F.W4[1]], F.W4], [[0, 0.5], [1, 0.3], [1, 0.78]], q('return') + ' RETURN, 1½" AT THE INLETS', [(G.xs + G.xd) / 2 + 20, no]], ['R', [[F.W2[0], no], F.W2], [], '', null], ['R', [[F.W3[0], no], F.W3], [], '', null],
    ['F', [...at(jx), [jx, nj], F.J1], [[0, 0.5], [1, 0.2]], q('jets') + ' DECK JETS', [G.xd - 6, nj]],
    ['E', [F.L2, [F.L2[0], co(0)], [d.x0 + 8, co(0)], [d.x0 + 8, d.y0]], [], '(3) 1" CONDUITS, 12 V', [zx - 52, co(1)]], ['E', [F.L1, [F.L1[0], co(1)], [d.x0 + 16, co(1)], [d.x0 + 16, d.y0]], [], '', null], ['E', [[F.WB[0], F.WB[1] - 4], [F.WB[0], co(2)], [d.x0 + 24, co(2)], [d.x0 + 24, d.y0]], [], '', null],
    ['W', [[wx, 0], [wx, F.AF[1] - 4], [F.AF[0] - 10, F.AF[1] - 4]], [[0, 0.6]], q('fill') + ' FILL', [wx, F.AF[1] - 76]], ['W', [[F.AF[0] - 10, F.AF[1] + 4], [G.dk.west - 16, F.AF[1] + 4]], [[0, 0.93]], '', null]] };
}
function fixtures(v, G, F, o = {}) {
  const [mx, my] = F.MD; mainDrain(v, G, mx, my, LINE.S.c); const [sx, sy] = F.SK; raw(v, [[sx - 8, sy], [sx + 8, sy], [sx + 5, sy - 7], [sx - 5, sy - 7]], { fill: '#fff', c: LINE.S.c, w: 1.5 }, true);
  for (const k of ['W1', 'W2', 'W3', 'V']) box(v, F[k][0] - 4, F[k][1] - 2, F[k][0] + 4, F[k][1] + 2, LINE[k === 'V' ? 'V' : 'R'].c); box(v, F.W4[0] - 2, F.W4[1] - 4, F.W4[0] + 2, F.W4[1] + 4, LINE.R.c); for (const k of ['L1', 'L2']) raw(v, [...fillet(F[k][0], F[k][1], 5, 0, 180), [F[k][0] - 5, F[k][1]]], { fill: '#fff', c: LINE.E.c, w: 1.4 }, true);
  for (const k of ['J1', 'J2']) raw(v, fillet(F[k][0], F[k][1], 3.6, 0, 360, 16), { fill: '#fff', c: LINE.F.c, w: 1.8 }, true); for (const r of [4, 7, 10]) raw(v, fillet(F.WB[0], F.WB[1], r, 0, 360, 24), { c: LINE.F.c, w: 1, dash: [3, 2] }, true);
  raw(v, [[F.AF[0] - 11, F.AF[1] - 6], [F.AF[0], F.AF[1] - 6], [F.AF[0], F.AF[1] + 6], [F.AF[0] - 11, F.AF[1] + 6]], { fill: '#fff', c: LINE.W.c, w: 1.5 }, true);
}
function viewPiping(P, G, den) {
  const v = new View(den, 'pipe'), { dk } = G, { F, R, zone: Z } = pipeRuns(G, P), S = 30; basePlan(v, P, G, { south: S, west: dk.west - 26, east: dk.east + 30, fence: false, slope: false, padHatch: false, cageW: 1.1 });
  raw(v, [[Z.x0, Z.y0], [Z.x1, Z.y0], [Z.x1, Z.y1], [Z.x0, Z.y1]], { fill: '#fff', c: INK, w: 0.8, dash: [4, 2.4] }, true); hatch(v, Z.x0, Z.y0, Z.x1, Z.y1, '#c3cddd', 6);
  for (const r of R) pipe(v, r[1], r[0], r[2]); fixtures(v, G, F); v.text('LINES CROSS HERE, BELOW\nTHE DECK. SEE ' + viewRef(G, 'equipment', 'plan'), (Z.x0 + Z.x1) / 2 - v.pt(1.5), Z.y0 + 62, { cls: 'tb', size: 10, anchor: 'middle', rot: 90 });
  const T = (s, x, y, a = 'middle') => v.text(s, x, y - v.pt(3.4), { cls: 'tb', size: 11, anchor: a }); T('MD-1', F.MD[0] - 15, F.MD[1], 'end'); T('SK-1', F.SK[0], F.SK[1] + 10); T('V-1', F.V[0], F.V[1] + 9); T('WI-1', F.W1[0], F.W1[1] + 9); T('WI-2', F.W2[0], F.W2[1] - 10); T('WI-3', F.W3[0], F.W3[1] - 10); T('WI-4', F.W4[0] + 8, F.W4[1], 'start'); T('L-1', F.L1[0], F.L1[1] + 12); T('L-2', F.L2[0] + 1, F.L2[1] + 12); T('WB-1', F.WB[0] - 16, F.WB[1], 'end'); T('DJ-1', F.J1[0] - 8, F.J1[1], 'end'); T('DJ-2', F.J2[0], F.J2[1] + 11); T('AF-1', F.AF[0] + 5, F.AF[1] - 11, 'start');
  for (const r of R) if (r[3] && r[4]) { const [x, y] = r[4], w = r[3].length * 9 / 72 * den * 0.255; box(v, x - w, y - 3.4, x + w, y + 3.4, y > G.y1 || y < G.y0 ? TINT.deck : TINT.water); v.text(r[3], x, y - v.pt(3), { cls: 'ts', anchor: 'middle' }); }
  v.text(sizeOf(P, 'drain') + ' MAIN DRAIN', G.x1 - 2, F.MD[1] + v.pt(7.5), { cls: 'ts', anchor: 'middle' }); v.text('EQUIPMENT PAD\nSEE ' + viewRef(G, 'equipment', 'plan'), G.pad.x0 + G.pad.width / 2 + v.pt(6), G.pad.y0 + G.pad.length / 2, { cls: 'ts', anchor: 'middle', rot: 90 }); v.text('POOL', (G.x0 + G.x1) / 2, (G.y0 + G.y1) / 2 + 8, { cls: 'tN', size: 14, anchor: 'middle' }); v.text('(E) HOUSE', G.h.patio.x1 + 34, -20, { cls: 'ts', anchor: 'middle' }); v.text('(E) PATIO', (G.h.patio.x0 + G.h.patio.x1) / 2, -20, { cls: 'ts', anchor: 'middle' });
  const y = (G.y0 + G.y1) / 2 - 16; v.dimH(G.x0, F.L1[0], y - 16, y - 16); v.dimH(F.L1[0], F.W1[0], y - 16, y - 16); v.dimH(F.W1[0], F.V[0], y - 16, y - 16);
  northUp(v, dk.west - 46, dk.north - 26);
  const Lx = dk.west - 8; v.note('KEEP THE NORTH\nRUNS OFF THE\nENCLOSURE FOOTING,\nBY OTHERS', G.x0 - G.cp - 12, G.y1 + G.cp + 8, Lx, 206, { side: 'l' }); v.note('RUNS TO THE LEDGE\nPASS BETWEEN THE\nCOPING AND THE HOUSE', F.WB[0] + 8, G.pad.y0 - 28, Lx, 30, { side: 'l' }); v.note('OVERFLOW FROM\nTHE FILLER, ' + sizeOf(P, 'fill'), dk.west - 12, F.AF[1] + 4, Lx - 12, F.AF[1] - 8, { side: 'l' });
  const md = answer(P, 'drain'); v.note(md ? '(N) MAIN DRAIN:\n' + wrap(UP(md), 22) : 'MAIN DRAIN: MODEL\nAND LISTING', F.MD[0] - 3, F.MD[1] + 4, F.MD[0] - 8, F.MD[1] + 34, { side: 'l', kind: md ? 'N' : 'R' });
  // the line key
  let lx = dk.west - 62; const ly = dk.north + 15; for (const [k, s, w] of [['S', 'SUCTION', 87], ['V', 'VACUUM', 86], ['R', 'RETURN', 85], ['F', 'WATER FEATURES', 121], ['W', 'FILL AND OVERFLOW', 131], ['E', '12 V CONDUIT', 100]]) { v.run([[lx, ly], [lx + 36, ly]], LINE[k]); v.text(s, lx + 41, ly - v.pt(3.6), { cls: 'tb', size: 10.5 }); lx += w; }
  return v.svg();
}
function viewFlow(P, G) {                                              // a flow diagram in sheet inches. The letters are the valves on the equipment sheet
  const v = new View(1, 'eq'), q = P.equipment || {}, H = 3.1, bw = 1.5, bh = 1.45, he = answer(P, 'heater'), z = k => ' ' + sizeOf(P, k), D = (P.pump || {}).duty || {};
  const B = (x, y, t, s) => { v.rect(x, y, x + bw, y + bh, 'new', { fill: PALE }); v.text(t, x + bw / 2, y + bh - 0.32, { cls: 'tN', size: 14, anchor: 'middle' }); v.text(wrap(s, 16), x + bw / 2, y + bh - 0.58, { cls: 't', size: 11.5, anchor: 'middle' }); }, val = (x, y, t, k) => valve(v, x, y, t, 0.19, k);
  // suction
  pipe(v, [[1.5, H + 0.95], [2.25, H + 0.95], [2.25, H]], 'S', [[0, 0.45]]); pipe(v, [[1.5, H], [3.2, H]], 'S', [[0, 0.18]]); pipe(v, [[1.5, H - 0.95], [2.75, H - 0.95], [2.75, H]], 'V', [[0, 0.27]]); [['SKIMMER' + z('skimmer'), H + 0.95], ['MAIN DRAIN' + z('drain'), H], ['VACUUM' + z('vacuum'), H - 0.95]].forEach(([t, y]) => v.text(t, 1.42, y - 0.05, { cls: 't', anchor: 'end' }));
  // pump, filter, heater with its bypass, check valve, salt cell
  const x = [3.2, 5.05, 7.5, 9.95]; pipe(v, [[x[0] + bw, H], [x[1], H]], 'M', [[0, 0.6]]); pipe(v, [[x[1] + bw, H], [x[2], H]], 'M'); pipe(v, [[x[2] + bw, H], [x[3], H]], 'M'); pipe(v, [[7.02, H], [7.02, H - 1.35], [9.25, H - 1.35], [9.25, H]], 'M', [[1, 0.5]]); pipe(v, [[x[3] + bw, H], [11.95, H]], 'M');
  B(x[0], H - bh / 2, 'PUMP', q.pump || ''); B(x[1], H - bh / 2, 'FILTER', q.filter || ''); B(x[2], H - bh / 2, 'HEATER', q.heater || ''); B(x[3], H - bh / 2, 'SALT CELL', q.salt || ''); v.text('AROUND THE HEATER', 8.13, H - 1.6, { cls: 't', anchor: 'middle' });
  { const c = 9.6; v.rect(c - 0.19, H - 0.14, c + 0.19, H + 0.14, 'new', { fill: '#fff' }); raw(v, [[c - 0.13, H + 0.09], [c + 0.1, H - 0.08]], { c: BLUE, w: 1.6 }); v.text('CHECK\nVALVE', c, H + 0.42, { cls: 't', anchor: 'middle' }); }
  // back to the pool
  [['DECK JETS' + z('jets'), H - 0.55, 'F', 'D'], ['BUBBLER' + z('bubbler'), H - 1.35, 'F', 'E'], ['RETURN, FAR SIDE' + z('return'), H + 1.35, 'R', 'F'], ['RETURN, HOUSE SIDE' + z('return'), H + 0.55, 'R', 'G']].forEach(([t, y, k, g]) => { pipe(v, [[11.95, H], [11.95, y], [12.95, y]], k, [[1, 0.9]]); val(12.42, y, g, k); v.text(wrap(t, 14), 13.03, y - (t.length > 14 ? -0.04 : 0.05), { cls: 't' }); });
  val(2.75, H, 'A', 'S'); val(7.02, H, 'B'); val(11.95, H, 'C');
  if (D.gpm) v.note('(N) ' + D.gpm + ' GPM AT ' + D.select + ' FT OF HEAD.\nSEE ' + viewRef(G, 'equipment', 'side'), x[0] + 0.6, H - bh / 2, 3.95, H - 1.55, { side: 'r', kind: 'N' }); v.note(he ? 'GAS: ' + wrap(UP(he), 30) : 'GAS LINE: SIZE AND ROUTE', x[2] + 1.0, H + bh / 2, x[2] + 1.2, H + 1.35, { side: 'r', kind: he ? 'N' : 'R' });
  v.text('LETTERS ARE THE VALVES. SEE ' + viewRef(G, 'equipment', 'd2') + ' FOR WHAT EACH ONE DOES, AND ' + viewRef(G, 'equipment', 'plan') + ' FOR WHERE IT SITS ON THE PAD', 0.35, 0.75, { cls: 'ts' }); v.text('KEEP THE HEATER ' + FMT(60) + ' OR MORE FROM THE WATER, AND ' + FMT(48) + ' OR MORE FROM ANY DOOR OR WINDOW. SWITCHES AND PANELS STAY ' + FMT(60) + ' OR MORE FROM THE WATER', 0.35, 0.53, { cls: 'ts' });
  return v.svg();
}
function detailDrain(P, G, den) {                                      // the pool floor at the drain. The standpipe is outside the shell, so the shell is broken off before it
  const v = new View(den, 'drn'), { sh } = G, W = -44, E = 27, sx = 47, conc = v.pat('conc'), dots = (x0, x1, z) => gravelLine(v, [[x0, z], [x1, z]]);
  const zd = -sh - 2.1, od = odOf(P, 'drain'); soilBand(v, W, sx + 14, -sh - 4.4); dots(W, -16, -sh - 1.6); dots(16, sx + 13, -sh - 1.6); box(v, sx - 7, -sh - 15, sx + 7, -sh - 3.2, '#fff'); for (let i = 1; i < 5; i++) dots(sx - 6, sx + 7, -sh - 1.6 - i * 2.9);
  box(v, W, 0.6, E, 15, TINT.water); v.poly([[W, 0], [-11, 0], [-11, -sh - 4], [11, -sh - 4], [11, 0], [E, 0], [E, -sh], [15, -sh], [15, -sh - 8], [-15, -sh - 8], [-15, -sh], [W, -sh]], 'new', true, { fill: conc }); breakLine(v, W, -sh - 5, W, 17); breakLine(v, E, -sh - 3, E, 17); tube(v, [[-11, zd], [W, zd]], { od, k: 'S', arrows: [0.5] });
  v.rect(-11, -0.8, 11, 0.8, 'newS'); raw(v, [[0, -sh - 4], [0, -sh - 15]], { c: BLUE, w: 3 }); for (const y of [-sh - 11, -sh - 13]) raw(v, [[-2, y], [2, y]], { c: BLUE, w: 1.2 }); 
  v.rect(sx - 13, 19, sx + 13, 23, 'new', { fill: conc }); breakLine(v, sx - 13, 17, sx - 13, 25); breakLine(v, sx + 13, 17, sx + 13, 25); v.rect(sx - 2.2, -sh - 14, sx + 2.2, 4, 'new', { fill: '#fff' }); v.rect(sx - 2.2, 10, sx + 2.2, 23, 'new', { fill: '#fff' }); breakLine(v, sx - 5, 4, sx + 5, 4); breakLine(v, sx - 5, 10, sx + 5, 10); v.rect(sx - 3.4, 22.4, sx + 3.4, 24, 'newS');
  for (let z = -sh - 13; z < -sh - 2; z += 2) raw(v, [[sx - 2.2, z], [sx + 2.2, z]], { c: BLUE, w: 0.8 }); v.text('DECK', sx - 15.5, 20, { cls: 'ts', anchor: 'end' });
  const md = answer(P, 'drain'); v.note(md ? '(N) ' + wrap(UP(md), 24) : 'ONE LISTED UNBLOCKABLE\nDRAIN, OR TWO 3 FT APART', -6, 0.8, -12, 24, { side: 'l', kind: md ? 'N' : 'R' }); v.note('(N) HYDROSTATIC RELIEF VALVE.\nLETS GROUNDWATER IN BEFORE\nTHE EMPTY SHELL CAN FLOAT', 0, -sh - 12, -9, -sh - 17, { side: 'l', kind: 'N' });
  v.note('(N) 4" STANDPIPE, SLOTTED\nIN THE GRAVEL, CAPPED\nFLUSH WITH THE DECK', sx + 2.2, 14, sx + 9, 10, { side: 'r', kind: 'N' }); v.note(sizeOf(P, 'drain') + ' TO THE PUMP,\nUNDER THE FLOOR', -36, zd, -40, -sh - 9, { side: 'l' });
  return v.svg();
}
const tablePipes = P => tableSvg('pp', [['Line', 3.4], ['Size, Sch. 40 PVC', 4.4], ['Flow, gpm', 1.7]], (P.pipes || []).map(r => [r.line, r.size + (r.note ? ', ' + r.note : ''), String(r.gpm)]));
const tableFix = P => tableSvg('fx', [['Mark', 1.5], ['What it is', 6.7]], P.fixtures || []);
const tableHyd = (P, G) => tableSvg('hy', [['Item', 3.5], ['Value', 6.1]], [['Pool volume', 'About ' + num(G.gal) + ' gallons'], ['Water surface', num(G.A.water) + ' sq ft'], ...(P.hydraulics || []), ['Time to turn the pool over', 'About ' + (Math.round(G.gal / P.equipment.filterGpm / 60 * 10) / 10) + ' hours at the filter flow'], ...(P.pump && P.pump.duty ? [['Head', P.pump.duty.head.toFixed(1) + ' ft, pump picked for ' + P.pump.duty.select + ' ft. See ' + viewRef(G, 'equipment', 'd3')]] : [])]);
const PIPING = {
  picture: (P, G, o) => { const w = { x0: G.dk.west - 24, x1: G.dk.east + 40, y0: -30, y1: G.dk.north + 40 }; return poolScene(P, G, Object.assign({ den: sceneDen(G, w, 8.2), water: true, coping: 'done', deck: 'done', pad: 'new', equip: 'new' }, w, { id: o.id })); },
  labels(P, G, iso) { for (const r of pipeRuns(G, null, true).R) runSegs(iso, r); const { pad: d } = G, L = (s, at, dx, dy, o) => { const q = iso.p(...at); iso.label(s, at, q[0] + dx, q[1] + dy, o); };
const y = q => d.y0 + d.length - q; L('PUMP', [d.x0 + 20, y(d.pump.s), 16], -90, -80, { side: 'l', kind: 'N' }); L('FILTER', [d.x0 + d.filter.t, y(d.filter.s), 32], -60, -96, { side: 'l', kind: 'N' }); L('HEATER', [d.x0 + 22, y(20), 30], 60, 100, { side: 'r', kind: 'N' }); L('BUBBLER', [...pipeRuns(G).F.WB, G.zw], -40, -110, { side: 'l', kind: 'N' }); L('DECK JETS', [...pipeRuns(G).F.J1, 0], 65, 40, { side: 'r', kind: 'N' }); L('RETURN LOOP', [G.xd - 60, G.y1 + G.cp + 8, 0], 90, 60, { side: 'r', kind: 'N' }); },
  stepPicture: (P, G, s, k) => { const w = { x0: G.x0 - 44, x1: G.dk.east + 10, y0: G.yc - 34, y1: G.dk.north + 10 }, { F, R: all } = pipeRuns(G, null, true), sets = { under: r => r[1][0] === F.MD, around: r => r[0] !== 'W' && r[1][0] !== F.MD }, m = { under: { pit: 'steel' }, around: { pit: 'done' }, pad: { coping: 'done', deck: 'done', pad: 'new', equip: 'new' }, start: { coping: 'done', deck: 'done', pad: 'done', equip: 'done', water: true } }[s.pic] || {};
    const iso = poolScene(P, G, Object.assign({ den: sceneDen(G, w, 3.05), id: 'ps' + k }, w, m)); if (sets[s.pic]) for (const r of all.filter(sets[s.pic])) runSegs(iso, r, 2); return iso.svg(); },
  field: { pictureNote: 'Pipes drawn at deck level so they can be seen', planHeight: 8.55, pictureHeight: 8.3,
    plan: { title: 'Pool piping plan', den: 48, draw: viewPiping }, section: { title: 'How the water moves', den: 1, draw: viewFlow }, side: { title: 'Fixtures', den: 1, draw: tableFix },
    details: [{ title: 'Main drain and groundwater', den: 16, draw: detailDrain }, { title: 'Pipe sizes', den: 1, draw: tablePipes }, { title: 'Pool and flow', den: 1, draw: tableHyd }] } };
// ================================================================== EQUIPMENT AND PUMP SHEET
// Everything at the pad is placed by two numbers: s, inches from the north end of the pad, and t, inches back from its pool side edge.
const OD = { '¾"': 1.05, '1"': 1.315, '1½"': 1.9, '2"': 2.375, '2½"': 2.875 }, STEELY = '#e3e8f0', PALE = '#dbe8fc';   // outside diameters of Schedule 40 pipe
const odOf = (P, key) => OD[sizeOf(P, key)] || 2.375;
function padLayout(G) {
  const d = G.pad, H = d.heater, F = d.filter, U = d.pump, K = d.cell, hs = H.s + H.width, C = K.s + K.length + 5;
  return { d, H, F, U, K, hs, C, B: hs + 9, tc: H.t - 3, to: H.t + 5, ti: F.t, th: 3, ts: 2.2, tr: -5, edge: -38,       // tc: the line with the salt cell. to, ti: out of and into the heater. th: header. ts: suction. tr: where pipes go below the deck
    R: { jets: C - 15, bubbler: C - 6, far: C + 6, house: C + 15, drain: U.s - 14, skimmer: U.s - 7, vacuum: U.s + 7 }, out: { drain: d.y0 + d.length - pipeRuns(G).dr, house: U.s + 15, bubbler: U.s + 23 }, run: { house: -11, bubbler: -17, jets: -17, far: -24, drain: -31 } };
}
// centre line with round corners: [x, y, angle] every few degrees
function bend(pts, R) {
  const q = [], A = (a, b) => Math.atan2(b[1] - a[1], b[0] - a[0]); q.push([...pts[0], A(pts[0], pts[1])]);
  for (let i = 1; i < pts.length - 1; i++) { const a = A(pts[i - 1], pts[i]), b = A(pts[i], pts[i + 1]); let k = b - a; while (k > Math.PI) k -= 2 * Math.PI; while (k < -Math.PI) k += 2 * Math.PI; if (Math.abs(k) < 1e-6) continue;
    const L = Math.min(Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]), Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])), r = Math.min(R, 0.98 * L / Math.tan(Math.abs(k) / 2)), e = r * Math.tan(Math.abs(k) / 2), s = Math.sign(k), x0 = pts[i][0] - e * Math.cos(a), y0 = pts[i][1] - e * Math.sin(a), cx = x0 - s * r * Math.sin(a), cy = y0 + s * r * Math.cos(a);
    for (let j = 0; j <= 8; j++) { const g = a + k * j / 8; q.push([cx + s * r * Math.sin(g), cy - s * r * Math.cos(g), g]); } }
  q.push([...pts[pts.length - 1], q.length ? A(pts[pts.length - 2], pts[pts.length - 1]) : 0]); return q;
}
// a pipe at its true width. o: od, k (what it carries, a key of LINE), hidden (below the deck: dashed), arrows [[point on the line 0 to 1]...]
function tube(v, pts, o = {}) {
  const w = (o.od || 2.375) / 2, q = bend(pts, o.r || w * 2.4), { c, tint } = LINE[o.k || 'M'], side = (k, e) => q.map(([x, y, a]) => [x - k * e * Math.sin(a), y + k * e * Math.cos(a)]), l = side(1, w), r = side(-1, w), g = w + v.pt(1.5);
  raw(v, [...side(1, g), ...side(-1, g).reverse()], { fill: o.bg || '#fff' }, true); raw(v, [...l, ...r.reverse()], { fill: o.hidden ? o.bg || '#fff' : tint }, true);
  for (const e of [l, side(-1, w)]) raw(v, e, { c, w: o.hidden ? 0.8 : 1.1, dash: o.hidden ? [4, 2.4] : null });
  const L = []; let T = 0; for (let i = 1; i < pts.length; i++) { const n = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); L.push([T, n]); T += n; }
  for (const f of o.arrows || []) { const s = f * T, i = L.findIndex(m => s <= m[0] + m[1] + 1e-6), a = Math.atan2(pts[i + 1][1] - pts[i][1], pts[i + 1][0] - pts[i][0]), x = pts[i][0] + Math.cos(a) * (s - L[i][0]), y = pts[i][1] + Math.sin(a) * (s - L[i][0]), h = 2.1, k = Math.min(w * 0.72, 0.95); raw(v, [[x + h * Math.cos(a), y + h * Math.sin(a)], [x - h * Math.cos(a) - k * Math.sin(a), y - h * Math.sin(a) + k * Math.cos(a)], [x - h * Math.cos(a) + k * Math.sin(a), y - h * Math.sin(a) - k * Math.cos(a)]], { fill: c }, true); }
}
function tee(v, x, y, dx, dy, od, k, main = 2.375) {                    // joins a branch to the pipe it leaves. (dx, dy) points along the branch. Draw the branch first, then the main, then this
  const w = od / 2, a = main / 2, b = a + v.pt(2.2), e = v.pt(0.5), { c, tint } = LINE[k || 'M'], at = (s, t) => [x + dx * s - dy * t, y + dy * s + dx * t]; raw(v, [at(a - v.pt(1), w - e), at(b, w - e), at(b, e - w), at(a - v.pt(1), e - w)], { fill: tint }, true); for (const t of [w, -w]) raw(v, [at(a, t), at(b, t)], { c, w: 1.1 });
}
const disc = (v, x, y, r, o = {}) => raw(v, fillet(x, y, r, 0, 360, 32), { fill: o.fill || '#fff', c: o.c || BLUE, w: o.w || 1.4 }, true);
function valve(v, x, y, tag, r = 3.5, k = 'M') { disc(v, x, y, r, { c: LINE[k].c, w: 2 }); v.text(tag, x, y - v.pt(4.6), { cls: 'tb', size: 13, anchor: 'middle' }); }
function coupler(v, x, y, along, od, k = 'M', len = 2) { const h = (od || 2.375) / 2 + 0.75, a = along === 'x' ? [len / 2, h] : [h, len / 2]; raw(v, [[x - a[0], y - a[1]], [x + a[0], y - a[1]], [x + a[0], y + a[1]], [x - a[0], y + a[1]]], { fill: '#fff', c: LINE[k].c, w: 1.2 }, true); }   // a union
function checkValve(v, x, y) { v.rect(x - 3.4, y - 2.3, x + 3.4, y + 2.3, 'new', { fill: '#fff' }); raw(v, [[x - 2.2, y + 1.4], [x + 1.6, y - 1.2]], { c: BLUE, w: 1.6 }); raw(v, [[x + 2.4, y - 1.6], [x + 0.6, y - 1.4], [x + 1.5, y - 0.2]], { fill: BLUE }, true); }
function cellShape(v, x0, x1, y) { v.rect(x0, y - 2.1, x1, y + 2.1, 'new', { fill: '#fff' }); for (let k = 1; k < 4; k++) raw(v, [[x0 + 2.2, y - 2.1 + k * 1.05], [x1 - 2.2, y - 2.1 + k * 1.05]], { c: '#8fb0ea', w: 0.8 }); coupler(v, x0, y, 'x'); coupler(v, x1, y, 'x'); }
function northTo(v, x, y, ang, pt = 15) { const r = v.pt(pt), R = (a, b) => [x + a * Math.cos(ang) - b * Math.sin(ang), y + a * Math.sin(ang) + b * Math.cos(ang)]; v.circle(x, y, r, 'o2'); raw(v, [R(r * 0.86, 0), R(-r * 0.5, r * 0.36), R(-r * 0.22, 0), R(-r * 0.5, -r * 0.36)], { w: 0.6 }, true); raw(v, [R(r * 0.86, 0), R(-r * 0.5, r * 0.36), R(-r * 0.22, 0)], { fill: INK }, true); const n = R(r + v.pt(7), 0); v.text('N', n[0], n[1] - v.pt(4), { cls: 'tb', anchor: 'middle' }); }

function viewPad(P, G, den) {                                          // the pad from above, with the pool at the bottom of the drawing
  const v = new View(den, 'pad'), Q = padLayout(G), { d, H, F, U, K, R, out, run } = Q, L = d.length, W = d.width, z = k => sizeOf(P, k), od = k => odOf(P, k), tr = Q.tr, bg = TINT.deck, hid = (k, o) => Object.assign({ od: od(k), hidden: true, bg }, o);
  box(v, -9, Q.edge, L + 15, 0, bg); raw(v, [[-9, Q.edge], [L + 15, Q.edge]], { c: PAL.rule, w: 0.8 }); v.rect(0, 0, L, W, 'new', { fill: '#fbfcfe' });
  // below the deck
  tube(v, [[out.drain, Q.edge], [out.drain, run.drain], [R.drain, run.drain], [R.drain, tr]], hid('drain', { k: 'S', arrows: [0.45] })); tube(v, [[R.skimmer, Q.edge], [R.skimmer, tr]], hid('skimmer', { k: 'S', arrows: [0.13] })); tube(v, [[R.vacuum, Q.edge], [R.vacuum, tr]], hid('vacuum', { k: 'V', arrows: [0.13] }));
  tube(v, [[R.far, tr], [R.far, run.far], [-9, run.far]], hid('return', { k: 'R', arrows: [0.62] })); tube(v, [[R.jets, tr], [R.jets, run.jets], [-9, run.jets]], hid('jets', { k: 'F', arrows: [0.62] })); tube(v, [[R.bubbler, tr], [R.bubbler, run.bubbler], [out.bubbler, run.bubbler], [out.bubbler, Q.edge]], hid('bubbler', { k: 'F', arrows: [0.2, 0.93] })); tube(v, [[R.house, tr], [R.house, run.house], [out.house, run.house], [out.house, Q.edge]], hid('return', { k: 'R', arrows: [0.2, 0.93] }));
  // above the deck: suction
  tube(v, [[R.skimmer, tr], [R.skimmer, Q.ts]], { k: 'S', od: od('skimmer') }); tube(v, [[R.vacuum, tr], [R.vacuum, Q.ts], [U.s, Q.ts]], { k: 'V', od: od('vacuum') }); tube(v, [[R.drain, tr], [R.drain, Q.ts], [U.s, Q.ts]], { k: 'S', od: od('drain') }); tee(v, R.skimmer, Q.ts, 0, -1, od('skimmer'), 'S', od('drain')); tube(v, [[U.s, Q.ts], [U.s, U.t + 1]], { k: 'S', od: od('drain') });
  // from the pump through the filter and the heater
  tube(v, [[U.s, F.t], [F.s, F.t]], { arrows: [0.42] }); tube(v, [[F.s, F.t], [Q.B, F.t], [Q.hs - 1, Q.ti]], { arrows: [0.5] }); tube(v, [[Q.hs - 1, Q.to], [Q.B, Q.to]], {}); tube(v, [[Q.B, F.t], [Q.B, Q.tc], [Q.C, Q.tc]], {}); tee(v, Q.B, Q.to, -1, 0, 2.375, 'M');
  // back to the pool
  tube(v, [[R.bubbler, Q.th], [R.bubbler, tr]], { k: 'F', od: od('bubbler') }); tube(v, [[Q.C, Q.tc], [Q.C, Q.th], [R.jets, Q.th], [R.jets, tr]], { k: 'F', od: od('jets') }); tee(v, R.bubbler, Q.th, 0, -1, od('bubbler'), 'F', od('jets')); tube(v, [[R.far, Q.th], [R.house, Q.th], [R.house, tr]], { k: 'R', od: od('return') }); tube(v, [[Q.C, Q.tc], [R.far, Q.tc], [R.far, tr]], { k: 'R', od: od('return') }); tee(v, R.far, Q.th, 1, 0, od('return'), 'R', od('return'));
  // the units
  v.rect(H.s, H.t, Q.hs, H.t + H.depth, 'new', { fill: PALE }); v.rect(H.s + 4, H.t + 2, Q.hs - 2, H.t + H.depth - 2, 'new', { fill: '#fff' }); for (let k = 0; k < 8; k++) raw(v, [[H.s + 0.5, H.t + 3 + k * 2.2], [H.s + 3, H.t + 3 + k * 2.2]], { c: BLUE, w: 0.8 }); coupler(v, Q.hs + 1.3, Q.ti, 'x'); coupler(v, Q.hs + 1.3, Q.to, 'x');
  v.text('HEATER', H.s + H.width / 2 + 1, H.t + H.depth / 2 - v.pt(4), { cls: 'tN', size: 13, anchor: 'middle' });
  const r = F.dia / 2; disc(v, F.s, F.t, r, { fill: PALE, w: 1.6 }); disc(v, F.s, F.t, r - 1.6, { w: 0.9 }); coupler(v, F.s + r + 1.2, F.t, 'x'); coupler(v, F.s - r - 1.2, F.t, 'x'); disc(v, F.s, F.t + 4.6, 1.5, { w: 1 }); v.text('FILTER', F.s, F.t - v.pt(6), { cls: 'tN', size: 13, anchor: 'middle' });
  const u0 = U.t, u1 = U.t + U.length, hw = U.width / 2; v.rect(U.s - 3.3, u0 + 17, U.s + 3.3, u1, 'new', { fill: PALE }); v.rect(U.s - 2.6, u0 + 8.6, U.s + 2.6, u0 + 12, 'new', { fill: PALE }); for (let k = 0; k < 5; k++) raw(v, [[U.s - 3.3, u1 - 1.6 - k * 1.5], [U.s + 3.3, u1 - 1.6 - k * 1.5]], { c: '#8fb0ea', w: 0.8 }); v.rect(U.s - hw, u0 + 11.8, U.s + hw, u0 + 18.2, 'new', { fill: PALE }); disc(v, U.s, u0 + 5.4, 4.3, { fill: PALE, w: 1.6 }); disc(v, U.s, u0 + 5.4, 2.7, { w: 0.9 }); disc(v, U.s, F.t, 1.9, { fill: '#bcd3f9', w: 1.2 }); coupler(v, U.s, U.t - 0.7, 'y', od('drain'), 'S', 1.8); v.text('PUMP', U.s + hw + v.pt(9), u0 + 21.5, { cls: 'tN', size: 13, anchor: 'middle', rot: 90 });
  cellShape(v, K.s, K.s + K.length, Q.tc); checkValve(v, (Q.B + K.s) / 2 + 0.6, Q.tc);
  valve(v, U.s, Q.ts, 'A', 3.5, 'S'); valve(v, Q.B, F.t, 'B'); valve(v, Q.C, Q.tc, 'C'); [['jets', 'D', 'F'], ['bubbler', 'E', 'F'], ['far', 'F', 'R'], ['house', 'G', 'R']].forEach(([k, t, c]) => valve(v, R[k], tr, t, 2.8, c)); for (const [k, c] of [['drain', 'S'], ['skimmer', 'S'], ['vacuum', 'V']]) disc(v, R[k], tr, od(k) / 2 + 0.5, { c: LINE[c].c, w: 1.4, fill: LINE[c].tint });
  // gas, clear space, panels
  raw(v, [[-9, W - 5], [H.s - 0.5, W - 5]], { c: INK, w: 1.4, dash: [9, 3, 2, 3] }); raw(v, [[1.4, W - 3.4], [5, W - 6.6], [5, W - 3.4], [1.4, W - 6.6]], { fill: INK }, true); raw(v, [[H.s, H.t], [H.s, H.t - 18], [Q.hs, H.t - 18], [Q.hs, H.t]], { c: INK, w: 0.8, dash: [6, 3] });
  v.text('18" CLEAR', H.s + H.width / 2, H.t - 10, { cls: 'ts', anchor: 'middle' }); v.rect(L + 1, 2, L + 2.5, W - 2, 'new', { fill: '#fff' }); for (const [a, b] of [[4, 15], [18, 24], [27, 33]]) v.rect(L + 2.5, a, L + 8.5, b, 'new', { fill: PALE });
  v.text('SALT CELL', K.s + K.length / 2, Q.tc + v.pt(17), { cls: 'tN', anchor: 'middle' }); v.text('CHECK VALVE', (Q.B + K.s) / 2 + 2, Q.tc - v.pt(24), { cls: 'ts', anchor: 'middle' }); v.text('EQUIPMENT PAD', 57, W - 5.4, { cls: 'ts', anchor: 'middle' }); v.text('DASHED: BELOW THE DECK', 60, Q.edge + 1.7, { cls: 'ts', anchor: 'middle' });
  // where each line goes
  const down = (s, x) => v.text(s, x + v.pt(3.4), Q.edge - v.pt(6), { cls: 'tb', size: 10.5, anchor: 'end', rot: 90 }); down('DRAIN ' + z('drain'), out.drain); down('SKIMMER ' + z('skimmer'), R.skimmer); down('VACUUM ' + z('vacuum'), R.vacuum); down('RETURN ' + z('return'), out.house); down('BUBBLER ' + z('bubbler'), out.bubbler);
  v.text('DECK JETS ' + z('jets'), -9 - v.pt(5), run.jets - v.pt(3.6), { cls: 'tb', size: 10.5, anchor: 'end' }); v.text('RETURN,\nFAR SIDE ' + z('return'), -9 - v.pt(5), run.far + v.pt(2.7), { cls: 'tb', size: 10.5, anchor: 'end' });
  v.text('POOL SIDE. THE WATER IS ' + FMT(d.x0 - G.x1) + ' FROM THE EDGE OF THE PAD', 64, Q.edge - v.pt(40), { cls: 'ts', anchor: 'middle' });
  // setting out
  const yd = W + v.pt(14); [0, H.s + H.width / 2, F.s, U.s, L].forEach((x, i, a) => { if (i) v.dimH(a[i - 1], x, yd, i === 1 || i === 4 ? W : W); }); v.dimH(0, L, yd + v.pt(22), yd); v.dimV(0, W, -9 - v.pt(16), 0);
  v.text('GAS', -4.6, W - 5 + v.pt(5), { cls: 'tb', size: 10.5, anchor: 'middle' }); v.note('PANELS ON A\nRACK, FACING\nTHE HOUSE. 36"\nCLEAR IN FRONT\n(NEC 110.26)', L + 8.5, 24, L + 12, 31, { side: 'r', kind: 'N' }); v.note('UNION AT EVERY\nPORT, SO A UNIT\nCAN COME OUT', U.s + 1.6, U.t - 0.7, L + 12, 7.5, { side: 'r' });
  northTo(v, -19, W + 8, Math.PI);
  return v.svg();
}
function viewPadFront(P, G, den) {                                     // the same pad seen from the pool: north is on the left, as in the plan
  const v = new View(den, 'padf'), Q = padLayout(G), { d, H, F, U, K, R } = Q, L = d.length, conc = v.pat('conc'), hp = H.port, od = k => odOf(P, k), zv = 2.6, below = -11, bl = o => Object.assign({ bg: '#fff' }, o), riser = (x, k, top, o) => { tube(v, [[x, below], [x, -4]], bl(Object.assign({ od: od(k), hidden: true }, o))); tube(v, [[x, -4], [x, top]], bl(Object.assign({ od: od(k) }, o))); };
  soilBand(v, -14, L + 16, -8.2); for (const [a, b] of [[-14, -0.4], [L + 0.4, L + 16]]) v.rect(a, -8, b, -4, 'new', { fill: conc }); v.rect(0, -8, L, 0, 'new', { fill: conc }); breakLine(v, -14, -10, -14, -2); breakLine(v, L + 16, -10, L + 16, -2);
  // behind: filter outlet to valve B, then the heater
  tube(v, [[F.s, F.outlet], [Q.B, F.outlet], [Q.B, hp]], bl({ arrows: [0.42] }));
  v.rect(H.s, 1, Q.hs, H.height - 2.5, 'new', { fill: PALE }); v.rect(H.s - 0.6, H.height - 2.5, Q.hs + 0.6, H.height, 'new', { fill: PALE }); v.rect(H.s + 1.4, 0, H.s + 4, 1, 'newS'); v.rect(Q.hs - 4, 0, Q.hs - 1.4, 1, 'newS'); v.rect(H.s + 6, H.height - 7.2, Q.hs - 6, H.height - 4, 'new', { fill: '#fff' }); for (let k = 0; k < 5; k++) raw(v, [[H.s + 3, 3 + k * 1.5], [Q.hs - 3, 3 + k * 1.5]], { c: '#8fb0ea', w: 0.8 }); v.text('HEATER', H.s + H.width / 2, 13, { cls: 'tN', size: 13, anchor: 'middle' });
  // filter: tank, clamp ring, lid, gauge
  const fr = F.dia / 2, b = fr - 1.9; tube(v, [[U.s, U.port + 6], [U.s, F.inlet], [F.s, F.inlet]], bl({ arrows: [0.62] })); coupler(v, F.s + b + 1.8, F.inlet, 'x'); coupler(v, F.s - b - 1.4, F.outlet, 'x'); v.rect(F.s - b, 0, F.s + b, 20.5, 'new', { fill: PALE }); v.rect(F.s - fr, 20.5, F.s + fr, 23.6, 'new', { fill: '#fff' }); for (let k = 1; k < 10; k++) raw(v, [[F.s - fr + k * F.dia / 10, 20.5], [F.s - fr + k * F.dia / 10, 23.6]], { c: '#8fb0ea', w: 0.8 });
  v.poly([[F.s - b, 23.6], [F.s - b, 26], ...fillet(F.s - b + 3.6, 26, 3.6, 180, 90, 5), ...fillet(F.s + b - 3.6, 26, 3.6, 90, 0, 5), [F.s + b, 23.6]], 'new', true, { fill: PALE }); v.rect(F.s - 1.3, 29.6, F.s + 1.3, 31, 'new', { fill: '#fff' }); disc(v, F.s, F.height, 1.7, { w: 1.2 }); raw(v, [[F.s, F.height], [F.s + 0.9, F.height + 0.8]], { c: BLUE, w: 1 }); v.text('FILTER', F.s, 15.4, { cls: 'tN', size: 13, anchor: 'middle' });
  // pump, seen from the front
  v.rect(U.s - U.width / 2, 0, U.s + U.width / 2, 1.2, 'newS'); v.rect(U.s - U.width / 2 + 0.6, 1.2, U.s + U.width / 2 - 0.6, 12.6, 'new', { fill: PALE }); v.rect(U.s - U.width / 2, 12.6, U.s + U.width / 2, U.height, 'new', { fill: '#fff' });
  // front row: suction header, heater return line, salt cell, risers with their valves
  for (const x of [H.s + 2.7, Q.hs - 2.7, F.s - b + 1, F.s + b - 1, U.s - 3.4, U.s + 3.4]) raw(v, [[x, 0.9], [x, -2.4]], { c: INK, w: 1.8 });
  riser(R.skimmer, 'skimmer', U.port, { k: 'S' }); for (const [k, c] of [['vacuum', 'V'], ['drain', 'S']]) { tube(v, [[R[k], below], [R[k], -4]], bl({ k: c, od: od(k), hidden: true })); tube(v, [[R[k], -4], [R[k], U.port], [U.s, U.port]], bl({ k: c, od: od(k) })); } tee(v, R.skimmer, U.port, 0, -1, od('skimmer'), 'S', od('drain'));
  tube(v, [[Q.hs, hp], [Q.C, hp]], bl({})); coupler(v, Q.hs + 1.3, hp, 'x'); cellShape(v, K.s, K.s + K.length, hp); checkValve(v, (Q.B + K.s) / 2 + 0.6, hp); tube(v, [[R.far, hp], [R.house, hp]], bl({ k: 'R', od: od('return') }));
  for (const [k, t, c, w] of [['jets', 'D', 'jets', 'F'], ['bubbler', 'E', 'bubbler', 'F'], ['far', 'F', 'return', 'R'], ['house', 'G', 'return', 'R']]) { riser(R[k], c, hp, { k: w }); disc(v, R[k], hp, od(c) / 2 + 0.7, { c: LINE[w].c, w: 1.4, fill: LINE[w].tint }); valve(v, R[k], zv, t, 2.8, w); }
  valve(v, Q.B, hp, 'B'); valve(v, Q.C, hp, 'C'); valve(v, U.s, U.port, 'A', 3.5, 'S'); v.rect(99.6, F.inlet + 1.2, 101.4, F.inlet + 3, 'new', { fill: '#fff' }); disc(v, 100.5, F.inlet + 4.2, 1.3, { w: 1.2 }); v.text('PUMP', U.s + 6.4, 14, { cls: 'tN', size: 13 });
  // panels, seen from the side
  v.rect(L + 1, -4, L + 2.5, 50, 'new', { fill: '#fff' }); v.rect(L + 2.5, 20, L + 8.5, 46, 'new', { fill: PALE }); v.text('PANELS', L + 5.5 + v.pt(3.6), 33, { cls: 'tN', anchor: 'middle', rot: 90 });
  // room to work, sizes
  const room = (x, w, z, t) => { raw(v, [[x - w, z + 0.9], [x + w, z + 0.9]], { c: INK, w: 0.8, dash: [6, 3] }); flow(v, [[x, z + 0.9], [x, z + 9]], INK); v.text(t + ' CLEAR\nABOVE IT', x + v.pt(9), z + 6.2, { cls: 'ts' }); };
  room(H.s + H.width / 2, H.width / 2, H.height, '36"'); room(F.s, fr, F.height + 2, '12"'); room(U.s + 2, 8, F.inlet + 5.6, '24"'); v.dimV(0, H.height, H.s - v.pt(20), H.s);
  v.note('(4) ½" × 3" ANCHORS AT THE PUMP,\nAND (4) AT THE FILTER. SEE ' + REF.d4, F.s + b - 1, -1.8, F.s + b - 2.6, -13.6, { side: 'l' }); v.note('THE MAKER\'S ANCHOR BRACKETS', H.s + 2.7, -1.6, 5, -13.6, { side: 'l' }); v.note('AIR RELIEF VALVE\nAT THE HIGH POINT', 100.5, F.inlet + 5.2, 97, 41, { side: 'r' });
  v.text('DECK', L + 13.5, -3, { cls: 'ts', anchor: 'end' }); v.text('NORTH END', -13, 3, { cls: 'ts' }); v.text('HOUSE END', L + 16, 3, { cls: 'ts', anchor: 'end' });
  return v.svg();
}
function viewCurve(P, G) {                                             // the maker's curve redrawn from points in the project file, in sheet inches
  const v = new View(1, 'crv'), M = P.pump || { curves: [] }, D = M.duty || {}, W = 6.9, H = 4.75, qx = 160, hx = 100, X = q => q / qx * W, Y = h => h / hx * H, line = (p, o) => raw(v, p.map(([q, h]) => [X(q), Y(h)]), o), at = (c, q) => { const p = c.points; for (let i = 1; i < p.length; i++) if (q <= p[i][0]) return p[i - 1][1] + (p[i][1] - p[i - 1][1]) * (q - p[i - 1][0]) / (p[i][0] - p[i - 1][0]); return 0; };
  if (M.minFlow) box(v, 0, 0, X(M.minFlow), H, '#eceff4');
  for (let q = 0; q <= qx; q += 20) { raw(v, [[X(q), 0], [X(q), H]], { c: '#d5dbe4', w: 0.6 }); v.text(String(q), X(q), -0.2, { cls: 't', anchor: 'middle' }); } for (let h = 0; h <= hx; h += 20) { raw(v, [[0, Y(h)], [W, Y(h)]], { c: '#d5dbe4', w: 0.6 }); v.text(String(h), -0.09, Y(h) - 0.05, { cls: 't', anchor: 'end' }); }
  raw(v, [[0, H], [0, 0], [W, 0]], { w: 1.2 }); v.text('FLOW, GALLONS PER MINUTE', W / 2, -0.44, { cls: 'ts', anchor: 'middle' }); v.text('HEAD, FEET OF WATER', -0.48, H / 2, { cls: 'ts', anchor: 'middle', rot: 90 });
  for (const c of M.curves) { const on = c.rpm === D.rpm; line(c.points, { c: on ? BLUE : PAL.exist, w: on ? 3 : 1.2 }); v.text(num(c.rpm) + ' RPM', 0.07, Y(c.points[0][1]) + 0.055, { cls: on ? 'tN' : 'ts', size: on ? 10.5 : 9 }); }
  if (D.gpm) { const k = D.head / D.gpm ** 2, s = []; for (let q = 0; q <= 66; q += 3) s.push([q, k * q * q]); line(s, { c: INK, w: 1.2, dash: [6, 3] }); line([[D.gpm, 0], [D.gpm, D.gives]], { c: INK, w: 1 }); const e = s[s.length - 1]; v.text('PIPES AND EQUIPMENT', X(e[0]) - 0.16, Y(e[1]) - 0.17, { cls: 'ts', anchor: 'end' });
    const dot = (h, fill, r = 0.055) => raw(v, fillet(X(D.gpm), Y(h), r, 0, 360, 24), { fill, c: INK, w: 1.4 }, true); dot(D.head, '#fff'); dot(D.select, INK); dot(D.gives, BLUE);
    const kx = X(83), ky = Y(96); let y = ky; v.text('AT ' + D.gpm + ' GPM', kx, y, { cls: 'tb', size: 12 }); for (const [h, f, t] of [[D.gives, BLUE, 'WHAT THE PUMP GIVES AT ' + num(D.rpm) + ' RPM'], [D.select, INK, 'WHAT IT WAS PICKED FOR'], [D.head, '#fff', 'WHAT THE PIPES AND EQUIPMENT TAKE']]) { y -= 0.21; raw(v, fillet(kx + 0.06, y + 0.045, 0.05, 0, 360, 20), { fill: f, c: INK, w: 1.2 }, true); v.text((h % 1 ? h.toFixed(1) : h) + ' FT, ' + t, kx + 0.17, y, { cls: 't' }); } }
  if (M.minFlow) v.text(M.minFlow + ' GPM: LEAST FLOW FOR THE\nHEATER AND THE SALT CELL', X(M.minFlow) + 0.07, Y(74.5), { cls: 't' });
  return v.svg();
}
const tableUnits = P => tableSvg('un', [['Unit', 1.0], ['Make and model', 2.35], ['Rating', 2.45], ['Room to leave', 1.8]], P.units || [], { size: 11.5 });
const tableValves = P => tableSvg('vl', [['Tag', 0.6], ['Kind', 1.0], ['What it does', 5.75]], P.valves || [], { size: 12 });
const tableDuty = P => tableSvg('du', [['Item', 3.9], ['Value', 3.45]], [...((P.pump || {}).loss || []), ...((P.pump || {}).modes || [])], { size: 12 });
function detailAnchor(P, G, den) {                                     // the foot of the pump or of the filter on the pad
  const v = new View(den, 'anc'), W = -13, E = 13, pd = answer(P, 'pad'); soilBand(v, W, E, -8.15); v.rect(W, -8, E, 0, 'new', { fill: v.pat('conc') }); breakLine(v, W, -10, W, 2); breakLine(v, E, -10, E, 2);
  v.poly([[-3.2, 0], [E - 3, 0], [E - 3, 0.75], [0.2, 0.75], [-0.4, 0.75], [-3.2, 0.75]], 'new', true, { fill: PALE }); v.poly([[3, 0.75], [3, 3.6], [E - 3, 3.6], [E - 3, 0.75]], 'new', true, { fill: PALE }); breakLine(v, E - 3, -0.6, E - 3, 4.4); v.text('PUMP OR FILTER', 6.6, 1.8, { cls: 'tN', anchor: 'middle' });
  v.rect(-0.25, -2.1, 0.25, 1.55, 'newS'); v.poly([[-0.25, -2.1], [-0.42, -2.1], [-0.42, -1.2], [-0.25, -0.9]], 'newS'); v.poly([[0.25, -2.1], [0.42, -2.1], [0.42, -1.2], [0.25, -0.9]], 'newS'); v.rect(-0.75, 0.75, 0.75, 0.86, 'newS'); v.rect(-0.5, 0.86, 0.5, 1.3, 'new', { fill: '#fff' });
  v.dimV(-2.1, 0.9, -5, -0.5, { text: '3"' });
  v.note('(N) (4) ½" × 3" EXPANSION\nANCHORS AT EACH UNIT,\nHILTI KWIK BOLT', 0, 1.3, -3.4, 4.6, { side: 'l', kind: 'N' }); v.note(pd ? '(N) PAD: ' + wrap(UP(pd), 22) : 'PAD: THICKNESS,\nSTEEL, AND THE\nANCHORS IN WIND', -9, -5, -9.8, -11, { side: 'r', kind: pd ? 'N' : 'R' });
  v.text('THE HEATER USES ITS MAKER\'S\nANCHOR BRACKETS', 2.4, -10.6, { cls: 't' });
  return v.svg();
}

// ---- the picture: the pad seen from the pool side. x' = back edge toward the pool, y' = north end toward the house
const ROUND = Math.sqrt(1.5);                                          // a ball of radius r shows as a circle of radius 1.22 r in this projection
const flat = (iso, uv, K, color, o = {}) => iso.quad(uv.map(([u, w]) => { const e = u / 0.8660254; return [(K - e) / 2, (K + e) / 2, K / 2 - w]; }), color, Object.assign({ order: 5, stroke: color }, o));   // a shape in the plane of the paper, painted at depth K = x + y
function drum(iso, x, y, r, z0, z1, c, o = {}) {                       // a standing cylinder
  const [u, w] = iso.p(x, y, 0), a = r * 1.2247, b = r * 0.7071, K = o.K == null ? x + y : o.K, N = 10, q = i => { const f = Math.PI * (1 - i / N); return [u + a * Math.cos(f), w + b * Math.sin(f)]; };
  for (let i = 0; i < N; i++) { const [p, s] = [q(i), q(i + 1)], t = (i + 0.5) / N; flat(iso, [[p[0], p[1] - z1], [s[0], s[1] - z1], [s[0], s[1] - z0], [p[0], p[1] - z0]], K, shade(c, -0.24 + 0.42 * Math.sin(Math.PI * Math.min(1, t * 0.92 + 0.02))), { order: o.order || 5 }); }
  const e = Array.from({ length: 28 }, (_, i) => [u + a * Math.cos(i * Math.PI / 14), w + b * Math.sin(i * Math.PI / 14) - z1]); flat(iso, e, K, shade(c, 0.4), { order: o.order || 5, stroke: shade(c, -0.35) });
}
function hose(iso, pts, r, c, o = {}) {                                // a pipe or a lying cylinder through 3D points
  const k = r * ROUND, dot = (p, K) => { const [u, w] = iso.p(...p); flat(iso, Array.from({ length: 20 }, (_, i) => [u + k * Math.cos(i * Math.PI / 10), w + k * Math.sin(i * Math.PI / 10)]), K, c, { order: o.order || 5 }); };
  for (let i = 1; i < pts.length; i++) { const a = pts[i - 1], b = pts[i], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 9)); if (i > 1) dot(a, a[0] + a[1] + 0.01);
    for (let j = 0; j < n; j++) { const m = f => a.map((q, h) => q + (b[h] - q) * f), p = m(j / n), q = m((j + 1) / n), [u0, w0] = iso.p(...p), [u1, w1] = iso.p(...q), L = Math.hypot(u1 - u0, w1 - w0) || 1, up = u1 >= u0 ? 1 : -1, nx = (w1 - w0) / L * up, ny = -(u1 - u0) / L * up, K = (p[0] + p[1] + q[0] + q[1]) / 2;
      for (const [f0, f1, s] of [[1, 0.45, 0.28], [0.45, -0.35, 0], [-0.35, -1, -0.28]]) flat(iso, [[u0 + nx * k * f0, w0 + ny * k * f0], [u1 + nx * k * f0, w1 + ny * k * f0], [u1 + nx * k * f1, w1 + ny * k * f1], [u0 + nx * k * f1, w0 + ny * k * f1]], K, shade(c, s), { order: o.order || 5 }); } }
  if (o.cap) { const e = pts[pts.length - 1], ax = o.cap, q = Array.from({ length: 24 }, (_, i) => { const t = i * Math.PI / 12, h = r * Math.cos(t), g = r * Math.sin(t); return iso.p(...(ax === 'x' ? [e[0], e[1] + h, e[2] + g] : [e[0] + h, e[1], e[2] + g])); }); flat(iso, q, e[0] + e[1] + 0.02, shade(c, 0.22), { order: o.order || 5, stroke: shade(c, -0.35) }); }
}
// o: units, pipes, under ('new' | 'done'), tags
function padScene(P, G, o = {}) {
  const iso = new Iso(o.den || 24, o.id || 'pads'), Q = padLayout(G), { d, H, F, U, K, R } = Q, L = d.length, W = d.width, X = t => W - t, hp = H.port, col = m => m === 'done' ? '#aab4c4' : PAL.newSolid, S = (a, b, c, e, z0, z1, cl, order, x = {}) => iso.solid(a, b, c, e, z0, z1, cl, Object.assign({ order }, x));
  S(-7, W + 26, -10, L + 14, -8, -4, '#dfe3e9', 1, { stroke: '#bcc3cf' }); { const c = o.pad === 'new' ? shade(PAL.newSolid, 0.45) : '#cfd5de'; S(0, W, 0, L, -4, 0, c, 2, { stroke: shade(c, -0.3) }); }
  const below = -4, pr = 1.35, pc = k => o.pipes === 'done' ? '#aab4c4' : LINE[k].solid, sc = pc('S'), mc = pc('M'), fc = pc('F'), rc = pc('R');
  if (o.units) { const c = col(o.units), pale = shade(c, 0.34);
    S(X(H.t + H.depth), X(H.t), H.s, Q.hs, 0, H.height, pale, 5, { stroke: shade(c, -0.25) }); const f = X(H.t) + 0.05, fq = (a, b, z0, z1, cl) => iso.quad([[f, a, z0], [f, b, z0], [f, b, z1], [f, a, z1]], cl, { order: 5.01, stroke: shade(c, -0.25) }); fq(H.s + 6, Q.hs - 6, H.height - 7, H.height - 3, '#fff'); for (let k = 0; k < 4; k++) fq(H.s + 3, Q.hs - 3, 3 + k * 2, 3.7 + k * 2, shade(c, -0.05));
    const x = X(F.t); drum(iso, x, F.s, F.dia / 2 - 1.9, 0, 20.5, pale); drum(iso, x, F.s, F.dia / 2, 20.5, 23.6, c, { K: x + F.s + 0.1 }); drum(iso, x, F.s, F.dia / 2 - 1.9, 23.6, 27, pale, { K: x + F.s + 0.2 }); drum(iso, x, F.s, F.dia / 2 - 5, 27, 29.4, pale, { K: x + F.s + 0.3 }); drum(iso, x, F.s, 1.4, 29.4, F.height, c, { K: x + F.s + 0.4 });
    S(X(U.t + U.length) + 2, X(U.t) - 2, U.s - 4.2, U.s + 4.2, 0, 1.5, shade(c, -0.2), 5); hose(iso, [[X(U.t + U.length), U.s, 7], [X(U.t + 17.5), U.s, 7]], 3.4, pale, { cap: 'x' }); hose(iso, [[X(U.t + 17.5), U.s, 7], [X(U.t + 12), U.s, 7]], 4.5, c, { cap: 'x' }); hose(iso, [[X(U.t + 12), U.s, 7], [X(U.t + 8), U.s, 7]], 2.6, pale); drum(iso, X(U.t + 5.2), U.s, 4.2, 1.5, 12.6, pale, { K: X(U.t + 3) + U.s }); drum(iso, X(U.t + 5.2), U.s, 4.6, 12.6, 14.6, c, { K: X(U.t + 3) + U.s + 0.1 }); }
  if (o.pipes) { const h = (p, c, r = pr) => hose(iso, p, r, c), dn = X(Q.tr), th = X(Q.th), tc = X(Q.tc), ts = X(Q.ts), up = U.port, v3 = (x, y, z, c) => { drum(iso, x, y, 3.1, z - 2.6, z + 2.8, c, { K: x + y + 0.3 }); };
    for (const [s, r, k] of [[R.drain, 1.55, 'S'], [R.skimmer, 1.3, 'S'], [R.vacuum, 1.1, 'V']]) h([[ts, s, up], [dn, s, up], [dn, s, below]], pc(k), r); h([[ts, R.drain, up], [ts, U.s, up]], sc, 1.5); h([[ts, U.s, up], [ts, R.vacuum, up]], pc('V'), 1.1); h([[ts, U.s, up], [X(U.t), U.s, up]], sc, 1.5); v3(ts, U.s, up, sc);
    h([[X(F.t), U.s, 11], [X(F.t), U.s, F.inlet], [X(F.t), F.s + F.dia / 2 - 1.9, F.inlet]], mc); h([[X(F.t), F.s - F.dia / 2 + 1.9, F.outlet], [X(F.t), Q.B, F.outlet], [X(F.t), Q.B, hp], [X(F.t), Q.hs, hp]], mc); h([[X(F.t), Q.B, hp], [X(Q.to), Q.B, hp], [tc, Q.B, hp], [tc, K.s, hp]], mc); h([[tc, K.s + K.length, hp], [tc, Q.C, hp]], mc); h([[X(Q.to), Q.hs, hp], [X(Q.to), Q.B, hp]], mc);
    hose(iso, [[tc, K.s, hp], [tc, K.s + K.length, hp]], 2.3, o.pipes === 'done' ? '#c4ccd8' : '#9cc0f8'); h([[tc, Q.C, hp], [th, Q.C, hp], [th, R.jets, hp], [dn, R.jets, hp], [dn, R.jets, below]], fc); h([[th, R.bubbler, hp], [dn, R.bubbler, hp], [dn, R.bubbler, below]], fc, 1.1); h([[tc, Q.C, hp], [tc, R.far, hp], [th, R.far, hp], [th, R.house, hp], [dn, R.house, hp], [dn, R.house, below]], rc); h([[th, R.far, hp], [dn, R.far, hp], [dn, R.far, below]], rc);
    v3(X(F.t), Q.B, hp, mc); v3(tc, Q.C, hp, mc); for (const k of ['jets', 'bubbler', 'far', 'house']) drum(iso, dn, R[k], 2.5, 0.2, 4.2, 'jets bubbler'.includes(k) ? fc : rc, { K: dn + R[k] + 0.4 }); }
  if (o.tags) { const T = (s, x, y, z) => { const p = iso.p(x, y, z); iso.over.push(`<text class="tb" font-size="${r3(iso.pt(11))}" x="${r3(p[0])}" y="${r3(p[1] + iso.pt(3.8))}" text-anchor="middle">${s}</text>`); }; T('A', X(Q.ts), U.s, U.port + 2.8); T('B', X(F.t), Q.B, hp + 2.8); T('C', X(Q.tc), Q.C, hp + 2.8); [['jets', 'D'], ['bubbler', 'E'], ['far', 'F'], ['house', 'G']].forEach(([k, s]) => T(s, X(Q.tr), R[k], 4.2)); }
  return iso;
}
const EQUIP = {
  picture: (P, G, o) => padScene(P, G, { den: (G.pad.length + 24 + G.pad.width + 33) * 0.866 / 8.0, id: o.id, units: 'new', pipes: 'new', tags: true }),
  labels(P, G, iso) { const Q = padLayout(G), { d, H, F, U, K } = Q, X = t => d.width - t, L = (s, at, dx, dy, o) => { const q = iso.p(...at); iso.label(s, at, q[0] + iso.pt(dx), q[1] + iso.pt(dy), Object.assign({ kind: 'N' }, o)); };
    L('HEATER', [X(H.t + 14), H.s + 8, H.height], -10, -46, { side: 'l' }); L('FILTER', [X(F.t), F.s, F.height], 14, -34, { side: 'r' }); L('PUMP', [X(U.t + 22), U.s, 10.4], 30, -40, { side: 'r' }); L('SALT CELL', [X(Q.tc), K.s + 5, H.port + 2.3], 38, -88, { side: 'r' }); L('FROM THE POOL', [X(Q.tr), Q.R.skimmer, -4], -30, 66, { side: 'l', kind: '' }); L('BACK TO THE POOL', [X(Q.tr), Q.R.bubbler, -4], -40, 84, { side: 'l', kind: '' }); },
  stepPicture: (P, G, s, k) => padScene(P, G, Object.assign({ den: (G.pad.length + 24 + G.pad.width + 33) * 0.866 / 3.05, id: 'eq' + k }, { pour: { pad: 'new' }, set: { units: 'new' }, pipe: { units: 'done', pipes: 'new' }, run: { units: 'done', pipes: 'done' } }[s.pic] || {})).svg(),
  field: { pictureNote: 'Seen from the pool. Letters match the valves', planHeight: 8.55, pictureHeight: 8.05,
    plan: { title: 'Equipment pad plan', den: 12, draw: viewPad }, section: { title: 'The pad seen from the pool', den: 12, draw: viewPadFront }, side: { title: 'Pump curve', den: 1, draw: viewCurve },
    details: [{ title: 'Equipment', den: 1, draw: tableUnits }, { title: 'Valves', den: 1, draw: tableValves }, { title: 'Pump duty', den: 1, draw: tableDuty }, { title: 'Anchor at the pad', den: 4, draw: detailAnchor }] } };
// ================================================================== POOL FITTINGS SHEET
// Where each fitting sits in the walls, and how it is built into the shell. Depths come from geometry.fittings, in inches below the water.
const fitZ = (G, k) => G.zw - (G.g.fittings || {})[k];                 // level of a fitting: 'inlet', 'light' (top of the lens), 'vacuum', 'filler'
function wallRow(v, G, dy, u0, u1, floor, name, ends, k = 8) {                // one wall seen from the water. floor = [[u, z]...] from left to right
  const z = q => q.map(([a, b]) => [a, b + dy]); v.poly(z([[u0, 0], ...floor, [u1, 0]]), 'new', true, { fill: '#f1f6fe' }); box(v, u0, dy + G.zw, u1, dy, '#fff'); for (let x = u0 + 6; x < u1; x += 6) raw(v, z([[x, 0], [x, G.zw]]), { c: '#c5d6f3', w: 0.5 }); raw(v, z([[u0, G.zw / 2], [u1, G.zw / 2]]), { c: '#c5d6f3', w: 0.5 });
  raw(v, z([[u0, G.zw], [u1, G.zw]]), { c: BLUE, w: 1.4 }); raw(v, z([[u0, 0], ...floor, [u1, 0]]), { c: BLUE, w: 1.6 }); raw(v, z([[u0 - k, 0], [u1 + k, 0]]), { c: INK, w: 1.6 });
  v.text(name, u0 - k, dy + v.pt(22), { cls: 'th', size: 14 }); v.text(ends[0], u0 + 5, dy + v.pt(5), { cls: 'ts' }); v.text(ends[1], u1 - 5, dy + v.pt(5), { cls: 'ts', anchor: 'end' });
}
const mark = (v, s, x, y, a = 'middle') => v.text(s, x, y, { cls: 'tb', size: 12, anchor: a });
function inletFace(v, x, y) { const c = LINE.R.c; disc(v, x, y, 2, { fill: c, c, w: 0.5 }); disc(v, x, y, 0.7, { c, w: 0.6 }); }
function viewWalls(P, G, den) {
  const v = new View(den, 'walls'), { F } = pipeRuns(G), zi = fitZ(G, 'inlet'), zl = fitZ(G, 'light'), zv = fitZ(G, 'vacuum'), rl = 2.6, L = G.x1 - G.x0, a = x => G.x1 - x, r = G.p.radius, B = -86;
  // house side, looking south: the deep end is on the left
  wallRow(v, G, 0, 0, L, [[0, G.zseat], [G.p.seat, G.zseat], [G.p.seat, G.zd], [a(G.xd), G.zd], [a(G.xs), G.zs], ...fillet(L - r, G.zs + r, r, 270, 360)], 'HOUSE SIDE, LOOKING SOUTH', ['DEEP END', 'SHALLOW END']);
  box(v, a(G.lx1), G.zl, L, G.zw, TINT.ledge); raw(v, [[a(G.lx1), 0], [a(G.lx1), G.zl], [L, G.zl]], { c: BLUE, w: 1.2 }); raw(v, [[a(G.st.x1), G.zs], [a(G.st.x1), G.st.z1], [a(G.st.x0), G.st.z1], [a(G.st.x0), G.zs]], { c: BLUE, w: 0.9 }); raw(v, [[a(G.st.x1), G.st.z2], [a(G.st.x0), G.st.z2]], { c: BLUE, w: 0.9 });
  v.text('TANNING LEDGE BEYOND', (a(G.lx1) + L) / 2, G.zl + v.pt(5), { cls: 'ts', anchor: 'middle' }); v.text('STEPS', (a(G.st.x0) + a(G.st.x1)) / 2, G.st.z2 - 7, { cls: 'ts', anchor: 'middle' }); v.text('SEAT', 6, G.zseat - 8, { cls: 'ts', anchor: 'middle' });
  const sk = a(F.SK[0]); raw(v, [[sk - 4, G.zw - 3.6], [sk + 4, G.zw - 3.6], [sk + 4, G.zw + 3.4], [sk - 4, G.zw + 3.4]], { fill: '#fff', c: LINE.S.c, w: 1.8 }, true); raw(v, [[sk - 4, G.zw], [sk + 4, G.zw]], { c: BLUE, w: 1.4 }); disc(v, a(F.V[0]), zv, 1.9, { c: LINE.V.c, w: 2 }); for (const k of ['L1', 'L2']) { disc(v, a(F[k][0]), zl - rl, rl, { c: LINE.E.c, w: 1.8 }); disc(v, a(F[k][0]), zl - rl, 1.5, { c: LINE.E.c, w: 0.8 }); } inletFace(v, a(F.W1[0]), zi);
  mark(v, 'SK-1', sk, G.zw - 3.6 - v.pt(13)); mark(v, 'V-1', a(F.V[0]), zv - 1.9 - v.pt(13)); mark(v, 'L-2', a(F.L2[0]) - 0.5, zl - 2 * rl - v.pt(13)); mark(v, 'L-1', a(F.L1[0]), zl - 2 * rl - v.pt(13)); mark(v, 'WI-1', a(F.W1[0]), zi - 2 - v.pt(13));
  const dl = (z, x, t) => v.dimV(z, G.zw, x, x, t ? { text: t } : {}); dl(zi, a(F.W1[0]) + 10); dl(zl, a(F.L1[0]) + 11); v.dimV(zv, G.zw, a(F.V[0]) + 12, a(F.V[0]) + 2.4);
  const cuts = (dy, xs, y0) => xs.forEach((x, i) => { if (i) v.dimH(xs[i - 1], x, dy + y0, dy + y0 + 6); }); cuts(0, [0, sk, a(F.L2[0]), a(F.V[0]), a(F.W1[0]), a(F.L1[0]), L], G.zd - 9);
  // far side, looking north: the shallow end is on the left
  const b = x => x - G.x0; wallRow(v, G, B, 0, L, [...fillet(r, G.zs + r, r, 180, 270), [b(G.xs), G.zs], [b(G.xd), G.zd], [L - G.p.seat, G.zd], [L - G.p.seat, G.zseat], [L, G.zseat]], 'FAR SIDE, LOOKING NORTH', ['SHALLOW END', 'DEEP END']);
  for (const [k, m] of [['W2', 'WI-2'], ['W3', 'WI-3']]) { inletFace(v, b(F[k][0]), B + zi); mark(v, m, b(F[k][0]), B + zi - 2 - v.pt(13)); } v.dimV(B + zi, B + G.zw, b(F.W2[0]) + 10, b(F.W2[0]) + 10); v.dimV(B + zi, B + G.zw, b(F.W3[0]) + 10, b(F.W3[0]) + 10);
  for (const [k, m] of [['J1', 'DJ-1'], ['J2', 'DJ-2']]) { const x = b(F[k][0]); box(v, x - 1.8, B, x + 1.8, B + 1.4, LINE.F.c); mark(v, m, x + 4, B + v.pt(4), 'start'); } cuts(B, [0, b(F.W2[0]), b(F.W3[0]), L], G.zd - 9); v.text('SEAT', L - 6, B + G.zseat - 8, { cls: 'ts', anchor: 'middle' });
  return v.svg();
}
// a wall cut through, water on the left. z0 = how far down it is drawn, thick: wall thickness below the bond beam
function wallCut(v, G, X, z0, o = {}) {
  const { p, sh, cp } = G, w = o.thick || sh, x = q => q.map(([a, b]) => [X + a, b]), E = o.east || 24; soilBand(v, X + cp + 0.6, X + E, -G.dk.thick - 0.1); v.rect(X + cp + 0.5, -G.dk.thick, X + E, 0, 'new', { fill: v.pat('conc') }); breakLine(v, X + E, -G.dk.thick - 1.6, X + E, 1.6);
  box(v, X - (o.west || 14), z0, X, G.zw, TINT.water); raw(v, [[X - (o.west || 14), G.zw], [X, G.zw]], { c: BLUE, w: 1.2 }); v.poly(x(o.shape || [[0, 0], [cp, 0], [cp, -p.beam / 2], [w, -p.beam], [w, z0], [0, z0]]), 'new', true, { fill: v.pat('conc') }); breakLine(v, X - 2, z0, X + w + 2, z0); raw(v, x([[0, 0], [0, z0]]), { c: BLUE, w: 2.4 });
}
const collar = (v, x, z, od, along = 'x') => along === 'x' ? v.rect(x - 0.4, z - od / 2 - 1.7, x + 0.4, z + od / 2 + 1.7, 'newS') : v.rect(x - od / 2 - 1.7, z - 0.4, x + od / 2 + 1.7, z + 0.4, 'newS');   // water stop glued around the pipe
function viewSmall(P, G, den) {                                        // wall inlet, vacuum fitting and light, side by side
  const v = new View(den, 'small'), sh = G.sh, zi = fitZ(G, 'inlet'), zv = fitZ(G, 'vacuum'), zl = fitZ(G, 'light'), z0 = -36, X = [0, 34, 68], name = (s, t, x) => { v.text(s, x, z0 - v.pt(19), { cls: 'th', size: 14, anchor: 'middle' }); v.text(t, x, z0 - v.pt(32), { cls: 'ts', anchor: 'middle' }); };
  // wall inlet
  let x = X[0]; wallCut(v, G, x, z0, { east: 17, west: 12 }); tube(v, [[x, zi], [x + 17, zi]], { od: 1.9, k: 'R', arrows: [], bg: '#fff' }); raw(v, [[x + 12.5, zi], [x + 15, zi + 0.7], [x + 15, zi - 0.7]], { fill: LINE.R.c }, true); v.rect(x, zi - 1.25, x + 2.4, zi + 1.25, 'new', { fill: '#fff' }); collar(v, x + sh / 2 + 0.6, zi, 1.9); v.rect(x - 0.7, zi - 1.9, x, zi + 1.9, 'newS'); box(v, x - 0.75, zi - 0.38, x + 0.5, zi + 0.38, '#fff'); breakLine(v, x + 17, zi - 2.2, x + 17, zi + 2.2);
  v.dimV(zi, G.zw, x - 5, x - 1); v.note('(N) WALL INLET,\n¾" OPENING,\n1½" MIP THREAD', x - 0.6, zi - 1.2, x - 2.4, zi - 6.5, { side: 'l', kind: 'N' }); v.note('SOCKET FLUSH WITH\nTHE SHOTCRETE', x + 1.6, zi + 1.3, x + sh + 1.6, zi + 9, { side: 'r' }); v.note('PVC COLLAR', x + sh / 2 + 0.6, zi - 2.6, x + sh + 1.6, zi - 6, { side: 'r' }); v.text('1½" LINE', x + 13, zi - 3, { cls: 't', anchor: 'middle' }); name('WALL INLET', 'WI-1 TO WI-4', x + 2.5);
  // vacuum fitting
  x = X[1]; wallCut(v, G, x, z0, { east: 17, west: 12 }); tube(v, [[x, zv], [x + 13.4, zv], [x + 13.4, -27], [x + 17, -27]], { od: 1.9, k: 'V', bg: '#fff' }); raw(v, [[x + 13.4, -21.4], [x + 12.7, -18.9], [x + 14.1, -18.9]], { fill: LINE.V.c }, true); v.rect(x, zv - 1.25, x + 2.4, zv + 1.25, 'new', { fill: '#fff' }); collar(v, x + 5, zv, 1.9); v.rect(x - 0.9, zv - 2, x, zv + 2, 'newS'); raw(v, [[x - 0.9, zv + 1.7], [x - 3.6, zv + 3.6]], { c: BLUE, w: 3 }); breakLine(v, x + 17, -29.2, x + 17, -24.8);
  v.dimV(zv, G.zw, x - 5.6, x - 1.2); v.note('(N) VACUUM\nFITTING. COVER\nCLOSES AND\nLATCHES ITSELF', x - 2.4, zv + 2.7, x - 2.6, zv - 7.5, { side: 'l', kind: 'N', mark: 'none' }); v.note('PVC COLLAR', x + 5, zv - 2.6, x + 8.3, zv - 8, { side: 'l' }); v.text('1½" LINE\nTO THE\nPUMP', x + 15.4, -17.6, { cls: 't' }); name('VACUUM FITTING', 'V-1', x + 2.5);
  // light
  x = X[2]; const zc = zl - 2.6, jx = x + 26; wallCut(v, G, x, z0, { east: 31, west: 12 }); raw(v, [[x + 12.6, zc], [x + 16.6, zc], [x + 16.6, -9], [jx, -9], [jx, 5]], { c: '#fff', w: 7 }); tube(v, [[x + 12.6, zc], [x + 16.6, zc], [x + 16.6, -9], [jx, -9], [jx, 6]], { od: 1.315, k: 'E', bg: '#fff', r: 2.4 }); v.rect(x, zc - 1.2, x + 12, zc + 1.2, 'new', { fill: '#fff' }); v.poly([[x + 12, zc - 1.2], [x + 14.4, zc - 0.75], [x + 14.4, zc + 0.75], [x + 12, zc + 1.2]], 'new', true, { fill: '#fff' }); collar(v, x + sh / 2 + 0.6, zc, 2.4); v.rect(x + 0.4, zc - 0.85, x + 6.4, zc + 0.85, 'newS'); raw(v, [[x + 6.4, zc], [x + 12.4, zc]], { c: BLUE, w: 1.4 }); v.poly([[x, zc - 2.6], ...fillet(x + 0.2, zc, 2.6, 270, 90, 10), [x, zc + 2.6]], 'new', true, { fill: '#fff' });
  v.rect(jx - 2.6, 6, jx + 2.6, 10.4, 'new', { fill: '#fff' }); raw(v, [[jx - 2.6, 6], [jx + 2.6, 10.4]], { c: BLUE, w: 0.9 }); raw(v, [[jx - 2.6, 10.4], [jx + 2.6, 6]], { c: BLUE, w: 0.9 }); breakLine(v, x + 21.3, -11, x + 21.3, -7);
  v.dimV(zl, G.zw, x - 5.6, x - 3); v.dimV(G.zw, 6, x + 20.6, x + 20.6); raw(v, [[x, G.zw], [x + 21.4, G.zw]], { c: BLUE, w: 0.8, dash: [4, 3] }); v.note('(N) NICHELESS\nLIGHT, 12 V,\n15 W', x - 1.8, zc - 1.6, x - 3, zc - 5.2, { side: 'l', kind: 'N' }); v.note('2" PIPE, 12" LONG, THEN A\n2" TO 1" REDUCER', x + 10, zc - 1.2, x + 12, zc - 5.4, { side: 'r' }); v.text('1" CONDUIT', x + 18.4, -17, { cls: 't' }); v.note('JUNCTION BOX, ' + FMT(48) + '\nOR MORE FROM THE\nPOOL (680.24)', jx - 2.6, 9.4, jx - 6, 12.4, { side: 'l' }); v.note('PVC COLLAR', x + sh / 2 + 0.6, zc + 2.8, x + sh - 0.8, zc + 7.6, { side: 'r' }); name('LIGHT', 'L-1 AND L-2', x + 8);
  return v.svg();
}
function viewSkimmer(P, G, den) {                                      // the shell thickens around the skimmer body
  const v = new View(den, 'skm'), sh = G.sh, zb = -21, z0 = -42, W = 20; wallCut(v, G, 0, z0, { east: 33, west: 15, shape: [[0, 0], [W, 0], [W, -25], [sh, -36], [sh, z0], [0, z0]] }); v.rect(W + 0.5, -G.dk.thick, 33, 0, 'new', { fill: v.pat('conc') });
  tube(v, [[10.5, zb], [10.5, -27.5], [33, -27.5]], { od: odOf(P, 'skimmer'), k: 'S', bg: '#fff', arrows: [0.72] }); collar(v, 10.5, zb - 2.4, 2.375, 'y'); breakLine(v, 33, -30, 33, -25);
  v.poly([[0, -2.4], [5.4, -2.4], [5.4, -0.8], [15.8, -0.8], [15.2, -14], [14.2, zb], [6.8, zb], [5.9, -14], [5.7, -9.6], [0, -9.6]], 'new', true, { fill: '#fff' }); v.rect(5, -0.8, 16.2, 0, 'newS'); box(v, 0.2, -9.4, 6.3, G.zw, TINT.water); v.poly([[5.9, G.zw], [15.5, G.zw], [14.4, -20.4], [6.9, -20.4], [6.1, -14]], 'newF', true, { fill: TINT.water });
  v.poly([[6.7, -11], [14.8, -11], [13.9, -18.4], [7.5, -18.4]], 'new', true, { fill: '#fff' }); hatch(v, 7.5, -18.4, 13.9, -11, BLUE, 4.5); raw(v, [[8, -11], [10.75, -6.6], [13.5, -11]], { c: BLUE, w: 1 }); raw(v, [[1.7, -9.4], [2.5, G.zw + 0.7]], { c: BLUE, w: 2.4 });
  v.dimV(G.zw, 0, -7, -0.6); v.note('(N) SKIMMER FOR\nSHOTCRETE POOLS,\nWHITE ABS, 2" PORTS', 6.4, -15, -2, -17, { side: 'l', kind: 'N', mark: 'none' }); v.note('WATER LINE HALFWAY\nUP THE MOUTH', 0.4, -7.6, -2, -10.4, { side: 'l' }); v.note('LID FLUSH WITH\nTHE DECK', 13, 0, 17, 5, { side: 'r' }); v.note('BASKET', 13.6, -14.6, W + 3, -11.4, { side: 'r' }); v.note('PVC COLLAR', 12.8, zb - 2.4, W + 3, -21, { side: 'r' }); v.text('2" LINE TO THE PUMP', 15, -32.4, { cls: 't' }); v.note('THE SHELL THICKENS\nAROUND THE SKIMMER', 12.4, -31.2, 14, -38.6, { side: 'r' });
  return v.svg();
}
function detailBubbler(P, G, den) {                                    // along the ledge, with the end wall on the left
  const v = new View(den, 'bub'), sh = G.sh, cp = G.cp, zl = G.zl, x1 = 48, bx = 30, zs = zl - sh, jx = -21, conc = v.pat('conc'); soilBand(v, -29, -cp - 0.6, -4.1); v.rect(-29, -4, -cp - 0.5, 0, 'new', { fill: conc }); breakLine(v, -29, -6, -29, 2);
  box(v, 0, zl, x1, G.zw, TINT.water); raw(v, [[0, G.zw], [x1, G.zw]], { c: BLUE, w: 1.2 }); v.poly([[-cp, 0], [0, 0], [0, zl + 6], ...fillet(6, zl + 6, 6, 180, 270), [x1, zl], [x1, zs], [-cp, zs]], 'new', true, { fill: conc }); breakLine(v, x1, zs - 2, x1, zl + 2); gravelLine(v, [[-cp + 2, zs - 1.7], [x1 - 1, zs - 1.7]]);
  const zp = zs - 8; tube(v, [[bx - 1.6, zl], [bx - 1.6, zp], [x1, zp]], { od: 1.9, k: 'F', bg: '#fff' }); raw(v, [[bx + 7, zp], [bx + 9.6, zp + 0.8], [bx + 9.6, zp - 0.8]], { fill: LINE.F.c }, true); tube(v, [[bx + 1.8, zl], [bx + 1.8, zs - 4], [bx - 6, zs - 4], [bx - 6, zp - 3.4], [jx, zp - 3.4], [jx, 6]], { od: 1.315, k: 'E', bg: '#fff', r: 2 }); breakLine(v, x1, zp - 2.4, x1, zp + 2.4);
  collar(v, bx - 1.6, zl - 4, 1.9, 'y'); v.rect(bx - 4.4, zl, bx + 4.4, zl + 0.9, 'newS'); v.rect(bx - 2.2, zl + 0.9, bx + 2.2, zl + 1.9, 'new', { fill: '#fff' }); for (const [k, h] of [[-1.5, 5], [-0.5, 7.5], [0.5, 7.5], [1.5, 5]]) raw(v, [[bx + k * 0.7, zl + 2], [bx + k * 1.3, G.zw + h]], { c: LINE.F.c, w: 1.2, dash: [3, 2] });
  v.rect(jx - 2.6, 6, jx + 2.6, 10.4, 'new', { fill: '#fff' }); raw(v, [[jx - 2.6, 6], [jx + 2.6, 10.4]], { c: BLUE, w: 0.9 }); raw(v, [[jx - 2.6, 10.4], [jx + 2.6, 6]], { c: BLUE, w: 0.9 }); raw(v, [[jx - 7, G.zw], [0, G.zw]], { c: BLUE, w: 0.8, dash: [4, 3] }); v.dimV(G.zw, 6, jx - 5, jx - 5); v.dimV(zl, G.zw, 12, 12);
  v.note('(N) BUBBLER WITH A\nCOLOR LED LIGHT', bx + 3.6, zl + 0.5, bx + 7, 6, { side: 'r', kind: 'N' }); v.note('JUNCTION BOX, ' + FMT(48) + ' OR MORE\nFROM THE POOL (680.24)', jx + 2.6, 9.4, jx + 6, 11.6, { side: 'r' }); v.text('1½" WATER LINE', bx + 1.6, zp - 4.6, { cls: 't' }); v.text('1" CONDUIT', jx + 3, zp - 3.4 + v.pt(8), { cls: 't' }); v.note('PVC COLLAR', bx - 3.6, zl - 4, bx - 9, zs - 4.4, { side: 'l' }); v.text('LEDGE', 20, zl - 5, { cls: 'ts', anchor: 'middle' });
  return v.svg();
}
function detailFiller(P, G, den) {                                     // automatic filler in the shallow end wall
  const v = new View(den, 'afl'), zf = fitZ(G, 'filler'), z0 = -35, w = 12, xp = 6.6; wallCut(v, G, 0, z0, { east: 27, west: 15, shape: [[0, 0], [w, 0], [w, -29], [G.sh, -33], [G.sh, z0], [0, z0]] });
  tube(v, [[xp, -4], [xp, zf], [0, zf]], { od: 2.375, k: 'W', bg: '#fff' }); box(v, xp - 0.95, zf + 1.2, xp + 0.95, G.zw, TINT.water); v.rect(0, zf - 1.7, 1.8, zf + 1.7, 'new', { fill: '#fff' }); v.rect(-0.8, zf - 2.2, 0, zf + 2.2, 'newS'); collar(v, 3.6, zf, 2.375); v.rect(xp - 3.6, -5, xp + 3.6, 0, 'new', { fill: '#fff' }); v.rect(xp - 4, -0.7, xp + 4, 0, 'newS'); v.rect(xp - 1.4, -3.4, xp + 1.4, -1.2, 'new', { fill: PALE }); for (const k of [-0.6, 0, 0.6]) raw(v, [[xp + k, -3.4], [xp + k, k ? -9 : -10.4]], { c: INK, w: 1.2 });
  tube(v, [[27, -9.4], [xp + 1.2, -9.4]], { od: 1.05, k: 'W', bg: '#fff' }); raw(v, [[17.4, -9.4], [19.6, -8.9], [19.6, -9.9]], { fill: LINE.W.c }, true); tube(v, [[xp + 1.2, -5.8], [27, -5.8]], { od: 1.05, k: 'W', bg: '#fff' }); raw(v, [[22, -5.8], [19.8, -5.3], [19.8, -6.3]], { fill: LINE.W.c }, true); raw(v, [[xp + 3.6, -2.6], [27, -2.6]], { c: '#fff', w: 5 }); raw(v, [[xp + 3.6, -2.6], [27, -2.6]], { c: LINE.E.c, w: 1.5, dash: [3, 2.4] }); breakLine(v, 27, -12, 27, 2);
  v.dimV(zf, G.zw, -6, -1); v.note('(N) INLET', -0.6, zf - 1, -2.4, zf - 4.6, { side: 'l', kind: 'N' }); v.note('(N) SENSOR HOUSING,\nLID FLUSH WITH THE DECK', xp - 1, -0.3, 0, 4.2, { side: 'l', kind: 'N' }); v.note('PROBE READS THE\nWATER LEVEL', xp + 0.4, -8.6, w + 3, -13.4, { side: 'r' }); v.note('2" PVC PIPE', xp + 1.2, -18, w + 3, -18, { side: 'r' }); v.text('CONDUIT TO THE CONTROLS', 29, -2.6 - v.pt(3.4), { cls: 't' }); v.text('¾" OVERFLOW', 29, -5.8 - v.pt(3.4), { cls: 't' }); v.text('¾" FILL, WITH A\nBACKFLOW PREVENTER', 29, -9.4 - v.pt(3.4), { cls: 't' }); v.note('THE SHELL THICKENS\nAROUND THE PIPE', w - 0.8, -27, w + 3, -25.4, { side: 'r' });
  return v.svg();
}
function detailEndWall(P, G, den) {                                    // shallow end, looking west: the house is on the left
  const v = new View(den, 'endw'), { F } = pipeRuns(G), zi = fitZ(G, 'inlet'), zf = fitZ(G, 'filler'), u = y => y - G.yl, L = G.y1 - G.yl, b = u(G.y0), r = G.p.radius; wallRow(v, G, 0, 0, L, [[0, G.zl], [b, G.zl], [b, G.zs], ...fillet(L - r, G.zs + r, r, 270, 360)], 'SHALLOW END, LOOKING WEST', ['HOUSE SIDE', 'FAR SIDE'], 4);
  v.text('LEDGE', b / 2, G.zl + v.pt(4), { cls: 'ts', anchor: 'middle' }); inletFace(v, u(F.W4[1]), zi); mark(v, 'WI-4', u(F.W4[1]), zi - 2 - v.pt(13)); const x = u(F.AF[1]); disc(v, x, zf, 2.4, { c: LINE.W.c, w: 1.8 }); raw(v, [[x - 1.6, zf], [x + 1.6, zf]], { c: LINE.W.c, w: 1 }); mark(v, 'AF-1', x, zf - 2.4 - v.pt(13)); v.dimV(zi, G.zw, u(F.W4[1]) + 9, u(F.W4[1]) + 9); v.dimV(zf, G.zw, x + 9, x + 9);
  [0, b, x, u(F.W4[1]), L].forEach((q, i, a) => { if (i) v.dimH(a[i - 1], q, G.zs - 9, G.zs - 3); });
  return v.svg();
}
const tableFittings = P => tableSvg('ft', [['Mark', 1.15], ['Fitting', 2.85], ['Line', 1.65], ['Where', 1.95]], P.fittings || [], { size: 11.5 });

// marks on the inside faces of the pool, drawn over a pool scene
function fitScene(iso, P, G, o = {}) {
  const { F } = pipeRuns(G), c = k => o.color || LINE[k].solid, zi = fitZ(G, 'inlet'), zl = fitZ(G, 'light') - 2.6, zv = fitZ(G, 'vacuum'), Q = (q, cl, order = 3.3) => iso.quad(q, cl, { order, stroke: shade(cl, -0.4) }), ring = (f, r, cl, or) => Q(Array.from({ length: 20 }, (_, i) => f(r * Math.cos(i * Math.PI / 10), r * Math.sin(i * Math.PI / 10))), cl, or);
  const S = (x, z, r, cl) => ring((a, b) => [x + a, G.y0 + 0.3, z + b], r, cl), W = (y, z, r, cl) => ring((a, b) => [G.x0 + 0.3, y + a, z + b], r, cl), T = (x, y, z, r, cl, or) => ring((a, b) => [x + a, y + b, z], r, cl, or);
  const k = o.k || 1.5; S(F.W1[0], zi, 2.2 * k, c('R')); S(F.V[0], zv, 2.2 * k, c('V')); for (const n of ['L1', 'L2']) S(F[n][0], zl, 3 * k, '#ffd166'); Q([[F.SK[0] - 5, G.y0 + 0.3, G.zw - 4], [F.SK[0] + 5, G.y0 + 0.3, G.zw - 4], [F.SK[0] + 5, G.y0 + 0.3, G.zw + 3.4], [F.SK[0] - 5, G.y0 + 0.3, G.zw + 3.4]], c('S'));
  W(F.W4[1], zi, 2.2 * k, c('R')); W(F.AF[1], fitZ(G, 'filler'), 2.4 * k, c('W')); T(F.WB[0], F.WB[1], G.zl + 0.5, 4 * k, c('F'), 3.3); Q([[F.MD[0] - 11, F.MD[1] - 4, G.zd + 0.5], [F.MD[0] + 11, F.MD[1] - 4, G.zd + 0.5], [F.MD[0] + 11, F.MD[1] + 4, G.zd + 0.5], [F.MD[0] - 11, F.MD[1] + 4, G.zd + 0.5]], c('S'));
  if (o.deck) for (const n of ['J1', 'J2']) T(F[n][0], F[n][1], 0.3, 2.6 * k, c('F'), 4.7); return F;
}
const FITTINGS = {
  picture: (P, G, o) => { const w = { x0: G.dk.west - 10, x1: G.x1 + G.cp + 50, y0: G.yc - 46, y1: G.y1 + G.cp + 50 }, iso = poolScene(P, G, Object.assign({ den: sceneDen(G, w, 8.1), water: false, coping: 'done', deck: 'done' }, w, { id: o.id })); fitScene(iso, P, G, { deck: true }); return iso; },
  labels(P, G, iso) { const { F } = pipeRuns(G), zi = fitZ(G, 'inlet'), zl = fitZ(G, 'light') - 2.6, L = (s, at, dx, dy, side) => { const q = iso.p(...at); iso.label(s, at, q[0] + iso.pt(dx), q[1] + iso.pt(dy), { side, kind: 'N' }); };
    L('SK-1', [F.SK[0], G.y0, G.zw], -26, -52, 'l'); L('L-2', [F.L2[0], G.y0, zl], -44, -92, 'l'); L('V-1', [F.V[0], G.y0, fitZ(G, 'vacuum')], -40, -100, 'l'); L('WI-1', [F.W1[0], G.y0, zi], -46, -132, 'l'); L('L-1', [F.L1[0], G.y0, zl], -40, -152, 'l'); L('WB-1', [F.WB[0], F.WB[1], G.zl], -36, -96, 'l'); L('AF-1', [G.x0, F.AF[1], fitZ(G, 'filler')], 34, -92, 'r'); L('WI-4', [G.x0, F.W4[1], zi], 44, -74, 'r'); L('DJ-1', [...F.J1, 0], 30, 34, 'r'); L('DJ-2', [...F.J2, 0], 30, 34, 'r');
    for (const [k, s] of [['W2', 'WI-2, IN\nTHIS WALL'], ['W3', 'WI-3, IN\nTHIS WALL']]) L(s, [F[k][0], G.y1 + 3, 1.5], k === 'W2' ? 24 : 40, k === 'W2' ? 4 : 74, 'r'); },
  stepPicture: (P, G, s, k) => { const w = { x0: G.x0 - 52, x1: G.x1 + 52, y0: G.yc - 32, y1: G.y1 + 46 }, m = { set: { pit: 'steel' }, test: { pit: 'done' }, shoot: { pit: 'done', shellAs: 'new' }, trim: { pit: 'done', coping: 'done', deck: 'done', water: true } }[s.pic] || {}, iso = poolScene(P, G, Object.assign({ den: sceneDen(G, w, 3.05), id: 'fs' + k }, w, m)); fitScene(iso, P, G, { k: 2, color: s.pic === 'shoot' ? PAL.hold : '' }); if (s.pic === 'test') for (const r of pipeRuns(G, null, true).R) if ('SVRF'.includes(r[0])) runSegs(iso, r, 2); return iso.svg(); },
  field: { pictureNote: 'Drawn empty. The near wall hides the main drain', planHeight: 7.75, pictureHeight: 8.3,
    plan: { title: 'The long walls, seen from the water', den: 24, draw: viewWalls }, section: { title: 'Wall inlet, vacuum fitting and light', den: 8, draw: viewSmall }, side: { title: 'Skimmer', den: 8, draw: viewSkimmer },
    details: [{ title: 'Bubbler on the ledge', den: 12, draw: detailBubbler }, { title: 'Automatic filler', den: 8, draw: detailFiller }, { title: 'The shallow end wall', den: 24, draw: detailEndWall }, { title: 'Fittings', den: 1, draw: tableFittings }] } };

// ================================================================== ELECTRICAL SHEET
function offsetWater(G, d) {                                            // the line at distance d from the water, all the way around
  const { x0, x1, lx1, yl, y0, y1 } = G, k = lx1 + d, s = y0 - d, q = [...fillet(x0, y1, d, 180, 90), ...fillet(x1, y1, d, 90, 0), ...fillet(x1, y0, d, 0, -90)];
  if (s >= yl) q.push([k, s], ...fillet(lx1, yl, d, 0, -90)); else { const a = Math.asin((s - yl) / d) * 180 / Math.PI; q.push(...fillet(lx1, yl, d, a, -90)); }
  return [...q, ...fillet(x0, yl, d, 270, 180)];
}
const toWater = (G, x, y) => [[G.x0, G.x1, G.y0, G.y1], [G.x0, G.lx1, G.yl, G.y0]].map(([a, b, c, e]) => { const px = Math.min(Math.max(x, a), b), py = Math.min(Math.max(y, c), e); return [px, py, Math.hypot(x - px, y - py)]; }).sort((m, n) => m[2] - n[2])[0];   // the nearest point of the water and how far it is
const nearWater = (G, x, y) => toWater(G, x, y)[2];
function viewBonding(P, G, den) {
  const v = new View(den, 'bond'), { dk, h, pad: d } = G, rx = h.recept, S = 46, mid = (G.x0 + G.x1) / 2, ym = (G.y0 + G.y1) / 2; basePlan(v, P, G, { south: S, west: dk.west - 26, east: dk.east + 30, pool: false, cageW: 1.2, fenceW: 2 });
  raw(v, offsetWater(G, 36), { fill: COPPER.tint }, true); drawPool(v, P, G, { slope: false }); raw(v, offsetWater(G, 60), { c: INK, w: 0.8, dash: [7, 3.5] }, true); raw(v, offsetWater(G, 72), { c: INK, w: 0.8, dash: [1.5, 2.8] }, true); raw(v, offsetWater(G, 21), { c: COPPER.c, w: 2.8 }, true);
  for (const [x, y] of [[G.x0 - 21, ym], [mid, G.y1 + 21], [G.x1 + 21, ym], [mid + 40, G.y0 - 21]]) disc(v, x, y, v.pt(4.4), { fill: COPPER.c, c: '#fff', w: 1 });
  raw(v, [[G.x1 + 21, ym - 20], [d.x0, ym - 20]], { c: COPPER.c, w: 1.8 }); for (const [x, y] of cagePosts(G)) { const [px, py, r] = toWater(G, x, y); if (r <= 60) raw(v, [[px + (x - px) * 21 / r, py + (y - py) * 21 / r], [x, y]], { c: COPPER.c, w: 1.4 }); }   // every enclosure post within 5 ft of the water
  raw(v, [[rx, 6], [rx, 0]], { w: 1 }); v.circle(rx, 6, v.pt(4.4), 'o', {}); box(v, rx - 1, 3.4, rx + 1, 8.6, INK);
  v.text('POOL', mid, ym - 4, { cls: 'tN', size: 14, anchor: 'middle' }); v.text('EQUIPMENT PAD', d.x0 + d.width / 2 + v.pt(3.4), d.y0 + d.length / 2, { cls: 'ts', anchor: 'middle', rot: 90 }); v.text('(E) HOUSE', h.patio.x1 + 40, -30, { cls: 'ts', anchor: 'middle' }); v.text('(E) PATIO', (h.patio.x0 + h.patio.x1) / 2 + 40, -30, { cls: 'ts', anchor: 'middle' }); v.text('CHILD FENCE', (G.runs[0][0] + G.runs[0][1]) / 2, -20, { cls: 'ts', anchor: 'middle' });
  v.text(FMT(60), G.lx1 + 78, G.y0 - 60 + v.pt(3), { cls: 'ts' }); v.text(FMT(72), G.lx1 + 104, G.y0 - 72 - v.pt(9), { cls: 'ts' });
  const Lx = dk.west - 8, Rx = dk.east + 8; v.note('(N) #8 AWG BARE\nSOLID COPPER, 18" TO\n24" FROM THE WATER,\n4" TO 6" BELOW THE\nSUBGRADE. SEE ' + REF.d1 + '/' + REF.sheet, G.x0 - 21, G.y0 + 40, Lx, 176, { side: 'l', kind: 'N' });
  v.note('PERIMETER SURFACE,\nBONDED ' + FMT(36) + ' OUT\nFROM THE WATER', G.x0 - 30, G.yl + 10, Lx, 88, { side: 'l' }); v.note('BOND THE ENCLOSURE\nPOSTS WITHIN ' + FMT(60) + '\nOF THE WATER', G.x0 + 26, dk.north - 14, Lx, 262, { side: 'l' });
  v.note('NO SWITCH, PANEL\nOR DISCONNECT INSIDE\nTHE ' + FMT(60) + ' LINE. NO\nRECEPTACLE INSIDE\nTHE ' + FMT(72) + ' LINE', G.x1 + 58, G.y1 + 12, Rx, dk.north - 2, { side: 'r' }); v.note('(N) WEATHERPROOF\nGFCI RECEPTACLE,\n' + FMT(Math.floor(nearWater(G, rx, 0))) + ' FROM\nTHE WATER', rx + 2, 6, Rx, 52, { side: 'r', kind: 'N' }); v.note('● BOND THE SHELL\nSTEEL AT FOUR\nPOINTS OR MORE', G.x1 + 21, ym, Rx, 214, { side: 'r', kind: 'N' });
  v.note('BOND THE PUMP,\nHEATER, TRANSFORMER\nAND CONTROLS', d.x0 + 8, ym - 20, Rx, 136, { side: 'r', kind: 'N' }); northUp(v, dk.west - 40, 22);
  v.rect(d.x0 + 2, d.y0 - 8.5, d.x0 + d.width - 2, d.y0 - 1, 'new', { fill: '#cfe0fb' }); v.note('(N) PANELS. SEE\n' + viewRef(G, 'equipment', 'plan'), d.x0 + d.width - 5, d.y0 - 5, Rx, 90, { side: 'r', kind: 'N' });
  return v.svg();
}
function viewRiser(P, G) {                                             // one-line diagram in sheet inches
  const v = new View(1, 'rs'), B = (x, y, w, h, cls = 'new') => v.rect(x, y, x + w, y + h, cls, { fill: '#fff' }), C = P.circuits || [], n = C.length, st = 0.62, top = 0.45 + n * st, pw = answer(P, 'power'), fd = P.feeder || {};
  B(0, top - 1.75, 1.9, 1.75, 'ex'); v.text('(E) MAIN PANEL', 0.95, top - 0.26, { cls: 'tb', anchor: 'middle' }); B(0.5, top - 1.0, 0.9, 0.4); v.text(fd.breaker || '', 0.95, top - 0.86, { cls: 'tN', anchor: 'middle' }); raw(v, [[1.4, top - 0.8], [4.1, top - 0.8]], { c: BLUE, w: 2.6 }); v.text(UP(fd.run || ''), 3.0, top - 0.7, { cls: 'tN', anchor: 'middle' }); v.text(UP(fd.wire || ''), 3.0, top - 1.0, { cls: 't', anchor: 'middle' });
  v.note(pw ? 'SERVICE: ' + wrap(UP(pw), 26) : 'IS THERE ROOM ON THE\nEXISTING SERVICE FOR ' + (fd.amps || '') + ' A?', 0.95, top - 1.0, 1.1, top - 2.2, { side: 'r', kind: pw ? 'N' : 'R' });
  B(4.1, 0.1, 2.0, top + 0.02); v.text('(N) POOL SUB-PANEL', 5.1, top - 0.14, { cls: 'tN', anchor: 'middle' }); v.text(UP(fd.panel || ''), 5.1, top - 0.34, { cls: 't', anchor: 'middle' });
  C.forEach((c, i) => { const y = top - 0.72 - i * st; B(4.55, y - 0.16, 1.1, 0.32); v.text(c[0], 5.1, y - 0.045, { cls: 'tN', anchor: 'middle' }); raw(v, [[5.65, y], [8.0, y]], { c: BLUE, w: 1.8 }); v.text(c[1], 7.05, y + 0.06, { cls: 'ts', anchor: 'middle' }); B(8.0, y - 0.25, 5.6, 0.5); v.text(UP(c[2]), 8.12, y + 0.03, { cls: 'tN', size: 10.5 }); v.text(c[3], 8.12, y - 0.16, { cls: 't', size: 9.5 }); });
  raw(v, [[4.4, 0.1], [4.4, -0.32], [4.95, -0.32]], { c: COPPER.c, w: 2.6 }); v.text('#8 SOLID BARE COPPER TO THE GRID IN VIEW ' + REF.plan + ': EVERY MOTOR AND METAL PART', 5.05, -0.37, { cls: 't' }); v.text('NEUTRAL AND GROUND ARE\nSEPARATE IN THE SUB-PANEL', 0, -0.2, { cls: 'ts' });
  return v.svg();
}
function detailBond(P, G, den) {
  const v = new View(den, 'bd'), { sh, cp, p, dk } = G, t = dk.thick, x = 21, z = -t - 5; soilBand(v, cp + 0.5, 74, -t - 0.2);
  v.poly([[0, 0], [cp, 0], [cp, -p.beam / 2], [sh, -p.beam], [sh, -30], [0, -30]], 'new', true, { fill: v.pat('conc') }); breakLine(v, -3, -30, sh + 3, -30); v.rect(cp + 0.5, -t, 70, 0, 'new', { fill: v.pat('conc') }); breakLine(v, 70, -t - 2, 70, 2); rebar(v, [[cp - 2, -3.6], [sh - 3, -3.6], [sh - 3, -29]]); rebar(v, [[cp + 3, -t / 2], [68, -t / 2]], 1.4); box(v, -24, -30, 0, G.zw, TINT.water); raw(v, [[-24, G.zw], [0, G.zw]], { c: BLUE, w: 1 });
  disc(v, x, z, v.pt(4), { fill: COPPER.c, c: '#fff', w: 0.8 }); raw(v, [[x, z], [sh - 3, z - 8]], { c: COPPER.c, w: 2 }); raw(v, [[x, z], [x + 9, -t / 2]], { c: COPPER.c, w: 2 }); for (const [a, b] of [[sh - 3, z - 8], [x + 9, -t / 2]]) disc(v, a, b, v.pt(3), { fill: COPPER.c, c: '#fff', w: 0.8 });
  v.dimH(0, x, 7, 1, { text: '18" TO 24"' }); v.dimH(0, 36, 14, 1, { text: FMT(36) + ' PERIMETER SURFACE' }); bareV(v, z, -t, 50, x + 4); v.text('4" TO 6"', 52, z - v.pt(1), { cls: 'td' });
  v.note('(N) #8 AWG BARE SOLID COPPER.\nFOLLOWS THE POOL ALL THE WAY AROUND', x, z, 34, -16, { side: 'r', kind: 'N' }); v.note('(N) LISTED CLAMP TO THE SHELL STEEL', sh - 3, z - 8, 34, -25, { side: 'r', kind: 'N' }); v.note('(N) CLAMP TO THE DECK STEEL', x + 9, -t / 2, 44, 9, { side: 'r', kind: 'N' }); v.text('POOL', -13, -18, { cls: 'tN', anchor: 'middle' });
  return v.svg();
}
const tableDist = (P, G) => tableSvg('ds', [['What', 4.5], ['How close to the water', 3.7]], P.distances || []);
const tableBonded = P => tableSvg('bo', [['Bond this', 4.0], ['How', 5.6]], P.bonded || []);
const tableWet = P => tableSvg('wt', [['Part', 3.4], ['What it has to be', 6.2]], P.lights || []);
const ELECTRIC = {
  picture: (P, G, o) => { const w = { x0: G.dk.west - 24, x1: G.dk.east + 40, y0: -30, y1: G.dk.north + 40 }; return poolScene(P, G, Object.assign({ den: sceneDen(G, w, 8.2), water: true, coping: 'done', deck: 'done', pad: 'done', equip: 'done', bond: true }, w, { id: o.id })); },
  labels(P, G, iso) { const { pad: d } = G, L = (s, at, dx, dy, o) => { const q = iso.p(...at); iso.label(s, at, q[0] + dx, q[1] + dy, o); }; L('(N) BONDING WIRE, ALL THE\nWAY AROUND THE POOL', [G.x0 - 21, G.y1 - 30, 0], 40, -80, { side: 'r', kind: 'N' }); L('(N) TIE TO THE EQUIPMENT', [G.x1 + 40, 150, 0], 110, 110, { side: 'r', kind: 'N' }); L('SUB-PANEL AND CONTROLS', [d.x0 + d.width / 2, d.y0 - 1, 50], -70, -90, { side: 'l' }); },
  stepPicture: (P, G, s, k) => { const w = { x0: G.x0 - 44, x1: G.dk.east + 10, y0: G.yc - 34, y1: G.dk.north + 10 }, m = { steel: { pit: 'steel', clamps: true }, wire: { bond: true }, set: { coping: 'done', deck: 'done', pad: 'done', equip: 'new' }, test: { coping: 'done', deck: 'done', pad: 'done', equip: 'done', water: true, bond: true } }[s.pic] || {}; return poolScene(P, G, Object.assign({ den: sceneDen(G, w, 3.05), id: 'es' + k }, w, m)).svg(); },
  field: { pictureNote: 'The wire runs below the deck', planHeight: 8.85, pictureHeight: 8.3,
    plan: { title: 'Bonding and distances from the water', den: 48, draw: viewBonding }, section: { title: 'One-line diagram', den: 1, draw: viewRiser }, side: { title: 'Distances from the water', den: 1, draw: tableDist },
    details: [{ title: 'Bonding wire at the pool', den: 12, draw: detailBond }, { title: 'What gets bonded', den: 1, draw: tableBonded }, { title: 'Lights and conduit', den: 1, draw: tableWet }] } };

// ================================================================== THE SET: one cover and seven field sheets
const VIEWS = { site: SITE, shell: SHELL, barrier: BARRIER, piping: PIPING, equipment: EQUIP, fittings: FITTINGS, electric: ELECTRIC };
const poolRefs = (J, no) => { const R = { sheet: no, plan: 1, section: 2 }; let k = 3; if (J.field.side) R.side = k++; (J.field.details || []).forEach((d, j) => { R['d' + (j + 1)] = k + j; }); return R; };
const viewRef = (G, view, key) => poolRefs(VIEWS[view], '')[key] + '/' + G.no[view];   // "3/P5.0", for a note that points at another sheet
const sheetNo = (P, key) => ((P.sheets || []).find(s => s.view === key) || {}).no || '';
const JOB = { type: 'pool',
  derive: P => { const G = poolDerive(P); G.no = {}; for (const k of Object.keys(VIEWS)) G.no[k] = sheetNo(P, k); return G; },
  picture: (P, G, o) => { const J = o.id === 'cov' ? SITE : SHELL, iso = J.picture(P, G, o); if (o.id === 'cov') J.labels(P, G, iso); return iso; }, labels: (P, G, iso) => SHELL.labels(P, G, iso), stepPicture: SHELL.stepPicture, field: SHELL.field };
// The cover and every cross-reference in the notes point at the shell sheet. {site}, {shell}, {barrier}, {piping}, {equipment}, {fittings}, {electric} in any text print that sheet's number.
const allNos = P => { const o = {}; for (const k of Object.keys(VIEWS)) o[k] = sheetNo(P, k); return o; };
setRefs = function (P) { REF = Object.assign(poolRefs(SHELL, sheetNo(P, 'shell')), allNos(P)); };
// tables and schematics are not scaled drawings: say so in the title strip
{ const panel0 = panel; panel = function (n, title, den, svg, o = {}) { return panel0(n, title, den, svg, den === 1 && !o.scale ? Object.assign({}, o, { scale: 'Not to scale' }) : o); }; }
const _sheetField = sheetField;
sheetField = function (P, G, sh, i, n) {
  const J = VIEWS[sh.view || 'shell'], d = (P.sheetData || {})[sh.view] || {}, keep = { picture: JOB.picture, labels: JOB.labels, stepPicture: JOB.stepPicture, field: JOB.field }, ref0 = REF;
  Object.assign(JOB, { picture: J.picture, labels: J.labels, stepPicture: J.stepPicture, field: J.field }); REF = Object.assign(poolRefs(J, sh.no), allNos(P));
  const P2 = Object.assign({}, P, { facts: d.facts || P.facts, steps: d.steps || P.steps, summary: Object.assign({}, P.summary, d.summary || {}), scales: Object.assign({}, P.scales, d.scales) });
  try { return _sheetField(P2, G, sh, i, n).replace(/What you are building/, d.pictureTitle || 'What you are building'); } finally { Object.assign(JOB, keep); REF = ref0; }
};
