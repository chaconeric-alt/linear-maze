"""robotorium_lz1_things.py - what stands, waits and lies in Landing Zone 1 (robotorium_lz1.py lays out the rooms; this
puts things in them; robotorium_lz1_talk.py is what they say), part by part: the arrival hall and its turnstiles; the
Welcome Atrium; the west promenade and the Concourse C gate; the east promenade and the Concourse A shutter; Guest
Services, Lost & Found and the Security Office; SVELTE; the staff wing. Every line of text is a key into
words/robotorium.json.
"""
from robotorium_kit import W, msg, fx, KICK, CYAN, RED, PINK, STENCIL, ENAMEL, DARK
from robotorium_kit import NAVY_PLATE, RED_PLATE, YELLOW_PLATE
from asylum_kit import read
import robotorium_lz1_talk as T
import robotorium_a_talk as A

AMBER = (1.0, 0.65, 0.2)


def w(key):
    return W(key, 'lz1')


def brand(name):
    return {s: 'pictures/rt_brand_%s_%s.png' % (name, s) for s in ('top', 'base', 'screen')}


def cache(F, model, at, wall, key, loot, **kw):
    """A container that opens and throws out what is in it (its words: prompt.<key>, text.<key>)."""
    return F.put(model, at, wall, use=dict(type='cache', prompt=w('prompt.' + key), text=w('text.' + key),
                                          loot=[dict(item=i) for i in loot]), **kw)


def staff_to_a():
    """The Staff Lockers' staff door into Concourse A's Receiving, for whoever has a Staff Badge."""
    from robotorium_kit import opt, panel
    return panel(w('prompt.staff_a'), w('staff_a.title'), w('staff_a.text'), [
        opt(w('staff_a.go'), [fx('travel', level='robotorium_a', arrive='receiving')], when='rt_staff_badge', close=True),
        opt(w('staff_a.no'), result=w('staff_a.no_r'), unless='rt_staff_badge')], kicker=KICK)


def sign(F, key, at, face, size=30, y=3.2, color=ENAMEL, **kw):
    return F.T.sign(w(key), list(at), face, size, y, list(color), **kw)


def place(F):
    arrival(F)
    atrium(F)
    west(F)
    east(F)
    visitors(F)
    svelte(F)
    staff(F)
    doors(F)


# ---------------------------------------------------------------- over the doors (Eric, 7 Dec: "signs over the doors to the rooms")
DOORS = (('sign.break', (6, 7), 's'), ('sign.lockers', (4, 5), 'e'), ('sign.lost', (6, 16), 'n'),
         ('sign.security', (29, 11), 'n'), ('sign.charging_bay', (22, 7), 's'), ('sign.supervisor', (28, 7), 's'),
         ('sign.concourse_c', (4, 9), 'e'), ('sign.concourse_a', (32, 9), 'w'))


def doors(F):
    """The mall's plates over its doors, read from the side they face; Guest Services' name painted on a plain fascia
    over its open front; SVELTE's own fascia, branded and lit (Eric: "svelt should have something special")."""
    for key, at, face in DOORS:
        sign(F, key, at, face, 36, 3.55, ENAMEL, plate=NAVY_PLATE, over=True)
    F.put('rt_fascia', (8, 11), None, face='n', offset=[0, 0, -0.35])
    sign(F, 'sign.guest', (8, 11), 'n', 84, 3.38, ENAMEL, painted=True, over=True, out=0.48)
    F.put('rt_fascia_svelte', (22, 11), None, face='n', offset=[0, 0, -0.35], tag='svelte_fascia', pictures={
        "logo": "pictures/rt_brand_svelte_fascia.png", "left": "pictures/rt_brand_svelte_band_l.png",
        "right": "pictures/rt_brand_svelte_band_r.png"})


# ---------------------------------------------------------------- Lift 1's arrival hall, the turnstiles
def arrival(F):
    F.T.add({"start": True, "at": [13, 16], "face": "e"})
    F.T.add({"start": "lift", "at": [13, 16], "face": "e"})
    F.T.add({"lift": [0], "at": [12, 16], "color": [1.0, 0.75, 0.35],
             "travel": {"level": "robotorium_ground", "arrive": "lift", "way": "down", "show": "lift_down", "text": W('d1', 'lift')}})
    F.actor('rt_captcha', (13, 14), off_duty=True, still=True, face='s', offset=[0.9, 0, -0.6], tag='captcha',
            talk=T.captcha(), on_death=T.SMASHED)
    for x in (14, 15, 16):                                # the scanner arches before the gates: nobody unverified passes
        F.put('arch_security', (x, 14), None, face='s', tag='turnstile_arch',
              walk={"need": "", "once": False, "cooldown": 4.0, "unless": "rt_lz1_verified", "sound": "rt_chime",
                    "color": [0.4, 0.9, 1.0], "effects": [msg(w('captcha.arch'), 'warn')]})
    sign(F, 'sign.verify', (17, 14), 's', 38, 3.3, CYAN)                # beside the gates
    sign(F, 'sign.ad1', (14, 17), 'n', 44, 3.0, PINK)                   # the ads: they hint at the answers
    sign(F, 'sign.ad2', (16, 17), 'n', 36, 3.0, PINK)
    sign(F, 'sign.ad3', (18, 15), 'w', 40, 3.0, PINK)
    sign(F, 'sign.lift1', (12, 15), 'e', 24, 3.0, plate=NAVY_PLATE)
    F.put('cu_hologram', (17, 17), None, face='n', tag='welcome', use=T.welcome())      # Management's welcome loop
    F.put('mp_bench', (18, 16), 'e')


# ---------------------------------------------------------------- the Welcome Atrium
def atrium(F):
    F.put('rt_fountain', (15, 9), None, face='s', blocks=True, tag='fountain',
          use=read(w('prompt.plaque'), w('plaque.title'), w('plaque.text'), kicker=KICK))
    F.actor('rt_greeter', (17, 10), off_duty=True, still=True, face='s', tag='greeter', talk=T.greeter())
    F.put('rt_totem', (13, 11), None, face='s', blocks=True, tag='totem', use=T.directory(),
          pictures={"head": "pictures/rt_totem_head.png", "a": "pictures/rt_totem_a.png",
                    "b": "pictures/rt_totem_b.png", "c": "pictures/rt_totem_c.png"})
    F.put('rt_mall_kiosk', (13, 6), 'n', pictures=brand('records'))
    F.put('rt_mall_kiosk', (17, 6), 'n', pictures=brand('volt'))
    F.put('mp_bench', (12, 7), 'w')
    F.put('mp_bench', (18, 7), 'e')
    F.put('ag_planter', (12, 12), None)
    F.put('ag_planter', (18, 12), None)
    F.put('cu_speaker', (15, 6), 'n')
    F.put('cu_camera_dome', (12, 6), 'n')
    F.put('cu_camera_dome', (18, 6), 'n')
    sign(F, 'sign.atrium', (15, 6), 's', 40, 6.2, ENAMEL, plate=NAVY_PLATE)       # high up, the second storey


# ---------------------------------------------------------------- the west promenade, the Concourse C gate
def west(F):
    F.put('rt_dragged', (5, 9), None, face='e', solid=False, tag='dragged',
          glide={"route": "drag", "speed": 2.4, "when": "rt_lz1_dragged", "once": True})
    F.put('dead_scavenger', (5, 8), 'n')
    cache(F, 'dead_scavenger', (5, 10), 's', 'scavenger', ['fuel_cell', 'cells'])
    F.put('dead_scavenger', (3, 10), 's')                                  # just inside, in the dark
    F.actor('ch_slorn', (1, 8), keep_to='c_dark', tag='c_thing')            # something long in there
    sign(F, 'sign.c_gate', (5, 8), 'e', 26, 3.3, RED)                        # beside the gate, a red monitor
    sign(F, 'sign.pest', (5, 10), 'e', 24, 2.2, STENCIL, painted=True)
    sign(F, 'sign.staff', (7, 8), 's', 24, 3.1, STENCIL, plate=RED_PLATE)    # by the Break Room's door
    F.put('mp_bench', (9, 8), 'n')


# ---------------------------------------------------------------- the east promenade, the Concourse A shutter
def east(F):
    F.put('rt_mall_kiosk', (26, 8), 'n', pictures=brand('chroma'))         # still lit for customers who stopped coming
    F.put('mp_bench', (30, 8), 'n')
    sign(F, 'sign.staff', (21, 8), 's', 24, 3.1, STENCIL, plate=RED_PLATE)
    sign(F, 'sign.a_shutter', (31, 8), 'w', 26, 3.3, AMBER)
    sign(F, 'sign.pest', (31, 10), 'w', 24, 2.2, STENCIL, painted=True)
    F.actor('rt_hfm_yellow', (27, 9), tag='hfm_hall')
    # behind the shutter: the bay, choked with fallen kiosks; the way on, the inner shutter into Concourse A
    # (robotorium_a.py), and where the way back from it comes out
    F.put('rt_mall_kiosk', (33, 8), None, face='w', tip=[80, 10], solid=False, pictures=brand('nibbles'))
    F.put('rt_mall_kiosk', (34, 9), None, face='s', tip=[-75, 0], solid=False, pictures=brand('palm'))
    F.put('rt_mall_kiosk', (33, 10), None, face='w', tip=[10, 85], solid=False)
    F.put('debris', (34, 8), None)
    F.put('debris', (34, 10), None)
    sign(F, 'sign.footfall', (34, 8), 'w', 24, 3.2, RED, count={"from": 41227918, "per_sec": 3})
    F.put('shutter_roller', (34, 9), 'e', tag='into_a', use=A.from_lz1())
    F.T.add({"start": "a", "at": [33, 9], "face": "w"})
    F.item('fuel_cell', (33, 9))
    for at in ((34, 8), (33, 10)):
        F.actor('roach', at, perch='ceiling', faction='monsters')


# ---------------------------------------------------------------- Guest Services, Lost & Found, the Security Office
def visitors(F):
    F.put('an_reception', (8, 13), None, face='n', tag='guest_terminal', use=T.guest_services())
    F.put('mp_seats', (5, 12), 'w')
    sign(F, 'sign.serving', (10, 12), 'w', 26, 3.0, RED)
    sign(F, 'sign.disappoint', (8, 15), 'n', 28, 3.2, ENAMEL, plate=NAVY_PLATE)
    sign(F, 'sign.lost', (7, 17), 's', 24, 2.9, ENAMEL, plate=NAVY_PLATE)
    cache(F, 'lt_box_mp', (5, 17), 'w', 'lost', ['rt_coolant', 'rt_volt_cola', 'ch_watch'], tag='lost_found')
    F.put('lt_shelf_mp', (7, 18), 's', holds=['cookies', 'circuit'])
    # the Security Office
    F.put('rt_cctv_bank', (29, 15), 's', tag='monitors', use=T.security_desk(), pictures={
        "cam1": {"files": ["pictures/rt_cam_c1.png", "pictures/rt_cam_c2.png", "pictures/rt_cam_c3.png"], "every": 2.0},
        "cam2": "pictures/rt_cam_x.png", "cam3": "pictures/rt_cam_lounge.png",
        "cam4": {"files": ["pictures/rt_cam_dark1.png", "pictures/rt_cam_dark2.png", "pictures/rt_cam_dark3.png"], "every": 0.4}})
    F.put('rt_wall_map', (31, 13), 'e', tag='plan', use=T.plan(), pictures={"map": "pictures/rt_plate_map.png"})
    F.put('ex_chair', (29, 14), None, face='s')
    cache(F, 'locker', (27, 12), 'n', 'locker', ['health', 'cells'])
    cache(F, 'footlocker', (27, 15), 'w', 'drawer', ['rt_stunner'])
    F.put('cu_camera_dome', (31, 12), 'n')


# ---------------------------------------------------------------- SVELTE (Eric, 7 Dec: it stays, a shop still trading)
def svelte(F):
    F.tag('svelte_line', (21, 14), (20, 14), (20, 13))       # the line for the booth, front first
    F.tag('catwalk', (23, 13), (24, 13), (24, 14), (23, 14))
    F.tag('promenade', (22, 12), (22, 10), (27, 9), (30, 10), (26, 10), (20, 9), (17, 8), (14, 7), (13, 9), (14, 12),
          (17, 12), (19, 9), (22, 10), (22, 12), (24, 14), (23, 14))
    F.put('rt_svelte_booth', (21, 15), 's', tag='svelte_booth', pictures={"top": "pictures/rt_brand_svelte_top.png"},
          use=read(w('svelte.prompt'), w('svelte.title'), w('svelte.text'), kicker=w('svelte.sign')),
          remake={"takes": ["monoid"], "makes": ["rt_hfm_stylish", "rt_hfm_pink", "rt_hfm_yellow", "rt_hfm_blue"],
                  "queue": "svelte_line", "space": 1.6, "first": 8, "every": 20, "secs": 4, "sound": "machine_hum",
                  "out": {"patrol": {"route": "promenade", "pause": 2.5}}})
    queue = {"greet": w('queue.greet'), "idle": w('queue.idle'), "open": w('queue.open'), "prompt": w('queue.prompt'),
             "options": [{"label": w('queue.ask_in'), "result": w('queue.ask_in_r')},
                         {"label": w('queue.ask_why'), "result": w('queue.ask_why_r')}]}
    for at in ((21, 14), (20, 14), (20, 13)):                 # regular Monoids, waiting their turn
        F.actor('monoid', at, off_duty=True, lounge='none', talk=queue, tag='svelte_queue')
    F.put('rt_svelte_gala', (22, 13), None, face='n', blocks=True, tag='svelte_gala')    # Eric's centrepiece, on the doorway's line: no way through
    for model, at, wall in (('rt_shelf_wall_b', (20, 13), 'w'), ('rt_shelf_wall', (25, 13), 'e')):   # Eric's shelving,
        F.put(model, at, wall, along=2.0, tag='svelte_shelves')                                       # one down each side
    windows(F)
    for model, at, face in (('rt_mannequin_pink', (20, 12), 'e'), ('rt_mannequin_stylish', (25, 12), 'w'),
                            ('rt_mannequin_blue', (25, 15), 'w')):
        F.put(model, at, None, face=face, tag='mannequin')     # about the floor
    F.actor('rt_hfm_pink', (23, 13), patrol={"route": "catwalk", "pause": 3.0}, tag='hfm_catwalk')
    svelte_floor(F)


def svelte_floor(F):
    """SVELTE's racks (Eric, 9 Dec: "update Svelt to have some of these fixtures of the appropriate color scheme"): the
    clothing stores' fixtures (kits_robotorium_apparel.py) in the shop's own scheme, Dusk and Pearl (black plum, pearl,
    its pink neon, chrome; robotorium_schemes.py), its clothes in its colours; its lookbooks in turn on the poster
    stand, and Eric's luxury windows in lightboxes on the walls. Clear of the way out of the booth (22, 14),
    (22, 15), (23, 12), (23, 14), the catwalk and the line; the arch rack and the fitting room fill their cells."""
    pic = lambda kind, what: 'pictures/rt_%s_%s_svelte.png' % (kind, what)
    put = lambda model, at, wall=None, **kw: F.put(model, at, wall, scheme='svelte', tag='svelte_fixtures', **kw)
    put('rt_shop_arch_rack', (21, 12), face='e', blocks=True)                # inside the west window
    put('rt_shop_dress_forms', (21, 13), face='e')                          # for the line to look at
    put('rt_shop_waterfall', (24, 12), face='w', offset=[0.4, 0, -0.4],
        pictures={'top': pic('promo', 'new'), 'top_b': pic('promo', 'new')})
    looks = ['pictures/rt_look_%s.png' % k for k in ('svelte', 'svelte_crystal', 'svelte_blue')]    # its three, in turn
    put('rt_shop_poster_stand', (20, 12), face='e', offset=[-1.2, 0, -1.3], pictures={'poster': {"files": looks, "every": 8}})
    # Eric's two luxury windows (9 Dec: "concept art for other luxury windows you can also use for Svelt's interior")
    # as lightboxes: the arches on the back wall, on the doorway's line behind the centrepiece, seen from the promenade;
    # the drapes on the east wall by the door
    put('rt_shop_lightbox', (22, 15), 's', pictures={'art': 'pictures/rt_svelte_lightbox_arches.png'})
    put('rt_shop_lightbox', (25, 12), 'e', pictures={'art': 'pictures/rt_svelte_lightbox_drapes.png'})
    put('rt_shop_wardrobe', (20, 15), 'w')
    put('rt_shop_fitting_room', (23, 15), face='n', offset=[0, 0, 1.1], blocks=True,
        pictures={'top': pic('promo', 'fitting')})
    put('rt_shop_gallery_rail', (24, 15), 's', pictures={'top': pic('hdr', 'evening')})
    put('rt_shop_mirror', (24, 15), face='w', offset=[1.4, 0, -0.6])


CARDS = ('back', 'far_a', 'far_b', 'far_c', 'figure', 'near_a', 'near_b', 'front')


def windows(F):
    """SVELTE's two windows (Eric, 7 Dec: his picture of a window, "turned into something that looks 3d"): the display
    behind each is the picture cut into cards at their depths (rt_vitrine_svelte). The west one shows it all; the east
    one the same spheres and cubes round a mannequin of the shop's own, standing where the picture's stands, on the
    case's floor (0.48 m up, that far back: kits_robotorium_vitrine.floor_at(0.78))."""
    pics = {k: 'pictures/rt_win_svelte_%s.png' % k for k in CARDS}
    F.put('rt_vitrine_svelte', (21, 11), None, face='n', tag='vitrine', pictures=pics)
    F.put('rt_vitrine_svelte', (23, 11), None, face='n', tag='vitrine', pictures={k: v for k, v in pics.items() if k != 'figure'})
    F.put('rt_mannequin_yellow', (23, 11), None, face='n', offset=[-0.24, 0.48, 0.78], tag='mannequin')


# ---------------------------------------------------------------- the staff wing
def staff(F):
    # the Break Room: four Monoids at cards, in its far corner, their backs to the way through to the lockers
    F.put('cu_poker_table', (9, 3), None, tag='card_table')
    for off, face in (([0, 0, -1.55], 's'), ([0, 0, 1.55], 'n'), ([-1.55, 0, 0], 'e'), ([1.55, 0, 0], 'w')):
        F.actor('monoid', (9, 3), offset=off, face=face, lounge='sit', tag='cards', hail=T.cards_hail(), talk=T.cards_talk())
    F.put('mp_vendor', (10, 6), 's')
    F.put('cu_vend_nosleep', (9, 6), 's')
    F.put('ag_sofa', (5, 2), 'n')
    F.put('an_tv', (6, 2), 'n')                                      # over the sofa, still on
    F.put('stove', (10, 2), 'e')                                     # the kitchenette along the east wall
    F.put('prep_table', (10, 4), 'e')
    F.put('mp_table', (7, 4), None)                                  # a table nobody sits at: they sit at cards
    F.put('chair_plain', (7, 4), None, offset=[0.0, 0, 0.9], face='n')
    F.put('pin_board', (8, 2), 'n', use=read(w('prompt.rota'), w('rota.title'), w('rota.text'), kicker=KICK))
    sign(F, 'sign.break', (10, 5), 'w', 22, 2.9, STENCIL, plate=NAVY_PLATE)
    # the Staff Lockers, behind it
    for x, wall, loot in ((1, 'n', ['health']), (2, 'n', ['rt_coolant']), (3, 'n', ['cells']), (1, 's', ['cookies']),
                          (3, 's', ['fuel_cell'])):
        cache(F, 'locker', (x, 2 if wall == 'n' else 6), wall, 'locker', loot)
    F.put('locker_bad', (2, 6), 's', rattle=True, use=dict(type='locker', actor='roach', count=1, text=w('text.locker_bad')))
    F.put('mp_bench', (2, 4), None, face='e')
    sign(F, 'sign.lockers', (3, 3), 'w', 22, 2.9, STENCIL, plate=NAVY_PLATE)
    # the staff door to Concourse A's Receiving (the Staff Badge opens it), and where the way back from it comes out
    F.put('shutter_roller', (1, 4), 'w', tag='staff_to_a', use=staff_to_a())
    F.T.add({"start": "lockers", "at": [2, 4], "face": "w"})
    # the Charging Bay: two Knife Fighters docked (Eric, 7 Dec: the Greeter's jingle wakes them)
    for x in (21, 23):
        F.T.add({"station": "rb_station_knife", "actor": "drone", "at": [x, 4], "face": "s", "shut": True, "tag": "knives"})
    F.put('lt_charge_rack', (24, 6), 'e', holds=['cells', 'cells'])
    sign(F, 'sign.charging', (24, 5), 'w', 22, 2.9, CYAN, plate=NAVY_PLATE)
    # the supervisor's office
    F.put('ex_desk', (28, 3), None, face='s')
    F.put('terminal_desk', (30, 4), 'e', tag='supervisor', use=T.supervisor())
    cache(F, 'lt_box_ex', (26, 2), 'n', 'supervisor_box', ['fuel_cell_big', 'rt_memo'])
    F.put('pin_board', (28, 2), 'n', use=read(w('prompt.orders'), w('orders.title'), w('story.memo'), kicker=KICK))
