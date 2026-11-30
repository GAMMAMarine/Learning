'use strict';
/* Whether a question may be served in a mock exam. Used by the import and by the bank editor,
   so an edited question is judged by exactly the same rules. */
const { validate } = require('./record');
const { mark, keyResponse, markable } = require('./marking');

/* Holds set by people (they stay until an admin clears them in the editor). */
const HOLDS = ['marked not suitable for the exam', 'rejected in the mock review', 'figure prints the answer or method',
  'cannot be marked automatically'];

function evaluate(q) {
  const why = [];
  const v = validate(q);
  if (v.errors.length) why.push('record errors');
  if (q.kind === 'lesson') why.push('lesson practice question');
  if (q.status !== 'approved') why.push(q.status === 'retired' ? 'retired' : 'not approved');
  if (!markable(q)) why.push('cannot be marked automatically');
  else if (mark(q, keyResponse(q)) !== true) why.push('key does not mark as correct');
  if (q.under_review) why.push('under review');
  if (q.lesson_example) why.push('used as a worked example in the lessons');
  (q.exam_holds || []).forEach(h => { if (!why.includes(h)) why.push(h); });
  return { exam_eligible: why.length === 0, exclusions: why, errors: v.errors, warnings: v.warnings };
}

/* Can this question be answered and marked at all (practice, lessons, taster)? */
function servable(q) {
  return q.status === 'approved' && markable(q) && mark(q, keyResponse(q)) === true;
}

module.exports = { evaluate, servable, HOLDS };
