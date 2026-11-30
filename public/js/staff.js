'use strict';
/* Faculty and admin screens. Faculty can view everything and write drafts; admins also approve,
   manage people and codes, and change settings. */
const isAdmin = () => state.me.role === 'admin';
const STAFF_TABS = [['people', 'People'], ['students', 'Students'], ['cohorts', 'Cohorts'], ['questions', 'Question analytics'], ['screens', 'Screen analytics'],
  ['queue', 'Review queue'], ['bank', 'Question bank'], ['lessons', 'Lessons'], ['drafts', 'Drafts'], ['attempts', 'Attempts'], ['codes', 'Access codes', true], ['settings', 'Settings', true]];

ROUTES.staff = async function staffPage(tab, a, b) {
  if (state.me.role === 'student') { location.hash = '#/home'; return; }
  tab = tab || 'people';
  const tabs = STAFF_TABS.filter(t => !t[2] || isAdmin());
  $('#main').innerHTML = `<nav class="subnav" aria-label="Staff">${tabs.map(([k, t]) => `<a href="#/staff/${k}"${k === tab ? ' aria-current="page"' : ''}>${t}</a>`).join('')}</nav><div id="sv"><div class="card"><p>Loading…</p></div></div>`;
  const fn = { people: staffPeople, students: staffStudents, student: () => staffStudent(a), cohorts: staffCohorts, questions: staffQuestions, screens: staffScreens,
    queue: staffQueue, bank: () => staffBank(a), item: () => staffItem(a), newitem: () => staffItem(null, a), lessons: staffLessons, lesson: () => staffLesson(a, b),
    drafts: staffDrafts, draft: () => staffDraft(a), attempts: staffAttempts, codes: staffCodes, settings: staffSettings }[tab] || staffPeople;
  await fn();
};
const sv = html => { $('#sv').innerHTML = html; };

/* ---------- Excel export (SheetJS, loaded only when needed; CSV if it cannot load) ---------- */
let xlsxLoading = null;
function loadXlsx() {
  if (window.XLSX) return Promise.resolve(window.XLSX);
  return xlsxLoading || (xlsxLoading = new Promise((res, rej) => {
    const s = document.createElement('script'); s.src = 'https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js';
    s.onload = () => res(window.XLSX); s.onerror = () => { xlsxLoading = null; rej(new Error('Excel library could not load')); }; document.head.appendChild(s);
  }));
}
async function exportRows(name, sheets) {
  const flat = v => v === null || v === undefined ? '' : typeof v === 'object' ? JSON.stringify(v) : v;
  try {
    const X = await loadXlsx(); const wb = X.utils.book_new();
    Object.entries(sheets).forEach(([sn, rows]) => X.utils.book_append_sheet(wb, X.utils.json_to_sheet(rows.map(r => Object.fromEntries(Object.entries(r).map(([k, v]) => [k, flat(v)])))), sn.slice(0, 31)));
    X.writeFile(wb, name + '.xlsx');
  } catch (e) {
    const [sn, rows] = Object.entries(sheets)[0]; const keys = rows.length ? Object.keys(rows[0]) : [];
    const csv = [keys].concat(rows.map(r => keys.map(k => flat(r[k])))).map(r => r.map(v => `"${String(v).replace(/"/g, '""')}"`).join(',')).join('\r\n');
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' })); a.download = name + '.csv'; a.click();
    toast('Excel was not available, so a CSV file was saved.');
  }
}
const pctTxt = v => v === null || v === undefined ? '—' : v + '%';
function filterBox(id, ph) { return `<input type="text" id="${id}" placeholder="${esc(ph)}" aria-label="${esc(ph)}">`; }
function wireFilter(id, tableSel) { $('#' + id).oninput = e => { const v = e.target.value.toLowerCase(); document.querySelectorAll(tableSel + ' tbody tr').forEach(r => { r.style.display = r.textContent.toLowerCase().includes(v) ? '' : 'none'; }); }; }

/* ---------- people ---------- */
async function staffPeople() {
  const admin = isAdmin();
  const { people } = await api('adminPeople');
  const stu = people.filter(p => p.role === 'student');
  sv(`${admin ? card(`<h2>Add people</h2><p class="small muted">One person per line: email, name, cohort, role. Role is student, faculty or admin; if you leave it out, new people are students and existing people keep their role. Students must use a Gmail address.</p>
      <textarea id="addlist" placeholder="cadet.name@gmail.com, Cadet Name, OCT26, student"></textarea><div class="row" style="margin-top:8px"><button class="btn" id="addbtn">Add to the list</button></div><div id="addres"></div>`) : ''}
    ${card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">${people.length} on the list · ${stu.length} students</h2>${filterBox('flt', 'Filter by name, email or cohort')}</div>
      <div class="tbl"><table id="ptbl"><thead><tr><th>Name / email</th><th>Role</th><th>Cohort</th><th>Access until</th><th>Last sign-in</th><th>Mocks</th><th>Best</th>${admin ? '<th></th>' : ''}</tr></thead><tbody>${people.map(p => `
      <tr><td>${esc(p.name) || '—'}<br><span class="small muted">${esc(p.email)}</span>${p.active ? '' : ' <span class="pill no">Removed</span>'}</td>
      <td>${admin ? `<select data-e="${esc(p.email)}" data-k="role" aria-label="Role">${['student', 'faculty', 'admin'].map(r => `<option value="${r}"${p.role === r ? ' selected' : ''}>${ROLE_NAMES[r]}</option>`).join('')}</select>` : ROLE_NAMES[p.role]}</td>
      <td>${admin ? `<input type="text" size="8" value="${esc(p.cohort)}" data-e="${esc(p.email)}" data-k="cohort" aria-label="Cohort">` : esc(p.cohort)}</td>
      <td>${p.role === 'student' ? (admin ? `<input type="date" value="${p.accessUntil ? new Date(p.accessUntil).toISOString().slice(0, 10) : ''}" data-e="${esc(p.email)}" data-k="accessUntil" aria-label="Access until">` : (p.accessUntil && p.accessUntil > Date.now() ? dmy(p.accessUntil) : '<span class="pill warn">Taster</span>')) : '—'}</td>
      <td>${p.signedIn ? dmyhm(p.lastLogin) : '<span class="muted small">Not yet</span>'}</td><td>${p.attempts}</td><td>${p.best ?? '—'}</td>
      ${admin ? `<td>${p.active ? `<button class="btn sec" data-rm="${esc(p.email)}">Remove</button>` : `<button class="btn sec" data-re="${esc(p.email)}">Restore</button>`}</td>` : ''}</tr>`).join('')}</tbody></table></div>`)}`);
  wireFilter('flt', '#ptbl');
  if (!admin) return;
  $('#addbtn').onclick = async () => {
    const entries = $('#addlist').value.split('\n').map(l => l.trim()).filter(Boolean).map(l => { const [email, name, cohort, role] = l.split(',').map(x => (x || '').trim()); return { email, name, cohort, role: (role || '').toLowerCase() }; });
    if (!entries.length) return;
    try { const r = await api('adminAddPeople', { entries }); toast(`Added ${r.added.length}.`); await staffPeople();
      if (r.rejected.length) $('#addres').innerHTML = `<div class="callout warn"><b>Not added:</b><ul>${r.rejected.map(x => `<li>${esc(x.email)}: ${esc(x.reason)}</li>`).join('')}</ul></div>`; }
    catch (e) { toast(e.message); }
  };
  document.querySelectorAll('[data-k]').forEach(i => i.onchange = async () => {
    let v = i.value; if (i.dataset.k === 'accessUntil') v = v ? new Date(v + 'T23:59:59').getTime() : null;
    try { await api('adminUpdatePerson', { email: i.dataset.e, [i.dataset.k]: v }); toast('Saved.'); } catch (e) { toast(e.message); staffPeople(); }
  });
  document.querySelectorAll('[data-rm]').forEach(b => b.onclick = async () => { try { await api('adminUpdatePerson', { email: b.dataset.rm, active: false }); staffPeople(); } catch (e) { toast(e.message); } });
  document.querySelectorAll('[data-re]').forEach(b => b.onclick = async () => { try { await api('adminUpdatePerson', { email: b.dataset.re, active: true }); staffPeople(); } catch (e) { toast(e.message); } });
}

/* ---------- analytics ---------- */
async function staffStudents() {
  const { students } = await api('adminAnalyticsStudents');
  sv(card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">${students.length} students</h2><div class="row">${filterBox('sf', 'Filter')}<button class="btn sec" id="sx">Export to Excel</button></div></div>
    <div class="tbl"><table id="stbl"><thead><tr><th>Student</th><th>Cohort</th><th>Last sign-in</th><th>Sessions</th><th>Time</th><th>Lessons</th><th>Practice</th><th>Mocks</th><th>Best / last</th><th>Access</th><th>Weak outcomes</th></tr></thead><tbody>${students.map(s => `
    <tr><td><a href="#/staff/student/${encodeURIComponent(s.email)}">${esc(s.name || s.email)}</a><br><span class="small muted">${esc(s.email)}</span></td><td>${esc(s.cohort)}</td><td>${dmyhm(s.lastLogin)}</td><td>${s.sessions}</td><td>${hm(s.timeMs)}</td>
    <td>${s.lessonsDone} / ${s.lessonsTotal}</td><td>${s.answered} · ${pctTxt(s.accuracy)}</td><td>${s.mocks}</td><td>${s.best ?? '—'} / ${s.last ?? '—'}</td>
    <td>${s.access === 'full' ? `<span class="pill ok">to ${dmy(s.accessUntil)}</span>` : '<span class="pill warn">Taster</span>'}</td><td>${s.weak.map(esc).join(', ')}</td></tr>`).join('')}</tbody></table></div>`));
  wireFilter('sf', '#stbl');
  $('#sx').onclick = () => exportRows('students', { Students: students.map(s => ({ Email: s.email, Name: s.name, Cohort: s.cohort, 'Last sign-in': dmyhm(s.lastLogin), Sessions: s.sessions,
    'Minutes on course': Math.round(s.timeMs / 60000), ...Object.fromEntries(Object.entries(s.timeByModule).map(([k, v]) => ['Minutes ' + k, Math.round(v / 60000)])),
    'Lessons complete': s.lessonsDone, 'Lessons total': s.lessonsTotal, 'Questions answered': s.answered, 'Accuracy %': s.accuracy, Mocks: s.mocks, Best: s.best, Last: s.last,
    'Passed a mock': s.passedOnce ? 'yes' : 'no', Access: s.access, 'Access until': dmy(s.accessUntil), Codes: s.codes, 'Weak outcomes': s.weak.join(' ') })) });
}
async function staffStudent(email) {
  const d = await api('adminStudentDetail', { email });
  const rows = (m, lab) => Object.entries(m).map(([k, v]) => ({ key: k, label: lab + k, n: v.n, c: v.c })).sort((a, b) => a.key.localeCompare(b.key, 'en', { numeric: true }));
  const rd = READY[d.readiness.level];
  sv(`<p><a href="#/staff/students">All students</a></p><h2>${esc(d.person.name || d.person.email)}</h2><p class="small muted">${esc(d.person.email)} · ${esc(d.person.cohort)} · last sign-in ${dmyhm(d.person.lastLogin)} · ${d.person.sessions} sessions · access until ${dmy(d.person.accessUntil)} · ${d.flags} flags</p>
    <div class="grid">${card(`<h3>Readiness</h3><p><span class="pill ${rd[0]}">${rd[1]}</span> ${esc(d.readiness.text)}</p><p class="small">Weak outcomes: ${d.weak.map(esc).join(', ') || '—'}</p>`)}
    ${card(`<h3>Time by module</h3><ul>${Object.entries(d.time).map(([k, v]) => `<li>${esc(k)}: ${hm(v)}</li>`).join('') || '<li>—</li>'}</ul>`)}</div>
    ${card(`<h3>Mock exams</h3>${d.attempts.length ? `<div class="tbl"><table><thead><tr><th>Date</th><th>Score</th><th>Time</th><th></th></tr></thead><tbody>${d.attempts.map(a => `<tr><td>${dmyhm(a.startedAt)}</td><td>${a.score ?? 'in progress'}</td><td>${mins(a.timeUsedMs)}</td><td>${a.status === 'submitted' ? `<button class="btn sec" data-rv="${esc(a.attemptId)}">Review</button>` : ''}</td></tr>`).join('')}</tbody></table></div>` : '<p>None.</p>'}`)}
    <div class="grid">${card(`<h3>By outcome</h3>${bars(rows(d.byOutcome, 'Outcome '), 'Outcome')}`)}${card(`<h3>By level</h3>${bars(rows(d.byLevel, 'Level '), 'Level')}`)}</div>`);
  document.querySelectorAll('[data-rv]').forEach(b => b.onclick = async () => { try { renderResult(await api('adminAttemptReview', { attemptId: b.dataset.rv }), true); } catch (e) { toast(e.message); } });
}
async function staffCohorts() {
  const { cohorts } = await api('adminAnalyticsCohorts');
  sv(card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">Cohorts</h2><button class="btn sec" id="cx">Export to Excel</button></div>
    <div class="tbl"><table><thead><tr><th>Cohort</th><th>Students</th><th>Active in 7 days</th><th>Sat a mock</th><th>Average best</th><th>Average last</th><th>Mock pass rate</th><th>Practice accuracy</th><th>Lessons done (avg)</th><th>Weakest outcomes</th></tr></thead><tbody>${cohorts.map(c => `
    <tr><td>${esc(c.cohort)}</td><td>${c.students}</td><td>${c.active7}</td><td>${c.withMock}</td><td>${c.avgBest ?? '—'}</td><td>${c.avgLast ?? '—'}</td><td>${pctTxt(c.passRate)}</td><td>${pctTxt(c.avgAccuracy)}</td><td>${c.avgLessonsDone ?? '—'}</td>
    <td>${c.weakest.map(w => `${esc(w.outcome)} (${w.accuracy}%)`).join(', ') || '—'}</td></tr>`).join('')}</tbody></table></div>
    <p class="small muted">Pass rate: students who have passed at least one mock, out of those who have sat one. Weakest outcomes need at least 10 answers.</p>`));
  $('#cx').onclick = () => exportRows('cohorts', { Cohorts: cohorts.map(c => ({ Cohort: c.cohort, Students: c.students, 'Active 7 days': c.active7, 'Sat a mock': c.withMock, 'Average best': c.avgBest, 'Average last': c.avgLast,
    'Pass rate %': c.passRate, 'Practice accuracy %': c.avgAccuracy, 'Lessons done avg': c.avgLessonsDone, 'Weakest outcomes': c.weakest.map(w => `${w.outcome} ${w.accuracy}%`).join('; ') })) });
}
async function staffQuestions() {
  const { items } = await api('adminAnalyticsItems');
  const shown = items.filter(i => i.served > 0 || i.flags > 0).sort((a, b) => b.warnings.length - a.warnings.length || b.served - a.served);
  sv(card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">Question analytics</h2><div class="row">${filterBox('qf', 'Filter')}<label class="small"><input type="checkbox" id="qw"> Only questions with warnings</label><button class="btn sec" id="qx">Export to Excel</button></div></div>
    <p class="small muted">${shown.length} questions answered or flagged so far. Warnings: under 30% right (10+ answers), a wrong option chosen more often than the key, two or more flags, more thumbs down than up.</p>
    <div class="tbl"><table id="qtbl"><thead><tr><th>Question</th><th>Outcome</th><th>Type</th><th>Answered</th><th>Right</th><th>In exams / practice</th><th>Option spread</th><th>Flags</th><th>👍 / 👎</th><th>Warnings</th></tr></thead><tbody>${shown.map(i => `
    <tr data-w="${i.warnings.length}"><td><a href="#/staff/item/${encodeURIComponent(i.id)}">${esc(i.id)}</a>${i.exam ? '' : ' <span class="small muted">not exam</span>'}</td><td>${esc(i.outcome)}</td><td>${esc(i.type)}</td><td>${i.served}</td><td>${pctTxt(i.pctCorrect)}</td><td>${i.exam_n} / ${i.practice_n}</td>
    <td class="small">${i.optionSpread ? Object.entries(i.optionSpread).map(([o, n]) => `${String.fromCharCode(97 + +o)}: ${n}`).join(' ') : '—'}</td><td>${i.flags}</td><td>${i.up} / ${i.down}</td><td>${i.warnings.map(w => `<span class="pill warn">${esc(w)}</span>`).join(' ')}</td></tr>`).join('')}</tbody></table></div>`));
  wireFilter('qf', '#qtbl');
  $('#qw').onchange = e => document.querySelectorAll('#qtbl tbody tr').forEach(r => { r.style.display = !e.target.checked || +r.dataset.w ? '' : 'none'; });
  $('#qx').onclick = () => exportRows('question-analytics', { Questions: items.map(i => ({ Id: i.id, Kind: i.kind, Section: i.section, Outcome: i.outcome, Type: i.type, Level: i.level, Status: i.status, 'In exam pool': i.exam ? 'yes' : 'no',
    Answered: i.served, Right: i.correct, 'Right %': i.pctCorrect, 'In exams': i.exam_n, 'In practice': i.practice_n, Blank: i.blank, 'Option spread': i.optionSpread, Flags: i.flags, Up: i.up, Down: i.down, Warnings: i.warnings.join('; ') })) });
}
async function staffScreens() {
  const { screens } = await api('adminAnalyticsScreens');
  const shown = screens.filter(s => s.views || s.up || s.down || s.flags);
  sv(card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">Lesson screen analytics</h2><div class="row">${filterBox('scf', 'Filter')}<button class="btn sec" id="scx">Export to Excel</button></div></div>
    <p class="small muted">${shown.length} of ${screens.length} screens have been viewed or rated.</p>
    <div class="tbl"><table id="sctbl"><thead><tr><th>Section</th><th>Lesson</th><th>Screen</th><th>Views</th><th>👍 / 👎</th><th>Flags</th><th>Lesson rating</th><th>Warnings</th></tr></thead><tbody>${shown.map(s => `
    <tr><td>${s.section}</td><td>${esc(s.lesson)}</td><td><a href="#/lesson/${s.section}/${encodeURIComponent(s.lessonId)}/${s.screen - 1}">${s.screen}. ${esc(s.heading)}</a></td><td>${s.views}</td><td>${s.up} / ${s.down}</td><td>${s.flags}</td>
    <td>${s.lessonRating ?? '—'}${s.lessonRatings ? ` (${s.lessonRatings})` : ''}</td><td>${s.warnings.map(w => `<span class="pill warn">${esc(w)}</span>`).join(' ')}</td></tr>`).join('')}</tbody></table></div>`));
  wireFilter('scf', '#sctbl');
  $('#scx').onclick = () => exportRows('screen-analytics', { Screens: screens.map(s => ({ Section: s.section, Lesson: s.lesson, 'Lesson id': s.lessonId, Screen: s.screen, 'Screen id': s.screenId, Heading: s.heading, Type: s.type,
    Views: s.views, Up: s.up, Down: s.down, Flags: s.flags, 'Lesson rating': s.lessonRating, Ratings: s.lessonRatings, Warnings: s.warnings.join('; ') })) });
}

/* ---------- review queue ---------- */
async function staffQueue() {
  const f = { status: $('#fqs') ? $('#fqs').value : 'new', section: $('#fqsec') ? $('#fqsec').value : '', reason: $('#fqr') ? $('#fqr').value : '' };
  const r = await api('adminFlags', f);
  const where = w => w.kind === 'screen' ? `<a href="#/lesson/${w.section}/${encodeURIComponent(w.lessonId)}/${w.screen}">Section ${w.section}, ${esc(w.lessonTitle)}, screen ${w.screen + 1} (${esc(w.screenId)})</a>`
    : w.kind === 'lesson' ? `Lesson ${esc(w.lessonTitle)} (section ${w.section})` : w.kind === 'module' ? `Section ${w.section}`
      : w.kind === 'coach' ? `Coach answer ${esc(w.logId)}` : `<a href="#/staff/item/${encodeURIComponent(w.itemId)}">${esc(w.itemId)}</a> (${w.kind === 'review' ? 'mock review, question ' + w.n : esc(w.ctx)})`;
  sv(card(`<h2>Review queue</h2><div class="row">
      <label class="f">Status<select id="fqs"><option value="">All</option>${r.statuses.map(s => `<option value="${s}"${f.status === s ? ' selected' : ''}>${FLAG_STATUS_NAMES[s]}</option>`).join('')}</select></label>
      <label class="f">Section<select id="fqsec"><option value="">All</option>${[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(s => `<option${String(s) === f.section ? ' selected' : ''}>${s}</option>`).join('')}</select></label>
      <label class="f">Reason<select id="fqr"><option value="">All</option>${r.reasons.map(x => `<option${x === f.reason ? ' selected' : ''}>${esc(x)}</option>`).join('')}</select></label>
      <button class="btn sec" id="fqx">Export to Excel</button></div>
    <p class="small muted">${r.flags.length} flags. New flags first, then possible errors, then image problems, then the rest. A flag that reports a possible error is handled like an error-report finding: check it, propose the fix, and change live content only through an approved draft.</p>
    <div id="fql">${r.flags.map(fl => `<div class="flagcard" data-id="${esc(fl.id)}"><p><span class="pill ${fl.severity === 1 ? 'no' : fl.severity === 2 ? 'warn' : ''}">${esc(fl.reason)}</span> ${where(fl.where)}</p>
      ${fl.itemStem ? `<p class="small muted">${esc(fl.itemStem)}</p>` : ''}${fl.comment ? `<p>“${esc(fl.comment)}”</p>` : ''}
      <p class="small muted">${esc(fl.email)} · ${esc(fl.cohort)} · ${dmyhm(fl.createdAt)}</p>
      <div class="row"><select data-st aria-label="Status">${r.statuses.map(s => `<option value="${s}"${fl.status === s ? ' selected' : ''}>${FLAG_STATUS_NAMES[s]}</option>`).join('')}</select>
      <input type="text" data-rp value="${esc(fl.reply)}" placeholder="Reply to the student" aria-label="Reply" style="flex:1;min-width:200px"><button class="btn sec" data-sv>Save</button></div></div>`).join('') || '<p>No flags match.</p>'}</div>`));
  ['fqs', 'fqsec', 'fqr'].forEach(id => { $('#' + id).onchange = () => staffQueue().catch(err); });
  document.querySelectorAll('.flagcard').forEach(c => c.querySelector('[data-sv]').onclick = async () => {
    try { await api('adminFlagUpdate', { id: c.dataset.id, status: c.querySelector('[data-st]').value, reply: c.querySelector('[data-rp]').value }); toast('Saved.'); } catch (e) { toast(e.message); }
  });
  $('#fqx').onclick = () => exportRows('review-queue', { Flags: r.flags.map(x => ({ Date: dmyhm(x.createdAt), Student: x.email, Cohort: x.cohort, Reason: x.reason, Where: JSON.stringify(x.where), Comment: x.comment, Status: x.status, Reply: x.reply })) });
}

/* ---------- question bank editor ---------- */
const ANSWER_FIELDS = ['options', 'key', 'statements', 'rows', 'columns', 'objects', 'positions', 'position_labels', 'tokens', 'text_with_gaps', 'dropdowns', 'regions',
  'key_format', 'interchangeable_gaps', 'interchangeable_positions', 'objects_reusable', 'columns_reusable', 'ordered_list'];
let bankFilters = {};
async function staffBank() {
  const f = bankFilters;
  const r = await api('adminItems', f);
  sv(card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">Question bank</h2><a class="btn" href="#/staff/newitem/1">New question</a></div>
    ${r.seeded ? '' : `<div class="callout warn"><b>Read-only.</b> The content is still read from the files the app was deployed with. ${isAdmin() ? 'Load it into the database under Settings to edit it.' : 'An admin must load it into the database before it can be edited.'}</div>`}
    <div class="row">${['q:Search id or text', 'section:Section', 'outcome:Outcome'].map(x => { const [k, ph] = x.split(':'); return `<input type="text" data-f="${k}" value="${esc(f[k] || '')}" placeholder="${ph}" aria-label="${ph}" size="${k === 'q' ? 22 : 8}">`; }).join('')}
      <select data-f="type" aria-label="Type"><option value="">All types</option>${Object.entries(TYPE_LABELS).map(([k, v]) => `<option value="${k}"${f.type === k ? ' selected' : ''}>${v}</option>`).join('')}</select>
      <select data-f="level" aria-label="Level"><option value="">All levels</option>${[1, 2, 3].map(l => `<option${String(f.level) === String(l) ? ' selected' : ''}>${l}</option>`).join('')}</select>
      <select data-f="status" aria-label="Status"><option value="">Any status</option>${['approved', 'draft', 'checked', 'retired'].map(s => `<option${f.status === s ? ' selected' : ''}>${s}</option>`).join('')}</select>
      <select data-f="kind" aria-label="Kind"><option value="">Bank and lesson questions</option><option value="bank"${f.kind === 'bank' ? ' selected' : ''}>Bank</option><option value="lesson"${f.kind === 'lesson' ? ' selected' : ''}>Lesson practice</option></select>
      <select data-f="exam" aria-label="Exam pool"><option value="">In or out of the exam pool</option><option value="yes"${f.exam === 'yes' ? ' selected' : ''}>In the exam pool</option><option value="no"${f.exam === 'no' ? ' selected' : ''}>Out of the exam pool</option></select>
      <button class="btn sec" id="bgo">Search</button></div>
    <p class="small muted">${r.total} questions · page ${r.page + 1} of ${Math.max(1, r.pages)}</p>
    <div class="tbl"><table><thead><tr><th>Id</th><th>Question</th><th>Outcome</th><th>Type</th><th>Level</th><th>Status</th><th>Exam</th><th>Version</th></tr></thead><tbody>${r.items.map(i => `
    <tr><td><a href="#/staff/item/${encodeURIComponent(i.id)}">${esc(i.id)}</a></td><td class="small">${esc(i.stem)}</td><td>${esc(i.outcome)}</td><td>${esc(TYPE_LABELS[i.type] || i.type)}</td><td>${i.level ?? '—'}</td><td>${esc(i.status)}</td>
    <td>${i.exam ? '<span class="pill ok">yes</span>' : `<span class="small muted" title="${esc(i.exclusions.join('; '))}">no</span>`}${i.taster ? ' <span class="pill">taster</span>' : ''}</td><td>${i.version}</td></tr>`).join('')}</tbody></table></div>
    <div class="row"><button class="btn sec" id="bprev"${r.page <= 0 ? ' disabled' : ''}>Previous page</button><button class="btn sec" id="bnext"${r.page + 1 >= r.pages ? ' disabled' : ''}>Next page</button></div>`));
  const read = () => { const o = {}; document.querySelectorAll('[data-f]').forEach(i => { if (i.value) o[i.dataset.f] = i.value; }); return o; };
  $('#bgo').onclick = () => { bankFilters = read(); staffBank().catch(err); };
  document.querySelectorAll('input[data-f]').forEach(i => i.onkeydown = e => { if (e.key === 'Enter') $('#bgo').click(); });
  $('#bprev').onclick = () => { bankFilters = { ...read(), page: r.page - 1 }; staffBank().catch(err); };
  $('#bnext').onclick = () => { bankFilters = { ...read(), page: r.page + 1 }; staffBank().catch(err); };
}
async function staffItem(id, newSection) {
  let g;
  if (id) g = await api('adminItemGet', { id });
  else {
    const meta = await api('adminItemGet', { id: (await api('adminItems', { section: newSection || 1, kind: 'bank' })).items[0].id });
    g = { item: { kind: 'bank', syllabus_section: +newSection || 1, status: 'draft', type: 'mc', outcome: '', level: 2, voyage_section: 1, stem: '', instruction: 'Select one alternative.',
      options: ['', '', '', 'None of the given options'], key: 0, reasoning: '', why_wrong: {}, images: [], exam_holds: [] }, preview: null, check: null, holds: meta.holds, outcomes: meta.outcomes, types: meta.types, statuses: meta.statuses, versions: [], drafts: [] };
  }
  const q = g.item;
  const answer = {}; ANSWER_FIELDS.forEach(k => { if (q[k] !== undefined) answer[k] = q[k]; });
  const json = v => JSON.stringify(v, null, 1);
  sv(`<p><a href="#/staff/bank">Question bank</a></p>
    <h2>${id ? esc(q.id) + ` <span class="small muted">version ${q.version || 1} · ${esc(q.status)} · ${esc(q.kind)}</span>` : `New question for Section ${q.syllabus_section}`}</h2>
    ${id ? `<p>${q.exam_eligible ? '<span class="pill ok">In the exam pool</span>' : `<span class="pill warn">Out of the exam pool</span> <span class="small">${esc((q.exclusions || []).join('; '))}</span>`}${q.taster ? ' <span class="pill">Taster</span>' : ''}</p>` : ''}
    <div class="grid">
    ${card(`<h3 style="margin-top:0">Edit</h3>
      <div class="row">
        <label class="f">Type<select id="eType">${g.types.map(t => `<option value="${t}"${q.type === t ? ' selected' : ''}>${esc(TYPE_LABELS[t] || t)}</option>`).join('')}</select></label>
        <label class="f">Outcome<select id="eOut"><option value="">—</option>${g.outcomes.map(o => `<option${q.outcome === o ? ' selected' : ''}>${o}</option>`).join('')}</select></label>
        <label class="f">Level<select id="eLev">${[1, 2, 3].map(l => `<option${q.level === l ? ' selected' : ''}>${l}</option>`).join('')}</select></label>
        <label class="f">Paper section<select id="eVs">${[1, 2, 3].map(l => `<option value="${l}"${q.voyage_section === l ? ' selected' : ''}>${l}</option>`).join('')}</select></label>
        <label class="f">Status<select id="eSt">${g.statuses.map(s => `<option${q.status === s ? ' selected' : ''}>${s}</option>`).join('')}</select></label></div>
      <label class="f">Notes section<input type="text" id="eSub" value="${esc(q.subsection || '')}"></label>
      <label class="f">Stem<textarea id="eStem" rows="4">${esc(q.stem || '')}</textarea></label>
      <label class="f">Instruction<input type="text" id="eIns" value="${esc(q.instruction || '')}"></label>
      <label class="f">Options, key and answer layout (JSON)<textarea id="eAns" rows="10" class="mono">${esc(json(answer))}</textarea></label>
      <label class="f">Answer as the student reads it<input type="text" id="eAt" value="${esc(q.answer_text || '')}"></label>
      <label class="f">Reasoning<textarea id="eRea" rows="5">${esc(q.reasoning || '')}</textarea></label>
      <label class="f">Why each wrong option is wrong (JSON: {"a": "…"} or a list)<textarea id="eWw" rows="4" class="mono">${esc(json(q.why_wrong || {}))}</textarea></label>
      <label class="f">Figures (JSON list of media paths)<textarea id="eImg" rows="2" class="mono">${esc(json(q.images || []))}</textarea></label>
      <label class="f">Source<input type="text" id="eSrc" value="${esc(q.source || '')}"></label>
      <fieldset style="border:0;padding:0"><legend class="small"><b>Held out of the exam</b></legend>${g.holds.map(h => `<label class="small" style="display:block"><input type="checkbox" data-hold value="${esc(h)}"${(q.exam_holds || []).includes(h) ? ' checked' : ''}> ${esc(h)}</label>`).join('')}
        <label class="small" style="display:block"><input type="checkbox" id="eTaster"${q.taster ? ' checked' : ''}> Taster question</label></fieldset>
      <label class="f">Note for the approver<input type="text" id="eNote" placeholder="What changed and why"></label>
      <div class="row" style="margin-top:10px"><button class="btn sec" id="eChk">Check</button><button class="btn" id="eSave">Save as draft</button>
        ${id && isAdmin() ? `<button class="btn sec" id="eRet">${q.status === 'retired' ? 'Bring back' : 'Retire'}</button>` : ''}</div>
      <div id="eRes"></div>`)}
    <div>${card(`<h3 style="margin-top:0">Preview</h3><div id="ePrev"></div>`)}
      ${id ? card(`<h3 style="margin-top:0">Versions</h3>${g.versions.length ? `<ul>${g.versions.map(v => `<li><button class="linkbtn" data-ver="${v.version}">Version ${v.version}</button> · ${dmyhm(v.savedAt)} · ${esc(v.by)} ${esc(v.note)}</li>`).join('')}</ul>` : '<p class="small muted">No earlier versions.</p>'}
        <h3>Drafts</h3>${g.drafts.length ? `<ul>${g.drafts.map(d => `<li><a href="#/staff/draft/${esc(d.id)}">${esc(d.status)}</a> · ${dmyhm(d.at)} · ${esc(d.by)} ${esc(d.note || '')}</li>`).join('')}</ul>` : '<p class="small muted">None.</p>'}`) : ''}</div>
    </div>`);
  const showPreview = p => { const h = $('#ePrev'); h.innerHTML = ''; if (p) h.appendChild(itemView(p, null, null, { readOnly: true })); };
  showPreview(g.preview);
  const collect = () => {
    const pj = (sel, what) => { try { return JSON.parse($(sel).value || 'null'); } catch { throw new Error(what + ' is not valid JSON.'); } };
    const ans = pj('#eAns', 'Options, key and answer layout');
    const d = { ...ans, type: $('#eType').value, outcome: $('#eOut').value, level: +$('#eLev').value, voyage_section: +$('#eVs').value, status: $('#eSt').value,
      subsection: $('#eSub').value, stem: $('#eStem').value, instruction: $('#eIns').value, answer_text: $('#eAt').value, reasoning: $('#eRea').value,
      why_wrong: pj('#eWw', 'Why each wrong option is wrong'), images: pj('#eImg', 'Figures'), source: $('#eSrc').value,
      exam_holds: [...document.querySelectorAll('[data-hold]:checked')].map(x => x.value) };
    if ($('#eTaster').checked || q.taster !== undefined) d.taster = $('#eTaster').checked;
    if (!d.exam_holds.length && q.exam_holds === undefined) delete d.exam_holds;
    return d;
  };
  const showCheck = c => { $('#eRes').innerHTML = `<div class="callout ${c.errors.length ? 'no' : c.keyMarksCorrect ? 'ok' : 'warn'}">
    ${c.errors.length ? `<b>Errors:</b> ${esc(c.errors.join(', '))}<br>` : '<b>No errors.</b> '}${c.keyMarksCorrect ? 'The key marks as correct.' : '<b>The key does not mark as correct.</b>'}<br>
    ${c.examEligible ? 'Would be in the exam pool.' : 'Would be out of the exam pool: ' + esc(c.exclusions.join('; '))}${c.warnings.length ? `<br><span class="small">Gaps: ${esc(c.warnings.join('; '))}</span>` : ''}</div>`; };
  $('#eChk').onclick = async () => { try { const r = await api('adminItemCheck', { id: id || undefined, section: q.syllabus_section, data: collect() }); showCheck(r.check); showPreview(r.preview); } catch (e) { toast(e.message); } };
  $('#eSave').onclick = async () => { try { const r = await api('draftSave', { kind: 'item', targetId: id || undefined, section: q.syllabus_section, data: collect(), note: $('#eNote').value }); showCheck(r.check); toast('Draft saved. An admin must approve it before it goes live.'); location.hash = '#/staff/draft/' + r.id; } catch (e) { toast(e.message); } };
  const rt = $('#eRet'); if (rt) rt.onclick = async () => { try { await api('adminItemRetire', { id, retire: q.status !== 'retired' }); toast('Done.'); staffItem(id); } catch (e) { toast(e.message); } };
  document.querySelectorAll('[data-ver]').forEach(b => b.onclick = async () => { try { const v = await api('adminVersionGet', { kind: 'item', id, version: +b.dataset.ver });
    const dl = dialog(`<h2>${esc(id)} version ${v.version}</h2><p class="small muted">Saved ${dmyhm(v.savedAt)} by ${esc(v.by)}</p><pre class="mono jsonview">${esc(JSON.stringify(v.data, null, 1))}</pre>
      <div class="row"><button class="btn sec" data-load>Load into the editor (as a new draft)</button><button class="btn sec" data-x>Close</button></div>`);
    dl.el.querySelector('[data-x]').onclick = dl.close;
    dl.el.querySelector('[data-load]').onclick = () => { const o = v.data; const ans = {}; ANSWER_FIELDS.forEach(k => { if (o[k] !== undefined) ans[k] = o[k]; });
      $('#eStem').value = o.stem || ''; $('#eRea').value = o.reasoning || ''; $('#eAns').value = JSON.stringify(ans, null, 1); $('#eWw').value = JSON.stringify(o.why_wrong || {}, null, 1);
      $('#eAt').value = o.answer_text || ''; $('#eIns').value = o.instruction || ''; $('#eNote').value = 'Restore version ' + v.version; dl.close(); toast('Loaded. Check it, then save as a draft.'); };
  } catch (e) { toast(e.message); } });
}

/* ---------- drafts ---------- */
async function staffDrafts() {
  const status = $('#dst') ? $('#dst').value : 'pending';
  const { drafts } = await api('adminDrafts', { status });
  sv(card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">Drafts</h2><select id="dst" aria-label="Status">${['pending', 'approved', 'rejected'].map(s => `<option${s === status ? ' selected' : ''}>${s}</option>`).join('')}</select></div>
    <div class="tbl"><table><thead><tr><th>Draft</th><th>For</th><th>By</th><th>Saved</th><th>Check</th><th>Note</th></tr></thead><tbody>${drafts.map(d => `
    <tr><td><a href="#/staff/draft/${esc(d.id)}">Open</a></td><td>${d.kind === 'item' ? (d.targetId ? 'Question ' + esc(d.targetId) : 'New question, section ' + d.section) : `Lesson ${esc(d.targetId)} (section ${d.section})`}</td>
    <td>${esc(d.by)}</td><td>${dmyhm(d.at)}</td><td>${d.check && d.check.errors && d.check.errors.length ? '<span class="pill no">errors</span>' : d.kind === 'item' && d.check && !d.check.keyMarksCorrect ? '<span class="pill warn">key</span>' : '<span class="pill ok">ok</span>'}</td><td>${esc(d.note || '')}</td></tr>`).join('') || '<tr><td colspan="6">None.</td></tr>'}</tbody></table></div>`));
  $('#dst').onchange = () => staffDrafts().catch(err);
}
async function staffDraft(id) {
  const r = await api('adminDraftGet', { id });
  const d = r.draft;
  let diff = '';
  if (d.kind === 'item') {
    const keys = [...new Set([...Object.keys(d.data), ...Object.keys(r.live || {})])].filter(k => !['exclusions', 'exam_eligible', 'version', 'record_date'].includes(k));
    const changed = keys.filter(k => JSON.stringify(d.data[k]) !== JSON.stringify((r.live || {})[k]));
    diff = `<div class="tbl"><table><thead><tr><th>Field</th><th>Live</th><th>Draft</th></tr></thead><tbody>${changed.map(k => `<tr><td>${esc(k)}</td><td class="small mono">${esc(JSON.stringify((r.live || {})[k] ?? ''))}</td><td class="small mono">${esc(JSON.stringify(d.data[k] ?? ''))}</td></tr>`).join('') || '<tr><td colspan="3">No changes.</td></tr>'}</tbody></table></div>`;
  } else {
    const ls = (r.live && r.live.screens) || [], ds = d.data.screens || [];
    const rows = []; for (let i = 0; i < Math.max(ls.length, ds.length); i++) if (JSON.stringify(ls[i]) !== JSON.stringify(ds[i])) rows.push(i);
    diff = `<p>${d.data.title !== (r.live || {}).title ? `Title: “${esc((r.live || {}).title)}” → “${esc(d.data.title)}”. ` : ''}${rows.length ? 'Changed screens: ' + rows.map(i => i + 1).join(', ') : 'No screen changes.'}</p>`;
  }
  sv(`<p><a href="#/staff/drafts">Drafts</a></p><h2>Draft: ${d.kind === 'item' ? (d.targetId ? 'question ' + esc(d.targetId) : 'new question, section ' + d.section) : 'lesson ' + esc(d.targetId)}</h2>
    <p class="small muted">${esc(d.status)} · by ${esc(d.by)} · ${dmyhm(d.at)}${d.note ? ' · “' + esc(d.note) + '”' : ''}${d.decidedBy ? ` · decided by ${esc(d.decidedBy)} ${dmyhm(d.decidedAt)}${d.comment ? ': ' + esc(d.comment) : ''}` : ''}</p>
    ${d.check ? `<div class="callout ${d.check.errors && d.check.errors.length ? 'no' : 'ok'}">${d.check.errors && d.check.errors.length ? 'Errors: ' + esc(d.check.errors.join(', ')) : 'No errors.'}${d.kind === 'item' ? (d.check.keyMarksCorrect ? ' The key marks as correct.' : ' <b>The key does not mark as correct.</b>') + (d.check.examEligible ? ' Would be in the exam pool.' : ' Would be out of the exam pool: ' + esc((d.check.exclusions || []).join('; '))) : ''}${(d.check.warnings || []).length ? '<br><span class="small">' + esc(d.check.warnings.join('; ')) + '</span>' : ''}</div>` : ''}
    <div class="grid">${card(`<h3 style="margin-top:0">What changes</h3>${diff}`)}${d.kind === 'item' ? card(`<h3 style="margin-top:0">Preview</h3><div id="dprev"></div>`) : ''}</div>
    ${d.status === 'pending' && isAdmin() ? card(`<h3 style="margin-top:0">Decision</h3><label class="f">Comment<input type="text" id="dcm"></label><div class="row" style="margin-top:8px"><button class="btn" id="dap">Approve and make live</button><button class="btn sec" id="drj">Reject</button></div>`)
      : d.status === 'pending' ? '<p class="small muted">An admin approves or rejects drafts.</p>' : ''}`);
  if (r.preview) $('#dprev').appendChild(itemView(r.preview, null, null, { readOnly: true }));
  const dec = async decision => { try { const x = await api('adminDraftDecide', { id, decision, comment: $('#dcm').value }); toast(decision === 'approve' ? 'Approved. Live within 30 seconds on every server.' : 'Rejected.');
    location.hash = decision === 'approve' && d.kind === 'item' ? '#/staff/item/' + encodeURIComponent(x.liveId) : '#/staff/drafts'; } catch (e) { toast(e.message); } };
  const ap = $('#dap'); if (ap) { ap.onclick = () => dec('approve'); $('#drj').onclick = () => dec('reject'); }
}

/* ---------- lesson editor ---------- */
async function staffLessons() {
  const r = await api('adminLessons');
  sv(`${r.seeded ? '' : `<div class="callout warn"><b>Read-only.</b> Load the content into the database under Settings before editing lessons.</div>`}
    ${r.sections.map(s => card(`<h3 style="margin-top:0">Section ${s.section}: ${esc(s.title)}</h3><ul>${s.lessons.map(l => `<li><a href="#/staff/lesson/${s.section}/${encodeURIComponent(l.id)}">${esc(l.title)}</a> <span class="small muted">${l.screens} screens</span></li>`).join('')}</ul>`)).join('')}`);
}
async function staffLesson(section, lessonId) {
  const g = await api('adminLessonGet', { section: +section, lessonId });
  const L = JSON.parse(JSON.stringify(g.lesson));
  const scs = L.screens && L.screens.length ? L.screens : null;
  sv(`<p><a href="#/staff/lessons">Lessons</a></p><h2>${esc(L.title)} <span class="small muted">section ${g.section} · ${esc(L.id)}</span></h2>
    <div class="grid">${card(`<h3 style="margin-top:0">Edit</h3>
      <label class="f">Title<input type="text" id="lTitle" value="${esc(L.title)}"></label>
      ${scs ? `<label class="f">Screen<select id="lScr">${scs.map((s, i) => `<option value="${i}">${i + 1}. ${esc(s.type)}: ${esc(s.heading || s.display_heading || '')}</option>`).join('')}</select></label>
        <label class="f">Screen content (JSON)<textarea id="lJson" rows="18" class="mono"></textarea></label>
        <p class="small muted">Screen types: ${g.screenTypes.join(', ')}. Block kinds: ${g.blockKinds.join(', ')}. Questions are referred to by id; edit them in the question bank.</p>`
      : `<label class="f">Pages (JSON)<textarea id="lJson" rows="18" class="mono">${esc(JSON.stringify(L.info, null, 1))}</textarea></label>`}
      <label class="f">Note for the approver<input type="text" id="lNote"></label>
      <div class="row" style="margin-top:8px">${scs ? '<button class="btn sec" id="lPrevBtn">Preview this screen</button>' : ''}<button class="btn" id="lSave">Save lesson as draft</button></div>`)}
      <div>${card(`<h3 style="margin-top:0">Preview</h3><div id="lPrev" class="lscreen"></div>`)}
      ${card(`<h3 style="margin-top:0">Versions</h3>${g.versions.length ? `<ul>${g.versions.map(v => `<li>Version ${v.version} · ${dmyhm(v.savedAt)} · ${esc(v.by)}</li>`).join('')}</ul>` : '<p class="small muted">No earlier versions.</p>'}
        <h3>Drafts</h3>${g.drafts.length ? `<ul>${g.drafts.map(d => `<li><a href="#/staff/draft/${esc(d.id)}">${esc(d.status)}</a> · ${dmyhm(d.at)} · ${esc(d.by)}</li>`).join('')}</ul>` : '<p class="small muted">None.</p>'}`)}</div></div>`);
  let cur = 0;
  const load = i => { cur = i; $('#lJson').value = JSON.stringify(scs[i], null, 1); };
  const keep = () => { if (scs) scs[cur] = JSON.parse($('#lJson').value); };
  if (scs) {
    load(0);
    $('#lScr').onchange = e => { try { keep(); load(+e.target.value); } catch { toast('Fix the JSON on this screen first.'); e.target.value = cur; } };
    $('#lPrevBtn').onclick = () => { try { keep(); const sc = scs[cur];
      lessonState = { key: 'preview', d: { section: g.section, lesson: L, items: {} }, screens: scs };
      $('#lPrev').innerHTML = screenHTML(lessonState.d, sc, cur) + (/"item"|"items"/.test(JSON.stringify(sc)) ? '<p class="small muted">Questions are not shown in the preview.</p>' : ''); } catch (e) { toast('The JSON is not valid: ' + e.message); } };
  }
  $('#lSave').onclick = async () => {
    try { keep(); L.title = $('#lTitle').value; if (!scs) L.info = JSON.parse($('#lJson').value); }
    catch (e) { toast('The JSON is not valid: ' + e.message); return; }
    try { const r = await api('draftSave', { kind: 'lesson', section: g.section, targetId: L.id, data: L, note: $('#lNote').value }); toast('Draft saved. An admin must approve it.'); location.hash = '#/staff/draft/' + r.id; }
    catch (e) { toast(e.message); }
  };
}

/* ---------- attempts, codes, settings ---------- */
async function staffAttempts() {
  const { attempts: list } = await api('adminAttempts');
  sv(card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">Latest mock exam attempts</h2><button class="btn sec" id="ax">Export to Excel</button></div>
    ${list.length ? `<div class="tbl"><table><thead><tr><th>Date</th><th>Student</th><th>Cohort</th><th>Score</th><th>Time used</th><th>Repeated questions</th><th></th></tr></thead><tbody>${list.map(a =>
    `<tr><td>${dmyhm(a.startedAt)}</td><td>${esc(a.email)}</td><td>${esc(a.cohort)}</td><td>${a.status === 'submitted' ? `${a.score} / 36 <span class="pill ${a.passed ? 'ok' : 'no'}">${a.passed ? 'Pass' : 'Not yet'}</span>` : 'In progress'}</td><td>${mins(a.timeUsedMs)}</td><td>${a.repeats}</td>
    <td>${a.status === 'submitted' ? `<button class="btn sec" data-id="${esc(a.attemptId)}">Review</button>` : ''}</td></tr>`).join('')}</tbody></table></div>` : '<p>No attempts yet.</p>'}`));
  document.querySelectorAll('[data-id]').forEach(b => b.onclick = async () => { try { renderResult(await api('adminAttemptReview', { attemptId: b.dataset.id }), true); window.scrollTo(0, 0); } catch (e) { toast(e.message); } });
  $('#ax').onclick = () => exportRows('attempts', { Attempts: list.map(a => ({ Date: dmyhm(a.startedAt), Student: a.email, Cohort: a.cohort, Status: a.status, Score: a.score, Passed: a.passed === null ? '' : a.passed ? 'yes' : 'no', 'Minutes used': a.timeUsedMs ? Math.round(a.timeUsedMs / 60000) : '', 'Repeated questions': a.repeats })) });
}
async function staffCodes() {
  const { codes } = await api('adminCodes');
  sv(`${card(`<h2>Generate codes</h2><div class="row">
      <label class="f">How many<input type="number" id="cn" value="10" min="1" max="200"></label>
      <label class="f">Uses per code<input type="number" id="cu" value="1" min="1" max="500"></label>
      <label class="f">Access (days)<input type="number" id="cd" value="90" min="1" max="730"></label>
      <label class="f">Redeem by (optional)<input type="date" id="cb"></label>
      <label class="f">Cohort<input type="text" id="cc" placeholder="OCT26"></label>
      <label class="f">Note<input type="text" id="cnote" placeholder="Batch or purpose"></label></div>
      <div class="row" style="margin-top:12px"><button class="btn" id="gen">Generate</button></div><div id="newc"></div>`)}
    ${card(`<div class="row" style="justify-content:space-between"><h2 style="margin:0">${codes.length} codes</h2><button class="btn sec" id="csv">Export to Excel</button></div>
      <div class="tbl"><table><thead><tr><th>Code</th><th>Used</th><th>Days</th><th>Redeem by</th><th>Cohort</th><th>Note</th><th>Created</th><th>Status</th><th></th></tr></thead><tbody>${codes.map(c =>
      `<tr><td><code>${esc(c.code)}</code></td><td>${c.uses} / ${c.maxUses}</td><td>${c.durationDays}</td><td>${dmy(c.redeemBy)}</td><td>${esc(c.cohort)}</td><td>${esc(c.note)}</td><td>${dmy(c.createdAt)}</td>
      <td>${c.revoked ? '<span class="pill no">Withdrawn</span>' : c.uses >= c.maxUses ? '<span class="pill">Used</span>' : c.redeemBy && c.redeemBy < Date.now() ? '<span class="pill warn">Expired</span>' : '<span class="pill ok">Active</span>'}</td>
      <td>${c.revoked ? '' : `<button class="btn sec" data-rv="${esc(c.code)}">Withdraw</button>`}</td></tr>`).join('')}</tbody></table></div>`)}`);
  $('#gen').onclick = async () => {
    const rb = $('#cb').value ? new Date($('#cb').value + 'T23:59:59').getTime() : null;
    try { const r = await api('adminCreateCodes', { count: +$('#cn').value, maxUses: +$('#cu').value, durationDays: +$('#cd').value, redeemBy: rb, cohort: $('#cc').value, note: $('#cnote').value });
      await staffCodes(); $('#newc').innerHTML = `<div class="callout ok"><b>${r.codes.length} new code${r.codes.length > 1 ? 's' : ''}:</b><p><code>${r.codes.map(esc).join('<br>')}</code></p></div>`; }
    catch (e) { toast(e.message); }
  };
  document.querySelectorAll('[data-rv]').forEach(b => b.onclick = async () => { try { await api('adminRevokeCode', { code: b.dataset.rv }); staffCodes(); } catch (e) { toast(e.message); } });
  $('#csv').onclick = () => exportRows('access-codes', { Codes: codes.map(c => ({ Code: c.code, Uses: c.uses, 'Max uses': c.maxUses, Days: c.durationDays, 'Redeem by': dmy(c.redeemBy), Cohort: c.cohort, Note: c.note,
    Created: dmy(c.createdAt), Withdrawn: c.revoked ? 'yes' : 'no', 'Redeemed by': (c.redemptions || []).map(r => r.email).join(' ') })) });
}
async function staffSettings() {
  const [s, p] = await Promise.all([api('adminSettingsGet'), api('adminPool')]);
  const st = s.settings;
  sv(`<div class="grid">
    ${card(`<h2>Settings</h2>
      <label class="f">Mock exam blueprint<select id="sBp">${s.blueprints.map(b => `<option${b === st.blueprint ? ' selected' : ''}>${esc(b)}</option>`).join('')}</select></label>
      <p class="small muted">mock-pattern: the pattern of mock papers 1–6 (navigation 17, stability 10, outcome 6a 9). brief-v4: every outcome once, 6a in every section, three flexible places.</p>
      <label class="f">Practice questions<select id="sPp"><option value="all"${st.practicePool === 'all' ? ' selected' : ''}>Whole approved bank (exam questions too)</option><option value="non-exam"${st.practicePool === 'non-exam' ? ' selected' : ''}>Only questions outside the exam pool</option></select></label>
      <p class="small muted">With the whole bank, mock exams still prefer questions a student has not practised.</p>
      <label class="f">Lessons without an access code<select id="sTl"><option value="first"${st.tasterLessons === 'first' ? ' selected' : ''}>Section 0 and the first lesson of each section</option><option value="none"${st.tasterLessons === 'none' ? ' selected' : ''}>Section 0 only</option></select></label>
      <label class="row" style="margin-top:8px"><input type="checkbox" id="sCo"${st.coachEnabled ? ' checked' : ''}> AI coaching</label>
      <p class="small muted">${s.coachKeyPresent ? 'An API key is installed.' : 'No API key is installed, so coaching stays off even if ticked. See DEPLOY.md, "Switching on AI coaching".'}</p>
      <div class="row"><button class="btn" id="sSave">Save settings</button></div>`)}
    ${card(`<h2>Content</h2>${s.contentSeeded ? `<p><span class="pill ok">In the database</span> version ${p.contentVersion}. Edits approved in the editors go live within 30 seconds.</p>`
      : `<p><span class="pill warn">From the deployed files</span> The bank and lessons are read-only until loaded into the database. Load them once, after the first deployment.</p><button class="btn" id="sSeed">Load content into the database</button>`}
      <h3>Question pool</h3><p>${p.pool} of ${p.items} bank questions are in the exam pool; ${p.taster} taster questions; ${p.lessonItems} lesson practice questions. ${p.capacity.papersWithoutRepeat} papers per student before a question repeats.</p>
      <ul class="small">${Object.entries(p.exclusions).map(([k, v]) => `<li>${esc(k)}: ${v}</li>`).join('')}</ul>
      <p class="small">${p.whyWrongMissing} bank questions have no per-option "why it is wrong" notes yet.</p>`)}</div>`);
  $('#sSave').onclick = async () => { try { await api('adminSettingsSet', { blueprint: $('#sBp').value, practicePool: $('#sPp').value, tasterLessons: $('#sTl').value, coachEnabled: $('#sCo').checked }); toast('Settings saved.'); } catch (e) { toast(e.message); } };
  const sd = $('#sSeed'); if (sd) sd.onclick = async () => { sd.disabled = true; sd.textContent = 'Loading… (about a minute)'; try { const r = await api('adminSeedContent'); toast(r.already ? 'Already loaded.' : `Loaded ${r.items} questions and ${r.lessons} lessons.`); staffSettings(); } catch (e) { toast(e.message); sd.disabled = false; } };
}
