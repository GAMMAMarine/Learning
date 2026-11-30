"""Section 9 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s9_figures.py <out dir>
Worked-example screens get method figures without the worked numbers; check() asserts every number shown."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *
from s6_figures import tiles, flows, twocol, notebar, nbh, dash, svg, tilecol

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
    assert round((7.40 + 8.10) / 2, 2) == 7.75 and 8.10 > 8.00          # 9-intro.2


def profile(x0, x1, wl, deck, keel_f, keel_a, col=NAVY):
    """side profile, stern at x0 (left), bow at x1; keel y at each end"""
    g = r(20, wl, 560, max(keel_f, keel_a) - wl + 30, SEA, 'none', 0, 0) + ln(20, wl, 580, wl, BLUE, 2)
    g += p(f'M{x0} {deck} L{x1 - 20} {deck} L{x1 + 10} {deck - 8} L{x1 - 6} {keel_f} L{x0 + 14} {keel_a} L{x0} {keel_a - 16} Z', '#c7cfda', col, 1.8)
    g += r(x0 + 12, deck - 30, 46, 30, '#c7cfda', col, 1.6, 2)
    return g


def hull2(x0, x1, wl, deck, keel, trim=0.0, pivot=None, col=NAVY):
    """level hull rotated as a whole about (pivot, wl); trim in degrees, + = by the stern. returns svg, transform"""
    import math
    px = pivot if pivot is not None else (x0 + x1) / 2
    a = -math.radians(trim)
    def T(x, y):
        dx, dy = x - px, y - wl
        return px + dx * math.cos(a) - dy * math.sin(a), wl + dx * math.sin(a) + dy * math.cos(a)
    def P(pts):
        return ' '.join(f'{T(x, y)[0]:.1f},{T(x, y)[1]:.1f}' for x, y in pts)
    g = r(20, wl, 560, keel - wl + 40, SEA, 'none', 0, 0)
    g += f'<polygon points="{P([(x0, deck), (x1 - 20, deck), (x1 + 10, deck - 8), (x1 - 6, keel), (x0 + 14, keel), (x0, keel - 16)])}" fill="#c7cfda" stroke="{col}" stroke-width="1.8"/>'
    g += f'<polygon points="{P([(x0 + 12, deck), (x0 + 58, deck), (x0 + 58, deck - 30), (x0 + 12, deck - 30)])}" fill="#c7cfda" stroke="{col}" stroke-width="1.6"/>'
    g += ln(20, wl, 580, wl, BLUE, 2)
    return g, T


# ------------------------------------------------------------------ 9-intro
@fig('9-intro.2', 'S9-T01', 'Three points carry the whole section: the weight acts down through the LCG, the buoyancy up through the LCB, and she trims about the LCF. Trim decides each end: F 7.40 m and A 8.10 m cannot cross a bar with 8.00 m of water, though the arithmetic mean is only 7.75 m.',
     'A ship profile on an even keel, stern to the left: the weight arrow down through the LCG and the buoyancy arrow up through the LCB, in one vertical line, and the LCF at the waterline, the pivot. A note: with F 7.40 m and A 8.10 m, arithmetic mean 7.75 m, she cannot cross a bar with 8.00 m of water, because the stern touches.')
def f01():
    g = head('Longitudinal stability: three points', 'Weight: LCG. Buoyancy: LCB. Pivot: LCF. Even keel; not to scale')
    h, Tr = hull2(60, 520, 150, 110, 210)
    g += h
    x = 290
    g += arrow(x, 116, x, 160, NO, 2.6) + arrow(x, 206, x, 166, BLUE, 2.6) + t(x - 8, 132, 'LCG', 13, NO, 700, 'end') + t(x - 8, 200, 'LCB', 13, BLUE, 700, 'end')
    g += p('M341 162 L350 150 L359 162 Z', OK, OK, 1) + t(350, 180, 'LCF', 13, OK, 700, 'middle')
    g += t(300, 236, 'on an even keel the LCG and the LCB are in one vertical line', 12, MUTED, 700, 'middle')
    s_ = 'F 7.40 m, A 8.10 m, arithmetic mean 7.75 m: over a bar with 8.00 m of water the STERN touches. Each end matters.'
    g += notebar(256, 'warn', s_)
    return svg(W, 256 + nbh(s_) + 10, g, 'Three points')


F('9-intro.3', 'S9-T02', 'One outcome, 9a, and its key principles in the order the syllabus lists them.',
  'Five steps: where the draughts are measured, AP, FP, LBP and amidships; the three centres and the true mean draught, LCF, LCG, LCB and TMD; trim and trimming moment; MCTC; and applying them, the forward and aft draughts after loading, discharging or shifting a weight.',
  'Outcome 9a: the key principles', 'Values stated in every question',
  [('Where the draughts are measured', 'AP, FP, LBP, amidships'), ('The centres and the TMD', 'LCF, LCG, LCB; true against arithmetic mean'),
   ('Trim and trimming moment', 'By the head or by the stern'), ('MCTC', 'Change of trim from a trimming moment'), ('Final draughts', 'After loading, discharging or shifting a weight')])


@fig('9-intro.4', 'S9-T03', 'The slips the options are built from. Write the sense next to every number, and name the point every distance is measured from.',
     'Four crosses: the right number with the wrong sense, by the head for by the stern; the change of trim split equally between the ends; the distance measured from amidships instead of the LCF; the bodily sinkage forgotten. Below: no numeric entry, the sense is part of the option.')
def f03():
    g = head('How Section 9 is examined', 'Mostly theoretical; short calculations, values stated')
    ck, yy = checklist(36, 86, [(False, 'Right number, WRONG SENSE: by the head for by the stern'), (False, 'Change of trim split EQUALLY between the ends'),
                                (False, 'Distance from AMIDSHIPS instead of the LCF'), (False, 'Bodily sinkage FORGOTTEN')], 540, 32, 14)
    s_ = 'No numeric entry: the sense is part of the option. Write it next to every number.'
    g += notebar(yy, 'info', s_)
    return svg(W, yy + nbh(s_) + 10, g + ck, 'How examined')


# ------------------------------------------------------------------ 9a
@fig('9a.9', 'S9-T04', 'Trim from the two force centres: trim (cm) = Δ × (LCB ~ LCG) ÷ MCTC, with the LCB from the hydrostatic particulars, on even keel. LCG abaft the tabulated LCB: by the stern.',
     'A profile with the tabulated LCB and the LCG marked; the LCG lies abaft the LCB, and the gap between them is labelled LCB ~ LCG. The ship is drawn trimmed by the stern. Above, the formula; below, the rule: LCG abaft the tabulated LCB, by the stern; forward of it, by the head.')
def f04():
    g = head('Trim from the two force centres', 'trim (cm) = Δ × (LCB ~ LCG) ÷ MCTC; LCB tabulated (even keel)')
    h, Tr = hull2(60, 520, 156, 110, 206, 2.2, 300)
    g += h
    xg, xb = 220, 330
    g += arrow(xg, 108, xg, 196, NO, 2.6) + t(xg - 6, 104, 'LCG', 13, NO, 700, 'end')
    g += ln(xb, 96, xb, 236, BLUE, 1.6, ' stroke-dasharray="5 4"') + t(xb + 6, 104, 'tabulated LCB', 13, BLUE, 700)
    g += arrow((xg + xb) / 2, 250, xg + 1, 250, INK, 1.4) + arrow((xg + xb) / 2, 250, xb - 1, 250, INK, 1.4) + t((xg + xb) / 2, 268, 'LCB ~ LCG', 12.5, INK, 700, 'middle')
    g += t(30, 268, 'stern', 12, MUTED, 700) + t(570, 268, 'bow', 12, MUTED, 700, 'end')
    s_ = 'LCG ABAFT the tabulated LCB: by the STERN. LCG forward of it: by the HEAD.'
    g += notebar(282, 'ok', s_)
    return svg(W, 282 + nbh(s_) + 10, g, 'Force centres')


F('9a.28', 'S9-T05', 'Loading off the LCF, the method without the numbers: distance from the LCF, moment, change of trim, split about the LCF, then the bodily sinkage at both ends. Two checks at the end. Try the numbers first.',
  'Steps: d = the weight’s distance from the LCF; trimming moment = w × d; COT = moment ÷ MCTC, with its sense; Ta = COT × LCF ÷ LBP and Tf = COT − Ta; bodily sinkage = w ÷ TPC at both ends; apply to each draught. Checks: the final trim equals the change of trim; the draught at the LCF changed by the sinkage alone.',
  'Loading off the LCF: the method', 'Try the numbers on the screen first',
  [('d from the LCF', 'Forward or abaft: name the side'), ('Moment and COT', 'w × d, then ÷ MCTC, with the sense'), ('Split about the LCF', 'Ta = COT × LCF ÷ LBP;  Tf = COT − Ta'),
   ('Bodily sinkage', 'w ÷ TPC, at BOTH ends'), ('Apply to each end', 'Sinkage ± its part of the COT')],
  note=('ok', 'Checks: final trim = COT (from even keel); the draught at the LCF changed by the sinkage alone'))

F('9a.33', 'S9-T06', 'Shifting cargo to an even keel: the change of trim needed is the present trim, the lever is the distance between the holds, and there is no bodily sinkage. Try the numbers first.',
  'Steps: COT needed = the present trim, the other way; d = the distance between the two holds, the LCF does not enter; w = COT × MCTC ÷ d; split the COT about the LCF; no bodily sinkage, nothing comes on or off.',
  'Shifting cargo to an even keel: the method', 'Try the numbers on the screen first',
  [('COT needed', 'The present trim, the opposite way'), ('d between the holds', 'The LCF does not enter the moment'), ('w = COT × MCTC ÷ d', 'Shifted towards the end that must go down'),
   ('Split about the LCF', 'Ta and Tf, as before')],
  note=('info', 'A shift: no weight on or off, so NO bodily sinkage'))

F('9a.35', 'S9-T07', 'Keeping the after draught constant: the stern must rise by exactly the bodily sinkage, which fixes the change of trim and so where the weight goes. Try the numbers first.',
  'Steps: bodily sinkage = w ÷ TPC; the stern must rise by the same amount, so Ta = sinkage; COT = Ta × LBP ÷ LCF; d = COT × MCTC ÷ w, forward of the LCF; the forward draught rises by the sinkage plus Tf.',
  'Keeping the after draught constant: the method', 'Try the numbers on the screen first',
  [('Bodily sinkage', 'w ÷ TPC'), ('Ta = the sinkage', 'The stern must rise by exactly that'), ('COT = Ta × LBP ÷ LCF', 'LCF measured from the AP'),
   ('d = COT × MCTC ÷ w', 'FORWARD of the LCF'), ('Forward draught', '+ sinkage + Tf')])


@fig('9a.36', 'S9-T08', 'Two holds and a required trim: the moment of the cargo on one side of the LCF, less the moment on the other, equals COT × MCTC for the trim required. Try the numbers first.',
     'A profile with the LCF, a hold forward of it at distance d1 and a hold abaft it at distance d2. The weights are x abaft and the total minus x forward. The equation: x × d2 − (total − x) × d1 = COT × MCTC for a trim by the stern. A note: bodily sinkage from the total weight, then Ta and Tf.')
def f08():
    g = head('Two holds and a required trim: the method', 'Try the numbers on the screen first; not to scale')
    g += profile(60, 520, 150, 110, 210, 210)
    xf, xa, xl = 420, 200, 300
    g += p(f'M{xl - 9} 162 L{xl} 150 L{xl + 9} 162 Z', OK, OK, 1) + t(xl + 14, 166, 'LCF', 12, OK, 700)
    g += r(xa - 26, 118, 52, 28, ACC, 'none', 0, 3) + t(xa, 137, 'x', 14, '#fff', 700, 'middle') + r(xf - 34, 118, 68, 28, BLUE, 'none', 0, 3) + t(xf, 137, 'W − x', 13, '#fff', 700, 'middle') + t(xf, 108, 'W = total cargo', 11.5, BLUE, 700, 'middle')
    g += arrow(xl - 50, 190, xa + 1, 190, ACC, 1.4) + arrow(xl - 50, 190, xl - 1, 190, ACC, 1.4) + t(xl - 50, 182, 'd2', 12.5, WARN, 700, 'middle')
    g += arrow(xl + 60, 190, xl + 1, 190, BLUE, 1.4) + arrow(xl + 60, 190, xf - 1, 190, BLUE, 1.4) + t(xl + 60, 182, 'd1', 12.5, BLUE, 700, 'middle')
    g += r(20, 254, 560, 50, NAVY, 'none', 0, 9) + t(300, 285, 'x × d2 − (W − x) × d1 = COT × MCTC  (by the stern)', 15, '#fff', 700, 'middle')
    s_ = 'Then: bodily sinkage from the total W ÷ TPC, and split the COT about the LCF'
    g += notebar(314, 'info', s_)
    return svg(W, 314 + nbh(s_) + 10, g, 'Two holds')


@fig('9a.37', 'S9-T09', 'Loading at the LCF to a draught limit: weight at the LCF sinks her bodily with no change of trim, so the deepest end reaches the limit first. Work from that end, not the TMD. Try the numbers first.',
     'A profile trimmed by the stern above a dashed line for the maximum draught. Weight loaded at the LCF; arrows at both ends show equal bodily sinkage; the after end, the deeper, reaches the limit first. Sinkage allowed = limit − deepest draught; w = sinkage × TPC. A note: working from the TMD would overload her.')
def f09():
    g = head('Loading at the LCF to a draught limit', 'Try the numbers on the screen first; not to scale')
    h, Tr = hull2(60, 520, 140, 100, 206, 2.0, 300)
    g += h
    ka = Tr(74, 206)[1]
    g += ln(20, ka + 16, 580, ka + 16, NO, 2, ' stroke-dasharray="7 4"') + t(576, ka + 34, 'maximum draught allowed', 12, NO, 700, 'end')
    g += p('M 291 152 L 300 140 L 309 152 Z', OK, OK, 1) + t(300, 170, 'LCF', 12, OK, 700, 'middle') + t(300, 126, 'load here', 12, OK, 700, 'middle')
    for xx in (80, 500):
        yk = Tr(xx, 206)[1]
        g += arrow(xx, yk - 30, xx, yk - 4, NAVY, 2)
    g += t(96, ka - 10, 'both ends sink by the same amount', 12, NAVY, 700)
    g += t(24, ka + 34, 'deepest end reaches the limit first', 12, NO, 700)
    y = ka + 50
    g += r(20, y, 560, 50, LIGHT, 'none', 0, 9) + t(300, y + 31, 'sinkage allowed = limit − DEEPEST draught;   w = sinkage (cm) × TPC', 14, NAVY, 700, 'middle')
    s_ = 'Working from the TMD would overload her: the stern reaches the limit first'
    g += notebar(y + 60, 'no', s_)
    return svg(W, y + 60 + nbh(s_) + 10, g, 'Draught limit')


T('9a.43', 'S9-T10', 'The factors affecting trim. The position of the weight relative to the LCF dominates; ballast is the principal means of control.',
  'Six tiles: the longitudinal position of the weight, the dominant factor, w × d from the LCF; MCTC, large means stiff longitudinally, increases with draught; the position of the LCF, which decides the split and the pivot; LCG against the tabulated LCB; fuel and water consumed on passage; ballasting and de-ballasting, the principal means of control.',
  'Factors affecting trim', None,
  [('Position of the weight', 'The dominant factor: w × d from the LCF'), ('MCTC', 'Large: stiff longitudinally. Generally increases with draught'),
   ('Position of the LCF', 'Decides the split between the ends, and the pivot'), ('LCG against tabulated LCB', 'In one vertical line: even keel'),
   ('Fuel and water used', 'From tanks off the LCF: the trim changes'), ('Ballast', 'The principal means of controlling trim')])



@fig('9a.44', 'S9-T11', 'Background, not assessed under 9a, and the false statements to recognise in a true/false set.',
     'Two columns. Background, not assessed: water density, heel, squat. False statements: the vessel trims about amidships; the arithmetic mean draught is the true mean draught; a weight at the LCF changes the trim; trim is measured at amidships; a ballast transfer changes the displacement.')
def f11():
    g, yb = twocol('Background, and the false statements', 'Say why each is false before you flip the card',
                   'Background (not in 9a)', ['Water density', 'Heel', 'Squat'],
                   'FALSE statements', ['“Trims about amidships”', '“Arithmetic mean = TMD”', '“Weight at the LCF changes trim”', '“Trim is measured at amidships”', '“Transfer changes Δ”'],
                   None, None, False, 250)
    return svg(W, yb + 10, g, 'False statements')


# ------------------------------------------------------------------ review
@fig('9-review.2', 'S9-T12', 'The symbols on one profile: AP, FP and the LBP; the LCB, LCG and LCF measured from the AP here; the TMD is the draught at the LCF. Not to scale.',
     'A ship profile, stern to the left, trimmed slightly by the stern. The after perpendicular, at the rudder stock, and the forward perpendicular, where the stem meets the waterline, are drawn with the LBP between them. From the AP, arrows run forward to the LCF, the LCG and the tabulated LCB, with the LCG abaft the LCB because she is trimmed by the stern. At the LCF the draught is labelled TMD; the draughts at the two ends are dA and dF.')
def f12():
    g = head('Symbols on one profile', 'Centres measured from the AP here; not to scale')
    h, Tr = hull2(60, 520, 150, 110, 206, 1.6, 300)
    g += h
    # perpendiculars, rotated with the hull: AP at the rudder stock, FP where the stem meets the waterline
    for (xx, lab) in ((74, 'AP'), (521.7, 'FP')):
        (xa, ya), (xb_, yb_) = Tr(xx, 214), Tr(xx, 118)
        g += ln(xa, ya, xb_, yb_, NAVY, 1.4) + t(xb_ + (-14 if lab == 'AP' else 14), yb_ - 4, lab, 12.5, NAVY, 700, 'end' if lab == 'AP' else 'start')
    ap, fp = 74, 521.7
    g += arrow((ap + fp) / 2, 262, ap + 1, 262, INK, 1.4) + arrow((ap + fp) / 2, 262, fp - 1, 262, INK, 1.4) + t((ap + fp) / 2, 280, 'LBP', 12.5, INK, 700, 'middle')
    for k, (x, s2, col) in enumerate(((270, 'LCF', OK), (300, 'LCG', NO), (330, 'LCB (tabulated)', BLUE))):
        y = 296 + k * 20
        g += arrow(ap, y, x, y, col, 1.6) + t(x + 8, y + 4, s2, 12, col, 700)
    g += arrow(270, 150, 270, Tr(270, 206)[1] - 1, OK, 1.4) + t(262, 186, 'TMD', 12, OK, 700, 'end')
    for xx, lab in ((ap + 12, 'dA'), (fp - 16, 'dF')):
        yk = Tr(xx, 206)[1]
        g += arrow(xx, (150 + yk) / 2, xx, 151, BLUE, 1.2) + arrow(xx, (150 + yk) / 2, xx, yk - 1, BLUE, 1.2) + t(xx + (8 if lab == 'dA' else -8), (150 + yk) / 2 + 4, lab, 12, BLUE, 700, 'start' if lab == 'dA' else 'end')
    g += t(300, 366, 'Trimmed by the stern: the LCG lies abaft the tabulated LCB', 12, MUTED, 700, 'middle')
    return svg(W, 378, g, 'Symbols')


@fig('9-review.3', 'S9-T13', 'Test yourself: answer aloud before you turn the card.',
     'Two flip cards: "d for a shift or transfer?" with the back "The distance between the two positions; the LCF does not enter"; "Ta and Tf?" with the back "Ta = COT × LCF ÷ LBP; Tf = COT − Ta".')
def f13():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    gg, yb = flipcards([('d for a shift or transfer?', 'The distance between the two positions; the LCF does not enter.'), ('Ta and Tf?', 'Ta = COT×LCF÷LBP (LCF from AP). Tf = COT − Ta.')])
    return svg(W, yb + 10, g + gg, 'Flip card self-test')


if __name__ == '__main__':
    check()
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures; values checked')
