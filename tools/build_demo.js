'use strict';
/* Builds the browser demo: the real service bundled for the page, a content subset (Section 0 and the first
   two lessons of each section, their questions, the taster questions and enough exam questions for mocks),
   and the front end. usage: node tools/build_demo.js [out dir]   (default ../demo_out) */
const fs = require('fs'), path = require('path');
const esbuild = require('esbuild');
const ROOT = path.join(__dirname, '..'), OUT = path.resolve(process.argv[2] || path.join(ROOT, '../demo_out'));
const SRC = path.join(ROOT, 'demo_src');
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(path.join(OUT, 'data'), { recursive: true });

const items = JSON.parse(fs.readFileSync(path.join(ROOT, 'functions/data/items.json'), 'utf8'));
const sections = JSON.parse(fs.readFileSync(path.join(ROOT, 'functions/data/lessons.json'), 'utf8'));
const keepLessons = JSON.parse(fs.readFileSync(path.join(SRC, 'demo_lesson_ids.json'), 'utf8'));
const extra = new Set(JSON.parse(fs.readFileSync(path.join(SRC, 'demo_item_ids.json'), 'utf8')));
const subset = sections.map(s => ({ ...s, lessons: s.lessons.filter(l => (keepLessons[s.section] || []).includes(l.id)) }));
const ref = new Set();
subset.forEach(s => s.lessons.forEach(l => (l.screens || []).forEach(sc => {
  if (sc.item) ref.add(sc.item);
  if (Array.isArray(sc.items) && typeof sc.items[0] === 'string') sc.items.forEach(i => ref.add(i));
})));
const its = items.filter(q => ref.has(q.id) || q.taster || extra.has(q.id));
fs.writeFileSync(path.join(OUT, 'data/items.json'), JSON.stringify(its));
fs.writeFileSync(path.join(OUT, 'data/lessons.json'), JSON.stringify(subset));
const priv = {};
its.forEach(q => (q.reasoning_images || []).forEach(f => { const p = path.join(ROOT, 'functions/data/private_media', path.basename(f)); if (fs.existsSync(p)) priv[path.basename(f)] = fs.readFileSync(p).toString('base64'); }));
fs.writeFileSync(path.join(OUT, 'data/private.json'), JSON.stringify(priv));

// front end and the media the subset uses
const cp = (rel) => { const a = path.join(ROOT, 'public', rel), b = path.join(OUT, rel); fs.mkdirSync(path.dirname(b), { recursive: true }); fs.copyFileSync(a, b); };
cp('app.css'); fs.readdirSync(path.join(ROOT, 'public/js')).forEach(f => cp('js/' + f));
const media = new Set(); its.forEach(q => (q.images || []).forEach(m => media.add(m)));
const walk = o => { if (Array.isArray(o)) return o.forEach(walk); if (o && typeof o === 'object') { if (typeof o.src === 'string' && o.src.startsWith('content/')) media.add(o.src); Object.values(o).forEach(walk); } };
walk(subset);
let missing = 0; media.forEach(m => { if (fs.existsSync(path.join(ROOT, 'public', m))) cp(m); else missing++; });

esbuild.buildSync({ entryPoints: [path.join(SRC, 'entry.js')], bundle: true, minify: true, format: 'iife', platform: 'browser', outfile: path.join(OUT, 'demo.js'),
  alias: { fs: path.join(SRC, 'shim-fs.js'), path: path.join(SRC, 'shim-path.js'), crypto: path.join(SRC, 'shim-crypto.js') }, logLevel: 'error' });

const pubIndex = fs.readFileSync(path.join(ROOT, 'public/index.html'), 'utf8');
const title = (pubIndex.match(/<title>[^<]*<\/title>/) || ['<title>DAP Learn &amp; Practice</title>'])[0];
fs.writeFileSync(path.join(OUT, 'index.html'), `<meta charset="utf-8">
${title}
<meta name="description" content="Demo of the OOW (Unlimited) digital assessment preparation platform">
<link rel="stylesheet" href="app.css">
<script>window.DAP_DEV = true; window.DAP_DEMO_MODE = true;</script>
<header class="top">
  <div class="brand"><span class="logo" aria-hidden="true"></span><span>DAP Learn &amp; Practice</span><small>OOW (Unlimited) · demo</small></div>
  <nav id="topnav" aria-label="Main"></nav>
  <div id="who"></div>
</header>
<main id="main" tabindex="-1"><div class="card center"><p>Loading the demo…</p></div></main>
<div id="toast" role="status" aria-live="polite"></div>
<script src="demo.js"></script>
${fs.readdirSync(path.join(ROOT, 'public/js')).length ? ['core', 'items', 'exam', 'learn', 'practice', 'progress', 'staff', 'boot'].map(f => `<script src="js/${f}.js"></script>`).join('\n') : ''}
`);
const count = d => fs.readdirSync(d, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? count(path.join(d, e.name)) : 1), 0);
const size = d => fs.readdirSync(d, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? size(path.join(d, e.name)) : fs.statSync(path.join(d, e.name)).size), 0);
console.log(`questions ${its.length} lessons ${subset.reduce((n, s) => n + s.lessons.length, 0)} media ${media.size - missing} (missing ${missing}) files ${count(OUT)} MB ${(size(OUT) / 1e6).toFixed(1)}`);
