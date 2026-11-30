'use strict';
/* In-page stand-in for fs: the demo fills `files` with the data the service reads. */
const files = {};
function readFileSync(p) {
  if (!(p in files)) throw new Error('ENOENT ' + p);
  const f = files[p];
  return typeof f === 'string' ? f : { toString: enc => enc === 'base64' ? f.b64 : '' };
}
module.exports = { files, readFileSync, existsSync: p => p in files };
