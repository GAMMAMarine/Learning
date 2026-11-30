"""Shared drawing helpers for the purpose-drawn lesson figures (Sections 1-9).
Built on the Section 0 helpers; figures are 600 px wide so they sit beside the text in the side layout."""
import math
from s0_figures import (svg, t, tl, r, c, ln, p, tick, cross, badge, arrow, place, wrapw, X,
                        NAVY, BLUE, INK, MUTED, LINE, LIGHT, OK, OKBG, NO, NOBG, ACC, ACCBG, FLAG, WARN, WARNBG,
                        i_calc, i_ruler, i_paper, i_phone, i_watch, i_book, i_screens, i_person, i_laptop, i_camera,
                        i_mic, i_cable, i_door, i_id, i_headphones, i_monitor)

W = 600
SEA, SEA2, LAND, LANDLINE, MAG, RED = '#e3f0fa', '#cfe4f5', '#efe6cf', '#9c8a5a', '#a3238e', '#d33'


def head(title, sub=None, w=W):
    h = t(20, 32, title, 19, NAVY, 700)
    if sub:
        for i, s in enumerate(wrapw(sub, 72)):
            h += t(20, 54 + i * 18, s, 13.5, MUTED)
    return h


def para(x, y, s, n, size=14, fill=INK, w=400, anchor='start', lh=None):
    ls = wrapw(s, n)
    return tl(x, y, ls, size, fill, w, anchor, lh or size * 1.32), len(ls)


def box(x, y, w, h, title, body=None, fill=LIGHT, tcol=NAVY, n=None, size=13.5, tsize=15, stroke='none'):
    g = r(x, y, w, h, fill, stroke, 1.4 if stroke != 'none' else 0, 9)
    tt = wrapw(title, n or max(8, int(w / 8.6)))
    g += tl(x + 12, y + 22, tt, tsize, tcol, 700, lh=tsize * 1.25)
    if body:
        b, _ = para(x + 12, y + 24 + len(tt) * tsize * 1.25, body, n or max(8, int(w / 7.4)), size, INK)
        g += b
    return g


def flow_v(x, y, w, steps, gap=14, h=54, fill=LIGHT, num=True, n=None):
    """vertical numbered steps with arrows; steps: list of (title, body)"""
    g = ''
    for k, (a, b) in enumerate(steps):
        yy = y + k * (h + gap)
        g += r(x, yy, w, h, fill, 'none', 0, 9)
        if num: g += badge(x + 22, yy + h / 2, k + 1, ACC)
        tx = x + (44 if num else 14)
        lines = wrapw(a, n or int((w - 60) / 8.4))
        g += tl(tx, yy + 22, lines, 14.5, NAVY, 700, lh=18)
        if b: g += tl(tx, yy + 22 + len(lines) * 18, wrapw(b, int((w - 60) / 7.2)), 12.5, MUTED, lh=15.5)
        if k < len(steps) - 1: g += arrow(x + w / 2, yy + h + 1, x + w / 2, yy + h + gap - 1, MUTED, 1.8)
    return g


def checklist(x, y, items, w=540, lh=30, size=14, n=None):
    """items: (state, text) state True tick, False cross, None bullet"""
    g = ''; yy = y
    for st, s in items:
        ls = wrapw(s, n or int((w - 34) / 7.3))
        if st is True: g += tick(x + 10, yy - 5, 0.62)
        elif st is False: g += cross(x + 10, yy - 5, 0.62)
        else: g += c(x + 10, yy - 5, 4, NAVY, NAVY, 0)
        g += tl(x + 28, yy, ls, size, INK, 400, lh=size * 1.3)
        yy += max(lh, len(ls) * size * 1.3 + 10)
    return g, yy


def chip(x, y, s, fill=BLUE, col='#fff', size=12.5, pad=9, h=24):
    wd = len(s) * size * 0.56 + 2 * pad
    return r(x, y, wd, h, fill, 'none', 0, h / 2) + t(x + wd / 2, y + h * 0.68, s, size, col, 700, 'middle'), wd


def chips(x, y, labels, maxw, fill=BLUE, col='#fff', size=12.5, gap=6):
    g = ''; xx = x; yy = y
    for s in labels:
        _, wd = chip(0, 0, s, fill, col, size)
        if xx + wd > x + maxw: xx = x; yy += 30
        cg, wd = chip(xx, yy, s, fill, col, size); g += cg; xx += wd + gap
    return g, yy + 30


def ship_icon(x, y, hdg=0, s=1.0, col=NAVY):
    """plan-view ship pointing along heading (degrees true, north up)"""
    return (f'<g transform="translate({x} {y}) rotate({hdg}) scale({s})">'
            f'<path d="M0 -16 C6 -10 7 -2 7 10 L-7 10 C-7 -2 -6 -10 0 -16 Z" fill="{col}" stroke="#fff" stroke-width="1"/></g>')


def north(x, y, s=1.0):
    return place(x, y, p('M0 -16 L6 6 L0 2 L-6 6 Z', INK, INK, 1) + t(0, -20, 'N', 12, INK, 700, 'middle'), s)


def lighthouse(x, y, s=1.0):
    return place(x, y, p('M-5 0 L-3 -22 H3 L5 0 Z', '#fff', INK, 1.6) + r(-4, -28, 8, 6, '#ffd84d', INK, 1.2, 1) + p('M-5 -28 L0 -33 L5 -28 Z', INK, INK, 1) +
                 ln(-3, -15, 3, -15, NO, 2) + ln(-2, -8, 2, -8, NO, 2), s)


def bearing_pt(x, y, brg, d):
    a = math.radians(brg)
    return x + d * math.sin(a), y - d * math.cos(a)


def star(cx, cy, rr, fill=INK):
    pts = []
    for k in range(10):
        a = math.pi / 5 * k - math.pi / 2
        rad = rr if k % 2 == 0 else rr * 0.42
        pts.append(f'{cx + rad * math.cos(a):.1f},{cy + rad * math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'


def tile_grid(items, y0, cols=2, h=56, fill=LIGHT, n=None, size=13.5, title_col=NAVY):
    """items: (title, body or None). Returns svg, bottom y."""
    g = ''; wd = (560 - (cols - 1) * 10) / cols
    rows = (len(items) + cols - 1) // cols
    for k, (a, b) in enumerate(items):
        cc, row = k % cols, k // cols
        x, y = 20 + cc * (wd + 10), y0 + row * (h + 10)
        g += r(x, y, wd, h, fill, 'none', 0, 9)
        ta = wrapw(a, n or int(wd / 8.4))
        g += tl(x + 12, y + 22, ta, 14, title_col, 700, lh=17)
        if b: g += tl(x + 12, y + 22 + len(ta) * 17, wrapw(b, int(wd / 7.0)), 12.5, INK, lh=15.5)
    return g, y0 + rows * (h + 10)


def flipcards(pairs, y0=80):
    g = ''
    for k, (q, a) in enumerate(pairs):
        y = y0 + k * 150
        g += r(20, y, 250, 124, '#fff', NAVY, 2, 10) + t(36, y + 24, 'FRONT', 11, MUTED, 700) + tl(145, y + 66 - (len(wrapw(q, 24)) - 1) * 9, wrapw(q, 24), 15, NAVY, 700, 'middle', 19)
        g += arrow(280, y + 62, 320, y + 62, ACC, 2.4)
        g += r(330, y, 250, 124, NAVY, 'none', 0, 10) + t(346, y + 24, 'BACK', 11, '#9fb6cf', 700) + tl(455, y + 64 - (len(wrapw(a, 26)) - 1) * 9, wrapw(a, 26), 14, '#fff', 700, 'middle', 18)
    return g, y0 + len(pairs) * 150


def memcard(cards, y0=52, h=86):
    g = ''
    for k, (ref, s2) in enumerate(cards):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, y0 + row * h
        lw = 50 if len(ref) <= 5 else 74
        g += r(x, y, 276, h - 10, LIGHT, 'none', 0, 9) + r(x, y, lw, h - 10, NAVY, 'none', 0, 9) + t(x + lw / 2, y + (h - 10) / 2 + 5, ref, 15 if len(ref) <= 2 else 12, '#fff', 700, 'middle')
        ls = s2.split('|') if '|' in s2 else wrapw(s2, 26 if lw == 50 else 23)
        g += tl(x + lw + 12, y + (h - 10) / 2 + 4 - (len(ls) - 1) * 8.5, ls, 13, INK, 700, lh=17)
    return g, y0 + ((len(cards) + 1) // 2) * h


def selftest(nq, mins, label):
    g = head('Self-test: how to sit it', label)
    x0, x1 = 20, 580
    wq = (x1 - x0) / nq
    for k in range(nq):
        g += r(x0 + k * wq + 1, 84, wq - 3, 34, NAVY if k % 2 == 0 else BLUE, 'none', 0, 3) + t(x0 + k * wq + wq / 2, 106, str(k + 1), 11.5, '#fff', 700, 'middle')
    for m in sorted(set(range(0, mins + 1, 10)) | {mins}):
        x = x0 + (x1 - x0) * m / mins
        g += ln(x, 122, x, 130, INK, 1.4) + t(x, 146, f'{m} min', 11.5, MUTED, 400, 'middle' if 0 < m < mins else ('start' if m == 0 else 'end'))
    g += box(20, 170, 176, 88, 'One sitting', f'No lessons open; the timer runs for {mins} minutes', LIGHT, n=20)
    g += arrow(198, 214, 210, 214, MUTED, 2)
    g += box(212, 170, 176, 88, 'Mark it', 'Answers and notes are shown at the end', LIGHT, n=20)
    g += arrow(390, 214, 402, 214, MUTED, 2)
    g += box(404, 170, 176, 88, 'Error log', 'Every wrong answer, on the next screen', ACCBG, WARN, n=20)
    return svg(W, 272, g, 'Self-test pacing')


def compass_arrow(cx, cy, brg, L, col=NAVY, sw=2.4, label=None, off=14):
    x2, y2 = bearing_pt(cx, cy, brg, L)
    g = arrow(cx, cy, x2, y2, col, sw)
    if label:
        lx, ly = bearing_pt(cx, cy, brg, L + off)
        g += t(lx, ly + 4, label, 12.5, col, 700, 'middle')
    return g
