"""robotorium_schemes.py - the shops' colour schemes (Eric, 9 Dec: "stores will have different branding and colors. Can
we come up with some complementary color schemes and ... make the fixtures able to be colored for the branding / theme
/ feel of their store?"). One table, read by everything that colours a shop:

  - the kit (kits_robotorium.py): each scheme's materials, `rt_sc_<scheme>_<role>`, and the kit's `schemes`, each a
    map from the fixtures' own material names to its materials. A placement's `scheme` makes the engine dress the piece
    in them (SPEC 2.3): one gondola, every shop's colours;
  - the goods (robotorium_goods_art.py): each scheme's own swatch picture, `art/rt_goods_<scheme>.png`, the house
    picture's 32 colours moved into the brand's family, so a shop's shelves are stocked in its colours;
  - the collateral (tools/pictures/robotorium_retail_headers.py): each scheme's headers and promotions;
  - the level scripts (tools/levels/retail_bays.py): the bay's band of colour round its walls, its lamps' tint, the
    colour its name is painted in.

How each scheme is built, so they sit together along a concourse and each reads at a glance: a dark `base` (plinths,
headers, frames: the fixtures' navy) under a light `body` (their panels: the cream), so the shapes read by value
first; one `accent` (the pinstripe, the room's band) opposite the brand's hue on the colour wheel, or split from it,
for the pop; a `light` (the toe and price-rail strips) and a second for promotions; the shelves' `metal` and the posts'
`trim` (steel and chrome, or brass, rose gold, black chrome) for the feel; and the goods, the brand's hues (`loud`)
with its neutrals (`dull`). Colours are written as the eye sees them (hex, sRGB).

  house       The Robotorium's own (no scheme): navy, cream, teal pinstripe, cyan light, steel.
  custodial   Hazard Works (Custodial Supply Co.): charcoal and safety yellow, cobalt the yellow's complement, amber
              light, galvanised shelves. Industrial, loud, practical.
  everything  Big Box Primary (Everything Mart): royal blue on white, a red accent, the primary triad; cool white
              light, every colour on the shelves. Cheerful, cheap, everything.
  couture     Blush and Graphite (Chassis Couture): blush panels on graphite, rose gold for metal and accent, soft pink
              light; pastel goods. Soft, fashionable.
  fab         Filament (While-U-Wait Fabrication): graphite and pale grey, electric violet with its complement,
              lime, for promotions; goods the colours of printer filament. A maker's shop.
  coolant     UV Lounge (Coolant Sticks & Tagger Guns): black panels on deep purple, acid lime against UV magenta (a
              split complement), black chrome; neon goods. A head shop under blacklight.
  boutique    Black and Bone (Distressed Chassis Boutique): black lacquer and bone, gold for metal and accent, warm
              light, heavier grime (distressed on purpose); black, bone, gold and oxblood goods. Expensive.
  pawn        Green and Gold (Cash 4 Cores): bottle green and parchment, gold and brass, money-green light, a red-orange
              pop on the shelves. A counting house.
  department  Teal and Coral (The Department Store): deep teal and ivory, coral its complement, brushed brass,
              warm light; goods across the board, warmed.
  svelte      Dusk and Pearl (SVELTE, Haute Chassis, in Landing Zone 1): black plum lacquer and pearl, the brand's hot
              pink neon with the cyan of its chevrons, polished chrome like its wordmark; goods in the sunset's colours
              over black, pearl and plum. Spotless (Eric, 9 Dec: "update Svelt to have some of these fixtures").
"""


def rgb(h):
    """A hex colour as (r, g, b) in 0..1."""
    h = h.lstrip('#')
    return tuple(round(int(h[i:i + 2], 16) / 255.0, 3) for i in (0, 2, 4))


# role: the fixtures' own material it stands for
ROLES = {'base': 'rt_navy', 'body': 'rt_cream', 'accent': 'rt_teal', 'metal': 'rt_steel', 'trim': 'chrome',
         'light': 'glow_cyan', 'light2': 'rt_glow_pk'}

# metal finishes: (metal, rough)
FINISH = {'steel': (0.85, 0.35), 'galvanised': (0.7, 0.55), 'chrome': (1.0, 0.12), 'brass': (0.9, 0.3),
          'gold': (1.0, 0.22), 'rose': (0.9, 0.25), 'black': (0.8, 0.2), 'satin': (0.75, 0.4), 'white': (0.5, 0.35)}

SCHEMES = {
    'custodial': dict(title='Hazard Works', base='#2b2d31', body='#f2c230', accent='#2e5fbf',
                      metal=('#8a9096', 'galvanised'), trim=('#3a3c40', 'black'), light='#ffb000', light2='#ff6a1a',
                      text='#f2c230', loud=['#f2c230', '#ff7a1a', '#2e5fbf', '#6fb6ff', '#d9312b', '#8fd94a'],
                      dull=['#e9e7e1', '#8a8d93', '#2b2d31', '#b48a55', '#c9ced4'], grime=0.6),
    'everything': dict(title='Big Box Primary', base='#1f4fbf', body='#f4f4f0', accent='#d9312b',
                       metal=('#c8ccd0', 'white'), trim=('#d8dce0', 'chrome'), light='#e8f4ff', light2='#ffd21f',
                       text='#ffffff', loud=['#d9312b', '#1f4fbf', '#ffd21f', '#2fae4f', '#ff7a1a', '#8a3fd9', '#25b8d9'],
                       dull=['#f4f4f0', '#9aa0a8', '#2a2c33', '#c4a77a', '#d6d9de'], grime=0.3),
    'couture': dict(title='Blush and Graphite', base='#34303a', body='#f2d4d7', accent='#c98f7a',
                    metal=('#d4a090', 'rose'), trim=('#d4a090', 'rose'), light='#ff9ec4', light2='#c7a0ff',
                    text='#f2d4d7', loud=['#f2a7b8', '#c7a0ff', '#a8e6cf', '#ffd1a6', '#ff7fa8', '#9fd4ff'],
                    dull=['#f7f1ea', '#34303a', '#a8a1a6', '#e8d9c6', '#1a181c'], grime=0.3),
    'fab': dict(title='Filament', base='#1c1c22', body='#d8d8d4', accent='#7b3ff2',
                metal=('#5a5d63', 'satin'), trim=('#2a2b30', 'black'), light='#a070ff', light2='#b6f23f',
                text='#d8d8d4', loud=['#7b3ff2', '#b6f23f', '#ff7a1a', '#25c4e8', '#ff3b5c', '#ffd21f', '#f5f5f5'],
                dull=['#1c1c22', '#8a8a90', '#d8d8d4', '#4a4a52', '#bfc2c7'], grime=0.4),
    'coolant': dict(title='UV Lounge', base='#2a1240', body='#18141f', accent='#b8ff2e',
                    metal=('#2a2630', 'black'), trim=('#3a3440', 'black'), light='#e03cff', light2='#b8ff2e',
                    text='#b8ff2e', loud=['#b8ff2e', '#e03cff', '#25e8ff', '#8a3fff', '#ff3fa8', '#3fff9e'],
                    dull=['#141218', '#2a1240', '#c0c4cc', '#4a3a5a', '#e8e8f0'], grime=0.5),
    'boutique': dict(title='Black and Bone', base='#121214', body='#e9e2d0', accent='#c9a24a',
                     metal=('#c9a24a', 'gold'), trim=('#c9a24a', 'gold'), light='#ffe6b0', light2='#ffc060',
                     text='#c9a24a', loud=['#c9a24a', '#6e1f26', '#e9e2d0', '#9a2f3a', '#d9c08a'],
                     dull=['#121214', '#e9e2d0', '#3a3a3e', '#8a7a5a', '#b9b4aa'], grime=0.9),
    'pawn': dict(title='Green and Gold', base='#1e4d35', body='#e7e3cf', accent='#d4a93a',
                 metal=('#b8923a', 'brass'), trim=('#d4a93a', 'gold'), light='#3cff8a', light2='#ffd04a',
                 text='#e7d08a', loud=['#2f8a55', '#d4a93a', '#d9542b', '#5fc48a', '#b06a2a', '#e8c35a'],
                 dull=['#e7e3cf', '#1e4d35', '#6a5a3a', '#a8a08a', '#3a3a32'], grime=0.6),
    'department': dict(title='Teal and Coral', base='#0f4c5c', body='#f5eedc', accent='#f26b5b',
                       metal=('#b8b4a8', 'satin'), trim=('#c8a85a', 'brass'), light='#fff0d0', light2='#f26b5b',
                       text='#f5eedc', loud=['#f26b5b', '#2a9d8f', '#e9c46a', '#f4a261', '#4a7fbf', '#c86b9a', '#6fbf73'],
                       dull=['#f5eedc', '#0f4c5c', '#9a9a92', '#d8c8a8', '#3a3a3e'], grime=0.4),
    'svelte': dict(title='Dusk and Pearl', base='#1a0e1c', body='#efe4ee', accent='#ff4fa8',
                   metal=('#d8dae4', 'chrome'), trim=('#e4e6ee', 'chrome'), light='#ff4fa8', light2='#3fe0ff',
                   text='#ff4fa8', loud=['#ff4fa8', '#3fe0ff', '#9a4fff', '#ff8a5c', '#ffcf6a', '#d02f9a'],
                   dull=['#0e0c10', '#f3ece8', '#c8c8d2', '#4a1f44', '#2a1a3a'], grime=0.15),
}
HOUSE = dict(title='The Robotorium', base='#1a2452', body='#ede0c2', accent='#1f8c8c', metal=('#80858c', 'steel'),
             trim=('#d9dde5', 'chrome'), light='#33e6ff', light2='#ff4dbf', text='#ede0c2')


def name(scheme, role):
    return 'rt_sc_%s_%s' % (scheme, role)


def materials():
    """Every scheme's materials, as the kit's MATS: each role made as the fixtures' own material is (worn panels,
    metal finishes, glow strips), in the scheme's colours."""
    out = {}
    for s, S in SCHEMES.items():
        g = S.get('grime', 0.4)
        out[name(s, 'base')] = dict(color=rgb(S['base']), metal=0.3, rough=0.45, shader='worn', grime=g)
        out[name(s, 'body')] = dict(color=rgb(S['body']), metal=0.1, rough=0.4, shader='worn', grime=g)
        out[name(s, 'accent')] = dict(color=rgb(S['accent']), metal=0.4, rough=0.35, shader='worn', grime=g * 0.75)
        for role in ('metal', 'trim'):
            c, f = S[role]
            metal, rough = FINISH[f]
            out[name(s, role)] = dict(color=rgb(c), metal=metal, rough=rough, shader='worn', grime=g)
        for role, energy in (('light', 4.0), ('light2', 3.5)):
            c = rgb(S[role])
            out[name(s, role)] = dict(color=c, emit=c, energy=energy, shader='glow')
        out['rt_goods_' + s] = dict(color=(0.8, 0.8, 0.8), texture='art/rt_goods_%s.png' % s, rough=0.5)
    return out


def kit_schemes():
    """The kit's `schemes`: for each, the fixtures' material names and what it dresses them in instead."""
    out = {}
    for s in SCHEMES:
        m = {own: name(s, role) for role, own in ROLES.items()}
        m['rt_goods'] = 'rt_goods_' + s
        out[s] = m
    return out
