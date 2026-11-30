'use strict';
/* Counters for analytics, kept with Firestore increments so they never need a read:
   itemStats/{itemId}   times answered and right, per context, and how often each option was chosen
   progress/{uid}       the student's accuracy per outcome, level and type, and the items practised */
const { fkey } = require('./core');

function makeStats({ db, FieldValue, now }) {
  const inc = n => FieldValue.increment(n);
  /* answers: [{ q, ctx: 'exam'|'practice'|'lesson'|'taster', response, correct }] for one user */
  async function record(uid, answers) {
    if (!answers.length) return;
    const batch = db.batch();
    const prog = { byOutcome: {}, byLevel: {}, byType: {}, bySection: {}, answered: inc(answers.length) };
    const practised = {};
    for (const { q, ctx, response, correct } of answers) {
      if (!q || !q.id) continue;
      const st = { n: inc(1), c: inc(correct ? 1 : 0), ctx: { [ctx]: { n: inc(1), c: inc(correct ? 1 : 0) } }, lastAt: now() };
      if ((q.type === 'mc' || q.type === 'mr') && response !== null && response !== undefined) {
        st.opt = {}; [].concat(response).filter(Number.isInteger).forEach(i => { st.opt[String(i)] = inc(1); });
      }
      if (response === null || response === undefined) st.blank = inc(1);
      batch.set(db.collection('itemStats').doc(q.id), st, { merge: true });
      const add = (map, k) => { if (k === undefined || k === null) return; const m = map[fkey(k)] = map[fkey(k)] || { n: 0, c: 0 }; m.n++; if (correct) m.c++; };
      add(prog.byOutcome, q.outcome); add(prog.byLevel, q.level); add(prog.byType, q.type); add(prog.bySection, q.syllabus_section);
      if (ctx !== 'exam') practised[q.id] = now();
    }
    ['byOutcome', 'byLevel', 'byType', 'bySection'].forEach(k => Object.values(prog[k]).forEach(m => { m.n = inc(m.n); m.c = inc(m.c); }));
    batch.set(db.collection('progress').doc(uid), prog, { merge: true });
    if (Object.keys(practised).length) batch.set(db.collection('seen').doc(uid), { practised }, { merge: true });
    try { await batch.commit(); } catch (e) { console.error('stats not recorded', e.message); }   // counters are best effort; marking never waits on them failing
  }
  return { record };
}

module.exports = { makeStats };
