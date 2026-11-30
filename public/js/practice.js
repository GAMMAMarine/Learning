'use strict';
/* Practice: filtered or weak-area questions, one at a time, marked on the server. */
const TYPE_LABELS = { mc: 'Multiple choice', mr: 'Multiple response', tf_set: 'True/False set', dd: 'Drag and drop', ggm: 'Graphic gap match',
  mp: 'Matching', igm: 'Inline gap match', hs: 'Hotspot', ic: 'Inline choice' };
let practiceSession = null;

ROUTES.practice = async function practicePage(mode) {
  if (!state.me.access.full) {
    $('#main').innerHTML = `<h1>Practice</h1>${card('<p>Practice needs full access. Redeem an access code on Home. Meanwhile, try the taster questions.</p><a class="btn" href="#/taster">Taster questions</a>')}`;
    return;
  }
  const o = await api('practiceOptions');
  const outcomes = Object.keys(o.byOutcome).sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));
  $('#main').innerHTML = `<h1>Practice</h1>
    <div class="grid">
    ${card(`<h2>Choose your questions</h2>
      <div class="row">
        <label class="f">Section<select id="ps"><option value="">All sections</option>${o.sections.map(s => `<option value="${s.section}">${s.section}. ${esc(s.title)} (${o.bySection[s.section] || 0})</option>`).join('')}</select></label>
        <label class="f">Outcome<select id="po"><option value="">All outcomes</option>${outcomes.map(x => `<option>${esc(x)}</option>`).join('')}</select></label>
        <label class="f">Type<select id="pt"><option value="">All types</option>${Object.keys(o.byType).map(t => `<option value="${t}">${esc(TYPE_LABELS[t] || t)} (${o.byType[t]})</option>`).join('')}</select></label>
        <label class="f">Level<select id="pl"><option value="">All levels</option><option value="1">1 Foundation</option><option value="2">2 Exam standard</option><option value="3">3 Advanced</option></select></label>
      </div><div class="row" style="margin-top:12px"><button class="btn" id="pgo">Start practice</button></div>
      <p class="small muted">${o.total} questions available. Questions you have not tried yet come first.</p>`)}
    ${card(`<h2>Your weak areas</h2>${o.weak.length ? `<p>Outcomes where you are below 70% or that you got wrong in your last mock exam: <b>${o.weak.map(esc).join(', ')}</b>.</p><button class="btn sec" id="pweak">Practise weak areas</button>`
      : '<p>No weak areas yet. They appear after you answer practice questions or sit a mock exam.</p>'}`)}
    </div><div id="pq"></div>`;
  const start = filters => { practiceSession = { filters, done: [], right: 0, n: 0, hist: [], pos: -1 }; $('#pq').innerHTML = card('<p>Loading…</p>'); nextQ().then(() => { const h = $('#pq'); if (h) h.scrollIntoView({ block: 'start' }); }).catch(err); };
  $('#pgo').onclick = () => start({ section: $('#ps').value || undefined, outcome: $('#po').value || undefined, type: $('#pt').value || undefined, level: $('#pl').value || undefined });
  const w = $('#pweak'); if (w) w.onclick = () => start({ mode: 'weak' });
  if (mode === 'weak' && o.weak.length) start({ mode: 'weak' });
};

/* A practice session keeps every question shown in it, checked or skipped, in order (hist); pos is the one on screen.
   Previous goes back through them: a checked question is shown read only with its feedback, a skipped one can still be
   answered and checked. Next moves forward, and past the last one fetches a new question (skipping the current one if it
   has not been checked). */
async function nextQ() {
  const s = practiceSession, host = $('#pq');
  const r = await api('practiceNext', { ...s.filters, exclude: s.done });
  if (r.done) {
    if (!s.hist.length) { host.innerHTML = card(`<p>${esc(r.message)}</p>`); return; }
    finishPractice(r.message); return;
  }
  s.hist.push({ q: r.item, resp: null, f: null }); s.pos = s.hist.length - 1;
  drawPractice();
}

function drawPractice() {
  const s = practiceSession, host = $('#pq');
  const e = s.hist[s.pos]; if (!e) return;
  const q = e.q, checked = !!e.f, last = s.pos === s.hist.length - 1;
  const status = !last ? (checked ? ' · already checked' : ' · skipped earlier') : '';
  // same layout as the mock exam: title bar, figure pane on the left, question pane on the right, question strip below
  host.innerHTML = `<div class="exam-bar"><div class="ebt"><span class="etitle">Practice</span><span class="small muted"><b>Question ${s.pos + 1} of this session</b>${status} · Section ${q.section} · outcome ${esc(q.outcome)} · level ${q.level || '—'}</span></div>
      <div class="row"><span class="timer">${s.n ? `${s.right} of ${s.n} right` : 'No answers checked yet'}</span></div></div>
    <div class="examq" id="pqcard"></div>
    <div class="card navcard"><div class="navgrid strip" role="navigation" aria-label="Questions in this session">${s.hist.map((x, k) =>
      `<button data-k="${k}" class="${x.f ? (x.f.correct ? 'okq' : 'noq') : ''} ${k === s.pos ? 'cur' : ''}" aria-label="Question ${k + 1}${x.f ? (x.f.correct ? ', right' : ', wrong') : ', not checked'}">${k + 1}</button>`).join('')}</div>
      <p class="small muted">The questions of this session · green: right · red: wrong · white: not checked</p></div>`;
  const iv = itemView(q, e.resp, v => { e.resp = v; }, { readOnly: checked, split: true, title: `Question ${s.pos + 1}` });
  $('#pqcard').appendChild(iv);
  iv.querySelector('.qtools').innerHTML = `<span class="pill">${esc(q.type_name)}</span>`;
  const res = document.createElement('div'); iv.querySelector('.qpane').appendChild(res);
  if (checked) {
    res.appendChild(feedbackEl(e.f, { kind: 'item', itemId: q.id, ctx: 'practice' }));
    const cp = coachPanel({ kind: 'item', itemId: q.id }); if (cp) res.appendChild(cp);
  }
  host.querySelectorAll('.navgrid button').forEach(b => b.onclick = () => { s.pos = +b.dataset.k; drawPractice(); });
  const strip = host.querySelector('.navgrid.strip'), curB = strip.querySelector('.cur');
  if (curB && strip.scrollWidth > strip.clientWidth) strip.scrollLeft = curB.offsetLeft - strip.clientWidth / 2;
  const hasPrev = s.pos > 0;
  const nextTip = !last ? `Question ${s.pos + 2} of this session` : checked ? 'A new question' : 'Skip this question and go to a new one';
  const nav = document.createElement('nav'); nav.className = 'lnav'; nav.setAttribute('aria-label', 'Practice navigation');
  nav.innerHTML = `${navBtn('pchk', 'check', 'Check answer', checked, checked ? 'This question has been checked' : 'Mark your answer', checked ? '' : 'pri', 2)}
    ${navBtn('pnext', 'next', 'Next', false, nextTip, checked ? 'pri' : '', 3)}
    ${navBtn('pprev', 'prev', 'Previous', !hasPrev, hasPrev ? `Question ${s.pos} of this session` : 'This is the first question of the session', '', 1)}
    <hr>
    ${navBtn('pfin', 'finish', 'Finish', false, 'End this practice session and see your score', 'fin', 4)}`;
  host.appendChild(nav);
  const top = () => { const h = $('#pq'); if (h && h.getBoundingClientRect().top < 0) h.scrollIntoView({ block: 'start' }); };
  nav.querySelector('#pchk').onclick = async () => {
    try {
      const f = await api('practiceCheck', { id: q.id, response: e.resp });
      s.n++; if (f.correct) s.right++; if (!s.done.includes(q.id)) s.done.push(q.id);
      e.f = f; drawPractice();
      const b = $('#pnext'); if (b) b.focus();
    } catch (er) { toast(er.message); }
  };
  nav.querySelector('#pnext').onclick = () => {
    if (!last) { s.pos++; drawPractice(); top(); return; }
    if (!s.done.includes(q.id)) s.done.push(q.id);          // skipped: not served again in this session
    nextQ().then(top).catch(err);
  };
  nav.querySelector('#pprev').onclick = () => { if (s.pos > 0) { s.pos--; drawPractice(); top(); } };
  nav.querySelector('#pfin').onclick = () => finishPractice();
}

function finishPractice(message) {
  const s = practiceSession, host = $('#pq');
  const pct = s.n ? Math.round(100 * s.right / s.n) : 0;
  host.innerHTML = card(`<h2>Practice finished</h2>${message ? `<p>${esc(message)}</p>` : ''}
    <p>${s.n ? `You checked <b>${s.n}</b> question${s.n === 1 ? '' : 's'} and got <b>${s.right}</b> right (${pct}%).` : 'You did not check any questions in this session.'}</p>
    <div class="row"><button class="btn" id="pagain">Start a new practice</button><a class="btn sec" href="#/progress">See your progress</a></div>`);
  $('#pagain').onclick = () => { practiceSession = null; ROUTES.practice().catch(err); window.scrollTo(0, 0); };
}
