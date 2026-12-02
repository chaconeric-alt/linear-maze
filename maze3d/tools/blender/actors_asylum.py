"""The Artilect Asylum's monster (Eric's design prompt, 1 Dec): the Interment Guardian, a squat autonomous armoured
transfer vehicle that roams the interment floor's lanes and rams whoever is in them. Enormous drum tyres, a heavy
wedge prow, blue status bars and angry red warning lights. Code-built and rigged like the rest (actors2.Build); its
materials are the Asylum kit's (its def says "kit": "asylum"). It faces Blender's front view (-Y); sizes are metres."""
import math
import mz
import kits_asylum2
from actors import cyc
from actors2 import Build, K

mz.define_materials(kits_asylum2.kit()['mats'])


def guardian():
    b = Build('aa_guardian')
    b.bone('body', (0, 0.2, 0.6), (0, 0.2, 1.8))
    m = b.on('body')
    m.box((2.2, 2.6, 0.9), at=(0, 0.3, 0.95), mat='hull', bevel=0.08)                    # the hull
    m.prism([(-1.1, 0), (1.1, 0), (0.8, -0.9), (-0.8, -0.9)], 0.8, at=(0, -0.95, 0.55), mat='trim')   # the prow, wedged
    m.box((1.6, 1.6, 0.5), at=(0, 0.6, 1.62), mat='hull_dark', bevel=0.05)              # the cab
    for k in range(4):
        m.box((0.3, 0.02, 0.06), at=(-0.5 + 0.33 * k, -0.21, 1.7), mat='glow_a')       # blue status bars
    for x in (-0.95, 0.95):
        m.ball(0.1, at=(x, -1.05, 1.15), mat='ai_red', seg=10)                          # the warning lights
        m.box((0.15, 0.02, 0.5), at=(x, -1.3, 0.85), mat='aa_hazard')
    m.cyl(0.08, 0.3, at=(0.5, 0.9, 2.0), mat='chrome', seg=8)                            # the horn
    m.cyl(0.14, 0.12, at=(0.5, 0.75, 2.16), rot=(80, 0, 0), mat='chrome', seg=10, r2=0.2)
    roll = {}
    for k, (x, y) in enumerate(((-1.25, -0.6), (1.25, -0.6), (-1.25, 1.2), (1.25, 1.2))):
        n = 'wheel_%d' % (k + 1)
        b.bone(n, (x, y, 0.55), (x + (0.3 if x > 0 else -0.3), y, 0.55), 'body')
        m = b.on(n)
        m.cyl(0.55, 0.5, at=(x, y, 0.55), rot=(0, 90, 0), mat='cable', seg=16)
        m.cyl(0.3, 0.52, at=(x, y, 0.55), rot=(0, 90, 0), mat='copper', seg=8)
        for j in range(6):
            a = j * math.pi / 3
            m.box((0.52, 0.12, 0.08), at=(x, y + 0.5 * math.cos(a), 0.55 + 0.5 * math.sin(a)), rot=(math.degrees(a), 0, 0), mat='hull_dark')
        roll[n] = cyc(0.9, 12, lambda p: (-360 * p, 0, 0))
    ram = {'body': K((0, (0, 0, 0), (0, 0, 0)), (0.3, (-6, 0, 0), (0, 0.2, 0)), (0.5, (4, 0, 0), (0, -0.6, 0)), (0.9, (0, 0, 0), (0, 0, 0)))}
    return b.finish(idle=2.0, walk=0.9, bob=0.01, swing=0, lift=0, attack=ram, attack_len=0.9, die='other', drop=0.1, die_len=1.0,
                    walk_extra=roll)


ACTORS_ASYLUM = {'aa_guardian': guardian}
