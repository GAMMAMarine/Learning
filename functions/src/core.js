'use strict';
/* Shared building blocks: errors, identity and roles, what the browser may see of a question,
   answer validation and settings. */
const crypto = require('crypto');
const { TYPE_NAMES } = require('./record');

class AppError extends Error { constructor(code, message) { super(message); this.code = code; } }

const DAY = 86400000;
const lower = s => String(s || '').trim().toLowerCase();
const GMAIL = /^[a-z0-9.+_-]+@gmail\.com$/;
const ROLES = ['student', 'faculty', 'admin'];
const SECTION_TITLES = { 1: 'Before the vessel sails', 2: 'During the voyage', 3: 'Arrival in port' };
const FLAG_REASONS = ['Possible error in content or answer', 'Unclear wording', 'Image or diagram problem',
  'Too difficult or not covered in the lesson', 'Technical problem'];
const FLAG_STATUSES = ['new', 'in_review', 'fixed', 'no_change'];
/* a key safe to use inside a Firestore field path */
const fkey = s => String(s).replace(/[^A-Za-z0-9_-]/g, '_').slice(0, 120);
/* calendar day in India time (UTC+05:30), where the course is run */
const DAY_OFFSET_MS = 330 * 60000;
const dayKey = ms => new Date(ms + DAY_OFFSET_MS).toISOString().slice(0, 10);

const DEFAULT_SETTINGS = { blueprint: 'mock-pattern', practicePool: 'all', tasterLessons: 'first', coachEnabled: false };

/* What the browser may see of a question: never the key, reasoning or distractor notes. */
const CLIENT_FIELDS = ['type', 'stem', 'instruction', 'options', 'statements', 'rows', 'columns', 'objects', 'positions',
  'position_labels', 'tokens', 'text_with_gaps', 'regions', 'objects_reusable', 'columns_reusable'];
function seededShuffle(arr, seed) {
  const a = arr.slice(); let h = crypto.createHash('sha256').update(String(seed)).digest();
  for (let i = a.length - 1; i > 0; i--) {
    if (h.length < 4) h = crypto.createHash('sha256').update(h).digest();
    const j = h.readUInt32BE(0) % (i + 1); h = h.subarray(1);
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}
/* seed: drag tokens are shown in a fixed random order, so their order never follows the key. */
function forClient(q, seed) {
  const o = {};
  CLIENT_FIELDS.forEach(k => { if (q[k] !== undefined) o[k] = q[k]; });
  if (seed !== undefined) ['objects', 'tokens'].forEach(k => { if (Array.isArray(o[k])) o[k] = seededShuffle(o[k], seed + ':' + k); });
  if (q.dropdowns) o.dropdowns = q.dropdowns.map(d => ({ gap: d.gap, choices: d.choices }));
  if (q.key_format === 'object_to_zone') o.multi_per_slot = true;
  if (q.type === 'hs') o.multi_select = Array.isArray(q.key);
  if (q.type === 'mr') o.multi_select = true;
  o.images = q.images || [];
  o.type_name = TYPE_NAMES[q.type];
  return o;
}

/* Answers are plain JSON: a number, a string, a flat array, or a map of non-empty keys to a value
   or a flat array. Anything else is refused before it reaches the database. */
function cleanResponse(r) {
  if (r === undefined || r === null) return null;
  const s = JSON.stringify(r);
  if (s.length > 6000) throw new AppError('invalid-argument', 'Answer too large.');
  const scalar = v => v === null || typeof v === 'number' && Number.isFinite(v) || typeof v === 'string' && v.length <= 500 || typeof v === 'boolean';
  const flat = v => Array.isArray(v) && v.length <= 50 && v.every(scalar);
  if (scalar(r) || flat(r)) return JSON.parse(s);
  if (typeof r === 'object' && !Array.isArray(r)) {
    const ks = Object.keys(r);
    if (ks.length <= 50 && ks.every(k => /^[^.\/\[\]`*~]{1,100}$/.test(k) && !/^__.*__$/.test(k)) && ks.every(k => scalar(r[k]) || flat(r[k]))) return JSON.parse(s);
  }
  throw new AppError('invalid-argument', 'Answer not in a valid form.');
}
const WITHDRAWN = { id: '', type: 'mc', stem: 'This question has been withdrawn from the bank.', options: [], key: -1, reasoning: '', images: [] };
const finiteOrNull = (v, what) => {
  if (v === null || v === undefined || v === '') return null;
  const n = Number(v); if (!Number.isFinite(n)) throw new AppError('invalid-argument', `${what} is not a valid date.`); return n;
};
const str = (v, max) => String(v == null ? '' : v).slice(0, max);

function makeCore({ db, now, ownerEmails }) {
  const owners = ownerEmails.map(lower).filter(Boolean);
  const col = n => db.collection(n);

  async function identify(auth) {
    if (!auth || !auth.uid) throw new AppError('unauthenticated', 'Please sign in.');
    const t = auth.token || {};
    const email = lower(t.email);
    if (!email || t.email_verified !== true) throw new AppError('permission-denied', 'Your Google account email is not verified.');
    const provider = t.firebase && t.firebase.sign_in_provider;
    if (provider !== 'google.com') throw new AppError('permission-denied', 'Sign in with Google.');
    let entry = (await col('allowlist').doc(email).get()).data();
    if (owners.includes(email) && (!entry || entry.role !== 'admin' || entry.active === false)) {
      entry = { ...(entry || {}), email, role: 'admin', name: (entry && entry.name) || t.name || '', cohort: (entry && entry.cohort) || '', active: true, addedBy: (entry && entry.addedBy) || 'owner', addedAt: (entry && entry.addedAt) || now() };
      await col('allowlist').doc(email).set(entry);
    }
    if (!entry || entry.active === false || !ROLES.includes(entry.role)) return { enrolled: false, email, uid: auth.uid };
    if (entry.role === 'student' && !GMAIL.test(email)) return { enrolled: false, email, uid: auth.uid };
    const uref = col('users').doc(auth.uid);
    const u = (await uref.get()).data() || {};
    return { enrolled: true, uid: auth.uid, email, role: entry.role, name: entry.name || t.name || '', cohort: entry.cohort || '', user: u, uref, entry,
      aref: col('allowlist').doc(email), owner: owners.includes(email) };
  }
  async function need(auth, roles) {
    const me = await identify(auth);
    if (!me.enrolled) throw new AppError('permission-denied', 'Your account has not been added yet. Ask your course administrator to add your Gmail address.');
    if (roles && !roles.includes(me.role)) throw new AppError('permission-denied', 'You do not have access to this.');
    return me;
  }
  /* Access is held on the allowlist entry, so an admin can set it before the student first signs in. */
  const fullAccess = me => me.role !== 'student' || (me.entry.accessUntil || 0) > now();
  async function settings() {
    const s = (await col('settings').doc('app').get()).data() || {};
    return { ...DEFAULT_SETTINGS, ...s };
  }
  return { owners, col, identify, need, fullAccess, settings };
}

module.exports = { AppError, makeCore, forClient, CLIENT_FIELDS, cleanResponse, WITHDRAWN, finiteOrNull, str, lower, GMAIL, ROLES,
  DAY, SECTION_TITLES, FLAG_REASONS, FLAG_STATUSES, fkey, dayKey, DEFAULT_SETTINGS };
