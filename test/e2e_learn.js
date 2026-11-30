'use strict';
/* Browser test of lessons, practice, progress, flags, the review queue, analytics, exports and the editors.
   Needs tools/devserver.js on 5055. usage: node test/e2e_learn.js <screenshot dir> */
const { chromium } = require('playwright');
const drive = require('./drive');
const BASE = 'http://127.0.0.1:5055', OUT = process.argv[2] || '.';
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await chromium.launch();
  const steps = [], errors = [];
  const ok = (name, cond, extra) => { steps.push({ name, pass: !!cond, extra }); if (!cond) console.log('FAIL', name, JSON.stringify(extra ?? '')); };
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, acceptDownloads: true });
  await ctx.route(/gstatic\.com|cdnjs\.cloudflare\.com/, r => r.abort());
  const page = await ctx.newPage();
  page.on('pageerror', e => errors.push(e.message));
  const go = async h => { await page.evaluate(x => { location.hash = x; }, h); };
  const login = async email => { await page.goto(BASE + '/#/home'); await page.evaluate(e => localStorage.setItem('dapDevUser', e), email); await page.reload(); await page.waitForSelector('#who span'); await page.waitForSelector('main h1'); };
  await fetch(BASE + '/dev/reset');
  try {
    // owner: people, settings, load content
    await login('owner@gmail.com');
    await go('#/staff/people'); await page.waitForSelector('#addlist');
    await page.fill('#addlist', 'taster.cadet@gmail.com, Taster Cadet, OCT26\nfull.cadet@gmail.com, Full Cadet, OCT26\nlecturer@training.example, A Lecturer, , faculty');
    await page.click('#addbtn'); await sleep(600);
    await page.locator('input[data-e="full.cadet@gmail.com"][data-k="accessUntil"]').fill('2027-12-31'); await page.locator('input[data-e="full.cadet@gmail.com"][data-k="accessUntil"]').dispatchEvent('change'); await sleep(400);
    await go('#/staff/settings'); await page.waitForSelector('#sSeed');
    await page.click('#sSeed'); await page.waitForSelector('text=In the database', { timeout: 60000 });
    ok('content loaded into the database', true);
    await page.screenshot({ path: OUT + '/l_settings.png', fullPage: true });

    // taster student: lessons
    await login('taster.cadet@gmail.com');
    await go('#/learn'); await page.waitForSelector('.lrow');
    const locked = await page.locator('.lrow.locked').count(), all = await page.locator('.lrow').count();
    ok('taster: some lessons locked, first lessons open', locked > 30 && all - locked >= 14, { locked, all });
    await page.screenshot({ path: OUT + '/l_course.png', fullPage: true });
    await page.locator('.lrow').first().click(); await page.waitForSelector('#scr');
    ok('section 0 info page opens', (await page.textContent('#scr')).length > 100);
    await sleep(300);
    ok('section 0 page shows its figure', await page.$eval('#scr figure img', im => im.complete && im.naturalWidth > 0));
    // floating lesson navigation
    const nav = await page.$eval('.lnav', n => { const r = n.getBoundingClientRect(); return { right: innerWidth - r.right, n: n.querySelectorAll('button').length, pos: getComputedStyle(n).position, order: [...n.querySelectorAll('button')].map(x => x.id).join() }; });
    ok('lesson navigation floats on the right with Next, Previous, Next lesson, Previous lesson', nav.pos === 'fixed' && nav.right < 40 && nav.n === 4 && nav.order === 'lnext,lprev,lnextL,lprevL', nav);
    const scrBox = await page.$eval('#scr', e => e.getBoundingClientRect().right), navLeft = await page.$eval('.lnav', e => e.getBoundingClientRect().left);
    ok('lesson navigation does not cover the screen', scrBox <= navLeft, { scrBox, navLeft });
    ok('previous screen and previous lesson disabled at the start of the course', await page.$eval('#lprev', b => b.disabled) && await page.$eval('#lprevL', b => b.disabled));
    await page.keyboard.press('ArrowRight'); await sleep(300);
    ok('arrow key moves to the next screen', (await page.$eval('#jump', s => s.value)) === '1');
    await page.click('#lprev'); await sleep(300);
    ok('previous moves back a screen', (await page.$eval('#jump', s => s.value)) === '0');
    await page.click('#lnextL'); await page.waitForURL(/lesson\/0\/0-types\/0/); await page.waitForSelector('#scr');
    ok('next lesson opens the next lesson', page.url().includes('/lesson/0/0-types/0'), page.url());
    await page.click('#lprevL'); await page.waitForURL(/lesson\/0\/0-about\/0/);
    ok('previous lesson goes back', page.url().includes('/lesson/0/0-about/0'), page.url());
    await go('#/lesson/0/0-time/1'); await page.waitForSelector('#scr'); await sleep(300);
    ok('next disabled on the last screen, next lesson highlighted', await page.$eval('#lnext', b => b.disabled) && await page.$eval('#lnextL', b => b.classList.contains('pri')));
    await page.click('#lnextL'); await page.waitForURL(/lesson\/1\//); await page.waitForSelector('#scr'); await sleep(300);
    ok('next lesson crosses into Section 1', page.url().includes('/lesson/1/1-intro/0'), page.url());
    ok('a locked next lesson is disabled for a taster', await page.$eval('#lnextL', b => b.disabled && /needs full access/.test(b.title)));
    await page.setViewportSize({ width: 390, height: 800 }); await sleep(300);
    const mob = await page.$eval('.lnav', n => { const r = n.getBoundingClientRect(); return { bottom: innerHeight - r.bottom, w: r.width, order: [...n.querySelectorAll('button')].sort((a, b) => a.getBoundingClientRect().left - b.getBoundingClientRect().left).map(x => x.id).join(), scroll: document.documentElement.scrollWidth <= innerWidth }; });
    ok('on a phone the navigation is a bottom bar: Previous lesson, Previous, Next, Next lesson', mob.bottom < 2 && mob.w >= 380 && mob.order === 'lprevL,lprev,lnext,lnextL' && mob.scroll, mob);
    await page.screenshot({ path: OUT + '/l_nav_phone.png' });
    await page.setViewportSize({ width: 1280, height: 900 }); await sleep(200);
    await page.screenshot({ path: OUT + '/l_nav_desktop.png' });
    // first lesson with questions that a taster may open: section 2
    await go('#/lesson/2/2-intro/0'); await page.waitForSelector('#scr');
    let found = false;
    for (let i = 0; i < 12 && !found; i++) {
      if (await page.locator('#scr .qbox').count()) { found = true; break; }
      await page.click('#lnext'); await sleep(250);
    }
    ok('a lesson question screen is reachable', found);
    const sel = await page.$eval('#jump', s => s.value);
    const lessonQ = await page.evaluate(() => Object.keys(lessonState.d.items));
    const scrItems = await page.evaluate(() => { const sc = lessonState.screens[+document.querySelector('#jump').value]; return sc.item ? [sc.item] : sc.items; });
    const { type, key } = await (await fetch(`${BASE}/dev/itemkey?id=${encodeURIComponent(scrItems[0])}`)).json();
    await drive(page.locator('#scr .qbox').first().locator('.q'), type, key);
    await page.locator('#scr .qbox').first().locator('button:has-text("Check answer")').click();
    await page.waitForSelector('#scr .qbox .callout');
    ok('lesson question marked correct on the server', (await page.locator('#scr .qbox .callout').first().textContent()).includes('Correct'), { type, sel });
    await page.locator('.thumbs button[data-t="up"]').click(); await sleep(300);
    ok('thumbs up recorded', await page.locator('.thumbs button[data-t="up"][aria-pressed="true"]').count() === 1);
    await page.locator('#fbrow .linkbtn').click(); await page.waitForSelector('.dlg');
    await page.locator('.dlg input[value="Unclear wording"]').check(); await page.fill('#fc', 'The second sentence is hard to follow.');
    await page.click('#fs'); await sleep(400);
    ok('screen flag sent', (await page.textContent('#toast')).includes('flag has been sent'));
    await page.screenshot({ path: OUT + '/l_lesson_q.png', fullPage: true });
    await go('#/lesson/2/2a/0'); await sleep(500);
    ok('locked lesson refused for taster', (await page.textContent('#toast')).includes('full access'));
    await go('#/practice'); await page.waitForSelector('main h1');
    ok('practice needs full access', (await page.textContent('main')).includes('needs full access'));

    // full student: practice, progress, flags
    await login('full.cadet@gmail.com');
    await go('#/practice'); await page.waitForSelector('#pgo');
    ok('practice button reads Start practice', (await page.textContent('#pgo')).trim() === 'Start practice');
    await page.selectOption('#ps', '8'); await page.selectOption('#pl', '2'); await page.click('#pgo');
    await page.waitForSelector('#pchk');
    const pnav = await page.evaluate(() => { const n = document.querySelector('#pq .lnav'), r = n.getBoundingClientRect(); return { pos: getComputedStyle(n).position, right: innerWidth - r.right, ids: [...n.querySelectorAll('button')].map(b => b.id).join(','), chkPri: document.querySelector('#pchk').classList.contains('pri'), prevDis: document.querySelector('#pprev').disabled }; });
    ok('practice buttons float on the right: Check answer, Next, Previous, Finish', pnav.pos === 'fixed' && pnav.right < 40 && pnav.ids === 'pchk,pnext,pprev,pfin' && pnav.chkPri && pnav.prevDis, pnav);
    for (let i = 0; i < 4; i++) {
      await page.waitForSelector('#pchk');
      // even turns: check with no answer (marked wrong); odd turns: choose the first option
      if (i % 2 === 0) { await page.click('#pchk'); } else { await page.locator('#pq .opt').first().click().catch(() => {}); await page.click('#pchk'); }
      await page.waitForSelector('#pq .callout');
      if (i === 0) await page.screenshot({ path: OUT + '/l_practice.png', fullPage: true });
      await page.click('#pnext');
    }
    await page.waitForSelector('#pchk');
    ok('practice session counts answers', (await page.textContent('#pq')).includes('of 4 right'));
    await page.click('#pprev'); await sleep(300);
    ok('practice Previous shows the last checked question again, read only', (await page.textContent('#pq')).includes('Question 4 of this session · already checked') && await page.$eval('#pchk', b => b.disabled));
    await page.click('#pnext'); await sleep(300);
    ok('practice Next returns to the current question', !(await page.textContent('#pq')).includes('Reviewing question') && !(await page.$eval('#pchk', b => b.disabled)));
    await page.click('#pnext'); await sleep(600);                       // skip question 5
    await page.click('#pprev'); await sleep(300);
    ok('practice Previous also goes back to a skipped question, which can still be answered', (await page.textContent('#pq')).includes('Question 5 of this session · skipped earlier') && !(await page.$eval('#pchk', b => b.disabled)));
    await page.click('#pnext'); await sleep(300);
    await page.screenshot({ path: OUT + '/l_practice_nav.png', fullPage: false });
    await page.click('#pfin'); await page.waitForSelector('#pagain');
    ok('practice Finish shows the session score', /You checked 4 questions and got \d right/.test(await page.textContent('#pq')) && !(await page.$('.lnav')));
    await go('#/progress'); await page.waitForSelector('main h1:has-text("Your progress")');
    ok('progress shows answered questions', /\d+ questions answered/.test(await page.textContent('main')));
    await page.screenshot({ path: OUT + '/l_progress.png', fullPage: true });
    // lesson walk: every screen of every lesson renders without errors and its figures load
    const lessons = await page.evaluate(async () => (await (await fetch('/api/course', { method: 'POST', headers: { 'content-type': 'application/json', 'x-dev-user': 'full.cadet@gmail.com' }, body: '{"data":{}}' })).json()).result.sections);
    let screens = 0, broken = [], emptyScreens = [];
    for (const s of lessons) for (const l of s.lessons) {
      for (let i = 0; i < l.screens; i++) {
        await go(`#/lesson/${s.section}/${encodeURIComponent(l.id)}/${i}`);
        await page.waitForFunction(n => document.querySelector('#jump') && +document.querySelector('#jump').value === n && document.querySelector('#scr'), i, { timeout: 15000 });
        await page.evaluate(() => document.querySelectorAll('#scr img').forEach(im => { im.loading = 'eager'; }));
        await page.waitForFunction(() => [...document.querySelectorAll('#scr img')].every(im => im.complete && im.naturalWidth), null, { timeout: 15000 }).catch(() => {});
        const r = await page.evaluate(() => ({ len: document.querySelector('#scr').textContent.trim().length, bad: [...document.querySelectorAll('#scr img')].filter(im => !im.naturalWidth).map(im => im.getAttribute('src')) }));
        if (r.bad.length) broken.push(`${s.section}/${l.id}/${i}: ${r.bad.join(' ')}`);
        if (r.len < 20) emptyScreens.push(`${s.section}/${l.id}/${i}`);
        screens++;
      }
    }
    ok('every lesson screen renders', emptyScreens.length === 0, emptyScreens.slice(0, 5));
    ok('every lesson figure loads', broken.length === 0, broken.slice(0, 5));
    ok('screens walked', screens > 1200, screens);

    // faculty: queue, analytics, export, bank edit draft
    await login('lecturer@training.example');
    await go('#/staff/queue'); await page.waitForSelector('.flagcard');
    const fc = page.locator('.flagcard').first();
    await fc.locator('[data-st]').selectOption('in_review'); await fc.locator('[data-rp]').fill('Thanks, we are rewording it.'); await fc.locator('[data-sv]').click(); await sleep(400);
    ok('faculty replies to a flag', (await page.textContent('#toast')).includes('Saved'));
    await page.screenshot({ path: OUT + '/l_queue.png', fullPage: true });
    for (const t of ['students', 'cohorts', 'questions', 'screens']) { await go('#/staff/' + t); await page.waitForSelector('#sv table'); }
    ok('analytics pages render', true);
    await go('#/staff/students'); await page.waitForSelector('#sx');
    const [dl] = await Promise.all([page.waitForEvent('download', { timeout: 15000 }), page.click('#sx')]);
    ok('export produces a file', /students\.(xlsx|csv)$/.test(dl.suggestedFilename()), dl.suggestedFilename());
    await page.screenshot({ path: OUT + '/l_students.png', fullPage: true });
    await go('#/staff/bank'); await page.waitForSelector('#bgo');
    await page.fill('input[data-f="q"]', 'S8-Q1'); await page.click('#bgo'); await sleep(500);
    await page.locator('a:has-text("S8-Q1")').first().click(); await page.waitForSelector('#eStem');
    const oldStem = await page.inputValue('#eStem');
    await page.fill('#eStem', oldStem + ' Give your answer in tonne-metres.'); await page.fill('#eNote', 'Units in the stem');
    await page.click('#eChk'); await page.waitForSelector('#eRes .callout');
    ok('editor check reports the key marks correctly', (await page.textContent('#eRes')).includes('The key marks as correct'));
    await page.screenshot({ path: OUT + '/l_editor.png', fullPage: true });
    await page.click('#eSave'); await page.waitForSelector('h2:has-text("Draft")');
    ok('faculty cannot approve', await page.locator('#dap').count() === 0);
    const draftUrl = await page.evaluate(() => location.hash);
    // owner approves
    await login('owner@gmail.com'); await go(draftUrl); await page.waitForSelector('#dap');
    await page.screenshot({ path: OUT + '/l_draft.png', fullPage: true });
    await page.click('#dap'); await page.waitForSelector('#eStem');
    ok('approved edit is live as version 2', (await page.inputValue('#eStem')).endsWith('tonne-metres.') && (await page.textContent('#sv h2')).includes('version 2'));
    // lesson edit
    await go('#/staff/lesson/9/9a'); await page.waitForSelector('#lTitle');
    await page.click('#lPrevBtn'); await sleep(200);
    ok('lesson editor preview renders', (await page.textContent('#lPrev')).length > 20);
    await page.fill('#lTitle', (await page.inputValue('#lTitle')) + ' (revised)'); await page.click('#lSave'); await page.waitForSelector('#dap');
    await page.click('#dap'); await sleep(800);
    await login('full.cadet@gmail.com'); await go('#/learn/9'); await page.waitForSelector('.lrow');
    ok('approved lesson change shows to students', (await page.textContent('main')).includes('(revised)'));
    await go('#/flags'); await page.waitForSelector('main h1');
    // phone
    const ph = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    await ph.route(/gstatic\.com|cdnjs/, r => r.abort());
    const pp = await ph.newPage(); pp.on('pageerror', e => errors.push('phone: ' + e.message));
    await pp.goto(BASE + '/#/home'); await pp.evaluate(() => localStorage.setItem('dapDevUser', 'full.cadet@gmail.com')); await pp.reload(); await pp.waitForSelector('#who span');
    for (const [h, f] of [['#/lesson/8/8b/3', 'l_phone_lesson'], ['#/practice', 'l_phone_practice'], ['#/progress', 'l_phone_progress']]) {
      await pp.evaluate(x => { location.hash = x; }, h); await sleep(900);
      ok('phone: no sideways scroll ' + h, !(await pp.evaluate(() => document.documentElement.scrollWidth > innerWidth)));
      await pp.screenshot({ path: `${OUT}/${f}.png`, fullPage: true });
    }
  } catch (e) { errors.push('TEST ABORTED: ' + e.message); await page.screenshot({ path: OUT + '/l_abort.png', fullPage: true }); }
  console.log(JSON.stringify({ pass: steps.filter(s => s.pass).length, fail: steps.filter(s => !s.pass), errors: errors.slice(0, 8) }, null, 1));
  await b.close();
})();
