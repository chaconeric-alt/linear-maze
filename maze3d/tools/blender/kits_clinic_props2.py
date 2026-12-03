"""kits_clinic_props2.py - the Age of War Clinic's ward pieces: the signal wall monitor, the tracked patient bed, the
auto-surgery tank, the nurse docking station, the heavy supply cart and the cyan sconce (kit `clinic`).

The tracked bed keeps the hospital bed's footprint (hs_bed: its head to the wall, at +Y), so the Clinic look can
stand it in that one's place."""
import math
from mz import Mesh, T, R
from cafe_parts import block, side, P, LAMP
from clinic_parts import art, screen, beacon, lamp, vials, plinth, corners
from kits_clinic_tiles import sconce


def _monitor(m):
    """The signal wall monitor, hung by its back: the ward's vitals on a big octagonal screen, four cameras, a patient
    card and a brain scan round it, vials and a first-aid box under it, a camera and a dish above."""
    block(m, 2.1, 1.5, 0.06, 0.16, at=(0, 0, 0), mat='md_ivory', rot=(90, 0, 0))
    m.box((2.1, 0.006, 0.1), at=(0, -0.063, -0.45), mat='md_sage')
    art(m, 'cross', 0.2, 0.2, at=(-0.88, -0.064, 0.5))
    for s in (-1, 1):
        m.box((0.1, 0.1, 1.7), at=(s * 1.08, -0.04, -0.05), mat='md_graphite', bevel=0.02)
    block(m, 1.0, 0.76, 0.1, 0.16, at=(0.05, -0.06, 0.12), mat='md_graphite', rot=(90, 0, 0))
    art(m, 'vitals', 0.86, 0.5, at=(0.05, -0.164, 0.12), mat='md_lit')
    screen(m, 'cams', 0.42, 0.37, at=(-0.66, -0.1, 0.2))
    screen(m, 'person', 0.3, 0.2, at=(-0.66, -0.1, -0.22))
    block(m, 0.42, 0.42, 0.08, 0.1, at=(0.78, -0.06, 0.15), mat='md_coral', rot=(90, 0, 0))
    art(m, 'brain', 0.32, 0.32, at=(0.78, -0.144, 0.15), mat='md_lit')
    vials(m, (-0.5, -0.12, -0.72), n=3, r=0.05, h=0.24, handle=False)
    block(m, 0.5, 0.2, 0.26, 0.05, at=(0.45, -0.12, -0.72), mat='md_ivory')
    art(m, 'cross', 0.14, 0.14, at=(0.45, -0.224, -0.59))
    for k in range(3):
        m.tube([(-0.2 + k * 0.08, -0.1, -0.5), (-0.1 + k * 0.08, -0.2, -0.65), (0.15 + k * 0.05, -0.15, -0.6)], 0.022, mat='md_graphite', seg=6)
    for x in (-0.12, 0.05, 0.22):
        m.box((0.1, 0.01, 0.03), at=(x, -0.115, -0.31), mat='md_glow_a')
    m.tube([(0.9, -0.05, 0.72), (0.95, -0.15, 0.92), (0.82, -0.3, 0.98)], 0.025, mat='md_graphite', seg=6)    # the camera
    block(m, 0.2, 0.28, 0.14, 0.05, at=(0.82, -0.36, 0.92), mat='md_ivory')
    m.cyl(0.04, 0.04, at=(0.82, -0.51, 0.99), rot=(90, 0, 0), mat='md_glow_c', seg=10)
    m.cyl(0.015, 0.25, at=(0.25, -0.08, 0.85), mat='md_graphite', seg=6)
    m.lathe([(0.0, 0.0), (0.12, 0.02), (0.2, 0.08)], at=(0.25, -0.12, 1.02), rot=(-60, 0, 0), mat='md_ivory', seg=14)
    m.ball(0.025, at=(0.25, -0.2, 1.08), mat='md_glow_c', seg=6)
    beacon(m, (-0.05, -0.08, 0.75), h=0.25)
    lamp(m, (-0.88, -0.06, 0.75), (-0.88, -0.06, 0.98), (-0.55, -0.4, 0.95))


def md_monitor():
    m = Mesh('md_monitor')
    m.push(T(0, 0, 2.0))
    _monitor(m)
    m.pop()
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Signal Wall Monitor', mount='wall'))


def _tracks(m):
    """Two graphite crawler tracks with steel road wheels and brass hubs, an ivory hull between with a coral nose."""
    for s in (-1, 1):
        x = s * 0.42
        m.box((0.2, 1.5, 0.3), at=(x, 0, 0.17), mat='md_graphite', bevel=0.04)
        for y in (-0.75, 0.75):
            m.cyl(0.15, 0.2, at=(x, y, 0.17), rot=(0, 90, 0), mat='md_graphite', seg=12)
        for k in range(4):
            y = -0.6 + k * 0.4
            m.cyl(0.12, 0.04, at=(x + s * 0.1, y, 0.17), rot=(0, 90, 0), mat='md_steel', seg=12)
            m.cyl(0.05, 0.05, at=(x + s * 0.12, y, 0.17), rot=(0, 90, 0), mat='md_brass', seg=8)
    block(m, 0.64, 1.5, 0.28, 0.08, at=(0, 0, 0.12), mat='md_ivory')
    m.box((0.6, 0.12, 0.22), at=(0, -0.76, 0.25), mat='md_coral', bevel=0.03)
    art(m, 'cross', 0.16, 0.16, at=(0, -0.823, 0.26))
    for x in (-0.18, 0.18):
        m.box((0.1, 0.01, 0.03), at=(x, -0.823, 0.16), mat='md_glow_a')


def md_bed():
    """The tracked patient bed (the hospital bed's footprint, its head at +Y): crawler tracks, a turntable ringed in
    cyan, a sage mattress on an ivory frame with brass rails, a head unit with its screen, a drip on a pole."""
    m = Mesh('md_bed')
    _tracks(m)
    m.cyl(0.3, 0.08, at=(0, 0, 0.44), mat='md_graphite', seg=16)
    m.ring(0.3, 0.015, at=(0, 0, 0.41), mat='md_glow_c', seg=16, tseg=4)
    m.box((0.3, 0.3, 0.2), at=(0, 0, 0.56), mat='md_graphite')
    for s in (-1, 1):
        m.cyl(0.03, 0.3, at=(s * 0.18, 0.2 * s, 0.6), rot=(25 * s, 0, 0), mat='md_brass', seg=6)
    m.box((0.95, 2.0, 0.12), at=(0, 0, 0.72), mat='md_ivory', bevel=0.03)
    m.box((0.97, 0.16, 0.16), at=(0, -0.98, 0.74), mat='md_coral', bevel=0.03)
    m.box((0.84, 1.82, 0.12), at=(0, -0.02, 0.84), mat='md_mattress', bevel=0.04)
    m.box((0.6, 0.3, 0.1), at=(0, 0.66, 0.94), mat='md_ivory', bevel=0.04)
    m.box((0.86, 0.08, 0.13), at=(0, -0.2, 0.85), mat='md_coral')
    for s in (-1, 1):
        x = s * 0.5
        m.tube([(x, -0.6, 0.78), (x, -0.6, 0.98), (x, 0.5, 0.98), (x, 0.5, 0.78)], 0.02, mat='md_brass', seg=6)
    block(m, 0.95, 0.2, 0.62, 0.08, at=(0, 1.0, 0.72), mat='md_ivory')                      # the head unit
    screen(m, 'ecg', 0.3, 0.19, at=(0.15, 0.88, 1.12))
    art(m, 'cross', 0.14, 0.14, at=(-0.28, 0.898, 1.12))
    m.cyl(0.03, 0.02, at=(0.36, 0.89, 0.92), rot=(90, 0, 0), mat='md_glow_r', seg=10)
    m.cyl(0.018, 1.25, at=(-0.42, 1.0, 1.95), mat='md_graphite', seg=6)                       # the drip
    m.box((0.5, 0.03, 0.03), at=(-0.42, 1.0, 2.55), mat='md_graphite')
    for x, mat in ((-0.6, 'md_vial_c'), (-0.24, 'md_vial_r')):
        m.box((0.12, 0.05, 0.2), at=(x, 1.0, 2.42), mat=mat, bevel=0.02)
        m.tube([(x, 1.0, 2.32), (x + 0.05, 0.9, 1.7), (-0.2, 0.6, 1.0)], 0.006, mat='md_vial_w', seg=4)
    beacon(m, (0.42, 1.02, 1.34), h=0.25)
    return P(m, 'Tracked Patient Bed', (1.1, 1.2, 2.2))


def md_surgery():
    """The auto-surgery tank: an ivory chamber with glass in front, a sage and coral table inside under a surgical lamp,
    three robot arms reaching down with a syringe, a claw and a blade; its screen, keypad, rack of instruments, drawers."""
    m = Mesh('md_surgery')
    plinth(m, 2.3, 1.1, 0.16, lights=4)
    block(m, 2.3, 1.1, 0.56, 0.1, at=(0, 0, 0.16), mat='md_ivory')
    m.box((2.3, 0.006, 0.12), at=(0, -0.553, 0.52), mat='md_sage')
    art(m, 'cross', 0.22, 0.22, at=(0, -0.554, 0.34))
    block(m, 2.3, 1.1, 0.36, 0.12, at=(0, 0, 1.76), mat='md_ivory')
    m.box((2.3, 0.006, 0.1), at=(0, -0.553, 1.94), mat='md_coral')
    for x, w in ((-0.9, 0.5), (0.95, 0.4)):
        block(m, w, 1.1, 1.04, 0.06, at=(x, 0, 0.72), mat='md_ivory')
    m.box((1.36, 1.0, 0.02), at=(-0.03, 0.02, 0.73), mat='md_ivory2')                         # inside: floor, back
    m.box((1.36, 0.02, 1.04), at=(-0.03, 0.5, 1.24), mat='md_ivory2')
    m.box((1.32, 0.012, 1.02), at=(-0.03, -0.5, 1.24), mat='md_glass')
    m.box((0.3, 0.3, 0.2), at=(-0.03, 0.05, 0.84), mat='md_graphite')
    m.box((0.95, 0.5, 0.08), at=(-0.03, 0.05, 0.98), mat='md_mattress', bevel=0.02)
    m.box((0.12, 0.52, 0.09), at=(-0.5, 0.05, 0.98), mat='md_coral')
    m.cyl(0.24, 0.06, at=(-0.03, 0.05, 1.7), mat='md_ivory', seg=16)
    for k in range(5):
        a = k * 2 * math.pi / 5
        m.cyl(0.045, 0.012, at=(-0.03 + 0.13 * math.cos(a), 0.05 + 0.13 * math.sin(a), 1.665), mat='md_glow_c', seg=8)
    for k, (x, tool) in enumerate(((-0.5, 'md_vial_c'), (0.05, 'md_steel'), (0.45, 'md_glow_c'))):
        pts = [(x, 0.3, 1.74), (x + 0.1 * (1 - k), 0.0, 1.45), (x * 0.6, -0.05, 1.16)]
        m.tube(pts, 0.025, mat='md_graphite', seg=6)
        for p in pts[1:]:
            m.ball(0.04, at=p, mat='md_ivory', seg=8)
        m.cyl(0.012, 0.14, at=(pts[-1][0], pts[-1][1], pts[-1][2] - 0.08), mat=tool, seg=6, r2=0.003)
    screen(m, 'xray', 0.3, 0.4, at=(-0.9, -0.56, 1.38))
    art(m, 'keypad', 0.28, 0.2, at=(-0.9, -0.553, 0.98))
    for k in range(6):                                                                       # the instruments
        m.box((0.02, 0.01, 0.22), at=(0.83 + (k % 3) * 0.1, -0.555, 1.5 - (k // 3) * 0.3), mat='md_steel')
    for k in range(3):
        m.box((0.32, 0.01, 0.1), at=(0.95, -0.555, 1.06 - k * 0.12), mat='md_sage')
        m.box((0.08, 0.01, 0.015), at=(0.95, -0.562, 1.06 - k * 0.12), mat='md_glow_a')
    vials(m, (-0.7, 0.1, 2.12), n=3, r=0.07, h=0.3)
    beacon(m, (0.9, 0.2, 2.12))
    lamp(m, (0.3, 0.3, 2.12), (0.3, 0.3, 2.45), (0.0, -0.4, 2.35))
    return P(m, 'Auto-Surgery Tank', (2.4, 2.1, 1.2), light=LAMP((0, -0.8, 1.3), (0.8, 0.95, 1.0), 0.5, 4.0))


def _module(m, x):
    """One of the docking station's nurse robots, waiting: an ivory body with a coral band, a head whose screen is the
    smiling nurse, a little cap, two arms folded on the counter."""
    block(m, 0.36, 0.3, 0.34, 0.06, at=(x, 0.18, 0.99), mat='md_ivory')
    m.box((0.37, 0.31, 0.06), at=(x, 0.18, 1.2), mat='md_coral')
    block(m, 0.34, 0.26, 0.34, 0.07, at=(x, 0.18, 1.33), mat='md_ivory')
    art(m, 'nurse', 0.22, 0.27, at=(x, 0.045, 1.5), mat='md_lit')
    m.box((0.18, 0.12, 0.06), at=(x, 0.18, 1.7), mat='md_ivory', bevel=0.02)
    m.box((0.04, 0.01, 0.04), at=(x, 0.118, 1.71), mat='md_glow_r')
    for s in (-1, 1):
        m.tube([(x + s * 0.18, 0.15, 1.15), (x + s * 0.2, 0.0, 1.02), (x + s * 0.1, -0.12, 1.0)], 0.025, mat='md_graphite', seg=5)


def md_dock():
    """The nurse docking station: a counter in ivory and sage with a cyan strip, three nurse robots waiting in their
    alcoves under a canopy with the cross, a terminal at one end and papers at the other."""
    m = Mesh('md_dock')
    m.box((2.4, 0.8, 0.12), at=(0, 0, 0.06), mat='md_graphite')
    m.box((1.6, 0.02, 0.04), at=(0, -0.41, 0.06), mat='md_glow_c')
    block(m, 2.5, 0.9, 0.82, 0.08, at=(0, 0.0, 0.12), mat='md_ivory')
    m.box((2.5, 0.006, 0.3), at=(0, -0.452, 0.4), mat='md_sage')
    m.box((0.2, 0.92, 0.82), at=(-1.16, 0.0, 0.53), mat='md_coral', bevel=0.03)
    m.box((2.6, 1.0, 0.06), at=(0, -0.05, 0.97), mat='md_ivory', bevel=0.02)
    m.box((2.5, 0.15, 1.0), at=(0, 0.42, 1.47), mat='md_graphite')
    for x in (-1.2, -0.4, 0.4, 1.2):
        m.box((0.08, 0.5, 1.0), at=(x, 0.2, 1.47), mat='md_ivory')
    for x in (-0.8, 0.0, 0.8):
        _module(m, x)
        m.box((0.3, 0.02, 0.03), at=(x, 0.33, 1.9), mat='md_glow_a')
    block(m, 2.6, 0.9, 0.25, 0.1, at=(0, 0.02, 1.95), mat='md_ivory')
    m.box((2.0, 0.02, 0.04), at=(0.2, -0.43, 1.94), mat='md_glow_c')
    art(m, 'cross', 0.2, 0.2, at=(-1.08, -0.433, 2.07))
    for k in range(4):                                                                       # its vent
        m.box((0.03, 0.01, 0.12), at=(0.78 + k * 0.08, -0.434, 2.08), mat='md_graphite')
    m.push(T(-1.05, -0.2, 1.06) @ R(-30, 0, 0))
    m.box((0.36, 0.26, 0.1), at=(0, 0, 0), mat='md_graphite', bevel=0.02)
    art(m, 'ecg', 0.28, 0.17, at=(0, 0, 0.052), rot=(-90, 0, 0), mat='md_lit')
    m.pop()
    for k in range(3):
        m.box((0.22, 0.3, 0.012), at=(1.1, -0.1, 1.01 + k * 0.014), rot=(0, 0, 4 * k), mat='md_ivory2')
    return P(m, 'Nurse Docking Station', (2.6, 2.2, 1.1))


def md_cart():
    """The heavy supply cart: sage drawers and an ivory cabinet with the cross on a graphite chassis, four fat wheels
    with coral hubs, a coral rail round the top, bottles, a steel canister and folded linen on it."""
    m = Mesh('md_cart')
    m.box((0.86, 0.6, 0.1), at=(0, 0, 0.3), mat='md_graphite')
    for x in (-0.43, 0.43):
        for y in (-0.2, 0.2):
            m.cyl(0.16, 0.11, at=(x, y, 0.16), rot=(0, 90, 0), mat='md_rubber', seg=14)
            m.cyl(0.07, 0.12, at=(x, y, 0.16), rot=(0, 90, 0), mat='md_coral', seg=10)
    block(m, 0.84, 0.56, 0.48, 0.05, at=(0, 0, 0.35), mat='md_ivory')
    for k in range(3):
        m.box((0.46, 0.012, 0.13), at=(-0.16, -0.285, 0.44 + k * 0.15), mat='md_sage')
        m.box((0.16, 0.02, 0.02), at=(-0.16, -0.296, 0.44 + k * 0.15), mat='md_steel')
    art(m, 'cross', 0.22, 0.22, at=(0.27, -0.283, 0.6))
    m.tube([(-0.44, -0.3, 0.83), (-0.44, 0.3, 0.83), (0.44, 0.3, 0.83), (0.44, -0.3, 0.83), (-0.44, -0.3, 0.83)], 0.02, mat='md_coral', seg=5)
    for k, (x, y) in enumerate(((-0.3, -0.12), (-0.18, 0.1), (-0.32, 0.12))):
        m.cyl(0.05, 0.18 + 0.04 * k, at=(x, y, 0.92 + 0.02 * k), mat='md_vial_r' if k != 1 else 'md_vial_w', seg=8)
    m.cyl(0.08, 0.2, at=(0.0, 0.05, 0.93), mat='md_steel', seg=12)
    for k in range(3):
        m.box((0.3, 0.3, 0.06), at=(0.24, 0.0, 0.86 + k * 0.065), rot=(0, 0, 5 * k), mat='md_ivory', bevel=0.02)
    return P(m, 'Heavy Supply Cart', (0.95, 1.1, 0.7))


def md_sconce():
    m = Mesh('md_sconce')
    sconce(m, (0, 0, 2.0))
    return dict(objects=[m.to_object()], meta=dict(type='prop', name='Wall Sconce', mount='wall'))


PROPS2 = {'md_monitor': md_monitor, 'md_bed': md_bed, 'md_surgery': md_surgery, 'md_dock': md_dock, 'md_cart': md_cart,
          'md_sconce': md_sconce}
