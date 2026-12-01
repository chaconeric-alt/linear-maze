"""staffonly_curios.py - Staff Only's Curios: every piece of the Curios kit (kits/curios; the very Have-Not things, the
game's defs/curios.json, the grandeur design's step 7) in one room off a hall of its own: what stands or hangs against
a wall along its north wall, what stands in the open down its middle. Laid out after the monsters, in the band that
was spare, so nothing already on the floor moves. staffonly.py calls lay() with its own helpers (`so`: carve, room,
door, prop, sign, corridor, wing_x, band_y, g0, RW, KITS, META)."""

# what stands in the open, walked round (as the curios put them: "middle")
MIDDLE = ['cu_recliner', 'cu_assessor', 'cu_hologram', 'cu_poker_table', 'cu_obelisk', 'cu_stalactite', 'cu_pedestal', 'cu_cage']


def lay(so, b, side):
    x0, y0 = so.wing_x(side), so.band_y(b)
    so.corridor(b, side, 'corridor', 'Curios')
    so.carve(so.g0, x0, y0 + 1, so.RW, 5)
    so.room("Curios", x0, y0 + 1, so.RW, 5, 'lab')
    walled = sorted(n for n in so.KITS['curios']['props'] if n not in MIDDLE)
    if len(walled) > so.RW:
        raise SystemExit("staffonly_curios.py: more curios than the north wall holds; widen RW")
    for k, n in enumerate(walled):
        so.prop(n, x0 + k, y0 + 1, 'n')
    for k, n in enumerate(MIDDLE):
        so.prop(n, x0 + 2 + 4 * k, y0 + 3)
    for dx in (4, so.RW - 4):
        so.door(x0 + dx, y0 + 6)
    so.sign("CURIOS\nthe very Have-Not things", x0 + 14, y0 + 5, 'n', size=40, color=(0.9, 0.85, 0.5))
