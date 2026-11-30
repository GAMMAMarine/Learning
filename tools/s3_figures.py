"""Section 3 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s3_figures.py <out dir>
Each figure illustrates only what its screen's text says; every compass figure is recomputed in check() below."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *

FIGS = {}


def fig(screen, fid, caption, alt):
    def deco(fn):
        FIGS[screen] = (fid, fn, caption, alt); return fn
    return deco


def check():
    """the arithmetic behind the compass figures (east +, west -)"""
    err = lambda dev, var: dev + var
    assert err(4.0, -6.0) == -2.0 and 258 + err(4.0, -6.0) == 256 and 100 + err(4.0, -6.0) == 98      # 3c.25
    assert 258 + err(-3.0, -6.0) == 249 and 258 - err(4.0, -6.0) == 260 and 258 + err(4.0, 6.0) == 268  # slips
    assert 110 - err(4.0, -6.0) == 112                                                                   # 3c.19
    assert abs(err(-2.5, 6.0) - 3.5) < 1e-9 and 200 + 3.5 == 203.5 and 200 - 3.5 == 196.5              # 3c.5
    assert -20 + 6 * 8 == 28                                                                             # 3c.8 (minutes)
    assert 100 - 5 == 95 and 100 + 5 == 105                                                              # 3c.2: 105(C) -> 100(T); 095(C) -> 090(T)
    assert 100 - 3 == 97 and 95 + 3 == 98                                                                # 3d.2
    assert 112 - err(4.0, -2.0) == 110 and 112 - err(-4.0, -2.0) == 118 and 118 + err(4.0, -2.0) == 120  # 3d.9
    assert 3.0 - (-5.5) == 8.5                                                                           # 3c.32
    assert abs(3 * 20 / 60 - 1.0) < 1e-9 and 30 / 2.5 == 12                                               # 3b.2
    assert 60 + 1.5 == 61.5                                                                              # 3c.29


# ---------------- Start here ----------------
@fig('3-intro.2', 'S3-T01', 'One watch, all four outcomes: fix the ship (3a), decide how to regain the track (3b), convert the true course for the helmsman (3c), and adjust when the error changes (3d).',
     'Four numbered steps along a coastal leg: 3a a fix from two lighthouses and a headland; 3b the fix is a little to starboard of the track, so decide how to get back and allow for the stream; 3c the true course from the chart is converted to a magnetic or gyro course for the helmsman; 3d the variation changes or a transit shows a new gyro error, so the course is adjusted.')
def f01():
    g = head('One watch, four outcomes')
    steps = [('3a  Fix the ship', 'from two lighthouses and a headland'), ('3b  Back to the track', 'the fix is to starboard: how to get back, how much to allow for the stream'),
             ('3c  Convert the course', 'true course from the chart into a compass or gyro course for the helmsman'), ('3d  The error changes', 'new variation, or a transit shows a new gyro error: adjust the course')]
    g += flow_v(20, 56, 560, steps, gap=14, h=62, num=False)
    return svg(W, 56 + 4 * 76 + 4, g, 'Section 3 sequence')


@fig('3-intro.3', 'S3-T02', 'The four outcomes of Section 3.',
     'Four tiles: 3a plot the position using position lines from charted objects; 3b adjust course and/or speed to comply with the passage plan; 3c convert true to compass and back, for the ship’s head and bearings, using standard and gyro compass errors; 3d adjust the course for a change in compass error.')
def f02():
    g = head('Section 3: four outcomes', 'Adjust course and speed to take account of passage plan requirements')
    rows = [('3a', 'Plot the position from position lines of charted objects'), ('3b', 'Adjust course and/or speed to comply with the plan'),
            ('3c', 'Compass and gyro errors: true to compass and back, for the head and bearings'), ('3d', 'Adjust the course for a change in compass error')]
    for k, (ref, s2) in enumerate(rows):
        y = 78 + k * 70
        g += r(20, y, 560, 60, LIGHT, 'none', 0, 9) + r(20, y, 60, 60, NAVY, 'none', 0, 9) + t(50, y + 37, ref, 18, '#fff', 700, 'middle')
        g += tl(94, y + 26 - (len(wrapw(s2, 58)) - 1) * 8 + 8, wrapw(s2, 58), 14, INK, 600, lh=17)
    return svg(W, 78 + 4 * 70 + 4, g, 'Section 3 outcomes')


@fig('3-intro.4', 'S3-T03', 'Where the marks are: 3c and 3d normally have at least one question in every paper; 3a and 3b are tested as judgement, with no plotting.',
     'Left: 3a and 3b: no plotting, no sailings, no current triangle; simple speed, time and distance may be asked; scenario multiple response. Right, highlighted: 3c and 3d, always important, normally at least one question in every paper: true heading from a deviation card or curve, true bearing of a light, variation versus deviation, gyro error.')
def f03():
    g = head('How Section 3 is examined')
    g += r(20, 52, 270, 300, LIGHT, 'none', 0, 10) + t(36, 80, '3a and 3b', 16, NAVY, 700)
    ck, _ = checklist(36, 110, [(False, 'No plotting'), (False, 'No sailings or current triangle'), (True, 'Simple speed, time and distance may be asked'), (True, '"What action should she take?" multiple response')], 240, 26, 13)
    g += ck
    g += r(310, 52, 270, 300, NAVY, 'none', 0, 10) + t(326, 80, '3c and 3d', 16, '#fff', 700) + t(326, 102, 'normally at least one in every paper', 12.5, '#dbe7f5', 600)
    items = ['True heading from a deviation card or curve', 'True bearing of a lighthouse', 'Variation versus deviation', 'Gyro error given or changing: find the course or bearing']
    y = 132
    for s2 in items:
        ls = wrapw(s2, 30)
        g += c(332, y - 4, 3.5, ACC, ACC, 0) + tl(344, y, ls, 13, '#fff', 600, lh=16); y += len(ls) * 16 + 16
    return svg(W, 366, g, 'How Section 3 is examined')


@fig('3-intro.5', 'S3-T04', 'The wrong options are built from real slips. Worked on 3c.25 (head 100°(C), bearing 258°(C), variation 6°W, Card No. 2): only 256.0°(T) is right.',
     'Four options for the true bearing: 256.0 degrees true, correct, ticked; 260.0, the error applied the wrong way; 268.0, the variation named east instead of west; 249.0, the card read at the bearing instead of the ship’s head. Each wrong one is labelled with its slip.')
def f04():
    g = head('Every wrong option is a real slip', 'Head 100°(C), bearing 258°(C), variation 6°W, card 4.0°E at the head')
    opts = [('256.0°(T)', True, 'error 2.0°W applied correctly'), ('260.0°(T)', False, 'error applied the wrong way'), ('268.0°(T)', False, 'variation named E instead of W'),
            ('249.0°(T)', False, 'card read at the bearing (3.0°W), not the head')]
    for k, (a, ok, why) in enumerate(opts):
        y = 84 + k * 66
        g += r(20, y, 560, 56, OKBG if ok else NOBG, 'none', 0, 9) + (tick(44, y + 28, 0.8) if ok else cross(44, y + 28, 0.8))
        g += t(70, y + 35, a, 18, OK if ok else NO, 700) + t(200, y + 34, why, 13.5, INK, 600)
    g += r(20, 352, 560, 44, LIGHT, 'none', 0, 9) + t(300, 380, 'Matching an option proves nothing: work the signs, then sense-check', 13.5, NAVY, 700, 'middle')
    return svg(W, 410, g, 'Distractors from slips')


@fig('3-intro.6', 'S3-T05', 'The route through Section 3. Lessons 3c and 3d carry the most marks.',
     'Five tiles: lesson 3a position lines, three-bearing fix, cocked hat, doubtful fix, primary means; 3b set, rate and drift, leeway, regaining the track, speed for the plan, who decides; 3c variation, deviation, compass error, the card and curve, compass to true and back, bearings, the gyro, highlighted as most marks; 3d adjusting the course when the error changes, highlighted; review: memory card, 16-question self-test, error log.')
def f05():
    g = head('How to work through Section 3')
    rows = [('3a', 'Position lines, three-bearing fix, cocked hat, doubtful fix, primary means', False), ('3b', 'Set, rate, drift; leeway; regaining the track; speed for the plan; who decides', False),
            ('3c', 'Variation, deviation, error; card and curve; compass to true and back; bearings; gyro', True), ('3d', 'Adjusting the course when the error changes', True),
            ('Review', 'Memory card, 16-question self-test, error log', False)]
    for k, (ref, s2, hot) in enumerate(rows):
        y = 52 + k * 70
        g += r(20, y, 560, 60, ACCBG if hot else LIGHT, 'none', 0, 9) + r(20, y, 72, 60, ACC if hot else NAVY, 'none', 0, 9) + t(56, y + 36, ref, 15, INK if hot else '#fff', 700, 'middle')
        ls = wrapw(s2, 56)
        g += tl(104, y + 34 - (len(ls) - 1) * 8, ls, 13, INK, 600, lh=16)
    g += t(20, 52 + 5 * 70 + 14, 'Keep Deviation Card No. 2 open for 3c and 3d: east +, west −, one formula.', 13, MUTED, 600)
    return svg(W, 52 + 5 * 70 + 28, g, 'Section 3 route')


# ---------------- 3a ----------------
@fig('3a.2', 'S3-T06', 'One position line is not a position; two that cross give a fix. Schematic.',
     'Left: a single bearing line from a lighthouse; the ship is somewhere along it. Right: a second position line from another charted object crosses the first: the crossing is the fix.')
def f06():
    g = head('Position line, then fix', 'Schematic')
    for k in range(2):
        x0 = 20 + k * 290
        g += r(x0, 70, 270, 260, SEA, 'none', 0, 10)
        g += p(f'M{x0} 70 H{x0 + 270} V120 Q{x0 + 180} 110 {x0 + 120} 132 Q{x0 + 60} 150 {x0} 136 Z', LAND, LANDLINE, 1.6)
        L1 = (x0 + 60, 128)
        g += lighthouse(L1[0], L1[1], 0.8)
        g += ln(L1[0], L1[1], x0 + 210, 320, NAVY, 2)
        if k == 0:
            for f in (0.35, 0.55, 0.75):
                xx, yy = L1[0] + (150) * f, L1[1] + (192) * f
                g += ship_icon(xx, yy, 0, 0.55, '#9fb0c2')
            g += t(x0 + 135, 352, 'One line: she is somewhere on it', 13, INK, 700, 'middle')
        else:
            T = (x0 + 230, 116)
            g += place(T[0], T[1], r(-6, -16, 12, 16, '#fff', INK, 1.5, 1) + p('M-8 -16 L0 -24 L8 -16', 'none', INK, 1.5))
            fx, fy = L1[0] + 150 * 0.55, L1[1] + 192 * 0.55
            g += ln(T[0], T[1], fx - (T[0] - fx) * 0.3, fy - (T[1] - fy) * 0.3, NAVY, 2)
            g += c(fx, fy, 7, 'none', NO, 2.4) + t(fx + 12, fy + 18, 'Fix', 13, NO, 700)
            g += t(x0 + 135, 352, 'Two lines cross: a fix', 13, INK, 700, 'middle')
    return svg(W, 366, g, 'Position line and fix')


@fig('3a.8', 'S3-T07', 'Position lines ranked, best first. The sextant rows are not examined in the DAP.',
     'A ladder from best to worst: highest, transit; high, radar range of a steep-to identified object, and horizontal sextant angle (not examined); good, visual compass bearing, and vertical sextant angle (not examined); moderate, rising or dipping range of a light; low, line of soundings; lowest, radar bearing.')
def f07():
    g = head('Position lines, best first', 'Learn the top and the bottom first')
    rows = [('Highest', ['Transit (no compass error)'], OK), ('High', ['Radar range, steep-to, identified', 'Horizontal sextant angle*'], '#4c9a6a'),
            ('Good', ['Visual compass bearing', 'Vertical sextant angle*'], BLUE), ('Moderate', ['Rising or dipping range of a light'], ACC), ('Low', ['Line of soundings (cross-check)'], '#d38b4a'), ('Lowest', ['Radar bearing (beam width)'], NO)]
    for k, (lvl, items, col) in enumerate(rows):
        y = 76 + k * 52
        g += r(20, y, 110, 44, col, 'none', 0, 8) + t(75, y + 28, lvl, 14, '#fff', 700, 'middle')
        g += r(138, y, 442, 44, LIGHT, 'none', 0, 8) + t(152, y + 28, '   ·   '.join(items), 13.5, INK, 600)
    g += t(20, 76 + 6 * 52 + 16, '* Sextant work is not examined in the DAP.', 12.5, MUTED, 600)
    return svg(W, 76 + 6 * 52 + 30, g, 'Position lines ranked')


@fig('3a.16', 'S3-T08', 'What the cocked hat tells you: size first, then danger.',
     'Decision chart: Is the triangle small? No: reject the fix; causes: an unapplied or wrong compass error, a misidentified object, a large time lag between bearings, a plotting error; find the cause and re-fix. Yes: is there a danger on one side? No: take the centre. Yes: take the corner nearest the danger. A side note: a cocked hat growing over successive fixes, suspect the compass and check it by transit or azimuth.')
def f08():
    g = head('Reading the cocked hat', 'Size first, then danger')
    g += r(190, 72, 220, 44, NAVY, 'none', 0, 10) + t(300, 99, 'Is the triangle small?', 14.5, '#fff', 700, 'middle')
    g += arrow(250, 116, 150, 150, NO) + t(186, 140, 'No', 13, NO, 700, 'end') + arrow(350, 116, 450, 150, OK) + t(414, 140, 'Yes', 13, OK, 700)
    g += r(20, 152, 260, 200, NOBG, 'none', 0, 10) + t(36, 176, 'Reject the fix', 15, NO, 700)
    ck, _ = checklist(36, 204, [(None, 'Compass error unapplied or wrong'), (None, 'Object misidentified'), (None, 'Long time lag between bearings'), (None, 'Plotting error')], 236, 24, 12.5)
    g += ck + t(36, 338, 'Find the cause, then re-fix.', 13, NO, 700)
    g += r(320, 152, 260, 44, LIGHT, 'none', 0, 10) + t(450, 179, 'Danger on one side?', 14, NAVY, 700, 'middle')
    g += arrow(390, 196, 370, 222, MUTED) + arrow(510, 196, 530, 222, MUTED) + t(368, 214, 'No', 12, MUTED, 700, 'end') + t(532, 214, 'Yes', 12, MUTED, 700)
    tri = lambda cx, cy, s=1: p(f'M{cx - 18 * s} {cy + 12 * s} L{cx + 18 * s} {cy + 12 * s} L{cx} {cy - 16 * s} Z', '#fff', NAVY, 1.8)
    g += r(320, 226, 125, 102, OKBG, 'none', 0, 9) + tri(382, 262) + c(382, 264, 3, NO, NO, 0) + t(382, 312, 'Take the centre', 12.5, OK, 700, 'middle')
    g += r(455, 226, 125, 102, OKBG, 'none', 0, 9) + tri(500, 262) + c(518, 274, 3.5, NO, NO, 0)
    g += f'<pattern id="rk" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1.4" fill="{INK}"/></pattern>' + r(540, 254, 30, 34, 'url(#rk)', 'none', 0, 4) + t(555, 248, 'danger', 10.5, NO, 700, 'middle')
    g += tl(517, 304, ['Corner nearest', 'the danger'], 12, OK, 700, 'middle', 14)
    g += r(20, 366, 560, 44, ACCBG, 'none', 0, 9) + t(300, 393, 'Growing over successive fixes? Suspect the compass: check by transit or azimuth.', 13, WARN, 700, 'middle')
    return svg(W, 424, g, 'Cocked hat decisions')


@fig('3a.19', 'S3-T09', 'The doubtful fix: buy time first, then buy information.',
     'Five numbered steps: 1 reduce speed or take the way off if she may be standing into danger; 2 re-fix by a second, independent method; 3 check the compass error and the identification of the objects; 4 compare with the DR or EP and with the echo sounder against the charted depth corrected for the height of tide; 5 inform the master. Step 1 is marked buy time; steps 2 to 4 buy information.')
def f09():
    g = head('The doubtful fix', 'Buy time, then buy information')
    steps = [('Reduce speed or take the way off', 'if she may be standing into danger'), ('Re-fix by a SECOND, INDEPENDENT method', 'visual after radar; radar after visual'),
             ('Check compass error and identification', None), ('Compare with DR or EP, and the echo sounder', 'against charted depth corrected for height of tide'), ('Inform the master', None)]
    g += flow_v(84, 56, 496, steps, gap=10, h=56)
    g += r(20, 56, 54, 56, ACC, 'none', 0, 9) + tl(47, 80, ['buy', 'time'], 12, INK, 700, 'middle', 14)
    g += r(20, 122, 54, 186, BLUE, 'none', 0, 9) + tl(47, 206, ['buy', 'info'], 12, '#fff', 700, 'middle', 14)
    return svg(W, 56 + 5 * 66 + 4, g, 'Doubtful fix actions')


@fig('3a.20', 'S3-T10', 'The wrong answers that always appear, and why an independent method matters.',
     'Left, crossed: alter course towards the land to identify the mark (never right); re-fix by GNSS as the only action (not right either). Separately, amber: call VTS, not wrong but not the immediate action. Right: independent means: after a radar fix use visual bearings or a transit; after a visual fix use radar ranges; the same radar ranges again repeat the same error.')
def f10():
    g = head('Why the order matters')
    g += r(20, 52, 270, 150, NOBG, 'none', 0, 10) + t(36, 78, 'Offered, but wrong', 14, NO, 700)
    ck, _ = checklist(36, 108, [(False, 'Alter towards the land to identify the mark'), (False, 'Re-fix by GNSS as the only action')], 240, 30, 13)
    g += ck + r(20, 212, 270, 100, WARNBG, 'none', 0, 10) + tl(36, 238, ['Call VTS: not wrong,', 'but not the immediate', 'action'], 13, WARN, 700, lh=17)
    g += r(310, 52, 270, 260, LIGHT, 'none', 0, 10) + t(326, 78, 'Independent means', 14, NAVY, 700)
    for k, (a, b) in enumerate([('Radar fix', 'visual bearings or a transit'), ('Visual fix', 'radar ranges')]):
        y = 100 + k * 74
        g += r(326, y, 100, 50, NAVY, 'none', 0, 7) + t(376, y + 30, a, 13, '#fff', 700, 'middle') + arrow(430, y + 25, 452, y + 25, MUTED, 2)
        g += r(456, y, 112, 50, '#fff', LINE, 1.2, 7) + tl(512, y + 22 - (len(wrapw(b, 15)) - 1) * 7 + 7, wrapw(b, 15), 12, INK, 700, 'middle', 14)
    g += tl(326, 268, ['The same radar ranges again', 'repeat the same error.'], 12.5, NO, 700, lh=16)
    return svg(W, 326, g, 'Doubtful fix wrong answers')


@fig('3a.23', 'S3-T11', 'The primary means of fixing depends on what can be seen.',
     'Three panels. Clear: primary, visual compass bearings and transits of fixed, charted, identified objects; cross-check, radar ranges, GNSS, echo sounder, parallel indexing. Restricted visibility: primary, radar ranges of identified, radar-conspicuous objects with parallel indexing running; cross-check, GNSS, echo sounder, any visual object that appears, a second radar. Ocean: primary, GNSS cross-checked between two independent receivers; cross-check, celestial observations, DR and EP.')
def f11():
    g = head('Primary means, by visibility')
    cols = [('Clear', 'Visual bearings and transits of fixed, charted, identified objects', 'Radar ranges; GNSS; echo sounder; parallel indexing', '#dbe7f5'),
            ('Restricted', 'Radar ranges of identified, radar-conspicuous objects; parallel indexing', 'GNSS; echo sounder; any visual object that appears; a second radar', '#d9dee5'),
            ('Ocean', 'GNSS, two independent receivers', 'Celestial observation; DR and EP kept up', '#cfe4f5')]
    for k, (a, pr, sec, col) in enumerate(cols):
        x = 20 + k * 190
        g += r(x, 52, 180, 330, col, 'none', 0, 10) + t(x + 90, 80, a, 16, NAVY, 700, 'middle')
        g += t(x + 14, 112, 'PRIMARY', 11, MUTED, 700) + tl(x + 14, 132, wrapw(pr, 20), 13.5, INK, 700, lh=17)
        g += t(x + 14, 232, 'CROSS-CHECK', 11, MUTED, 700) + tl(x + 14, 252, wrapw(sec, 22), 12.5, INK, lh=16)
    return svg(W, 396, g, 'Primary means by visibility')


# ---------------- 3b ----------------
@fig('3b.2', 'S3-T12', 'Keeping to the plan: see it in the fixes, adjust the right way, and know whose decision it is. The only arithmetic is speed = distance ÷ time.',
     'Top: a track with three fixes drifting steadily to one side. Below, two worked boxes: a 3-knot stream for 20 minutes carries the ship 3 × 20/60 = 1.0 mile; a bar 30 miles away not to be reached before 2 hours 30 minutes from now caps the speed at 30 ÷ 2.5 = 12 knots.')
def f12():
    g = head('Keeping the ship on the plan')
    g += r(20, 52, 560, 150, SEA, 'none', 0, 10)
    g += ln(50, 128, 560, 128, RED, 3) + t(60, 118, 'planned track, heading east', 12, RED, 700) + arrow(520, 110, 560, 110, RED, 2)
    for k, (x, dy) in enumerate([(180, 8), (300, 22), (420, 38)]):
        g += c(x, 128 + dy, 7, 'none', INK, 2) + c(x, 128 + dy, 1.6, INK, INK, 0)
    g += t(430, 186, 'fixes drifting to starboard: stream or wind', 12.5, NAVY, 700, 'end')
    g += r(20, 216, 270, 120, LIGHT, 'none', 0, 10) + t(36, 242, 'Drift in a given time', 14, NAVY, 700)
    g += t(36, 270, '3-knot stream for 20 minutes:', 13, INK) + t(36, 296, '3 × 20/60 = 1.0 mile', 17, NAVY, 700)
    g += r(310, 216, 270, 120, LIGHT, 'none', 0, 10) + t(326, 242, 'Speed for a time', 14, NAVY, 700)
    g += tl(326, 266, ['Bar 30 miles away, not before', '2 h 30 min from now:'], 13, INK, lh=17) + t(326, 314, '30 ÷ 2.5 = 12 knots max', 17, NAVY, 700)
    g += t(20, 360, 'Work in hours: 20 minutes is 20/60 of an hour. No sailings, no current triangle.', 12.5, MUTED, 600)
    return svg(W, 374, g, 'Keeping on the plan')


@fig('3b.7', 'S3-T13', 'Why the ship leaves the track: each cause has its own signature in the fixes. Schematic.',
     'Six small panels, each a track with fixes. Cross stream or current: fixes fall steadily further to one side. Wind: pushed downwind of the heading. Steering or autopilot: heading wanders either side. Compass error: a constant difference between heading and course over the ground. Traffic avoidance: a deliberate alteration and return. Change of stream: fixes that were on track drift the other way.')
def f13():
    g = head('Why she leaves the track', 'What you see in the fixes')
    panels = ['Cross stream or current', 'Wind (leeway)', 'Steering or autopilot', 'Compass error', 'Traffic avoidance', 'Change of stream']
    for k, a in enumerate(panels):
        cc, row = k % 3, k // 3
        x, y = 20 + cc * 190, 70 + row * 160
        g += r(x, y, 180, 150, SEA, 'none', 0, 9) + t(x + 90, y + 22, a, 12.5, NAVY, 700, 'middle')
        y0 = y + 80
        if k != 3: g += ln(x + 14, y0, x + 166, y0, RED, 2)
        g += arrow(x + 140, y + 40, x + 166, y + 40, MUTED, 1.4) + t(x + 136, y + 44, 'heading east', 10, MUTED, 600, 'end')
        dot = lambda xx, yy: c(xx, yy, 4.5, 'none', INK, 1.8)
        if k == 0: g += dot(x + 50, y0 + 6) + dot(x + 90, y0 + 16) + dot(x + 130, y0 + 28)
        elif k == 1:
            g += ship_icon(x + 90, y0 + 16, 90, 0.8) + arrow(x + 90, y0 - 30, x + 90, y0 + 2, BLUE, 1.8) + t(x + 84, y0 - 20, 'wind', 11, BLUE, 700, 'end')
            g += dot(x + 60, y0 + 12) + dot(x + 130, y0 + 20)
        elif k == 2: g += p(f'M{x + 14} {y0} Q{x + 40} {y0 - 14} {x + 60} {y0} T{x + 106} {y0} T{x + 152} {y0}', 'none', INK, 1.8)
        elif k == 3:
            g += ln(x + 14, y0 + 10, x + 166, y0 + 10, NAVY, 2) + t(x + 166, y0 + 2, 'heading', 10.5, NAVY, 700, 'end')
            g += ln(x + 14, y0 + 10, x + 166, y0 + 40, INK, 1.8, ' stroke-dasharray="5 4"') + t(x + 166, y0 + 54, 'course over ground', 10.5, INK, 700, 'end') + t(x + 40, y0 + 34, 'fixed angle', 10.5, NO, 700)
        elif k == 4: g += p(f'M{x + 14} {y0} L{x + 60} {y0} L{x + 90} {y0 + 24} L{x + 120} {y0} L{x + 166} {y0}', 'none', INK, 1.8, ' stroke-dasharray="5 4"')
        else: g += dot(x + 40, y0) + dot(x + 75, y0 + 2) + dot(x + 110, y0 - 10) + dot(x + 145, y0 - 22)
    return svg(W, 70 + 2 * 160 + 4, g, 'Causes of leaving the track')


@fig('3b.12', 'S3-T14', 'Leeway is a balance: the wind pushes on everything above the water; the water resists through everything below it. Compass error plays no part.',
     'A ship seen from ahead with the wind on the beam pushing on the freeboard and superstructure, and the underwater hull resisting. Factors around it: greatest with the wind on or near the beam, least ahead or astern; more in ballast or light; less with deeper draught; less at higher speed; changed by trim and list; increased by sea and swell.')
def f14():
    g = head('What governs leeway')
    g += r(20, 52, 300, 270, SEA, 'none', 0, 10)
    g += r(20, 200, 300, 122, '#cfe4f5', 'none', 0, 10) + ln(20, 200, 320, 200, BLUE, 2) + t(306, 194, 'waterline', 11, BLUE, 700, 'end')
    g += p('M120 130 H220 V200 H120 Z', NAVY, NAVY, 1) + p('M140 100 H200 V130 H140 Z', '#5d7aa0', 'none', 0) + p('M120 200 H220 L210 250 H130 Z', '#35557d', 'none', 0)
    for yy in (110, 140, 170):
        g += arrow(36, yy, 112, yy, ACC, 2.4)
    g += t(36, 96, 'wind pushes', 12, WARN, 700)
    for yy in (215, 238):
        g += arrow(300, yy, 228, yy, BLUE, 2)
    g += t(300, 268, 'water resists', 12, BLUE, 700, 'end')
    rows = [('Wind on the beam', 'most leeway; ahead or astern least'), ('Light or ballasted', 'far more leeway'), ('Deeper draught', 'more lateral resistance'),
            ('Higher speed', 'smaller leeway angle'), ('Trim and list', 'change the profile'), ('Sea and swell', 'add to the wind')]
    for k, (a, b) in enumerate(rows):
        y = 52 + k * 46
        g += r(334, y, 246, 40, LIGHT, 'none', 0, 7) + t(346, y + 17, a, 12.5, NAVY, 700) + t(346, y + 33, b, 11.5, INK)
    g += r(20, 336, 560, 38, NOBG, 'none', 0, 8) + cross(40, 355, 0.55) + t(58, 360, 'Compass error plays no part in leeway.', 13, NO, 700)
    return svg(W, 388, g, 'Leeway factors')


@fig('3b.13', 'S3-T15', 'Where leeway fits: heading plus leeway gives the water track; to make good a required water track, steer INTO the wind; then apply the compass error. Illustrative figures.',
     'A plan view: the required water track 270 degrees, the wind from the starboard side (north); the ship is set downwind, so she steers into the wind, here 273 degrees with an illustrative 3 degrees of leeway. Below: wind from port, subtract the leeway; from starboard, add it; then apply the compass error for the helmsman.')
def f15():
    g = head('Leeway in the working', 'Illustrative figures')
    g += r(20, 66, 560, 196, SEA, 'none', 0, 10)
    cx, cy = 470, 160
    g += ln(cx, cy, 60, cy, RED, 2.4, ' stroke-dasharray="8 5"') + t(70, cy + 20, 'required water track 270°', 12.5, RED, 700)
    hx, hy = bearing_pt(cx, cy, 273, 380)
    g += arrow(cx, cy, hx, hy, NAVY, 2.4) + t(hx + 8, hy - 8, 'steer 273°', 12.5, NAVY, 700)
    g += ship_icon(cx, cy, 273, 1.2)
    for xx in (160, 260, 360):
        g += arrow(xx, 74, xx, 112, BLUE, 2.2)
    g += t(436, 96, 'wind from the north', 12, BLUE, 700) + t(436, 112, '(starboard side)', 12, BLUE, 700)
    g += t(300, 248, 'Pushed downwind of the heading: head INTO the wind by the leeway.', 12.5, INK, 600, 'middle')
    rows = [('Wind from port', 'subtract the leeway from the required track'), ('Wind from starboard', 'add the leeway'), ('Then', 'apply the compass error for the helmsman (3c)')]
    for k, (a, b) in enumerate(rows):
        y = 276 + k * 44
        g += r(20, y, 560, 36, LIGHT, 'none', 0, 7) + t(34, y + 23, a, 13.5, NAVY, 700) + t(210, y + 23, b, 13, INK)
    g += t(20, 276 + 3 * 44 + 12, 'The DAP gives the required water track; no current triangle.', 12.5, MUTED, 600)
    return svg(W, 276 + 3 * 44 + 26, g, 'Leeway working')


@fig('3b.23', 'S3-T16', 'The plan’s corridor: inside it the OOW regains the track; outside it, or with a danger closer than planned, it is the master’s decision. Back to the track, not straight to the waypoint. Schematic.',
     'A track with cross-track limit lines either side forming the corridor. A ship inside the corridor, marked OOW regains the track; a position outside, marked master’s decision. A dashed line straight from the ship to the next waypoint cuts the corner across a shoal, crossed; the correct path returns to the track first, ticked. Below: fix, find the cause, alter back, allow for the cause, monitor, call the master if needed.')
def f16():
    g = head('The corridor, and back to the track', 'Schematic')
    g += r(20, 70, 560, 240, SEA, 'none', 0, 10)
    g += p('M40 260 L300 260 L540 110', 'none', RED, 3) + c(300, 260, 7, '#fff', RED, 2) + c(540, 110, 7, '#fff', RED, 2)
    g += p('M40 232 L290 232 L526 86', 'none', MAG, 1.4, ' stroke-dasharray="6 4"') + p('M40 288 L310 288 L554 134', 'none', MAG, 1.4, ' stroke-dasharray="6 4"')
    g += t(44, 224, 'cross-track limit', 11, MAG, 700)
    g += f'<pattern id="sh3" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="{NO}" stroke-width="1.3"/></pattern>'
    g += p('M304 180 Q320 164 338 176 Q342 194 322 198 Q304 196 304 180 Z', 'url(#sh3)', NO, 1.6) + t(322, 160, 'shoal', 11, NO, 700, 'middle')
    g += ship_icon(180, 244, 90, 0.9) + t(180, 218, 'inside: OOW', 11.5, OK, 700, 'middle')
    g += ln(180, 244, 540, 110, NO, 1.8, ' stroke-dasharray="5 4"') + cross(322, 212, 0.55) + t(450, 140, 'straight to the waypoint', 11, NO, 700, 'middle')
    g += p('M180 244 Q215 258 250 260', 'none', OK, 2.2) + tick(252, 276, 0.55)
    g += ship_icon(130, 300, 90, 0.8) + t(150, 304, 'outside: master', 11.5, NO, 700)
    steps = ['Fix', 'Find the cause', 'Alter back', 'Allow for the cause', 'Monitor', 'Call the master if needed']
    cg, yy = chips(20, 324, [f'{k + 1} {s2}' for k, s2 in enumerate(steps)], 560, NAVY, '#fff', 12.5)
    return svg(W, yy + 10, g + cg, 'Corridor and regaining track')


@fig('3b.28', 'S3-T17', 'Speed decisions, situation by situation. Safe speed beats the ETA.',
     'Eight tiles: ahead of the plan, reduce, an earliest time sets a maximum speed; behind, increase within limits, a latest time sets a minimum; fair stream, less speed through the water; foul stream, more, the ETA may be lost; restricted visibility or heavy traffic, safe speed first, call the master; shallow water, reduce for squat and UKC; heavy weather, reduce or alter, ETA secondary; required speed beyond the ship or unsafe, call the master, who sets the new ETA.')
def f17():
    g = head('Speed decisions', 'SAFE SPEED BEATS THE ETA')
    items = [('Ahead of the plan', 'reduce: EARLIEST time sets a MAXIMUM speed'), ('Behind the plan', 'increase within limits: LATEST time sets a MINIMUM'),
             ('Fair stream', 'less speed through the water'), ('Foul stream', 'more speed; the ETA may be lost'), ('Restricted visibility, traffic', 'safe speed (Rule 6) first; call the master'),
             ('Shallow water', 'reduce: less squat, keep the UKC'), ('Heavy weather', 'reduce or alter; ETA secondary'), ('Speed beyond the ship, or unsafe', 'call the master: new ETA')]
    gg, yb = tile_grid(items, 76, 2, 62)
    return svg(W, yb + 4, g + gg, 'Speed decisions')


# ---------------- 3c ----------------
@fig('3c.2', 'S3-T18', 'Getting the sign wrong puts the ship off by twice the error. Chart course 100°(T), error 5°W.',
     'Two arrows from one point: steering 105 degrees compass makes good 100 degrees true, the planned track, ticked; steering 095 degrees compass, the wrong sign, makes good 090 degrees true, crossed, 10 degrees off: twice the error.')
def f18():
    g = head('Twice the error', 'Chart course 100°(T), compass error 5°W')
    cx, cy = 90, 200
    g += r(20, 70, 560, 260, SEA, 'none', 0, 10)
    g += compass_arrow(cx, cy, 100, 440, OK, 3) + compass_arrow(cx, cy, 90, 440, NO, 3)
    e1 = bearing_pt(cx, cy, 100, 440); e2 = bearing_pt(cx, cy, 90, 440)
    g += t(e1[0] - 10, e1[1] + 24, 'steer 105°(C): makes good 100°(T), the plan', 13, OK, 700, 'end') + tick(e1[0] + 6, e1[1] + 20, 0.6)
    g += t(e2[0] - 10, e2[1] - 12, 'steer 095°(C): makes good 090°(T)', 13, NO, 700, 'end') + cross(e2[0] + 6, e2[1] - 16, 0.6)
    g += t(36, 100, '10° off the track: twice the 5° error', 14, NO, 700)
    g += north(560, 104, 0.8)
    g += r(20, 344, 560, 44, LIGHT, 'none', 0, 9) + t(300, 371, 'TRUE = COMPASS + error:  105 + (−5) = 100,  but  95 + (−5) = 90', 13.5, NAVY, 700, 'middle')
    return svg(W, 402, g, 'Twice the error')


@fig('3c.5', 'S3-T19', 'One formula: east positive, west negative. Worked: deviation 2.5°W, variation 6.0°E gives an error of 3.5°E.',
     'A number line with west negative on the left and east positive on the right. Formula boxes: error = deviation + variation; true = compass + error; compass = true − error; a positive answer is east, negative west. Worked example: deviation −2.5, variation +6.0, error +3.5 (3.5 degrees east); 200 degrees compass is 203.5 degrees true; 200 degrees true needs 196.5 degrees compass.')
def f19():
    g = head('East +, west −: one formula')
    g += ln(40, 96, 560, 96, INK, 2)
    for k in range(-6, 7, 2):
        x = 300 + k * 40
        g += ln(x, 90, x, 102, INK, 1.5) + t(x, 120, f'{k:+d}' if k else '0', 12, MUTED, 600, 'middle')
    g += t(60, 80, 'WEST −', 14, NO, 700) + t(540, 80, 'EAST +', 14, OK, 700, 'end')
    g += arrow(300, 140, 200, 140, NO, 2) + t(250, 156, 'dev −2.5', 12, NO, 700, 'middle')
    g += arrow(200, 166, 440, 166, OK, 2) + t(320, 182, 'var +6.0', 12, OK, 700, 'middle')
    g += c(440, 166, 6, NAVY, NAVY, 0) + t(450, 160, 'error +3.5 = 3.5°E', 13, NAVY, 700)
    rows = [('ERROR = DEVIATION + VARIATION', '−2.5 + 6.0 = +3.5'), ('TRUE = COMPASS + ERROR', '200°(C) + 3.5 = 203.5°(T)'), ('COMPASS = TRUE − ERROR', '200°(T) − 3.5 = 196.5°(C)')]
    for k, (a, b) in enumerate(rows):
        y = 204 + k * 52
        g += r(20, y, 560, 44, LIGHT if k else '#dbe7f5', 'none', 0, 8) + t(34, y + 28, a, 14, NAVY, 700) + t(566, y + 28, b, 14, INK, 600, 'end')
    g += t(20, 204 + 3 * 52 + 12, 'A positive result is EAST; a negative result is WEST.', 13, MUTED, 600)
    return svg(W, 204 + 3 * 52 + 26, g, 'East plus west minus')


@fig('3c.8', 'S3-T20', 'Follow the name of the annual change. When the change passes zero, the name of the variation changes: Variation 0°20′W 2020 (8′E annually) is 0°28′E in 2026.',
     'The rose annotation "Variation 0°20′W 2020 (8′E annually)" split into value, year and annual change. Below, a number line in minutes: starting at 20 minutes west (minus 20), moving 6 × 8 = 48 minutes east, passing zero and ending at 28 minutes east (plus 28).')
def f20():
    g = head('Variation for the year', 'Follow the NAME of the annual change')
    parts = [('0°20′W', 'value'), ('2020', 'the year'), ('(8′E annually)', 'annual change and its name')]
    x = 20
    for a, b in parts:
        wd = len(a) * 12 + 30
        g += r(x, 70, wd, 44, NAVY, 'none', 0, 8) + t(x + wd / 2, 99, a, 16, '#fff', 700, 'middle') + t(x + wd / 2, 134, b, 12, MUTED, 600, 'middle')
        x += wd + 10
    g += t(20, 172, 'By 2026: 6 years × 8′ = 48′ eastward', 14, INK, 700)
    X = lambda m: 300 + m * 5.5
    g += ln(X(-40), 230, X(40), 230, INK, 2)
    for m in range(-40, 41, 10):
        g += ln(X(m), 224, X(m), 236, INK, 1.4) + t(X(m), 254, (f'{abs(m)}′W' if m < 0 else f'{m}′E' if m > 0 else '0'), 11.5, MUTED, 600, 'middle')
    g += c(X(-20), 230, 7, NO, NO, 0) + t(X(-20), 210, '2020: 0°20′W', 12.5, NO, 700, 'middle')
    g += c(X(28), 230, 7, OK, OK, 0) + t(X(28), 210, '2026: 0°28′E', 12.5, OK, 700, 'middle')
    g += p(f'M{X(-20)} 274 Q{X(4)} 300 {X(28)} 274', 'none', ACC, 2.4) + p(f'M{X(28) - 10} 270 L{X(28)} 274 L{X(28) - 6} 284', 'none', ACC, 2.4) + t(X(4), 312, '+48′', 13, WARN, 700, 'middle')
    g += r(20, 330, 560, 44, LIGHT, 'none', 0, 9) + t(300, 357, 'Signed minutes: −20′ + 48′ = +28′, so 0°28′E. It has passed through zero.', 13.5, NAVY, 700, 'middle')
    return svg(W, 388, g, 'Variation for the year')


@fig('3c.15', 'S3-T21', 'When the ship’s head is not on a card line: four cases. Exam items never need interpolation.',
     'Four numbered cases. 1: the question states the deviation, use it. 2: the lines either side give the same value, use it; 112 degrees compass lies between 100 and 120 on Card No. 2, both 4.0 east. 3: true to compass, use the nearest line for a first estimate, then re-check at the compass head you get. 4: otherwise, at sea interpolate; 270 degrees compass between 3.0 west and 4.0 west gives 3.5 west. Footer: read the head, not between the lines.')
def f21():
    g = head('Between two card lines', 'READ THE HEAD, NOT BETWEEN THE LINES')
    rows = [('Deviation stated in the question', 'use it'), ('Same value either side', '112°(C): 100° and 120° both 4.0°E, so 4.0°E'),
            ('True to compass', 'nearest line first, then re-check at the compass head you get'), ('Otherwise, at sea', 'interpolate: 270°(C) between 3.0°W and 4.0°W gives 3.5°W')]
    for k, (a, b) in enumerate(rows):
        y = 76 + k * 74
        g += r(20, y, 560, 64, LIGHT if k < 3 else '#f3f4f6', 'none', 0, 9) + badge(44, y + 32, k + 1, NAVY)
        g += t(68, y + 27, a, 14.5, NAVY, 700) + t(68, y + 48, b, 13, INK)
    g += r(20, 376, 560, 40, ACCBG, 'none', 0, 9) + t(300, 401, 'Exam items give a value you can read directly, or state the deviation', 13.5, WARN, 700, 'middle')
    return svg(W, 430, g, 'Between card lines')


def ladder(rows, y0, highlight=None):
    """the compass ladder: rows of (label, value, step note)"""
    g = ''
    for k, (a, v, note) in enumerate(rows):
        y = y0 + k * 66
        hl = highlight == k
        g += r(150, y, 300, 48, NAVY if hl else LIGHT, 'none', 0, 9) + t(170, y + 30, a, 14, '#fff' if hl else NAVY, 700) + t(430, y + 31, v, 17, '#fff' if hl else INK, 700, 'end')
        if note and k < len(rows) - 1:
            g += arrow(300, y + 48, 300, y + 64, MUTED, 1.8) + t(318, y + 60, note, 12, WARN, 700)
    return g


@fig('3c.19', 'S3-T22', 'True to compass, worked: 110°(T), variation 6°W, Card No. 2 4.0°E from 100° to 120°(C), gives 112.0°(C); the check at 112°(C) confirms the deviation.',
     'A ladder: true 110.0 degrees; error 2.0 degrees west from plus 4.0 deviation and minus 6.0 variation; compass = true − error = 110 − (−2.0) = 112.0 degrees compass. A check box: 112 degrees compass is inside 100 to 120, where the card gives 4.0 east, so the deviation used was right. Error west, compass best: 112 is the bigger figure.')
def f22():
    g = head('True course to compass course', '110°(T), variation 6°W, Card No. 2')
    g += ladder([('True course', '110.0°(T)', 'error = +4.0 + (−6.0) = −2.0 (2.0°W)'), ('Compass = true − error', '112.0°(C)', None)], 80, 1)
    g += r(20, 230, 560, 70, OKBG, 'none', 0, 10) + tick(44, 265, 0.8) + tl(66, 258, ['Check: 112°(C) is inside 100°–120°(C), where the card', 'gives 4.0°E. The deviation used was the right one.'], 13.5, OK, 700, lh=18)
    g += r(20, 314, 560, 44, LIGHT, 'none', 0, 9) + t(300, 341, 'Error WEST, compass BEST: 112 is the bigger figure', 14, NAVY, 700, 'middle')
    return svg(W, 372, g, 'True to compass worked')


@fig('3c.25', 'S3-T23', 'Read the card at the ship’s HEAD, not at the bearing. Head 100°(C), lighthouse 258°(C), variation 6°W: true bearing 256.0°(T), true heading 098.0°(T).',
     'A ship heading 100 degrees compass with a bearing line to a lighthouse at 258 degrees compass. Arrows from a card lookup: at the head, 100 degrees, 4.0 east, ticked; at the bearing, about 260, 3.0 west, crossed. The error 2.0 west is applied to both: bearing 256.0 true, heading 098.0 true. The wrong lookup gives 249.0, seven degrees out.')
def f23():
    g = head('The true bearing of a lighthouse', 'Head 100°(C), bearing 258°(C), variation 6°W')
    cx, cy = 300, 200
    g += r(20, 70, 560, 250, SEA, 'none', 0, 10)
    g += compass_arrow(cx, cy, 100, 200, NAVY, 3) + t(bearing_pt(cx, cy, 100, 214)[0] - 40, bearing_pt(cx, cy, 100, 214)[1] + 26, 'head 100°(C)', 13, NAVY, 700, 'middle')
    lx, ly = bearing_pt(cx, cy, 258, 220)
    g += ln(cx, cy, lx, ly, ACC, 2, ' stroke-dasharray="7 5"') + lighthouse(lx + 4, ly + 6, 0.9) + t(lx + 8, ly - 30, 'bearing 258°(C)', 13, WARN, 700)
    g += ship_icon(cx, cy, 100, 1.3)
    g += north(556, 100, 0.8)
    g += r(20, 334, 275, 76, OKBG, 'none', 0, 9) + tick(42, 358, 0.6) + t(60, 362, 'Card at the HEAD 100°: 4.0°E', 13, OK, 700) + t(60, 386, 'error 2.0°W: 256.0°(T), 098.0°(T)', 12.5, INK, 600)
    g += r(305, 334, 275, 76, NOBG, 'none', 0, 9) + cross(327, 358, 0.6) + t(345, 362, 'Card at the bearing (~260°): 3.0°W', 12.5, NO, 700) + t(345, 386, 'error 9.0°W: 249.0°(T), 7° out', 12.5, INK, 600)
    return svg(W, 424, g, 'True bearing worked')


@fig('3c.29', 'S3-T24', 'Magnetic and gyro compared, and setting a gyro course: gyro high, set a higher figure than true.',
     'Two columns. Magnetic: variation, depending on position, plus deviation, depending on the ship’s head; changes with the head, so there is a card; named east or west. Gyro: a single instrument error; the same for the head and every bearing, no card; named high or low, high means it reads more than true. Below: true 060 degrees, gyro 1.5 degrees high, set 061.5 degrees gyro.')
def f24():
    g = head('Magnetic and gyro compared')
    rows = [('Source of error', 'Variation (position) + deviation (ship’s head)', 'One error, from the instrument'), ('Changes with the head?', 'Yes: that is why there is a card', 'No card: same for head and all bearings'),
            ('Named', 'East or west', 'High or low (high reads more than true)')]
    g += r(20, 52, 560, 34, NAVY, 'none', 0, 8) + t(200, 74, 'Magnetic compass', 13.5, '#fff', 700, 'start') + t(400, 74, 'Gyro compass', 13.5, '#fff', 700, 'start')
    for k, (a, b, c2) in enumerate(rows):
        y = 94 + k * 64
        g += r(20, y, 560, 56, LIGHT if k % 2 == 0 else '#fff', 'none', 0, 8) + tl(32, y + 24, wrapw(a, 18), 12.5, NAVY, 700, lh=15)
        g += tl(200, y + 24, wrapw(b, 26), 12.5, INK, lh=15) + tl(400, y + 24, wrapw(c2, 24), 12.5, INK, lh=15)
    g += r(20, 296, 560, 70, ACCBG, 'none', 0, 9) + t(34, 320, 'Setting a gyro course', 14, WARN, 700)
    g += t(34, 346, 'True 060°, gyro 1.5° HIGH: set 061.5°(G). Gyro LOW: set lower than true.', 13.5, INK, 600)
    return svg(W, 380, g, 'Magnetic and gyro compared')


@fig('3c.32', 'S3-T25', 'When an observation and the card disagree (8.5°E observed, 3.5°E on the card): re-observe first, then work down the list.',
     'A vertical flow: re-observe; check the head and the variation used; look for a physical cause (stow or cargo, steel or electrical equipment near the compass, a change of magnetic latitude, a local anomaly); compare with the gyro; inform the master, record it and navigate on the gyro; arrange adjustment and a new card, using the observed deviation meanwhile. A side box: observed deviation = error − variation = +3.0 − (−5.5) = +8.5, 8.5 degrees east.')
def f25():
    g = head('Observation and card disagree', 'Observed 8.5°E; card 3.5°E: five degrees is not rounding')
    steps = [('Re-observe', 'one bad observation is the likeliest cause'), ('Check the head and the variation', 'right head; variation for position and year'),
             ('Look for a physical cause', 'stow, steel, electrics, latitude, anomaly'), ('Compare with the gyro', None),
             ('Inform the master; record; use the gyro', None), ('Adjust the compass; new card', 'meanwhile use the observed deviation')]
    g += flow_v(20, 76, 384, steps, gap=8, h=60, n=34)
    g += r(414, 76, 166, 168, NAVY, 'none', 0, 10) + tl(426, 102, ['Observed', 'deviation'], 14, '#fff', 700, lh=17)
    g += tl(426, 150, ['error − variation', '= +3.0 − (−5.5)', '= +8.5 (8.5°E)'], 12.5, '#dbe7f5', 700, lh=19)
    return svg(W, 76 + 6 * 68 + 4, g, 'Observation and card disagree')


# ---------------- 3d ----------------
@fig('3d.2', 'S3-T26', 'When the error changes, work back to the true course. Steering 100°(C) for 095°(T) with 5.0°W; the error becomes 3.0°W: keep 100°(C) and she makes good 097°(T); the new course is 098°(C).',
     'Two arrows from one point: the planned 095 degrees true, and 097 degrees true made good if 100 compass is kept after the error changes, 2 degrees off. A ladder: true 095; new error 3.0 west; new compass course = 095 − (−3.0) = 098 compass.')
def f26():
    g = head('When the compass error changes', 'NEW COMPASS COURSE = TRUE − NEW ERROR')
    g += r(20, 70, 560, 170, SEA, 'none', 0, 10)
    cx, cy = 70, 150
    g += compass_arrow(cx, cy, 95, 470, OK, 2.6) + compass_arrow(cx, cy, 97, 470, NO, 2.2)
    e1 = bearing_pt(cx, cy, 95, 470); e2 = bearing_pt(cx, cy, 97, 470)
    g += t(e1[0] - 6, e1[1] - 10, 'planned 095°(T)', 12.5, OK, 700, 'end') + t(e2[0] - 6, e2[1] + 22, 'keep 100°(C): 097°(T), 2° off', 12.5, NO, 700, 'end')
    g += ladder([('True course (from the plan)', '095°(T)', 'new error 3.0°W (was 5.0°W)'), ('New compass course', '098°(C)', None)], 256, 1)
    g += t(300, 256 + 2 * 66 + 10, '095 − (−3.0) = 098°(C)', 14, NAVY, 700, 'middle')
    return svg(W, 256 + 2 * 66 + 26, g, 'Error change')


@fig('3d.8', 'S3-T27', 'Which way the course moves when the error changes. Use it as a check on the worked answer, not as the method.',
     'Four rows with arrows: a westerly error increases or an easterly error decreases, the compass course increases by the change; an easterly error increases or a westerly error decreases, the compass course decreases; gyro error from low to high, the gyro course increases by the whole change; from high to low, it decreases.')
def f27():
    g = head('Which way the course moves', 'A check, not the method')
    rows = [('West error up, or east error down', 'compass course UP', True), ('East error up, or west error down', 'compass course DOWN', False),
            ('Gyro: low to high', 'gyro UP by the whole change', True), ('Gyro: high to low', 'gyro DOWN by the whole change', False)]
    for k, (a, b, up) in enumerate(rows):
        y = 76 + k * 70
        g += r(20, y, 560, 60, LIGHT, 'none', 0, 9) + t(34, y + 36, a, 13.5, NAVY, 700)
        g += place(330, y + 30, p('M0 -16 L12 0 H5 V16 H-5 V0 H-12 Z' if up else 'M0 16 L12 0 H5 V-16 H-5 V0 H-12 Z', OK if up else NO, 'none', 0))
        g += t(350, y + 36, b, 12.5, OK if up else NO, 700)
    g += r(20, 366, 560, 40, ACCBG, 'none', 0, 9) + t(300, 391, 'Work NEW COURSE = TRUE − NEW ERROR first, then check the direction here', 13, WARN, 700, 'middle')
    return svg(W, 420, g, 'Which way the course moves')


@fig('3d.9', 'S3-T28', 'After an alteration the deviation changes with the head. Worked: from 280°(C) (4.0°W) to make good 112°(T) with 2°W variation: the new deviation is 4.0°E, error 2.0°E, course 110.0°(C). Carrying the old deviation gives 118.0°(C), 8° out.',
     'Left, ticked: new head around 100 to 120 compass, deviation 4.0 east, variation 2.0 west, error 2.0 east, compass course 112 − 2.0 = 110.0 compass, inside the band. Right, crossed: carrying the old deviation 4.0 west, error 6.0 west, 118.0 compass, which actually makes good 120 true, 8 degrees out.')
def f28():
    g = head('After an alteration: a new deviation', 'Was 280°(C), deviation 4.0°W. Now make good 112°(T), variation 2°W')
    g += r(20, 84, 270, 250, OKBG, 'none', 0, 10) + tick(44, 110, 0.7) + t(64, 115, 'New deviation', 15, OK, 700)
    for k, s2 in enumerate(['Card at 100°–120°(C): 4.0°E', 'error = +4.0 − 2.0 = +2.0 (2.0°E)', '112 − 2.0 = 110.0°(C)', 'inside 100°–120°: check OK']):
        g += t(36, 150 + k * 34, s2, 13.5, INK, 700 if k == 2 else 400)
    g += r(310, 84, 270, 250, NOBG, 'none', 0, 10) + cross(334, 110, 0.7) + t(354, 115, 'Old deviation carried', 15, NO, 700)
    for k, s2 in enumerate(['4.0°W carried across', 'error = −4.0 − 2.0 = −6.0 (6.0°W)', '112 + 6.0 = 118.0°(C)', 'makes good 118 + 2.0 = 120°(T): 8° out']):
        g += t(326, 150 + k * 34, s2, 13.5, INK, 700 if k == 2 else 400)
    return svg(W, 348, g, 'New deviation after alteration')


# ---------------- Review ----------------
@fig('3-review.2', 'S3-T29', 'The Section 3 memory card as a picture.',
     'Eight tiles with the memory-card phrases: range from the radar, bearing from the compass; doubtful fix, buy time then buy information; decide don’t calculate, stream from port head to port; steer into the wind, a vessel drifts downwind; variation is the earth, deviation the ship’s own magnetism; error east compass least, error west compass best; the card cares where the ship points, not where you look; gyro high true low, new course = true minus new error.')
def f29():
    g = head('Section 3 memory card')
    cards = [('3a', 'RANGE from the RADAR, BEARING from the COMPASS'), ('3a', 'Doubtful fix: BUY TIME, then BUY INFORMATION'), ('3b', 'DECIDE, don’t CALCULATE. STREAM FROM PORT, HEAD TO PORT.'),
             ('3b', 'STEER INTO THE WIND. A vessel drifts DOWNWIND.'), ('3c', 'VARIATION: the earth. DEVIATION: the ship’s own magnetism.'), ('3c', 'ERROR EAST, COMPASS LEAST. ERROR WEST, COMPASS BEST.'),
             ('3c', 'The card cares where the ship POINTS, not where you LOOK'), ('3c 3d', 'GYRO HIGH, TRUE LOW. NEW COURSE = TRUE minus NEW ERROR.')]
    gg, yb = memcard(cards)
    return svg(W, yb + 4, g + gg, 'Section 3 memory card')


@fig('3-review.3', 'S3-T30', 'Test yourself: answer aloud before you turn the card.',
     'Two flip cards: "Which head do you enter the card with for a bearing?" with the back "The ship’s head by compass, not the bearing"; "Gyro 2° high: true from gyro?" with the back "Subtract 2°".')
def f30():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    gg, yb = flipcards([('Which head do you enter the card with for a bearing?', 'The ship’s head by compass, not the bearing.'), ('Gyro 2° high: true from gyro?', 'Subtract 2°.')])
    return svg(W, yb + 10, g + gg, 'Flip card self-test')


@fig('3-review.4', 'S3-T31', 'The self-test at exam pace: 16 questions in 40 minutes, 2 minutes 30 seconds each, with Deviation Card No. 2 where needed.',
     'A timeline from 0 to 40 minutes divided into 16 equal blocks, followed by three steps: one sitting without the lessons, mark against the answers, and every wrong answer in the error log.')
def f31():
    return selftest(16, 40, '16 questions × 2 min 30 s = 40 minutes; Card No. 2 where needed')


if __name__ == '__main__':
    check()
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures; arithmetic checked')
