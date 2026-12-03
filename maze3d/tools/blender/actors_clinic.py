"""actors_clinic.py - the Age of War Clinic's robots, from Marco's medical set: the Injection Droid (a new monster)
and the Nurse Bot as he drew it (the Clinic look's model for the existing Nurse Bot; game.json "looks").

Code-built and rigged like the rest (actors2.Build); their materials are the Clinic kit's (their defs, or the look,
say "kit": "clinic"). Both roll on wheels, so they have no legs: the body bobs, and the arms do the work. Front -Y."""
import math
import mz
import clinic_parts
from actors import cyc, sn
from actors2 import Build, K
from cafe_parts import block
from clinic_parts import art, screen, beacon, lamp, vials

mz.define_materials(clinic_parts.MATS)          # (so a build of these alone knows the Clinic's materials)


def _clinic():
    """Its parts take the Clinic's swatches (mz.ATLAS), as the kit's machines do."""
    mz.define_materials(clinic_parts.MATS)
    mz.ATLAS = clinic_parts.ATLAS


def _cart(m, w, d, z=0.3):
    """A four-wheeled base: an ivory hull banded in sage on a graphite skirt, fat wheels with brass hubs, amber lights."""
    block(m, w, d, 0.16, 0.08, at=(0, 0, 0.1), mat='md_graphite')
    block(m, w - 0.06, d - 0.06, z - 0.16, 0.1, at=(0, 0, 0.26), mat='md_ivory')
    m.box((w - 0.04, 0.006, 0.08), at=(0, -d / 2 + 0.028, z - 0.02), mat='md_sage')
    for x in (-w / 2, w / 2):
        for y in (-d / 2 + 0.2, d / 2 - 0.2):
            m.cyl(0.13, 0.1, at=(x, y, 0.13), rot=(0, 90, 0), mat='md_rubber', seg=12)
            m.cyl(0.06, 0.11, at=(x, y, 0.13), rot=(0, 90, 0), mat='md_brass', seg=8)
    for x in (-w / 4, w / 4):
        m.box((0.12, 0.01, 0.03), at=(x, -d / 2 + 0.025, 0.18), mat='md_glow_a')


def _syringe(m, at, aim):
    """A syringe held out along `aim` (a unit direction): a coral barrel with cyan in it and a steel needle."""
    x, y, z = at
    ax, ay, az = aim
    m.tube([(x, y, z), (x + ax * 0.16, y + ay * 0.16, z + az * 0.16)], 0.03, mat='md_coral', seg=8)
    m.tube([(x + ax * 0.02, y + ay * 0.02, z + az * 0.02), (x + ax * 0.15, y + ay * 0.15, z + az * 0.15)], 0.033, mat='md_vial_c', seg=8, cap=False)
    m.tube([(x + ax * 0.16, y + ay * 0.16, z + az * 0.16), (x + ax * 0.34, y + ay * 0.34, z + az * 0.34)], 0.006, mat='md_steel', seg=4)


def injector():
    """The Injection Droid: a wheeled cart with a turntable, an ivory torso with a coral flank and the cross, a screen
    for a face, vials at its side, a beacon and a task lamp over its head, and three jointed arms on its right, each
    holding out a syringe. It rolls up close and jabs: a sedative that slows you."""
    _clinic()
    b = Build('md_injector')
    b.bone('body', (0, 0, 0.3), (0, 0, 1.6))
    m = b.on('body')
    _cart(m, 0.86, 1.0)
    m.cyl(0.26, 0.08, at=(0, 0.05, 0.48), mat='md_graphite', seg=14)
    m.ring(0.26, 0.015, at=(0, 0.05, 0.46), mat='md_glow_c', seg=14, tseg=4)
    m.box((0.26, 0.26, 0.3), at=(0, 0.08, 0.66), mat='md_graphite')
    block(m, 0.62, 0.52, 0.66, 0.1, at=(-0.04, 0.08, 0.8), mat='md_ivory')
    m.box((0.2, 0.54, 0.5), at=(0.2, 0.08, 1.1), mat='md_coral', bevel=0.03)
    art(m, 'cross', 0.16, 0.16, at=(-0.353, 0.08, 1.05), rot=(0, 0, -90))
    m.box((0.64, 0.006, 0.08), at=(-0.04, -0.183, 0.92), mat='md_sage')
    screen(m, 'ecg', 0.32, 0.2, at=(-0.08, -0.21, 1.27))
    m.cyl(0.03, 0.02, at=(0.14, -0.19, 1.33), rot=(90, 0, 0), mat='md_glow_c', seg=8)
    vials(m, (-0.52, 0.1, 0.92), n=3, r=0.04, h=0.24)
    beacon(m, (0.12, 0.2, 1.46), h=0.25)
    lamp(m, (-0.2, 0.3, 1.46), (-0.2, 0.3, 1.86), (-0.05, -0.2, 1.84))
    stab = {}
    for k in range(3):
        n = 'arm_%d' % (k + 1)
        sh = (0.32, 0.0, 1.25 - k * 0.2)
        el = (0.55, -0.15 - 0.05 * k, 1.35 - k * 0.28)
        wr = (0.62, -0.45, 1.15 - k * 0.25)
        b.bone(n, sh, wr, 'body')
        m = b.on(n)
        m.tube([sh, el, wr], 0.035, mat='md_ivory', seg=6)
        for p in (sh, el, wr):
            m.ball(0.05, at=p, mat='md_brass', seg=8)
        _syringe(m, wr, (0.1, -0.97, -0.2))
        stab[n] = K((0, (0, 0, 0)), (0.18 + 0.04 * k, (-18, 0, 12)), (0.3 + 0.04 * k, (24, 0, -10)), (0.6, (0, 0, 0)))
    stab['body'] = K((0, (0, 0, 0), (0, 0, 0)), (0.25, (-5, 0, -6), (0, -0.12, 0)), (0.6, (0, 0, 0), (0, 0, 0)))
    wave = {'arm_%d' % (k + 1): cyc(2.2, 8, lambda p, k=k: (6 * sn(p, k * 0.2), 0, 5 * sn(p, k * 0.13 + 0.3))) for k in range(3)}
    return b.finish(idle=2.2, walk=0.7, bob=0.015, swing=0, lift=0, attack=stab, attack_len=0.6, die='drop', drop=0.25,
                    die_len=1.0, idle_extra=wave)


def _tool(m, kind, at, aim):
    """What a nurse bot's arm holds: a syringe, a scalpel, a claw, scissors, a little X-ray screen or a scanner."""
    x, y, z = at
    if kind == 'syringe':
        _syringe(m, at, aim)
    elif kind == 'scalpel':
        m.box((0.03, 0.22, 0.008), at=(x, y - 0.12, z), mat='md_steel')
    elif kind in ('claw', 'scissors'):
        for s in (-1, 1):
            m.box((0.02, 0.16, 0.02), at=(x + s * 0.04, y - 0.1, z), rot=(0, 0, s * (12 if kind == 'claw' else -10)), mat='md_steel')
    elif kind == 'xray':
        m.box((0.2, 0.04, 0.16), at=(x, y - 0.06, z), mat='md_coral', bevel=0.01)
        art(m, 'xray', 0.14, 0.12, at=(x, y - 0.083, z), mat='md_lit')
    else:
        m.cyl(0.07, 0.1, at=(x, y - 0.06, z), rot=(90, 0, 0), mat='md_ivory', seg=10, r2=0.04)
        m.cyl(0.06, 0.012, at=(x, y - 0.115, z), rot=(90, 0, 0), mat='md_glow_c', seg=10)


def nurse_bot():
    """The Nurse Bot as Marco drew it: a wheeled cart with drawers and vials, a red-cross body, a head that is one big
    screen with the smiling nurse on it under a nurse's cap and a beacon, a task lamp over it, and six jointed arms
    fanned out either side holding a syringe, a scalpel, a claw, scissors, an X-ray and a scanner. Same bones and clips
    as the Nurse Bot it can stand in for (arm_1 to arm_6 stab)."""
    _clinic()
    b = Build('md_nurse_bot')
    b.bone('body', (0, 0, 0.3), (0, 0, 2.1))
    m = b.on('body')
    _cart(m, 0.8, 0.85)
    block(m, 0.6, 0.48, 0.5, 0.08, at=(0, 0, 0.3), mat='md_ivory')
    for k in range(3):
        m.box((0.3, 0.012, 0.12), at=(0.1, -0.243, 0.39 + k * 0.15), mat='md_sage')
        m.box((0.1, 0.02, 0.015), at=(0.1, -0.252, 0.39 + k * 0.15), mat='md_steel')
    vials(m, (-0.2, -0.27, 0.36), n=3, r=0.035, h=0.2, handle=False)
    m.box((0.28, 0.28, 0.2), at=(0, 0, 0.9), mat='md_graphite')
    block(m, 0.5, 0.4, 0.32, 0.08, at=(0, 0, 0.98), mat='md_ivory')
    m.box((0.52, 0.006, 0.1), at=(0, -0.203, 1.06), mat='md_coral')
    art(m, 'cross', 0.12, 0.12, at=(0, -0.204, 1.2))
    block(m, 0.62, 0.42, 0.72, 0.1, at=(0, 0.02, 1.3), mat='md_ivory')                       # the head
    for s in (-1, 1):
        m.box((0.08, 0.44, 0.5), at=(s * 0.31, 0.02, 1.66), mat='md_coral', bevel=0.02)
    screen(m, 'nurse', 0.4, 0.5, at=(0, -0.21, 1.66), rim=0.04)
    block(m, 0.4, 0.3, 0.14, 0.06, at=(0, 0.02, 2.02), mat='md_ivory')
    art(m, 'cross', 0.1, 0.1, at=(0, -0.132, 2.09))
    beacon(m, (0.0, 0.1, 2.16), h=0.15)
    lamp(m, (-0.2, 0.22, 2.02), (-0.2, 0.25, 2.35), (0.05, -0.15, 2.36))
    stab = {}
    tools = ('syringe', 'xray', 'claw', 'scalpel', 'scanner', 'scissors')
    for k in range(6):
        n = 'arm_%d' % (k + 1)
        s, row = (-1 if k < 3 else 1), k % 3
        sh = (s * 0.32, 0.05, 1.55 - row * 0.3)
        el = (s * 0.62, -0.05, 1.75 - row * 0.35)
        wr = (s * 0.85, -0.3, 1.6 - row * 0.4)
        b.bone(n, sh, wr, 'body')
        m = b.on(n)
        m.tube([sh, el, wr], 0.03, mat='md_ivory', seg=6)
        for p in (sh, el):
            m.ball(0.045, at=p, mat='md_brass', seg=8)
        m.ball(0.04, at=wr, mat='md_coral', seg=8)
        _tool(m, tools[k], wr, (s * 0.2, -0.95, -0.1))
        stab[n] = K((0, (0, 0, 0)), (0.12 + 0.03 * k, (-25, 0, s * 10)), (0.22 + 0.03 * k, (30, 0, -s * 8)), (0.5, (0, 0, 0)))
    stab['body'] = K((0, (0, 0, 0), (0, 0, 0)), (0.2, (-6, 0, 0), (0, -0.15, 0)), (0.5, (0, 0, 0), (0, 0, 0)))
    wave = {'arm_%d' % (k + 1): cyc(2.0, 8, lambda p, k=k: (8 * sn(p, k * 0.17), 0, 6 * sn(p, k * 0.11 + 0.3))) for k in range(6)}
    return b.finish(idle=2.0, walk=0.7, bob=0.02, swing=0, lift=0, attack=stab, attack_len=0.5, die='drop', drop=0.3,
                    die_len=1.0, idle_extra=wave)


ACTORS_CLINIC = {'md_injector': injector, 'md_nurse_bot': nurse_bot}
