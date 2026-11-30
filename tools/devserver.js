'use strict';
/* Local test server: serves public/ and runs the same service code against an in-memory database.
   Sign-in is simulated (pick any email). Not for production.
   usage: node tools/devserver.js [port]   owner (admin) account: owner@gmail.com */
const http = require('http'), fs = require('fs'), path = require('path');
const { FakeDb, FieldValue } = require('../test/fakedb');
const { makeService, AppError, API_NAMES } = require('../functions/src/service');
const { forClient } = require('../functions/src/core');
const { mark } = require('../functions/src/marking');
const { servable } = require('../functions/src/eligibility');
const PORT = +process.argv[2] || 5055, PUB = path.join(__dirname, '../public');
let skew = 0;
const db = new FakeDb();
const { keyResponse } = require('../functions/src/marking');
const ITEMS = Object.fromEntries(require('../functions/data/items.json').map(q => [q.id, q]));
const svc = makeService({ db, FieldValue, now: () => Date.now() + skew, ownerEmails: ['owner@gmail.com'], dataDir: path.join(__dirname, '../functions/data') });
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json' };
http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://x');
  if (url.pathname === '/config.js') { res.writeHead(200, { 'content-type': 'text/javascript' }); return res.end('window.DAP_DEV = true;'); }
  if (url.pathname === '/dev/items') { res.writeHead(200, { 'content-type': 'application/json' }); return res.end(JSON.stringify(Object.values(ITEMS).filter(q => servable(q)).map(q => ({ id: q.id, client: forClient(q, 'ui-test:' + q.id), key: keyResponse(q) })))); }
  if (url.pathname === '/dev/mark' && req.method === 'POST') { let b = ''; for await (const c of req) b += c; const { id, response } = JSON.parse(b); res.writeHead(200, { 'content-type': 'application/json' }); return res.end(JSON.stringify({ ok: mark(ITEMS[id], response) })); }
  if (url.pathname === '/dev/itemkey') { const q = ITEMS[url.searchParams.get('id')]; res.writeHead(200, { 'content-type': 'application/json' }); return res.end(JSON.stringify({ type: q.type, key: keyResponse(q) })); }
  if (url.pathname === '/dev/reset') { db.data = {}; skew = 0; svc._x.content.reset(); res.writeHead(200); return res.end('reset'); }
  if (url.pathname === '/dev/advance') { skew += +url.searchParams.get('ms') || 0; res.writeHead(200); return res.end(String(skew)); }
  if (url.pathname === '/dev/key') { // test harness only: the key for question n of an attempt
    const a = db.data.attempts[url.searchParams.get('a')]; const q = ITEMS[a.itemIds[+url.searchParams.get('n') - 1]];
    res.writeHead(200, { 'content-type': 'application/json' }); return res.end(JSON.stringify({ type: q.type, key: keyResponse(q) }));
  }
  if (url.pathname.startsWith('/api/') && req.method === 'POST') {
    let body = ''; for await (const c of req) body += c;
    const name = url.pathname.slice(5), email = String(req.headers['x-dev-user'] || '');
    const auth = email ? { uid: 'dev-' + email, token: { email, email_verified: true, name: email.split('@')[0], firebase: { sign_in_provider: 'google.com' } } } : null;
    res.writeHead(200, { 'content-type': 'application/json' });
    try {
      if (!API_NAMES.includes(name)) throw new AppError('not-found', 'No such function');
      return res.end(JSON.stringify({ result: await svc[name](auth, (JSON.parse(body || '{}').data) || {}) }));
    } catch (e) { if (!(e instanceof AppError)) console.error(e); return res.end(JSON.stringify({ error: { code: e.code || 'internal', message: e.message } })); }
  }
  let p = path.normalize(path.join(PUB, decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname)));
  if (!p.startsWith(PUB) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end('not found'); }
  res.writeHead(200, { 'content-type': TYPES[path.extname(p)] || 'application/octet-stream' }); fs.createReadStream(p).pipe(res);
}).listen(PORT, () => console.log('DAP dev server on http://127.0.0.1:' + PORT));
