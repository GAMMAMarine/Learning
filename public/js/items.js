'use strict';
/* ---------- question rendering (shared by taster, exam and review) ---------- */
function itemView(q, resp, onChange, opts = {}) {
  const el = document.createElement('div'); el.className = 'q';
  const ro = !!opts.readOnly;
  /* Exam layout (opts.split): as on the assessment platform, the figure sits in its own pane on the left with + and −
     zoom buttons, and the question (title, stem, options) in a pane on the right. Without a figure the question
     pane takes the full width. */
  const split = !!opts.split, imgs = q.images || [];
  const figs = imgs.map(src => split
    ? `<div class="rfig"><div class="rzoom"><button type="button" data-rz="in" aria-label="Zoom in">+</button><button type="button" data-rz="out" aria-label="Zoom out">−</button><button type="button" data-rz="full" aria-label="Open the figure full screen" title="Full screen">⤢</button></div><div class="rscroll"><img src="${esc(src)}" alt="Figure for this question" loading="lazy" data-s="1"></div></div>`
    : `<figure><img src="${esc(src)}" alt="Figure for this question" loading="lazy"><figcaption>Select the figure to enlarge it</figcaption></figure>`).join('');
  let h = (split && opts.title ? `<div class="qhead"><h2>${esc(opts.title)}</h2><span class="qtools"></span></div>` : '') + `<p class="stem">${esc(q.stem)}</p>`;
  if (!split) h += figs;
  if (q.instruction) h += `<p class="inst">${esc(q.instruction)}</p>`;
  const t = q.type, nm = 'q' + Math.random().toString(36).slice(2);
  if (t === 'mc' || t === 'mr') {
    const multi = t === 'mr';
    if (!q.instruction) h += `<p class="inst">${multi ? 'Select one or more alternatives.' : 'Select one alternative.'}</p>`;
    h += `<div class="opts" role="${multi ? 'group' : 'radiogroup'}">` + (q.options || []).map((o, i) => {
      const on = multi ? Array.isArray(resp) && resp.includes(i) : resp === i;
      return `<label class="opt${on ? ' sel' : ''}"><input type="${multi ? 'checkbox' : 'radio'}" name="${nm}" value="${i}"${on ? ' checked' : ''}${ro ? ' disabled' : ''}><span class="l">${L(i)}.</span><span>${esc(o)}</span></label>`;
    }).join('') + '</div>';
  } else if (t === 'hs') {
    const multi = !!q.multi_select;
    h += `<p class="inst">${multi ? 'Select every numbered object you would click.' : 'Select the numbered object you would click.'}</p><div class="opts">` + (q.regions || []).map(r => {
      const v = String(r), on = multi ? Array.isArray(resp) && resp.includes(v) : resp === v;
      return `<label class="opt${on ? ' sel' : ''}"><input type="${multi ? 'checkbox' : 'radio'}" name="${nm}" value="${esc(v)}"${on ? ' checked' : ''}${ro ? ' disabled' : ''}><span>${esc(v)}</span></label>`;
    }).join('') + '</div>';
  } else if (t === 'tf_set') {
    h += (q.statements || []).map((s, i) => {
      const v = Array.isArray(resp) ? resp[i] : null;
      return `<div class="tf"><span>${i + 1}. ${esc(s)}</span><span class="ch"><label><input type="radio" name="${nm}${i}" data-i="${i}" value="true"${v === true ? ' checked' : ''}${ro ? ' disabled' : ''}> True</label><label><input type="radio" name="${nm}${i}" data-i="${i}" value="false"${v === false ? ' checked' : ''}${ro ? ' disabled' : ''}> False</label></span></div>`;
    }).join('');
  } else if (t === 'mp') {
    const r = resp || {};
    h += `<div class="tbl mp"><table><thead><tr><th></th>${(q.columns || []).map((c, j) => `<th>${String.fromCharCode(65 + j)}</th>`).join('')}</tr></thead><tbody>${(q.rows || []).map((row, i) =>
      `<tr><td>${i + 1}. ${esc(row)}</td>${(q.columns || []).map((c, j) => `<td><input type="radio" name="${nm}${i}" data-r="${i}" value="${j}" aria-label="Row ${i + 1}, column ${String.fromCharCode(65 + j)}"${String(r[i]) === String(j) ? ' checked' : ''}${ro ? ' disabled' : ''}></td>`).join('')}</tr>`).join('')}</tbody></table></div>
      <ol type="A">${(q.columns || []).map(c => `<li>${esc(c)}</li>`).join('')}</ol>`;
  } else if (t === 'ic') {
    const r = resp || {}, dd = {}; (q.dropdowns || []).forEach(d => { dd[String(d.gap)] = d.choices; });
    h += `<div class="gaptext">${gapify(q.text_with_gaps, g => `<select data-gap="${esc(g)}" aria-label="Gap ${esc(g)}"${ro ? ' disabled' : ''}><option value="">Select…</option>${(dd[g] || []).map(c => `<option${r[g] === c ? ' selected' : ''}>${esc(c)}</option>`).join('')}</select>`)}</div>`;
  } else if (t === 'dd' || t === 'ggm' || t === 'igm') {
    const r = resp || {}, tokens = t === 'igm' ? q.tokens : q.objects, multi = !!q.multi_per_slot;
    const reuse = true; // as in the approved course app: a token may be placed in more than one place
    const shown = v => Array.isArray(v) ? v.join(' + ') : (v || '');
    h += `<p class="inst">Drag ${t === 'igm' ? 'a word' : 'an object'}, or tap it and then tap the place. Tap a filled place to clear it. ${t === 'igm' ? 'A word' : 'An object'} can be placed more than once.${multi ? ' A position may take more than one object.' : ''}</p>
      <div class="chips" data-pool>${(tokens || []).map(o => `<span class="chip" tabindex="0" role="button" draggable="${!ro}" data-v="${esc(o)}">${esc(o)}</span>`).join('')}</div>`;
    if (t === 'igm') h += `<div class="gaptext">${gapify(q.text_with_gaps, g => `<span class="slot${r[g] ? ' filled' : ''}" data-slot="${esc(g)}" tabindex="0" role="button" aria-label="Gap ${esc(g)}">${esc(shown(r[g])) || '&nbsp;'}</span>`)}</div>`;
    else h += `<div class="slots">${(q.positions || []).map((p, i) => `<label><span class="num">${esc((q.position_labels || [])[i] || p)}</span><span class="slot${r[p] && (r[p].length || r[p]) ? ' filled' : ''}" data-slot="${esc(p)}" tabindex="0" role="button" aria-label="Position ${esc(p)}">${esc(shown(r[p])) || '&nbsp;'}</span></label>`).join('')}</div>`;
    el.dataset.reuse = reuse ? '1' : '';
  }
  if (split) {
    el.className = 'q split' + (imgs.length ? ' hasfig' : '');
    el.innerHTML = (imgs.length ? `<div class="rpane" aria-label="Figure">${figs}</div>` : '') + `<div class="qpane">${h}</div>`;
    el.querySelectorAll('.rfig').forEach(fg => {
      const img = fg.querySelector('img');
      const set = k => { const v = Math.min(6, Math.max(1, (+img.dataset.s || 1) * k)); img.dataset.s = v; img.style.width = (v * 100) + '%'; img.style.maxWidth = 'none'; };
      fg.querySelector('[data-rz="in"]').onclick = () => set(1.4);
      fg.querySelector('[data-rz="out"]').onclick = () => set(1 / 1.4);
      fg.querySelector('[data-rz="full"]').onclick = () => zoom(img.src, img.alt);
    });
  } else el.innerHTML = h;
  el.querySelectorAll('figure img').forEach(img => img.onclick = () => zoom(img.src, img.alt));
  if (ro) return el;
  // wiring
  const emit = v => { onChange && onChange(v); };
  if (t === 'mc' || t === 'mr' || t === 'hs') {
    el.querySelectorAll('input').forEach(inp => inp.onchange = () => {
      el.querySelectorAll('.opt').forEach(o => o.classList.toggle('sel', o.querySelector('input').checked));
      const vals = [...el.querySelectorAll('input:checked')].map(i => i.value);
      if (t === 'mc') emit(vals.length ? +vals[0] : null);
      else if (t === 'mr') emit(vals.map(Number));
      else emit(q.multi_select ? vals : (vals[0] ?? null));
    });
  } else if (t === 'tf_set') {
    el.querySelectorAll('input').forEach(inp => inp.onchange = () => {
      const out = (q.statements || []).map((s, i) => { const c = el.querySelector(`input[data-i="${i}"]:checked`); return c ? c.value === 'true' : null; });
      emit(out);
    });
  } else if (t === 'mp') {
    el.querySelectorAll('input').forEach(inp => inp.onchange = () => {
      const out = {}; el.querySelectorAll('input:checked').forEach(c => { out[c.dataset.r] = c.value; }); emit(out);
    });
  } else if (t === 'ic') {
    el.querySelectorAll('select').forEach(s => s.onchange = () => { const out = {}; el.querySelectorAll('select').forEach(x => { if (x.value) out[x.dataset.gap] = x.value; }); emit(out); });
  } else if (t === 'dd' || t === 'ggm' || t === 'igm') wireDrag(el, q, resp, emit);
  return el;
}
function gapify(text, fn) { return esc(text || '').replace(/\[\s*([0-9A-Za-z]+)\s*\]/g, (m, g) => fn(g)); }

function wireDrag(el, q, resp, emit) {
  const multi = !!q.multi_per_slot, reuse = el.dataset.reuse === '1';
  const val = {}; Object.entries(resp || {}).forEach(([k, v]) => { val[k] = multi ? (Array.isArray(v) ? v.slice() : (v ? [v] : [])) : v; });
  let picked = null;
  const paint = () => {
    el.querySelectorAll('.slot').forEach(s => {
      const v = val[s.dataset.slot]; const txt = Array.isArray(v) ? v.join(' + ') : (v || '');
      s.textContent = txt || ' '; s.classList.toggle('filled', !!txt);
    });
    const used = new Set(Object.values(val).flat().filter(Boolean));
    el.querySelectorAll('.chip').forEach(c => { c.classList.toggle('used', !reuse && used.has(c.dataset.v)); c.classList.toggle('sel', c.dataset.v === picked); });
  };
  const out = () => { const o = {}; Object.entries(val).forEach(([k, v]) => { if (multi ? v && v.length : v) o[k] = v; }); emit(o); };
  const put = (slot, v) => {
    if (!reuse) Object.keys(val).forEach(k => { if (val[k] === v) delete val[k]; });
    if (multi) { val[slot] = val[slot] || []; if (!val[slot].includes(v)) val[slot].push(v); }
    else val[slot] = v;
    paint(); out();
  };
  el.querySelectorAll('.chip').forEach(c => {
    c.addEventListener('dragstart', e => { e.dataTransfer.setData('text/plain', c.dataset.v); });
    const pick = () => { picked = picked === c.dataset.v ? null : c.dataset.v; paint(); };
    c.addEventListener('click', pick);
    c.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pick(); } });
  });
  el.querySelectorAll('.slot').forEach(s => {
    s.addEventListener('dragover', e => e.preventDefault());
    s.addEventListener('drop', e => { e.preventDefault(); const v = e.dataTransfer.getData('text/plain'); if (v) put(s.dataset.slot, v); });
    const act = () => {
      if (picked) { const v = picked; picked = null; put(s.dataset.slot, v); }
      else if (val[s.dataset.slot]) { delete val[s.dataset.slot]; paint(); out(); }
    };
    s.addEventListener('click', act);
    s.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); act(); } });
  });
  paint();
}
/* Figure viewer: zoom with the wheel, pinch or buttons; drag to move. */
function zoom(src, alt) {
  const z = document.createElement('div'); z.className = 'zoom2'; z.setAttribute('role', 'dialog'); z.setAttribute('aria-label', 'Figure viewer');
  z.innerHTML = `<div class="zbar"><button data-z="out" aria-label="Zoom out">−</button><span data-zl>100%</span><button data-z="in" aria-label="Zoom in">+</button><button data-z="fit">Fit</button><button data-z="x">Close</button></div><div class="zstage"><img src="${esc(src)}" alt="${esc(alt || 'Figure')}" draggable="false"></div><p class="zhint">Scroll or pinch to zoom · drag to move · double-tap to zoom in</p>`;
  document.body.appendChild(z); document.body.style.overflow = 'hidden';
  const stage = z.querySelector('.zstage'), im = z.querySelector('img'), lbl = z.querySelector('[data-zl]');
  let s = 1, x = 0, y = 0, base = 1;
  const apply = () => { im.style.width = (im.naturalWidth || 1600) * base + 'px'; im.style.transform = `translate(${x}px,${y}px) scale(${s})`; lbl.textContent = Math.round(s * 100) + '%'; };
  const fit = () => { const W = stage.clientWidth, H = stage.clientHeight, nw = im.naturalWidth || 1600, nh = im.naturalHeight || 1000; base = Math.min(W / nw, H / nh); s = 1; x = (W - nw * base) / 2; y = (H - nh * base) / 2; apply(); };
  const zoomAt = (f, cx, cy) => { const ns = Math.min(12, Math.max(1, s * f)), k = ns / s; x = cx - (cx - x) * k; y = cy - (cy - y) * k; s = ns; if (s === 1) fit(); else apply(); };
  if (im.complete && im.naturalWidth) fit(); else im.onload = fit;
  stage.addEventListener('wheel', e => { e.preventDefault(); const r = stage.getBoundingClientRect(); zoomAt(e.deltaY < 0 ? 1.2 : 1 / 1.2, e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  const pts = new Map(); let last = null, pinch = null;
  stage.addEventListener('pointerdown', e => { stage.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); last = { x: e.clientX, y: e.clientY }; if (pts.size === 2) { const [p1, p2] = [...pts.values()]; pinch = { d: Math.hypot(p1.x - p2.x, p1.y - p2.y) }; } });
  stage.addEventListener('pointermove', e => {
    if (!pts.has(e.pointerId)) return; pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pts.size === 2 && pinch) { const [p1, p2] = [...pts.values()]; const nd = Math.hypot(p1.x - p2.x, p1.y - p2.y); const r = stage.getBoundingClientRect(); zoomAt(nd / pinch.d, (p1.x + p2.x) / 2 - r.left, (p1.y + p2.y) / 2 - r.top); pinch.d = nd; }
    else if (pts.size === 1 && last) { x += e.clientX - last.x; y += e.clientY - last.y; last = { x: e.clientX, y: e.clientY }; apply(); }
  });
  const up = e => { pts.delete(e.pointerId); if (pts.size < 2) pinch = null; last = pts.size ? [...pts.values()][0] : null; };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
  stage.addEventListener('dblclick', e => { const r = stage.getBoundingClientRect(); zoomAt(s >= 4 ? 1 / s : 2, e.clientX - r.left, e.clientY - r.top); });
  const close = () => { z.remove(); document.body.style.overflow = ''; document.removeEventListener('keydown', kd); };
  const kd = e => { if (e.key === 'Escape') close(); if (e.key === '+' || e.key === '=') zoomAt(1.25, stage.clientWidth / 2, stage.clientHeight / 2); if (e.key === '-') zoomAt(0.8, stage.clientWidth / 2, stage.clientHeight / 2); };
  document.addEventListener('keydown', kd);
  z.querySelector('.zbar').onclick = e => { const b = e.target.closest('[data-z]'); if (!b) return; const c = [stage.clientWidth / 2, stage.clientHeight / 2];
    if (b.dataset.z === 'x') close(); else if (b.dataset.z === 'in') zoomAt(1.5, ...c); else if (b.dataset.z === 'out') zoomAt(1 / 1.5, ...c); else fit(); };
  z.querySelector('[data-z=x]').focus();
}
function feedbackHTML(r) {
  return `<div class="callout ${r.correct ? 'ok' : 'no'}"><b>${r.correct ? 'Correct.' : 'Not quite.'}</b> Answer: ${esc(r.key)}
    ${r.reasoning ? `<p class="why">${esc(r.reasoning)}</p>` : ''}
    ${(r.whyWrong || []).length ? `<p><b>Why your answer is wrong</b></p><ul>${r.whyWrong.map(w => `<li>${esc(w)}</li>`).join('')}</ul>` : ''}
    ${(r.reasoningImages || []).map(s => `<figure><img src="${esc(s)}" alt="Answer figure"></figure>`).join('')}</div>`;
}

/* ---------- feedback, flags and the coach ---------- */
const FLAG_REASONS = ['Possible error in content or answer', 'Unclear wording', 'Image or diagram problem', 'Too difficult or not covered in the lesson', 'Technical problem'];
function dialog(html) {
  const d = document.createElement('div'); d.className = 'dlg'; d.setAttribute('role', 'dialog'); d.setAttribute('aria-modal', 'true');
  d.innerHTML = `<div class="card dlgcard">${html}</div>`;
  document.body.appendChild(d);
  const close = () => { d.remove(); document.removeEventListener('keydown', kd); };
  const kd = e => { if (e.key === 'Escape') close(); };
  document.addEventListener('keydown', kd);
  d.addEventListener('click', e => { if (e.target === d) close(); });
  const f = d.querySelector('input,textarea,button'); if (f) f.focus();
  return { el: d, close };
}
function openFlag(where) {
  const dl = dialog(`<h2>Flag for review</h2><p class="small muted">Tell us what is wrong. A lecturer will check it and reply under My flags.</p>
    <fieldset class="opts" style="border:0;padding:0">${FLAG_REASONS.map((r, i) => `<label class="opt"><input type="radio" name="fr" value="${esc(r)}"${i === 0 ? ' checked' : ''}><span>${esc(r)}</span></label>`).join('')}</fieldset>
    <label class="f" style="margin-top:10px">Comment (optional)<textarea id="fc" maxlength="2000" placeholder="What did you notice?"></textarea></label>
    <div class="row" style="margin-top:10px"><button class="btn" id="fs">Send</button><button class="btn sec" id="fx">Cancel</button></div>`);
  dl.el.querySelector('#fx').onclick = dl.close;
  dl.el.querySelector('#fs').onclick = async () => {
    const reason = dl.el.querySelector('input[name=fr]:checked').value;
    try { await api('flagCreate', { where, reason, comment: dl.el.querySelector('#fc').value }); dl.close(); toast('Thank you. Your flag has been sent.'); }
    catch (e) { toast(e.message); }
  };
}
function flagBtn(where, label = 'Flag for review') {
  const b = document.createElement('button'); b.className = 'linkbtn'; b.type = 'button'; b.textContent = '⚑ ' + label;
  b.onclick = () => openFlag(where); return b;
}
function thumbs(where, current) {
  const w = document.createElement('span'); w.className = 'thumbs';
  w.innerHTML = `<span class="small muted">Was this screen helpful?</span><button type="button" data-t="up" aria-label="Helpful" aria-pressed="${current === 'up'}">👍</button><button type="button" data-t="down" aria-label="Not helpful" aria-pressed="${current === 'down'}">👎</button>`;
  w.querySelectorAll('button').forEach(b => b.onclick = async () => {
    const on = b.getAttribute('aria-pressed') !== 'true';
    try { await api('feedbackSend', { where, thumbs: on ? b.dataset.t : null }); w.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', on && x === b ? 'true' : 'false')); }
    catch (e) { toast(e.message); }
  });
  return w;
}
function ratingBox(where, title) {
  const w = document.createElement('div'); w.className = 'card rate';
  w.innerHTML = `<h3 style="margin-top:0">${esc(title)}</h3><div class="row stars" role="radiogroup" aria-label="Rating">${[1, 2, 3, 4, 5].map(n => `<button type="button" data-r="${n}" aria-label="${n} out of 5">★</button>`).join('')}</div>
    <label class="f" style="margin-top:8px">Comment (optional)<textarea maxlength="1000" rows="2"></textarea></label><div class="row"><button type="button" class="btn sec" data-send>Send rating</button></div>`;
  let r = 0;
  w.querySelectorAll('[data-r]').forEach(b => b.onclick = () => { r = +b.dataset.r; w.querySelectorAll('[data-r]').forEach(x => x.classList.toggle('on', +x.dataset.r <= r)); });
  w.querySelector('[data-send]').onclick = async () => {
    if (!r) { toast('Choose 1 to 5 stars.'); return; }
    try { await api('feedbackSend', { where, rating: r, comment: w.querySelector('textarea').value }); w.innerHTML = '<p>Thank you for your rating.</p>'; } catch (e) { toast(e.message); }
  };
  return w;
}
/* The coach panel appears only when an admin has switched AI coaching on. */
function coachPanel(where) {
  if (!state.me.features || !state.me.features.coach) return null;
  const w = document.createElement('details'); w.className = 'coach';
  w.innerHTML = `<summary>Ask the coach about this</summary><p class="small muted">The coach answers only from the course's approved lessons and questions. If it is unsure it will tell you to ask your lecturer.</p>
    <textarea maxlength="1000" rows="2" placeholder="Type your question"></textarea><div class="row"><button type="button" class="btn sec">Ask</button></div><div data-a></div>`;
  w.querySelector('button').onclick = async () => {
    const out = w.querySelector('[data-a]'); out.textContent = 'Thinking…';
    try {
      const r = await api('coachAsk', { where, question: w.querySelector('textarea').value });
      if (!r.enabled) { out.textContent = r.message; return; }
      out.innerHTML = `<div class="callout"><p class="why">${esc(r.answer)}</p></div>`;
      out.appendChild(flagBtn({ kind: 'coach', logId: r.logId }, 'Flag this answer'));
    } catch (e) { out.textContent = e.message; }
  };
  return w;
}
function feedbackEl(r, flagWhere) {
  const d = document.createElement('div'); d.innerHTML = feedbackHTML(r);
  if (flagWhere) { const row = document.createElement('div'); row.className = 'row'; row.appendChild(flagBtn(flagWhere)); d.appendChild(row); }
  return d;
}
