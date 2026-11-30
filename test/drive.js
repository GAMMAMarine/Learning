'use strict';
/* Answers a question in the page through its real controls (Playwright locator of the .q element). */
module.exports = async function drive(q, type, key) {
  if (type === 'mc') await q.locator('.opt').nth(key).click();
  else if (type === 'mr') { for (const i of key) await q.locator('.opt').nth(i).click(); }
  else if (type === 'hs') { for (const v of [].concat(key)) await q.locator(`.opt input[value="${v}"]`).check(); }
  else if (type === 'tf_set') { for (let i = 0; i < key.length; i++) await q.locator(`input[data-i="${i}"][value="${key[i]}"]`).check(); }
  else if (type === 'mp') { for (const [r, c] of Object.entries(key)) await q.locator(`input[data-r="${r}"][value="${c}"]`).check(); }
  else if (type === 'ic') { for (const [g, v] of Object.entries(key)) await q.locator(`select[data-gap="${g}"]`).selectOption({ label: v }); }
  else {
    for (const [slot, v] of Object.entries(key)) for (const tok of [].concat(v)) {
      const chips = q.locator('.chip'); const n = await chips.count(); let idx = -1;
      for (let i = 0; i < n; i++) if ((await chips.nth(i).getAttribute('data-v')) === tok) { idx = i; break; }
      await chips.nth(idx).click(); await q.locator(`.slot[data-slot="${slot}"]`).click();
    }
  }
};
