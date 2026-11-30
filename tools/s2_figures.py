"""Section 2 teaching-screen figures (purpose-drawn, 10/11/2026). usage: python3 tools/s2_figures.py <out dir>
Each figure illustrates only what its screen's text says; FIGS maps screen id -> (figure id, function, caption, alt)."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from figlib import *

FIGS = {}


def fig(screen, fid, caption, alt):
    def deco(fn):
        FIGS[screen] = (fid, fn, caption, alt); return fn
    return deco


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


# ---------------- Start here ----------------
@fig('2-intro.2', 'S2-T01', 'Section 2 has two halves: conduct in a scheme (Rule 10, outcome 2a) and the information behind the plan (the routeing publications, outcome 2b).',
     'A ship in the eastbound lane of a traffic separation scheme. Left box: 2a conduct, Rule 10: which lane, how to join, leave or cross. Right box: 2b information, IMO Ships’ Routeing, Admiralty Routeing Charts, Mariners’ Routeing Guides and other guides: where the lanes are, what to report and to whom, the weather on the ocean leg.')
def f01():
    g = head('Section 2: conduct and information')
    g += r(20, 52, 560, 120, SEA, 'none', 0, 10)
    g += r(20, 84, 560, 26, '#d8e9f7', 'none', 0, 0) + r(20, 110, 560, 12, '#f4d9ec', 'none', 0, 0) + r(20, 122, 560, 26, '#d8e9f7', 'none', 0, 0)
    g += p('M140 97 L80 97 M92 89 L80 97 L92 105', 'none', MAG, 2.4) + p('M460 135 L520 135 M508 127 L520 135 L508 143', 'none', MAG, 2.4)
    g += ship_icon(300, 135, 90, 1) + t(300, 70, 'In and around a traffic separation scheme', 12.5, NAVY, 700, 'middle')
    g += box(20, 186, 270, 150, '2a  Conduct: Rule 10', 'Which lane to be in, and how to join, leave or cross it.', LIGHT)
    g += box(310, 186, 270, 150, '2b  Information', 'Where the lanes are, what to report and to whom, the weather on the ocean leg: IMO Ships’ Routeing, Admiralty Routeing Charts, Mariners’ Routeing Guides and other guides.', ACCBG, WARN)
    return svg(W, 350, g, 'Section 2 overview')


@fig('2-intro.3', 'S2-T02', 'The question formats the examiner described for Section 2.',
     'Two columns. 2a: multiple choice on a TSS diagram with four or five vessels, which is not complying with Rule 10; multiple response, which vessels may enter the separation zone. 2b: multiple response on what Ships’ Routeing contains; multiple response on what a routeing chart gives, including dew point on the insets at the bottom right; multiple choice on a chart symbol such as dotted arrows. Matching or pairing may be used in both.')
def f02():
    g = head('How Section 2 is examined')
    g += r(20, 52, 270, 300, LIGHT, 'none', 0, 10) + r(20, 52, 270, 36, NAVY, 'none', 0, 10) + t(36, 76, '2a  Rule 10', 15, '#fff', 700)
    # mini diagram
    g += r(36, 100, 238, 70, SEA, 'none', 0, 6) + r(36, 124, 238, 14, '#f4d9ec', 'none', 0, 0) + p('M110 104 L90 104 M96 100 L90 104 L96 108', 'none', MAG, 1.6) + p('M200 166 L220 166 M214 162 L220 166 L214 170', 'none', MAG, 1.6)
    for k, (x, y, h) in enumerate([(70, 112, 270), (130, 112, 270), (190, 150, 90), (240, 131, 90)]):
        g += ship_icon(x, y, h, 0.7) + t(x, y - 10, str(k + 1), 10, INK, 700, 'middle')
    g += tl(36, 192, ['Multiple choice on a diagram:', 'which vessel is NOT complying?'], 13, INK, 600, lh=17)
    g += tl(36, 244, ['Multiple response:', 'which vessels may enter', 'the separation zone?'], 13, INK, 600, lh=17)
    g += r(310, 52, 270, 300, ACCBG, 'none', 0, 10) + r(310, 52, 270, 36, ACC, 'none', 0, 10) + t(326, 76, '2b  Publications', 15, INK, 700)
    g += tl(326, 112, ['Multiple response: what is in', 'IMO Ships’ Routeing?', '(far more than TSS)'], 13, INK, 600, lh=17)
    g += tl(326, 176, ['Multiple response: what is on', 'the routeing chart?', '(dew point: insets, bottom right)'], 13, INK, 600, lh=17)
    g += tl(326, 240, ['Multiple choice: a chart symbol,', 'e.g. the dotted arrows'], 13, INK, 600, lh=17)
    g += r(20, 366, 560, 40, '#fff', NAVY, 1.4, 9) + t(300, 392, 'Matching or pairing may be used in both', 14, NAVY, 700, 'middle')
    return svg(W, 420, g, 'Section 2 question formats')


@fig('2-intro.4', 'S2-T03', 'A four-step routine for diagram questions: picture first, options last.',
     'Four numbered steps: find the lanes and their flow arrows; read what each vessel is (type, length, where she is going); ask which clause of Rule 10 applies to each; only then read the options. A note: "None of the given options" is occasionally correct.')
def f03():
    g = head('A routine for diagram questions')
    steps = [('Find the lanes and their flow arrows', None), ('Read what each vessel is', 'type, length, where she is going'), ('Which clause of Rule 10 applies to each?', None), ('Only then read the options', 'most wrong answers judge a vessel before reading what she is')]
    g += flow_v(20, 56, 560, steps, gap=14, h=60)
    y = 56 + 4 * 74 + 4
    g += r(20, y, 560, 44, ACCBG, 'none', 0, 9) + t(300, y + 28, '"None of the given options" is occasionally correct', 14, WARN, 700, 'middle')
    return svg(W, y + 58, g, 'Diagram question routine')


@fig('2-intro.8', 'S2-T04', 'An IMO-adopted measure is either recommended (advised to follow) or mandatory for the ships it applies to. Check the status in IMO Ships’ Routeing.',
     'A box "adopted by the IMO" splitting into two: recommended, advised by the IMO, not to be ignored, for example a recommended track or a two-way route recommended for all ships; mandatory for the ships it names, must be complied with, for example some ship reporting systems, mandatory routeing systems and no anchoring areas. Below: check the status in IMO Ships’ Routeing, not from the chart.')
def f04():
    g = head('Adopted: recommended or mandatory?')
    g += r(170, 52, 260, 46, NAVY, 'none', 0, 10) + t(300, 81, 'Adopted by the IMO', 15, '#fff', 700, 'middle')
    g += arrow(250, 98, 150, 130, MUTED) + arrow(350, 98, 450, 130, MUTED)
    g += r(20, 132, 270, 190, LIGHT, 'none', 0, 10) + t(36, 158, 'Recommended', 16, NAVY, 700) + tl(36, 182, ['The IMO advises ships to follow it.', 'Not to be ignored.'], 13, INK, lh=17)
    ck, _ = checklist(36, 238, [(None, 'A recommended track'), (None, 'A two-way route recommended for all ships')], 240, 24, 12.5)
    g += ck
    g += r(310, 132, 270, 190, NOBG, 'none', 0, 10) + t(326, 158, 'Mandatory', 16, NO, 700) + tl(326, 182, ['Must be complied with by the', 'ships it applies to.'], 13, INK, lh=17)
    ck, _ = checklist(326, 238, [(None, 'Some ship reporting systems'), (None, 'Mandatory routeing systems'), (None, 'Mandatory no anchoring areas')], 240, 24, 12.5)
    g += ck
    g += r(20, 336, 560, 44, ACCBG, 'none', 0, 9) + t(300, 363, 'Check the status in IMO Ships’ Routeing, not by guessing from the chart', 13.5, WARN, 700, 'middle')
    return svg(W, 394, g, 'Recommended or mandatory')


@fig('2-intro.11', 'S2-T05', 'The memory aid: routeing separates traffic, simplifies its flow, or keeps ships away from danger or sensitive areas. It does not give right of way, rank ships by size or shorten passages.',
     'The IMO objectives grouped by the memory aid. Separates: opposing streams of traffic; less danger of collision between crossing traffic and ships in the lanes. Simplifies: traffic flow in converging areas; organised flow in areas of offshore exploration. Keeps clear: of dangerous or undesirable areas and environmentally sensitive areas, of grounding where depths are uncertain or critical, and traffic clear of or through fishing grounds. Below, crossed: right of way, ranking by size, shorter passages.')
def f05():
    g = head('Routeing separates, simplifies, keeps clear')
    cols = [('SEPARATES', BLUE, ['Opposing streams of traffic', 'Less danger between crossing traffic and ships in the lanes']),
            ('SIMPLIFIES', OK, ['Traffic flow in converging areas', 'Organised flow in offshore exploration areas']),
            ('KEEPS CLEAR', ACC, ['Of dangerous or undesirable areas', 'Of environmentally sensitive areas', 'Of grounding where depths are uncertain or critical', 'Clear of, or through, fishing grounds'])]
    for k, (a, col, items) in enumerate(cols):
        x = 20 + k * 190
        g += r(x, 52, 180, 270, LIGHT, 'none', 0, 10) + r(x, 52, 180, 38, col, 'none', 0, 10) + t(x + 90, 77, a, 14.5, '#fff' if col != ACC else INK, 700, 'middle')
        y = 112
        for s2 in items:
            ls = wrapw(s2, 20)
            g += c(x + 16, y - 4, 3.5, col, col, 0) + tl(x + 26, y, ls, 12.5, INK, 600, lh=15.5); y += len(ls) * 15.5 + 14
    g += r(20, 336, 560, 82, NOBG, 'none', 0, 10) + t(36, 360, 'Not what routeing is for (distractors):', 13.5, NO, 700)
    for k, s2 in enumerate(['Right of way', 'Ranking ships by size', 'Shorter passages']):
        g += cross(46 + k * 180, 390, 0.6) + t(64 + k * 180, 395, s2, 13, INK, 600)
    return svg(W, 432, g, 'Objectives of routeing')


@fig('2-intro.15', 'S2-T06', 'Three pairs that look alike on the chart. Ask what each measure is for.',
     'Three rows, each a pair. Deep-water route, accurately surveyed for clearance of the sea bottom, versus recommended track, specially examined for dangers. Two-way route, defined limits, two-way traffic, through difficult waters, versus recommended route, undefined width, often centre-line buoys. Precautionary area, navigate with particular caution, a direction of flow may be recommended, versus area to be avoided, to be avoided by all ships or certain classes.')
def f06():
    g = head('Three pairs that cause most errors', 'Ask what it is FOR: depth, dangers, traffic, or keeping ships out')
    pairs = [(('Deep-water route', 'SURVEYED for bottom clearance'), ('Recommended track', 'EXAMINED for dangers')),
             (('Two-way route', 'defined limits; two-way traffic; difficult waters'), ('Recommended route', 'undefined width; often centre-line buoys')),
             (('Precautionary area', 'particular caution; flow may be recommended'), ('Area to be avoided', 'avoided by all ships, or certain classes'))]
    for k, (a, b) in enumerate(pairs):
        y = 76 + k * 108
        g += r(20, y, 262, 96, LIGHT, 'none', 0, 9) + t(34, y + 26, a[0], 15, NAVY, 700) + tl(34, y + 50, wrapw(a[1], 32), 13, INK, lh=16)
        g += t(300, y + 54, 'vs', 13, MUTED, 700, 'middle')
        g += r(318, y, 262, 96, ACCBG, 'none', 0, 9) + t(332, y + 26, b[0], 15, WARN, 700) + tl(332, y + 50, wrapw(b[1], 32), 13, INK, lh=16)
    return svg(W, 76 + 3 * 108 + 6, g, 'Routeing measures compared')


# ---------------- 2a ----------------
@fig('2a.3', 'S2-T07', 'Rule 10(a) to (e): the qualifier in each clause is what the wrong options change or drop.',
     'Five rows, one per clause, each with its key words highlighted: (a) adopted by the IMO, does not relieve any vessel of any other rule; (b) general direction of flow, so far as practicable keep clear, normally join or leave at the termination, as small an angle as practicable; (c) so far as practicable avoid crossing, on a HEADING as nearly as practicable at right angles; (d) not when she can safely use the lane: 3 classes, 4 places, 1 danger; (e) shall not normally enter the separation zone: cross, join or leave, emergency, fishing.')
def f07():
    g = head('Rule 10(a)–(e): watch the qualifier')
    rows = [('a', 'Applies to schemes', ['ADOPTED by the IMO'], 'and relieves no vessel of any other rule'),
            ('b', 'Using a scheme', ['general direction', 'so far as practicable', 'normally', 'as small an angle'], 'lane, direction, joining and leaving'),
            ('c', 'Crossing', ['so far as practicable avoid', 'HEADING', 'as nearly as practicable'], 'at right angles to the flow'),
            ('d', 'Inshore traffic zone', ['can SAFELY use the lane'], '3 classes + 4 places + 1 danger'),
            ('e', 'Separation zone', ['shall not NORMALLY enter'], 'cross, join or leave, emergency, fishing')]
    y = 52
    for L2, a, quals, b in rows:
        cg, ye = chips(84, y + 34, quals, 490, ACC, INK, 12)
        hh = ye - y + 6
        g += r(20, y, 560, hh, LIGHT, 'none', 0, 9) + r(20, y, 52, hh, NAVY, 'none', 0, 9) + t(46, y + hh / 2 + 7, L2, 20, '#fff', 700, 'middle')
        g += t(84, y + 22, a, 14, NAVY, 700) + t(84 + len(a) * 7.8 + 10, y + 22, b, 12, MUTED)
        g += cg; y += hh + 10
    return svg(W, y + 4, g, 'Rule 10 a to e qualifiers')


@fig('2a.4', 'S2-T08', 'Rule 10(f) to (l): who each clause is about. (i) protects ANY vessel in a lane; (j) protects a POWER-DRIVEN vessel; (k) and (l) exempt RAM vessels only to the extent necessary.',
     'Seven rows: (f) any vessel near the terminations, particular caution; (g) any vessel, so far as practicable avoid anchoring in a scheme or near its ends; (h) a vessel not using the scheme, as wide a margin as practicable; (i) a vessel engaged in fishing shall not impede any vessel following a lane; (j) a vessel under 20 m or a sailing vessel shall not impede a power-driven vessel following a lane; (k) RAM, maintenance of safety of navigation, exempt to the extent necessary; (l) RAM, submarine cable work, exempt to the extent necessary.')
def f08():
    g = head('Rule 10(f)–(l): who it is about')
    rows = [('f', 'Any vessel near the ends', 'particular caution'), ('g', 'Any vessel', 'so far as practicable avoid anchoring in it or near its ends'),
            ('h', 'Not using the scheme', 'as wide a margin as practicable'), ('i', 'Fishing', 'shall not impede ANY vessel following a lane'),
            ('j', 'Under 20 m, or sailing', 'shall not impede the safe passage of a POWER-DRIVEN vessel in a lane'), ('k', 'RAM: safety of navigation work', 'exempt to the extent necessary'),
            ('l', 'RAM: submarine cable work', 'exempt to the extent necessary')]
    y = 52
    for L2, a, b in rows:
        hl = L2 in 'ij'
        g += r(20, y, 560, 50, ACCBG if hl else LIGHT, 'none', 0, 9) + r(20, y, 46, 50, NAVY, 'none', 0, 9) + t(43, y + 32, L2, 18, '#fff', 700, 'middle')
        g += t(78, y + 21, a, 14, NAVY, 700) + t(78, y + 40, b, 12.5, INK)
        y += 58
    g += t(20, y + 12, 'K: Keeping the scheme safe.  L: Laying cable.', 13, MUTED, 600)
    return svg(W, y + 26, g, 'Rule 10 f to l')


# ---------------- 2b ----------------
@fig('2b.3', 'S2-T09', 'IMO Ships’ Routeing is organised in Parts A to H: far more than traffic separation schemes.',
     'Eight tabbed parts: A general provisions, B traffic separation schemes and inshore traffic zones, C deep-water routes, D areas to be avoided, E other routeing measures (recommended tracks and routes, two-way routes, precautionary areas, recommended directions of flow), F associated rules and recommendations, G mandatory ship reporting systems, mandatory routeing systems and no anchoring areas, H archipelagic sea lanes.')
def f09():
    g = head('IMO Ships’ Routeing: Parts A–H', '2025 edition')
    parts = [('A', 'General provisions', 'objectives, definitions, procedures'), ('B', 'TSS and ITZ', 'every scheme, with coordinates'), ('C', 'Deep-water routes', 'limits and depths'),
             ('D', 'Areas to be avoided', 'by all ships or certain classes'), ('E', 'Other routeing measures', 'tracks, routes, two-way routes, etc.'),
             ('F', 'Associated rules', 'for particular areas and straits'), ('G', 'Mandatory systems', 'reporting, routeing, no anchoring'), ('H', 'Archipelagic sea lanes', None)]
    for k, (L2, a, b) in enumerate(parts):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 76 + row * 74
        g += r(x, y, 276, 64, LIGHT, 'none', 0, 9) + r(x, y, 44, 64, NAVY if L2 != 'B' else MAG, 'none', 0, 9) + t(x + 22, y + 40, L2, 19, '#fff', 700, 'middle')
        g += t(x + 56, y + 26, a, 14, NAVY, 700) + (t(x + 56, y + 46, b, 12, INK) if b else '')
    g += r(20, 376, 560, 40, ACCBG, 'none', 0, 9) + t(300, 402, '"MORE THAN TSS": schemes are only Part B', 14, WARN, 700, 'middle')
    return svg(W, 430, g, 'Ships Routeing parts')


@fig('2b.4', 'S2-T10', 'In IMO Ships’ Routeing, and the favourite distractors that are not.',
     'Left, ticked: TSS and ITZ, deep-water routes, areas to be avoided, no anchoring areas, precautionary areas, two-way routes, recommended tracks and routes, archipelagic sea lanes, mandatory ship reporting systems. Right, crossed: tidal predictions and stream rates, weather, wind, dew point and ocean currents, light characteristics, pilot boarding arrangements, port facilities.')
def f10():
    g = head('In Ships’ Routeing, or not?')
    g += r(20, 52, 270, 330, OKBG, 'none', 0, 10) + t(36, 78, 'In it', 15, OK, 700)
    ck, _ = checklist(36, 108, [(True, s2) for s2 in ['TSS and ITZ', 'Deep-water routes', 'Areas to be avoided', 'No anchoring areas', 'Precautionary areas', 'Two-way routes', 'Recommended tracks and routes', 'Archipelagic sea lanes', 'Mandatory ship reporting systems']], 240, 28, 13)
    g += ck
    g += r(310, 52, 270, 330, NOBG, 'none', 0, 10) + t(326, 78, 'Not in it (distractors)', 15, NO, 700)
    ck, _ = checklist(326, 108, [(False, s2) for s2 in ['Tidal predictions, stream rates', 'Weather, wind, dew point', 'Ocean current data', 'Light characteristics', 'Pilot boarding arrangements', 'Port facilities']], 240, 28, 13)
    g += ck
    g += t(300, 404, 'Measures adopted after the edition reach the charts through Notices to Mariners.', 12.5, MUTED, 400, 'middle')
    return svg(W, 418, g, 'In or not in Ships Routeing')


@fig('2b.24', 'S2-T11', 'Not on a routeing chart, and where to find it instead.',
     'Arrows from items not on the routeing chart to the publication that gives them: pilot boarding to the List of Radio Signals and the Sailing Directions; lights to the List of Lights; TSS coordinates to IMO Ships’ Routeing; port details to the Sailing Directions. A note: the current arrows on a routeing chart are ocean currents, never a coastal tidal stream.')
def f11():
    g = head('Not on the routeing chart: look here instead')
    rows = [('Pilot boarding positions', 'List of Radio Signals; Sailing Directions'), ('Light characteristics', 'List of Lights'), ('TSS coordinates', 'IMO Ships’ Routeing'), ('Port details', 'Sailing Directions')]
    for k, (a, b) in enumerate(rows):
        y = 56 + k * 70
        g += r(20, y, 230, 56, NOBG, 'none', 0, 9) + cross(40, y + 28, 0.6) + t(60, y + 33, a, 13.5, INK, 700)
        g += arrow(254, y + 28, 300, y + 28, MUTED, 2)
        g += r(304, y, 276, 56, LIGHT, 'none', 0, 9) + tl(318, y + 33 - (len(wrapw(b, 32)) - 1) * 8, wrapw(b, 32), 13.5, NAVY, 700, lh=16)
    y = 56 + 4 * 70 + 4
    g += r(20, y, 560, 62, ACCBG, 'none', 0, 9) + tl(34, y + 24, ['The current arrows are OCEAN currents. They never give the', 'tidal stream at a coastal position or a time.'], 13.5, WARN, 700, lh=18)
    return svg(W, y + 76, g, 'Not on a routeing chart')


@fig('2b.27', 'S2-T12', 'The ten numbered panels of the Mariners’ Routeing Guide (Chart 5500).',
     'Ten numbered tiles with the panel titles: 1 passage planning using this guide; 2 routeing: general rules and recommendations; 3 routeing: special rules and recommendations; 4 passage planning: special classes of vessel; 5 oil and dangerous cargoes: marine pollution; 6 radio reporting systems applying to through traffic; 7 reporting to a port of destination in the area; 8 maritime radio services; 9 pilot services; 10 tidal information and services.')
def f12():
    g = head('Chart 5500: the ten panels')
    panels = ['Passage planning using this guide', 'Routeing: general rules and recommendations', 'Routeing: special rules and recommendations', 'Passage planning: special classes of vessel',
              'Oil and dangerous cargoes: marine pollution', 'Radio reporting systems applying to through traffic', 'Reporting to a port of destination in the area', 'Maritime radio services', 'Pilot services', 'Tidal information and services']
    for k, s2 in enumerate(panels):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 52 + row * 64
        g += r(x, y, 276, 54, LIGHT, 'none', 0, 9) + badge(x + 24, y + 27, k + 1, NAVY)
        ls = wrapw(s2, 30)
        g += tl(x + 48, y + 24 + (8 if len(ls) == 1 else 0), ls, 13, INK, 600, lh=16)
    return svg(W, 52 + 5 * 64 + 4, g, 'Mariners Routeing Guide panels')


@fig('2b.28', 'S2-T13', 'What the guide stresses: no privilege on a through route, safe speed, good fixes, and the deep-draught depth sum.',
     'Left: a ship in a lane with the note "no special privilege or right of way; safe speed", ticks for good chart fixes and parallel indexing rather than buoys alone and for using the full width of the lanes, and notes that the flow-lines are not all official routes and the guide is only as good as its last correction. Right: a cross-section with the under-keel allowance shown as water under the keel: required depth equals draught plus the recommended under-keel allowance; height of tide needed equals required depth minus charted depth.')
def f13():
    g = head('What the guide stresses')
    g += r(20, 52, 290, 330, LIGHT, 'none', 0, 10)
    g += r(36, 66, 258, 44, NAVY, 'none', 0, 8) + tl(48, 84, ['On a through route: no privilege,', 'no right of way; safe speed'], 12.5, '#fff', 700, lh=15)
    ck, _ = checklist(36, 140, [(True, 'Good chart fixes and parallel indexing, not buoys alone'), (True, 'Use the full width of the lanes'), (None, 'The flow-lines are not all official routes'),
                                (None, 'Only as good as its last correction')], 262, 26, 13)
    g += ck
    g += r(326, 52, 254, 330, SEA, 'none', 0, 10) + t(340, 76, 'Deep-draught ship', 14, NAVY, 700)
    x0, sea, dat, bed = 360, 112, 190, 300
    g += ln(x0 - 20, sea, 570, sea, BLUE, 2) + t(568, sea - 6, 'sea level', 11, BLUE, 700, 'end')
    g += ln(x0 - 20, dat, 570, dat, INK, 1.4, ' stroke-dasharray="6 4"') + t(568, dat + 14, 'chart datum', 11, INK, 700, 'end')
    g += p(f'M{x0 - 20} {bed} H570 V{bed + 16} H{x0 - 20} Z', '#c9b48a', 'none', 0) + ln(x0 - 20, bed, 570, bed, '#8c6d41', 2.4)
    g += r(x0 - 10, sea, 46, 130, NAVY, 'none', 0, 0) + r(x0 - 10, sea + 130, 46, 58, '#bfe3cc', OK, 1.4, 0, ' stroke-dasharray="4 3"') + t(x0 + 13, sea + 70, 'Draught', 10.5, '#fff', 700, 'middle') + t(x0 + 13, sea + 156, 'UKA', 11, OK, 700, 'middle') + t(x0 + 13, sea + 170, '(water)', 9.5, OK, 600, 'middle')
    g += arrow(410, sea + 2, 410, bed - 2, NO, 1.6) + arrow(410, bed - 2, 410, sea + 2, NO, 1.6) + tl(416, 236, ['Required', 'depth'], 11.5, NO, 700, 'start', 13)
    g += arrow(490, dat + 2, 490, bed - 2, INK, 1.4) + arrow(490, bed - 2, 490, dat + 2, INK, 1.4) + tl(496, 250, ['Charted', 'depth'], 11.5, INK, 700, lh=13)
    g += arrow(490, sea + 2, 490, dat - 2, BLUE, 1.4) + arrow(490, dat - 2, 490, sea + 2, BLUE, 1.4) + tl(496, 146, ['Tide', 'needed'], 11.5, BLUE, 700, lh=13)
    g += tl(340, 340, ['Required depth = draught + UKA', 'Tide needed = required − charted'], 12, INK, 700, lh=16)
    return svg(W, 396, g, 'What the guide stresses')


@fig('2b.32', 'S2-T14', 'The supporting publications and what each gives you.',
     'Seven tiles: Ocean Passages for the World, recommended ocean routes with distances; Sailing Directions, coastal and port approach detail; List of Radio Signals, radio and weather services, and in Volume 6 pilots, VTS and reporting; List of Lights and Fog Signals, light characteristics and fog signals; Notices to Mariners, weekly corrections and the Annual Summary; Tidal Stream Atlases, hourly streams; ECDIS and ENCs, routeing measures with the same meaning, the plan still checked against the publications.')
def f14():
    g = head('The other guides and publications')
    pubs = [('Ocean Passages for the World', 'recommended ocean routes, with distances'), ('Sailing Directions', 'coast and port approach detail the chart cannot show'),
            ('List of Radio Signals', 'radio and weather services; Vol 6: pilots, VTS, reporting'), ('List of Lights and Fog Signals', 'light characteristics, fog signals'),
            ('Notices to Mariners', 'weekly corrections; the Annual Summary'), ('Tidal Stream Atlases', 'hourly tidal stream directions and rates'),
            ('ECDIS and ENCs', 'routeing measures with the same meaning; still check the plan against the publications')]
    gg, yb = tile_grid(pubs, 52, 2, 82)
    return svg(W, yb + 4, g + gg, 'Supporting publications')


@fig('2b.33', 'S2-T15', 'The two pairs most often confused: Ocean Passages DESCRIBES the route, the Routeing Chart SHOWS the climate; Ships’ Routeing is the worldwide authority, the Mariners’ Routeing Guide is one area on one sheet.',
     'Two rows of paired cards. Ocean Passages for the World: describes the recommended route in words, with its distance; versus the Routeing Chart: shows the month’s climate. IMO Ships’ Routeing: the authority on every IMO measure worldwide; versus the Mariners’ Routeing Guide: one congested area on one sheet. Below: Cape Town to Santos, the routeing chart for the month, Ocean Passages, the List of Radio Signals for Santos, the Sailing Directions for the approach and the latest Notices to Mariners.')
def f15():
    g = head('Choosing the publication: two pairs')
    pairs = [(('Ocean Passages for the World', 'DESCRIBES the route in words, with its distance'), ('Routeing Chart', 'SHOWS the month’s climate')),
             (('IMO Ships’ Routeing', 'the authority on every IMO measure, worldwide'), ('Mariners’ Routeing Guide', 'one congested area on one sheet'))]
    for k, (a, b) in enumerate(pairs):
        y = 52 + k * 112
        g += r(20, y, 262, 100, LIGHT, 'none', 0, 9) + t(34, y + 26, a[0], 14.5, NAVY, 700) + tl(34, y + 50, wrapw(a[1], 32), 13, INK, lh=16)
        g += t(300, y + 54, 'vs', 13, MUTED, 700, 'middle')
        g += r(318, y, 262, 100, ACCBG, 'none', 0, 9) + t(332, y + 26, b[0], 14.5, WARN, 700) + tl(332, y + 50, wrapw(b[1], 32), 13, INK, lh=16)
    y = 284
    g += r(20, y, 560, 132, SEA, 'none', 0, 10) + t(36, y + 26, 'Cape Town to Santos', 14.5, NAVY, 700)
    cg, _ = chips(36, y + 40, ['Routeing Chart for the month', 'Ocean Passages', 'List of Radio Signals: Santos', 'Sailing Directions: approach', 'latest Notices to Mariners'], 528, BLUE, '#fff', 12.5)
    return svg(W, y + 146, g + cg, 'Choosing the publication')


# ---------------- Review ----------------
@fig('2-review.2', 'S2-T16', 'The Section 2 memory card as a picture.',
     'Eight tiles with the memory-card phrases: Rule 10 tells you where to go, not who gives way; right lane, right way, in at the ends or at a small angle; heading, not track; 3 classes plus 4 places plus 1 danger; separation zone: cross, join or leave, emergency, fish; K for keeping the scheme safe, L for laying cable; more than TSS, examined or surveyed; rules or weather, dew point look bottom right.')
def f16():
    g = head('Section 2 memory card')
    cards = [('2a', 'Rule 10 tells you WHERE to go, not WHO gives way'), ('2a', 'Right lane, right way; in at the ends or at a SMALL angle'), ('2a', 'HEADING, not track'),
             ('2a', '3 classes + 4 places + 1 danger'), ('2a', 'Separation zone: CROSS, JOIN or LEAVE, EMERGENCY, FISH'), ('2a', 'K for Keeping the scheme safe. L for Laying cable.'),
             ('2b', 'MORE THAN TSS. EXAMINED or SURVEYED?'), ('2b', 'RULES or WEATHER? DEW POINT? LOOK BOTTOM RIGHT.')]
    for k, (ref, s2) in enumerate(cards):
        cc, row = k % 2, k // 2
        x, y = 20 + cc * 284, 52 + row * 86
        g += r(x, y, 276, 76, LIGHT, 'none', 0, 9) + r(x, y, 46, 76, NAVY if ref == '2a' else ACC, 'none', 0, 9) + t(x + 23, y + 44, ref, 15, '#fff' if ref == '2a' else INK, 700, 'middle')
        ls = wrapw(s2, 27)
        g += tl(x + 58, y + 38 - (len(ls) - 1) * 8.5, ls, 13, INK, 700, lh=17)
    return svg(W, 52 + 4 * 86 + 4, g, 'Section 2 memory card')


@fig('2-review.3', 'S2-T17', 'Test yourself: answer aloud before you turn the card.',
     'Two flip cards with front and back: "How do you cross a lane?" and "On a heading as nearly as practicable at right angles to the flow"; "Where is dew point on a routeing chart?" and "Inset 2, bottom right, with mean sea temperature".')
def f17():
    g = head('Test yourself on the card', 'Answer aloud before you turn it')
    for k, (q, a) in enumerate([('How do you cross a lane?', 'On a HEADING as nearly as practicable at right angles to the flow.'),
                                ('Where is dew point on a routeing chart?', 'Inset 2, bottom right, with mean sea temperature.')]):
        y = 80 + k * 150
        g += r(20, y, 250, 124, '#fff', NAVY, 2, 10) + t(36, y + 24, 'FRONT', 11, MUTED, 700) + tl(145, y + 66 - (len(wrapw(q, 24)) - 1) * 9, wrapw(q, 24), 15, NAVY, 700, 'middle', 19)
        g += arrow(280, y + 62, 320, y + 62, ACC, 2.4)
        g += r(330, y, 250, 124, NAVY, 'none', 0, 10) + t(346, y + 24, 'BACK', 11, '#9fb6cf', 700) + tl(455, y + 64 - (len(wrapw(a, 26)) - 1) * 9, wrapw(a, 26), 14, '#fff', 700, 'middle', 18)
    return svg(W, 390, g, 'Flip card self-test')


@fig('2-review.4', 'S2-T18', 'The two exemptions most often confused. Each applies only to a vessel restricted in her ability to manoeuvre and engaged in the operation in the scheme, and only to the extent necessary.',
     'Two cards: K, keeping the scheme safe, a vessel restricted in her ability to manoeuvre engaged in maintaining safety of navigation in a TSS; L, laying cable, the same when laying, servicing or picking up a submarine cable. Below: RAM and engaged in the operation are both needed, and the exemption goes only to the extent necessary.')
def f18():
    g = head('Rule 10(k) and 10(l)')
    for k, (L2, a, b) in enumerate([('K', 'Keeping the scheme safe', 'RAM, engaged in maintaining the safety of navigation in a TSS'), ('L', 'Laying cable', 'RAM, engaged in laying, servicing or picking up a submarine cable within a TSS')]):
        x = 20 + k * 290
        g += r(x, 52, 270, 170, LIGHT, 'none', 0, 10) + c(x + 46, 100, 28, NAVY, 'none', 0) + t(x + 46, 110, L2, 26, '#fff', 700, 'middle')
        g += tl(x + 86, 96, wrapw(a, 20), 15, NAVY, 700, lh=18) + tl(x + 18, 160, wrapw(b, 34), 13, INK, lh=16.5)
    g += r(20, 236, 560, 140, OKBG, 'none', 0, 10) + t(36, 260, 'Exempt only if both apply, and only so far:', 14, OK, 700)
    ck, _ = checklist(36, 290, [(True, 'Restricted in her ability to manoeuvre (not merely showing the signals)'), (True, 'Engaged in the operation, within the scheme'), (None, 'Exempt only to the extent necessary to carry out the operation')], 530, 22, 13.5)
    return svg(W, 390, g + ck, 'Rule 10 exemptions')


@fig('2-review.5', 'S2-T19', 'The sources behind Section 2, from the convention to the correction.',
     'SOLAS V/10, under which routeing systems are adopted and may be made mandatory, leads to IMO Ships’ Routeing, the adopted measures in Parts A to H. Beside it: IRPCS Rule 10 governs conduct in a scheme. Below, separately, the supporting publications, each with its own content: Admiralty Routeing Charts, Mariners’ Routeing Guides, Ocean Passages for the World, Sailing Directions, List of Radio Signals; and Notices to Mariners, which correct charts and publications.')
def f19():
    g = head('Where Section 2 comes from')
    g += r(20, 52, 270, 60, NAVY, 'none', 0, 10) + tl(36, 76, ['SOLAS V/10', 'routeing adopted; may be mandatory'], 13, '#fff', 700, lh=18)
    g += r(310, 52, 270, 60, ACC, 'none', 0, 10) + tl(326, 76, ['IRPCS Rule 10', 'conduct in a scheme'], 13, INK, 700, lh=18)
    g += arrow(155, 112, 155, 132, MUTED, 2)
    g += r(20, 134, 560, 52, LIGHT, 'none', 0, 10) + t(36, 158, 'IMO Ships’ Routeing', 14, NAVY, 700) + t(36, 176, 'the adopted measures, Parts A to H', 12.5, INK)
    g += t(20, 214, 'Supporting publications (each with its own content):', 13, MUTED, 700)
    items = ['Routeing Charts', 'Mariners’ Routeing Guides', 'Ocean Passages (NP136)', 'Sailing Directions', 'List of Radio Signals']
    for k, s2 in enumerate(items):
        cc, row = k % 3, k // 3
        x, y = 20 + cc * 190, 226 + row * 60
        g += r(x, y, 180, 50, SEA, 'none', 0, 8) + tl(x + 12, y + 30 - (len(wrapw(s2, 20)) - 1) * 8, wrapw(s2, 20), 13, NAVY, 700, lh=16)
    g += r(400, 286, 180, 50, NAVY, 'none', 0, 8) + tl(412, 308, ['Notices to Mariners', 'correct charts and books'], 12.5, '#fff', 700, lh=15)
    return svg(W, 350, g, 'Section 2 sources')


@fig('2-review.6', 'S2-T20', 'The self-test at exam pace: 16 questions in 40 minutes, 2 minutes 30 seconds each, then mark it and log every wrong answer.',
     'A timeline from 0 to 40 minutes divided into 16 equal blocks of 2 minutes 30 seconds, followed by three steps: one sitting without the lessons, mark against the answers, and every wrong answer in the error log.')
def f20():
    g = head('Self-test: how to sit it', '16 questions × 2 min 30 s = 40 minutes')
    x0, x1 = 20, 580
    wq = (x1 - x0) / 16
    for k in range(16):
        g += r(x0 + k * wq + 1, 84, wq - 3, 34, NAVY if k % 2 == 0 else BLUE, 'none', 0, 3) + t(x0 + k * wq + wq / 2, 106, str(k + 1), 11.5, '#fff', 700, 'middle')
    for m in (0, 10, 20, 30, 40):
        x = x0 + (x1 - x0) * m / 40
        g += ln(x, 122, x, 130, INK, 1.4) + t(x, 146, f'{m} min', 11.5, MUTED, 400, 'middle' if 0 < m < 40 else ('start' if m == 0 else 'end'))
    g += box(20, 170, 176, 88, 'One sitting', 'No lessons open; the timer runs for 40 minutes', LIGHT, n=20)
    g += arrow(198, 214, 210, 214, MUTED, 2)
    g += box(212, 170, 176, 88, 'Mark it', 'Answers and notes are shown at the end', LIGHT, n=20)
    g += arrow(390, 214, 402, 214, MUTED, 2)
    g += box(404, 170, 176, 88, 'Error log', 'Every wrong answer, on the next screen', ACCBG, WARN, n=20)
    return svg(W, 272, g, 'Self-test pacing')


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'figs'
    os.makedirs(out, exist_ok=True)
    for scr, (fid, fn, cap, alt) in FIGS.items():
        open(os.path.join(out, fid + '.svg'), 'w', encoding='utf8').write(fn())
    print('wrote', len(FIGS), 'figures')
