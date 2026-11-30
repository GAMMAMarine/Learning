'use strict';
/* Profile, access codes, taster questions and the mock exam engine. */
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const { mark, keyText, responseText, whyWrongFor, conforms } = require('./marking');
const { buildPaper } = require('./paper');
const { TYPE_NAMES } = require('./record');
const { AppError, forClient, cleanResponse, WITHDRAWN, DAY, SECTION_TITLES } = require('./core');

const EXAM_MS = 90 * 60 * 1000;          // 90 minutes
const GRACE_MS = 60 * 1000;              // network grace for the last save
const PASS_MARK = 27, N_QUESTIONS = 36;
const DAILY_EXAM_STARTS = 3;
const REDEEM_TRIES_PER_HOUR = 8;

function makeExam(x) {
  const { db, now, core, content, stats, dataDir } = x;
  const { col, identify, need, fullAccess, settings } = core;
  const itemOf = (c, id) => c.byId[id] || WITHDRAWN;
  /* The questions exactly as they were served in an attempt, even if a question was edited since. */
  async function servedItems(c, a) {
    return Promise.all(a.itemIds.map(async (id, i) => {
      const live = c.byId[id], v = (a.itemVers || [])[i];
      if (live && (v === undefined || (live.version || 1) === v)) return live;
      if (v !== undefined) {
        const d = (await col('itemVersions').doc(`${id}__v${v}`).get()).data();
        if (d) return JSON.parse(d.json);
      }
      return live || WITHDRAWN;
    }));
  }
  const sectionTitle = (c, s) => (c.bySection[s] && c.bySection[s].title) || `Section ${s}`;

  function imagesData(list) {
    return (list || []).map(f => {
      const p = path.join(dataDir, 'private_media', path.basename(f));
      const mime = /\.svg$/i.test(p) ? 'image/svg+xml' : /\.jpe?g$/i.test(p) ? 'image/jpeg' : 'image/png';
      return fs.existsSync(p) ? `data:${mime};base64,` + fs.readFileSync(p).toString('base64') : null;
    }).filter(Boolean);
  }
  /* What a student sees after answering a question (practice, lesson, taster). */
  function feedback(q, r, ok) {
    return { correct: ok, key: keyText(q), reasoning: q.reasoning || '', whyWrong: ok ? [] : whyWrongFor(q, r),
      reasoningImages: ok ? [] : imagesData(q.reasoning_images),
      lesson: { syllabusSection: q.syllabus_section, subsection: q.subsection || '' } };
  }

  async function activeAttempt(m) {
    const id = m.user.activeAttempt;
    if (!id) return null;
    const a = (await col('attempts').doc(id).get()).data();
    if (!a || a.status !== 'in_progress') return null;
    if (await finalizeIfExpired(id, a)) return null;
    return { id, a };
  }

  async function me(auth) {
    const m = await identify(auth);
    if (!m.enrolled) return { enrolled: false, email: m.email };
    const t = (auth.token || {});
    const newSession = !m.user.lastSeen || m.user.lastSeen < now() - 30 * 60000;
    await m.uref.set({ uid: m.uid, email: m.email, lastSeen: now(), createdAt: m.user.createdAt || now(), picture: t.picture || '',
      ...(newSession ? { lastLogin: now(), logins: (m.user.logins || 0) + 1 } : {}) }, { merge: true });
    if (newSession) await m.aref.set({ lastLogin: now(), signedIn: true, uid: m.uid, logins: (m.entry.logins || 0) + 1 }, { merge: true });
    const act = await activeAttempt(m);
    const st = await settings();
    return { enrolled: true, email: m.email, name: m.name, role: m.role, cohort: m.cohort,
      access: { full: fullAccess(m), until: m.entry.accessUntil || null }, inProgress: act ? act.id : null,
      features: { coach: !!st.coachEnabled } };
  }

  async function redeemCode(auth, { code }) {
    const m = await need(auth);
    const c = String(code || '').trim().toUpperCase().replace(/\s+/g, '');
    const tref = col('throttle').doc(m.uid);
    await db.runTransaction(async tx => {
      const th = (await tx.get(tref)).data() || {};
      const tries = (th.redeemTries || []).filter(t => t > now() - 3600000);
      if (tries.length >= REDEEM_TRIES_PER_HOUR) throw new AppError('resource-exhausted', 'Too many tries. Try again in an hour.');
      tx.set(tref, { redeemTries: [...tries, now()] }, { merge: true });
    });
    if (!/^DAP-[A-Z0-9]{4}-[A-Z0-9]{4}$/.test(c)) throw new AppError('failed-precondition', 'That code is not valid.');
    const cref = col('codes').doc(c);
    return db.runTransaction(async tx => {
      const cd = (await tx.get(cref)).data();
      const e = (await tx.get(m.aref)).data() || {};
      if (!cd) throw new AppError('failed-precondition', 'That code is not valid.');
      if (cd.revoked) throw new AppError('failed-precondition', 'That code has been withdrawn.');
      if (cd.redeemBy && cd.redeemBy < now()) throw new AppError('failed-precondition', 'That code has expired.');
      if ((cd.redemptions || []).some(r => r.uid === m.uid)) throw new AppError('already-exists', 'You have already used this code.');
      if ((cd.uses || 0) >= cd.maxUses) throw new AppError('failed-precondition', 'That code has already been used.');
      const until = Math.max(now(), e.accessUntil || 0) + cd.durationDays * DAY;
      tx.update(cref, { uses: (cd.uses || 0) + 1, redemptions: [...(cd.redemptions || []), { uid: m.uid, email: m.email, at: now() }] });
      tx.set(m.aref, { accessUntil: until, codes: [...(e.codes || []), c], ...(cd.cohort && !e.cohort ? { cohort: cd.cohort } : {}) }, { merge: true });
      return { ok: true, accessUntil: until };
    });
  }

  async function tasterList(auth) {
    await need(auth);
    const c = await content.get();
    const sections = [];
    for (let s = 1; s <= 9; s++) {
      sections.push({ section: s, title: sectionTitle(c, s),
        items: c.items.filter(q => q.taster && q.syllabus_section === s && c.servableIds.has(q.id)).map(q => ({ id: q.id, outcome: q.outcome, level: q.level, ...forClient(q, q.id) })) });
    }
    return { sections };
  }
  async function tasterCheck(auth, { id, response }) {
    const m = await need(auth);
    const c = await content.get();
    const q = c.byId[String(id || '')];
    if (!q || !q.taster || !c.servableIds.has(q.id)) throw new AppError('not-found', 'Question not found.');
    const r = cleanResponse(response);
    const ok = mark(q, r) === true;
    await stats.record(m.uid, [{ q, ctx: 'taster', response: r, correct: ok }]);
    return feedback(q, r, ok);
  }

  /* ---------- exam ---------- */
  async function payload(c, id, a) {
    const served = await servedItems(c, a);
    return { attemptId: id, startedAt: a.startedAt, deadline: a.deadline, serverNow: now(), status: a.status,
      questions: served.map((q, i) => ({ n: i + 1, section: Math.floor(i / 12) + 1, ...forClient(q, id + ':' + i) })),
      responses: a.responses || {}, flags: a.flags || {}, seq: a.seq || {}, sectionTitles: SECTION_TITLES };
  }

  /* One attempt at a time per person: the user document is the lock, taken in a transaction. */
  async function examStart(auth, { declaration } = {}) {
    const m = await need(auth);
    if (!fullAccess(m)) throw new AppError('permission-denied', 'Mock exams need full access. Redeem an access code first.');
    const c = await content.get();
    const act = await activeAttempt(m);
    if (act) return await payload(c, act.id, act.a);
    if (declaration !== true) throw new AppError('failed-precondition', 'Accept the candidate declaration to start.');
    const pool = c.items.filter(q => q.kind === 'bank' && q.exam_eligible && q.status === 'approved');
    const { blueprint } = await settings();
    const sref = col('seen').doc(m.uid);
    const ref = col('attempts').doc(crypto.randomUUID());
    const res = await db.runTransaction(async tx => {
      const u = (await tx.get(m.uref)).data() || {};
      const curRef = u.activeAttempt ? col('attempts').doc(u.activeAttempt) : null;
      const cur = curRef ? (await tx.get(curRef)).data() : null;
      const sdoc = (await tx.get(sref)).data() || {};
      const seen = sdoc.items || {}, practised = sdoc.practised || {};
      if (cur && cur.status === 'in_progress') {
        if (now() <= cur.deadline + GRACE_MS) return { resume: u.activeAttempt, a: cur };
        throw new AppError('aborted', 'Your previous attempt is being submitted. Try again in a moment.');
      }
      const starts = (u.examStarts || []).filter(t => t > now() - DAY);
      if (m.role === 'student' && starts.length >= DAILY_EXAM_STARTS) throw new AppError('resource-exhausted', `You can start ${DAILY_EXAM_STARTS} mock exams in 24 hours.`);
      const famSeen = new Set(Object.keys(seen).map(id => (c.byId[id] || {}).family).filter(Boolean));
      const built = buildPaper(pool, seen, blueprint, 400, famSeen, practised);
      if (built.items.length !== N_QUESTIONS) throw new AppError('internal', 'Paper build failed.');
      const t = now();
      const a = { uid: m.uid, email: m.email, cohort: m.cohort, role: m.role, itemIds: built.items.map(q => q.id), itemVers: built.items.map(q => q.version || 1), blueprint,
        repeats: built.repeats, practisedServed: built.practised || 0, mix: built.mix,
        declarationAt: t, startedAt: t, deadline: t + EXAM_MS, status: 'in_progress', responses: {}, flags: {}, seq: {} };
      const add = {}; built.items.forEach(q => { add[q.id] = t; });
      tx.set(ref, a);
      tx.set(sref, { items: add }, { merge: true });
      tx.set(m.uref, { activeAttempt: ref.id, examStarts: [...starts, t] }, { merge: true });
      return { resume: null, a };
    });
    return await payload(c, res.resume || ref.id, res.a);
  }

  async function ownAttempt(m, attemptId) {
    const id = String(attemptId || '');
    if (!/^[0-9a-f-]{36}$/.test(id)) throw new AppError('not-found', 'Attempt not found.');
    const ref = col('attempts').doc(id);
    const a = (await ref.get()).data();
    if (!a || a.uid !== m.uid) throw new AppError('not-found', 'Attempt not found.');
    return { ref, a };
  }

  async function examGet(auth, { attemptId }) {
    const m = await need(auth);
    const { a } = await ownAttempt(m, attemptId);
    if (a.status === 'in_progress' && await finalizeIfExpired(attemptId, a)) return { status: 'submitted', attemptId };
    return await payload(await content.get(), attemptId, a);
  }

  /* Saves one answer inside a transaction, so a save can never land after the attempt is marked.
     seq: the time of the answer on the server clock; an older save never overwrites a newer one. */
  async function examSave(auth, { attemptId, n, response, flagged, seq }) {
    const m = await need(auth);
    const { ref, a: a0 } = await ownAttempt(m, attemptId);
    const i = Number(n);
    if (!Number.isInteger(i) || i < 1 || i > N_QUESTIONS) throw new AppError('invalid-argument', 'Bad question number.');
    if (response === undefined && flagged === undefined) throw new AppError('invalid-argument', 'Nothing to save.');
    const resp = response === undefined ? undefined : cleanResponse(response);
    if (resp !== undefined && resp !== null && a0.status === 'in_progress' && now() <= a0.deadline + GRACE_MS) {
      const q0 = (await servedItems(await content.get(), a0))[i - 1];
      if (q0 && !conforms(q0, resp)) throw new AppError('invalid-argument', 'Answer not in a valid form for this question.');
    }
    const sq = seq === undefined ? null : Number(seq);
    if (sq !== null && !(Number.isInteger(sq) && sq >= 0)) throw new AppError('invalid-argument', 'Bad sequence number.');
    const out = await db.runTransaction(async tx => {
      const a = (await tx.get(ref)).data();
      if (a.status !== 'in_progress') return { closed: true };
      if (now() > a.deadline + GRACE_MS) return { expired: true };
      const upd = {};
      if (resp !== undefined) {
        const last = (a.seq || {})[i];
        if (sq !== null && last !== undefined && sq <= last) return { ok: true, stale: true, deadline: a.deadline };
        upd['responses.' + i] = resp;
        if (sq !== null) upd['seq.' + i] = sq;
      }
      if (flagged !== undefined) upd['flags.' + i] = !!flagged;
      tx.update(ref, upd);
      return { ok: true, deadline: a.deadline };
    });
    if (out.expired) { await finalize(attemptId); throw new AppError('deadline-exceeded', 'Time is up. Your answers have been submitted.'); }
    if (out.closed) throw new AppError('failed-precondition', 'This attempt has been submitted.');
    return { ok: true, stale: !!out.stale, serverNow: now(), deadline: out.deadline };
  }

  async function examSubmit(auth, { attemptId }) {
    const m = await need(auth);
    const { a } = await ownAttempt(m, attemptId);
    if (a.status === 'in_progress') await finalize(attemptId);
    return examResult(auth, { attemptId });
  }

  async function finalizeIfExpired(id, a) {
    if (a.status === 'in_progress' && now() > a.deadline + GRACE_MS) { await finalize(id); return true; }
    return false;
  }
  /* Marks the attempt from the copy read inside the transaction; a second call does nothing. */
  async function finalize(id) {
    const c = await content.get();
    const ref = col('attempts').doc(id);
    const done = await db.runTransaction(async tx => {
      const a = (await tx.get(ref)).data();
      if (!a || a.status !== 'in_progress') return null;
      const uref = col('users').doc(a.uid), aref = col('allowlist').doc(a.email);
      const u = (await tx.get(uref)).data() || {};
      const e = (await tx.get(aref)).data();
      const served = await servedItems(c, a);
      const perQ = served.map((q, i) => mark(q, (a.responses || {})[i + 1]) === true);
      const score = perQ.filter(Boolean).length;
      const end = Math.min(now(), a.deadline);
      tx.update(ref, { status: 'submitted', submittedAt: now(), timeUsedMs: end - a.startedAt,
        perQ, score, passed: score >= PASS_MARK, autoSubmitted: now() >= a.deadline });
      if (u.activeAttempt === id) tx.set(uref, { activeAttempt: null }, { merge: true });
      if (e) tx.set(aref, { attempts: (e.attempts || 0) + 1, best: Math.max(e.best || 0, score), last: score, lastAttemptAt: a.startedAt,
        passedOnce: !!(e.passedOnce || score >= PASS_MARK) }, { merge: true });
      return { a, perQ, served };
    });
    if (done) {
      try {
        await stats.record(done.a.uid, done.served.map((q, i) => ({ q, ctx: 'exam', response: (done.a.responses || {})[i + 1] ?? null, correct: done.perQ[i] })).filter(r => r.q && r.q.id));
        await col('progress').doc(done.a.uid).set({ lastExamWrong: done.served.filter((q, i) => !done.perQ[i]).map(q => q.outcome).filter(Boolean) }, { merge: true });
      } catch (e) { console.error('stats after finalize', e); }
    }
  }

  async function resultView(c, id, a, withReview) {
    const qs = await servedItems(c, a);
    const tally = (keyFn, labelFn) => {
      const t = {};
      qs.forEach((q, i) => { const k = keyFn(q, i); t[k] = t[k] || { key: k, label: labelFn(q, i), correct: 0, of: 0 }; t[k].of++; if (a.perQ[i]) t[k].correct++; });
      return Object.values(t);
    };
    const out = { attemptId: id, score: a.score, of: qs.length, passMark: PASS_MARK, passed: a.passed,
      startedAt: a.startedAt, submittedAt: a.submittedAt, timeUsedMs: a.timeUsedMs, autoSubmitted: !!a.autoSubmitted,
      bySection: tally((q, i) => Math.floor(i / 12) + 1, (q, i) => `Section ${Math.floor(i / 12) + 1}: ${SECTION_TITLES[Math.floor(i / 12) + 1]}`),
      byOutcome: tally(q => q.outcome || 'withdrawn', q => q.outcome ? `Outcome ${q.outcome}` : 'Withdrawn question').sort((p, r) => String(p.key).localeCompare(String(r.key))),
      byType: tally(q => q.type, q => TYPE_NAMES[q.type]) };
    out.weakOutcomes = out.byOutcome.filter(o => o.correct < o.of && o.key !== 'withdrawn').map(o => o.key);
    if (withReview) {
      out.review = qs.map((q, i) => {
        const r = (a.responses || {})[i + 1];
        const ok = a.perQ[i];
        const row = { n: i + 1, section: Math.floor(i / 12) + 1, typeName: TYPE_NAMES[q.type], outcome: q.outcome || '',
          stem: q.stem, images: q.images || [], yourAnswer: responseText(q, r), correct: ok,
          flagged: !!(a.flags || {})[i + 1], question: forClient(q, id + ':' + i) };
        if (!ok && q !== WITHDRAWN) Object.assign(row, { key: keyText(q), reasoning: q.reasoning, whyWrong: whyWrongFor(q, r),
          reasoningImages: imagesData(q.reasoning_images),
          lesson: { syllabusSection: q.syllabus_section, title: sectionTitle(c, q.syllabus_section), subsection: q.subsection || '' } });
        if (q === WITHDRAWN) Object.assign(row, { key: '—', reasoning: 'This question was withdrawn after the attempt.', whyWrong: [], reasoningImages: [], lesson: { syllabusSection: '', title: '', subsection: '' } });
        return row;
      });
    }
    return out;
  }

  async function examResult(auth, { attemptId }) {
    const m = await need(auth);
    let { ref, a } = await ownAttempt(m, attemptId);
    if (a.status !== 'submitted') {
      if (!(await finalizeIfExpired(attemptId, a))) throw new AppError('failed-precondition', 'This attempt is still in progress.');
      a = (await ref.get()).data();
    }
    return await resultView(await content.get(), attemptId, a, true);
  }

  async function myAttempts(auth) {
    const m = await need(auth);
    await activeAttempt(m);
    const q = await col('attempts').where('uid', '==', m.uid).get();
    const list = q.docs.map(d => { const a = d.data();
      return { attemptId: d.id, status: a.status, startedAt: a.startedAt, submittedAt: a.submittedAt || null,
        score: a.status === 'submitted' ? a.score : null, passed: a.status === 'submitted' ? a.passed : null, timeUsedMs: a.timeUsedMs || null }; });
    return { attempts: list.sort((p, r) => r.startedAt - p.startedAt) };
  }

  async function sweepExpired() {
    const q = await col('attempts').where('status', '==', 'in_progress').get();
    let n = 0; for (const d of q.docs) if (await finalizeIfExpired(d.id, d.data())) n++;
    return n;
  }

  return { api: { me, redeemCode, tasterList, tasterCheck, examStart, examGet, examSave, examSubmit, examResult, myAttempts },
    internal: { sweepExpired, finalizeIfExpired, resultView, feedback, activeAttempt, imagesData } };
}

module.exports = { makeExam, EXAM_MS, PASS_MARK, N_QUESTIONS };
