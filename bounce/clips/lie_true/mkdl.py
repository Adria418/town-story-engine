"""EVERY LIE COMES TRUE plan generator: python mkdl.py bounce/clips/lie_true"""
import json
import os
import sys


def D(who, do, at, **k):
    return dict(who=who, do=do, at=at, **k)


def M(who, move, at, **k):
    return dict(who=who, do="move", move=move, at=at, **k)


def S(at, on, size="medium", az=0, height="chest", **k):
    k.setdefault("world_az", True)
    k.setdefault("lock", True)
    k.setdefault("amount", 0.10); k.setdefault("drift", 0.30); k.setdefault("decay", 0.96)
    return dict(at=at, on=on, size=size, az=az, height=height, **k)


B = []
TOWN, RMS, BATH = "lie_town", "lie_rooms", "mr_rooms"
DAY, NIGHT, ROOM = "lie_day", "lie_night", "lo_room"
F = lambda a, t, f: D(a, "face", t, face=f)
GB = lambda y: -16.4 - y            # where a reflection stands behind the bathroom mirror


def beat(text, place, do, held=None, **k):
    k.setdefault("life", [0, 0])
    k.setdefault("props", [])
    do = [D(r, "hold", 0, item=i) for r, its in (held or {}).items() for i in its] + list(do)
    B.append(dict(text=text, place=place, do=do, **k))


def box(name, x, y, z, w=6, d=3, h=6):
    return {"name": name, "pos": [x, y, z], "size": [w, d, h]}


def P(prop, x=0, y=0, z=0.0, yaw=0, sc=1.0, name=None, **k):
    d = {"prop": prop, "pos": [x, y, z], "yaw": yaw, "scale": sc}
    if name:
        d["name"] = name
    d.update(k)
    return d



SAD, MAD, SCARED = "sad", "angry", "worried"
CAR = lambda c, x, y, yaw=0, **k: P("lc_" + c, x, y, 0.08, yaw, 1.0, k.pop("name", c), **k)
at0 = lambda who, pose: D(who, "pose", 0, pose=pose, keep=True)
UP1 = {"rarm.swing": 172, "rarm.raise": -4, "larm.swing": 0}            # one hand holds the car
UP2 = {"arms.swing": (172, 172), "arms.raise": (-4, -4)}
walk = lambda who, x, y, at=0, **k: D(who, "walk", at, to=[x, y], **k)

# 1 HOOK: a boy says he can fly, and up he goes
beat("In this town, if you lie, it comes true.", {"jax": [76, 3.4, 0, 0], "milo": [80.6, 2.6, 20], "tess": [71.6, 2.4, -20]},
     [M("jax", "point_self", 0.0, face="happy"), D("jax", "fly", 0.45, h=4.6, dur=1.6), M("jax", "bird_flap", 0.5, face="joy" if 0 else "happy", until="w8+0.5"),
      F("milo", 0, "neutral"), F("milo", "w4", "shock"), M("milo", "watch_rocket", "w3", face="shock"), F("tess", 0, "happy"), F("tess", "w3", "shock"), M("tess", "jump_scared", "w4", face="shock")],
     set=TOWN, look=DAY, life=[3, 0], props=[P("lc_bub_fly", 73.4, 3.2, 5.6, 0, .92, "bubble", path=[[0, 73.4, 3.2, 0, 5.4], [0.45, 73.4, 3.2, 0, 5.4], [1.5, 73.6, 3.2, 0, 9.0], [2.05, 73.7, 3.2, 0, 10.2]])],
     sfx=[["whoosh", 0.0, 0.7], ["pop", 0.05, 0.5], ["sparkle", 0.5, 0.6], ["whoosh", 0.6, 0.7]],
     not_shown={"town": "downtown with the bank, bakery and toy shop", "lie": "his speech bubble: I can fly!", "true": "he really flies"},
     frames=[box("fly", 76, 3.0, 0.1, 10.6, 3, 13.6)], shots=[S(0, "prop:fly", "medium", 10, el=8, fov=50)])
# 2
beat("So I robbed the bank with one sentence.", {"milo": [76, -5.4, 0], "lady": [83.4, -2.6, 35]},
     [walk("milo", 76, 2.6, 0, until="w7+0.4"), F("milo", 0, "smug"), F("lady", 0, "shock"), M("lady", "hands_up_surrender", 0.1, face="shock")],
     set=TOWN, look=DAY, life=[0, 0], props=[P("lc_sack", yaw=0, sc=.8, name="sack1", **{"with": "milo", "off": [1.75, .15, 1.0], "bob": .12}), P("lc_sack", yaw=0, sc=.8, name="sack2", **{"with": "milo", "off": [-1.75, .15, 1.0], "bob": .12}), P("lc_goldpile", 70.2, -4.6, .15, 20, .8, "gold")],
     fx=[["coins", "w3", [76, -1, 3], {"n": 8}]] if 0 else [], sfx=[["door_open", 0.0, 0.7], ["coin", "w1", 0.5], ["coin", "w3", 0.6]],
     not_shown={"robbed": "two big sacks of money", "bank": "TOWN BANK behind him", "sentence": "next line"}, shots=[S(0, "milo", "wide", 8, el=3, fov=46, follow=True)])
# 3
beat("I walked in and said, \"All this money is mine.\"", {"milo": [-4.2, -1.8, -40], "holly": [9.0, -5.6, 0], "remy": [-9.4, -5.6, 0]},
     [walk("milo", -1.6, 1.6, 0, until="w3+0.1"), D("milo", "turn", "w4", yaw=-12), F("milo", 0, "neutral"), F("milo", "w4", "smug"), M("milo", "arms_wide_hug", "w5", face="smug"), M("milo", "point_self", "w9", face="smug"),
      F("holly", 0, "happy"), F("holly", "w6", "shock"), F("remy", 0, "happy"), F("remy", "w6", "shock")],
     set=RMS, look=ROOM, props=[P("lc_vault", -3.8, -7.4, 0, 0, 1.0, "vault")], sfx=[["door_open", 0.0, 0.6], ["ding", "w5", 0.4]],
     not_shown={"walked": "he struts in over the red carpet", "money": "the vault behind him"}, frames=[box("hallv", -1.0, -2.0, 0.1, 9.4, 6, 9.6)],
     shots=[S(0, "milo", "wide", -12, el=6, fov=52, follow=True), S("w5", "milo", "wide", -20, el=2, fov=46)])
# 4
beat("And the vault opened by itself.", {"milo": [4.6, -3.2, 110], "holly": [9.0, -5.6, 30], "remy": [-9.4, -5.6, -30]},
     [F("milo", 0, "neutral"), D("milo", "turn", "w3", yaw=30), F("milo", "w3", "grin"), M("milo", "rub_hands", "w4", face="grin"), F("holly", 0, "shock"), F("remy", 0, "shock"), M("holly", "hands_up_surrender", 0.4, face="shock"), M("remy", "cower", 0.5, face="shock")],
     set=RMS, look=ROOM, props=[P("lc_vault", -3.8, -7.4, 0, 0, 1.0, "vault", path=[[0, -3.8, -7.4, 0, 0], [0.12, -3.8, -7.4, 0, 0], [0.6, -3.8, -7.4, 34, 0], [1.25, -3.8, -7.4, 128, 0], [1.5, -3.8, -7.4, 134, 0]])],
     sfx=[["metal_heavy", 0.05, 0.9], ["metal", 0.5, 0.5], ["sparkle", 0.9, 0.7]], not_shown={"vault": "the round steel door", "itself": "nobody touches it"},
     frames=[box("v", 0.8, -6.0, 0.1, 13.4, 3, 10.6)], shots=[S(0, "prop:v", "medium", -4, el=4, fov=54)])
# 5
beat("You see, most people here are scared to lie.", {"grandpa": [53.6, -3.4, 8], "lily": [50.3, -2.0, 0], "tess": [47.2, -3.6, -8]},
     [F("grandpa", 0, SCARED), F("lily", 0, SCARED), F("tess", 0, SCARED), M("lily", "shake_tiny", 0.1, face=SCARED, until="w8"), M("grandpa", "snap_look_left", "w2", face=SCARED), M("tess", "shiver", "w3", face=SCARED, until="w8"),
      M("lily", "shake_no", "w7", face=SCARED), M("tess", "stop_hand", "w6", face=SCARED)],
     set=TOWN, look=DAY, life=[2, 0], sfx=[["uhoh", "w6", 0.4]], not_shown={"people": "three neighbours by the DON'T LIE! board", "lie": "the board", "scared": "they shiver"},
     frames=[box("bd", 50.2, -4.6, 0.1, 10.6, 3, 9.4)], shots=[S(0, "prop:bd", "medium", 6, el=3, fov=48, tilt="scary")])
# 6
beat("Dad once said he was too big to wash the dishes.", {"dad": [62.8, -2.4, 14], "mom": [57.0, -1.8, -34]},
     [M("dad", "wave_down_low", 0.0, face="happy"), F("dad", 0, "happy"), M("dad", "flex_both", "w5", face="grin"), F("mom", 0, MAD), M("mom", "finger_wag", 0.1, face=MAD, until="w5"), M("mom", "arms_crossed_tap", "w6", face=MAD)],
     set=RMS, look=ROOM, sfx=[["boing", "w5", 0.4], ["water", 0.0, 0.3]], not_shown={"dishes": "tall stacks by the sink", "big": "he flexes"},
     frames=[box("kit", 60.0, -3.4, 0.1, 10.6, 5, 9.4)], shots=[S(0, "prop:kit", "medium", 0, el=8, fov=48)])
# 7
beat("Now his head sticks out of the roof.", {"gdad": [-7, -21.2, 0], "mom": [-3.6, 0.4, 165], "milo": [-9.4, 0.8, 195]},
     [F("gdad", 0, SCARED), M("gdad", "look_left_right_fast", 0.2, face=SCARED), F("gdad", "w6", "sad"), M("mom", "wave_big_side", 0.1, face="happy"), F("milo", 0, "neutral"), M("milo", "look_up", 0.0, face="neutral")],
     set=TOWN, look=DAY, perch={"gdad": 15.9}, sfx=[["wood_break", 0.0, 0.7], ["boing", "w3", 0.6]], not_shown={"head": "Dad's giant head", "roof": "broken shingles round his neck"},
     frames=[box("rf", -7, -18, 13.0, 12, 4, 14), box("hs", -7, -14, 0.1, 17, 6, 27)], shots=[S(0, "prop:hs", "medium", 6, el=0, fov=50), S("w3", "prop:rf", "medium", 12, el=4, fov=44)])
# 8
beat("And there's only one way to undo a lie. Whoever told it has to tell the truth.", {"jax": [76, 3.4, 0], "tess": [71.4, 2.6, -30], "milo": [80.8, 2.4, 25]},
     [F("jax", 0, "scream" if 0 else "shock"), M("jax", "hover_scared", 0.0, face="shock", until="w8"), F("jax", "w9", SCARED), M("jax", "hands_up_surrender", "w9", face=SCARED), D("jax", "land", "w13", dur=.7), F("jax", "w15+0.2", "happy"), M("jax", "breathe_relief", "w15+0.3", face="happy"),
      F("milo", 0, "neutral"), M("milo", "look_up", 0.0, face="neutral", until="w12"), F("tess", 0, SCARED), M("tess", "come_here", "w1", face=SCARED, times=3), M("tess", "clap", "w15", face="happy")],
     set=TOWN, look=DAY, life=[0, 0], flying={"jax": 6.4}, props=[P("lc_bub_nofly", 72.0, 5.0, 9.2, 0, .92, "bubble", show="w9", hide="w13+0.1")],
     sfx=[["whoosh", 0.0, 0.4], ["pop", "w9", 0.6], ["whoosh", "w13", 0.6], ["thud", "w15", 0.5]], not_shown={"undo": "he comes back down", "truth": "his bubble: OK, I can't!", "lie": "still stuck in the sky"},
     frames=[box("fly", 76, 3.0, 0.1, 10.6, 3, 14.4)], shots=[S(0, "prop:fly", "medium", 10, el=8, fov=50), S("w9", "prop:fly", "medium", 4, el=9, fov=50)])
# 9
beat("But I never told the truth.", {"milo": [6.0, 5.4, -6]},
     [F("milo", 0, "smug"), M("milo", "shake_no", 0.1, face="smug"), M("milo", "hands_on_hips_tap", "w3", face="smug")],
     set=TOWN, look=DAY, props=[P("lc_moneypile", 8.4, 0.4, .15, 30, 1.0, "money"), P("lc_goldpile", 2.6, 1.6, .15, 14, 1.1, "gold"), P("lc_sack", 5.0, 1.8, .15, 10, 1.0, "sack")], sfx=[["coin", "w1", 0.5]],
     not_shown={"truth": "he shakes his head", "never": "the stolen money behind him"}, shots=[S(0, "milo", "medium", -8, el=4, fov=44)])
# 10
beat("I pointed at a red sports car. \"That's mine.\" The keys flew into my hand.", {"milo": [73.4, 13.6, -52], "dex": [79.6, 13.2, 52]},
     [M("milo", "point_right" if 0 else "point_up", 9.0) if 0 else D("milo", "pose", 0.0, pose={"rarm.swing": 88, "rarm.raise": -4}, face="smug", keep=True), F("milo", 0, "smug"), F("dex", 0, "happy"), M("dex", "pat_shoulder", 0.0, face="happy"), F("dex", "w6", "shock"), M("dex", "pull_back", "w9", face="shock"),
      D("milo", "pose", "w9", pose={"rarm.swing": 120, "rarm.raise": 6}, keep=True), F("milo", "w12", "grin"), M("milo", "fist_pump", "w12+0.35", face="grin", times=1)],
     set=TOWN, look=DAY, life=[2, 0], props=[CAR("sports", 76.4, 6.8, 66), P("lc_key", 78.4, 14.6, 2.4, 0, .75, "keys", show="w8", hide="w12+0.35", path=[[0, 78.4, 14.6, 0, 2.4], ["w9", 78.4, 14.6, 0, 2.8], ["w10", 76.8, 15.0, 200, 5.6], ["w11", 75.8, 15.0, 420, 5.6], ["w12", 74.6, 14.5, 640, 4.6], ["w12+0.4", 74.6, 14.5, 640, 4.6]])],
     sfx=[["ding", "w6", 0.5], ["lk_keys" if 0 else "keys", "w8", 0.7], ["whoosh", "w9", 0.6], ["sparkle", "w12", 0.5]], not_shown={"sports": "the shiny red car", "flew": "the keys fly across", "pointed": "arm straight out", "hand": "he catches them"},
     frames=[box("sc", 75.4, 12.0, 0.1, 14.6, 6, 8.8)], shots=[S(0, "prop:sc", "medium", 0, el=7, fov=50), S("w7", "prop:sc", "medium", 6, el=4, fov=50), S("w11", "milo", "medium", -8, el=1, fov=46)])
# 11
beat("I took the pizza scooter.", {"milo": [28, 21.5, 0], "pw": [32.6, 28.6, 120], "rosa": [22.0, 31.2, 200]},
     [D("milo", "ride", 0.0, to=[8.0, 18.5], prop="bb_scooter", until="end") if 0 else D("milo", "ride", 0.0, to=[10.0, 18.5], prop="bb_scooter"), F("milo", 0, "grin"), D("pw", "run", 0.1, to=[18.0, 24.6]), F("pw", 0, "shock"), M("rosa", "stop_hand", 0.1, face="shock"), F("rosa", 0, "shock")],
     set=TOWN, look="lie_day_b", sfx=[["scooter", 0.0, 0.5], ["whoosh", 0.1, 0.6]], not_shown={"pizza": "the Builder Brothers shop and scooter"},
     shots=[S(0, "milo", "wide", 148, el=4, fov=50, follow=True)])
# 12
beat("I took the ice cream truck.", {"milo": [100, 12.0, 0], "kai": [92.6, 6.0, 0]},
     [D("milo", "ride", 0.0, to=[82.0, 13.4], prop="lc_truck", seat=[0, 1.4, 7.2], name="truck"), F("milo", 0, "joy"), M("milo", "sway_boat", 0.0, face="joy", until="w5"), D("milo", "pose", 0.05, pose={"arms.raise": (70, 70)}, keep=True), F("kai", 0, "shock"), M("kai", "watch_tennis", 0.1, face="shock")],
     set=TOWN, look=DAY, life=[2, 0], sfx=[["bell", 0.0, 0.5], ["whoosh", 0.2, 0.6]], not_shown={"ice": "the truck with the giant cone", "took": "he surfs on its roof"},
     shots=[S(0, "milo", "wide", 22, el=2, fov=56, follow=True)])
# 13
beat("I even took the mayor's car, with the mayor still in it.", {"milo": [90, 14.0, 0], "mayor": [96, 17.0, 0]},
     [D("milo", "drive", 0.0, riders=["mayor"], to=[70.0, 14.6], prop="lc_mayorcar", name="mayorcar"), F("milo", 0, "grin"), F("mayor", 0, "shock"), M("milo", "nod_music", "w1", face="grin"), M("mayor", "hands_up_surrender", "w6", face="shock"), F("mayor", "w6", "shock")],
     set=TOWN, look=DAY, life=[2, 0], sfx=[["car_pass", 0.0, 0.5], ["honk", "w4", 0.4]], not_shown={"mayor's": "his black car with flags", "mayor": "in the back seat, arms up"},
     shots=[S(0, "milo", "wide", 40, el=8, fov=46, follow=True), S("w6", "mayor", "medium", 52, el=6, fov=46, follow=True)])
# 14
beat("The police chased me. So I said, \"You can't catch me.\" And their shoes stuck to the road.", {"milo": [96, 13.0, 90], "cop": [102.4, 11.4, 90], "cop2": [104.6, 15.0, 90]},
     [D("milo", "run", 0.0, to=[75.0, 13.0], until="w8"), F("milo", 0, "shock"), F("milo", "w4", "smug"), D("milo", "turn", "w8+0.1", yaw=-28), M("milo", "laugh_bend_over", "w11", face="joy"),
      D("cop", "run", 0.0, to=[81.8, 11.0], until="w8"), D("cop2", "run", 0.0, to=[83.6, 15.6], until="w8"), F("cop", 0, MAD), F("cop2", 0, MAD), D("cop", "turn", "w8+0.1", yaw=40), D("cop2", "turn", "w8+0.1", yaw=34),
      M("cop", "foot_stuck_gum", "w9", face="shock", until="w16"), M("cop2", "foot_stuck_gum", "w10", face="shock", until="w16"), F("cop", "w9", "shock"), F("cop2", "w9", "shock")],
     set=TOWN, look=DAY, life=[0, 0], props=[CAR("car_yellow", 95.0, 7.9, 90), CAR("car_white", 107.0, 7.9, 90), P("lc_gum", 81.8, 11.0, .08, 0, 1.15, "gum", show="w9"), P("lc_gum", 83.6, 15.6, .08, 60, 1.15, "gum2", show="w9")],
     sfx=[["footsteps_run", 0.0, 0.5], ["whoosh", "w1", 0.4], ["squelch", "w9", 0.8], ["squelch", "w12", 0.7], ["boing", "w14", 0.5]], not_shown={"road": "the main street", "police": "two officers", "shoes": "pink gum on their shoes", "catch": "he runs ahead"},
     frames=[box("gumf", 82.2, 13.0, 0.0, 7.4, 6, 6.4)], shots=[S(0, "milo", "wide", 62, el=5, fov=52, follow=True), S("w9", "prop:gumf", "medium", 34, el=6, fov=46), S("w13", "prop:gumf", "medium", 22, el=3, fov=50)])
# 15
beat("By Friday, I had every car in town. And everybody else had to walk.", {"milo": [0, 8.6, 0], "gdad": [-7, -21.2, 0], "teacher": [80.5, 3.0, 90], "grandma": [84.6, 2.0, 90], "gary": [88.6, 3.4, 90]},
     [M("milo", "superhero", 0.0, face="smug"), F("milo", 0, "smug"), M("milo", "arms_wide_hug", "w4", face="grin")] + [walk(w, x, y, 0) for w, x, y in (("teacher", 72.5, 3.0), ("grandma", 77.4, 2.0), ("gary", 80.6, 3.4))] + [F(w, 0, "sad") for w in ("teacher", "grandma", "gary")] + [F("gary", "w9", MAD), F("gdad", 0, "sad")],
     set=TOWN, look=DAY, perch={"milo": 3.5, "gdad": 15.9}, props=[CAR("sports", 0, 9.4, 0), CAR("car_blue", -8.6, 4.4, 14), CAR("car_yellow", 8.6, 4.8, -14), CAR("truck", -8.4, -8.0, 8), CAR("mayorcar", 8.8, -8.2, -8), CAR("car_green", -15.8, 9.4, 24), CAR("car_purple", 15.8, 9.4, -24), P("bb_scooter", 5.0, 13.4, .08, -28, 1.0, "scooter")],
     sfx=[["honk", "w1", 0.5], ["sparkle", "w3", 0.4], ["footsteps", "w8", 0.4]], not_shown={"friday": "his street is full of cars", "car": "blue, yellow, green, purple, truck, scooter", "walk": "tired neighbours on foot"},
     frames=[box("cars", 0, 6.0, 0.1, 19, 10, 10.4), box("walkers", 76.4, 2.8, 0.0, 11.4, 4, 8.0)], shots=[S(0, "prop:cars", "medium", 6, el=9, fov=50), S("w7", "prop:walkers", "medium", 40, el=5, fov=48)])
# 16
beat("The baker lost his shop. The kids lost their bikes.", {"baker": [58.2, -6.0, 6], "lily": [97.6, -3.6, 14], "theo": [92.8, -3.2, -14]},
     [F("baker", 0, "cry"), M("baker", "shake_disappointed", 0.0, face="cry"), M("baker", "wipe_tears", "w3", face="cry"), F("lily", 0, "cry"), F("theo", 0, "cry"), M("lily", "cry_bend", "w4", face="cry", until="w10"), M("theo", "come_here", "w5", face="cry", until="w9")],
     set=TOWN, look=DAY, props=[P("lc_closed", 55.2, -12.2, 2.9, 0, 1.0, "closed"), P("lc_wanted", 51.4, -8.6, .1, 0, .8, "wanted"), P("bike", 97.6, .4, .1, 90, 1.0, "bikes", path=[[0, 97.6, .4, 90, .1], ["w5", 97.6, .4, 90, .1], ["w10", 87.6, 2.4, 80, .1]]), P("bike", 101.6, 1.6, .1, 90, 1.0, "bikes2", path=[[0, 101.6, 1.6, 90, .1], ["w5", 101.6, 1.6, 90, .1], ["w10", 90.6, 3.8, 84, .1]])],
     sfx=[["door_close", 0.05, 0.7], ["bell", "w5", 0.4], ["whoosh", "w6", 0.4]], not_shown={"shop": "his bakery is boarded shut", "bikes": "they roll away by themselves"},
     frames=[box("bk", 57.0, -8.4, 0.1, 9.4, 4, 8.8), box("kd", 95.0, -1.0, 0.0, 9.6, 5, 7.8)], shots=[S(0, "prop:bk", "medium", 6, el=2, fov=48), S("w5", "prop:kd", "medium", -8, el=5, fov=50)])
# 17
beat("And nobody waved at me anymore.", {"milo": [75.6, 5.0, 0], "tess": [71.0, 1.2, 150], "gary": [80.2, 0.8, 205], "teacher": [76.6, -2.6, 180]},
     [M("milo", "wave_big_side", 0.0, face="grin", until="w3"), F("milo", 0, "grin"), F("milo", "w4", "sad"), M("milo", "droop_flower", "w4", face="sad"), walk("tess", 67.6, -3.6, 0.1), walk("gary", 83.6, -4.4, 0.1), walk("teacher", 77.0, -8.0, 0.1)],
     set=TOWN, look=DAY, sfx=[["footsteps", 0.2, 0.4]], not_shown={"nobody": "they all turn their backs", "waved": "only Milo waves"}, frames=[box("nw", 75.6, 3.0, 0.0, 9.4, 4, 7.6)], shots=[S(0, "prop:nw", "medium", 4, el=5, fov=50), S("w4", "milo", "medium", 0, el=1, fov=44)])
# 18
beat("I told myself I didn't care. And just like that, I didn't.", {"milo": [-0.4, -5.4, 180], "rmilo": [-0.4, GB(-5.4), 0]},
     [F("rmilo", 0, "teary"), M("rmilo", "hold_back_tears", 0.0, face="teary", until="w5"), M("milo", "hold_back_tears", 0.0, mirror=True, face="teary", until="w5"), F("rmilo", "w8", "neutral"), F("milo", "w8", "neutral"), D("milo", "hide", "w6"), M("rmilo", "tilt_snap", "w9", face="blank"), F("rmilo", "w10", "blank")],
     set=BATH, look="lie_bath", sfx=[["drip", 0.4, 0.4], ["boom", "w9", 0.6]], not_shown={"myself": "he talks to himself in the mirror", "care": "his sad face switches off", "that": "his face goes blank"},
     frames=[box("mir", 0.2, -9.6, 0.6, 7.0, 3, 8.0), box("mirc", -0.4, -11.0, 1.4, 4.4, 2, 5.0)], shots=[S(0, "prop:mir", "medium", 34, el=4, fov=48), S("w6", "prop:mirc", "medium", 16, el=3, fov=42, tilt="scary")])

# ------------------------------------------------------------------ last night: the square between Milo's house and the town hall
CROWD = {"baker": [-4.4, 21.4, 180], "teacher": [4.2, 21.8, 180], "ben": [0.4, 20.2, 180], "grandma": [-8.0, 23.4, 184], "gary": [8.0, 23.2, 176], "mayor": [-2.0, 25.2, 180], "rosa": [2.4, 25.6, 180], "pw": [6.0, 26.4, 180], "cop": [-6.2, 26.6, 180], "dex": [10.8, 26.4, 172], "lily": [-10.8, 26.2, 188]}
MADF = lambda *skip: [F(w, 0, MAD) for w in CROWD if w not in skip]
LAMPS = [P("lantern_bright", x, y, .1, 0, 1.2, "lamp%d" % i) for i, (x, y) in enumerate(((-9.6, 18.6), (9.6, 18.8), (-12.4, 9.0), (12.4, 9.0)))]
FOG = [["mist", 0.0, [0, 18, 1.0], {"n": 10, "spread": 16}]] if 0 else []
N = dict(set=TOWN, look=NIGHT)
MX, MY = 0.0, 6.0                                                        # where Milo stands in the end
up = lambda z=6.1, x=MX, y=MY, **k: P("lc_sports", x, y, z, 0, 1.0, "redcar", **k)
CRK = lambda **k: P("lc_crack", MX, MY, .1, 20, 1.0, "crack", **k)
# 19
beat("Then last night, the whole town came to my house. The baker. The teacher. Even my best friend.", dict({w: [v[0], v[1] + 1.5, v[2]] for w, v in CROWD.items()}, milo=[MX, -2.0, 0]),
     [walk(w, v[0], v[1], 0, until="w8") for w, v in CROWD.items()] + MADF() + [F("milo", 0, "neutral"), M("baker", "arms_crossed_tap", "w9+0.1", face=MAD), M("teacher", "hands_on_hips_tap", "w11", face=MAD), F("ben", "w13", "sad"), M("ben", "shake_disappointed", "w14", face="sad")],
     props=LAMPS, sfx=[["footsteps", 0.0, 0.6], ["footsteps", 0.9, 0.6], ["crowd_murmur", 0.0, 0.5]], not_shown={"night": "moon, lamps and fog", "town": "eleven neighbours with lanterns", "house": "Milo's house behind him", "friend": "Theo"},
     frames=[box("all", 0, 21, 0.1, 15.5, 6, 9.4)], shots=[S(0, "prop:all", "medium", 172, el=5, fov=52, tilt="scary"), S("w9", "baker", "medium", 188, el=1, fov=44), S("w11", "teacher", "medium", 172, el=1, fov=44), S("w13", "ben", "medium", 180, el=0, fov=44)], **N)
# 20
beat("\"Give it back, Milo!\" they yelled. \"We've had enough!\"", dict(CROWD, milo=[MX, 1.0, 0]),
     MADF() + [M(w, m, t, face=MAD) for w, m, t in (("baker", "jump_fist_up", 0.0), ("ben", "point_two_hands", 0.05), ("teacher", "finger_wag", 0.1), ("gary", "jump_angry", 0.2), ("grandma", "stomp_fast", 0.1), ("mayor", "fist_pump", 0.3), ("rosa", "jump_fist_up", "w6"), ("pw", "fist_pump", "w6"), ("dex", "jump_angry", "w6"), ("cop", "stop_hand", "w6"))] + [F("milo", 0, MAD), M("milo", "shake_no", "w6", face=MAD)],
     props=LAMPS, sfx=[["crowd_angry", 0.0, 0.7]], not_shown={"give": "they point at the stolen cars", "yelled": "fists in the air", "enough": "Milo says no"}, frames=[box("all", 0, 21.6, 0.1, 13.6, 6, 8.8)],
     shots=[S(0, "prop:all", "medium", 186, el=3, fov=50), S("w6", "milo", "medium", 6, el=1, fov=46)], **N)
# 21
beat("So I told one more lie. \"I'm the strongest person in the world.\"", {"milo": [MX, MY, 0]},
     [F("milo", 0, "smug"), M("milo", "neck" if 0 else "tilt_neck_crack", 0.0, face="smug"), M("milo", "power_up", "w6", face="evil"), F("milo", "w6", "evil")],
     props=[CAR("sports", 6.8, 5.6, -10), CAR("car_blue", -12.4, 8.6, 14), CAR("truck", -15.6, -9.0, 10)], sfx=[["rise", "w5", 0.7], ["boom", "w8", 0.6]], not_shown={"lie": "his evil smile", "strongest": "he powers up", "world": "last word"},
     shots=[S(0, "milo", "medium", 10, el=0, fov=46), S("w6", "milo", "wide", -8, el=-4, fov=52, tilt="scary")], **N)
# 22
beat("The ground cracked. And I picked up a car with one hand.", {"milo": [MX, MY, 0]},
     [F("milo", 0, "evil"), M("milo", "stomp_giant", -0.25, face="evil", times=1), D("milo", "pose", "w4", pose={"rarm.swing": 60, "rarm.raise": 26}, keep=True), D("milo", "pose", "w6", pose=UP1, keep=True), F("milo", "w8", "evil")],
     props=[CRK(path=[[0, MX, MY, 20, .1, 0, .15], [0.1, MX, MY, 20, .1, 0, .2], [0.5, MX, MY, 20, .1, 0, 1.0]]), up(.1, 5.4, MY, path=[[0, 5.8, MY - .4, 0, .1], ["w5", 5.8, MY - .4, 0, .1], ["w7", 3.6, MY, 0, 4.4], ["w9", MX + .3, MY, 0, 6.1]]), CAR("car_blue", -12.4, 8.6, 14), CAR("truck", -15.6, -9.0, 10)],
     fx=[["dust", 0.1, [MX, MY, .3], {"n": 14, "spread": 4}]], sfx=[["boom", 0.05, 1.0], ["rocks" if 0 else "thud", 0.2, 0.9], ["metal_heavy", "w6", 0.8], ["whoosh", "w7", 0.7]], not_shown={"ground": "cracks shoot out from his feet", "hand": "one hand, straight up"},
     frames=[box("lift", 1.6, MY, 0.0, 10.8, 5, 11.0)], shots=[S(0, "milo", "wide", 8, el=16, fov=52), S("w3", "prop:lift", "medium", 14, el=1, fov=52)], **N)
# 23
beat("Everybody ran. I lifted it over my head. And I aimed it right at the town hall.", dict({w: list(v) for w, v in CROWD.items() if w not in ("lily", "dex")}, milo=[MX, MY, 0]),
     [D(w, "run", 0.0, to=[v[0] * 2.3, v[1] + 9.0], until="w6") for i, (w, v) in enumerate(CROWD.items()) if w not in ("lily", "dex")] + [F(w, 0, "shock") for w in CROWD if w not in ("lily", "dex")] + [F("milo", 0, "evil"), at0("milo", UP1), D("milo", "pose", "w3", pose=UP2, keep=True), M("milo", "shake_rage", 9) if 0 else F("milo", "w9", "furious")],
     props=[CRK(), up(show="w2", path=[[0, MX, MY, 0, 6.1], ["w3", MX, MY, 0, 5.6], ["w6", MX, MY, 0, 6.3], ["w10", MX, MY, 0, 6.3], ["w12", MX, MY - .9, 0, 6.3, -14]]), CAR("car_blue", -12.4, 8.6, 14), CAR("truck", -15.6, -9.0, 10)],
     sfx=[["footsteps_run", 0.0, 0.7], ["scream_crowd", 0.0, 0.5], ["metal", "w3", 0.6], ["rise", "w9", 0.6]], not_shown={"everybody": "the neighbours scatter", "aimed": "the car points at the hall", "hall": "TOWN HALL with its clock"},
     frames=[box("ovh", MX, MY, 0.0, 8.0, 6, 11.0), box("aim", 0, 7, 0.2, 7, 6, 11.4), box("run", 0, 24, 0.0, 14, 6, 9.4)], shots=[S(0, "prop:run", "medium", 184, el=6, fov=54), S("w2", "prop:ovh", "medium", 14, el=0, fov=52), S("w8", "prop:aim", "medium", 172, el=20, fov=66, tilt="scary")], **N)
# 24 Mom
C2 = {"baker": [-6.6, 24.4, 180], "teacher": [6.4, 24.6, 180], "ben": [-3.6, 25.6, 180], "gary": [9.4, 25.8, 176], "grandma": [-9.8, 25.4, 184], "mayor": [3.6, 26.8, 180], "rosa": [0.2, 27.6, 180], "cop": [-7.4, 28.0, 180]}
QT = lambda f=SCARED: [F(w, 0, f) for w in C2]
HELD = [CRK(), up(6.3), CAR("car_blue", -12.4, 8.6, 14), CAR("truck", -15.6, -9.0, 10)]
beat("\"Milo, stop!\" It was my mom. She pushed through the crowd. She was crying.", dict(C2, mom=[0, 27.0, 180], milo=[MX, MY, 0]),
     QT("shock") + [F("mom", 0, "cry"), D("mom", "run", "w1", to=[0, 15.4], until="w10"), D("ben", "slide" if 0 else "turn", "w5", yaw=230), D("teacher", "turn", "w5", yaw=130), F("milo", 0, "furious"), at0("milo", UP2), F("milo", "w3", "shock"), M("mom", "hold_back_tears", "w11", face="cry")],
     props=HELD, sfx=[["footsteps_run", "w2", 0.6]], not_shown={"stop": "she runs with her arms out", "crowd": "they step aside", "crying": "tears"},
     frames=[box("mm", 0, 21, 0.1, 10, 5, 8.6), box("ovh", MX, MY, 0.0, 8.0, 6, 11.0)], shots=[S(0, "prop:ovh", "medium", 10, el=0, fov=50), S("w2", "mom", "wide", 210, el=4, fov=48, follow=True), S("w10", "mom", "close", 210, el=0, fov=44)], **N)
MOM = [0.6, 14.6, 180]
# 25
beat("\"I told a lie once too,\" she said. I didn't put the car down.", dict(C2, mom=MOM, milo=[MX, MY, 0]),
     QT() + [F("mom", 0, "cry"), M("mom", "hands_behind_back" if 0 else "sigh_annoyed", 9) if 0 else M("mom", "wipe_tears", 0.1, face="cry"), F("milo", 0, MAD), at0("milo", UP2), M("milo", "shake_no", "w8", face=MAD) if 0 else D("milo", "look", "w9", turn=-14)],
     props=HELD, sfx=[], not_shown={"lie": "Mom, in tears", "down": "the car stays up"}, frames=[box("ovh", MX, MY, 0.0, 8.0, 6, 11.0)], shots=[S(0, "mom", "medium", 146, el=1, fov=42), S("w8", "prop:ovh", "medium", -10, el=0, fov=50)], **N)
# 26
beat("\"I was all alone. The house was so quiet.\" My arms started to shake.", dict(C2, mom=MOM, milo=[MX, MY, 0]),
     QT("sad") + [F("mom", 0, "cry"), M("mom", "hug_self", 0.0, face="cry", until="w8"), F("milo", 0, SCARED), at0("milo", UP2), F("milo", "w9", "teary")],
     props=[CRK(), up(path=[[0, MX, MY, 0, 6.3], ["w9", MX, MY, 0, 6.3]] + [["w9+%.2f" % (.08 * k), MX + (.13 if k % 2 else -.13), MY, (1.6 if k % 2 else -1.6), 6.24 if k % 2 else 6.36] for k in range(1, 16)]), CAR("car_blue", -12.4, 8.6, 14), CAR("truck", -15.6, -9.0, 10)],
     sfx=[["wind", 0.0, 0.4], ["metal", "w10", 0.5], ["metal", "w12", 0.5]], not_shown={"alone": "she hugs herself", "house": "behind Milo", "shake": "the car wobbles"},
     frames=[box("ovh", MX, MY, 0.0, 7.6, 6, 10.4)], shots=[S(0, "mom", "medium", 212, el=0, fov=42), S("w9", "prop:ovh", "medium", 8, el=0, fov=48)], **N)
# 27
beat("\"So I told everyone I had a son.\" The car slipped out of my hands.", dict(C2, mom=MOM, milo=[MX, MY, 0]),
     QT("shock") + [F("mom", 0, "cry"), M("mom", "reach" if 0 else "hold_back_tears", 0.0, face="cry"), F("milo", 0, "teary"), at0("milo", UP2), F("milo", "w5", "shock"), D("milo", "pose", "w9", pose={"arms.swing": (70, 70), "arms.raise": (10, 10)}, keep=True), D("milo", "pose", "w12", pose={"arms.swing": (0, 0), "arms.raise": (0, 0)}, keep=True)],
     props=[CRK(), up(path=[[0, MX, MY, 0, 6.3], ["w8", MX, MY, 0, 6.3], ["w9", MX - 1.4, MY - .8, 8, 6.0, -10], ["w10+0.1", MX - 6.8, MY - 2.0, 16, 1.0, -8], ["w10+0.25", MX - 7.0, MY - 2.0, 16, .3, 4], ["w11", MX - 7.1, MY - 2.0, 16, .1, 0], ["w13", MX - 7.1, MY - 2.0, 16, .1, 0]]), CAR("truck", -15.6, -9.0, 10)],
     fx=[["dust", "w10+0.15", [MX - 7.0, MY - 2.0, .3], {"n": 14, "spread": 4}]], sfx=[["whoosh", "w9", 0.6], ["metal_heavy", "w10+0.1", 1.0], ["boom", "w10+0.1", 0.8]], not_shown={"hands": "his empty hands", "son": "Milo's face", "slipped": "the car crashes behind him"},
     frames=[box("drop", MX - 2.2, MY, 0.0, 10.8, 6, 10.4)], shots=[S(0, "mom", "close", 146, el=0, fov=42), S("w5", "milo", "medium", 34, el=0, fov=46), S("w8", "prop:drop", "medium", 22, el=0, fov=52)], **N)
WRECK = [CRK(), P("lc_sports", MX - 7.1, MY - 2.0, .1, 16, 1.0, "redcar"), CAR("truck", -15.6, -9.0, 10)]
# 28
beat("I looked down. I could see the street right through my fingers.", dict(C2, mom=MOM, milo=[MX, MY, 0]),
     QT("shock") + [F("milo", 0, "shock"), D("milo", "pose", 0.1, pose={"arms.swing": (74, 74), "arms.raise": (-2, -2), "head.nod": 7}, keep=True), D("milo", "fade_arms", "w3", to=.62, dur=1.2), F("milo", "w7", "terror"), F("mom", 0, "cry")],
     props=WRECK, sfx=[["shimmer", "w3", 0.6], ["heartbeat", "w5", 0.6], ["heartbeat", "w9", 0.6]], not_shown={"street": "it shows through his arms", "fingers": "see-through hands"},
     shots=[S(0, "milo", "medium", 32, el=0, fov=46), S("w3", "milo", "medium", 30, el=6, fov=40)], **N)
# 29
beat("My shoes were gone. Then my arms.", dict(C2, mom=MOM, milo=[MX, MY, 0]),
     QT("shock") + [F("milo", 0, "terror"), D("milo", "fade_legs", 0.0, to=1, dur=.8), D("milo", "fade_arms", "w4", to=1, dur=.7), D("milo", "look", 0.0, nod=6), at0("milo", {"arms.swing": (40, 40), "arms.raise": (14, 14)}), F("mom", 0, "cry")],
     arms_faded={"milo": .62}, props=WRECK, sfx=[["shimmer", 0.0, 0.7], ["shimmer", "w4", 0.7]], not_shown={"shoes": "his legs fade away", "arms": "his arms fade away"}, shots=[S(0, "milo", "medium", 32, el=1, fov=50)], **N)
# 30
beat("Mom reached out to hold me. And her hands went right through.", dict(C2, mom=[0.2, 11.4, 180], milo=[MX, MY, 0]),
     QT("cry") + [F("mom", 0, "cry"), walk("mom", 0.1, 8.5, 0, until="w4"), D("mom", "pose", "w2", pose={"arms.swing": (84, 84), "arms.raise": (-6, -6)}, keep=True), D("mom", "pose", "w8", pose={"arms.swing": (62, 62), "arms.raise": (-16, -16)}, keep=True), F("mom", "w9", "cry"), F("milo", 0, "cry"), D("milo", "fade", "w6", to=.22, dur=1.0)],
     arms_faded={"milo": 1}, legs_faded={"milo": 1}, props=WRECK[:1], contacts=[["mom", "milo", 0, "end"]], sfx=[["cloth", "w2", 0.4], ["shimmer", "w8", 0.8]], not_shown={"hands": "her arms pass through him", "hold": "she tries to hug him"},
     frames=[box("hug", 0.1, 7.3, 0.6, 6.4, 5, 6.6)], shots=[S(0, "prop:hug", "medium", 72, el=2, fov=46), S("w6", "prop:hug", "medium", 58, el=3, fov=42)], **N)
# 31
beat("\"I'm sorry,\" I said. And for the first time, I wasn't lying.", dict(C2, mom=[5.4, 11.6, 200], milo=[MX, MY, 0]),
     QT("cry") + [F("milo", 0, "cry"), M("milo", "ashamed", 0.0, face="cry", times=1) if 0 else D("milo", "look", 0.0, nod=4), D("milo", "look", "w4", nod=0), F("milo", "w4", "teary"), D("milo", "fade", "w5", to=.42, dur=1.6), F("mom", 0, "cry")],
     arms_faded={"milo": 1}, legs_faded={"milo": 1}, faded={"milo": .22}, props=WRECK, sfx=[["wind", 0.0, 0.4]], not_shown={"sorry": "his real, sad face", "lying": "no trick this time"}, shots=[S(0, "milo", "close", 7, el=0, fov=42)], **N)
# 32
HATZ = 4.74
beat("Nobody yelled. Nobody moved.", dict(C2, mom=[1.2, 11.4, 180], milo2=[MX, MY, 0]),
     QT("cry") + [F("mom", 0, "cry"), F("milo2", 0, "sad"), D("milo2", "fade", 0.0, to=1, dur=1.5)],
     arms_faded={"milo2": 1}, legs_faded={"milo2": 1}, faded={"milo2": .5}, props=WRECK + [P("lc_hat", MX, MY, HATZ, 0, 1.0, "hat"), P("lc_propeller", MX, MY, HATZ, 0, 1.0, "prop")], sfx=[["wind", 0.0, 0.5], ["shimmer", 0.3, 0.6]], not_shown={"nobody": "the whole town stands still"},
     frames=[box("still", 0, 16, 0.1, 11.4, 8, 8.8), box("last", 0, 9, 0.0, 9, 6, 7.4)], shots=[S(0, "prop:still", "medium", 188, el=5, fov=48)] , **N)
# 33 the hat
SPIN = [["w5", MX, MY, 0, .12]]
_t, _a, _v = 0.0, 0.0, 820.0
while _v > 8:                                                           # the propeller turns slower and slower, then stops
    _t += .06; _a += _v * .06; _v -= 18.0
    SPIN.append(["w6+%.2f" % (_t - .35), MX, MY, round(_a, 1), .12])
beat("And my hat hit the ground.", dict(C2, mom=[1.4, 11.2, 180]),
     QT("cry") + [F("mom", 0, "cry"), M("mom", "cower" if 0 else "cry_head", 0.0, face="cry"), D("mom", "look", "w3", nod=20)],
     props=WRECK + [P("lc_hat", MX, MY, HATZ, 0, 1.0, "hat", path=[[0, MX, MY, 0, HATZ], [0.12, MX, MY, 0, HATZ], ["w5-0.05", MX, MY, 0, .12], ["w5+0.1", MX, MY, 0, .42], ["w5+0.24", MX, MY, 0, .12]]),
                    P("lc_propeller", MX, MY, HATZ, 0, 1.0, "prop", path=[[0, MX, MY, -700, HATZ], [0.12, MX, MY, -640, HATZ], ["w5-0.05", MX, MY, -260, .12], ["w5+0.1", MX, MY, -130, .42], ["w5+0.24", MX, MY, 0, .12]] + SPIN[1:])],
     sfx=[["thud", "w5-0.05", 0.7], ["wind", 0.0, 0.5]], not_shown={"ground": "cracked street", "hat": "his propeller hat"},
     frames=[box("fall", MX, MY + 1, 0.0, 4.6, 3, 6.0), box("hatf", MX, MY, 0.0, 2.6, 2.4, 1.5)], shots=[S(0, "prop:fall", "medium", 190, el=7, fov=46), S("w5-0.12", "prop:hatf", "medium", 194, el=34, fov=36)], **N)

CAST = {"milo": "noob", "rmilo": "noob", "milo2": "noob_nohat", "gdad": "dad_giant", "pw": "pizza_worker", "rosa": "rosa_pizza", "cop": "officer", "cop2": "officer", "ben": "theo"}
# fuller scenes (user, 2026-12-30): neighbours in the background by day, a second row with hand painted signs at night
BACK = {"kai": [-9.4, 31.2, 180], "nora": [-5.4, 31.5, 180], "remy": [-1.6, 31.4, 180], "grandpa": [2.2, 31.5, 180], "tess": [6.0, 31.4, 180], "jax": [9.8, 31.2, 180]}
SIGNS = {"kai": "lc_prot_cars", "nora": "lc_prot_lies", "tess": "lc_prot_give", "jax": "lc_prot_shop"}
DAYEX = {0: [("grandma", 66.6, -4.6, -10), ("gary", 85.0, -2.6, 24), ("rosa", 69.6, -10.2, 0)], 1: [("grandpa", 68.6, -2.6, -40), ("tess", 71.2, .4, -50), ("rosa", 69.6, -10.2, 0)], 7: [("grandma", 66.6, -4.6, -10), ("gary", 85.0, -2.6, 24), ("rosa", 69.6, -10.2, 0)],
         9: [("grandma", 75.4, .6, 0), ("gary", 82.8, 1.0, 20)], 11: [("grandma", 88.6, .6, 0), ("tess", 97.4, .8, -10), ("theo", 92.0, -5.0, 0)], 12: [("grandma", 80.6, 1.0, -30), ("tess", 97.4, .8, -10), ("theo", 90.6, 1.8, 0)],
         13: [("grandma", 78.6, 1.0, 0), ("tess", 90.4, 1.8, -10)], 4: [("holly", 56.8, -8.6, -20)]}
for i, ex in DAYEX.items():
    for w, x, y, yaw in ex:
        w2 = "bg_" + w; B[i]["place"][w2] = [x, y, yaw]
        B[i]["do"] += [F(w2, 0, "shock" if i in (0, 9, 11, 12, 13) else "happy"), M(w2, {0: "point_up", 7: "clap", 1: "gasp_head"}.get(i, "sway_slow"), .1 + .15 * (len(w) % 3), face="shock" if i in (0, 1, 9, 11, 12, 13) else "happy")]
for i, b in enumerate(B):
    if b["look"] == NIGHT and "baker" in b["place"]:
        run = i == 22
        for k, (w, v) in enumerate(BACK.items()):
            if w in b["place"] or run:
                continue
            b["place"][w] = list(v); b["do"].append(F(w, 0, MAD if i < 22 else "shock" if i < 25 else "cry" if i > 28 else SCARED))
            if w in SIGNS and i < 28:
                b["do"].append(D(w, "hold", 0, item=SIGNS[w]))
# Dad is still stuck in the roof all through the night
for b in B:
    if b["look"] == NIGHT:
        b["place"]["gdad"] = [-7, -21.2, 0]; b["perch"] = {"gdad": 15.9}; b["do"].append(F("gdad", 0, "shock"))
SND = {"car_pass": "bus_pass", "coin": "plate", "drip": "ui_drop", "footsteps": "step_concrete", "footsteps_run": "step_concrete", "heartbeat": "hit_soft", "honk": "bell", "keys": "metal", "scooter": "hum",
       "shimmer": "sparkle", "squelch": "ui_drop", "water": "plate", "wood_break": "wood_knock", "crowd_angry": None, "crowd_murmur": None, "scream_crowd": None, "wind": None}
for b in B:                                                              # names of the real sound files; runs get several steps
    out = []
    for n, t, g in b.get("sfx", []):
        m = SND.get(n, n)
        if m:
            out += [[m, ("%s+%.2f" % (t, k * .22) if isinstance(t, str) else t + k * .22), round(g * (1 - .15 * k), 2)] for k in range(4 if n.startswith("footsteps") else 1)]
    b["sfx"] = out
# the first face of a scene is already on in its very first frame
for b in B:
    seen = set()
    for d in list(b["do"]):
        f = d.get("face")
        if f and d["who"] not in seen:
            seen.add(d["who"])
            if isinstance(d.get("at", 0), (int, float)) and -0.3 <= d.get("at", 0) <= 0.35:
                b["do"].insert(0, F(d["who"], -0.4, f))
CAST.update({"bg_" + w: {"rosa": "nora", "holly": "ivy"}.get(w, w) for w in ("grandma", "gary", "rosa", "grandpa", "tess", "theo", "holly")})
B[29]["look"] = B[30]["look"] = "lie_night_sharp"                                         # his real sad face, nothing blurry
plan = {"cast": CAST, "belly": False, "no_wear": [], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("beats", len(B))
