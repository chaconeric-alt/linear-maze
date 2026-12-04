"""carbon_plan.py - the Carbon House's plan: every room and every way between rooms, on a grid of 4 m cells (the Carbon
House spec, 4 Dec: "At a glance"). carbon_house.py lays it out and fills it; this file only says where things are.

Storey 0, 52 x 40 cells, north up. The inner band (y 1-8): Sector 5 west, Sector 7 middle, Sector 6 east. The Inner
Ring (y 10) joins them, and Security Control's north door (Sector 4) is the only way on to it. The middle band (y 12-21):
Sector 2 west, Sector 4 middle, Sector 3 east. Between the middle band and the Garrison only the Dark Hall (west) and
the Staff Egress (middle) run. Sector 1, the Garrison, is the south band (y 28-38), entered at the Gate. Storey -1
(under Sector 6): the Lower Plant and the Slorn Garden.

ROOMS: (name, x, y, w, h, style, threat, sector). OPEN: cells carved as doorways and necks, with no door. DOORS and the
other special cells are named in carbon_house.py, where what is in them is decided.
"""
W, H = 52, 40

ROOMS = [
    # ---- Sector 1, the Garrison: threat 1
    ('The Gate', 24, 37, 4, 2, 'ch_garrison', 1, 1),
    ('The Muster Hall', 21, 30, 10, 6, 'ch_garrison', 1, 1),
    ('The Main Hall', 25, 29, 2, 1, 'ch_garrison', 1, 1),
    ('The West Corridor', 3, 33, 17, 1, 'ch_garrison', 1, 1),
    ('The Mess Hall', 3, 28, 6, 4, 'ch_garrison', 1, 1),
    ('The Kitchen', 10, 28, 3, 3, 'ch_garrison', 1, 1),
    ('The Gymnasium', 14, 28, 5, 4, 'ch_garrison', 1, 1),
    ('Barracks A', 3, 35, 4, 4, 'ch_bunks', 1, 1),
    ('Barracks B', 8, 35, 4, 4, 'ch_bunks', 1, 1),
    ('The Latrines', 13, 35, 3, 3, 'ch_garrison', 1, 1),
    ('The East Corridor', 32, 33, 17, 1, 'ch_garrison', 1, 1),
    ('The Motor Pool', 32, 28, 6, 4, 'ch_garrison', 1, 1),
    ('The Bolt-Hole', 39, 29, 1, 2, 'ch_garrison', 1, 1),
    ("The Duty Officer's Office", 41, 28, 3, 4, 'ch_garrison', 1, 1),
    ('The Orderly Room', 45, 28, 4, 4, 'ch_garrison', 1, 1),
    ('The Ready Room', 32, 35, 3, 3, 'ch_bunks', 1, 1),
    ('The Briefing Room', 36, 35, 3, 3, 'ch_garrison', 1, 1),
    ('The Custodial Closet', 40, 35, 2, 2, 'ch_garrison', 1, 1),
    ('The Q-Store', 43, 35, 3, 3, 'ch_bunks', 1, 1),
    ('The Dark Hall', 1, 22, 1, 12, 'ch_hall', 1, 1),
    # ---- Sector 2, Alpha Quarters: corridors 1, quarters 2
    ('The South Corridor', 1, 21, 8, 1, 'ch_quarters', 1, 2),
    ('The Quarters Corridor', 8, 12, 1, 9, 'ch_quarters', 1, 2),
    ('Alpha Barracks, Hall 1', 1, 12, 6, 4, 'ch_quarters', 2, 2),
    ('Alpha Barracks, Hall 2', 1, 17, 6, 3, 'ch_quarters', 2, 2),
    ('The Alpha Mess', 10, 12, 4, 3, 'ch_quarters', 2, 2),
    ("The Quartermaster's Cage", 15, 12, 2, 3, 'ch_quarters', 2, 2),
    ('The Quarters East Corridor', 9, 16, 8, 1, 'ch_quarters', 1, 2),
    ('The Training Hall', 10, 18, 4, 3, 'ch_quarters', 2, 2),
    ('The Indoctrination Centre', 15, 18, 2, 3, 'ch_quarters', 2, 2),
    # ---- Sector 4, Central Command: threat 2
    ('The Command Corridor', 18, 16, 16, 1, 'ch_hall', 2, 4),
    ('The Gas Hall', 19, 12, 1, 4, 'ch_ops', 2, 4),
    ('Security Control', 21, 12, 8, 3, 'ch_ops', 2, 4),
    ('The Morgue', 30, 12, 3, 3, 'ch_ward', 2, 4),
    ('The Medical Ward', 18, 18, 4, 4, 'ch_ward', 2, 4),
    ('The Staff Egress', 23, 18, 1, 11, 'ch_hall', 1, 4),
    ('The Cybernetics Theatre', 25, 18, 4, 4, 'ch_ward', 2, 4),
    ('The Pharmacy', 30, 18, 3, 4, 'ch_ward', 2, 4),
    # ---- Sector 3, the Armory: threat 2
    ('The Checkpoint', 35, 14, 4, 3, 'ch_armory', 2, 3),
    ('The Armory Approach', 39, 16, 9, 1, 'ch_armory', 2, 3),
    ('The Armory', 35, 18, 7, 4, 'ch_armory', 2, 3),
    ('The Ordnance Store', 43, 18, 4, 4, 'ch_armory', 2, 3),
    ("The Gunsmith's Shop", 47, 12, 3, 3, 'ch_armory', 2, 3),
    # ---- the Inner Ring: threat 3
    ('The Inner Ring', 2, 10, 48, 1, 'ch_hall', 3, 4),
    # ---- Sector 5, Officers and Records: threat 3
    ("The Officers' Corridor", 9, 1, 1, 8, 'ch_officers', 3, 5),
    ("The Officers' Club", 1, 1, 7, 4, 'ch_officers', 3, 5),
    ("The Officers' Mess", 1, 6, 3, 3, 'ch_officers', 3, 5),
    ('The Map Room', 5, 6, 3, 3, 'ch_records', 3, 5),
    ("The Commander's Office", 11, 1, 3, 3, 'ch_officers', 3, 5),
    ("The Commander's Meeting Room", 15, 1, 2, 3, 'ch_officers', 3, 5),
    ('Records', 11, 5, 4, 4, 'ch_records', 3, 5),
    ('The Sensitive Data Vault', 16, 6, 1, 3, 'ch_records', 3, 5),
    ("The Commander's Passage", 18, 1, 2, 1, 'ch_hall', 3, 5),
    # ---- Sector 7, Command and Control: threat 4 (its checkpoint 3)
    ('The Signals Room', 20, 1, 2, 2, 'ch_core', 4, 7),
    ('Communications', 23, 1, 3, 2, 'ch_core', 4, 7),
    ('Document Processing', 27, 1, 3, 2, 'ch_core', 4, 7),
    ('The Compute Hall', 20, 4, 10, 4, 'ch_core', 4, 7),
    ('The Inner Checkpoint', 26, 8, 1, 2, 'ch_core', 3, 7),
    ('The Vault Antechamber', 31, 5, 2, 3, 'ch_core', 4, 7),
    ('The Secure Vault', 31, 1, 3, 3, 'ch_core', 4, 7),
    # ---- Sector 6, Operations: threat 3
    ('The Operations Stair', 35, 2, 1, 8, 'ch_plant', 3, 6),
    ('Logistics', 36, 1, 5, 3, 'ch_plant', 3, 6),
    ('The Robotics Bay', 37, 5, 5, 4, 'ch_plant', 3, 6),
    ('The Operations Corridor', 42, 2, 4, 1, 'ch_plant', 3, 6),
    ('The Mechanics Shop', 47, 1, 4, 3, 'ch_plant', 3, 6),
    ('The Power Hall', 43, 5, 6, 4, 'ch_plant', 3, 6),
]

# Doorways and necks with no door: (x, y).
OPEN = [
    # Sector 1
    (25, 36), (26, 36), (20, 33), (31, 33), (2, 33), (5, 32), (16, 32), (9, 29), (4, 34), (9, 34), (14, 34),
    (34, 32), (42, 32), (37, 34), (40, 34),
    # Sector 2
    (7, 13), (7, 18), (9, 13), (11, 15), (15, 15), (11, 17), (15, 17), (8, 21),
    # Sector 4
    (20, 13), (31, 15), (19, 17), (23, 17), (26, 17), (31, 17), (34, 16),
    # Sector 3
    (44, 17), (47, 15),
    # Sector 5 and the ring
    (9, 9), (8, 2), (8, 7), (4, 7), (10, 2), (14, 2), (10, 6),
    # Sector 7
    (24, 3), (28, 3), (30, 6),
    # Sector 6
    (35, 10), (36, 6), (42, 6), (41, 2), (44, 3), (44, 4), (46, 2),
]
