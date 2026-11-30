"""Section 0 figures: original, purpose-drawn illustrations for the information pages.
usage: python3 tools/s0_figures.py <out dir>      (writes S0-01.svg ... S0-17.svg)
None of them copies the official assessment screen: the screen figure is a generic layout drawn from
the course's own description (figure panel left, question right, navigator along the bottom)."""
import os, sys
from xml.sax.saxutils import escape as X

NAVY, BLUE, INK, MUTED, LINE, BG, LIGHT = '#1d3557', '#264a73', '#1b2430', '#5b6675', '#c9d3de', '#ffffff', '#eef3f8'
OK, OKBG, NO, NOBG, ACC, ACCBG, FLAG, WARN, WARNBG = '#1e7a46', '#e5f4ea', '#b3261e', '#fbe9e7', '#f4a261', '#fff4ea', '#c2410c', '#8a5a00', '#fff4dc'
FONT = "Segoe UI, Roboto, Helvetica, Arial, sans-serif"


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}" role="img">'
            f'<title>{X(title)}</title><rect width="{w}" height="{h}" fill="{BG}"/>{body}</svg>\n')


def t(x, y, s, size=16, fill=INK, w=400, anchor='start', style=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" text-anchor="{anchor}"{style}>{X(s)}</text>'


def tl(x, y, lines, size=15, fill=INK, w=400, anchor='start', lh=None):
    lh = lh or size * 1.3
    return ''.join(t(x, y + i * lh, s, size, fill, w, anchor) for i, s in enumerate(lines))


def r(x, y, w, h, fill='none', stroke=LINE, sw=1.5, rx=8, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'


def c(x, y, rad, fill='none', stroke=LINE, sw=1.5):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def ln(x1, y1, x2, y2, stroke=LINE, sw=1.5, extra=''):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"{extra}/>'


def p(d, fill='none', stroke=LINE, sw=1.5, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{extra}/>'


def tick(x, y, s=1.0, col=OK):
    return f'<g transform="translate({x} {y}) scale({s})">{c(0, 0, 12, col, col, 0)}{p("M-5.5 0.5 L-1.5 4.5 L6 -4", "none", "#fff", 2.6)}</g>'


def cross(x, y, s=1.0, col=NO):
    return f'<g transform="translate({x} {y}) scale({s})">{c(0, 0, 12, col, col, 0)}{p("M-4.5 -4.5 L4.5 4.5 M4.5 -4.5 L-4.5 4.5", "none", "#fff", 2.6)}</g>'


def badge(x, y, n, col=NAVY):
    return c(x, y, 13, col, col, 0) + t(x, y + 5, str(n), 14, '#fff', 700, 'middle')


def arrow(x1, y1, x2, y2, col=MUTED, sw=2):
    import math
    a = math.atan2(y2 - y1, x2 - x1); L = 9
    hx1, hy1 = x2 - L * math.cos(a - 0.45), y2 - L * math.sin(a - 0.45)
    hx2, hy2 = x2 - L * math.cos(a + 0.45), y2 - L * math.sin(a + 0.45)
    return ln(x1, y1, x2, y2, col, sw) + p(f'M{hx1:.1f} {hy1:.1f} L{x2} {y2} L{hx2:.1f} {hy2:.1f}', col, col, 1)


def heading(w, s, sub=None):
    h = t(24, 34, s, 20, NAVY, 700)
    if sub: h += t(24, 56, sub, 14, MUTED)
    return h


# ---------- small icons (drawn around 0,0, about 60 x 60) ----------
def i_calc(prog=False):
    g = r(-20, -28, 40, 56, '#f7f9fb', INK, 2, 6) + r(-14, -22, 28, 12, '#dfe8dc', INK, 1.2, 2)
    for i in range(3):
        for j in range(3):
            g += r(-14 + j * 10, -4 + i * 9, 7, 6, '#fff', INK, 1, 1.5)
    if prog:
        g = r(-20, -28, 40, 56, '#f7f9fb', INK, 2, 6) + r(-15, -23, 30, 22, '#dfe8dc', INK, 1.2, 2) + p('M-12 -5 Q-6 -20 0 -12 T12 -18', 'none', INK, 1.3)
        for i in range(2):
            for j in range(4):
                g += r(-15 + j * 8, 5 + i * 9, 6, 6, '#fff', INK, 1, 1.5)
    return g


def i_ruler():
    g = r(-30, -9, 60, 18, '#fde9c9', INK, 2, 3)
    for k in range(9):
        g += ln(-25 + k * 6.25, -9, -25 + k * 6.25, -9 + (8 if k % 2 == 0 else 5), INK, 1.2)
    return g


def i_paper():
    g = p('M-20 -27 H12 L20 -19 V27 H-20 Z', '#fff', INK, 2) + p('M12 -27 V-19 H20', 'none', INK, 1.5)
    for k in range(5):
        g += ln(-13, -12 + k * 8, 13 - (8 if k == 4 else 0), -12 + k * 8, MUTED, 1.4)
    return g


def i_phone():
    return r(-15, -28, 30, 56, '#fff', INK, 2, 6) + r(-10, -21, 20, 36, LIGHT, MUTED, 1, 2) + c(0, 21, 2.6, INK, INK, 0)


def i_watch():
    return (r(-8, -28, 16, 14, '#d9dfe6', INK, 1.6, 3) + r(-8, 14, 16, 14, '#d9dfe6', INK, 1.6, 3) +
            r(-15, -15, 30, 30, '#fff', INK, 2, 8) + r(-10, -10, 20, 20, LIGHT, MUTED, 1, 4) + t(0, 5, '12:05', 7, INK, 700, 'middle'))


def i_book():
    return (p('M-26 -20 Q-13 -26 0 -20 V24 Q-13 18 -26 24 Z', '#fff', INK, 2) + p('M26 -20 Q13 -26 0 -20 V24 Q13 18 26 24 Z', '#fff', INK, 2) +
            ''.join(ln(-21, -10 + k * 8, -5, -12 + k * 8, MUTED, 1.2) + ln(5, -12 + k * 8, 21, -10 + k * 8, MUTED, 1.2) for k in range(4)))


def i_screens():
    return (r(-30, -24, 38, 28, '#fff', INK, 2, 3) + r(-8, -12, 38, 28, '#fff', INK, 2, 3) + r(-4, -8, 30, 20, LIGHT, MUTED, 1, 2) +
            ln(4, 22, 18, 22, INK, 2) + ln(11, 16, 11, 22, INK, 2))


def i_person(col=BLUE, s=1.0):
    return f'<g transform="scale({s})">{c(0, -16, 9, col, col, 0)}{p("M-15 22 Q-15 -2 0 -2 Q15 -2 15 22 Z", col, col, 0)}</g>'


def i_laptop():
    return (r(-28, -22, 56, 36, '#fff', INK, 2, 3) + r(-23, -17, 46, 26, LIGHT, MUTED, 1, 2) + p('M-36 14 H36 L32 20 H-32 Z', '#d9dfe6', INK, 1.8) +
            c(0, -19.5, 1.6, INK, INK, 0))


def i_doc():
    return i_paper()


def i_camera():
    return (r(-22, -16, 34, 32, '#fff', INK, 2, 6) + p('M12 -8 L26 -16 V16 L12 8 Z', '#fff', INK, 2) + c(-5, 0, 7, LIGHT, INK, 1.5))


def i_mic():
    return (r(-8, -26, 16, 30, '#fff', INK, 2, 8) + p('M-15 -4 Q-15 14 0 14 Q15 14 15 -4', 'none', INK, 2) + ln(0, 14, 0, 24, INK, 2) + ln(-10, 24, 10, 24, INK, 2))


def i_cable():
    return (r(-12, -26, 24, 26, '#fff', INK, 2, 3) + r(-7, -6, 14, 8, '#d9dfe6', INK, 1.4, 1) +
            ''.join(ln(-6 + k * 4, -20, -6 + k * 4, -12, INK, 1.4) for k in range(4)) + p('M0 2 V12 Q0 24 14 24 H28', 'none', INK, 3))


def i_door():
    return (r(-20, -28, 40, 56, '#f7f1e8', INK, 2, 2) + r(-14, -22, 28, 20, 'none', MUTED, 1.2, 2) + r(-14, 2, 28, 20, 'none', MUTED, 1.2, 2) +
            c(12, 3, 2.5, INK, INK, 0))


def i_id():
    return (r(-30, -20, 60, 40, '#fff', INK, 2, 5) + c(-15, -3, 7, '#d9dfe6', MUTED, 1.2) + p('M-25 13 Q-25 4 -15 4 Q-5 4 -5 13', '#d9dfe6', MUTED, 1.2) +
            ln(2, -8, 22, -8, MUTED, 2) + ln(2, 0, 22, 0, MUTED, 2) + ln(2, 8, 16, 8, MUTED, 2))


def i_headphones():
    return (p('M-20 6 V-2 Q-20 -24 0 -24 Q20 -24 20 -2 V6', 'none', INK, 3) + r(-26, 0, 12, 20, '#d9dfe6', INK, 2, 4) + r(14, 0, 12, 20, '#d9dfe6', INK, 2, 4))


def i_monitor():
    return r(-30, -24, 60, 40, '#fff', INK, 2, 3) + r(-25, -19, 50, 30, LIGHT, MUTED, 1, 2) + ln(0, 16, 0, 24, INK, 2) + ln(-12, 24, 12, 24, INK, 2)


def i_bell():
    return (p('M-16 10 Q-14 -2 -14 -8 Q-14 -22 0 -22 Q14 -22 14 -8 Q14 -2 16 10 Z', '#fff', INK, 2) + ln(-20, 10, 20, 10, INK, 2) + c(0, 15, 4, INK, INK, 0) +
            p('M-24 -16 Q-28 -8 -24 0', 'none', NO, 2) + p('M24 -16 Q28 -8 24 0', 'none', NO, 2))


def wrapw(s, n):
    out, cur = [], ''
    for wd in s.split():
        if cur and len(cur + ' ' + wd) > n: out.append(cur); cur = wd
        else: cur = (cur + ' ' + wd).strip()
    out.append(cur); return out


def i_ringphone():
    return i_phone() + p('M-24 -16 Q-30 -6 -24 4', 'none', NO, 2.2) + p('M-30 -20 Q-38 -6 -30 8', 'none', NO, 2.2) + p('M24 -16 Q30 -6 24 4', 'none', NO, 2.2) + p('M30 -20 Q38 -6 30 8', 'none', NO, 2.2)


def place(x, y, g, s=1.0):
    return f'<g transform="translate({x} {y}) scale({s})">{g}</g>'


# ---------- figures ----------
F = {}


def fig_screen():
    W, H = 800, 500
    b = heading(W, 'The assessment screen: a typical layout', 'Illustration only, not the actual platform')
    b += r(20, 70, 760, 410, '#f7f9fb', LINE, 1.5, 10)
    b += f'<rect x="20" y="70" width="760" height="38" rx="10" fill="{NAVY}"/><rect x="20" y="96" width="760" height="12" fill="{NAVY}"/>'
    b += t(36, 95, 'OOW (Unlimited) digital assessment', 15, '#fff', 600)
    b += r(586, 78, 182, 24, '#fff', '#fff', 0, 5) + t(677, 95, 'Time remaining  74:12', 14, NAVY, 700, 'middle')
    # figure panel
    b += r(34, 120, 350, 270, '#fff', LINE, 1.5, 6)
    b += p('M44 380 Q90 300 70 250 Q60 200 120 170 Q170 150 190 128', 'none', '#7a9a6c', 2.5)
    b += p('M44 380 Q90 300 70 250 Q60 200 120 170 Q170 150 190 128 L44 128 Z', '#e9efe0', 'none', 0)
    b += p('M110 380 Q150 310 130 260 Q125 215 180 190 Q230 172 250 128', 'none', '#6f9fd8', 1.5, ' stroke-dasharray="5 4"')
    b += p('M150 360 L250 290 L330 200', 'none', '#d33', 2.5) + c(250, 290, 6, '#fff', '#d33', 2) + c(330, 200, 6, '#fff', '#d33', 2)
    b += t(272, 362, '18', 12, MUTED) + t(318, 310, '25', 12, MUTED) + t(205, 230, '9', 12, MUTED)
    b += r(338, 128, 38, 26, '#fff', LINE, 1.2, 4) + t(357, 146, '+', 18, INK, 700, 'middle')
    b += r(338, 158, 38, 26, '#fff', LINE, 1.2, 4) + t(357, 176, '−', 18, INK, 700, 'middle')
    # question panel
    b += r(398, 120, 368, 270, '#fff', LINE, 1.5, 6)
    b += t(414, 146, 'Question 5', 15, NAVY, 700)
    for k, wd in enumerate([330, 310, 220]):
        b += r(414, 160 + k * 16, wd, 8, '#dfe5ec', 'none', 0, 4)
    opts = ['A', 'B', 'C', 'D', 'E']
    for k, L in enumerate(opts):
        y = 222 + k * 32
        sel = k == 2
        b += r(414, y, 336, 26, '#eef3fb' if sel else '#fff', BLUE if sel else LINE, 1.4, 5)
        b += c(430, y + 13, 6.5, BLUE if sel else '#fff', BLUE if sel else MUTED, 1.4)
        b += t(446, y + 18, L, 13, INK, 700)
        if L == 'E': b += t(466, y + 18, 'None of the given options', 13, INK)
        else: b += r(466, y + 9, [190, 230, 160, 210][k], 8, '#dfe5ec', 'none', 0, 4)
    # navigator
    b += r(34, 402, 732, 64, '#fff', LINE, 1.5, 6)
    x0, bw, gap = 46, 17, 2.1
    for k in range(37):
        x = x0 + k * (bw + gap)
        lab = 'D' if k == 0 else str(k)
        ans = 0 <= k <= 5
        cur = k == 5
        b += r(x, 414, bw, 26, '#dbe7f5' if ans else '#fff', NAVY if cur else ('#7f9dbf' if ans else LINE), 2.4 if cur else 1, 3)
        b += t(x + bw / 2, 431, lab, 9 if k > 9 else 10, INK, 600, 'middle')
        if k == 3: b += c(x + bw - 3, 417, 3, FLAG, FLAG, 0)
    b += t(46, 457, 'D = declaration, then questions 1 to 36', 12, MUTED)
    # call-outs
    b += badge(64, 135, 1, ACC) + badge(744, 140, 2, ACC) + badge(750, 456, 3, ACC) + badge(570, 90, 4, ACC)
    return svg(W, H + 60, b + legend_row(W, H, [(1, 'Figure panel: enlarge and zoom'), (2, 'Question and options'), (3, 'Navigator'), (4, 'Time remaining')]),
               'Illustration of a typical assessment screen layout')


def legend_row(W, y, items):
    g = ''; x = 30
    for n, s in items:
        g += badge(x, y + 30, n, ACC) + t(x + 20, y + 35, s, 14, INK)
        x += 34 + len(s) * 7.3
    return g


F['S0-01'] = fig_screen


def fig_glance():
    W, H = 800, 330
    b = heading(W, 'The paper at a glance')
    tiles = [('36', 'questions', '1 mark each'), ('90', 'minutes', 'time shown on screen'), ('27', 'to pass', '27 of 36 = 75%')]
    for k, (big, small, sub) in enumerate(tiles):
        x = 24 + k * 256
        b += r(x, 56, 240, 100, LIGHT, 'none', 0, 10)
        b += t(x + 20, 122, big, 50, NAVY, 700) + t(x + 26 + len(big) * 28 + 10, 108, small, 18, NAVY, 600) + t(x + 26 + len(big) * 28 + 10, 130, sub, 14, MUTED)
    b += t(24, 196, 'Each square is one question. You need 27 marks; you can drop up to 9.', 15, INK)
    x0, s, g = 24, 17, 3
    for k in range(36):
        sec = k // 12
        x = x0 + k * (s + g) + sec * 12
        b += r(x, 212, s, s, OK if k < 27 else '#e4e9ef', 'none', 0, 3)
    for sec in range(3):
        xa = x0 + sec * (12 * (s + g) + 12)
        b += ln(xa, 240, xa + 12 * (s + g) - g, 240, MUTED, 1.2) + t(xa + (12 * (s + g) - g) / 2, 258, f'Section {sec + 1} (questions {sec * 12 + 1}–{sec * 12 + 12})', 13, MUTED, 400, 'middle')
    b += r(24, 282, 18, 18, OK, 'none', 0, 3) + t(50, 296, '27 correct answers needed to pass', 14)
    b += r(330, 282, 18, 18, '#e4e9ef', 'none', 0, 3) + t(356, 296, 'up to 9 can be wrong or unanswered', 14)
    b += t(24, 322, 'The squares only count marks: the 27 you need can come from any of the 36 questions.', 13, MUTED)
    return svg(W, H + 6, b, 'The paper at a glance: 36 questions, 90 minutes, 27 to pass')


F['S0-02'] = fig_glance


def ship(x, y, s=1.0):
    return place(x, y, p('M-22 0 L18 0 L26 -8 L-26 -8 Z', NAVY, NAVY, 1) + r(-12, -18, 16, 10, '#fff', NAVY, 1.5, 1) + ln(-4, -18, -4, -24, NAVY, 2), s)


def fig_voyage():
    W, H = 800, 320
    b = heading(W, 'The three sections follow a voyage')
    b += p('M24 230 Q60 210 70 170 Q76 130 60 90 L24 90 Z', '#e9efe0', '#7a9a6c', 2) + p('M776 230 Q740 210 730 170 Q724 130 740 90 L776 90 Z', '#e9efe0', '#7a9a6c', 2)
    b += t(30, 255, 'Departure port', 14, INK, 600) + t(770, 255, 'Arrival port', 14, INK, 600, 'end')
    cols = [('#dbe7f5', 'Section 1', 'Before the vessel sails', 'Questions 1–12'), (LIGHT, 'Section 2', 'During the voyage', 'Questions 13–24'), ('#e5f4ea', 'Section 3', 'Arrival in port', 'Questions 25–36')]
    for k, (fill, a, bb, cc) in enumerate(cols):
        x = 90 + k * 210
        b += r(x, 70, 200, 170, fill, 'none', 0, 10)
        b += t(x + 100, 98, a, 17, NAVY, 700, 'middle') + t(x + 100, 120, bb, 14, INK, 600, 'middle') + t(x + 100, 140, cc, 14, MUTED, 400, 'middle')
    b += p('M66 190 C200 210 300 160 400 180 S600 210 734 190', 'none', '#d33', 2.5, ' stroke-dasharray="8 6"')
    b += ship(98, 194, 0.9) + ship(400, 182, 0.9) + ship(702, 194, 0.9)
    b += r(90, 262, 620, 44, '#fff', LINE, 1.2, 8) + t(400, 290, 'Any topic, navigation or stability, can appear in any section.', 15, INK, 600, 'middle')
    return svg(W, H, b, 'The three sections of the paper follow a voyage from departure to arrival')


F['S0-03'] = fig_voyage


def fig_types():
    W, H = 800, 610
    b = heading(W, 'The nine question types', 'Every answer is given by selecting, dragging or clicking')
    names = ['Multiple choice', 'Multiple response', 'True/False set', 'Matching', 'Inline choice (drop-down)', 'Inline gap match', 'Drag and drop', 'Graphic gap match', 'Hotspot']
    acts = ['Select one', 'Select one or more', 'Select True or False', 'Select one per row', 'Select from each list', 'Drag words into gaps', 'Drag onto positions', 'Drag labels onto a figure', 'Click the object']
    kinds = ['Select', 'Select', 'Select', 'Select', 'Select', 'Drag', 'Drag', 'Drag', 'Click']
    def icon(k):
        g = ''
        if k == 0:
            for i in range(4): g += c(-40, -30 + i * 18, 6, BLUE if i == 1 else '#fff', BLUE if i == 1 else MUTED, 1.5) + r(-28, -34 + i * 18, 70 - (i % 2) * 18, 7, '#dfe5ec', 'none', 0, 3)
        elif k == 1:
            for i in range(4):
                on = i in (0, 2)
                g += r(-46, -36 + i * 18, 12, 12, BLUE if on else '#fff', BLUE if on else MUTED, 1.5, 2) + r(-28, -34 + i * 18, 70 - (i % 2) * 18, 7, '#dfe5ec', 'none', 0, 3)
                if on: g += p(f'M-43 {-30 + i * 18} L-40.5 {-27 + i * 18} L-36 {-33 + i * 18}', 'none', '#fff', 1.8)
        elif k == 2:
            for i in range(3):
                y = -32 + i * 22
                g += r(-50, y, 52, 7, '#dfe5ec', 'none', 0, 3)
                tsel = i != 1
                g += r(10, y - 6, 18, 18, BLUE if tsel else '#fff', BLUE if tsel else MUTED, 1.3, 3) + t(19, y + 7, 'T', 11, '#fff' if tsel else INK, 700, 'middle')
                g += r(32, y - 6, 18, 18, '#fff' if tsel else BLUE, MUTED if tsel else BLUE, 1.3, 3) + t(41, y + 7, 'F', 11, INK if tsel else '#fff', 700, 'middle')
        elif k == 3:
            for i in range(3):
                for j in range(3):
                    on = (i, j) in ((0, 1), (1, 0), (2, 2))
                    g += c(-10 + j * 24, -24 + i * 22, 6, BLUE if on else '#fff', BLUE if on else MUTED, 1.4)
                g += r(-52, -28 + i * 22, 28, 7, '#dfe5ec', 'none', 0, 3)
        elif k == 4:
            g += r(-52, -20, 30, 7, '#dfe5ec', 'none', 0, 3) + r(-16, -30, 58, 24, '#fff', BLUE, 1.5, 4) + t(-10, -13, 'falls', 12, INK) + p('M30 -21 L35 -15 L40 -21', 'none', INK, 1.5)
            g += r(-52, 14, 100, 7, '#dfe5ec', 'none', 0, 3)
        elif k == 5:
            g += r(-52, -24, 22, 7, '#dfe5ec', 'none', 0, 3) + r(-24, -34, 46, 22, '#fff', MUTED, 1.4, 4, ' stroke-dasharray="4 3"') + r(28, -24, 22, 7, '#dfe5ec', 'none', 0, 3)
            g += r(-30, 10, 52, 22, '#fff', BLUE, 1.5, 5) + t(-4, 26, 'spring', 12, INK, 400, 'middle') + arrow(0, 8, 0, -8, BLUE, 1.6)
        elif k == 6:
            g += p('M-50 20 L-44 -14 H44 L50 20 Z', '#fff', INK, 1.8) + ln(-55, -2, 55, -2, '#6f9fd8', 1.5)
            for i, (x, y) in enumerate([(-20, 8), (0, -22), (20, 8)]):
                g += c(x, y, 9, '#fff', MUTED, 1.4) + t(x, y + 4, str(i + 1), 10, INK, 700, 'middle')
            g += r(30, -40, 22, 20, BLUE, BLUE, 0, 4) + t(41, -26, 'G', 12, '#fff', 700, 'middle') + arrow(30, -26, 8, -24, BLUE, 1.4)
        elif k == 7:
            g += p('M-50 24 Q-20 -30 50 -20', 'none', INK, 2) + ln(-50, 24, 50, 24, INK, 1.5) + ln(-50, 24, -50, -36, INK, 1.5)
            g += r(-6, -38, 26, 16, '#fff', MUTED, 1.4, 3, ' stroke-dasharray="3 2"') + t(7, -26, '1', 10, MUTED, 700, 'middle')
            g += r(16, 0, 26, 16, '#fff', MUTED, 1.4, 3, ' stroke-dasharray="3 2"') + t(29, 12, '2', 10, MUTED, 700, 'middle')
            g += r(-44, -6, 34, 18, BLUE, BLUE, 0, 4) + t(-27, 7, 'GZ', 11, '#fff', 700, 'middle')
        elif k == 8:
            g += r(-52, -38, 104, 64, '#eef6fd', LINE, 1.2, 4) + p('M-52 26 Q-30 -10 -10 0 Q10 10 52 -16', 'none', '#7a9a6c', 2)
            g += c(-20, -18, 8, '#fff', MUTED, 1.4) + c(20, -22, 8, ACC, FLAG, 2) + p('M24 -16 L24 4 L29 -1 L33 7 L36 6 L32 -2 L38 -3 Z', '#fff', INK, 1.4)
        return g
    for k in range(9):
        col, row = k % 3, k // 3
        x, y = 24 + col * 256, 76 + row * 176
        b += r(x, y, 240, 162, '#fff', LINE, 1.5, 10)
        b += place(x + 120, y + 60, icon(k))
        b += t(x + 120, y + 124, names[k], 15, NAVY, 700, 'middle') + t(x + 120, y + 144, acts[k], 13, MUTED, 400, 'middle')
        kc = {'Select': BLUE, 'Drag': ACC, 'Click': OK}[kinds[k]]
        b += r(x + 10, y + 10, 52, 20, kc, 'none', 0, 10) + t(x + 36, y + 24, kinds[k], 11, '#fff' if kinds[k] != 'Drag' else INK, 700, 'middle')
    return svg(W, H, b, 'The nine question types and how each is answered')


F['S0-04'] = fig_types


def fig_allornothing():
    W, H = 800, 400
    b = heading(W, 'All-or-nothing marking: one example', 'Multiple response: select one or more alternatives. Here A, C and D are the correct ones.')
    rows = ['A', 'B', 'C', 'D', 'E']
    correct = {'A', 'C', 'D'}
    cands = [('Candidate 1', {'A', 'C', 'D'}, 1, 'All three correct, no wrong one'), ('Candidate 2', {'A', 'C'}, 0, 'Missed D'), ('Candidate 3', {'A', 'C', 'D', 'E'}, 0, 'Also selected E (wrong)')]
    x0, y0 = 40, 80
    b += r(x0, y0, 720, 36, LIGHT, 'none', 0, 6)
    b += t(x0 + 16, y0 + 24, 'Option', 14, NAVY, 700) + t(x0 + 110, y0 + 24, 'Correct?', 14, NAVY, 700)
    for j, (name, sel, mk, why) in enumerate(cands):
        b += t(x0 + 300 + j * 150, y0 + 24, name, 14, NAVY, 700, 'middle')
    for i, o in enumerate(rows):
        y = y0 + 46 + i * 36
        b += ln(x0, y + 30, x0 + 720, y + 30, '#e4e9ef', 1)
        b += t(x0 + 26, y + 20, o, 15, INK, 700, 'middle')
        b += (tick(x0 + 140, y + 15, 0.8) if o in correct else t(x0 + 140, y + 20, '—', 15, MUTED, 400, 'middle'))
        for j, (name, sel, mk, why) in enumerate(cands):
            cx = x0 + 300 + j * 150
            on = o in sel
            col = (OK if o in correct else NO) if on else MUTED
            b += r(cx - 9, y + 6, 18, 18, col if on else '#fff', col, 1.6, 3)
            if on: b += p(f'M{cx - 5} {y + 15} L{cx - 1.5} {y + 19} L{cx + 5} {y + 11}', 'none', '#fff', 2.2)
            if (o in correct) and not on: b += t(cx + 18, y + 20, 'missed', 12, NO, 600)
    y = y0 + 46 + 5 * 36 + 8
    b += t(x0 + 16, y + 26, 'Mark', 15, NAVY, 700)
    for j, (name, sel, mk, why) in enumerate(cands):
        cx = x0 + 300 + j * 150
        b += r(cx - 52, y + 6, 104, 30, OKBG if mk else NOBG, OK if mk else NO, 1.5, 15) + t(cx, y + 27, f'{mk} mark' + ('' if mk == 1 else 's'), 15, OK if mk else NO, 700, 'middle')
        b += t(cx, y + 56, why, 12, MUTED, 400, 'middle')
    return svg(W, H, b, 'All-or-nothing marking: only the candidate who selects every correct option and no wrong one scores the mark')


F['S0-05'] = fig_allornothing


def fig_actions():
    W, H = 800, 330
    b = heading(W, 'How you answer, and what the platform does not do')
    b += r(24, 56, 360, 260, OKBG, 'none', 0, 10) + t(44, 88, 'You answer by', 17, OK, 700)
    items = [('Selecting', 'an option, True/False, a grid or a list'), ('Dragging', 'a word or a label into place'), ('Clicking', 'an object in a figure')]
    for k, (a, s) in enumerate(items):
        y = 120 + k * 64
        b += tick(56, y + 6, 1) + t(80, y + 4, a, 16, INK, 700) + t(80, y + 24, s, 14, MUTED)
    b += r(416, 56, 360, 260, NOBG, 'none', 0, 10) + t(436, 88, 'There is no', 17, NO, 700)
    items = [('Drawing tool', 'nothing is drawn on screen'), ('GZ-curve or radar plotting', 'no plotting on screen'), ('Typing answers', 'no text or maths entry'), ('Answer checking', 'right or wrong is not shown in the formal exam')]
    for k, (a, s) in enumerate(items):
        y = 116 + k * 50
        b += cross(448, y + 6, 0.9) + t(472, y + 4, a, 16, INK, 700) + t(472, y + 23, s, 13, MUTED)
    return svg(W, H, b, 'You answer by selecting, dragging or clicking; there is no drawing, plotting or typing')


F['S0-06'] = fig_actions


def desk_pc(x, y, s=1.0):
    return place(x, y, r(-20, -32, 40, 28, '#fff', INK, 1.6, 3) + ln(0, -4, 0, 2, INK, 1.6) + p('M-34 2 H34 V10 H-34 Z', '#e8dcc8', '#a58b62', 1.2), s)


def fig_settings():
    W, H = 800, 360
    b = heading(W, 'Two ways to sit the same assessment')
    b += r(24, 56, 368, 240, LIGHT, 'none', 0, 10) + t(208, 84, 'In a college room', 17, NAVY, 700, 'middle')
    for i in range(2):
        for j in range(3):
            b += desk_pc(84 + j * 92, 140 + i * 72, 0.95) + place(84 + j * 92, 170 + i * 72, i_person(MUTED, 0.55))
    b += place(352, 196, i_person(ACC, 1.0)) + t(352, 236, 'Invigilator', 13, INK, 600, 'middle')
    b += t(208, 282, 'College computer · invigilator in the room', 14, MUTED, 400, 'middle')
    b += r(408, 56, 368, 240, ACCBG, 'none', 0, 10) + t(592, 84, 'At home, remotely proctored', 17, NAVY, 700, 'middle')
    
    b += place(520, 168, i_person(BLUE, 1.15)) + place(520, 206, i_laptop(), 1.2)
    b += p('M580 150 Q640 110 690 130', 'none', MUTED, 2, ' stroke-dasharray="5 4"')
    b += place(720, 150, r(-30, -22, 60, 44, '#fff', INK, 1.8, 6) + c(0, -6, 7, BLUE, BLUE, 0) + p('M-12 14 Q-12 2 0 2 Q12 2 12 14 Z', BLUE, BLUE, 0)) + t(720, 196, 'Remote proctor', 13, INK, 600, 'middle')
    b += t(592, 282, 'Your computer · webcam and microphone', 14, MUTED, 400, 'middle')
    b += r(24, 308, 752, 40, '#fff', NAVY, 1.5, 8) + t(400, 334, 'Same format, same 90-minute timer, same question types, same marking', 15, NAVY, 700, 'middle')
    return svg(W, H, b, 'The assessment can be sat in a college room with an invigilator or at home with a remote proctor')


F['S0-07'] = fig_settings


def fig_sequence():
    W, H = 800, 380
    b = heading(W, 'The sequence on the day')
    steps = [('Integrity check', 'no other program or screen open'), ('Log in', 'with the details you were given'), ('Confirm your name', 'shown on screen after log-in'),
             ('Wait 5–10 minutes', 'while everyone logs in'), ('Start', 'the 90-minute timer runs on screen'), ('Position 1: declaration', 'then questions 1 to 36'),
             ('When time runs out', 'answers accepted automatically')]
    pos = [(24 + k * 192, 64) for k in range(4)] + [(120 + k * 192, 214) for k in range(3)]
    for k, ((a, s), (x, y)) in enumerate(zip(steps, pos)):
        last = k == 6
        b += r(x, y, 176, 110, NAVY if last else LIGHT, 'none', 0, 10)
        b += badge(x + 24, y + 26, k + 1, ACC)
        hl = wrapw(a, 15)
        b += t(x + 44, y + 31, hl[0], 15, '#fff' if last else NAVY, 700)
        if len(hl) > 1: b += t(x + 14, y + 52, ' '.join(hl[1:]), 15, '#fff' if last else NAVY, 700)
        words, lines, cur = s.split(), [], ''
        for wd in words:
            if len(cur + ' ' + wd) > 22: lines.append(cur); cur = wd
            else: cur = (cur + ' ' + wd).strip()
        lines.append(cur)
        b += tl(x + 14, y + (76 if len(hl) > 1 else 60), lines, 13, '#dbe7f5' if last else MUTED)
        if k in (0, 1, 2): b += arrow(x + 178, y + 55, x + 190, y + 55, MUTED, 2)
        if k in (4, 5): b += arrow(x + 178, y + 55, x + 190, y + 55, MUTED, 2)
    b += p('M700 176 V194 H208 V210', 'none', MUTED, 2) + p('M203 203 L208 212 L213 203', MUTED, MUTED, 1)
    b += t(400, 360, 'There is no save step: everything entered is kept.', 14, MUTED, 400, 'middle')
    return svg(W, H, b, 'The sequence on the assessment day, from the integrity check to automatic acceptance at 90 minutes')


F['S0-08'] = fig_sequence


def fig_items():
    W, H = 800, 360
    b = heading(W, 'What you may and may not have')
    b += r(24, 56, 280, 290, OKBG, 'none', 0, 10) + t(44, 86, 'Allowed', 17, OK, 700)
    al = [(i_calc(), 'Non-programmable calculator'), (i_ruler(), 'Ruler'), (i_paper(), 'Scrap paper / login sheet')]
    for k, (g, s) in enumerate(al):
        y = 132 + k * 74
        ls = wrapw(s, 18)
        b += place(70, y, g, 0.85) + tl(110, y + 5 - (len(ls) - 1) * 9, ls, 14, INK, 600, lh=18) + tick(280, y - 18, 0.7)
    b += r(320, 56, 456, 290, NOBG, 'none', 0, 10) + t(340, 86, 'Not allowed', 17, NO, 700)
    na = [(i_calc(True), 'Programmable calculator'), (i_phone(), 'Phone at your desk'), (i_watch(), 'Smart watch'), (i_book(), 'Notes, books, printed material'),
          (i_screens(), 'Other programs, websites or screens'), (place(-10, 0, i_person(MUTED, 0.8)) + place(14, 2, i_person(BLUE, 0.8)), 'Help from anyone else')]
    for k, (g, s) in enumerate(na):
        col, row = k % 2, k // 2
        x, y = 360 + col * 216, 132 + row * 74
        b += place(x, y, g, 0.75) + cross(x + 18, y - 18, 0.6) + tl(x + 34, y, [s] if len(s) < 18 else [s[:s.rfind(' ', 0, 19)], s[s.rfind(' ', 0, 19) + 1:]], 13, INK, 600)
    return svg(W, H, b, 'Allowed: non-programmable calculator, ruler, scrap paper. Not allowed: programmable calculator, phone, smart watch, notes, other programs, help')


F['S0-09'] = fig_items


def fig_navigator():
    W, H = 960, 300
    b = heading(W, 'The navigator: 37 positions', 'Illustration only. D is the declaration (position 1), then questions 1 to 36')
    x0, bw, gap = 24, 22, 3.25
    answered = set(range(0, 15)) - {9}
    flagged = {6, 13}
    for k in range(37):
        x = x0 + k * (bw + gap)
        lab = 'D' if k == 0 else str(k)
        ans = k in answered; cur = k == 15
        b += r(x, 80, bw, 34, '#dbe7f5' if ans else '#fff', NAVY if cur else ('#7f9dbf' if ans else LINE), 2.6 if cur else 1.2, 3)
        b += t(x + bw / 2, 102, lab, 11, INK, 600, 'middle')
        if k in flagged: b += c(x + bw - 4, 84, 3.5, FLAG, FLAG, 0)
    for sec in range(3):
        xa = x0 + (1 + sec * 12) * (bw + gap); xb = xa + 12 * (bw + gap) - gap
        b += ln(xa, 124, xb, 124, MUTED, 1.2) + t((xa + xb) / 2, 142, f'Section {sec + 1}', 13, MUTED, 600, 'middle')
    leg = [('#dbe7f5', '#7f9dbf', 1.2, False, 'Answered'), ('#fff', LINE, 1.2, False, 'Not answered'), ('#dbe7f5', '#7f9dbf', 1.2, True, 'Flagged to come back to'), ('#fff', NAVY, 2.6, False, 'The question on screen')]
    for k, (f, s, sw, fl, txt) in enumerate(leg):
        x = 24 + k * 230
        b += r(x, 170, 28, 34, f, s, sw, 3) + (c(x + 23, 175, 4, FLAG, FLAG, 0) if fl else '') + t(x + 40, 192, txt, 14, INK)
    b += r(24, 226, 912, 56, LIGHT, 'none', 0, 8)
    b += tl(40, 250, ['Here question 9 was skipped: use the navigator to find any question not marked as answered.', 'In the formal assessment the navigator does not show which answers are right.'], 14, INK)
    return svg(W, H, b, 'The navigator shows the declaration and 36 questions, marking those answered and those flagged')


F['S0-10'] = fig_navigator


def fig_supervision():
    W, H = 800, 300
    b = heading(W, 'How the assessment is supervised')
    b += r(24, 64, 200, 150, LIGHT, 'none', 0, 10) + place(124, 120, i_laptop()) + tick(160, 100, 0.8)
    b += tl(124, 170, ['Integrity software', 'checks the computer'], 14, NAVY, 700, 'middle') + t(124, 204, 'and blocks other programs', 12, MUTED, 400, 'middle')
    b += arrow(230, 140, 274, 110, MUTED) + arrow(230, 150, 274, 188, MUTED)
    b += r(282, 60, 494, 90, '#dbe7f5', 'none', 0, 10) + place(330, 108, i_person(ACC, 1.0))
    b += t(370, 92, 'In a college room', 16, NAVY, 700) + tl(370, 116, ['An invigilator in the room starts the assessment', 'and supervises it throughout.'], 14, INK)
    b += r(282, 160, 494, 90, ACCBG, 'none', 0, 10) + place(330, 205, i_camera(), 0.9)
    b += t(370, 192, 'At home', 16, NAVY, 700) + tl(370, 216, ['A remote proctor supervises through your webcam', 'and microphone; the session may be recorded.'], 14, INK)
    b += t(400, 284, 'In both settings the declaration you accept at position 1 applies.', 14, MUTED, 400, 'middle')
    return svg(W, H, b, 'Integrity software checks the computer, then an invigilator or a remote proctor supervises the assessment')


F['S0-11'] = fig_supervision


def fig_college_desk():
    W, H = 800, 380
    b = heading(W, 'In a college room: your desk', 'Only these on the desk; the phone goes where you are told, switched to silent')
    b += r(40, 70, 480, 290, '#efe4d2', '#a58b62', 2, 12)
    b += place(280, 130, r(-80, -40, 160, 64, '#fff', INK, 2, 4) + r(-72, -33, 144, 50, LIGHT, MUTED, 1, 2) + t(0, -2, 'Assessment', 13, NAVY, 700, 'middle') + t(0, 14, 'on screen', 12, MUTED, 400, 'middle'))
    b += place(400, 212, r(-11, -16, 22, 32, '#fff', INK, 1.6, 11) + ln(0, -16, 0, -4, INK, 1.2))
    b += place(280, 210, r(-90, -12, 180, 24, '#fff', INK, 1.6, 4) + ''.join(r(-84 + k * 15, -7, 11, 6, '#e4e9ef', 'none', 0, 1) for k in range(12)))
    b += place(120, 270, i_calc(), 0.9) + tick(150, 238, 0.65) + place(270, 300, i_ruler(), 1.2) + tick(318, 280, 0.65) + place(430, 280, i_paper(), 0.95) + tick(460, 246, 0.65)
    b += tl(120, 326, ['Non-programmable', 'calculator'], 12, INK, 600, 'middle', 15) + t(270, 330, 'Ruler', 12, INK, 600, 'middle') + t(430, 330, 'Scrap paper', 12, INK, 600, 'middle')
    b += r(550, 70, 226, 290, NOBG, 'none', 0, 10) + t(663, 98, 'Not on the desk', 15, NO, 700, 'middle')
    for k, (g, s) in enumerate([(i_phone(), 'Phone'), (i_watch(), 'Smart watch'), (i_book(), 'Notes or books')]):
        y = 146 + k * 74
        b += place(600, y, g, 0.75) + cross(620, y - 20, 0.6) + t(640, y + 5, s, 14, INK, 600)
    return svg(W, H, b, 'In a college room only the calculator, ruler and scrap paper are on the desk')


F['S0-12'] = fig_college_desk


def fig_before():
    W, H = 800, 400
    b = heading(W, 'At home: get ready before the day')
    tiles = [(i_doc(), 'Read your joining', 'instructions in full'), (i_laptop(), 'Install the integrity software', 'and run the system check'), (i_camera(), 'Test webcam and', 'microphone'),
             (i_cable(), 'Stable internet:', 'a cable if you can'), (i_door(), 'A quiet, private room', 'for the whole 90 minutes'), (i_id(), 'The photo ID named', 'in your instructions')]
    for k, (g, a, s) in enumerate(tiles):
        col, row = k % 3, k // 3
        x, y = 24 + col * 256, 56 + row * 150
        b += r(x, y, 240, 136, LIGHT, 'none', 0, 10) + place(x + 46, y + 70, g, 0.85) + tick(x + 218, y + 22, 0.7)
        ls = wrapw(a + ' ' + s, 17)
        b += tl(x + 92, y + 72 - (len(ls) - 1) * 9, ls, 14, NAVY, 600, lh=18)
    b += r(24, 360, 752, 30, NOBG, 'none', 0, 8) + cross(44, 375, 0.6) + t(62, 380, 'Not on a tablet or phone, and not set up on the morning of the assessment.', 14, NO, 600)
    return svg(W, H, b, 'Before the day: joining instructions, software check, webcam and microphone, stable internet, a private room and photo ID')


F['S0-13'] = fig_before


def fig_room():
    W, H = 800, 420
    b = heading(W, 'At home on the day: set up the room', 'Side view')
    b += ln(30, 340, 520, 340, INK, 2)
    b += r(250, 250, 250, 12, '#c9a978', '#8c6d41', 1.5, 2) + ln(268, 262, 268, 340, '#8c6d41', 4) + ln(482, 262, 482, 340, '#8c6d41', 4)
    b += place(420, 226, p('M-40 24 H40 L36 18 H-36 Z', '#d9dfe6', INK, 1.6) + r(-34, -40, 68, 58, '#fff', INK, 2, 3) + c(0, -36, 2.4, INK, INK, 0))
    b += p('M418 190 L210 140 L210 210 Z', '#fde3c8', 'none', 0, ' opacity="0.85"')
    b += r(160, 262, 80, 10, '#8c6d41', 'none', 0, 2) + ln(170, 272, 170, 340, '#8c6d41', 4) + ln(232, 272, 232, 340, '#8c6d41', 4) + ln(166, 262, 166, 180, '#8c6d41', 5)
    b += place(210, 222, c(0, -50, 15, BLUE, BLUE, 0) + p('M-30 40 Q-30 -28 -2 -28 Q20 -28 26 0 L70 24 L66 34 L20 18 L20 40 Z', BLUE, BLUE, 0) + p('M-8 40 H60 L62 118 H50 L46 50 H-8 Z', '#35557d', 'none', 0))
    b += place(320, 246, i_calc(), 0.4) + place(355, 246, r(-10, -3, 20, 6, '#fde9c9', INK, 1, 1))
    b += p('M460 248 Q500 300 470 330 H510', 'none', INK, 2) + r(506, 322, 18, 16, '#fff', INK, 1.5, 2) + t(486, 360, 'Plugged in', 12, INK, 600, 'middle')
    b += place(470, 120, c(0, 0, 16, '#fff3c4', '#d7a500', 2) + ''.join(ln(0, 0, 0, 0) for _ in range(1))) + t(470, 92, 'Light in front of you', 12, INK, 600, 'middle')
    b += tick(500, 108, 0.6)
    b += r(46, 120, 70, 110, '#dff0fb', INK, 2, 3) + ln(81, 120, 81, 230, INK, 1.5) + ln(46, 175, 116, 175, INK, 1.5) + cross(110, 126, 0.6)
    b += tl(81, 250, ['No bright window', 'behind you'], 12, NO, 600, 'middle')
    b += t(300, 380, 'Keep your face in the webcam view', 13, INK, 600, 'middle') + t(318, 158, 'webcam view', 12, WARN, 600, 'middle')
    b += r(548, 56, 228, 350, LIGHT, 'none', 0, 10) + t(662, 84, 'Check', 16, NAVY, 700, 'middle')
    rows = [(True, 'Only on the desk:'), (None, 'non-programmable'), (None, 'calculator, ruler, scrap paper'), (True, 'Plugged in to power;'), (None, 'sleep and updates off'), (True, 'Other programs closed'),
            (False, 'Second monitor'), (False, 'Headphones, earphones'), (False, 'Smart watch'), (False, 'Phone within reach')]
    y = 112
    for st, s in rows:
        if st is True: b += tick(572, y - 5, 0.6)
        elif st is False: b += cross(572, y - 5, 0.6)
        b += t(590, y, s, 13, INK, 600 if st is not None else 400)
        y += 18 if (rows.index((st, s)) + 1 < len(rows) and rows[rows.index((st, s)) + 1][0] is None) else 34
    return svg(W, H, b, 'At home: face the webcam with the light in front, desk clear, computer plugged in, no second monitor, headphones, smart watch or phone within reach')


F['S0-14'] = fig_room


def fig_risks():
    W, H = 800, 270
    b = heading(W, 'What can end your attempt')
    cards = [(i_ringphone(), 'A ringing phone', 'can lead to disqualification'), (place(-12, 0, i_person(MUTED, 0.8)) + place(14, 2, i_person(BLUE, 0.8)), 'Help from anyone', 'or, at home, another person in the room'),
             (i_book(), 'Notes or devices', 'anything the declaration rules out'), (i_screens(), 'Other programs', 'or a second screen'), (i_camera(), 'Off camera', 'leaving the view, or a voice off camera')]
    for k, (g, a, s) in enumerate(cards):
        x = 24 + k * 152
        b += r(x, 60, 140, 190, NOBG, 'none', 0, 10) + place(x + 70, 116, g, 0.9) + cross(x + 116, 78, 0.6)
        b += t(x + 70, 182, a, 14, NO, 700, 'middle')
        b += tl(x + 70, 204, wrapw(s, 20), 12, INK, 400, 'middle', 16)
    return svg(W, H, b, 'A ringing phone, help from anyone, notes or devices, other programs, or leaving the camera view can end the attempt')


F['S0-15'] = fig_risks


def fig_pace():
    W, H = 800, 300
    b = heading(W, 'Your pace', '90 minutes ÷ 36 questions = 2½ minutes a question on average')
    x0, scale = 170, 180  # px per minute
    for m in range(4):
        x = x0 + m * scale
        b += ln(x, 80, x, 240, '#e4e9ef', 1) + t(x, 262, f'{m} min', 13, MUTED, 400, 'middle')
    b += t(x0 - 12, 122, 'A calculation', 14, INK, 700, 'end')
    segs = [(1, NAVY, 'Read', '≈ 1 min'), (0.5, ACC, 'Think', '≈ 30 s'), (1, BLUE, 'Calculate', '≈ 1 min')]
    x = x0
    for dur, col, a, s in segs:
        wpx = dur * scale
        b += r(x, 100, wpx - 3, 34, col, 'none', 0, 5) + t(x + (wpx - 3) / 2, 122, a, 14, '#fff' if col != ACC else INK, 700, 'middle') + t(x + (wpx - 3) / 2, 154, s, 13, MUTED, 400, 'middle')
        x += wpx
    b += t(x0 - 12, 200, 'A quick reading', 14, INK, 700, 'end') + t(x0 - 12, 216, 'question', 14, INK, 700, 'end')
    b += r(x0, 186, 0.9 * scale, 34, '#dbe7f5', 'none', 0, 5) + t(x0 + 8, 208, 'well under 2 min', 13, NAVY, 700) + t(x0, 238, 'e.g. reading a spring tide from a moon symbol', 13, MUTED)
    xa = x0 + 2.5 * scale
    b += ln(xa, 84, xa, 244, OK, 2.5, ' stroke-dasharray="6 4"') + t(xa, 78, 'average available: 2½ min', 13, OK, 700, 'middle')
    b += t(24, 290, 'Calculations take longer than reading questions. Candidates who passed finished 2 to 5 minutes early.', 14, INK)
    return svg(W, H, b, 'Time per question: about 1 minute to read, 30 seconds to think and 1 minute to calculate; quick questions take less')


F['S0-16'] = fig_pace


def fig_checkpoints():
    W, H = 800, 290
    b = heading(W, 'Checkpoints for the 90 minutes', 'Suggested pacing, not an MCA rule')
    x0, x1 = 40, 760
    X = lambda m: x0 + (x1 - x0) * m / 90
    fills = ['#dbe7f5', LIGHT, '#e5f4ea']
    for s in range(3):
        b += r(X(s * 30), 92, X(30) - X(0) - 2, 40, fills[s], 'none', 0, 6) + t((X(s * 30) + X(s * 30 + 30)) / 2, 117, f'Section {s + 1}: questions {s * 12 + 1}–{s * 12 + 12}', 14, NAVY, 700, 'middle')
    b += ln(x0, 150, x1, 150, INK, 2)
    for m in range(0, 91, 10):
        b += ln(X(m), 146, X(m), 154, INK, 1.5) + t(X(m), 172, str(m), 12, MUTED, 400, 'middle')
    b += t(x0, 188, 'minutes from the start', 12, MUTED, 400, 'start')
    b += r(X(85), 140, X(88) - X(85), 20, ACC, 'none', 0, 3)
    marks = [(30, 'By 30 min', 'question 12'), (60, 'By 60 min', 'question 24'), (86.5, 'By 85–88 min', 'question 36, then check')]
    for m, a, s in marks:
        b += c(X(m), 150, 7, NAVY, '#fff', 2) + ln(X(m), 182, X(m), 204, NAVY, 1.5)
        anc = 'end' if m > 80 else 'middle'
        xx = X(m) + (8 if anc == 'end' else 0)
        b += t(xx, 222, a, 14, NAVY, 700, anc) + t(xx, 240, s, 13, INK, 400, anc)
    b += t(40, 278, 'When the 90 minutes are up, your answers are accepted automatically. Answer every question as you reach it.', 13, MUTED)
    return svg(W, H, b, 'Checkpoints: question 12 by 30 minutes, question 24 by 60 minutes, question 36 by 85 to 88 minutes')


F['S0-17'] = fig_checkpoints

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for k, f in F.items():
        open(os.path.join(out, k + '.svg'), 'w', encoding='utf8').write(f())
    print('wrote', len(F), 'figures to', out)
