"""Section 5 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s5_figures.py <out dir>
Every figure printed in a figure is recomputed in check() below. Tide curves drawn between two predictions use a
half-cosine shape and are marked as illustrative: they show the shape, not readable values."""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *

FIGS = {}


def fig(screen, fid, caption, alt):
    def deco(fn):
        FIGS[screen] = (fid, fn, caption, alt); return fn
    return deco


def hm(s): return int(s[:2]) * 60 + int(s[2:])
def fmt(m): return f'{m // 60} h {m % 60:02d} min'


def check():
    assert round(12.0 - 8.5, 1) == 3.5                                   # 5-intro.2
    assert round(5.1 - 2.8, 1) == 2.3 and hm('1655') - hm('1018') == 6 * 60 + 37   # 5a.4 (6 Jul pair)
    assert hm('0815') + 60 == hm('0915')                                  # 5a.16
    assert hm('0019') + 24 * 60 - hm('1128') == 12 * 60 + 51              # 5a.22: next HW after Tue 1128
    assert round(6.3, 1) == round(7.0 - 0.7, 1) and round(5.2 - 2.5, 1) == 2.7   # Milford Haven mean ranges
    assert abs(6.1 - 6.3) < abs(6.1 - 2.7) and abs(2.9 - 2.7) < abs(2.9 - 6.3)   # 5b.19
    assert round(0.75 * 8 ** 2 / 100, 2) == 0.48 and round(0.75 * 8 ** 2 / 50, 2) == 0.96   # 5d.20
    assert round(2.00 + 0.05 * 10.0, 2) == 2.50                           # 5d.23
    assert 14 * 2.5 == 35 and 90 / 36 == 2.5                              # 5-review.4


def curve(x0, y0, w, h, ev, t0, t1, hmax, hmin=0.0, col=BLUE, sw=2.6, n=160):
    """ev: [(minutes, height)] successive HW/LW; half-cosine between them. Returns path and mapping fns."""
    X = lambda m: x0 + (m - t0) / (t1 - t0) * w
    Y = lambda v: y0 + h - (v - hmin) / (hmax - hmin) * h
    def H(m):
        for (ta, ha), (tb, hb) in zip(ev, ev[1:]):
            if ta <= m <= tb:
                f = (1 - math.cos(math.pi * (m - ta) / (tb - ta))) / 2
                return ha + (hb - ha) * f
        return None
    pts = []
    for k in range(n + 1):
        m = t0 + (t1 - t0) * k / n
        v = H(m)
        if v is not None: pts.append(f'{X(m):.1f},{Y(v):.1f}')
    return f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"/>', X, Y, H


def dash(x1, y1, x2, y2, col=MUTED, sw=1.4): return ln(x1, y1, x2, y2, col, sw, ' stroke-dasharray="5 4"')


def hull(x, wl, length, draught_px, free_px, col=NAVY):
    """side elevation; wl = waterline y; returns svg (bow to the right)"""
    k = wl + draught_px; top = wl - free_px
    d = f'M{x} {top} L{x + length - 26} {top} L{x + length} {top - 6} L{x + length - 18} {k} L{x + 14} {k} L{x} {k - 14} Z'
    g = p(d, col, col, 1) + r(x + 18, top - 22, 40, 22, col, 'none', 0, 2) + r(x + 26, top - 32, 20, 10, col, 'none', 0, 2)
    return g


def seabed(x, y, w, col=LANDLINE):
    g = r(x, y, w, 22, LAND, 'none', 0, 0) + ln(x, y, x + w, y, col, 2)
    for k in range(0, int(w), 18): g += ln(x + k, y + 22, x + k + 12, y + 4, '#d8cba6', 1.2)
    return g


def vdim(x, y1, y2, label, col=INK, side='right', size=12.5):
    g = arrow(x, (y1 + y2) / 2, x, y1 + 1, col, 1.6) + arrow(x, (y1 + y2) / 2, x, y2 - 1, col, 1.6)
    if side == 'right': g += t(x + 8, (y1 + y2) / 2 + 4, label, size, col, 700)
    else: g += t(x - 8, (y1 + y2) / 2 + 4, label, size, col, 700, 'end')
    return g


# ------------------------------------------------------------------ 5-intro
@fig('5-intro.2', 'S5-T01', 'On the chart alone the tanker cannot enter: she draws 12.0 m and the channel is charted at 8.5 m. The tide has to add more than the 3.5 m difference, plus squat and the required under-keel clearance.',
     'Side view of a loaded tanker on chart datum over a channel charted at 8.5 m. Her keel, 12.0 m below the waterline, lies 3.5 m below the charted seabed. The note says the height of tide must exceed 3.5 m plus squat plus the required under-keel clearance, and only for part of each tide.')
def f01():
    g = head('Why the tide matters', 'Draught 12.0 m, channel charted at 8.5 m (drawn to scale)')
    k = 14; cd = 130
    g += r(20, cd, 560, 8.5 * k, SEA, 'none', 0, 0)
    g += seabed(20, cd + 8.5 * k, 560)
    g += ln(20, cd, 580, cd, MAG, 2) + t(576, cd - 6, 'chart datum (height of tide 0)', 12.5, MAG, 700, 'end')
    g += hull(150, cd, 240, 12.0 * k, 14)
    g += r(150 + 14, cd + 8.5 * k, 208, 3.5 * k, '#e57373', 'none', 0, 0)
    g += vdim(440, cd, cd + 12.0 * k, 'draught 12.0 m')
    g += vdim(110, cd, cd + 8.5 * k, 'charted 8.5 m', side='left')
    g += dash(380, cd + 12.0 * k, 520, cd + 12.0 * k, NO) + vdim(510, cd + 8.5 * k, cd + 12.0 * k, '3.5 m short', NO, 'left')
    y = cd + 12.0 * k + 26
    g += r(20, y, 560, 64, ACCBG, 'none', 0, 10)
    g += tl(36, y + 26, ['Height of tide needed > 3.5 m + squat + required under-keel clearance,', 'and only between certain times on each tide.'], 13.5, WARN, 700, lh=19)
    return svg(W, y + 78, g, 'Why the tide matters')


@fig('5-intro.3', 'S5-T02', 'The four outcomes, in the order the lessons take them: read the predictions, work between them, judge them, then put them with the chart.',
     'Four numbered steps: 5a, times and heights of high and low water; 5b, the height at a time or the time for a height, from the curve; 5c, how far the prediction can be trusted; 5d, the tide with the chart: soundings, under-keel clearance, shallow patches and bridges.')
def f02():
    g = head('Section 5: four outcomes')
    g += flow_v(20, 56, 560, [('5a  Read the predictions', 'Times and heights of high and low water'), ('5b  Work between them', 'Height at a time, or time for a height, from the curve'),
                              ('5c  Judge them', 'How far the prediction can be trusted'), ('5d  Put them with the chart', 'Soundings, under-keel clearance, shallow patches, bridges')], 12, 58)
    return svg(W, 56 + 4 * 70 + 4, g, 'Four outcomes')


@fig('5-intro.4', 'S5-T03', 'The four kinds of tide question the examiner described, and where the marks are lost.',
     'Four tiles: 5a, a tide prediction screen, read a time or height or find the springs date, multiple choice; 5b and 5d, draught, required clearance, squat, charted depth and tide, multiple choice; 5c, which factors affect or raise the level, multiple response; 5d, a bridge or shallow-patch diagram, multiple choice. Below: marks are lost on reading and on signs.')
def f03():
    g = head('How Section 5 is examined', 'Short, practical items')
    gg, yb = tile_grid([('5a  Screen', 'Read a time or a height; the springs date. Multiple choice'), ('5b, 5d  Required height', 'Draught, UKC, squat, depth: height or time. Multiple choice'),
                        ('5c  Reliability', 'Which factors affect or raise the level. Multiple response'), ('5d  Diagram', 'Bridge or shallow patch: height of tide. Multiple choice')], 76, 2, 76)
    g += gg + r(20, yb + 4, 560, 48, NOBG, 'none', 0, 9) + cross(40, yb + 28, 0.55) + t(58, yb + 33, 'Marks lost on READING (row, limb, datum) and on SIGNS (+ for −)', 13.5, NO, 700)
    return svg(W, yb + 66, g, 'How examined')


@fig('5-intro.5', 'S5-T04', 'What the DAP tide questions use, and what they leave out.',
     'Two columns. Used: standard ports only; values stated or read directly; the curve stated, or a range close to springs or neaps. Not assessed: interpolation between the spring and neap curves; secondary ports; the Simplified Harmonic Method.')
def f04():
    g = head('In and out of the assessment')
    g += r(20, 56, 270, 200, OKBG, 'none', 0, 10) + t(36, 82, 'Used in the DAP', 15, OK, 700)
    a, _ = checklist(36, 114, [(True, 'Standard ports only'), (True, 'Every value stated or read directly'), (True, 'Curve stated, or a range close to springs or neaps')], 240, 30, 13.5)
    g += r(310, 56, 270, 200, NOBG, 'none', 0, 10) + t(326, 82, 'Not assessed', 15, NO, 700)
    b, _ = checklist(326, 114, [(False, 'Interpolating between the spring and neap curves'), (False, 'Secondary ports'), (False, 'The Simplified Harmonic Method')], 240, 30, 13.5)
    return svg(W, 270, g + a + b, 'In and out')


@fig('5-intro.6', 'S5-T05', 'The route through Section 5, and the habit that saves most marks: write the sum in words first.',
     'Five chips in order, 5a, 5b, 5c, 5d and the review, then a pencil note: UKC = charted depth + height of tide − draught − squat, written out before any number goes in.')
def f05():
    g = head('How to work through Section 5')
    labels = ['5a Read', '5b Curve', '5c Judge', '5d Chart', 'Review']
    for k, s in enumerate(labels):
        x = 20 + k * 114
        g += r(x, 64, 102, 44, NAVY if k < 4 else ACC, 'none', 0, 22) + t(x + 51, 92, s, 14, '#fff', 700, 'middle')
        if k < 4: g += arrow(x + 103, 86, x + 113, 86, MUTED, 2)
    g += r(20, 130, 560, 92, LIGHT, 'none', 0, 10) + place(52, 176, i_paper(), 0.9) + t(90, 160, 'Write the sum in words first', 14.5, NAVY, 700)
    g += t(90, 186, 'UKC = charted depth + height of tide − draught − squat', 14, INK, 700) + t(90, 208, 'then put the numbers in, one sign at a time', 12.5, MUTED)
    return svg(W, 236, g, 'Route')


# ------------------------------------------------------------------ 5a
@fig('5a.4', 'S5-T06', 'Range is a height difference, duration a time difference, both from the same pair of predictions. Milford Haven, 6 July: HW 1018 (5.1 m), LW 1655 (2.8 m): range 2.3 m, duration 6 h 37 min. Curve shape illustrative.',
     'A falling tide drawn from high water at 1018, 5.1 m, to low water at 1655, 2.8 m. A vertical arrow between the two levels is the range, 2.3 m; a horizontal arrow between the two times is the duration, 6 hours 37 minutes. Chart datum is the zero of the height scale.')
def f06():
    g = head('Range and duration', 'Milford Haven, 6 July (curve illustrative)')
    ev = [(hm('1018'), 5.1), (hm('1655'), 2.8)]
    pl, X, Y, H = curve(90, 90, 420, 220, ev, hm('0930'), hm('1745'), 6.0, 0.0)
    for v in range(0, 7):
        g += ln(84, Y(v), 90, Y(v), INK, 1.2) + t(80, Y(v) + 4, f'{v}', 11.5, MUTED, 400, 'end')
    g += ln(90, 90, 90, 310, INK, 1.4) + ln(90, 310, 510, 310, MAG, 2) + t(514, 314, 'CD', 12, MAG, 700) + t(56, 84, 'm', 11.5, MUTED)
    g += pl + c(X(ev[0][0]), Y(5.1), 4.5, NAVY, NAVY, 0) + c(X(ev[1][0]), Y(2.8), 4.5, NAVY, NAVY, 0)
    g += t(X(ev[0][0]) + 8, Y(5.1) - 8, 'HW 1018  5.1 m', 12.5, NAVY, 700) + t(X(ev[1][0]) - 8, Y(2.8) + 22, 'LW 1655  2.8 m', 12.5, NAVY, 700, 'end')
    g += dash(X(ev[0][0]), Y(5.1), 560, Y(5.1)) + dash(X(ev[1][0]), Y(2.8), 560, Y(2.8))
    g += vdim(548, Y(5.1), Y(2.8), '', ACC) + tl(556, Y(4.1), ['range', '2.3 m'], 12.5, WARN, 700, lh=15)
    yd = 340
    g += dash(X(ev[0][0]), Y(5.1), X(ev[0][0]), yd) + dash(X(ev[1][0]), Y(2.8), X(ev[1][0]), yd)
    mid = (X(ev[0][0]) + X(ev[1][0])) / 2
    g += arrow(mid, yd, X(ev[0][0]) + 1, yd, ACC, 1.6) + arrow(mid, yd, X(ev[1][0]) - 1, yd, ACC, 1.6) + t(mid, yd + 20, 'duration 6 h 37 min', 12.5, WARN, 700, 'middle')
    return svg(W, 372, g, 'Range and duration')


@fig('5a.11', 'S5-T07', 'Two charts, two zero levels. The height of tide is referred to the datum of the port’s largest-scale chart; a depth from another chart may be measured from a different datum. Read the note under the chart title before adding them.',
     'Two chart panels side by side. The port’s largest-scale chart, whose datum the predictions use, and a smaller-scale approaches chart whose datum line sits at a different level. A gap between the two zero lines is labelled datum difference = the error if a height of tide is added to the wrong chart’s depth. Below: read the note under the chart title.')
def f07():
    g = head('Datum differences between charts', 'Heights and depths cannot be carried across without checking')
    for k, (name, sub, dy, col) in enumerate([('Port, largest scale', 'predictions use this datum', 0, OK), ('Approaches, smaller scale', 'its datum: read the title note', 22, WARN)]):
        x = 20 + k * 290
        g += r(x, 80, 270, 190, '#fbfaf5', LINE, 1.2, 8) + t(x + 14, 102, name, 14, NAVY, 700) + t(x + 14, 120, sub, 12.5, col, 700)
        g += r(x + 14, 132, 120, 30, '#fff', LINE, 1, 3) + tl(x + 20, 146, ['Depths in metres,', 'reduced to …'], 9.5, MUTED, lh=11)
        g += r(x + 1, 180, 268, 89, SEA, 'none', 0, 0)
        g += ln(x + 1, 200 + dy, x + 269, 200 + dy, MAG, 2.2) + t(x + 260, 194 + dy, 'chart datum', 11.5, MAG, 700, 'end')
    g += dash(20, 200, 580, 200, OK, 1.2)
    g += vdim(300, 200, 222, '', NO) + r(200, 236, 200, 22, '#fff', NO, 1.2, 4) + t(300, 252, 'datum difference = the error', 12.5, NO, 700, 'middle')
    g += r(20, 284, 560, 50, NOBG, 'none', 0, 9) + cross(40, 309, 0.55) + t(58, 314, 'Adding the port’s height of tide to the other chart’s depth mixes two zero levels', 13, NO, 700)
    return svg(W, 348, g, 'Datum differences')


@fig('5a.14', 'S5-T08', 'Three things to read before any figure is used: the time zone, which high and low water belong together, and the moon symbol.',
     'Three tiles with numbered badges: one, the time zone at the head of the page or screen; two, the pair of high and low water that belong together; three, the moon symbol, for springs or neaps. Below: standard ports only in the DAP, about a minute and a half per item.')
def f08():
    g = head('Reading the tables: three checks')
    items = [('Time zone', 'At the head of the page or screen'), ('The pair', 'Which HW and LW belong together'), ('Moon symbol', 'Springs or neaps')]
    for k, (a, b) in enumerate(items):
        x = 20 + k * 190
        g += r(x, 60, 180, 132, LIGHT, 'none', 0, 10) + badge(x + 90, 96, k + 1, ACC) + t(x + 90, 140, a, 15, NAVY, 700, 'middle') + tl(x + 90, 162, wrapw(b, 24), 12.5, INK, 400, 'middle', 15)
    g += r(20, 206, 560, 44, '#dbe7f5', 'none', 0, 9) + t(300, 233, 'Standard ports only in the DAP: about a minute and a half per item', 13.5, NAVY, 700, 'middle')
    return svg(W, 264, g, 'Three checks')


@fig('5a.16', 'S5-T09', 'A clock change moves the time, not the height: high water at 0815 UT, 5.9 m, is high water at 0915 BST, 5.9 m.',
     'Two boxes joined by an arrow labelled plus one hour: high water 0815 UT at 5.9 m becomes high water 0915 BST at 5.9 m. A tick shows the height unchanged. Below: correct the times first, then work every interval in the same time.')
def f09():
    g = head('Correcting the predicted time', 'British Isles tables are in UT all year')
    g += r(20, 70, 240, 90, LIGHT, 'none', 0, 10) + t(140, 104, 'HW 0815 UT', 19, NAVY, 700, 'middle') + t(140, 136, '5.9 m', 17, INK, 700, 'middle')
    g += arrow(264, 115, 336, 115, ACC, 2.6) + t(300, 104, '+ 1 h', 13, WARN, 700, 'middle') + t(300, 138, 'BST', 12, MUTED, 700, 'middle')
    g += r(340, 70, 240, 90, OKBG, 'none', 0, 10) + t(460, 104, 'HW 0915 BST', 19, OK, 700, 'middle') + t(460, 136, '5.9 m', 17, INK, 700, 'middle')
    ck, yy = checklist(36, 196, [(True, 'The TIME changes; the HEIGHT does not'), (True, 'Correct every time first, then work range, duration and intervals'), (False, 'Mixing a corrected time with an uncorrected one')], 540, 30, 14)
    return svg(W, yy + 4, g + ck, 'Time correction')


@fig('5a.20', 'S5-T10', 'Finding an entry: small heights are low waters, large heights high waters. Wednesday 4 March has only three entries, because its second high water falls after midnight and opens Thursday’s row.',
     'The row for Wednesday 4 March drawn as four cells: low water 0607, 1.2 m; high water 1212, 6.5 m; low water 1830, 1.4 m; and an empty fourth cell. An arrow from the empty cell points past 2400 to the first entry of Thursday 5 March. Labels: small height means low water, large height means high water.')
def f10():
    g = head('Finding an entry in the row', 'Milford Haven, Wed 4 March, time zone UT')
    cells = [('0607', '1.2', 'LW'), ('1212', '6.5', 'HW'), ('1830', '1.4', 'LW'), ('', '', '')]
    for k, (tm, ht, kind) in enumerate(cells):
        x = 20 + k * 140
        fill = '#fff' if not tm else (LIGHT if kind == 'LW' else '#dbe7f5')
        g += r(x, 70, 130, 90, fill, LINE, 1.4, 8)
        if tm:
            g += t(x + 65, 102, tm, 18, NAVY, 700, 'middle') + t(x + 65, 128, ht + ' m', 15, INK, 700, 'middle') + t(x + 65, 150, 'low water' if kind == 'LW' else 'high water', 12, BLUE if kind == 'HW' else MUTED, 700, 'middle')
        else:
            g += t(x + 65, 120, '—', 22, MUTED, 700, 'middle')
    g += arrow(505, 164, 505, 200, ACC, 2.2) + r(380, 202, 200, 52, ACCBG, 'none', 0, 9) + tl(392, 224, ['After 2400: first entry', 'of Thu 5 March'], 13, WARN, 700, lh=17)
    g += tl(24, 214, ['Small height: low water.', 'Large height: high water.', '“Afternoon” means a time after 1200.'], 13.5, INK, 600, lh=20)
    return svg(W, 276, g, 'Finding an entry')


@fig('5a.22', 'S5-T11', 'High water comes about 50 minutes later each day, so the order of the entries slides: Tuesday 7 July ends with a low water, and Wednesday 8 July begins with a high water at 0019. Read the heights, not the position.',
     'Two rows. Tuesday 7 July: low water 0520, 2.8 m; high water 1128, 4.9 m; low water 1810, 2.9 m; and an empty cell. Wednesday 8 July: high water 0019, 5.0 m; low water 0634, 2.6 m; high water 1242, 5.1 m; low water 1918, 2.6 m. An arrow shows the evening high water slipping past midnight into Wednesday.')
def f11():
    g = head('When a row starts with a high water', 'Milford Haven, July, time zone UT')
    rows = [('Tue 7', [('0520', '2.8', 'LW'), ('1128', '4.9', 'HW'), ('1810', '2.9', 'LW'), None]),
            ('Wed 8', [('0019', '5.0', 'HW'), ('0634', '2.6', 'LW'), ('1242', '5.1', 'HW'), ('1918', '2.6', 'LW')])]
    for j, (day, cells) in enumerate(rows):
        y = 72 + j * 96
        g += t(20, y + 44, day, 15, NAVY, 700)
        for k, cdat in enumerate(cells):
            x = 84 + k * 124
            if cdat is None:
                g += r(x, y, 114, 76, '#fff', LINE, 1.4, 8) + t(x + 57, y + 46, '—', 20, MUTED, 700, 'middle'); continue
            tm, ht, kind = cdat
            g += r(x, y, 114, 76, '#dbe7f5' if kind == 'HW' else LIGHT, LINE, 1.4, 8) + t(x + 57, y + 30, tm, 17, NAVY, 700, 'middle') + t(x + 57, y + 52, ht + ' m  ' + kind, 13, BLUE if kind == 'HW' else MUTED, 700, 'middle')
    g += p('M 512 120 C 560 150 560 140 168 166', 'none', ACC, 2, ' stroke-dasharray="6 4"') + arrow(176, 165, 166, 167, ACC, 2)
    g += r(20, 276, 560, 44, ACCBG, 'none', 0, 9) + t(300, 303, 'Never assume the first entry is a low water: look at the heights', 13.5, WARN, 700, 'middle')
    return svg(W, 334, g, 'Sliding entries')


@fig('5a.29', 'S5-T12', 'What Admiralty TotalTide gives: a curve for the day, a table of heights, and a direct answer at any time, for the ports in its data.',
     'Three tiles each with a small screen icon: a tidal curve for the chosen day; a table of heights at chosen intervals; the height at any time without plotting. Below: fast, no hand interpolation or arithmetic; still a prediction, knowing nothing of the weather.')
def f12():
    g = head('Admiralty TotalTide: what it gives')
    for k, (a, b) in enumerate([('Curve', 'for the day chosen'), ('Table', 'heights at chosen intervals'), ('Direct answer', 'the height at any time')]):
        x = 20 + k * 190
        g += r(x, 60, 180, 150, LIGHT, 'none', 0, 10) + r(x + 40, 76, 100, 62, '#fff', NAVY, 2, 5)
        if k == 0: g += p(f'M{x + 46} 120 C {x + 66} 80 {x + 80} 80 {x + 92} 104 S {x + 118} 136 {x + 134} 96', 'none', BLUE, 2)
        if k == 1:
            for j in range(4): g += ln(x + 50, 88 + j * 12, x + 130, 88 + j * 12, LINE, 2)
        if k == 2: g += t(x + 90, 114, '4.2 m', 17, NAVY, 700, 'middle')
        g += t(x + 90, 166, a, 15, NAVY, 700, 'middle') + t(x + 90, 188, b, 12.5, INK, 400, 'middle')
    g += r(20, 224, 560, 48, ACCBG, 'none', 0, 9) + t(300, 253, 'Still a prediction: it knows nothing about the weather', 14, WARN, 700, 'middle')
    return svg(W, 286, g, 'TotalTide gives')


@fig('5a.30', 'S5-T13', 'The limits of the software, the time setting to check, and the back-up that must be carried.',
     'A checklist of limits with crosses: only the ports in its data sets; must be kept in date by the annual update; astronomical predictions only, no weather; only as good as the datum and constants; a computer failure leaves nothing without a back-up. Then two ticks: confirm whether it is set to UT or local time; carry printed tables or a second installation.')
def f13():
    g = head('TotalTide: limits, time setting, back-up')
    a, yy = checklist(36, 76, [(False, 'Only the ports in its area data sets'), (False, 'Out of date without the annual update'), (False, 'Astronomical tide only: no allowance for weather'),
                               (False, 'Only as good as the port datum and the harmonic constants'), (False, 'Nothing at all if the computer fails')], 540, 28, 13.5)
    g += r(20, yy - 8, 560, 92, OKBG, 'none', 0, 10)
    b, y2 = checklist(36, yy + 20, [(True, 'Confirm the setting: UT or the port’s local time'), (True, 'Carry a back-up: printed tables or a second installation')], 540, 28, 13.5)
    return svg(W, y2 + 18, g + a + b, 'TotalTide limits')


# ------------------------------------------------------------------ 5b
@fig('5b.2', 'S5-T14', 'The tide changes slowly near high and low water and fastest about half-way between. A straight line between the predictions gets the height wrong; the curve carries the port’s true shape. Shape illustrative.',
     'A curve from high water down to low water, steep in the middle and flat at each end, with a dashed straight line joining the same two points. The gap between them is marked: the straight line is too low soon after high water and too high before low water. Labels: slow near HW and LW, fastest at half-tide.')
def f14():
    g = head('Why a straight line will not do', 'High water to low water (shape illustrative)')
    pl, X, Y, H = curve(70, 80, 460, 220, [(0, 6.6), (376, 1.3)], 0, 376, 7.0, 0.0)
    g += ln(70, 300, 530, 300, MAG, 2) + t(534, 304, 'CD', 12, MAG, 700)
    g += ln(X(0), Y(6.6), X(376), Y(1.3), MUTED, 2, ' stroke-dasharray="7 5"') + pl
    for m in (94, 282):
        g += ln(X(m), Y(H(m)), X(m), Y(6.6 + (1.3 - 6.6) * m / 376), NO, 2.4)
    g += t(X(94) + 8, Y(H(94)) - 4, 'curve', 12.5, BLUE, 700) + t(X(94) - 6, Y(6.6 + (1.3 - 6.6) * 94 / 376) + 18, 'straight line', 12.5, MUTED, 700, 'end')
    g += t(X(0), Y(6.6) - 10, 'HW', 13, NAVY, 700, 'middle') + t(X(376), Y(1.3) - 10, 'LW', 13, NAVY, 700, 'middle')
    g += t(X(30), 322, 'slow', 12.5, INK, 700, 'middle') + t(X(188), 322, 'fastest at half-tide', 12.5, INK, 700, 'middle') + t(X(346), 322, 'slow', 12.5, INK, 700, 'middle')
    g += r(20, 336, 560, 42, NOBG, 'none', 0, 9) + cross(40, 357, 0.55) + t(58, 362, 'Simple proportion between HW and LW gives the wrong height', 13, NO, 700)
    return svg(W, 392, g, 'Straight line versus curve')


@fig('5b.4', 'S5-T15', 'Two tests before the curve is set up: a duration between 5 and 7 hours, and no shallow water correction for the port. Fail either and take the figure from the software.',
     'A decision chart. Question one: is the duration of the rise or fall between 5 h 00 min and 7 h 00 min? Question two: is a shallow water correction shown for the port? Yes to the first and no to the second lead to using the standard curve; otherwise, the prediction software. A note: a large range or a time zone is not a reason to reject the curve.')
def f15():
    g = head('When the curve can be used')
    g += r(20, 60, 340, 58, LIGHT, 'none', 0, 9) + t(36, 84, '1  Duration of the rise or fall', 14, NAVY, 700) + t(36, 104, 'between 5 h 00 min and 7 h 00 min?', 13, INK)
    g += r(20, 140, 340, 58, LIGHT, 'none', 0, 9) + t(36, 164, '2  Shallow water correction shown', 14, NAVY, 700) + t(36, 184, 'for the port?', 13, INK)
    g += arrow(190, 120, 190, 138, OK, 2) + t(198, 133, 'yes', 12, OK, 700)
    g += arrow(190, 200, 190, 220, OK, 2) + t(198, 214, 'no', 12, OK, 700)
    g += r(20, 222, 340, 48, OKBG, 'none', 0, 9) + tick(42, 246, 0.6) + t(62, 251, 'Use the standard curve', 15, OK, 700)
    g += arrow(362, 89, 398, 89, NO, 2) + arrow(362, 169, 398, 169, NO, 2) + t(380, 82, 'no', 12, NO, 700, 'middle') + t(380, 162, 'yes', 12, NO, 700, 'middle')
    g += r(400, 60, 180, 138, NOBG, 'none', 0, 9) + tl(490, 116, ['Take the figure', 'from the prediction', 'software'], 14, NO, 700, 'middle', 19)
    g += r(20, 286, 560, 46, ACCBG, 'none', 0, 9) + t(300, 314, 'NOT reasons to reject it: a large range (use the spring curve), a time zone', 13, WARN, 700, 'middle')
    return svg(W, 346, g, 'When the curve can be used')


@fig('5b.9', 'S5-T16', 'The method on this screen, without its numbers: check the duration, set up the curve, read it in the direction asked, then check the answer sits between the two predictions.',
     'Four numbered steps: work the range and duration and check 5 to 7 hours; plot HW and LW on their scales, join them with the sloping line and write HW time in the box; time in: interval from HW, up to the curve, across to the line, up to the height; height in: the same arrows reversed, the interval applied to the HW time, minus before HW and plus after. A final check: the answer lies between the two predictions.')
def f16():
    g = head('Reading the curve both ways: the method', 'Try the numbers on the screen first')
    g += flow_v(20, 76, 560, [('Range and duration', 'Duration 5–7 h? Then the curve may be used'), ('Set up the curve', 'HW and LW heights on their scales, sloping line, HW time in the box'),
                              ('Time in, height out', 'Interval from HW → curve → sloping line → height'), ('Height in, time out', 'Height → sloping line → curve → interval before or after HW → time')], 12, 58)
    y = 76 + 4 * 70
    g += r(20, y, 560, 44, OKBG, 'none', 0, 9) + tick(40, y + 22, 0.55) + t(58, y + 27, 'Check: the answer lies between the two predictions used', 13.5, OK, 700)
    return svg(W, y + 58, g, 'Curve method')


@fig('5b.16', 'S5-T17', 'The tidal window: draw the required height across the curve. The ship can cross wherever the curve is above the line: earliest on the rising tide, latest on the falling tide. Shape illustrative; the times on this screen are worked in the steps.',
     'A tidal curve across a day with a horizontal dashed line for the required height. The parts of the curve above the line are shaded green and marked window open; the trough below it is labelled not enough water. The crossings on the rising limbs are labelled earliest; the crossing on the falling limb is labelled latest.')
def f17():
    g = head('The tidal window', 'Required height drawn across the curve (shape illustrative)')
    ev = [(0, 1.1), (367, 6.6), (743, 1.3), (1110, 6.3)]
    pl, X, Y, H = curve(60, 80, 500, 220, ev, 0, 1110, 7.0, 0.0)
    req = 4.5
    # shade above line
    for k in range(0, 1111, 5):
        v = H(k)
        if v is None: continue
        if v > req: g += ln(X(k), Y(req), X(k), Y(v), OK, 2.6, ' stroke-opacity="0.35"')
    g += ln(60, 300, 560, 300, MAG, 2) + t(564, 304, 'CD', 12, MAG, 700)
    g += ln(60, Y(req), 560, Y(req), NO, 2, ' stroke-dasharray="7 5"')
    g += pl
    def cross_t(a, b):
        lo, hi = a, b
        up = H(b) > H(a)
        for _ in range(40):
            m = (lo + hi) / 2
            if (H(m) > req) == up: hi = m
            else: lo = m
        return (lo + hi) / 2
    e = cross_t(0, 367); l = cross_t(367, 743); e2 = cross_t(743, 1110)
    g += t((X(l) + X(e2)) / 2, Y(req) - 8, 'height required', 12.5, NO, 700, 'middle')
    for m, s in ((e, 'earliest'), (l, 'latest'), (e2, 'earliest')):
        dx = -10 if s == 'earliest' else 10
        g += c(X(m), Y(req), 5, ACC, '#fff', 1.5) + t(X(m) + dx, Y(req) + 22, s, 12.5, WARN, 700, 'end' if dx < 0 else 'start')
    g += t(X(367), Y(6.6) - 10, 'window open', 12.5, OK, 700, 'middle') + t((X(l) + X(e2)) / 2, Y(1.3) + 20, 'not enough water', 12.5, NO, 700, 'middle')
    g += r(20, 318, 560, 44, LIGHT, 'none', 0, 9) + t(300, 345, 'RISING tide → EARLIEST.   FALLING tide → LATEST.', 14, NAVY, 700, 'middle')
    return svg(W, 376, g, 'Tidal window')


@fig('5b.19', 'S5-T18', 'Choose the curve on the day’s RANGE. At Milford Haven the mean neap range is 2.7 m and the mean spring range 6.3 m: a range of 6.1 m is near springs, 2.9 m near neaps.',
     'A number line of range in metres from 2 to 7, with the mean neap range of 2.7 m and the mean spring range of 6.3 m marked. A range of 2.9 m sits beside the neap mark and is labelled neap curve; 6.1 m sits beside the spring mark and is labelled spring curve; a range well between the two means is labelled interpolate, not in the DAP. Below: not the HW height, not the moon symbol, not the duration.')
def f18():
    g = head('Which curve?', 'Milford Haven: compare the day’s range with the mean ranges')
    x0, x1, v0, v1 = 50, 550, 2.0, 7.0
    X = lambda v: x0 + (v - v0) / (v1 - v0) * (x1 - x0)
    g += r(X(2.7), 110, X(6.3) - X(2.7), 20, ACCBG, 'none', 0, 3) + t((X(2.7) + X(6.3)) / 2, 125, 'well between the means: interpolate (not in the DAP)', 11.5, WARN, 700, 'middle')
    g += ln(x0, 140, x1, 140, INK, 2)
    for v in range(2, 8): g += ln(X(v), 136, X(v), 146, INK, 1.4) + t(X(v), 162, f'{v}', 11.5, MUTED, 400, 'middle')
    g += t(x1, 180, 'range (m)', 11.5, MUTED, 400, 'end')
    for v, s, col in ((2.7, 'mean neap 2.7', BLUE), (6.3, 'mean spring 6.3', NAVY)):
        g += ln(X(v), 96, X(v), 144, col, 2.4) + t(X(v), 90, s, 12.5, col, 700, 'middle')
    for v, s in ((2.9, 'day 2.9 m → neap curve'), (6.1, 'day 6.1 m → spring curve')):
        g += c(X(v), 140, 6, ACC, '#fff', 1.5)
    g += t(X(2.9) - 6, 200, 'day 2.9 m → neap curve', 13, BLUE, 700) + t(X(6.1) + 6, 200, 'day 6.1 m → spring curve', 13, NAVY, 700, 'end')
    g += arrow(X(2.9), 186, X(2.9), 150, BLUE, 1.6) + arrow(X(6.1), 186, X(6.1), 150, NAVY, 1.6)
    g += r(20, 220, 560, 44, NOBG, 'none', 0, 9) + cross(40, 242, 0.55) + t(58, 247, 'Not on the HW height alone, not on the moon symbol, not on the duration', 13, NO, 700)
    return svg(W, 278, g, 'Which curve')


# ------------------------------------------------------------------ 5c
@fig('5c.2', 'S5-T19', 'The tables give the astronomical tide under average weather. The real level is that prediction plus what the weather and the rivers add or take away. Levels illustrative.',
     'Two curves across a tide: the predicted astronomical tide, and the actual level drawn lower by a negative surge. Above, the sum: actual level = astronomical prediction plus or minus weather and river effects. Below: when the difference is negative, the ship has less water than planned.')
def f19():
    g = head('Predictions assume average weather', 'Actual = astronomical prediction ± weather and river (illustrative)')
    ev = [(0, 1.2), (370, 6.0), (745, 1.4)]
    pl, X, Y, H = curve(60, 90, 480, 200, ev, 0, 745, 7.0, -0.5)
    ev2 = [(m, v - 0.6) for m, v in ev]
    pl2, *_ = curve(60, 90, 480, 200, ev2, 0, 745, 7.0, -0.5, NO, 2.4)
    g += ln(60, Y(0), 540, Y(0), MAG, 2) + t(544, Y(0) + 4, 'CD', 12, MAG, 700)
    g += pl + pl2.replace('<polyline', '<polyline stroke-dasharray="7 4"')
    g += t(X(370) + 10, Y(6.0) - 6, 'predicted', 12.5, BLUE, 700) + t(X(372), Y(5.4) + 46, 'actual (negative surge)', 12.5, NO, 700, 'middle')
    g += vdim(X(520), Y(H(520)), Y(H(520) - 0.6), '', NO)
    g += r(20, 306, 560, 48, NOBG, 'none', 0, 9) + t(300, 335, 'When the difference is negative, the ship has LESS water than planned', 13.5, NO, 700, 'middle')
    return svg(W, 368, g, 'Average weather')


@fig('5c.7', 'S5-T20', 'The two ends of the scale: the seasonal change in mean level is already in the predictions; a tsunami is not predicted at all.',
     'Two panels. Left, seasonal change in mean level: built into the predictions, a tick, and in a multiple-response item a distractor. Right, a tsunami: a wave from a submarine earthquake growing in shallow water, not predicted, and only a warning gives defence.')
def f20():
    g = head('Seasonal change and tsunamis')
    g += r(20, 56, 270, 210, OKBG, 'none', 0, 10) + t(36, 82, 'Seasonal change in mean level', 14.5, OK, 700)
    g += p('M40 150 C 80 120 120 120 160 150 S 240 180 270 150', 'none', OK, 2.4)
    g += tick(46, 196, 0.6) + t(66, 201, 'Already in the predictions', 13.5, INK, 700) + t(36, 236, 'In multiple response: a distractor', 13, OK, 700)
    g += r(310, 56, 270, 210, NOBG, 'none', 0, 10) + t(326, 82, 'Tsunami (seismic sea wave)', 14.5, NO, 700)
    g += ln(326, 150, 470, 150, BLUE, 2) + p('M470 150 C 500 150 510 108 540 104 C 556 102 560 130 566 150', SEA2, BLUE, 2) + r(326, 150, 240, 14, LAND, 'none', 0, 0)
    g += t(326, 132, 'grows in shallow water', 12, NO, 700)
    g += cross(332, 196, 0.6) + t(352, 201, 'Not predicted at all', 13.5, INK, 700) + t(326, 236, 'Defence: the warning, not the tables', 13, NO, 700)
    return svg(W, 280, g, 'Seasonal and tsunami')


@fig('5c.10', 'S5-T21', 'Sort the options before you tick: real factors that move the level, and the distractors placed among them.',
     'Two columns. Yes, it affects the actual level: storms and storm surge, negative surge, onshore wind, offshore wind, heavy rain and river flow, barometric pressure. No, a distractor: seasonal corrections, the position of the planets, water density, the vessel’s draught. The memory aid: weather and water flow yes; planets, density, draught no.')
def f21():
    g = head('The factors examiners use')
    g += r(20, 56, 300, 250, OKBG, 'none', 0, 10) + t(36, 82, 'YES: moves the actual level', 14.5, OK, 700)
    a, _ = checklist(36, 114, [(True, 'Storms and storm surge'), (True, 'Negative surge'), (True, 'Onshore wind'), (True, 'Offshore wind'), (True, 'Heavy rain and river flow'), (True, 'Barometric pressure')], 270, 30, 13.5)
    g += r(340, 56, 240, 250, NOBG, 'none', 0, 10) + t(356, 82, 'NO: distractor', 14.5, NO, 700)
    b, _ = checklist(356, 114, [(False, 'Seasonal corrections'), (False, 'Position of the planets'), (False, 'Water density'), (False, 'Vessel draught')], 210, 30, 13.5)
    g += r(20, 318, 560, 44, LIGHT, 'none', 0, 9) + t(300, 345, 'WEATHER and WATER FLOW: yes.   PLANETS, DENSITY, DRAUGHT: no.', 13.5, NAVY, 700, 'middle')
    return svg(W, 376, g + a + b, 'Factors')


@fig('5c.11', 'S5-T22', 'Read the verb. “Affects” is any change, up or down; “increase” is up only; “do NOT affect” selects only the distractors.',
     'Three tiles. Affects: arrows up and down, tick every real factor. Increase or raise: arrow up only, onshore wind, low pressure, storm surge, heavy rain and river flow. Do NOT affect: no arrow, tick only the distractors.')
def f22():
    g = head('Read the verb before the options')
    tiles = [('AFFECTS', 'Any change, up or down', 'Tick every real factor', 'both'), ('INCREASE / RAISE', 'Up only', 'Onshore wind, low pressure, storm surge, rain and river flow', 'up'),
             ('Do NOT affect', 'The question turned round', 'Tick only the distractors', 'none')]
    for k, (a, b, s, d) in enumerate(tiles):
        x = 20 + k * 190
        g += r(x, 60, 180, 230, LIGHT, 'none', 0, 10) + t(x + 90, 88, a, 14.5, NAVY, 700, 'middle')
        cx = x + 90
        if d in ('both', 'up'): g += arrow(cx - (14 if d == 'both' else 0), 160, cx - (14 if d == 'both' else 0), 108, OK, 3)
        if d == 'both': g += arrow(cx + 14, 108, cx + 14, 160, NO, 3)
        if d == 'none': g += c(cx, 134, 22, 'none', NO, 3) + ln(cx - 15, 149, cx + 15, 119, NO, 3)
        g += t(cx, 190, b, 12.5, MUTED, 700, 'middle') + tl(cx, 214, wrapw(s, 24), 12.5, INK, 600, 'middle', 15)
    return svg(W, 304, g, 'Read the verb')


@fig('5c.15', 'S5-T23', 'Four defences when the margin is thin, and the one action that makes things worse.',
     'Four tiles: scepticism about the predicted number; a live measurement with the echo sounder; the company margin, which is not yours to cut; a planned way out, with an abort point and a tidal window. Below, a cross: going faster to get it over with increases squat.')
def f23():
    g = head('Four defences on a thin margin')
    gg, yb = tile_grid([('1  Scepticism', 'The prediction is an estimate, not a fact'), ('2  Measure', 'Monitor the echo sounder under the keel'),
                        ('3  Company margin', 'Written down, and not yours to cut'), ('4  A way out', 'Abort point and tidal window in the plan')], 60, 2, 72)
    g += gg + r(20, yb + 4, 560, 48, NOBG, 'none', 0, 9) + cross(40, yb + 28, 0.55) + t(58, yb + 33, 'Going faster to “get it over with”: more squat, less water', 13.5, NO, 700)
    return svg(W, yb + 66, g, 'Four defences')


@fig('5c.18', 'S5-T24', 'Five limits that are not weather: they belong to the data and to the port.',
     'Five tiles: a short period of observation at a remote port; dredging, reclamation or new breakwaters since the constants were derived; a distorted tide such as a double high water, not assessed; chart datum differing between charts and countries; a shallow water correction, so the curve method is not valid.')
def f24():
    g = head('Other limits: the data and the port')
    gg, yb = tile_grid([('Short record', 'Remote port: constants from a short period of observation'), ('Port changed', 'Dredging, reclamation or a new breakwater since the constants'),
                        ('Distorted tide', 'Double high water: special curves (not assessed)'), ('Datum', 'Differs between charts and countries'),
                        ('Shallow water correction', 'The curve method is not valid: use the software')], 60, 2, 72)
    return svg(W, yb + 8, g + gg, 'Data and port limits')


@fig('5c.19', 'S5-T25', 'What the software and the tables know, and what they do not. The echo sounder measures what is actually there.',
     'Two columns. Known: the astronomical tide, from the harmonic constants and the port datum. Not known: the barometer, the wind, a surge, a river in flood. Below: treat the predicted height as an estimate and monitor the real depth with the echo sounder.')
def f25():
    g = head('Astronomical tide only')
    g += r(20, 56, 270, 170, OKBG, 'none', 0, 10) + t(36, 82, 'What the prediction knows', 14.5, OK, 700)
    a, _ = checklist(36, 114, [(True, 'The astronomical tide'), (True, 'From the harmonic constants'), (True, 'Referred to the port datum')], 240, 30, 13.5)
    g += r(310, 56, 270, 170, NOBG, 'none', 0, 10) + t(326, 82, 'What it does not know', 14.5, NO, 700)
    b, _ = checklist(326, 114, [(False, 'The barometer'), (False, 'The wind or a surge'), (False, 'A river in flood')], 240, 30, 13.5)
    g += r(20, 240, 560, 46, LIGHT, 'none', 0, 9) + t(300, 268, 'Treat it as an estimate: monitor the real depth with the echo sounder', 13.5, NAVY, 700, 'middle')
    return svg(W, 300, g + a + b, 'Astronomical only')


# ------------------------------------------------------------------ 5d
@fig('5d.2', 'S5-T26', 'Every item in outcome 5d is one of three sums on the same set of levels. Write it in words before any number goes in.',
     'Three panels. Sounding: depth reduced to chart datum = sounding + transducer depth − height of tide. Under-keel clearance and shallow patch: charted depth + height of tide against draught + squat + required clearance. Bridge: clearance = charted vertical clearance + HAT − height of tide − air draught.')
def f26():
    g = head('Three sums, one set of levels')
    rows = [('Sounding', 'Reduced depth = sounding + transducer depth − HoT', 'sounder to surface, surface to datum: the depth below CD'),
            ('UKC and shallow patch', 'Charted depth + HoT  against  draught + squat + UKC', 'what the chart and tide give, against what the ship needs'),
            ('Bridge', 'Clearance = CVC + HAT − HoT − air draught', 'from HAT up to the bridge; the draught is not used')]
    for k, (a, b, s) in enumerate(rows):
        y = 60 + k * 86
        g += r(20, y, 560, 76, LIGHT, 'none', 0, 10) + r(20, y, 8, 76, [NAVY, BLUE, ACC][k], 'none', 0, 3)
        g += t(40, y + 24, a, 14.5, NAVY, 700) + t(40, y + 46, b, 13.5, INK, 700) + t(40, y + 66, s, 12, MUTED)
    return svg(W, 60 + 3 * 86 + 8, g, 'Three sums')


@fig('5d.7', 'S5-T27', 'Reducing a sounding: check the sounder setting first, take the depth to the surface, subtract the height of tide, then compare with the chart.',
     'Four steps. One: check the echo sounder setting, below the transducer or below the waterline. Two: if below the transducer, add the transducer depth; if below the waterline, it is already applied. Three: subtract the height of tide. Four: compare with the charted depth; if they disagree, act for safety, re-fix independently and inform the master.')
def f27():
    g = head('Reducing a sounding: the method', 'Try the numbers on the screen first')
    g += flow_v(20, 76, 560, [('Check the sounder setting', 'Below the transducer, or below the waterline?'), ('Depth below the surface', 'Below the transducer: add the transducer depth (once only)'),
                              ('Subtract the height of tide', 'That is the depth reduced to chart datum'), ('Compare with the chart', 'Disagree? Act for safety, re-fix independently, inform the master')], 12, 58)
    return svg(W, 76 + 4 * 70 + 4, g, 'Reducing a sounding')


@fig('5d.11', 'S5-T28', 'The clearance is what is left under the keel; the margin is the part of it that is spare once the company requirement is met. Proportions illustrative; the figures on this screen are worked in the steps.',
     'A vertical bar of water available, charted depth plus height of tide, divided from the top into static draught, squat, and the under-keel clearance. The clearance is split again into the company requirement, next to the seabed, and the margin above it. A note: a ship can have positive clearance and still fail the requirement.')
def f28():
    g = head('Clearance is not the margin', 'Proportions illustrative')
    x, y0 = 170, 76
    parts = [('Static draught', 170, LIGHT, NAVY), ('Squat', 28, '#dbe7f5', BLUE), ('Margin', 22, OKBG, OK), ('Company requirement', 40, ACCBG, WARN)]
    y = y0
    for s, hgt, fill, col in parts:
        g += r(x, y, 150, hgt, fill, col, 1.4, 0) + t(x + 162, y + hgt / 2 + 5, s, 13.5, col, 700)
        y += hgt
    g += seabed(x - 20, y, 190) + ln(x - 40, y0, x + 160, y0, BLUE, 2) + t(x - 44, y0 + 4, 'sea surface', 11.5, BLUE, 700, 'end')
    g += vdim(140, y0, y, '', INK) + tl(132, (y0 + y) / 2 - 8, ['charted depth', '+ height of tide'], 11.5, INK, 700, 'end', 14)
    yu = y0 + 198
    g += p(f'M 500 {yu} l 8 0 l 0 {y - yu} l -8 0', 'none', NAVY, 1.6) + tl(516, (yu + y) / 2 - 4, ['under-keel', 'clearance'], 12.5, NAVY, 700, lh=15)
    g += r(20, y + 36, 560, 50, NOBG, 'none', 0, 9) + tl(36, y + 56, ['A ship can have a positive clearance and still fail the requirement.', 'Work both, and report a thin margin.'], 13, NO, 700, lh=18)
    return svg(W, y + 100, g, 'Clearance and margin')

@fig('5d.19', 'S5-T29', 'Six things that change squat. The OOW controls one directly: the speed.',
     'Six tiles: speed through the water, the dominant factor, squat varies as the square of the speed, highlighted as the one the OOW controls; block coefficient; depth to draught ratio; blockage in a channel, which may double squat; trim; passing another vessel, with interaction and sheer.')
def f29():
    g = head('What affects squat')
    items = [('Speed: the OOW controls this', 'Squat varies as the SQUARE of the speed'), ('Block coefficient', 'A full form squats more than a fine one'),
             ('Depth to draught ratio', 'Shallower water, more squat'), ('Channel blockage', 'May double the open-water figure'),
             ('Trim', 'Trimmed by the head, squats by the head'), ('Passing another vessel', 'Interaction: more squat, and a sheer')]
    gg, yb = tile_grid(items, 60, 2, 68)
    g += r(20, 60, 275, 68, 'none', ACC, 3, 9) + gg
    return svg(W, yb + 8, g, 'Squat factors')


@fig('5d.20', 'S5-T30', 'The two squat approximations for maximum squat, worked for Cb 0.75 at 8 knots: 0.48 m in open water, 0.96 m in a confined channel. In the DAP the squat is stated in the question.',
     'Two formula boxes: open water squat about Cb × V² ÷ 100, confined water squat about Cb × V² ÷ 50. Beneath them, the working for Cb 0.75 at 8 knots: 8 squared is 64; 0.75 × 64 = 48; 48 ÷ 100 = 0.48 m and 48 ÷ 50 = 0.96 m, shown as two bars, the confined bar twice the open one. A note: company squat tables take precedence.')
def f30():
    g = head('Squat formulas: estimates, not answers', 'Maximum squat, depth/draught about 1.1 to 1.4; V in knots')
    g += r(20, 78, 270, 56, LIGHT, 'none', 0, 9) + t(155, 112, 'Open: Cb × V² ÷ 100', 15, NAVY, 700, 'middle')
    g += r(310, 78, 270, 56, ACCBG, 'none', 0, 9) + t(445, 112, 'Confined: Cb × V² ÷ 50', 15, WARN, 700, 'middle')
    g += t(20, 162, 'Cb 0.75 at 8 kn:  8² = 64;  0.75 × 64 = 48', 14, INK, 700)
    sc = 260
    g += r(150, 180, 0.48 * sc, 30, BLUE, 'none', 0, 3) + t(140, 200, 'open', 13, INK, 700, 'end') + t(158 + 0.48 * sc, 200, '48 ÷ 100 = 0.48 m', 13, BLUE, 700)
    g += r(150, 222, 0.96 * sc, 30, ACC, 'none', 0, 3) + t(140, 242, 'confined', 13, INK, 700, 'end') + t(158 + 0.96 * sc, 242, '48 ÷ 50 = 0.96 m', 13, WARN, 700)
    g += r(20, 270, 560, 44, NOBG, 'none', 0, 9) + t(300, 297, 'Company squat tables come first; in the DAP use the figure the question gives', 13, NO, 700, 'middle')
    return svg(W, 328, g, 'Squat formulas')


@fig('5d.23', 'S5-T31', 'Where the water goes, sorted by where it is lost: the ship, the seabed and survey, the working, and the weather from lesson 5c. In ZOC C a charted 10.0 m carries 2.00 + 0.05 × 10.0 = 2.50 m.',
     'Four tiles. The ship: squat, heel or list, pitching and rolling, lower-density water, sag. The seabed and survey: siltation, sandwaves, Zone of Confidence, an uncorrected chart. The working: the prediction or the arithmetic. The weather: from lesson 5c. Below, the Zone of Confidence C example: charted 10.0 m, allowance 2.00 m plus 5 per cent, 2.50 m.')
def f31():
    g = head('Less water than predicted: where it goes')
    gg, yb = tile_grid([('The SHIP', 'Squat, heel or list, pitching and rolling, lower density, sag'), ('SEABED and SURVEY', 'Siltation, sandwaves, Zone of Confidence, uncorrected chart'),
                        ('The WORKING', 'An error in the prediction or the arithmetic'), ('The WEATHER', 'Surges, wind, pressure (lesson 5c)')], 60, 2, 76)
    g += gg + r(20, yb + 4, 560, 52, ACCBG, 'none', 0, 9) + t(36, yb + 27, 'ZOC C, charted 10.0 m:', 13.5, WARN, 700) + t(36, yb + 47, '2.00 m + 5% of 10.0 m = 2.00 + 0.50 = 2.50 m allowance', 13.5, INK, 700)
    return svg(W, yb + 70, g, 'Where the water goes')


# ------------------------------------------------------------------ review
@fig('5-review.2', 'S5-T32', 'The Section 5 memory card as a picture.',
     'Nine tiles: springs, full or new means springs, quarter means neaps; tables, read the time zone first; curves, time in height out, height in time out; window, rising tide earliest, falling tide latest; reliability, weather and water flow yes, planets, density, draught and seasonal no; pressure, one hectopascal one centimetre; shoal, height of tide required = draught + squat + UKC − charted depth; bridge, HAT off to the bridge; soundings, sounder to surface, surface to datum.')
def f32():
    g = head('Section 5 memory card')
    cards = [('Springs', 'FULL or NEW → SPRINGS.|QUARTER → NEAPS.'), ('Tables', 'Read the TIME ZONE first.|UK ports: UT all year.'), ('Curves', 'Time in, height out.|Height in, time out.'),
             ('Window', 'RISING → EARLIEST.|FALLING → LATEST.'), ('Reliability', 'Weather, water flow: YES.|Planets, density,|draught, seasonal: NO.'), ('Pressure', 'One hectopascal,|one centimetre.'),
             ('Shoal', 'HoT = draught + squat|+ required UKC|− charted depth'), ('Bridge', 'HAT off to the bridge.|CVC + HAT − HoT|− air draught'), ('Soundings', 'Sounder to surface,|surface to datum.')]
    gg, yb = memcard(cards)
    return svg(W, yb + 4, g + gg, 'Section 5 memory card')


@fig('5-review.3', 'S5-T33', 'Test yourself: answer aloud before you turn the card.',
     'Two flip cards: "When may the standard curve be used?" with the back "Duration 5 to 7 hours, and no shallow water correction"; "Actual clearance under a bridge?" with the back "CVC + HAT − height of tide − air draught; the draught is not used".')
def f33():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    gg, yb = flipcards([('When may the standard curve be used?', 'Duration 5 to 7 h, and no shallow water correction.'), ('Actual clearance under a bridge?', 'CVC + HAT − HoT − air draught. Not the draught.')])
    return svg(W, yb + 10, g + gg, 'Flip card self-test')


@fig('5-review.4', 'S5-T34', 'The self-test at exam pace: 14 questions in 35 minutes, 2 minutes 30 seconds each, with pencil and paper.',
     'A timeline from 0 to 35 minutes divided into 14 equal blocks, followed by three steps: one sitting without the lessons, mark against the answers, and every wrong answer in the error log.')
def f34():
    return selftest(14, 35, '14 questions × 2 min 30 s = 35 minutes; pencil and paper')


@fig('5-review.7', 'S5-T35', 'The tidal levels in order, highest to lowest. Charted vertical clearances are measured up from HAT; depths and heights of tide from chart datum, approximately LAT.',
     'A vertical ladder of levels from top to bottom: HAT, MHWS, MHWN, MSL, MLWN, MLWS, and LAT, approximately chart datum. An arrow up from HAT is labelled charted vertical clearance; an arrow down from chart datum is labelled charted depth; an arrow up from chart datum to the sea surface now is labelled height of tide. Spacing not to scale.')
def f35():
    g = head('Tidal levels and datums', 'In order; spacing not to scale')
    levels = [('HAT', 'Highest astronomical tide', NAVY), ('MHWS', 'Mean high water springs', BLUE), ('MHWN', 'Mean high water neaps', BLUE), ('MSL', 'Mean sea level', MUTED),
              ('MLWN', 'Mean low water neaps', BLUE), ('MLWS', 'Mean low water springs', BLUE), ('LAT ≈ CD', 'Lowest astronomical tide', MAG)]
    y0, dy = 92, 36
    for k, (a, b, col) in enumerate(levels):
        y = y0 + k * dy
        g += ln(150, y, 410, y, col, 2.2 if k in (0, 6) else 1.4) + t(140, y + 5, a, 13.5, col, 700, 'end') + t(420, y + 5, b, 12.5, INK)
    yc = y0 + 6 * dy; ys = y0 + 2.5 * dy
    g = g.replace('<!--sea-->', '')
    g = head('Tidal levels and datums', 'In order; spacing not to scale') + r(150, ys, 260, yc + 50 - ys, SEA, 'none', 0, 0) + g[len(head('Tidal levels and datums', 'In order; spacing not to scale')):]
    g += seabed(150, yc + 50, 260)
    g += arrow(250, y0, 250, y0 - 34, ACC, 2) + t(258, y0 - 18, 'charted vertical clearance (up from HAT)', 12, WARN, 700)
    g += arrow(200, yc, 200, yc + 48, NAVY, 2) + t(208, yc + 32, 'charted depth', 12, NAVY, 700)
    g += ln(290, ys, 400, ys, BLUE, 2.4) + t(395, ys - 6, 'sea surface now', 11.5, BLUE, 700, 'end')
    g += arrow(320, yc, 320, ys + 2, OK, 2) + t(314, yc - 12, 'height of tide', 11.5, OK, 700, 'end')
    return svg(W, yc + 86, g, 'Tidal levels')


@fig('5-review.8', 'S5-T36', 'Depths, clearances and the ship on one drawing. Not to scale.',
     'A side view of a ship under a bridge. Upward from the waterline: air draught to the masthead, and above it the clearance to the bridge. From HAT up to the bridge: charted vertical clearance. Downward from the waterline: draught, then squat, then under-keel clearance to the seabed. From chart datum down to the seabed: charted depth; from chart datum up to the sea surface: height of tide. The transducer is shown below the waterline with the sounding measured from it.')
def f36():
    g = head('Depths, clearances and the ship', 'Not to scale')
    br, hat, wl, cd, sb = 84, 116, 158, 200, 300
    g += r(20, wl, 560, sb - wl, SEA, 'none', 0, 0) + seabed(20, sb, 560)
    g += r(20, br - 14, 560, 14, '#8896a8', 'none', 0, 2) + t(300, br - 3, 'bridge', 11, '#fff', 700, 'middle')
    g += ln(20, hat, 580, hat, NAVY, 1.4, ' stroke-dasharray="6 4"') + t(576, hat - 5, 'HAT', 12, NAVY, 700, 'end')
    g += ln(20, wl, 580, wl, BLUE, 2) + t(576, wl - 5, 'sea surface now', 12, BLUE, 700, 'end')
    g += ln(20, cd, 580, cd, MAG, 2) + t(576, cd - 5, 'chart datum', 12, MAG, 700, 'end')
    g += hull(170, wl, 200, 60, 16)
    mt = 100
    g += ln(268, mt, 268, wl - 16, NAVY, 2.4) + dash(268, mt, 430, mt, INK)
    g += vdim(240, br, mt, 'clearance', OK)
    g += vdim(110, br, hat, 'CVC', NAVY, 'left')
    g += vdim(420, mt, wl, 'air draught', INK)
    g += vdim(150, wl, wl + 60, 'draught', INK, 'left')
    g += r(184, wl + 60, 172, 7, '#9fb6cf', 'none', 0, 0) + t(362, wl + 70, 'squat', 11.5, BLUE, 700)
    g += vdim(330, wl + 67, sb, 'UKC', OK)
    g += vdim(560, cd, sb, 'charted depth', INK, 'left')
    g += vdim(60, wl, cd, 'HoT', OK, 'left')
    g += c(210, wl + 54, 4, ACC, ACC, 0) + dash(210, wl + 58, 210, sb, ACC, 1.4) + t(216, sb - 8, 'sounding', 11.5, WARN, 700) + t(216, wl + 82, 'transducer', 11.5, WARN, 700)
    return svg(W, sb + 34, g, 'Depths and clearances')

@fig('5-review.9', 'S5-T37', 'Times, sources and abbreviations: the British Isles tables are in UT all year, BST is added by the user, and the screenshots are drawn from Admiralty TotalTide.',
     'Four tiles. UT: the zone of the British Isles tables all year; BST = UT + 1, added by the user, never printed. ZT: read the zone at the head of the page or screen. ATT: Admiralty Tide Tables NP201 to NP204; TotalTide: the prediction software. NP5011: Section H tides, Section I depths. SHM: not assessed.')
def f37():
    g = head('Times, sources and abbreviations')
    gg, yb = tile_grid([('UT and BST', 'Tables in UT all year. BST = UT + 1, added by you'), ('ZT', 'Read the zone at the head of the page or screen'),
                        ('ATT and TotalTide', 'Tide Tables NP201 to NP204; the UKHO prediction software'), ('NP5011', 'Section H: tides. Section I: depths'),
                        ('SHM', 'Simplified Harmonic Method: not assessed')], 60, 2, 72)
    return svg(W, yb + 8, g + gg, 'Times and sources')


if __name__ == '__main__':
    check()
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures; values checked')
