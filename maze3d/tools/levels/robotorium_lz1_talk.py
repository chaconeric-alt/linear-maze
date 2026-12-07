"""robotorium_lz1_talk.py - what Landing Zone 1's people and panels say and do (robotorium_lz1.py lays the floor out,
robotorium_lz1_things.py puts things in it): the turnstiles' verification kiosk (three questions a robot finds easy;
a wrong answer, a failed hack or smashing it sounds HUMAN ON PREMISES and wakes the Break Room), the Greeter (a
Reward Card, a free sample, and a jingle for a human that calls the Knife Fighters), the Break Room's card game (four
Monoids who stand up when you walk in: coolant sticks deal you in, a good lie gets you left alone, anything else is a
fight; dealt in, you can win the pot, and the hint of who stole a spare Staff Badge), Guest Services' terminal (OPEN
CONCOURSE A FOR BUSINESS), the directory, the Security Office's desk and monitors, the supervisor's terminal.
Every line is a key into words/robotorium.json (W(key, 'lz1') is "@rt.lz1.<key>").
"""
from robotorium_kit import W, msg, flag, fx, opt, panel, read, KICK

LOGO = {"file": "pictures/rt_rewards_logo.png", "height": 100}
CARD = {"file": "pictures/rt_reward_card.png", "at": "side", "width": 200}


def w(key):
    return W(key, 'lz1')


# ---------------------------------------------------------------- the turnstiles
HUMAN = [fx('alarm', tag='break_door', radius=45), fx('hail', group='cards', to='fight'), flag('rt_lz1_human'),
         msg(w('captcha.human'), 'warn')]
THROUGH = [flag('rt_lz1_verified'), fx('sound', id='rt_chime')]


def _question(n, right, wrong, when=None):
    """Question n's three answers, offered from when the one before it was right until this one is."""
    gate = dict(unless='rt_lz1_q%d' % n if n < 3 else 'rt_lz1_verified')
    if when:
        gate['when'] = when
    out = []
    for key in ('a', 'b', 'c'):
        good = key == right
        effects = (THROUGH if n == 3 else [flag('rt_lz1_q%d' % n)]) if good else HUMAN
        out.append(opt(w('captcha.q%d_%s' % (n, key)), effects, w('captcha.right%d' % n) if good else w('captcha.wrong%d' % n), **gate))
    return out


def captcha():
    opts = _question(1, 'b', 'ac') + _question(2, 'c', 'ab', 'rt_lz1_q1') + _question(3, 'c', 'ab', 'rt_lz1_q2')
    opts.append(opt(w('captcha.hack'), THROUGH, w('captcha.hack_r'), unless='rt_lz1_verified', hack=True, hard=0.05,
                     working=w('captcha.hack_working'), fail=HUMAN, fail_result=w('captcha.hack_fail')))
    opts.append(opt(w('captcha.ask'), result=w('captcha.ask_r')))
    return {"kicker": w('captcha.kicker'), "reach": 3, "prompt": w('captcha.prompt'), "greet": w('captcha.greet'),
            "idle": w('captcha.idle'), "hurt": w('captcha.hurt'), "open": [w('captcha.q1')], "options": opts,
            "after": [{"when": "rt_lz1_q1", "open": [w('captcha.q2')]},
                      {"when": "rt_lz1_q2", "open": [w('captcha.q3')]},
                      {"when": "rt_lz1_verified", "open": [w('captcha.done')]}]}


SMASHED = [flag('rt_lz1_verified'), flag('rt_lz1_smashed')] + HUMAN       # (its on_death: shot to bits, it lets anyone through)


# ---------------------------------------------------------------- the Greeter
JINGLE = [fx('sound', id='rt_jingle'), fx('alarm', tag='jingle', radius=60), flag('rt_lz1_jingle'),
          msg(w('greeter.jingle'), 'warn')]


def greeter():
    return {"kicker": w('greeter.kicker'), "reach": 6, "prompt": w('greeter.prompt'), "greet": w('greeter.greet'),
            "idle": w('greeter.idle'), "hurt": w('greeter.hurt'), "open": [w('greeter.open')], "picture": LOGO,
            "options": [
                opt(w('greeter.card'), [fx('drop', items=['rt_reward_card']), flag('rt_lz1_greeter_card')], w('greeter.card_r'),
                    unless='rt_lz1_greeter_card', picture=CARD),
                opt(w('greeter.sample'), [fx('drop', items=['rt_lubricant']), flag('rt_lz1_sample')], w('greeter.sample_r'),
                    unless='rt_lz1_sample'),
                opt(w('greeter.everyone'), result=w('greeter.everyone_r')),
                opt(w('greeter.statue'), result=w('greeter.statue_r')),
                opt(w('greeter.human'), JINGLE, w('greeter.human_r'), unless='rt_lz1_jingle', close=True)],
            "after": [{"when": "rt_lz1_jingle", "open": [w('greeter.after')]}]}


# ---------------------------------------------------------------- the Break Room
def cards_hail():
    """Walked in on: they stand, and ask what you are doing here."""
    return {"group": "cards", "reach": 5, "wait": 12,
            "talk": {"kicker": w('cards.kicker'), "open": [w('cards.hail')], "sound": "rt_grievance",
                     "options": [
                         opt(w('cards.deal'), [fx('take', item='rt_coolant'), fx('pacify', tag='cards'), flag('rt_lz1_dealt')],
                             w('cards.deal_r'), carrying='rt_coolant', missing=w('cards.no_coolant'), close=True),
                         opt(w('cards.break'), [fx('pacify', tag='cards'), flag('rt_lz1_bluffed')], w('cards.break_r'),
                             risk=0.5, fail=[fx('hail', group='cards', to='fight')], fail_result=w('cards.break_fail'),
                             fail_close=True, close=True),
                         opt(w('cards.human'), [fx('hail', group='cards', to='fight')], w('cards.human_r'), close=True)]},
            "ignored": [msg(w('cards.ignored'), 'warn')]}


WIN = [flag('rt_lz1_pot'), fx('drop', items=['rt_pot', 'rt_coolant'])]


def cards_talk():
    """Stood down (dealt in, or left alone): the game, and once it is won, the slip about the Staff Badge."""
    return {"kicker": w('cards.kicker'), "prompt": w('cards.prompt'), "greet": w('cards.greet'), "idle": w('cards.idle'),
            "hurt": w('cards.hurt'), "open": [w('cards.open')],
            "options": [
                opt(w('cards.play'), WIN, w('cards.win'), when='rt_lz1_dealt', unless='rt_lz1_pot', risk=0.5,
                    fail_result=w('cards.lose')),
                opt(w('cards.cheat'), WIN, w('cards.cheat_win'), when='rt_lz1_dealt', unless='rt_lz1_pot', risk=0.3,
                    fail=[fx('hurt', amount=8, kind='shock')], fail_result=w('cards.caught'), fail_close=True),
                opt(w('cards.deal'), [fx('take', item='rt_coolant'), flag('rt_lz1_dealt')], w('cards.deal_late_r'),
                    carrying='rt_coolant', missing=w('cards.no_coolant'), unless='rt_lz1_dealt'),
                opt(w('cards.ante'), result=w('cards.ante_r'), unless='rt_lz1_dealt'),
                opt(w('cards.badge'), result=w('cards.badge_r'), when='rt_lz1_pot'),
                opt(w('cards.what'), result=w('cards.what_r'))],
            "after": [{"when": "rt_lz1_pot", "open": [w('cards.open_won')]}]}


# ---------------------------------------------------------------- panels
def guest_services():
    return panel(w('prompt.guest'), w('guest.title'), w('guest.text'), [
        opt(w('guest.open_a'), [flag('rt_lz1_a_open')], w('guest.open_a_r'), unless='rt_lz1_a_open'),
        opt(w('guest.feedback'), result=w('guest.feedback_r')),
        opt(w('guest.lost'), result=w('guest.lost_r')),
        opt(w('guest.page'), result=w('guest.page_r'))], kicker=w('guest.kicker'), picture=LOGO)


def directory():
    return panel(w('prompt.totem'), w('totem.title'), w('totem.head'), [
        opt(w('totem.ask_a'), result=w('totem.a')), opt(w('totem.ask_b'), result=w('totem.b')),
        opt(w('totem.ask_c'), result=w('totem.c'))], kicker=KICK)


def security_desk():
    return panel(w('prompt.security'), w('security.title'), w('security.text'), [
        opt(w('security.log'), result=w('security.log_r')),
        opt(w('security.cam_c'), result=w('security.cam_c_r'), picture={"file": "pictures/rt_cam_c2.png", "at": "bottom", "height": 260}),
        opt(w('security.cam_x'), result=w('security.cam_x_r'), picture={"file": "pictures/rt_cam_x.png", "at": "bottom", "height": 260}),
        opt(w('security.cam_dark'), result=w('security.cam_dark_r'),
            picture={"file": "pictures/rt_cam_dark1.png", "at": "bottom", "height": 260})], kicker=w('security.kicker'))


def plan():
    return dict(type='read', prompt=w('prompt.map'), kicker=w('security.kicker'), title=w('map.title'), text=w('map.text'),
                picture={"file": "pictures/rt_plate_map.png", "at": "bottom", "height": 320}, size='wide')


def supervisor():
    return panel(w('prompt.supervisor'), w('supervisor.title'), w('supervisor.text'), [
        opt(w('supervisor.orders'), result=w('supervisor.orders_r')),
        opt(w('supervisor.rota'), result=w('supervisor.rota_r')),
        opt(w('supervisor.badges'), result=w('supervisor.badges_r'))], kicker=w('supervisor.kicker'))


def welcome():
    return read(w('prompt.welcome'), w('welcome.title'), w('welcome.text'), kicker=w('pa.kicker'))
