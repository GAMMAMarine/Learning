'use strict';
/* ---------- taster ---------- */
ROUTES.taster = taster;
async function taster() {
  $('#main').innerHTML = card('<p>Loading…</p>');
  const { sections } = await api('tasterList');
  $('#main').innerHTML = `<h1>Taster questions</h1><p class="muted">Three questions from each syllabus section, marked straight away with the reasoning. These questions are not used in the mock exams.</p><div id="tl"></div>`;
  const host = $('#tl');
  sections.forEach(s => {
    const c = document.createElement('div'); c.className = 'card';
    c.innerHTML = `<h2>Section ${s.section}: ${esc(s.title)}</h2>`;
    s.items.forEach((q, i) => {
      const box = document.createElement('div'); box.style.marginTop = '18px';
      box.innerHTML = `<p class="small muted">Question ${i + 1} of ${s.items.length} · ${esc(q.type_name)} · outcome ${esc(q.outcome)}</p>`;
      let resp = null;
      box.appendChild(itemView(q, null, v => { resp = v; }));
      const b = document.createElement('div'); b.className = 'row'; b.innerHTML = `<button class="btn sec">Check answer</button>`; box.appendChild(b);
      const res = document.createElement('div'); box.appendChild(res);
      b.querySelector('button').onclick = async () => { try { res.innerHTML = ''; res.appendChild(feedbackEl(await api('tasterCheck', { id: q.id, response: resp }), { kind: 'item', itemId: q.id, ctx: 'taster' })); } catch (e) { toast(e.message); } };
      c.appendChild(box);
    });
    host.appendChild(c);
  });
}

/* ---------- mock exam ---------- */
let exam = null, timerId = null;
function stopExamTimer() { clearInterval(timerId); timerId = null; document.body.classList.remove('exam-mode'); }
ROUTES.exam = examEntry;
async function examEntry() {
  const m = state.me;
  if (m.inProgress) { exam = await api('examGet', { attemptId: m.inProgress }); if (exam.status === 'submitted') { m.inProgress = null; location.hash = '#/result/' + exam.attemptId; return; } return runExam(); }
  if (!m.access.full) { location.hash = '#/home'; return; }
  $('#main').innerHTML = card(`<h1>Candidate declaration</h1>
    <p>Before you start, confirm the following.</p>
    <ul><li>I will work alone, without help from any other person.</li>
    <li>I will not use notes, books, other programs, websites or devices during the exam.</li>
    <li>I will use only a non-programmable calculator, a ruler and scrap paper.</li>
    <li>I will not copy, photograph or share any question.</li></ul>
    <h3>How the exam works</h3>
    <ul><li>36 questions in three sections of 12. Every question is worth 1 mark; multi-part questions need every part right.</li>
    <li>90 minutes. The timer starts when you select Start and keeps running if you close the page. Your answers are saved as you go.</li>
    <li>Use the navigator to move between questions and flag any you want to come back to.</li>
    <li>At 0:00 your answers are submitted automatically. Feedback is shown after the exam, not during it.</li></ul>
    <label class="row" style="margin:14px 0"><input type="checkbox" id="decl"> <b>I confirm the declaration above.</b></label>
    <button class="btn" id="go" disabled>Start the exam</button>`);
  $('#decl').onchange = e => { $('#go').disabled = !e.target.checked; };
  $('#go').onclick = async () => {
    $('#go').disabled = true;
    try { exam = await api('examStart', { declaration: true }); state.me.inProgress = exam.attemptId; runExam(); }
    catch (e) { toast(e.message); $('#go').disabled = false; }
  };
}
function runExam() {
  exam.offset = exam.serverNow - Date.now();
  exam.cur = exam.cur || 1; exam.pending = {}; exam.saving = 0; exam.failed = false; exam.flushing = false;
  exam.seqs = { ...(exam.seq || {}) };
  window.onbeforeunload = () => (exam && exam.status === 'in_progress' && Object.keys(exam.pending).length ? 'Answers still saving' : undefined);
  stopExamTimer(); document.body.classList.add('exam-mode');
  drawExam();
  timerId = setInterval(tick, 1000); tick();
}
const answered = r => r !== undefined && r !== null && !(Array.isArray(r) && !r.filter(x => x !== null).length) && !(typeof r === 'object' && !Array.isArray(r) && !Object.keys(r).length);
/* The exam screen follows the assessment platform's layout: a title bar with the time remaining, the figure in a pane on
   the left (zoom + and −) and the question on the right, and a strip along the bottom with D (the declaration) and
   questions 1 to 36. Next, Previous and Finish exam float on the right. */
const DECL_TEXT = ['I will work alone, without help from any other person.', 'I will not use notes, books, other programs, websites or devices during the exam.',
  'I will use only a non-programmable calculator, a ruler and scrap paper.', 'I will not copy, photograph or share any question.'];
function drawExam() {
  const n = exam.cur, decl = n === 0;
  const q = decl ? null : exam.questions[n - 1];
  const sub = decl ? 'Candidate declaration' : `<b>Question ${q.n} of 36</b> · Section ${q.section}: ${esc(exam.sectionTitles[q.section])}`;
  $('#main').innerHTML = `
    <div class="exam-bar"><div class="ebt"><span class="etitle">OOW (Unlimited) digital assessment</span><span class="small muted">${sub}</span></div>
      <div class="row"><span class="save" id="save" aria-live="polite"></span><span class="timer">Time remaining <span id="timer" aria-label="Time remaining">--:--</span></span></div></div>
    <div id="qcard" class="examq"><div id="qhost"></div></div>
    <div class="card navcard"><div class="navgrid strip" role="navigation" aria-label="Questions">
      <button data-n="0" class="decl${decl ? ' cur' : ''}" aria-label="Declaration">D</button>${exam.questions.map(x =>
      `<button data-n="${x.n}" class="${answered(exam.responses[x.n]) ? 'ans' : ''} ${exam.flags[x.n] ? 'flg' : ''} ${x.n === n ? 'cur' : ''}" aria-label="Question ${x.n}${answered(exam.responses[x.n]) ? ', answered' : ''}${exam.flags[x.n] ? ', flagged' : ''}">${x.n}</button>`).join('')}</div>
      <p class="small muted">D = declaration, then questions 1 to 36 · shaded: answered · dot: flagged</p></div>
    <nav class="lnav" aria-label="Exam navigation">
      ${navBtn('next', 'next', 'Next', n === 36, n === 36 ? 'This is the last question' : `Question ${n + 1} of 36`, 'pri', 3)}
      ${navBtn('prev', 'prev', 'Previous', n === 0, n === 0 ? 'This is the declaration' : n === 1 ? 'The declaration' : `Question ${n - 1} of 36`, '', 1)}
      <hr>
      ${navBtn('finish', 'finish', 'Finish exam', false, 'Review what is unanswered or flagged, then submit', 'fin', 2)}
    </nav>`;
  if (decl) {
    $('#qhost').innerHTML = `<div class="q split"><div class="qpane"><div class="qhead"><h2>Candidate declaration</h2></div>
      <p>You confirmed this declaration when you started the exam.</p><ul>${DECL_TEXT.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
      <p class="small muted">Select 1 in the strip below, or Next, to go to the questions.</p></div></div>`;
  } else {
    const iv = itemView(q, exam.responses[q.n], v => { exam.responses[q.n] = v; queueSave(q.n, { response: v }); markNav(q.n); }, { split: true, title: `Question ${q.n}` });
    $('#qhost').appendChild(iv);
    const tools = iv.querySelector('.qtools');
    tools.innerHTML = `<span class="pill">${esc(q.type_name)}</span><button class="btn sec flagbtn" id="flag" aria-pressed="${!!exam.flags[q.n]}">${exam.flags[q.n] ? 'Flagged' : 'Flag for review'}</button>`;
    $('#flag').onclick = () => { exam.flags[q.n] = !exam.flags[q.n]; queueSave(q.n, { flagged: exam.flags[q.n] }); drawExam(); };
  }
  $('#prev').onclick = () => go(n - 1); $('#next').onclick = () => go(n + 1);
  $('#finish').onclick = submitPage;
  document.querySelectorAll('.navgrid button').forEach(b => b.onclick = () => go(+b.dataset.n));
  const strip = document.querySelector('.navgrid.strip'), cur = strip && strip.querySelector('.cur');
  if (cur && strip.scrollWidth > strip.clientWidth) strip.scrollLeft = cur.offsetLeft - strip.clientWidth / 2;
  saveLabel(); tick();
}
function markNav(n) { const b = document.querySelector(`.navgrid button[data-n="${n}"]`); if (b) b.classList.toggle('ans', answered(exam.responses[n])); }
function go(n) { if (n >= 0 && n <= 36) { exam.cur = n; drawExam(); window.scrollTo(0, 0); } }
/* Saves go one at a time, in order. Each answer carries its time (server clock, in ms) per question, so the server keeps the
   latest answer even after a retry or when the exam is open in two windows. */
function queueSave(n, part) {
  if (part.response !== undefined) { exam.seqs[n] = Math.max(Date.now() + exam.offset, (exam.seqs[n] || 0) + 1); part = { ...part, seq: exam.seqs[n] }; }
  exam.pending[n] = { ...(exam.pending[n] || {}), ...part };
  clearTimeout(exam.saveTimer); exam.saveTimer = setTimeout(flush, 500); saveLabel();
}
async function flush() {
  if (!exam || exam.flushing) return;
  exam.flushing = true;
  const ex = exam;
  try {
    while (Object.keys(ex.pending).length) {
      const [n, p] = Object.entries(ex.pending)[0];
      delete ex.pending[n];
      ex.saving++; saveLabel();
      try { const r = await api('examSave', { attemptId: ex.attemptId, n: +n, ...p }); ex.failed = false; if (r && r.stale) toast(`Question ${n} was answered more recently in another window. That answer is kept.`); }
      catch (e) {
        ex.saving--;
        if (e.code === 'deadline-exceeded' || e.code === 'failed-precondition') { if (exam === ex) finishTo(); return; }
        ex.failed = true; ex.pending[n] = { ...p, ...(ex.pending[n] || {}) }; saveLabel();
        clearTimeout(ex.saveTimer); ex.saveTimer = setTimeout(flush, 3000);
        return;
      }
      ex.saving--; saveLabel();
    }
  } finally { ex.flushing = false; }
}
function saveLabel() {
  const s = $('#save'); if (!s || !exam) return;
  s.textContent = exam.failed ? 'Not saved: reconnecting…' : (exam.saving || Object.keys(exam.pending).length) ? 'Saving…' : 'All answers saved';
  s.style.color = exam.failed ? 'var(--no)' : '';
}
function tick() {
  if (!exam || exam.submitting) return;
  const left = exam.deadline - (Date.now() + exam.offset);
  const t = $('#timer');
  if (t) { const s = Math.max(0, Math.ceil(left / 1000)); t.textContent = `${Math.floor(s / 60)}:${pad(s % 60)}`; t.classList.toggle('low', s <= 300); }
  if (left <= 0 && !exam.ending) { exam.ending = true; toast('Time is up. Submitting your answers.'); submitNow(); }
}
function submitPage() {
  const nav = document.querySelector('.lnav'); if (nav) nav.remove();
  $('#qcard').classList.add('card');
  const un = exam.questions.filter(x => !answered(exam.responses[x.n])).map(x => x.n);
  const fl = exam.questions.filter(x => exam.flags[x.n]).map(x => x.n);
  $('#qcard').innerHTML = `<h2>Finish the exam?</h2>
    <p>${un.length ? `<b>Not answered (${un.length}):</b> ${un.map(n => `<a href="#" data-n="${n}">${n}</a>`).join(', ')}` : 'You have answered every question.'}</p>
    <p>${fl.length ? `<b>Flagged (${fl.length}):</b> ${fl.map(n => `<a href="#" data-n="${n}">${n}</a>`).join(', ')}` : 'No questions are flagged.'}</p>
    <p class="muted small">After you submit you cannot change any answer.</p>
    <div class="row"><button class="btn sec" id="back">Back to the questions</button><button class="btn warn" id="sub">Submit my answers</button></div>`;
  $('#qcard').querySelectorAll('a[data-n]').forEach(a => a.onclick = e => { e.preventDefault(); go(+a.dataset.n); });
  $('#back').onclick = drawExam; $('#sub').onclick = () => { $('#sub').disabled = true; submitNow(); };
}
async function submitNow() {
  const ex = exam; if (!ex || ex.submitting) return;
  ex.submitting = true; clearTimeout(ex.saveTimer);
  for (let i = 0; i < 20 && (Object.keys(ex.pending).length || ex.flushing); i++) {
    if (!ex.flushing) await flush();
    if (exam !== ex) return;                       // the server already closed the attempt
    if (Object.keys(ex.pending).length || ex.flushing) await new Promise(r => setTimeout(r, 1000));
  }
  try { await api('examSubmit', { attemptId: ex.attemptId }); }
  catch (e) { if (e.code !== 'failed-precondition') { ex.submitting = false; toast('Could not reach the server. Retrying…'); setTimeout(submitNow, 3000); return; } }
  if (exam === ex) finishTo();
}
function finishTo() {
  const id = exam.attemptId; stopExamTimer(); window.onbeforeunload = null; exam = null; state.me.inProgress = null;
  location.hash = '#/result/' + id;
}

/* ---------- results and review ---------- */
ROUTES.result = resultPage;
async function resultPage(id) {
  $('#main').innerHTML = card('<p>Marking…</p>');
  const r = await api('examResult', { attemptId: id });
  renderResult(r, false);
}
function renderResult(r, staffView) {
  const tbl = (rows, head) => `<div class="tbl"><table><thead><tr><th>${head}</th><th>Correct</th><th style="width:40%"></th></tr></thead><tbody>${rows.map(x =>
    `<tr><td>${esc(x.label)}</td><td>${x.correct} / ${x.of}</td><td><div class="bar" aria-hidden="true"><i style="width:${Math.round(100 * x.correct / x.of)}%"></i></div></td></tr>`).join('')}</tbody></table></div>`;
  const wrong = r.review.filter(x => !x.correct);
  $('#main').innerHTML = `
    <h1>${staffView ? 'Attempt review: ' + esc(r.email) : 'Your result'}</h1>
    <div class="grid">
      ${card(`<div class="stat">${r.score} / ${r.of}</div><p><span class="pill ${r.passed ? 'ok' : 'no'}">${r.passed ? 'Pass' : 'Not yet a pass'}</span> Pass mark ${r.passMark}.</p>
        <p class="small muted">Sat ${dmyhm(r.startedAt)} · time used ${mins(r.timeUsedMs)}${r.autoSubmitted ? ' · submitted automatically at time-out' : ''}</p>`)}
      ${card(`<h2>By section</h2>${tbl(r.bySection, 'Section')}`)}
    </div>
    ${card(`<h2>By outcome</h2>${tbl(r.byOutcome, 'Syllabus outcome')}${r.weakOutcomes.length ? `<p><b>Work on:</b> ${r.weakOutcomes.map(esc).join(', ')}</p>${staffView ? '' : '<button class="btn" id="weakgo">Practise your weak areas</button>'}` : ''}`)}
    ${card(`<h2>By question type</h2>${tbl(r.byType, 'Type')}`)}
    ${card(`<h2>Question review</h2><p class="muted small">${wrong.length ? `Reasoning is shown for the ${wrong.length} question${wrong.length > 1 ? 's' : ''} you got wrong.` : 'You answered every question correctly.'}</p>
      <div class="row" style="margin-bottom:8px"><label><input type="checkbox" id="onlyWrong" checked> Show only wrong answers</label></div><div id="rvl"></div>`)}`;
  const draw = () => {
    const only = $('#onlyWrong').checked; const host = $('#rvl'); host.innerHTML = '';
    r.review.filter(x => !only || !x.correct).forEach(x => {
      const d = document.createElement('div'); d.className = 'rv ' + (x.correct ? 'ok' : 'no');
      d.innerHTML = `<p><b>Question ${x.n}</b> <span class="muted small">· Section ${x.section} · ${esc(x.typeName)} · outcome ${esc(x.outcome)}${x.flagged ? ' · you flagged this' : ''}</span>
        <span class="pill ${x.correct ? 'ok' : 'no'}">${x.correct ? 'Correct' : 'Wrong'}</span></p>`;
      const iv = itemView(x.question, null, null, { readOnly: true }); d.appendChild(iv);
      const a = document.createElement('div');
      a.innerHTML = `<p><b>Your answer:</b> ${esc(x.yourAnswer)}</p>` + (x.correct ? '' : `<div class="callout no"><p><b>Correct answer:</b> ${esc(x.key)}</p>
        <p class="why">${esc(x.reasoning)}</p>
        ${(x.whyWrong || []).length ? `<p><b>Why the other answers are wrong</b></p><ul>${x.whyWrong.map(w => `<li>${esc(w)}</li>`).join('')}</ul>` : ''}
        ${(x.reasoningImages || []).map(s => `<figure><img src="${esc(s)}" alt="Answer figure"></figure>`).join('')}
        <p class="small"><b>Study:</b> <a href="#/learn/${x.lesson.syllabusSection}">Section ${x.lesson.syllabusSection}, ${esc(x.lesson.title)}</a>${x.lesson.subsection ? ', ' + esc(x.lesson.subsection) : ''}</p></div>`);
      d.appendChild(a);
      if (!staffView) { const fr = document.createElement('div'); fr.className = 'row'; fr.appendChild(flagBtn({ kind: 'review', attemptId: r.attemptId, n: x.n })); d.appendChild(fr); }
      else if (r.itemIds) { const p = document.createElement('p'); p.className = 'small muted'; p.textContent = 'Question id: ' + r.itemIds[x.n - 1]; d.appendChild(p); }
      host.appendChild(d);
    });
  };
  $('#onlyWrong').onchange = draw; draw();
  const wg = $('#weakgo'); if (wg) wg.onclick = () => { location.hash = '#/practice/weak'; };
}
ROUTES.attempts = attempts;
async function attempts() {
  const { attempts: list } = await api('myAttempts');
  $('#main').innerHTML = `<h1>My mock exams</h1>${card(list.length ? `<div class="tbl"><table><thead><tr><th>Date</th><th>Score</th><th>Result</th><th>Time used</th><th></th></tr></thead><tbody>${list.map(a =>
    `<tr><td>${dmyhm(a.startedAt)}</td><td>${a.status === 'submitted' ? a.score + ' / 36' : 'In progress'}</td><td>${a.status === 'submitted' ? `<span class="pill ${a.passed ? 'ok' : 'no'}">${a.passed ? 'Pass' : 'Not yet'}</span>` : ''}</td><td>${mins(a.timeUsedMs)}</td>
    <td>${a.status === 'submitted' ? `<a href="#/result/${esc(a.attemptId)}">Review</a>` : `<a href="#/exam">Resume</a>`}</td></tr>`).join('')}</tbody></table></div>` : '<p>No mock exams yet.</p>')}`;
}
