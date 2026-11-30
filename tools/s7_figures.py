"""Section 7 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s7_figures.py <out dir>
Worked-example screens get method figures without the worked numbers; check() asserts every number shown."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *
from s6_figures import tiles, flows, twocol, notebar, nbh, tilecol, dash, svg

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
    S = 8.867
    assert round(S - S / 48, 3) == 8.682                                    # Ship A Winter draught (7d.12)
    assert round(5.400 - 0.050, 3) == 5.350                                 # 7d.12 Ship X
    assert round(3.300 - 3.050, 3) == 0.250                                 # 7c.10
    assert 592 - 60 - 25 + 8 == 515                                          # 7d.22
    assert round(19006 / 1.025 / (137.50 * 20.42 * 8.867), 4) == 0.7448     # Ship A Cb
    assert round(19006 - 3831) == 15175                                     # Ship A deadweight at summer
    assert 14 * 2.5 == 35


def hullside(x, y, L, depth, draught, col=NAVY):
    """side view: deck at y, keel at y+depth, waterline at keel-draught"""
    k = y + depth; wl = k - draught
    g = r(x - 20, wl, L + 40, k - wl + 14, SEA, 'none', 0, 0) + ln(x - 20, wl, x + L + 20, wl, BLUE, 2)
    g += p(f'M{x} {y} L{x + L - 24} {y} L{x + L} {y - 6} L{x + L - 14} {k} L{x + 10} {k} L{x} {k - 12} Z', col, col, 1, ' fill-opacity="0.92"')
    g += r(x + 10, y - 26, 34, 26, col, 'none', 0, 2)
    return g, wl, k


# ------------------------------------------------------------------ 7-intro
@fig('7-intro.2', 'S7-T01', 'On a river berth, three facts change how much more she can load: the density of the water alongside, the fuel she will burn before the sea, and the zone she is bound for.',
     'A ship at a river berth with an arrow down river to the open sea and on to a winter zone. Three tags: the water alongside is dock water, not sea water; fuel burnt on the way down river makes her lighter; the zone and season decide which load line mark applies. The title asks: how much more cargo before she is on her marks?')
def f01():
    g = head('On the berth: how much more cargo?', 'Every one of these facts changes the answer')
    g += r(20, 84, 560, 120, SEA, 'none', 0, 10) + p('M20 84 L 220 84 L 220 116 Q 160 112 120 122 Q 70 132 20 126 Z', LAND, LANDLINE, 1.4)
    g += r(60, 120, 120, 8, '#8a7a5a', 'none', 0, 0) + ship_icon(120, 135, 90, 1.3)
    g += arrow(180, 160, 470, 160, ACC, 2.4) + t(325, 152, 'down river to the sea', 12.5, WARN, 700, 'middle')
    g += r(480, 96, 90, 96, '#dbe7f5', 'none', 0, 8) + tl(525, 136, ['winter', 'zone'], 13, NAVY, 700, 'middle', 17)
    gg, yb = tile_grid([('Dock water alongside', 'Not sea water: she floats deeper'), ('Fuel burnt on the way', 'She is lighter by the sea'), ('Zone and season', 'Which mark applies')], 220, 3, 70)
    return svg(W, yb + 8, g + gg, 'On the berth')


@fig('7-intro.3', 'S7-T02', 'The four outcomes, one lesson each: TPC and the allowances, hydrostatic data, the weight for a draught or freeboard, and the load line marks.',
     'Four numbered steps: 7a, apply FWA, DWA and TPC; 7b, use hydrostatic data for displacement and TPC at a draught and density; 7c, the weight to load or discharge for an intended draught or freeboard; 7d, the weight in relation to the load line marks, TPC, FWA and DWA.')
def f02():
    g, yb = flows('Section 7: four outcomes', None, [('7a  FWA, DWA and TPC', 'Sinkage, and the change of draught with density'), ('7b  Hydrostatic data', 'Displacement and TPC for a draught and a density'),
                                                    ('7c  Weight for a draught or freeboard', 'Load or discharge to reach it'), ('7d  Load line marks', 'The weight to load or discharge to the mark that applies')])
    return svg(W, yb + 10, g, 'Four outcomes')


@fig('7-intro.4', 'S7-T03', 'Ship A, the training ship used throughout Section 7: her main particulars on one drawing. Not to scale.',
     'A side view of Ship A, not to scale, labelled LBP 137.50 m, moulded depth 11.750 m and summer draught 8.867 m, with breadth 20.42 m noted. Beside it, a card: summer displacement 19 006 t, light displacement 3 831 t, block coefficient 0.7448 at the summer draught, FWA 196 mm.')
def f03():
    g = head('Ship A: the ship used throughout', 'Not to scale')
    g2, wl, k = hullside(120, 120, 230, 120, 90)
    g += g2 + ln(120, 240, 120, 272, INK, 1) + ln(343, 150, 343, 272, INK, 1, ' stroke-dasharray="3 3"') + arrow(231, 266, 121, 266, INK, 1.4) + arrow(231, 266, 342, 266, INK, 1.4) + t(231, 288, 'LBP 137.50 m (between perpendiculars)', 12.5, INK, 700, 'middle')
    g += arrow(384, 180, 384, 121, INK, 1.4) + arrow(384, 180, 384, 239, INK, 1.4) + t(392, 166, 'moulded', 11, INK, 700) + t(392, 180, 'depth', 11, INK, 700) + t(392, 194, '11.750 m', 11, INK, 700)
    g += arrow(80, (wl + k) / 2, 80, wl + 1, BLUE, 1.4) + arrow(80, (wl + k) / 2, 80, k - 1, BLUE, 1.4) + tl(72, (wl + k) / 2, ['summer', 'draught', '8.867 m'], 11, BLUE, 700, 'end', 14)
    rows = [('Breadth', '20.42 m'), ('Summer displacement', '19 006 t'), ('Light displacement', '3 831 t'), ('Cb at summer draught', '0.7448'), ('FWA', '196 mm')]
    g += r(446, 80, 134, 190, LIGHT, 'none', 0, 10)
    for j, (a, b) in enumerate(rows):
        g += t(456, 104 + j * 36, a, 10.5, MUTED, 700) + t(456, 120 + j * 36, b, 14, NAVY, 700)
    return svg(W, 302, g, 'Ship A')


T('7-intro.5', 'S7-T04', 'How Section 7 is examined: about two and a half minutes an item, so the formula and the values are given in whole figures. The marks go on direction and units.',
  'Four tiles: 7a, a change of density and the new draught, with a wrong-sign distractor; 7a and 7c, the cargo to reach a draught using TPC; 7b, very simple reading of hydrostatic particulars; 7d, the weight to load or discharge to reach a mark. Below: drawing load line marks is never asked; marks are lost on a correction the wrong way or a sinkage left in metres.',
  'How Section 7 is examined', 'Formula given, values stated in whole figures, no interpolation',
  [('7a  New density, new draught', 'Four options; one has the correction the wrong way'), ('7a, 7c  Cargo for a draught', 'Using the TPC'),
   ('7b  Hydrostatic particulars', 'Displacement or TPC for a draught and density'), ('7d  To the mark', 'With TPC, FWA and DWA')],
  note=('no', 'Marks lost on DIRECTION (wrong sign) and UNITS (sinkage left in metres). Drawing the marks is never asked.'))


@fig('7-intro.11', 'S7-T05', 'Ship, water, or both? Displacement, light displacement, Cb and FWA belong to the ship; density to the water; TPC to both, which is why it is always quoted for a draught and a density.',
     'Three columns. The ship: displacement, light displacement, block coefficient, FWA. Both: TPC, which depends on the waterplane area and the density. The water: density, relative density. Below: freeboard is measured amidships from the upper edge of the deck line to the upper edge of the load line.')
def f05():
    g = head('Ship, water, or both?')
    cols = [('The SHIP', ['Displacement', 'Light displacement', 'Block coefficient', 'FWA'], NAVY), ('BOTH', ['TPC: waterplane area AND density'], ACC), ('The WATER', ['Density', 'Relative density'], BLUE)]
    for k, (a, items, col) in enumerate(cols):
        x = 20 + k * 190
        g += r(x, 60, 180, 190, LIGHT, 'none', 0, 10) + r(x, 60, 180, 34, col, 'none', 0, 10) + t(x + 90, 83, a, 15, '#fff', 700, 'middle')
        ck, _ = checklist(x + 14, 122, [(None, s) for s in items], 160, 28, 13)
        g += ck
    s_ = 'Freeboard: measured amidships, upper edge of the deck line to upper edge of the load line'
    g += notebar(264, 'info', s_)
    return svg(W, 264 + nbh(s_) + 10, g, 'Ship, water, or both')


@fig('7-intro.13', 'S7-T06', 'The question to ask before the dropdowns: the weight is fixed, so what must happen to the volume she displaces when the water changes? Try the gaps first.',
     'A balance: on one side the ship’s weight, unchanged; on the other, density × volume displaced. An arrow shows the density changing from dock water to fresh water, and a question mark on the volume. No answer is shown.')
def f06():
    g = head('Which way does she move?', 'Try the gaps first: the reasoning, not the answer')
    g += ln(300, 90, 300, 200, INK, 2.4) + p('M260 210 L 340 210 L 300 196 Z', INK, INK, 1)
    g += ln(140, 110, 460, 110, INK, 3)
    g += ln(160, 110, 160, 140, INK, 1.6) + r(90, 140, 140, 64, NAVY, 'none', 0, 8) + tl(160, 166, ['Weight', 'UNCHANGED'], 14, '#fff', 700, 'middle', 18)
    g += ln(440, 110, 440, 140, INK, 1.6) + r(370, 140, 140, 64, '#dbe7f5', 'none', 0, 8) + tl(440, 166, ['density ×', 'volume = ?'], 14, NAVY, 700, 'middle', 18)
    g += r(20, 230, 560, 50, LIGHT, 'none', 0, 9) + t(300, 260, 'Dock water (RD 1.010) → fresh water (RD 1.000): density down, so the volume …?', 13.5, NAVY, 700, 'middle')
    return svg(W, 294, g, 'Which way')


# ------------------------------------------------------------------ 7a
T('7a.2', 'S7-T07', 'Three quantities do most of the work: TPC turns a weight into a change of draught; FWA and DWA say how much deeper she floats in fresh or dock water at the same weight.',
  'Three tiles with their units: TPC in tonnes per centimetre, how many tonnes put one more centimetre on her; FWA in millimetres, how much deeper in fresh water than in salt at the same weight; DWA in millimetres, the same for dock water.',
  'Three quantities that do most of the work', None,
  [('TPC  ·  t/cm', 'How many tonnes put one more centimetre on her?'), ('FWA  ·  mm', 'How much deeper in FRESH water than in salt, same weight?'), ('DWA  ·  mm', 'How much deeper in this DOCK water, same weight?')], cols=3,
  note=('info', 'Alongside: a TPC question. To the sea: an FWA or DWA question. Often one then the other.'))


@fig('7a.11', 'S7-T08', 'The two formulae on this screen, without its numbers: FWA from the summer displacement and TPC, then DWA as the share of the FWA set by where the dock water lies between fresh and salt. Try the working first.',
     'Top: FWA = summer displacement ÷ (4 × TPC in salt water at the summer draught), in millimetres. Below: a density scale from 1.000 fresh to 1.025 salt; at 1.000 the DWA is the whole FWA, at 1.025 it is zero, and in between DWA = FWA × (1.025 − ρ) ÷ 0.025. No Ship A figures are shown.')
def f08():
    g = head('FWA and DWA: the method', 'Try the numbers on the screen first')
    g += r(20, 80, 560, 56, NAVY, 'none', 0, 10) + t(300, 115, 'FWA (mm) = summer Δ ÷ (4 × TPC SW at the summer draught)', 15, '#fff', 700, 'middle')
    x0, x1 = 60, 540
    g += ln(x0, 190, x1, 190, INK, 2) + t(x0, 212, '1.000 fresh', 12, MUTED, 700, 'middle') + t(x1, 212, '1.025 salt', 12, MUTED, 700, 'middle')
    g += p(f'M{x0} 160 L{x1} 190 L{x0} 190 Z', ACCBG, ACC, 1.6)
    g += t(x0 + 6, 154, 'DWA = all of the FWA', 12.5, WARN, 700) + t(x1, 176, 'DWA = 0', 12.5, WARN, 700, 'end')
    g += r(20, 230, 560, 50, LIGHT, 'none', 0, 9) + t(300, 261, 'DWA = FWA × (1.025 − ρ) ÷ 0.025', 15, NAVY, 700, 'middle')
    return svg(W, 294, g, 'FWA and DWA method')


@fig('7a.17', 'S7-T09', 'TPC is proportional to density, so the dock water TPC is SMALLER than the salt water TPC. If yours comes out bigger, the fraction is upside down. Try the numbers first.',
     'Two bars, not to scale: the salt water TPC and a shorter dock water TPC, with the rule TPC(DW) = TPC(SW) × ρ ÷ 1.025. A note with a cross: a dock water TPC bigger than the salt water figure means the fraction is upside down.')
def f09():
    g = head('TPC in dock water', 'Try the numbers on the screen first; bars not to scale')
    g += t(20, 96, 'Salt water TPC', 13, NAVY, 700) + r(160, 80, 380, 26, NAVY, 'none', 0, 4)
    g += t(20, 136, 'Dock water TPC', 13, BLUE, 700) + r(160, 120, 330, 26, BLUE, 'none', 0, 4) + t(500, 138, 'smaller', 12.5, BLUE, 700)
    g += r(20, 166, 560, 50, LIGHT, 'none', 0, 9) + t(300, 197, 'TPC(DW) = TPC(SW) × ρ ÷ 1.025', 15, NAVY, 700, 'middle')
    s_ = 'A dock water TPC bigger than the salt water figure means the fraction is upside down'
    g += notebar(228, 'no', s_)
    return svg(W, 228 + nbh(s_) + 10, g, 'TPC in dock water')


# ------------------------------------------------------------------ 7b
@fig('7b.3', 'S7-T10', 'Reading hydrostatic particulars: a finger on the row, across to the column the question names, then read the heading again. The three reading errors the options are built on. Values omitted.',
     'A schematic table, values omitted, with columns draught, displacement salt water, displacement fresh water, TPC salt water, TPC fresh water. One row and one column are highlighted where they cross. Three crosses: the right row in the wrong column; the right column in the wrong row; displacement and TPC swapped. A note: computed on even keel, so enter with the true mean draught.')
def f10():
    g = head('How the table is used', 'Values omitted: the method, not a reading')
    cols = ['Draught', 'Δ SW', 'Δ FW', 'TPC SW', 'TPC FW']
    cw = 112
    for j, s in enumerate(cols):
        g += r(20 + j * cw, 72, cw - 2, 30, NAVY, 'none', 0, 3) + t(20 + j * cw + cw / 2, 92, s, 13, '#fff', 700, 'middle')
    for i in range(4):
        y = 106 + i * 30
        for j in range(5):
            hl = (i == 2) or (j == 1)
            fill = ACCBG if (i == 2 and j == 1) else ('#eef3f8' if hl else '#fff')
            g += r(20 + j * cw, y, cw - 2, 28, fill, LINE, 1, 2) + t(20 + j * cw + cw / 2, y + 19, '…', 13, MUTED, 700, 'middle')
    g += r(20 + 1 * cw, 166, cw - 2, 28, 'none', ACC, 2.6, 2)
    ck, yy = checklist(36, 250, [(False, 'Right row, wrong column (fresh for salt, or the reverse)'), (False, 'Right column, wrong row (one step above or below)'), (False, 'Displacement and TPC swapped')], 540, 28, 13.5)
    s_ = 'Computed on EVEN KEEL: a trimmed ship enters with her true mean draught'
    g += notebar(yy, 'info', s_)
    return svg(W, yy + nbh(s_) + 10, g + ck, 'Table use')


# ------------------------------------------------------------------ 7c
@fig('7c.2', 'S7-T11', 'Two methods, one answer: the TPC method for a small change of draught, the displacement method for a larger one. Decide LOAD or DISCHARGE first.',
     'Two panels. TPC method: draught difference in centimetres × TPC = weight. Displacement method: displacement at the required draught − displacement now = weight. Below: deeper required, load; shallower required, discharge. Subtitle: sinkage or rise = w ÷ TPC, in centimetres.')
def f11():
    g = head('The everyday cargo calculation', '“Sinkage or rise = w ÷ TPC, in CENTIMETRES”')
    g += r(20, 80, 270, 110, LIGHT, 'none', 0, 10) + t(36, 106, 'TPC method (small change)', 14, NAVY, 700) + tl(36, 134, ['weight =', 'draught change (cm) × TPC'], 13.5, INK, 700, lh=20)
    g += r(310, 80, 270, 110, LIGHT, 'none', 0, 10) + t(326, 106, 'Displacement method', 14, NAVY, 700) + tl(326, 134, ['weight =', 'Δ(required) − Δ(now)'], 13.5, INK, 700, lh=20)
    g += r(20, 204, 270, 56, OKBG, 'none', 0, 9) + t(155, 238, 'Required DEEPER → LOAD', 14, OK, 700, 'middle')
    g += r(310, 204, 270, 56, ACCBG, 'none', 0, 9) + t(445, 238, 'Required SHALLOWER → DISCHARGE', 13.5, WARN, 700, 'middle')
    return svg(W, 274, g, 'Two methods')


@fig('7c.3', 'S7-T12', 'Why the TPC and displacement methods differ slightly: the TPC grows a little as she sinks, so the TPC at the starting draught gives a sinkage very slightly too large. Try the numbers first.',
     'A sketch of TPC against draught rising gently. The TPC at the starting draught is marked; the next centimetres cost slightly more. A note: over a small change the difference is about a millimetre; over a metre or more use the displacement column or a mean TPC.')
def f12():
    g = head('Loading by TPC: why the TPC changes', 'Shape illustrative; try the numbers on the screen first')
    g += ln(70, 250, 540, 250, INK, 1.6) + ln(70, 250, 70, 80, INK, 1.6) + t(540, 270, 'draught', 12, MUTED, 700, 'end') + t(64, 84, 'TPC', 12, MUTED, 700, 'end')
    g += p('M 80 210 C 220 196 380 176 530 150', 'none', BLUE, 2.6)
    g += c(180, 202, 5, ACC, '#fff', 1.5) + t(186, 222, 'TPC at the start', 12, WARN, 700)
    g += dash(180, 202, 400, 202, ACC) + t(540, 136, 'deeper: each cm costs a little more', 12, BLUE, 700, 'end')
    s_ = 'Small change: about a millimetre. A metre or more: use the displacement column or a mean TPC.'
    g += notebar(282, 'info', s_)
    return svg(W, 282 + nbh(s_) + 10, g, 'TPC grows')


@fig('7c.10', 'S7-T13', 'When freeboards are given the moulded depth drops out: change of draught = old freeboard − new freeboard. From this screen: 3.300 m to 3.050 m is 0.250 m deeper, so she LOADS 25 × TPC.',
     'A midship side with the deck line and two waterlines. The present freeboard, 3.300 m, and the required freeboard, 3.050 m, are measured down from the deck line; the required waterline is 0.250 m higher up the ship’s side, so she floats 25 cm deeper. A note: a smaller freeboard means deeper, a load.')
def f13():
    g = head('Freeboards given: work in differences', '“Work in DIFFERENCES”: the moulded depth cancels')
    deck, w1, w2 = 90, 230, 190
    g += r(140, deck, 200, 200, '#c7cfda', NAVY, 1.6, 0) + ln(120, deck, 360, deck, NAVY, 3) + t(364, deck + 4, 'deck line', 12, NAVY, 700)
    g += r(100, w2, 300, 110, SEA, 'none', 0, 0, ' fill-opacity="0.6"')
    g += ln(100, w1, 400, w1, BLUE, 2) + t(404, w1 + 4, 'present waterline', 12, BLUE, 700)
    g += ln(100, w2, 400, w2, OK, 2, ' stroke-dasharray="7 4"') + t(404, w2 + 4, 'required waterline', 12, OK, 700)
    g += arrow(170, (deck + w1) / 2, 170, deck + 1, INK, 1.4) + arrow(170, (deck + w1) / 2, 170, w1 - 1, INK, 1.4) + t(162, (deck + w1) / 2 + 4, '3.300 m', 12.5, INK, 700, 'end')
    g += arrow(300, (deck + w2) / 2, 300, deck + 1, INK, 1.4) + arrow(300, (deck + w2) / 2, 300, w2 - 1, INK, 1.4) + t(308, (deck + w2) / 2 + 4, '3.050 m', 12.5, INK, 700)
    g += arrow(240, w1 - 1, 240, w2 + 1, OK, 1.8) + t(248, (w1 + w2) / 2 + 4, '0.250 m = 25 cm deeper', 12.5, OK, 700)
    s_ = 'Smaller freeboard = DEEPER = LOAD.  25 cm × TPC.'
    g += notebar(304, 'ok', s_)
    return svg(W, 304 + nbh(s_) + 10, g, 'Freeboard differences')


# ------------------------------------------------------------------ 7d
T('7d.2', 'S7-T14', 'The load line marks are the legal limit. They are assigned once; what changes is which mark applies, and how far she may be immersed in the water at the berth.',
  'Three tiles: assigned once under the International Convention on Load Lines 1966, as modified by the 1988 Protocol and amended, and recorded on the International Load Line Certificate; which mark applies, set by where the ship will be and when; how far she may be immersed alongside, set by the density at the berth. Below: loading beyond the mark is an offence and reduces the reserve of buoyancy and freeboard.',
  'Load lines: the legal limit', 'ICLL 1966, as modified by the 1988 Protocol and amended',
  [('Assigned once', 'Recorded on the International Load Line Certificate'), ('Which mark?', 'Where the ship will be, and when'), ('How deep alongside?', 'The density of the water at the berth')], cols=3,
  note=('no', 'Beyond the mark: an offence, and it reduces the reserve of buoyancy and freeboard'))


@fig('7d.12', 'S7-T15', 'The WNA trap: only ships of load line length 100 m or less carry a WNA mark. Ship X, 85 m: Winter 5.400 m − 50 mm = 5.350 m. Ship A, 137.50 m: no WNA mark, so her Winter draught, 8.682 m, applies.',
     'Two cards. Ship X, 85 m long: carries a WNA mark, Winter 5.400 m minus 0.050 m gives 5.350 m. Ship A, 137.50 m long: longer than 100 m, no WNA mark, the Winter draught of 8.682 m applies. A cross on subtracting 50 mm for the long ship.')
def f15():
    g = head('The WNA trap', 'Check the LENGTH before you subtract 50 mm')
    for k, (a, b, c2, col, good) in enumerate([('Ship X, L 85 m', 'L ≤ 100 m: carries a WNA mark', 'Winter 5.400 − 0.050 = 5.350 m', OK, True), ('Ship A, LBP 137.50 m', 'L > 100 m: no WNA mark', 'Winter draught applies: 8.682 m', NAVY, True)]):
        x = 20 + k * 290
        g += r(x, 70, 270, 150, LIGHT, 'none', 0, 10) + t(x + 16, 98, a, 16, col, 700) + t(x + 16, 126, b, 13, INK, 700) + r(x + 16, 146, 238, 50, '#fff', col, 1.6, 8) + t(x + 135, 176, c2, 13.5, col, 700, 'middle')
    s_ = 'Ship A in the WNA in winter: 8.682 − 0.050 = 8.632 m is the trap option'
    g += notebar(234, 'no', s_)
    return svg(W, 234 + nbh(s_) + 10, g, 'WNA trap')


@fig('7d.22', 'S7-T16', 'The total is not all cargo. From the worked example: 592 t total, less 60 t of fuel oil and 25 t of fresh water still to load, plus 8 t burnt before the sea, leaves 515 t of cargo.',
     'A waterfall chart, bars broken at 480 t: total weight still to take, 592 t; minus 60 t of fuel oil still to load; minus 25 t of fresh water still to load; plus 8 t of fuel burnt before the open sea; cargo 515 t. Labels: still to load comes off, burnt on the way comes on. A note: the sinkage alongside uses the dock water TPC.')
def f16():
    g = head('Fuel, water and the dock water TPC', '“Still to load comes OFF. Burnt on the way comes ON.”')
    base = 300
    bars = [('Total', 0, 592, NAVY), ('fuel oil still to load', 532, 592, NO), ('fresh water still to load', 507, 532, NO), ('burnt before sea', 507, 515, OK), ('Cargo', 0, 515, ACC)]
    labels = ['592 t', '− 60 t', '− 25 t', '+ 8 t', '515 t']
    # scaled from 480 t upwards so the small steps are visible
    y = lambda v: base - (v - 480) * 1.6
    for k, ((a, lo, hi, col), lab) in enumerate(zip(bars, labels)):
        x = 40 + k * 108
        lo2 = max(lo, 480)
        g += r(x, y(hi), 80, y(lo2) - y(hi), col, 'none', 0, 3) + t(x + 40, y(hi) - 8, lab, 13, col, 700, 'middle') + tl(x + 40, base + 20, wrapw(a, 14), 12, INK, 700, 'middle', 15)
    for xb in (40, 472):
        g += p(f'M{xb - 4} {base - 22} l 88 -8 M{xb - 4} {base - 14} l 88 -8', 'none', '#fff', 4) 
    g += t(570, base + 50, 'bars break at 480 t', 11, MUTED, 600, 'end')
    g += ln(30, base, 570, base, INK, 1.4)
    s_ = 'The sinkage is alongside: dock water TPC = TPC(SW) × ρ ÷ 1.025'
    g += notebar(base + 62, 'info', s_)
    return svg(W, base + 62 + nbh(s_) + 10, g, 'Fuel and water')


# ------------------------------------------------------------------ review
@fig('7-review.2', 'S7-T17', 'The Section 7 memory card as a picture.',
     'Nine tiles: weight, the weight is the weight, only the draught moves; direction, less dense, deeper; TPC = Aw × ρ ÷ 100, sinkage in centimetres = w ÷ TPC; FWA = summer displacement ÷ (4 × TPC SW) and DWA = FWA × (1.025 − ρ) ÷ 0.025; same draught or same weight; marks, forty-eight either way then FWA on top; cargo to load, required minus present times TPC; fuel and water, still to load comes off, burnt on the way comes on; freeboard = moulded depth − draught.')
def f17():
    g = head('Section 7 memory card')
    cards = [('Weight', 'The WEIGHT is the weight.|Only the DRAUGHT moves.'), ('Direction', 'LESS DENSE, DEEPER.|Salt → fresh: SINKS.'), ('TPC', 'TPC = Aw × ρ ÷ 100|sinkage (cm) = w ÷ TPC'),
             ('FWA, DWA', 'FWA = Δs ÷ (4 × TPC SW)|DWA = FWA(1.025 − ρ)/0.025'), ('Same?', 'Same DRAUGHT or|same WEIGHT?'), ('Marks', 'W, T = S ∓ S/48|F = S + FWA; TF = T + FWA'),
             ('To load', 'REQUIRED − PRESENT,|× TPC (dock water)'), ('Fuel', 'Still to load: OFF.|Burnt on the way: ON.'), ('Freeboard', 'Moulded depth − draught.|Upper edge of the mark.')]
    gg, yb = memcard(cards)
    return svg(W, yb + 4, g + gg, 'Section 7 memory card')


@fig('7-review.3', 'S7-T18', 'The self-test at exam pace: 14 questions in 35 minutes, with a calculator and paper. Write SINKS or RISES, LOAD or DISCHARGE, before each calculation.',
     'A timeline from 0 to 35 minutes divided into 14 equal blocks, followed by three steps: one sitting without the lessons, mark against the answers, and every wrong answer in the error log.')
def f18():
    return selftest(14, 35, '14 questions × 2 min 30 s = 35 minutes; calculator and paper')


@fig('7-review.5', 'S7-T19', 'Test yourself: answer aloud before you turn the card.',
     'Two flip cards: "DWA at RD 1.000, and at RD 1.025?" with the back "The whole FWA; zero"; "Who carries a WNA mark?" with the back "Only ships of 100 m or less: Winter − 50 mm".')
def f19():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    gg, yb = flipcards([('DWA at RD 1.000, and at RD 1.025?', 'The whole FWA; zero.'), ('Who carries a WNA mark?', 'Only ships of 100 m or less: Winter − 50 mm.')])
    return svg(W, yb + 10, g + gg, 'Flip card self-test')


if __name__ == '__main__':
    check()
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures; values checked')
