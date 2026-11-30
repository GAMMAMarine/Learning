# DAP Learn & Practice

Gamma Marine's own web app for MCA OOW (Unlimited) digital assessment preparation (full platform, 28/10/2026).

- **Students:** Google (Gmail) sign-in, admin-added only. Without an access code they get Section 0, the first lesson of each section and 27 taster questions. With a code they get:
  - all 58 lessons (1,235 screens);
  - section and weak-area practice;
  - mock exams: a different 36-question paper each time, marked on the server, with feedback;
  - a progress page with a readiness indicator;
  - feedback and flags everywhere, and My flags.
- **Faculty:** student, cohort, question and screen analytics with Excel export; the review queue; question bank and lesson drafts.
- **Admin:** everything, plus approving drafts (with version history), people, access codes, settings and the AI-coaching switch (off).

| Folder | What it holds |
|---|---|
| `public/` | The website (own brand). It never receives an answer key before the question is answered or the exam submitted. |
| `functions/` | The server functions. `functions/data/` holds the bank and lessons, which are read on the server only. |
| `firestore.rules` | Denies all direct database access from browsers. |
| `tools/` | `import_content.js` (content import and checks), `devserver.js` (local test server), `build_demo.js` (the browser demo), `s0_figures.py` and `s0_place_figures.py` (the Section 0 figures), `s1_figures.py` to `s9_figures.py` with `figlib.py` (the teaching-screen figures for Sections 1 to 9) and `place_screen_figures.py` (places them in the course content and `functions/data/lessons.json`). |
| `course_page/` | The course review page's changed files: index.html, and each section's `content.json` with its new figures (Sections 0 to 5 in `figs/`, Sections 6 to 9 in `figs_pack.json`). Media files not listed are unchanged in the published page. |
| `demo_src/` | The demo's in-page entry point and the stand-ins for fs, path and crypto. |
| `test/` | Unit tests, browser journeys, the every-question and every-screen walks, and the marking-agreement check. |
| `docs/` | `DEPLOY.md`, `QUESTION_RECORD.md`, `RULES.md` (IPR and quality), `IMPORT_REPORT.md`, `TEST_REPORT.md`, `CHANGES.md`. |

Start with `docs/DEPLOY.md`.
