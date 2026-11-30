/* DAP Learn & Practice: student, faculty and admin front end.
   The browser never holds answer keys: questions arrive without them, and every answer is
   marked by the server. */
'use strict';
const $ = (s, r = document) => r.querySelector(s);
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const L = i => String.fromCharCode(97 + i);
const pad = n => String(n).padStart(2, '0');
const dmy = ms => { if (!ms) return '—'; const d = new Date(ms); return `${pad(d.getDate())}/${pad(d.getMonth() + 1)}/${d.getFullYear()}`; };
const dmyhm = ms => ms ? `${dmy(ms)} ${pad(new Date(ms).getHours())}:${pad(new Date(ms).getMinutes())}` : '—';
const mins = ms => ms == null ? '—' : `${Math.floor(ms / 60000)} min ${pad(Math.floor(ms / 1000) % 60)} s`;
const DEV = !!window.DAP_DEV;
const ROLE_NAMES = { student: 'Student', faculty: 'Faculty', admin: 'Admin' };

function toast(msg) { const d = document.createElement('div'); d.textContent = msg; $('#toast').appendChild(d); setTimeout(() => d.remove(), 3500); }

/* ---------- back end ---------- */
let fbFunctions = null;
const DEMO = !!window.DAP_DEMO_MODE;
async function api(name, data = {}) {
  if (DEMO) return window.DAP_DEMO.call(name, data, devUser());
  if (DEV) {
    const r = await fetch('/api/' + name, { method: 'POST', headers: { 'content-type': 'application/json', 'x-dev-user': devUser() || '' }, body: JSON.stringify({ data }) });
    const j = await r.json();
    if (j.error) { const e = new Error(j.error.message); e.code = j.error.code; throw e; }
    return j.result;
  }
  try { return (await fbFunctions.httpsCallable(name)(data)).data; }
  catch (e) { const x = new Error(e.message || 'Request failed'); x.code = String(e.code || '').replace('functions/', ''); throw x; }
}
let memUser = null;
const devUser = () => { try { return localStorage.getItem('dapDevUser') || memUser; } catch { return memUser; } };
const setDevUser = v => { memUser = v || null; try { if (v) localStorage.setItem('dapDevUser', v); else localStorage.removeItem('dapDevUser'); } catch { } };

/* ---------- start-up and sign-in ---------- */
const state = { me: null };
async function boot() {
  if (DEMO) { signInPage(); return; }
  if (DEV) { if (devUser()) await afterSignIn(); else signInPage(); return; }
  if (!window.firebase) { $('#main').innerHTML = card('<h1>Cannot load</h1><p>The sign-in service could not be loaded. Check your internet connection and reload the page.</p>'); return; }
  const cfg = await (await fetch('/__/firebase/init.json')).json();
  firebase.initializeApp(cfg);
  fbFunctions = firebase.app().functions('asia-south1');
  firebase.auth().getRedirectResult().catch(e => toast(e.message));
  firebase.auth().onAuthStateChanged(u => { if (u) afterSignIn(); else { state.me = null; signInPage(); } });
}
function card(h, cls = '') { return `<div class="card ${cls}">${h}</div>`; }

function signInPage() {
  $('#topnav').innerHTML = ''; $('#who').innerHTML = '';
  $('#main').innerHTML = card(`<h1>Sign in</h1>
    <p>Preparation for the MCA OOW (Unlimited) digital assessment: practice questions and full mock exams with feedback.</p>
    <p class="muted small">Sign in with the Gmail address you gave your training centre. Only addresses added by the course administrator can use the course.</p>
    ${DEMO ? `<div class="callout warn small"><b>Demo.</b> Sample content (Section 0 and the first two lessons of each section), sign-in simulated, everything resets when you reload. Not the secure live platform.</div>
      <p><b>Choose who to be:</b></p><div class="row" id="demoPeople">${window.DAP_DEMO.people.map(p => `<button class="btn sec" data-demo="${esc(p.email)}">${esc(p.label)}</button>`).join('')}</div>
      <p class="small muted" id="demoCodes"></p>`
    : DEV ? `<div class="callout warn small"><b>Local test mode.</b> Pick a test user.</div>
      <div class="row"><input type="email" id="devEmail" placeholder="test.user@gmail.com" aria-label="Test email"><button class="btn" id="devGo">Sign in</button></div>`
      : `<button class="btn google" id="gsign"><svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#4285F4" d="M45 24.5c0-1.6-.1-3.1-.4-4.5H24v8.5h11.8c-.5 2.7-2.1 5-4.4 6.5v5.4h7.1C42.6 36.6 45 31 45 24.5z"/><path fill="#34A853" d="M24 46c5.9 0 10.9-2 14.5-5.3l-7.1-5.4c-2 1.3-4.5 2.1-7.4 2.1-5.7 0-10.5-3.8-12.2-9H4.5v5.6C8.1 41.1 15.5 46 24 46z"/><path fill="#FBBC05" d="M11.8 28.4c-.4-1.3-.7-2.8-.7-4.4s.3-3 .7-4.4V14H4.5C3 17 2 20.4 2 24s1 7 2.5 10l7.3-5.6z"/><path fill="#EA4335" d="M24 10.7c3.2 0 6.1 1.1 8.4 3.3l6.3-6.3C34.9 4.2 29.9 2 24 2 15.5 2 8.1 6.9 4.5 14l7.3 5.6c1.7-5.2 6.5-8.9 12.2-8.9z"/></svg>Sign in with Google</button>`}`, 'center');
  if (DEMO) {
    document.querySelectorAll('[data-demo]').forEach(b => b.onclick = () => { setDevUser(b.dataset.demo); afterSignIn(); });
    window.DAP_DEMO.codes().then(c => { const el = $('#demoCodes'); if (el) el.textContent = 'Access codes you can try as the student without a code: ' + c.join(', '); }).catch(() => {});
  } else if (DEV) $('#devGo').onclick = () => { const v = $('#devEmail').value.trim(); if (v) { setDevUser(v.toLowerCase()); afterSignIn(); } };
  else $('#gsign').onclick = async () => {
    const p = new firebase.auth.GoogleAuthProvider(); p.setCustomParameters({ prompt: 'select_account' });
    try { await firebase.auth().signInWithPopup(p); }
    catch (e) { if (/popup/i.test(e.code || '')) await firebase.auth().signInWithRedirect(p); else toast(e.message); }
  };
}
async function signOut() { if (DEV || DEMO) { setDevUser(null); signInPage(); } else await firebase.auth().signOut(); }

async function afterSignIn() {
  try { state.me = await api('me'); }
  catch (e) { $('#main').innerHTML = card(`<h1>Cannot sign in</h1><p>${esc(e.message)}</p><button class="btn sec" id="so">Sign out</button>`, 'center'); $('#so').onclick = signOut; return; }
  if (!state.me.enrolled) {
    $('#topnav').innerHTML = '';
    $('#who').innerHTML = `<span>${esc(state.me.email)}</span><button id="so">Sign out</button>`; $('#so').onclick = signOut;
    $('#main').innerHTML = card(`<h1>Not added yet</h1><p>${esc(state.me.email)} is not on the course list.</p><p>Ask your course administrator to add this Gmail address, then sign in again.</p><button class="btn sec" id="so2">Sign out</button>`, 'center');
    $('#so2').onclick = signOut; return;
  }
  drawTop();
  if (state.me.inProgress && !location.hash.startsWith('#/exam')) location.hash = '#/exam';
  route();
}
function drawTop() {
  const m = state.me, staffRole = m.role !== 'student';
  const tabs = [['#/home', 'Home'], ['#/learn', 'Lessons'], ['#/practice', 'Practice'], ['#/attempts', 'Mock exams'], ['#/progress', 'Progress'], ['#/flags', 'My flags']];
  if (!m.access.full) tabs.splice(2, 0, ['#/taster', 'Taster questions']);
  if (staffRole) tabs.push(['#/staff', 'Staff']);
  $('#topnav').innerHTML = tabs.map(([h, t]) => `<button data-h="${h}">${t}</button>`).join('');
  $('#topnav').querySelectorAll('button').forEach(b => b.onclick = () => { location.hash = b.dataset.h; });
  $('#who').innerHTML = `<span class="small">${esc(m.name || m.email)} · ${ROLE_NAMES[m.role]}</span><button id="so">Sign out</button>`;
  $('#so').onclick = signOut;
}
window.addEventListener('hashchange', () => { if (state.me && state.me.enrolled) route(); });
const ROUTES = {};          // filled by the page modules: ROUTES.name = (arg1, arg2) => ...
function route() {
  const h = location.hash || '#/home';
  $('#topnav').querySelectorAll('button').forEach(b => b.setAttribute('aria-current', (h === b.dataset.h || h.startsWith(b.dataset.h + '/')) ? 'page' : 'false'));
  if (typeof exam !== 'undefined' && exam && !h.startsWith('#/exam')) stopExamTimer();
  const [, a, b, c, d] = h.split('/').map(x => x && decodeURIComponent(x));
  activity.module = a === 'practice' ? 'practice' : a === 'exam' ? 'exam' : a === 'taster' ? 'taster' : a === 'result' ? 'review' : 'other';
  if (a !== 'lesson') { activity.section = null; activity.lessonId = null; activity.screen = null; }
  const go = ROUTES[a] || ROUTES.home;
  Promise.resolve(go(b, c, d)).catch(err);
  window.scrollTo(0, 0);
}
function err(e) { console.error(e); toast(e.message || 'Something went wrong'); }

/* ---------- time on task: a beat a minute while the page is in use ---------- */
const activity = { module: 'other', section: null, lessonId: null, screen: null };
let lastInput = Date.now();
['pointerdown', 'keydown', 'scroll', 'touchstart'].forEach(ev => window.addEventListener(ev, () => { lastInput = Date.now(); }, { passive: true }));
setInterval(() => {
  if (!state.me || !state.me.enrolled || document.visibilityState !== 'visible' || Date.now() - lastInput > 120000) return;
  api('heartbeat', { ...activity }).catch(() => {});
}, 60000);
function notePosition() { if (state.me && state.me.enrolled) api('heartbeat', { ...activity, active: false }).catch(() => {}); }

/* ---------- small shared widgets ---------- */
function bars(rows, head, numKey = 'c', ofKey = 'n') {
  return `<div class="tbl"><table><thead><tr><th>${head}</th><th>Right</th><th style="width:40%"></th></tr></thead><tbody>${rows.map(x => {
    const n = x[ofKey] || 0, c = x[numKey] || 0, p = n ? Math.round(100 * c / n) : 0;
    return `<tr><td>${esc(x.label)}</td><td>${c} / ${n}${n ? ` (${p}%)` : ''}</td><td><div class="bar" aria-hidden="true"><i style="width:${p}%"></i></div></td></tr>`; }).join('')}</tbody></table></div>`;
}
const hm = ms => { const m = Math.round((ms || 0) / 60000); return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${m % 60} min`; };

/* ---------- home ---------- */
ROUTES.home = async function home() {
  const m = state.me = await api('me');
  drawTop();
  const full = m.access.full, student = m.role === 'student';
  let pr = null; try { pr = await api('progressGet'); } catch { }
  const last = pr && pr.lastLesson;
  const RD = { ready: ['ok', 'Ready'], nearly: ['warn', 'Nearly there'], not_yet: ['no', 'Not yet'], unknown: ['', 'Not enough data yet'] };
  $('#main').innerHTML = `
  <h1>Welcome${m.name ? ', ' + esc(m.name.split(' ')[0]) : ''}</h1>
  <div class="grid">
    ${card(`<h2>Your access</h2>${student ? (full ? `<p><span class="pill ok">Full access</span></p><p>Until ${dmy(m.access.until)}.</p>` :
      `<p><span class="pill warn">Taster only</span></p><p>${m.access.until ? `Your access ended on ${dmy(m.access.until)}.` : 'Try Section 0, the first lesson of each section and the taster questions. Redeem an access code for everything.'}</p>`) :
      `<p><span class="pill ok">${ROLE_NAMES[m.role]}</span></p><p>Staff accounts have full access.</p>`}
      ${student ? `<h3>Redeem an access code</h3><div class="row"><input type="text" id="code" placeholder="DAP-XXXX-XXXX" autocomplete="off" aria-label="Access code" style="text-transform:uppercase"><button class="btn" id="redeem">Redeem</button></div>` : ''}`)}
    ${card(`<h2>Lessons</h2>${last ? `<p>Carry on where you left off: Section ${last.section}, lesson ${esc(last.lessonId)}, screen ${last.screen + 1}.</p><div class="row"><button class="btn" id="cont">Continue</button><button class="btn sec" id="over">Start over</button></div><p class="small muted">Start over takes you back to Section 0, lesson 1. Your completed lessons stay complete.</p>` : '<p>Start with Section 0: how the assessment works.</p><button class="btn" id="cont">Open the lessons</button>'}
      ${pr ? `<p class="small muted">${pr.sections.reduce((n, s) => n + s.done, 0)} of ${pr.sections.reduce((n, s) => n + s.lessons, 0)} lessons complete · streak ${pr.streak} day${pr.streak === 1 ? '' : 's'}</p>` : ''}`)}
    ${card(`<h2>Mock exam</h2><p>36 questions, 90 minutes, pass mark 27. A different paper every time, built to the DAP pattern: three sections of 12.</p>
      ${m.inProgress ? `<button class="btn" id="resume">Resume your exam</button>` : full ? `<button class="btn" id="start">Start a mock exam</button>` : `<button class="btn" disabled>Start a mock exam</button><p class="small muted">Needs full access.</p>`}
      ${pr ? `<p class="small">Readiness: <span class="pill ${RD[pr.readiness.level][0]}">${RD[pr.readiness.level][1]}</span></p>` : ''}`)}
    ${card(`<h2>Practice</h2><p>Questions by section, outcome, type and level, marked straight away with the reasoning. Or practise your weak areas.</p>
      ${full ? '<button class="btn sec" id="pgo">Start practice</button>' : '<button class="btn sec" id="tgo">Taster questions</button>'}`)}
  </div>`;
  const r = $('#redeem');
  if (r) r.onclick = async () => {
    r.disabled = true;
    try { const x = await api('redeemCode', { code: $('#code').value }); toast(`Code accepted. Full access until ${dmy(x.accessUntil)}.`); ROUTES.home(); }
    catch (e) { toast(e.message); r.disabled = false; }
  };
  $('#cont').onclick = () => { location.hash = last ? `#/lesson/${last.section}/${encodeURIComponent(last.lessonId)}/${last.screen}` : '#/learn'; };
  const ov = $('#over'); if (ov) ov.onclick = async () => {
    ov.disabled = true;
    try { const c = await api('course'); const s0 = c.sections.find(x => x.lessons.length) || {}; const l0 = (s0.lessons || [])[0];
      location.hash = l0 ? `#/lesson/${s0.section}/${encodeURIComponent(l0.id)}/0` : '#/learn'; }
    catch (e) { toast(e.message); ov.disabled = false; }
  };
  const s = $('#start'); if (s) s.onclick = () => { location.hash = '#/exam'; };
  const rs = $('#resume'); if (rs) rs.onclick = () => { location.hash = '#/exam'; };
  const pg = $('#pgo'); if (pg) pg.onclick = () => { location.hash = '#/practice'; };
  const tg = $('#tgo'); if (tg) tg.onclick = () => { location.hash = '#/taster'; };
};
