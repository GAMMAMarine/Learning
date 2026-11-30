const { buildPaper } = require('../functions/src/paper');
const items = require('../functions/data/items.json'); const pool = items.filter(q => q.exam_eligible);
const byId = Object.fromEntries(items.map(q => [q.id, q]));
for (const bp of ['mock-pattern', 'brief-v4']) {
  const mix = {}; const rep = {}; const vari = {}; const t0 = Date.now(); let fails = 0;
  for (let run = 0; run < 10; run++) { const seen = {}; const fam = new Set(); let ts = 1;
    for (let k = 0; k < 9; k++) { const r = buildPaper(pool, seen, bp, 400, fam);
      mix[r.mix] = (mix[r.mix] || 0) + 1; rep[k] = (rep[k] || 0) + r.repeats; vari[k] = (vari[k] || 0) + r.variants;
      const fs = r.items.map(q => q.family).filter(Boolean); if (fs.length !== new Set(fs).size) fails++;
      r.items.forEach(q => { seen[q.id] = ts++; if (q.family) fam.add(q.family); }); } }
  console.log(bp, 'mix', JSON.stringify(mix), 'repeats/paper#', JSON.stringify(rep), 'variants/paper#', JSON.stringify(vari), 'same-family-in-paper', fails, 'ms', (Date.now() - t0) / 90);
}
