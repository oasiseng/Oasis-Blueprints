// One input contract for the offline page and the command-line builder.
// Only plain measurements go into the project. Never accept raw panel HTML.
function windowProject(input, layout, kit) {
  const fail = msg => { throw new Error(msg); };
  const plain = (v, key, fields) => {
    if (!v || Array.isArray(v) || typeof v !== 'object') fail(key + ' must be an object.');
    for (const k of Object.keys(v)) if (!fields.split(' ').includes(k)) fail('Unknown ' + key + ' field: ' + k);
  };
  const label = (v, key, max, required = false) => {
    if ((v == null || (typeof v === 'string' && !v.trim())) && !required) return '';   // assistants also write "" for unknown
    if (typeof v !== 'string' || !v.trim() || v.length > max)
      fail(`${key} needs text up to ${max} characters.`);
    return v.trim();
  };
  const measure = (v, key, min = 0.001, max = 1000, required = false) => {
    if (v == null && !required) return null;
    if (!Number.isFinite(v) || v < min || v > max)
      fail(`Check ${key}. This starter expects a number from ${min} to ${max}.`);
    return v;
  };
  const choice = (v, key, choices) => {
    if (v != null && !choices.includes(v)) fail(key + ' must be one of ' + choices.join(', ') + '.');
    return v ?? null;
  };
  plain(input, 'project', 'address locality permit notes widthFt depthFt rectangular wind openings');
  const address = label(input.address, 'Address', 80);
  const locality = label(input.locality, 'Locality', 60);
  const permit = label(input.permit, 'Permit', 34);
  const notes = label(input.notes, 'Notes', 240);
  const W = measure(input.widthFt, 'front width (ft)', 1, 500);
  const D = measure(input.depthFt, 'depth (ft)', 1, 500);
  const rectangle = choice(input.rectangular, 'rectangular', [true, false]) === true && !!W && !!D;
  if (!Array.isArray(input.openings) || !input.openings.length || input.openings.length > 3)
    fail('Include one to three openings. Larger sets need a custom layout.');
  const ids = new Set();
  const openings = input.openings.map((o, i) => {
    plain(o, 'opening', 'id room wall offset kind existingWidth leftAdd width height sill unitWidth unitHeight type approval');
    const id = label(o.id, 'Opening ' + (i + 1) + ' ID', 8, true);
    if (!/^[A-Za-z0-9-]+$/.test(id) || ids.has(id.toUpperCase())) fail('Check for a duplicate or invalid ID: ' + id);
    ids.add(id.toUpperCase());
    const number = (key, min, max, required) => measure(o[key], id + ' ' + key + ' (in)', min, max, required);
    const room = label(o.room, id + ' room', 22, true);
    const kind = choice(o.kind, id + ' kind', ['new', 'widen']);
    if (!kind) fail(id + ' needs a kind (new or widen).');
    const wall = choice(o.wall, id + ' wall', ['front', 'rear', 'left', 'right']);
    const width = number('width', 1, 240, true), height = number('height', 1, 144, true);
    const sill = number('sill', 0, 144), offset = number('offset', 0, 6000);
    const existingWidth = number('existingWidth', 1, 240), leftAdd = number('leftAdd', 0, 240);
    if (kind === 'new' && (existingWidth != null || leftAdd != null)) fail(id + ' is new. Leave existingWidth and leftAdd null.');
    if (existingWidth != null && existingWidth >= width) fail(id + ' needs a wider masonry opening for a widening.');
    if (leftAdd != null && (existingWidth == null || existingWidth + leftAdd > width + 1e-8))
      fail(id + ' leftAdd must fit within the measured increase in width.');
    if (offset != null && (!wall || !rectangle || offset + width > (['left', 'right'].includes(wall) ? D : W) * 12 + 1e-8))
      fail(id + ' offset needs a known rectangular wall, in bounds. Otherwise use null and add a note.');
    return {id, room, kind, wall, offset, width, height, sill, existingWidth, leftAdd,
      unitWidth: number('unitWidth', 0.001, 300), unitHeight: number('unitHeight', 0.001, 200),
      type: label(o.type, id + ' type', 34), approval: label(o.approval, id + ' approval', 32)};
  });
  for (const a of openings) for (const b of openings) {
    if (a !== b && a.wall === b.wall && a.offset != null && b.offset != null &&
        a.offset <= b.offset && a.offset + a.width > b.offset + 1e-8)
      fail('Check overlapping wall offsets at ' + a.id + ' and ' + b.id + '.');
  }

  const w = input.wind ?? {};
  plain(w, 'wind', 'mph exposure meanHeightFt pitch enclosure');
  const spec = {
    sources: {standard:'Starter',riskCategory:'Starter',V:'Owner',exposure:'Owner',enclosure:'Owner',plan:'Owner',h:'Owner'},
    standard: 'ASCE 7-22', riskCategory: 'II', walls_only: true, areas: [10, 20, 50, 100],
    V: measure(w.mph, 'wind speed (mph)', 1, 400),
    exposure: choice(w.exposure, 'exposure', ['B', 'C', 'D']),
    enclosure: choice(w.enclosure, 'enclosure', ['enclosed', 'partiallyOpen', 'partiallyEnclosed']),
    h: measure(w.meanHeightFt, 'mean roof height (ft)', 1, 60),
    roof: {pitch: measure(w.pitch, 'roof pitch', 0, 12)},
    plan: {width: W, length: D}
  };
  const wind = kit.render(spec);
  // The kit's short class names (pt, s, open) are also title-block styles in the template: prefix them, as build_example.py
  // does, or the pressure table prints at title size. The zone drawing's own SVG classes stay as they are.
  wind.css = wind.css.replace(/\.ccw \.(\w+)/g, '.ccw .ccw-$1').replaceAll('td.s{', 'td.ccw-s{');
  for (const key of ['parameters', 'zones', 'pressures'])
    wind[key] = wind[key].split(/(<svg[\s\S]*?<\/svg>)/).map((part, i) => i % 2 ? part :
      part.replace(/class="([^"]*)"/g, (_, names) => 'class="' + names.split(/\s+/).map(n => n === 'ccw' ? n : 'ccw-' + n).join(' ') + '"')).join('');
  const stop = [...wind.result.open, ...wind.result.unsupported];
  const fit = openings.filter(o => (o.unitWidth != null && o.unitWidth >= o.width) ||
    (o.unitHeight != null && o.unitHeight >= o.height)).map(o => o.id);
  const missing = openings.filter(o => !o.wall || o.offset == null || o.sill == null ||
    (o.kind === 'widen' && o.leftAdd == null)).map(o => o.id);
  const openItems = [
    ['site', 'Site and records', 'Verify address, survey, applicable code, permits and site location.'],
    ['layout', 'Measurements', 'Verify wall positions, widths, heights, sills and widening sides.' +
      (missing.length ? ' Incomplete: ' + missing.join(', ') + '.' : '')],
    ['wind', 'Wind and pressures', 'Confirm speed, exposure, enclosure, dimensions, zones, effective areas and kit factors.' +
      (stop.length ? ' Pending: ' + stop.join(', ') + '.' : '')],
    ['product', 'Units and fit', 'Check dimensions, approvals, impact, glazing, pressure ratings and installation clearances.' +
      (fit.length ? ' No nominal clearance: ' + fit.join(', ') + '.' : '')],
    ['install', 'Installation', 'Confirm frame, buck, shims, anchors, edge distances, flashing and sill drainage.'],
    ['beam', 'Existing construction', 'Verify bearing, beam, reinforcement, slab, footing and load path. Lintel by the engineer.'],
    ['jamb', 'Jambs', 'Access, reinforcement size, position, grade, laps and grout by the engineer.'],
    ['dowel', 'Connections', 'Dowel, adhesive, substrate, hole, embedment and curing by the engineer.'],
    ['support', 'Before work', 'Resolve utilities, temporary support, removal limits, inspection and release sequence.']
  ].map(([key, title, text]) => ({key, title, text}));
  const esc = t => String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const red = t => '<span style="color:var(--eor)">' + esc(t) + '</span>';
  const dim = x => x == null ? 'TBC' : x + '"';
  const pair = (x, y) => dim(x) + ' × ' + dim(y);
  const table = (head, rows) => '<table class="g"><thead><tr>' + head.map(t => '<th>' + t + '</th>').join('') +
    '</tr></thead><tbody>' + rows.map(row => '<tr>' + row.map(t => '<td>' + esc(t) + '</td>').join('') + '</tr>').join('') + '</tbody></table>';
  const review = 'Homeowner draft: not engineered, not for permit';
  const P = JSON.parse(JSON.stringify(layout));
  P.project = {title: 'Window opening modifications', subtitle: review, number: 'Draft', address, locality: locality || 'To verify', permit};
  P.status = 'draft';
  P.people = {drawnBy: 'Owner', checkedBy: ''};
  P.firm = {wordmark: 'Owner review', lines: []};
  P.issue = {date: '', revisions: []};
  P.openItems = openItems;
  P.summary = {headline: 'Window openings in existing block walls',
    text: 'Review the masonry changes and window installation together. Red items need confirmation by the engineer.'};
  P.geometry.source = 'Oasis Blueprints window starter';
  const sheets = P.geometry.sheets;
  const [, scope, basis, index, params, site, zones, sizes, pressures, products, items, notesPanel] = sheets['S0.0'].panels;
  scope.html = '<p>One-story house with 8" concrete block walls. This draft covers the structural opening changes and window installation.</p>' +
    openings.map(o => `<p><b>${esc(o.id)} · ${esc(o.room)}</b> / ${o.wall || 'wall to verify'}<br>${o.kind === 'new' ? 'New opening' : 'Widen from ' + dim(o.existingWidth) + ' to'} ${pair(o.width, o.height)}. Sill ${dim(o.sill)}.</p>`).join('') +
    (permit ? '<p>Permit reference ' + esc(permit) + '</p>' : '') +
    (notes ? '<p><b>Owner notes</b><br>' + esc(notes) + '</p>' : '');
  basis.html = '<p>Owner data from the project worksheet. Dimensions in inches unless marked otherwise. TBC means to be confirmed.</p><p>' +
    red('No work authorized. Have a licensed engineer check all three sheets before permitting or construction.') + '</p>';
  index.html = table(['Sheet', 'Contents'], P.sheets.map(s => [s.no, s.name]));
  params.html = wind.css + '<style>.nat .ccw{font-size:11.5pt}.nat .ccw .ccw-pt td{color:var(--eor)}</style>' + wind.parameters +
    '<p>' + red('Owner inputs and kit assumptions for review. Pitch ' +
      (spec.roof.pitch == null ? 'unknown (no slope reduction)' : spec.roof.pitch + ' in 12') + '.') + '</p>';
  site.title = 'Site information';
  site.html = '<p><b>' + esc(address || 'Address pending') + '</b><br>' + esc(locality) + '</p><p>' +
    red('Attach the survey or parcel map. Lot lines, setbacks and building location have not been established.') + '</p>' +
    table(['ID', 'Wall', 'From left end'], openings.map(o => [o.id, o.wall || 'TBC', dim(o.offset)])) +
    '<p>Offsets run from the left end of each wall as viewed from outside. See 1/A1.0.</p>';
  zones.html = wind.zones;
  pressures.title = 'Wall pressures (ASD) · engineer to confirm';
  pressures.html = wind.pressures + '<p>' + red('Reference areas only. Engineer to confirm all inputs, zones and pressures.') + '</p>';
  sizes.title = 'Masonry openings and quoted units';
  sizes.html = table(['ID', 'Room', 'Opening', 'Unit'], openings.map(o =>
    [o.id, o.room, pair(o.width, o.height), pair(o.unitWidth, o.unitHeight)])) +
    '<p>Width × height. Check all fit requirements against the approval before ordering or cutting.</p>' +
    (fit.length ? '<p>' + red('No nominal clearance at ' + fit.join(', ') + '. Resolve dimensions with supplier.') + '</p>' : '');
  products.title = 'Products from owner records · verify';
  products.html = table(['ID', 'Unit description', 'Approval to verify'], openings.map(o => [o.id, o.type || 'TBC', o.approval || 'TBC']));
  items.html = openItems.map((o,i) => `<p style="color:var(--eor);margin-bottom:.025in"><b>${i+1}. ${o.title}.</b> ${esc(o.text)}</p>`).join('');
  // Give the verification list the lower strip. No sample specifications or design loads.
  items.h = 5.44;
  notesPanel.y = 16.6;
  notesPanel.h = 6;
  notesPanel.title = 'Structural review and field checks';
  notesPanel.columns = 3;
  notesPanel.fill = 'balance';
  notesPanel.size = 12;
  notesPanel.html = [
    ['01 / Verify the record', 'Compare the measured openings with the original construction and any later work. Check for utilities, nearby corners and other openings before defining the limits of work.', 'The drawings show only the openings in the worksheet. Hatching inside an opening identifies widening only where the split is known. No wall is assumed to be unreinforced or nonbearing.'],
    ['02 / Establish the load path', 'The engineer checks the existing support over each opening, reactions at its ends and how those forces reach the foundation.', 'Details 4 to 6 on S1.0 illustrate connection concepts. Dimensions and materials for construction require an engineered design.'],
    ['03 / Coordinate the windows', 'Compare masonry and unit dimensions with the installer. Verify product limitations, frame anchorage, water protection and access for inspection.', 'The permit reference identifies a record only. Verify which work it covers and which additional approvals are required.']
  ].map(([h, a, b]) => `<div style="break-inside:avoid"><h4>${h}</h4><p>${a}</p><p>${b}</p></div>`).join('');
  const A = sheets['A1.0'], S = sheets['S1.0'];
  P.windowData = {W, D, rectangle, openings};
  A.panels[0].windowView = 'plan';
  A.panels[0].title = rectangle ? 'Exterior wall plan' : 'Opening locations / wall segments';
  A.panels[7].html = '<p>Face each wall from outside. Width and height refer to masonry. Sills are measured from the slab. If unknown, the view is cropped at the opening.</p>' +
    '<p>Existing heads and sills are retained for widening. An unconfirmed widening split is not drawn as a cut.</p>' +
    '<p>Glass and frame symbols do not identify a particular product. Detail 8 is for discussion only.</p>' +
    openings.map(o => `<h4>${esc(o.id)} / ${esc(o.room)}</h4><p>${o.wall || 'Wall TBC'} · ${dim(o.offset)} from left end</p><p>${o.kind === 'new' ? 'New opening' : o.leftAdd == null ? red('Widening split TBC') : 'Add ' + dim(o.leftAdd) + ' left and ' + dim(+(o.width - o.existingWidth - o.leftAdd).toFixed(6)) + ' right'}</p>`).join('');
  for (let i = 0; i < 3; i++) {
    const o = openings[i];
    for (const [slot, kind] of [[A.panels[1+2*i], 'existing'], [A.panels[2+2*i], 'proposed'], [S.panels[[0,1,3][i]], 'structure']]) {
      slot.title = o ? o.id + ' / ' + (kind === 'structure' ? o.room : kind) : 'Reserved';
      slot.index = i;
      if (o) slot.windowView = kind;
      else slot.html = '<p>No opening in this slot.</p>';
    }
  }
  S.panels[6].title = 'Review before work';
  S.panels[6].html = '<ol><li>Verify dimensions, product data and any permit scope.</li><li>Locate concealed services and reinforcement.</li><li>Obtain engineering for lintels, jambs, anchorage and temporary support.</li><li>Confirm approvals, inspection stages and release criteria.</li></ol><p>' + red('No demolition or drilling from this draft.') + '</p>';
  S.panels[7].title = 'Head support / engineer to confirm';
  S.panels[7].html = table(['ID', 'Existing width', 'Proposed width'], openings.map(o => [o.id, o.kind === 'new' ? 'None' : dim(o.existingWidth), dim(o.width)])) +
    '<p>' + red('Verify the existing tie beam and bearing at every opening. Any required lintel is by the engineer.') + '</p>';
  return P;
}

function makeDraft(bundle, input, kit) {
  const project = windowProject(input, bundle.layout, kit);
  const data = JSON.stringify(project).replace(/</g, '\\u003c');
  return bundle.html.replace('%%WINDOW_PROJECT%%', () => data);
}
if (typeof module === 'object' && module.exports) module.exports = {makeDraft};
