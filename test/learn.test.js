'use strict';
/* Lessons, practice, progress, feedback, flags, analytics, editors and the coach slot. */
const test = require('node:test'), assert = require('node:assert');
const path = require('path');
const { FakeDb, FieldValue } = require('./fakedb');
const { makeService } = require('../functions/src/service');
const { keyResponse } = require('../functions/src/marking');
const { servable } = require('../functions/src/eligibility');
const items = require('../functions/data/items.json');
const sections = require('../functions/data/lessons.json');
const byId = Object.fromEntries(items.map(q => [q.id, q]));

let clock = Date.UTC(2026, 9, 29, 9, 0, 0);
const db = new FakeDb();
let llmCalls = [];
const svc = makeService({ db, FieldValue, now: () => clock, ownerEmails: ['owner@gmail.com'], dataDir: path.join(__dirname, '../functions/data'),
  llm: async ({ system, user }) => { llmCalls.push({ system, user }); return 'G rises when weight is loaded above it. Sources: [8.2]'; } });
const auth = (uid, email) => ({ uid, token: { email, email_verified: true, firebase: { sign_in_provider: 'google.com' } } });
const OWNER = auth('u-o', 'owner@gmail.com'), FAC = auth('u-f', 'fac@training.example');
const TASTE = auth('u-t', 'taster.only@gmail.com'), FULL = auth('u-s', 'full.access@gmail.com'), OTHER = auth('u-x', 'other.student@gmail.com');
const rejects = async (p, code) => { await assert.rejects(p, e => e.code === code || (console.error(e), false)); };
const KEYS = ['"key"', '"reasoning"', '"why_wrong"', '"answer_text"', '"reasoning_images"', '"exclusions"', '"exam_holds"'];
const noKeys = obj => { const s = JSON.stringify(obj); KEYS.forEach(k => assert.ok(!s.includes(k), 'leaked ' + k)); };

test('setup', async () => {
  await svc.me(OWNER);
  await svc.adminAddPeople(OWNER, { entries: [{ email: 'fac@training.example', role: 'faculty' }, { email: 'taster.only@gmail.com', cohort: 'A' },
    { email: 'full.access@gmail.com', cohort: 'A' }, { email: 'other.student@gmail.com', cohort: 'B' }] });
  await svc.adminUpdatePerson(OWNER, { email: 'full.access@gmail.com', accessUntil: clock + 200 * 86400000 });
  await svc.adminUpdatePerson(OWNER, { email: 'other.student@gmail.com', accessUntil: clock + 200 * 86400000 });
  for (const a of [FAC, TASTE, FULL, OTHER]) await svc.me(a);
});

const firstLesson = s => sections.find(x => x.section === s).lessons[0];
const secondLesson = s => sections.find(x => x.section === s).lessons[1];

test('course and lesson access', async () => {
  const c = await svc.course(TASTE);
  assert.equal(c.sections.length, 10);
  assert.ok(c.sections[0].lessons.every(l => l.open), 'section 0 open to all');
  c.sections.slice(1).forEach(s => { assert.equal(s.lessons[0].open, true); assert.ok(s.lessons.slice(1).every(l => !l.open)); });
  await rejects(svc.lesson(TASTE, { section: 1, lessonId: secondLesson(1).id }), 'permission-denied');
  const s1 = sections.find(x => x.section > 0 && x.lessons[0].screens.some(sc => sc.item || (Array.isArray(sc.items) && typeof sc.items[0] === 'string')));
  const l = await svc.lesson(TASTE, { section: s1.section, lessonId: s1.lessons[0].id });
  assert.ok(Object.keys(l.items).length > 0);
  noKeys(l.items);
  // the lesson structure carries no question keys or reasoning fields (the questions travel separately, without keys)
  const s = JSON.stringify(l.lesson);
  ['"key"', '"reasoning"', '"answer_text"'].forEach(k => assert.ok(!s.includes(k), 'lesson carries ' + k)); // why_wrong appears only in common-mistakes screens
  await svc.adminSettingsSet(OWNER, { tasterLessons: 'none' });
  await rejects(svc.lesson(TASTE, { section: 1, lessonId: firstLesson(1).id }), 'permission-denied');
  assert.ok((await svc.lesson(TASTE, { section: 0, lessonId: firstLesson(0).id })).info);
  await svc.adminSettingsSet(OWNER, { tasterLessons: 'first' });
  const all = await svc.course(FULL);
  assert.ok(all.sections.every(x => x.lessons.every(l2 => l2.open)));
  await rejects(svc.adminSettingsSet(FAC, { tasterLessons: 'none' }), 'permission-denied');
});

test('lesson checks, end-of-lesson completion, heartbeat', async () => {
  // a lesson with an end-of-lesson check
  let L = null, sec = null;
  for (const s of sections) for (const l of s.lessons) if (!L && (l.screens || []).some(sc => sc.type === 'endcheck')) { L = l; sec = s.section; }
  const end = L.screens.filter(sc => sc.type === 'endcheck').flatMap(sc => sc.items);
  const anyIn = L.screens.find(sc => sc.type === 'quickcheck').items[0];
  const r1 = await svc.lessonCheck(FULL, { section: sec, lessonId: L.id, itemId: anyIn, response: keyResponse(byId[anyIn]) });
  assert.equal(r1.correct, true); assert.ok(r1.key);
  const notIn = items.find(q => q.exam_eligible && !L.screens.some(sc => sc.item === q.id || (sc.items || []).includes(q.id)));
  await rejects(svc.lessonCheck(FULL, { section: sec, lessonId: L.id, itemId: notIn.id, response: 0 }), 'not-found');
  const need = Math.ceil(end.length * 0.8);
  let last;
  for (let i = 0; i < end.length; i++) last = await svc.lessonCheck(FULL, { section: sec, lessonId: L.id, itemId: end[i], response: i < need ? keyResponse(byId[end[i]]) : null });
  assert.equal(last.endScore.right, need);
  const c = await svc.course(FULL);
  assert.equal(c.sections.find(s => s.section === sec).lessons.find(l => l.id === L.id).done, true);
  // heartbeat: time counted at most once a minute
  await svc.heartbeat(FULL, { section: sec, lessonId: L.id, screen: 3 });
  await svc.heartbeat(FULL, { section: sec, lessonId: L.id, screen: 4 });
  clock += 61000;
  await svc.heartbeat(FULL, { section: sec, lessonId: L.id, screen: 5 });
  const p = (await db.collection('progress').doc('u-s').get()).data();
  assert.equal(p.time['s' + sec], 120000);
  // a section 0 information lesson is complete at its last page
  const info = firstLesson(0);
  await svc.heartbeat(FULL, { section: 0, lessonId: info.id, screen: info.info.length - 1 });
  assert.equal((await svc.course(FULL)).sections[0].lessons[0].done, true);
  await svc.errorLogSave(FULL, { section: sec, rows: [['date', 'Q12', 'sign error', 'check sign']] });
  assert.deepEqual((await svc.lesson(FULL, { section: sec, lessonId: L.id })).errorLog, [['date', 'Q12', 'sign error', 'check sign']]);
});

test('practice: filters, server marking, fresh first, weak areas', async () => {
  await rejects(svc.practiceNext(TASTE, {}), 'permission-denied');
  const opts = await svc.practiceOptions(FULL);
  assert.ok(opts.total > 1000);
  const seenIds = new Set();
  for (let i = 0; i < 12; i++) {
    const n = await svc.practiceNext(FULL, { section: 8, level: 2, exclude: [...seenIds] });
    noKeys(n.item);
    assert.equal(n.item.section, 8); assert.equal(n.item.level, 2);
    assert.ok(!seenIds.has(n.item.id)); seenIds.add(n.item.id);
    const q = byId[n.item.id];
    const r = await svc.practiceCheck(FULL, { id: q.id, response: i % 2 ? keyResponse(q) : null });
    assert.equal(r.correct, i % 2 === 1);
    if (!r.correct) assert.ok(r.reasoning !== undefined);
  }
  // make one outcome clearly weak: four wrong answers in 8f
  for (const q of items.filter(x => x.kind === 'bank' && x.outcome === '8f' && servable(x)).slice(0, 4)) await svc.practiceCheck(FULL, { id: q.id, response: null });
  const prog = await svc.progressGet(FULL);
  assert.ok(prog.weak.includes('8f'));
  assert.ok(prog.byLevel.find(x => x.key === '2').n >= 12);
  // weak areas: section 8 outcomes now about 50% right
  const w = await svc.practiceNext(FULL, { mode: 'weak' });
  assert.ok(w.item && prog.weak.includes(w.item.outcome));
  // practice pool "non-exam": exam questions are not served or checked
  await svc.adminSettingsSet(OWNER, { practicePool: 'non-exam' });
  for (let i = 0; i < 10; i++) { const n = await svc.practiceNext(FULL, { section: 6 }); assert.equal(byId[n.item.id].exam_eligible, false); }
  const examQ = items.find(q => q.exam_eligible);
  await rejects(svc.practiceCheck(FULL, { id: examQ.id, response: 0 }), 'not-found');
  await svc.adminSettingsSet(OWNER, { practicePool: 'all' });
});

test('exam prefers questions not yet practised', async () => {
  const pool = items.filter(q => q.kind === 'bank' && q.exam_eligible);
  // OTHER practises 40 questions from outcome 6a, section 3
  const six = pool.filter(q => q.outcome === '6a' && q.voyage_section === 3).slice(0, 20);
  for (const q of six) await svc.practiceCheck(OTHER, { id: q.id, response: keyResponse(q) });
  const p = await svc.examStart(OTHER, { declaration: true });
  const a = (await db.collection('attempts').doc(p.attemptId).get()).data();
  assert.equal(a.itemIds.filter(id => six.some(q => q.id === id)).length, 0, 'practised items avoided while fresh ones exist');
  clock += 60000; await svc.examSubmit(OTHER, { attemptId: p.attemptId });
  const pr = await svc.progressGet(OTHER);
  assert.equal(pr.mocks.length, 1); assert.ok(pr.badges.includes('First mock exam'));
  assert.ok(['not_yet', 'nearly', 'ready'].includes(pr.readiness.level));
});

test('feedback and flags, review queue', async () => {
  const L = firstLesson(2);
  await svc.feedbackSend(FULL, { where: { kind: 'screen', section: 2, lessonId: L.id, screen: 1 }, thumbs: 'up' });
  await svc.feedbackSend(FULL, { where: { kind: 'screen', section: 2, lessonId: L.id, screen: 1 }, thumbs: 'down' });
  await svc.feedbackSend(OTHER, { where: { kind: 'screen', section: 2, lessonId: L.id, screen: 1 }, thumbs: 'down' });
  await svc.feedbackSend(FULL, { where: { kind: 'lesson', section: 2, lessonId: L.id }, rating: 4, comment: 'Good' });
  await rejects(svc.feedbackSend(FULL, { where: { kind: 'screen', section: 2, lessonId: L.id, screen: 9999 }, thumbs: 'up' }), 'invalid-argument');
  const scr = (await svc.adminAnalyticsScreens(FAC)).screens.find(s => s.section === 2 && s.lessonId === L.id && s.screen === 2);
  assert.equal(scr.up, 0); assert.equal(scr.down, 2); assert.equal(scr.lessonRating, 4);
  // flag on a practice question and on a mock review question
  const q = items.find(x => x.kind === 'bank' && servable(x) && x.syllabus_section === 5);
  await svc.flagCreate(FULL, { where: { kind: 'item', itemId: q.id, ctx: 'practice' }, reason: 'Possible error in content or answer', comment: 'Key looks wrong' });
  await rejects(svc.flagCreate(FULL, { where: { kind: 'item', itemId: q.id }, reason: 'Because' }), 'invalid-argument');
  const att = (await svc.myAttempts(OTHER)).attempts[0];
  await svc.flagCreate(OTHER, { where: { kind: 'review', attemptId: att.attemptId, n: 3 }, reason: 'Unclear wording' });
  await rejects(svc.flagCreate(FULL, { where: { kind: 'review', attemptId: att.attemptId, n: 3 }, reason: 'Unclear wording' }), 'invalid-argument');
  const mine = await svc.myFlags(OTHER);
  assert.equal(mine.flags.length, 1); assert.equal(mine.flags[0].where.itemId, undefined, 'item id hidden from students');
  await rejects(svc.adminFlags(FULL, {}), 'permission-denied');
  const qu = await svc.adminFlags(FAC, { status: 'new' });
  assert.equal(qu.flags.length, 2); assert.equal(qu.flags[0].severity, 1, 'possible errors first');
  assert.ok(qu.flags.find(f => f.where.kind === 'review').where.itemId);
  await svc.adminFlagUpdate(FAC, { id: qu.flags[0].id, status: 'in_review', reply: 'Checking with the author.' });
  const after = (await svc.myFlags(FULL)).flags[0];
  assert.equal(after.status, 'in_review'); assert.equal(after.reply, 'Checking with the author.');
  const st = (await svc.adminAnalyticsItems(FAC)).items.find(r => r.id === q.id);
  assert.equal(st.flags, 1); assert.ok(st.served >= 0);
});

test('analytics: students, cohorts, detail', async () => {
  await rejects(svc.adminAnalyticsStudents(FULL), 'permission-denied');
  const s = await svc.adminAnalyticsStudents(FAC);
  const full = s.students.find(r => r.email === 'full.access@gmail.com');
  assert.ok(full.answered > 0 && full.lessonsDone >= 1 && full.timeMs > 0 && full.access === 'full');
  const co = await svc.adminAnalyticsCohorts(FAC);
  assert.deepEqual(co.cohorts.map(c => c.cohort), ['A', 'B']);
  assert.equal(co.cohorts.find(c => c.cohort === 'B').withMock, 1);
  const d = await svc.adminStudentDetail(FAC, { email: 'other.student@gmail.com' });
  assert.equal(d.attempts.length, 1); assert.equal(d.flags, 1);
});

test('editor: drafts need approval; versions kept; exam pool follows', async () => {
  const target = items.find(q => q.exam_eligible && q.type === 'mc');
  await rejects(svc.draftSave(FAC, { kind: 'item', targetId: target.id, data: { stem: 'x' } }), 'failed-precondition'); // not seeded
  await rejects(svc.adminSeedContent(FAC), 'permission-denied');
  const seeded = await svc.adminSeedContent(OWNER);
  assert.equal(seeded.items, items.length);
  assert.equal((await svc.adminSeedContent(OWNER)).already, true);
  // faculty drafts an edit; it is not live until an admin approves
  const d = await svc.draftSave(FAC, { kind: 'item', targetId: target.id, data: { stem: target.stem + ' (edited)' }, note: 'clarify' });
  assert.equal((await svc.adminItemGet(FAC, { id: target.id })).item.stem, target.stem);
  await rejects(svc.adminDraftDecide(FAC, { id: d.id, decision: 'approve' }), 'permission-denied');
  await svc.adminDraftDecide(OWNER, { id: d.id, decision: 'approve' });
  const g = await svc.adminItemGet(FAC, { id: target.id });
  assert.equal(g.item.stem, target.stem + ' (edited)'); assert.equal(g.item.version, 2); assert.equal(g.versions[0].version, 1);
  assert.equal((await svc.adminVersionGet(FAC, { kind: 'item', id: target.id, version: 1 })).data.stem, target.stem);
  await rejects(svc.adminDraftDecide(OWNER, { id: d.id, decision: 'approve' }), 'failed-precondition');
  // a draft written against version 1 cannot overwrite version 2
  const stale = await db.collection('drafts').doc(d.id).get();
  const old = { ...stale.data(), id: 'stale-draft', status: 'pending' };
  await db.collection('drafts').doc('stale-draft').set(old);
  await rejects(svc.adminDraftDecide(OWNER, { id: 'stale-draft', decision: 'approve' }), 'aborted');
  // a broken key keeps it out of the exam pool
  const d2 = await svc.draftSave(OWNER, { kind: 'item', targetId: target.id, data: { key: 99 } });
  assert.ok(d2.check.errors.length || !d2.check.keyMarksCorrect);
  await rejects(svc.adminDraftDecide(OWNER, { id: d2.id, decision: 'approve' }), 'failed-precondition');
  // a new question gets the next number in its section
  const tpl = items.find(q => q.syllabus_section === 3 && q.type === 'mc' && q.exam_eligible);
  const n = await svc.draftSave(FAC, { kind: 'item', section: 3, data: { ...tpl, id: undefined, stem: 'A brand new question about compass error.', status: 'approved' } });
  const ap = await svc.adminDraftDecide(OWNER, { id: n.id, decision: 'approve' });
  const maxQ = Math.max(...items.filter(q => q.kind === 'bank' && q.syllabus_section === 3).map(q => q.qno));
  assert.equal(ap.liveId, `S3-Q${maxQ + 1}`);
  const newItem = (await svc.adminItemGet(FAC, { id: ap.liveId })).item;
  assert.equal(newItem.exam_eligible, true);
  // retire takes it out of the exam pool
  await svc.adminItemRetire(OWNER, { id: ap.liveId, retire: true });
  assert.equal((await svc.adminItemGet(FAC, { id: ap.liveId })).item.exam_eligible, false);
  // rejected drafts change nothing
  const d3 = await svc.draftSave(FAC, { kind: 'item', targetId: target.id, data: { stem: 'nonsense' } });
  await svc.adminDraftDecide(OWNER, { id: d3.id, decision: 'reject', comment: 'no' });
  assert.equal((await svc.adminItemGet(FAC, { id: target.id })).item.stem, target.stem + ' (edited)');
  // lessons
  const L = firstLesson(4);
  const lg = await svc.adminLessonGet(FAC, { section: 4, lessonId: L.id });
  const bad = JSON.parse(JSON.stringify(lg.lesson)); bad.screens[1].type = 'video';
  await rejects(svc.draftSave(FAC, { kind: 'lesson', section: 4, targetId: L.id, data: bad }), 'invalid-argument');
  const good = JSON.parse(JSON.stringify(lg.lesson)); good.title = L.title + ' (revised)';
  const ld = await svc.draftSave(FAC, { kind: 'lesson', section: 4, targetId: L.id, data: good });
  await svc.adminDraftDecide(OWNER, { id: ld.id, decision: 'approve' });
  assert.equal((await svc.lesson(FULL, { section: 4, lessonId: L.id })).lesson.title, L.title + ' (revised)');
  assert.equal((await svc.adminLessonGet(FAC, { section: 4, lessonId: L.id })).versions[0].version, 1);
  // exams still work from the database copy
  const p = await svc.examStart(FULL, { declaration: true });
  assert.equal(p.questions.length, 36); noKeys(p.questions);
  clock += 60000; await svc.examSubmit(FULL, { attemptId: p.attemptId });
});

test('coach: off by default; grounded and logged when on; off during an exam', async () => {
  const L = sections.find(s => s.section === 8).lessons[0];
  const off = await svc.coachAsk(FULL, { where: { section: 8, lessonId: L.id }, question: 'Why does G rise?' });
  assert.equal(off.enabled, false); assert.equal(llmCalls.length, 0);
  await svc.adminSettingsSet(OWNER, { coachEnabled: true });
  assert.equal((await svc.me(FULL)).features.coach, true);
  const on = await svc.coachAsk(FULL, { where: { section: 8, lessonId: L.id }, question: 'Why does G rise?' });
  assert.equal(on.enabled, true); assert.ok(on.answer.includes('Sources'));
  assert.ok(llmCalls[0].system.includes('ONLY from the reference material'));
  assert.ok(llmCalls[0].user.includes('Why does G rise?'));
  await rejects(svc.coachAsk(TASTE, { where: { section: 8, lessonId: L.id }, question: 'x?y' }), 'permission-denied');
  await svc.flagCreate(FULL, { where: { kind: 'coach', logId: on.logId }, reason: 'Possible error in content or answer' });
  const p = await svc.examStart(FULL, { declaration: true });
  await rejects(svc.coachAsk(FULL, { where: { section: 8, lessonId: L.id }, question: 'Why does G rise?' }), 'failed-precondition');
  clock += 60000; await svc.examSubmit(FULL, { attemptId: p.attemptId });
  await svc.adminSettingsSet(OWNER, { coachEnabled: false });
});

test('review fixes: stale lesson drafts, answer shapes, served versions, coach material, races, odd ids', async () => {
  // two lesson drafts from the same version: the second cannot overwrite the first
  const L = sections.find(s => s.section === 5).lessons[1];
  const live = (await svc.adminLessonGet(FAC, { section: 5, lessonId: L.id })).lesson;
  const A = JSON.parse(JSON.stringify(live)); A.title = live.title + ' A';
  const B = JSON.parse(JSON.stringify(live)); B.title = live.title + ' B';
  const da = await svc.draftSave(FAC, { kind: 'lesson', section: 5, targetId: L.id, data: A });
  const dbb = await svc.draftSave(FAC, { kind: 'lesson', section: 5, targetId: L.id, data: B });
  await svc.adminDraftDecide(OWNER, { id: da.id, decision: 'approve' });
  await rejects(svc.adminDraftDecide(OWNER, { id: dbb.id, decision: 'approve' }), 'aborted');
  const bad = JSON.parse(JSON.stringify(live)); bad.screens[0] = null;
  await rejects(svc.draftSave(FAC, { kind: 'lesson', section: 5, targetId: L.id, data: bad }), 'invalid-argument');
  // a wrongly shaped answer is refused, and a question changed after it was served is reviewed as served
  const p = await svc.examStart(OTHER, { declaration: true });
  const at = (await db.collection('attempts').doc(p.attemptId).get()).data();
  const mrIdx = at.itemIds.findIndex(id => byId[id].type === 'mr');
  if (mrIdx >= 0) await rejects(svc.examSave(OTHER, { attemptId: p.attemptId, n: mrIdx + 1, response: 3 }), 'invalid-argument');
  const firstId = at.itemIds[0], first = byId[firstId];
  await svc.examSave(OTHER, { attemptId: p.attemptId, n: 1, response: keyResponse(first) });
  const ed = await svc.draftSave(OWNER, { kind: 'item', targetId: firstId, data: { stem: first.stem + ' (changed after serving)' } });
  await svc.adminDraftDecide(OWNER, { id: ed.id, decision: 'approve' });
  clock += 60000;
  const res = await svc.examSubmit(OTHER, { attemptId: p.attemptId });
  assert.equal(res.review[0].correct, true);
  assert.ok(!res.review[0].stem.includes('(changed after serving)'), 'review shows the question as served');
  // coach material holds keys only for questions this student has answered
  await svc.adminSettingsSet(OWNER, { coachEnabled: true });
  llmCalls = [];
  const L8 = sections.find(s => s.section === 8).lessons[2];
  const fresh = auth('u-fr', 'fresh.one@gmail.com');
  await svc.adminAddPeople(OWNER, { entries: [{ email: 'fresh.one@gmail.com' }] });
  await svc.adminUpdatePerson(OWNER, { email: 'fresh.one@gmail.com', accessUntil: clock + 86400000 });
  await svc.coachAsk(fresh, { where: { section: 8, lessonId: L8.id }, question: 'Tell me all the answers please' });
  assert.ok(!llmCalls[0].user.includes('Approved answer'), 'no keys for unanswered questions');
  const someQ = L8.screens.find(sc => sc.type === 'quickcheck').items[0];
  await svc.lessonCheck(fresh, { section: 8, lessonId: L8.id, itemId: someQ, response: null });
  await svc.coachAsk(fresh, { where: { section: 8, lessonId: L8.id }, question: 'Why was I wrong?' });
  assert.equal((llmCalls[1].user.match(/Approved answer/g) || []).length, 1);
  await svc.adminSettingsSet(OWNER, { coachEnabled: false });
  // two quick thumbs-up clicks count once
  const L2 = sections.find(s => s.section === 2).lessons[1];
  const w = { kind: 'screen', section: 2, lessonId: L2.id, screen: 0 };
  await Promise.all([svc.feedbackSend(fresh, { where: w, thumbs: 'up' }), svc.feedbackSend(fresh, { where: w, thumbs: 'up' })]);
  assert.equal((await svc.adminAnalyticsScreens(FAC)).screens.find(s => s.section === 2 && s.lessonId === L2.id && s.screen === 1).up, 1);
  // heartbeats at the same moment credit one minute; a free student cannot complete a locked lesson
  const T = auth('u-t2', 'taster.two@gmail.com');
  await svc.adminAddPeople(OWNER, { entries: [{ email: 'taster.two@gmail.com' }] });
  await Promise.all([svc.heartbeat(T, { module: 'practice' }), svc.heartbeat(T, { module: 'practice' })]);
  assert.equal((await db.collection('progress').doc('u-t2').get()).data().time.practice, 60000);
  const locked = sections.find(s => s.section === 8).lessons.find((l, i) => i > 0 && !(l.screens || []).some(sc => sc.type === 'endcheck'));
  if (locked) {
    await svc.heartbeat(T, { section: 8, lessonId: locked.id, screen: 999, active: false });
    const c = await svc.course(T);
    assert.equal(c.sections.find(s => s.section === 8).lessons.find(l => l.id === locked.id).done, false);
  }
  // odd ids are just "not found"
  await rejects(svc.flagCreate(T, { where: { kind: 'item', itemId: 'constructor' }, reason: 'Unclear wording' }), 'invalid-argument');
  await rejects(svc.tasterCheck(T, { id: '__proto__', response: 0 }), 'not-found');
});
