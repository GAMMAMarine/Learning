"""Section 1 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s1_figures.py <out dir>
Each figure illustrates only what its screen's text says; FIGS maps screen id -> (figure id, function, caption, alt)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *

FIGS = {}


def fig(screen, fid, caption, alt):
    def deco(fn):
        FIGS[screen] = (fid, fn, caption, alt); return fn
    return deco


# ---------------- Start here ----------------
@fig('1-intro.3', 'S1-T01', 'The five outcomes of syllabus Section 1 and the verb that says how each is tested.',
     'Five boxes, 1a to 1e, each with its verb: 1a Discuss, 1b Apply, 1c Identify, 1d Identify, 1e Explain, and a short title; Discuss and Explain marked "know why", Identify marked "recognise it".')
def f01():
    rows = [('1a', 'Discuss', 'Executing and monitoring a passage plan', 'why'), ('1b', 'Apply', 'Specialised areas: TSS and offshore installations', 'apply'),
            ('1c', 'Identify', 'Charted objects suitable for position fixing', 'rec'), ('1d', 'Identify', 'Chart symbols and abbreviations', 'rec'), ('1e', 'Explain', 'Factors when making landfall', 'why')]
    g = head('Section 1: five outcomes', 'Navigation — 1. Following a passage plan')
    for k, (ref, verb, s, kind) in enumerate(rows):
        y = 78 + k * 78
        g += r(20, y, 560, 66, LIGHT, 'none', 0, 9) + r(20, y, 62, 66, NAVY, 'none', 0, 9) + t(51, y + 41, ref, 20, '#fff', 700, 'middle')
        col = {'why': ACC, 'rec': BLUE, 'apply': OK}[kind]
        cg, wd = chip(96, y + 10, verb, col, '#fff' if kind != 'why' else INK, 13)
        g += cg + t(104 + wd, y + 28, {'why': 'know WHY the officer acts', 'rec': 'RECOGNISE it when shown', 'apply': 'USE the principles'}[kind], 12.5, MUTED, 600)
        g += tl(96, y + 54, wrapw(s, 64)[:1], 14, INK, 600)
    return svg(W, 478, g, 'Section 1 outcomes 1a to 1e')


@fig('1-intro.4', 'S1-T02', 'How each Section 1 outcome is examined: the question types to expect.',
     'Rows for outcomes 1a to 1e with coloured chips naming the question types: 1a multiple response and multiple choice; 1b multiple choice, multiple response, hotspot, graphic gap match; 1c multiple choice, multiple response, hotspot; 1d multiple choice with a screenshot, hotspot, inline gap match or drop-down, graphic gap match; 1e multiple choice and multiple response.')
def f02():
    rows = [('1a', 'Scenario: the actions to take', ['Multiple response', 'Multiple choice']),
            ('1b', 'TSS diagrams; offshore energy installations', ['Multiple choice', 'Multiple response', 'Hotspot', 'Graphic gap match']),
            ('1c', 'Suitable objects and methods', ['Multiple choice', 'Multiple response', 'Hotspot on a chart extract']),
            ('1d', 'An ENC symbol on a screenshot: what does it mean?', ['Multiple choice + screenshot', 'Hotspot', 'Inline gap match / drop-down', 'Graphic gap match']),
            ('1e', 'Landfall factors and leading lights', ['Multiple choice', 'Multiple response'])]
    g = head('What each question gives you', 'A situation, a symbol or a picture: never memorised wording')
    y = 84
    for ref, s, ty in rows:
        g += r(20, y, 52, 30, NAVY, 'none', 0, 7) + t(46, y + 21, ref, 15, '#fff', 700, 'middle') + t(84, y + 20, s, 14, INK, 700)
        cg, yy = chips(84, y + 32, ty, 500, '#dbe7f5', NAVY, 12.5)
        g += cg; y = yy + 14
    g += r(20, y, 560, 54, ACCBG, 'none', 0, 9) + tl(34, y + 22, ['In a multiple response question every correct option, and only', 'those, must be selected for the mark.'], 13.5, INK)
    return svg(W, y + 70, g, 'Question types by outcome')


@fig('1-intro.5', 'S1-T03', 'How every lesson in this course is built.',
     'A vertical flow: teach one idea per screen with its figure; a real exam-style question worked step by step; one or two to try on your own; the notes’ worked examples; common mistakes; a summary; a five-question check.')
def f03():
    g = head('How each lesson works')
    steps = [('One idea per screen', 'with its figure beside the text'), ('An exam-style question, worked', 'step by step'), ('Try one or two yourself', None),
             ('The notes’ worked examples', None), ('Common mistakes', None), ('Summary', None), ('Five-question check', 'at the end of the lesson')]
    g += flow_v(20, 56, 560, steps, gap=12, h=50)
    return svg(W, 56 + 7 * 62 + 4, g, 'Lesson structure')


# ---------------- 1a ----------------
@fig('1a.2', 'S1-T04', 'The plan is prepared before sailing; on watch the OOW carries it out and checks, at every fix, that the ship is where the plan says.',
     'Top: the second officer prepares the plan and the master approves it, before sailing. Below: a planned track on a chart with two fixes on the track ticked and one fix off the track marked "call the master"; the OOW’s job is to follow, check and call.')
def f04():
    g = head('Who does what with the plan')
    g += box(20, 52, 270, 74, 'Before sailing', 'Usually the second officer prepares it; the master approves it.', LIGHT)
    g += box(310, 52, 270, 74, 'On watch: the OOW', 'Follows it, checks it is working, calls the master when it is not.', ACCBG)
    g += r(20, 140, 560, 250, SEA, 'none', 0, 10)
    g += p('M20 300 Q120 280 160 330 Q210 380 300 390 L20 390 Z', LAND, LANDLINE, 1.6)
    g += p('M600 140 L600 230 Q520 220 500 180 Q490 155 520 140 Z', LAND, LANDLINE, 1.6)
    g += p('M80 220 L300 250 L540 300', 'none', RED, 3)
    g += t(84, 246, 'planned track', 12.5, RED, 700)
    for (x, y, okk) in [(150, 229, True), (260, 245, True)]:
        g += c(x, y, 7, 'none', INK, 2) + c(x, y, 1.6, INK, INK, 0) + tick(x + 14, y - 16, 0.55)
    g += c(400, 238, 7, 'none', INK, 2) + c(400, 238, 1.6, INK, INK, 0) + cross(414, 222, 0.55)
    g += t(392, 214, 'fix off the track', 12.5, NO, 700, 'end')
    g += r(330, 330, 236, 46, '#fff', NO, 1.4, 8) + tl(342, 349, ['Not where the plan says?', 'Call the master.'], 13, NO, 700)
    return svg(W, 404, g, 'The plan and the OOW')


@fig('1a.4', 'S1-T05', 'Appraisal collects and checks information. Nothing is drawn on the chart yet.',
     'Nine groups of information flowing into a box labelled appraisal: the vessel and her limits, cargo, crew, certificates and documents, charts and publications, tides and tidal streams, weather and ocean data, routeing, warnings and VTS, and depth, UKC, environment and contingency. Below: the question "Is this something I collect or check, before any line goes on the chart?"')
def f05():
    g = head('Appraisal: gather it all first')
    items = ['Vessel: condition, stability, draught, manoeuvring data', 'Cargo, especially dangerous goods', 'A competent, well-rested crew', 'Certificates and documents',
             'Charts, Sailing Directions, Lists of Lights, Radio Signals', 'Tides and tidal streams', 'Climate, ocean and weather data',
             'Routeing guides, warnings, Notices to Mariners, VTS', 'Depth and UKC, environment, contingency plans']
    for k, s in enumerate(items):
        col, row = k % 3, k // 3
        x, y = 20 + col * 190, 56 + row * 92
        g += r(x, y, 178, 80, LIGHT, 'none', 0, 9) + tl(x + 12, y + 24, wrapw(s, 21), 13, INK, 600, lh=16.5)
    g += arrow(300, 336, 300, 360, MUTED, 2)
    g += r(150, 364, 300, 40, NAVY, 'none', 0, 9) + t(300, 389, 'APPRAISAL: information collected', 14, '#fff', 700, 'middle')
    g += r(20, 418, 560, 46, ACCBG, 'none', 0, 9) + tl(34, 437, ['Test: is this something I collect or check,', 'before any line goes on the chart?'], 13.5, INK, 600)
    return svg(W, 478, g, 'Appraisal factors')


@fig('1a.5', 'S1-T06', 'Planning puts the information on the chart, and most of what is drawn is a tool for the watchkeeper. Schematic, not to scale.',
     'A schematic chart: a planned track of two legs with a waypoint, the wheel-over position before the waypoint, a no-go area round a shoal, a short parallel index line through a radar-conspicuous point and parallel to the first leg, a clearing bearing of a lighthouse ahead, not more than 064° (ticks on the danger side), separating the shoal from the track, and an abort point before the harbour entrance.')
def f06():
    g = head('Planning: what goes on the chart', 'Schematic, not to scale')
    g += r(20, 66, 560, 360, SEA, 'none', 0, 10)
    g += p('M20 66 H260 Q240 120 200 140 Q150 160 120 210 Q90 250 20 260 Z', LAND, LANDLINE, 1.6)
    g += p('M580 296 Q540 300 530 340 Q520 390 540 426 L580 426 Z', LAND, LANDLINE, 1.6)
    g += p('M380 66 H580 V200 Q520 190 470 160 Q420 120 380 66 Z', LAND, LANDLINE, 1.6)
    # no-go area round a shoal north of the first leg
    g += f'<pattern id="h1" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="8" stroke="{NO}" stroke-width="1.4"/></pattern>'
    g += p('M172 236 Q196 218 226 230 Q236 250 216 262 Q186 268 172 236 Z', 'url(#h1)', NO, 1.8) + t(204, 212, 'No-go area', 12.5, NO, 700, 'middle')
    # track: two legs, the second into the entrance
    g += p('M60 400 L350 230 L570 255', 'none', RED, 3)
    g += c(350, 230, 7, '#fff', RED, 2) + t(356, 252, 'Waypoint', 12, RED, 700)
    g += ln(306, 242, 322, 270, INK, 2.2) + t(300, 292, 'Wheel-over', 12, INK, 700, 'end')
    # parallel index line: through a radar-conspicuous point, parallel to the first leg
    g += c(128, 176, 4.5, INK, INK, 0) + t(122, 168, 'Ra conspic', 11.5, INK, 700, 'end')
    g += p('M40 228 L120 181', 'none', BLUE, 2, ' stroke-dasharray="8 5"') + t(28, 252, 'PI line', 12, BLUE, 700, 'start')
    # clearing bearing of the lighthouse ahead: danger on one side, the track on the other
    g += lighthouse(470, 150, 0.9)
    g += ln(470, 150, 100, 330, MAG, 2) + f'<text x="138" y="322" font-size="12" fill="{MAG}" font-weight="700" text-anchor="middle" transform="rotate(-25.9 138 322)">Clearing bearing: NMT 064°</text>'
    g += ''.join(ln(100 + k * 46, 330 - k * 22.4, 100 + k * 46 - 5, 330 - k * 22.4 - 10, MAG, 1.4) for k in range(1, 7))
    # abort point before the entrance
    g += ln(506, 236, 500, 262, NO, 3) + t(503, 284, 'Abort point', 12, NO, 700, 'middle')
    g += t(574, 222, 'Entrance', 12, INK, 600, 'end')
    g += north(556, 98)
    g += t(20, 448, 'Also in the plan: safe speed, UKC in critical areas, fixing method and interval,', 12.5, MUTED)
    g += t(20, 466, 'machinery changes, reporting points and contingency anchorages.', 12.5, MUTED)
    return svg(W, 478, g, 'Planning elements on a chart')


@fig('1a.8', 'S1-T07', 'Execution: the bridge team takes the decisions the plan leaves open, on the day, with the master’s approval where they change the plan.',
     'A central box labelled "the plan" with arrows to seven decisions taken on the day: ETA at critical points, daylight or darkness, traffic density, weather and sea state, state of the equipment, whether the plan is still valid, and machinery status.')
def f07():
    g = head('Execution: decisions taken on the day')
    g += r(20, 50, 560, 60, NAVY, 'none', 0, 10) + t(300, 76, 'The plan', 17, '#fff', 700, 'middle') + t(300, 98, 'gives the options; the bridge team chooses on the day', 12.5, '#dbe7f5', 400, 'middle')
    g += arrow(300, 112, 300, 134, MUTED, 2)
    ds = [('ETA at critical points', 'tidal windows, pilot, berth'), ('Daylight or darkness', 'visual fixing, unlit dangers'), ('Traffic density', 'busy TSS, fishing fleet'),
          ('Weather and sea state', 'speed, tidal window'), ('Equipment status', 'gyro or radar failure'), ('Plan still valid?', 'latest warnings, NMs'), ('Machinery status', 'standby, steering mode')]
    for k, (a, b) in enumerate(ds):
        col, row = k % 2, k // 2
        x, y = 20 + col * 284, 140 + row * 74
        g += r(x, y, 276, 64, LIGHT, 'none', 0, 9) + t(x + 14, y + 27, a, 14, NAVY, 700) + t(x + 14, y + 48, b, 12.5, MUTED)
    g += r(304, 362, 276, 64, ACCBG, 'none', 0, 9) + tl(318, 388, ['Changes the plan?', 'Needs the master\u2019s approval.'], 13.5, WARN, 700, lh=18)
    return svg(W, 440, g, 'Execution decisions')


@fig('1a.9', 'S1-T08', 'The governing rule as a decision path: unless immediate action is needed, the OOW calls the master and the master decides.',
     'Flowchart: Can the plan be followed? Yes: carry on and keep monitoring. No: is immediate action needed for the safety of the ship? Yes: act now under the collision regulations and call the master at once. No: call the master; deviating from the plan is his decision. Wrong answers crossed: re-plan the leg yourself, draw a new track and tell the master at handover, inform the DPA.')
def f08():
    g = head('If the plan cannot be followed')
    g += r(170, 52, 260, 48, NAVY, 'none', 0, 10) + t(300, 82, 'Can the plan be followed?', 15, '#fff', 700, 'middle')
    g += arrow(250, 100, 120, 136, OK) + t(160, 124, 'Yes', 13, OK, 700, 'end') + box(20, 138, 200, 56, 'Carry on, keep monitoring', None, OKBG, OK)
    g += arrow(350, 100, 420, 136, NO) + t(400, 122, 'No', 13, NO, 700)
    g += r(300, 138, 280, 62, LIGHT, 'none', 0, 10) + tl(314, 162, ['Is immediate action needed', 'for the safety of the ship?'], 14, NAVY, 700, lh=18)
    g += arrow(380, 200, 300, 236, ACC) + t(330, 222, 'Yes', 13, WARN, 700, 'end')
    g += arrow(520, 200, 520, 236, MUTED) + t(530, 222, 'No', 13, MUTED, 700)
    g += box(150, 238, 210, 92, 'Act now', 'e.g. under the collision regulations, and call the master at once', ACCBG, WARN)
    g += box(380, 238, 200, 92, 'Call the master', 'Deviating from the plan is the master’s decision', '#dbe7f5', NAVY)
    g += r(20, 348, 560, 112, NOBG, 'none', 0, 10) + t(36, 372, 'Always wrong when there is time to call the master:', 14, NO, 700)
    ck, _ = checklist(36, 400, [(False, 'Re-plan the leg yourself'), (False, 'Draw a new track and tell the master at handover'), (False, 'Inform the DPA')], 520, 22, 13.5)
    return svg(W, 474, g + ck, 'Calling the master decision path')


@fig('1a.16', 'S1-T09', 'The monitoring checks work as layers: each catches a failure another may miss.',
     'Ten numbered checks: fix by two independent means on the largest scale chart; compare with the DR or EP; reduced sounding against charted depth; parallel indexing; clearing bearings and ranges; no-go areas and corridor; wheel-over positions; compass error each watch and after every major alteration; ECDIS settings and alarms; log entries; and below, call the master if the plan cannot be followed or in any doubt.')
def f09():
    g = head('Monitoring: one check catches another')
    items = ['Fix: 2 independent means, largest scale chart', 'Compare with DR / EP', 'Reduced sounding vs charted depth', 'Parallel indexing', 'Clearing bearings and ranges',
             'No-go areas and corridor width', 'Wheel-over positions, not waypoints', 'Compass error: each watch, after big alterations', 'ECDIS settings and alarms on', 'Log book, bell book, chart']
    for k, s2 in enumerate(items):
        col, row = k % 2, k // 2
        x, y = 20 + col * 284, 52 + row * 62
        g += r(x, y, 276, 52, LIGHT, 'none', 0, 9) + badge(x + 22, y + 26, k + 1, BLUE)
        ls = wrapw(s2, 28)
        g += tl(x + 44, y + 22 + (8 if len(ls) == 1 else 0), ls, 13.5, INK, 600, lh=16.5)
    g += r(20, 368, 560, 46, NAVY, 'none', 0, 9) + t(300, 397, 'Plan cannot be followed, or any doubt: call the master', 14.5, '#fff', 700, 'middle')
    return svg(W, 428, g, 'Monitoring checklist')


@fig('1a.20', 'S1-T10', 'Parallel indexing needs a stabilised picture. Head-up unstabilised: the echoes swing with every yaw while the index line stays put on the screen, so a yaw looks like a cross-track error. North-up or course-up with gyro input: the picture holds still.',
     'Two radar displays. Left: head-up, unstabilised; when the ship yaws the coastline echo swings off the index line, which stays fixed on the screen, marked with a cross. Right: north-up, azimuth-stabilised with gyro input; the echo stays on the index line, ticked. Below: checklist of radar checks: performance monitor, heading marker alignment, range rings and VRM accuracy, range scale, orientation and stabilisation (normally relative motion; true motion ground-stabilised), picture identified against the chart using fixed, charted, radar-conspicuous objects.')
def f10():
    g = head('Before you trust the index line')
    def scope(x, y, swing, label, good):
        s = c(x, y, 92, '#0f2a1d', '#4c6b5a', 3)
        for rr in (30, 60, 90): s += c(x, y, rr, 'none', '#2e6b4a', 1)
        s += ln(x, y, x, y - 92, '#9fe0b8', 2)
        echo = lambda w, o='': p(f'M{x + 30} {y - 80} Q{x + 50} {y - 30} {x + 40} {y + 20} Q{x + 34} {y + 60} {x + 46} {y + 84}', 'none', '#e6f25a', w, o)
        s += ln(x + 28, y - 85, x + 28, y + 85, '#ff9e4a', 2.2, ' stroke-dasharray="6 4"')   # index line: fixed on the screen
        s += f'<g transform="rotate({swing} {x} {y})">' + echo(4) + '</g>'
        if swing: s += f'<g transform="rotate({-swing} {x} {y})" opacity="0.45">' + echo(3) + '</g>'
        s += tl(x, y + 116, label, 13.5, INK, 700, 'middle', 17) + (tick(x + 80, y - 80, 0.8) if good else cross(x + 80, y - 80, 0.8))
        return s
    g += scope(150, 160, 9, ['Head-up, unstabilised: every yaw', 'swings the echo off the line'], False)
    g += scope(450, 160, 0, ['North-up or course-up', 'gyro input: picture holds still'], True)
    ck, yy = checklist(24, 326, [(True, 'Set up and tuned; performance monitor checked'), (True, 'Heading marker alignment checked'), (True, 'Range rings and VRM accuracy verified'),
                                  (True, 'Range scale, orientation and stabilisation selected; normally relative motion (true motion: ground-stabilised)'), (True, 'Picture identified against the chart: fixed, charted, radar-conspicuous objects only')], 552, 24, 13.5)
    return svg(W, yy + 6, g + ck, 'Radar checks before parallel indexing')


@fig('1a.35', 'S1-T11', 'The pattern behind most correct answers: buy time, buy information, tell the master. Change the ECDIS settings if the water or the draught has changed.',
     'Three steps left to right: buy time (reduce speed if there may be danger), buy information (fix by an independent method, check the echo sounder), tell the master. A fourth box: if the water or draught changed, change the safety contour and safety depth. Below in red, the credible wrong actions: inform the DPA, silence the anti-grounding alarm, accept the GNSS and carry on, increase speed to clear the area.')
def f11():
    g = head('Scenario actions: the usual pattern')
    for k, (a, b) in enumerate([('1 Buy time', 'Reduce speed if there may be danger'), ('2 Buy information', 'Fix by an independent method; check the sounder'), ('3 Tell the master', 'and record it')]):
        x = 20 + k * 192
        g += r(x, 56, 176, 108, ['#dbe7f5', LIGHT, NAVY][k], 'none', 0, 10) + t(x + 12, 82, a, 15, '#fff' if k == 2 else NAVY, 700)
        g += tl(x + 12, 106, wrapw(b, 20), 13, '#dbe7f5' if k == 2 else INK, 400, lh=16.5)
        if k < 2: g += arrow(x + 178, 110, x + 190, 110, MUTED, 2)
    g += r(20, 178, 560, 56, OKBG, 'none', 0, 10) + tl(34, 200, ['Water or draught changed? Also change the ECDIS safety contour', 'and safety depth to suit the new figures.'], 13.5, OK, 700)
    g += r(20, 248, 560, 140, NOBG, 'none', 0, 10) + t(34, 272, 'Sound responsible, but wrong:', 14, NO, 700)
    ck, _ = checklist(34, 300, [(False, 'Inform the DPA'), (False, 'Silence or disable the anti-grounding alarm'), (False, 'Accept the GNSS and carry on'), (False, 'Increase speed to clear the area quickly')], 530, 22, 13.5)
    return svg(W, 400, g + ck, 'Scenario action pattern')


@fig('1a.36', 'S1-T12', 'Sea level 0.8 m below prediction: there is less water than the settings assumed, so the safety depth and contour must be recomputed. Silencing the alarm fixes nothing. Schematic.',
     'Left: the master on the bridge, ticked, and the DPA in a shore office, crossed. Right: a cross-section with chart datum, the predicted sea level and the actual sea level 0.8 m lower; a ship’s keel; text saying the settings were based on the predicted tide, so with less water they must be recomputed.')
def f12():
    g = head('Master, not DPA; fix the setting, not the alarm')
    g += r(20, 56, 230, 300, LIGHT, 'none', 0, 10) + t(135, 82, 'Standing into danger?', 14, NAVY, 700, 'middle')
    g += place(80, 140, i_person(NAVY, 1.1)) + t(80, 186, 'Master', 13.5, INK, 700, 'middle') + t(80, 204, 'on the bridge', 12, MUTED, 400, 'middle') + tick(112, 112, 0.7)
    g += place(185, 140, r(-30, -30, 60, 44, '#fff', INK, 1.6, 4) + place(0, -2, i_person(MUTED, 0.6))) + t(185, 186, 'DPA', 13.5, INK, 700, 'middle') + t(185, 204, 'ashore', 12, MUTED, 400, 'middle') + cross(212, 112, 0.7)
    g += tl(34, 240, wrapw('The DPA is the shore link for safety management concerns the master cannot resolve, not the call when the ship is in danger.', 28), 12.5, INK, 400, lh=16)
    g += r(266, 56, 314, 300, SEA, 'none', 0, 10)
    g += p('M266 330 Q340 318 420 324 Q500 330 580 318 V356 H266 Z', '#c9b48a', LANDLINE, 1.4)
    g += ln(266, 110, 580, 110, BLUE, 2) + t(574, 102, 'Predicted sea level', 12, BLUE, 700, 'end')
    g += ln(266, 146, 580, 146, NO, 2.5) + t(574, 138, 'Actual: 0.8 m lower', 12.5, NO, 700, 'end')
    g += arrow(292, 112, 292, 144, NO, 2) + t(300, 133, '0.8 m', 12, NO, 700)
    g += p('M330 146 L420 146 L412 196 L338 196 Z', NAVY, NAVY, 1)
    g += ln(266, 246, 580, 246, INK, 1.5, ' stroke-dasharray="6 4"') + t(574, 240, 'Chart datum', 12, INK, 700, 'end')
    g += r(276, 262, 294, 48, '#fff', NO, 1.4, 8) + tl(288, 281, ['Less water than the settings assumed:', 'recompute safety depth and contour'], 12.5, NO, 700)
    return svg(W, 370, g, 'Master not DPA; fix the setting')


@fig('1a.40', 'S1-T13', 'The critical ECDIS settings checked and recorded before departure, and why a short look-ahead is dangerous.',
     'A settings panel listing safety contour, safety depth, shallow and deep contours, look-ahead and guard zone, cross-track limit and corridor, vectors and stabilisation, alarms enabled, chart status, display mode (Standard or All, never Base) and position sources with WGS84. Below: at 16 knots the ship covers 0.27 miles a minute, so a one-minute look-ahead warns only 0.27 miles ahead.')
def f13():
    g = head('Pre-departure: the critical settings')
    rows = [('Safety contour', 'drives the anti-grounding alarm'), ('Safety depth', 'highlights soundings; set with the contour'), ('Shallow / deep contours', 'give the four shades meaning'),
            ('Look-ahead, guard zone', 'how far ahead dangers are checked'), ('Cross-track limit', 'the plan’s corridor, not the default'), ('Vectors', 'ground or sea stabilised; minutes ahead'),
            ('Alarms enabled', 'grounding, prohibited area, route, position'), ('Chart status', 'permits, updates, usage band'), ('Display mode', 'Standard or All, never Base'),
            ('Position sources', 'primary and secondary, WGS84, cross-check')]
    g += r(20, 50, 560, 34 * len(rows) + 14, '#1f2a37', 'none', 0, 10)
    for k, (a, b) in enumerate(rows):
        y = 62 + k * 34
        g += r(32, y, 536, 28, '#2b3a4c', 'none', 0, 5) + tick(48, y + 14, 0.5) + t(64, y + 19, a, 13.5, '#fff', 700) + t(250, y + 19, b, 12.5, '#c9d6e3')
    y = 50 + 34 * len(rows) + 28
    g += r(20, y, 560, 92, ACCBG, 'none', 0, 10) + t(34, y + 24, 'Look-ahead at 16 knots', 14, WARN, 700)
    g += t(34, y + 48, '16 ÷ 60 = 0.27 miles a minute: a 1-minute look-ahead', 13.5, INK) + t(34, y + 68, 'warns only 0.27 miles before the danger. Set it from speed and', 13.5, INK)
    g += t(34, y + 86, 'manoeuvring data.', 13.5, INK)
    return svg(W, y + 106, g, 'ECDIS critical settings')



# ---------------- 1b ----------------
def tss(g0=0, y0=0, w=560, x0=20, lane_h=58, sz=26, itz=True, itzlab=None, szlab=None):
    """a schematic east-west traffic separation scheme; returns svg and geometry"""
    g = ''
    top = y0
    if itz:
        g += p(f'M{x0} {top} H{x0 + w} V{top + 26} Q{x0 + w * 0.6} {top + 34} {x0} {top + 24} Z', LAND, LANDLINE, 1.6)
        g += r(x0, top + 30, w, 44, '#eef6ee', 'none', 0, 0) + t(itzlab or x0 + w / 2, top + 58, 'Inshore traffic zone', 12.5, OK, 700, 'start' if itzlab else 'middle')
        top += 74
    g += ln(x0, top, x0 + w, top, MAG, 1.5, ' stroke-dasharray="10 6"')
    g += r(x0, top, w, lane_h, SEA, 'none', 0, 0)
    g += r(x0, top + lane_h, w, sz, '#f4d9ec', 'none', 0, 0) + t(szlab or x0 + w / 2, top + lane_h + sz * 0.68, 'Separation zone', 12, MAG, 700, 'start' if szlab else 'middle')
    g += r(x0, top + lane_h + sz, w, lane_h, SEA, 'none', 0, 0)
    g += ln(x0, top + 2 * lane_h + sz, x0 + w, top + 2 * lane_h + sz, MAG, 1.5, ' stroke-dasharray="10 6"')
    for xx in range(x0 + 50, x0 + w - 80, 150):
        g += p(f'M{xx + 60} {top + lane_h / 2} L{xx} {top + lane_h / 2} M{xx + 12} {top + lane_h / 2 - 8} L{xx} {top + lane_h / 2} L{xx + 12} {top + lane_h / 2 + 8}', 'none', MAG, 2.5)
        yy = top + lane_h + sz + lane_h / 2
        g += p(f'M{xx} {yy} L{xx + 60} {yy} M{xx + 48} {yy - 8} L{xx + 60} {yy} L{xx + 48} {yy + 8}', 'none', MAG, 2.5)
    return g, top


@fig('1b.2', 'S1-T14', 'The planning principles do not change in a specialised area; they are applied to its special features. Schematic.',
     'A schematic route that follows the eastbound lane of a traffic separation scheme, leaves it at a small angle and passes an offshore wind farm with a margin, with three labels: margins, monitoring and contingency, and a note that the TSS rules themselves (Rule 10 clause by clause) are outcome 2a in Section 2.')
def f14():
    g = head('Specialised areas: same principles, special features', 'Schematic')
    g += r(20, 70, 560, 250, SEA, 'none', 0, 10)
    # scheme lanes, top
    g += r(20, 92, 560, 34, '#d8e9f7', 'none', 0, 0) + r(20, 126, 560, 16, '#f4d9ec', 'none', 0, 0) + r(20, 142, 560, 34, '#d8e9f7', 'none', 0, 0)
    g += p('M120 109 L60 109 M72 101 L60 109 L72 117', 'none', MAG, 2.5) + p('M480 159 L540 159 M528 151 L540 159 L528 167', 'none', MAG, 2.5)
    g += t(300, 115, 'Traffic separation scheme', 12.5, MAG, 700, 'middle')
    # wind farm, bottom right
    for i in range(4):
        for j in range(3):
            x, y = 448 + i * 32, 226 + j * 28
            g += c(x, y, 3.5, INK, INK, 0) + ln(x, y, x, y - 9, INK, 1.4)
    g += r(430, 206, 136, 94, 'none', MAG, 1.4, 6, ' stroke-dasharray="5 4"') + t(498, 316, 'Wind farm', 12.5, INK, 700, 'middle')
    # own track: in the eastbound lane, leaving it at a small angle, then well clear of the wind farm
    g += p('M40 159 L180 159 L330 190 L360 300', 'none', RED, 3)
    g += ship_icon(110, 159, 90, 0.9)
    g += t(250, 214, 'leaves at a small angle', 11.5, RED, 700, 'middle')
    g += arrow(368, 252, 426, 252, MUTED, 1.4) + arrow(426, 252, 368, 252, MUTED, 1.4) + t(397, 244, 'margin', 11, MUTED, 700, 'middle')
    g += r(20, 334, 176, 70, LIGHT, 'none', 0, 9) + tl(32, 358, ['Margins', 'wider, round dangers'], 13.5, NAVY, 700, lh=18)
    g += r(212, 334, 176, 70, LIGHT, 'none', 0, 9) + tl(224, 358, ['Monitoring', 'lookout, steering'], 13.5, NAVY, 700, lh=18)
    g += r(404, 334, 176, 70, LIGHT, 'none', 0, 9) + tl(416, 358, ['Contingency', 'anchorages, refuge'], 13.5, NAVY, 700, lh=18)
    g += t(20, 428, 'Rule 10 clause by clause is outcome 2a (Section 2). Here: how the plan deals with it.', 12.5, MUTED)
    return svg(W, 440, g, 'Specialised areas overview')


@fig('1b.3', 'S1-T15', 'Six features that make an area specialised, because each changes the plan.',
     'Six tiles: routeing measures (lane, direction, joining and leaving, reporting); high traffic density (wider margins, extra lookout, manual steering); fixed structures and safety zones (route round with a margin); effects on equipment (radar false echoes from about 1.5 nautical miles and shadow areas, local compass effects); anchoring restrictions (cables, schemes); VTS and reporting points. A test at the bottom: does it change the plan?')
def f15():
    g = head('What makes an area specialised')
    tiles = [('Routeing measures', 'Correct lane, direction, joining and leaving, ship reporting'), ('High traffic density', 'Wider margins, extra lookout, perhaps manual steering'),
             ('Structures, safety zones', 'Dangers: route round them with a margin'), ('Effects on equipment', 'Radar: false echoes from about 1.5 NM, shadow areas; compass near cables'),
             ('Anchoring restricted', 'Cable areas and schemes: choose contingency anchorages clear'), ('VTS and reporting', 'Mark reporting points and channels in the plan')]
    for k, (a, b) in enumerate(tiles):
        col, row = k % 2, k // 2
        x, y = 20 + col * 284, 52 + row * 104
        g += r(x, y, 276, 94, LIGHT, 'none', 0, 9) + t(x + 14, y + 26, a, 14.5, NAVY, 700) + tl(x + 14, y + 48, wrapw(b, 34), 13, INK, lh=16.5)
    g += r(20, 368, 560, 46, ACCBG, 'none', 0, 9) + t(300, 396, 'Test: does it change the lane, margins, lookout, anchoring or reporting?', 13.5, INK, 700, 'middle')
    return svg(W, 428, g, 'Features of specialised areas')


@fig('1b.7', 'S1-T16', 'Rule 10 by its clause letters, placed where each applies in a scheme. Schematic, not to scale.',
     'A schematic traffic separation scheme with an inshore traffic zone, two lanes and a separation zone. Labels: (b) proceed in the lane in the general direction of flow, join at the termination or from the side at a small angle; (c) cross on a heading at right angles to the flow; (d) inshore traffic zone not used when the lane can safely be used; (e) do not normally enter the separation zone; (f) particular caution near terminations; (g) avoid anchoring in the scheme or near its terminations; (h) a vessel not using the scheme keeps clear by as wide a margin as practicable.')
def f16():
    g = head('Rule 10 on one picture', 'Schematic, not to scale')
    gg, top = tss(0, 66)
    g += gg
    # termination at left: precautionary hatch
    g += r(20, top, 40, 142, 'none', ACC, 2, 0, ' stroke-dasharray="4 3"')
    lab = lambda x, y, s: r(x - 14, y - 12, 28, 22, NAVY, 'none', 0, 11) + t(x, y + 4, s, 12, '#fff', 700, 'middle')
    # (b) ship in lane westbound in upper lane, joining from side at small angle
    g += ship_icon(330, top + 29, 270, 0.9) + lab(366, top + 16, 'b')
    g += p(f'M540 {top - 4} L440 {top + 22}', 'none', NAVY, 2, ' stroke-dasharray="5 4"') + ship_icon(440, top + 22, 255, 0.8)
    # (c) crossing ship heading north (right angles)
    g += ship_icon(230, top + 120, 0, 0.9) + arrow(230, top + 104, 230, top + 74, NAVY, 2) + lab(206, top + 124, 'c')
    # (d) ITZ
    g += lab(140, top - 18, 'd')
    # (e) separation zone
    g += lab(420, top + 71, 'e')
    # (f) termination
    g += lab(40, top + 160, 'f')
    # (g) anchoring
    g += place(90, top + 172, p('M0 -10 V10 M-8 4 Q0 14 8 4 M-5 -6 H5', 'none', NO, 2)) + cross(104, top + 160, 0.5) + lab(130, top + 172, 'g')
    # (h) vessel not using the scheme, well clear below
    g += ship_icon(470, top + 186, 90, 0.8) + lab(506, top + 186, 'h')
    y = top + 220
    rows = [('b', 'In the lane, with the flow; join at the ends, or from the side at a small angle'), ('c', 'Cross on a HEADING at right angles to the flow'),
            ('d', 'ITZ not used when the lane can safely be used'), ('e', 'Do not normally enter the separation zone'), ('f', 'Particular caution near terminations'),
            ('g', 'Avoid anchoring in the scheme or near its ends'), ('h', 'Not using it? Keep clear by as wide a margin as practicable')]
    for k, (a, s2) in enumerate(rows):
        g += lab(34, y + k * 24, a) + t(54, y + k * 24 + 5, s2, 12.5, INK)
    return svg(W, y + 7 * 24 + 4, g, 'Rule 10 clauses')


@fig('1b.10', 'S1-T17', 'A large ship on through passage uses the lane, not the inshore traffic zone, and never plans a route along the separation zone.',
     'A schematic scheme with an inshore traffic zone, a lane and a separation zone. A 190 m container ship on through passage in the inshore zone is crossed; the same ship in the lane is ticked; a track drawn along the separation zone is crossed. A list of who may use the inshore zone: vessels under 20 m, sailing vessels, vessels fishing, vessels going to or from a port, installation, pilot station or place inside the zone, and to avoid immediate danger.')
def f17():
    g = head('Inshore zone and separation zone')
    gg, top = tss(0, 50, itzlab=32, szlab=26)
    g += gg
    g += ship_icon(300, top - 22, 270, 1.1) + cross(330, top - 34, 0.6) + t(350, top - 28, '190 m, through passage', 12, NO, 700)
    g += ship_icon(300, top + 29, 270, 1.1) + tick(330, top + 44, 0.6) + t(350, top + 50, 'Uses the lane', 12, OK, 700)
    g += p(f'M150 {top + 71} L520 {top + 71}', 'none', NO, 2.5, ' stroke-dasharray="7 5"') + cross(540, top + 71, 0.6)
    y = top + 166
    g += r(20, y, 560, 176, OKBG, 'none', 0, 10) + t(34, y + 24, 'May use the inshore traffic zone', 14, OK, 700)
    ck, _ = checklist(34, y + 50, [(True, 'Under 20 m, sailing, or fishing'), (True, 'Going to or from a port, installation, pilot station or place inside'), (True, 'To avoid immediate danger')], 530, 26, 13.5)
    g += ck + t(34, y + 162, 'The separation zone is never a planned through route.', 13, NO, 700)
    return svg(W, y + 190, g, 'Inshore traffic zone and separation zone')


@fig('1b.11', 'S1-T18', 'At the termination traffic converges; plan caution there, no anchorage nearby, and the reporting points. Being in the lane gives no right of way.',
     'The end of a scheme where traffic converges in a precautionary area (particular caution: reduced speed or extra lookout); an anchor near the termination crossed; a reporting point with a VHF channel; and a crossing vessel on the starboard bow of a ship in the lane with the note that the crossing rule still applies.')
def f18():
    g = head('Terminations, anchoring, reporting')
    g += r(20, 52, 560, 300, SEA, 'none', 0, 10)
    g += r(20, 110, 300, 40, '#d8e9f7', 'none', 0, 0) + r(20, 150, 300, 16, '#f4d9ec', 'none', 0, 0) + r(20, 166, 300, 40, '#d8e9f7', 'none', 0, 0)
    g += p('M320 110 L320 206', 'none', MAG, 1.5, ' stroke-dasharray="6 4"') + p('M200 130 L150 130 M162 122 L150 130 L162 138', 'none', MAG, 2.2) + p('M150 186 L200 186 M188 178 L200 186 L188 194', 'none', MAG, 2.2)
    g += c(400, 158, 70, '#fde9c9', ACC, 2, ) + t(400, 150, 'Precautionary', 12, WARN, 700, 'middle') + t(400, 166, 'area', 12, WARN, 700, 'middle')
    for (x, y, h) in [(470, 90, 225), (500, 220, 300), (380, 260, 340), (270, 186, 90)]:
        g += ship_icon(x, y, h, 0.8)
    g += place(530, 300, p('M0 -10 V10 M-8 4 Q0 14 8 4 M-5 -6 H5', 'none', NO, 2.2)) + cross(546, 288, 0.5)
    g += c(120, 80, 9, '#fff', MAG, 2) + t(120, 85, 'R', 11, MAG, 700, 'middle') + t(136, 85, 'Reporting point, VHF channel', 12, MAG, 700)
    # crossing vessel on starboard bow of eastbound ship
    g += ship_icon(120, 186, 90, 1) + ship_icon(190, 250, 0, 0.9) + arrow(190, 236, 190, 214, NAVY, 1.8)
    g += r(28, 266, 160, 46, '#fff', NAVY, 1.2, 6) + tl(36, 284, ['Crossing ship on the', 'starboard bow: give way'], 11.5, NAVY, 700, lh=14)
    ck, yy = checklist(24, 378, [(None, 'Termination: plan reduced speed or extra lookout, mark it on the chart (10(f))'), (False, 'No planned anchorage in the scheme or near its ends (10(g))'),
                                  (None, 'Mark reporting points, VHF channels and any mandatory reporting system'), (None, 'Being in the lane gives no right of way: leave room to give way')], 552, 24, 13)
    return svg(W, yy + 6, g + ck, 'Terminations and right of way')


@fig('1b.16', 'S1-T19', 'Near an offshore installation: the safety zones, and what the turbines do to each sensor.',
     'Left: safety zones, 500 m at all times round oil and gas installations, temporary up to 500 m round renewable installations for example during construction or major maintenance; do not enter without permission except in an emergency. Right: sensor effects: radar degraded with multiple reflected and side-lobe echoes from about 1.5 nautical miles and shadow areas; magnetic compass may show local deviation near export cables and structures; VHF, GPS and AIS minimal impact reported by MGN 372 Amendment 1. Bottom: round it, not through it.')
def f19():
    g = head('Planning near an installation')
    g += r(20, 52, 270, 250, LIGHT, 'none', 0, 10) + t(36, 78, 'Safety zones', 15, NAVY, 700)
    g += c(90, 150, 40, '#f4d9ec', MAG, 1.6, ) + r(84, 140, 12, 20, INK, 'none', 0, 1) + t(90, 210, 'Oil and gas', 12.5, INK, 700, 'middle') + t(90, 228, '500 m, always', 12.5, MAG, 700, 'middle')
    g += c(210, 150, 40, 'none', MAG, 1.6) + f'<circle cx="210" cy="150" r="40" fill="#f4d9ec" opacity="0.5"/>' + ln(210, 160, 210, 128, INK, 2) + p('M210 128 L222 122 M210 128 L198 122 M210 128 L210 116', 'none', INK, 1.6)
    g += t(210, 210, 'Renewables', 12.5, INK, 700, 'middle') + t(210, 228, 'temporary,', 12.5, MAG, 700, 'middle') + t(210, 244, 'up to 500 m', 12.5, MAG, 700, 'middle')
    g += tl(36, 272, ['Do not enter without permission', 'except in an emergency.'], 12.5, INK, 400, lh=16)
    g += r(310, 52, 270, 250, LIGHT, 'none', 0, 10) + t(326, 78, 'Effect on sensors', 15, NAVY, 700)
    rows = [(False, 'Radar', 'reflected and side-lobe echoes from about 1.5 NM; shadow areas'), (None, 'Magnetic compass', 'local deviation near export cables and structures'),
            (True, 'VHF, GPS, AIS', 'minimal impact (MGN 372 Amendment 1)')]
    y = 102
    for st, a, b in rows:
        g += (cross(334, y - 5, 0.6) if st is False else tick(334, y - 5, 0.6) if st else c(334, y - 5, 9, ACC, ACC, 0) + t(334, y - 1, '!', 12, '#fff', 700, 'middle'))
        g += t(352, y, a, 13.5, INK, 700) + tl(352, y + 18, wrapw(b, 27), 12.5, MUTED, lh=15.5)
        y += 70
    g += r(20, 316, 560, 46, NAVY, 'none', 0, 9) + t(300, 345, 'ROUND IT, not THROUGH IT: no short cut between turbines', 14.5, '#fff', 700, 'middle')
    return svg(W, 376, g, 'Offshore installation planning points')


# ---------------- 1c ----------------
@fig('1c.2', 'S1-T20', 'A fix is only as good as its objects. A bearing of the wrong object gives a position that looks precise and is wrong. Schematic.',
     'Left, ticked: two bearings of correctly identified charted objects cross at the ship’s true position. Right, crossed: the bearing of the left-hand light is correct and passes through the ship, but a similar tower is taken for the charted tower; its bearing is plotted from the charted tower, so the lines cross at a neat-looking position away from the ship.')
def f20():
    g = head('Choose the object, then fix')
    for k, good in enumerate([True, False]):
        x0 = 20 + k * 290
        g += r(x0, 52, 270, 300, SEA, 'none', 0, 10)
        g += p(f'M{x0} 52 H{x0 + 270} V110 Q{x0 + 200} 96 {x0 + 135} 118 Q{x0 + 70} 140 {x0} 120 Z', LAND, LANDLINE, 1.6)
        A, B = (x0 + 50, 112), (x0 + 220, 100)
        g += lighthouse(A[0], A[1], 0.8) + place(B[0], B[1], r(-6, -16, 12, 16, '#fff', INK, 1.5, 1) + p('M-8 -16 L0 -24 L8 -16', 'none', INK, 1.5))
        ship = (x0 + 140, 260)
        g += ship_icon(ship[0], ship[1], 0, 1)
        if good:
            g += ln(ship[0], ship[1], A[0], A[1], NAVY, 1.8) + ln(ship[0], ship[1], B[0], B[1], NAVY, 1.8)
            g += c(ship[0], ship[1] - 20, 0.1) + tick(x0 + 240, 330, 0.8) + t(x0 + 135, 340, 'Right objects: true position', 13, OK, 700, 'middle')
        else:
            W2 = (x0 + 188, 103)                  # a similar tower, taken for B
            g += place(W2[0], W2[1], r(-6, -16, 12, 16, '#fff', NO, 1.5, 1) + p('M-8 -16 L0 -24 L8 -16', 'none', NO, 1.5))
            g += t(W2[0] - 10, W2[1] - 4, 'seen', 11, NO, 700, 'end') + t(B[0], B[1] + 16, 'plotted', 11, NAVY, 700, 'middle')
            g += ln(ship[0], ship[1], A[0], A[1], NAVY, 1.8)          # bearing of A: correct, passes through the ship
            dx, dy = W2[0] - ship[0], W2[1] - ship[1]                  # bearing actually observed (of the wrong tower)
            # the same bearing plotted from B: line B + t(dx, dy); intersect with the line ship-A
            ax, ay = A[0] - ship[0], A[1] - ship[1]
            den = dx * ay - dy * ax
            tt = ((ship[0] - B[0]) * ay - (ship[1] - B[1]) * ax) / den
            fx, fy = B[0] + tt * dx, B[1] + tt * dy
            g += ln(B[0], B[1], fx - 0.25 * dx, fy - 0.25 * dy, NO, 1.8)
            g += c(fx, fy, 6, 'none', NO, 2) + t(fx - 10, fy - 8, 'plotted fix', 12, NO, 700, 'end')
            g += cross(x0 + 240, 330, 0.8) + t(x0 + 125, 340, 'Wrong object: neat, but wrong', 13, NO, 700, 'middle')
    return svg(W, 366, g, 'Choice of fixing object')


@fig('1c.14', 'S1-T21', 'The chart’s reliability annotations and what each tells you to do.',
     'Six cards: PA position approximate, never use for fixing, give a wide berth; PD position doubtful, reported in several positions, determined in none; ED existence doubtful, plan as though it is there; SD sounding doubtful, the depth may be less; Rep reported, not confirmed by controlled survey, shoaler depths may be nearby; Discol discoloured water, possible shoal water.')
def f21():
    g = head('Reliability annotations')
    cards = [('PA', 'Position approximate', 'Never use it to fix. Wide berth.', NO), ('PD', 'Position doubtful', 'Exists; position uncertain.', WARN), ('ED', 'Existence doubtful', 'Plan as though it is there.', WARN),
             ('SD', 'Sounding doubtful', 'Depth may be less than charted.', WARN), ('Rep', 'Reported', 'Not confirmed by survey; shoaler depths may be near.', WARN), ('Discol', 'Discoloured water', 'May show shoal water.', BLUE)]
    for k, (ab, a, b, col) in enumerate(cards):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 52 + row * 108
        g += r(x, y, 276, 98, LIGHT, 'none', 0, 9) + r(x + 12, y + 14, 70, 34, col, 'none', 0, 6) + t(x + 47, y + 37, ab, 16, '#fff', 700, 'middle')
        g += t(x + 94, y + 36, a, 14, NAVY, 700) + tl(x + 14, y + 72, wrapw(b, 36), 13, INK, 600, lh=16)
    return svg(W, 52 + 3 * 108 + 6, g, 'Chart reliability annotations')


# ---------------- 1d ----------------
@fig('1d.2', 'S1-T22', 'Outcome 1d: where the symbols come from, and the topics the examiner names.',
     'Three sources at the top: the UKHO Quick Guide to ENC Symbols (most often), NP5011 for paper charts and NP5012 for ECDIS. Below, the named topics: CATZOC star ratings, virtual AIS aids, the magenta generic isolated danger symbol, the safe side of a mark, lateral colours in IALA A and B, and the ECDIS safety settings.')
def f22():
    g = head('Outcome 1d at a glance', 'Typical question: an ENC symbol on a screenshot, "what does it mean?"')
    for k, (a, b) in enumerate([('UKHO Quick Guide', 'to ENC Symbols: most often'), ('NP5011', 'paper chart symbols (INT 1)'), ('NP5012', 'ECDIS symbols')]):
        x = 20 + k * 190
        g += r(x, 72, 178, 70, NAVY if k == 0 else LIGHT, 'none', 0, 9) + t(x + 14, 100, a, 14.5, '#fff' if k == 0 else NAVY, 700) + t(x + 14, 122, b, 12, '#dbe7f5' if k == 0 else MUTED)
    topics = ['CATZOC star ratings', 'Virtual AIS aids', 'Magenta generic isolated danger', 'Safe side of a mark', 'Lateral colours: IALA A and B', 'ECDIS safety settings']
    for k, s2 in enumerate(topics):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 160 + row * 58
        g += r(x, y, 276, 48, ACCBG, 'none', 0, 9) + t(x + 14, y + 30, s2, 14, INK, 700)
    g += t(20, 352, 'Recognition, not recital: learn section by section and name what you see.', 13, MUTED)
    return svg(W, 366, g, 'Outcome 1d overview')


@fig('1d.3', 'S1-T23', 'NP5011 (INT 1) section letters. G and O are not used; V is UKHO guidance, not part of INT 1.',
     'Twenty-two letter tiles, A to V, each with its content: A chart number and title, B positions and directions, C natural features, D cultural features, E landmarks, F ports, G not used, H tides and currents, I depths, J seabed, K rocks, wrecks and obstructions, L offshore installations, M tracks and routes, N areas and limits, O not used, P lights, Q buoys and beacons, R fog signals, S radar, radio and satellite, T services, U small craft facilities, V data quality (UK guidance).')
def f23():
    g = head('NP5011: the section letters')
    secs = [('A', 'Chart number, title'), ('B', 'Positions, directions'), ('C', 'Natural features'), ('D', 'Cultural features'), ('E', 'Landmarks'), ('F', 'Ports'), ('G', 'not used'),
            ('H', 'Tides, currents'), ('I', 'Depths'), ('J', 'Seabed'), ('K', 'Rocks, wrecks'), ('L', 'Offshore installations'), ('M', 'Tracks, routes'), ('N', 'Areas, limits'), ('O', 'not used'),
            ('P', 'Lights'), ('Q', 'Buoys, beacons'), ('R', 'Fog signals'), ('S', 'Radar, radio, satellite'), ('T', 'Services'), ('U', 'Small craft'), ('V', 'Data quality (UK)')]
    for k, (L2, s2) in enumerate(secs):
        cc, row = k % 3, k // 3
        x, y = 20 + cc * 190, 52 + row * 50
        unused = s2 == 'not used'; uk = L2 == 'V'
        g += r(x, y, 180, 42, '#f3f4f6' if unused else (ACCBG if uk else LIGHT), 'none', 0, 8)
        g += r(x, y, 38, 42, MUTED if unused else (ACC if uk else NAVY), 'none', 0, 8) + t(x + 19, y + 28, L2, 17, '#fff', 700, 'middle')
        g += t(x + 48, y + 26, s2, 12.5, MUTED if unused else INK, 600)
    return svg(W, 52 + 8 * 50 + 4, g, 'NP5011 sections')


@fig('1d.4', 'S1-T24', 'Finding an unfamiliar symbol in NP5011.',
     'Flowchart: what kind of thing is it, a depth, a rock, a light, a buoy, an area limit? That gives the section letter; go to the section and scan the item numbers. Cannot classify it: use the General Index. An abbreviation: use the Index of Abbreviations.')
def f24():
    g = head('Finding a symbol')
    g += r(150, 52, 300, 58, NAVY, 'none', 0, 10) + tl(300, 76, ['What kind of thing is it?', 'depth, rock, light, buoy, limit…'], 13.5, '#fff', 700, 'middle', 18)
    g += arrow(240, 110, 130, 150, OK) + t(150, 136, 'I know', 12.5, OK, 700, 'end')
    g += arrow(360, 110, 470, 150, ACC) + t(452, 136, 'I cannot tell', 12.5, WARN, 700)
    g += box(20, 152, 260, 80, 'Section letter', 'Go to the section and scan the item numbers', LIGHT)
    g += box(320, 152, 260, 80, 'General Index', 'Alphabetical, at the back of the book', ACCBG, WARN)
    g += box(320, 252, 260, 70, 'An abbreviation?', 'Index of Abbreviations', ACCBG, WARN) + arrow(450, 233, 450, 251, ACC, 1.6)
    g += t(20, 346, 'In the exam you will not have the book: you will be shown the symbol.', 13, MUTED)
    return svg(W, 360, g, 'Finding a symbol')


@fig('1d.15', 'S1-T25', 'Seabed abbreviations matter for anchoring. Capitals are materials; lower-case letters are qualifiers.',
     'Holding ground: an anchor on a seabed strip; mud (M) and clay (Cy) generally hold well, ticked; rock (R), shingle (Sn) and weed (Wd) hold badly, crossed. Below: capitals are materials, for example S sand, M mud, G gravel; lower case are qualifiers, for example f fine, so soft, h hard.')
def f25():
    g = head('Nature of the seabed', 'Read it for the holding ground')
    good = [('M', 'Mud'), ('Cy', 'Clay')]; bad = [('R', 'Rock'), ('Sn', 'Shingle'), ('Wd', 'Weed')]
    g += r(20, 76, 270, 200, OKBG, 'none', 0, 10) + t(36, 102, 'Holds well', 15, OK, 700)
    g += r(310, 76, 270, 200, NOBG, 'none', 0, 10) + t(326, 102, 'Holds badly', 15, NO, 700)
    for k, (a, b) in enumerate(good):
        g += r(36 + k * 120, 120, 104, 70, '#fff', OK, 1.4, 8) + t(88 + k * 120, 150, a, 20, OK, 700, 'middle') + t(88 + k * 120, 176, b, 12.5, INK, 600, 'middle')
    for k, (a, b) in enumerate(bad):
        g += r(326 + k * 84, 120, 74, 70, '#fff', NO, 1.4, 8) + t(363 + k * 84, 150, a, 20, NO, 700, 'middle') + t(363 + k * 84, 176, b, 12.5, INK, 600, 'middle')
    g += t(36, 226, 'Mud and clay', 13, INK) + t(36, 246, 'generally hold well.', 13, INK)
    g += t(326, 226, 'Rock, shingle and weed', 13, INK) + t(326, 246, 'give poor holding.', 13, INK)
    g += r(20, 290, 560, 84, LIGHT, 'none', 0, 10)
    g += t(36, 316, 'CAPITALS = materials', 14, NAVY, 700) + t(36, 338, 'S sand · M mud · G gravel · Sh shells · R rock', 13, INK)
    g += t(320, 316, 'lower case = qualifiers', 14, NAVY, 700) + t(320, 338, 'f fine · so soft · h hard · bk broken', 13, INK)
    g += t(36, 362, 'Mud (M) and medium (m, sand only) differ only in the capital.', 12.5, MUTED)
    return svg(W, 388, g, 'Seabed abbreviations and holding ground')


@fig('1d.16', 'S1-T26', 'Reading a seabed description: a full stop joins a mixture (main constituent first); an oblique stroke shows layers (surface first).',
     'Three worked readings. fS.M.Sh: qualifier f fine applied to S sand, the main constituent, mixed with M mud and Sh shells. S/M: a cross-section with a sand layer over mud. M (25)/S: a mud layer 25 metres thick over sand.')
def f26():
    g = head('Reading the punctuation')
    g += r(20, 52, 560, 120, LIGHT, 'none', 0, 10) + t(36, 78, 'fS.M.Sh', 22, NAVY, 700)
    parts = [('f', 'fine', 'qualifier'), ('S', 'sand', 'main'), ('.', '', 'mixture'), ('M', 'mud', ''), ('.', '', ''), ('Sh', 'shells', '')]
    x = 200
    for a, b, c2 in parts:
        wd = 26 if a == '.' else 50
        g += r(x, 62, wd, 34, '#fff' if a != '.' else LIGHT, LINE if a != '.' else 'none', 1.2, 6) + t(x + wd / 2, 85, a, 17, NAVY, 700, 'middle')
        if b: g += t(x + wd / 2, 116, b, 12, INK, 600, 'middle')
        if c2: g += t(x + wd / 2, 134, c2, 11, MUTED, 400, 'middle')
        x += wd + 6
    g += t(36, 158, 'Fine sand, with mud and shells. Sand is the main constituent.', 13, INK)
    for k, (code, layers, note) in enumerate([('S/M', [('Sand', '#f1dfa8', 40), ('Mud', '#a88d6a', 40)], 'Sand over mud: surface layer first'),
                                              ('M (25)/S', [('Mud, 25 m thick', '#a88d6a', 50), ('Sand', '#f1dfa8', 30)], 'Mud 25 m thick over sand')]):
        x0 = 20 + k * 290
        g += r(x0, 188, 270, 190, LIGHT, 'none', 0, 10) + t(x0 + 16, 216, code, 20, NAVY, 700)
        g += r(x0 + 16, 232, 238, 24, SEA, 'none', 0, 0) + t(x0 + 135, 249, 'water', 11.5, BLUE, 600, 'middle')
        y = 256
        for name, col, h in layers:
            g += r(x0 + 16, y, 238, h, col, 'none', 0, 0) + t(x0 + 135, y + h / 2 + 5, name, 13, INK, 700, 'middle'); y += h
        g += t(x0 + 16, 362, note, 12.5, INK, 600)
    return svg(W, 392, g, 'Reading seabed descriptions')


@fig('1d.21', 'S1-T27', 'Three ranges of a light, and how sector limits are given.',
     'Left: three bars: nominal range, the luminous range in 10 miles meteorological visibility and the range charted; luminous range in the visibility of the day, less than nominal in poor visibility; geographical range, set by the light’s elevation and your height of eye. You see the light at the lesser of the geographical and luminous ranges. Right: a light with a white sector between 245° and 260°; the limits are true bearings from seaward, so a ship sees white when the light bears between 245° and 260° from the ship.')
def f27():
    g = head('Light ranges and sectors')
    rows = [('Nominal', 'luminous range at 10 M visibility: the range charted', 0.8, BLUE), ('Luminous', 'in today’s visibility (less if it is poor)', 0.55, ACC), ('Geographical', 'light above your horizon: elevation and height of eye', 0.7, OK)]
    for k, (a, b, frac, col) in enumerate(rows):
        y = 58 + k * 84
        g += t(20, y + 14, a, 14, NAVY, 700) + r(20, y + 22, 300 * frac, 18, col, 'none', 0, 4) + tl(20, y + 58, wrapw(b, 44), 12, MUTED, lh=14)
    g += r(20, 326, 300, 50, ACCBG, 'none', 0, 9) + tl(32, 346, ['Seen at the LESSER of the', 'geographical and luminous ranges'], 13, WARN, 700, lh=17)
    # sector: light at left, ship positions bearing 065-080 from light
    Lx, Ly = 360, 250
    g += r(340, 52, 240, 324, SEA, 'none', 0, 10)
    a1 = bearing_pt(Lx, Ly, 65, 210); a2 = bearing_pt(Lx, Ly, 80, 210)
    g += p(f'M{Lx} {Ly} L{a1[0]:.1f} {a1[1]:.1f} A210 210 0 0 1 {a2[0]:.1f} {a2[1]:.1f} Z', '#fff8d6', '#d7a500', 1.4)
    g += lighthouse(Lx, Ly + 4, 0.9)
    sp = bearing_pt(Lx, Ly, 72.5, 175)
    g += ship_icon(sp[0], sp[1], 252.5, 1) + ln(sp[0] - 12, sp[1] + 4, Lx + 22, Ly - 6, MUTED, 1.2, ' stroke-dasharray="4 3"')
    l1 = bearing_pt(Lx, Ly, 65, 120); l2 = bearing_pt(Lx, Ly, 80, 120)
    g += t(l1[0] - 6, l1[1] - 8, '245°', 12, INK, 700, 'middle') + t(l2[0] + 4, l2[1] + 20, '260°', 12, INK, 700, 'middle')
    wp = bearing_pt(Lx, Ly, 72.5, 120)
    g += t(wp[0], wp[1] + 5, 'W', 14, '#a67c00', 700, 'middle') + north(560, 84, 0.8)
    g += tl(352, 332, ['Light bears 245°–260° from the', 'ship: you see white. Bearings', 'are from seaward.'], 12, INK, 600, lh=14.5)
    return svg(W, 390, g, 'Light ranges and sectors')



@fig('1d.39', 'S1-T28', 'An accurate position on an inaccurate chart is still in the wrong place relative to the danger. Schematic.',
     'A GNSS fix shown as a tiny circle good to a few metres, next to a charted rock from an old leadline survey with a large uncertainty area of hundreds of metres round it. The message: give the danger a wide berth.')
def f28():
    g = head('Precise fix, imprecise chart', 'Schematic')
    g += r(20, 70, 560, 260, SEA, 'none', 0, 10)
    g += f'<circle cx="360" cy="200" r="100" fill="{NOBG}" stroke="{NO}" stroke-width="1.6" stroke-dasharray="6 4"/>'
    g += place(360, 200, p('M-8 0 H8 M0 -8 V8 M-6 -6 L6 6 M6 -6 L-6 6', 'none', INK, 2.2)) + t(360, 232, 'Charted rock', 12.5, INK, 700, 'middle')
    g += tl(360, 150, ['Where it may really be:', 'hundreds of metres'], 12, NO, 700, 'middle', 15)
    g += t(360, 316, 'Survey: leadline, 1902', 12.5, MUTED, 600, 'middle')
    g += ship_icon(122, 226, 60, 1.0) + c(150, 206, 4, 'none', BLUE, 2) + ln(150, 206, 132, 220, BLUE, 1) + t(150, 250, 'GNSS fix', 12.5, BLUE, 700, 'middle') + t(150, 266, 'a few metres', 12, MUTED, 400, 'middle')
    g += r(20, 344, 560, 46, NAVY, 'none', 0, 9) + t(300, 373, 'A precise fix on an imprecise chart: give dangers a wide berth', 14.5, '#fff', 700, 'middle')
    return svg(W, 404, g, 'Data reliability')


@fig('1d.43', 'S1-T29', 'What a CATZOC rating stands for: position accuracy, depth accuracy and how thoroughly the seafloor was searched.',
     'A table-graphic for ZOC A1, A2, B, C, D and U: position accuracy bars of plus or minus 5 m plus 5% of depth, 20 m, 50 m, 500 m, worse than C, and unassessed; depth accuracy 0.50 m plus 1%, 1.00 m plus 2%, 1.00 m plus 2%, 2.00 m plus 5%, worse than C, unassessed; full area search yes for A1 and A2, no for B, C and D; U not yet assessed.')
def f29():
    g = head('Zones of Confidence', 'Three factors: position, depth, seafloor coverage')
    rows = [('A1', '±5 m + 5% depth', 5, '0.50 m + 1%', True), ('A2', '±20 m', 20, '1.00 m + 2%', True), ('B', '±50 m', 50, '1.00 m + 2%', False),
            ('C', '±500 m', 500, '2.00 m + 5%', False), ('D', 'worse than C', 900, 'worse than C', False), ('U', 'unassessed', None, 'unassessed', None)]
    g += t(76, 92, 'Position accuracy', 12.5, MUTED, 700) + t(356, 92, 'Depth accuracy', 12.5, MUTED, 700) + t(490, 92, 'Full search', 12.5, MUTED, 700)
    for k, (z, pa, v, da, full) in enumerate(rows):
        y = 104 + k * 46
        g += r(20, y, 560, 38, LIGHT if k % 2 == 0 else '#fff', 'none', 0, 6) + r(20, y, 46, 38, NAVY, 'none', 0, 6) + t(43, y + 25, z, 15, '#fff', 700, 'middle')
        if v:
            wd = 20 + 140 * math.log10(v) / math.log10(900)
            if z == 'D': g += r(76, y + 10, wd, 18, NOBG, NO, 1.4, 4, ' stroke-dasharray="5 3"')
            else: g += r(76, y + 10, wd, 18, NO if v >= 500 else ACC if v >= 50 else OK, 'none', 0, 4)
            g += t(76 + wd + 6, y + 24, pa, 12, INK, 600)
        else:
            g += t(76, y + 24, pa, 12, MUTED, 600)
        g += t(356, y + 24, da, 12, INK, 600)
        if full is True: g += tick(512, y + 19, 0.55)
        elif full is False: g += cross(512, y + 19, 0.55)
        else: g += t(512, y + 24, '—', 12, MUTED, 600, 'middle')
    g += t(20, 392, 'Bar length is on a logarithmic scale. More stars on the symbol = a better survey.', 12, MUTED)
    return svg(W, 404, g, 'CATZOC factors')


@fig('1d.50', 'S1-T30', 'The worked safety depth: draught 12.0 m + squat 1.2 m + UKC 2.0 m = 15.2 m of water needed; with 4.6 m of tide, the charted depth must be at least 10.6 m.',
     'A water column. From the sea surface down: draught 12.0 m, squat 1.2 m and UKC 2.0 m, total 15.2 m. The height of tide, 4.6 m, lies between the sea surface and chart datum. Below chart datum, 10.6 m to the seabed: the safety depth. A note that the ECDIS adopts the next deeper contour the ENC carries.')
def f30():
    g = head('Safety depth, worked', 'Safety depth = draught + squat + UKC − height of tide')
    x0, top, sc = 120, 92, 18  # px per metre
    g += r(x0, top, 160, 15.2 * sc, SEA, 'none', 0, 0)
    g += ln(x0 - 40, top, x0 + 400, top, BLUE, 2) + t(x0 + 400, top - 6, 'Sea surface', 12, BLUE, 700, 'end')
    segs = [('Draught', 12.0, NAVY), ('Squat', 1.2, ACC), ('UKC', 2.0, OK)]
    y = top
    for a, v, col in segs:
        g += r(x0 + 20, y, 120, v * sc, col, 'none', 0, 0) + t(x0 + 80, y + v * sc / 2 + 5, f'{a} {v:.1f} m', 12.5 if v > 1.5 else 11, '#fff' if col != ACC else INK, 700, 'middle')
        y += v * sc
    g += ln(x0 - 40, y, x0 + 400, y, '#8c6d41', 3) + t(x0 + 400, y + 16, 'Seabed', 12, '#8c6d41', 700, 'end')
    g += p(f'M{x0 - 40} {y} H{x0 + 400} V{y + 20} H{x0 - 40} Z', '#c9b48a', 'none', 0)
    dat = top + 4.6 * sc
    g += ln(x0 - 40, dat, x0 + 400, dat, INK, 1.5, ' stroke-dasharray="6 4"') + t(x0 + 400, dat - 6, 'Chart datum', 12, INK, 700, 'end')
    g += arrow(x0 + 200, top + 2, x0 + 200, dat - 2, BLUE, 1.6) + arrow(x0 + 200, dat - 2, x0 + 200, top + 2, BLUE, 1.6) + t(x0 + 210, (top + dat) / 2 + 5, 'Tide 4.6 m', 12.5, BLUE, 700)
    g += arrow(x0 + 300, dat + 2, x0 + 300, y - 2, NO, 1.8) + arrow(x0 + 300, y - 2, x0 + 300, dat + 2, NO, 1.8) + t(x0 + 310, (dat + y) / 2, 'Safety depth', 13, NO, 700) + t(x0 + 310, (dat + y) / 2 + 18, '10.6 m', 15, NO, 700)
    g += arrow(x0 - 20, top + 2, x0 - 20, y - 2, MUTED, 1.4) + arrow(x0 - 20, y - 2, x0 - 20, top + 2, MUTED, 1.4) + t(x0 - 28, (top + y) / 2, '15.2 m', 12.5, INK, 700, 'end')
    yy = y + 40
    g += r(20, yy, 560, 64, ACCBG, 'none', 0, 9) + tl(34, yy + 24, ['No 10.6 m contour in the ENC: the system adopts the next deeper one', '(for example 15 m or 20 m). Recompute as the tide changes.'], 13, INK, 600, lh=18)
    return svg(W, yy + 78, g, 'Safety depth worked example')


# ---------------- 1e ----------------
@fig('1e.2', 'S1-T31', 'Landfall: the change from ocean navigation, where a few miles hardly matter, to coastal navigation, where they can be fatal; and the two different questions about it.',
     'A long ocean track on GNSS and dead reckoning approaching a coast; the landfall position where the ship must identify the coast and confirm her position by independent means. Two boxes: choosing the landfall position is a planning decision made before the ocean passage; making the landfall is what the OOW does on watch.')
def f31():
    g = head('Landfall: ocean to coast')
    g += r(20, 52, 560, 210, SEA, 'none', 0, 10)
    g += p('M480 52 H580 V262 H500 Q470 220 490 170 Q510 120 480 52 Z', LAND, LANDLINE, 1.6)
    g += p('M40 200 Q200 190 330 160 Q400 146 450 150', 'none', RED, 3, ' stroke-dasharray="10 6"')
    g += ship_icon(200, 190, 80, 1) + t(120, 230, 'Ocean: GNSS and DR;', 12.5, INK, 700, 'middle') + t(120, 246, 'a few miles hardly matter', 12, MUTED, 400, 'middle')
    g += c(450, 150, 9, '#fff', NO, 2.5) + t(440, 126, 'Landfall position', 12.5, NO, 700, 'end')
    g += t(440, 186, 'Identify the coast;', 12.5, INK, 700, 'end') + t(440, 202, 'confirm by independent means', 12, MUTED, 400, 'end')
    g += box(20, 278, 270, 96, 'Choosing the landfall position', 'A planning decision, made before the ocean passage', LIGHT)
    g += box(310, 278, 270, 96, 'Making the landfall', 'What the OOW does on the watch', ACCBG, WARN)
    g += t(300, 396, 'Read the stem: which of the two is it asking about?', 13, NO, 700, 'middle')
    return svg(W, 408, g, 'Landfall overview')


@fig('1e.9', 'S1-T32', 'When to call the master at the landfall, and what you do while he is on the way.',
     'Seven triggers: the landfall light or coast not sighted by the time expected; land, a mark or a change in soundings that was not expected; visibility reducing below that needed for the approach; the position not established with confidence, or two methods disagree; failure of engines, steering, radar, gyro or other equipment needed; the position named in the standing or night orders; any doubt whatever. Below: you are still the OOW until he arrives: reduce speed, alter away if needed, fix by an independent method.')
def f32():
    g = head('Call the master at the landfall when…')
    items = ['Light or coast not sighted by the time expected', 'Unexpected land, mark or change in soundings', 'Visibility reducing below that needed', 'Position not certain, or two methods disagree',
             'Engines, steering, radar or gyro fail', 'At the position in the standing or night orders', 'Any doubt whatever']
    for k, s2 in enumerate(items):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 52 + row * 62
        if k == 6: x = 20
        wdd = 560 if k == 6 else 276
        g += r(x, y, wdd, 52, LIGHT, 'none', 0, 9) + badge(x + 22, y + 26, k + 1, NAVY)
        ls = wrapw(s2, 28 if k < 6 else 60)
        g += tl(x + 44, y + 22 + (8 if len(ls) == 1 else 0), ls, 13.5, INK, 600, lh=16.5)
    g += r(20, 306, 560, 70, ACCBG, 'none', 0, 9) + tl(34, 330, ['Until he arrives you are still the OOW: reduce speed, alter away', 'if needed, fix by an independent method, have the information ready.'], 13.5, WARN, 700, lh=19)
    return svg(W, 390, g, 'Calling the master at landfall')


@fig('1e.12', 'S1-T33', 'The publications to consult before a landfall, and which question each answers.',
     'Nine publication tiles: Sailing Directions (the coast and approaches), List of Lights and Fog Signals (the landfall light’s character, elevation and range), List of Radio Signals Volume 6 (pilotage and VTS) and Volume 3 (maritime safety information, weather, navigational warnings), Tide Tables, Tidal Stream Atlas, Notices to Mariners (annual and weekly), the Mariner’s Handbook NP100, and the Guide to Port Entry.')
def f33():
    g = head('Publications before the landfall')
    books = [('Sailing Directions', 'coast and approaches', NAVY), ('List of Lights and Fog Signals', 'light character, elevation, range', '#7a3b2e'),
             ('List of Radio Signals Vol 6', 'pilotage, VTS, reporting points', '#2f5d50'), ('List of Radio Signals Vol 3', 'MSI, weather, NAVTEX, warnings', '#2f5d50'),
             ('Tide Tables', 'heights and times', '#5b4a8a'), ('Tidal Stream Atlas', 'streams in the approach', '#5b4a8a'),
             ('Notices to Mariners', 'annual and weekly', '#8a5a00'), ('Mariner’s Handbook NP100', 'general guidance', MUTED), ('Guide to Port Entry', 'the port itself', '#264a73')]
    for k, (a, b, col) in enumerate(books):
        cc, row = k % 3, k // 3
        x, y = 20 + cc * 190, 52 + row * 104
        g += r(x, y, 180, 94, LIGHT, 'none', 0, 8) + r(x, y, 14, 94, col, 'none', 0, 4)
        g += tl(x + 24, y + 24, wrapw(a, 18), 13.5, NAVY, 700, lh=17) + tl(x + 24, y + 24 + len(wrapw(a, 18)) * 17 + 4, wrapw(b, 21), 12, MUTED, lh=15)
    return svg(W, 52 + 3 * 104 + 6, g, 'Landfall publications')


@fig('1e.19', 'S1-T34', 'Steep Head inbound: the light is above the horizon from 37 M, but in the visibility of the day is first seen at about 32 M, some 24 M before the landfall position 8 M off.',
     'A distance scale from the light at 0 to 40 miles, with the ship approaching from the right. Marks: 37 M geographical range, above the horizon but too faint to see; 32 M luminous range, first sighting; 8 M the landfall position. Between 32 M and 8 M, 24 miles. A note: not sighted inside 32 M, fix by another method and call the master.')
def f34():
    g = head('Steep Head: when to expect the light', 'Light elevation 156 m; height of eye 28 m')
    x0, x1 = 60, 560
    X = lambda m: x0 + (x1 - x0) * m / 40
    g += lighthouse(x0, 150, 1.1) + ln(x0, 160, x1, 160, INK, 2)
    for m in range(0, 41, 5): g += ln(X(m), 156, X(m), 164, INK, 1.4) + t(X(m), 180, str(m), 11.5, MUTED, 400, 'middle')
    g += t(x0 - 20, 196, 'miles from the light', 11.5, MUTED, 400, 'start')
    g += r(X(32), 120, X(37) - X(32), 24, '#e4e9ef', 'none', 0, 4) + t((X(32) + X(37)) / 2, 100, 'above the horizon,', 11, MUTED, 600, 'middle') + t((X(32) + X(37)) / 2, 112, 'too faint to see', 11, MUTED, 600, 'middle')
    g += r(X(0) + 14, 120, X(32) - X(0) - 14, 24, '#fff3c4', '#d7a500', 1.2, 4) + t((X(8) + X(32)) / 2, 137, 'in sight from about 32 M: about 24 M before', 12, '#7a5c00', 700, 'middle')
    for m, a, col, yy in [(37, 'Geographical range 37 M', MUTED, 270), (32, 'Luminous range 32 M: first seen (about)', OK, 248), (8, 'Landfall position 8 M', NO, 226)]:
        g += ln(X(m), 164, X(m), yy - 14, col, 2) + t(X(m) + (8 if m > 30 else 0), yy, a, 12.5, col, 700, 'end' if m > 30 else 'middle')
    g += ship_icon(X(39), 160, 270, 1)
    g += r(20, 288, 560, 64, NOBG, 'none', 0, 9) + tl(34, 312, ['Inside 32 M and still not sighted? Fix by another method and', 'call the master. On high ground it may be hidden by low cloud.'], 13, NO, 700, lh=18)
    return svg(W, 366, g, 'Steep Head approach')


@fig('1e.23', 'S1-T35', 'The classic question: the lower (front) light appears to starboard of the upper, so the ship is to port of the line and alters to starboard. The heading is a distractor.',
     'Left: plan view with a leading line from seaward to the front lower light and the rear upper light; the ship is to port of the line. Right: the view from the bridge, with the lower light seen to the right of the upper. Below, the four options: alter to port, crossed; alter to starboard, ticked; call the master and reduce speed, sensible but not the answer; maintain heading, crossed.')
def f35():
    g = head('Lower light to starboard of the upper', 'Follow the front light')
    g += r(20, 70, 270, 260, SEA, 'none', 0, 10) + t(155, 92, 'Plan view', 13, NAVY, 700, 'middle')
    g += ln(170, 110, 170, 320, MAG, 2, ' stroke-dasharray="8 5"') + t(178, 300, 'leading line', 11.5, MAG, 700)
    g += c(170, 118, 6, '#ffd84d', INK, 1.5) + t(184, 122, 'rear (upper)', 11.5, INK, 600) + c(170, 168, 6, '#ffd84d', INK, 1.5) + t(184, 172, 'front (lower)', 11.5, INK, 600)
    g += ship_icon(110, 280, 0, 1.1) + t(96, 316, 'ship to PORT', 12, NO, 700, 'middle') + t(96, 330, 'of the line', 12, NO, 700, 'middle')
    g += ln(110, 266, 170, 118, MUTED, 1, ' stroke-dasharray="3 3"') + ln(110, 266, 170, 168, MUTED, 1, ' stroke-dasharray="3 3"')
    g += r(310, 70, 270, 260, '#16222f', 'none', 0, 10) + t(445, 92, 'From the bridge', 13, '#fff', 700, 'middle')
    g += ln(310, 250, 580, 250, '#4b5d70', 1.5)
    g += c(430, 150, 8, '#ffe066', 'none', 0) + t(430, 132, 'upper', 11.5, '#cfd8e0', 600, 'middle')
    g += c(470, 210, 8, '#ffe066', 'none', 0) + t(470, 236, 'lower', 11.5, '#cfd8e0', 600, 'middle')
    g += t(445, 286, 'Lower light appears to the right', 12.5, '#fff', 700, 'middle') + t(445, 304, '(to starboard) of the upper', 12.5, '#fff', 700, 'middle')
    ck, yy = checklist(24, 362, [(False, 'Alter to port'), (True, 'Alter to starboard: regains the line'), (None, 'Call the master and reduce speed: sensible, but not the answer'), (False, 'Maintain heading')], 552, 24, 13.5)
    return svg(W, yy + 6, g + ck, 'Leading lights classic question')


@fig('1e.29', 'S1-T36', 'Warnings reach the ship from far out to close in: NAVAREA, then coastal (NAVTEX), then local port warnings; the chart is corrected to the latest weekly Notices to Mariners.',
     'Concentric zones closing the coast: NAVAREA warnings by recognised mobile satellite services (Inmarsat SafetyNET, Iridium SafetyCast) for the whole area; coastal warnings by NAVTEX for the coastal waters being closed; local warnings by the harbour authority on VHF for the port and approaches. Beside them: weekly Notices to Mariners correct the chart; the Annual Summary holds standing information; the weather forecast and visibility trend decide whether the approach is practicable.')
def f36():
    g = head('Navigational warnings, far to near')
    bands = [('NAVAREA', ['Long range, by satellite', '(SafetyNET, SafetyCast)'], '#d8e9f7', 210), ('Coastal', ['NAVTEX: the waters', 'you are closing'], '#c3dbf1', 170), ('Local', ['Harbour authority,', 'usually VHF'], '#a9cbec', 140)]
    x = 20
    for a2, b2, col, wd in bands:
        g += r(x, 52, wd, 260, col, 'none', 0, 0) + t(x + 12, 80, a2, 15, NAVY, 700) + tl(x + 12, 102, b2 + (['applies throughout'] if a2 == 'NAVAREA' else []), 12, INK, lh=15)
        x += wd
    g += p(f'M{x} 52 H580 V312 H{x} Q{x - 10} 180 {x} 52 Z', LAND, LANDLINE, 1.6)
    g += ship_icon(100, 220, 90, 1.1) + arrow(130, 220, 470, 220, MUTED, 1.8) + t(300, 244, 'closing the coast', 12, MUTED, 600, 'middle')
    ck, yy = checklist(24, 340, [(True, 'Weekly Notices to Mariners: chart corrected to the latest edition'), (None, 'Annual Summary: standing information, reissued each year'),
                                  (None, 'Weather and visibility trend: is the approach practicable?')], 552, 24, 13.5)
    return svg(W, yy + 6, g + ck, 'Navigational warnings')


# ---------------- Review ----------------
@fig('1-review.2', 'S1-T37', 'The Section 1 memory card as a picture: one line per outcome.',
     'Eight tiles with the memory-card phrases: 1a "Appraise, plan, execute, monitor"; 1a "Two independent means, largest scale chart"; 1a "Master, not DPA; fix the setting, not the alarm"; 1b "In at the ends, heading at right angles, round it not through it"; 1c "Fixed, charted, identifiable, conspicuous, and a good cut"; 1d "The card is the source; count the stars"; 1d "Safety contour drives the alarm; safety depth only prints the soundings"; 1e "LANDFALL, and follow the front light".')
def f37():
    g = head('Section 1 memory card')
    cards = [('1a', 'APPRAISE, PLAN, EXECUTE, MONITOR'), ('1a', 'TWO INDEPENDENT MEANS, LARGEST SCALE CHART'), ('1a', 'MASTER, not DPA; fix the SETTING, not the alarm'),
             ('1b', 'In at the ends, HEADING at right angles, ROUND IT not THROUGH IT'), ('1c', 'FIXED, CHARTED, IDENTIFIABLE, CONSPICUOUS, and a good cut'),
             ('1d', 'The CARD is the source. COUNT THE STARS.'), ('1d', 'SAFETY CONTOUR drives the ALARM; SAFETY DEPTH only prints the soundings'), ('1e', 'L A N D F A L L, and FOLLOW THE FRONT LIGHT')]
    for k, (ref, s2) in enumerate(cards):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 52 + row * 92
        g += r(x, y, 276, 82, LIGHT, 'none', 0, 9) + r(x, y, 46, 82, NAVY, 'none', 0, 9) + t(x + 23, y + 47, ref, 15, '#fff', 700, 'middle')
        ls = wrapw(s2, 27)
        g += tl(x + 58, y + 41 - (len(ls) - 1) * 8.5, ls, 13, INK, 700, lh=17)
    return svg(W, 52 + 4 * 92 + 4, g, 'Section 1 memory card')


@fig('1-review.3', 'S1-T38', 'Test yourself: read the front, answer aloud, then turn the card.',
     'Two flip cards, each with a front and a back: "Four stars?" and its back "CATZOC B"; "Which setting drives the anti-grounding alarm?" and its back "The safety contour". An arrow shows the card being turned.')
def f38():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    for k, (q, a) in enumerate([('Four stars?', 'CATZOC B'), ('Which setting drives the anti-grounding alarm?', 'The safety contour')]):
        y = 80 + k * 150
        g += r(20, y, 250, 124, '#fff', NAVY, 2, 10) + t(36, y + 24, 'FRONT', 11, MUTED, 700) + tl(145, y + 66 - (len(wrapw(q, 24)) - 1) * 9, wrapw(q, 24), 15, NAVY, 700, 'middle', 19)
        g += arrow(280, y + 62, 320, y + 62, ACC, 2.4)
        g += r(330, y, 250, 124, NAVY, 'none', 0, 10) + t(346, y + 24, 'BACK', 11, '#9fb6cf', 700) + t(455, y + 72, a, 17, '#fff', 700, 'middle')
    return svg(W, 390, g, 'Flip card self-test')


@fig('1-review.4', 'S1-T39', 'The self-test at exam pace: 20 questions in 50 minutes, about 2½ minutes each, then mark it and log every wrong answer.',
     'A timeline from 0 to 50 minutes divided into 20 equal blocks of 2½ minutes, followed by two steps: mark against the answers, and put every wrong answer in the error log.')
def f39():
    g = head('Self-test: how to sit it', '90 min ÷ 36 = 2½ minutes a question')
    x0, x1 = 20, 580
    wq = (x1 - x0) / 20
    for k in range(20):
        g += r(x0 + k * wq + 1, 84, wq - 3, 34, NAVY if k % 2 == 0 else BLUE, 'none', 0, 3) + t(x0 + k * wq + wq / 2, 106, str(k + 1), 11, '#fff', 700, 'middle')
    for m in (0, 10, 20, 30, 40, 50):
        x = x0 + (x1 - x0) * m / 50
        g += ln(x, 122, x, 130, INK, 1.4) + t(x, 146, f'{m} min', 11.5, MUTED, 400, 'middle' if 0 < m < 50 else ('start' if m == 0 else 'end'))
    g += box(20, 170, 176, 88, 'One sitting', 'No notes; the timer runs for 50 minutes', LIGHT, n=20)
    g += arrow(198, 214, 210, 214, MUTED, 2)
    g += box(212, 170, 176, 88, 'Mark it', 'Answers and notes are shown at the end', LIGHT, n=20)
    g += arrow(390, 214, 402, 214, MUTED, 2)
    g += box(404, 170, 176, 88, 'Error log', 'Every wrong answer, on the next screen', ACCBG, WARN, n=20)
    return svg(W, 272, g, 'Self-test pacing')


@fig('1-review.7', 'S1-T40', 'Where the Section 1 rules come from, grouped by outcome.',
     'Four groups. 1a and 1e watchkeeping and planning: IMO Resolution A.893(21), SOLAS Chapter V, STCW Code A-VIII/2, ICS Bridge Procedures Guide, MGN 379 and MGN 610. 1b specialised areas: IRPCS Rule 10, IMO Ships’ Routeing, MGN 372 and MGN 654. 1c and 1d charts and symbols: NP5011, NP5012, UKHO Quick Guide to ENC Symbols. 1e landfall: List of Lights and Fog Signals, Sailing Directions, List of Radio Signals, Notices to Mariners.')
def f40():
    g = head('Where the rules come from')
    groups = [('1a, 1e', 'Planning and watchkeeping', ['IMO Res. A.893(21)', 'SOLAS Chapter V', 'STCW Code A-VIII/2', 'ICS Bridge Procedures Guide', 'MGN 379, MGN 610']),
              ('1b', 'Specialised areas', ['IRPCS Rule 10', 'IMO Ships’ Routeing', 'MGN 372, MGN 654']),
              ('1c, 1d', 'Charts and symbols', ['NP5011', 'NP5012', 'UKHO Quick Guide to ENC Symbols']),
              ('1e', 'Landfall', ['List of Lights and Fog Signals', 'Sailing Directions', 'List of Radio Signals', 'Notices to Mariners'])]
    for k, (ref, a, items) in enumerate(groups):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 52 + row * 186
        g += r(x, y, 276, 176, LIGHT, 'none', 0, 9) + r(x + 12, y + 12, 62, 26, NAVY, 'none', 0, 13) + t(x + 43, y + 30, ref, 12.5, '#fff', 700, 'middle') + t(x + 84, y + 30, a, 13.5, NAVY, 700)
        for j, s2 in enumerate(items):
            g += c(x + 20, y + 58 + j * 24, 3.5, BLUE, BLUE, 0) + t(x + 32, y + 63 + j * 24, s2, 12.5, INK, 600)
    return svg(W, 52 + 2 * 186 + 4, g, 'Section 1 references')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures')
