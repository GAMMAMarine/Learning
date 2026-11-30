'use strict';
/* The course content held on the server: questions (with keys) and lessons.
   Before an admin loads the content into the database it is read from the files bundled with the
   functions (read-only). After loading, the database is the source and edits approved in the
   bank and lesson editors go live for every server within about 30 seconds. */
const fs = require('fs'), path = require('path');
const { servable } = require('./eligibility');

const TTL_MS = 30 * 1000;
/* Stored as JSON text: Firestore cannot hold arrays inside arrays (table rows, answer groups). */
const itemDoc = q => ({ id: q.id, section: q.syllabus_section, status: q.status, version: q.version || 1, json: JSON.stringify(q) });
const lessonDocId = (section, lessonId) => `${section}__${lessonId}`;
const lessonDoc = (section, order, l, version) => ({ section, order, lessonId: l.id, version, json: JSON.stringify(l) });

function makeContent({ db, dataDir, now = () => Date.now() }) {
  let cache = null, checkedAt = 0;

  function build(items, sections, version, seeded) {
    // lookups without a prototype, so ids such as "constructor" find nothing
    const byId = Object.assign(Object.create(null), Object.fromEntries(items.map(q => [q.id, q])));
    const bySection = Object.create(null); sections.forEach(s => { bySection[s.section] = s; });
    const lessonIndex = Object.create(null);      // "s:lessonId" -> { section, lesson, itemIds:Set, endcheck:[ids] }
    sections.forEach(s => s.lessons.forEach((l, li) => {
      const ids = new Set(), endcheck = [];
      (l.screens || []).forEach(sc => {
        const list = [sc.item, ...((Array.isArray(sc.items) && typeof sc.items[0] === 'string') ? sc.items : [])].filter(Boolean);
        list.forEach(i => ids.add(i));
        if (sc.type === 'endcheck') endcheck.push(...list);
      });
      lessonIndex[s.section + ':' + l.id] = { section: s.section, order: li, lesson: l, itemIds: ids, endcheck };
    }));
    // computed once per load: questions that can be answered and marked, and the practice pools
    const servableIds = new Set(items.filter(servable).map(q => q.id));
    const practiceAll = items.filter(q => q.kind === 'bank' && servableIds.has(q.id));
    const practiceNonExam = practiceAll.filter(q => !q.exam_eligible);
    return { items, byId, sections: sections.slice().sort((a, b) => a.section - b.section), bySection, lessonIndex, version, seeded,
      servableIds, practiceAll, practiceNonExam };
  }

  function fromBundle() {
    const items = JSON.parse(fs.readFileSync(path.join(dataDir, 'items.json'), 'utf8'));
    const sections = JSON.parse(fs.readFileSync(path.join(dataDir, 'lessons.json'), 'utf8'));
    return build(items, sections, 0, false);
  }

  async function fromDb(version) {
    const [it, se, le] = await Promise.all([db.collection('items').get(), db.collection('sections').get(), db.collection('lessons').get()]);
    const items = it.docs.map(d => JSON.parse(d.data().json));
    const lessonsBySec = {};
    le.docs.map(d => d.data()).sort((a, b) => a.order - b.order).forEach(x => { (lessonsBySec[x.section] = lessonsBySec[x.section] || []).push(JSON.parse(x.json)); });
    const sections = se.docs.map(d => ({ ...d.data(), lessons: lessonsBySec[d.data().section] || [] }));
    return build(items, sections, version, true);
  }

  async function get(force = false) {
    if (cache && !force && now() - checkedAt < TTL_MS) return cache;
    const meta = (await db.collection('settings').doc('content').get()).data() || {};
    checkedAt = now();
    if (!meta.seeded) { if (!cache || cache.seeded) cache = fromBundle(); return cache; }
    if (!cache || !cache.seeded || cache.version !== meta.version || force) cache = await fromDb(meta.version);
    return cache;
  }

  /* Copies the bundled content into the database once. Batches of up to 400 writes. */
  async function seed(by) {
    const meta = (await db.collection('settings').doc('content').get()).data() || {};
    if (meta.seeded) return { already: true };
    const b = fromBundle();
    const writes = [];
    b.items.forEach(q => writes.push([db.collection('items').doc(q.id), itemDoc(q)]));
    b.sections.forEach(s => {
      const { lessons, ...rest } = s;
      writes.push([db.collection('sections').doc(String(s.section)), rest]);
      lessons.forEach((l, i) => writes.push([db.collection('lessons').doc(lessonDocId(s.section, l.id)), lessonDoc(s.section, i, l, 1)]));
    });
    for (let i = 0; i < writes.length; i += 400) {
      const batch = db.batch();
      writes.slice(i, i + 400).forEach(([ref, data]) => batch.set(ref, data));
      await batch.commit();
    }
    await db.collection('settings').doc('content').set({ seeded: true, version: 1, seededAt: now(), seededBy: by });
    cache = null;
    return { items: b.items.length, lessons: b.sections.reduce((n, s) => n + s.lessons.length, 0) };
  }

  async function bump() {
    await db.runTransaction(async tx => {
      const ref = db.collection('settings').doc('content');
      const m = (await tx.get(ref)).data() || {};
      tx.set(ref, { version: (m.version || 0) + 1, updatedAt: now() }, { merge: true });
    });
    cache = null;
  }

  const reset = () => { cache = null; checkedAt = 0; };
  return { get, seed, bump, reset };
}

module.exports = { makeContent, itemDoc, lessonDoc, lessonDocId };
