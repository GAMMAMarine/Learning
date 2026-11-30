'use strict';
const test = require('node:test'), assert = require('node:assert');
const path = require('path');
const { FakeDb, FieldValue } = require('./fakedb');
const { makeService, CLIENT_FIELDS } = require('../functions/src/service');
const { keyResponse } = require('../functions/src/marking');
const items = require('../functions/data/items.json');
const byId = Object.fromEntries(items.map(q => [q.id, q]));

let clock = Date.UTC(2026, 9, 28, 9, 0, 0);
const db = new FakeDb();
const svc = makeService({ db, FieldValue, now: () => clock, ownerEmails: ['owner@gmail.com'], dataDir: path.join(__dirname, '../functions/data') });
const auth = (uid, email, extra = {}) => ({ uid, token: { email, email_verified: true, firebase: { sign_in_provider: 'google.com' }, ...extra } });
const OWNER = auth('u-owner', 'owner@gmail.com'), STU = auth('u-stu', 'cadet.one@gmail.com'), STU2 = auth('u-stu2', 'cadet.two@gmail.com');
const FAC = auth('u-fac', 'lecturer@training.example'), STRANGER = auth('u-x', 'stranger@gmail.com');
const rejects = async (p, code) => { await assert.rejects(p, e => e.code === code || (console.error(e), false)); };
const KEYS = ['key', 'answer_text', 'reasoning', 'why_wrong', 'reasoning_images', 'interchangeable_gaps', 'interchangeable_positions', 'exclusions', 'enemies'];

test('sign-in rules', async () => {
  assert.equal((await svc.me(STRANGER)).enrolled, false);
  await rejects(svc.me(null), 'unauthenticated');
  await rejects(svc.me(auth('u-p', 'p@gmail.com', { firebase: { sign_in_provider: 'password' } })), 'permission-denied');
  await rejects(svc.me(auth('u-v', 'v@gmail.com', { email_verified: false })), 'permission-denied');
  const o = await svc.me(OWNER); assert.equal(o.role, 'admin'); assert.equal(o.access.full, true);
  await rejects(svc.tasterList(STRANGER), 'permission-denied');
});

test('admin adds people; students must be Gmail', async () => {
  const r = await svc.adminAddPeople(OWNER, { entries: [
    { email: 'Cadet.One@gmail.com', name: 'Cadet One', cohort: 'OCT26' }, { email: 'cadet.two@gmail.com' },
    { email: 'lecturer@training.example', role: 'faculty' }, { email: 'bad@yahoo.com' }, { email: 'nonsense' }] });
  assert.deepEqual(r.added, ['cadet.one@gmail.com', 'cadet.two@gmail.com', 'lecturer@training.example']);
  assert.equal(r.rejected.length, 2);
  await rejects(svc.adminAddPeople(STU, { entries: [{ email: 'x@gmail.com' }] }), 'permission-denied');
  await rejects(svc.adminAddPeople(FAC, { entries: [{ email: 'x@gmail.com' }] }), 'permission-denied');
  const me = await svc.me(STU); assert.equal(me.role, 'student'); assert.equal(me.access.full, false); assert.equal(me.cohort, 'OCT26');
  assert.equal((await svc.me(FAC)).role, 'faculty');
  await rejects(svc.adminUpdatePerson(OWNER, { email: 'owner@gmail.com', role: 'student' }), 'failed-precondition');
  // owner and self guards also apply when re-adding; students must be Gmail when a role changes
  const r2 = await svc.adminAddPeople(OWNER, { entries: [{ email: 'owner@gmail.com', role: 'student' }] });
  assert.equal(r2.rejected.length, 1);
  await rejects(svc.adminUpdatePerson(OWNER, { email: 'lecturer@training.example', role: 'student' }), 'failed-precondition');
  await rejects(svc.adminUpdatePerson(OWNER, { email: '' }), 'invalid-argument');
  // re-adding without a role keeps the current role
  await svc.adminAddPeople(OWNER, { entries: [{ email: 'staff.gmail@gmail.com', role: 'faculty' }] });
  await svc.adminAddPeople(OWNER, { entries: [{ email: 'staff.gmail@gmail.com', name: 'Renamed' }] });
  assert.equal((await db.collection('allowlist').doc('staff.gmail@gmail.com').get()).data().role, 'faculty');
  await rejects(svc.adminUpdatePerson(OWNER, { email: 'cadet.two@gmail.com' }), 'invalid-argument');
  await rejects(svc.adminUpdatePerson(OWNER, { email: 'cadet.two@gmail.com', accessUntil: 'soon' }), 'invalid-argument');
  // access can be set before the student first signs in
  await svc.adminAddPeople(OWNER, { entries: [{ email: 'early@gmail.com' }] });
  await svc.adminUpdatePerson(OWNER, { email: 'early@gmail.com', accessUntil: clock + 86400000 });
  assert.equal((await svc.me(auth('u-early', 'early@gmail.com'))).access.full, true);
  await svc.adminUpdatePerson(OWNER, { email: 'early@gmail.com', accessUntil: null });
  assert.equal((await svc.me(auth('u-early', 'early@gmail.com'))).access.full, false);
});

test('taster: 27 items, no keys sent, checked on the server', async () => {
  const t = await svc.tasterList(STU);
  const all = t.sections.flatMap(s => s.items);
  assert.equal(t.sections.length, 9); assert.equal(all.length, 27);
  all.forEach(q => { KEYS.forEach(k => assert.equal(q[k], undefined, k)); assert.equal(byId[q.id].exam_eligible, false); });
  const q = byId[all[0].id];
  const ok = await svc.tasterCheck(STU, { id: q.id, response: keyResponse(q) }); assert.equal(ok.correct, true);
  const bad = await svc.tasterCheck(STU, { id: q.id, response: null }); assert.equal(bad.correct, false); assert.ok(bad.reasoning);
  const examItem = items.find(x => x.exam_eligible);
  await rejects(svc.tasterCheck(STU, { id: examItem.id, response: keyResponse(examItem) }), 'not-found');
});

test('exam needs full access; codes unlock it', async () => {
  await rejects(svc.examStart(STU, { declaration: true }), 'permission-denied');
  await rejects(svc.redeemCode(STU, { code: 'DAP-AAAA-AAAA' }), 'failed-precondition');
  await rejects(svc.adminCreateCodes(FAC, { count: 1 }), 'permission-denied');
  const { codes } = await svc.adminCreateCodes(OWNER, { count: 2, maxUses: 1, durationDays: 90, cohort: 'OCT26' });
  assert.match(codes[0], /^DAP-[A-Z2-9]{4}-[A-Z2-9]{4}$/);
  const r = await svc.redeemCode(STU, { code: codes[0].toLowerCase() });
  assert.equal(r.accessUntil, clock + 90 * 86400000);
  await rejects(svc.redeemCode(STU2, { code: codes[0] }), 'failed-precondition'); // used up
  await svc.adminRevokeCode(OWNER, { code: codes[1] });
  await rejects(svc.redeemCode(STU2, { code: codes[1] }), 'failed-precondition'); // revoked
  assert.equal((await svc.me(STU)).access.full, true);
  // brute-force throttle: 8 tries an hour, counted atomically even when sent in parallel (STU2 has used 2)
  const par = await Promise.allSettled(Array.from({ length: 10 }, (_, i) => svc.redeemCode(STU2, { code: 'DAP-ZZZZ-ZZ' + String(i).padStart(2, 'A') })));
  assert.equal(par.filter(r => r.reason && r.reason.code === 'resource-exhausted').length, 4);
  clock += 3600001;
  // parallel redemption of a single-use code: exactly one wins
  const one = (await svc.adminCreateCodes(OWNER, { count: 1, maxUses: 1, durationDays: 10 })).codes[0];
  const A3 = auth('u-a3', 'cadet.three@gmail.com'); await svc.adminAddPeople(OWNER, { entries: [{ email: 'cadet.three@gmail.com' }] });
  const race = await Promise.allSettled([svc.redeemCode(STU2, { code: one }), svc.redeemCode(A3, { code: one })]);
  assert.equal(race.filter(r => r.status === 'fulfilled').length, 1);
  // multi-use code extends from current expiry
  const m = (await svc.adminCreateCodes(OWNER, { count: 1, maxUses: 3, durationDays: 30 })).codes[0];
  const r2 = await svc.redeemCode(STU, { code: m }); assert.equal(r2.accessUntil, r.accessUntil + 30 * 86400000);
  await rejects(svc.redeemCode(STU, { code: m }), 'already-exists');
});

let attemptId, paper;
test('exam: 36 questions to the blueprint, no keys on the device', async () => {
  await rejects(svc.examStart(STU, {}), 'failed-precondition'); // declaration
  paper = await svc.examStart(STU, { declaration: true });
  attemptId = paper.attemptId;
  assert.equal(paper.questions.length, 36);
  assert.equal(paper.deadline - paper.startedAt, 90 * 60000);
  const s = JSON.stringify(paper);
  paper.questions.forEach(q => { KEYS.forEach(k => assert.equal(q[k], undefined, k)); assert.equal(q.id, undefined); assert.equal(q.outcome, undefined); });
  // no reasoning text from any item appears in what the device receives
  const ids = (await db.collection('attempts').doc(attemptId).get()).data().itemIds;
  ids.forEach(id => { const q = byId[id]; assert.ok(q.exam_eligible); assert.ok(!s.includes(q.reasoning.slice(0, 60)), 'reasoning leaked ' + id); });
  assert.equal(new Set(ids).size, 36);
  [1, 2, 3].forEach(v => assert.equal(ids.slice((v - 1) * 12, v * 12).every(id => byId[id].voyage_section === v), true));
  // resuming returns the same paper
  const again = await svc.examStart(STU, { declaration: true });
  assert.equal(again.attemptId, attemptId);
  await rejects(svc.examGet(STU2, { attemptId }), 'not-found'); // another student's attempt
});

test('exam: save, mark on submit, review gives reasoning for wrong answers only', async () => {
  const ids = (await db.collection('attempts').doc(attemptId).get()).data().itemIds;
  for (let i = 0; i < 30; i++) await svc.examSave(STU, { attemptId, n: i + 1, response: keyResponse(byId[ids[i]]) }); // 30 right
  await svc.examSave(STU, { attemptId, n: 31, flagged: true });
  await rejects(svc.examSave(STU, { attemptId, n: 37, response: 1 }), 'invalid-argument');
  await rejects(svc.examSave(STU, { attemptId, n: 32 }), 'invalid-argument');
  await rejects(svc.examSave(STU, { attemptId, n: 32, response: [[1]] }), 'invalid-argument');
  await rejects(svc.examSave(STU, { attemptId, n: 32, response: { '': 'x' } }), 'invalid-argument');
  await rejects(svc.examSave(STU, { attemptId, n: 32, response: { __x__: 'x' } }), 'invalid-argument');
  // an older save that arrives late never overwrites a newer one
  const k33 = keyResponse(byId[ids[32]]);
  await svc.examSave(STU, { attemptId, n: 33, response: k33, seq: 5 });
  const late = await svc.examSave(STU, { attemptId, n: 33, response: null, seq: 4 }); assert.equal(late.stale, true);
  assert.deepEqual((await db.collection('attempts').doc(attemptId).get()).data().responses['33'], k33);
  await svc.examSave(STU, { attemptId, n: 33, response: null, seq: 6 });
  await rejects(svc.examResult(STU, { attemptId }), 'failed-precondition');
  clock += 40 * 60000;
  const res = await svc.examSubmit(STU, { attemptId });
  assert.equal(res.score, 30); assert.equal(res.passed, true); assert.equal(res.timeUsedMs, 40 * 60000);
  assert.equal(res.bySection.reduce((s, x) => s + x.of, 0), 36);
  res.review.forEach(r => { if (r.correct) { assert.equal(r.key, undefined); assert.equal(r.reasoning, undefined); } else { assert.ok(r.key && r.reasoning && r.lesson); } });
  assert.equal(res.review.filter(r => !r.correct).length, 6);
  assert.equal(res.review[30].flagged, true);
  await rejects(svc.examSave(STU, { attemptId, n: 1, response: 0 }), 'failed-precondition');
  const again = await svc.examSubmit(STU, { attemptId }); assert.equal(again.score, 30); // idempotent
  const al = (await db.collection('allowlist').doc('cadet.one@gmail.com').get()).data();
  assert.equal(al.attempts, 1); assert.equal(al.best, 30);
});

test('races: two starts give one attempt; a save racing a submit is either marked or refused', async () => {
  const S = auth('u-race', 'race@gmail.com');
  await svc.adminAddPeople(OWNER, { entries: [{ email: 'race@gmail.com' }] });
  await svc.adminUpdatePerson(OWNER, { email: 'race@gmail.com', accessUntil: clock + 86400000 * 30 });
  const [p1, p2] = await Promise.all([svc.examStart(S, { declaration: true }), svc.examStart(S, { declaration: true })]);
  assert.equal(p1.attemptId, p2.attemptId);
  const ids = (await db.collection('attempts').doc(p1.attemptId).get()).data().itemIds;
  const res = await Promise.allSettled([svc.examSave(S, { attemptId: p1.attemptId, n: 1, response: keyResponse(byId[ids[0]]), seq: 1 }), svc.examSubmit(S, { attemptId: p1.attemptId })]);
  const a = (await db.collection('attempts').doc(p1.attemptId).get()).data();
  const saved = res[0].status === 'fulfilled';
  assert.equal(a.status, 'submitted');
  assert.equal(a.perQ[0], saved && a.responses['1'] !== undefined, 'mark matches what was stored');
  if (!saved) assert.equal(a.responses['1'], undefined);
  const r = await svc.examResult(S, { attemptId: p1.attemptId });
  assert.equal(r.review[0].correct, a.perQ[0]);
});

test('exam: no repeats until the pool runs out; time-out auto-submits', async () => {
  const first = new Set((await db.collection('attempts').doc(attemptId).get()).data().itemIds);
  const p2 = await svc.examStart(STU, { declaration: true });
  const ids2 = (await db.collection('attempts').doc(p2.attemptId).get()).data().itemIds;
  assert.equal(ids2.filter(i => first.has(i)).length, 0);
  await svc.examSave(STU, { attemptId: p2.attemptId, n: 1, response: keyResponse(byId[ids2[0]]) });
  clock += 91 * 60000 + 61000;   // offline past the deadline
  await rejects(svc.examSave(STU, { attemptId: p2.attemptId, n: 2, response: 0 }), 'deadline-exceeded');
  const r = await svc.examResult(STU, { attemptId: p2.attemptId });
  assert.equal(r.autoSubmitted, true); assert.equal(r.timeUsedMs, 90 * 60000); assert.ok(r.score >= 1);
  // daily limit: 3 starts in 24 h
  const p3 = await svc.examStart(STU, { declaration: true }); clock += 92 * 60000; await svc.examSubmit(STU, { attemptId: p3.attemptId });
  await rejects(svc.examStart(STU, { declaration: true }), 'resource-exhausted');
  clock += 86400000;
  const list = await svc.myAttempts(STU); assert.equal(list.attempts.length, 3);
  const staffList = await svc.adminAttempts(OWNER, { email: 'cadet.one@gmail.com' }); assert.equal(staffList.attempts.length, 3);
  assert.ok(staffList.attempts[0].startedAt >= staffList.attempts[2].startedAt);
});

test('six papers for one student never repeat an item; the seventh repeats only what it must', async () => {
  const S = auth('u-s6', 'six@gmail.com');
  await svc.adminAddPeople(OWNER, { entries: [{ email: 'six@gmail.com' }] });
  await svc.me(S);
  const c = (await svc.adminCreateCodes(OWNER, { count: 1, durationDays: 365 })).codes[0]; await svc.redeemCode(S, { code: c });
  const seenIds = new Set(); const repeats = [];
  for (let k = 0; k < 7; k++) {
    if (k && k % 3 === 0) clock += 86400000;
    const p = await svc.examStart(S, { declaration: true });
    const a = (await db.collection('attempts').doc(p.attemptId).get()).data();
    repeats.push(a.itemIds.filter(i => seenIds.has(i)).length);
    a.itemIds.forEach(i => seenIds.add(i));
    clock += 60000; await svc.examSubmit(S, { attemptId: p.attemptId });
  }
  assert.deepEqual(repeats.slice(0, 6), [0, 0, 0, 0, 0, 0]);
  assert.ok(repeats[6] > 0 && repeats[6] <= 6, 'seventh paper repeats ' + repeats[6]);
});

test('staff views', async () => {
  const ppl = await svc.adminPeople(FAC); assert.ok(ppl.people.find(p => p.email === 'cadet.one@gmail.com').attempts >= 3);
  await rejects(svc.adminPeople(STU), 'permission-denied');
  const at = await svc.adminAttempts(FAC, { email: 'cadet.one@gmail.com' }); assert.equal(at.attempts.length, 3);
  const rv = await svc.adminAttemptReview(FAC, { attemptId }); assert.equal(rv.itemIds.length, 36);
  const pool = await svc.adminPool(FAC); assert.equal(pool.capacity.papersWithoutRepeat, 6);
  await rejects(svc.adminSettingsSet(FAC, { blueprint: 'brief-v4' }), 'permission-denied');
});

test('client field list never includes answer data', () => {
  KEYS.forEach(k => assert.ok(!CLIENT_FIELDS.includes(k)));
});
