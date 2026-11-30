# Putting DAP Learn & Practice live (Firebase)

Version 2.0, 28/10/2026 (full platform). This takes about an hour the first time. It needs a Google account that will own the project, a payment card for the Firebase Blaze plan, and a computer with Node.js 22.

## 1. Create the project (in a browser)

1. Go to console.firebase.google.com and select **Add project**. Name it, for example, `gamma-dap`. Google Analytics is optional.
2. Select **Upgrade** and choose the **Blaze (pay as you go)** plan. Cloud Functions, which do the marking, need it. Under the billing account in Google Cloud, set a **budget alert** (for example, £20 a month).
   - Firebase's free monthly quotas still apply on Blaze. A pilot with a few dozen students usually stays inside them. This is not guaranteed, so check the usage page in the first weeks.
3. **Build → Authentication → Get started → Sign-in method → Google → Enable.** Set the support email, then save.
4. **Build → Firestore Database → Create database.** Choose location **asia-south1 (Mumbai)** and **production mode**.
5. **Project settings → General → Your apps → Web (</>).** Register an app named `DAP web` and tick **Also set up Firebase Hosting**. You do not need to copy the config, because the app reads it from Hosting automatically.

## 2. Deploy (on the computer)

```bash
npm install -g firebase-tools
firebase login                      # sign in as the project owner
cd dapapp
# put your project id in .firebaserc in place of YOUR-FIREBASE-PROJECT-ID
cp functions/.env.example functions/.env
# edit functions/.env: OWNER_EMAILS=your.address@gmail.com   (these accounts are always admin)
cd functions && npm install && npm test && cd ..
firebase deploy
```

`firebase deploy` uploads four things:
- the website (`public/`);
- the 53 server functions in Mumbai, plus the 30-minute clean-up that submits any attempt left running after its time ran out;
- the database rules, which deny all browser access;
- the indexes.

At the end it prints the site address, `https://<project-id>.web.app`.

## 3. First use

1. Open the site and sign in with Google using the owner address. You are an admin.
2. **Staff → Settings → Load content into the database.** This copies the bank and the lessons into the database, once; it takes about a minute. Until you do it, everything works but the question bank and lesson editors are read-only.
3. **Staff → People:** paste one person per line, in the form `email, name, cohort, role`. Students must use a Gmail address. Faculty and admins can use any Google account. You can also set a student's access end date here.
4. **Staff → Access codes:** generate codes, choosing the number of uses, the days of access, the redeem-by date and the cohort. Students who sign in without a code get Section 0, the first lesson of each section and the taster questions.
5. **Staff → Settings:** check the blueprint (mock-pattern), the practice pool, the taster lessons and the coaching switch.

## 4. Custom address (optional)

To use an address such as `dap.gammamarine.com`, follow **Hosting → Add custom domain**. Then add the domain under **Authentication → Settings → Authorised domains**, or Google sign-in will refuse it.

## 5. Changing content

- **Day to day:** edit questions and lessons in **Staff → Question bank / Lessons**. Faculty and admins save drafts. An admin approves a draft under **Staff → Drafts**, and it goes live for everyone within 30 seconds. Every approved change keeps the previous version.
- **Re-importing a whole section from Word (before you load the content):** run
  ```bash
  node tools/import_content.js <platform/build/content> <platform/build_svgsrc> <mocks/rejected_ids.json>
  cd functions && npm test && cd ..
  firebase deploy --only functions,hosting
  ```
  and read `docs/IMPORT_REPORT.md`. After the content is in the database, the database copy is the one used, so make changes in the editors instead.

## 5a. Switching on AI coaching (later)

1. Create an Anthropic API key in the Claude Console and add `ANTHROPIC_API_KEY=...` to `functions/.env`.
2. Run `firebase deploy --only functions`.
3. Under **Staff → Settings**, tick **AI coaching**.

The coach answers only from the approved lessons and bank. It is off during mock exams, students can ask 30 questions a day, and every answer can be flagged. Usage is billed by Anthropic.

## 6. Testing on your own computer (no Firebase needed)

```bash
node tools/devserver.js 5055        # open http://127.0.0.1:5055 ; owner@gmail.com is the test admin
```

Sign-in is simulated in this mode, and the data is lost when the server stops.

The automatic tests are as follows:
- `node --test test/service.test.js test/learn.test.js` checks roles, codes, the exam rules, answer secrecy, lessons, practice, progress, flags, analytics, the editors and the coach switch.
- With the dev server running, `node test/e2e.js <folder>` takes the exam journey in a browser.
- With the dev server running, `node test/e2e_learn.js <folder>` takes the lessons, practice, flags, analytics and editor journey, and opens every lesson screen.
- With the dev server running, `node test/ui_all.js` answers every question through the controls.
- With the course artifact served on port 8765, `node test/diff_mark.js` checks the marking against the approved course app.

## What the owner looks after

- Billing and the budget alert.
- The owner address in `functions/.env`. Changing it needs a redeploy.
- Keeping students' data private: the database holds names, Gmail addresses, cohorts, sign-in times and exam answers. Publish a privacy notice before launch. Gamma's data-protection adviser should approve it.
