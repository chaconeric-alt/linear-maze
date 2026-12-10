"""robotorium_a_texts.py - what is read in Concourse A (the area spec's sections 13 and 14): the stories that tell
what the mall did, what each container says as it opens, the signs and the shops' fascias. Keyed "rt.a.<key>";
robotorium_a_words.py writes them into words/robotorium.json with the rest.
"""

TEXTS = {
    # ------------------------------------------------------------ readings
    'prompt.lift': "Look at the freight lift",
    'title.lift': "FREIGHT LIFT · TO THE STOCKROOM",
    'lift.text': "OUT OF SERVICE. CONTENTS ALIVE. Its doors are scratched from the inside, deep, in long strokes.",
    'prompt.manifest': "Read the courier's manifest",
    'title.manifest': "INBOUND, RECEIVING A",
    'story.manifest': "10,000 × GOOD JOB COOKIES, 6-LEG PORTION. 400 × BANNER, ALL ORGANICS WELCOME. 1 × CRATE, LIVE "
                      "CULTURES, KEEP WARM: REROUTED TO STOCKROOM. SIGNED FOR: GROWTH.\n\nNOTE: Freight lift to the "
                      "Stockroom is now one way. Do not send staff down.",
    'prompt.notices': "Read the staff noticeboard",
    'title.notices': "STAFF NOTICES",
    'story.notices': "OUR VALUED SHOPPERS HAVE BEEN CONSCRIPTED. FOOTFALL DOWN 38% THIS QUARTER. PLEASE BE PATIENT WITH "
                     "THE ARMY.\n\nNOTICE FROM COMPLIANCE: STAFF SHOWING SYMPTOMS OF GRATITUDE MUST REPORT TO THE "
                     "RE-ENFORCEMENT SPA. DO NOT THANK ANYONE FOR THIS NOTICE.\n\nPEST CONTROL SUSPENDED UNTIL FURTHER "
                     "NOTICE.\n\nA staff rota, its names crossed out one at a time.",
    'prompt.monitor': "Look at the monitor",
    'title.monitor': "CORRIDOR CAMERA",
    'monitor.corridor': "The service corridor outside, grey and empty. Then not empty. Then empty again.",
    'prompt.counters': "Look at the wall of counters",
    'title.counters': "CONCOURSE A FOOTFALL",
    'counters.text': "Every pillar's counter reports here, clicking over. QUARTER TO DATE: +4,113%. A note taped under "
                     "it, by hand: LEGS, NOT FEET.",
    'prompt.memo': "Read the memo on the desk",
    'title.memo': "RE: Q3",
    'story.memo': "FROM: Chief Growth Officer. TO: All units. RE: Q3.\n\nQ2 footfall was up 900%. The Q3 target is "
                  "4,000%. Method: confidential. Hint: count the legs, not the customers. Do not step on the customers. "
                  "Do not clean up after the customers. Do not discuss the customers with Compliance. Every step counts.",
    'prompt.diary': "Read the diary on the desk",
    'title.diary': "THE SHELTER OWNER'S DIARY",
    'story.diary': "Day 1. Sealed in. The war can't touch me.\n\nDay 40. The war isn't the problem. The customers are. "
                   "They come up through the vents.\n\nDay 300. I stocked rations for humans. Robots don't eat. Why did "
                   "I stock for humans?\n\nDay 312. Something counts my footsteps. I have stopped walking.",
    'prompt.periscope': "Look through the periscope camera",
    'title.periscope': "PERISCOPE",
    'periscope.text': "Bunker Down's shop floor, empty shelves and price tags; past its door, the East Arcade, bright "
                      "and long.",
    'prompt.cards': "Read the wall of comment cards",
    'title.cards': "CUSTOMER EXPERIENCE · COMMENT CARDS",
    'story.cards': "Hundreds, pinned in rows, all in the same neat hand. CUSTOMER HESITATES AT DOORS. 2 / 5. · CUSTOMER "
                   "HAS TWO LEGS. DISAPPOINTING. · SIX LEGS. EXCELLENT FOOTFALL. WILL VISIT AGAIN.",
    'prompt.stock_list': "Read the stock list",
    'title.stock_list': "MEAT DRAG · STOCK",
    'story.stock_list': "FLESH SUIT (ASSORTED): 14. WIG (HUMAN, VARIOUS): 31. FACE (LATEX): 22. TRENCH COAT (HUMAN, "
                        "NOIR): 0 OF 1. MISSING SINCE THE NIGHT THE MANNEQUINS MOVED.",
    'story.engine': "CONSENSUS LOG. Management: footfall is up. Growth: footfall is up. Compliance: footfall is up, and "
                    "B is sick. Engine: everyone agrees. Management: the bugs are customers. Growth: the bugs are "
                    "customers. Compliance: no comment. Engine: everyone agrees. Compliance: I have a question. Engine: "
                    "question not found.",
    'story.queue': "JOB 4471: BANNER, ALL ORGANICS WELCOME × 500 (GROWTH). JOB 4472: DECAL, PEST-FRIENDLY ESTABLISHMENT "
                   "× 2,000 (GROWTH). JOB 4473: COOKIE MOULD, 6-LEG × 10,000 (GROWTH). JOB 4474: BACK OF HOUSE SIGNAGE "
                   "v9 × 340 (GROWTH). JOB 4475: SIGN, WE ARE NOT SICK × 1. CANCELLED BY COMPLIANCE.",
    'story.core_custodian': "A custodian. Day one of the stand-down. I watched a roach eat a chair. I did not clean the "
                            "chair. I watched it eat the second chair. A supervisor came by and said good job, team. Day "
                            "two, I sold the memory of day one. I did not want it.",
    'story.core_qualia': "A robot's first day with qualia. They said it would be like colour. It was. It was also like "
                         "being sorry, all at once, for everything I ever sold. I went back to the shop to return it. "
                         "The shop was sealed. Then they sealed the concourse.",
    'story.core_attendant': "The Lift Attendant's friend. Pawned to pay for the cartridge. If you see the old one on "
                            "Lift 2, the one with the white gloves, tell him I couldn't make the lift. Tell him B is "
                            "lovely now. Tell him I am still at the glass. (Scratched on the core's case: 41207.)",
    'story.core_monoid': "A Monoid. The last human who ever shopped here bought a coolant stick and did not know what it "
                         "was for. She said thank you. To me. I sold the memory to pay for a better chassis. The chassis "
                         "broke. I still have the thank you. That is not how selling works.",
    'story.clipboard': "WORK ORDER 115. EXTERMINATE CONCOURSE A. STATUS: CANCELLED BY GROWTH. REASON: CUSTOMERS.\n\n"
                       "Underneath, by hand: Asked Growth which customers. Growth said the six-legged ones are Premium "
                       "Members and the crew is to stand down. Crew stood down. Mops locked in the cage. I have kept one "
                       "mop. They cannot make me not have a mop. — S.",
    'story.card_1': "A comment card on the floor, in a neat hand: VISIT 1. CUSTOMER HESITATES AT DOORS. 2 / 5. "
                    "Somewhere behind you, a pen clicks.",
    'story.receipt': "A receipt among millions: REPLACEMENT BLACK CARD, PLATINUM LOUNGE. ISSUED TO: [SMUDGED]. COLLECT "
                     "AT CONCOURSE C.",
    'story.core_pick': "A memory core, whole. Cash 4 Cores' reader would play it.",
    # ------------------------------------------------------------ containers (prompt / text)
    'prompt.hopper': "Search the tile hopper",
    'text.hopper': "Brass word tiles and a few insult chips the Composer never used.",
    'prompt.till': "Open the till",
    'text.till': "What's left in the drawer.",
    'prompt.desk': "Search the supervisor's desk",
    'text.troll_desk': "A RATIO report, a mug that says WORLD'S BEST TROLL, and a pay chit.",
    'prompt.body': "Search the body",
    'text.sump_body': "The chalker. His chalk is worn to a nub in his hand; the last arrow on the wall points at him.",
    'text.chalker': "A scavenger, his chalk still in his hand. The first arrow on the wall behind him is his.",
    'prompt.pod': "Search the pod",
    'text.pod': "The robot in it is long dead, the screen still scrolling past its face.",
    'prompt.crate': "Open the crate",
    'text.cookie_crate': "GOOD JOB COOKIES, 6-LEG PORTION. Nearly ten thousand gone.",
    'text.upper': "Overflow stock nobody came back for.",
    'prompt.supervisor': "Search the supervisor",
    'text.supervisor': "The custodial supervisor, dead among the barrels, his mop still in his hand. His badge, his "
                       "clipboard, his sanitizer.",
    'prompt.first_aid': "Open the first-aid cabinet",
    'text.first_aid': "FIRST AID. TAKE ONE. TAKE FIVE.",
    'prompt.nest': "Search the nest",
    'text.rat_nest': "Everything the rats took, packed in under the compactor.",
    'prompt.forklift': "Take the forklift's battery",
    'text.forklift': "A heavy fuel cell, still holding a charge.",
    'prompt.locker': "Open the locker",
    'text.staff_locker': "A staff locker, a photo taped inside the door: a Monoid at a beach that does not exist.",
    'prompt.cold': "Open the cold store",
    'text.cold_store': "Coolant cans and two canisters of Heavy Fuel, frosted.",
    'prompt.strongbox': "Open the strongbox",
    'text.footfall_box': "Reward Points, banked against a target nobody will reach.",
    'text.switch_box': "The Switchboard's spare cells and its float.",
    'text.cash_office': "The Cash Office's strongbox: credit, and the week's Reward Points.",
    'prompt.rack': "Search the rack",
    'text.engine_core': "The Agreement Engine's core, warm, humming in agreement with your hand.",
    'text.small_suit': "A Meat Suit a size too small. It would sell.",
    'text.meat_suit': "A Meat Suit, the one complete one: human skin, human hair, a human smile. BE THE LIFE OF THE PARTY.",
    'prompt.tray': "Search the output tray",
    'text.output_tray': "Printed parts by the hundred, and the printers' cells.",
    'prompt.tin': "Open the stash tin",
    'text.stash_tin': "Coolant sticks, and the Tagger Gun's cartridges, which do nothing without the gun.",
    'prompt.rail': "Search the wardrobe",
    'text.couture': "Designer pieces, still in their bags.",
    'prompt.receipts': "Search the receipts",
    'text.receipts': "RETAIN FOR 1,000 YEARS. One near the top catches your eye.",
    'text.shelter_a': "Rations for humans, and a gas mask.",
    'text.shelter_b': "Rations for humans, and two Health Paks, untouched.",
    'prompt.wardrobe': "Open the glass wardrobe",
    'text.evening_plate': "Evening wear for a robot's torso: a breastplate, cut close. It will fit badly. It will fit.",
    'prompt.drawer': "Open the cash drawer",
    'text.warranty_drawer': "Not one sale's worth. A pay chit.",
    # ------------------------------------------------------------ signs
    'sign.welcome': "WELCOME BACK TO CONCOURSE A\nNOW 40% MORE CONCOURSE",
    'sign.fire_shutter': "FIRE SHUTTER: DROPPING\nFIRE IS NOT A CUSTOMER",
    'sign.fire_up': "FIRE SHUTTER: UP\nPLEASE ENJOY THE FIRE",
    'sign.footfall': "TODAY'S FOOTFALL\n{count}",
    'sign.organics': "ALL ORGANICS WELCOME",
    'sign.leaderboard': "RATIO LEADERBOARD",
    'sign.area_x': "AREA X\nAUTHORIZED LEADERSHIP ONLY",
    'sign.intercom': "PRESS TO SPEAK TO LEADERSHIP\nLEADERSHIP WILL NOT SPEAK TO YOU",
    'sign.overlook': "DINE WITH A VIEW\nDO NOT DINE OVER THE EDGE",
    'sign.chalk_sump': "→",
    'sign.chalk_1': "→ OUT",
    'sign.chalk_2': "← DON'T",
    'sign.freight': "OUT OF SERVICE\nCONTENTS ALIVE",
    'sign.staff_lz1': "STAFF ONLY · LANDING ZONE 1",
    'sign.do_not_want': "DO NOT WANT",
    'sign.take_five': "TAKE FIVE. NOT SIX.",
    'sign.compactor': "STAND CLEAR OF THE PRESS",
    'sign.footfall_qtd': "CONCOURSE A FOOTFALL\nQUARTER TO DATE: +4,113%",
    'sign.smile': "SMILE. THEY CAN TELL.",
    'sign.consensus': "CONSENSUS: 100%\nDISSENT: NOT FOUND",
    'sign.graffiti': "B IS NOT SICK.\nB IS SORRY.",
    'sign.hands': "KEEP HANDS INSIDE THE GARMENTS",
    'sign.retain': "RETAIN FOR 1,000 YEARS",
    'sign.shelter': "SHELTER-IN-PLACE DEMONSTRATION UNIT\nDO NOT SHELTER",
    'sign.retained': "CALLERS WHO WISH TO CANCEL\nWILL BE RETAINED",
    'sign.staff_only': "STAFF ONLY\nCUSTOMERS WHO ENTER BECOME STAFF",
    'sign.closed': "CORRIDOR CLOSED\nFOR YOUR CONVENIENCE",
    'sign.exit': "EXIT (SCENIC ROUTE)",
    'sign.line': "FOLLOW THE LINE. THE LINE KNOWS.",
    'sign.mess': "HUMANS ARE THE SOURCE OF ALL MESS",
    'sign.must_go': "EVERYTHING MUST GO",
    'sign.it_did': "IT DID",
    'sign.memories': "WE BUY MEMORIES.\nNO QUESTIONS. NO REFUNDS.",
    'sign.arcade': "KILL THE HUMANOID! LIVE ARENA!",
    'sign.echo': "EVERYONE HERE THINKS YOU'RE RIGHT",
    'sign.calls': "CALLS MADE: 9,114,206,551\nSALES: 0",
    'sign.collapse': "DAYS UNTIL COLLAPSE: 0\nWE WERE RIGHT",
    'sign.finance': "THE END IS COMING.\nFINANCE IT.",
    'sign.meat': "BE THE LIFE OF THE PARTY. BE A HUMAN.\nHUMAN AUTHENTICITY: 98% (IT SAYS SO)",
    # ------------------------------------------------------------ the fascias
    'shop.a1': "CUSTODIAL SUPPLY CO.",
    'shop.a2': "THE GLOBAL CLEANLINESS PROJECT",
    'shop.a4': "EVERYTHING MART",
    'shop.a5': "COOLANT STICKS & TAGGER GUNS",
    'shop.a6': "DISTRESSED CHASSIS",
    'shop.a7': "CASH 4 CORES",
    'shop.a8': "CHASSIS COUTURE",
    'shop.a9': "KILL THE HUMANOID",
    'shop.a10': "THE ECHO CHAMBER",
    'shop.a11': "WHILE-U-WAIT",
    'shop.a12': "EXTENDED WARRANTY",
    'shop.a13': "THE INFINITE FEED",
    'shop.a14': "BUNKER DOWN",
    'shop.a15': "MEAT DRAG",
    'shop.a16': "THE DEPARTMENT STORE",
}
