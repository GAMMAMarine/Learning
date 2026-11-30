'use strict';
/* Cloud Functions entry point. Every call is an authenticated callable function; marking and
   answer keys stay on the server. Region: Mumbai (asia-south1), nearest to most candidates. */
const path = require('path');
const { onCall, HttpsError } = require('firebase-functions/v2/https');
const { onSchedule } = require('firebase-functions/v2/scheduler');
const { defineString } = require('firebase-functions/params');
const { initializeApp } = require('firebase-admin/app');
const { getFirestore, FieldValue } = require('firebase-admin/firestore');
const { makeService, API_NAMES, AppError } = require('./src/service');

initializeApp();
const OWNER_EMAILS = defineString('OWNER_EMAILS', { description: 'Comma-separated Google addresses that are always admin' });
const REGION = 'asia-south1';
let svc = null;
const service = () => svc || (svc = makeService({ db: getFirestore(), FieldValue, ownerEmails: OWNER_EMAILS.value().split(','), dataDir: path.join(__dirname, 'data') }));

for (const name of API_NAMES) {
  exports[name] = onCall({ region: REGION, memory: '512MiB', maxInstances: 20, timeoutSeconds: 120 }, async req => {
    try { return await service()[name](req.auth, req.data || {}); }
    catch (e) {
      if (e instanceof AppError) throw new HttpsError(e.code, e.message);
      console.error(name, e);
      throw new HttpsError('internal', 'Something went wrong. Please try again.');
    }
  });
}

/* Submits any attempt whose 90 minutes ran out while the student was offline. */
exports.sweepExpired = onSchedule({ region: REGION, schedule: 'every 30 minutes' }, async () => {
  const n = await service().sweepExpired();
  console.log('auto-submitted', n);
});
