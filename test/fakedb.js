'use strict';
/* In-memory stand-in for the subset of the Firestore Admin API the service uses (tests and local dev only).
   It enforces the Firestore rules that matter here: update() needs a non-empty object and an existing
   document; no nested arrays; no empty field names; in a transaction every read comes before any write,
   and transactions on the same documents run one at a time (serialised). */
const INC = '__fake_increment__';
const FieldValue = { increment: n => ({ [INC]: n }) };
const isInc = v => v && typeof v === 'object' && INC in v;
const clone = v => v === undefined ? undefined : JSON.parse(JSON.stringify(v));
function getPath(o, p) { return p.split('.').reduce((c, k) => (c && typeof c === 'object' ? c[k] : undefined), o); }
/* resolve increments against the current document */
function resolveIncs(cur, d, prefix = '') {
  const out = Array.isArray(d) ? [] : {};
  for (const [k, v] of Object.entries(d)) {
    const full = prefix ? prefix + '.' + k : k;
    if (isInc(v)) { const old = getPath(cur || {}, full); out[k] = (typeof old === 'number' ? old : 0) + v[INC]; }
    else if (v && typeof v === 'object' && !Array.isArray(v)) out[k] = resolveIncs(cur, v, full);
    else out[k] = v;
  }
  return out;
}
function check(v, inArray = false) {
  if (isInc(v)) return;
  if (Array.isArray(v)) { if (inArray) throw new Error('INVALID_ARGUMENT nested arrays'); v.forEach(x => check(x, true)); }
  else if (v && typeof v === 'object') Object.entries(v).forEach(([k, x]) => { if (k === '') throw new Error('INVALID_ARGUMENT empty field name'); check(x, false); });
  else if (typeof v === 'number' && !Number.isFinite(v)) { /* Firestore stores NaN; the service must not send it */ throw new Error('TEST: NaN written'); }
}
function setPath(o, p, v) { const ks = p.split('.'); let c = o; ks.slice(0, -1).forEach(k => { if (typeof c[k] !== 'object' || c[k] === null) c[k] = {}; c = c[k]; }); c[ks[ks.length - 1]] = v; }
function merge(a, b) { const o = { ...a }; Object.entries(b).forEach(([k, v]) => { o[k] = v && typeof v === 'object' && !Array.isArray(v) && a[k] && typeof a[k] === 'object' && !Array.isArray(a[k]) ? merge(a[k], v) : v; }); return o; }
class Snap { constructor(id, d) { this.id = id; this._d = d; this.exists = d !== undefined; } data() { return clone(this._d); } }
class DocRef {
  constructor(db, c, id) { if (!id) throw new Error('INVALID_ARGUMENT empty document id'); this.db = db; this.c = c; this.id = id; }
  get m() { return this.db.data[this.c] = this.db.data[this.c] || {}; }
  async get() { return new Snap(this.id, this.m[this.id]); }
  async set(d, o) { check(d); const cur = this.m[this.id]; const r = resolveIncs(o && o.merge ? cur : {}, d); this.m[this.id] = o && o.merge && cur ? merge(cur, clone(r)) : clone(r); }
  async update(d) {
    if (!d || !Object.keys(d).length) throw new Error('INVALID_ARGUMENT update() needs at least one field');
    check(d);
    if (!this.m[this.id]) throw new Error('NOT_FOUND ' + this.c + '/' + this.id);
    const x = this.m[this.id]; Object.entries(d).forEach(([k, v]) => setPath(x, k, isInc(v) ? ((typeof getPath(x, k) === 'number' ? getPath(x, k) : 0) + v[INC]) : clone(v)));
  }
}
class Query {
  constructor(db, c, f = [], ord = null, lim = null) { this.db = db; this.c = c; this.f = f; this.ord = ord; this.lim = lim; }
  where(k, op, v) { return new Query(this.db, this.c, [...this.f, [k, op, v]], this.ord, this.lim); }
  orderBy(k, dir = 'asc') { return new Query(this.db, this.c, this.f, [k, dir], this.lim); }
  limit(n) { return new Query(this.db, this.c, this.f, this.ord, n); }
  async get() {
    const m = this.db.data[this.c] || {};
    let rows = Object.entries(m).filter(([, d]) => this.f.every(([k, op, v]) => op === '==' ? d[k] === v : op === '>' ? d[k] > v : op === '<' ? d[k] < v : false));
    if (this.ord) { const [k, dir] = this.ord; rows = rows.filter(([, d]) => d[k] !== undefined).sort((a, b) => (a[1][k] < b[1][k] ? -1 : a[1][k] > b[1][k] ? 1 : 0) * (dir === 'desc' ? -1 : 1)); }
    if (this.lim !== null) rows = rows.slice(0, this.lim);
    const docs = rows.map(([id, d]) => new Snap(id, d));
    return { docs, size: docs.length };
  }
}
class Coll extends Query { doc(id) { return new DocRef(this.db, this.c, id); } }
class FakeDb {
  constructor() { this.data = {}; this._chain = Promise.resolve(); }
  collection(c) { return new Coll(this, c); }
  batch() { const ops = []; return { set: (r, d, o) => { check(d); ops.push(() => r.set(d, o)); }, update: (r, d) => ops.push(() => r.update(d)), commit: async () => { if (ops.length > 500) throw new Error('INVALID_ARGUMENT batch over 500'); for (const f of ops) await f(); } }; }
  /* Serialised: equivalent to Firestore's isolation for these tests. Writes are buffered and applied at commit. */
  runTransaction(fn) {
    const run = async () => {
      const writes = []; let wrote = false;
      const tx = {
        get: r => { if (wrote) throw new Error('INVALID_ARGUMENT transaction read after write'); return r.get(); },
        set: (r, d, o) => { wrote = true; check(d); writes.push(() => r.set(d, o)); },
        update: (r, d) => { wrote = true; if (!d || !Object.keys(d).length) throw new Error('INVALID_ARGUMENT update() needs at least one field'); writes.push(() => r.update(d)); }
      };
      const out = await fn(tx);
      for (const w of writes) await w();
      return out;
    };
    const p = this._chain.then(run, run);
    this._chain = p.catch(() => {});
    return p;
  }
}
module.exports = { FakeDb, FieldValue };
