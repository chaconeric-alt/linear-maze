#!/usr/bin/env python3
"""carbon_materials.py - writes kits/carbon/materials.json: the Carbon House's burned materials (the Carbon House spec,
4 Dec: "Look and materials"). The carbon kit re-skins the War Bunker's, the Bunker's, the Clinic's and the Executive
Floor's models ("reskins" in its kit.json; SPEC 2.1): a model borrowed from those kits takes the carbon kit's material
of the same name. Each is made here from the original, charred: its colour darkened toward soot, grime up, a little
rougher, on the worn shader; screens, lamps and pictures dimmed, not blackened. No Blender needed.

    python3 tools/blender/carbon_materials.py
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
KITS = os.path.join(HERE, '..', '..', 'kits')
SOURCES = ['bunker', 'warbunker', 'clinic', 'executive']
SOOT = (0.075, 0.07, 0.065)
CHAR = 0.42                       # how much of a surface's own colour is left under the soot


def char(p):
    q = dict(p)
    lit = q.get('shader') in ('glow', 'feed', 'stained', 'water') or 'emit' in q or q.get('lit')
    if 'texture' in q:                                  # a picture: its kit's own, tinted darker
        q['texture'] = os.path.relpath(os.path.join(src_root, q['texture']), os.path.join(KITS, 'carbon')).replace(os.sep, '/')
        q['texture'] = 'res://kits/' + q['texture'][3:] if q['texture'].startswith('../') else q['texture']
        if not lit:
            q['color'] = [round(c * 0.55, 3) for c in q.get('color', [1, 1, 1])]
        else:
            q['energy'] = round(float(q.get('energy', 1.0)) * 0.6, 3)
        return q
    if lit:
        q['energy'] = round(float(q.get('energy', 1.0)) * 0.55, 3)
        return q
    col = q.get('color', [0.5, 0.5, 0.5])
    q['color'] = [round(c * CHAR + s * (1 - CHAR) * 0.6, 3) for c, s in zip(col, SOOT)]
    q['grime'] = round(min(1.0, float(q.get('grime', 0.4)) + 0.35), 3)
    q['rough'] = round(min(1.0, float(q.get('rough', 0.6)) + 0.12), 3)
    q['metal'] = round(float(q.get('metal', 0.0)) * 0.6, 3)
    q['shader'] = q.get('shader', 'worn') if q.get('shader') in (None, 'worn') else q['shader']
    return q


out = {}
for k in SOURCES:
    src_root = os.path.join(KITS, k)
    mats = json.load(open(os.path.join(src_root, 'materials.json')))
    for name, p in mats.items():
        if name not in out:
            out[name] = char(p)
with open(os.path.join(KITS, 'carbon', 'materials.json'), 'w') as f:
    json.dump(out, f, indent=1, sort_keys=True)
    f.write('\n')
print('wrote', len(out), 'burned materials')
