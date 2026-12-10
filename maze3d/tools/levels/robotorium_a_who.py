"""robotorium_a_who.py - who lives in Concourse A (the area spec's section 9, "Monsters"), as far as the game has them
today: the roaches (customers in the arcades, feeders in Everything Mart, nests in the vents), the Mall Rats, the
Receipt Worms, the Muzak Cicadas, the Knife Fighters' two patrols (four more dock at the Composer:
robotorium_a_court.py), the Monoids (Vape, the sleepers, the smokers, the Troll Farm's snipers, the doomscrollers, the
salesbots and their supervisor), the custodians' beat (two more dock in A2: robotorium_a_shops.py), the scrubbers, the
twelve ceiling turrets, the Mall Watch drones at Area X's gate, the Sphinx gun over the Cash Office, and Fleshy Fred.

Not here yet (new monsters, phase 3): the Footfallers and their Run, the Chatterpillars and their cocoons, the
Second-Hand Crabs, the Wunk, the R04ch3z Stalkers, the Mystery Shopper.

Sides: the robots and the bugs fight the player; the turrets ("stockwatch") fire on nobody until shoplifting is
taught to the engine; Mall Watch fights only once Leadership's manager has been asked for; the cleaners (the scrubbers)
and the neutral (Fred, the doomscrollers until their feed is cut) fight nobody.
"""
from robotorium_kit import W
import robotorium_a_talk as T

A = 'a'
BUGS = 'monsters'


def w(key):
    return W(key, A)


def place(F):
    bugs(F)
    knives(F)
    monoids(F)
    cleaners(F)
    security(F)
    F.actor('monoid', (47, 10), off_duty=True, still=True, face='s', faction='neutral', tag='fred', talk=T.fred())


def bugs(F):
    for at in ((9, 15), (11, 16), (12, 15), (10, 17)):                  # customers, between A1 and A4
        F.actor('roach', at, faction=BUGS, tag='customers_w')
    for at in ((48, 15), (55, 16)):
        F.actor('roach', at, faction=BUGS, tag='customers_e')
    for at in ((21, 11), (20, 10), (28, 8), (23, 11)):                    # feeding in Everything Mart's loop
        F.actor('roach', at, faction=BUGS, tag='mart_roaches')
    for at in ((20, 2), (22, 1), (21, 3), (49, 1), (51, 2), (50, 3)):    # the West and East Vents' nests
        F.actor('roach', at, perch='ceiling' if at[1] == 1 else 'floor', faction=BUGS, tag='vent_roaches')
    for at in ((1, 2), (3, 4), (16, 1), (17, 4), (18, 3), (32, 3), (33, 4), (26, 28)):   # Mall Rats
        F.actor('rt_rat', at, faction=BUGS, tag='rats')
    for at in ((16, 15), (17, 16), (56, 16), (55, 15), (20, 28), (21, 26), (49, 27), (48, 27), (50, 28)):
        F.actor('rt_worm', at, lounge='none', faction=BUGS, tag='worms')   # the pay kiosks, the toilets, the archive
    for at, s in (((14, 14), 0), ((57, 17), 0), ((37, 2), 0), ((28, 5), 1)):
        F.actor('rt_cicadas', at, still=True, faction=BUGS, tag='cicadas', floor=s)


def knives(F):
    """Two pairs of Knife Fighters fly beats from the Insult Factory to each arcade's end and back."""
    F.tag('beat_w', (33, 16), (28, 15), (20, 16), (12, 15), (4, 16), (12, 16), (20, 15), (28, 16))
    F.tag('beat_e', (38, 15), (44, 16), (52, 15), (60, 16), (67, 15), (60, 15), (52, 16), (44, 15))
    for n, (beat, at) in enumerate((('beat_w', (31, 16)), ('beat_w', (32, 15)), ('beat_e', (40, 15)), ('beat_e', (39, 16)))):
        F.actor('drone', at, patrol={"route": beat, "pause": 1.5 + n * 0.5}, faction='robots', tag='knife_patrol')


def monoids(F):
    F.actor('monoid', (1, 19), off_duty=True, still=True, face='e', faction='neutral', tag='vape', provoke=True,
            talk=T.vape())                                               # behind A5's counter
    for at in ((3, 28), (4, 26)):                                        # asleep in the Hotbox
        F.actor('monoid', at, lounge='sit', faction='robots', tag='hotbox_sleepers')
    smoke = {"kicker": w('smoke.kicker'), "reach": 7, "prompt": w('smoke.prompt'), "greet": w('smoke.greet'),
             "idle": w('smoke.idle'), "hurt": w('smoke.hurt'), "open": [w('smoke.open')],
             "options": [{"label": w('smoke.ask'), "result": w('smoke.ask_r')},
                         {"label": w('smoke.break'), "result": w('smoke.break_r')}]}
    for at, face in (((26, 2), 'e'), ((27, 3), 'w')):                    # on a smoke break in the stock hall
        F.actor('monoid', at, off_duty=True, lounge='smoke', face=face, provoke=True, tag='smokers', talk=smoke)
    F.actor('monoid', (27, 9), lounge='sit', faction='robots', tag='upper_sleeper', floor=1)      # upper stock
    for at in ((32, 9), (38, 9)):                                        # sniping from the Troll Farm's balcony
        F.actor('monoid', at, still=True, faction='robots', tag='balcony', floor=1)
    for at in ((46, 20), (44, 22)):                                      # the doomscrollers
        F.actor('monoid', at, lounge='sit', still=True, faction='feed', tag='doomscrollers')
    sales = {"kicker": w('sales.kicker'), "reach": 6, "prompt": w('sales.prompt'), "greet": w('sales.greet'),
             "idle": w('sales.idle'), "hurt": w('sales.hurt'), "open": [w('sales.open')],
             "options": [{"label": w('sales.no'), "result": w('sales.no_r')},
                         {"label": w('sales.what'), "result": w('sales.what_r')}]}
    for at in ((63, 10), (67, 8), (69, 10)):                             # the three salesbots still calling
        F.actor('monoid', at, off_duty=True, lounge='sit', still=True, provoke=True, tag='salesbots', talk=sales)
    F.actor('monoid', (68, 4), faction='robots', tag='switch_supervisor')


def cleaners(F):
    """The custodians' beat down the West Arcade and through the custodial wing (two more dock in A2's rack); two
    scrubbers keep the court."""
    F.tag('custodial_beat', (3, 15), (16, 15), (27, 16), (16, 16), (4, 16), (4, 13), (4, 10), (6, 7), (6, 5), (9, 5),
          (6, 5), (6, 7), (4, 10), (4, 13))
    for at in ((16, 15), (27, 16)):
        F.actor('custodian', at, patrol={"route": "custodial_beat", "pause": 3.0}, faction='robots', tag='custodians')
    for at in ((33, 25), (38, 13)):
        F.actor('scrubber', at, faction='cleaners', tag='scrubbers')


TURRETS = ((3, 15), (9, 16), (15, 15), (21, 16), (27, 15), (45, 16), (51, 15), (57, 16), (63, 15), (68, 16),
           (30, 14), (41, 17))


def security(F):
    for at in TURRETS:
        F.actor('turret', at, faction='stockwatch', tag='turrets')
    for at in ((34, 9), (37, 9)):
        F.actor('rt_watch_drone', at, still=True, faction='mallwatch', tag='gate_watch')
    F.actor('sphinx', (66, 22), faction='robots', tag='cash_sphinx', floor=1, face='e')
