"""Puts purpose-drawn figures on teaching screens that have none.
usage: python3 tools/place_screen_figures.py <section> <figures module> <course content.json> [<lessons.json>]
The module's FIGS maps screen id -> (figure id, function, caption, alt). Only screens without a figure are
changed; running it again replaces the figures it placed before (ids starting S<section>-T)."""
import json, sys, importlib, os
sys.path.insert(0, os.path.dirname(__file__))
sec, modname, src = int(sys.argv[1]), sys.argv[2], sys.argv[3]
FIGS = importlib.import_module(modname).FIGS
pre = f'S{sec}-T'

def apply(lessons, prefix):
    done = 0
    for l in lessons:
        for sc in l.get('screens', []):
            f = sc.get('figure')
            if f and str(f.get('id', '')).startswith(pre): sc.pop('figure')
            if sc['id'] in FIGS:
                if sc.get('figure') or sc.get('figures') or '"src"' in json.dumps(sc):
                    raise SystemExit(f'{sc["id"]} already has a figure')
                fid, _, cap, alt = FIGS[sc['id']]
                sc['figure'] = {'id': fid, 'src': f'{prefix}figs/{fid}.svg', 'caption': cap, 'alt': alt, 'added': True}
                done += 1
    return done

raw = open(src, encoding='utf8').read(); d = json.loads(raw); n = apply(d['lessons'], '')
missing = set(FIGS) - {sc['id'] for l in d['lessons'] for sc in l.get('screens', [])}
if missing: raise SystemExit(f'screens not found: {sorted(missing)}')
open(src, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, indent=1) if '\n' in raw[:200] else json.dumps(d, ensure_ascii=False, separators=(',', ':')))
if len(sys.argv) > 4:
    L = json.load(open(sys.argv[4], encoding='utf8')); m = apply(L[sec]['lessons'], f'content/s{sec}/')
    open(sys.argv[4], 'w', encoding='utf8').write(json.dumps(L, ensure_ascii=False, separators=(',', ':')))
    assert m == n, (m, n)
print('placed', n, 'figures in section', sec)
