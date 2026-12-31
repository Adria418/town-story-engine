"""Prop library metadata (no Blender). The geometry lives in render/proplib.py; this file says how big each prop is,
whether it can be held, how a hand holds it, and where the furniture surfaces are in each set.

Use in plan.json:
    "props": [{"prop": "cookie_jar", "on": "dining_table", "x": -3},            # sits on the table top
              {"prop": "lamp_broken", "pos": [1.6, -1.0, 0], "yaw": 30}]        # on the floor
    {"who": "leo", "do": "hold", "item": "controller", "at": "w2", "until": "w9"}   # in the right hand
"""

# name: size (x, y, z studs, base at z=0, front = +y), hand: can be held. Held items use the classic Roblox tool
# hold: the right arm points forward and the item sits upright in the fist, its front (+y) pointing away from the
# body (grip computed by grip()). Optional per-item "grip" (x, y, z in arm space) / "hold_rot" overrides.
PROPS = {
    # hand props
    "controller":   dict(size=(1.4, 0.8, 0.45), hand=True),
    "mug":          dict(size=(0.9, 0.7, 0.9), hand=True),
    "briefcase":    dict(size=(0.9, 0.3, 0.8), hand=True, grip=(0.0, 0.0, -2.05), hold_rot=(0.0, 0.0, 90.0)),
    "teddy":        dict(size=(0.6, 0.5, 1.1), hand=True),
    "knife":        dict(size=(0.25, 2.0, 0.12), hand=True),
    "soda":         dict(size=(0.55, 0.55, 1.0), hand=True),
    "toothbrush":   dict(size=(0.18, 1.5, 0.2), hand=True),
    "ticket":       dict(size=(1.0, 0.04, 0.55), hand=True),
    "remote":       dict(size=(0.4, 1.3, 0.18), hand=True),
    "cookie":       dict(size=(0.6, 0.6, 0.15), hand=True),
    "pizza_slice":  dict(size=(1.0, 1.4, 0.15), hand=True),
    "homework":     dict(size=(1.3, 1.7, 0.12), hand=True),
    "phone":        dict(size=(0.55, 0.12, 0.95), hand=True),          # built in blender_render._hand_item
    "camera":       dict(size=(1.0, 0.6, 0.65), hand=True),
    "lantern":      dict(size=(0.92, 0.92, 1.55), hand=True),          # medieval lantern, lit (carries a light)
    "lantern_bright": dict(size=(0.92, 0.92, 1.55), hand=True),        # turned all the way up: a beam forward
    "candle":       dict(size=(0.72, 0.72, 1.35), hand=True),
    "brass_key":    dict(size=(0.8, 0.2, 2.1), hand=True),            # tiny wind-up key with a smiley face
    "photo_me":     dict(size=(1.6, 0.05, 2.0), hand=True),           # SUSPECT: the photo of Milo, held up (picture +y)
    "photo_back":   dict(size=(1.6, 0.05, 2.0), hand=True),           # ...turned over: YOU HAVE 3 DAYS
    "yearbook_held": dict(size=(2.8, 0.2, 1.9), hand=True),           # the old yearbook held open, page facing +y
    "flashlight":   dict(size=(0.4, 1.6, 0.4), hand=True),            # a police flashlight with a beam forward (+y)
    "lk_pass_held": dict(size=(0.9, 0.1, 1.9), hand=True),            # LAST KID OUT: the HALL PASS held up (card +y)
    "lk_keys":      dict(size=(1.0, 0.1, 1.4), hand=True),            # the janitor's ring of keys
    "lk_door_front": dict(size=(3.6, 0.4, 8.0)),                      # school front door leaf, hinge at x 0
    "lk_door_office": dict(size=(3.2, 0.4, 7.4)),                     # principal's door leaf, hinge at x 0
    "lk_tube":      dict(size=(2.2, 5.2, 0.3)),                       # ceiling light with its own light
    "lk_clock_259": dict(size=(2.2, 0.3, 2.2)),                       # wall clock at 2:59 (face +y)
    "lk_clock_300": dict(size=(2.2, 0.3, 2.2)),                       # wall clock at 3:00 (face +y)
    # LEFT OUTSIDE (2026-12-29)
    "lo_finder_stand": dict(size=(18, 12, 34)), "lo_finder_flat": dict(size=(18, 12, 34)),
    "lo_finder_walk": dict(size=(18, 12, 34)), "lo_finder_wiggle": dict(size=(18, 12, 34)),
    "lo_finder_bend": dict(size=(18, 20, 20)), "lo_finder_bendflat": dict(size=(18, 20, 20)),
    "lo_dog_stand": dict(size=(1.8, 4.0, 3.3)), "lo_dog_run": dict(size=(1.8, 4.0, 3.3)),
    "lo_dog_sit": dict(size=(1.8, 3.2, 3.8), hand=True), "lo_dog_peek": dict(size=(2.6, 2.0, 2.0)),
    "lo_dog_sleep": dict(size=(1.9, 4.5, 1.8)), "lo_bowl": dict(size=(2.5, 2.5, 1.0), hand=True),
    "lo_gnome_a": dict(size=(1.3, 1.2, 2.7), hand=True), "lo_gnome_b": dict(size=(1.3, 1.2, 2.7), hand=True),
    "lo_gnome_c": dict(size=(1.3, 1.2, 2.7), hand=True), "lo_hand": dict(size=(5, 5, 40)),
    "lo_trampoline": dict(size=(7, 7, 2.2)), "lo_trashcan": dict(size=(2.5, 2.5, 3.2), hand=True),
    "lo_wagon": dict(size=(2.6, 5.5, 3.0)), "lo_flamingo": dict(size=(1.2, 2.8, 4.6), hand=True),
    "lo_leash": dict(size=(1.2, 0.4, 4.4)), "lo_lock": dict(size=(3.5, 2.0, 1.0)), "lo_boot": dict(size=(3.6, 6.4, 9.0)),
    "mr_sheet": dict(size=(9.6, 1.0, 11.0)), "mr_spoon": dict(size=(3.6, 1.0, 7.8)), "mr_swirl": dict(size=(7.6, 0.6, 9.6)),
    # EVERY LIE COMES TRUE (render/creatures_lc.py)
    "lc_sports": dict(size=(5.8, 10.8, 3.6)),
    "lc_truck": dict(size=(5.8, 12.2, 13.0)),
    "lc_mayorcar": dict(size=(6.6, 9.2, 4.2)),
    "lc_key": dict(size=(1.0, 0.4, 2.1), hand=True),
    "lc_sack": dict(size=(2.4, 2.1, 2.4), hand=True),
    "lc_moneypile": dict(size=(8.0, 8.0, 3.0)),
    "lc_goldpile": dict(size=(5.0, 1.6, 1.9)),
    "lc_vault": dict(size=(7.8, 2.0, 8.3)),
    "lc_gum": dict(size=(2.4, 2.0, 0.7)),
    "lc_crack": dict(size=(12.0, 12.0, 0.05)),
    "lc_hat": dict(size=(1.4, 1.7, 0.7)),
    "lc_propeller": dict(size=(1.4, 0.3, 0.2)),
    "lc_wanted": dict(size=(3.3, 0.5, 6.8)),
    "lc_bub_fly": dict(size=(5.2, 0.1, 3.7)), "lc_bub_nofly": dict(size=(5.2, 0.1, 3.7)), "lc_closed": dict(size=(5.2, 0.4, 3.3)),
    "lc_prot_give": dict(size=(2.9, 0.4, 6.8), hand=True),
    "lc_prot_lies": dict(size=(2.9, 0.4, 6.8), hand=True),
    "lc_prot_cars": dict(size=(2.9, 0.4, 6.8), hand=True),
    "lc_prot_shop": dict(size=(2.9, 0.4, 6.8), hand=True),
    "lc_dishes": dict(size=(4.0, 1.6, 2.0)),
    "lc_car_blue": dict(size=(5.4, 9.8, 4.4)),
    "lc_car_yellow": dict(size=(5.4, 9.8, 4.4)),
    "lc_car_purple": dict(size=(5.4, 9.8, 4.4)),
    "lc_car_green": dict(size=(5.4, 9.8, 4.9)),
    "lc_car_white": dict(size=(5.4, 9.8, 4.9)),
    # NEVER STOP WALKING (render/creatures_wk.py)
    "wk_house_pink": dict(size=(14.0, 17.0, 19.0)), "wk_house_blue": dict(size=(17.0, 14.0, 19.0)), "wk_house_yellow": dict(size=(17.0, 14.0, 19.0)), "wk_house_green": dict(size=(17.0, 14.0, 19.0)),
    "wk_rope": dict(size=(10.0, 1.6, 3.6)), "wk_rope_long": dict(size=(16.0, 1.6, 3.6)), "wk_bulb_on": dict(size=(5.0, 5.0, 8.4)), "wk_bulb_off": dict(size=(5.0, 5.0, 8.4)), "wk_bulb_hand": dict(size=(1.6, 1.6, 2.6), hand=True),
    "wk_console": dict(size=(12.0, 50.0, 62.0)), "wk_press": dict(size=(1.0, 8.0, 6.0)), "wk_book": dict(size=(16.0, 5.0, 12.0)), "wk_book_shut": dict(size=(8.5, 3.0, 12.0)),
    "wk_drawing": dict(size=(3.0, 0.1, 2.3), hand=True), "wk_armchair": dict(size=(6.2, 4.8, 6.2)), "wk_dust": dict(size=(3.0, 3.0, 3.0)), "wk_streaks": dict(size=(30.0, 1.0, 10.0)),
    # NEVER SHAKE HIS HAND (render/creatures_sh.py)
    "sh_potato": dict(size=(1.3, 1.1, 1.5), hand=True), "sh_potatoes": dict(size=(2.9, 2.5, 3.1)), "sh_ball": dict(size=(1.25, 1.25, 1.25), hand=True),
    "sh_sandwich": dict(size=(1.6, 1.5, 2.1), hand=True), "sh_duck": dict(size=(1.7, 2.9, 3.4)), "sh_podium": dict(size=(3.1, 1.8, 4.4)),
    "sh_bub_quack": dict(size=(5.2, 0.1, 3.7)), "sh_bub_quack2": dict(size=(5.2, 0.1, 3.7)), "sh_bub_duck": dict(size=(5.2, 0.1, 3.7)), "sh_bub_catch": dict(size=(5.2, 0.1, 3.7)),
    "sh_pool": dict(size=(11.4, 12.0, 3.9)), "sh_umbrella": dict(size=(7.0, 7.0, 7.7)), "sh_sign": dict(size=(4.3, 0.4, 5.8)),
    "sh_sign_trade": dict(size=(2.9, 0.4, 6.8), hand=True), "sh_sign_socks": dict(size=(2.9, 0.4, 6.8), hand=True), "sh_sign_cat": dict(size=(2.9, 0.4, 6.8), hand=True),
    "sh_door": dict(size=(5.0, 0.6, 9.0)), "sh_book_flat": dict(size=(4.7, 3.1, 0.5)), "sh_book_hand": dict(size=(2.1, 0.5, 1.5), hand=True), "sh_page": dict(size=(1.7, 0.05, 2.0), hand=True),
    "sh_cake": dict(size=(3.5, 3.5, 3.2)), "sh_flame": dict(size=(0.3, 0.3, 0.5)), "sh_match": dict(size=(0.3, 0.3, 2.2), hand=True), "sh_poof": dict(size=(6.0, 6.0, 5.4)),
    "sh_statue": dict(size=(3.4, 3.0, 8.8)), "sh_carpet": dict(size=(4.4, 9.0, 0.1)), "sh_shadow": dict(size=(4.4, 8.6, 0.02)), "sh_gifts": dict(size=(3.0, 1.8, 2.7)),
    # Builder Brothers Pizza: the brand for every pizza in every video (render/creatures_pizza.py)
    "bb_scooter": dict(size=(4.0, 6.4, 5.1)), "bb_box": dict(size=(2.5, 3.3, 2.8), hand=True),
    "bb_box_closed": dict(size=(2.56, 2.56, 0.45), hand=True),
    "mr_scissors": dict(size=(0.8, 0.3, 1.6), hand=True), "mr_cone": dict(size=(1.0, 1.0, 2.4), hand=True),
    "lk_pass_drawer": dict(size=(3.7, 2.6, 1.4)),                     # open drawer full of hall passes
    # table / floor props
    "lamp":         dict(size=(1.4, 1.4, 3.2)),
    "lamp_broken":  dict(size=(3.0, 2.4, 0.6)),
    "mud":          dict(size=(4.5, 3.5, 0.06)),
    "cookie_jar":   dict(size=(1.3, 1.3, 1.7)),
    "plates_broken": dict(size=(3.2, 2.6, 0.2)),
    "plate_stack":  dict(size=(1.6, 1.6, 0.7)),
    "pizza_box":    dict(size=(2.4, 2.4, 0.5), hand=True),          # held flat, like a tray
    "nest":         dict(size=(1.8, 1.8, 0.7)),
    "night_light":  dict(size=(0.5, 0.25, 0.7)),
    "homework_desk": dict(size=(2.2, 1.6, 0.2)),
    "console":      dict(size=(3.0, 1.6, 2.6)),
    "skateboard":   dict(size=(0.9, 2.8, 0.45)),
    "bike":         dict(size=(0.7, 4.6, 3.0)),
    "swing_set":    dict(size=(10.0, 4.0, 7.0)),
    "bleachers":    dict(size=(12.0, 6.0, 4.5)),
    "stairs":       dict(size=(5.0, 6.0, 3.0)),
    "remote_floor": dict(size=(0.4, 1.3, 0.18)),
    "tray":         dict(size=(1.8, 1.3, 0.55), hand=True),
    # cooties (2026-11-19)
    "marker":       dict(size=(0.5, 0.5, 2.7), hand=True),
    "pool_noodle":  dict(size=(0.64, 5.0, 0.64), hand=True, grip=(0.0, 0.0, -1.7)),
    "oven_mitt":    dict(size=(0.9, 0.7, 1.0), hand=True),
    "mailbag":      dict(size=(1.5, 0.6, 1.4), hand=True),
    "microphone":   dict(size=(1.2, 1.2, 4.9)),
    "megaphone":    dict(size=(1.3, 1.8, 1.4), hand=True, grip=(0.0, 0.0, -0.25)),
    "big_mirror":   dict(size=(2.7, 0.4, 4.9), hand=True),
    "pocket_mirror": dict(size=(1.0, 0.2, 1.3), hand=True),
    "water_bucket": dict(size=(1.7, 1.7, 1.9), hand=True),
    "peek_mirror":  dict(size=(1.3, 0.2, 1.8), hand=True),
    "mic_hand":     dict(size=(0.5, 0.5, 1.8), hand=True),
    "onion":        dict(size=(1.1, 1.1, 1.4)),
    "pepper_shaker": dict(size=(0.7, 0.7, 1.3)),
    "flower_pot":   dict(size=(1.6, 1.6, 2.4)),
    "water_fountain": dict(size=(1.8, 1.8, 4.2)),
    "big_screen":   dict(size=(16.8, 0.8, 11.3)),
    "old_film":     dict(size=(8.6, 2.0, 7.9)),
    "jar_dust":     dict(size=(0.95, 0.95, 1.45)),
    "jar_shelf":    dict(size=(7.0, 1.4, 7.0)),
    "film_reels":   dict(size=(4.0, 2.4, 2.0)),
    "drawings":     dict(size=(10.6, 0.6, 8.2)),
    "cake":         dict(size=(1.9, 1.9, 1.4), hand=True),          # held flat, like a tray
    "ice_cream":    dict(size=(0.7, 0.7, 1.85)),
    "glasses":      dict(size=(1.1, 0.1, 0.4), hand=True),
    "photo_wall":   dict(size=(11.0, 0.6, 8.1)),
    "car":          dict(size=(6.6, 9.2, 3.3)),
    "balloons":     dict(size=(2.4, 1.6, 7.6)),
    "soccer_ball":  dict(size=(1.3, 1.3, 1.3)),
    "cereal_bowl":  dict(size=(1.6, 1.6, 0.7)),
    "wedding_arch": dict(size=(8.0, 1.0, 7.8)),
    "rocking_chair": dict(size=(2.2, 2.8, 4.0)),
    "shelf_photo":  dict(size=(3.0, 0.9, 1.4)),
    "sandbox":      dict(size=(9.0, 8.4, 0.9)),
    "slide":        dict(size=(3.0, 11.0, 6.4)),
    "jungle_gym":   dict(size=(6.4, 3.4, 5.0)),
    "exam_bed":     dict(size=(2.7, 6.1, 3.2)),
    "medical_cabinet": dict(size=(4.1, 1.7, 5.2)),
    # the maze (2026-11-20)
    "maze_door":    dict(size=(7.4, 2.0, 36.0)),
    "maze_slab":    dict(size=(16.0, 3.0, 36.0)),
    "door_leaf":    dict(size=(3.6, 0.4, 5.6)),
    "statue_broken": dict(size=(4.4, 4.4, 8.4)),
    "puddle":       dict(size=(4.4, 4.4, 0.1)),
    "fallen_slab":  dict(size=(9.0, 7.0, 7.5)),
    "map_paper":    dict(size=(1.5, 0.05, 1.15), hand=True),
    "map_stack":    dict(size=(2.6, 2.0, 9.8)),
    "map_pile":     dict(size=(3.0, 2.0, 0.4)),
    "pizza_box_open": dict(size=(2.4, 2.4, 2.6), hand=True),
    "finish_ribbon": dict(size=(8.4, 0.6, 4.8)),
}
HAND = {k for k, v in PROPS.items() if v.get("hand")}

# Furniture tops per set: name -> (x0, y0, x1, y1, z). A prop "on" one gets z = top and x/y clamped inside.
SURFACES = {
    "dining_room": {"dining_table": (-10.0, -8.4, 10.0, -3.6, 3.05)},
    "bedroom": {"desk": (8.7, -0.5, 11.6, 5.3, 3.15), "bed": (-11.4, -8.0, -5.4, 2.0, 2.5)},
    "cafeteria": {"caf_table_l": (-26.0, 3.8, -17.0, 6.2, 3.1), "caf_table_r": (17.0, 3.8, 26.0, 6.2, 3.1)},
    "map_room": {"desk": (-4.0, -4.4, 4.0, -1.6, 3.1)},
    "sus_rooms": {"steel_table": (-3.0, -4.2, 3.0, 0.2, 3.08), "office_desk": (85.5, -5.2, 94.5, -1.2, 3.12),
                  "milo_desk": (266.5, -7.9, 273.5, -4.5, 3.1), "kitchen_table": (359.2, -5.0, 364.8, -1.0, 3.1)},
}


# Seats per set: name -> (x, y, yaw, h). yaw = the way the sitter faces (0 = toward the camera side +y).
SEATS = {
    "trade_rooms": {"throne": (-7.4, -5.0, 0.0, 2.8)},
    "dining_room": {"chair%d" % (i + 1): (x, -10.0, 0.0, 1.55) for i, x in enumerate((-8, -4, 0, 4, 8))},
    "park": {"bench%d" % (i + 1): (x, -4.6, 0.0, 1.45) for i, x in enumerate((-22.0, -6.0, 10.0, 34.0))},
    "school_front": {"bench": (30.0, 3.9, 0.0, 1.6)},
    "bedroom": {"bed": (-5.9, -3.0, -90.0, 2.5)},
    "bedtime_town": {"roof": (18.0, -15.6, 0.0, 17.4)},
    "lookup_town": {"roof": (18.0, -15.6, 0.0, 17.4)},
    "laugh_town": {"roof": (18.0, -15.6, 0.0, 17.4)},
    "laugh_town_open": {"roof": (18.0, -15.6, 0.0, 17.4)},
    "laugh_town_torn": {"roof": (18.0, -15.6, 0.0, 17.4)},
    "bedtime_rooms": {"couch": (70.0, 7.4, 180.0, 2.65), "milo_bed": (-4.9, -2.0, -90.0, 3.0),
                      "armchair": (80.0, 3.0, 180.0, 2.3)},
    "lo_house": {"milo": (198.0, -4.6, 0.0, 1.75), "empty": (202.0, -4.6, 0.0, 1.75),
                 "mom": (193.2, -1.2, -90.0, 1.75), "dad": (206.8, -1.2, 90.0, 1.75)},
    "mr_rooms": {"barber": (63.0, -2.6, 0.0, 2.05), "breakfast": (126.5, -1.9, 0.0, 1.5)},
    "map_room": {"chair": (0.0, -6.4, 0.0, 1.6)},
    "sus_rooms": {"m_chair": (3.6, -2.0, 62.0, 1.55), "d_chair": (-3.6, -2.0, -62.0, 1.55)},
    "theater": {"seat%d%d" % (r + 1, i + 1): (x, y, 0.0, 1.6 + rz)
                for r, (y, rz) in enumerate(((-2.0, 0.0), (-6.0, 1.2)))
                for i, x in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5))},
}
SWING_SEATS = ((-2.2, 0.0), (2.2, 0.0))       # seat offsets inside a swing_set prop; seat top 1.66


def seat(set_name, name, props=()):
    """-> dict(x, y, yaw, h) for a named seat in the set, or "swing1"/"swing2" on a swing_set prop in the beat."""
    import math
    if name.startswith("swing"):
        k = int(name[5:] or 1) - 1
        for p in props:
            if p.get("prop") == "swing_set":
                ox, oy = SWING_SEATS[k]
                c, s = math.cos(math.radians(p.get("yaw", 0))), math.sin(math.radians(p.get("yaw", 0)))
                x, y = p["pos"][0] + ox * c - oy * s, p["pos"][1] + ox * s + oy * c
                return dict(x=x, y=y, yaw=p.get("yaw", 0), h=1.66)
        raise ValueError("sit on %r: the beat has no swing_set prop" % name)
    x, y, yaw, h = SEATS[set_name][name]
    return dict(x=x, y=y, yaw=yaw, h=h)


def grip(name):
    """-> (loc, rot_deg) of a held item in the right arm's space (arm local -z runs shoulder -> fist, arm local +y
    = world up when the arm points forward)."""
    info = PROPS.get(name, {})
    sx, sy, sz = info.get("size", (0.5, 0.5, 0.5))
    loc = info.get("grip", (0.0, -sz * 0.5 + 0.25, -1.6 - max(0.0, sy / 2 - 0.35)))
    return loc, info.get("hold_rot", (-90.0, 0.0, 0.0))


def size(name):
    return PROPS[name]["size"]


def place_on(set_name, on, x=None, y=None):
    """-> (x, y, z) on top of furniture `on` in `set_name` (x/y default to its middle, clamped inside)."""
    x0, y0, x1, y1, z = SURFACES[set_name][on]
    x = (x0 + x1) / 2 if x is None else min(max(x, x0 + 0.5), x1 - 0.5)
    y = (y0 + y1) / 2 if y is None else min(max(y, y0 + 0.5), y1 - 0.5)
    return x, y, z
