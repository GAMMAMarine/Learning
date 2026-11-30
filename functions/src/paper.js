'use strict';
/* Builds a 36-question paper to the DAP pattern: three sections of 12
   (1 before the vessel sails, 2 during the voyage, 3 arrival in port), one mark each.

   Blueprint "mock-pattern" (default) is the slot plan used for mock papers 1–6:
   navigation 17, stability 10, operations (6a) 9. Where a slot lists several outcomes,
   one is chosen at random; slots sharing a group never pick the same outcome.
   Blueprint "brief-v4" covers all 31 outcomes once, 6a in every section, plus three
   flexible places in section 3 (Master Brief v4, section 8). */

const crypto = require('crypto');

const BLUEPRINTS = {
  'mock-pattern': [
    // section 1: before the vessel sails
    [1, ['1a']], [1, ['1b']], [1, ['1d']], [1, ['1d']], [1, ['2b']], [1, ['6a']],
    [1, ['7b', '7c', '7d'], 'g7'], [1, ['7b', '7c', '7d'], 'g7'], [1, ['8b']], [1, ['8d']], [1, ['8f']], [1, ['9a']],
    // section 2: during the voyage
    [2, ['1c']], [2, ['2a']], [2, ['3c']], [2, ['3d']], [2, ['3a', '3b']], [2, ['4a']], [2, ['4a']],
    [2, ['6a']], [2, ['6a']], [2, ['6a']], [2, ['8a', '8c', '8g', '8h'], 'g8'], [2, ['8a', '8c', '8g', '8h'], 'g8'],
    // section 3: arrival in port
    [3, ['1e']], [3, ['5a']], [3, ['5b']], [3, ['5c']], [3, ['5d']],
    [3, ['6a']], [3, ['6a']], [3, ['6a']], [3, ['6a']], [3, ['6a']], [3, ['7a']], [3, ['8e', '8i']]
  ],
  'brief-v4': [
    [1, ['1a']], [1, ['1b']], [1, ['1d']], [1, ['2b']], [1, ['6a']], [1, ['7b']], [1, ['7c']], [1, ['7d']],
    [1, ['8b']], [1, ['8d']], [1, ['8f']], [1, ['9a']],
    [2, ['1c']], [2, ['2a']], [2, ['3a']], [2, ['3b']], [2, ['3c']], [2, ['3d']], [2, ['4a']], [2, ['6a']],
    [2, ['8a']], [2, ['8c']], [2, ['8g']], [2, ['8h']],
    [3, ['1e']], [3, ['5a']], [3, ['5b']], [3, ['5c']], [3, ['5d']], [3, ['6a']], [3, ['7a']], [3, ['8e']], [3, ['8i']],
    [3, ['6a', '5d', '5a', '7a', '1e', '5b', '5c'], 'flex'], [3, ['6a', '5d', '5a', '7a', '1e', '5b', '5c'], 'flex'],
    [3, ['6a', '5d', '5a', '7a', '1e', '5b', '5c'], 'flex']
  ]
};

/* Hard limits on the type mix (all proven feasible on the current pool). */
const LIMITS = { mrMin: 7, mrMax: 10, tf_set: 2, mp: 2, hs: 3, icIgm: 3, ggm: 1 };

const rnd = n => crypto.randomInt(n);
const pick = a => a[rnd(a.length)];

function counts(items) {
  const t = {}; items.forEach(q => { t[q.type] = (t[q.type] || 0) + 1; }); return t;
}
/* Relaxed limits are used only when the student's unseen pool is too thin for the standard mix. */
const RELAXED = { mrMin: 5, mrMax: 12, tf_set: 3, mp: 3, hs: 4, icIgm: 4, ggm: 2 };
function withinLimits(items, L = LIMITS) {
  if (!L) return true;
  const t = counts(items);
  return (t.mr || 0) >= L.mrMin && (t.mr || 0) <= L.mrMax && (t.tf_set || 0) <= L.tf_set &&
    (t.mp || 0) <= L.mp && (t.hs || 0) <= L.hs && ((t.ic || 0) + (t.igm || 0)) <= L.icIgm &&
    (t.ggm || 0) <= L.ggm;
}
/* Soft score: close to 9 multiple response, a drag-and-drop item, image-led, about 8 level-3 items. */
function score(items) {
  const t = counts(items); let s = 0;
  s -= Math.abs((t.mr || 0) - 9) * 3;
  s += items.filter(q => (q.images || []).length).length * 2;
  s += Object.keys(t).length * 2;
  s += (t.dd || 0) + (t.ggm || 0) > 0 ? 6 : -10;
  s -= Math.abs(items.filter(q => q.level === 3).length - 8);
  return s;
}

/* pool: eligible items. seen: { itemId: lastSeenMillis } for this student.
   Returns { items, repeats } or throws if the blueprint cannot be filled. */
function buildPaper(pool, seen = {}, blueprintName = 'mock-pattern', tries = 400, famSeen = new Set(), practised = {}) {
  let best = null;
  for (const [L, mix] of [[LIMITS, 'standard'], [RELAXED, 'relaxed'], [null, 'unrestricted']]) {
    const r = tryBuild(pool, seen, blueprintName, tries, L, famSeen, practised);
    if (!r) continue;
    const cost = r.repeats * 100 + r.practised * 3 + r.variants;
    if (!best || cost < best.cost) best = { ...r, mix, cost };
    if (best.cost === 0) break;            // the standard mix with nothing seen before: done
  }
  if (!best) throw new Error('The question pool cannot fill a paper to the blueprint.');
  delete best.cost;
  return best;
}
/* Freshness of a candidate: 0 never seen; 1 a variant of a scenario already seen (same family);
   2 answered in practice or a lesson; 3 already served in a mock exam. */
const fresh = (q, seen, famSeen, practised) => seen[q.id] ? 3 : practised[q.id] ? 2 : (q.family && famSeen.has(q.family) ? 1 : 0);
function tryBuild(pool, seen, blueprintName, tries, L, famSeen, practised) {
  const bp = BLUEPRINTS[blueprintName];
  if (!bp) throw new Error('Unknown blueprint ' + blueprintName);
  const byKey = {};
  pool.forEach(q => { const k = q.outcome + '|' + q.voyage_section; (byKey[k] = byKey[k] || []).push(q); });

  let best = null, valid = 0;
  for (let a = 0; a < tries && valid < 40; a++) {
    const chosen = [], ids = new Set(), imgs = new Set(), enemies = new Set(), fams = new Set(), groupUsed = {};
    let repeats = 0, variants = 0, prac = 0, ok = true;
    for (const [vs, outs, grp] of bp) {
      let options = outs.slice();
      if (grp && grp !== 'flex') options = options.filter(o => !(groupUsed[grp] || []).includes(o));
      options = options.sort(() => rnd(3) - 1);
      // all candidates for this slot, over every allowed outcome
      const cands = [];
      for (const o of options) for (const q of (byKey[o + '|' + vs] || [])) {
        if (ids.has(q.id) || enemies.has(q.id) || (q.enemies || []).some(e => ids.has(e)) ||
          (q.images || []).some(i => imgs.has(i)) || (q.family && fams.has(q.family))) continue;
        cands.push({ q, o, f: fresh(q, seen, famSeen, practised) });
      }
      if (!cands.length) { ok = false; break; }
      const bestF = Math.min(...cands.map(c => c.f));
      let tier = cands.filter(c => c.f === bestF);
      let got;
      if (bestF === 3) { tier.sort((x, y) => seen[x.q.id] - seen[y.q.id]); got = tier[0]; repeats++; }
      else {
        // spread the choice over the allowed outcomes, then prefer a figure
        const outsAvail = [...new Set(tier.map(c => c.o))];
        const o = pick(outsAvail); tier = tier.filter(c => c.o === o);
        const withImg = tier.filter(c => (c.q.images || []).length);
        got = withImg.length && rnd(10) < 7 ? pick(withImg) : pick(tier);
        if (bestF === 1) variants++;
        if (bestF === 2) prac++;
      }
      if (grp && grp !== 'flex') (groupUsed[grp] = groupUsed[grp] || []).push(got.o);
      const q = got.q;
      chosen.push(q); ids.add(q.id);
      if (q.family) fams.add(q.family);
      (q.images || []).forEach(i => imgs.add(i));
      (q.enemies || []).forEach(e => enemies.add(e));
    }
    if (!ok || !withinLimits(chosen, L)) continue;
    valid++;
    const sc = score(chosen) - repeats * 100 - prac * 8 - variants * 5;
    if (!best || sc > best.sc) best = { sc, items: chosen, repeats, variants, practised: prac };
  }
  if (!best) return null;
  // order inside each section: shuffle, keeping the section blocks 1, 2, 3
  const out = [];
  [1, 2, 3].forEach(vs => {
    const sec = best.items.filter((q, i) => bp[i][0] === vs);
    for (let i = sec.length - 1; i > 0; i--) { const j = rnd(i + 1); [sec[i], sec[j]] = [sec[j], sec[i]]; }
    out.push(...sec);
  });
  return { items: out, repeats: best.repeats, variants: best.variants, practised: best.practised };
}

/* How many papers each slot's pool supports without repeating an item. */
function capacity(pool, blueprintName = 'mock-pattern') {
  const bp = BLUEPRINTS[blueprintName];
  const need = {};
  bp.forEach(([vs, outs]) => {
    const k = outs.length === 1 ? outs[0] + '|' + vs : outs.map(o => o + '|' + vs).join(' or ');
    need[k] = (need[k] || 0) + 1;
  });
  const rows = Object.entries(need).map(([k, n]) => {
    const have = k.split(' or ').reduce((s, kk) => s + pool.filter(q => q.outcome + '|' + q.voyage_section === kk).length, 0);
    return { slot: k, perPaper: n, items: have, papers: Math.floor(have / n) };
  });
  return { rows, papersWithoutRepeat: Math.min(...rows.map(r => r.papers)) };
}

module.exports = { buildPaper, capacity, BLUEPRINTS, LIMITS, withinLimits };
