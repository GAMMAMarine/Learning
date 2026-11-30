"""Section 8 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s8_figures.py <out dir>
Worked-example screens get method figures without the worked numbers; check() asserts every number shown."""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *
from s6_figures import tiles, flows, notebar, nbh, dash, svg, tilecol

FIGS = {}


def fig(screen, fid, caption, alt):
    def deco(fn):
        FIGS[screen] = (fid, fn, caption, alt); return fn
    return deco


def T(screen, fid, cap, alt, title, sub, items, cols=2, note=None):
    @fig(screen, fid, cap, alt)
    def f():
        g, yb = tiles(title, sub, items, cols, note=note); return svg(W, yb + 10, g, title)


def F(screen, fid, cap, alt, title, sub, steps, note=None):
    @fig(screen, fid, cap, alt)
    def f():
        g, yb = flows(title, sub, steps, note); return svg(W, yb + 10, g, title)


def check():
    for a, v in ((10, 0.17), (30, 0.50), (60, 0.87), (90, 1.00)):
        assert round(math.sin(math.radians(a)), 2) == v                     # 8e.3 x sin θ
    assert round(1.025 / 0.900, 2) == 1.14 and 2 ** 3 == 8                  # 8i.5
    assert [round(1 / n ** 2, 3) for n in (1, 2, 3)] == [1.0, 0.25, 0.111]  # 8i.3 fractions


def section(cx, ky, half=110, depth=150, theta=0.0):
    """box-shaped midship section heeled by theta (deg, + = to starboard, drawn to the right). returns svg and a to-world fn"""
    a = math.radians(theta)
    def wpt(x, y):  # ship coords (x across, + starboard; y up from K) -> svg
        X = x * math.cos(a) + y * math.sin(a); Y = -x * math.sin(a) + y * math.cos(a)
        return cx + X, ky - Y
    pts = [wpt(-half, 0), wpt(half, 0), wpt(half, depth), wpt(-half, depth)]
    g = '<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f'" fill="#c7cfda" stroke="{NAVY}" stroke-width="2"/>'
    (x1, y1), (x2, y2) = wpt(0, -10), wpt(0, depth + 20)
    g += ln(x1, y1, x2, y2, MUTED, 1.2, ' stroke-dasharray="5 4"')
    return g, wpt


def pt(x, y, s, col=INK, dx=10, dy=4, anchor='start'):
    return c(x, y, 4.5, col, '#fff', 1.4) + t(x + dx, y + dy, s, 13, col, 700, anchor)


# ------------------------------------------------------------------ 8-intro
@fig('8-intro.2', 'S8-T01', 'One idea underneath everything: where G is compared with M, and the two forces, weight down through G and buoyancy up through B. On watch it changes whenever cargo, ballast or fuel moves.',
     'Left: an upright midship section with K, B, G and M on the centreline, the weight acting down through G and the buoyancy up through B, in the same vertical line. Right: three watch situations that move G, a heavy lift with the ship’s own crane, de-ballasting a double bottom, and water lying on deck after fire fighting.')
def f01():
    g = head('Transverse stability: one idea underneath', 'Where is G, compared with M?')
    s, w = section(150, 300, 100, 160)
    g += s
    K, B, G, M = w(0, 0), w(0, 36), w(0, 104), w(0, 136)
    g += r(50, 300 - 100, 200, 100, SEA, 'none', 0, 0, ' fill-opacity="0.45"')
    g += pt(*K, 'K', NAVY) + pt(*B, 'B', BLUE) + pt(*G, 'G', NO) + pt(*M, 'M', OK)
    g += arrow(G[0], G[1] + 5, G[0], G[1] + 28, NO, 2.6) + t(G[0] - 10, G[1] + 22, 'weight', 12, NO, 700, 'end')
    g += arrow(B[0], B[1] - 5, B[0], B[1] - 22, BLUE, 2.6) + t(B[0] - 10, B[1] - 8, 'buoyancy', 12, BLUE, 700, 'end')
    g += t(330, 72, 'On watch, these move G:', 13, NAVY, 700)
    gg, yb = tilecol(330, 84, 250, [('Heavy lift', 'With the ship’s own crane'), ('De-ballasting', 'A double bottom emptied'), ('Water on deck', 'After fire fighting')])
    g += gg
    return svg(W, 320, g, 'One idea')


@fig('8-intro.3', 'S8-T02', 'The nine outcomes of Section 8, one lesson each, in syllabus order.',
     'A three-by-three grid: 8a moment of statical stability; 8b stable, neutral and unstable equilibrium; 8c angle of loll; 8d the curve of statical stability; 8e stiff and tender ships; 8f final KG, GM and list; 8g list or loll correction; 8h free surface effect; 8i density and subdivision.')
def f02():
    g, yb = tiles('Nine outcomes, one lesson each', None, [('8a', 'Moment of statical stability'), ('8b', 'Stable, neutral, unstable'), ('8c', 'The angle of loll'),
                                                            ('8d', 'The GZ curve'), ('8e', 'Stiff and tender'), ('8f', 'Final KG, GM and list'),
                                                            ('8g', 'List or loll: correction'), ('8h', 'Free surface effect'), ('8i', 'Density and subdivision')], 3)
    return svg(W, yb + 10, g, 'Nine outcomes')


@fig('8-intro.4', 'S8-T03', 'Two drag-and-drop items you can prepare completely, and where the calculation marks go: direction, the divisor and the side.',
     'Two tiles for the standard drag-and-drop items: the equilibrium diagram with K, B, G, M and the two forces; the labelled curve of statical stability. Below, three crosses for the common slips: G moved the wrong way; the initial displacement used where the final one is wanted; a list reported on the wrong side.')
def f03():
    g = head('How Section 8 is examined', 'Drag and drop at almost every sitting')
    g += r(20, 84, 270, 120, LIGHT, 'none', 0, 10) + t(36, 108, 'Equilibrium diagram', 14, NAVY, 700) + t(36, 128, 'K, B, G, M and the two forces', 12.5, INK)
    for k, s in enumerate('KBGM'):
        g += c(80 + k * 50, 168, 14, '#fff', NAVY, 1.6) + t(80 + k * 50, 173, s, 13, NAVY, 700, 'middle')
    g += r(310, 84, 270, 120, LIGHT, 'none', 0, 10) + t(326, 108, 'Label the GZ curve', 14, NAVY, 700) + t(326, 128, 'GM, max GZ, angles', 12.5, INK)
    g += p('M 336 190 C 380 150 430 140 470 150 S 540 180 560 190', 'none', BLUE, 2.4) + ln(336, 190, 566, 190, INK, 1.2)
    ck, yy = checklist(36, 236, [(False, 'G moved the WRONG WAY'), (False, 'The INITIAL displacement where the FINAL one is wanted'), (False, 'A list reported on the WRONG SIDE')], 540, 28, 13.5)
    return svg(W, yy + 4, g + ck, 'How examined')


@fig('8-intro.9', 'S8-T04', 'Heights on the centreline, all from K: KM = KB + BM, and GM = KM − KG. B and M belong to the shape; G belongs to the weight. Values omitted.',
     'A vertical scale on the centreline with K at the bottom, then B, G and M. Brackets show KB and BM making up KM, KG from K to G, and GM from G to M. Two tags: B and M belong to the shape; G belongs to the weight.')
def f04():
    g = head('KM and GM', 'Values omitted: the relationships')
    x = 200
    K, B, G, M = 300, 220, 150, 100
    g += ln(x, K, x, M - 20, MUTED, 1.4, ' stroke-dasharray="5 4"')
    for y, s, col in ((K, 'K', NAVY), (B, 'B', BLUE), (G, 'G', NO), (M, 'M', OK)):
        g += c(x, y, 5, col, '#fff', 1.4) + t(x - 14, y + 5, s, 15, col, 700, 'end')
    def br(xx, y1, y2, s, col):
        return p(f'M{xx} {y1} l 8 0 l 0 {y2 - y1} l -8 0', 'none', col, 1.6) + t(xx + 14, (y1 + y2) / 2 + 4, s, 13, col, 700)
    g += br(220, B, K, 'KB', BLUE) + br(220, M, B, 'BM', BLUE) + br(280, M, K, 'KM = KB + BM', OK) + br(110 - 8, G, K, '', NO) + t(96, (G + K) / 2 + 4, 'KG', 13, NO, 700, 'end')
    g += dash(x, M, 400, M, MUTED, 1) + dash(x, G, 400, G, MUTED, 1) + br(400, M, G, 'GM = KM − KG', NAVY)
    g += r(380, 220, 200, 34, '#dbe7f5', 'none', 0, 8) + t(390, 242, 'B, M: the SHAPE', 13, BLUE, 700) + r(380, 262, 200, 34, NOBG, 'none', 0, 8) + t(390, 284, 'G: the WEIGHT', 13, NO, 700)
    return svg(W, 320, g, 'KM and GM')


# ------------------------------------------------------------------ 8a
@fig('8a.3', 'S8-T05', 'MSS = Δ × GZ, and nothing else: the curve already allows for the angle. Ask which two numbers the formula needs before touching the calculator. Try the numbers first.',
     'A formula card, MSS = displacement × GZ, with two ticks for the displacement and the lever read from the curve. Three crosses for data in the stem only to be left out: the draught, KM, and multiplying again by the sine of the angle.')
def f05():
    g = head('A lever read from the curve: the method', 'Try the numbers on the screen first')
    g += r(20, 80, 560, 56, NAVY, 'none', 0, 10) + t(300, 115, 'MSS (tonne-metres) = Δ × GZ', 17, '#fff', 700, 'middle')
    a, _ = checklist(36, 172, [(True, 'Δ, the displacement'), (True, 'GZ, read from the curve at the angle')], 250, 32, 13.5)
    b, _ = checklist(316, 172, [(False, 'The draught'), (False, 'KM'), (False, '× sin θ again: the curve allows for it')], 260, 32, 13.5)
    return svg(W, 270, g + a + b, 'MSS method')


@fig('8a.6', 'S8-T06', 'At a small angle, GZ = GM × sin θ, valid to about 10° only. The slips the options are built on: the wrong function, or no function at all. Try the numbers first.',
     'A check list: the sine, ticked; tangent, cosine and no function at all, crossed; calculator in degrees, ticked. A note: the small-angle formula holds to about 10° only, not at 30°.')
def f06():
    g = head('A moment at a small angle: the method', 'Try the numbers on the screen first')
    g += r(20, 80, 560, 56, NAVY, 'none', 0, 10) + t(300, 115, 'GZ = GM × sin θ  →  MSS = Δ × GZ', 16, '#fff', 700, 'middle')
    a, _ = checklist(36, 172, [(True, 'SINE of the angle'), (True, 'Calculator in DEGREES')], 250, 32, 13.5)
    b, _ = checklist(316, 172, [(False, 'tan θ'), (False, 'cos θ'), (False, 'No sine at all')], 260, 32, 13.5)
    s_ = 'Small angles only: to about 10°. At 30° the formula does not hold.'
    g += notebar(272, 'warn', s_)
    return svg(W, 272 + nbh(s_) + 10, g + a + b, 'Small-angle method')


# ------------------------------------------------------------------ 8c
@fig('8c.3', 'S8-T07', 'A loll: caused by a negative GM, recognised by a sluggish roll that may flop from side to side, and on the curve by a negative slope at the origin. Curve shape illustrative.',
     'Left: three tiles, cause, a negative GM from weight high, slack tanks, or ice or water on deck; behaviour, lolls to one side, may flop to the other, sluggish roll; on watch, call the master and do not move weight across the ship. Right: a small GZ curve leaving the origin with a negative slope and crossing the axis at the angle of loll.')
def f07():
    g = head('The angle of loll: cause, behaviour, curve')
    gg, yb = tilecol(20, 60, 280, [('Cause', 'Negative GM: weight high, slack tanks, ice or water on deck'), ('Behaviour', 'Lolls to one side; may flop to the other; sluggish roll'),
                                   ('On watch', 'Call the master; do not move weight across the ship')])
    g += gg
    x0, y0 = 330, 220
    g += ln(x0, y0, 580, y0, INK, 1.4) + ln(x0, 80, x0, 280, INK, 1.4) + t(578, y0 + 18, 'θ', 13, MUTED, 700, 'end') + t(x0 - 6, 86, 'GZ', 12, MUTED, 700, 'end')
    g += p(f'M {x0} {y0} C {x0 + 20} {y0 + 24} {x0 + 40} {y0 + 20} {x0 + 60} {y0} C {x0 + 100} {y0 - 70} {x0 + 170} {y0 - 90} {x0 + 240} {y0 - 10}', 'none', BLUE, 2.6)
    g += c(x0 + 60, y0, 5, ACC, '#fff', 1.5) + t(x0 + 60, y0 + 30, 'angle of loll', 12, WARN, 700, 'middle') + t(x0 + 26, y0 + 46, 'negative slope', 11.5, NO, 700, 'middle')
    return svg(W, max(300, yb + 6), g, 'Loll')


# ------------------------------------------------------------------ 8e
@fig('8e.3', 'S8-T08', 'Why the four curves of the previous screen differ: GZ = KN − KG sin θ, so raise G by x and the lever at every angle falls by x sin θ — a little at small angles, the most at 90°.',
     'A bar chart of the loss of lever for a rise of G of x, as a fraction of x: 0.17 at 10°, 0.50 at 30°, 0.87 at 60°, 1.00 at 90°. Above it the formula GZ = KN − KG sin θ, with KN fixed for the hull at that displacement.')
def f08():
    g = head('Why the whole curve moves with KG', 'GZ = KN − KG sin θ: KN is fixed for the hull and displacement')
    base, sc = 290, 180
    for k, (a, v) in enumerate(((10, 0.17), (30, 0.50), (60, 0.87), (90, 1.00))):
        x = 80 + k * 120
        g += r(x, base - v * sc, 70, v * sc, NO if a == 90 else ACC, 'none', 0, 4) + t(x + 35, base - v * sc - 8, f'{v:.2f} x', 13, INK, 700, 'middle') + t(x + 35, base + 20, f'{a}°', 13, NAVY, 700, 'middle')
    g += ln(60, base, 560, base, INK, 1.4) + t(60, 96, 'G raised by x: loss of GZ = x sin θ', 13.5, NAVY, 700)
    return svg(W, 324, g, 'x sin theta')


# ------------------------------------------------------------------ 8f
@fig('8f.2', 'S8-T09', 'KG by moments about the keel: a load adds weight and moment, a discharge takes both away, a shift moves the moment and leaves the weight. Divide by the FINAL displacement.',
     'A moment table outline with columns item, weight, Kg and vertical moment. Rows: initial condition; load, plus in both columns; discharge, minus in both; shift, two lines, weight off at the old height and on at the new, netting zero in the weight column. The final line: KG = total moments ÷ final displacement; GM = KM at the final displacement − KG.')
def f09():
    g = head('KG by moments about the keel', 'GG1 = w × d ÷ (Δ ± w)  ·  shift: GG1 = w × d ÷ Δ')
    cols = ['Item', 'w (t)', 'Kg (m)', 'Moment (tm)']
    xs = [20, 230, 350, 450]; ws = [208, 118, 98, 130]
    for j, s in enumerate(cols):
        g += r(xs[j], 84, ws[j], 30, NAVY, 'none', 0, 3) + t(xs[j] + 10, 104, s, 13, '#fff', 700)
    rows = [('Initial', '+', '', '+'), ('Load', '+', '', '+'), ('Discharge', '−', '', '−'), ('Shift: off', '−', 'old', '−'), ('Shift: on', '+', 'new', '+')]
    for i, row in enumerate(rows):
        y = 118 + i * 30
        for j, s in enumerate(row):
            g += r(xs[j], y, ws[j], 28, LIGHT if i % 2 == 0 else '#fff', LINE, 1, 2) + t(xs[j] + 10, y + 19, s, 13, NO if s == '−' else INK, 700)
    y = 118 + 5 * 30 + 8
    g += r(20, y, 560, 48, OKBG, 'none', 0, 9) + t(36, y + 20, 'KG = total moments ÷ FINAL displacement', 13.5, OK, 700) + t(36, y + 38, 'GM = KM (at the final displacement) − KG', 13, INK, 700)
    return svg(W, y + 62, g, 'Moment table')


F('8f.3', 'S8-T10', 'Three checks on your own moment table, before you divide. Try the numbers first.',
  'Three steps: the weight column must end at the final displacement, and you divide by that; a discharge is a minus in both columns; a shift is two lines that cancel in the weight column but not in the moment column.',
  'A moment table: three checks', 'Try the numbers on the screen first',
  [('Weight column ends at the FINAL displacement', 'Divide by that, not the displacement you started with'), ('A discharge is MINUS in both columns', None),
   ('A shift is TWO lines', 'They cancel in the weight column, not in the moment column')])


@fig('8f.12', 'S8-T11', 'The list after loading off the centreline: new displacement, new KG, new GM, the listing moment, then tan θ, and state the side. Try the numbers first.',
     'Five steps in order: new displacement; new KG by moments; GM = KM − KG; listing moment = w × distance off the centreline; tan θ = listing moment ÷ (Δ × GM), and state the side.')
def f11():
    g, yb = flows('The list after loading off the centreline', 'Try the numbers on the screen first',
                  [('New Δ', 'Δ + w'), ('New KG', 'By moments about the keel'), ('New GM', 'KM − KG'), ('Listing moment', 'w × distance off the centreline'), ('tan θ = LM ÷ (Δ × GM)', 'And STATE THE SIDE')])
    return svg(W, yb + 10, g, 'List method')


@fig('8f.13', 'S8-T12', 'To bring a listed ship upright, the correcting weight goes on the HIGH side. Put it on the low side and the listing moment doubles. Right for a list (GM positive); wrong for a loll. Try the numbers first.',
     'A midship section listed to starboard. The low side is starboard; the correcting weight is shown on the port, high, side, labelled load here. A cross on adding weight on the starboard side. A note: this is for a list with a positive GM; for a loll, weight on the high side is the wrong action.')
def f12():
    g = head('The weight to correct a list', 'Try the numbers on the screen first; not to scale')
    s, w = section(220, 280, 110, 130, 8)
    g += r(20, 240, 400, 60, SEA, 'none', 0, 0, ' fill-opacity="0.5"') + s + ln(20, 240, 420, 240, BLUE, 2)
    hp = w(-80, 132); lp = w(80, 132)
    g += r(hp[0] - 16, hp[1] - 30, 32, 26, OK, 'none', 0, 3) + t(hp[0], hp[1] - 38, 'load here', 12, OK, 700, 'middle') + t(hp[0] - 34, hp[1] + 6, 'PORT (high)', 11.5, OK, 700, 'end')
    g += r(lp[0] - 16, lp[1] - 30, 32, 26, 'none', NO, 2, 3) + ln(lp[0] - 16, lp[1] - 30, lp[0] + 16, lp[1] - 4, NO, 2) + t(lp[0] + 30, lp[1] + 44, 'STBD (low)', 11.5, NO, 700)
    g += t(220, 316, 'listed to starboard, GM positive', 12, MUTED, 700, 'middle')
    g += r(440, 84, 140, 190, NOBG, 'none', 0, 10) + tl(452, 108, ['Loll (GM negative)?', 'Weight on the high', 'side is WRONG:', 'lesson 8g'], 12.5, NO, 700, lh=18)
    return svg(W, 332, g, 'Correct a list')


@fig('8f.18', 'S8-T13', 'With a crane, the weight acts at the crane head from the moment it leaves the quay: its full height and its full outreach. Free surface moments go in with the vertical moments. Try the numbers first.',
     'A midship section with a crane jib to port; the weight hangs from the head. Labels: Kg = height of the crane head above the keel; distance off the centreline = outreach of the head. A note: the free surface moments go in with the vertical moments, so the KG that comes out is the effective KG.')
def f13():
    g = head('A weight on the crane: where it acts', 'Try the numbers on the screen first')
    s, w = section(330, 300, 110, 120)
    g += r(150, 250, 380, 50, SEA, 'none', 0, 0, ' fill-opacity="0.5"') + s
    base = w(-60, 120); head_ = (160, 100)
    g += ln(base[0], base[1], base[0], base[1] - 60, NAVY, 4) + ln(base[0], base[1] - 50, head_[0], head_[1], NAVY, 3.4)
    g += ln(head_[0], head_[1], head_[0], 150, INK, 1.4) + r(head_[0] - 12, 150, 24, 20, ACC, 'none', 0, 2)
    g += c(head_[0], head_[1], 5, NO, '#fff', 1.6) + t(head_[0] - 4, head_[1] - 24, 'acts HERE: the crane head', 12.5, NO, 700)
    g += dash(head_[0], head_[1], 330, head_[1], NO) + ln(330, 300, 330, 80, MUTED, 1.2, ' stroke-dasharray="5 4"')
    g += t(245, head_[1] - 4, 'outreach = d', 12, NO, 700, 'middle') + dash(330, head_[1], 470, head_[1], NO) + arrow(470, 300, 470, head_[1] + 1, NO, 1.4) + t(250, 272, 'PORT', 12, NAVY, 700, 'middle') + t(410, 272, 'STBD', 12, NAVY, 700, 'middle') + r(100, 170, 100, 14, LAND, LANDLINE, 1, 0) + t(150, 198, 'quay', 11, MUTED, 700, 'middle') + t(476, 210, 'Kg = height', 12, NO, 700) + t(476, 224, 'of the head', 12, NO, 700)
    s_ = 'FSMs go in with the vertical moments: the KG that comes out is the effective KG'
    g += notebar(318, 'info', s_)
    return svg(W, 318 + nbh(s_) + 10, g, 'Crane head')


# ------------------------------------------------------------------ 8g
F('8g.4', 'S8-T14', 'The correcting sequence before any ballast: ease the external forces, confirm loll not list, move nothing to the high side, then lower G.',
  'Four steps: reduce external forces, wind and sea fine on the bow, small rudder angles; confirm it is a loll, not a list, from her behaviour, the soundings and the stow; while the GM is negative do not move weight to the high side or transfer ballast across, and once it is positive correct any residual list as a list; lower G, the only action that makes the GM positive again.',
  'The correcting sequence: before any ballast', None,
  [('Ease the external forces', 'Wind and sea fine on the bow; reduce speed; small rudder angles'), ('Loll or list?', 'Behaviour, soundings, stow: the corrections are opposite'),
   ('While GM is negative: nothing to the high side', 'And no ballast transferred across; once GM is positive, a residual list is corrected as a list'), ('Lower G', 'The only action that makes the GM positive again')])


# ------------------------------------------------------------------ 8h
@fig('8h.5', 'S8-T15', 'FSM = l × b³ × ρ ÷ 12, then FSC = FSM ÷ Δ, added to the KG. Check the size: one tank, a few centimetres. Try the numbers first.',
     'The two formulae, with the breadth cubed highlighted. Then four checks: FSC is a height in metres, a few centimetres for one tank; dividing the other way round gives an impossible tens of metres; using b² gives a few millimetres.')
def f15():
    g = head('FSM and FSC: the method', 'Try the numbers on the screen first')
    g += r(20, 80, 300, 56, NAVY, 'none', 0, 10) + t(170, 115, 'FSM = l × b³ × ρ ÷ 12', 16, '#fff', 700, 'middle')
    g += r(340, 80, 240, 56, NAVY, 'none', 0, 10) + t(460, 115, 'FSC = FSM ÷ Δ', 16, '#fff', 700, 'middle') + t(170, 152, 'breadth CUBED', 12.5, WARN, 700, 'middle')
    ck, yy = checklist(36, 170, [(True, 'FSC is a height in metres: a few centimetres for one tank this size'), (True, 'Added to the solid KG; the GM falls by the same amount'),
                                 (False, 'Divided the other way round: tens of metres, impossible'), (False, 'b² instead of b³: a few millimetres')], 540, 30, 13.5)
    return svg(W, yy + 4, g + ck, 'FSM method')


T('8h.8', 'S8-T16', 'Slack tanks hurt most when the ship can least afford it. The cure is always the same: fewer slack tanks, one at a time, and keep the deck draining.',
  'Three tiles: heavy weather, when she needs her full GM; ballasting or de-ballasting, a tank slack for the whole operation; after fire fighting, water across a deck, as wide as the ship and high up. Below: finish one tank, full or empty, before starting the next.',
  'The danger of slack tanks', None,
  [('Heavy weather', 'When she needs her full GM'), ('(De-)ballasting', 'A tank slack for the whole operation'), ('After fire fighting', 'Water across the deck: ship-wide and high up')], cols=3,
  note=('ok', 'Finish one tank, full or empty, before starting the next; keep the deck draining'))


# ------------------------------------------------------------------ 8i
@fig('8i.3', 'S8-T17', 'n equal compartments: total FSM ÷ n². One bulkhead (n = 2) leaves a quarter; two (n = 3) leave a ninth. Diminishing returns. Try the numbers first.',
     'Three bars of free surface moment as a fraction of the undivided tank: no bulkhead, 1; one bulkhead, a quarter; two bulkheads, a ninth. A note: the second bulkhead removes much less than the first, which is why tanks are usually divided once, on the centreline.')
def f17():
    g = head('Subdivision: divide by n²', 'n = number of equal compartments; try the numbers on the screen first')
    for k, (lab, frac, s) in enumerate((('No bulkhead (n = 1)', 1.0, '× 1'), ('One bulkhead (n = 2)', 0.25, '× ¼'), ('Two bulkheads (n = 3)', 1 / 9, '× ⅑'))):
        y = 84 + k * 56
        g += t(20, y + 22, lab, 13, NAVY, 700) + r(200, y + 4, frac * 340, 30, [NO, ACC, OK][k], 'none', 0, 4) + t(210 + frac * 340, y + 25, s, 14, INK, 700)
    s_ = 'The first bulkhead removes three quarters; the second much less: tanks are usually divided once, on the centreline'
    g += notebar(260, 'info', s_)
    return svg(W, 260 + nbh(s_) + 10, g, 'Subdivision')


@fig('8i.5', 'S8-T18', 'Density is a straight multiplier: salt water at 1.025 against fuel oil at 0.900 gives about 1.14 times the moment. Breadth matters far more: doubling it multiplies the moment by eight.',
     'Two comparisons as bars: same tank, salt water against fuel oil, a ratio of 1.14, about 14 per cent more; same tank, breadth doubled, a ratio of 8. A note: density appears once in the formula, breadth is cubed.')
def f18():
    g = head('Density against breadth', 'FSM = l × b³ × ρ ÷ 12')
    sc = 40
    rows = [('Fuel oil, ρ 0.900', 1.0, BLUE, '1'), ('Salt water, ρ 1.025', 1.14, ACC, '× 1.14'), ('Breadth doubled (same liquid)', 8.0, NO, '× 8')]
    for k, (a, v, col, s) in enumerate(rows):
        y = 80 + k * 56
        g += tl(20, y + 16, wrapw(a, 22), 13, NAVY, 700, lh=15) + r(190, y + 4, v * sc, 30, col, 'none', 0, 4) + t(198 + v * sc, y + 25, s, 14, INK, 700)
    s_ = 'Density appears once; breadth is CUBED'
    g += notebar(256, 'info', s_)
    return svg(W, 256 + nbh(s_) + 10, g, 'Density and breadth')


# ------------------------------------------------------------------ review
@fig('8-review.2', 'S8-T19', 'The symbols on one drawing: a ship heeled to starboard, with K, B moved to B1 on the low side, G, M and Z. GZ is the horizontal lever from G to the buoyancy line. Not to scale.',
     'A midship section heeled to starboard. On the centreline: K at the keel, G, and M above it. The centre of buoyancy has moved to B1 on the low side; the buoyancy acts vertically up through B1 and M. Z is the foot of the perpendicular from G to that line, so GZ is horizontal. The weight acts down through G.')
def f19():
    g = head('Symbols on one drawing', 'Heeled to starboard; not to scale')
    th = 20
    s, w = section(280, 300, 130, 180, th)
    g += r(60, 196, 460, 168, SEA, 'none', 0, 0, ' fill-opacity="0.45"') + s + ln(60, 196, 520, 196, BLUE, 2) + t(516, 190, 'waterline', 11.5, BLUE, 700, 'end')
    K, G, M = w(0, 0), w(0, 70), w(0, 170)
    B1 = (M[0], 266)
    Z = (M[0], G[1])
    g += ln(M[0], 330, M[0], M[1] - 20, BLUE, 1.6)
    g += arrow(B1[0], B1[1] + 30, B1[0], B1[1] - 10, BLUE, 2.4) + arrow(G[0], G[1], G[0], G[1] + 54, NO, 2.4)
    g += ln(G[0], G[1], Z[0], Z[1], ACC, 3) + t((G[0] + Z[0]) / 2, G[1] - 14, 'GZ', 13, WARN, 700, 'middle')
    g += pt(*K, 'K', NAVY, -10, 4, 'end') + pt(*G, 'G', NO, -10, 4, 'end') + pt(*M, 'M', OK, 10, 4) + pt(*B1, 'B1', BLUE, 10, 4) + pt(*Z, 'Z', WARN, 10, 4)
    g += t(30, 310, 'weight down through G;', 12, NO, 700) + t(30, 326, 'buoyancy up through B1 and M', 12, BLUE, 700)
    g += t(90, 120, 'PORT', 12.5, MUTED, 700) + t(510, 120, 'STBD', 12.5, MUTED, 700, 'end')
    return svg(W, 370, g, 'Symbols')


@fig('8-review.3', 'S8-T20', 'Test yourself: answer aloud before you turn the card.',
     'Two flip cards: "List or loll?" with the back "List: G off the centreline, GM positive. Loll: GM negative"; "n equal compartments?" with the back "Total FSM ÷ n²".')
def f20():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    gg, yb = flipcards([('List or loll?', 'List: G off the centreline, GM positive. Loll: GM negative.'), ('n equal compartments?', 'Total FSM ÷ n².')])
    return svg(W, yb + 10, g + gg, 'Flip card self-test')


if __name__ == '__main__':
    check()
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures; values checked')
