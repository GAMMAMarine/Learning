"""Section 6 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s6_figures.py <out dir>
Every number printed in a figure is taken from the screen it sits on; check() asserts the arithmetic ones.
Figures avoid the answers to the worked examples that follow their screens."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *
_svg = svg
def svg(w, h, body, title): return _svg(w, int(round(h)), body, title)

FIGS = {}


def fig(screen, fid, caption, alt):
    def deco(fn):
        FIGS[screen] = (fid, fn, caption, alt); return fn
    return deco


def check():
    assert round(45 / 17 * 60) == 159                                   # 6-review.3: 17 in 45 min = 2 min 39 s each
    assert round(0.9 * 10.0, 2) == 9.0                                  # 6-5.21 example values (not the 6-5.22 item)


# ---------- generic builders (heights worked out from the wrapped text)
def tiles(title, sub, items, cols=2, y0=None, note=None, fill=LIGHT, hl=None):
    g = head(title, sub)
    y0 = y0 or (64 if not sub else (84 if len(wrapw(sub, 72)) < 2 else 104))
    wd = (560 - (cols - 1) * 10) / cols
    def need(a, b):
        return 22 + len(wrapw(a, int(wd / 8.4))) * 17 + (len(wrapw(b, int(wd / 7.0))) * 15.5 if b else 0) + 6
    h = max(need(a, b) for a, b in items)
    gg, yb = tile_grid(items, y0, cols, h, fill)
    if hl is not None:
        k = hl; cc, row = k % cols, k // cols
        gg = r(20 + cc * (wd + 10) - 2, y0 + row * (h + 10) - 2, wd + 4, h + 4, 'none', ACC, 3, 10) + gg
    g += gg
    if note: g += notebar(yb + 2, *note); yb += 2 + nbh(note[1])
    return g, yb


def notebar(y, kind, s):
    fill, col = {'no': (NOBG, NO), 'ok': (OKBG, OK), 'warn': (ACCBG, WARN), 'info': ('#dbe7f5', NAVY)}[kind]
    ls = wrapw(s, 72)
    hh = 26 + 18 * len(ls)
    g = r(20, y, 560, hh, fill, 'none', 0, 9)
    x = 36
    if kind == 'no': g += cross(40, y + hh / 2, 0.55); x = 58
    if kind == 'ok': g += tick(40, y + hh / 2, 0.55); x = 58
    g += tl(x, y + hh / 2 + 5 - (len(ls) - 1) * 9, ls, 13.5, col, 700, lh=18)
    return g


def nbh(s): return 26 + 18 * len(wrapw(s, 72))


def flows(title, sub, steps, note=None, num=True):
    g = head(title, sub)
    y0 = 64 if not sub else 84
    w = 560
    nt = max(len(wrapw(a, int((w - 60) / 8.4))) for a, _ in steps)
    nb = max(len(wrapw(b, int((w - 60) / 7.2))) if b else 0 for _, b in steps)
    h = 26 + 18 * nt + 15.5 * nb
    g += flow_v(20, y0, w, steps, 16, h, num=num)
    yb = y0 + len(steps) * (h + 16)
    if note:
        g += notebar(yb, *note); yb += 26 + 18 * len(wrapw(note[1], 72)) + 12
    return g, yb


def twocol(title, sub, lt, li, rt, ri, note=None, lgood=True, rgood=False, split=280):
    g = head(title, sub)
    y0 = 64 if not sub else 84
    y0 = 64 if not sub else (84 if len(wrapw(sub, 72)) < 2 else 104)
    lw, rw = split - 30, 560 - split
    a, ya = checklist(36, y0 + 58, [(lgood if lgood is not None else None, s) for s in li], lw, 28, 13.5)
    b, yb2 = checklist(46 + lw + 14, y0 + 58, [(rgood if rgood is not None else None, s) for s in ri], rw - 10, 28, 13.5)
    hh = max(ya, yb2) - y0 - 6
    lf = OKBG if lgood else (NOBG if lgood is False else LIGHT)
    rf = OKBG if rgood else (NOBG if rgood is False else LIGHT)
    lc = OK if lgood else (NO if lgood is False else NAVY)
    rc = OK if rgood else (NO if rgood is False else NAVY)
    g += r(20, y0, lw + 10, hh, lf, 'none', 0, 10) + tl(36, y0 + 26, wrapw(lt, int(lw / 8.2)), 14.5, lc, 700, lh=18)
    g += r(40 + lw, y0, 560 - lw - 20, hh, rf, 'none', 0, 10) + tl(56 + lw, y0 + 26, wrapw(rt, int(rw / 8.2)), 14.5, rc, 700, lh=18)
    g += a + b
    yb = y0 + hh + 10
    if note:
        g += notebar(yb, *note); yb += 26 + 18 * len(wrapw(note[1], 72)) + 12
    return g, yb


def dash(x1, y1, x2, y2, col=MUTED, sw=1.4): return ln(x1, y1, x2, y2, col, sw, ' stroke-dasharray="5 4"')


def tilecol(x, y0, w, items, gap=8):
    g = ''; y = y0
    for a, b in items:
        ta = wrapw(a, int(w / 8.4)); tb = wrapw(b, int(w / 7.0)) if b else []
        h = 22 + len(ta) * 17 + len(tb) * 15.5 + 4
        g += r(x, y, w, h, LIGHT, 'none', 0, 9) + tl(x + 12, y + 22, ta, 14, NAVY, 700, lh=17) + tl(x + 12, y + 22 + len(ta) * 17, tb, 12.5, INK, lh=15.5)
        y += h + gap
    return g, y


def done(g, yb, name): return svg(W, yb + 10, g, name)


def T(screen, fid, cap, alt, title, sub, items, cols=2, note=None, hl=None):
    @fig(screen, fid, cap, alt)
    def f():
        g, yb = tiles(title, sub, items, cols, note=note, hl=hl); return done(g, yb, title)
    return f


def F(screen, fid, cap, alt, title, sub, steps, note=None, num=True):
    @fig(screen, fid, cap, alt)
    def f():
        g, yb = flows(title, sub, steps, note, num); return done(g, yb, title)
    return f


def C(screen, fid, cap, alt, title, sub, lt, li, rt, ri, note=None, lgood=True, rgood=False, split=280):
    @fig(screen, fid, cap, alt)
    def f():
        g, yb = twocol(title, sub, lt, li, rt, ri, note, lgood, rgood, split); return done(g, yb, title)
    return f


# ------------------------------------------------------------------ 6-intro
T('6-intro.2', 'S6-T01', 'Section 6 is the OOW’s whole job beyond the chart: at sea, at anchor, in port, and wherever the international rules apply.',
  'Four tiles: at sea, lookout, fixing and calling the master; at anchor, keeping the ship where she was put; in port, access, moorings, cargo, ballast, security and pollution prevention; the rules, MARPOL, the IMDG Code and SOLAS on deck, in the record books and at the pilot ladder.',
  'Where navigation meets the rest of the job', 'One outcome, 6a: short practical rules, each applied on a real watch',
  [('At sea', 'Lookout, fixing the ship, calling the master'), ('At anchor', 'Keeping the ship where she was put'),
   ('In port', 'Access, moorings, cargo, ballast, security, pollution'), ('The rules', 'MARPOL, IMDG Code, SOLAS: on deck, in the books, at the ladder')],
  note=('warn', 'The marks go to the exact rule: the number, the direction, the order of the actions'))

T('6-intro.3', 'S6-T02', 'One outcome, 6a, taught in five topic lessons and a review. A question on any of them counts towards the same outcome.',
  'A banner for outcome 6a, maintaining a deck watch in port, at anchor and at sea, above five tiles: 6·1 the navigational watch; 6·2 anchor, port and cargo watches and pilot transfer; 6·3 enclosed space entry; 6·4 MARPOL Annexes I to VI; 6·5 dangerous goods, inert gas and bulk cargoes; and a sixth tile, 6·R review.',
  'One outcome, five topic lessons', 'Outcome 6a: maintaining a deck watch in port, at anchor and at sea',
  [('6·1', 'The navigational watch'), ('6·2', 'Anchor, port and cargo watches; pilot transfer'), ('6·3', 'Enclosed space entry'),
   ('6·4', 'MARPOL Annexes I to VI'), ('6·5', 'Dangerous goods, inert gas, bulk cargoes'), ('6·R', 'Section 6 review')], cols=3)


@fig('6-intro.4', 'S6-T03', 'The duty-officer test: if the OOW can see it, check it or put it right on watch, it can be asked. If it is fixed when the equipment is made, it is not.',
     'A decision: could the officer of the watch see, check or put this right on watch? Yes leads to learn it exactly, it can be asked, with examples: rubber steps at the bottom of the pilot ladder, the lead of the tripping line, equipment kept at the ladder, the accommodation ladder angle. No leads to not asked, with the example of the distance between pilot ladder steps.')
def f03():
    g = head('The duty-officer test')
    g += r(20, 60, 560, 52, NAVY, 'none', 0, 10) + t(300, 92, 'Could the OOW see it, check it or put it right on watch?', 15, '#fff', 700, 'middle')
    g += arrow(160, 114, 160, 136, OK, 2.2) + t(170, 130, 'yes', 12.5, OK, 700) + arrow(440, 114, 440, 136, NO, 2.2) + t(450, 130, 'no', 12.5, NO, 700)
    g += r(20, 138, 280, 180, OKBG, 'none', 0, 10) + t(36, 164, 'Learn it exactly: it can be asked', 14, OK, 700)
    a, _ = checklist(36, 194, [(True, 'Rubber steps at the bottom'), (True, 'Which way the tripping line leads'), (True, 'Equipment kept at the ladder'), (True, 'Accommodation ladder angle')], 250, 28, 13)
    g += r(310, 138, 270, 180, NOBG, 'none', 0, 10) + t(326, 164, 'Not asked', 14, NO, 700)
    b, _ = checklist(326, 194, [(False, 'The distance between the steps: fixed when the ladder is made')], 240, 28, 13)
    return svg(W, 332, g + a + b, 'Duty-officer test')


T('6-intro.5', 'S6-T04', 'What the examiner described: every row is something the OOW does or checks. Learn the numbers exactly and practise reading the pictures.',
  'Eight tiles: pilot and accommodation ladders; enclosed space gas limits; IMDG classes; a leaking container’s placard; the spillage schedule from the Dangerous Goods List, as a dropdown; the record books; MARPOL discharge criteria; the inert gas system failing.',
  'What the examiner described', 'Numbers to learn, pictures to read',
  [('Pilot ladder', 'Rubber steps, tripping line, equipment; ladder angle'), ('Enclosed space', 'Oxygen required; limits of other gases'),
   ('IMDG classes', 'Which class has which description'), ('Leaking container', 'Read the placard: what are the dangers?'),
   ('Dangerous Goods List', 'Which spillage schedule? A dropdown'), ('Record books', 'Oil Record Book I or II; Garbage Record Book'),
   ('MARPOL criteria', '15 ppm machinery space; tanker cargo; Annex II, sewage'), ('Inert gas failure', 'What action will you take?')])

C('6-intro.6', 'S6-T05', 'How the options are written: the wrong option is often the right action with one word changed. Treat every option as its own true-or-false decision.',
  'Two columns. Right: inert gas failure, close the deck isolating valve; pilot ladder retrieval line leads forward; bunkering, Part I; machinery bilge at 15 ppm, outside the Antarctic area. One word changed: open the deck isolating valve; leads aft; Part II; inside the Antarctic area. Below: in multiple response select every correct option and no wrong one; None of the given options is sometimes the key.',
  'How the questions are written', 'Four to seven options, sometimes eight; most include “None of the given options”',
  'The right action', ['IG failure: CLOSE the deck isolating valve', 'Retrieval line leads FORWARD', 'Bunkering: Part I', 'Bilge at 15 ppm: OUTSIDE the Antarctic area'],
  'One word changed', ['IG failure: OPEN the deck isolating valve', 'Retrieval line leads AFT', 'Bunkering: Part II', 'Bilge at 15 ppm: INSIDE the Antarctic area'],
  note=('info', 'Multiple response: every correct option and no wrong one. “None of the given options” is sometimes the key.'))


@fig('6-intro.7', 'S6-T06', 'The route through Section 6, and the habit that catches the swapped number: learn each number with the thing it belongs to.',
     'Six chips in order: 6·1, 6·2, 6·3, 6·4, 6·5 and the review. Below, pairs of numbers that distractors swap: 3 and 12 nautical miles, 15 ppm and 30 litres per mile, two and three years, 30°, 45° and 55°, each to be learnt with what it belongs to.')
def f06():
    g = head('How to work through Section 6')
    labels = ['6·1', '6·2', '6·3', '6·4', '6·5', 'Review']
    for k, s in enumerate(labels):
        x = 20 + k * 95
        g += r(x, 62, 85, 42, NAVY if k < 5 else ACC, 'none', 0, 21) + t(x + 42.5, 89, s, 14, '#fff', 700, 'middle')
        if k < 5: g += arrow(x + 86, 83, x + 94, 83, MUTED, 2)
    g += t(20, 136, 'Learn the numbers as pairs: each with what it belongs to', 14.5, NAVY, 700)
    gg, yb = chips(20, 150, ['3 nm  ·  12 nm', '15 ppm  ·  30 litres per mile', '2 years  ·  3 years', '30°  ·  45°  ·  55°'], 560, ACCBG, WARN, 13.5, 10)
    return svg(W, yb + 14, g + gg, 'Route')


# ------------------------------------------------------------------ 6-1
@fig('6-1.2', 'S6-T07', 'The OOW is the master’s representative and primarily responsible, at all times, for safe navigation. The master’s orders add to the STCW minimum, never subtract.',
     'A layered stack: at the base, the STCW Code, Section A-VIII/2, the minimum; above it the master’s standing orders and night orders, which add the ship’s own requirements. Beside it, the OOW: primarily responsible at all times, with a pilot aboard, while the master is on his way, and during a handover.')
def f07():
    g = head('The OOW is the master’s representative', 'Primarily responsible at all times for safe navigation and the COLREGs')
    g += r(20, 86, 300, 60, '#dbe7f5', 'none', 0, 9) + tl(36, 110, ['Master’s standing and night orders', 'add the ship’s own requirements'], 13.5, NAVY, 700, lh=18)
    g += t(170, 162, '+', 18, MUTED, 700, 'middle')
    g += r(20, 170, 300, 60, NAVY, 'none', 0, 9) + tl(36, 194, ['STCW Code, Section A-VIII/2', 'the minimum'], 13.5, '#fff', 700, lh=18)
    g += r(340, 86, 240, 170, LIGHT, 'none', 0, 10) + place(370, 126, i_person(NAVY, 0.9)) + t(396, 124, 'The OOW, responsible', 14, NAVY, 700)
    ck, _ = checklist(356, 166, [(True, 'With a pilot aboard'), (True, 'While the master comes up'), (True, 'During a handover')], 220, 28, 12.5)
    s_ = 'Orders and situation disagree? The safe action and a call to the master come first.'
    g += notebar(270, 'warn', s_)
    return svg(W, 270 + nbh(s_) + 10, g + ck, 'Master’s representative')


C('6-1.3', 'S6-T08', 'Rule 5: a proper lookout by sight and hearing and all available means. Nothing else may be given to the lookout that could interfere with full attention.',
  'Two columns. Full attention: looking and listening, using radar, AIS and the electronic chart as available means. Not a proper lookout: also steering by hand, writing up the log, working on deck, relying on radar or AIS instead of a person.',
  'A proper lookout', 'IRPCS Rule 5: by sight and hearing, and by all available means',
  'Full attention', ['Looking and listening', 'Radar, AIS and the electronic chart as aids'],
  'Interferes with the lookout', ['Also steering by hand', 'Also writing up the log', 'Also working on deck', 'A screen in place of a person'],
  note=('info', 'The test: could anything else that person is doing make them miss a light, a sound or a small target?'))

T('6-1.5', 'S6-T09', 'What the master weighs in deciding how the watch is made up. The OOW’s own list for acting as sole lookout is a different list, on the previous screen.',
  'Five tiles of the master’s factors for the composition of the watch: the operational status of bridge instrumentation, controls and alarms; the size of the ship and the field of vision from the conning position; the configuration of the bridge; the experience and familiarity of the OOW; the additional workload. A note: the sole-lookout factors are a separate list, weighed by the OOW each occasion.',
  'Composition of the watch: the master’s list', 'Keep it apart from the OOW’s sole-lookout list',
  [('Bridge equipment', 'Operational status of instruments, controls and alarms'), ('Ship and view', 'Size of the ship; field of vision from the conning position'),
   ('Bridge layout', 'Configuration that might inhibit sight or hearing'), ('The OOW', 'Experience; familiarity with equipment, procedures, handling'),
   ('Workload', 'Ship’s functions, operating requirements, anticipated manoeuvres')],
  note=('info', 'Sole lookout is the OOW’s decision, on each occasion, from a different list'))


@fig('6-1.8', 'S6-T10', 'The watch passes only when the relief is fully aware of the situation and fit for duty, and never in the middle of a manoeuvre.',
     'Two gates in sequence before the watch is handed over: one, the relieving officer is fully aware of the situation; two, the relieving officer is fit for duty. A barrier marked manoeuvre in progress: wait until the action is complete. A note: if there is doubt about fitness, the master is told.')
def f10():
    g = head('Handing over: aware and fit')
    for k, (a, b) in enumerate([('Fully aware', 'of the situation'), ('Fit for duty', 'checked by the officer handing over')]):
        x = 20 + k * 190
        g += r(x, 64, 170, 90, OKBG, 'none', 0, 10) + tick(x + 22, 90, 0.6) + t(x + 40, 95, a, 15, OK, 700) + tl(x + 18, 120, wrapw(b, 22), 12.5, INK, lh=15)
        g += arrow(x + 172, 109, x + 188, 109, MUTED, 2)
    g += r(400, 64, 180, 90, NAVY, 'none', 0, 10) + tl(490, 102, ['Watch', 'handed over'], 15, '#fff', 700, 'middle', 19)
    g += r(20, 172, 560, 64, NOBG, 'none', 0, 10) + cross(42, 204, 0.6) + tl(62, 198, ['Manoeuvre in progress: do not take over.', 'The relief waits until the action is complete.'], 13.5, NO, 700, lh=18)
    s_ = 'Doubt about the relief’s fitness: the watch stays where it is, and the master is told'
    g += notebar(250, 'info', s_)
    return svg(W, 250 + nbh(s_) + 10, g, 'Handover')


C('6-1.9', 'S6-T11', 'Two checklists: at sea the relief checks the ship moving; in port, the ship standing still and the people and work aboard.',
  'Two columns. At sea, the ship moving: position, course and speed; compass errors; traffic in sight; traffic and the weather ahead; under-keel clearance. In port, the ship standing still: depth and tide at the berth; moorings, anchors and cable; bilges, ballast and cargo work; who is on board and shore contacts.',
  'What to check before taking over', 'If an option only makes sense under way, it belongs at sea',
  'At sea: the ship MOVING', ['Position, course, speed', 'Compass errors', 'Traffic and the weather ahead', 'Under-keel clearance'],
  'In port: the ship STANDING STILL', ['Depth and tide at the berth', 'Moorings, anchors, cable', 'Bilges, ballast, cargo work', 'Who is on board; shore contacts'],
  lgood=None, rgood=None)

T('6-1.12', 'S6-T12', 'When to call the master, grouped by the memory aid: can’t see, can’t steer, can’t cope, and anything you didn’t expect.',
  'Four tiles. Can’t see: restricted visibility. Can’t steer: difficulty keeping course; breakdown of engines, steering or essential equipment. Can’t cope: traffic causing concern, heavy weather with a doubt about damage, radio failure, any emergency or doubt. Didn’t expect: land, a mark or soundings not obtained when expected, or found unexpectedly. Below: not on the list, the ordinary work of the watch.',
  'When to call the master', '“CAN’T SEE, CAN’T STEER, CAN’T COPE — and anything you DIDN’T EXPECT”',
  [('CAN’T SEE', 'Restricted visibility, met or expected'), ('CAN’T STEER', 'Difficulty keeping course; engines, steering or essential equipment fail'),
   ('CAN’T COPE', 'Traffic concern, heavy weather doubt, radio failure, emergency, any doubt'), ('DIDN’T EXPECT', 'Land, mark or soundings missed, or met unexpectedly; ice, a derelict')],
  note=('info', 'Not on the list: a planned alteration, a routine fix, the change of watch'))

F('6-1.13', 'S6-T13', 'Calling the master does not hand over the watch: the OOW acts for safety now and stays responsible until the master takes over.',
  'Three steps on a timeline: call the master; the OOW keeps the watch and takes immediate action for safety, such as an alteration or a reduction of speed; the master takes over only when he says so, clearly, on the bridge. A cross: waiting for the master while the danger grows.',
  'Calling the master does not hand over the watch', None,
  [('Call the master', '“I’m coming up.”'), ('The watch is still yours', 'Alter or reduce speed now if safety needs it; tell him when he arrives'),
   ('The master takes over', 'Only when he says so, clearly, on the bridge')],
  note=('no', 'Waiting for the master while the danger grows'))


@fig('6-1.16', 'S6-T14', 'Cross-checking: two screens fed by one GNSS receiver are one source, not two. A real cross-check uses a different principle.',
     'Left: one GNSS receiver feeding both the ECDIS and the radar overlay, which agree with each other, marked one source. Right: independent checks, a visual bearing, a radar range from a charted object and a sounding against the charted depth, each marked a real cross-check.')
def f14():
    g = head('Cross-check: one source, not two', 'MGN 379: understand limitations; do not over-rely on one aid')
    g += r(20, 84, 270, 210, NOBG, 'none', 0, 10) + t(36, 108, 'Agreement proves nothing', 14, NO, 700)
    g += r(105, 124, 100, 36, NAVY, 'none', 0, 6) + t(155, 147, 'GNSS', 14, '#fff', 700, 'middle')
    for k, s in enumerate(['ECDIS', 'Radar overlay']):
        x = 40 + k * 130
        g += arrow(155, 162, x + 50, 204, MUTED, 1.8) + r(x, 206, 100, 36, '#fff', NAVY, 1.6, 6) + t(x + 50, 229, s, 13, NAVY, 700, 'middle')
    g += t(155, 276, 'one receiver = one source', 13, NO, 700, 'middle')
    g += r(310, 84, 270, 210, OKBG, 'none', 0, 10) + t(326, 108, 'A different principle', 14, OK, 700)
    ck, _ = checklist(326, 140, [(True, 'A visual bearing'), (True, 'A radar range from a charted object'), (True, 'A sounding against the charted depth'), (True, 'A visual lookout, not AIS alone')], 240, 32, 13.5)
    return svg(W, 308, g + ck, 'One source')


C('6-1.17', 'S6-T15', 'Settings are choices for the conditions and the task; performance checks show whether the equipment works, whatever was chosen.',
  'Two columns. Settings, the operator’s choices: safety contour and depth, cross-track limits and alarms; sea-stabilised radar for collision avoidance and the open sea, ground-stabilised for coastal navigation and pilotage. Performance checks: radar performance monitor, heading marker alignment, range accuracy, gyro and GNSS inputs to ECDIS and ARPA.',
  'Settings against checks', '“SEA for collision, GROUND for coastal and pilotage work”',
  'Settings: your choices', ['Safety contour and depth', 'Cross-track limits, alarms', 'SEA-stabilised: collision, open sea', 'GROUND-stabilised: coastal, pilotage'],
  'Performance checks', ['Radar performance monitor', 'Heading marker alignment', 'Range accuracy', 'Gyro and GNSS inputs confirmed'],
  lgood=None, rgood=None)

F('6-1.20', 'S6-T16', 'The pilot advises; the master remains responsible. Doubt about the pilot is handled in two steps, in this order.',
  'Two steps: first, seek clarification from the pilot; second, if doubt remains, notify the master immediately and take whatever action is necessary before he arrives. A cross on each side: countermanding without asking skips step one; following an order into danger because the pilot has the con forgets that the OOW is still responsible.',
  'The pilot on the bridge', '“The pilot ADVISES. The master remains RESPONSIBLE.”',
  [('Ask the pilot', 'Seek clarification of his actions or intentions'), ('Doubt remains: call the master at once', 'And take whatever action safety needs before he arrives')],
  note=('no', 'Countermanding without asking skips step 1; following an order into danger forgets the OOW is still responsible'))

T('6-1.23', 'S6-T17', 'SOLAS V/26: within twelve hours before departure, every way of steering, every alarm and the communication with aft are checked and tested.',
  'Six tiles: main, auxiliary and remote control systems; bridge steering positions and emergency power; rudder angle indicators against the actual rudder; power failure and power unit failure alarms; automatic isolating arrangements; full rudder movement, visual inspection of gear and linkage, and bridge to steering gear communications.',
  'Steering gear: the test before departure', 'SOLAS Chapter V Regulation 26: within 12 hours before departure',
  [('Gear and control', 'Main, auxiliary, remote control systems'), ('Positions and power', 'Bridge steering positions; emergency power'),
   ('Indicators', 'Rudder angle indicators against the ACTUAL rudder'), ('Alarms', 'Control power failure; power unit failure'),
   ('Automatics', 'Automatic isolating arrangements'), ('Movement and comms', 'Full rudder movement; gear and linkage; bridge to aft')])


@fig('6-1.24', 'S6-T18', 'Three time limits for three different things: 12 hours for the test before departure, 3 months for the emergency steering drill, once a week where the 12-hour test is waived.',
     'Three cards: 12 hours, the steering gear test before departure; 3 months, the emergency steering drill, with direct control from the steering gear compartment and communications; once a week, the checks and tests where the Administration has waived the 12-hour test for a ship on short voyages. Below: operating instructions with a block diagram displayed on the bridge and aft; dates recorded in the log book.')
def f18():
    g = head('Drills, instructions and records', 'Distractors swap the time limits')
    cards = [('12 hours', 'Steering test before departure'), ('3 months', 'Emergency steering drill'), ('1 week', 'Checks where the 12-h test is waived')]
    for k, (a, b) in enumerate(cards):
        x = 20 + k * 190
        g += r(x, 84, 180, 120, NAVY if k == 0 else (BLUE if k == 1 else ACC), 'none', 0, 10) + t(x + 90, 126, a, 24, '#fff', 700, 'middle')
        g += tl(x + 90, 156, wrapw(b, 22), 13, '#fff', 700, 'middle', 17)
    ck, yy = checklist(36, 236, [(True, 'Drill: direct control from the steering gear compartment, and the communications'), (True, 'Instructions and a block diagram displayed on the bridge and aft'), (True, 'Dates of tests and details of drills recorded in the log book')], 540, 28, 13.5)
    return svg(W, yy + 4, g + ck, 'Time limits')


F('6-1.25', 'S6-T19', 'Steering failure: the changeover comes first, because it takes seconds and may give the steering back. Everything else follows in order.',
  'Steps in order: change over to the other power unit or hand steering; if that fails, emergency steering in the steering gear compartment with communications; inform the master and engine room; reduce speed and assess the sea room; if unable to manoeuvre, not-under-command lights and shapes, and in restricted visibility the Rule 35(c) signal; warn others and VTS; fix the position and consider anchoring; record and report under the SMS.',
  'Steering gear failure or alarm', 'In this order',
  [('Change over', 'Other power unit, or hand steering'), ('Emergency steering aft', 'Steering gear compartment; establish communications'),
   ('Inform master and engine room', None), ('Reduce speed; assess sea room', None),
   ('Not under command', 'Lights and shapes; restricted visibility: one prolonged, two short'),
   ('Warn others; inform VTS; fix; consider anchoring; record', None)])

T('6-1.29', 'S6-T20', 'The three situations of IAMSAR Volume III differ in what the bridge knows: seen now, reported after a delay, or missing with the time unknown.',
  'Three tiles: immediate action, the person seen going overboard from the bridge, time is now; delayed action, reported by an eyewitness, a known time but some has passed; person missing, time of going over not known. Below: the situation decides the turn; Williamson in all three, Anderson for immediate action, Scharnov for delayed action with the time known, not for immediate action.',
  'Man overboard: the three situations', 'IAMSAR Manual, Volume III: what does the bridge know?',
  [('Immediate action', 'Seen going over from the bridge. Time: now'), ('Delayed action', 'Reported by an eyewitness. Time known, but some has passed'),
   ('Person missing', 'Reported missing. Time of going over not known')], cols=3,
  note=('info', 'The situation decides the turn: Williamson in all three; Anderson for immediate action; Scharnov for delayed action with the time known, not immediate action'))

C('6-1.33', 'S6-T21', 'The Williamson turn brings the ship back down her own track, so she passes through the water the person went into even when nobody can see him. The price is distance and time.',
  'Two columns. Advantages: makes good the original track line; good in reduced visibility; simple to carry out. Disadvantages: takes the ship farther from the scene; slow procedure. Below: the 60° point varies with the ship’s turning characteristics and loading, established by trials and recorded on the bridge.',
  'Williamson turn: for and against', None,
  'Advantages', ['Makes good the original track line', 'Good in reduced visibility', 'Simple to carry out'],
  'Disadvantages', ['Farther from the scene', 'Slow procedure'],
  note=('info', 'The 60° point varies with turning characteristics and loading: establish it by trials, record it on the bridge'))


# ------------------------------------------------------------------ 6-2
@fig('6-2.2', 'S6-T22', 'At anchor the ship is not under way, but she is not secure either. The anchor watch is a navigational watch with the ship standing still.',
     'A ship at anchor with two bearing lines to fixed shore marks, checked at frequent intervals. Around it, the duties: plot the position; check she is holding; lookout and rounds; weather, tide and sea; engines at the readiness the master ordered; lights, shapes and sound signals; notify the master if she drags or visibility deteriorates; prevent pollution.')
def f22():
    g = head('The anchor watch', 'Not under way (Rule 3), but not secure either')
    g += r(20, 84, 250, 220, SEA, 'none', 0, 10) + p('M20 84 L 270 84 L 270 128 Q 200 118 150 124 Q 90 130 20 116 Z', LAND, LANDLINE, 1.4)
    g += place(80, 112, p('M0 -10 L6 4 L-6 4 Z', NAVY, NAVY, 1), 1) + place(220, 106, p('M0 -10 L6 4 L-6 4 Z', NAVY, NAVY, 1), 1)
    g += dash(150, 240, 80, 114, ACC, 1.6) + dash(150, 240, 220, 108, ACC, 1.6) + ship_icon(150, 248, 340, 1.2)
    g += c(150, 232, 3, INK, INK, 0) + t(145, 286, 'bearings of fixed marks, often', 12, WARN, 700, 'middle')
    ck, yy = checklist(296, 108, [(None, 'Plot the position as soon as practicable'), (None, 'Check she is holding, by bearings'), (None, 'Lookout; periodic rounds'),
                                  (None, 'Weather, tide and sea state'), (None, 'Engines at the master’s readiness'), (None, 'Lights, shapes, sound signals'),
                                  (None, 'Master told: dragging, or visibility'), (None, 'Prevent pollution')], 280, 24, 12.5)
    return svg(W, max(yy, 304) + 14, g + ck, 'Anchor watch')


F('6-2.8', 'S6-T23', 'Dragging: three immediate actions that take seconds, then the decision, which belongs to the master: hold, veer or weigh.',
  'Steps: inform the master; main engines on standby; crew to stations forward with a lookout. Then the decision: hold her up with engines and rudder, veer more cable if there is sea room, or weigh and proceed to sea or a safer anchorage, ready to slip in extremis. Throughout: warn others, inform the port or VTS, signals, monitor the under-keel clearance and the danger, and record.',
  'Actions on dragging', '“MASTER, ENGINES, CREW — then HOLD, VEER or WEIGH”',
  [('Master', 'Inform him immediately'), ('Engines', 'Main engines on standby'), ('Crew', 'To stations forward; post a lookout'),
   ('Then HOLD, VEER or WEIGH', 'Engines and rudder ease the cable; more cable if sea room; weigh, ready to slip in extremis')],
  note=('info', 'Throughout: warn others, inform port or VTS, correct signals, watch the UKC and the danger, record'))

T('6-2.10', 'S6-T24', 'The port and cargo watch: the ship safely moored and afloat, the plan followed, access controlled, and nothing in the water that should not be there.',
  'Seven tiles: moorings and gangway; draught, trim and list; cargo and ballast plan, stop operations if it is not followed or damage or spillage occurs; pollution prevention, scuppers plugged, drip trays, SOPEP; fire and safety, patrols, hot work permit; security, access control for the port’s level; signals and records. Below: stopping cargo work, tell the master and the terminal.',
  'The port and cargo watch', None,
  [('Moorings and gangway', 'Tend as tide and cargo change the draught'), ('Draught, trim, list', 'An unplanned list may mean a cargo or ballast error'),
   ('Cargo and ballast', 'Follow the plan; STOP if not followed, or damage or spill'), ('Pollution', 'Scuppers plugged, drip trays, SOPEP ready'),
   ('Fire and safety', 'Patrols; hot work under permit; smoking rules'), ('Security', 'Access control for the port’s security level'),
   ('Signals and records', 'Day and night signals; log entries')],
  note=('info', 'Stopping cargo work: tell the master and the terminal'))


@fig('6-2.17', 'S6-T25', 'Who does what under the ISPS Code, and who sets the level: the Contracting Government, not the ship. In port, the higher of the port State’s and flag State’s levels applies.',
     'Three role cards: the SSO on board, accountable to the master, implementing the ship security plan; the CSO ashore, responsible for the assessment and the plan and advising the threat; the PFSO, responsible for the port facility. A Declaration of Security links ship and port facility. Below: the level is set by the flag State for the ship and the port State for the port facility, and the ship complies with the port State’s level if it is higher.')
def f25():
    g = head('ISPS: who does what, who sets the level')
    roles = [('SSO', 'On board; to the master; the ship security plan', NAVY), ('CSO', 'Ashore; assessment and plan; advises the threat', BLUE), ('PFSO', 'The port facility; liaison with ships', ACC)]
    for k, (a, b, col) in enumerate(roles):
        x = 20 + k * 190
        g += r(x, 60, 180, 112, LIGHT, 'none', 0, 10) + r(x, 60, 180, 34, col, 'none', 0, 10) + t(x + 90, 83, a, 16, '#fff', 700, 'middle')
        g += tl(x + 90, 118, wrapw(b, 24), 12.5, INK, 600, 'middle', 16)
    g += r(120, 184, 360, 36, '#dbe7f5', 'none', 0, 8) + t(300, 207, 'Declaration of Security: ship ↔ port facility', 13, NAVY, 700, 'middle')
    s_ = 'The level is set by the Contracting Government (flag State for the ship, port State for the port facility), not by the ship. In port: the port’s level if higher.'
    g += notebar(234, 'warn', s_)
    return svg(W, 234 + nbh(s_) + 10, g, 'ISPS roles')


F('6-2.20', 'S6-T26', 'ISM element 9: non-conformities, accidents and hazardous situations are reported, investigated and analysed, and a near miss is a hazardous situation.',
  'A loop: report the near miss to the company; investigate; analyse; corrective action including measures to prevent recurrence; back to safer operation. Example: a swinging load misses a stevedore by a metre and nobody is hurt.',
  'Near-miss and SMS reporting', 'ISM Code, element 9 (paragraph 9.1)',
  [('Report', 'Non-conformities, accidents and hazardous situations, to the Company'), ('Investigate and analyse', 'To find the hole in the system, not to find fault'),
   ('Corrective action', 'Including measures to prevent recurrence')],
  note=('info', 'A load misses a stevedore by a metre and nobody is hurt: report it'))


def pilot_side(xa=20, xb=400):
    """ship side elevation with a correctly rigged pilot ladder (not to scale); deck at y 120, sea at 300"""
    g = r(xa, 120, xb - xa, 230, '#c7cfda', NAVY, 1.6, 0)
    xe = 580 if xb > 360 else xb + 10
    g += r(20, 300, xe - 20, 50, SEA, 'none', 0, 0, ' fill-opacity="0.85"') + ln(20, 300, xe, 300, BLUE, 2) + t(xe - 6, 294, 'sea', 11.5, BLUE, 700, 'end') + ln(xa, 104, xb, 104, NAVY, 1.4) + ln(xa, 104, xa, 120, NAVY, 1.4) + ln(xb, 104, xb, 120, NAVY, 1.4)
    g += t(xa + 8, 140, 'ship’s side', 11.5, NAVY, 700) + t(xa + 8, 340, 'aft', 12, MUTED, 700) + t(xb - 8, 340, 'forward', 12, MUTED, 700, 'end')
    mid = (xa + xb) / 2
    x0, x1 = mid - 20, mid + 20
    g += ln(x0, 120, x0, 292, '#7a5a2f', 2.2) + ln(x1, 120, x1, 292, '#7a5a2f', 2.2)
    for k in range(13):
        y = 288 - k * 13
        g += ln(x0, y, x1, y, '#333' if k < 4 else '#c08a4a', 3.4)
    ys = 288 - 4 * 13
    g += ln(x0 - 22, ys, x1 + 22, ys, '#7a5a2f', 4)
    g += p(f'M {x1} {ys} C {x1 + 40} {ys + 6} {xb - 60} {ys - 40} {xb - 30} 120', 'none', NO, 1.8, ' stroke-dasharray="5 3"')
    g += t(x0 - 26, 294, 'four rubber', 11, INK, 700, 'end') + t(x0 - 26, ys + 4, 'spreader: 5th step', 11, INK, 700, 'end') + t(xb - 34, 150, 'line leads forward', 11, NO, 700, 'end')
    g += c(x0 - 4, 118, 3, INK, INK, 0) + c(x1 + 4, 118, 3, INK, INK, 0)
    return g


@fig('6-2.22', 'S6-T27', 'Pilot transfer: the responsible officer supervises the rigging and the transfer, in communication with the bridge, and arranges the escort. Ladder not to scale.',
     'A ship’s side with a pilot ladder rigged, not to scale. On deck, the responsible officer with a radio, in communication with the bridge. A note: the officer also arranges the pilot’s escort to and from the bridge; SOLAS Chapter V Regulation 23 and Resolution A.1045(27); everything the officer can see and correct at the ladder is examinable.')
def f27():
    g = head('Pilot transfer: who supervises', 'SOLAS V/23 and Resolution A.1045(27); ladder not to scale')
    g += pilot_side()
    g += place(300, 84, i_person(ACC, 0.75)) + r(312, 70, 7, 12, NAVY, 'none', 0, 2) + t(328, 76, 'responsible officer,', 12, WARN, 700) + t(328, 92, 'in contact with the bridge', 11.5, INK)
    s_ = 'Everything the officer can see and correct at the ladder is examinable. The officer also arranges the pilot’s escort.'
    g += notebar(364, 'info', s_)
    return svg(W, 364 + nbh(s_) + 10, g, 'Pilot transfer')


@fig('6-2.26', 'S6-T28', 'At the ladder before the pilot boat comes alongside: lifebuoy with self-igniting light, heaving line, lighting, man-ropes if the pilot asks, and the ladder secured to the strong points. Not to scale.',
     'The pilot ladder from the deck, not to scale, with labels: lifebuoy with self-igniting light and a heaving line at hand; lighting overside and on deck; two man-ropes, 28 to 32 mm, rigged if the pilot requires them; safety line and harness for those rigging it; ladder secured to the strong fixing points, not to handrails; steps horizontal and flat against the ship’s side.')
def f28():
    g = head('Equipment at the ladder, and securing it', 'Check it before the pilot boat comes alongside (not to scale)')
    g += pilot_side(20, 340)
    g += c(60, 90, 12, 'none', '#e8590c', 5) + c(60, 75, 3, '#ffd84d', INK, 1) + t(78, 86, 'lifebuoy, light,', 11, WARN, 700) + t(78, 99, 'heaving line', 11, WARN, 700)
    g += c(180, 96, 5, '#ffd84d', INK, 1) + t(190, 100, 'lighting', 11, INK, 700)
    gg, _ = checklist(366, 92, [(True, 'Lifebuoy with self-igniting light'), (True, 'Heaving line at hand'), (True, 'Lighting overside and on deck'), (True, 'Man-ropes 28–32 mm, if the pilot requires'),
                                (True, 'Safety line and harness for the riggers'), (True, 'Strong points, not handrails'), (True, 'No shackles, knots or splices between rungs'), (True, 'Steps horizontal, flat on the hull')], 210, 26, 12)
    return svg(W, max(360, _) + 6, g + gg, 'Equipment at the ladder')


@fig('6-2.30', 'S6-T29', 'What is not asked, what to answer with today, and what changes on 1 January 2028.',
     'Three panels. Not asked: step spacing, step dimensions, side rope strength. In force today, Resolution A.1045(27): the lowest four steps may be rubber; answer with today’s figures. From 1 January 2028, amended SOLAS V/23: the lowest four steps shall be rubber, the spreader interval changes, side ropes 20 to 22 mm, the ladder not painted or varnished; existing arrangements by the first survey on or after 1 January 2029.')
def f29():
    g = head('What is not asked, and the 2028 changes')
    g += r(20, 60, 180, 230, NOBG, 'none', 0, 10) + t(36, 86, 'Not asked', 14.5, NO, 700)
    a, _ = checklist(36, 118, [(False, 'Step spacing'), (False, 'Step dimensions'), (False, 'Side rope strength')], 150, 30, 13)
    g += r(210, 60, 180, 230, OKBG, 'none', 0, 10) + t(226, 86, 'Answer with today’s', 14.5, OK, 700) + t(226, 104, 'A.1045(27)', 12.5, OK, 700)
    b, _ = checklist(226, 136, [(True, 'Lowest four steps MAY be rubber'), (True, 'The figures in this lesson')], 150, 30, 13)
    g += r(400, 60, 180, 230, ACCBG, 'none', 0, 10) + t(416, 86, 'From 01/01/2028', 14.5, WARN, 700)
    c3, _ = checklist(416, 118, [(None, 'Lowest four SHALL be rubber'), (None, 'Spreader interval changes'), (None, 'Side ropes 20–22 mm'), (None, 'Not painted or varnished')], 150, 30, 12.5)
    s_ = 'Existing arrangements comply by the first survey on or after 01/01/2029; inspection, stowage, maintenance and familiarisation apply to every ship from 01/01/2028'
    g += notebar(304, 'info', s_)
    return svg(W, 304 + nbh(s_) + 10, g + a + b + c3, '2028 changes')


# ------------------------------------------------------------------ 6-3
T('6-3.2', 'S6-T30', 'Why enclosed spaces kill: the atmosphere gives no warning, and rescuers who go in without breathing apparatus die after the first casualty.',
  'Six tiles of what an enclosed space can hold: oxygen displaced by inert gas; carbon dioxide from cargo or a fire system; hydrogen sulphide; carbon monoxide; flammable vapour. A sixth tile: two sources of figures, IMO MSC.581(110) internationally and COSWP Chapter 15 on UK ships, the same principles with slightly different numbers.',
  'Why enclosed spaces kill', 'Holds, tanks, voids, chain lockers, duct keels, pump rooms',
  [('Oxygen displaced', 'By inert gas'), ('Carbon dioxide', 'From cargo or a fire-extinguishing system'), ('Hydrogen sulphide', None),
   ('Carbon monoxide', None), ('Flammable vapour', None), ('Two sources', 'IMO MSC.581(110); COSWP Ch. 15 on UK ships')], cols=3,
  note=('no', 'Rescuers entering without breathing apparatus have died after the first casualty'))


@fig('6-3.3', 'S6-T31', 'Treat every enclosed space, and anything connected or next to it, as dangerous until testing proves otherwise. Entry only under a permit with a clear, limited validity, and never alone.',
     'An enclosed space and the space next to it, both marked hazardous until tested. Beside them, the permit: under the SMS procedure, with a risk assessment and a clear, limited validity, COSWP permit to work not more than 24 hours, ISGOTT tanker entry permit not more than 12 hours. A cross: single-person entry not permitted.')
def f31():
    g = head('Treat as dangerous; the permit')
    for k, s in enumerate(['Enclosed space', 'Connected or adjacent']):
        x = 20 + k * 140
        g += r(x, 64, 130, 120, '#f2d5d2', NO, 1.6, 6) + t(x + 65, 112, s.split(' ')[0], 13, NO, 700, 'middle') + t(x + 65, 130, ' '.join(s.split(' ')[1:]), 13, NO, 700, 'middle')
        g += t(x + 65, 166, 'hazardous until tested', 11, NO, 700, 'middle')
    g += r(300, 64, 280, 120, LIGHT, NAVY, 1.4, 8) + t(316, 88, 'ENTRY PERMIT', 14, NAVY, 700)
    g += tl(316, 110, ['SMS procedure + risk assessment', 'Clear, limited validity:', 'COSWP permit to work ≤ 24 h', 'ISGOTT, tankers ≤ 12 h'], 12.5, INK, 600, lh=17)
    g += notebar(198, 'no', 'Single-person entry is not permitted')
    return svg(W, 198 + nbh('x') + 10, g, 'Permit')


@fig('6-3.5', 'S6-T32', 'The four atmosphere checks, each with its source. Entry only when all four are met; otherwise ventilate further and re-test.',
     'A four-row panel, oxygen, carbon dioxide, flammable gas and toxic gases, with a column for IMO MSC.581(110) and one for COSWP Table 15.1, as on the screen: oxygen at least 20.9% (IMO) and a steady reading of at least 20% (COSWP); carbon dioxide less than 0.5% (IMO), under the toxic gases in COSWP; flammable less than 1% LFL (IMO), nil or up to 1% if steady (COSWP); toxic less than 50% of the exposure limit, with COSWP CO and H2S limits. Below: all four, or ventilate and re-test.')
def f32():
    g = head('The limits by source', 'All four met, or no entry')
    rows = [('Oxygen', '≥ 20.9%', 'steady ≥ 20%'), ('Carbon dioxide', '< 0.5%', 'under toxic gases'), ('Flammable', '< 1% LFL', 'nil (≤ 1% LFL if steady)'), ('Toxic', '< 50% of OEL', 'CO < 20, H₂S < 5 ppm (8 h)')]
    g += r(20, 60, 560, 34, NAVY, 'none', 0, 8) + t(36, 82, 'Gas', 13, '#fff', 700) + t(200, 82, 'IMO MSC.581(110)', 13, '#fff', 700) + t(380, 82, 'UK: COSWP Table 15.1', 13, '#fff', 700)
    for k, (a, b, c2) in enumerate(rows):
        y = 98 + k * 40
        g += r(20, y, 560, 36, LIGHT if k % 2 == 0 else '#fff', 'none', 0, 4) + t(36, y + 23, a, 13.5, NAVY, 700) + t(200, y + 23, b, 14, INK, 700) + t(380, y + 23, c2, 13, INK, 700)
    s_ = 'Not all four? Ventilate further and re-test. Answer with the source the question names.'
    g += notebar(266, 'warn', s_)
    return svg(W, 266 + nbh(s_) + 10, g, 'Limits by source')


T('6-3.8', 'S6-T33', 'Detectors, the person outside, and the instruments the ship must carry. Rescue equipment is at the entrance before anyone goes in.',
  'Three tiles: personal monitors worn by each person entering, oxygen deficiency, CO, toxic gases and explosive atmospheres, no substitute for pre-entry testing; a competent person outside in continuous communication, rescue and resuscitation equipment at the entrance; SOLAS XI-1/7 portable instruments for oxygen, flammable gases or vapours, H2S and CO, MSC.581(110) recommends at least two sets and adds CO2.',
  'Detectors, communication, equipment carried', None,
  [('Personal monitor', 'Each person entering: O₂, CO, toxic gases, explosive atmospheres. No substitute for pre-entry testing'), ('The person outside', 'Continuous communication; rescue equipment at the entrance'),
   ('Instruments carried', 'SOLAS XI-1/7: O₂, flammable, H₂S, CO. MSC.581(110): two sets, plus CO₂')], cols=3)

C('6-3.9', 'S6-T34', 'Drills every two months, a register of every enclosed space, and an EEBD that is for escape only, never for entry or rescue.',
  'Two columns. Required: entry and rescue drills at least every two months under SOLAS Chapter III; every enclosed space listed in the register and its access marked; entry and rescue made with breathing apparatus by the trained team. Never: an emergency escape breathing device used for entry or rescue.',
  'Drills, the register and escape sets', None,
  'Required', ['Entry and rescue drills at least every 2 months (SOLAS III)', 'Every enclosed space in the register; access marked', 'Rescue with breathing apparatus, by the team'],
  'Never', ['An EEBD for entry', 'An EEBD for rescue'],
  note=('info', 'An EEBD gives one person a short supply of air to get out. That is all it is for.'), split=330)


@fig('6-3.11', 'S6-T35', 'As oxygen falls, judgement goes first and collapse comes without warning. The standby at the hatch raises the alarm and does not go in.',
     'Left: a falling oxygen scale from normal air, where breathing quickens and judgement and co-ordination are impaired, down to collapse without warning; COSWP warns a single breath at 5% may cause instant loss of consciousness and death. Right: the standby at the hatch sees the man inside fall: raise the alarm, call the rescue team, keep communication; a cross on going in.')
def f35():
    g = head('Oxygen and the body', '“20.9 IN, 0.5 OUT” (UK COSWP: steady ≥ 20% oxygen)')
    g += r(40, 84, 30, 220, 'none', NAVY, 1.6, 4)
    g += f'<defs><linearGradient id="og" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fd3a8"/><stop offset="0.55" stop-color="#ffd59a"/><stop offset="1" stop-color="#e57373"/></linearGradient></defs>'
    g += r(41, 85, 28, 218, 'url(#og)', 'none', 0, 3)
    for y, s in ((94, 'normal air'), (170, 'breathing quickens; judgement and'), (188, 'co-ordination impaired'), (258, 'collapse without warning'), (296, '5%: one breath can kill (COSWP)')):
        g += t(80, y, s, 12.5, INK, 700)
    g += arrow(30, 96, 30, 296, MUTED, 2) + t(26, 92, 'O₂', 12, MUTED, 700, 'end')
    g += r(330, 84, 250, 220, LIGHT, 'none', 0, 10) + t(346, 108, 'The standby at the hatch', 14, NAVY, 700)
    ck, _ = checklist(346, 138, [(True, 'Raise the alarm'), (True, 'Call the rescue team'), (True, 'Keep communication'), (False, 'Go in after him')], 220, 30, 13.5)
    g += tl(346, 274, ['Otherwise: two casualties', 'and nobody at the hatch'], 12, NO, 700, lh=15)
    return svg(W, 318, g + ck, 'Oxygen and the body')


# ------------------------------------------------------------------ 6-4
@fig('6-4.3', 'S6-T36', 'Three levels of strictness for oil: outside special areas, inside an Annex I special area, and the Antarctic area and Arctic waters, where nothing oily goes over the side.',
     'Three columns. Outside special areas: both sets of criteria can be met. Inside an Annex I special area: no cargo-area discharge from tankers; machinery-space bilge water from ships of 400 GT and above only en route, through filtering equipment with a 15 ppm alarm and automatic stopping, not over 15 ppm. Antarctic area, and Arctic waters under the Polar Code: no oil or oily mixture at all.')
def f36():
    g = head('Annex I: three levels of strictness')
    cols = [('Outside special areas', OKBG, OK, [(True, 'Machinery space criteria'), (True, 'Tanker cargo-area criteria')]),
            ('Annex I special area', ACCBG, WARN, [(False, 'Tanker cargo area: prohibited'), (True, 'Machinery bilge, 400 GT+: en route, 15 ppm, alarm and auto stop')]),
            ('Antarctic; Arctic (Polar Code)', NOBG, NO, [(False, 'No oil or oily mixture at all')])]
    for k, (a, fill, col, items) in enumerate(cols):
        x = 20 + k * 190
        g += r(x, 60, 180, 230, fill, 'none', 0, 10) + tl(x + 14, 86, wrapw(a, 20), 14, col, 700, lh=18)
        ck, _ = checklist(x + 14, 136, items, 160, 30, 12.5)
        g += ck
    s_ = 'Arctic waters are not an Annex I special area: the Polar Code prohibits the discharge'
    g += notebar(304, 'info', s_)
    return svg(W, 304 + nbh(s_) + 10, g, 'Strictness')


T('6-4.5', 'S6-T37', 'The tanker cargo-area criteria outside special areas: all six at once. Both sets of criteria need the ship proceeding en route.',
  'Six tiles, all required: not within a special area; more than 50 nautical miles from the nearest land; proceeding en route; instantaneous rate not more than 30 litres per nautical mile; total not more than 1/30 000 of the cargo of which the residue formed part, 1/15 000 for tankers delivered on or before 31 December 1979; oil discharge monitoring and control system and slop tank arrangement in operation.',
  'Oil tankers: the cargo area (regulation 34)', '“FIFTEEN ppm from the ENGINE ROOM. FIFTY miles and THIRTY litres from the CARGO TANKS.”',
  [('Not in a special area', None), ('More than 50 nm from land', None), ('Proceeding en route', 'A stopped ship may not discharge'),
   ('≤ 30 litres per nautical mile', 'Instantaneous rate'), ('≤ 1/30 000 of the cargo', '1/15 000 if delivered on or before 31/12/1979'), ('ODMCS and slop tanks', 'In operation')],
  note=('warn', 'ALL of them at once'))

C('6-4.8', 'S6-T38', 'Part I is the engine room, kept by all ships of 400 GT and above and tankers of 150 GT and above; Part II is the cargo and ballast of oil tankers of 150 GT and above.',
  'Two columns. Part I, machinery space operations: fuel tank ballasting and cleaning; sludge; bilge water discharge, automatic and non-automatic; oil filtering equipment; bunkering. Part II, oil tankers’ cargo and ballast: loading, internal transfer and unloading of cargo; crude oil washing; ballasting and cleaning of cargo tanks; slop tank discharge; ODMCS condition.',
  'The Oil Record Book: Part I and Part II', '“PART ONE is the ENGINE ROOM. PART TWO is the CARGO.”',
  'Part I: machinery space', ['Fuel tank ballasting, cleaning', 'Sludge collection and disposal', 'Bilge water discharge or transfer', 'Oil filtering equipment', 'Bunkering: fuel, not cargo'],
  'Part II: oil tankers’ cargo', ['Loading, transfer, unloading', 'Crude oil washing', 'Cargo tank ballast and cleaning', 'Slop tank discharge', 'ODMCS condition'],
  lgood=None, rgood=None)


@fig('6-4.9', 'S6-T39', 'Who signs, how long it is kept, and what is recorded: every relevant operation, whether or not anything went overboard.',
     'A record book page: each completed operation signed by the officer in charge; each completed page signed by the master. Tiles: kept three years after the last entry; entries at least in English, French or Spanish; an entry for every relevant operation, even if nothing left the ship; an approved electronic record book may be used.')
def f39():
    g = head('Signing, keeping, and the language')
    g += r(20, 60, 230, 240, '#fff', NAVY, 1.6, 6) + t(36, 84, 'OIL RECORD BOOK', 12.5, NAVY, 700)
    for k in range(3):
        y = 104 + k * 50
        g += r(36, y, 198, 40, LIGHT, 'none', 0, 4) + t(44, y + 17, f'Operation {k + 1}', 11.5, INK, 600) + t(226, y + 33, 'officer in charge', 10.5, OK, 700, 'end')
    g += ln(36, 276, 234, 276, NAVY, 1.4) + t(234, 292, 'page: the MASTER', 11.5, WARN, 700, 'end')
    gg, yb = tilecol(270, 60, 310, [('3 years', 'Kept after the last entry, available for inspection'), ('Language', 'At least English, French or Spanish'),
                                   ('Every operation', 'Even if nothing went overboard'), ('Electronic', 'An approved electronic record book may be used')])
    g += gg
    return svg(W, max(314, yb + 6), g, 'Signing and keeping')


@fig('6-4.12', 'S6-T40', 'Annex II categories, from most to least harmful: X, Y, Z and Other substances. The category decides whether any residue may go into the sea.',
     'A descending scale of four steps: X, a major hazard, discharge into the sea prohibited, the tank prewashed and the residues sent to a reception facility until the effluent is 0.1% by weight or less; Y, a hazard, limits on quality and quantity; Z, a minor hazard, less stringent restrictions; OS, not harmful, outside Annex II.')
def f40():
    g = head('Annex II: the categories', 'Noxious liquid substances in bulk: the category decides')
    cats = [('X', 'Discharge PROHIBITED. Prewash; residues to a reception facility until ≤ 0.1% by weight', NO), ('Y', 'Hazard: limits on quality and quantity', WARN),
            ('Z', 'Minor hazard: less stringent restrictions', BLUE), ('OS', 'Not harmful: outside Annex II', OK)]
    for k, (a, b, col) in enumerate(cats):
        y = 82 + k * 62; x = 20 + k * 30
        g += r(x, y, 560 - k * 30, 52, LIGHT, 'none', 0, 9) + r(x, y, 56, 52, col, 'none', 0, 9) + t(x + 28, y + 33, a, 18, '#fff', 700, 'middle')
        g += tl(x + 70, y + 31 - (len(wrapw(b, 56)) - 1) * 8, wrapw(b, 56), 13, INK, 700, lh=16)
    g += t(20, 344, 'most harmful at the top; the discharge conditions for Y and Z are on the next screen', 12, MUTED, 600)
    return svg(W, 356, g, 'Annex II categories')


T('6-4.16', 'S6-T41', 'Annex III makes the IMDG Code’s packing, marking, documents and stowage mandatory for marine pollutants. Jettisoning only to save the ship or life.',
  'Six tiles: packing adequate for the contents; marking with the correct technical name and the marine pollutant mark, identifiable after three months in the sea; documents naming MARINE POLLUTANT and a stowage list; stowage secured; jettisoning prohibited except for the safety of the ship or to save life; any loss reported without delay to the nearest coastal State.',
  'Annex III: harmful substances in packaged form', '“The IMDG Code says HOW; Annex III says you MUST.”',
  [('Packing', 'Adequate for the contents'), ('Marking', 'Technical name; marine pollutant mark; lasts 3 months in the sea'),
   ('Documents', 'MARINE POLLUTANT; list, manifest or stowage plan'), ('Stowage', 'Secured, without impairing the ship’s safety'),
   ('Jettisoning', 'Prohibited, except to save the ship or life'), ('Reporting', 'Any loss overboard, without delay, to the nearest coastal State')])

C('6-4.23', 'S6-T42', 'The Annex V special areas are not the Annex I list. Exam options borrow from one list to test the other.',
  'Two columns. Annex V special areas: Mediterranean, Baltic, Black Sea (designated, not yet in effect), Red Sea, Gulfs area, North Sea, Antarctic south of 60°S, Wider Caribbean region. Annex I only, not Annex V: Gulf of Aden, North West European waters, Oman area of the Arabian Sea, Southern South African waters.',
  'Annex V special areas', 'On both lists: Mediterranean, Baltic, Black Sea, Red Sea, Gulfs, Antarctic',
  'Annex V special areas', ['Mediterranean, Baltic, Red Sea, Gulfs area', 'Black Sea (not yet in effect)', 'NORTH SEA', 'Antarctic (south of 60°S)', 'WIDER CARIBBEAN'],
  'Annex I only, not Annex V', ['Gulf of Aden', 'North West European waters', 'Oman area', 'Southern South African waters'],
  lgood=None, rgood=False, split=310)


@fig('6-4.26', 'S6-T43', 'Garbage categories A to K, and which ship carries which document: placards from 12 m, the plan and the record book from 100 GT or 15 persons. The record book is kept two years.',
     'Left, the categories: Part I, A plastics, B food wastes, C domestic, D cooking oil, E incinerator ashes, F operational, G animal carcasses, H fishing gear, I e-waste; Part II, J cargo residues non-HME and K HME. Right, three documents: placards, every ship 12 m or more; Garbage Management Plan, 100 GT or more, 15 persons or more, platforms; Garbage Record Book, 100 GT or more, 15 persons on international voyages, platforms, retained two years.')
def f43():
    g = head('Garbage categories and records')
    cats = [('A', 'Plastics'), ('B', 'Food wastes'), ('C', 'Domestic'), ('D', 'Cooking oil'), ('E', 'Incinerator ashes'), ('F', 'Operational'), ('G', 'Animal carcasses'), ('H', 'Fishing gear'), ('I', 'E-waste'), ('J', 'Cargo residues (non-HME)'), ('K', 'Cargo residues (HME)')]
    g += t(20, 70, 'Record Book Part I', 12.5, NAVY, 700) + t(20, 78 + 9 * 24 + 16, 'Part II', 12.5, NAVY, 700)
    for k, (a, b) in enumerate(cats):
        y = 78 + k * 24 + (24 if k >= 9 else 0)
        g += r(20, y, 26, 20, NAVY if k < 9 else ACC, 'none', 0, 4) + t(33, y + 15, a, 12, '#fff', 700, 'middle') + t(54, y + 15, b, 12.5, INK, 600)
    docs = [('Placards', 'Every ship of 12 m or more'), ('Garbage Management Plan', '100 GT or more; 15 persons or more; platforms'),
            ('Garbage Record Book', '100 GT or more; 15 persons, international; platforms. Kept 2 years')]
    for k, (a, b) in enumerate(docs):
        y = 62 + k * 92
        g += r(240, y, 340, 82, LIGHT, 'none', 0, 9) + t(256, y + 26, a, 14, NAVY, 700) + tl(256, y + 48, wrapw(b, 42), 12.5, INK, 600, lh=16)
    return svg(W, 382, g, 'Garbage records')


C('6-4.29', 'S6-T44', 'Sulphur: half a per cent outside an ECA, a tenth inside, and the changeover finished before the line.',
  'Two columns. Outside an ECA: not more than 0.50% m/m; a ship without an approved exhaust gas cleaning system may not carry fuel above 0.50% for use on board. Inside an ECA: not more than 0.10% m/m; in effect in the Baltic, North Sea, North American area, United States Caribbean Sea area and the Mediterranean since 1 May 2025.',
  'Annex VI: sulphur limits', '“HALF a per cent outside, a TENTH inside”',
  'Outside an ECA: 0.50%', ['Not more than 0.50% m/m', 'No fuel above 0.50% carried for use without an approved scrubber'],
  'Inside an ECA: 0.10%', ['Baltic Sea, North Sea', 'North American area', 'US Caribbean Sea area', 'Mediterranean (since 01/05/2025)'],
  lgood=None, rgood=None, note=('warn', 'Change over BEFORE the boundary'))


@fig('6-4.31', 'S6-T45', 'Three retention periods that distractors swap: three years for the Oil Record Book and the bunker delivery note, two years for the Garbage Record Book, and the fuel sample until the fuel is substantially consumed and at least 12 months.',
     'Three bars of time: Oil Record Book and bunker delivery note, three years; Garbage Record Book, two years; MARPOL fuel sample, until substantially consumed and at least 12 months. Below: deliberate ODS emissions prohibited; incineration only in an approved incinerator; NOx Tier by build date, Tier III in a NOx ECA.')
def f45():
    g = head('Three retention periods', 'Distractors swap them')
    sc = 140
    g = g  # rows start lower

    rows = [('Oil Record Book; bunker delivery note', 3, NAVY, '3 years'), ('Garbage Record Book', 2, BLUE, '2 years'), ('MARPOL fuel sample', 1, ACC, '≥ 12 months, and until the fuel is substantially consumed')]
    for k, (a, yrs, col, s) in enumerate(rows):
        y = 84 + k * 54
        g += t(20, y + 4, a, 13, NAVY, 700) + r(20, y + 12, yrs * sc, 24, col, 'none', 0, 4) + t(28 + yrs * sc, y + 29, s, 12.5, INK, 700)
    s_ = 'Also: no deliberate ODS emissions (ODS Record Book); incinerate only in an approved incinerator; NOx Tier by build date, Tier III inside a NOx ECA'
    g += notebar(244, 'info', s_)
    return svg(W, 244 + nbh(s_) + 10, g, 'Retention periods')


# ------------------------------------------------------------------ 6-5
T('6-5.2', 'S6-T46', 'The IMDG Code, mandatory under SOLAS VII (Amendment 42-24 from 1 January 2026), answers three questions for the OOW, each with its own tool.',
  'Three tiles: what is it, the UN number and proper shipping name on the documents; how dangerous, the class on the label or placard; what to do, the Emergency Schedules named in the Dangerous Goods List.',
  'The IMDG Code: three questions, three tools', 'Mandatory under SOLAS VII; Amendment 42-24 in force from 01/01/2026',
  [('What is it?', 'UN number and proper shipping name, on the documents'), ('How dangerous?', 'The class: label or placard'), ('What to do?', 'Emergency Schedules named in the Dangerous Goods List')], cols=3)


@fig('6-5.6', 'S6-T47', 'Label and placard sizes, where they go, and what the bottom corner shows. A second diamond on one substance is its subsidiary hazard. Generic diamond, not a real class label.',
     'A generic diamond, not a real class label, with the bottom corner marked class number. Labels on packages at least 100 by 100 mm, the package also marked with the proper shipping name and UN number; placards on cargo transport units at least 250 by 250 mm on each side and each end, with the UN number where required. Notes: classes 2, 4 and 6 show only the class figure, the division read from colour and symbol; 5.1 and 5.2 show the division; a subsidiary hazard label sits next to the primary.')
def f47():
    g = head('Labels, placards and marks', 'Generic diamond: not a real class label')
    cx, cy, s = 120, 170, 84
    g += p(f'M {cx} {cy - s} L {cx + s} {cy} L {cx} {cy + s} L {cx - s} {cy} Z', '#fff', INK, 2.4)
    g += p(f'M {cx} {cy - s + 10} L {cx + s - 10} {cy} L {cx} {cy + s - 10} L {cx - s + 10} {cy} Z', 'none', INK, 1)
    g += c(cx, cy - 26, 22, LIGHT, MUTED, 1.4) + t(cx, cy - 22, 'symbol', 10, MUTED, 700, 'middle') + t(cx, cy + 58, 'N', 22, INK, 700, 'middle')
    g += t(cx, cy + s + 22, 'bottom corner: the class number', 12, WARN, 700, 'middle')
    gg, yb = tilecol(250, 60, 330, [('Label, package', 'At least 100 × 100 mm; package also marked with the PSN and UN number'), ('Placard, CTU', 'At least 250 × 250 mm, each side and each end'),
                                   ('Bottom corner', 'Classes 2, 4, 6: class figure only. 5.1, 5.2: the division'), ('Second diamond', 'Subsidiary hazard, next to the primary')])
    g += gg
    return svg(W, max(cy + s + 36, yb + 6), g, 'Labels and placards')


@fig('6-5.13', 'S6-T48', 'Three documents come with dangerous goods. If one is missing, or the papers and the placard disagree, the unit is stopped and the master and terminal are told.',
     'Three document icons: the shipper’s dangerous goods declaration; the container or vehicle packing certificate; the dangerous goods manifest, special list or detailed stowage plan on board. Below: a missing document, or a UN number on the manifest that does not match the placard, means the unit is stopped and not accepted until they agree.')
def f48():
    g = head('The documents that come with dangerous goods')
    docs = [('DG declaration', 'From the shipper: classified, packaged, marked, labelled'), ('Packing certificate', 'Container or vehicle correctly packed and secured'), ('Manifest on board', 'Or special list, or detailed stowage plan')]
    for k, (a, b) in enumerate(docs):
        x = 20 + k * 190
        g += r(x, 60, 180, 160, LIGHT, 'none', 0, 10) + place(x + 90, 104, i_paper(), 1.1) + t(x + 90, 160, a, 14, NAVY, 700, 'middle') + tl(x + 90, 180, wrapw(b, 24), 12, INK, 600, 'middle', 15)
    s_ = 'Missing paper, or manifest UN number ≠ placard: stop the unit, tell the master and the terminal, accept only when they agree'
    g += notebar(234, 'no', s_)
    return svg(W, 234 + nbh(s_) + 10, g, 'DG documents')


@fig('6-5.16', 'S6-T49', 'Two oxygen figures: the system delivers not more than 5%, the tank holds not more than 8%, always at positive pressure.',
     'A schematic: the inert gas plant feeding the deck main with gas of not more than 5% oxygen, into a cargo tank whose atmosphere is kept at not more than 8% oxygen and at positive pressure. Below: anything that lowers the tank pressure, discharging cargo or ballast, or washing, needs inert gas to fill the space or air is drawn in. Required on new tankers of 8 000 tonnes deadweight and above from 1 January 2016; 20 000 tonnes deadweight for older oil tankers.')
def f49():
    g = head('The inert gas system', 'SOLAS II-2 and the FSS Code, chapter 15')
    g += r(20, 90, 130, 80, NAVY, 'none', 0, 8) + tl(85, 124, ['IG plant'], 14, '#fff', 700, 'middle')
    g += arrow(152, 130, 250, 130, ACC, 3) + r(160, 98, 84, 24, ACCBG, 'none', 0, 4) + t(202, 115, '≤ 5% O₂', 13, WARN, 700, 'middle') + t(200, 150, 'deck main', 11.5, MUTED, 700, 'middle')
    g += r(252, 80, 328, 120, SEA2, NAVY, 1.6, 6) + t(416, 126, 'Cargo tank atmosphere', 14, NAVY, 700, 'middle') + t(416, 152, '≤ 8% O₂, positive pressure', 15, NAVY, 700, 'middle')
    g += t(416, 178, 'at all times, except when gas-freeing', 11.5, MUTED, 700, 'middle')
    g += notebar(214, 'warn', 'Discharging, deballasting or washing lowers the pressure: inert gas must fill the space, or air is drawn in')
    g += t(20, 298, 'Fixed IG: tankers ≥ 8 000 dwt built from 01/01/2016 (crude, products, chemicals ≤ 60 °C flashpoint); older oil tankers ≥ 20 000 dwt', 11.5, INK, 600)
    return svg(W, 312, g, 'Inert gas')


@fig('6-5.17', 'S6-T50', 'If the inert gas system fails: stop the operations that need it, isolate the system, keep the tanks closed, monitor, then report and restore. Two valves move in opposite directions.',
     'Five steps: stop cargo discharge, deballasting of cargo tanks and tank cleaning; isolate, deck isolating valve closed and the vent valve between it and the gas pressure regulating valve opened; keep the ullage openings closed; monitor pressure and oxygen, avoid a vacuum; inform the master and terminal and restore before resuming. A valve strip shows CLOSED for the deck isolating valve and the ullage openings, OPEN for the vent valve.')
def f50():
    g, yb = flows('If the inert gas system fails', 'In this order', [('Stop', 'Cargo discharge, deballasting of cargo tanks, tank cleaning'), ('Isolate', 'Deck isolating valve and the vent valve: see the strip below'),
                                                                     ('Keep the tanks closed', 'Ullage openings closed; deck seal and non-return in service'), ('Monitor', 'Tank pressure and oxygen; avoid a vacuum'),
                                                                     ('Report and restore', 'Master and terminal; repair or another IG source before resuming')])
    vs = [('Deck isolating valve', 'CLOSED', NO), ('Vent valve', 'OPENED', OK), ('Ullage openings', 'CLOSED', NO)]
    for k, (a, b, col) in enumerate(vs):
        x = 20 + k * 190
        g += r(x, yb, 180, 56, LIGHT, col, 2, 8) + t(x + 90, yb + 22, a, 12.5, NAVY, 700, 'middle') + t(x + 90, yb + 44, b, 15, col, 700, 'middle')
    return svg(W, yb + 70, g, 'IG failure')


@fig('6-5.21', 'S6-T51', 'Before loading a cargo that may liquefy: the certificates and their time limits, and the master’s rule. Example figures: a flow moisture point of 10.0% gives a TML of 9.0%.',
     'A timeline back from the day of loading: the TML test within six months; the moisture content within seven days, and again after significant rain or snow. A rule: TML = 90% of the flow moisture point, so with an example FMP of 10.0% the TML is 9.0%, and the moisture content must not exceed it. Below, if liquefaction is suspected at sea: reduce speed, alter course to ease the motion, monitor list and free surface, consider a port of refuge.')
def f51():
    g = head('Certificates, acceptance, liquefaction at sea', 'IMSBC Code: the moisture content must not exceed the TML')
    x0, x1 = 40, 540
    g += ln(x0, 110, x1, 110, INK, 2) + c(x1, 110, 6, NAVY, NAVY, 0) + t(x1, 96, 'loading', 12.5, NAVY, 700, 'end')
    g += r(x0, 120, x1 - x0, 22, '#dbe7f5', 'none', 0, 4) + t(x0 + 8, 136, 'TML test: within SIX MONTHS', 12.5, NAVY, 700)
    g += r(x1 - 20, 148, 20, 22, ACC, 'none', 0, 4) + t(x1 - 26, 164, 'moisture content: within SEVEN DAYS (re-test after significant rain or snow)', 12, WARN, 700, 'end') + t(x0, 96, 'not to scale', 11, MUTED, 600)
    g += r(20, 186, 560, 60, LIGHT, 'none', 0, 9) + t(36, 210, 'TML = 90% of the flow moisture point', 14, NAVY, 700) + t(36, 232, 'Example: FMP 10.0% → TML 9.0%. Moisture content above 9.0%: not accepted', 12.5, INK, 700)
    g += notebar(258, 'warn', 'Liquefaction suspected at sea: reduce speed, alter course to ease the motion, watch list and free surface, consider a port of refuge')
    return svg(W, 330, g, 'IMSBC acceptance')


C('6-5.24', 'S6-T52', 'A loading instrument is an approved aid for stability and strength. It is checked against the test conditions and never replaces the stability booklet and loading manual.',
  'Two columns. The loading instrument: an approved aid that calculates stability and longitudinal strength quickly and repeatably, checked against the approved test conditions. Never replaced: the approved stability booklet and the loading manual, which remain the documents the ship is loaded to.',
  'Loading instruments', 'Little on the loadicator can be examined',
  'The loadicator: an aid', ['Calculates stability and longitudinal strength', 'Checked against the approved test conditions'],
  'The authority', ['Approved stability booklet', 'Loading manual'],
  lgood=None, rgood=True)


# ------------------------------------------------------------------ review
@fig('6-review.2', 'S6-T53', 'The Section 6 memory card as a picture.',
     'Six tiles: exam test, if the OOW controls it, it can be asked; master, can’t see, can’t steer, can’t cope, and anything you didn’t expect; pilot ladder, four rubber, fifth spreader, line forward; enclosed space, 20.9 in, 0.5 out; Annex I, fifteen ppm from the engine room, fifty miles and thirty litres from the cargo tanks; Annexes II to VI, three for ground, twelve for whole.')
def f53():
    g = head('Section 6 memory card')
    cards = [('Exam test', 'If the OOW CONTROLS it,|it can be asked.'), ('Master', 'CAN’T SEE, CAN’T STEER,|CAN’T COPE,|DIDN’T EXPECT.'),
             ('Pilot ladder', 'FOUR rubber, FIFTH spreader,|line FORWARD.'), ('Enclosed', '20.9 IN, 0.5 OUT.|UK COSWP: steady ≥ 20%.'),
             ('Annex I', '15 ppm: ENGINE ROOM.|50 nm, 30 l/nm: CARGO.'), ('Annexes II–VI', 'THREE for GROUND,|TWELVE for WHOLE.')]
    gg, yb = memcard(cards)
    return svg(W, yb + 4, g + gg, 'Section 6 memory card')


@fig('6-review.3', 'S6-T54', 'The self-test: 17 questions in one 45-minute sitting, without the lessons open.',
     'A timeline from 0 to 45 minutes divided into 17 equal blocks, followed by three steps: one sitting without the lessons, mark against the answers, and every wrong answer in the error log.')
def f54():
    return selftest(17, 45, '17 questions in 45 minutes; one sitting, lessons closed')


@fig('6-review.5', 'S6-T55', 'Test yourself: answer aloud before you turn the card.',
     'Two flip cards: "The master has been called. Who has the watch?" with the back "The OOW, acting for safety until the master takes over"; "Inert gas in the tanks?" with the back "Not more than 8% oxygen, at positive pressure".')
def f55():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    gg, yb = flipcards([('The master has been called. Who has the watch?', 'The OOW, acting for safety until the master takes over.'), ('Inert gas in the tanks?', 'Not more than 8% oxygen, at positive pressure.')])
    return svg(W, yb + 10, g + gg, 'Flip card self-test')


if __name__ == '__main__':
    check()
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures; values checked')
