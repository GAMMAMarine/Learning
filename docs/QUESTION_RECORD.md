# The question record

Version 1.0, 28/10/2026. Every question in the bank is held as one record in this form. The server checks records with `functions/src/record.js` when it imports them. An **error** stops a question being served. A **gap** lets the question be used, but it is reported until someone closes it.

## Fields

| Field | Required | Rule |
|---|---|---|
| `id` | Error if missing | Unique and never reused, for example `S8-Q47` (syllabus section and bank number). |
| `syllabus_section` | Error | 1 to 9. |
| `outcome` | Error | One of the 31 syllabus outcomes, 1a to 9a. |
| `subsection` | Gap | The section of the course notes that teaches it. The review points the student to it. |
| `voyage_section` | Error | 1 before the vessel sails, 2 during the voyage, 3 arrival in port. The paper builder uses it. |
| `type` | Error | One of nine: `mc` multiple choice, `mr` multiple response, `tf_set` True/False set, `dd` drag and drop, `ggm` graphic gap match, `mp` matching, `igm` inline gap match, `hs` hotspot, `ic` inline choice. |
| `level` | Error | 1 Foundation (recognise and apply one fact), 2 Exam standard (apply in a scenario, one step), 3 Advanced (multi-step or analysis). |
| `stem` | Error | Simple English. Abbreviations written out. Only the data needed, stated directly, with the formula given where a calculation is needed. |
| `instruction` | Gap | For example "Select one alternative." |
| `images` | When used | Question figures. A figure never prints the answer or the method. |
| Options by type | Error | `options` (mc, mr: 4 to 7, at most 8, "None of the given options" where suitable); `statements` (tf_set: about 4); `rows` + `columns` (mp); `objects` + `positions` (dd, ggm); `tokens` + `text_with_gaps` (igm); `dropdowns` + `text_with_gaps` (ic); `regions` (hs). |
| `key` | Error | The correct answer(s). It must mark as correct when the server marks it. The import checks every key. |
| `answer_text` | Gap | The key as the student reads it. |
| `reasoning` | Error | Why the key is right, step by step, with the working for calculations. |
| `why_wrong` | Gap | **Why each wrong option is wrong**, and which error it represents. Give it per option: a map from option letter to note for mc and mr, or a list for the other types. |
| `reasoning_images` | Optional | Answer figures. They are shown only after the attempt is submitted and are never served before. |
| `enemies` | Optional | Questions that must not appear in the same paper because one cues the other. |
| `source` | Gap | The bank version and the regulation or publication relied on. |
| `author`, `checker`, `record_date` | Gap | Who wrote it, who checked it, and the date in dd/mm/yyyy. |
| `status` | Error | draft, checked, approved or retired. Only approved questions are served. |
| `version` | Auto | Goes up with each approved change. |
| `exam_eligible` | Set at import | True only when the question passes every exam check (below). |
| `taster` | Set at import | One of the 27 taster questions. A taster question is never an exam question. |

## Kept out of the exam pool

A question stays out of the exam pool when any of these applies:

- it is not approved;
- it is marked not suitable for the exam;
- it cannot be marked automatically (for example, its drop areas have not been drawn);
- it is under review;
- it was rejected in the mock review;
- it is used as a worked example in the lessons, so students have already seen its answer;
- its figure prints the answer or the method;
- its key does not mark as correct.

The import lists the count for each reason in `docs/IMPORT_REPORT.md`.

## Where the bank stands (import of 28/10/2026)

- 1,543 questions imported, with no record errors.
- 1,111 are in the exam pool. 27 are taster questions.
- Every key marks as correct on the server.
- The server marking was checked against the approved course app on 15,350 answers (keys, near misses and random answers), and the two agreed on every one.
- Every question that can be served (1,752: bank, taster and lesson practice) was answered through the app's controls and marked correct.
- **Gap: 1,401 questions have no per-option `why_wrong` notes.** Their reasoning often explains the wrong options in prose. Until the notes are written, the post-exam review shows that reasoning.
