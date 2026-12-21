// Build an offline browser tool or a standalone draft, using the published
// window set as the template. Node built-ins only. No project data is committed.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const read = file => fs.readFileSync(path.join(__dirname, file), 'utf8');
const wind = name => read('../../wind-cc-kit/' + name + '.js');
const json = value => JSON.stringify(value).replace(/</g, '\\u003c');

function once(source, pattern, replacement) {
  const matches = source.split(pattern);
  if (matches.length !== 2) throw new Error('Check window template marker: ' + String(pattern).slice(0, 75));
  return matches.join(replacement);
}

function template() {
  let html = read('window-opening-homeowner-draft.html');
  const projectTag = /<script type="application\/json" id="project">(.*?)<\/script>/s;
  const dwgTag = /^const DWG_SHEETS = (.*);$/m;
  const p = JSON.parse(html.match(projectTag)[1]);
  const source = JSON.parse(html.match(dwgTag)[1]);
  const details = {};
  for (const key of ['Swj','Sjp','Sjs','Sep']) details[key] = source[key];
  // Keep the example's artwork. Remove job-specific instructions and mark
  // the example connections as concepts. Fail visibly if the labels change.
  const wording = {
    Swj: [
      ['IMPACT WINDOW FRAME SET', 'FRAME CONCEPT SHOWN'],
      ['OPENING. NO WOOD BUCK', 'OPENING. VERIFY FIT'],
      ['EXISTING AT OPENINGS 01 AND', 'SILL TYPE, SLOPE AND'],
      ['02, EXTENDED TO THE NEW', 'EXTENSION SUBJECT TO'],
      ['WIDTH TO MATCH. NEW 2" MIN.', 'FIELD REVIEW. DESIGN'],
      ['POURED OR PRE-CAST SILL AT', 'AND DRAINAGE BY'],
      ['OPENING 03', 'THE ENGINEER']
    ],
    Sjp: [
      ['CUT A 4" WIDE ACCESS CHANNEL IN THE OUTSIDE', 'ACCESS THROUGH THE FACE SHELL'],
      ['FACE SHELL, FULL HEIGHT, TO PLACE THE BAR', 'ONLY IF DESIGNED. SIZE AND'],
      ['AND THE GROUT. FORM, GROUT FLUSH, PATCH', 'REPAIR BY THE ENGINEER. VERIFY'],
      ['THE STUCCO TO MATCH', 'FINISH TO MATCH']
    ]
  };
  for (const [key, edits] of Object.entries(wording)) {
    for (const [before, after] of edits)
      details[key].svg = once(details[key].svg, '>' + before + '</text>', '>' + after + '</text>');
    details[key].svg = details[key].svg.replaceAll('>IMPACT WINDOW FRAME</text>', '>WINDOW FRAME</text>');
  }

  // Copy the sheet geometry, never the sample's data, plan, notes or scope.
  const layout = {schema: p.schema, jobType: p.jobType, sheets: p.sheets, criteria: [],
    geometry: {units: 'in', sheets: {}}};
  for (const [no, sheet] of Object.entries(p.geometry.sheets)) {
    layout.geometry.sheets[no] = {panels: sheet.panels.map(panel => {
      if (details[panel.page]) {
        const {scale, ...rest} = panel;
        return {...rest, nts: true, note: 'Concept only / by the engineer'};
      }
      const {x,y,w,h,num,title,size,cls,kind} = panel;
      return {x,y,w,h,num,title: panel.page ? '' : title,size,cls,kind};
    })};
  }
  html = once(html, html.match(projectTag)[1], '%%WINDOW_PROJECT%%');
  html = once(html, html.match(dwgTag)[1], json(details));
  html = once(html, 'function cadPanel(P, p) {',
    read('starter/views.js') + '\nfunction cadPanel(P, p) {\n  if (p.windowView) return windowPanel(P, p);');
  html = once(html, '<b>Florida Building Code, 8th Edition (2023)</b>', '<b>Edition by the engineer</b>');
  html = once(html, 'Engineer of record · seal, signature, date', 'Homeowner draft / not sealed');
  html = once(html, 'Preliminary · for review · not for construction', 'Homeowner draft: not engineered, not for permit');
  html = once(html, 'Example sheet set: window opening modifications', 'Window opening modifications');
  html = once(html, 'Window Opening Modifications · example homeowner draft', 'Window openings · homeowner draft');
  // Keep the native editor and print controls, with only owner fields editable.
  html = once(html, /<h3>Open items to be confirmed<\/h3>[\s\S]*?<h3>Title block<\/h3>/,
    '<h3>Homeowner draft</h3><p>For measurement changes, revise the starter input and rebuild. Engineering decisions remain open.</p>');
  html = once(html, /<h3>Design criteria<\/h3>[\s\S]*?<h3>Save<\/h3>/, '<h3>Save</h3>');
  html = once(html, /<details><summary>Whole project file<\/summary>.*?<\/details>/, '');
  html = once(html, "${field('Checked by', 'people.checkedBy')}", '');
  html = once(html, "${field('Drawn by', 'people.drawnBy')}", '');
  if (!html.includes('%%WINDOW_PROJECT%%')) throw new Error('Missing project placeholder');
  return {html, layout};
}

function buildStarter() {
  const packed = template();
  const scripts = ['cc-wind', 'cc-wind-diagram', 'cc-wind-panels'].map(wind);
  return read('starter/page.html')
    .replace('/* LIBRARIES */', () => scripts.join('\n') + '\n' + read('starter/project.js'))
    .replace('/* BUNDLE */', () => json({...packed, prompt: read('starter/prompt.txt'), sample: read('starter/sample.json')}));
}

if (require.main === module) {
  const [, , out, input] = process.argv;
  if (!out || !out.endsWith('.html') || process.argv.length > 4)
    throw new Error('Usage: node build_starter.js output.html [measurements.json]');
  const content = input
    ? require('./starter/project').makeDraft(template(), JSON.parse(fs.readFileSync(input, 'utf8')),
        require('../../wind-cc-kit/cc-wind-panels'))
    : buildStarter();
  fs.mkdirSync(path.dirname(out), {recursive:true});
  fs.writeFileSync(out, content, {flag: 'wx'});
}
