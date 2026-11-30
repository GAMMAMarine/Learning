# Test report: full platform

Date: 28/10/2026. Build: DAP Learn & Practice, full platform. It covers sign-in, roles and access, lessons, practice, mock exams, progress, feedback and flags, the review queue, analytics and export, the question bank and lesson editors, and AI coaching (built, switched off).

## What was tested and the results

| Test | What it checks | Result |
|---|---|---|
| Unit tests: exam and access (`test/service.test.js`, 11 groups) | <ul><li>Sign-in rules: Google only, verified email, allowlist, Gmail for students.</li><li>Roles, plus the owner and self-demotion guards.</li><li>Access codes: single and multi-use, expiry, withdrawal, no double use, extension, throttling, parallel redemption.</li><li>Exam rules: 36 questions in 3 × 12, resume, 90-minute deadline, save validation, late saves, marking, review with reasoning for wrong answers only, auto-submit, daily limit.</li><li>Race conditions, staff views and answer secrecy.</li></ul> | 11 / 11 pass, run repeatedly |
| Unit tests: everything else (`test/learn.test.js`, 10 groups) | <ul><li>Lesson access with and without a code; lessons sent with no keys.</li><li>Lesson checks, 80% end-of-lesson completion, time on task, error log.</li><li>Practice: filters, marking, fresh questions first, weak areas, non-exam pool setting.</li><li>Mock exams avoid questions already practised.</li><li>Readiness and badges.</li><li>Feedback counters, flags, review queue, replies.</li><li>Student, cohort, question and screen analytics.</li><li>Editors:<ul><li>loading the content;</li><li>faculty drafts, admin approval and version history;</li><li>stale drafts refused, broken keys refused;</li><li>new question numbering, retiring;</li><li>lesson drafts.</li></ul></li><li>Coaching: off by default; when on, grounded, logged, flaggable and off during exams.</li><li>The review fixes listed below.</li></ul> | 10 / 10 pass, run repeatedly |
| Answer secrecy | No key, reasoning, distractor note, answer figure or hold reaches the browser before the question is answered or the exam submitted. Checked in unit tests and in the browser's network traffic. | Pass |
| Marking agreement (`test/diff_mark.js`) | Server marking against the approved course app on 15,350 answers. | 15,350 / 15,350 agree |
| Every question through the controls (`test/ui_all.js`) | All 1,752 questions that can be served (bank, taster and lesson practice) answered through the real controls and marked correct by the server. Wrong choices marked wrong. | 1,752 / 1,752 correct; 1,177 / 1,177 wrong answers marked wrong |
| Exam journey in a browser (`test/e2e.js`), 25 checks | Admin adds people and makes codes; taster; code redemption; declaration; 30 questions answered through the controls; flag; reload and resume; submit page; 30/36 with 6 reasoned reviews; second paper with no repeats; time-out auto-submit; phone layout; faculty review. | 25 / 25 pass |
| Learning journey in a browser (`test/e2e_learn.js`), 25 checks | <ul><li>Admin loads content.</li><li>Taster student: lessons locked and open as set; a lesson question answered and marked; thumbs; flag; locked lesson and practice refused.</li><li>Full student: practice session, progress page.</li><li><b>Every one of the 1,235 lesson screens opened, and every figure loaded.</b></li><li>Faculty: reply in the review queue; analytics pages; export file; question edit checked and saved as a draft, which faculty cannot approve.</li><li>Admin: approves it (live as version 2); lesson edit approved and seen by students.</li><li>Phone layouts with no sideways scroll.</li></ul> | 25 / 25 pass |
| Independent code review (separate reviewer, two rounds at each stage) | Leaks, access holes, races, Firestore limits, cost traps, XSS, broken flows. | Exam stage: 14 findings, all fixed. Full platform: 10 findings, all fixed and retested (see below). No key leaks to students or access holes found. |

### Findings from the full-platform review, now fixed

1. A stale lesson draft could overwrite a newer approved one. It is now refused.
2. A wrongly shaped saved answer, or a question type changed after an exam, could stop the exam result from opening. Answers are now checked per question type, and the review and marking use the question exactly as it was served.
3. With coaching switched on, the coach could have been given keys of questions the student had not answered. It now gets keys only for questions the student has answered.
4. Two quick clicks or beats could be counted twice. These are now done in transactions, and time credited is the time actually elapsed (at most a minute).
5. A student's error logs could grow past the database's 1 MiB limit. They are now stored per section with caps.
6. Screen views counted minutes, a free student could mark a locked lesson complete, and days were split at 05:30 India time. All three are fixed; days now follow India time.
7. Lesson validation had gaps: empty screens, end-check questions that cannot be marked, error-log columns, and an unescaped timer value. All are fixed.
8. Practice pools were recomputed on every request. They are now computed once per content load, and server memory is reduced to 512 MiB.
9. Odd ids such as "constructor" caused internal errors. They now return "not found".
10. Smaller issues: SVG answer figures now display, and internal editorial notes are no longer sent to students.

## Known limits (please read)

1. **Not yet run on real Firebase.** The official Firebase emulators could not be downloaded here. The server code was tested against a local stand-in that enforces the database rules that matter here: read-before-write in transactions, no empty updates, no nested arrays, no empty field names, and batches of at most 500. It does not enforce the 1 MiB document limit, transaction retries or index requirements; all queries were checked against `firestore.indexes.json` by hand. After the first deployment, do one real run:
   - sign in and load the content;
   - add a student and redeem a code;
   - open a lesson and answer a question;
   - practise;
   - sit and submit an exam;
   - open the analytics and the review queue as faculty;
   - approve one draft.
2. **"Why each wrong option is wrong" notes:** 142 of 1,543 bank questions have them. You will add the rest later; until then the review shows the reasoning.
3. **386 exam-pool questions also appear as lesson quick checks or end checks.** Answering them in a lesson shows their key, as lessons should. Mock exams therefore prefer questions the student has not yet seen in lessons or practice. With the practice setting on "questions outside the exam pool only", these lesson questions still reveal their keys.
4. **Hotspot questions** are answered from a numbered list beside the figure, as in the approved course app.
5. **Drag tokens** can be placed more than once in every drag question.
6. **Scale:** the student and cohort analytics read every student's progress on each view. This is fine for hundreds of students; for thousands, add summary rows.
7. **Lesson editing** is screen by screen in JSON with a live preview, not a visual editor. Questions are edited in a form.
8. **AI coaching is built but off.** Switching it on needs an Anthropic API key (see DEPLOY.md). The grounding and safety rules are tested with a stand-in model; the real model has not been called from here.
9. **Before launch:** a solicitor should confirm the IPR rule, and a privacy notice for students' data should be published.

## Sign-off

Test report for approval by Jaz: ____________  Date: __/__/____
