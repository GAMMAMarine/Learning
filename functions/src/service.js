'use strict';
/* All application logic. Every call arrives through a Cloud Function; the browser never reads the
   database or the question store directly (Firestore rules deny all browser access). */
const path = require('path');
const { makeCore, AppError, forClient, CLIENT_FIELDS } = require('./core');
const { makeContent } = require('./content');
const { makeStats } = require('./stats');
const { makeExam, EXAM_MS, PASS_MARK } = require('./exam');
const { makeLearn } = require('./learn');
const { makeStaff } = require('./staff');
const { makeEditor } = require('./editor');
const { makeCoach } = require('./coach');

function makeService({ db, FieldValue, now = () => Date.now(), ownerEmails = [], dataDir, llm = null }) {
  const x = { db, FieldValue, now, dataDir, llm };
  x.core = makeCore({ db, now, ownerEmails });
  x.content = makeContent({ db, dataDir, now });
  x.stats = makeStats({ db, FieldValue, now });
  x.exam = makeExam(x);
  x.learn = makeLearn(x);
  x.staff = makeStaff(x);
  x.editor = makeEditor(x);
  x.coach = makeCoach(x);
  const api = { ...x.exam.api, ...x.learn.api, ...x.staff.api, ...x.editor.api, ...x.coach.api };
  return { ...api, sweepExpired: x.exam.internal.sweepExpired, _x: x };
}
/* names of the functions the browser may call */
const API_NAMES = ['me', 'redeemCode', 'tasterList', 'tasterCheck', 'examStart', 'examGet', 'examSave', 'examSubmit', 'examResult', 'myAttempts',
  'course', 'lesson', 'lessonCheck', 'heartbeat', 'errorLogSave', 'practiceOptions', 'practiceNext', 'practiceCheck', 'progressGet',
  'feedbackSend', 'flagCreate', 'myFlags', 'coachAsk',
  'adminPeople', 'adminAddPeople', 'adminUpdatePerson', 'adminCreateCodes', 'adminCodes', 'adminRevokeCode', 'adminAttempts', 'adminAttemptReview',
  'adminPool', 'adminSettingsGet', 'adminSettingsSet', 'adminSeedContent', 'adminAnalyticsStudents', 'adminStudentDetail', 'adminAnalyticsCohorts',
  'adminAnalyticsItems', 'adminAnalyticsScreens', 'adminFlags', 'adminFlagUpdate',
  'adminItems', 'adminItemGet', 'adminItemCheck', 'draftSave', 'adminDrafts', 'adminDraftGet', 'adminDraftDecide', 'adminItemRetire', 'adminVersionGet',
  'adminLessons', 'adminLessonGet'];

module.exports = { makeService, API_NAMES, AppError, EXAM_MS, PASS_MARK, forClient, CLIENT_FIELDS };
