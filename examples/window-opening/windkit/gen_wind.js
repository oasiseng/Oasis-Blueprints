// Runs the wind-cc-kit on wind_spec.json and writes wind.json: the three panels as HTML, their stylesheet, and the numbers.
const fs = require('fs'), path = require('path');
const K = require('./cc-wind-panels.js');
const spec = JSON.parse(fs.readFileSync(path.join(__dirname, 'wind_spec.json'), 'utf8'));
const out = K.render(spec), c = out.result;
const nums = { h: c.h, theta: c.theta, site: c.site, areas: c.areas, a: c.walls[0].a,
  walls: c.walls.map(x => ({ A: x.A, pos: x.pos.asd, z4: x.z4.asd, z5: x.z5.asd })),
  roofs: c.roofs.map(x => ({ A: x.A, pos: x.pos.asd, z1: x.zones.z1.asd, z2: x.zones.z2.asd, z3: x.zones.z3.asd, fig: x.fig })) };
const json = JSON.stringify({ css: out.css, parameters: out.parameters, zones: out.zones, pressures: out.pressures, nums }, null, 1);
if (process.argv.includes('--stdout')) {
  process.stdout.write(json);
} else {
  fs.writeFileSync(path.join(__dirname, 'wind.json'), json);
  console.log(JSON.stringify(nums, null, 0));
}
