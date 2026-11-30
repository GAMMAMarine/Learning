'use strict';
/* Every exam and taster item: drive the real controls to the key, capture what the page would send,
   and mark it with the server code. Also checks that a wrong answer driven through the page is marked wrong. */
const { chromium } = require('playwright');
const BASE = 'http://127.0.0.1:5055';
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext(); await ctx.route(/gstatic\.com/, r => r.abort());
  const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(BASE + '/'); await p.waitForFunction(() => window.__dap);
  const items = await (await fetch(BASE + '/dev/items')).json();
  const res = await p.evaluate(async items => {
    const out = { right: 0, fail: [], wrongOk: 0, wrongFail: [] };
    const click = el => el.dispatchEvent(new MouseEvent('click', { bubbles: true }));
    const setInp = (el, v) => { el.checked = v; el.dispatchEvent(new Event('change', { bubbles: true })); };
    const drive = (host, q, key) => {
      const t = q.type, el = host.firstChild;
      if (t === 'mc') setInp(el.querySelectorAll('.opt input')[key], true);
      else if (t === 'mr') key.forEach(i => setInp(el.querySelectorAll('.opt input')[i], true));
      else if (t === 'hs') [].concat(key).forEach(v => setInp([...el.querySelectorAll('.opt input')].find(i => i.value === String(v)), true));
      else if (t === 'tf_set') key.forEach((v, i) => setInp(el.querySelector(`input[data-i="${i}"][value="${v}"]`), true));
      else if (t === 'mp') Object.entries(key).forEach(([r, c]) => setInp(el.querySelector(`input[data-r="${r}"][value="${c}"]`), true));
      else if (t === 'ic') Object.entries(key).forEach(([g, v]) => { const s = el.querySelector(`select[data-gap="${g}"]`); s.value = v; s.dispatchEvent(new Event('change', { bubbles: true })); });
      else Object.entries(key).forEach(([slot, v]) => [].concat(v).forEach(tok => { click([...el.querySelectorAll('.chip')].find(c => c.dataset.v === tok)); click(el.querySelector(`.slot[data-slot="${slot}"]`)); }));
    };
    for (const it of items) {
      let resp = null; const host = document.createElement('div'); document.body.appendChild(host);
      try {
        host.appendChild(window.__dap.itemView(it.client, null, v => { resp = v; }));
        drive(host, it.client, it.key);
        const r = await (await fetch('/dev/mark', { method: 'POST', body: JSON.stringify({ id: it.id, response: resp }) })).json();
        if (r.ok) out.right++; else out.fail.push({ id: it.id, type: it.client.type, resp, key: it.key });
        // one wrong answer through the page: clear and choose a different first option where possible
        if (it.client.type === 'mc') {
          host.innerHTML = ''; let r2 = null; host.appendChild(window.__dap.itemView(it.client, null, v => { r2 = v; }));
          drive(host, it.client, (it.key + 1) % it.client.options.length);
          const w = await (await fetch('/dev/mark', { method: 'POST', body: JSON.stringify({ id: it.id, response: r2 }) })).json();
          if (!w.ok) out.wrongOk++; else out.wrongFail.push(it.id);
        }
      } catch (e) { out.fail.push({ id: it.id, err: e.message }); }
      host.remove();
    }
    return out;
  }, items);
  console.log(JSON.stringify({ items: items.length, right: res.right, fail: res.fail.slice(0, 10), nFail: res.fail.length, wrongMarkedWrong: res.wrongOk, wrongFail: res.wrongFail, pageErrors: errs.slice(0, 3) }, null, 1));
  await b.close();
})();
