'use strict';
/* End-to-end test through the browser: admin adds a student and makes a code; the student uses the
   taster, redeems the code, sits a full exam through the real controls, and reviews it.
   Needs tools/devserver.js running on 5055. usage: node test/e2e.js <screenshot dir> */
const { chromium } = require('playwright');
const BASE = 'http://127.0.0.1:5055', OUT = process.argv[2] || '.';
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch();
  const report = { steps: [], leaks: [], errors: [] };
  const ok = (name, cond, extra) => { report.steps.push({ name, pass: !!cond, ...(extra !== undefined ? { extra } : {}) }); if (!cond) console.log('FAIL', name, JSON.stringify(extra || '')); };
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
  await ctx.route(/gstatic\.com/, r => r.abort());
  const page = await ctx.newPage();
  page.on('pageerror', e => report.errors.push(e.message));
  const apiBodies = [];
  page.on('response', async r => { if (r.url().includes('/api/')) { try { apiBodies.push({ url: r.url(), body: await r.text() }); } catch { } } });
  const login = async email => { await page.goto(BASE + '/#/home'); await page.evaluate(e => localStorage.setItem('dapDevUser', e), email); await page.reload(); await page.waitForSelector('#who span'); await page.waitForSelector('main h1'); };

  await fetch(BASE + '/dev/reset');
  try {
    // admin
    await login('owner@gmail.com');
    ok('owner sees the staff area', await page.locator('#topnav button', { hasText: 'Staff' }).count() === 1);
    await page.evaluate(() => { location.hash = '#/staff/people'; }); await page.waitForSelector('#addlist');
    await page.fill('#addlist', 'deck.cadet@gmail.com, Deck Cadet, OCT26, student\nlecturer@training.example, A Lecturer, , faculty\nwrong@yahoo.com, Wrong Mail');
    await page.click('#addbtn'); await page.waitForSelector('#addres .callout');
    ok('non-Gmail student rejected', (await page.textContent('#addres')).includes('wrong@yahoo.com'));
    await page.screenshot({ path: OUT + '/e2e_admin_people.png', fullPage: true });
    await page.evaluate(() => { location.hash = '#/staff/codes'; }); await page.waitForSelector('#gen');
    await page.fill('#cn', '2'); await page.fill('#cc', 'OCT26'); await page.click('#gen'); await page.waitForSelector('#newc code');
    const code = (await page.textContent('#newc code')).trim().slice(0, 13);
    ok('code generated', /^DAP-[A-Z2-9]{4}-[A-Z2-9]{4}$/.test(code), code);
    await page.screenshot({ path: OUT + '/e2e_admin_codes.png', fullPage: true });

    // stranger
    await login('nobody@gmail.com');
    ok('unlisted Gmail is refused', (await page.textContent('main')).includes('Not added yet'));

    // student: taster
    await login('deck.cadet@gmail.com');
    ok('student starts on taster', (await page.textContent('main')).includes('Taster only'));
    ok('exam button disabled without code', await page.locator('button:has-text("Start a mock exam")').isDisabled());
    await page.evaluate(() => { location.hash = '#/taster'; }); await page.waitForSelector('.card h2');
    ok('taster shows 27 questions', await page.locator('.card .q').count() === 27, await page.locator('.card .q').count());
    const firstOpt = page.locator('.card .q').first().locator('.opt').first();
    if (await firstOpt.count()) await firstOpt.click();
    await page.locator('button:has-text("Check answer")').first().click(); await page.waitForSelector('.callout');
    ok('taster check returns feedback', /Correct|Not quite/.test(await page.locator('.callout').first().textContent()));
    await page.screenshot({ path: OUT + '/e2e_taster.png' });

    // redeem
    await page.evaluate(() => { location.hash = '#/home'; }); await page.waitForSelector('#code');
    await page.fill('#code', 'DAP-XXXX-XXXX'); await page.click('#redeem'); await sleep(500);
    ok('bad code refused', (await page.textContent('#toast')).includes('not valid'));
    await page.fill('#code', code.toLowerCase()); await page.click('#redeem'); await page.waitForSelector('.pill.ok');
    ok('code gives full access', (await page.textContent('main')).includes('Full access'));

    // exam
    await page.click('#start'); await page.waitForSelector('#decl');
    ok('declaration gates start', await page.locator('#go').isDisabled());
    await page.screenshot({ path: OUT + '/e2e_declaration.png', fullPage: true });
    await page.check('#decl'); await page.click('#go'); await page.waitForSelector('#timer');
    await sleep(300);
    const start = apiBodies.find(x => x.url.endsWith('/examStart'));
    const sb = JSON.parse(start.body).result;
    ['"key"', '"reasoning"', '"why_wrong"', '"answer_text"', '"reasoning_images"', '"exclusions"', '"id"', '"outcome"', '"enemies"']
      .forEach(k => { if (start.body.includes(k)) report.leaks.push(k); });
    ok('exam payload has no answer data', report.leaks.length === 0, report.leaks);
    ok('36 questions', sb.questions.length === 36);
    const timer = await page.textContent('#timer'); ok('timer shows about 90:00', /^(90:00|89:5\d)$/.test(timer), timer);
    await page.screenshot({ path: OUT + '/e2e_exam_desktop.png', fullPage: true });
    const enav = await page.evaluate(() => { const n = document.querySelector('.lnav'), r = n.getBoundingClientRect(); return { pos: getComputedStyle(n).position, right: innerWidth - r.right, ids: [...n.querySelectorAll('button')].map(b => b.id).join(','), prevDis: document.querySelector('#prev').disabled }; });
    ok('exam buttons float on the right: Next, Previous, Finish exam', enav.pos === 'fixed' && enav.right < 40 && enav.ids === 'next,prev,finish' && enav.prevDis, enav);
    const attemptId = sb.attemptId;
    const typesSeen = {};
    for (let n = 1; n <= 30; n++) {
      await page.click(`.navgrid button[data-n="${n}"]`); await page.waitForSelector(`.exam-bar b:has-text("Question ${n} of 36")`);
      const { type, key } = await (await fetch(`${BASE}/dev/key?a=${attemptId}&n=${n}`)).json();
      typesSeen[type] = (typesSeen[type] || 0) + 1;
      const q = page.locator('#qhost .q');
      if (type === 'mc') await q.locator('.opt').nth(key).click();
      else if (type === 'mr') { for (const i of key) await q.locator('.opt').nth(i).click(); }
      else if (type === 'hs') { for (const v of [].concat(key)) await q.locator(`.opt input[value="${v}"]`).check(); }
      else if (type === 'tf_set') { for (let i = 0; i < key.length; i++) await q.locator(`input[data-i="${i}"][value="${key[i]}"]`).check(); }
      else if (type === 'mp') { for (const [r, c] of Object.entries(key)) await q.locator(`input[data-r="${r}"][value="${c}"]`).check(); }
      else if (type === 'ic') { for (const [g, v] of Object.entries(key)) await q.locator(`select[data-gap="${g}"]`).selectOption({ label: v }); }
      else {
        for (const [slot, v] of Object.entries(key)) for (const tok of [].concat(v)) {
          const chips = q.locator('.chip'); const nC = await chips.count(); let idx = -1;
          for (let i = 0; i < nC; i++) if ((await chips.nth(i).getAttribute('data-v')) === tok) { idx = i; break; }
          await chips.nth(idx).click();
          await q.locator(`.slot[data-slot="${slot}"]`).click();
        }
        if (n === 1 || !typesSeen._dragShot) { typesSeen._dragShot = 1; await page.screenshot({ path: OUT + '/e2e_drag.png', fullPage: true }); }
      }
      if (n === 7) await page.click('#flag');
      await sleep(650);
    }
    await page.click('.navgrid button[data-n="31"]'); await sleep(1200);
    ok('answers saved', (await page.textContent('#save')).includes('All answers saved'), await page.textContent('#save'));
    await page.reload(); await page.waitForSelector('#timer');
    ok('resume after reload keeps answers', await page.locator('.navgrid button.ans').count() === 30, await page.locator('.navgrid button.ans').count());
    ok('flag kept', await page.locator('.navgrid button.flg').count() === 1);
    await page.click('#finish'); await page.waitForSelector('#sub');
    ok('submit page lists 6 unanswered', (await page.textContent('#qcard')).includes('Not answered (6)'));
    await page.screenshot({ path: OUT + '/e2e_submit.png' });
    await page.click('#sub'); await page.waitForSelector('.stat');
    const score = (await page.textContent('.stat')).trim();
    const wrongN = await page.$$eval('.rv.no > p b', els => els.map(e => +e.textContent.replace('Question ', '')).filter(n => n <= 30));
    const wrongInfo = [];
    for (const n of wrongN) wrongInfo.push({ n, ...(await (await fetch(`${BASE}/dev/key?a=${attemptId}&n=${n}`)).json()), sent: JSON.parse(apiBodies.filter(x => x.url.endsWith('/examSave')).length ? '0' : '0') });
    ok('UI answers mark 30/36', score === '30 / 36', { score, typesSeen, wrongInfo });
    ok('review shows 6 wrong with reasoning', await page.locator('.rv.no .callout.no').count() === 6, await page.locator('.rv.no .callout.no').count());
    await page.screenshot({ path: OUT + '/e2e_result.png', fullPage: true });

    // second exam: no repeats; time-out auto-submits
    await page.evaluate(() => { location.hash = '#/home'; }); await page.waitForSelector('#start'); await page.click('#start');
    await page.waitForSelector('#decl'); await page.check('#decl'); await page.click('#go'); await page.waitForSelector('#timer'); await sleep(300);
    const sb2 = JSON.parse(apiBodies.filter(x => x.url.endsWith('/examStart')).pop().body).result;
    const overlap = sb2.questions.filter(q2 => sb.questions.some(q1 => q1.stem === q2.stem)).length;
    ok('second paper repeats no question', overlap === 0, overlap);
    await fetch(BASE + '/dev/advance?ms=' + (91 * 60000));
    await page.reload(); await page.waitForSelector('#who span');
    await page.evaluate(() => { location.hash = '#/attempts'; }); await page.waitForSelector('main h1:has-text("My mock")'); await sleep(300);
    await page.locator('a:has-text("Review")').first().click(); await page.waitForSelector('.stat');
    ok('time-out submits automatically', (await page.textContent('main')).includes('submitted automatically'));

    // phone layout
    const ph = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    await ph.route(/gstatic\.com/, r => r.abort());
    const pp = await ph.newPage();
    await pp.goto(BASE + '/#/home'); await pp.evaluate(() => localStorage.setItem('dapDevUser', 'deck.cadet@gmail.com'));
    await pp.reload(); await pp.waitForSelector('#start'); await pp.click('#start'); await pp.waitForSelector('#decl'); await pp.check('#decl'); await pp.click('#go'); await pp.waitForSelector('#timer');
    ok('phone: no sideways scroll on exam', !(await pp.evaluate(() => document.documentElement.scrollWidth > innerWidth)));
    await pp.screenshot({ path: OUT + '/e2e_exam_phone.png', fullPage: true });
    await pp.evaluate(() => { location.hash = '#/attempts'; }); await pp.waitForSelector('main h1:has-text("My mock")'); await sleep(400);
    await pp.screenshot({ path: OUT + '/e2e_attempts_phone.png', fullPage: true });

    // faculty
    await login('lecturer@training.example');
    await page.evaluate(() => { location.hash = '#/staff/attempts'; }); await page.waitForSelector('#sv table');
    ok('faculty has no codes tab', await page.locator('.subnav a', { hasText: 'Access codes' }).count() === 0);
    await page.locator('button:has-text("Review")').first().click(); await page.waitForSelector('.stat');
    ok('faculty can open a review', (await page.textContent('main h1')).includes('deck.cadet@gmail.com'));
    await page.evaluate(() => { location.hash = '#/staff/questions'; }); await page.waitForSelector('#qtbl');
    await page.screenshot({ path: OUT + '/e2e_question_analytics.png', fullPage: true });
  } catch (e) { report.errors.push('TEST ABORTED: ' + e.message); await page.screenshot({ path: OUT + '/e2e_abort.png', fullPage: true }); }

  console.log(JSON.stringify({ pass: report.steps.filter(s => s.pass).length, fail: report.steps.filter(s => !s.pass), errors: report.errors.slice(0, 8) }, null, 1));
  await b.close();
})();
