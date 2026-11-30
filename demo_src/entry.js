'use strict';
/* The demo: the real service code and an in-memory database running in the page, with simulated sign-in.
   Built by tools/build_demo.js. Nothing is saved: everything resets when the page reloads. */
globalThis.process = globalThis.process || { env: {} };
globalThis.Buffer = globalThis.Buffer || { byteLength: s => new TextEncoder().encode(String(s)).length };
const fsShim = require('fs');
const { makeService } = require('../functions/src/service');
const { FakeDb, FieldValue } = require('../test/fakedb');
const { keyResponse } = require('../functions/src/marking');

let svc = null, ready = null, shift = 0;          // shift: demo clock offset, used to create example history
const ADMIN = 'admin.demo@gmail.com';
const PEOPLE = [{ email: 'lecturer.demo@gmail.com', name: 'Demo Lecturer', role: 'faculty' },
  { email: 'student.full@gmail.com', name: 'Asha Student', cohort: 'DEMO' },
  { email: 'student.taster@gmail.com', name: 'Ravi Taster', cohort: 'DEMO' }];
const auth = email => ({ uid: 'demo-' + email, token: { email, email_verified: true, name: email.split('@')[0], firebase: { sign_in_provider: 'google.com' } } });

async function start() {
  const [items, lessons, priv] = await Promise.all(['data/items.json', 'data/lessons.json', 'data/private.json'].map(f => fetch(f).then(r => r.text())));
  fsShim.files['/data/items.json'] = items; fsShim.files['/data/lessons.json'] = lessons;
  Object.entries(JSON.parse(priv)).forEach(([k, b64]) => { fsShim.files['/data/private_media/' + k] = { b64 }; });
  svc = makeService({ db: new FakeDb(), FieldValue, now: () => Date.now() - shift, ownerEmails: [ADMIN], dataDir: '/data' });
  const A = auth(ADMIN);
  await svc.me(A);
  await svc.adminAddPeople(A, { entries: PEOPLE });
  await svc.adminUpdatePerson(A, { email: 'student.full@gmail.com', accessUntil: Date.now() + 365 * 864e5 });
  await svc.adminCreateCodes(A, { count: 3, maxUses: 5, durationDays: 90, cohort: 'DEMO', note: 'Demo codes' });
  await svc.adminSeedContent(A);
  await sampleHistory();
}

/* Example history for the student with full access: two earlier mocks (24 and 29) and 40 practice answers,
   so that Progress and the staff analytics have something to show. */
async function sampleHistory() {
  const S = auth('student.full@gmail.com'), c = await svc._x.content.get();
  const answer = (q, right) => right ? keyResponse(q) : null;
  for (const [daysAgo, score, minutes] of [[12, 24, 82], [5, 29, 76]]) {
    shift = daysAgo * 864e5;
    const ex = await svc.examStart(S, { declaration: true });
    const att = (await svc._x.db.collection('attempts').doc(ex.attemptId).get()).data();
    for (let n = 0; n < 36; n++) await svc.examSave(S, { attemptId: ex.attemptId, n: n + 1, response: answer(c.byId[att.itemIds[n]], n < score) });
    shift -= minutes * 60000;
    await svc.examSubmit(S, { attemptId: ex.attemptId });
  }
  shift = 2 * 864e5;
  const qs = c.practiceAll.slice(0, 40);
  for (let k = 0; k < qs.length; k++) await svc.practiceCheck(S, { id: qs[k].id, response: answer(qs[k], k % 4 !== 0) });
  shift = 0;
}

window.DAP_DEMO = {
  people: [{ email: ADMIN, label: 'Admin' }, ...PEOPLE.map(p => ({ email: p.email, label: p.role === 'faculty' ? 'Faculty' : p.email.includes('taster') ? 'Student without a code' : 'Student with full access' }))],
  ready: () => ready || (ready = start()),
  call: async (name, data, email) => {
    await window.DAP_DEMO.ready();
    if (typeof svc[name] !== 'function' || name === 'sweepExpired') { const e = new Error('No such function'); e.code = 'not-found'; throw e; }
    try { return JSON.parse(JSON.stringify((await svc[name](email ? auth(email) : null, JSON.parse(JSON.stringify(data || {})))) ?? null)); }
    catch (err) { const e = new Error(err.message); e.code = err.code || 'internal'; if (!err.code) console.error(err); throw e; }
  },
  codes: async () => (await window.DAP_DEMO.call('adminCodes', {}, ADMIN)).codes.map(c => c.code)
};
