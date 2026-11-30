'use strict';
/* The question bank and lesson editors. Faculty and admins write drafts; only an admin approves a
   draft, which makes it live and keeps the previous version. Nothing changes in live content
   without an approval (the quality rule). Needs the content loaded into the database first. */
const crypto = require('crypto');
const { evaluate, HOLDS } = require('./eligibility');
const { validate, TYPES, OUTCOMES, STATUSES } = require('./record');
const { mark, keyResponse, markable } = require('./marking');
const { AppError, forClient, str } = require('./core');
const { itemDoc, lessonDoc, lessonDocId } = require('./content');

const SCREEN_TYPES = ['objective', 'teach', 'example', 'quickcheck', 'practice', 'practice_set', 'mistakes', 'summary', 'endcheck', 'errorlog'];
const BLOCK_KINDS = ['p', 'list', 'table', 'callout', 'figure', 'cardgrid', 'reveal', 'flipcards', 'order', 'sort', 'worked'];
/* fields an editor may set on a question; everything else is managed by the server */
const EDITABLE = ['outcome', 'subsection', 'level', 'type', 'stem', 'instruction', 'options', 'key', 'answer_text', 'reasoning', 'why_wrong',
  'voyage_section', 'enemies', 'family', 'statements', 'text_with_gaps', 'rows', 'columns', 'dropdowns', 'objects', 'positions', 'tokens',
  'regions', 'key_format', 'interchangeable_gaps', 'interchangeable_positions', 'position_labels', 'objects_reusable', 'columns_reusable',
  'images', 'reasoning_images', 'source', 'author', 'checker', 'status', 'exam_holds', 'under_review', 'taster', 'ordered_list'];

function makeEditor(x) {
  const { db, now, core, content } = x;
  const { col, need } = core;
  const STAFF = ['admin', 'faculty'], ADMIN = ['admin'];
  const needSeeded = async () => { const c = await content.get(); if (!c.seeded) throw new AppError('failed-precondition', 'Load the content into the database first (Settings → Load content).'); return c; };

  /* ---------- questions ---------- */
  async function adminItems(auth, f = {}) {
    await need(auth, STAFF);
    const c = await content.get();
    let rows = c.items;
    if (f.kind) rows = rows.filter(q => q.kind === f.kind);
    if (f.section) rows = rows.filter(q => q.syllabus_section === Number(f.section));
    if (f.outcome) rows = rows.filter(q => q.outcome === f.outcome);
    if (f.type) rows = rows.filter(q => q.type === f.type);
    if (f.level) rows = rows.filter(q => q.level === Number(f.level));
    if (f.status) rows = rows.filter(q => q.status === f.status);
    if (f.exam === 'yes') rows = rows.filter(q => q.exam_eligible); else if (f.exam === 'no') rows = rows.filter(q => !q.exam_eligible);
    if (f.q) { const s = String(f.q).toLowerCase(); rows = rows.filter(q => q.id.toLowerCase().includes(s) || String(q.stem).toLowerCase().includes(s)); }
    const page = Math.max(0, Number(f.page) || 0), size = 50;
    return { total: rows.length, page, pages: Math.ceil(rows.length / size), seeded: c.seeded,
      items: rows.slice(page * size, page * size + size).map(q => ({ id: q.id, kind: q.kind, section: q.syllabus_section, outcome: q.outcome, type: q.type,
        level: q.level || null, status: q.status, exam: !!q.exam_eligible, taster: !!q.taster, version: q.version || 1, stem: String(q.stem).slice(0, 160),
        exclusions: q.exclusions || [] })) };
  }
  async function adminItemGet(auth, { id }) {
    await need(auth, STAFF);
    const c = await content.get();
    const q = c.byId[String(id || '')];
    if (!q) throw new AppError('not-found', 'Question not found.');
    const [vs, ds] = await Promise.all([col('itemVersions').where('id', '==', q.id).get(), col('drafts').where('targetId', '==', q.id).get()]);
    return { item: q, preview: forClient(q, 'preview'), check: checkItem(q), holds: HOLDS, outcomes: OUTCOMES, types: TYPES, statuses: STATUSES,
      versions: vs.docs.map(d => d.data()).map(v => ({ version: v.version, savedAt: v.savedAt, by: v.by, note: v.note || '' })).sort((a, b) => b.version - a.version),
      drafts: ds.docs.map(d => d.data()).map(dr => ({ id: dr.id, status: dr.status, by: dr.by, at: dr.at, note: dr.note })).sort((a, b) => b.at - a.at) };
  }
  function checkItem(q) {
    const v = validate(q);
    const e = evaluate(q);
    const keyOk = markable(q) ? mark(q, keyResponse(q)) === true : false;
    return { errors: v.errors, warnings: v.warnings, keyMarksCorrect: keyOk, examEligible: e.exam_eligible, exclusions: e.exclusions };
  }
  function cleanItem(data, base) {
    if (!data || typeof data !== 'object') throw new AppError('invalid-argument', 'No question data.');
    const s = JSON.stringify(data); if (s.length > 60000) throw new AppError('invalid-argument', 'Question too large.');
    const q = { ...(base || {}) };
    EDITABLE.forEach(k => { if (data[k] !== undefined) q[k] = data[k]; });
    if (q.exam_holds && !Array.isArray(q.exam_holds)) throw new AppError('invalid-argument', 'Holds must be a list.');
    (q.exam_holds || []).forEach(h => { if (!HOLDS.includes(h)) throw new AppError('invalid-argument', 'Unknown hold: ' + h); });
    return q;
  }
  async function adminItemCheck(auth, { id, data, section }) {
    await need(auth, STAFF);
    const c = await content.get();
    const base = id ? c.byId[id] : { id: `S${Number(section) || 1}-Q0`, kind: 'bank', syllabus_section: Number(section) || 1, status: 'draft' };
    if (id && !base) throw new AppError('not-found', 'Question not found.');
    const q = cleanItem(data, base);
    return { check: checkItem(q), preview: forClient(q, 'preview') };
  }

  /* ---------- drafts ---------- */
  async function draftSave(auth, { kind, targetId, section, data, note }) {
    const m = await need(auth, STAFF);
    const c = await needSeeded();
    const id = crypto.randomUUID();
    let doc;
    if (kind === 'item') {
      const base = targetId ? c.byId[targetId] : null;
      if (targetId && !base) throw new AppError('not-found', 'Question not found.');
      const s = base ? base.syllabus_section : Number(section);
      if (!base && !(Number.isInteger(s) && s >= 1 && s <= 9)) throw new AppError('invalid-argument', 'Choose a section for a new question.');
      const q = cleanItem(data, base || { kind: 'bank', syllabus_section: s, status: 'draft', id: `S${s}-Q0` });
      doc = { id, kind, targetId: targetId || null, section: s, json: JSON.stringify(q), check: checkItem(q) };
    } else if (kind === 'lesson') {
      const s = Number(section), lessonId = String(targetId || '');
      const entry = c.lessonIndex[s + ':' + lessonId];
      if (!entry) throw new AppError('not-found', 'Lesson not found.');
      const l = checkLesson(c, data, lessonId);
      const live = c.seeded ? (await col('lessons').doc(lessonDocId(s, lessonId)).get()).data() : null;
      const warnings = l.__warnings || []; delete l.__warnings;
      doc = { id, kind, targetId: lessonId, section: s, json: JSON.stringify(l), baseVersion: live ? live.version || 1 : 1, check: { errors: [], warnings } };
    } else throw new AppError('invalid-argument', 'Kind must be item or lesson.');
    await col('drafts').doc(id).set({ ...doc, status: 'pending', by: m.email, at: now(), note: str(note, 500) });
    return { ok: true, id, check: doc.check };
  }
  function checkLesson(c, data, lessonId) {
    if (!data || typeof data !== 'object' || Array.isArray(data)) throw new AppError('invalid-argument', 'No lesson data.');
    const s = JSON.stringify(data);
    if (Buffer.byteLength(s, 'utf8') > 800000) throw new AppError('invalid-argument', 'Lesson too large.');
    const l = JSON.parse(s);
    if (l.id !== lessonId) throw new AppError('invalid-argument', 'The lesson id cannot change.');
    if (!l.title || typeof l.title !== 'string') throw new AppError('invalid-argument', 'The lesson needs a title.');
    const warnings = [];
    const bad = msg => { throw new AppError('invalid-argument', msg); };
    const scs = Array.isArray(l.screens) ? l.screens : [];
    if (!scs.length && !Array.isArray(l.info)) bad('The lesson needs screens.');
    (l.info || []).forEach((pg, i) => { if (!pg || typeof pg !== 'object' || !Array.isArray(pg.blocks)) bad(`Page ${i + 1} needs a heading and a list of blocks.`); });
    (l.info || []).forEach((pg, i) => pg.blocks.forEach((b, j) => { if (!b || typeof b !== 'object' || !BLOCK_KINDS.includes(b.kind)) bad(`Page ${i + 1}, block ${j + 1}: unknown or empty block.`); }));
    scs.forEach((sc, i) => {
      if (!sc || typeof sc !== 'object' || Array.isArray(sc)) bad(`Screen ${i + 1} is empty.`);
      if (!SCREEN_TYPES.includes(sc.type)) bad(`Screen ${i + 1}: unknown type "${sc.type}".`);
      if (sc.blocks !== undefined && !Array.isArray(sc.blocks)) bad(`Screen ${i + 1}: blocks must be a list.`);
      (sc.blocks || []).forEach((b, j) => { if (!b || typeof b !== 'object' || !BLOCK_KINDS.includes(b.kind)) bad(`Screen ${i + 1}, block ${j + 1}: unknown or empty block.`); });
      if (sc.timed_minutes !== undefined && !(Number.isInteger(sc.timed_minutes) && sc.timed_minutes > 0 && sc.timed_minutes <= 180)) bad(`Screen ${i + 1}: timed_minutes must be a whole number of minutes.`);
      if (sc.type === 'errorlog' && !(Array.isArray(sc.columns) && sc.columns.length && sc.columns.every(x => typeof x === 'string'))) bad(`Screen ${i + 1}: an error log needs a list of column names.`);
      if (['example', 'practice'].includes(sc.type) && !sc.item) bad(`Screen ${i + 1}: needs a question (item).`);
      if (['quickcheck', 'endcheck', 'practice_set'].includes(sc.type) && !(Array.isArray(sc.items) && sc.items.length && sc.items.every(x => typeof x === 'string'))) bad(`Screen ${i + 1}: needs a list of question ids (items).`);
      const refs = [sc.item, ...((Array.isArray(sc.items) && typeof sc.items[0] === 'string') ? sc.items : [])].filter(Boolean);
      refs.forEach(r => {
        if (!c.byId[r]) bad(`Screen ${i + 1}: question ${r} does not exist.`);
        if (!c.servableIds.has(r)) (sc.type === 'endcheck' ? bad : w => warnings.push(w))(`Screen ${i + 1}: question ${r} cannot be answered and marked (not approved or no working key).`);
      });
      const figs = [sc.figure, ...(sc.figures || []), ...(sc.blocks || []).filter(b => b.kind === 'figure')].filter(Boolean);
      figs.forEach(f => { if (!/^content\/s\d\/figs\/[\w.-]+$/.test(String(f.src || ''))) warnings.push(`Screen ${i + 1}: figure path ${f.src} is not a lesson figure.`); });
    });
    l.__warnings = warnings;
    return l;
  }
  async function adminDrafts(auth, { status = 'pending', kind } = {}) {
    await need(auth, STAFF);
    const q = await col('drafts').where('status', '==', String(status)).get();
    let rows = q.docs.map(d => d.data());
    if (kind) rows = rows.filter(r => r.kind === kind);
    return { drafts: rows.sort((a, b) => b.at - a.at).map(({ json, ...r }) => r) };
  }
  async function adminDraftGet(auth, { id }) {
    await need(auth, STAFF);
    const d = (await col('drafts').doc(String(id || 'x')).get()).data();
    if (!d) throw new AppError('not-found', 'Draft not found.');
    const c = await content.get();
    const data = JSON.parse(d.json);
    const live = d.kind === 'item' ? (d.targetId ? c.byId[d.targetId] || null : null) : (c.lessonIndex[d.section + ':' + d.targetId] || {}).lesson || null;
    return { draft: { ...d, data, json: undefined }, live, preview: d.kind === 'item' ? forClient(data, 'preview') : null };
  }
  /* Approve: the draft becomes the live version; the old version is kept. Reject: nothing changes. */
  async function adminDraftDecide(auth, { id, decision, comment }) {
    const m = await need(auth, ADMIN);
    const c = await needSeeded();
    const dref = col('drafts').doc(String(id || 'x'));
    if (!['approve', 'reject'].includes(decision)) throw new AppError('invalid-argument', 'Decision must be approve or reject.');
    let liveId = null;
    await db.runTransaction(async tx => {
      const d = (await tx.get(dref)).data();
      if (!d) throw new AppError('not-found', 'Draft not found.');
      if (d.status !== 'pending') throw new AppError('failed-precondition', 'This draft has already been decided.');
      if (decision === 'reject') { tx.update(dref, { status: 'rejected', decidedBy: m.email, decidedAt: now(), comment: str(comment, 1000) }); return; }
      const data = JSON.parse(d.json);
      if (d.kind === 'item') {
        let targetId = d.targetId;
        const metaRef = col('settings').doc('ids');
        const meta = (await tx.get(metaRef)).data() || {};
        const liveRef = targetId ? col('items').doc(targetId) : null;
        const liveDoc = liveRef ? (await tx.get(liveRef)).data() : null;
        if (targetId && !liveDoc) throw new AppError('not-found', 'The live question is missing.');
        const old = liveDoc ? JSON.parse(liveDoc.json) : null;
        if (old && (old.version || 1) !== ((JSON.parse(d.json).version) || 1)) throw new AppError('aborted', 'The question has changed since this draft was written. Open it again and redo the change.');
        if (!targetId) {
          const max = Math.max(meta['s' + d.section] || 0, ...c.items.filter(q => q.kind === 'bank' && q.syllabus_section === d.section).map(q => q.qno || 0));
          targetId = `S${d.section}-Q${max + 1}`;
          tx.set(metaRef, { ['s' + d.section]: max + 1 }, { merge: true });
          data.qno = max + 1;
        }
        const q = { ...data, id: targetId, kind: old ? old.kind : 'bank', syllabus_section: d.section, version: (old ? old.version || 1 : 0) + 1,
          record_date: new Date(now()).toLocaleDateString('en-GB'), lesson_example: old ? !!old.lesson_example : false };
        const v = validate(q);
        if (v.errors.length) throw new AppError('failed-precondition', 'The question has errors: ' + v.errors.join(', '));
        Object.assign(q, (({ exam_eligible, exclusions }) => ({ exam_eligible, exclusions }))(evaluate(q)));
        if (old) tx.set(col('itemVersions').doc(`${targetId}__v${old.version || 1}`), { id: targetId, version: old.version || 1, json: JSON.stringify(old), savedAt: now(), by: m.email, note: 'replaced by version ' + q.version });
        tx.set(col('items').doc(targetId), itemDoc(q));
        liveId = targetId;
      } else {
        const ref = col('lessons').doc(lessonDocId(d.section, d.targetId));
        const live = (await tx.get(ref)).data();
        if (!live) throw new AppError('not-found', 'The live lesson is missing.');
        if ((live.version || 1) !== (d.baseVersion || 1)) throw new AppError('aborted', 'The lesson has changed since this draft was written. Open it again and redo the change.');
        tx.set(col('lessonVersions').doc(`${d.section}__${d.targetId}__v${live.version || 1}`), { section: d.section, lessonId: d.targetId, version: live.version || 1, json: live.json, savedAt: now(), by: m.email });
        tx.set(ref, lessonDoc(d.section, live.order, data, (live.version || 1) + 1));
        liveId = d.targetId;
      }
      tx.update(dref, { status: 'approved', decidedBy: m.email, decidedAt: now(), comment: str(comment, 1000), liveId });
    });
    if (decision === 'approve') await content.bump();
    return { ok: true, liveId };
  }
  /* Retire or bring back a question: recorded as a new version, like any approved change. */
  async function adminItemRetire(auth, { id, retire }) {
    const m = await need(auth, ADMIN);
    await needSeeded();
    const ref = col('items').doc(String(id || 'x'));
    await db.runTransaction(async tx => {
      const d = (await tx.get(ref)).data();
      if (!d) throw new AppError('not-found', 'Question not found.');
      const old = JSON.parse(d.json);
      const q = { ...old, status: retire ? 'retired' : 'approved', version: (old.version || 1) + 1 };
      Object.assign(q, (({ exam_eligible, exclusions }) => ({ exam_eligible, exclusions }))(evaluate(q)));
      tx.set(col('itemVersions').doc(`${old.id}__v${old.version || 1}`), { id: old.id, version: old.version || 1, json: d.json, savedAt: now(), by: m.email, note: retire ? 'retired' : 'brought back' });
      tx.set(ref, itemDoc(q));
    });
    await content.bump();
    return { ok: true };
  }
  async function adminVersionGet(auth, { kind, id, section, version }) {
    await need(auth, STAFF);
    const v = Number(version);
    const ref = kind === 'lesson' ? col('lessonVersions').doc(`${Number(section)}__${id}__v${v}`) : col('itemVersions').doc(`${id}__v${v}`);
    const d = (await ref.get()).data();
    if (!d) throw new AppError('not-found', 'Version not found.');
    return { version: v, savedAt: d.savedAt, by: d.by, data: JSON.parse(d.json) };
  }

  /* ---------- lessons ---------- */
  async function adminLessons(auth) {
    await need(auth, STAFF);
    const c = await content.get();
    return { seeded: c.seeded, sections: c.sections.map(s => ({ section: s.section, title: s.title, lessons: s.lessons.map(l => ({ id: l.id, title: l.title, screens: (l.screens || []).length || (l.info || []).length })) })) };
  }
  async function adminLessonGet(auth, { section, lessonId }) {
    await need(auth, STAFF);
    const c = await content.get();
    const e = c.lessonIndex[Number(section) + ':' + lessonId];
    if (!e) throw new AppError('not-found', 'Lesson not found.');
    const [vs, ds] = await Promise.all([col('lessonVersions').where('lessonId', '==', String(lessonId)).get(), col('drafts').where('targetId', '==', String(lessonId)).get()]);
    return { section: Number(section), lesson: e.lesson, screenTypes: SCREEN_TYPES, blockKinds: BLOCK_KINDS,
      versions: vs.docs.map(d => d.data()).filter(v => v.section === Number(section)).map(v => ({ version: v.version, savedAt: v.savedAt, by: v.by })).sort((a, b) => b.version - a.version),
      drafts: ds.docs.map(d => d.data()).filter(d => d.kind === 'lesson' && d.section === Number(section)).map(d => ({ id: d.id, status: d.status, by: d.by, at: d.at, note: d.note })).sort((a, b) => b.at - a.at) };
  }

  const _checkLesson = checkLesson;
  return { _checkLesson, api: { adminItems, adminItemGet, adminItemCheck, draftSave, adminDrafts, adminDraftGet, adminDraftDecide, adminItemRetire, adminVersionGet,
    adminLessons, adminLessonGet } };
}

module.exports = { makeEditor, SCREEN_TYPES, BLOCK_KINDS };
