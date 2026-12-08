#!/usr/bin/env python3
"""robotorium_window_layers.py - cuts SVELTE's window picture into the layers of a window display that looks deep.

Eric's picture (tools/pictures/source/rt_window_svelte.png, 7 Dec: "can it be turned into something that looks 3d in a
window display?") is flat: a chrome mannequin in a blue dress on a plinth, glass spheres with circuit boards in them
hanging on wires, glass cubes along the front, the blue back wall with its swirl of light. Cut apart, each thing goes
on a card of its own at its own depth in the display case (rt_vitrine_svelte, tools/blender/kits_robotorium_lz1.py),
each card made bigger the further back it stands, so that from the promenade the whole lines up as the picture did,
and as you walk past the things slide over one another and over the back wall as things in a real window do.

Into games/havenot/pictures/: rt_win_svelte_back.png (the back wall, everything taken off it and the gaps painted in
from round them: cv2.inpaint) and one picture per card with its outline in its alpha (the colours round it are the
back wall's, so its edge blends into what is behind it): far_a, far_b, far_c (three spheres at the back), figure
(the mannequin on her plinth), near_a, near_b (two spheres in front of her), front (the cubes and the sill). Into
tools/blender/rt_vitrine_svelte.json, where each card stands: its box in the picture (pixels) and its depth (metres
behind the glass). The outlines are drawn by hand (below) and the edges found from colour: a sphere's circle is
fitted to its rim, the mannequin's outline is tightened to where she differs from the wall behind her.

Needs OpenCV (pip install opencv-python-headless). Run from maze3d:

    python3 tools/pictures/robotorium_window_layers.py
"""
import json
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
SRC = os.path.join(HERE, 'source', 'rt_window_svelte.png')
OUT = os.path.join(ROOT, 'games', 'havenot', 'pictures')
LAYOUT = os.path.join(ROOT, 'tools', 'blender', 'rt_vitrine_svelte.json')
FRAME = (20, 15, 1212, 914)             # inside the picture's own navy border: x0, y0, x1, y1

# ---------------------------------------------------------------- the cards: depth behind the glass, in metres
DEPTH = {'back': 1.4, 'far_a': 1.2, 'far_b': 1.1, 'far_c': 1.0, 'figure': 0.78, 'near_a': 0.58, 'near_b': 0.5, 'front': 0.3}
SPHERES = {'far_a': (383, 98, 85, 385), 'far_b': (965, 245, 91, 959), 'far_c': (482, 428, 89, 479),     # x, y, r, its wire
           'near_a': (1073, 442, 95, 1063), 'near_b': (195, 554, 100, 200)}

# the mannequin by hand: head, neck, shoulders, the raised hand, the dress, the legs, the plinth; then the arms
FIGURE = [
    [(735, 54), (760, 58), (772, 75), (774, 100), (768, 125), (757, 140), (745, 145), (725, 145), (712, 140), (704, 130),
     (700, 118), (703, 105), (700, 95), (707, 80), (715, 63)],
    [(733, 138), (754, 138), (760, 196), (728, 196)],
    [(665, 195), (700, 188), (745, 188), (790, 190), (812, 200), (812, 216), (790, 226), (682, 226), (667, 216)],
    [(622, 268), (600, 268), (580, 261), (559, 264), (563, 273), (578, 276), (558, 284), (564, 292), (590, 291), (605, 301), (627, 293)],
    [(682, 220), (787, 220), (799, 240), (791, 262), (776, 300), (775, 330), (784, 370), (791, 410), (784, 442), (770, 462),
     (730, 464), (700, 457), (667, 442), (669, 400), (678, 360), (688, 320), (690, 280), (684, 250)],
    [(652, 445), (700, 445), (690, 470), (693, 500), (710, 550), (727, 600), (757, 650), (770, 700), (774, 750), (774, 798),
     (765, 798), (762, 745), (743, 700), (723, 650), (692, 600), (679, 570), (677, 600), (680, 650), (682, 700), (680, 750),
     (678, 798), (667, 798), (663, 750), (663, 700), (658, 650), (650, 600), (647, 550), (641, 500), (640, 490)],
    [(620, 798), (812, 798), (812, 830), (834, 830), (834, 893), (606, 893), (606, 830), (620, 830)],
]
ARMS = [([(670, 200), (676, 345)], 22), ([(678, 345), (622, 282)], 18),
        ([(800, 205), (825, 300), (832, 345), (830, 420), (828, 462)], 20)]
NECK, HEM = 232, 468                     # above the hem the wall behind her is lit cream (her chrome too, above the
                                         # shoulders: that much is taken as drawn); below the hem, deep blue
# the cubes along the front, two groups, and the sill they stand on
CUBES = [[(75, 750), (350, 750), (350, 666), (405, 666), (405, 690), (500, 690), (500, 750), (556, 750), (556, 893), (75, 893)],
         [(858, 749), (926, 749), (926, 700), (936, 700), (936, 672), (965, 672), (965, 650), (988, 650), (988, 672), (1020, 672),
          (1020, 749), (1178, 749), (1178, 893), (858, 893)]]
SILL = (20, 892, 1212, 914)


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def poly(mask, pts):
    cv2.fillPoly(mask, [np.array(pts, np.int32)], 255)


def largest(mask):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
    return np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8) if n > 1 else mask


def fit_circle(grey, cx, cy, r):
    """The circle near (cx, cy, r) that lies along the sphere's rim: the most change in brightness round it."""
    gx = cv2.Sobel(grey, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(grey, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    a = np.linspace(0, 2 * np.pi, 180, endpoint=False)
    best = (-1, cx, cy, r)
    for dr in range(-6, 9, 2):
        for dx in range(-8, 9, 2):
            for dy in range(-8, 9, 2):
                xs = np.clip((cx + dx + (r + dr) * np.cos(a)).astype(int), 0, grey.shape[1] - 1)
                ys = np.clip((cy + dy + (r + dr) * np.sin(a)).astype(int), 0, grey.shape[0] - 1)
                s = float(mag[ys, xs].mean())
                if s > best[0]:
                    best = (s, cx + dx, cy + dy, r + dr)
    return best[1:]


def sphere_mask(shape, grey, spec):
    cx, cy, r, wx = spec
    cx, cy, r = fit_circle(grey, cx, cy, r)
    m = np.zeros(shape, np.uint8)
    cv2.circle(m, (cx, cy), r + 4, 255, -1)                                  # the glass and its rim's glow
    top = cy - r
    cv2.rectangle(m, (wx - 7, top - 14), (wx + 7, top + 6), 255, -1)        # the cap it hangs by
    if top - 14 > FRAME[1]:
        cv2.rectangle(m, (wx - 3, FRAME[1]), (wx + 3, top - 14), 255, -1)   # its wire, up to the top
    return m


def figure_mask(im, bg_guess):
    """The mannequin: the outline by hand, then tightened to where she differs from the wall behind her."""
    h, w = im.shape[:2]
    man = np.zeros((h, w), np.uint8)
    for p in FIGURE:
        poly(man, p)
    for pts, width in ARMS:
        cv2.polylines(man, [np.array(pts, np.int32)], False, 255, width)
    lab = lambda x: cv2.cvtColor(x, cv2.COLOR_BGR2LAB).astype(np.float32)
    bg = cv2.GaussianBlur(cv2.inpaint(im, cv2.dilate(man, disc(14)), 14, cv2.INPAINT_TELEA), (0, 0), 3)
    d = np.linalg.norm(lab(im) - lab(bg), axis=2)
    b, g, r = [im[:, :, i].astype(int) for i in range(3)]
    cream = (r > 120) & (g > 105) & (b < g - 12) & (np.abs(r - g) < 45)    # the lit wall: warm and pale
    yy = np.arange(h)[:, None] * np.ones((1, w), int)
    near = cv2.dilate(man, disc(10)) > 0
    fg = (yy < NECK) & (cv2.erode(man, disc(4)) > 0)                        # head and shoulders as drawn, and their edges
    fg |= (yy < NECK) & (cv2.dilate(man, disc(3)) > 0) & ~cream & (d > 20)
    fg |= near & (yy >= NECK) & (yy < HEM) & ~cream & (d > 14)              # to the hem: all that is not the lit wall
    fg |= (yy >= HEM) & (cv2.erode(man, disc(3)) > 0)                       # below: the legs as drawn, and their edges
    fg |= (yy >= HEM) & (cv2.dilate(man, disc(3)) > 0) & (d > 30)
    fg = fg.astype(np.uint8) * 255
    fg = cv2.morphologyEx(cv2.morphologyEx(fg, cv2.MORPH_OPEN, disc(1)), cv2.MORPH_CLOSE, disc(2))
    fg = largest(fg)
    holes = cv2.bitwise_not(fg)
    n, hl, hs, _ = cv2.connectedComponentsWithStats(holes)
    for i in range(1, n):
        if hs[i, cv2.CC_STAT_AREA] < 60:                                    # pinholes inside her
            fg[hl == i] = 255
    return fg


def main():
    im = cv2.imread(SRC)
    h, w = im.shape[:2]
    grey = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    masks = {k: sphere_mask((h, w), grey, s) for k, s in SPHERES.items()}
    masks['figure'] = figure_mask(im, None)
    front = np.zeros((h, w), np.uint8)
    for p in CUBES:
        poly(front, p)
    cv2.rectangle(front, SILL[:2], (SILL[2], SILL[3]), 255, -1)
    masks['front'] = front
    x0, y0, x1, y1 = FRAME
    every = np.zeros((h, w), np.uint8)
    for m in masks.values():
        every |= m
    inner = im[y0:y1, x0:x1]                                                # (the navy border is no part of the wall)
    hole = cv2.dilate(every, disc(6))[y0:y1, x0:x1]
    wall = cv2.inpaint(inner, hole, 9, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(wall, (0, 0), 6)                                # smooth the streaks inpainting leaves
    a = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 4)[..., None]
    wall = (wall * (1 - a) + soft * a).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, 'rt_win_svelte_back.png'), wall)
    back = im.copy()
    back[y0:y1, x0:x1] = wall
    layout = {'size': [x1 - x0, y1 - y0], 'cards': {'back': {'box': [0, 0, x1 - x0, y1 - y0], 'depth': DEPTH['back']}}}
    for k, m in masks.items():
        m = m.copy()
        m[:y0], m[y1:], m[:, :x0], m[:, x1:] = 0, 0, 0, 0
        ys, xs = np.nonzero(m)
        bx0, by0 = max(x0, xs.min() - 4), max(y0, ys.min() - 4)
        bx1, by1 = min(x1, xs.max() + 5), min(y1, ys.max() + 5)
        rgb = np.where(m[..., None] > 0, im, back)                         # the wall's colours round it, for its edge
        rgba = np.dstack([rgb, m])[by0:by1, bx0:bx1]
        cv2.imwrite(os.path.join(OUT, 'rt_win_svelte_%s.png' % k), rgba)
        layout['cards'][k] = {'box': [int(bx0 - x0), int(by0 - y0), int(bx1 - x0), int(by1 - y0)], 'depth': DEPTH[k]}
        print('%-7s %4d x %3d at %4d, %3d   depth %.2f' % (k, bx1 - bx0, by1 - by0, bx0 - x0, by0 - y0, DEPTH[k]))
    with open(LAYOUT, 'w') as f:
        json.dump(layout, f, indent=1)
        f.write('\n')
    print('wrote', LAYOUT)


if __name__ == '__main__':
    main()
