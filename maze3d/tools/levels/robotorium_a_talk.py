"""robotorium_a_talk.py - what Concourse A's people and panels say and do (the area spec's section 11, "Systems and talk
panels"): the ways out (the A shutter, the fire shutter, the staff doors), the Insult Factory's valves and master
switch, Leadership's intercom, Heavy Fuel's auto-chef, Ready-Made Opinions, Recycle Your Lazy Buddy, Vape the Lazy
Monoid, the arena's cabinet and Fleshy Fred, the Switchboard's retention desk, the feed breaker, the Display Shelter's
door, the core reader, and the safe rooms' bolts. Every line is a key into words/robotorium.json (W(key, 'a') is
"@rt.a.<key>"; robotorium_a_words.py holds them).
"""
from robotorium_kit import W, msg, flag, fx, opt, panel, read

A = 'a'
NOT_BUILT = 'robotorium_a_lz2'                    # (no such level yet: the way east says so instead of going)


def w(key):
    return W(key, A)


def cache(prompt, text, loot, **kw):
    """A container's use: it opens, says `text` and throws out `loot`."""
    return dict(type='cache', prompt=w('prompt.' + prompt), text=w('text.' + text), loot=[dict(item=i) for i in loot],
                **kw)


def reading(prompt, title, text):
    return read(w('prompt.' + prompt), w('title.' + title), w(text), kicker=w('kicker'))


# ---------------------------------------------------------------- the ways in and out
def back_to_lz1():
    return dict(type='effects', prompt=w('prompt.lz1'), sound='door_heavy',
                effects=[fx('travel', level='robotorium_lz1', arrive='a')])


def from_lz1():
    """Landing Zone 1's A shutter, raised: into Concourse A (robotorium_lz1_things.py puts it)."""
    return dict(type='effects', prompt=W('prompt.into_a', 'lz1'), sound='door_heavy',
                effects=[fx('travel', level='robotorium_a', arrive='lz1')])


def staff_door_lz1():
    """Receiving's staff door to Landing Zone 1's Staff Lockers: the Staff Badge opens it."""
    return panel(w('prompt.staff_door'), w('staff_door.title'), w('staff_door.text'), [
        opt(w('staff_door.go'), [fx('travel', level='robotorium_lz1', arrive='lockers')], when='rt_staff_badge',
            close=True),
        opt(w('staff_door.no_badge'), result=w('staff_door.no_badge_r'), unless='rt_staff_badge')], kicker=w('kicker'))


def fire_shutter():
    """The fire shutter keeps dropping while the Insult Factory composes; stopped, it stays up. Landing Zone 2 is not
    built yet: the way says so."""
    return panel(w('prompt.fire_shutter'), w('fire.title'), w('fire.text'), [
        opt(w('fire.lift'), result=w('fire.lift_r'), unless='rt_a_shutter_up'),
        opt(w('fire.through'), [msg(w('lz2.not_built'), 'warn')], w('fire.through_r'), when='rt_a_shutter_up')],
        kicker=w('kicker'))


def lz2_staff_door():
    """The east Eye in the Sky's end: the staff door into Landing Zone 2, with the badge."""
    return panel(w('prompt.lz2_door'), w('lz2_door.title'), w('lz2_door.text'), [
        opt(w('lz2_door.go'), [msg(w('lz2.not_built'), 'warn')], w('lz2_door.go_r'), when='rt_staff_badge'),
        opt(w('staff_door.no_badge'), result=w('staff_door.no_badge_r'), unless='rt_staff_badge')], kicker=w('kicker'))


def directory(end):
    """A directory totem's panel: the plan of the public floor with YOU ARE HERE at this totem (`end`: 'w' or 'e';
    tools/pictures/robotorium_a_pictures.py draws it), and each wing's shops a line apiece (Eric, 11 Dec: the shops all
    in one paragraph were hard to read)."""
    plan = {"file": "pictures/rt_a_plan_%s.png" % end, "at": "top", "height": 440}
    return panel(w('prompt.directory'), w('title.directory'), w('directory.text'), [
        opt(w('directory.' + k), result=w('directory.%s_r' % k)) for k in ('west', 'court', 'east')],
        kicker=w('kicker'), picture=plan, size='wide')


# ---------------------------------------------------------------- the Insult Factory
def valve(n):
    """One of the Composer's three coolant valves (on its gallery)."""
    s = 'a_valve_%d' % n
    return panel(w('prompt.valve'), w('valve.title_%d' % n), w('valve.text'), [
        opt(w('valve.open'), [fx('system', system=s, to='open'), fx('sound', id='hiss')], w('valve.open_r'),
            unless='rt_a_valve_%d' % n),
        opt(w('valve.done'), result=w('valve.done_r'), when='rt_a_valve_%d' % n)], kicker=w('factory.kicker'))


STOPPED = [flag('rt_a_factory_stopped'), fx('anger', tag='knives'), fx('anger', tag='knife_patrol'),
           fx('alarm', tag='composer_floor', radius=200),
           fx('message', text=w('pa.factory'), kind='broadcast', sound='rt_chime', delay=2.0)]


def composer_master():
    """The master switch at the Composer's foot: it trips unless all three valves are open (the system's requires)."""
    return panel(w('prompt.master'), w('master.title'), w('master.text'), [
        opt(w('master.stop'), [fx('system', system='a_factory', to='off')], unless='rt_a_factory_stopped',
            close=True),
        opt(w('master.why'), result=w('master.why_r'))], kicker=w('factory.kicker'))


def imports():
    return reading('imports', 'imports', 'imports.text')


def blooper():
    """The Troll Farm's big screen: the blooper reel (the Stalkers flee it; they are not built yet)."""
    return panel(w('prompt.blooper'), w('blooper.title'), w('blooper.text'), [
        opt(w('blooper.play'), [fx('sound', id='rt_jingle'), flag('rt_a_blooper')], w('blooper.play_r'))],
        kicker=w('kicker'))


# ---------------------------------------------------------------- the court's north end
def area_x_gate():
    return reading('area_x', 'area_x', 'area_x.text')


def leadership():
    """Area X's intercom. "I want to speak to your manager" brings the Mall Watch drones, and they fight."""
    MANAGER = [flag('rt_a_leadership'), fx('war', side='mallwatch', on=['player']), fx('anger', tag='gate_watch'),
               fx('alarm', tag='area_x', radius=40)]
    return panel(w('prompt.intercom'), w('lead.title'), w('lead.text'), [
        opt(w('lead.in'), result=w('lead.in_r')),
        opt(w('lead.pests'), result=w('lead.pests_r')),
        opt(w('lead.b'), result=w('lead.b_r')),
        opt(w('lead.manager'), MANAGER, w('lead.manager_r'), unless='rt_a_leadership', close=True)], kicker=w('lead.kicker'))


def telescope():
    return panel(w('prompt.telescope'), w('scope.title'), w('scope.text'), [
        opt(w('scope.look'), [fx('take', item='rt_coins')], w('scope.look_r'), carrying='rt_coins',
            missing=w('scope.no_coin')),
        opt(w('scope.free'), result=w('scope.free_r'))], kicker=w('kicker'))


# ---------------------------------------------------------------- the court's trade
def autochef():
    return panel(w('prompt.autochef'), w('chef.title'), w('chef.open'), [
        opt(w('chef.shot'), [fx('heal', amount=20), fx('sound', id='heal')], w('chef.shot_r'), points=10),
        opt(w('chef.good'), result=w('chef.good_r')),
        opt(w('chef.customers'), result=w('chef.customers_r'))], kicker=w('chef.kicker'))


def ready_made():
    return panel(w('prompt.ready_made'), w('takes.title'), w('takes.text'), [
        opt(w('takes.buy'), [fx('drop', items=['rt_a_hot_take'])], w('takes.buy_r'), points=5),
        opt(w('takes.who'), result=w('takes.who_r'))], kicker=w('takes.kicker'))


def recycler():
    return panel(w('prompt.recycler'), w('recycle.title'), w('recycle.text'), [
        opt(w('recycle.blade'), [fx('take', item='rt_blade'), fx('points', amount=15)], w('recycle.thanks'),
            carrying='rt_blade', missing=w('recycle.nothing')),
        opt(w('recycle.what'), result=w('recycle.what_r'))], kicker=w('recycle.kicker'))


# ---------------------------------------------------------------- Vape, the Lazy Monoid (A5)
BADGE = [fx('drop', items=['rt_staff_badge'])]


def vape():
    trade = BADGE + [fx('take', item='rt_coolant'), flag('rt_a_vape'), flag('rt_a_vape_traded'),
                     fx('park', tag='vape', at='hotbox_sofa')]
    recycle = BADGE + [fx('points', amount=40), flag('rt_a_vape'), flag('rt_a_vape_recycled'),
                       fx('park', tag='vape', at='recycler_spot'), msg(w('vape.recycled'), 'good')]
    return {"kicker": w('vape.kicker'), "reach": 6, "prompt": w('vape.prompt'), "greet": w('vape.greet'),
            "idle": w('vape.idle'), "hurt": w('vape.hurt'), "open": [w('vape.open')],
            "options": [opt(w('vape.outside'), result=w('vape.outside_r')),
                        opt(w('vape.weight'), result=w('vape.weight_r')),
                        opt(w('vape.badge'), [flag('rt_a_vape_asked')], w('vape.badge_r'), unless='rt_a_vape'),
                        opt(w('vape.give'), trade, w('vape.give_r'), when='rt_a_vape_asked', unless='rt_a_vape',
                            carrying='rt_coolant', missing=w('vape.no_stick'), close=True),
                        opt(w('vape.machine'), recycle, w('vape.machine_r'), when='rt_a_vape_asked', unless='rt_a_vape',
                            close=True)],
            "after": [{"when": "rt_a_vape_traded", "open": [w('vape.after')], "greet": [w('vape.after_greet')]}]}


# ---------------------------------------------------------------- the arena (A9)
HUNT = [flag('rt_a_fred'), fx('alarm', tag='arena', radius=200),
        fx('message', text=w('pa.fred'), kind='broadcast', sound='rt_chime')]


def arena_cabinet():
    return panel(w('prompt.cabinet'), w('arena.title'), w('arena.text'), [
        opt(w('arena.coin'), [fx('take', item='rt_coins')] + HUNT, w('arena.coin_r'), carrying='rt_coins',
            missing=w('arena.no_coin'), close=True),
        opt(w('arena.chip'), [fx('take', item='chips')] + HUNT, w('arena.coin_r'), carrying='chips', close=True),
        opt(w('arena.fred'), result=w('arena.fred_r'))], kicker=w('arena.kicker'))


def fred():
    return {"kicker": w('fred.kicker'), "reach": 5, "prompt": w('fred.prompt'), "greet": w('fred.greet'),
            "idle": w('fred.idle'), "hurt": w('fred.hurt'), "open": [w('fred.open')],
            "options": [opt(w('fred.who'), result=w('fred.who_r')), opt(w('fred.out'), result=w('fred.out_r'))]}


# ---------------------------------------------------------------- the back of house
def switchboard():
    """Retention: three offers refused, then the calls end; or hack it (a failure sounds the alarm)."""
    END = [flag('rt_a_cancelled'), fx('sound', id='rt_chime')]
    return panel(w('prompt.switchboard'), w('retain.title'), w('retain.text'), [
        opt(w('retain.cancel'), [flag('rt_a_retain_1')], w('retain.r1'), unless='rt_a_retain_1'),
        opt(w('retain.anyway'), [flag('rt_a_retain_2')], w('retain.r2'), when='rt_a_retain_1', unless='rt_a_retain_2'),
        opt(w('retain.anyway'), [flag('rt_a_retain_3')], w('retain.r3'), when='rt_a_retain_2', unless='rt_a_retain_3'),
        opt(w('retain.anyway'), END, w('retain.done'), when='rt_a_retain_3', unless='rt_a_cancelled'),
        opt(w('retain.hack'), END, w('retain.hack_r'), unless='rt_a_cancelled', hack=True, hard=0.05,
            working=w('retain.hack_working'), fail=[fx('alarm', tag='switchboard', radius=30)],
            fail_result=w('retain.hack_fail'))], kicker=w('retain.kicker'))


def feed_breaker():
    return panel(w('prompt.breaker'), w('feed.title'), w('feed.text'), [
        opt(w('feed.cut'), [fx('system', system='a_feed', to='off')], w('feed.cut_r'), unless='rt_a_feed_cut')],
        kicker=w('kicker'))


def engine_rack():
    return panel(w('prompt.engine'), w('engine.title'), w('engine.text'), [
        opt(w('engine.off'), [fx('system', system='a_engine', to='off')], w('engine.off_r'), unless='rt_a_engine_off'),
        opt(w('engine.log'), result=w('story.engine'))], kicker=w('kicker'))


def print_console():
    return panel(w('prompt.farm'), w('farm.title'), w('farm.text'), [
        opt(w('farm.off'), [fx('system', system='a_farm', to='off')], w('farm.off_r'), unless='rt_a_farm_off'),
        opt(w('farm.queue'), result=w('story.queue'))], kicker=w('kicker'))


def shelter_door():
    """The Display Shelter's vault door: the right emergency, or a hack, opens it."""
    IN = [fx('open', tag='shelter_vault'), flag('rt_a_shelter')]
    return panel(w('prompt.shelter'), w('shelter.title'), w('shelter.text'), [
        opt(w('shelter.ended'), IN, w('shelter.ended_r'), unless='rt_a_shelter'),
        opt(w('shelter.looking'), result=w('shelter.looking_r'), unless='rt_a_shelter'),
        opt(w('shelter.hack'), IN, w('shelter.hack_r'), unless='rt_a_shelter', hack=True,
            working=w('shelter.hack_working'), fail_result=w('shelter.hack_fail'))], kicker=w('kicker'))


CORES = ('custodian', 'qualia', 'attendant', 'monoid')


def core_reader():
    """Cash 4 Cores' reader: each whole memory core the player carries plays on it."""
    return panel(w('prompt.reader'), w('reader.title'), w('reader.text'), [
        opt(w('reader.play_%s' % c), [flag('rt_a_heard_%s' % c)], w('story.core_%s' % c), carrying='rt_a_core_%s' % c)
        for c in CORES] + [
        opt(w('reader.none'), result=w('reader.none_r'))], kicker=w('reader.kicker'))


def bolt(tag, room):
    """A safe room's bolt: shot from inside, nothing that walks follows the player in (a sealed door stops the player
    too, until the bolt is drawn); drawn, the doors open again. (Monsters giving up at the door, and the Wunk coming
    through anyway, are for the engine to learn.)"""
    return panel(w('prompt.bolt'), w('bolt.title_' + room), w('bolt.text'), [
        opt(w('bolt.shoot'), [fx('seal', tag=tag), fx('sound', id='door_heavy')], w('bolt.shot')),
        opt(w('bolt.draw'), [fx('unlock', tag=tag), fx('sound', id='door_heavy')], w('bolt.drawn'))],
        kicker=w('bolt.kicker'))


def cooler():
    """The Retention Suite's water cooler: three drinks, 5 each."""
    out = []
    for n in (1, 2, 3):
        gate = dict(unless='rt_a_cooler_%d' % n)
        if n > 1:
            gate['when'] = 'rt_a_cooler_%d' % (n - 1)
        out.append(opt(w('cooler.drink'), [fx('heal', amount=5), flag('rt_a_cooler_%d' % n)], w('cooler.drink_r'), **gate))
    out.append(opt(w('cooler.empty'), result=w('cooler.empty_r'), when='rt_a_cooler_3'))
    return panel(w('prompt.cooler'), w('cooler.title'), w('cooler.text'), out, kicker=w('kicker'))


def compactor():
    """The compactor's button: its press (a crusher that needs a_compactor on) runs while it is on; switched on, it
    comes down at once on whatever is in it."""
    return panel(w('prompt.compactor'), w('compactor.title'), w('compactor.text'), [
        opt(w('compactor.press'), [fx('system', system='a_compactor', next=True), fx('sound', id='rt_rumble')],
            w('compactor.press_r'))], kicker=w('kicker'))


def wellness_vendor():
    return panel(w('prompt.vendor'), w('vendor.title'), w('vendor.text'), [
        opt(w('vendor.cola'), [fx('drop', items=['rt_volt_cola'])], w('vendor.cola_r'), points=10),
        opt(w('vendor.cookies'), [fx('drop', items=['cookies'])], w('vendor.cookies_r'), points=10)], kicker=w('kicker'))


def counting_safe():
    """The Counting Room's safe: a hack, or the combination the Lift Attendant's friend left on his core."""
    OPEN = [fx('drop', items=['rt_a_safe_points', 'chips', 'chips', 'rt_a_core_attendant']), flag('rt_a_safe')]
    return panel(w('prompt.safe'), w('safe.title'), w('safe.text'), [
        opt(w('safe.code'), OPEN, w('safe.code_r'), when='rt_a_heard_attendant', unless='rt_a_safe'),
        opt(w('safe.hack'), OPEN, w('safe.hack_r'), unless='rt_a_safe', hack=True, working=w('safe.hack_working'),
            fail_result=w('safe.hack_fail')),
        opt(w('safe.empty'), result=w('safe.empty_r'), when='rt_a_safe')], kicker=w('kicker'))


def glimpse():
    """The west rim's fallen floor, railed: look down into the Stockroom's hollow."""
    LOOK = [fx('sound', id='rt_rumble'), fx('quake', strength=0.3), flag('rt_a_glimpse'),
            fx('alarm', tag='rim_w', radius=20, sound='rt_rustle')]
    return panel(w('prompt.glimpse'), w('glimpse.title'), w('glimpse.text'), [
        opt(w('glimpse.look'), LOOK, w('glimpse.look_r'))], kicker=w('kicker'))


def plan(wing):
    """BACK OF HOUSE v3.1: right about the rooms, wrong about half the doors."""
    return reading('plan', 'plan', 'plan.' + wing)


def monitors():
    """The west Eye in the Sky's monitors: the back-of-house cameras (drawing it on the map is for the engine)."""
    return reading('monitors', 'monitors', 'monitors.text')
