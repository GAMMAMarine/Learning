# Changes

## 10/11/2026

1. **Section 0 figures.** 17 purpose-drawn figures, at least one on every information page (`public/content/s0/figs/S0-01.svg` to `S0-17.svg`). They are drawn by `tools/s0_figures.py` and placed by `tools/s0_place_figures.py`, which writes both the course content file and `functions/data/lessons.json`. The screen-layout and navigator figures are generic illustrations, labelled as such; nothing is copied from the official platform.
2. **Floating lesson navigation.** The lesson player has a panel fixed to the right of the screen with Next, Previous, Next lesson and Previous lesson. On a phone it becomes a bar along the bottom (Previous lesson, Previous, Next, Next lesson). Next and Previous move one screen; Next lesson and Previous lesson move to the neighbouring lesson, across sections. A lesson the student cannot open (taster access) is shown disabled. The arrow keys do the same (Shift + arrow for the lessons). The server's `lesson` call now also returns `prevLesson` and `nextLesson`.
3. **Spelling.** Every use of practice / practise was checked (590 in the app, lessons, questions and documents). British English uses "practice" for the noun and "practise" for the verb. No wrong use was found, so nothing was changed.
4. **No Gamma references.** Re-applied to this package: blueprint `mock-pattern`, question author and checker "Course author" and "Course review", the sign-in and coaching wording, and the lesson review notes.
5. **Demo build.** `tools/build_demo.js` with `demo_src/` builds the browser demo.

Tests on 10/11/2026: unit tests 21/21, exam journey 25/25, lessons journey 37/37 (12 new checks for the figures and the navigation), every-question walk 1,752 of 1,752 questions marked right when answered right, and 1,177 of 1,177 wrong answers marked wrong.

## 10/11/2026 (later): figures on every teaching screen, Section 1

Section 1 now has a figure on all 91 teaching screens: 40 new purpose-drawn figures (`S1-T01` to `S1-T40`) on the screens that had none, drawn by `tools/s1_figures.py` (shared helpers in `tools/figlib.py`) and placed by `tools/place_screen_figures.py 1 s1_figures <course content.json> functions/data/lessons.json`. Each was checked independently against its screen text. Sections 2 to 9 follow one at a time. Question, objective, summary and other non-teaching screens are unchanged.

## 10/11/2026 (later): Section 2

Section 2 now has a figure on all 46 teaching screens: 20 new figures (`S2-T01` to `S2-T20`, `tools/s2_figures.py`), each checked independently against its screen text.

## 10/11/2026 (later): Sections 3 to 9

Every teaching screen in Sections 3 to 9 now has a figure. New purpose-drawn figures, drawn by `tools/s3_figures.py` to `tools/s9_figures.py` and placed by `tools/place_screen_figures.py`:

| Section | New figures | Teaching screens with a figure |
|---|---|---|
| 3 Adjust course and speed | 31 (`S3-T01` to `S3-T31`) | 61 of 61 |
| 4 The sailings — ETA | 16 (`S4-T01` to `S4-T16`) | 33 of 33 |
| 5 Tidal information | 37 (`S5-T01` to `S5-T37`) | 66 of 66 |
| 6 Maintaining a deck watch | 55 (`S6-T01` to `S6-T55`) | 78 of 78 |
| 7 Hydrostatics | 19 (`S7-T01` to `S7-T19`) | 40 of 40 |
| 8 Transverse stability | 20 (`S8-T01` to `S8-T20`) | 47 of 47 |
| 9 Longitudinal stability | 13 (`S9-T01` to `S9-T13`) | 28 of 28 |

- Every number printed in a figure is recomputed by the `check()` in its module before the figures are written.
- On screens with a worked example ("try it first, then reveal the steps") the figure shows the method, not the worked numbers. No figure gives away the answer to the example that follows its screen.
- Each section's figures were reviewed independently against the screen text; the errors found were corrected before publishing.
- Problems found in the lesson text itself were reported, not changed.
- On the course review page, the Section 6 to 9 figures are bundled into each section's `figs_pack.json`, because the page had reached its file limit; Sections 0 to 5 keep separate files.
- `tools/figlib.py`: the self-test timeline now marks the end time when it is not a multiple of ten minutes.

Tests after Section 9 (10/11/2026): unit tests 21/21; exam journey 25/25; lessons journey 37/37; every-question walk 1,752 of 1,752 right answers marked right and 1,177 of 1,177 wrong answers marked wrong; every teaching screen in Sections 1 to 9 shows a loaded figure (490 of 490).

## 10/11/2026 (later): floating buttons in practice and mock exams

1. **Mock exam.** Next, Previous and Finish exam are now in a floating panel on the right of the screen, the same as the lesson navigation; on a phone they are a bar along the bottom (Previous, Finish exam, Next). Flag for review and the navigator are unchanged. The panel is hidden on the "Finish the exam?" page.
2. **Practice.** Check answer, Next, Previous and Finish are in the same floating panel.
   - **Check answer** marks the question, as before.
   - **Next** goes to the next question. Before an answer is checked it skips the question, which replaces the old Skip button.
   - **Previous** shows the questions already checked in this session again, read only, with their feedback.
   - **Finish** ends the session and shows the score, with "Start a new practice" and "See your progress".
3. The button under the practice filters now reads **Start practice** (was "Start practising").
4. On a phone the practice filters no longer push the page sideways: a long section name in the Section list made the page 684 px wide on a 390 px screen.

Tests: exam journey 26/26 (new check: the floating exam panel), lessons journey 42/42 (five new checks: the button label, the floating practice panel, Previous, Next back to the current question, Finish).

## 10/11/2026 (later): Home page practice button

The practice button on the Home page now reads **Start practice** (was "Practise"), the same as the button on the Practice page. "Practise weak areas" buttons are unchanged.

## 11/11/2026: practice Previous button

Previous only went back through questions that had been checked, so it stayed greyed out after skipped questions and on the first question checked. It now goes back through every question shown in the session, in order:
- a checked question is shown read only, with its feedback ("already checked");
- a skipped question can still be answered and checked ("skipped earlier");
- Next moves forward again, and past the last question fetches a new one.

Each question shows "Question n of this session". Tests: lessons journey 43/43 (new check: Previous back to a skipped question), exam journey 26/26.
