"""Places the Section 0 figures (tools/s0_figures.py) on the information pages.
usage: python3 tools/s0_place_figures.py <s0 content.json> [<lessons.json>]
Idempotent: removes earlier S0-* figure blocks first. In content.json src is figs/<name>.svg;
in lessons.json (the app's data) it is content/s0/figs/<name>.svg, as the importer writes it."""
import json, sys
# lesson id, page index, insert position (block index), figure, caption, alt, max width
PLACE = [
 ('0-about', 0, 2, 'S0-01', 'A typical screen layout: the figure on the left, the question on the right, the navigator along the bottom. Illustration only.', 'Illustration of an assessment screen with a chart figure panel on the left, a multiple-choice question on the right, a navigator of 37 positions along the bottom and the time remaining at the top right.', 760),
 ('0-about', 1, 0, 'S0-02', '36 questions, 90 minutes, 27 marks to pass.', 'Three tiles: 36 questions, 90 minutes, 27 to pass (75%), and a row of 36 squares in three groups of 12 with 27 shaded to show the marks needed.', 760),
 ('0-about', 2, 1, 'S0-03', 'The three sections of 12 questions follow a voyage from departure to arrival.', 'A ship track from a departure port to an arrival port passing through Section 1 before the vessel sails, Section 2 during the voyage and Section 3 arrival in port.', 760),
 ('0-types', 0, 0, 'S0-04', 'The nine question types, each answered by selecting, dragging or clicking.', 'Nine cards showing small diagrams of multiple choice, multiple response, True/False set, matching, inline choice, inline gap match, drag and drop, graphic gap match and hotspot questions.', 760),
 ('0-types', 1, 2, 'S0-05', 'One wrong or missing option loses the whole mark.', 'Table of options A to E with A, C and D correct. Candidate 1 selects A, C and D and scores 1 mark; candidate 2 misses D and scores 0; candidate 3 also selects E and scores 0.', 760),
 ('0-types', 2, 2, 'S0-06', 'Everything is answered by selecting, dragging or clicking.', 'Two panels: you answer by selecting, dragging and clicking; there is no drawing tool on screen, no GZ-curve or radar plotting, no typing of answers and no answer checking in the formal exam.', 760),
 ('0-day', 0, 0, 'S0-07', 'In a college room with an invigilator, or at home with a remote proctor: the same assessment.', 'Left: a college room with rows of computers and an invigilator. Right: a candidate at home at a laptop, linked to a remote proctor. Below: same paper, timer, question types and marking.', 760),
 ('0-day', 1, 0, 'S0-08', 'The sequence on the day.', 'Seven steps: integrity check, log in, confirm your name, wait 5 to 10 minutes, start the 90-minute timer, the declaration at position 1 then questions 1 to 36, and answers accepted automatically at 90 minutes.', 760),
 ('0-day', 2, 0, 'S0-09', 'What you may and may not have.', 'Allowed: a non-programmable calculator, a ruler and scrap paper or the login sheet. Not allowed: a programmable calculator, a phone at your desk, a smart watch, notes or books, other programs or screens, and help from anyone.', 760),
 ('0-day', 3, 1, 'S0-10', 'The navigator: the declaration (D) and questions 1 to 36. Illustration only.', 'A row of 37 boxes, D (the declaration, position 1) then questions 1 to 36, grouped into three sections, with answered boxes shaded, two flagged with a dot, question 9 not answered and question 15 outlined as the one on screen.', 900),
 ('0-invig', 0, 1, 'S0-11', 'Integrity software checks the computer, then an invigilator or a remote proctor supervises.', 'A laptop with a tick for the integrity check, leading to two boxes: an invigilator in a college room, and a remote proctor watching through the webcam and microphone at home.', 760),
 ('0-invig', 1, 0, 'S0-12', 'In a college room: only the non-programmable calculator, ruler and scrap paper on the desk.', 'A desk seen from above with a screen, keyboard, mouse, non-programmable calculator, ruler and scrap paper ticked; beside it a phone, a smart watch and notes crossed out.', 760),
 ('0-invig', 2, 0, 'S0-13', 'At home: get ready before the day.', 'Six ticked tiles: read your joining instructions, install the software and run the system check, test the webcam and microphone, stable internet with a cable, a quiet private room, and the photo ID named in your instructions. Not on a tablet or phone.', 760),
 ('0-invig', 3, 0, 'S0-14', 'At home on the day: light in front, face in view, desk clear, computer plugged in.', 'Side view of a candidate at a desk facing a laptop webcam, a lamp in front of the candidate, a crossed-out window behind, the laptop plugged in, and a checklist of what to have and not to have.', 760),
 ('0-invig', 4, 1, 'S0-15', 'What can end your attempt.', 'Five red cards: a ringing phone, help from anyone or, at home, another person in the room, notes or devices, other programs or a second screen, and leaving the camera view or a voice off camera.', 760),
 ('0-time', 0, 2, 'S0-16', 'About 1 minute to read, 30 seconds to think and 1 minute to calculate; quick questions take less.', 'Bar chart on a 0 to 3 minute scale: a calculation question split into read about 1 minute, think about 30 seconds and calculate about 1 minute; a quick reading question well under 2 minutes; a dashed line at the 2½ minute average.', 760),
 ('0-time', 1, 0, 'S0-17', 'Suggested checkpoints: question 12 by 30 minutes, question 24 by 60 minutes, question 36 by 85 to 88 minutes.', 'A 0 to 90 minute timeline divided into the three sections, with markers at 30 minutes (question 12), 60 minutes (question 24) and 85 to 88 minutes (question 36, then check).', 760),
]

def apply(lessons, prefix):
    by = {l['id']: l for l in lessons}
    for l in lessons:
        for pg in l.get('info', []):
            pg['blocks'] = [b for b in pg['blocks'] if not (b.get('kind') == 'figure' and str(b.get('id', '')).startswith('S0-'))]
    for lid, pi, pos, fid, cap, alt, mw in sorted(PLACE, key=lambda x: -x[2]):
        pg = by[lid]['info'][pi]
        pg['blocks'].insert(min(pos, len(pg['blocks'])), {'kind': 'figure', 'id': fid, 'src': f'{prefix}figs/{fid}.svg', 'caption': cap, 'alt': alt, 'max_width': mw, 'added': True})

src = sys.argv[1]
d = json.load(open(src, encoding='utf8')); apply(d['lessons'], ''); json.dump(d, open(src, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
if len(sys.argv) > 2:
    L = json.load(open(sys.argv[2], encoding='utf8')); apply(L[0]['lessons'], 'content/s0/')
    open(sys.argv[2], 'w', encoding='utf8').write(json.dumps(L, ensure_ascii=False, separators=(',', ':')))
print('placed', len(PLACE), 'figures')
