"""The very Have-Not monsters (Eric's list of 30 Nov; the grandeur design's step 7): the Nurse Bot, DoomDash, the
Gunslinger, the Whamster-Ball, Smile-Or-Else come off its wall, the Happy-Fun-Machine, the Scrubber and the Glorph.
Code-built and rigged like the rest (actors2.Build); their materials are the Curios kit's (their defs say "kit":
"curios"). All face Blender's front view (-Y); sizes are real metres. Flyers are built at the height they fly."""
import math
import mz
import kits_curios3
from actors import cyc, sn
from actors2 import Build, K

mz.define_materials(kits_curios3.MATS)          # (the Curios kit's, so a build of these alone knows them)


# ---------------------------------------------------------------- the Nurse Bot
def nurse_bot():
    """A full-length mirror of a screen on a gliding base, a smiling nurse on it from head to toe; behind it, a collar of
    six thin arms, every one ending in a needle or a blade, that reach round both sides of the glass."""
    b = Build('nurse_bot')
    b.bone('body', (0, 0, 0.3), (0, 0, 2.1))
    m = b.on('body')
    m.cyl(0.45, 0.25, at=(0, 0, 0.18), mat='cu_white', seg=20, r2=0.35)                    # the base
    for k in range(3):
        a = k * 2 * math.pi / 3 + 0.5
        m.ball(0.08, at=(0.36 * math.cos(a), 0.36 * math.sin(a), 0.08), mat='rubber', seg=8)
    m.cyl(0.08, 0.5, at=(0, 0.1, 0.55), mat='chrome', seg=10)
    m.box((0.78, 0.12, 1.66), at=(0, 0.02, 1.25), mat='cu_white', bevel=0.12)              # the screen's case
    m.box((0.66, 0.02, 1.52), at=(0, -0.05, 1.25), mat='cu_nurse')                         # the screen
    m.ball(0.12, at=(0, 0.12, 2.15), mat='cu_white', seg=12, scale=(1.4, 0.8, 0.6))       # a nurse's cap of a top
    m.box((0.12, 0.02, 0.04), at=(0, 0.01, 2.17), mat='eye_red')
    m.cyl(0.22, 0.12, at=(0, 0.2, 1.75), rot=(90, 0, 0), mat='hull_dark', seg=14)          # the collar the arms come from
    stab = {}
    for k in range(6):
        a = math.radians(-70 + k * 28)                                                  # round the back and sides
        n = 'arm_%d' % (k + 1)
        s = 1 if k >= 3 else -1
        x0, y0, z0 = 0.2 * math.sin(a) * 1.0 + s * 0.05, 0.25, 1.75 + 0.12 * math.cos(a * 2)
        x1, y1, z1 = s * (0.55 + 0.1 * (k % 3)), -0.15 - 0.1 * (k % 2), 1.3 + 0.25 * (k % 3)
        b.bone(n, (x0, y0, z0), (x1, y1, z1), 'body')
        m = b.on(n)
        m.tube([(x0, y0, z0), ((x0 + x1) / 2 + s * 0.15, y0 - 0.05, (z0 + z1) / 2 + 0.2), (x1, y1, z1)], 0.025, mat='chrome', seg=6)
        m.ball(0.04, at=(x1, y1, z1), mat='trim', seg=8)
        m.cyl(0.012, 0.28, at=(x1, y1 - 0.14, z1), rot=(90, 0, 0), mat='chrome' if k % 2 else 'glow_red', seg=6, r2=0.002)
        stab[n] = K((0, (0, 0, 0)), (0.12 + 0.03 * k, (-25, 0, s * 10)), (0.22 + 0.03 * k, (30, 0, -s * 8)), (0.5, (0, 0, 0)))
    stab['body'] = K((0, (0, 0, 0), (0, 0, 0)), (0.2, (-6, 0, 0), (0, -0.15, 0)), (0.5, (0, 0, 0), (0, 0, 0)))
    wave = {'arm_%d' % (k + 1): cyc(2.0, 8, lambda p, k=k: (8 * sn(p, k * 0.17), 0, 6 * sn(p, k * 0.11 + 0.3))) for k in range(6)}
    return b.finish(idle=2.0, walk=0.7, bob=0.02, swing=0, lift=0, attack=stab, attack_len=0.5, die='drop', drop=0.3, die_len=1.0,
                    idle_extra=wave)


# ---------------------------------------------------------------- DoomDash
def doomdash():
    """A delivery robot: a squat four-wheeled cart with a smiling screen for a face, a big insulated bag on its back
    with a lit logo, a whip of an antenna with a little orange flag, and two short arms to hand over (throw) your order."""
    b = Build('doomdash')
    b.bone('body', (0, 0.3, 0.45), (0, -0.3, 0.45))
    m = b.on('body')
    m.box((0.7, 0.95, 0.4), at=(0, 0, 0.42), mat='hull', bevel=0.08)
    for x in (-0.36, 0.36):
        for y in (-0.32, 0.32):
            m.cyl(0.16, 0.1, at=(x, y, 0.18), rot=(0, 90, 0), mat='rubber', seg=14)
    m.box((0.5, 0.05, 0.28), at=(0, -0.48, 0.48), mat='screen')
    for x in (-0.1, 0.1):
        m.box((0.05, 0.02, 0.07), at=(x, -0.51, 0.54), mat='glow_cyan')
    m.box((0.18, 0.02, 0.03), at=(0, -0.51, 0.42), mat='glow_cyan')
    m.box((0.66, 0.66, 0.6), at=(0, 0.1, 0.95), mat='cu_red', bevel=0.06)                  # the bag
    m.box((0.4, 0.02, 0.2), at=(0, -0.24, 1.0), mat='glow_amber')                          # its logo, lit
    m.box((0.68, 0.68, 0.05), at=(0, 0.1, 1.26), mat='hull_dark')
    names = b.chain('mast', [(0.25, 0.35, 1.27), (0.27, 0.37, 1.7), (0.3, 0.4, 2.1), (0.33, 0.43, 2.45)], 0.012, 'chrome', sway=14)
    m = b.on(names[-1])
    m.prism([(0, 0), (0.25, 0.07), (0, 0.14)], 0.01, at=(0.33, 0.43, 2.3), rot=(90, 0, 0), mat='cu_glow_gold')
    for s in (-1, 1):
        n = 'arm_%s' % ('l' if s > 0 else 'r')
        b.bone(n, (s * 0.36, -0.2, 0.6), (s * 0.36, -0.55, 0.75), 'body')
        m = b.on(n)
        m.tube([(s * 0.36, -0.2, 0.6), (s * 0.38, -0.4, 0.68), (s * 0.36, -0.55, 0.75)], 0.035, mat='trim', seg=6)
        m.box((0.16, 0.16, 0.12), at=(s * 0.36, -0.6, 0.78), mat='cu_paper', bevel=0.02)     # a package in each hand
    toss = {'arm_l': K((0, (0, 0, 0)), (0.3, (50, 0, 0)), (0.45, (-60, 0, 0)), (0.8, (0, 0, 0))),
            'arm_r': K((0, (0, 0, 0)), (0.3, (50, 0, 0)), (0.45, (-60, 0, 0)), (0.8, (0, 0, 0))),
            'body': K((0, (0, 0, 0), (0, 0, 0)), (0.3, (6, 0, 0), (0, 0.05, 0)), (0.45, (-6, 0, 0), (0, -0.05, 0)), (0.8, (0, 0, 0), (0, 0, 0)))}
    return b.finish(idle=1.6, walk=0.4, bob=0.03, swing=0, lift=0, attack=toss, attack_len=0.8, die='roll', drop=0.15, die_len=0.9)


# ---------------------------------------------------------------- the Gunslinger
def gunslinger():
    """A gunslinger robot out of a Wild West show: a barrel of a chest, a duster coat of riveted plates, a wide brimmed
    hat over two lamp eyes, a long-barrelled revolver in its right hand and a bottle in its left."""
    b = Build('gunslinger')
    b.bone('body', (0, 0, 0.95), (0, 0, 1.6))
    b.bone('head', (0, 0, 1.62), (0, -0.05, 1.95), 'body')
    m = b.on('body')
    m.cyl(0.3, 0.6, at=(0, 0, 1.3), mat='copper', seg=16)
    for z in (1.08, 1.52):
        m.cyl(0.31, 0.05, at=(0, 0, z), mat='hull_dark', seg=16)
    m.box((0.66, 0.5, 0.5), at=(0, 0.04, 0.92), mat='cu_leather', bevel=0.05)              # the duster's skirt
    m.box((0.5, 0.06, 0.08), at=(0, -0.3, 1.02), mat='hull_dark')                          # the gun belt
    m.box((0.1, 0.03, 0.08), at=(0, -0.33, 1.02), mat='gold')
    m = b.on('head')
    m.cyl(0.17, 0.26, at=(0, 0, 1.78), mat='trim', seg=12)
    for x in (-0.07, 0.07):
        m.ball(0.035, at=(x, -0.16, 1.8), mat='glow_amber', seg=8)
    m.cyl(0.42, 0.03, at=(0, 0, 1.92), mat='cu_leather', seg=24)                           # the brim
    m.cyl(0.18, 0.2, at=(0, 0, 2.02), mat='cu_leather', seg=14, r2=0.15)
    m.cyl(0.185, 0.04, at=(0, 0, 1.95), mat='hull_dark', seg=14)
    for s in (-1, 1):
        b.leg('leg_%s' % ('l' if s > 0 else 'r'), (s * 0.15, 0, 0.9), (s * 0.17, -0.1, 0.48), (s * 0.18, 0.02, 0.0), r=(0.07, 0.05),
              mats=('hull_dark', 'trim'), kind='under', phase=0 if s > 0 else 0.5, pad=0.1)
    b.bone('arm_r', (-0.36, 0, 1.5), (-0.4, -0.3, 1.1), 'body')
    m = b.on('arm_r')
    m.ball(0.08, at=(-0.36, 0, 1.5), mat='trim', seg=8)
    m.tube([(-0.36, 0, 1.5), (-0.42, -0.08, 1.25), (-0.4, -0.3, 1.1)], 0.05, mat='copper', seg=7)
    m.box((0.06, 0.4, 0.07), at=(-0.4, -0.5, 1.12), mat='chrome')                          # the revolver's barrel
    m.cyl(0.05, 0.08, at=(-0.4, -0.32, 1.12), rot=(90, 0, 0), mat='trim', seg=8)
    m.box((0.05, 0.08, 0.14), at=(-0.4, -0.26, 1.04), mat='cu_wood')
    b.bone('arm_l', (0.36, 0, 1.5), (0.4, -0.2, 1.1), 'body')
    m = b.on('arm_l')
    m.ball(0.08, at=(0.36, 0, 1.5), mat='trim', seg=8)
    m.tube([(0.36, 0, 1.5), (0.42, -0.05, 1.25), (0.4, -0.2, 1.1)], 0.05, mat='copper', seg=7)
    m.cyl(0.05, 0.22, at=(0.4, -0.24, 1.15), mat='glass', seg=10)                           # the bottle
    m.cyl(0.02, 0.08, at=(0.4, -0.24, 1.3), mat='glass', seg=8)
    draw = {'arm_r': K((0, (0, 0, 0)), (0.25, (-80, 0, 0)), (0.35, (-95, 0, 0)), (0.45, (-80, 0, 0)), (0.9, (0, 0, 0))),
            'body': K((0, (0, 0, 0), (0, 0, 0)), (0.25, (0, 0, 15), (0, 0, 0)), (0.35, (4, 0, 15), (0, 0.04, 0)), (0.9, (0, 0, 0), (0, 0, 0)))}
    sway = {'body': cyc(3.0, 8, lambda p: ((3 * sn(p), 4 * sn(p, 0.25), 0), (0, 0, 0))),        # it has had a few
            'head': cyc(3.0, 8, lambda p: (6 * sn(p, 0.4), 0, 8 * sn(p, 0.1)))}
    return b.finish(idle=3.0, walk=0.9, bob=0.03, swing=24, lift=18, attack=draw, attack_len=0.9, die='drop', drop=0.5, die_len=1.1,
                    idle_extra=sway, lean=4)


# ---------------------------------------------------------------- the Whamster-Ball
def whamster():
    """A plastic ball two metres across, scuffed and taped, a vent ring round its middle; inside it a hamster the size of
    a pit bull, cheeks stuffed, running flat out. The ball rolls; the hamster stays upright inside it."""
    b = Build('whamster')
    b.bone('body', (0, 0, 0.5), (0, 0, 1.5))
    b.bone('ball', (0, 0, 1.0), (0, -0.6, 1.0), 'body')
    m = b.on('ball')
    m.ball(1.0, at=(0, 0, 1.0), mat='glass', seg=24)
    m.ring(1.0, 0.03, at=(0, 0, 1.0), rot=(0, 90, 0), mat='cu_yellow', seg=32, tseg=6)
    for k in range(6):
        a = k * math.pi / 3
        m.box((0.25, 0.02, 0.12), at=(0.99 * math.cos(a), 0, 1.0 + 0.99 * math.sin(a)), rot=(0, -math.degrees(a), 0), mat='hull_dark')
    m = b.on('body')
    m.ball(0.38, at=(0, 0.05, 0.62), mat='cu_fur', seg=16, scale=(1.0, 1.35, 0.9))         # the hamster
    m.ball(0.26, at=(0, -0.38, 0.75), mat='cu_fur', seg=14, scale=(1.1, 1.0, 0.95))        # its head
    for s in (-1, 1):
        m.ball(0.13, at=(s * 0.2, -0.42, 0.7), mat='cu_fur', seg=10)                         # its cheeks, stuffed
        m.ball(0.08, at=(s * 0.16, -0.32, 0.98), mat='flesh_pale', seg=8, scale=(1, 0.4, 1))  # its ears
        m.ball(0.035, at=(s * 0.1, -0.6, 0.82), mat='cu_ink', seg=8)
    m.ball(0.035, at=(0, -0.64, 0.72), mat='glow_pink', seg=6)
    m.box((0.05, 0.02, 0.06), at=(0, -0.62, 0.64), mat='cu_white')                          # teeth
    run = {}
    for k, (x, y) in enumerate(((0.2, -0.2), (-0.2, -0.2), (0.2, 0.3), (-0.2, 0.3))):
        n = 'paw_%d' % (k + 1)
        b.bone(n, (x, y, 0.45), (x, y - 0.05, 0.12), 'body')
        m = b.on(n)
        m.tube([(x, y, 0.45), (x, y - 0.05, 0.14)], 0.05, mat='cu_fur', seg=6)
        m.ball(0.06, at=(x, y - 0.07, 0.12), mat='flesh_pale', seg=8)
        run[n] = cyc(0.35, 8, lambda p, k=k: (40 * sn(p, 0.5 * (k % 2) + 0.25 * (k // 2)), 0, 0))
    run['ball'] = cyc(0.7, 16, lambda p: (-360 * p, 0, 0))                                  # one turn of the ball a stride
    idle = {'ball': cyc(3.0, 4, lambda p: (0, 0, 0)), 'paw_1': cyc(3.0, 8, lambda p: (10 * sn(p * 4), 0, 0))}
    bump = {'ball': K((0, (0, 0, 0)), (0.3, (-90, 0, 0)), (0.6, (-180, 0, 0))),
            'body': K((0, (0, 0, 0), (0, 0, 0)), (0.3, (0, 0, 0), (0, -0.5, 0.1)), (0.6, (0, 0, 0), (0, 0, 0)))}
    return b.finish(idle=3.0, walk=0.7, bob=0.02, swing=0, lift=0, attack=bump, attack_len=0.6, die='other', drop=0.05, die_len=1.0,
                    idle_extra=idle, walk_extra=run)


# ---------------------------------------------------------------- Smile-Or-Else, come off its wall
def smile():
    """A great yellow smiley face come off its wall: a bulging disc a metre and a half across, two black eyes, and a grin
    that opens right across it on a mouthful of teeth. It flies at chest height."""
    b = Build('smile')
    Z = 1.5
    b.bone('body', (0, 0.3, Z), (0, -0.3, Z))
    b.bone('jaw', (0, -0.1, Z - 0.05), (0, -0.4, Z - 0.35), 'body')
    m = b.on('body')
    m.ball(0.7, at=(0, 0, Z + 0.05), mat='cu_yellow', seg=24, scale=(1, 0.4, 0.95))
    for x in (-0.22, 0.22):
        m.ball(0.09, at=(x, -0.27, Z + 0.25), mat='cu_ink', seg=10, scale=(0.8, 0.5, 1.4))
    m.ring(0.71, 0.025, at=(0, 0, Z + 0.05), rot=(90, 0, 0), mat='glow_green', seg=32, tseg=6)
    for k in range(9):                                                                     # the upper teeth
        a = math.radians(200 + k * 17.5)
        m.prism([(-0.04, 0), (0.04, 0), (0, -0.09)], 0.03, at=(0.44 * math.cos(a), -0.27, Z - 0.02 + 0.2 * math.sin(a) + 0.1), rot=(90, 0, 0), mat='cu_white')
    m = b.on('jaw')
    m.ball(0.5, at=(0, -0.05, Z - 0.22), mat='cu_yellow', seg=18, scale=(0.95, 0.38, 0.4))
    m.ball(0.42, at=(0, -0.14, Z - 0.16), mat='cu_flesh', seg=16, scale=(0.95, 0.2, 0.28))
    for k in range(8):
        a = math.radians(205 + k * 18.5)
        m.prism([(-0.04, 0), (0.04, 0), (0, 0.09)], 0.03, at=(0.42 * math.cos(a), -0.26, Z - 0.12 + 0.12 * math.sin(a)), rot=(90, 0, 0), mat='cu_white')
    chomp = {'jaw': K((0, (0, 0, 0)), (0.15, (35, 0, 0)), (0.3, (-5, 0, 0)), (0.5, (0, 0, 0))),
             'body': K((0, (0, 0, 0), (0, 0, 0)), (0.15, (-10, 0, 0), (0, 0.1, 0)), (0.3, (12, 0, 0), (0, -0.4, 0)), (0.5, (0, 0, 0), (0, 0, 0)))}
    grin = {'jaw': cyc(1.8, 8, lambda p: (6 + 6 * sn(p), 0, 0))}
    return b.finish(idle=1.8, walk=0.6, bob=0.08, swing=0, lift=0, attack=chomp, attack_len=0.5, die='drop', drop=1.2, die_len=0.9,
                    idle_extra=grin, walk_extra={'jaw': cyc(0.6, 8, lambda p: (10 + 10 * sn(p), 0, 0))})


# ---------------------------------------------------------------- the Happy-Fun-Machine
def happy_fun():
    """A friendly vending machine on two little legs in sneakers, waving two little arms: glossy white and candy pink,
    newer than anything round it, a screen of a face playing snippets from before the war, a token slot for a mouth."""
    b = Build('happy_fun')
    b.bone('body', (0, 0, 0.55), (0, 0, 2.0))
    m = b.on('body')
    m.box((0.95, 0.65, 1.45), at=(0, 0, 1.28), mat='cu_white', bevel=0.1)
    m.box((0.97, 0.67, 0.12), at=(0, 0, 2.0), mat='cu_pink', bevel=0.05)
    m.box((0.72, 0.03, 0.52), at=(0, -0.33, 1.55), mat='cu_happy')                          # its face
    m.box((0.3, 0.03, 0.05), at=(0, -0.335, 1.18), mat='hull_dark')                         # the token slot
    m.box((0.7, 0.03, 0.12), at=(0, -0.335, 0.95), mat='cu_pink')
    for k in range(5):
        m.ball(0.04, at=(-0.3 + k * 0.15, -0.34, 2.0), mat='cu_glow_gold', seg=6)
    for s in (-1, 1):
        b.leg('leg_%s' % ('l' if s > 0 else 'r'), (s * 0.25, 0, 0.6), (s * 0.27, -0.06, 0.32), (s * 0.27, 0.0, 0.0), r=(0.05, 0.04),
              mats=('chrome', 'chrome'), kind='under', phase=0 if s > 0 else 0.5)
        m = b.on('leg_%s_b' % ('l' if s > 0 else 'r'))
        m.box((0.14, 0.26, 0.1), at=(s * 0.27, -0.06, 0.05), mat='cu_pink', bevel=0.04)      # its sneakers
        n = 'arm_%s' % ('l' if s > 0 else 'r')
        b.bone(n, (s * 0.5, 0, 1.5), (s * 0.75, -0.1, 1.2), 'body')
        m = b.on(n)
        m.tube([(s * 0.48, 0, 1.5), (s * 0.66, -0.06, 1.38), (s * 0.75, -0.1, 1.2)], 0.035, mat='chrome', seg=6)
        m.ball(0.08, at=(s * 0.76, -0.1, 1.17), mat='cu_white', seg=10)                      # a little glove
    wave = {'arm_l': cyc(1.6, 8, lambda p: (0, 30 * sn(p), 40 + 20 * sn(p))), 'arm_r': cyc(1.6, 8, lambda p: (0, 0, -10 * sn(p, 0.3)))}
    pat = {'arm_r': K((0, (0, 0, 0)), (0.3, (-60, 0, 0)), (0.6, (0, 0, 0))), 'arm_l': K((0, (0, 0, 0)), (0.6, (0, 0, 0)))}
    return b.finish(idle=1.6, walk=0.5, bob=0.05, swing=30, lift=26, attack=pat, attack_len=0.6, die='drop', drop=0.4, die_len=1.0,
                    idle_extra=wave, lean=3)


# ---------------------------------------------------------------- the Scrubber
def scrubber():
    """A squat floor-cleaning tube: a tank on a skirt of a spinning brush, two mops on arms that sweep side to side,
    hoses looping out of its lid. It cleans. That is all it does."""
    b = Build('scrubber')
    b.bone('body', (0, 0, 0.2), (0, 0, 1.2))
    b.bone('brush', (0, 0, 0.1), (0, 0, 0.25), 'body')
    m = b.on('body')
    m.cyl(0.42, 0.85, at=(0, 0, 0.62), mat='accent2', seg=18)
    m.cyl(0.44, 0.06, at=(0, 0, 1.06), mat='hull_dark', seg=18)
    m.cyl(0.3, 0.1, at=(0, 0, 1.12), mat='trim', seg=14)
    m.box((0.2, 0.03, 0.1), at=(0, -0.43, 0.8), mat='glow_amber')
    for k in range(3):
        a = k * 2.1
        m.tube([(0.2 * math.cos(a), 0.2 * math.sin(a), 1.16), (0.5 * math.cos(a + 0.4), 0.5 * math.sin(a + 0.4), 1.35),
                (0.42 * math.cos(a + 0.8), 0.42 * math.sin(a + 0.8), 0.9)], 0.03, mat='rubber', seg=6)
    m = b.on('brush')
    m.cyl(0.46, 0.14, at=(0, 0, 0.12), mat='hazard', seg=20)
    for k in range(10):
        m.box((0.42, 0.04, 0.05), at=(0, 0, 0.04), rot=(0, 0, k * 18), mat='cu_yellow')
    sweep = {}
    for s in (-1, 1):
        n = 'mop_%s' % ('l' if s > 0 else 'r')
        b.bone(n, (s * 0.42, -0.1, 0.7), (s * 0.7, -0.3, 0.05), 'body')
        m = b.on(n)
        m.tube([(s * 0.42, -0.1, 0.7), (s * 0.7, -0.3, 0.1)], 0.025, mat='chrome', seg=6)
        m.cyl(0.14, 0.12, at=(s * 0.7, -0.3, 0.06), mat='cu_paper', seg=10, r2=0.18)
        sweep[n] = cyc(1.2, 8, lambda p, s=s: (0, 0, 20 * sn(p, 0.5 if s > 0 else 0)))
    spin = dict(sweep, brush=cyc(1.2, 12, lambda p: (0, 0, 360 * p)))
    return b.finish(idle=1.2, walk=1.2, bob=0.01, swing=0, lift=0, die='drop', drop=0.2, die_len=1.0, idle_extra=spin, walk_extra=spin)


# ---------------------------------------------------------------- the Glorph
def glorph():
    """An amoeba the size of a pony: a heap of translucent green bubbles round a dark nucleus, a few eye spots, three
    pseudopods feeling the floor ahead of it. What comes out of a glorphed body; a spore is the same, a third the size."""
    b = Build('glorph')
    b.bone('body', (0, 0, 0.2), (0, 0, 1.3))
    m = b.on('body')
    for k, (x, y, z, r) in enumerate(((0, 0, 0.6, 0.62), (0.35, 0.2, 0.45, 0.42), (-0.32, 0.25, 0.42, 0.4), (0.1, -0.3, 0.5, 0.42),
                                      (-0.2, -0.15, 0.85, 0.35), (0.25, 0.1, 0.9, 0.3))):
        m.ball(r, at=(x, y, z), mat='cu_slime', seg=14, scale=(1, 1, 0.85))
    m.ball(0.22, at=(0.05, 0.05, 0.62), mat='cu_ink', seg=12)                                # the nucleus
    for x, z in ((-0.15, 0.85), (0.12, 0.92), (0.3, 0.7)):
        m.ball(0.06, at=(x, -0.5, z), mat='eye_red', seg=8)
    for k, a in enumerate((-0.6, 0.0, 0.6)):
        b.chain('pod%d_' % k, [(0.4 * math.sin(a), -0.45 * math.cos(a), 0.3), (0.7 * math.sin(a), -0.8 * math.cos(a), 0.2),
                               (0.9 * math.sin(a), -1.1 * math.cos(a), 0.08)], 0.1, 'cu_slime', sway=18)
    engulf = {'body': K((0, (0, 0, 0), (0, 0, 0)), (0.25, (-10, 0, 0), (0, 0.1, 0.1)), (0.45, (15, 0, 0), (0, -0.4, -0.05)), (0.8, (0, 0, 0), (0, 0, 0)))}
    squish = {'body': cyc(1.0, 8, lambda p: ((0, 0, 0), (0, 0.05 * sn(p), 0.04 * abs(sn(p)))))}
    return b.finish(idle=2.2, walk=1.0, bob=0.04, swing=0, lift=0, attack=engulf, attack_len=0.8, die='other', drop=0.3, die_len=1.2,
                    walk_extra=squish)


ACTORS_HAVENOT = {'nurse_bot': nurse_bot, 'doomdash': doomdash, 'gunslinger': gunslinger, 'whamster': whamster, 'smile': smile,
                  'happy_fun': happy_fun, 'scrubber': scrubber, 'glorph': glorph}
