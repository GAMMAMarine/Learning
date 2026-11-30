"""Section 4 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s4_figures.py <out dir>
Every time in a figure is recomputed in check() below (UTC = ZT + ZD, ZT = UTC - ZD)."""
import os, sys
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *

FIGS = {}


def fig(screen, fid, caption, alt):
    def deco(fn):
        FIGS[screen] = (fid, fn, caption, alt); return fn
    return deco


def utc(zt, zd): return zt + timedelta(hours=zd)
def zt(u, zd): return u - timedelta(hours=zd)


def check():
    D = lambda d, hm: datetime(2026, *d, int(hm[:2]), int(hm[2:]))
    assert utc(D((3, 14), '1910'), 4) == D((3, 14), '2310')                       # 4a.2
    assert utc(D((5, 4), '1830'), 6) == D((5, 5), '0030')                         # 4a.15
    assert D((5, 4), '1830') - timedelta(hours=6) == D((5, 4), '1230')            # distractor
    assert zt(D((9, 8), '2140'), 9) == D((9, 8), '1240')
    assert utc(D((10, 1), '0140'), -10) == D((9, 30), '1540')                     # 4a.16
    assert utc(D((8, 3), '2200'), 3) == D((8, 4), '0100') and zt(D((8, 4), '0100'), 3) == D((8, 3), '2200')
    assert utc(D((3, 1), '0300'), -5) == D((2, 28), '2200')
    assert zt(D((3, 2), '1415'), -5.5) == D((3, 2), '1945')
    assert zt(D((6, 13), '0240'), -4) == D((6, 13), '0640') and zt(D((6, 13), '0240'), -5.5) == D((6, 13), '0810')  # 4a.38
    assert (-4) - (-5.5) == 1.5                                                    # 4a.32
    assert zt(D((6, 30), '0237'), -8) == D((6, 30), '1037')                       # 4a.47
    assert round(0.667 * 60) == 40


@fig('4-intro.2', 'S4-T01', 'One arrival, three clocks: the agent works in local time, the company in UTC, the master reads the ship’s clock.',
     'Three readers of the same ETA: the agent ashore in the port’s local time, the company in UTC, and the master by the ship’s clock. Below: distance and speed give the steaming time; time zones, clock changes and the date line decide how it is written.')
def f01():
    g = head('Every passage ends with a time', 'One instant, written correctly for three readers')
    readers = [('Agent ashore', 'local time of the port', ACC), ('Company', 'UTC', BLUE), ('Master', 'the ship’s clock', NAVY)]
    for k, (a, b, col) in enumerate(readers):
        x = 20 + k * 190
        g += r(x, 78, 180, 150, LIGHT, 'none', 0, 10) + place(x + 90, 128, i_person(col, 1.0)) + t(x + 90, 186, a, 14.5, NAVY, 700, 'middle') + t(x + 90, 206, b, 12.5, INK, 600, 'middle')
    g += r(20, 242, 560, 52, '#dbe7f5', 'none', 0, 10) + t(300, 274, 'Distance ÷ speed = steaming time', 15, NAVY, 700, 'middle')
    g += arrow(300, 296, 300, 312, MUTED, 2)
    g += r(20, 314, 560, 52, ACCBG, 'none', 0, 10) + t(300, 346, 'Time zones, clock changes, the date line: which clock, which date', 14, WARN, 700, 'middle')
    return svg(W, 380, g, 'Three clocks')


@fig('4-intro.3', 'S4-T02', 'Outcome 4a is one skill in two parts: turn distance and speed into a steaming time, then put that time on the right clock with the right date.',
     'Two linked boxes: part 1, steaming time = distance ÷ the desired or expected speed; part 2, the right clock and date: the time kept at departure, at arrival and on board, any summer time in force, and any crossing of the date line. A note: the distance is given; no sailings working.')
def f02():
    g = head('4a: compute the ETA')
    g += box(20, 56, 270, 150, '1  Steaming time', 'TIME = DISTANCE ÷ SPEED, with the desired or expected speed given', LIGHT)
    g += arrow(292, 130, 308, 130, MUTED, 2)
    g += box(310, 56, 270, 150, '2  Right clock, right date', 'Time kept at departure, arrival and on board; summer time; the date line', ACCBG, WARN)
    g += r(20, 222, 560, 44, NOBG, 'none', 0, 9) + cross(40, 244, 0.55) + t(58, 249, 'The distance is given: no plane, parallel or mercator sailing working', 13, NO, 700)
    return svg(W, 280, g, '4a two parts')


@fig('4-intro.4', 'S4-T03', 'The two ETA questions the examiner described, and the slips the wrong options are built from.',
     'Two question cards: San Francisco to Tokyo, distance, speed and both port times given, crossing the International Date Line; Dubai to Mumbai, the ETA in local time or ship’s time. Below, four slips that make the distractors: the zone description with the wrong sign, the date wrong by a day at the date line, a layover left out, the answer in UTC or ship’s time when local was asked.')
def f03():
    g = head('How Section 4 is examined', 'Everything is stated: answerable in about 2 min 40 s')
    g += box(20, 76, 270, 112, 'San Francisco → Tokyo', 'Distance, speed and the time kept at both ports given; crosses the date line. ETA?', LIGHT)
    g += box(310, 76, 270, 112, 'Dubai → Mumbai', 'Distance, speed, time zones given. ETA in local time, or in ship’s time?', LIGHT)
    g += r(20, 202, 560, 150, NOBG, 'none', 0, 10) + t(36, 226, 'The wrong options come from these slips:', 14, NO, 700)
    ck, _ = checklist(36, 254, [(False, 'Zone description with the wrong sign'), (False, 'Date wrong by a day at the date line'), (False, 'A layover left out'), (False, 'UTC or ship’s time given when local time was asked')], 530, 24, 13.5)
    return svg(W, 366, g + ck, 'Section 4 exam formats')


@fig('4-intro.8', 'S4-T04', 'The route through lesson 4a and the review.',
     'Four steps: time zones and the zone description, standard, summer and legal time, converting zone time and UTC; speed, distance and time, clock changes, the International Date Line; computing the ETA: convert in, add up, convert out, for a short passage, the date line and a multi-leg passage, and presenting the answer; the review: memory card, 12-question self-test, error log. A note: write every line down.')
def f04():
    g = head('How to work through Section 4')
    steps = [('Time zones and the zone description', 'from a longitude; standard, summer and legal time; zone time ↔ UTC'), ('Speed, distance and time', 'clock changes on passage; the International Date Line'),
             ('Computing the ETA', 'convert in, add up, convert out; short, date line and multi-leg passages; presenting the answer'), ('Section 4 review', 'memory card, 12-question self-test, error log')]
    g += flow_v(20, 56, 560, steps, gap=12, h=62)
    y = 56 + 4 * 74 + 4
    g += r(20, y, 560, 44, ACCBG, 'none', 0, 9) + t(300, y + 28, 'Write each line down: ZD with its sign, UTC, steaming time, arrival UTC, answer', 13, WARN, 700, 'middle')
    return svg(W, y + 58, g, 'Section 4 route')


def clockface(x, y, hh, mm, rr=34, col=NAVY):
    g = c(x, y, rr, '#fff', col, 2.4)
    for k in range(12):
        a = math.radians(k * 30); g += ln(x + (rr - 6) * math.sin(a), y - (rr - 6) * math.cos(a), x + (rr - 2) * math.sin(a), y - (rr - 2) * math.cos(a), col, 1.4)
    ah = math.radians((hh % 12 + mm / 60) * 30); am = math.radians(mm * 6)
    g += ln(x, y, x + rr * 0.5 * math.sin(ah), y - rr * 0.5 * math.cos(ah), col, 3) + ln(x, y, x + rr * 0.8 * math.sin(am), y - rr * 0.8 * math.cos(am), col, 2)
    return g + c(x, y, 2.5, col, col, 0)


@fig('4a.2', 'S4-T05', 'UTC is the one reference. In 060°W (four zones west, ZD +4), 1910 zone time on 14 March is 2310 UTC, 14 March.',
     'A strip of longitudes with Greenwich at 0 and 060 degrees west four zones to the west. Two clocks of the same instant: ship’s zone time 1910, 14 March, and UTC 2310, 14 March. The working line: UTC = ZT + ZD = 1910 + 4 h = 2310.')
def f05():
    g = head('UTC: the one reference')
    g += r(20, 56, 560, 90, SEA, 'none', 0, 10)
    X = lambda lon: 520 + lon * 4.5   # lon west negative
    g += ln(X(-90), 110, X(10), 110, INK, 2)
    for lon in range(-90, 1, 15):
        g += ln(X(lon), 104, X(lon), 116, INK, 1.4) + t(X(lon), 132, (f'{abs(lon):03d}°W' if lon else '0°'), 11, MUTED, 600, 'middle')
    g += ship_icon(X(-60), 90, 270, 1) + t(X(-60), 76, '060°W: ZD +4', 12.5, NAVY, 700, 'middle') + t(X(0), 84, 'Greenwich', 12, INK, 700, 'middle')
    g += clockface(150, 210, 19, 10) + t(150, 266, 'Ship’s zone time', 13, NAVY, 700, 'middle') + t(150, 284, '1910, 14 March', 14, INK, 700, 'middle')
    g += arrow(200, 210, 400, 210, ACC, 2.4) + t(300, 200, '+ ZD (+4 h)', 13, WARN, 700, 'middle')
    g += clockface(450, 210, 23, 10, col=BLUE) + t(450, 266, 'UTC', 13, BLUE, 700, 'middle') + t(450, 284, '2310, 14 March', 14, INK, 700, 'middle')
    g += r(20, 302, 560, 44, LIGHT, 'none', 0, 9) + t(300, 330, 'UTC = ZT + ZD = 1910 + 4 h = 2310 UTC, 14 March', 14, NAVY, 700, 'middle')
    return svg(W, 360, g, 'UTC reference')


@fig('4a.5', 'S4-T06', 'A UTC offset and a zone description are the same number with opposite signs: UTC+8 means ZD −8.',
     'Four rows, each with the UTC offset, ahead or behind, and the zone description: Singapore UTC+8, 8 hours ahead, ZD −8; New York EST UTC−5, 5 hours behind, ZD +5; Mumbai UTC+5½, ahead, ZD −5½; Dubai UTC+4, ahead, ZD −4. Arrows show the sign flipping.')
def f06():
    g = head('UTC offset or zone description?', 'The sign flips')
    g += r(20, 74, 560, 32, NAVY, 'none', 0, 8) + t(130, 95, 'Stated as UTC offset', 13, '#fff', 700, 'middle') + t(300, 95, 'Local time is', 13, '#fff', 700, 'middle') + t(480, 95, 'Zone description', 13, '#fff', 700, 'middle')
    rows = [('Singapore', 'UTC+8', '8 h AHEAD', '−8'), ('New York (EST)', 'UTC−5', '5 h BEHIND', '+5'), ('Mumbai', 'UTC+5½', '5½ h AHEAD', '−5½'), ('Dubai', 'UTC+4', '4 h AHEAD', '−4')]
    for k, (pl, off, ab, zd) in enumerate(rows):
        y = 114 + k * 58
        g += r(20, y, 560, 50, LIGHT if k % 2 == 0 else '#fff', 'none', 0, 8)
        g += t(40, y + 22, pl, 12.5, MUTED, 600) + t(40, y + 41, off, 16, BLUE, 700) + t(300, y + 32, ab, 13.5, INK, 700, 'middle')
        g += arrow(370, y + 26, 440, y + 26, ACC, 2) + t(480, y + 33, zd, 20, NO if zd.startswith('−') else OK, 700, 'middle')
    g += r(20, 352, 560, 52, ACCBG, 'none', 0, 9) + tl(34, 374, ['Offset: add to UTC to get local time. ZD: add to local time to get UTC.', 'Using +8 as the ZD puts the answer out by twice the offset.'], 13, WARN, 700, lh=17)
    return svg(W, 418, g, 'UTC offset and ZD')


@fig('4a.11', 'S4-T07', 'The zone descriptions of the ports used in this course, as in force in 2026. In an exam question the time kept is always stated.',
     'Six port tiles: Southampton ZD 0, or −1 during British Summer Time, 29 March to 25 October 2026; San Francisco ZD +8, or +7 during Pacific Daylight Time; Tokyo −9; Dubai −4; Mumbai −5½; Singapore −8. A note: the legal time of every country is in the Admiralty List of Radio Signals Volume 2 (NP282).')
def f07():
    g = head('Ports in this course: zone descriptions, 2026')
    ports = [('Southampton', '0', '−1 in BST (29 March–25 October 2026)'), ('San Francisco', '+8', '+7 in PDT (summer)'), ('Tokyo', '−9', 'no summer time'),
             ('Dubai', '−4', 'no summer time'), ('Mumbai', '−5½', 'no summer time'), ('Singapore', '−8', 'no summer time')]
    for k, (pl, zd, note) in enumerate(ports):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 52 + row * 86
        g += r(x, y, 276, 76, LIGHT, 'none', 0, 9) + r(x, y, 76, 76, NAVY, 'none', 0, 9) + t(x + 38, y + 46, zd, 20, '#fff', 700, 'middle')
        g += t(x + 90, y + 32, pl, 15, NAVY, 700) + tl(x + 90, y + 54, wrapw(note, 26), 12, INK, lh=15)
    g += r(20, 318, 560, 44, ACCBG, 'none', 0, 9) + t(300, 345, 'Legal time of every country: Admiralty List of Radio Signals Vol 2 (NP282)', 13, WARN, 700, 'middle')
    return svg(W, 376, g, 'Port zone descriptions')


def timeline(y, a_txt, b_txt, op, note=None, good=True):
    g = r(20, y, 240, 56, LIGHT, 'none', 0, 9) + t(140, y + 34, a_txt, 15, NAVY, 700, 'middle')
    g += arrow(262, y + 28, 338, y + 28, ACC, 2.4) + t(300, y + 20, op, 12.5, WARN, 700, 'middle')
    g += r(340, y, 240, 56, OKBG if good else NOBG, 'none', 0, 9) + t(460, y + 34, b_txt, 15, OK if good else NO, 700, 'middle')
    if note: g += t(300, y + 74, note, 12, MUTED, 600, 'middle')
    return g


@fig('4a.15', 'S4-T08', 'The two rules, shown on a different example from the question on this screen: 2200 on 3 August in ZD +3 is 0100 UTC on 4 August; going back, 0100 UTC in ZD +3 is 2200 on 3 August. Past 2400 the date moves on.',
     'Two worked conversions with their own figures: 2200, 3 August, ZD +3, add 3 hours: 2500, which is 0100 UTC, 4 August, the date advancing; and back, 0100 UTC, 4 August, ZT = UTC − ZD, minus 3 hours: 2200, 3 August. Below, the two slips to avoid: using the ZD with the wrong sign, and not moving the date past 2400.')
def f08():
    g = head('Zone time ↔ UTC', 'UTC = ZT + ZD   ·   ZT = UTC − ZD   (example, not this screen\u2019s question)')
    g += timeline(80, '2200, 3 Aug (ZD +3)', '0100 UTC, 4 Aug', '+ 3 h', '2200 + 3 h = 2500, which is 0100 the next day')
    g += timeline(180, '0100 UTC, 4 Aug', '2200 ZT, 3 Aug', '− 3 h (ZD +3)', 'back across midnight: the date goes back')
    g += r(20, 278, 560, 96, NOBG, 'none', 0, 10) + t(36, 302, 'Two slips to avoid', 14, NO, 700)
    ck, _ = checklist(36, 330, [(False, 'The ZD used with the wrong sign'), (False, 'The date not moved past 2400 (or back past 0000)')], 530, 24, 13.5)
    return svg(W, 388, g + ck, 'Zone time to UTC')


@fig('4a.16', 'S4-T09', 'East of Greenwich the ZD is negative, so UTC can fall on the previous day. A different example from this screen\u2019s question: 0300 on 1 March in ZD −5 is 2200 UTC on 28 February. Half-hour zones work the same way: 1415 UTC on 2 March in ZD −5½ is 1945.',
     'First: 0300, 1 March, ZD −5, adding −5 hours takes the time back across midnight to 2200 UTC, 28 February. Second, the screen\u2019s half-hour example: 1415 UTC, 2 March, ZD −5½: ZT = UTC − ZD = 1415 + 5 h 30 min = 1945, 2 March, hours and minutes added separately.')
def f09():
    g = head('The date going back across midnight', 'Example, not this screen\u2019s question')
    g += timeline(80, '0300, 1 Mar (ZD −5)', '2200 UTC, 28 Feb', '+ (−5 h)', 'back across midnight: the date goes back one day')
    g += timeline(190, '1415 UTC, 2 Mar', '1945 ZT, 2 Mar', '− (−5½ h)', 'hours and minutes separately: 14 h 15 min + 5 h 30 min = 19 h 45 min')
    return svg(W, 290, g, 'Date going back')


@fig('4a.23', 'S4-T10', 'Clock changes on passage: steaming east the clocks are advanced (a 23-hour day); steaming west they are retarded (a 25-hour day). The steaming time does not change.',
     'Two panels. East: the ship’s clock jumps from 0200 to 0300; the day has 23 hours. West: the clock goes back from 0200 to 0100 and the hour repeats; the day has 25 hours. Below: retard is longer, advance is shorter; work the steaming time in UTC.')
def f10():
    g = head('Clock changes on passage', 'Retard is LONGER, advance is SHORTER')
    for k, (a, h1, h2, day, col, note) in enumerate([('Steaming EAST: advance', 2, 3, '23-hour day', ACC, 'the hour 0200–0300 never appears'), ('Steaming WEST: retard', 2, 1, '25-hour day', BLUE, 'the hour 0100–0200 is repeated')]):
        x = 20 + k * 290
        g += r(x, 66, 270, 226, LIGHT, 'none', 0, 10) + t(x + 135, 90, a, 15, NAVY, 700, 'middle')
        g += clockface(x + 70, 150, h1, 0, 36) + clockface(x + 200, 150, h2, 0, 36, col)
        g += arrow(x + 110, 150, x + 160, 150, col, 2.4)
        g += t(x + 70, 206, f'0{h1}00', 14, INK, 700, 'middle') + t(x + 200, 206, f'0{h2}00', 14, INK, 700, 'middle')
        g += r(x + 60, 222, 150, 30, col, 'none', 0, 15) + t(x + 135, 242, day, 13.5, '#fff' if col != ACC else INK, 700, 'middle') + t(x + 135, 276, note, 12, MUTED, 600, 'middle')
    g += r(20, 306, 560, 44, ACCBG, 'none', 0, 9) + t(300, 333, 'Work the steaming time in UTC; let the clock change look after itself', 13.5, WARN, 700, 'middle')
    return svg(W, 364, g, 'Clock changes')


@fig('4a.32', 'S4-T11', 'Work the whole ETA in UTC and the date line looks after itself. Then check: ZD(dep) − ZD(arr) gives how far the arrival clock is ahead. Dubai to Mumbai: (−4) − (−5½) = +1½.',
     'A three-step chain: departure converted to UTC, steaming time added in UTC, arrival converted to local time; the date-line change is already in the difference between the zone descriptions. Below, the check: (−4) − (−5½) = +1½, Mumbai 1½ hours ahead of Dubai: 0640 Dubai time is 0810 Mumbai time.')
def f11():
    g = head('Why working in UTC handles the date line')
    for k, (a, col) in enumerate([('Departure → UTC', LIGHT), ('+ steaming time (UTC)', '#dbe7f5'), ('UTC → local time', LIGHT)]):
        x = 20 + k * 190
        g += r(x, 56, 180, 60, col, 'none', 0, 9) + t(x + 90, 91, a, 14, NAVY, 700, 'middle')
        if k < 2: g += arrow(x + 182, 86, x + 188, 86, MUTED, 2)
    g += t(300, 140, 'The date change is already in the difference between the two ZDs.', 13, INK, 600, 'middle')
    g += r(20, 160, 560, 150, ACCBG, 'none', 0, 10) + t(36, 186, 'The check (after the sum, not a step)', 14, WARN, 700)
    g += t(36, 218, 'ZD(dep) − ZD(arr) = (−4) − (−5½) = +1½', 16, NAVY, 700) + t(36, 242, 'positive: the arrival port is ahead; Mumbai is 1½ h ahead of Dubai', 13, INK)
    g += r(36, 256, 230, 40, '#fff', LINE, 1.2, 7) + t(151, 282, '0640 Dubai time', 14, NAVY, 700, 'middle') + arrow(270, 276, 316, 276, ACC, 2) + t(293, 268, '+1½ h', 11.5, WARN, 700, 'middle')
    g += r(320, 256, 244, 40, '#fff', LINE, 1.2, 7) + t(442, 282, '0810 Mumbai time', 14, NAVY, 700, 'middle')
    return svg(W, 324, g, 'Date line in UTC')


@fig('4a.38', 'S4-T12', 'One arrival, two correct answers to two questions: 0240 UTC 13 June is 0640 by the ship’s clock (keeping Dubai time) and 0810 Mumbai local time.',
     'One arrival instant, 0240 UTC 13 June, converted out two ways: with Dubai’s ZD −4 to ship’s time 0640, 13 June; with Mumbai’s ZD −5½ to local time 0810, 13 June. A note: convert out with the zone description of the clock the question names; UTC needs no conversion.')
def f12():
    g = head('Local time or ship’s time?', 'Underline the word that names the clock')
    g += r(200, 68, 200, 52, NAVY, 'none', 0, 10) + t(300, 89, 'Arrival', 13, '#dbe7f5', 700, 'middle') + t(300, 110, '0240 UTC, 13 June', 15, '#fff', 700, 'middle')
    g += arrow(250, 120, 150, 160, MUTED) + arrow(350, 120, 450, 160, MUTED)
    g += box(20, 162, 260, 110, 'Ship’s time (keeping Dubai time)', '0240 − (−4) = 0640, 13 June', LIGHT)
    g += box(320, 162, 260, 110, 'Mumbai local time', '0240 − (−5½) = 0810, 13 June', ACCBG, WARN)
    g += r(20, 286, 560, 44, LIGHT, 'none', 0, 9) + t(300, 313, 'Convert out with the ZD of the clock the question names', 14, NAVY, 700, 'middle')
    return svg(W, 344, g, 'Local or ship time')


@fig('4a.47', 'S4-T13', 'Presenting the answer: four figures, the reference and the date. 1037 local time, 30 June, in Singapore (ZD −8) is 0237 UTC: the same instant, eight hours apart on the clock.',
     'An answer card reading "1037 local time, 30 June" with its three parts labelled: four-figure time, reference, date. Beside it, the same instant as 0237 UTC. A checklist: read which clock is asked; give the date whenever midnight is crossed and on any passage over a day; four figures with the reference; at the date line state the date carefully and which way the line was crossed.')
def f13():
    g = head('Presenting the answer')
    g += r(20, 56, 340, 80, NAVY, 'none', 0, 10) + t(36, 106, '1037', 26, '#fff', 700) + t(116, 106, 'local time,', 18, ACC, 700) + t(222, 106, '30 June', 18, '#cfe4f5', 700)
    g += t(56, 154, 'four figures', 11.5, MUTED, 700, 'middle') + t(170, 154, 'reference', 11.5, WARN, 700, 'middle') + t(276, 154, 'date', 11.5, BLUE, 700, 'middle')
    g += r(380, 56, 200, 80, LIGHT, 'none', 0, 10) + tl(394, 84, ['Same instant:', '0237 UTC, 30 June', '(Singapore, ZD −8)'], 13, NAVY, 700, lh=17)
    ck, yy = checklist(24, 190, [(True, 'Read whether it wants UTC, ship’s time or the arrival port’s local time'), (True, 'Give the date whenever midnight is crossed, and on any passage over a day'),
                                  (True, 'Four figures and the reference: "1037 local time, 30 June"'), (True, 'Across the date line: state the date carefully and which way it was crossed')], 552, 28, 13.5)
    return svg(W, yy + 6, g + ck, 'Presenting the answer')


@fig('4-review.2', 'S4-T14', 'The Section 4 memory card as a picture.',
     'Eight tiles: zones, UTC = ZT + ZD and ZT = UTC − ZD; sign, west is best and plus, UTC+8 means ZD −8; method, convert in, add up, convert out; speed, time = distance ÷ speed, round at the end; clocks, retard is longer, advance is shorter; date line, westbound the date goes forward, eastbound back; answer, local, ship’s or UTC; summer, summer time counts, use the time the question states.')
def f14():
    g = head('Section 4 memory card')
    cards = [('Zones', 'UTC = ZT + ZD|ZT = UTC − ZD'), ('Sign', 'WEST is BEST, and PLUS. UTC+8 means ZD −8.'), ('Method', 'Convert IN, add UP, convert OUT.'), ('Speed', 'TIME = DISTANCE ÷ SPEED. ROUND AT THE END.'),
             ('Clocks', 'Retard is LONGER, advance is SHORTER.'), ('Date line', 'WESTBOUND: date forward. EASTBOUND: date back.'), ('Answer', 'LOCAL, SHIP’S or UTC?'), ('Summer', 'Summer time counts: use the time the question states.')]
    gg, yb = memcard(cards)
    return svg(W, yb + 4, g + gg, 'Section 4 memory card')


@fig('4-review.3', 'S4-T15', 'Test yourself: answer aloud before you turn the card.',
     'Two flip cards: "A port keeps UTC+8. Its zone description?" with the back "−8: the sign flips"; "Crossing the date line westbound: the date?" with the back "Forward one day; a date is skipped".')
def f15():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    gg, yb = flipcards([('A port keeps UTC+8. Its zone description?', '−8: the sign flips.'), ('Crossing the date line westbound: the date?', 'Forward one day; a date is skipped.')])
    return svg(W, yb + 10, g + gg, 'Flip card self-test')


@fig('4-review.4', 'S4-T16', 'The self-test at exam pace: 12 questions in 30 minutes, 2 minutes 30 seconds each, with pencil and paper.',
     'A timeline from 0 to 30 minutes divided into 12 equal blocks, followed by three steps: one sitting without the lessons, mark against the answers, and every wrong answer in the error log.')
def f16():
    return selftest(12, 30, '12 questions × 2 min 30 s = 30 minutes; pencil and paper')


if __name__ == '__main__':
    check()
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures; times checked')
