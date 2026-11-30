'use strict';
/* Lessons, practice, progress, feedback and flags for students. */
const crypto = require('crypto');
const { mark } = require('./marking');
const { AppError, forClient, cleanResponse, fkey, dayKey, str, FLAG_REASONS, DAY } = require('./core');
const { PASS_MARK } = require('./exam');

const HEARTBEAT_MS = 60 * 1000;
/* editorial fields that stay with staff */
const INTERNAL = ['review_flag', 'rephrased', 'added', 'storage', 'source_notes', 'original'];
const screensOf = l => (l.screens && l.screens.length) ? l.screens : (l.info || []);

function makeLearn(x) {
  const { db, now, core, content, stats, exam, FieldValue } = x;
  const { col, need, fullAccess, settings } = core;
  const inc = n => FieldValue.increment(n);

  /* Which lessons a student may open: everything with full access; without it, Section 0 and
     (if the admin allows it) the first lesson of each section. */
  async function canOpen(m, c, section, lessonIndex) {
    if (fullAccess(m) || section === 0) return true;
    const st = await settings();
    return st.tasterLessons === 'first' && lessonIndex === 0;
  }
  const lessonKey = (s, id) => fkey(`${s}_${id}`);

  /* ---------- course and lessons ---------- */
  async function course(auth) {
    const m = await need(auth);
    const c = await content.get();
    const prog = (await col('progress').doc(m.uid).get()).data() || {};
    const full = fullAccess(m), st = await settings();
    return { full, sections: c.sections.map(s => ({ section: s.section, title: s.title, info: !!s.info, status: s.status || 'approved',
      lessons: s.lessons.map((l, i) => {
        const p = (prog.lessons || {})[lessonKey(s.section, l.id)] || {};
        return { id: l.id, code: l.code || '', title: l.title, minutes: l.est_minutes || null, screens: screensOf(l).length,
          open: full || s.section === 0 || (st.tasterLessons === 'first' && i === 0), done: !!p.done, maxScreen: p.maxScreen ?? -1 };
      }) })) };
  }

  /* A lesson as the browser may see it: questions without keys, sent alongside. */
  async function lesson(auth, { section, lessonId }) {
    const m = await need(auth);
    const c = await content.get();
    const s = Number(section), entry = c.lessonIndex[s + ':' + lessonId];
    if (!entry) throw new AppError('not-found', 'Lesson not found.');
    if (!(await canOpen(m, c, s, entry.order))) throw new AppError('permission-denied', 'This lesson needs full access. Redeem an access code first.');
    const items = {};
    entry.itemIds.forEach(id => { const q = c.byId[id]; if (q) items[id] = { id, outcome: q.outcome, level: q.level || null, ...forClient(q, id) }; });
    const prog = (await col('progress').doc(m.uid).get()).data() || {};
    const p = (prog.lessons || {})[lessonKey(s, lessonId)] || {};
    const sec = c.bySection[s];
    const list = sec.lessons;
    const strip = o => Array.isArray(o) ? o.map(strip) : (o && typeof o === 'object') ? Object.fromEntries(Object.entries(o).filter(([k]) => !INTERNAL.includes(k)).map(([k, v]) => [k, strip(v)])) : o;
    const el = (await col('errorLogs').doc(`${m.uid}__s${s}`).get()).data();
    /* neighbouring lessons in course order, across section boundaries, for the lesson navigation */
    const flat = c.sections.flatMap(sx => sx.lessons.map((l, i) => ({ section: sx.section, id: l.id, title: l.title, order: i })));
    const at = flat.findIndex(x => x.section === s && x.id === entry.lesson.id);
    const near = async x => x ? { section: x.section, id: x.id, title: x.title, open: await canOpen(m, c, x.section, x.order) } : null;
    return { section: s, sectionTitle: sec.title, info: !!sec.info, lesson: strip(entry.lesson), items,
      prev: entry.order > 0 ? list[entry.order - 1].id : null, next: entry.order < list.length - 1 ? list[entry.order + 1].id : null,
      prevLesson: await near(flat[at - 1]), nextLesson: await near(flat[at + 1]),
      progress: { maxScreen: p.maxScreen ?? -1, done: !!p.done, endcheck: p.end || {} },
      errorLog: ((el && el.rows) || []).map(r => JSON.parse(r)) };
  }

  /* Checks a lesson question on the server and keeps the end-of-lesson check score. */
  async function lessonCheck(auth, { section, lessonId, itemId, response }) {
    const m = await need(auth);
    const c = await content.get();
    const s = Number(section), entry = c.lessonIndex[s + ':' + lessonId];
    if (!entry || !entry.itemIds.has(itemId)) throw new AppError('not-found', 'Question not found in this lesson.');
    if (!(await canOpen(m, c, s, entry.order))) throw new AppError('permission-denied', 'This lesson needs full access.');
    const q = c.byId[itemId];
    if (!q) throw new AppError('not-found', 'Question not found.');
    const r = cleanResponse(response);
    const ok = mark(q, r) === true;
    await stats.record(m.uid, [{ q, ctx: 'lesson', response: r, correct: ok }]);
    let completed = false, endScore = null;
    if (entry.endcheck.includes(itemId)) {
      const pref = col('progress').doc(m.uid), lk = lessonKey(s, lessonId);
      completed = await db.runTransaction(async tx => {
        const p = (await tx.get(pref)).data() || {};
        const lp = (p.lessons || {})[lk] || {};
        const end = { ...(lp.end || {}), [fkey(itemId)]: ok };
        const n = entry.endcheck.filter(id => end[fkey(id)] === true).length;
        const need80 = Math.ceil(entry.endcheck.length * 0.8);
        endScore = { right: n, of: entry.endcheck.length, needed: need80 };
        const done = lp.done || (n >= need80 ? now() : null);
        tx.set(pref, { lessons: { [lk]: { end: { [fkey(itemId)]: ok }, ...(done ? { done } : {}) } } }, { merge: true });
        return !!done && !lp.done;
      });
    }
    return { ...exam.internal.feedback(q, r, ok), completed, endScore };
  }

  /* Where the student is and how long they have been working, sent about once a minute and when the
     screen changes (active: false). Time credited is the time since the last beat, at most a minute. */
  async function heartbeat(auth, { module, section, lessonId, screen, active }) {
    const m = await need(auth);
    const c = await content.get();
    const s = section === undefined || section === null ? null : Number(section);
    let entry = null;
    if (s !== null && lessonId) {
      entry = c.lessonIndex[s + ':' + lessonId] || null;
      if (entry && !(await canOpen(m, c, s, entry.order))) entry = null;
    }
    const pref = col('progress').doc(m.uid);
    let viewKey = null;
    await db.runTransaction(async tx => {
      const p = (await tx.get(pref)).data() || {};
      const upd = {};
      if (entry) {
        const lk = lessonKey(s, lessonId), lp = (p.lessons || {})[lk] || {};
        const total = screensOf(entry.lesson).length;
        const sc = Math.max(0, Math.min(Number(screen) || 0, total - 1));
        const l = { last: now() };
        if (sc > (lp.maxScreen ?? -1)) l.maxScreen = sc;
        if (!entry.endcheck.length && sc >= total - 1 && !lp.done) l.done = now();
        upd.lessons = { [lk]: l };
        upd.lastLesson = { section: s, lessonId: String(lessonId), screen: sc, at: now() };
        if (active === false) viewKey = { s, lessonId: String(lessonId), sc };
      }
      if (active !== false) {
        const since = p.lastBeat ? now() - p.lastBeat : HEARTBEAT_MS;
        const credit = Math.max(0, Math.min(HEARTBEAT_MS, since));
        if (credit >= 1000) {
          const mod = ['practice', 'exam', 'taster', 'review'].includes(module) ? module : (entry ? 's' + s : 'other');
          upd.time = { [mod]: inc(credit) };
          upd.days = { [dayKey(now())]: inc(credit) };
        }
        upd.lastBeat = now();
      }
      if (Object.keys(upd).length) tx.set(pref, upd, { merge: true });
    });
    if (viewKey) await col('screenStats').doc(fkey(`${viewKey.s}__${viewKey.lessonId}__${viewKey.sc}`)).set({ views: inc(1), section: viewKey.s, lessonId: viewKey.lessonId, screen: viewKey.sc }, { merge: true });
    return { ok: true };
  }

  async function errorLogSave(auth, { section, rows }) {
    const m = await need(auth);
    const s = Number(section);
    if (!Number.isInteger(s) || s < 0 || s > 9 || !Array.isArray(rows) || rows.length > 100) throw new AppError('invalid-argument', 'An error log holds up to 100 rows.');
    const clean = rows.map(r => JSON.stringify((Array.isArray(r) ? r : []).slice(0, 8).map(v => str(v, 200))));
    await col('errorLogs').doc(`${m.uid}__s${s}`).set({ uid: m.uid, section: s, rows: clean, at: now() });
    return { ok: true };
  }

  /* ---------- practice ---------- */
  async function practicePool(c) {
    const st = await settings();
    return st.practicePool === 'all' ? c.practiceAll : c.practiceNonExam;
  }
  function weakOutcomes(prog) {
    const rows = Object.entries(prog.byOutcome || {}).map(([o, v]) => ({ o, n: v.n || 0, pct: v.n ? v.c / v.n : 1 }));
    const weak = rows.filter(r => r.n >= 3 && r.pct < 0.7).sort((a, b) => a.pct - b.pct).map(r => r.o);
    (prog.lastExamWrong || []).forEach(o => { if (!weak.includes(o)) weak.push(o); });
    return weak;
  }
  async function practiceOptions(auth) {
    const m = await need(auth);
    if (!fullAccess(m)) throw new AppError('permission-denied', 'Practice needs full access. Redeem an access code first.');
    const c = await content.get();
    const pool = await practicePool(c);
    const prog = (await col('progress').doc(m.uid).get()).data() || {};
    const count = (f) => { const o = {}; pool.forEach(q => { const k = f(q); o[k] = (o[k] || 0) + 1; }); return o; };
    return { total: pool.length, sections: c.sections.filter(s => s.section > 0).map(s => ({ section: s.section, title: s.title })),
      bySection: count(q => q.syllabus_section), byOutcome: count(q => q.outcome), byType: count(q => q.type), byLevel: count(q => q.level),
      weak: weakOutcomes(prog) };
  }
  /* The next practice question: matching the filters, preferring ones not yet practised. */
  async function practiceNext(auth, { section, outcome, type, level, mode, exclude } = {}) {
    const m = await need(auth);
    if (!fullAccess(m)) throw new AppError('permission-denied', 'Practice needs full access. Redeem an access code first.');
    const c = await content.get();
    let pool = await practicePool(c);
    const prog = (await col('progress').doc(m.uid).get()).data() || {};
    const practised = ((await col('seen').doc(m.uid).get()).data() || {}).practised || {};
    if (mode === 'weak') {
      const weak = weakOutcomes(prog);
      if (!weak.length) return { done: true, message: 'No weak areas yet. Answer more practice questions or sit a mock exam first.' };
      pool = pool.filter(q => weak.includes(q.outcome));
    } else {
      if (section) pool = pool.filter(q => q.syllabus_section === Number(section));
      if (outcome) pool = pool.filter(q => q.outcome === outcome);
      if (type) pool = pool.filter(q => q.type === type);
      if (level) pool = pool.filter(q => q.level === Number(level));
    }
    const ex = new Set(Array.isArray(exclude) ? exclude.slice(0, 500).map(String) : []);
    pool = pool.filter(q => !ex.has(q.id));
    if (!pool.length) return { done: true, message: 'No more questions match these choices.' };
    const fresh = pool.filter(q => !practised[q.id]);
    const from = fresh.length ? fresh : pool.slice().sort((a, b) => practised[a.id] - practised[b.id]).slice(0, Math.max(1, Math.ceil(pool.length / 4)));
    const q = from[crypto.randomInt(from.length)];
    return { item: { id: q.id, outcome: q.outcome, level: q.level, section: q.syllabus_section, ...forClient(q, q.id + ':' + m.uid) },
      remainingFresh: Math.max(0, fresh.length - 1), poolSize: pool.length };
  }
  async function practiceCheck(auth, { id, response }) {
    const m = await need(auth);
    if (!fullAccess(m)) throw new AppError('permission-denied', 'Practice needs full access.');
    const c = await content.get();
    const q = c.byId[String(id || '')];
    if (!q || !(await practicePool(c)).includes(q)) throw new AppError('not-found', 'Question not found.');
    const r = cleanResponse(response);
    const ok = mark(q, r) === true;
    await stats.record(m.uid, [{ q, ctx: 'practice', response: r, correct: ok }]);
    return exam.internal.feedback(q, r, ok);
  }

  /* ---------- progress ---------- */
  function readiness(mocks, prog) {
    const done = mocks.filter(a => a.status === 'submitted').sort((a, b) => b.startedAt - a.startedAt);
    const last3 = done.slice(0, 3).map(a => a.score);
    const avg = last3.length ? last3.reduce((s, v) => s + v, 0) / last3.length : null;
    const lv = prog.byLevel || {};
    const exam = ['2', '3'].reduce((a, k) => ({ n: a.n + ((lv[k] || {}).n || 0), c: a.c + ((lv[k] || {}).c || 0) }), { n: 0, c: 0 });
    const pAcc = exam.n ? exam.c / exam.n : null;
    let level, text;
    if (avg !== null) {
      if (avg >= 30 && last3[0] >= PASS_MARK) { level = 'ready'; text = 'Your recent mock scores are comfortably above the pass mark.'; }
      else if (avg >= PASS_MARK - 3) { level = 'nearly'; text = 'Your recent mock scores are close to the pass mark of 27. Work on your weak areas.'; }
      else { level = 'not_yet'; text = 'Your recent mock scores are below the pass mark of 27. Work through the lessons and practise your weak areas.'; }
    } else if (pAcc !== null && exam.n >= 30) {
      level = pAcc >= 0.83 ? 'nearly' : 'not_yet';
      text = `Based on practice only (${Math.round(pAcc * 100)}% at exam standard). Sit a mock exam for a firmer picture.`;
    } else { level = 'unknown'; text = 'Answer at least 30 exam-standard practice questions or sit a mock exam.'; }
    return { level, text, mockAverage: avg === null ? null : Math.round(avg * 10) / 10, lastScores: last3, practiceAccuracy: pAcc, passMark: PASS_MARK,
      method: 'Average of your last three mock scores (ready: 30 or more with the latest at least 27; nearly: 24 to 29). With no mocks: your accuracy on level 2 and 3 practice questions.' };
  }
  function streak(days) {
    let n = 0, d = now();
    if (!(days || {})[dayKey(d)]) d -= DAY;
    while ((days || {})[dayKey(d)]) { n++; d -= DAY; }
    return n;
  }
  async function progressGet(auth) {
    const m = await need(auth);
    const c = await content.get();
    const prog = (await col('progress').doc(m.uid).get()).data() || {};
    const q = await col('attempts').where('uid', '==', m.uid).get();
    const mocks = q.docs.map(d => ({ id: d.id, ...d.data() })).filter(a => a.status === 'submitted');
    const sections = c.sections.map(s => {
      const ls = s.lessons.map(l => ({ id: l.id, title: l.title, done: !!((prog.lessons || {})[lessonKey(s.section, l.id)] || {}).done }));
      return { section: s.section, title: s.title, lessons: ls.length, done: ls.filter(l => l.done).length, time: (prog.time || {})['s' + s.section] || 0 };
    });
    const out = (map, label) => Object.entries(map || {}).map(([k, v]) => ({ key: k, label: label(k), n: v.n || 0, c: v.c || 0 })).sort((a, b) => String(a.key).localeCompare(String(b.key), 'en', { numeric: true }));
    const badges = [];
    sections.filter(s => s.section > 0 && s.lessons && s.done === s.lessons).forEach(s => badges.push(`Section ${s.section} complete`));
    if (mocks.length) badges.push('First mock exam');
    if (mocks.some(a => a.score >= PASS_MARK)) badges.push('Passed a mock exam');
    const st = streak(prog.days);
    if (st >= 7) badges.push('7-day streak');
    return { sections, byOutcome: out(prog.byOutcome, k => `Outcome ${k}`), byLevel: out(prog.byLevel, k => `Level ${k}`), byType: out(prog.byType, k => k),
      mocks: mocks.sort((a, b) => a.startedAt - b.startedAt).map(a => ({ attemptId: a.id, startedAt: a.startedAt, score: a.score, passed: a.passed })),
      time: prog.time || {}, totalTime: Object.values(prog.time || {}).reduce((s, v) => s + v, 0), streak: st, badges,
      readiness: readiness(mocks, prog), weak: weakOutcomes(prog), lastLesson: prog.lastLesson || null, answered: prog.answered || 0 };
  }

  /* ---------- feedback and flags ---------- */
  /* where: { kind: 'screen'|'lesson'|'module'|'item'|'review'|'coach', section, lessonId, screenId, itemId, attemptId, n, logId } */
  async function resolveWhere(m, where) {
    const w = where || {};
    const c = await content.get();
    const kind = String(w.kind || '');
    const out = { kind };
    if (['screen', 'lesson', 'module'].includes(kind)) {
      const s = Number(w.section);
      if (!c.bySection[s]) throw new AppError('invalid-argument', 'Unknown section.');
      out.section = s;
      if (kind !== 'module') {
        const e = c.lessonIndex[s + ':' + w.lessonId];
        if (!e) throw new AppError('invalid-argument', 'Unknown lesson.');
        out.lessonId = String(w.lessonId); out.lessonTitle = e.lesson.title;
        if (kind === 'screen') {
          const scs = screensOf(e.lesson);
          const i = Number(w.screen);
          if (!Number.isInteger(i) || i < 0 || i >= scs.length) throw new AppError('invalid-argument', 'Unknown screen.');
          out.screen = i; out.screenId = scs[i].display_id || scs[i].id || String(i + 1);
        }
      }
    } else if (kind === 'item') {
      const q = c.byId[String(w.itemId || '')];
      if (!q) throw new AppError('invalid-argument', 'Unknown question.');
      out.itemId = q.id; out.section = q.syllabus_section; out.ctx = ['practice', 'lesson', 'taster'].includes(w.ctx) ? w.ctx : 'practice';
    } else if (kind === 'review') {
      const id = String(w.attemptId || '');
      const a = /^[0-9a-f-]{36}$/.test(id) ? (await col('attempts').doc(id).get()).data() : null;
      const n = Number(w.n);
      if (!a || a.uid !== m.uid || a.status !== 'submitted' || !Number.isInteger(n) || n < 1 || n > a.itemIds.length) throw new AppError('invalid-argument', 'Unknown question.');
      out.attemptId = id; out.n = n; out.itemId = a.itemIds[n - 1]; out.section = (c.byId[out.itemId] || {}).syllabus_section || null;
    } else if (kind === 'coach') {
      const log = (await col('coachLog').doc(String(w.logId || 'x')).get()).data();
      if (!log || log.uid !== m.uid) throw new AppError('invalid-argument', 'Unknown answer.');
      out.logId = String(w.logId); out.section = log.section ?? null;
    } else throw new AppError('invalid-argument', 'Unknown place.');
    return out;
  }
  const whereKey = w => [w.kind, w.section, w.lessonId, w.screen, w.itemId, w.logId].filter(v => v !== undefined && v !== null).join('__');

  async function feedbackSend(auth, { where, thumbs, rating, comment }) {
    const m = await need(auth);
    const w = await resolveWhere(m, where);
    if (thumbs !== undefined && !['up', 'down', null].includes(thumbs)) throw new AppError('invalid-argument', 'Bad thumbs value.');
    if (rating !== undefined && !(Number.isInteger(rating) && rating >= 1 && rating <= 5)) throw new AppError('invalid-argument', 'Rating must be 1 to 5.');
    const key = fkey(m.uid + '__' + whereKey(w)).slice(0, 400);
    const ref = col('feedback').doc(key);
    const target = w.kind === 'screen' ? col('screenStats').doc(fkey(`${w.section}__${w.lessonId}__${w.screen}`))
      : w.kind === 'item' || w.kind === 'review' ? col('itemStats').doc(w.itemId)
        : w.kind === 'lesson' ? col('lessonStats').doc(fkey(`${w.section}__${w.lessonId}`)) : col('lessonStats').doc(fkey(`module__${w.section}`));
    // the student's feedback and the counters change together, in one transaction
    await db.runTransaction(async tx => {
      const old = (await tx.get(ref)).data() || {};
      tx.set(ref, { uid: m.uid, email: m.email, cohort: m.cohort, where: w, ...(thumbs !== undefined ? { thumbs } : {}),
        ...(rating !== undefined ? { rating } : {}), ...(comment !== undefined ? { comment: str(comment, 1000) } : {}), at: now() }, { merge: true });
      const upd = {};
      if (thumbs !== undefined && thumbs !== old.thumbs) {
        if (old.thumbs) upd[old.thumbs] = inc(-1);
        if (thumbs) upd[thumbs] = inc(1);
      }
      if (rating !== undefined) { upd.ratingSum = inc(rating - (old.rating || 0)); if (!old.rating) upd.ratings = inc(1); }
      if (Object.keys(upd).length) tx.set(target, { ...upd, ...(w.kind === 'screen' ? { section: w.section, lessonId: w.lessonId, screen: w.screen } : {}) }, { merge: true });
    });
    return { ok: true };
  }

  async function flagCreate(auth, { where, reason, comment }) {
    const m = await need(auth);
    const w = await resolveWhere(m, where);
    if (!FLAG_REASONS.includes(reason)) throw new AppError('invalid-argument', 'Choose a reason.');
    const recent = await col('flags').where('uid', '==', m.uid).get();
    if (recent.docs.filter(d => d.data().createdAt > now() - DAY).length >= 30) throw new AppError('resource-exhausted', 'You have sent 30 flags today. Thank you. Try again tomorrow.');
    const id = crypto.randomUUID();
    const severity = reason === FLAG_REASONS[0] ? 1 : reason === FLAG_REASONS[2] ? 2 : 3;
    await col('flags').doc(id).set({ id, uid: m.uid, email: m.email, cohort: m.cohort, where: w, section: w.section ?? null, reason, severity,
      comment: str(comment, 2000), status: 'new', reply: '', createdAt: now(), updatedAt: now(), history: [] });
    const target = w.kind === 'screen' ? col('screenStats').doc(fkey(`${w.section}__${w.lessonId}__${w.screen}`))
      : (w.kind === 'item' || w.kind === 'review') ? col('itemStats').doc(w.itemId) : null;
    if (target) await target.set({ flags: inc(1) }, { merge: true });
    return { ok: true, id };
  }
  async function myFlags(auth) {
    const m = await need(auth);
    const q = await col('flags').where('uid', '==', m.uid).get();
    return { flags: q.docs.map(d => d.data()).sort((a, b) => b.createdAt - a.createdAt).map(f => ({ id: f.id, where: publicWhere(f.where), reason: f.reason,
      comment: f.comment, status: f.status, reply: f.reply, createdAt: f.createdAt, updatedAt: f.updatedAt })) };
  }
  /* students never see question ids from a mock exam */
  const publicWhere = w => { const o = { ...w }; if (o.kind === 'review') delete o.itemId; return o; };

  return { api: { course, lesson, lessonCheck, heartbeat, errorLogSave, practiceOptions, practiceNext, practiceCheck, progressGet,
    feedbackSend, flagCreate, myFlags }, internal: { readiness, weakOutcomes, streak, resolveWhere } };
}

module.exports = { makeLearn };
