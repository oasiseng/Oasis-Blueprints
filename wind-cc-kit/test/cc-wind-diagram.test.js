// Zone drawing checks for cc-wind-diagram.js. Run: node cc-wind-diagram.test.js   (no dependencies, no browser)
//
// The roof plan is read back from the SVG it produces: the filled rectangles are painted in order onto a grid, and each
// grid point is compared with the zone it should be in. The expected zone is worked out here from the figure, not from
// the drawing code:
//   low slope   ASCE 7-22 Fig. 30.3-2A plan (reprinted in ASCE 7-22 Errata 2, 27 May 2025, p. E39): Zone 2 is the strip
//               0.6 h wide along every edge, Zone 1 the next 0.6 h, Zone 1' everything more than 1.2 h from an edge, and
//               Zone 3 an L at each corner, 0.6 h along each edge and 0.2 h deep.
//   gable       2024 IRC Figure R301.2.1: up to 27 degrees, Zone 2 is the rake strips a wide and the ridge band a each
//               side, Zone 3 the ridge ends; above 27 degrees, Zone 2 is the rake strips and Zone 3 the a x a corners.
//   hip         2024 IRC Figure R301.2.1: Zone 3 is the strip a wide all round, Zone 2 lies within a of the hips and ridge.
// The same file serves roof-wind-calculator (sources in ../src) and the wind-cc-kit (sources in ..).
const load = name => { try { return require('../src/' + name); } catch (e) { if (e.code !== 'MODULE_NOT_FOUND') throw e; return require('../' + name); } };
const W = load('cc-wind.js'), D = load('cc-wind-diagram.js');
let fail = 0, n = 0;
const ok = (name, cond, detail) => { n++; if (!cond) { fail++; console.log('FAIL', name, detail || ''); } };

const attr = (tag, k) => { const m = tag.match(new RegExp('\\b' + k + '="([^"]*)"')); return m ? m[1] : null; };
const ZONE_OF = Object.fromEntries(['z1p', 'z1', 'z2', 'z3'].map(k => [D.COLOR[k].toLowerCase(), k]));

// What the SVG shows: the plan outline, the painted rectangles in order, and the dimension lines with their labels.
function readPlan(svg) {
  const rects = (svg.match(/<rect\b[^>]*>/g) || []).map(t => ({ x: +attr(t, 'x'), y: +attr(t, 'y'), w: +attr(t, 'width'), h: +attr(t, 'height'), fill: (attr(t, 'fill') || '').toLowerCase(), cls: attr(t, 'class') }));
  const outline = rects.find(r => r.cls === 'ol');
  const filled = rects.filter(r => ZONE_OF[r.fill] && r.cls !== 'ol');
  // a dimension is a horizontal 'dm' line followed by two ticks and a label "name = N ft"
  const dims = [];
  const re = /<line x1="([\d.-]+)" y1="([\d.-]+)" x2="([\d.-]+)" y2="([\d.-]+)" class="dm"\/>(?:<line[^>]*class="dm"\/>){2}<text[^>]*>([^<]*)<\/text>/g;
  let m; while ((m = re.exec(svg))) dims.push({ px: Math.abs(+m[3] - +m[1]), label: m[5], ft: +((m[5].match(/=\s*([\d.]+)\s*ft/) || [])[1]) });
  return { outline, filled, dims };
}

// The zone a plan point should be in. x runs along the drawn length Ld, y across the width Wd, both in feet.
function expectedZone(c, x, y) {
  const dx = Math.min(x, c.Ld - x), dy = Math.min(y, c.Wd - y), h = c.h, a = c.a;
  if (c.layout === 'lowslope') {
    if ((dy <= 0.2 * h && dx <= 0.6 * h) || (dx <= 0.2 * h && dy <= 0.6 * h)) return 'z3';
    const d = Math.min(dx, dy);
    return d <= 0.6 * h ? 'z2' : d <= 1.2 * h ? 'z1' : 'z1p';
  }
  if (c.layout === 'gable_le27') { const dr = Math.abs(y - c.Wd / 2); return dx <= a && dr <= a ? 'z3' : (dx <= a || dr <= a) ? 'z2' : 'z1'; }
  if (c.layout === 'gable_gt27') return dx <= a && dy <= a ? 'z3' : dx <= a ? 'z2' : 'z1';
  throw new Error('expectedZone: layout ' + c.layout + ' is not rectangle-based');
}

// Area in sq ft of every (expected zone -> drawn zone) pair that disagrees, on a grid of about 150,000 points.
function compare(o) {
  const r = W.roof(Object.assign({ V: 160, exposure: 'C', A: 10 }, o)), svg = D.roofPlan(r, { px: 520 }), p = readPlan(svg);
  const s = p.outline.h / r.least;                                  // px per ft, from the drawn width
  const c = { layout: r.geometry.layout, h: r.site.h, a: r.a, Wd: r.least, Ld: p.outline.w / s };
  const nx = 600, ny = Math.max(40, Math.round(nx * c.Wd / c.Ld)), cell = (c.Ld / nx) * (c.Wd / ny), bad = {}, area = { z1p: 0, z1: 0, z2: 0, z3: 0 };
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const x = (i + 0.5) / nx * c.Ld, y = (j + 0.5) / ny * c.Wd, X = p.outline.x + x * s, Y = p.outline.y + y * s;
    let drawn = null; for (const q of p.filled) if (X >= q.x && X < q.x + q.w && Y >= q.y && Y < q.y + q.h) drawn = ZONE_OF[q.fill];
    const want = expectedZone(c, x, y); area[want] += cell;
    if (drawn !== want) { const k = want + '->' + drawn; bad[k] = (bad[k] || 0) + cell; }
  }
  const wrong = Object.values(bad).reduce((t, v) => t + v, 0);
  return { r, svg, plan: p, scale: s, c, area, bad, wrong, total: c.Ld * c.Wd, legend: D.legend(r).map(l => l.key) };
}
const show = b => Object.entries(b).map(([k, v]) => k + ' ' + v.toFixed(1) + ' sq ft').join(', ');
// drawn rectangles are rounded to 0.1 px, so allow 0.5% of the plan
const drawnRight = (name, o) => { const t = compare(o); ok(name + ': zones drawn where the figure puts them', t.wrong <= 0.005 * t.total, show(t.bad)); return t; };
const dimsToScale = (name, t) => { for (const d of t.plan.dims) ok(name + ": dimension '" + d.label + "' is drawn to scale", Math.abs(d.px / t.scale - d.ft) <= 0.02 * d.ft + 0.05, 'drawn ' + (d.px / t.scale).toFixed(1) + ' ft'); };

// ---- low slope, Fig. 30.3-2A. h = 30 ft: 0.2 h = 6, 0.6 h = 18, 1.2 h = 36 ft.
const low = (least, length, h) => ({ roofType: 'gable', theta: 3, h: h || 30, least, length });
let t = drawnRight('60 x 20, h 30 (corner legs longer than half the width)', low(20, 60)); dimsToScale('60 x 20', t);
ok('60 x 20: Zone 3 covers 528 sq ft', Math.abs(t.area.z3 - 528) < 6, t.area.z3.toFixed(0));         // 4 legs 18 x 6 and two end strips 6 x 8
ok('60 x 20: legend lists Zones 2 and 3 only', t.legend.join() === 'z2,z3', t.legend.join());
t = drawnRight('100 x 30, h 30', low(30, 100)); dimsToScale('100 x 30', t); ok('100 x 30: legend lists Zones 2 and 3 only', t.legend.join() === 'z2,z3', t.legend.join());
t = drawnRight('40 x 20, h 30', low(20, 40)); dimsToScale('40 x 20', t);
t = drawnRight('30 x 10, h 30 (all Zone 3)', low(10, 30)); dimsToScale('30 x 10', t); ok('30 x 10: legend lists Zone 3 only', t.legend.join() === 'z3', t.legend.join());
t = drawnRight('11 x 10, h 30 (greatest dimension under 0.4 h)', low(10, 11)); dimsToScale('11 x 10', t);
t = drawnRight('30 x 20, h 30 (shorter than 1.2 h)', low(20, 30)); dimsToScale('30 x 20', t);
// controls: roofs wide enough for the legs to fit
t = drawnRight('control 100 x 50, h 30', low(50, 100)); dimsToScale('control 100 x 50', t); ok('control 100 x 50: legend lists Zones 1, 2, 3', t.legend.join() === 'z1,z2,z3', t.legend.join());
ok('control 100 x 50: a 0.6h dimension is shown', t.plan.dims.some(d => /^0\.6h/.test(d.label)));
t = drawnRight('control 60 x 40, h 30', low(40, 60)); dimsToScale('control 60 x 40', t);
t = drawnRight('control 600 x 400, h 20 (large roof)', low(400, 600, 20)); dimsToScale('control 600 x 400', t);
ok("control 600 x 400: legend lists Zones 1', 1, 2, 3", t.legend.join() === 'z1p,z1,z2,z3', t.legend.join()); ok('control 600 x 400: a 1.2h dimension is shown', t.plan.dims.some(d => /^1\.2h/.test(d.label)));
t = drawnRight('control 500 x 80, h 30 (drawn shortened)', low(80, 500)); dimsToScale('control 500 x 80', t);
t = drawnRight('control 100 x 36, h 30 (exactly 1.2 h wide)', low(36, 100)); dimsToScale('control 100 x 36', t);

// ---- gable, rectangle-based layouts
const gab = (theta, least, length) => ({ roofType: 'gable', theta, h: 30, least, length });
t = drawnRight('gable 14 deg, 30 x 5 (narrower than 2a)', gab(14, 5, 30)); dimsToScale('gable 14 deg, 30 x 5', t);
t = drawnRight('gable 36 deg, 30 x 5 (narrower than 2a)', gab(36, 5, 30)); dimsToScale('gable 36 deg, 30 x 5', t);
ok('gable 36 deg, 30 x 5: legend lists Zones 1 and 3 only', t.legend.join() === 'z1,z3', t.legend.join());
t = drawnRight('control gable 14 deg, 100 x 50', gab(14, 50, 100)); dimsToScale('control gable 14 deg', t); ok('control gable 14 deg: legend lists Zones 1, 2, 3', t.legend.join() === 'z1,z2,z3');
t = drawnRight('control gable 25 deg, 36 x 24', gab(25, 24, 36)); dimsToScale('control gable 25 deg', t);
t = drawnRight('control gable 36 deg, 100 x 50', gab(36, 50, 100)); dimsToScale('control gable 36 deg', t);
t = drawnRight('control gable 36 deg, 60 x 12', gab(36, 12, 60)); dimsToScale('control gable 36 deg, 60 x 12', t);

// ---- hip: drawn with a stroked path, so check the two widths that define the zones and the legend
const hipCase = (least, length) => { const r = W.roof({ V: 160, exposure: 'C', A: 10, roofType: 'hip', theta: 14, h: 30, least, length }), svg = D.roofPlan(r, { px: 520 }), p = readPlan(svg), s = p.outline.h / r.least;
  const stroke = +(svg.match(/stroke-width="([\d.]+)" stroke-linejoin/) || [])[1], inner = svg.match(/fill-rule="evenodd"[^>]*d="M([\d.]+) ([\d.]+)h[\d.-]+v[\d.-]+h[\d.-]+zM([\d.]+) ([\d.]+)/);
  return { r, s, strokeFt: stroke / s, stripFt: inner ? (+inner[3] - +inner[1]) / s : NaN, legend: D.legend(r).map(l => l.key), plan: p }; };
let hp = hipCase(50, 100);
ok('control hip 100 x 50: Zone 3 strip is a wide', Math.abs(hp.stripFt - hp.r.a) < 0.05, hp.stripFt.toFixed(2)); ok('control hip 100 x 50: Zone 2 band is 2a wide', Math.abs(hp.strokeFt - 2 * hp.r.a) < 0.1, hp.strokeFt.toFixed(2));
ok('control hip 100 x 50: legend lists Zones 1, 2, 3', hp.legend.join() === 'z1,z2,z3', hp.legend.join());
hp = hipCase(10, 30); ok('hip 30 x 10 (narrower than 4a): legend lists Zones 2 and 3 only', hp.legend.join() === 'z2,z3', hp.legend.join());
for (const d of hp.plan.dims) ok("hip 30 x 10: dimension '" + d.label + "' is drawn to scale", Math.abs(d.px / hp.s - d.ft) <= 0.02 * d.ft + 0.05);

console.log(fail ? fail + ' of ' + n + ' FAILED' : 'all ' + n + ' checks passed'); process.exit(fail ? 1 : 0);
