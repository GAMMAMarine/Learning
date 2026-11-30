'use strict';
/* Imports the approved course content: Section 0–9 lessons, the lesson practice questions and the
   Section 1–9 question banks.
   usage: node tools/import_content.js <platform/build/content> <platform/build_svgsrc> <mocks/rejected_ids.json>
   Writes:
     functions/data/items.json      every question with its key (server only)
     functions/data/lessons.json    the lessons, referring to questions by id (keys are not in it)
     functions/data/private_media/  answer figures, served only after a question is answered or an exam submitted
     public/media/                  question figures, renamed by content hash
     public/content/sN/figs/        lesson figures
     docs/IMPORT_REPORT.md */
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const ROOT = path.join(__dirname, '..');
const { evaluate, servable } = require(path.join(ROOT, 'functions/src/eligibility.js'));
const { capacity, BLUEPRINTS } = require(path.join(ROOT, 'functions/src/paper.js'));

const [SRC, SVGSRC, REJ] = process.argv.slice(2);
if (!SRC || !SVGSRC || !REJ) { console.error('usage: node tools/import_content.js <content dir> <svg source dir> <rejected ids json>'); process.exit(1); }
const IMPORT_DATE = '28/10/2026';
const UNMARKABLE = new Set(['S2-Q19', 'S2-Q45', 'S2-Q100', 'S4-Q26', 'S5-Q145', 'S5-Q198', 'S8-Q18', 'S9-Q7', 'S9-Q8', 'S9-Q21', 'S9-Q37']);
const BLACK_FIGS = new Set(['s8/media/bank_image6.png', 's8/media/bank_image11.png', 's8/media/bank_image12.png',
  's8/media/bank_image17.png', 's8/media/bank_image18.png', 's8/media/bank_image22.png', 's5/media/bank_image14.png']);
const rejected = new Set(JSON.parse(fs.readFileSync(REJ, 'utf8')));

const pubDir = path.join(ROOT, 'public/media'), privDir = path.join(ROOT, 'functions/data/private_media'), figRoot = path.join(ROOT, 'public/content');
[pubDir, privDir, figRoot].forEach(d => { fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d, { recursive: true }); });
const copied = {};
function copyImg(sec, rel, dir, prefix) {
  const a = path.join(SRC, sec, rel);
  const buf = fs.readFileSync(fs.existsSync(a) ? a : path.join(SVGSRC, sec, rel));
  const name = crypto.createHash('sha256').update(buf).digest('hex').slice(0, 20) + path.extname(rel);
  if (!copied[dir + name]) { fs.writeFileSync(path.join(dir, name), buf); copied[dir + name] = buf.length; }
  return prefix + name;
}

const KEEP = ['id', 'qno', 'outcome', 'subsection', 'level', 'type', 'stem', 'instruction', 'options', 'key', 'answer_text',
  'reasoning', 'why_wrong', 'voyage_section', 'enemies', 'family', 'statements', 'text_with_gaps', 'rows', 'columns',
  'dropdowns', 'objects', 'positions', 'tokens', 'regions', 'key_format', 'interchangeable_gaps', 'interchangeable_positions',
  'position_labels', 'objects_reusable', 'columns_reusable', 'ordered_list', 'needs_regions', 'under_review', 'source'];

function record(raw, s, kind, sourceName) {
  const q = {};
  KEEP.forEach(k => { if (raw[k] !== undefined && raw[k] !== null && raw[k] !== '') q[k] = raw[k]; });
  q.kind = kind;
  q.syllabus_section = s;
  q.status = kind === 'lesson' ? 'approved' : (raw.status === 'approved' ? 'approved' : 'draft');
  q.source = sourceName + (raw.source ? ` (${raw.source})` : '');
  q.author = 'Course author'; q.checker = 'Course review'; q.record_date = IMPORT_DATE; q.version = 1;
  q.lesson_example = !!raw.used_as_example;
  q.images = (raw.images || []).map(im => copyImg(`s${s}`, im, pubDir, 'media/'));
  q.reasoning_images = (raw.reasoning_images || []).map(im => copyImg(`s${s}`, im, privDir, ''));
  const holds = [];
  if (raw.mock_eligible === false) holds.push('marked not suitable for the exam');
  if (UNMARKABLE.has(q.id)) holds.push('cannot be marked automatically');
  if (rejected.has(q.id)) holds.push('rejected in the mock review');
  if ((raw.images || []).some(im => BLACK_FIGS.has(`s${s}/${im}`))) holds.push('figure prints the answer or method');
  q.exam_holds = holds;
  Object.assign(q, (({ exam_eligible, exclusions }) => ({ exam_eligible, exclusions }))(evaluate(q)));
  return q;
}

const items = [], sections = [], report = { errors: [], warnings: {}, lessonMissing: [], figs: 0 };
for (let s = 0; s <= 9; s++) {
  const d = JSON.parse(fs.readFileSync(path.join(SRC, `s${s}/content.json`), 'utf8'));
  const idMap = {};
  if (s > 0) {
    for (const raw of d.bank) items.push(record(raw, s, 'bank', d.source_bank || `Section ${s} bank`));
    for (const raw of d.practice || []) {
      const q = record({ ...raw, id: `S${s}-${raw.id}` }, s, 'lesson', d.source_notes || `Section ${s} notes`);
      idMap[raw.id] = q.id; items.push(q);
    }
  }
  // lesson figures: copy and point at their published path
  const outFig = path.join(figRoot, `s${s}`, 'figs');
  const fixSrc = o => {
    if (Array.isArray(o)) return o.forEach(fixSrc);
    if (!o || typeof o !== 'object') return;
    if (typeof o.src === 'string' && o.src.startsWith('figs/')) {
      const a = path.join(SRC, `s${s}`, o.src), b = path.join(SVGSRC, `s${s}`, o.src);
      const from = fs.existsSync(a) ? a : b;
      fs.mkdirSync(outFig, { recursive: true });
      fs.copyFileSync(from, path.join(outFig, path.basename(o.src))); report.figs++;
      o.src = `content/s${s}/${o.src}`;
    }
    Object.values(o).forEach(fixSrc);
  };
  const lessons = JSON.parse(JSON.stringify(d.lessons));
  fixSrc(lessons);
  const known = new Set(items.map(q => q.id));
  const ref = id => { const r = idMap[id] || id; if (!known.has(r)) report.lessonMissing.push(`s${s}: ${id}`); return r; };
  lessons.forEach(l => l.screens.forEach(sc => {
    if (sc.item) sc.item = ref(sc.item);
    if (Array.isArray(sc.items) && typeof sc.items[0] === 'string') sc.items = sc.items.map(ref);
  }));
  sections.push({ section: s, title: d.title, info: !!d.info, source_notes: d.source_notes || '', status: d.status || 'approved', lessons });
}

items.forEach(q => {
  const v = evaluate(q);
  if (v.errors.length) report.errors.push(`${q.id}: ${v.errors.join(', ')}`);
  v.warnings.forEach(wn => { const k = wn.split(':')[0]; (report.warnings[k] = report.warnings[k] || []).push(q.id); });
});

/* Taster: three bank questions per section, never exam questions, preferring worked examples already
   shown in the lessons, varied types, with a figure where possible. */
const taster = {};
for (let s = 1; s <= 9; s++) {
  const c = items.filter(q => q.kind === 'bank' && q.syllabus_section === s && !q.exam_eligible && servable(q) &&
    !q.exclusions.some(w => ['rejected in the mock review', 'figure prints the answer or method', 'under review', 'cannot be marked automatically'].includes(w)));
  c.sort((a, b) => (b.lesson_example - a.lesson_example) || ((b.images.length > 0) - (a.images.length > 0)) || (a.level === 2 ? -1 : 1) || a.qno - b.qno);
  const pickd = [], types = new Set();
  for (const q of c) if (pickd.length < 3 && !types.has(q.type)) { pickd.push(q); types.add(q.type); }
  for (const q of c) if (pickd.length < 3 && !pickd.includes(q)) pickd.push(q);
  pickd.forEach(q => { q.taster = true; });
  taster[s] = pickd.map(q => `${q.id} (${q.type}, outcome ${q.outcome}${q.images.length ? ', figure' : ''})`);
}

fs.mkdirSync(path.join(ROOT, 'functions/data'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'functions/data/items.json'), JSON.stringify(items));
fs.writeFileSync(path.join(ROOT, 'functions/data/lessons.json'), JSON.stringify(sections));

const bank = items.filter(q => q.kind === 'bank'), pool = bank.filter(q => q.exam_eligible);
const excl = {}; bank.forEach(q => q.exclusions.forEach(w => { excl[w] = (excl[w] || 0) + 1; }));
const L = [];
L.push(`# Content import report (${IMPORT_DATE})`, '');
L.push(`Bank questions: ${bank.length}. Exam pool: ${pool.length}. Taster questions: ${bank.filter(q => q.taster).length}. Lesson practice questions: ${items.length - bank.length}.`);
L.push(`Lessons: ${sections.reduce((n, s) => n + s.lessons.length, 0)} in ${sections.length} sections; ${sections.reduce((n, s) => n + s.lessons.reduce((m, l) => m + (l.screens || []).length, 0), 0)} screens; ${report.figs} lesson figure references.`, '');
L.push(`Record errors: ${report.errors.length}`); report.errors.forEach(x => L.push('- ' + x));
L.push(`Lesson references to missing questions: ${report.lessonMissing.length ? report.lessonMissing.join(', ') : 'none'}`, '');
L.push('## Bank questions kept out of the exam pool (a question can have several reasons)');
Object.entries(excl).forEach(([k, v]) => L.push(`- ${k}: ${v}`));
L.push('', '## Gaps against the full question record (question still usable)');
Object.entries(report.warnings).forEach(([k, v]) => L.push(`- ${k}: ${v.length} questions`));
L.push('', '## Taster questions (3 per section)');
Object.entries(taster).forEach(([s, v]) => L.push(`- Section ${s}: ${v.join('; ')}`));
for (const bpn of Object.keys(BLUEPRINTS)) {
  const cap = capacity(pool, bpn);
  L.push('', `## Pool capacity, blueprint "${bpn}": ${cap.papersWithoutRepeat} papers before any question repeats for a student`);
  L.push('| Slot (outcome, paper section) | Per paper | Questions | Papers |', '|---|---|---|---|');
  cap.rows.sort((a, b) => a.papers - b.papers).forEach(r => L.push(`| ${r.slot.replace(/\|/g, ', section ')} | ${r.perPaper} | ${r.items} | ${r.papers} |`));
}
fs.writeFileSync(path.join(ROOT, 'docs/IMPORT_REPORT.md'), L.join('\n') + '\n');
console.log(L.slice(0, 24).join('\n'));
