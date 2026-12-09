"""robotorium_svelte_interior.py - the pictures in SVELTE's lightboxes (Eric, 9 Dec: "Some concept art for other luxury
windows you can also use for Svelt's interior"): his two pictures of luxury windows, cut to the lightbox's 3:2
(rt_shop_lightbox, tools/blender/kits_robotorium_apparel.py), into games/havenot/pictures/, 1152 x 768:

    rt_svelte_lightbox_arches.png   crystal arms on three pedestals before a colonnade of arches, glass shelves of
                                    chrome hands and heads either side (tools/pictures/source/rt_window_svelte_arches.png)
    rt_svelte_lightbox_drapes.png   three pedestals before blue drapes, framed studies of hands, heads and spines
                                    either side (tools/pictures/source/rt_window_svelte_drapes.png)

Each is the window's inside, from just within its frame (its marble sill and the floor before it left out), a little
of its own navy frame kept top and bottom so the lightbox's lacquer frames a window. Their posters (the middle of
each, under SVELTE's wordmark) are robotorium_lookbook.py's.

    python3 tools/pictures/robotorium_svelte_interior.py
"""
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'games', 'havenot', 'pictures'))
SIZE = (1152, 768)
CUTS = {'arches': ('rt_window_svelte_arches.png', (66, 66, 1166, 799)),
        'drapes': ('rt_window_svelte_drapes.png', (120, 85, 1113, 747))}


def main():
    for key, (source, box) in CUTS.items():
        im = Image.open(os.path.join(HERE, 'source', source)).convert('RGB').crop(box).resize(SIZE, Image.LANCZOS)
        im.save(os.path.join(OUT, 'rt_svelte_lightbox_%s.png' % key), optimize=True)
    print('wrote SVELTE\'s %d lightbox pictures to %s' % (len(CUTS), OUT))


if __name__ == '__main__':
    main()
