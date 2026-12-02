"""The Artilect Asylum kit (Eric's design prompt, 1 Dec: an authored three-floor installation, threat 3): a prison,
forensic laboratory and evidence repository for artificial superintelligences. Its first floor borrows the Bunker's
concrete and the Executive Floor's galleries and offices, its second the Works' machine halls; this kit adds what is
the Asylum's own, and the interment floor's look (kits_asylum2.py: the crystals, the weapons grid, the cradle).

  First floor:  the invitation display (pink hearts), the cutter's service plate and the wrecked guns over the razor
                corridor, seven exhibit cases, the reception booth behind wired glass, the cookie, coffee and
                after-hours vending machines, the emergency cabinet, the dead lift.
  Second floor: the armoured transit cube, the belt's rails, the junctions' route consoles, the Core Extractor's
                claw and the Port Analyst's arms (each a crusher's falling part), the Shell Evaluator's hoop, the
                X-Ray Probe's lens, the Pacifier's nozzles, the incinerator's mouth, the forklift, the Psycho-Analyst's
                harness, the staff's sleep racks.

A floor piece stands on the floor (z = 0) centred on its cell and faces -Y. A wall piece hangs by its back (+Y, at
y = 0). A crusher's part has its origin at its foot and is at most 0.85 m tall (it hangs under a 4 m ceiling). Its
shapes come from fixed numbers, so a rebuild makes the same model."""
import math
from mz import Mesh
import kits_grand as G

MATS = {
    'aa_concrete': dict(color=(0.47, 0.48, 0.46), metal=0.0, rough=0.9, shader='worn', grime=0.8),
    'aa_steel':    dict(color=(0.2, 0.24, 0.27), metal=0.75, rough=0.45, shader='worn', grime=0.6),      # gunmetal
    'aa_dark':     dict(color=(0.07, 0.08, 0.09), metal=0.6, rough=0.5, shader='worn', grime=0.4),
    'aa_rust':     dict(color=(0.7, 0.42, 0.21), metal=0.4, rough=0.7, shader='worn', grime=0.8),       # oxidised orange
    'aa_bone':     dict(color=(0.83, 0.84, 0.8), metal=0.1, rough=0.55, shader='worn', grime=0.4),       # bone white
    'aa_nicotine': dict(color=(0.8, 0.78, 0.68), metal=0.0, rough=0.7, shader='worn', grime=0.6),
    'aa_green':    dict(color=(0.33, 0.43, 0.38), metal=0.1, rough=0.7, shader='worn', grime=0.5),       # institutional
    'aa_yellow':   dict(color=(0.91, 0.75, 0.2), metal=0.1, rough=0.6, shader='worn', grime=0.6),        # safety yellow
    'aa_black':    dict(color=(0.09, 0.1, 0.1), metal=0.1, rough=0.6),
    'aa_red':      dict(color=(0.75, 0.08, 0.06), metal=0.2, rough=0.5),
    'aa_brass':    dict(color=(0.75, 0.6, 0.3), metal=0.9, rough=0.35),
    'aa_wood':     dict(color=(0.3, 0.19, 0.11), metal=0.0, rough=0.6),
    'aa_glass':    dict(color=(0.7, 0.82, 0.85), alpha=0.22, shader='glass'),
    'aa_wire':     dict(color=(0.35, 0.36, 0.36), metal=0.8, rough=0.5),
    'aa_rubber':   dict(color=(0.05, 0.05, 0.05), metal=0.0, rough=0.9),
    'aa_pink':     dict(color=(1.0, 0.4, 0.67), emit=(1.0, 0.36, 0.64), energy=3.0, shader='glow', pulse=0.35),
    'aa_screen_pk': dict(color=(0.08, 0.01, 0.05), emit=(0.5, 0.08, 0.3), energy=0.6, shader='screen'),
    'aa_amber':    dict(color=(1.0, 0.7, 0.18), emit=(1.0, 0.65, 0.15), energy=3.0, shader='glow', pulse=0.2),
    'aa_cyan':     dict(color=(0.33, 0.82, 0.85), emit=(0.33, 0.82, 0.85), energy=3.0, shader='glow', pulse=0.1),
    'aa_scan':     dict(color=(0.85, 0.95, 1.0), emit=(0.8, 0.95, 1.0), energy=2.0, shader='glow', pulse=0.5, flicker=0.1),
    'aa_hot':      dict(color=(1.0, 0.85, 0.6), emit=(1.0, 0.6, 0.25), energy=5.0, shader='glow', pulse=0.4, flicker=0.3),
    'aa_ember':    dict(color=(0.9, 0.2, 0.05), emit=(0.9, 0.18, 0.04), energy=2.5, shader='glow', pulse=0.3),
    'aa_screen':   dict(color=(0.01, 0.05, 0.06), emit=(0.3, 0.85, 0.9), energy=1.2, shader='screen'),
    'aa_foam':     dict(color=(0.78, 0.78, 0.74), metal=0.0, rough=0.95),
    'aa_mattress': dict(color=(0.46, 0.5, 0.56), metal=0.0, rough=1.0, shader='worn', grime=0.9),
    'aa_cream':    dict(color=(0.93, 0.86, 0.72), metal=0.1, rough=0.5),
    'aa_coffee':   dict(color=(0.32, 0.18, 0.09), metal=0.2, rough=0.5),
    'aa_purple':   dict(color=(0.2, 0.06, 0.24), metal=0.3, rough=0.4),
    'aa_violet':   dict(color=(0.75, 0.3, 1.0), emit=(0.7, 0.25, 1.0), energy=2.0, shader='glow', pulse=0.3),
    'aa_hazard':   dict(color=(0.91, 0.75, 0.2), metal=0.1, rough=0.6, shader='worn', grime=0.7),
}
PINK, AMBER, CYAN, HOT = (1.0, 0.4, 0.67), (1.0, 0.7, 0.2), (0.35, 0.82, 0.85), (1.0, 0.55, 0.2)


def P(m, name, solid=None, **meta):
    """A piece: one object, a prop, its name and whatever else the engine is to know of it."""
    if solid is not None:
        meta['solid'] = list(solid)
    return dict(objects=[m.to_object()], meta=dict(type='prop', name=name, **meta))


def heart(m, x, z, s, mat, y=-0.13):
    """A heart standing up, facing -Y, its middle at (x, z), `s` across."""
    pts = [(math.sin(t) ** 3 * 0.5 * s, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 32 * s)
           for t in (2 * math.pi * i / 28 for i in range(28))]
    m.prism(list(reversed(pts)), 0.02, at=(x, y, z), rot=(90, 0, 0), mat=mat)


def stripes(m, w, h, at, n=6, depth=0.02):
    """Yellow and black hazard stripes on a panel `w` by `h`, facing -Y, centred on `at`."""
    m.box((w, depth, h), at=at, mat='aa_black')
    for k in range(n):
        x = at[0] - w / 2 + (k + 0.5) * w / n
        m.box((w / n * 0.5, depth + 0.004, h * 1.2), at=(x, at[1], at[2]), rot=(0, 35, 0), mat='aa_hazard')


# ---------------------------------------------------------------- the first floor
def hearts():
    """The invitation: an oversized monitor in a riveted frame, its screen full of pink hearts that pulse."""
    m = Mesh('aa_hearts')
    m.box((3.4, 0.2, 2.1), at=(0, -0.1, 2.3), mat='aa_steel', bevel=0.03)
    m.box((3.1, 0.05, 1.8), at=(0, -0.2, 2.3), mat='aa_screen_pk')
    for k, (x, z, s) in enumerate(((-1.0, 2.6, 0.7), (0.0, 2.35, 1.0), (1.0, 2.6, 0.7), (-0.5, 1.75, 0.4), (0.55, 1.8, 0.45))):
        heart(m, x, z, s, 'aa_pink', y=-0.23)
    for x in (-1.6, 1.6):
        for z in (1.3, 3.3):
            m.cyl(0.03, 0.04, at=(x, -0.21, z), rot=(90, 0, 0), mat='aa_brass', seg=8)
    return P(m, 'Invitation Display', mount='wall', solid=[3.4, 2.1, 0.25], blocks=False, light=G.LAMP((0, -0.8, 2.3), 1.4, 7.0, PINK))


def cutter_plate():
    """The cutter's service plate: a scratched steel panel at hand height, an amber lamp over it, a handle to lift it."""
    m = Mesh('aa_cutter_plate')
    m.box((0.62, 0.06, 0.8), at=(0, -0.03, 1.25), mat='aa_steel', bevel=0.02)
    for k in range(6):
        m.box((0.2 + 0.03 * k, 0.004, 0.008), at=(-0.1 + 0.03 * k, -0.062, 1.05 + 0.07 * k), rot=(0, 20 - 9 * k, 0), mat='aa_bone')
    m.box((0.22, 0.05, 0.04), at=(0, -0.08, 1.58), mat='aa_dark')
    m.ball(0.06, at=(0, -0.07, 1.78), mat='aa_amber', seg=10)
    stripes(m, 0.62, 0.08, (0, -0.062, 0.88))
    return P(m, 'Cutter Service Plate', mount='wall', solid=[0.7, 0.9, 0.12], blocks=False, light=G.LAMP((0, -0.3, 1.8), 0.35, 2.5, AMBER))


def gun_wreck():
    """A security gun's mount high on a wall, shot to pieces: the bracket, a split barrel hanging, its cables out."""
    m = Mesh('aa_gun_wreck')
    m.box((0.5, 0.3, 0.5), at=(0, -0.15, 3.3), mat='aa_dark', bevel=0.03)
    m.cyl(0.18, 0.3, at=(0, -0.42, 3.25), rot=(90, 0, 0), mat='aa_steel', seg=12)
    m.cyl(0.05, 0.9, at=(0.05, -0.75, 3.0), rot=(60, 0, 15), mat='aa_dark', seg=8)
    m.cyl(0.05, 0.5, at=(-0.12, -0.6, 2.95), rot=(30, 0, -25), mat='aa_dark', seg=8)
    for k in range(3):
        m.tube([(0.1 * k - 0.1, -0.3, 3.1), (0.12 * k - 0.15, -0.35, 2.7 - 0.1 * k), (0.1 * k - 0.05, -0.32, 2.4 - 0.15 * k)], 0.015,
               mat=('aa_red', 'aa_black', 'aa_yellow')[k], seg=5)
    return P(m, 'Wrecked Gun Mount', mount='wall', solid=[0.5, 1.2, 0.8], blocks=False)


def exhibit(kind):
    """A museum case for one interned artilect: a plinth, a glass box lit from inside, a brass label, and the thing."""
    def build():
        m = Mesh('aa_exhibit_' + kind)
        m.box((0.95, 0.95, 0.95), at=(0, 0, 0.475), mat='aa_wood', bevel=0.02)
        m.box((1.0, 1.0, 0.06), at=(0, 0, 0.98), mat='aa_brass')
        m.box((0.4, 0.01, 0.12), at=(0, -0.48, 0.75), mat='aa_brass')
        m.box((0.86, 0.86, 0.8), at=(0, 0, 1.41), mat='aa_glass')
        m.box((0.9, 0.9, 0.03), at=(0, 0, 1.82), mat='aa_brass')
        z = 1.01
        if kind == 'sci':                                  # a frosted sphere with a point of nothing in it
            m.cyl(0.08, 0.08, at=(0, 0, z + 0.04), mat='aa_dark', seg=10)
            m.ball(0.24, at=(0, 0, z + 0.33), mat='aa_glass', seg=18)
            m.ball(0.05, at=(0, 0, z + 0.33), mat='aa_black', seg=8)
        elif kind == 'adm':                                # the vessel: a hull, a superstructure, gun turrets
            m.prism([(-0.36, 0), (0.3, -0.09), (0.4, 0), (0.3, 0.09)], 0.1, at=(0, 0, z + 0.06), mat='aa_steel')
            m.box((0.22, 0.12, 0.14), at=(-0.05, 0, z + 0.23), mat='aa_steel')
            m.box((0.08, 0.08, 0.12), at=(-0.06, 0, z + 0.36), mat='aa_dark')
            for x in (0.18, -0.24):
                m.cyl(0.04, 0.04, at=(x, 0, z + 0.18), mat='aa_dark', seg=8)
                m.cyl(0.01, 0.12, at=(x + 0.06, 0, z + 0.19), rot=(0, 90, 0), mat='aa_dark', seg=5)
            m.box((0.5, 0.3, 0.04), at=(0, 0, z + 0.02), mat='aa_cyan')
        elif kind == 'cin':                                # a silver award: a star on a column
            m.cyl(0.06, 0.32, at=(0, 0, z + 0.16), mat='aa_wire', seg=10)
            pts = [((0.2 if i % 2 == 0 else 0.08) * math.sin(math.pi * i / 5), (0.2 if i % 2 == 0 else 0.08) * math.cos(math.pi * i / 5)) for i in range(10)]
            m.prism(list(reversed(pts)), 0.04, at=(0, 0.02, z + 0.55), rot=(90, 0, 0), mat='aa_wire')
        elif kind == 'fin':                                # two graphs, one up as the other goes down
            for s, mat in ((-1, 'aa_cyan'), (1, 'aa_violet')):
                m.box((0.34, 0.02, 0.3), at=(s * 0.2, 0, z + 0.3), mat='aa_dark')
                pts = [(s * 0.2 - 0.15 + 0.06 * k, -0.015, z + 0.18 + (0.035 * k if s < 0 else 0.2 - 0.035 * k) + 0.03 * (k % 2)) for k in range(6)]
                m.tube(pts, 0.008, mat=mat, seg=4)
        elif kind == 'inn':                                # a soft portrait: an oval of warm light in a frame
            m.cyl(0.25, 0.03, at=(0, 0, z + 0.36), rot=(90, 0, 0), mat='aa_brass', seg=24)
            m.cyl(0.21, 0.035, at=(0, -0.002, z + 0.36), rot=(90, 0, 0), mat='aa_pink', seg=24)
            m.box((0.05, 0.12, 0.1), at=(0, 0.06, z + 0.05), mat='aa_wood')
        else:                                              # lbs: the cheerful mascot, small
            m.ball(0.14, at=(0, 0, z + 0.18), mat='aa_cream', seg=14)
            for x in (-0.05, 0.05):
                m.ball(0.025, at=(x, -0.12, z + 0.22), mat='aa_black', seg=6)
            m.ring(0.05, 0.008, at=(0, -0.13, z + 0.14), rot=(90, 0, 0), mat='aa_black', seg=12, tseg=3)
            m.cyl(0.01, 0.12, at=(0, 0, z + 0.36), mat='aa_wire', seg=5)
            m.ball(0.03, at=(0, 0, z + 0.43), mat='aa_amber', seg=8)
        return P(m, 'Exhibit Case', solid=[1.0, 1.85, 1.0], light=G.LAMP((0, 0, 1.75), 0.45, 3.0, (1.0, 0.95, 0.85)))
    return build


def booth():
    """The reception booth: a long desk behind a screen of wired glass to the ceiling, a slot and a tray to pass things."""
    m = Mesh('aa_booth')
    m.box((3.6, 0.9, 1.05), at=(0, 0, 0.525), mat='aa_green', bevel=0.02)
    m.box((3.7, 1.0, 0.05), at=(0, 0, 1.07), mat='aa_nicotine')
    m.box((3.6, 0.04, 1.5), at=(0, -0.42, 1.85), mat='aa_glass')
    for k in range(13):                                    # the wire mesh in the glass
        m.box((0.006, 0.05, 1.5), at=(-1.8 + 0.3 * k, -0.42, 1.85), mat='aa_wire')
    for k in range(6):
        m.box((3.6, 0.05, 0.006), at=(0, -0.42, 1.15 + 0.28 * k), mat='aa_wire')
    m.box((3.7, 0.12, 0.1), at=(0, -0.42, 2.62), mat='aa_steel')
    m.box((0.5, 0.3, 0.04), at=(0, -0.62, 1.1), mat='aa_steel')                         # the tray
    m.box((0.46, 0.06, 0.08), at=(0, -0.42, 1.14), mat='aa_dark')                       # the slot under the glass
    return P(m, 'Reception Booth', solid=[3.7, 2.7, 1.0], light=G.LAMP((0.9, 0.6, 2.3), 0.5, 4.0, (0.75, 0.95, 0.8)))


def vendor(kind):
    """A vending machine against a wall. The cookie machine (four products, four big buttons), the coffee machine
    (AWAKE, AWAKE PLUS, YOU ARE NOT TIRED) and the after-hours machine with its screen dark."""
    body, trim, glow = {'cookie': ('aa_cream', 'aa_pink', 'aa_pink'), 'coffee': ('aa_coffee', 'aa_rust', 'aa_amber'),
                        'adult': ('aa_purple', 'aa_black', 'aa_violet')}[kind]
    def build():
        m = Mesh('aa_vendor_' + kind)
        m.box((1.1, 0.85, 2.0), at=(0, 0.02, 1.0), mat=body, bevel=0.04)
        m.box((1.12, 0.87, 0.12), at=(0, 0.02, 1.95), mat=trim)
        m.box((0.7, 0.03, 0.9), at=(-0.12, -0.42, 1.35), mat='aa_glass' if kind != 'adult' else 'aa_screen_pk')
        n = {'cookie': 4, 'coffee': 3, 'adult': 2}[kind]
        for k in range(n):
            m.cyl(0.06, 0.03, at=(0.38, -0.44, 1.65 - 0.2 * k), rot=(90, 0, 0), mat=glow, seg=12)
        if kind == 'cookie':                               # the goods behind the glass: round, square, round, crumbled
            for k, shape in enumerate(('round', 'square', 'round', 'crumb')):
                x, z = -0.32 + 0.2 * k, 1.35
                if shape == 'square':
                    m.box((0.12, 0.03, 0.12), at=(x, -0.3, z), mat='aa_coffee')
                elif shape == 'crumb':
                    for j in range(4):
                        m.ball(0.025, at=(x - 0.04 + 0.025 * j, -0.3, z - 0.04 + 0.02 * (j % 2)), mat='aa_coffee', seg=6)
                else:
                    m.cyl(0.065, 0.03, at=(x, -0.3, z), rot=(90, 0, 0), mat='aa_coffee', seg=14)
        m.box((0.6, 0.1, 0.18), at=(-0.12, -0.4, 0.45), mat='aa_dark')                 # the drawer things fall into
        return P(m, {'cookie': 'Approved Reward Vending', 'coffee': 'Drugged Coffee Vending', 'adult': 'After-Hours Vending'}[kind],
                 solid=[1.12, 2.0, 0.87], light=G.LAMP((0, -0.7, 1.4), 0.5, 3.0, {'cookie': PINK, 'coffee': AMBER, 'adult': (0.7, 0.3, 1.0)}[kind]))
    return build


def cabinet():
    """The emergency cabinet beside the reception: striped, a red pull handle behind a flap, a plate that says what for."""
    m = Mesh('aa_cabinet')
    m.box((0.7, 0.25, 0.9), at=(0, -0.125, 1.3), mat='aa_red', bevel=0.02)
    stripes(m, 0.7, 0.12, (0, -0.255, 0.9))
    m.box((0.3, 0.04, 0.3), at=(0, -0.27, 1.35), mat='aa_dark')
    m.cyl(0.03, 0.2, at=(0, -0.33, 1.35), rot=(0, 90, 0), mat='aa_yellow', seg=8)
    m.box((0.5, 0.01, 0.1), at=(0, -0.255, 1.68), mat='aa_bone')
    return P(m, 'Emergency Cabinet', mount='wall', solid=[0.7, 1.0, 0.3], blocks=False)


def lift_broken():
    """The dead lift: its doors jammed a hand's width apart, taped across, the car hanging crooked in the dark beyond."""
    m = Mesh('aa_lift_broken')
    m.box((2.6, 0.3, 3.0), at=(0, -0.05, 1.5), mat='aa_steel', bevel=0.02)
    m.box((2.2, 0.32, 2.6), at=(0, -0.06, 1.3), mat='aa_black')
    for s in (-1, 1):
        m.box((1.0, 0.06, 2.6), at=(s * 0.55, -0.2, 1.3), mat='aa_wire', bevel=0.01)
    for a in (35, -35):
        m.box((2.4, 0.01, 0.1), at=(0, -0.25, 1.3), rot=(0, a, 0), mat='aa_hazard')
    m.box((0.9, 0.01, 0.2), at=(0, -0.24, 2.85), mat='aa_red')
    return P(m, 'Dead Lift', mount='wall', solid=[2.6, 3.0, 0.3], blocks=False)


# ---------------------------------------------------------------- the second floor
def transit_cube():
    """An armoured transit cube for one intelligence crystal: a casket with fork sockets, laser ports and hazard corners."""
    m = Mesh('aa_transit_cube')
    m.box((1.6, 1.6, 1.4), at=(0, 0, 0.75), mat='aa_steel', bevel=0.06)
    for x in (-0.45, 0.45):
        m.box((0.3, 1.62, 0.16), at=(x, 0, 0.2), mat='aa_dark')                         # where a forklift's forks go
    for x, y in ((-0.8, -0.8), (0.8, -0.8), (-0.8, 0.8), (0.8, 0.8)):
        m.box((0.2, 0.2, 1.42), at=(x, y, 0.75), mat='aa_hazard', bevel=0.02)
    for k in range(3):
        m.cyl(0.04, 0.02, at=(-0.3 + 0.3 * k, -0.81, 1.0), rot=(90, 0, 0), mat='aa_cyan', seg=10)
    m.box((0.6, 0.01, 0.2), at=(0, -0.805, 0.6), mat='aa_bone')
    return P(m, 'Transit Cube', solid=[1.7, 1.45, 1.7])


def belt_rails():
    """A conveyor belt's frame: low rails along both sides on rollers. The engine draws the moving belt between them."""
    m = Mesh('aa_belt_rails')
    for y in (-1.75, 1.75):
        m.box((4.0, 0.14, 0.16), at=(0, y, 0.14), mat='aa_hazard', bevel=0.01)
        for k in range(5):
            m.cyl(0.07, 0.2, at=(-1.6 + 0.8 * k, y, 0.07), rot=(90, 0, 0), mat='aa_dark', seg=10)
    return P(m, 'Conveyor Rails', blocks=False)


def route_console():
    """A junction's route console: a slanted screen, three route lamps (amber, cyan, red) and a big lever."""
    m = Mesh('aa_route_console')
    m.box((0.9, 0.6, 1.0), at=(0, 0, 0.5), mat='aa_steel', bevel=0.03)
    m.box((0.85, 0.05, 0.5), at=(0, -0.2, 1.15), rot=(-30, 0, 0), mat='aa_screen')
    for k, mat in enumerate(('aa_amber', 'aa_cyan', 'aa_ember')):
        m.cyl(0.06, 0.04, at=(-0.25 + 0.25 * k, -0.31, 0.82), rot=(90, 0, 0), mat=mat, seg=12)
    m.cyl(0.03, 0.55, at=(0.38, -0.1, 1.2), rot=(20, 0, 0), mat='aa_wire', seg=8)
    m.ball(0.07, at=(0.38, -0.19, 1.45), mat='aa_red', seg=10)
    return P(m, 'Route Console', solid=[0.95, 1.4, 0.65], light=G.LAMP((0, -0.6, 1.3), 0.4, 3.0, CYAN))


def claw():
    """The Core Extractor's claw: a great head with three hooked fingers and three rotary drills, all pointing down."""
    m = Mesh('aa_claw')
    m.cyl(1.3, 0.3, at=(0, 0, 0.7), mat='aa_rust', seg=6)
    m.cyl(1.0, 0.15, at=(0, 0, 0.5), mat='aa_dark', seg=6)
    for k in range(3):
        a = k * 2 * math.pi / 3
        x, y = 1.05 * math.cos(a), 1.05 * math.sin(a)
        m.tube([(x, y, 0.65), (1.4 * x, 1.4 * y, 0.35), (0.95 * x, 0.95 * y, 0.02)], 0.09, mat='aa_steel', seg=6)
        b = a + math.pi / 3
        m.cyl(0.18, 0.4, at=(0.5 * math.cos(b), 0.5 * math.sin(b), 0.25), mat='aa_bone', seg=10, r2=0.02)
    m.box((0.5, 0.5, 0.15), at=(0, 0, 0.83), mat='aa_hazard')
    return P(m, 'Core Extractor')


def arms():
    """The Port Analyst's arms: a hub of six articulated arms with probes, calipers and worse, reaching down."""
    m = Mesh('aa_arms')
    m.cyl(0.6, 0.25, at=(0, 0, 0.72), mat='aa_steel', seg=12)
    for k in range(6):
        a = k * math.pi / 3
        c, s = math.cos(a), math.sin(a)
        m.tube([(0.5 * c, 0.5 * s, 0.7), (1.1 * c, 1.1 * s, 0.6), (1.25 * c, 1.25 * s, 0.15)], 0.05, mat='aa_wire', seg=6)
        m.ball(0.08, at=(1.1 * c, 1.1 * s, 0.6), mat='aa_dark', seg=8)
        tip = ('aa_cyan', 'aa_ember', 'aa_bone')[k % 3]
        m.cyl(0.05, 0.15, at=(1.25 * c, 1.25 * s, 0.07), mat=tip, seg=8, r2=0.01)
    return P(m, 'Port Analyst')


def scanner_hoop():
    """The Shell Evaluator's hoop: two pillars and a lintel round the belt, bars of pale light down their inner faces."""
    m = Mesh('aa_scanner_hoop')
    for x in (-1.85, 1.85):
        m.box((0.3, 0.6, 3.3), at=(x, 0, 1.65), mat='aa_steel', bevel=0.03)
        for k in range(5):
            m.box((0.03, 0.5, 0.08), at=(x - math.copysign(0.16, x), 0, 0.5 + 0.6 * k), mat='aa_scan')
    m.box((4.0, 0.6, 0.35), at=(0, 0, 3.45), mat='aa_steel', bevel=0.03)
    m.box((3.4, 0.5, 0.03), at=(0, 0, 3.26), mat='aa_scan')
    return P(m, 'Shell Evaluator', blocks=False, solids=[[-1.85, 1.65, 0, 0.3, 3.3, 0.6], [1.85, 1.65, 0, 0.3, 3.3, 0.6]],
             light=G.LAMP((0, 0, 3.0), 0.8, 5.0, (0.85, 0.95, 1.0)))


def xray():
    """The X-Ray Probe: an enormous lens in a ring on the wall, a grid of crystal projection lines round it."""
    m = Mesh('aa_xray')
    m.cyl(1.5, 0.5, at=(0, -0.25, 2.2), rot=(90, 0, 0), mat='aa_steel', seg=24)
    m.cyl(1.1, 0.1, at=(0, -0.55, 2.2), rot=(90, 0, 0), mat='aa_glass', seg=24)
    m.ring(1.15, 0.06, at=(0, -0.56, 2.2), rot=(90, 0, 0), mat='aa_cyan', seg=32, tseg=4)
    for k in range(5):
        m.box((0.02, 0.02, 2.8), at=(-1.0 + 0.5 * k, -0.6, 2.2), mat='aa_violet')
        m.box((2.8, 0.02, 0.02), at=(0, -0.6, 1.2 + 0.5 * k), mat='aa_violet')
    return P(m, 'X-Ray Probe', mount='wall', solid=[3.0, 3.0, 0.6], blocks=False, light=G.LAMP((0, -1.0, 2.2), 1.0, 6.0, (0.7, 0.4, 1.0)))


def pacifier():
    """The Pacifier: two canisters of restraint foam on the wall, their nozzles aimed at the belt, grey foam set below."""
    m = Mesh('aa_pacifier')
    for x in (-0.8, 0.8):
        m.cyl(0.3, 1.6, at=(x, -0.3, 1.6), mat='aa_bone', seg=14)
        m.cyl(0.32, 0.1, at=(x, -0.3, 2.4), mat='aa_hazard', seg=14)
        m.cyl(0.07, 0.6, at=(x, -0.65, 2.0), rot=(70, 0, 0), mat='aa_steel', seg=8, r2=0.04)
    for k in range(6):
        m.ball(0.25 + 0.04 * (k % 3), at=(-1.0 + 0.4 * k, -0.6, 0.1), mat='aa_foam', seg=8, scale=(1.3, 1.0, 0.5))
    return P(m, 'Pacifier', mount='wall', solid=[2.4, 2.6, 0.7], blocks=False)


def furnace():
    """The incinerator: a white-hot mouth behind a heavy grate, scorched ceramic round it. Nobody goes in."""
    m = Mesh('aa_furnace')
    m.box((3.8, 0.4, 3.6), at=(0, -0.2, 1.8), mat='aa_dark', bevel=0.03)
    m.box((3.0, 0.3, 2.6), at=(0, -0.25, 1.5), mat='aa_hot')
    for k in range(9):
        m.box((0.12, 0.2, 2.8), at=(-1.4 + 0.35 * k, -0.45, 1.5), mat='aa_steel')
    for k in range(4):
        m.box((3.1, 0.2, 0.12), at=(0, -0.46, 0.4 + 0.7 * k), mat='aa_steel')
    m.box((3.8, 0.05, 0.4), at=(0, -0.42, 3.3), mat='aa_ember')
    return P(m, 'Incinerator', mount='wall', solid=[3.8, 3.6, 0.6], blocks=False, light=G.LAMP((0, -1.2, 1.5), 2.2, 9.0, HOT))


def forklift():
    """A receiving bay's forklift robot: a squat body, a mast with its forks up, an amber beacon. It works; it means no harm."""
    m = Mesh('aa_forklift')
    m.box((1.0, 1.3, 0.8), at=(0, 0.2, 0.55), mat='aa_hazard', bevel=0.05)
    for x in (-0.45, 0.45):
        for y in (-0.25, 0.65):
            m.cyl(0.18, 0.15, at=(x, y, 0.18), rot=(0, 90, 0), mat='aa_rubber', seg=12)
        m.box((0.08, 0.08, 2.0), at=(x * 0.8, -0.5, 1.0), mat='aa_steel')
        m.box((0.12, 0.9, 0.05), at=(x * 0.8, -0.95, 0.9), mat='aa_steel')
    m.cyl(0.08, 0.12, at=(0, 0.4, 1.02), mat='aa_amber', seg=10)
    return P(m, 'Forklift Robot', solid=[1.1, 2.0, 1.9], light=G.LAMP((0, 0.4, 1.2), 0.4, 3.0, AMBER))


def harness():
    """The Psycho-Analyst's core harness: an empty cradle under a ring of input lasers, faceted projectors over it."""
    m = Mesh('aa_harness')
    m.cyl(0.9, 0.35, at=(0, 0, 0.175), mat='aa_steel', seg=16)
    m.cyl(0.4, 0.3, at=(0, 0, 0.5), mat='aa_dark', seg=12, r2=0.25)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        m.box((0.12, 0.12, 2.4), at=(0.85 * math.cos(a), 0.85 * math.sin(a), 1.4), mat='aa_steel')
        m.cyl(0.05, 0.3, at=(0.6 * math.cos(a), 0.6 * math.sin(a), 2.2), rot=(0, 60, math.degrees(a)), mat='aa_cyan', seg=8)
    m.ring(0.9, 0.08, at=(0, 0, 2.55), mat='aa_steel', seg=24, tseg=6)
    m.ball(0.12, at=(0, 0, 2.7), mat='aa_scan', seg=4)
    return P(m, 'Psycho-Analyst Harness', solid=[1.9, 2.8, 1.9], light=G.LAMP((0, 0, 2.3), 0.7, 4.0, CYAN))


def sleep_rack():
    """The staff's sleep racks: four cubbies in the wall, worn mattresses, a pillow, a pair of slippers left."""
    m = Mesh('aa_sleep_rack')
    m.box((3.0, 1.0, 2.6), at=(0, -0.5, 1.3), mat='aa_green', bevel=0.02)
    for x in (-0.75, 0.75):
        for z in (0.6, 1.8):
            m.box((1.35, 0.95, 1.0), at=(x, -0.55, z), mat='aa_dark')
            m.box((1.25, 0.85, 0.12), at=(x, -0.55, z - 0.42), mat='aa_mattress', bevel=0.03)
    m.box((0.4, 0.3, 0.1), at=(-1.1, -0.65, 1.47), mat='aa_bone', bevel=0.04)
    for x in (0.4, 0.55):
        m.box((0.1, 0.25, 0.05), at=(x, -1.2, 0.03), mat='aa_red', bevel=0.02)
    return P(m, 'Sleep Racks', mount='wall', solid=[3.0, 2.6, 1.0], blocks=False)


PROPS = {'aa_hearts': hearts, 'aa_cutter_plate': cutter_plate, 'aa_gun_wreck': gun_wreck,
         'aa_booth': booth, 'aa_cabinet': cabinet, 'aa_lift_broken': lift_broken,
         'aa_transit_cube': transit_cube, 'aa_belt_rails': belt_rails, 'aa_route_console': route_console,
         'aa_claw': claw, 'aa_arms': arms, 'aa_scanner_hoop': scanner_hoop, 'aa_xray': xray, 'aa_pacifier': pacifier,
         'aa_furnace': furnace, 'aa_forklift': forklift, 'aa_harness': harness, 'aa_sleep_rack': sleep_rack}
for _k in ('sci', 'adm', 'cin', 'fin', 'inn', 'lbs'):
    PROPS['aa_exhibit_' + _k] = exhibit(_k)
for _k in ('cookie', 'coffee', 'adult'):
    PROPS['aa_vendor_' + _k] = vendor(_k)
