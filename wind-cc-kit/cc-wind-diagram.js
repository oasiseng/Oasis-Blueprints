/*! cc-wind-diagram.js v1.1.0 · zone drawings for cc-wind.js results · MIT License
 *  Copyright (c) 2026 Oasis Engineering, LLC
 *
 *  CCWindDiagram.roofPlan(roofResult, { length, width, px })   -> SVG string, roof plan with Zones 1', 1, 2, 3
 *  CCWindDiagram.wallElevation(wallResult, { length, px })      -> SVG string, wall elevation with Zones 4, 5
 *  CCWindDiagram.legend(roofResult, wallResult)                 -> [{ zone, color, text }]
 *
 *  Drawings are in proportion to the plan dimensions given, but they are schematics: one rectangle, ridge along
 *  the long side. Zone positions follow the ASCE 7-22 figure named in the result.
 *
 *  Every zone measure is held to half of the plan dimension it is laid out along, the length and the width separately,
 *  so that a measure along the long side is not cut short by a narrow width. The legend lists only the zones that have
 *  area on the roof (roofResult.zonesPresent).
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.CCWindDiagram = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const COLOR = { z1p: '#e8f4ef', z1: '#cfe8df', z2: '#f4d9a6', z3: '#f1b0a3', z4: '#cfe8df', z5: '#f1b0a3', ink: '#16213a', sub: '#56637a' };
  const f = v => (+v).toFixed(1);
  const ft = v => (Math.abs(v - Math.round(v)) < 0.05 ? Math.round(v) : (+v).toFixed(1)) + ' ft';
  const STYLE = '<style>.ccz .ol{fill:none;stroke:' + COLOR.ink + ';stroke-width:1.4}.ccz .hl{stroke:' + COLOR.ink + ';stroke-width:.8;stroke-dasharray:5 3;fill:none}' +
    '.ccz .dm{stroke:' + COLOR.sub + ';stroke-width:.8;fill:none}.ccz text{font:600 11px "Barlow Semi Condensed","Segoe UI",Arial,sans-serif;fill:' + COLOR.ink + ';text-anchor:middle}' +
    '.ccz text.z{font-size:17px;font-weight:700;paint-order:stroke;stroke:#fff;stroke-opacity:.55;stroke-width:3px}.ccz text.s{fill:' + COLOR.sub + ';font-weight:500}</style>';

  const rect = (x, y, w, h, fill, cls) => w > 0 && h > 0 ? '<rect x="' + f(x) + '" y="' + f(y) + '" width="' + f(w) + '" height="' + f(h) + '"' + (fill ? ' fill="' + fill + '"' : '') + (cls ? ' class="' + cls + '"' : '') + '/>' : '';
  const line = (x1, y1, x2, y2, cls) => '<line x1="' + f(x1) + '" y1="' + f(y1) + '" x2="' + f(x2) + '" y2="' + f(y2) + '" class="' + cls + '"/>';
  const text = (s, x, y, cls) => '<text x="' + f(x) + '" y="' + f(y) + '"' + (cls ? ' class="' + cls + '"' : '') + '>' + s + '</text>';
  const vtext = (s, x, y, cls) => '<text transform="translate(' + f(x) + ' ' + f(y) + ') rotate(-90)"' + (cls ? ' class="' + cls + '"' : '') + '>' + s + '</text>';
  // a zone number, only where the zone is big enough to hold it
  const znum = (s, x, y, w, h) => (w >= 13 && h >= 15) ? text(s, x, y + 6, 'z') : '';
  // dimension tick: a short dashed line from x1 to x2 at y with a label above
  const dimH = (x1, x2, y, label) => line(x1, y, x2, y, 'dm') + line(x1, y - 3, x1, y + 3, 'dm') + line(x2, y - 3, x2, y + 3, 'dm') + text(label, (x1 + x2) / 2, y - 5, 's');

  let uid = 0;

  function roofPlan(r, o) {
    o = o || {};
    const W = r.least, L = Math.max(o.length || r.length || 1.6 * W, W);
    const px = o.px || 460, mL = 34, mR = 12, mT = 30, mB = 30;
    const shownL = Math.min(L, 3 * W);                      // very long buildings are drawn shortened
    const s = (px - mL - mR) / shownL, w = shownL * s, d = W * s, x0 = mL, y0 = mT, H = d + mT + mB;
    const lay = r.geometry.layout, id = 'ccz' + (++uid);
    let g = '';
    if (lay === 'lowslope') {
      // Fig. 30.3-2A measures, each held to half of the plan dimension it runs along: x is along the length, y across
      // the width. (Holding both to the lesser half cut the corner legs along the long edges short on a narrow roof.)
      const E = r.geometry.edge * s, C = r.geometry.cornerDepth * s, I = r.geometry.interiorFrom * s;
      const ex = Math.min(E, w / 2), ey = Math.min(E, d / 2);   // Zone 2 strip width, and Zone 3 leg length, along x and along y
      const cx = Math.min(C, w / 2), cy = Math.min(C, d / 2);   // Zone 3 depth in from a short edge (x) and in from a long edge (y)
      const ix = Math.min(I, w / 2), iy = Math.min(I, d / 2);   // where Zone 1' begins
      g += rect(x0, y0, w, d, COLOR.z2);
      g += rect(x0 + ex, y0 + ey, w - 2 * ex, d - 2 * ey, COLOR.z1);
      g += rect(x0 + ix, y0 + iy, w - 2 * ix, d - 2 * iy, COLOR.z1p);
      for (const [px0, py0, sx, sy] of [[x0, y0, 1, 1], [x0 + w, y0, -1, 1], [x0, y0 + d, 1, -1], [x0 + w, y0 + d, -1, -1]]) {
        // the leg along the long edge is ex long and cy deep; the leg along the short edge is ey long and cx deep
        g += rect(sx > 0 ? px0 : px0 - ex, sy > 0 ? py0 : py0 - cy, ex, cy, COLOR.z3) + rect(sx > 0 ? px0 : px0 - cx, sy > 0 ? py0 : py0 - ey, cx, ey, COLOR.z3);
      }
      g += znum("1'", x0 + w / 2, y0 + d / 2, w - 2 * ix, d - 2 * iy);
      g += znum('1', x0 + w / 2, y0 + (ey + iy) / 2, w - 2 * ex, iy - ey) || znum('1', x0 + w / 2, y0 + d / 2, w - 2 * ex, (w - 2 * ix > 13 && d - 2 * iy > 15) ? 0 : d - 2 * ey);
      g += znum('2', x0 + w / 2, y0 + ey / 2, w - 2 * ex, ey) + znum('2', x0 + ex / 2, y0 + d / 2, ex, d - 2 * ey);
      g += znum('3', x0 + ex / 2, y0 + cy / 2, ex, Math.max(cy, 15)) + znum('3', x0 + w - ex / 2, y0 + d - cy / 2, ex, Math.max(cy, 15));
      // Dimension lines are drawn to scale or not at all; the legend gives the values in every case.
      if (E <= w / 2 + 1e-9) g += dimH(x0, x0 + E, y0 - 9, '0.6h = ' + ft(r.geometry.edge));
      if (I < d / 2 - 0.5 && I < w / 2 - 0.5) g += dimH(x0, x0 + I, y0 + d + 22, '1.2h = ' + ft(r.geometry.interiorFrom));
    } else if (lay === 'gable_le27' || lay === 'gable_gt27') {
      const A = r.a * s, ax = Math.min(A, w / 2), ay = Math.min(A, d / 2), yr = y0 + d / 2;   // a along the length and across the width
      g += rect(x0, y0, w, d, COLOR.z1);
      g += rect(x0, y0, ax, d, COLOR.z2) + rect(x0 + w - ax, y0, ax, d, COLOR.z2);
      if (lay === 'gable_le27') {
        g += rect(x0 + ax, yr - ay, w - 2 * ax, 2 * ay, COLOR.z2) + rect(x0, yr - ay, ax, 2 * ay, COLOR.z3) + rect(x0 + w - ax, yr - ay, ax, 2 * ay, COLOR.z3);
        g += znum('1', x0 + w / 2, y0 + (d / 2 - ay) / 2, w - 2 * ax, d / 2 - ay) + znum('1', x0 + w / 2, y0 + d - (d / 2 - ay) / 2, w - 2 * ax, d / 2 - ay);
        g += znum('2', x0 + w / 2, yr + ay / 2 + 2, w - 2 * ax, 2 * ay) + znum('2', x0 + ax / 2, y0 + (d / 2 - ay) / 2, ax, d / 2 - ay);
        g += znum('3', x0 + ax / 2, yr + ay / 2 + 2, ax, 2 * ay) + znum('3', x0 + w - ax / 2, yr + ay / 2 + 2, ax, 2 * ay);
      } else {
        for (const [px0, py0] of [[x0, y0], [x0 + w - ax, y0], [x0, y0 + d - ay], [x0 + w - ax, y0 + d - ay]]) g += rect(px0, py0, ax, ay, COLOR.z3);
        g += znum('1', x0 + w / 2, y0 + d / 4, w - 2 * ax, d / 2) + znum('1', x0 + w / 2, y0 + 3 * d / 4, w - 2 * ax, d / 2);
        g += znum('2', x0 + ax / 2, y0 + d / 4, ax, d - 2 * ay) + znum('2', x0 + w - ax / 2, y0 + 3 * d / 4, ax, d - 2 * ay);
        g += znum('3', x0 + ax / 2, y0 + ay / 2, ax, ay) + znum('3', x0 + w - ax / 2, y0 + d - ay / 2, ax, ay);
      }
      g += line(x0, yr, x0 + w, yr, 'hl') + text('RIDGE', x0 + w / 2, yr - 4, 's');
      if (A <= w / 2 + 1e-9) g += dimH(x0, x0 + A, y0 - 9, 'a = ' + ft(r.a));
    } else {   // hip
      const a = Math.min(r.a * s, w / 2, d / 2), h2 = d / 2, yr = y0 + h2, xa = x0 + h2, xb = x0 + w - h2;
      const hips = 'M' + f(x0) + ' ' + f(y0) + 'L' + f(xa) + ' ' + f(yr) + 'L' + f(x0) + ' ' + f(y0 + d) + 'M' + f(x0 + w) + ' ' + f(y0) + 'L' + f(xb) + ' ' + f(yr) + 'L' + f(x0 + w) + ' ' + f(y0 + d) + 'M' + f(xa) + ' ' + f(yr) + 'L' + f(xb) + ' ' + f(yr);
      g += '<clipPath id="' + id + '"><rect x="' + f(x0) + '" y="' + f(y0) + '" width="' + f(w) + '" height="' + f(d) + '"/></clipPath>';
      g += rect(x0, y0, w, d, COLOR.z1);
      g += '<path d="' + hips + '" fill="none" stroke="' + COLOR.z2 + '" stroke-width="' + f(2 * a) + '" stroke-linejoin="round" clip-path="url(#' + id + ')"/>';
      g += '<path fill-rule="evenodd" fill="' + COLOR.z3 + '" d="M' + f(x0) + ' ' + f(y0) + 'h' + f(w) + 'v' + f(d) + 'h' + f(-w) + 'zM' + f(x0 + a) + ' ' + f(y0 + a) + 'v' + f(d - 2 * a) + 'h' + f(w - 2 * a) + 'v' + f(-(d - 2 * a)) + 'z"/>';
      g += '<path d="' + hips + '" class="hl"/>';
      const fy = (h2 - 2 * a) / 2;
      g += znum('1', x0 + w / 2, y0 + a + fy / 2 + 2, xb - xa, fy + 4) + znum('1', x0 + w / 2, y0 + d - a - fy / 2 - 2, xb - xa, fy + 4);
      g += znum('2', x0 + w / 2, yr, xb - xa + a, 2 * a) + znum('3', x0 + w / 2, y0 + a / 2, w, Math.max(a, 15));
      if (r.a * s <= w / 2 + 1e-9) g += dimH(x0, x0 + r.a * s, y0 - 9, 'a = ' + ft(r.a));
    }
    g += rect(x0, y0, w, d, null, 'ol');
    g += text((shownL < L ? 'L = ' + ft(L) + ' (drawn shortened)' : 'L = ' + ft(L)) + (lay === 'lowslope' ? '' : ', along the ridge'), x0 + w / 2 + (lay === 'lowslope' ? 40 : 0), y0 + d + (lay === 'lowslope' ? 12 : 16), 's');
    g += vtext('W = ' + ft(W), x0 - 10, y0 + d / 2, 's');
    return '<svg class="ccz" viewBox="0 0 ' + px + ' ' + f(H) + '" width="' + px + '" height="' + f(H) + '" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Roof plan with components and cladding zones">' + STYLE + g + '</svg>';
  }

  function wallElevation(wr, o) {
    o = o || {};
    const L = o.length || wr.length || 40, h = wr.site.h, px = o.px || 460, mL = 34, mR = 12, mT = 26, mB = 8;
    const shownL = Math.min(L, 6 * h), s = (px - mL - mR) / shownL, w = shownL * s, d = Math.max(Math.min(h * s, 0.2 * w), 34);
    const a = Math.min(wr.a * s, w / 2), x0 = mL, y0 = mT, H = d + mT + mB;
    let g = rect(x0, y0, w, d, COLOR.z4) + rect(x0, y0, a, d, COLOR.z5) + rect(x0 + w - a, y0, a, d, COLOR.z5) + rect(x0, y0, w, d, null, 'ol');
    g += znum('4', x0 + w / 2, y0 + d / 2, w - 2 * a, d) + znum('5', x0 + a / 2, y0 + d / 2, a, d) + znum('5', x0 + w - a / 2, y0 + d / 2, a, d);
    g += dimH(x0, x0 + a, y0 - 9, 'a = ' + ft(wr.a)) + vtext('h = ' + ft(h), x0 - 10, y0 + d / 2, 's');
    return '<svg class="ccz" viewBox="0 0 ' + px + ' ' + f(H) + '" width="' + px + '" height="' + f(H) + '" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Wall elevation with components and cladding zones">' + STYLE + g + '</svg>';
  }

  function legend(r, wr) {
    const out = [];
    if (r) {
      const g = r.geometry, lay = g.layout, a = ft(r.a), a2 = ft(2 * r.a);
      const T = lay === 'lowslope' ? {
        z1p: 'Roof interior, more than 1.2h (' + ft(g.interiorFrom) + ') from every edge', z1: 'Roof field, between 0.6h and 1.2h from an edge',
        z2: 'Roof edges, 0.6h = ' + ft(g.edge) + ' wide', z3: 'Roof corners, L-shaped: 0.6h (' + ft(g.cornerLeg) + ') along each edge, 0.2h (' + ft(g.cornerDepth) + ') deep' }
        : lay === 'gable_le27' ? { z1: 'Roof field and eave edges', z2: 'Rake edges, width a = ' + a + ', and the ridge band, 2a = ' + a2, z3: 'Ridge ends, 2a x a' }
        : lay === 'gable_gt27' ? { z1: 'Roof field, eave edges and ridge', z2: 'Rake edges, width a = ' + a, z3: 'Corners, a x a' }
        : { z1: 'Roof field', z2: 'Hips and ridge, a = ' + a + ' each side', z3: 'Eave perimeter, width a = ' + a };
      // only the zones that have area on this roof: a legend entry for a zone that is not there invites its (lower) pressure
      const present = r.zonesPresent || {};
      for (const k of ['z1p', 'z1', 'z2', 'z3']) if (r.zones[k] && present[k] !== false && !(k === 'z1p' && !g.hasInterior)) out.push({ zone: k === 'z1p' ? "1'" : k[1], key: k, color: COLOR[k], text: T[k] });
    }
    if (wr) {
      out.push({ zone: '4', key: 'z4', color: COLOR.z4, text: 'Wall field' });
      out.push({ zone: '5', key: 'z5', color: COLOR.z5, text: 'Wall corners, a = ' + ft(wr.a) + ' each way from the corner' });
    }
    return out;
  }

  return { COLOR, roofPlan, wallElevation, legend };
});
