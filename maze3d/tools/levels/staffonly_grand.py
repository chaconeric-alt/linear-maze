"""staffonly_grand.py - Staff Only's Grand Architecture: one of every piece of the Grand Architecture kit (kits/grand),
in three rooms three storeys tall off a hall of their own, one to a look, so each look is seen as a room of it:

  - the atrium: its tall windows, the wall of four screens, the water wall, the scanner and the engine, modern columns
    one, two and three storeys tall, and a glass ceiling of big panes, lit every third cell;
  - the ballroom and the cathedral: their tall windows, the tiered fountain, classical columns, the iron lattice;
  - the works: its tall windows, the walls of three and two screens, the turbine and the press, the works' columns,
    and a sawtooth roof.

Laid out after the monsters, in the band that was spare, so nothing already on the floor moves. staffonly.py calls
lay() with its own helpers (`so`: carve, room, door, prop, sign, corridor, wing_x, band_y, META, g0, RW)."""

LOOKS = [
    # name, style, north wall, south wall, floor pieces (2 x 2 cells: x along the room, at its rows 3 and 4),
    # columns (x, row), the ceiling and its lit tile
    ('atrium', 'lab',
     ['gr_window_atrium_2', 'gr_window_atrium_3', None, 'gr_screens_4'], [],
     [('gr_fountain_modern', 0), ('gr_machine_scanner', 3), ('gr_machine_core', 7)],
     [('gr_column_modern_1', 1, 5), ('gr_column_modern_2', 3, 5), ('gr_column_modern_3', 8, 5)],
     'ceil_gr_atrium', 'ceil_gr_atrium_lit'),
    ('ballroom and cathedral', 'bb_nave',
     ['gr_window_ballroom_2', 'gr_window_ballroom_3', 'gr_window_cathedral_2', 'gr_window_cathedral_3'], [],
     [('gr_fountain_classic', 4)],
     [('gr_column_classic_1', 1, 5), ('gr_column_classic_2', 1, 3), ('gr_column_classic_3', 8, 4)],
     'ceil_gr_lattice', 'ceil_gr_lattice_lit'),
    ('works', 'foundry',
     ['gr_window_works_2', 'gr_window_works_3', None, 'gr_screens_3'], [(1, 'gr_screens_2')],
     [('gr_machine_turbine', 1), ('gr_machine_press', 6)],
     [('gr_column_works_1', 4, 3), ('gr_column_works_2', 9, 3), ('gr_column_works_3', 9, 5)],
     'ceil_gr_works', 'ceil_gr_works_lit'),
]


def span(so, n):
    """How many cells wide a piece is (its model's width over the cell)."""
    return max(1, int(so.META[n]['solid'][0] / 4.0 - 0.05) + 1)


def lay(so, b, side):
    x0, y0 = so.wing_x(side), so.band_y(b)
    so.corridor(b, side, 'corridor', 'Grand Architecture')
    w = (so.RW - 2) // 3
    for k, (look, style, north, south, floor, columns, ceil, lit) in enumerate(LOOKS):
        x = x0 + k * (w + 1)
        so.carve(so.g0, x, y0 + 1, w, 5)
        so.room("Grand Architecture · %s" % look, x, y0 + 1, w, 5, style, height=3,
                ceiling=[ceil], lights={"tile": lit, "every": 3, "dead": 0.0})
        so.door(x + w // 2, y0 + 6)
        at = x
        for n in north:                                    # the windows side by side, a pier before the screens
            if n is None:
                at += 1
                continue
            s = span(so, n)
            so.prop(n, at, y0 + 1, 'n', **({"offset": [2.0 * (s - 1), 0, 0], "blocks": False} if s > 1 else {}))
            at += s
        for dx, n in south:
            so.prop(n, x + dx, y0 + 5, 's', offset=[2.0 * (span(so, n) - 1), 0, 0], blocks=False)
        for n, dx in floor:
            so.prop(n, x + dx, y0 + 3)                      # its meta's "cells": the engine puts it across them
        for n, dx, row in columns:
            so.prop(n, x + dx, y0 + row)
        so.sign(look.upper(), x + w // 2, y0 + 5, 'n', size=34, yy=3.3, color=(0.9, 0.85, 0.5))
