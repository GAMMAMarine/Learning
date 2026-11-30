'use strict';
/* The student's progress page and My flags. */
const READY = { ready: ['ok', 'Ready'], nearly: ['warn', 'Nearly there'], not_yet: ['no', 'Not yet'], unknown: ['', 'Not enough data yet'] };
const FLAG_STATUS_NAMES = { new: 'New', in_review: 'In review', fixed: 'Fixed', no_change: 'No change needed' };

function trendSVG(mocks) {
  if (!mocks.length) return '<p class="small muted">No mock exams yet.</p>';
  const W = 560, H = 180, P = 30, n = mocks.length;
  const x = i => P + (n === 1 ? (W - 2 * P) / 2 : i * (W - 2 * P) / (n - 1)), y = v => H - P - v / 36 * (H - 2 * P);
  const pts = mocks.map((m, i) => `${x(i)},${y(m.score)}`).join(' ');
  return `<svg viewBox="0 0 ${W} ${H}" class="trend" role="img" aria-label="Mock exam scores over time">
    <line x1="${P}" x2="${W - P}" y1="${y(27)}" y2="${y(27)}" class="passline"/><text x="${P + 6}" y="${y(27) + 14}" text-anchor="start" class="tl">Pass mark 27</text>
    <line x1="${P}" x2="${P}" y1="${P / 2}" y2="${H - P}" class="axis"/><line x1="${P}" x2="${W - P}" y1="${H - P}" y2="${H - P}" class="axis"/>
    <text x="${P - 6}" y="${y(36) + 4}" text-anchor="end" class="tl">36</text><text x="${P - 6}" y="${y(0) + 4}" text-anchor="end" class="tl">0</text>
    <polyline points="${pts}" class="tline"/>${mocks.map((m, i) => `<circle cx="${x(i)}" cy="${y(m.score)}" r="5" class="${m.passed ? 'tp' : 'tf'}"><title>${dmy(m.startedAt)}: ${m.score}/36</title></circle>`).join('')}</svg>`;
}

ROUTES.progress = async function progressPage() {
  const p = await api('progressGet');
  const rd = READY[p.readiness.level];
  $('#main').innerHTML = `<h1>Your progress</h1>
    <div class="grid">
      ${card(`<h2>Readiness</h2><p><span class="pill ${rd[0]}">${rd[1]}</span></p><p>${esc(p.readiness.text)}</p>
        ${p.readiness.mockAverage !== null ? `<p class="small">Average of your last ${p.readiness.lastScores.length} mock${p.readiness.lastScores.length > 1 ? 's' : ''}: <b>${p.readiness.mockAverage}</b> (pass mark ${p.readiness.passMark})</p>` : ''}
        <details><summary class="small">How this is worked out</summary><p class="small muted">${esc(p.readiness.method)}</p></details>`)}
      ${card(`<h2>Time and streak</h2><div class="stat">${hm(p.totalTime)}</div><p>on the course · streak ${p.streak} day${p.streak === 1 ? '' : 's'} · ${p.answered} questions answered</p>
        ${p.badges.length ? `<p>${p.badges.map(b => `<span class="pill ok">${esc(b)}</span>`).join(' ')}</p>` : ''}`)}
    </div>
    ${card(`<h2>Mock exams</h2>${trendSVG(p.mocks)}${p.mocks.length ? `<p class="small">${p.mocks.map(m => `<a href="#/result/${esc(m.attemptId)}">${dmy(m.startedAt)}: ${m.score}</a>`).join(' · ')}</p>` : ''}`)}
    ${card(`<h2>Lessons by section</h2><div class="tbl"><table><thead><tr><th>Section</th><th>Lessons complete</th><th>Time</th><th style="width:30%"></th></tr></thead><tbody>${p.sections.map(s =>
      `<tr><td><a href="#/learn/${s.section}">${s.section}. ${esc(s.title)}</a></td><td>${s.done} / ${s.lessons}</td><td style="white-space:nowrap">${hm(s.time)}</td><td><div class="bar"><i style="width:${s.lessons ? Math.round(100 * s.done / s.lessons) : 0}%"></i></div></td></tr>`).join('')}</tbody></table></div>`)}
    <div class="grid">
      ${card(`<h2>Accuracy by outcome</h2>${p.byOutcome.length ? bars(p.byOutcome, 'Outcome') : '<p class="small muted">Answer some questions first.</p>'}
        ${p.weak.length ? `<p><b>Weak areas:</b> ${p.weak.map(esc).join(', ')}</p><a class="btn sec" href="#/practice/weak">Practise weak areas</a>` : ''}`)}
      ${card(`<h2>Accuracy by level</h2>${p.byLevel.length ? bars(p.byLevel, 'Level') : '<p class="small muted">Answer some questions first.</p>'}
        <h3>By question type</h3>${p.byType.length ? bars(p.byType.map(t => ({ ...t, label: TYPE_LABELS[t.key] || t.key })), 'Type') : ''}`)}
    </div>`;
};

ROUTES.flags = async function myFlagsPage() {
  const { flags } = await api('myFlags');
  const where = w => w.kind === 'screen' ? `Section ${w.section}, ${esc(w.lessonTitle || w.lessonId)}, screen ${w.screen + 1}`
    : w.kind === 'lesson' ? `Section ${w.section}, lesson ${esc(w.lessonTitle || w.lessonId)}` : w.kind === 'module' ? `Section ${w.section}`
      : w.kind === 'review' ? `Mock exam review, question ${w.n}` : w.kind === 'coach' ? 'A coach answer' : `A ${esc(w.ctx || 'practice')} question`;
  $('#main').innerHTML = `<h1>My flags</h1>${card(flags.length ? `<div class="tbl"><table><thead><tr><th>Sent</th><th>Where</th><th>Reason</th><th>Status</th><th>Reply</th></tr></thead><tbody>${flags.map(f =>
    `<tr><td>${dmy(f.createdAt)}</td><td>${where(f.where)}${f.comment ? `<br><span class="small muted">${esc(f.comment)}</span>` : ''}</td><td>${esc(f.reason)}</td>
     <td><span class="pill ${f.status === 'fixed' ? 'ok' : f.status === 'new' ? '' : 'warn'}">${FLAG_STATUS_NAMES[f.status] || esc(f.status)}</span></td><td>${esc(f.reply) || '<span class="small muted">—</span>'}</td></tr>`).join('')}</tbody></table></div>`
    : '<p>You have not flagged anything yet. Use "Flag for review" on any lesson screen, question or review.</p>')}`;
};
