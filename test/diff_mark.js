'use strict';
/* Differential test: the server marking must agree with the approved app's marking on every item. */
const { chromium } = require('playwright');
const items = require('../functions/data/items.json');
const { mark, keyResponse, markable } = require('../functions/src/marking.js');
const { randomResponse, nearMiss } = require('./gen.js');
(async () => {
  const cases = [];
  for (const q of items) { if (q.kind !== 'bank' || !markable(q)) continue;
    const rs = [keyResponse(q), nearMiss(q)]; for (let i = 0; i < 8; i++) rs.push(randomResponse(q));
    rs.forEach(r => cases.push({ id: q.id, sec: 's' + q.syllabus_section, r, server: mark(q, r) })); }
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForSelector('[data-les]');
  const res = await p.evaluate(async (cases) => {
    const { load, qHTML, mark } = window.__dapTest; const out = []; const by = {};
    for (const c of cases) {
      if (!by[c.sec]) { const d = await load(c.sec); by[c.sec] = Object.fromEntries(d.bank.map(q => [q.id, q])); }
      const q = by[c.sec][c.id]; const host = document.createElement('div'); host.innerHTML = qHTML(c.sec, q); document.body.appendChild(host);
      const el = host.firstChild, r = c.r, t = q.type;
      try {
        if (t === 'mc') { const i = el.querySelector(`input[value="${r}"]`); if (i) i.checked = true; }
        else if (t === 'mr') r.forEach(v => el.querySelector(`input[value="${v}"]`).checked = true);
        else if (t === 'tf_set') r.forEach((v, i) => { const x = el.querySelector(`input[name$="t${i}"][value="${v}"]`); if (x) x.checked = true; });
        else if (t === 'mp') Object.entries(r).forEach(([row, col]) => el.querySelector(`tr[data-i="${row}"] input[value="${col}"]`).checked = true);
        else if (q.key_format === 'object_to_zone') el.querySelectorAll('.slot').forEach(sl => sl.dataset.v = (r[sl.dataset.slot] || []).join('|'));
        else if (t === 'dd' || t === 'ggm' || t === 'igm') el.querySelectorAll('.slot').forEach(sl => sl.dataset.v = r[sl.dataset.slot] || '');
        else if (t === 'ic') el.querySelectorAll('select.dd').forEach(sl => { sl.value = r[sl.dataset.gap] || ''; });
        else if (t === 'hs') (Array.isArray(r) ? r : [r]).forEach(v => { const x = el.querySelector(`input[value="${v}"]`); if (x) x.checked = true; });
        out.push(mark(q, el));
      } catch (e) { out.push('ERR ' + e.message); }
      host.remove();
    }
    return out;
  }, cases);
  let agree = 0, dis = [];
  res.forEach((v, i) => { if (v === cases[i].server) agree++; else dis.push({ id: cases[i].id, r: cases[i].r, app: v, server: cases[i].server }); });
  const pos = cases.filter(c => c.server === true).length;
  console.log(JSON.stringify({ cases: cases.length, agree, serverTrue: pos, disagreements: dis.slice(0, 15), nDis: dis.length }, null, 1));
  await b.close();
})();
