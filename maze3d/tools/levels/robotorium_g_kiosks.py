"""robotorium_g_kiosks.py - the Ground Floor's mall kiosks (Eric, 7 Dec: his drawing of a mall kiosk in place of the
old one, brands on its top bar and its base, a picture of what it sells on its screen, and some that let the player
buy with their Reward Points). The model is rt_mall_kiosk (tools/blender/kits_robotorium_kiosk.py); the brands are
tools/pictures/robotorium_brands.py's; every line of text is a key into words/robotorium.json (W).

- Receiving: the COD till, a Neon Nibbles kiosk; smashed open, a card of points (as before).
- The Staff Lockers: Volt Cola, which sells Volt Cola and Good Job Cookies; it runs on LIGHTS.
- Lobby 2, behind its shutter until its floor is built: Palm Circuit, which sells ammunition.
"""
from robotorium_kit import W, fx, opt, panel, PINK

LIGHTS = {"gf_lights": "on"}


def brand(name, sells=False):
    """A kiosk's pictures: its brand on the top bar and the base, and on its tube what it sells, or its menu."""
    return {"top": "pictures/rt_brand_%s_top.png" % name, "base": "pictures/rt_brand_%s_base.png" % name,
            "screen": "pictures/rt_brand_%s_%s.png" % (name, 'shop' if sells else 'screen')}


def shop(name, wares):
    """A kiosk's console: each ware [key, item, points] dropped into its tray for its price in points (Esc leaves)."""
    options = [opt(W('%s.%s' % (name, key)), [fx('drop', items=[item])], W('%s.%s_r' % (name, key)), points=price)
               for key, item, price in wares]
    return panel(W('prompt.' + name), W(name + '.title'), W(name + '.text'), options, kicker=W(name + '.kicker'),
                 picture={"file": "pictures/rt_brand_%s_top.png" % name, "height": 72})


def place(F):
    F.put('rt_mall_kiosk', (23, 31), 'e', hp=60, tag='cod', pictures=brand('nibbles'),
          use=dict(type='cache', prompt=W('prompt.cod'), text=W('text.cod'), loot=[dict(item='rt_cod')]),
          restock={"every": 1, "max": 3, "makes": ["rt_worm"]})
    F.sign('sign.cod', (23, 30), 'w', size=24, color=PINK)
    F.put('rt_mall_kiosk', (16, 12), 's', tag='volt', needs=LIGHTS, pictures=brand('volt', True),
          use=shop('volt', [('cola', 'rt_volt_cola', 10), ('cookies', 'cookies', 15)]))
    F.put('rt_mall_kiosk', (37, 28), 'e', tag='palm', needs=LIGHTS, pictures=brand('palm', True),
          use=shop('palm', [('cells', 'cells', 15), ('bullets', 'bullets', 15), ('shells', 'shells', 20)]))
