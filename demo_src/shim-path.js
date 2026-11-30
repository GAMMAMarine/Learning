'use strict';
module.exports = { join: (...a) => a.join('/').replace(/\/+/g, '/'), basename: p => String(p).split('/').pop() };
