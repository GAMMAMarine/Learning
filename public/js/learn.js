'use strict';
/* Lessons: the course page and the lesson player. Lesson questions are marked on the server. */
const V2KIND = { objective: 'Lesson objective', teach: 'Learn', example: 'Worked example', quickcheck: 'Quick check', practice: 'Practice',
  practice_set: 'Self-test', mistakes: 'Common mistakes', summary: 'Summary', endcheck: 'End-of-lesson check', errorlog: 'Error log', info: 'Information' };
const CALLOUT = { why: ['why', 'Why this matters'], trick: ['memory', 'Memory aid'], trap: ['warn', 'Watch out'], explain: ['explain', 'In plain words'],
  exam: ['exam', 'In the exam'], memory: ['memory', ''], warning: ['warn', ''], note: ['note', ''] };
const md = s => esc(s).replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
const shuffleA = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

/* ---------- course page ---------- */
ROUTES.learn = async function learnPage(sec) {
  $('#main').innerHTML = card('<p>Loading…</p>');
  const c = await api('course');
  const one = sec !== undefined && sec !== '' ? c.sections.filter(s => String(s.section) === String(sec)) : c.sections;
  $('#main').innerHTML = `<h1>Lessons</h1>${c.full ? '' : '<div class="callout warn"><b>Taster access.</b> Section 0 and the first lesson of each section are open. Redeem an access code on Home for everything.</div>'}
    ${sec ? '<p><a href="#/learn">All sections</a></p>' : ''}
    ${one.map(s => card(`<h2>Section ${s.section}: ${esc(s.title)}</h2>
      <div class="lessonlist">${s.lessons.map(l => `<a class="lrow${l.open ? '' : ' locked'}" ${l.open ? `href="#/lesson/${s.section}/${encodeURIComponent(l.id)}/${Math.max(0, l.maxScreen)}"` : 'aria-disabled="true"'}>
        <span class="lcode">${esc(l.code || '')}</span><span class="ltitle">${esc(l.title)}</span>
        <span class="lmeta">${l.done ? '<span class="pill ok">Complete</span>' : l.maxScreen >= 0 ? `<span class="pill">Screen ${l.maxScreen + 1} of ${l.screens}</span>` : `<span class="small muted">${l.screens} screens${l.minutes ? ' · ' + esc(l.minutes) + ' min' : ''}</span>`}${l.open ? '' : ' <span class="pill warn">Full access</span>'}</span></a>`).join('')}</div>`)).join('')}`;
};

/* ---------- lesson player ---------- */
let lessonState = null;
ROUTES.lesson = async function lessonPage(section, lessonId, screen) {
  const key = section + ':' + lessonId;
  if (!lessonState || lessonState.key !== key) {
    $('#main').innerHTML = card('<p>Loading…</p>');
    const d = await api('lesson', { section: +section, lessonId });
    const scs = d.info ? d.lesson.info.map((x, i) => ({ type: 'info', id: 'p' + (i + 1), heading: x.heading, blocks: x.blocks })) : d.lesson.screens;
    lessonState = { key, d, screens: scs };
  }
  const { d, screens } = lessonState;
  const i = Math.max(0, Math.min(screens.length - 1, +screen || 0));
  const sc = screens[i];
  Object.assign(activity, { module: 's' + d.section, section: d.section, lessonId: d.lesson.id, screen: i });
  notePosition();
  const pct = Math.round(100 * (i + 1) / screens.length);
  $('#main').innerHTML = `
    <p class="small"><a href="#/learn/${d.section}">Section ${d.section}: ${esc(d.sectionTitle)}</a></p>
    <h1>${esc(d.lesson.title)}</h1>
    <div class="lprog"><div class="bar"><i style="width:${pct}%"></i></div><span class="small muted">Screen ${i + 1} of ${screens.length}</span>
      <select id="jump" aria-label="Go to screen">${screens.map((x, j) => `<option value="${j}"${j === i ? ' selected' : ''}>${j + 1}. ${esc(x.heading || x.display_heading || V2KIND[x.type] || '')}</option>`).join('')}</select></div>
    <div class="card lscreen" id="scr"></div>
    <div class="row lfoot"><span id="fbrow" class="row"></span></div>
    <div id="lend"></div>
    ${lessonNav(d, i, screens.length)}`;
  const host = $('#scr');
  host.innerHTML = screenHTML(d, sc, i);
  wireScreen(d, sc, host, i);
  const where = { kind: 'screen', section: d.section, lessonId: d.lesson.id, screen: i };
  $('#fbrow').appendChild(thumbs(where)); $('#fbrow').appendChild(flagBtn(where));
  const cp = coachPanel({ section: d.section, lessonId: d.lesson.id, screen: i }); if (cp) host.appendChild(cp);
  if (i === screens.length - 1) {
    $('#lend').appendChild(ratingBox({ kind: 'lesson', section: d.section, lessonId: d.lesson.id }, 'Rate this lesson'));
    if (!d.next) $('#lend').appendChild(ratingBox({ kind: 'module', section: d.section }, `Rate Section ${d.section} as a whole`));
  }
  const goTo = j => { location.hash = `#/lesson/${d.section}/${encodeURIComponent(d.lesson.id)}/${j}`; };
  const goLesson = x => { lessonState = null; location.hash = `#/lesson/${x.section}/${encodeURIComponent(x.id)}/0`; };
  $('#lprev').onclick = () => { if (i > 0) goTo(i - 1); };
  $('#lnext').onclick = () => { if (i < screens.length - 1) goTo(i + 1); };
  $('#lprevL').onclick = () => { if (d.prevLesson && d.prevLesson.open) goLesson(d.prevLesson); };
  $('#lnextL').onclick = () => { if (d.nextLesson && d.nextLesson.open) goLesson(d.nextLesson); };
  $('#lstart').onclick = () => { if (i > 0) goTo(0); };
  $('#llist').onclick = () => { lessonState = null; location.hash = `#/learn/${d.section}`; };
  $('#jump').onchange = e => goTo(+e.target.value);
  window.scrollTo(0, 0);
};

/* The floating lesson navigation: on the right of the screen, or a bar along the bottom on a phone.
   Previous and Next move one screen; Previous lesson and Next lesson move to the neighbouring lesson,
   across section boundaries. The arrow keys do the same (Shift + arrow for the lessons). */
const NAV_IC = {
  next: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M7 4l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  prev: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M13 4l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  nextL: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 4l6 6-6 6M10 4l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  prevL: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M16 4l-6 6 6 6M10 4l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  check: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  first: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 4v12M15 4l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  list: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M7 5h10M7 10h10M7 15h10M3.5 5h.01M3.5 10h.01M3.5 15h.01" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
  finish: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 17V3m0 1h9l-2 3.5 2 3.5H5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>' };
/* One button of a floating panel (lessons, practice, mock exam). o = order on the phone bar. */
function navBtn(id, ic, label, dis, tip, cls, o) {
  return `<button type="button" class="lnbtn${cls ? ' ' + cls : ''}" id="${id}"${dis ? ' disabled' : ''}${o ? ` data-o="${o}"` : ''} title="${esc(tip)}" aria-label="${esc(label + ': ' + tip)}"><span class="ic">${NAV_IC[ic]}</span><span class="lb">${label}</span></button>`;
}
function lessonNav(d, i, n) {
  const last = i === n - 1, P = d.prevLesson, N = d.nextLesson;
  const where = x => `Section ${x.section}, ${x.title}`;
  const b = (id, ic, label, dis, tip, pri) => `<button type="button" class="lnbtn${pri ? ' pri' : ''}" id="${id}"${dis ? ' disabled' : ''} title="${esc(tip)}" aria-label="${esc(label + ': ' + tip)}"><span class="ic">${NAV_IC[ic]}</span><span class="lb">${label}</span></button>`;
  return `<nav class="lnav" aria-label="Lesson navigation">
    ${b('lnext', 'next', 'Next', last, last ? 'This is the last screen of the lesson' : `Screen ${i + 2} of ${n}`, !last)}
    ${b('lprev', 'prev', 'Previous', i === 0, i === 0 ? 'This is the first screen of the lesson' : `Screen ${i} of ${n}`)}
    <hr>
    ${b('lnextL', 'nextL', 'Next lesson', !N || !N.open, !N ? 'This is the last lesson of the course' : N.open ? where(N) : where(N) + ' (needs full access)', last && N && N.open)}
    ${b('lprevL', 'prevL', 'Previous lesson', !P || !P.open, !P ? 'This is the first lesson of the course' : P.open ? where(P) : where(P) + ' (needs full access)')}
    <hr>
    ${b('lstart', 'first', 'Start of lesson', i === 0, i === 0 ? 'You are on the first screen' : 'Back to screen 1 of this lesson')}
    ${b('llist', 'list', 'Lesson list', false, `All the lessons of Section ${d.section}`)}
  </nav>`;
}
document.addEventListener('keydown', e => {
  if (!document.querySelector('.lnav') || e.altKey || e.ctrlKey || e.metaKey) return;
  if (e.target.closest && e.target.closest('input,select,textarea,[contenteditable]')) return;
  if (document.querySelector('.dlg,.zoom,.zoom2')) return;
  const id = e.key === 'ArrowRight' ? (e.shiftKey ? 'lnextL' : 'lnext') : e.key === 'ArrowLeft' ? (e.shiftKey ? 'lprevL' : 'lprev') : null;
  const btn = id && document.getElementById(id);
  if (btn && !btn.disabled) { e.preventDefault(); btn.click(); }
});

function figHTML(f) {
  if (!f) return '';
  return `<figure class="v2fig"${f.max_width ? ` style="max-width:${+f.max_width}px;margin-left:auto;margin-right:auto"` : ''}><img src="${esc(f.src)}" alt="${esc(f.alt || f.caption || 'Figure')}" loading="lazy"><figcaption>${f.caption ? md(f.caption) + ' · ' : ''}Select the figure to enlarge it</figcaption></figure>`;
}
function blockHTML(b, i) {
  if (!b) return '';
  const wrap = (inner, cls = '') => `<div class="vb ${cls}" data-bi="${i}">${inner}</div>`;
  switch (b.kind) {
    case 'p': return wrap(`<p>${md(b.text)}</p>`);
    case 'list': { const t = b.ordered ? 'ol' : 'ul'; return wrap(`<${t}>${(b.items || []).map(x => `<li>${md(typeof x === 'string' ? x : x.text)}</li>`).join('')}</${t}>`); }
    case 'table': return wrap(`${b.title ? `<p class="tt">${md(b.title)}</p>` : ''}<div class="tbl"><table>${b.header && b.header.length ? `<thead><tr>${b.header.map(c => `<th>${md(c)}</th>`).join('')}</tr></thead>` : ''}<tbody>${(b.rows || []).map(r => `<tr>${r.map(c => `<td>${md(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>${b.note ? `<p class="small muted">${md(b.note)}</p>` : ''}`);
    case 'callout': { const [cls, def] = CALLOUT[b.style] || ['note', '']; const t = b.title || def; return wrap(`<div class="callout ${cls}">${t ? `<b>${esc(t)}</b>` : ''}<p>${md(b.text)}</p>${b.items ? `<ul>${b.items.map(x => `<li>${md(x)}</li>`).join('')}</ul>` : ''}</div>`); }
    case 'figure': return wrap(figHTML(b));
    case 'cardgrid': return wrap(`${b.title ? `<p class="tt">${esc(b.title)}</p>` : ''}<div class="cardgrid">${(b.cards || []).map(c => `<div class="gcard">${c.label ? `<span class="glabel">${esc(c.label)}</span>` : ''}<div>${c.title ? `<b>${md(c.title)}</b>` : ''}<p>${md(c.text || '')}</p></div></div>`).join('')}</div>`);
    case 'reveal': { const items = b.items || [{ front: b.prompt, back: b.answer }]; return wrap(`${b.intro ? `<p>${md(b.intro)}</p>` : ''}<div class="reveal-list">${items.map(it => `<div class="reveal-item"><button type="button" aria-expanded="false" data-rv>${md(it.front || it.prompt)}</button><div class="back" hidden>${md(it.back || it.answer)}</div></div>`).join('')}</div>`); }
    case 'flipcards': return wrap(`${b.intro ? `<p class="small muted">${md(b.intro)}</p>` : ''}<div class="flips">${(b.cards || []).map((c, j) => `<button type="button" class="flip" data-flip="${j}" aria-pressed="false"><span class="f">${md(c.front)}</span><small>Tap to turn over</small></button>`).join('')}</div>`);
    case 'order': return wrap(`<p><b>${md(b.prompt || 'Put these in order.')}</b></p><ol class="ord" data-ord></ol><div class="row"><button type="button" class="btn sec" data-ordcheck>Check order</button></div><div data-res></div>`, 'act');
    case 'sort': return wrap(`<p><b>${md(b.prompt || 'Sort each item.')}</b></p>${(b.items || []).map((it, j) => `<div class="sortrow" data-j="${j}"><span>${md(it.text)}</span><select aria-label="Group"><option value="">Choose…</option>${b.categories.map(c => `<option>${esc(c)}</option>`).join('')}</select></div>`).join('')}<div class="row"><button type="button" class="btn sec" data-sortcheck>Check</button></div><div data-res></div>`, 'act');
    case 'worked': return wrap(`<div class="workedbox"><p class="tt">${esc(b.title || 'Worked example')}</p>${(b.steps || []).map((s, j) => `<div class="step"><div class="lbl">${esc(s.label || 'Step ' + (j + 1))}</div><p>${md(s.text)}</p></div>`).join('')}</div>`);
    default: return wrap(`<p>${md(b.text || '')}</p>`);
  }
}
const qIds = sc => (sc.type === 'example' || sc.type === 'practice') ? [sc.item].filter(Boolean)
  : (['quickcheck', 'endcheck', 'practice_set'].includes(sc.type) && Array.isArray(sc.items) && typeof sc.items[0] === 'string') ? sc.items : [];
function screenHTML(d, sc, i) {
  let h = `<div class="meta"><span class="kind">${esc(V2KIND[sc.type] || sc.type)}</span>${sc.notes_ref && sc.notes_ref !== '—' ? `<span class="pill">${esc(sc.notes_ref)}</span>` : ''}</div>
    <h2>${sc.display_id ? `<span class="sid">${esc(sc.display_id)}</span> ` : ''}${esc(sc.heading || sc.display_heading || '')}</h2>`;
  switch (sc.type) {
    case 'objective': h += `<div class="obj"><p>${md(sc.text)}</p>${sc.syllabus_outcome ? `<p class="small"><b>Syllabus outcome ${esc(d.lesson.code || d.lesson.outcome || '')}:</b> ${esc(sc.syllabus_outcome)}</p>` : ''}<p class="small muted">${d.lesson.est_minutes ? 'About ' + esc(d.lesson.est_minutes) + ' minutes · ' : ''}${lessonState.screens.length} screens</p></div>`; break;
    case 'teach': {
      const figs = sc.figures || (sc.figure ? [sc.figure] : []);
      const body = (sc.blocks || []).map(blockHTML).join('');
      h += figs.length && sc.layout !== 'stack' ? `<div class="teach side"><div class="tx">${body}</div><div class="fx">${figs.map(figHTML).join('')}</div></div>` : `<div class="teach">${body}${figs.map(figHTML).join('')}</div>`;
      break; }
    case 'example':
      h += (sc.intro ? `<p class="small muted">${md(sc.intro)}</p>` : '') + '<div data-qs></div>';
      h += `<div class="steps2"><p class="tt">Work it through</p>${(sc.steps || []).map((s, j) => `<div class="step" ${j > 0 ? 'hidden' : ''}><div class="lbl">${esc(s.label || 'Step ' + (j + 1))}</div><button type="button" class="btn sec" data-sshow>Show step ${j + 1}</button><p data-stx hidden>${md(s.text)}</p></div>`).join('')}${sc.takeaway ? `<div class="callout exam" data-take hidden><b>Take away</b><p>${md(sc.takeaway)}</p></div>` : ''}</div>`;
      break;
    case 'quickcheck': case 'endcheck': case 'practice': case 'practice_set': {
      const n = qIds(sc).length;
      h += (sc.intro ? `<p class="small muted">${md(sc.intro)}</p>` : '');
      if (sc.type === 'endcheck') h += `<p class="small muted">${n} questions. Get ${Math.ceil(n * 0.8)} right to complete the lesson.</p>`;
      const tm = Math.max(0, parseInt(sc.timed_minutes, 10) || 0);
      if (sc.type === 'practice_set') h += `<p class="small muted">${n} questions${tm ? ` · suggested time ${tm} minutes` : ''}.</p>${tm ? `<div class="row"><button type="button" class="btn sec" data-timer="${tm}">Start ${tm}-minute timer</button><span data-tleft class="timer"></span></div>` : ''}`;
      h += '<div data-qs></div>' + (sc.type === 'endcheck' ? '<div data-score></div>' : '');
      break; }
    case 'mistakes': h += `<div class="mist">${(sc.items || []).map(m => `<div class="mcard"><p class="m1"><span>✗</span> ${md(m.mistake)}</p><p><b>Why it is wrong:</b> ${md(m.why_wrong)}</p><p class="m3"><span>✓</span> ${md(m.do_instead)}</p></div>`).join('')}</div>`; break;
    case 'summary': h += `<ul class="kp">${(sc.points || []).map(p => `<li>${md(p)}</li>`).join('')}</ul>`; break;
    case 'errorlog': {
      const rows = d.errorLog || [];
      h += `<p>${md(sc.intro || '')}</p><ul class="small">${(sc.prompts || []).map(p => `<li>${md(p)}</li>`).join('')}</ul><div class="tbl"><table class="elog"><thead><tr>${(sc.columns || []).map(c => `<th>${esc(c)}</th>`).join('')}<th></th></tr></thead><tbody>${rows.map((r, k) => `<tr>${(sc.columns || []).map((c, j) => `<td>${esc(r[j] || '')}</td>`).join('')}<td><button type="button" class="btn sec" data-eldel="${k}">Remove</button></td></tr>`).join('')}<tr>${(sc.columns || []).map((c, j) => `<td><input data-elc="${j}" aria-label="${esc(c)}"></td>`).join('')}<td><button type="button" class="btn" data-eladd>Add</button></td></tr></tbody></table></div><p class="small muted">Saved to your account.</p>`;
      break; }
    case 'info': h += (sc.blocks || []).map(blockHTML).join(''); break;
    default: h += (sc.blocks || []).map(blockHTML).join('');
  }
  return h;
}
function wireScreen(d, sc, root, screenIndex) {
  root.querySelectorAll('figure img').forEach(img => img.onclick = () => zoom(img.src, img.alt));
  root.querySelectorAll('[data-rv]').forEach(b => b.onclick = () => { const back = b.nextElementSibling; back.hidden = !back.hidden; b.setAttribute('aria-expanded', String(!back.hidden)); b.parentElement.classList.toggle('open', !back.hidden); });
  root.querySelectorAll('.vb').forEach(el => {
    const b = (sc.blocks || [])[+el.dataset.bi]; if (!b) return;
    el.querySelectorAll('[data-flip]').forEach(x => x.onclick = () => { const c = b.cards[+x.dataset.flip]; const on = x.getAttribute('aria-pressed') !== 'true'; x.setAttribute('aria-pressed', String(on)); x.classList.toggle('on', on);
      x.innerHTML = on ? `<span>${md(c.back)}</span><small>${md(c.front)}</small>` : `<span class="f">${md(c.front)}</span><small>Tap to turn over</small>`; });
    const ord = el.querySelector('[data-ord]');
    if (ord) {
      let cur = shuffleA(b.items); if (cur.join() === b.items.join() && cur.length > 1) cur = cur.slice(1).concat(cur[0]);
      const draw = () => { ord.innerHTML = cur.map((t, k) => `<li><span class="t">${md(t)}</span><button type="button" aria-label="Move up" data-up="${k}">↑</button><button type="button" aria-label="Move down" data-dn="${k}">↓</button></li>`).join('');
        ord.querySelectorAll('[data-up]').forEach(x => x.onclick = () => { const k = +x.dataset.up; if (k > 0) { [cur[k - 1], cur[k]] = [cur[k], cur[k - 1]]; draw(); } });
        ord.querySelectorAll('[data-dn]').forEach(x => x.onclick = () => { const k = +x.dataset.dn; if (k < cur.length - 1) { [cur[k + 1], cur[k]] = [cur[k], cur[k + 1]]; draw(); } }); };
      draw();
      el.querySelector('[data-ordcheck]').onclick = () => { let ok = true; [...ord.children].forEach((li, k) => { const g = cur[k] === b.items[k]; li.className = g ? 'ok' : 'no'; if (!g) ok = false; });
        el.querySelector('[data-res]').innerHTML = `<div class="callout ${ok ? 'ok' : 'no'}">${ok ? 'Correct order.' : 'Not yet. The correct order is:<ol>' + b.items.map(t => `<li>${md(t)}</li>`).join('') + '</ol>'}</div>`; };
    }
    const sb = el.querySelector('[data-sortcheck]');
    if (sb) sb.onclick = () => { let ok = true; el.querySelectorAll('.sortrow').forEach(r => { const it = b.items[+r.dataset.j]; const g = r.querySelector('select').value === it.category; r.classList.toggle('ok', g); r.classList.toggle('no', !g); if (!g) ok = false; });
      el.querySelector('[data-res]').innerHTML = `<div class="callout ${ok ? 'ok' : 'no'}">${ok ? 'All sorted correctly.' : 'Some are in the wrong group (marked red). Correct groups: ' + b.items.map(it => esc(it.text) + ' → ' + esc(it.category)).join('; ')}</div>`; };
  });
  root.querySelectorAll('[data-sshow]').forEach(x => x.onclick = () => { const st = x.closest('.step'); st.querySelector('[data-stx]').hidden = false; x.hidden = true; const nx = st.nextElementSibling;
    if (nx && nx.classList.contains('step')) nx.hidden = false; else { const t = root.querySelector('[data-take]'); if (t) t.hidden = false; } });
  const tb = root.querySelector('[data-timer]');
  if (tb) tb.onclick = () => { let s = +tb.dataset.timer * 60; tb.hidden = true; const out = root.querySelector('[data-tleft]');
    const iv = setInterval(() => { if (!document.body.contains(out)) return clearInterval(iv); out.textContent = `Time left ${Math.floor(s / 60)}:${pad(s % 60)}`; if (s-- <= 0) { clearInterval(iv); out.textContent = 'Time is up.'; } }, 1000); };
  if (sc.type === 'errorlog') {
    const save = rows => api('errorLogSave', { section: d.section, rows }).then(() => { d.errorLog = rows; ROUTES.lesson(d.section, d.lesson.id, screenIndex); }).catch(e => toast(e.message));
    const add = root.querySelector('[data-eladd]'); if (add) add.onclick = () => { const vals = [...root.querySelectorAll('[data-elc]')].map(x => x.value.trim()); if (vals.some(Boolean)) save([...(d.errorLog || []), vals]); };
    root.querySelectorAll('[data-eldel]').forEach(x => x.onclick = () => { const rows = (d.errorLog || []).slice(); rows.splice(+x.dataset.eldel, 1); save(rows); });
  }
  // questions: marked on the server
  const qs = root.querySelector('[data-qs]');
  if (qs) qIds(sc).forEach((id, k) => {
    const q = d.items[id]; if (!q) return;
    const box = document.createElement('div'); box.className = 'qbox';
    if (qIds(sc).length > 1) box.innerHTML = `<p class="small muted">Question ${k + 1} of ${qIds(sc).length} · ${esc(q.type_name)}</p>`;
    let resp = null;
    box.appendChild(itemView(q, null, v => { resp = v; }));
    const row = document.createElement('div'); row.className = 'row';
    row.innerHTML = '<button type="button" class="btn sec">Check answer</button>'; box.appendChild(row);
    const res = document.createElement('div'); box.appendChild(res);
    row.querySelector('button').onclick = async () => {
      try {
        const r = await api('lessonCheck', { section: d.section, lessonId: d.lesson.id, itemId: id, response: resp });
        res.innerHTML = ''; res.appendChild(feedbackEl(r, { kind: 'item', itemId: id, ctx: 'lesson' }));
        if (sc.type === 'endcheck' && r.endScore) {
          const sb2 = root.querySelector('[data-score]');
          sb2.innerHTML = `<div class="callout ${r.endScore.right >= r.endScore.needed ? 'ok' : ''}"><b>${r.endScore.right} of ${r.endScore.of} right.</b> ${r.endScore.right >= r.endScore.needed ? 'Lesson complete.' : `You need ${r.endScore.needed} to complete the lesson.`}</div>`;
          if (r.completed) toast('Lesson complete. Well done.');
        }
      } catch (e) { toast(e.message); }
    };
    qs.appendChild(box);
  });
}
