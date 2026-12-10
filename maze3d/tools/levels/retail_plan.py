#!/usr/bin/env python3
"""retail_plan.py - draws a level's plan from above as a picture: its cells, its windows and openings, and every piece
of furniture's footprint as it is placed and turned (by the model's `solid`), the shop fixtures coloured by what they
are. For the retail bays (Eric, 9 Dec: "think about store layouts, plans and collateral"): a bay's plan to look at
beside walking it.

    python3 tools/levels/retail_plan.py robotorium_a_draft /tmp/plan.png [cell px]
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

import levelkit as lk

FONT = os.path.join(lk.ROOT, 'tools', 'blender', 'fonts', 'BigShoulders-Bold.ttf')
YAW = {'s': 0, 'e': 90, 'n': 180, 'w': -90}           # (the engine's face_yaw, degrees)
COLOURS = [                                          # (the start of a model's id, its colour on the plan)
    ('rt_shop_gondola', (70, 110, 220)), ('rt_shop_wall_bay', (60, 90, 170)), ('rt_shop_checkout', (40, 200, 120)),
    ('rt_shop_fabricator', (170, 90, 220)), ('rt_shop_print_bar', (170, 90, 220)), ('rt_shop_case', (60, 200, 220)),
    ('rt_shop_cabinet', (60, 160, 190)), ('rt_shop_tower', (60, 200, 220)), ('rt_shop_rail', (240, 90, 160)),
    ('rt_shop_table', (230, 170, 60)), ('rt_shop_plinths', (230, 200, 120)), ('rt_shop_endcap', (240, 120, 60)),
    ('rt_shop_bin', (240, 120, 60)), ('rt_shop_marker', (255, 255, 255)), ('rt_shop_queue', (40, 200, 120)),
    ('rt_shop_gallery_rail', (255, 140, 210)), ('rt_shop_arch_rack', (255, 140, 210)), ('rt_shop_waterfall', (255, 140, 210)),
    ('rt_shop_wardrobe', (60, 160, 190)), ('rt_shop_fitting_room', (150, 110, 235)), ('rt_shop_dress_forms', (250, 215, 230)),
    ('rt_shop_mirror', (200, 205, 215)), ('rt_shop_poster_stand', (255, 255, 255)),
]


WRECKED = ('_looted', '_fallen', '_smashed', '_wrecked')       # the wreckage (retail_wreck.py): darker than it was
CEILING = ('rt_wreck_ceiling_hole', 'rt_wreck_lamp_dangling', 'rt_wreck_tiles_hanging', 'rt_wreck_cables')
DEBRIS = (150, 110, 70)


def colour(model):
    if model.startswith('rt_wreck_'):
        return DEBRIS
    c = next((c for p, c in COLOURS if model.startswith(p)), (150, 150, 150))
    return tuple(int(v * 0.55) for v in c) if model.endswith(WRECKED) else c


def footprint(t, meta, cell):
    """The corners (x, z, in metres) of a placed piece's collision box, turned as the engine turns it."""
    s = meta.get('solid') or [0.4, 0.4, 0.4]
    w, d = s[0], s[2]
    off = t.get('offset') or [0, 0, 0]
    cx, cz = (t['at'][0] + 0.5) * cell + off[0], (t['at'][1] + 0.5) * cell + off[2]
    a = math.radians(YAW.get(t.get('face', 's'), 0) + t.get('turn', 0))
    out = []
    for (x, z) in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
        out.append((cx + x * math.cos(a) + z * math.sin(a), cz - x * math.sin(a) + z * math.cos(a)))
    return out


def draw(level_id, out, px=32):
    L = lk.load(lk.GAME, 'levels', level_id + '.json')
    meta = lk.models(L['kit'], *json.load(open(os.path.join(lk.ROOT, 'kits', L['kit'], 'kit.json'))).get('uses', []))
    meta.update(lk.models(L['kit']))
    cell = 4.0
    rows = L['map']
    im = Image.new('RGB', (len(rows[0]) * px, len(rows) * px), (24, 24, 30))
    d = ImageDraw.Draw(im)
    legend = L.get('legend', {})
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            box = [x * px, y * px, (x + 1) * px - 1, (y + 1) * px - 1]
            spec = legend.get(ch, {})
            if ch == '#':
                d.rectangle(box, fill=(55, 55, 62))
            elif spec.get('window'):
                d.rectangle(box, fill=(150, 60, 60) if spec['window'] == 'rt_window_smashed' else (70, 150, 170))
            else:
                d.rectangle(box, fill=(225, 222, 212), outline=(205, 202, 192))
    k = px / cell
    for t in L['things']:
        if 'prop' not in t or t['prop'] not in meta or t.get('level'):
            continue
        pts = [(x * k, z * k) for x, z in footprint(t, meta[t['prop']], cell)]
        if t['prop'] in CEILING:                                    # overhead: its outline only, drawn over the rest
            continue
        d.polygon(pts, fill=colour(t['prop']), outline=(20, 20, 30))
    for t in L['things']:
        if t.get('prop') in CEILING and t['prop'] in meta:
            pts = [(x * k, z * k) for x, z in footprint(t, meta[t['prop']], cell)]
            d.polygon(pts, outline=(220, 50, 50), width=max(1, px // 16))
    for t in L['things']:
        if 'actor' in t:
            x, y = (t['at'][0] + 0.5) * px, (t['at'][1] + 0.5) * px
            d.ellipse([x - px * 0.12, y - px * 0.12, x + px * 0.12, y + px * 0.12], fill=(230, 60, 50))
    for r in L['rooms']:
        x, y, w, h = r['rect']
        size = max(10, px // 2)
        while size > 10 and d.textlength(r['name'], font=ImageFont.truetype(FONT, size)) > w * px - 8:
            size -= 1
        d.text(((x + w / 2) * px, (y + 0.08) * px), r['name'], font=ImageFont.truetype(FONT, size), fill=(20, 20, 30), anchor='ma')
    im = _legend(im, px, any(t.get('prop', '').startswith('rt_wreck_') for t in L['things']))
    im.save(out)
    print('wrote', out, im.size)


def _legend(im, px, wreck=False):
    """A strip under the plan: what each colour is."""
    names = [('gondola', 'rt_shop_gondola'), ('wall shelving', 'rt_shop_wall_bay'), ('checkout', 'rt_shop_checkout'),
             ('fabricator', 'rt_shop_fabricator'), ('case, tower', 'rt_shop_case'), ('cabinet', 'rt_shop_cabinet'),
             ('rail', 'rt_shop_rail'), ('table', 'rt_shop_table'), ('plinths', 'rt_shop_plinths'),
             ('promotion, bin', 'rt_shop_bin'), ('marker, poster', 'rt_shop_marker'),
             ('clothes rack', 'rt_shop_arch_rack'), ('fitting room', 'rt_shop_fitting_room'),
             ('dress forms', 'rt_shop_dress_forms'), ('mirror', 'rt_shop_mirror')]
    if wreck:
        names += [('wrecked (darker)', 'rt_shop_gondola_looted'), ('debris', 'rt_wreck_trash'),
                  ('ceiling damage (outline), smashed window', 'rt_window_smashed')]
    out = Image.new('RGB', (im.width, im.height + (3 if wreck else 2) * px), (24, 24, 30))
    out.paste(im, (0, 0))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(FONT, max(10, px // 2))
    x, y = px // 2, im.height + px // 4
    for label, model in names + [('shopper', None)]:
        if x + px + d.textlength(label, font=f) > out.width:            # the next row
            x, y = px // 2, y + px
        if model == 'rt_window_smashed':
            d.rectangle([x, y, x + px // 2, y + px // 2], outline=(220, 50, 50), fill=(150, 60, 60), width=2)
        elif model:
            d.rectangle([x, y, x + px // 2, y + px // 2], fill=colour(model))
        else:
            d.ellipse([x, y, x + px // 2, y + px // 2], fill=(230, 60, 50))
        d.text((x + px * 0.7, y + px // 4), label, font=f, fill=(225, 222, 212), anchor='lm')
        x += int(px * 0.9 + d.textlength(label, font=f)) + px // 2
    return out


if __name__ == '__main__':
    draw(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 32)
