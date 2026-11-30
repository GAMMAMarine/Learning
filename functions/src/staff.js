'use strict';
/* Faculty and admin: people, access codes, attempts, the question pool, analytics, the review queue
   and settings. Faculty can read; admins can change. */
const crypto = require('crypto');
const { capacity, BLUEPRINTS } = require('./paper');
const { TYPE_NAMES } = require('./record');
const { AppError, finiteOrNull, str, lower, GMAIL, ROLES, FLAG_REASONS, FLAG_STATUSES, DEFAULT_SETTINGS, fkey, DAY } = require('./core');
const { PASS_MARK } = require('./exam');

function makeStaff(x) {
  const { db, now, core, content, exam, learn } = x;
  const { col, need, owners } = core;
  const STAFF = ['admin', 'faculty'], ADMIN = ['admin'];

  /* ---------- people ---------- */
  async function adminPeople(auth) {
    await need(auth, STAFF);
    const al = await col('allowlist').get();
    return { people: al.docs.map(d => { const e = d.data();
      return { email: e.email, name: e.name || '', role: e.role, cohort: e.cohort || '', active: e.active !== false,
        signedIn: !!e.signedIn, lastLogin: e.lastLogin || null, logins: e.logins || 0, accessUntil: e.accessUntil || null, codes: e.codes || [],
        attempts: e.attempts || 0, best: e.best ?? null, last: e.last ?? null }; })
      .sort((a, b) => a.email.localeCompare(b.email)) };
  }
  function guardRole(m, email, role, active) {
    if (owners.includes(email) && ((role && role !== 'admin') || active === false)) throw new AppError('failed-precondition', 'The system owner stays an active admin.');
    if (email === m.email && ((role && role !== 'admin') || active === false)) throw new AppError('failed-precondition', 'You cannot remove your own admin access.');
    if (role === 'student' && !GMAIL.test(email)) throw new AppError('failed-precondition', 'Students must use a Gmail address.');
  }
  async function adminAddPeople(auth, { entries }) {
    const m = await need(auth, ADMIN);
    if (!Array.isArray(entries) || !entries.length || entries.length > 500) throw new AppError('invalid-argument', 'Add between 1 and 500 people at a time.');
    const added = [], rejected = [];
    for (const e of entries) {
      const email = lower(e && e.email);
      if (!/^[^@\s/]+@[^@\s/]+\.[^@\s/]+$/.test(email) || email.length > 200) { rejected.push({ email: String((e && e.email) || ''), reason: 'Not an email address' }); continue; }
      const ref = col('allowlist').doc(email);
      const old = (await ref.get()).data();
      const role = ROLES.includes(e.role) ? e.role : (old && ROLES.includes(old.role) ? old.role : 'student');
      try { guardRole(m, email, role); } catch (err) { rejected.push({ email, reason: err.message }); continue; }
      await ref.set({ email, role, name: str(e.name || (old && old.name) || '', 120), cohort: str(e.cohort || (old && old.cohort) || '', 60),
        active: true, ...(old ? {} : { addedBy: m.email, addedAt: now() }) }, { merge: true });
      added.push(email);
    }
    return { added, rejected };
  }
  async function adminUpdatePerson(auth, { email, role, cohort, name, active, accessUntil }) {
    const m = await need(auth, ADMIN);
    const em = lower(email);
    if (!em || em.includes('/')) throw new AppError('invalid-argument', 'Give an email address.');
    const ref = col('allowlist').doc(em);
    const e = (await ref.get()).data();
    if (!e) throw new AppError('not-found', 'Not on the list.');
    if (role !== undefined && !ROLES.includes(role)) throw new AppError('invalid-argument', 'Bad role.');
    guardRole(m, em, role || (active === false ? e.role : undefined), active);
    const upd = {};
    if (role !== undefined) upd.role = role;
    if (cohort !== undefined) upd.cohort = str(cohort, 60);
    if (name !== undefined) upd.name = str(name, 120);
    if (active !== undefined) upd.active = !!active;
    if (accessUntil !== undefined) upd.accessUntil = finiteOrNull(accessUntil, 'Access date');
    if (!Object.keys(upd).length) throw new AppError('invalid-argument', 'Nothing to change.');
    await ref.set(upd, { merge: true });
    return { ok: true };
  }

  /* ---------- access codes ---------- */
  const ALPH = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const part = () => Array.from({ length: 4 }, () => ALPH[crypto.randomInt(ALPH.length)]).join('');
  async function adminCreateCodes(auth, { count = 1, maxUses = 1, durationDays = 90, redeemBy = null, cohort = '', note = '' }) {
    const m = await need(auth, ADMIN);
    count = Number(count); maxUses = Number(maxUses); durationDays = Number(durationDays);
    if (!(Number.isInteger(count) && count >= 1 && count <= 200 && Number.isInteger(maxUses) && maxUses >= 1 && maxUses <= 500 &&
      Number.isInteger(durationDays) && durationDays >= 1 && durationDays <= 730))
      throw new AppError('invalid-argument', 'Count 1–200, uses 1–500, duration 1–730 days, whole numbers.');
    const rb = finiteOrNull(redeemBy, 'Redeem-by date');
    const codes = [];
    for (let i = 0; i < count; i++) {
      let c; do { c = `DAP-${part()}-${part()}`; } while ((await col('codes').doc(c).get()).exists);
      await col('codes').doc(c).set({ code: c, maxUses, uses: 0, durationDays, redeemBy: rb,
        cohort: str(cohort, 60), note: str(note, 200), revoked: false, createdBy: m.email, createdAt: now(), redemptions: [] });
      codes.push(c);
    }
    return { codes };
  }
  async function adminCodes(auth) {
    await need(auth, ADMIN);
    const q = await col('codes').orderBy('createdAt', 'desc').limit(1000).get();
    return { codes: q.docs.map(d => d.data()) };
  }
  async function adminRevokeCode(auth, { code }) {
    await need(auth, ADMIN);
    const c = String(code || '').trim().toUpperCase();
    if (!/^DAP-[A-Z0-9]{4}-[A-Z0-9]{4}$/.test(c)) throw new AppError('invalid-argument', 'Give a code.');
    const ref = col('codes').doc(c);
    if (!(await ref.get()).exists) throw new AppError('not-found', 'Code not found.');
    await ref.update({ revoked: true });
    return { ok: true };
  }

  /* ---------- attempts ---------- */
  async function adminAttempts(auth, { email } = {}) {
    await need(auth, STAFF);
    const base = email ? col('attempts').where('email', '==', lower(email)) : col('attempts');
    const q = await base.orderBy('startedAt', 'desc').limit(200).get();
    const rows = [];
    for (const d of q.docs) { let a = d.data(); if (await exam.internal.finalizeIfExpired(d.id, a)) a = (await col('attempts').doc(d.id).get()).data(); rows.push([d.id, a]); }
    return { attempts: rows.map(([id, a]) => ({ attemptId: id, email: a.email, cohort: a.cohort || '', status: a.status, startedAt: a.startedAt,
      score: a.score ?? null, passed: a.passed ?? null, timeUsedMs: a.timeUsedMs || null, repeats: a.repeats || 0 })) };
  }
  async function adminAttemptReview(auth, { attemptId }) {
    await need(auth, STAFF);
    const id = String(attemptId || '');
    if (!/^[0-9a-f-]{36}$/.test(id)) throw new AppError('not-found', 'No submitted attempt with that id.');
    let a = (await col('attempts').doc(id).get()).data();
    if (a && await exam.internal.finalizeIfExpired(id, a)) a = (await col('attempts').doc(id).get()).data();
    if (!a || a.status !== 'submitted') throw new AppError('not-found', 'No submitted attempt with that id.');
    const v = await exam.internal.resultView(await content.get(), id, a, true);
    v.email = a.email; v.itemIds = a.itemIds;
    return v;
  }

  /* ---------- pool and settings ---------- */
  async function adminPool(auth) {
    await need(auth, STAFF);
    const c = await content.get();
    const bank = c.items.filter(q => q.kind === 'bank');
    const pool = bank.filter(q => q.exam_eligible && q.status === 'approved');
    const st = await core.settings();
    const excl = {}; bank.forEach(q => (q.exclusions || []).forEach(w => { excl[w] = (excl[w] || 0) + 1; }));
    return { items: bank.length, pool: pool.length, taster: bank.filter(q => q.taster).length, lessonItems: c.items.length - bank.length,
      blueprint: st.blueprint, blueprints: Object.keys(BLUEPRINTS), capacity: capacity(pool, st.blueprint), exclusions: excl,
      whyWrongMissing: bank.filter(q => !q.why_wrong || !(Array.isArray(q.why_wrong) ? q.why_wrong.length : Object.keys(q.why_wrong).length)).length,
      contentSeeded: c.seeded, contentVersion: c.version };
  }
  async function adminSettingsGet(auth) {
    await need(auth, STAFF);
    const st = await core.settings();
    const c = await content.get();
    return { settings: st, blueprints: Object.keys(BLUEPRINTS), contentSeeded: c.seeded, coachKeyPresent: !!process.env.ANTHROPIC_API_KEY };
  }
  async function adminSettingsSet(auth, patch = {}) {
    const m = await need(auth, ADMIN);
    const upd = {};
    if (patch.blueprint !== undefined) { if (!BLUEPRINTS[patch.blueprint]) throw new AppError('invalid-argument', 'Unknown blueprint.'); upd.blueprint = patch.blueprint; }
    if (patch.practicePool !== undefined) { if (!['all', 'non-exam'].includes(patch.practicePool)) throw new AppError('invalid-argument', 'Bad practice pool.'); upd.practicePool = patch.practicePool; }
    if (patch.tasterLessons !== undefined) { if (!['first', 'none'].includes(patch.tasterLessons)) throw new AppError('invalid-argument', 'Bad taster lessons.'); upd.tasterLessons = patch.tasterLessons; }
    if (patch.coachEnabled !== undefined) upd.coachEnabled = !!patch.coachEnabled;
    if (!Object.keys(upd).length) throw new AppError('invalid-argument', 'Nothing to change.');
    await col('settings').doc('app').set({ ...upd, updatedBy: m.email, updatedAt: now() }, { merge: true });
    return { ok: true, settings: { ...DEFAULT_SETTINGS, ...((await col('settings').doc('app').get()).data() || {}) } };
  }
  async function adminSeedContent(auth) {
    const m = await need(auth, ADMIN);
    return content.seed(m.email);
  }

  /* ---------- analytics ---------- */
  const pct = (c, n) => (n ? Math.round(1000 * c / n) / 10 : null);
  const sumMap = map => Object.values(map || {}).reduce((a, v) => ({ n: a.n + (v.n || 0), c: a.c + (v.c || 0) }), { n: 0, c: 0 });

  async function studentRows() {
    const c = await content.get();
    const totalLessons = c.sections.reduce((n, s) => n + s.lessons.length, 0);
    const [al, pr] = await Promise.all([col('allowlist').get(), col('progress').get()]);
    const progByUid = {}; pr.docs.forEach(d => { progByUid[d.id] = d.data(); });
    return al.docs.map(d => d.data()).filter(e => e.role === 'student').map(e => {
      const p = progByUid[e.uid] || {};
      const pr2 = sumMap(p.byOutcome);
      const done = Object.values(p.lessons || {}).filter(l => l.done).length;
      return { email: e.email, name: e.name || '', cohort: e.cohort || '', active: e.active !== false, lastLogin: e.lastLogin || null, sessions: e.logins || 0,
        timeMs: Object.values(p.time || {}).reduce((s, v) => s + v, 0), timeByModule: p.time || {},
        lessonsDone: done, lessonsTotal: totalLessons, answered: pr2.n, accuracy: pct(pr2.c, pr2.n),
        mocks: e.attempts || 0, best: e.best ?? null, last: e.last ?? null, passedOnce: !!e.passedOnce,
        access: (e.accessUntil || 0) > now() ? 'full' : 'taster', accessUntil: e.accessUntil || null, codes: (e.codes || []).join(' '),
        weak: learn.internal.weakOutcomes(p).slice(0, 5), byOutcome: p.byOutcome || {} };
    });
  }
  async function adminAnalyticsStudents(auth) {
    await need(auth, STAFF);
    const rows = await studentRows();
    return { students: rows.map(({ byOutcome, ...r }) => r) };
  }
  async function adminStudentDetail(auth, { email }) {
    await need(auth, STAFF);
    const e = (await col('allowlist').doc(lower(email)).get()).data();
    if (!e) throw new AppError('not-found', 'Not on the list.');
    const p = e.uid ? (await col('progress').doc(e.uid).get()).data() || {} : {};
    const at = e.uid ? (await col('attempts').where('uid', '==', e.uid).get()).docs.map(d => ({ attemptId: d.id, ...d.data() })) : [];
    const fl = (await col('flags').where('email', '==', e.email).get()).docs.map(d => d.data());
    const mocks = at.filter(a => a.status === 'submitted');
    return { person: { email: e.email, name: e.name || '', cohort: e.cohort || '', lastLogin: e.lastLogin || null, sessions: e.logins || 0, accessUntil: e.accessUntil || null },
      time: p.time || {}, days: p.days || {}, lessons: p.lessons || {}, byOutcome: p.byOutcome || {}, byLevel: p.byLevel || {}, byType: p.byType || {},
      readiness: learn.internal.readiness(mocks, p), weak: learn.internal.weakOutcomes(p),
      attempts: at.sort((a, b) => b.startedAt - a.startedAt).map(a => ({ attemptId: a.attemptId, status: a.status, startedAt: a.startedAt, score: a.score ?? null, passed: a.passed ?? null, timeUsedMs: a.timeUsedMs || null })),
      flags: fl.length };
  }
  async function adminAnalyticsCohorts(auth) {
    await need(auth, STAFF);
    const rows = await studentRows();
    const by = {};
    rows.forEach(r => { const k = r.cohort || '(no cohort)'; (by[k] = by[k] || []).push(r); });
    return { cohorts: Object.entries(by).map(([cohort, rs]) => {
      const withMock = rs.filter(r => r.mocks > 0);
      const outc = {};
      rs.forEach(r => Object.entries(r.byOutcome).forEach(([o, v]) => { outc[o] = outc[o] || { n: 0, c: 0 }; outc[o].n += v.n || 0; outc[o].c += v.c || 0; }));
      const weakest = Object.entries(outc).filter(([, v]) => v.n >= 10).map(([o, v]) => ({ outcome: o, accuracy: pct(v.c, v.n), n: v.n })).sort((a, b) => a.accuracy - b.accuracy).slice(0, 5);
      const avg = arr => (arr.length ? Math.round(10 * arr.reduce((s, v) => s + v, 0) / arr.length) / 10 : null);
      return { cohort, students: rs.length, active7: rs.filter(r => r.lastLogin && r.lastLogin > now() - 7 * DAY).length,
        withMock: withMock.length, avgBest: avg(withMock.map(r => r.best)), avgLast: avg(withMock.map(r => r.last)),
        passRate: withMock.length ? pct(withMock.filter(r => r.passedOnce).length, withMock.length) : null,
        avgAccuracy: avg(rs.filter(r => r.accuracy !== null).map(r => r.accuracy)), avgLessonsDone: avg(rs.map(r => r.lessonsDone)), weakest };
    }).sort((a, b) => a.cohort.localeCompare(b.cohort)) };
  }
  async function adminAnalyticsItems(auth) {
    await need(auth, STAFF);
    const c = await content.get();
    const st = await col('itemStats').get();
    const byId = {}; st.docs.forEach(d => { byId[d.id] = d.data(); });
    return { items: c.items.map(q => {
      const s = byId[q.id] || {};
      const opt = s.opt || {};
      let topWrong = null;
      if (q.type === 'mc') { Object.entries(opt).forEach(([i, n]) => { if (+i !== q.key && (!topWrong || n > topWrong.n)) topWrong = { option: String.fromCharCode(97 + +i), n }; }); }
      const correct = s.c || 0, n = s.n || 0;
      const keyChosen = q.type === 'mc' ? (opt[String(q.key)] || 0) : null;
      const warn = [];
      if (n >= 10 && correct / n < 0.3) warn.push('under 30% right');
      if (topWrong && keyChosen !== null && topWrong.n > keyChosen && n >= 10) warn.push('a wrong option is chosen more often than the key');
      if ((s.flags || 0) >= 2) warn.push('flagged by students');
      if ((s.down || 0) >= 3 && (s.down || 0) > (s.up || 0)) warn.push('more thumbs down than up');
      return { id: q.id, kind: q.kind, section: q.syllabus_section, outcome: q.outcome, type: TYPE_NAMES[q.type], level: q.level || null, status: q.status,
        exam: !!q.exam_eligible, served: n, correct, pctCorrect: pct(correct, n), exam_n: ((s.ctx || {}).exam || {}).n || 0,
        practice_n: ((s.ctx || {}).practice || {}).n || 0, blank: s.blank || 0, optionSpread: q.type === 'mc' || q.type === 'mr' ? opt : null,
        topWrong, flags: s.flags || 0, up: s.up || 0, down: s.down || 0, warnings: warn };
    }) };
  }
  async function adminAnalyticsScreens(auth) {
    await need(auth, STAFF);
    const c = await content.get();
    const [ss, ls] = await Promise.all([col('screenStats').get(), col('lessonStats').get()]);
    const sBy = {}; ss.docs.forEach(d => { sBy[d.id] = d.data(); });
    const lBy = {}; ls.docs.forEach(d => { lBy[d.id] = d.data(); });
    const rows = [];
    c.sections.forEach(s => s.lessons.forEach(l => {
      const scs = (l.screens && l.screens.length) ? l.screens : (l.info || []);
      const lst = lBy[fkey(`${s.section}__${l.id}`)] || {};
      scs.forEach((sc, i) => {
        const v = sBy[fkey(`${s.section}__${l.id}__${i}`)] || {};
        const warn = [];
        if ((v.flags || 0) >= 2) warn.push('flagged by students');
        if ((v.down || 0) >= 3 && (v.down || 0) > (v.up || 0)) warn.push('more thumbs down than up');
        rows.push({ section: s.section, lessonId: l.id, lesson: l.title, screen: i + 1, screenId: sc.display_id || sc.id || '', heading: sc.heading || sc.display_heading || '',
          type: sc.type || 'info', views: v.views || 0, up: v.up || 0, down: v.down || 0, flags: v.flags || 0,
          lessonRating: lst.ratings ? Math.round(10 * lst.ratingSum / lst.ratings) / 10 : null, lessonRatings: lst.ratings || 0, warnings: warn });
      });
    }));
    return { screens: rows };
  }

  /* ---------- review queue ---------- */
  async function adminFlags(auth, { status, section, reason, from, to } = {}) {
    await need(auth, STAFF);
    const base = status && FLAG_STATUSES.includes(status) ? col('flags').where('status', '==', status) : col('flags');
    const q = await base.orderBy('createdAt', 'desc').limit(1000).get();
    const c = await content.get();
    let rows = q.docs.map(d => d.data());
    if (section !== undefined && section !== null && section !== '') rows = rows.filter(f => f.section === Number(section));
    if (reason) rows = rows.filter(f => f.reason === reason);
    if (from) rows = rows.filter(f => f.createdAt >= Number(from));
    if (to) rows = rows.filter(f => f.createdAt <= Number(to));
    rows.sort((a, b) => (a.status === 'new' ? 0 : 1) - (b.status === 'new' ? 0 : 1) || a.severity - b.severity || b.createdAt - a.createdAt);
    return { reasons: FLAG_REASONS, statuses: FLAG_STATUSES, flags: rows.map(f => ({ ...f,
      itemStem: f.where && f.where.itemId && c.byId[f.where.itemId] ? String(c.byId[f.where.itemId].stem).slice(0, 200) : null })) };
  }
  async function adminFlagUpdate(auth, { id, status, reply }) {
    const m = await need(auth, STAFF);
    const ref = col('flags').doc(String(id || 'x'));
    const f = (await ref.get()).data();
    if (!f) throw new AppError('not-found', 'Flag not found.');
    if (status !== undefined && !FLAG_STATUSES.includes(status)) throw new AppError('invalid-argument', 'Bad status.');
    const upd = { updatedAt: now(), history: [...(f.history || []), { by: m.email, at: now(), status: status ?? f.status, reply: reply !== undefined ? str(reply, 2000) : undefined }].slice(-50).map(h => JSON.parse(JSON.stringify(h))) };
    if (status !== undefined) upd.status = status;
    if (reply !== undefined) upd.reply = str(reply, 2000);
    await ref.update(upd);
    return { ok: true };
  }

  return { api: { adminPeople, adminAddPeople, adminUpdatePerson, adminCreateCodes, adminCodes, adminRevokeCode, adminAttempts, adminAttemptReview,
    adminPool, adminSettingsGet, adminSettingsSet, adminSeedContent, adminAnalyticsStudents, adminStudentDetail, adminAnalyticsCohorts,
    adminAnalyticsItems, adminAnalyticsScreens, adminFlags, adminFlagUpdate } };
}

module.exports = { makeStaff };
