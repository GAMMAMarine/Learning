'use strict';
/* The question record: what every question must carry (see docs/QUESTION_RECORD.md). */

const TYPES = ['mc', 'mr', 'tf_set', 'dd', 'ggm', 'mp', 'igm', 'hs', 'ic'];
const TYPE_NAMES = {
  mc: 'Multiple choice', mr: 'Multiple response', tf_set: 'True/False set', dd: 'Drag and drop',
  ggm: 'Graphic gap match', mp: 'Matching', igm: 'Inline gap match', hs: 'Hotspot', ic: 'Inline choice'
};
const OUTCOMES = ['1a', '1b', '1c', '1d', '1e', '2a', '2b', '3a', '3b', '3c', '3d', '4a', '5a', '5b', '5c', '5d', '6a',
  '7a', '7b', '7c', '7d', '8a', '8b', '8c', '8d', '8e', '8f', '8g', '8h', '8i', '9a'];
const STATUSES = ['draft', 'checked', 'approved', 'retired'];
const LEVELS = { 1: 'Foundation', 2: 'Exam standard', 3: 'Advanced' };

/* Returns { errors: [...], warnings: [...] }. Errors stop an item being served; warnings are
   gaps to close before the item meets the full record standard. */
function validate(q) {
  const e = [], w = [];
  const has = v => v !== undefined && v !== null && !(typeof v === 'string' && !v.trim());
  const lessonItem = q.kind === 'lesson';
  if (!(lessonItem ? /^S[1-9]-(NX-[0-9.]+|ST-Q[0-9]+)$/ : /^S[1-9]-Q\d+$/).test(q.id || '')) e.push('id');
  if (!OUTCOMES.includes(q.outcome)) e.push('outcome');
  if (!lessonItem && ![1, 2, 3].includes(q.voyage_section)) e.push('voyage_section');
  if (!TYPES.includes(q.type)) e.push('type');
  if (!lessonItem && ![1, 2, 3].includes(q.level)) e.push('level');
  if (!has(q.stem)) e.push('stem');
  if (!has(q.key)) e.push('key');
  if (!has(q.reasoning)) e.push('reasoning');
  if (!STATUSES.includes(q.status)) e.push('status');
  const t = q.type;
  if (t === 'mc' || t === 'mr') {
    const n = (q.options || []).length;
    if (n < 2) e.push('options');
    else if (n < 4 || n > 8) w.push(`options: ${n} (standard 4–7, maximum 8)`);
    if (t === 'mc' && !(Number.isInteger(q.key) && q.key >= 0 && q.key < n)) e.push('key out of range');
    if (t === 'mr' && !(Array.isArray(q.key) && q.key.length && q.key.every(k => Number.isInteger(k) && k >= 0 && k < n))) e.push('key out of range');
  }
  if (t === 'tf_set') {
    if (!Array.isArray(q.statements) || q.statements.length < 2) e.push('statements');
    else if (!Array.isArray(q.key) || q.key.length !== q.statements.length) e.push('key length');
    if ((q.statements || []).length < 4) w.push('True/False set has fewer than 4 statements');
  }
  if (t === 'mp' && (!Array.isArray(q.rows) || !Array.isArray(q.columns))) e.push('rows/columns');
  if ((t === 'dd' || t === 'ggm') && !Array.isArray(q.objects)) e.push('objects');
  if (t === 'igm' && (!has(q.text_with_gaps) || !Array.isArray(q.tokens))) e.push('text_with_gaps/tokens');
  if (t === 'ic' && (!has(q.text_with_gaps) || !Array.isArray(q.dropdowns))) e.push('text_with_gaps/dropdowns');
  // full-record standard
  const ww = q.why_wrong;
  const whyOk = ww && (Array.isArray(ww) ? ww.length : Object.keys(ww).length);
  if (!whyOk) w.push('why_wrong: no per-option distractor notes (reasoning used instead)');
  if (!has(q.source)) w.push('source');
  if (!has(q.author) || !has(q.checker)) w.push('author/checker');
  return { errors: e, warnings: w };
}

module.exports = { validate, TYPES, TYPE_NAMES, OUTCOMES, STATUSES, LEVELS };
