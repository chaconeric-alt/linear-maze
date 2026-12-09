"""kits_robotorium_vitrine.py - the shop fronts: SVELTE's windows, the display behind one that looks deep (Eric, 7 Dec: "This is
a flat image--can it be turned into something that looks 3d in a window display?" ... "build it in as you suggested!").
Part of the Robotorium kit (kits_robotorium.py's PROPS).

  rt_shopfront        a window cell (a level's {"window": "rt_shopfront"}): one big pane in a gilt frame, cream piers
                      either side, the reveal lined in navy. Its pane is the shape of the display's picture.
  rt_vitrine_svelte   the display case behind it: a box that widens as it goes back, along the lines from an eye
                      EYE_D in front of the glass, so from there its sides are not seen and the cards in it fill the
                      window exactly; cards for the picture's layers (tools/pictures/robotorium_window_layers.py cut
                      them; rt_vitrine_svelte.json says where each stands), each at its depth, made bigger the further
                      back it stands. From where the picture was taken they line up into it; walk past and the
                      spheres, the mannequin and the cubes slide over one another and over the back wall. It stands in
                      the window cell, its origin on the glass, facing out; a place it is given no picture for is left
                      empty (a real mannequin can stand there instead).

  rt_fascia_svelte    SVELTE's branded fascia (Eric, 7 Dec: "svelt should have something special--branded signage!"):
                      a band of black lacquer across its whole front, three cells, gold-railed, a pink neon tube under
                      it, the brand's line lit on it over each window ("left", "right"), and over the doorway a deeper
                      panel framed in gold with the wordmark lit in it ("logo"; tools/pictures/robotorium_svelte_front.py
                      draws all three). Its back at y = 0: it is put on the windows' frames (0.35 m out from the cells'
                      middle), over the doorway.
  rt_fascia           the mall's plain fascia, the same band in navy and gold with nothing on it: lettering goes on it
                      (a level's sign with "over"). Guest Services'.

A piece faces -Y; a window cell's model fills the cell across its X.
"""
import json
import math
import os
from mz import Mesh
from tiles import C, H
import kits_grand as G

HERE = os.path.dirname(os.path.abspath(__file__))
LAMP = G.LAMP
MATS = {
    'rt_vit_floor': dict(color=(0.03, 0.04, 0.07), metal=0.3, rough=0.15),
    'rt_vit_lamp':  dict(color=(1.0, 0.95, 0.85), emit=(1.0, 0.95, 0.85), energy=3.0, shader='glow'),
    'rt_lacquer':   dict(color=(0.02, 0.02, 0.03), metal=0.4, rough=0.12),
    'rt_plate_lit': dict(color=(1.0, 0.93, 0.86), emit=(1.0, 0.93, 0.86), energy=1.4, shader='glow'),   # SVELTE's lit plinth
}

DT = 0.7                     # the window's frame, front to back (the glass in its middle)
WW, Z0 = 3.0, 0.55           # the pane's width; its sill above the floor (its top from the picture's shape)
EYE, EYE_D = 1.62, 6.0       # where the display is made to be seen from: eye height, metres in front of the glass
AP = DT / 2                  # the opening the eye sees through is the back of the frame, this far behind the glass
BACK = 1.44                  # the case's back wall behind the glass (the window cell's back half is 2 m)
GLOW = 1.0                   # the cards light themselves (they are a lit display): their own colours at this brightness


def layout():
    with open(os.path.join(HERE, 'rt_vitrine_svelte.json')) as f:
        return json.load(f)


def top_of_pane():
    w, h = layout()['size']
    return Z0 + WW * h / w


def rt_shopfront():
    m = Mesh('rt_shopfront')
    Z1 = top_of_pane()
    side = (C - WW) / 2
    for s in (-1, 1):
        m.box((side, DT, H), at=(s * (WW / 2 + side / 2), 0, H / 2), mat='rt_cream')               # the piers
    m.box((WW, DT, Z0), at=(0, 0, Z0 / 2), mat='rt_cream')                                        # under the glass
    m.box((WW, DT, H - Z1), at=(0, 0, (Z1 + H) / 2), mat='rt_cream')                              # over it
    zc, zh = (Z0 + Z1) / 2, Z1 - Z0
    for (sx, sz, ax, az) in ((WW, 0.02, 0, Z0 + 0.01), (WW, 0.02, 0, Z1 - 0.01), (0.02, zh, -WW / 2 + 0.01, zc), (0.02, zh, WW / 2 - 0.01, zc)):
        m.box((sx, DT + 0.004, sz), at=(ax, 0, az), mat='rt_navy')                                # the reveal, lined
    for f in (-1, 1):
        for (sx, sz, ax, az) in ((WW + 0.16, 0.08, 0, Z0 - 0.04), (WW + 0.16, 0.08, 0, Z1 + 0.04),
                                 (0.08, zh + 0.16, -WW / 2 - 0.04, zc), (0.08, zh + 0.16, WW / 2 + 0.04, zc)):
            m.box((sx, 0.05, sz), at=(ax, f * (DT / 2 + 0.025), az), mat='gold')                  # the gilt frame
        m.box((WW + 0.5, 0.16, 0.08), at=(0, f * (DT / 2 + 0.08), Z0 - 0.16), mat='rt_navy', bevel=0.02)   # a ledge
    m.box((WW, 0.03, zh), at=(0, 0, zc), mat='pane')
    return dict(objects=[m.to_object()], meta=dict(type='prop'))


def _case(m, Z1):
    """The box behind the glass, its sides along the lines from the eye through the opening's edges."""
    s = lambda d: (EYE_D + d) / (EYE_D + AP)
    hw = lambda d: WW / 2 * s(d)
    top = lambda d: EYE + (Z1 - EYE) * s(d)
    bot = lambda d: EYE - (EYE - Z0) * s(d)
    a, b = AP, BACK
    m.panel([(-hw(a), a, bot(a)), (hw(a), a, bot(a)), (hw(b), b, bot(b)), (-hw(b), b, bot(b))], 0.04, 'rt_vit_floor')
    m.panel([(-hw(b), b, top(b)), (hw(b), b, top(b)), (hw(a), a, top(a)), (-hw(a), a, top(a))], 0.04, 'rt_cream')
    m.panel([(-hw(a), a, 0), (-hw(b), b, 0), (-hw(b), b, top(b)), (-hw(a), a, top(a))], 0.04, 'rt_navy')   # sides, down
    m.panel([(hw(a), a, 0), (hw(a), a, top(a)), (hw(b), b, top(b)), (hw(b), b, 0)], 0.04, 'rt_navy')       # to the floor
    m.panel([(-hw(b), b, 0), (hw(b), b, 0), (hw(b), b, top(b)), (-hw(b), b, top(b))], 0.04, 'rt_navy')     # the back
    slope = math.degrees(math.atan((Z1 - EYE) / (EYE_D + AP)))
    for x in (-0.8, 0.0, 0.8):                                                     # spotlights in its ceiling
        m.cyl(0.07, 0.02, at=(x * s(0.75), 0.75, top(0.75) - 0.01), rot=(slope, 0, 0), mat='rt_vit_lamp', seg=12)
    out = b + 0.04                                                                 # its back, seen from inside the shop
    m.box((2 * hw(b) + 0.1, 0.05, 0.06), at=(0, out + 0.02, top(b) - 0.03), mat='gold')
    m.box((0.9, 0.03, 1.9), at=(0, out + 0.015, 0.98), mat='rt_cream', bevel=0.01)   # the dresser's door
    m.box((0.04, 0.05, 0.2), at=(0.34, out + 0.04, 1.0), mat='gold')
    return s


def rt_vitrine_svelte():
    m = Mesh('rt_vitrine_svelte')
    L = layout()
    wpx, hpx = L['size']
    Z1 = top_of_pane()
    s = _case(m, Z1)
    pictures = {}
    for k, c in L['cards'].items():
        u0, v0, u1, v1 = c['box']
        d = c['depth']
        k_ = s(d)
        xa = ((u0 + u1) / 2 / wpx - 0.5) * WW                                     # where it is in the opening ...
        za = Z1 - (v0 + v1) / 2 / hpx * (Z1 - Z0)
        pictures[k] = dict(at=(xa * k_, d, EYE + (za - EYE) * k_), tilt=0, glow=GLOW, cut=(k != 'back'),
                           size=((u1 - u0) / wpx * WW * k_, (v1 - v0) / hpx * (Z1 - Z0) * k_))     # ... and at its depth
    hw = WW / 2 * s(BACK)
    return dict(objects=[m.to_object()], meta=dict(
        type='prop', name='Window Display', pictures=pictures,
        solids=[[0, 1.6, (AP + BACK) / 2 + 0.02, 2 * hw, 3.2, BACK - AP + 0.08]],
        light=LAMP((0, 0.8, Z1 - 0.1), 0.5, 4.0, (1.0, 0.93, 0.82))))


def floor_at(d):
    """How high the case's floor is at depth d behind the glass: where a thing stood in it stands (a level's offset)."""
    return EYE - (EYE - Z0) * (EYE_D + d) / (EYE_D + AP)


# ---------------------------------------------------------------- the fascias over the shop fronts
SPAN, BAND = 3 * C, (3.08, 3.68)            # across the window, the doorway and the window; the band, low and high


def _band(m, mat):
    lo, hi = BAND
    m.box((SPAN, 0.12, hi - lo), at=(0, -0.06, (lo + hi) / 2), mat=mat)
    for z in (lo, hi):
        m.box((SPAN, 0.15, 0.035), at=(0, -0.075, z), mat='gold')                          # its gilt rails


def rt_fascia_svelte():
    m = Mesh('rt_fascia_svelte')
    _band(m, 'rt_lacquer')
    m.cyl(0.024, SPAN, at=(0, -0.1, BAND[0] - 0.05), rot=(0, 90, 0), mat='rt_glow_pk', seg=8)   # neon under it
    w, h, z = 4.6, 1.0, 3.42                                                                  # the logo's panel
    m.box((w, 0.22, h), at=(0, -0.11, z), mat='rt_lacquer')
    for (sx, sz, ax, az) in ((w + 0.08, 0.05, 0, z - h / 2), (w + 0.08, 0.05, 0, z + h / 2),
                             (0.05, h, -w / 2, z), (0.05, h, w / 2, z)):
        m.box((sx, 0.26, sz), at=(ax, -0.13, az), mat='gold')
    for x in (-w / 2 - 0.06, w / 2 + 0.06):                                                   # neon either side of it
        m.cyl(0.022, h - 0.1, at=(x, -0.14, z), mat='rt_glow_pk', seg=8)
    mid = (BAND[0] + BAND[1]) / 2
    pictures = {'logo': dict(at=(0, -0.225, z), size=(w - 0.28, (w - 0.28) * 320 / 1536), tilt=0, glow=1.0),
                'left': dict(at=(-C, -0.125, mid), size=(3.4, 0.5), tilt=0, glow=1.0),
                'right': dict(at=(C, -0.125, mid), size=(3.4, 0.5), tilt=0, glow=1.0)}
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='SVELTE', pictures=pictures,
                                                   light=LAMP((0, -1.4, 2.8), 0.7, 7.0, (1.0, 0.45, 0.8))))


def rt_fascia():
    m = Mesh('rt_fascia')
    _band(m, 'rt_navy')
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Fascia'))


PROPS = {'rt_shopfront': rt_shopfront, 'rt_vitrine_svelte': rt_vitrine_svelte, 'rt_fascia_svelte': rt_fascia_svelte,
         'rt_fascia': rt_fascia}
