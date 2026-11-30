'use strict';
/* AI coaching, built but switched off. It answers only from the course's approved lessons and bank, never
   contradicts an approved key, names the lesson screens it used, says so when the material does not
   cover the question, and is never available during a mock exam. To switch it on later: put an
   Anthropic API key in functions/.env (ANTHROPIC_API_KEY=...), deploy, then tick "AI coaching" in
   Settings. */
const crypto = require('crypto');
const { AppError, str, DAY } = require('./core');

const DAILY_QUESTIONS = 30;
const MODEL = 'claude-sonnet-5-5';

/* Plain text of a lesson screen, for the coach's reference material. */
function screenText(sc) {
  const out = [sc.heading || sc.display_heading || ''];
  const add = v => { if (typeof v === 'string') out.push(v); };
  (sc.blocks || []).forEach(b => {
    add(b.title); add(b.text); add(b.intro); add(b.prompt);
    (b.items || []).forEach(i => add(typeof i === 'string' ? i : (i.text || i.front || i.prompt || '') + ' ' + (i.back || i.answer || '')));
    (b.rows || []).forEach(r => out.push(r.join(' | ')));
    (b.cards || []).forEach(c => add(`${c.front || c.title || ''}: ${c.back || c.text || ''}`));
    (b.steps || []).forEach(s => add(`${s.label || ''} ${s.text || ''}`));
  });
  add(sc.text); add(sc.intro); add(sc.takeaway);
  (sc.points || []).forEach(add);
  (sc.steps || []).forEach(s => add(`${s.label || ''} ${s.text || ''}`));
  (sc.items || []).forEach(m => { if (m && m.mistake) add(`Mistake: ${m.mistake}. Why wrong: ${m.why_wrong}. Instead: ${m.do_instead}`); });
  return out.filter(Boolean).join('\n');
}
function itemText(q) {
  return [`Question ${q.id} (outcome ${q.outcome}): ${q.stem}`,
    q.options ? 'Options: ' + q.options.map((o, i) => `${String.fromCharCode(97 + i)}. ${o}`).join('; ') : '',
    q.statements ? 'Statements: ' + q.statements.join('; ') : '',
    `Approved answer: ${q.answer_text || JSON.stringify(q.key)}`, `Approved reasoning: ${q.reasoning || ''}`,
    q.why_wrong && Object.keys(q.why_wrong).length ? 'Why the other options are wrong: ' + JSON.stringify(q.why_wrong) : ''].filter(Boolean).join('\n');
}

/* Calls the Anthropic Messages API. Used only when coaching is switched on and a key is present. */
function anthropicLLM(apiKey) {
  return async ({ system, user }) => {
    const r = await fetch('https://api.anthropic.com/v1/messages', {
      method: 'POST',
      headers: { 'content-type': 'application/json', 'x-api-key': apiKey, 'anthropic-version': '2023-06-01' },
      body: JSON.stringify({ model: MODEL, max_tokens: 700, system, messages: [{ role: 'user', content: user }] })
    });
    if (!r.ok) throw new Error('coach service ' + r.status);
    const j = await r.json();
    return (j.content || []).filter(p => p.type === 'text').map(p => p.text).join('\n').trim();
  };
}

function makeCoach(x) {
  const { now, core, content, exam, llm } = x;
  const { col, need, fullAccess, settings } = core;

  async function coachAsk(auth, { where, question }) {
    const m = await need(auth);
    const st = await settings();
    const call = llm || (process.env.ANTHROPIC_API_KEY ? anthropicLLM(process.env.ANTHROPIC_API_KEY) : null);
    if (!st.coachEnabled || !call) return { enabled: false, message: 'AI coaching is not switched on yet. The approved reasoning is shown with every answer.' };
    if (!fullAccess(m)) throw new AppError('permission-denied', 'AI coaching needs full access.');
    if (await exam.internal.activeAttempt(m)) throw new AppError('failed-precondition', 'AI coaching is switched off while you have a mock exam in progress.');
    const q = str(question, 1000).trim();
    if (q.length < 3) throw new AppError('invalid-argument', 'Type your question.');
    const recent = await col('coachLog').where('uid', '==', m.uid).get();
    if (recent.docs.filter(d => d.data().at > now() - DAY).length >= DAILY_QUESTIONS) throw new AppError('resource-exhausted', `You can ask ${DAILY_QUESTIONS} questions a day.`);
    const c = await content.get();
    const w = where || {};
    // reference material: the screen or question asked about, plus the lesson around it
    const refs = [];
    let section = null;
    // A question's key and reasoning go to the coach only for questions this student has already
    // answered (and so has already been shown the key). Unanswered questions never do.
    const answered = ((await col('seen').doc(m.uid).get()).data() || {}).practised || {};
    if (w.kind === 'item' && c.byId[w.itemId] && answered[w.itemId]) {
      const it = c.byId[w.itemId]; section = it.syllabus_section;
      refs.push({ id: it.id, text: itemText(it) });
    }
    if (w.section !== undefined && w.lessonId) {
      const e = c.lessonIndex[Number(w.section) + ':' + w.lessonId];
      if (e) {
        section = Number(w.section);
        (e.lesson.screens || []).forEach((sc, i) => refs.push({ id: `${sc.display_id || i + 1}`, text: screenText(sc) }));
        e.itemIds.forEach(id => { const it = c.byId[id]; if (it && answered[id]) refs.push({ id: it.id, text: itemText(it) }); });
      }
    }
    if (!refs.length) throw new AppError('invalid-argument', 'Ask from a lesson screen or after answering a question.');
    const material = refs.map(r => `[${r.id}]\n${r.text}`).join('\n\n').slice(0, 60000);
    const system = 'You are a tutor for an OOW (Unlimited) digital assessment preparation course. Answer ONLY from the reference material provided. ' +
      'Never contradict an approved answer or reasoning in the material. Use simple English. Keep it under 200 words. ' +
      'End with "Sources:" and the bracketed ids of the screens or questions you used. If the material does not answer the question, ' +
      'say "This is not covered in the course material. Please ask your lecturer." and nothing else.';
    const answer = await call({ system, user: `Reference material:\n${material}\n\nStudent question: ${q}` });
    const logId = crypto.randomUUID();
    await col('coachLog').doc(logId).set({ id: logId, uid: m.uid, email: m.email, at: now(), where: str(JSON.stringify(w), 500), section, question: q, answer: str(answer, 4000) });
    return { enabled: true, answer, logId };
  }
  return { api: { coachAsk } };
}

module.exports = { makeCoach, screenText, anthropicLLM };
