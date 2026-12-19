// Verification cases for cc-wind.js. Run: node cc-wind.test.js
const W = require('../cc-wind.js');
let fail = 0, n = 0;
const near = (name, got, want, tol = 0.006) => { n++; if (!(Math.abs(got - want) <= tol)) { fail++; console.log('FAIL', name, 'got', got, 'want', want); } };
const ok = (name, cond) => { n++; if (!cond) { fail++; console.log('FAIL', name); } };

// Kz, Table 26.10-1 (tabulated values to 2 places)
near('Kz B 15', W.kz(15, 'B'), 0.57, 0.006); near('Kz B 13 = B 15', W.kz(13, 'B'), W.kz(15, 'B'), 1e-12);
near('Kz B 30', W.kz(30, 'B'), 0.70, 0.012); near('Kz C 15', W.kz(15, 'C'), 0.85); near('Kz C 30', W.kz(30, 'C'), 0.98);
near('Kz D 15', W.kz(15, 'D'), 1.03); near('Kz D 10 = D 15', W.kz(10, 'D'), W.kz(15, 'D'), 1e-12);
near('Kz C 60', W.kz(60, 'C'), 1.13); near('Kz B 100', W.kz(100, 'B'), 0.95, 0.01);
near('Kh B 15 exact', W.kz(15, 'B'), 0.5731, 0.0005); near('Kh C 30 exact', W.kz(30, 'C'), 0.9805, 0.0005);
near('Ke 5000 ft', W.ke(5000), 0.834, 0.001); near('Ke 0', W.ke(0), 1, 1e-12);

// Zone width a
near('a 100x50 h30', W.zoneWidthA(50, 30, 5), 5); near('a 18 h13', W.zoneWidthA(18, 13, 14), 3);
near('a 200 h20', W.zoneWidthA(200, 20, 5), 8); near('a 400 h15 low slope: 0.8h cap', W.zoneWidthA(400, 15, 5), 12);
near('a 400 h15 steep: 4% rule', W.zoneWidthA(400, 15, 20), 16);

// Walls, low-rise. Door / window calculator baseline: V=115, 100x50, h=30, C, enclosed, theta 5, A=20
let w = W.walls({ V: 115, exposure: 'C', h: 30, least: 50, theta: 5, A: 20 });
near('wall qh', w.site.qh, 33.20, 0.01); near('wall +', w.pos.strength, 29.1, 0.05); near('wall z4', w.z4.strength, -31.7, 0.05); near('wall z5', w.z5.strength, -37.9, 0.05);
ok('wall reduction on', w.slopeReduction === true);
// V=160, C, h=30, A=50, theta 4.76
w = W.walls({ V: 160, exposure: 'C', h: 30, least: 50, theta: 4.76, A: 50 });
near('wall160 +', w.pos.strength, 52.92, 0.02); near('wall160 z4', w.z4.strength, -57.84, 0.02); near('wall160 z5', w.z5.strength, -66.52, 0.02);
// GCp ends
w = W.walls({ V: 115, exposure: 'C', h: 30, least: 50, theta: 20, A: 10 });
near('GCp wall + 10', w.gcp.pos, 1.0); near('GCp z4 10', w.gcp.z4, -1.1); near('GCp z5 10', w.gcp.z5, -1.4);
w = W.walls({ V: 115, exposure: 'C', h: 30, least: 50, theta: 20, A: 600 });
near('GCp wall + 500', w.gcp.pos, 0.7); near('GCp z4 500', w.gcp.z4, -0.8); near('GCp z5 500', w.gcp.z5, -0.8);
// minimum 16 psf
w = W.walls({ V: 85, exposure: 'B', h: 15, least: 30, theta: 5, A: 500 });
ok('16 psf minimum governs', w.z4.minGoverns && w.z4.strength === -16 && Math.abs(w.z4.asd + 9.6) < 1e-9);

// Walls, h > 60 ft (Fig. 30.4-1)
w = W.walls({ V: 150, exposure: 'C', h: 100, least: 80, theta: 0, A: 20, z: 40 });
ok('high method', w.method === 'allHeights' && !w.slopeReduction);
near('high a', w.a, 8); near('high GCp z5', w.gcp.z5, -1.8); near('high GCp +', w.gcp.pos, 0.9);
near('high z4', w.z4.strength, w.site.qh * 0.85 * (-0.9 - 0.18), 1e-9);
near('high + uses qz', w.pos.strength, 0.85 * (W.qz(40, w.site) * 0.9 + w.site.qh * 0.18), 1e-9);
ok('qz40 < qh', w.qz < w.site.qh);

// Roof 2A. roof-wind-calculator baseline: V=160, C, h=30, A=10
let r = W.roof({ V: 160, exposure: 'C', h: 30, least: 100, roofType: 'gable', theta: 2, A: 10 });
near('2A qh', r.site.qh, 64.26, 0.01);
near('2A z1p', r.zones.z1p.strength, -58.99, 0.02); near('2A z1', r.zones.z1.strength, -102.68, 0.02);
near('2A z2', r.zones.z2.strength, -135.45, 0.02); near('2A z3', r.zones.z3.strength, -184.61, 0.02);
near('2A + ', r.gcp.pos, 0.3); ok('2A geometry by h', r.geometry.edge === 18 && r.geometry.cornerDepth === 6 && r.geometry.interiorFrom === 36);
r = W.roof({ V: 160, exposure: 'C', h: 30, least: 100, roofType: 'hip', theta: 5, A: 1000 });
near('2A z1p 1000', r.gcp.z1p, -0.4); near('2A z1 500+', r.gcp.z1, -1.0); near('2A z3 500+', r.gcp.z3, -1.4);

// Gable curves at 10 / 20 / 50 / 100 / end
const g = (type, th, A) => W.roof({ V: 140, exposure: 'C', h: 20, least: 40, roofType: type, theta: th, A }).gcp;
const row = (name, type, th, k, vals) => [10, 20, 50, 100].forEach((A, i) => near(name + ' ' + k + ' @' + A, g(type, th, A)[k], vals[i], 0.006));
row('2C', 'gable', 25, 'z1', [-1.50, -1.34, -1.12, -0.96]); row('2C', 'gable', 25, 'z2', [-2.50, -2.11, -1.59, -1.20]);
row('2C', 'gable', 25, 'z3', [-3.00, -2.52, -1.88, -1.40]); row('2C', 'gable', 25, 'pos', [0.60, 0.53, 0.44, 0.37]);
near('2B z1 @100', g('gable', 14, 100).z1, -0.9845, 0.001); near('2B z1 @300', g('gable', 14, 300).z1, -0.5);
near('2B z2 @10', g('gable', 14, 10).z2, -2.7); near('2B z2 @200', g('gable', 14, 200).z2, -1.0);
near('2B z3 @10', g('gable', 14, 10).z3, -3.6); near('2B z3 @100', g('gable', 14, 100).z3, -1.8);
near('2B + @10', g('gable', 14, 10).pos, 0.6); near('2B + @200', g('gable', 14, 200).pos, 0.3);
near('2D z1 @10', g('gable', 35, 10).z1, -1.8); near('2D z2 @200', g('gable', 35, 200).z2, -1.0); near('2D + @10', g('gable', 35, 10).pos, 0.9);
// Hip
near('2E z1 @10', g('hip', 18, 10).z1, -1.8); near('2E + @10', g('hip', 18, 10).pos, 0.7);
near('2F z2 @20', g('hip', 25, 20).z2, -3.0 + Math.log10(20), 0.001); near('2G z3 @10', g('hip', 45, 10).z3, -2.4);
near('hip 35 A20 z3 (Note 6)', g('hip', 35, 20).z3, -1.82, 0.006);
r = W.roof({ V: 140, exposure: 'C', h: 20, least: 40, roofType: 'hip', theta: 35, A: 20 });
ok('hip interpolated flag', r.interpolated && r.unconfirmed.length === 0);

// ---- Second source: 2024 IRC Table R301.2.1(1) (ASD, h = 30 ft, Exposure B, Kh rounded to 0.70 in that table).
// p = 0.6 x 0.85 x 0.00256 x 0.70 x V^2 x (GCp -/+ 0.18). Printed to 0.1 psf, so the tolerance is 0.08 psf.
const irc = (name, type, th, k, A, V, want) => { const G = g(type, th, A); const q = 0.6 * 0.85 * 0.00256 * 0.70 * V * V;
  near('IRC ' + name + ' ' + k + ' A' + A + ' V' + V, k === 'pos' ? q * (G.pos + 0.18) : q * (G[k] - 0.18), want, 0.08); };
// gable > 7 to 20 (2B)
irc('2B', 'gable', 14, 'z2', 20, 90, -18.4); irc('2B', 'gable', 14, 'z3', 50, 90, -18.7); irc('2B', 'gable', 14, 'pos', 20, 90, 5.3);
// gable > 20 to 27 (2C)
irc('2C', 'gable', 25, 'z1', 10, 90, -12.4); irc('2C', 'gable', 25, 'z1', 20, 90, -11.2); irc('2C', 'gable', 25, 'z1', 50, 90, -9.7); irc('2C', 'gable', 25, 'z1', 100, 90, -8.5);
irc('2C', 'gable', 25, 'z2', 10, 90, -19.9); irc('2C', 'gable', 25, 'z2', 20, 90, -17.0); irc('2C', 'gable', 25, 'z2', 100, 90, -10.2); irc('2C', 'gable', 25, 'z3', 50, 90, -15.3);
irc('2C', 'gable', 25, 'pos', 10, 90, 5.8); irc('2C', 'gable', 25, 'pos', 50, 90, 4.6); irc('2C', 'gable', 25, 'pos', 100, 90, 4.1);
// gable > 27 to 45 (2D)
irc('2D', 'gable', 35, 'pos', 10, 90, 8.0); irc('2D', 'gable', 35, 'pos', 20, 90, 7.3); irc('2D', 'gable', 35, 'pos', 50, 90, 6.4); irc('2D', 'gable', 35, 'pos', 100, 90, 5.7);
irc('2D', 'gable', 35, 'z1', 10, 90, -14.7); irc('2D', 'gable', 35, 'z1', 20, 90, -12.4); irc('2D', 'gable', 35, 'z1', 50, 90, -9.5); irc('2D', 'gable', 35, 'z1', 100, 90, -7.3);
irc('2D', 'gable', 35, 'z2', 10, 90, -16.2); irc('2D', 'gable', 35, 'z2', 20, 90, -14.4); irc('2D', 'gable', 35, 'z2', 50, 90, -12.2); irc('2D', 'gable', 35, 'z2', 100, 90, -10.5);
irc('2D', 'gable', 35, 'z3', 20, 90, -17.3); irc('2D', 'gable', 35, 'z3', 50, 90, -13.9); irc('2D', 'gable', 35, 'z3', 50, 110, -20.7);
// hip > 7 to 20 (2E)
irc('2E', 'hip', 18, 'pos', 10, 90, 6.5); irc('2E', 'hip', 18, 'pos', 20, 90, 5.6); irc('2E', 'hip', 18, 'pos', 50, 90, 4.4); irc('2E', 'hip', 18, 'pos', 100, 90, 3.6);
irc('2E', 'hip', 18, 'z1', 10, 90, -14.7); irc('2E', 'hip', 18, 'z1', 20, 90, -13.0); irc('2E', 'hip', 18, 'z1', 50, 90, -10.7); irc('2E', 'hip', 18, 'z1', 100, 90, -9.0); irc('2E', 'hip', 18, 'z1', 100, 110, -13.4);
irc('2E', 'hip', 18, 'z2', 10, 90, -19.1); irc('2E', 'hip', 18, 'z2', 20, 90, -17.2); irc('2E', 'hip', 18, 'z2', 50, 90, -14.7); irc('2E', 'hip', 18, 'z2', 100, 90, -12.8);
irc('2E', 'hip', 18, 'z3', 10, 90, -20.6); irc('2E', 'hip', 18, 'z3', 20, 90, -18.5); irc('2E', 'hip', 18, 'z3', 50, 90, -15.8); irc('2E', 'hip', 18, 'z3', 100, 90, -13.8);
// hip > 20 to 27 (2F)
irc('2F', 'hip', 25, 'z1', 10, 90, -11.7); irc('2F', 'hip', 25, 'z1', 20, 90, -10.4); irc('2F', 'hip', 25, 'z1', 50, 90, -8.6); irc('2F', 'hip', 25, 'z1', 100, 90, -7.3);
irc('2F', 'hip', 25, 'z2', 10, 90, -16.2); irc('2F', 'hip', 25, 'z2', 20, 90, -13.9); irc('2F', 'hip', 25, 'z2', 50, 90, -11.0); irc('2F', 'hip', 25, 'z2', 100, 90, -8.7); irc('2F', 'hip', 25, 'z3', 100, 90, -8.7);
// Commentary equations, ASCE 7-22 Tables C30.3-3 to C30.3-9 (Fig. 30.3-2G is Table C30.3-9: see ASCE 7-22 Errata 1, p. E32)
const eq =(name, type, th, k, A, val) => near('C30.3 ' + name + ' ' + k + ' A' + A, g(type, th, A)[k], val, 0.0006);
const L = Math.log10;
eq('2B', 'gable', 14, 'pos', 60, 0.8306 - 0.2306 * L(60)); eq('2B', 'gable', 14, 'z2', 60, -4.0067 + 1.3066 * L(60));
eq('2C', 'gable', 25, 'z1', 60, -2.0380 + 0.5380 * L(60));
eq('2D', 'gable', 35, 'z2', 60, -2.7686 + 0.7686 * L(60)); eq('2D', 'gable', 35, 'z3', 60, -3.6529 + 1.1529 * L(60)); eq('2D', 'gable', 35, 'z1', 60, -2.8 + 1.0 * L(60));
eq('2E', 'hip', 18, 'pos', 60, 1.1 - 0.4 * L(60)); eq('2E', 'hip', 18, 'z1', 60, -2.5686 + 0.7686 * L(60));
eq('2F', 'hip', 25, 'z3', 60, -3.0 + 1.0 * L(60)); eq('2G', 'hip', 45, 'z3', 60, -3.8 + 1.4 * L(60));
ok('no unconfirmed curves', Object.values(W.ROOF).every(F => ['pos', 'z1p', 'z1', 'z2', 'z3'].every(k => !F[k] || F[k].src === 'C')));
// figure choice
ok('fig 7 deg -> 2A', W.roofFigure('gable', 7).key === '2A'); ok('fig 7.1 -> 2B', W.roofFigure('gable', 7.1).key === '2B');
ok('fig 20 -> 2B', W.roofFigure('gable', 20).key === '2B'); ok('fig 27 -> 2C', W.roofFigure('gable', 27).key === '2C');
ok('fig 27.1 -> 2D', W.roofFigure('gable', 27.1).key === '2D'); ok('fig hip 45 -> 2G', W.roofFigure('hip', 45).key === '2G');
let threw = false; try { W.roofFigure('gable', 50); } catch (e) { threw = true; } ok('slope > 45 rejected', threw);
// Small building in Exposure B below 30 ft: Kh uses 15 ft, not 30 ft
r = W.roof({ V: 141, exposure: 'B', h: 13, least: 18, roofType: 'gable', theta: 14.04, A: 10 });
near('B h13 Kh', r.site.Kh, 0.5731, 0.0005); near('B h13 qh', r.site.qh, 29.16, 0.01);
near('B h13 z3 ASD', r.zones.z3.asd, 0.6 * 29.158 * 0.85 * -3.78, 0.05); near('B h13 + ASD', r.pos.asd, 0.6 * 29.158 * 0.85 * 0.78, 0.05);
// optional conservative floor
r = W.roof({ V: 141, exposure: 'B', h: 13, least: 18, roofType: 'gable', theta: 14.04, A: 10, kzMinHeight: 30 });
near('kzMinHeight 30', r.site.Kh, 0.689, 0.001);
near('mean roof height', W.meanRoofHeight(10, 16, 14), 13); near('mean roof height low', W.meanRoofHeight(10, 11, 5), 10);

// ====================================================================================================================
// Review 08 regression cases (v1.2.0). Expected values below come from outside this code:
//   [E1]  ASCE 7-22 Errata 1, effective 20 September 2024, pp. E20 and E32: the Fig. 30.3-2A graph and the commentary
//         equations of Tables C30.3-1, -2, -4, -5, -8 and -9 as ASCE reprints them there.
//   [E2]  ASCE 7-22 Errata 2, effective 27 May 2025, p. E39: the plan of Fig. 30.3-2A (Zone 2 strip 0.6 h, Zone 1 the
//         next 0.6 h, Zone 1' beyond 1.2 h, Zone 3 an L of 0.6 h by 0.2 h at each corner).
//   [IRC] 2024 IRC Table R301.2.1(1) and Figure R301.2.1, as printed on codes.iccsafe.org.
// ====================================================================================================================
const throws = f => { try { f(); return false; } catch (e) { return true; } };
const P = o => W.roof(Object.assign({ V: 160, exposure: 'C', h: 30, roofType: 'gable', theta: 3, A: 10 }, o));
// read through these so that an engine without the v1.2.0 fields fails the case instead of stopping the run
const zp = x => x.zonesPresent || {}, gone = x => (x.zonesAbsent || ['not reported']).join(), note = x => (W.absentNote ? W.absentNote(x) : ['not reported']);

// R1. A zone with no area on the roof is marked absent [E2]. h = 30 ft: 0.4 h = 12, 1.2 h = 36, 2.4 h = 72 ft.
r = P({ least: 20, length: 60 });      // 20 ft is not more than 1.2 h: the two Zone 2 strips meet
ok('R1 narrow low slope: no Zone 1', zp(r).z1 === false && r.zones.z1.present === false && r.geometry.hasField === false);
ok("R1 narrow low slope: no Zone 1'", zp(r).z1p === false && r.geometry.hasInterior === false);
ok('R1 narrow low slope: Zones 2 and 3 remain', zp(r).z2 === true && zp(r).z3 === true && gone(r) === 'z1p,z1');
near('R1 narrow low slope: the least uplift on the roof is the Zone 2 value', Math.max(...Object.keys(r.zones).filter(k => zp(r)[k]).map(k => r.zones[k].strength)), -135.45, 0.02);
ok('R1 the note names what is missing', /no Zone 1 or 1'/.test(note(r).join(' ')));
r = P({ least: 36, length: 100 }); ok('R1 exactly 1.2 h wide: no Zone 1', zp(r).z1 === false);
r = P({ least: 36.1, length: 100 }); ok('R1 just over 1.2 h: Zone 1', zp(r).z1 === true && zp(r).z1p === false);
r = P({ least: 50, length: 100 }); ok("R1 control 100 x 50: Zone 1 but no Zone 1'", zp(r).z1 === true && gone(r) === 'z1p');
r = P({ least: 72, length: 100 }); ok("R1 exactly 2.4 h wide: no Zone 1'", zp(r).z1p === false && zp(r).z1 === true);
r = P({ least: 200, length: 300 }); ok('R1 control wide roof: every zone', gone(r) === '' && note(r).length === 0);
r = P({ least: 10, length: 30 }); ok('R1 0.4 h wide and 1.2 h long or less: Zone 3 only', gone(r) === 'z1p,z1,z2');
r = P({ least: 10, length: 40 }); ok('R1 0.4 h wide but longer than 1.2 h: Zone 2 remains', zp(r).z2 === true && zp(r).z1 === false);
r = P({ least: 10 }); ok('R1 length not given: Zone 2 is kept', zp(r).z2 === true && zp(r).z1 === false);
// gable and hip layouts [IRC Figure R301.2.1]: a field needs more than 2a of width (gable) or 4a (hip). a = 3 ft here.
r = P({ roofType: 'hip', theta: 14, least: 10, length: 30 }); ok('R1 narrow hip: no Zone 1', r.a === 3 && gone(r) === 'z1');
r = P({ roofType: 'hip', theta: 14, least: 12.1, length: 30 }); ok('R1 hip just over 4a: Zone 1', gone(r) === '');
r = P({ roofType: 'gable', theta: 14, least: 6, length: 30 }); ok('R1 gable 2a wide: no Zone 1', gone(r) === 'z1');
r = P({ roofType: 'gable', theta: 36, least: 6, length: 30 }); ok('R1 steep gable 2a wide: no Zone 2 between the corners', gone(r) === 'z2');
r = P({ roofType: 'gable', theta: 14, least: 24, length: 36 }); ok('R1 control gable 24 x 36: every zone', gone(r) === '');

// R2. The slope must be a number. NaN used to fall through every comparison to the 27 to 45 degree gable figure,
// and null or '' used to become 0 degrees.
for (const bad of [undefined, null, '', NaN, 'abc', '4:12', '14 deg', true, Infinity, -0.01, 45.01])
  for (const t of ['gable', 'hip']) ok('R2 slope ' + String(bad) + ' refused (' + t + ')', throws(() => P({ least: 50, roofType: t, theta: bad })));
ok('R2 roofFigure refuses a slope that is not a number', throws(() => W.roofFigure('gable', NaN)) && throws(() => W.roofFigure('hip', undefined)) && throws(() => W.roofFigure('gable', null)));
r = P({ least: 50, theta: '18.43' }); ok('R2 control: numeric text is a number', r.figKey === '2B' && r.theta === 18.43);
r = P({ least: 50, theta: 0 }); ok('R2 control: 0 degrees is a slope', r.figKey === '2A' && r.theta === 0);
r = P({ least: 50, theta: 45, roofType: 'hip' }); ok('R2 control: 45 degrees is in range', r.figKey === '2G');

// R3. Walls: the 10% reduction of Fig. 30.3-1 needs a slope known to be 10 degrees or less. No slope, no reduction.
w = W.walls({ V: 160, exposure: 'C', h: 30, least: 50, A: 10 });
ok('R3 walls without a slope: no reduction', w.slopeReduction === false && w.theta === null); near('R3 walls without a slope: GCp z5', w.gcp.z5, -1.4); near('R3 walls without a slope: GCp +', w.gcp.pos, 1.0);
w = W.walls({ V: 160, exposure: 'C', h: 30, least: 50, A: 10, theta: null }); ok('R3 walls, slope null: no reduction', w.slopeReduction === false);
w = W.walls({ V: 160, exposure: 'C', h: 30, least: 50, A: 10, theta: 'flat' }); ok('R3 walls, slope not a number: no reduction', w.slopeReduction === false);
w = W.walls({ V: 160, exposure: 'C', h: 30, least: 50, A: 10, theta: 10 }); ok('R3 control: 10 degrees is reduced', w.slopeReduction === true); near('R3 control: reduced GCp z5', w.gcp.z5, -1.26);
w = W.walls({ V: 160, exposure: 'C', h: 30, least: 50, A: 10, theta: 0 }); ok('R3 control: 0 degrees is reduced', w.slopeReduction === true && w.theta === 0);
w = W.walls({ V: 160, exposure: 'C', h: 30, least: 50, A: 10, theta: 10.01 }); ok('R3 control: over 10 degrees is not', w.slopeReduction === false);

// R4. Roof shapes the tool does not cover are refused, at every slope.
ok('R4 monoslope over 3 degrees refused', throws(() => P({ least: 50, roofType: 'monoslope', theta: 3.01 })) && throws(() => P({ least: 50, roofType: 'monoslope', theta: 7 })) && throws(() => P({ least: 50, roofType: 'monoslope', theta: 12 })));
r = P({ least: 50, roofType: 'monoslope', theta: 3 }); ok('R4 control: monoslope at 3 degrees is Fig. 30.3-2A', r.figKey === '2A' && r.roofType === 'lowslope');
ok('R4 unknown shape refused at any slope', throws(() => P({ least: 50, roofType: 'Hip', theta: 5 })) && throws(() => P({ least: 50, roofType: 'shed', theta: 2 })) && throws(() => P({ least: 50, roofType: 'Hip', theta: 14 })));
r = P({ least: 50, roofType: undefined, theta: 5 }); ok('R4 control: no shape at 7 degrees or less is Fig. 30.3-2A', r.figKey === '2A');
r = P({ least: 50, roofType: 'flat', theta: 7 }); ok("R4 control: 'flat' at 7 degrees is Fig. 30.3-2A", r.figKey === '2A');
ok('R4 no shape above 7 degrees refused', throws(() => P({ least: 50, roofType: undefined, theta: 7.01 })) && throws(() => P({ least: 50, roofType: 'flat', theta: 7.01 })));

// R5. Lines of the figures that ASCE reprints in Errata 1 [E1], at areas the earlier cases do not use. The expected
// values were worked out for this review from the commentary equations printed there (Tables C30.3-1, -2, -4, -5, -8
// and -9), not from this code.
const g2A = A => W.roof({ V: 140, exposure: 'C', h: 20, least: 100, roofType: 'gable', theta: 3, A }).gcp;
const spot = (name, gcpOf, rows) => { for (const k of Object.keys(rows)) for (const A of Object.keys(rows[k])) near('R5 [E1] ' + name + ' ' + k + ' A' + A, gcpOf(+A)[k], rows[k][A], 0.0006); };
spot('C30.3-2 Fig. 30.3-2A', g2A, {
  pos: { 15: 0.2824, 60: 0.2222, 250: 0.2 }, z1: { 15: -1.6275, 60: -1.3794, 250: -1.1240, 499: -1.0004, 500: -1.0 },
  z2: { 15: -2.2067, 60: -1.8878, 250: -1.5595, 500: -1.4 }, z3: { 15: -3.0134, 60: -2.3755, 250: -1.7189, 500: -1.4 },
  z1p: { 100: -0.9, 300: -0.6614, 1000: -0.4 } });                      // -0.4 at 1,000 sq ft is the value Errata 1 corrects
spot('C30.3-1 Fig. 30.3-1', A => W.walls({ V: 115, exposure: 'C', h: 30, least: 50, theta: 20, A }).gcp, {
  pos: { 30: 0.9157, 75: 0.8455 }, z4: { 30: -1.0157, 75: -0.9455 }, z5: { 30: -1.2315, 75: -1.0909 } });
spot('C30.3-4 Fig. 30.3-2C', A => g('gable', 25, A), {
  pos: { 30: 0.4900, 75: 0.3982 }, z1: { 30: -1.2433, 75: -1.0292 }, z2: { 30: -1.8797, 75: -1.3624 }, z3: { 30: -2.2366, 75: -1.5999 } });
spot('C30.3-5 Fig. 30.3-2D', A => g('gable', 35, A), {
  pos: { 30: 0.7533, 75: 0.6310 }, z1: { 30: -1.3229, 75: -0.9249 }, z2: { 30: -1.6333, 75: -1.3274 }, z3: { 30: -1.9499, 75: -1.4911 } });
spot('C30.3-8 Fig. 30.3-2F', A => g('hip', 25, A), {
  pos: { 30: 0.5092, 75: 0.3500 }, z1: { 30: -1.1137, 75: -0.8750 }, z2: { 30: -1.5229, 75: -1.1249 }, z3: { 30: -1.5229, 75: -1.1249 } });
spot('C30.3-9 Fig. 30.3-2G', A => g('hip', 45, A), {
  pos: { 30: 0.5092, 75: 0.3500 }, z1: { 30: -1.1183, 75: -0.8000 }, z2: { 30: -1.3229, 75: -0.9249 }, z3: { 30: -1.7320, 75: -1.1749 } });

// R6. Printed 2024 IRC values [IRC] for lines that had none: Zone 1 of Fig. 30.3-2B and the whole of Fig. 30.3-2G
// (the IRC row "Hip Roof = 45 degrees").
irc('2B', 'gable', 14, 'z1', 10, 90, -16.2); irc('2B', 'gable', 14, 'z1', 20, 90, -13.9); irc('2B', 'gable', 14, 'z1', 50, 90, -10.9); irc('2B', 'gable', 14, 'z1', 100, 90, -8.6);
irc('2G', 'hip', 45, 'z1', 10, 90, -12.4); irc('2G', 'hip', 45, 'z1', 100, 90, -6.5); irc('2G', 'hip', 45, 'z2', 10, 90, -14.7); irc('2G', 'hip', 45, 'z2', 100, 90, -7.3);
irc('2G', 'hip', 45, 'z3', 10, 90, -19.1); irc('2G', 'hip', 45, 'z3', 100, 90, -8.7); irc('2G', 'hip', 45, 'pos', 10, 90, 6.5); irc('2G', 'hip', 45, 'pos', 100, 90, 3.6);

// R7. Fig. 30.3-2A is deliberately NOT pinned to the 2024 IRC table. The "Gable roof 0 to 7 degrees" block of that table
// prints -46.8 psf for Zone 3 at 100 sq ft and 180 mph, which back-calculates to GCp = -1.40: the 500 sq ft value of the
// figure. Fig. 30.3-2A and Table C30.3-2 [E1] give -2.14 at 100 sq ft, which is -68.7 psf on the same basis. This case
// fails if the low-slope curves are ever "corrected" to the IRC block.
const q180 = 0.6 * 0.85 * 0.00256 * 0.70 * 180 * 180;
near('R7 Fig. 30.3-2A Zone 3 at 100 sq ft, on the IRC basis', q180 * (g2A(100).z3 - 0.18), -68.7, 0.08);
ok('R7 and that is not the IRC block value', Math.abs(q180 * (g2A(100).z3 - 0.18)) > 46.8 + 20);

console.log(fail ? fail + ' of ' + n + ' FAILED' : 'all ' + n + ' checks passed'); process.exit(fail ? 1 : 0);
