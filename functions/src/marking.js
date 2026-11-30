'use strict';
/* Server-side marking. Runs only in Cloud Functions: answer keys never leave the server
   before an attempt is submitted. One mark per question, all-or-nothing.

   Response shapes sent by the client:
     mc      integer option index
     mr      array of option indices
     tf_set  array of true/false (null = unanswered)
     mp      { rowIndex: columnIndex }
     dd/ggm/igm  { slot: token }   (key_format "object_to_zone": { slot: [tokens] })
     ic      { gap: choice }
     hs      region label, or array of labels when the key is an array */

const norm = s => String(s == null ? '' : s).trim().toLowerCase();
const isObj = v => v && typeof v === 'object' && !Array.isArray(v);

function markable(q) {
  const t = q.type;
  if (['dd', 'ggm'].includes(t) && (q.needs_regions || !Array.isArray(q.positions) || !q.positions.length)) return false;
  if (t === 'hs' && (q.needs_regions || !Array.isArray(q.regions) || !q.regions.length)) return false;
  if (q.key === undefined || q.key === null) return false;
  return true;
}

function slotsOf(q) {
  if (q.type === 'igm') {
    const out = []; String(q.text_with_gaps || '').replace(/\[\s*([0-9A-Za-z]+)\s*\]/g, (m, g) => { out.push(String(g)); return m; });
    return out;
  }
  return (q.positions || []).map(String);
}

/* returns true / false; null when the item cannot be marked automatically */
function mark(q, r) {
  if (!markable(q)) return null;
  const t = q.type, k = q.key;
  if (r === undefined || r === null) return false;

  if (t === 'mc') return Number.isInteger(r) && r === k;

  if (t === 'mr') {
    if (!Array.isArray(r)) return false;
    const sel = [...new Set(r.filter(Number.isInteger))].sort((a, b) => a - b);
    const kk = [...k].sort((a, b) => a - b);
    return JSON.stringify(sel) === JSON.stringify(kk);
  }

  if (t === 'tf_set') {
    if (!Array.isArray(r)) return false;
    return k.every((v, i) => r[i] === true || r[i] === false ? r[i] === v : false);
  }

  if (t === 'mp') {
    if (!isObj(r)) return false;
    return Object.keys(k).length === (q.rows || []).length &&
      Object.entries(k).every(([row, col]) => r[row] !== undefined && r[row] !== null && String(r[row]) === String(col));
  }

  if (t === 'ic') {
    if (!isObj(r)) return false;
    return Object.entries(k).every(([gap, want]) => norm(r[gap]) === norm(want) && norm(want) !== '');
  }

  if (t === 'hs') {
    if (Array.isArray(k)) {
      if (!Array.isArray(r)) return false;
      const sel = [...new Set(r.map(norm))].sort(), kk = k.map(norm).sort();
      return JSON.stringify(sel) === JSON.stringify(kk);
    }
    return (typeof r === 'string' || typeof r === 'number') && norm(r) === norm(k);
  }

  if (t === 'dd' || t === 'ggm' || t === 'igm') {
    if (!isObj(r)) return false;
    const slots = slotsOf(q);
    if (q.key_format === 'object_to_zone') {
      const want = {};
      Object.entries(k).forEach(([o, z]) => { (want[String(z)] = want[String(z)] || []).push(norm(o)); });
      return slots.every(s => {
        const got = (Array.isArray(r[s]) ? r[s] : (r[s] ? [r[s]] : [])).map(norm).sort();
        return JSON.stringify(got) === JSON.stringify((want[s] || []).slice().sort());
      });
    }
    const val = {}; slots.forEach(s => { val[s] = norm(Array.isArray(r[s]) ? r[s][0] : r[s]); });
    const groups = q.interchangeable_gaps || q.interchangeable_positions;
    const inG = {};
    if (groups) groups.forEach(g => g.forEach(x => { inG[String(x)] = g.map(String); }));
    return slots.every(s => {
      if (inG[s]) {
        const g = inG[s];
        const got = g.map(x => val[x]).sort(), w = g.map(x => norm(k[x])).sort();
        return JSON.stringify(got) === JSON.stringify(w) && w.includes(val[s]);
      }
      return val[s] === norm(k[s]);
    });
  }
  return false;
}

/* The response that the key itself represents (used by tests and the import check). */
function keyResponse(q) {
  const t = q.type, k = q.key;
  if (t === 'mc') return k;
  if (t === 'mr' || t === 'tf_set') return [...k];
  if (t === 'mp' || t === 'ic') return { ...k };
  if (t === 'hs') return Array.isArray(k) ? k.map(String) : String(k);
  if (q.key_format === 'object_to_zone') {
    const z = {}; Object.entries(k).forEach(([o, s]) => { (z[String(s)] = z[String(s)] || []).push(o); }); return z;
  }
  return { ...k };
}

const L = i => String.fromCharCode(97 + i);

function keyText(q) {
  if (q.answer_text) return q.answer_text;
  return responseText(q, keyResponse(q));
}

/* Does an answer have the right shape for this question type? Anything else counts as not answered. */
function conforms(q, r) {
  if (r === undefined || r === null) return true;
  const t = q.type;
  if (t === 'mc') return Number.isInteger(r);
  if (t === 'mr') return Array.isArray(r) && r.every(Number.isInteger);
  if (t === 'tf_set') return Array.isArray(r) && r.every(v => v === true || v === false || v === null);
  if (t === 'hs') return typeof r === 'string' || typeof r === 'number' || (Array.isArray(r) && r.every(v => typeof v === 'string' || typeof v === 'number'));
  return isObj(r);
}
function responseText(q, r) {
  if (!conforms(q, r)) r = null;
  const t = q.type;
  if (r === undefined || r === null || (Array.isArray(r) && !r.length) || (isObj(r) && !Object.keys(r).length)) return 'Not answered';
  if (t === 'mc') return Number.isInteger(r) && q.options && q.options[r] !== undefined ? `${L(r)}. ${q.options[r]}` : 'Not answered';
  if (t === 'mr') return r.filter(i => q.options && q.options[i] !== undefined).sort((a, b) => a - b).map(i => `${L(i)}. ${q.options[i]}`).join('; ') || 'Not answered';
  if (t === 'tf_set') return (q.statements || []).map((s, i) => `(${i + 1}) ${r[i] === true ? 'True' : r[i] === false ? 'False' : '—'}`).join('  ');
  if (t === 'mp') return (q.rows || []).map((row, i) => `${row} → ${r[i] !== undefined && r[i] !== null && q.columns ? q.columns[+r[i]] : '—'}`).join('; ');
  if (t === 'hs') return Array.isArray(r) ? r.join(', ') : String(r);
  if (t === 'ic' || t === 'igm') return Object.entries(r).map(([g, v]) => `[${g}] ${v || '—'}`).join('; ');
  return Object.entries(r).map(([s, v]) => `${s} → ${Array.isArray(v) ? v.join(' + ') : v || '—'}`).join('; ');
}

/* Why the candidate's choice is wrong, from the item's per-option distractor notes. */
function whyWrongFor(q, r) {
  if (!conforms(q, r)) r = null;
  const w = q.why_wrong;
  if (!w || (Array.isArray(w) && !w.length) || (isObj(w) && !Object.keys(w).length)) return [];
  if (Array.isArray(w)) return w.map(String);
  const out = [];
  if ((q.type === 'mc' || q.type === 'mr') && r !== undefined && r !== null) {
    const chosen = q.type === 'mc' ? [r] : r;
    const k = q.type === 'mc' ? [q.key] : q.key;
    chosen.filter(i => Number.isInteger(i) && !k.includes(i)).forEach(i => { if (w[L(i)]) out.push(`${L(i)}. ${w[L(i)]}`); });
    if (q.type === 'mr') k.filter(i => !chosen.includes(i)).forEach(i => out.push(`${L(i)}. was also correct and had to be selected for the mark.`));
    if (out.length) return out;
  }
  if (q.type === 'hs' && r) {
    (Array.isArray(r) ? r : [r]).forEach(v => { if (w[v] && norm(v) !== norm(q.key)) out.push(`${v}: ${w[v]}`); });
    if (out.length) return out;
  }
  return Object.entries(w).map(([a, b]) => `${a}: ${b}`);
}

module.exports = { mark, markable, keyResponse, keyText, responseText, whyWrongFor, norm, conforms };
