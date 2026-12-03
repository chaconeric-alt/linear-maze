"""kits_clinic_props.py - the Age of War Clinic's big machines: the MRI scanner, the diagnostic microscope, the
treatment tank, the regeneration tank and the drug dispenser (kit `clinic`; parts in clinic_parts.py).

Every piece stands at the origin with its front to -Y. The dispenser keeps the hospital medicine cabinet's footprint
(hs_cabinet), so the Clinic look can stand it in that one's place."""
from mz import Mesh, T, R
from cafe_parts import block, side, P, LAMP
from clinic_parts import art, screen, beacon, lamp, vials, plinth, corners, hoop, wrap


def md_mri():
    """The MRI scanner: a great ivory ring banded in sage on a cradle, cyan light round its bore, control pods either
    side, and the patient's table running into it on a graphite pedestal."""
    m = Mesh('md_mri')
    plinth(m, 2.0, 3.1, 0.14, at=(0, 0, 0), lights=3)
    block(m, 1.9, 0.9, 0.5, 0.12, at=(0, 0.7, 0.14), mat='md_ivory')
    m.box((1.92, 0.006, 0.12), at=(0, 0.247, 0.38), mat='md_sage')
    loop = [(0.48, -0.4), (0.98, -0.4), (1.05, -0.33), (1.05, 0.33), (0.98, 0.4), (0.48, 0.4)]
    hoop(m, loop, at=(0, 0.7, 1.25), rot=(90, 0, 0), mat='md_ivory')
    hoop(m, [(1.04, -0.13), (1.075, -0.13), (1.075, 0.13), (1.04, 0.13)], at=(0, 0.7, 1.25), rot=(90, 0, 0), mat='md_sage')
    m.ring(0.5, 0.03, at=(0, 0.29, 1.25), rot=(90, 0, 0), mat='md_glow_c', seg=24, tseg=4)
    m.ring(0.8, 0.018, at=(0, 0.29, 1.25), rot=(90, 0, 0), mat='md_glow_c', seg=28, tseg=4)
    for s, pic in ((-1, 'xray'), (1, 'brain')):                                                # the control pods
        block(m, 0.3, 0.42, 0.8, 0.06, at=(s * 1.15, 0.55, 0.6), mat='md_coral' if s < 0 else 'md_ivory')
        screen(m, pic, 0.22, 0.29 if s < 0 else 0.22, at=(s * 1.15, 0.31, 1.15))
        art(m, 'keypad', 0.2, 0.15, at=(s * 1.15, 0.333, 0.82))
    block(m, 0.5, 0.7, 0.55, 0.08, at=(0, -0.75, 0.14), mat='md_graphite')                     # the table
    m.box((0.78, 2.1, 0.12), at=(0, -0.45, 0.75), mat='md_ivory', bevel=0.03)
    m.box((0.8, 0.14, 0.16), at=(0, -1.52, 0.75), mat='md_coral', bevel=0.03)
    for k in range(3):
        m.box((0.66, 0.6, 0.09), at=(0, -1.15 + k * 0.63, 0.855), mat='md_mattress', bevel=0.03)
    for x in (-0.2, 0.2):
        m.box((0.14, 0.01, 0.035), at=(x, -1.6, 0.75), mat='md_glow_a')
    vials(m, (-0.55, 0.85, 2.12), n=3, r=0.06, h=0.28)
    beacon(m, (0.55, 0.95, 2.15))
    lamp(m, (0.25, 0.95, 2.2), (0.25, 0.5, 2.6), (0.0, -0.2, 2.45))
    return P(m, 'MRI Scanner', (2.2, 2.3, 3.2))


def md_microscope():
    """The diagnostic microscope: an ivory bench machine banded in sage, a stage with a lit slide, three objectives on
    a turret, a binocular head on an arm, focus knobs in brass, its screen and knobs on the right, vials on the left."""
    m = Mesh('md_microscope')
    plinth(m, 1.36, 0.9, 0.1, lights=2)
    block(m, 1.3, 0.85, 0.5, 0.1, at=(0, 0, 0.1), mat='md_ivory')
    m.box((1.3, 0.006, 0.12), at=(0, -0.428, 0.3), mat='md_sage')
    block(m, 0.42, 0.72, 0.78, 0.08, at=(0.42, 0.02, 0.6), mat='md_ivory')
    m.box((0.08, 0.72, 0.78), at=(0.24, 0.02, 0.99), mat='md_coral')
    screen(m, 'ecg', 0.3, 0.19, at=(0.44, -0.36, 1.16), rot=(-12, 0, 0))
    for k, z in enumerate((0.74, 0.86)):
        m.cyl(0.05, 0.05, at=(0.34 + k * 0.14, -0.35, z), rot=(90, 0, 0), mat='md_brass', seg=10)
    for k in range(3):
        m.box((0.06, 0.02, 0.04), at=(0.36 + k * 0.08, -0.35, 0.97), mat='md_glow_a')
    m.box((0.22, 0.4, 0.42), at=(-0.05, 0.12, 0.81), mat='md_graphite')                       # the stage's column
    m.box((0.64, 0.44, 0.05), at=(-0.05, -0.06, 1.04), mat='md_graphite', bevel=0.01)
    m.box((0.2, 0.12, 0.012), at=(-0.05, -0.08, 1.072), mat='md_glow_c')
    for s in (-1, 1):
        m.cyl(0.07, 0.06, at=(-0.05 + s * 0.15, 0.12, 0.74), rot=(0, 90, 0), mat='md_brass', seg=12)
    m.cyl(0.15, 0.08, at=(-0.05, -0.04, 1.32), mat='md_graphite', seg=12)
    for k in range(3):
        x = -0.05 + (k - 1) * 0.09
        m.cyl(0.035, 0.16, at=(x, -0.04, 1.21), rot=(0, (k - 1) * 12, 0), mat='md_steel', seg=8)
        m.cyl(0.04, 0.02, at=(x, -0.04, 1.2), mat='md_glow_c', seg=8)
    m.tube([(0.42, 0.15, 1.38), (0.42, 0.15, 1.62), (0.1, 0.05, 1.66)], 0.06, mat='md_ivory', seg=8)
    m.ball(0.08, at=(0.42, 0.15, 1.62), mat='md_coral', seg=10)
    block(m, 0.5, 0.3, 0.22, 0.07, at=(-0.05, -0.05, 1.4), mat='md_ivory')
    for x in (-0.16, 0.06):
        m.cyl(0.05, 0.06, at=(x, -0.21, 1.51), rot=(90, 0, 0), mat='md_glow_c', seg=10)
    vials(m, (-0.42, 0.05, 0.6), n=3, r=0.05, h=0.26)
    beacon(m, (0.5, 0.28, 1.38))
    return P(m, 'Diagnostic Microscope', (1.4, 1.8, 0.9))


def md_tank():
    """The treatment tank: a tall ivory cabinet with coral corners, a window of lit teal fluid, a console with its
    screen and keypad under it, cupboard doors, hoses down the side to a pump, vials and a beacon on top."""
    m = Mesh('md_tank')
    plinth(m, 1.4, 1.0, 0.14, lights=3)
    block(m, 1.36, 0.95, 2.1, 0.12, at=(0, 0, 0.14), mat='md_ivory')
    corners(m, 1.36, 0.95, 0.95, 2.2)
    for s in (-1, 1):
        m.box((0.006, 0.8, 0.12), at=(s * 0.683, 0, 1.6), mat='md_sage')
    block(m, 1.0, 1.12, 0.06, 0.12, at=(0, -0.475, 1.55), mat='md_graphite', rot=(90, 0, 0))
    art(m, 'fluid', 0.86, 0.98, at=(0, -0.538, 1.55), mat='md_lit')
    m.box((0.5, 0.02, 0.025), at=(0, -0.545, 1.98), mat='md_glow_c')
    m.push(T(0, -0.5, 0.86) @ R(-25, 0, 0))                                                   # the console
    m.box((1.0, 0.3, 0.12), at=(0, 0, 0), mat='md_graphite', bevel=0.02)
    art(m, 'ecg', 0.42, 0.26, at=(-0.16, -0.012, 0.062), rot=(-90, 0, 0), mat='md_lit')
    art(m, 'keypad', 0.22, 0.16, at=(0.28, -0.012, 0.062), rot=(-90, 0, 0))
    m.pop()
    for s in (-1, 1):
        m.tube([(s * 0.56, -0.62, 0.7), (s * 0.56, -0.62, 1.0)], 0.02, mat='md_brass', seg=6)
        m.box((0.6, 0.012, 0.52), at=(s * 0.31, -0.476, 0.44), mat='md_ivory2')
        m.box((0.06, 0.03, 0.02), at=(s * 0.05, -0.49, 0.5), mat='md_glow_a')
    for z in (0.5, 0.75, 1.0):                                                                # the hoses to the pump
        m.tube([(-0.68, -0.1, z + 0.6), (-0.82, -0.2, z + 0.3), (-0.8, -0.3, 0.5)], 0.035, mat='md_graphite', seg=6)
    m.cyl(0.2, 0.2, at=(-0.78, -0.3, 0.42), rot=(0, 90, 0), mat='md_ivory2', seg=14)
    m.ring(0.12, 0.02, at=(-0.89, -0.3, 0.42), rot=(0, 90, 0), mat='md_glow_c', seg=14, tseg=4)
    block(m, 1.0, 0.6, 0.12, 0.06, at=(0, 0.05, 2.24), mat='md_ivory2')
    m.box((0.5, 0.02, 0.04), at=(0, -0.252, 2.3), mat='md_glow_c')
    vials(m, (-0.85, 0.15, 1.5), n=3, r=0.05, h=0.26)
    beacon(m, (0.5, 0.2, 2.36))
    return P(m, 'Treatment Tank', (1.4, 2.5, 1.1), light=LAMP((0, -0.8, 1.3), (0.5, 0.95, 1.0), 0.4, 3.5))


def md_regen():
    """The regeneration tank: a glass cylinder of glowing fluid with a sleeper in it, ivory columns either side with
    coral faces, a capped top with the cross, a screen with a helix on an arm, coral canisters, pipes, a beacon."""
    m = Mesh('md_regen')
    block(m, 1.4, 1.2, 0.16, 0.3, at=(0, 0, 0), mat='md_graphite')
    for x in (-0.3, 0.3):
        m.box((0.16, 0.01, 0.035), at=(x, -0.603, 0.08), mat='md_glow_a')
    block(m, 1.1, 0.9, 0.5, 0.2, at=(0, 0, 0.16), mat='md_ivory')
    m.cyl(0.14, 0.06, at=(0, -0.45, 0.42), rot=(90, 0, 0), mat='md_glow_c', seg=12)
    m.cyl(0.5, 0.06, at=(0, 0, 0.69), mat='md_graphite', seg=20)
    wrap(m, 'body', 0.42, 1.5, at=(0, 0, 0.72), seg=16)
    for z in (0.72, 2.22):
        m.ring(0.43, 0.025, at=(0, 0, z), mat='md_steel', seg=20, tseg=4)
    m.cyl(0.52, 0.32, at=(0, 0, 2.38), mat='md_ivory', seg=20)
    m.ring(0.52, 0.02, at=(0, 0, 2.27), mat='md_glow_c', seg=20, tseg=4)
    art(m, 'cross', 0.24, 0.24, at=(0, -0.53, 2.4))
    for s in (-1, 1):
        block(m, 0.22, 0.5, 1.9, 0.06, at=(s * 0.62, 0.05, 0.66), mat='md_ivory')
        m.box((0.2, 0.006, 0.5), at=(s * 0.62, -0.203, 1.6), mat='md_coral')
        m.tube([(s * 0.3, 0.1, 2.54), (s * 0.45, 0.2, 2.75), (s * 0.66, 0.2, 2.6), (s * 0.66, 0.2, 2.56)], 0.035, mat='md_graphite', seg=6)
    for k in range(2):
        m.cyl(0.09, 0.32, at=(0.86, -0.1, 0.65 + k * 0.4), mat='md_vial_r', seg=10)
        m.cyl(0.1, 0.04, at=(0.86, -0.1, 0.83 + k * 0.4), mat='md_graphite', seg=10)
    m.tube([(0.73, 0.0, 1.95), (0.95, -0.1, 1.95)], 0.025, mat='md_graphite', seg=6)
    screen(m, 'dna', 0.36, 0.24, at=(1.0, -0.15, 1.95), rot=(0, 0, 20))
    vials(m, (-0.9, -0.05, 1.3), n=3, r=0.05, h=0.26)
    beacon(m, (0.62, 0.2, 2.56))
    lamp(m, (-0.62, 0.2, 2.56), (-0.62, 0.2, 2.9), (-0.25, -0.35, 2.8))
    return P(m, 'Regeneration Tank', (1.5, 2.9, 1.3), light=LAMP((0, -0.9, 1.4), (0.45, 1.0, 0.95), 0.5, 4.0))


def md_dispenser():
    """The drug dispenser (the medicine cabinet's footprint): vials under a brass handle, a screen with a pill on it,
    a window of ampoules, a keypad and a wireless pad, a lit tray of pills, three sage drawers, a locked window of
    vials at the foot."""
    m = Mesh('md_dispenser')
    plinth(m, 1.1, 0.52, 0.1, lights=2)
    block(m, 1.1, 0.52, 1.8, 0.06, at=(0, 0, 0.1), mat='md_ivory')
    corners(m, 1.1, 0.52, 1.5, 1.9, c=0.12)
    m.box((1.1, 0.006, 0.1), at=(0, -0.263, 0.62), mat='md_sage')
    vials(m, (-0.32, -0.3, 1.5), n=3, r=0.045, h=0.26)
    screen(m, 'pills', 0.3, 0.19, at=(0.05, -0.27, 1.66))
    m.box((0.26, 0.04, 0.5), at=(0.38, -0.27, 1.38), mat='md_graphite')                     # the ampoules
    for z in (1.22, 1.46):
        for k in range(4):
            m.cyl(0.018, 0.1, at=(0.3 + k * 0.055, -0.3, z), mat='md_vial_r', seg=6)
    art(m, 'keypad', 0.18, 0.13, at=(-0.18, -0.263, 1.26))
    art(m, 'wave', 0.12, 0.12, at=(0.04, -0.263, 1.26))
    m.box((0.42, 0.16, 0.2), at=(-0.1, -0.3, 0.98), mat='md_graphite')                      # the tray
    m.box((0.36, 0.12, 0.02), at=(-0.1, -0.33, 0.91), mat='md_ivory2')
    for k in range(5):
        m.box((0.04, 0.03, 0.02), at=(-0.22 + k * 0.06, -0.34, 0.93), mat='md_ivory')
    for x in (-0.31, 0.11):
        m.box((0.02, 0.02, 0.14), at=(x, -0.385, 0.98), mat='md_glow_c')
    for k in range(3):
        m.box((0.24, 0.02, 0.1), at=(0.38, -0.27, 0.66 + k * 0.12), mat='md_sage')
        m.box((0.08, 0.02, 0.015), at=(0.38, -0.285, 0.66 + k * 0.12), mat='md_glow_a')
    m.box((0.66, 0.03, 0.22), at=(-0.15, -0.27, 0.34), mat='md_graphite')
    for k in range(5):
        m.cyl(0.03, 0.16, at=(-0.39 + k * 0.12, -0.29, 0.34), mat='md_vial_c', seg=8)
    art(m, 'lock', 0.08, 0.08, at=(0.3, -0.263, 0.34))
    beacon(m, (0.42, 0.05, 1.9))
    lamp(m, (-0.45, 0.15, 1.9), (-0.45, 0.15, 2.15), (0.0, -0.25, 2.15))
    return P(m, 'Drug Dispenser', (1.1, 2.0, 0.55))


PROPS = {'md_mri': md_mri, 'md_microscope': md_microscope, 'md_tank': md_tank, 'md_regen': md_regen,
         'md_dispenser': md_dispenser}
