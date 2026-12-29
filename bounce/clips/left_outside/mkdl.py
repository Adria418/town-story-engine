"""LEFT OUTSIDE plan generator: python mkdl.py bounce/clips/left_outside"""
import json
import os
import sys


def D(who, do, at, **k):
    return dict(who=who, do=do, at=at, **k)


def S(at, on, size="medium", az=0, height="chest", **k):
    k.setdefault("world_az", True)
    k.setdefault("lock", True)
    return dict(at=at, on=on, size=size, az=az, height=height, **k)


B = []
OUT, IN = "lo_street", "lo_house"
DUSK, NIGHT, DAWN, ROOM, RNIGHT = "lo_dusk", "lo_night", "lo_dawn", "lo_room", "lo_room_night"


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


def W(prop, who, off, yaw=0, sc=1.0, name=None, **k):
    return P(prop, sc=sc, name=name, yaw=yaw, **{"with": who, "off": off}, **k)


F = lambda a, t, f: D(a, "face", t, face=f)

# 1 HOOK: a bike left on the sidewalk by the rule sign; a giant patchwork hand comes down and takes it
beat("In this town, you never leave anything outside after dark.", {"ben": [3.7, 0.4, 35]},
     [F("ben", 0, "scream"), D("ben", "pose", 0.35, pose="hands_on_head", keep=True), D("ben", "look", 0.2, nod=-14)],
     set=OUT, look=NIGHT,
     props=[P("bike", -0.6, 1.6, 0.16, 90, 1.0, "bike", path=[[0, -0.6, 1.6, 90, 0.16], [0.75, -0.6, 1.6, 90, 0.16], [1.0, -0.6, 1.6, 86, 0.9], [2.1, -0.6, 1.6, 70, 25.0]]),
            P("lo_hand", -0.6, 1.6, 14, 0, 1.0, "hand", path=[[0, -0.6, 1.6, 0, 13], [0.55, -0.6, 1.6, 0, 2.0], [0.75, -0.6, 1.6, 0, 1.75], [1.0, -0.6, 1.6, 0, 2.5], [2.1, -0.6, 1.6, 0, 26.6]])],
     sfx=[["whoosh", 0.1, 0.7], ["boom", 0.6, 0.7], ["metal", 0.7, 0.6], ["whoosh", 1.2, 0.6]],
     frames=[box("spot", -0.9, 0.6, 0.0, 11.4, 3, 10.5)],
     not_shown={"town": "the street at night", "leave": "a bike left on the sidewalk", "anything": "the bike", "outside": "the NOTHING OUTSIDE sign", "dark": "night, moonlight"},
     shots=[S(0, "prop:spot", "medium", -10, el=2, fov=58, move="push", amount=0.12)])
# 2 the Finder walks up the foggy street
beat("You see, that's when the Finder comes.", {}, [], set=OUT, look=NIGHT,
     props=[P("lo_finder_walk", 64, 16, 0, 90, 1.0, "finder", path=[[0, 64, 16, 90, 0], [3.0, 40, 16, 90, 0]])],
     sfx=[["thud", 0.15, 0.9], ["thud", 0.8, 0.9], ["thud", 1.45, 0.9]],
     frames=[box("giant", 53, 16, 0, 18, 14, 36)],
     shots=[S(0, "prop:giant", "medium", 82, el=-6, fov=58, move="push", amount=0.1)])
# 3 taller than the houses; a thousand pockets
beat("He's taller than the houses, and his coat has a thousand pockets.", {}, [], set=OUT, look=NIGHT,
     props=[P("lo_finder_stand", 0, -44, 0, 0, 1.4, "finder", path=[[0, 0, -44, -9, 0], [1.5, 0, -44, 7, 0], [3.2, 0, -44, 0, 0]])],
     sfx=[["thud", 0.0, 0.8], ["whoosh", "w6", 0.4], ["cloth", "w7", 0.5]],
     frames=[box("houses", 0, -22, 4, 27, 14, 42), box("coat", 0, -37.0, 16.5, 10, 2, 11)],
     shots=[S(0, "prop:houses", "medium", 0, el=-8, fov=62, move="push", amount=0.1),
            S("w5", "prop:coat", "close", 8, el=4, fov=48, move="push", amount=0.2)])
# 4 whatever you leave out, he keeps
beat("Whatever you leave out, he keeps.", {}, [], set=OUT, look=NIGHT,
     props=[P("lo_wagon", -0.5, 1.6, 0.16, 90, 1.0, "wagon", hide="w4", path=[[0, -0.5, 1.6, 90, 0.16], [0.2, -0.5, 1.6, 90, 0.16], [0.75, -0.5, 1.6, 80, 12]]),
            P("lo_hand", -0.5, 1.6, 2, 0, 1.0, "hand", hide="w4", path=[[0, -0.5, 1.6, 0, 1.9], [0.2, -0.5, 1.6, 0, 1.9], [0.75, -0.5, 1.6, 0, 13.7]]),
            P("lo_finder_stand", 57, 0, 0, 0, 1.0, "finder"),
            P("lo_wagon", 57, 6.6, 17, 90, 0.62, "wagon drop", show="w4", path=[["w4", 57, 6.6, 90, 15.5], ["w4+0.45", 57, 5.7, 90, 10.7], ["w5+0.35", 57, 5.4, 90, 8.6, 0, 0.3]])],
     sfx=[["whoosh", 0.1, 0.6], ["ui_drop", "w5", 0.7], ["cloth", "w5+0.1", 0.5]],
     frames=[box("take", -0.5, 1.4, 0, 8, 3, 9), box("pocket", 57, 5.4, 6.6, 7.4, 2, 8.4)],
     not_shown={"leave": "a wagon full of toys left on the sidewalk"},
     shots=[S(0, "prop:take", "medium", 8, el=3, fov=56), S("w4", "prop:pocket", "medium", 0, el=2, fov=50)])
# 5 morning: nobody remembers
beat("And by morning, nobody remembers it ever existed.", {"ben": [-0.6, 0.3, 0]},
     [F("ben", 0, "sus"), D("ben", "look", 0.1, nod=24, turn=-20), D("ben", "pose", "w3", pose="shrug", keep=True), D("ben", "look", "w5", nod=0, turn=20)],
     set=OUT, look=DAWN, props=[P("lo_lock", -0.4, 2.6, 0.17, 0, 1.0, "lock")],
     sfx=[["bird", 0.1, 0.6], ["bird", 1.3, 0.5]],
     not_shown={"morning": "sunrise on the same sidewalk", "nobody": "the boy from last night shrugs at his own empty bike lock", "remembers": "he scratches his head", "existed": "only the lock and the helmet are left"},
     frames=[box("kid", 0.3, 1.2, 0, 6.0, 2.5, 6.2)],
     shots=[S(0, "prop:kid", "medium", -8, el=5, fov=50, move="push", amount=0.14)])
# 6 every night we drag everything in (sunset)
P6 = {"milo": [-9.0, 2.2, -90], "mom": [-13.0, -5.6, -90], "dad": [-1.5, -7.0, -90], "kai": [-19.0, -0.4, -90], "dex": [-2.0, -0.2, -90]}
beat("So every night, we drag everything in.", P6,
     [D("milo", "walk", 0, to=[1.8, 2.2]), D("mom", "walk", 0, to=[-3, -5.6]), D("dad", "walk", 0, to=[8, -7.0]), D("kai", "run", 0, to=[-12.5, -0.4]), D("dex", "walk", 0, to=[9.0, -0.2]),
      F("milo", 0, "worried"), F("kai", 0, "terror"), F("mom", 0, "worried")],
     set=OUT, look=DUSK, held={"mom": ["lo_flamingo"], "kai": ["teddy"]},
     props=[W("lo_wagon", "milo", [0, -4.2, 0.16], 0, 0.95, "wagon"), W("lo_trashcan", "dad", [0, 2.6, 0.0], 0, 1.0, "trash can"), W("bike", "dex", [1.0, 0.3, 0.16], 0, 0.9, "bike")],
     sfx=[["wood_knock", 0.2, 0.4], ["metal", 0.6, 0.4]],
     not_shown={"night": "sunset, everybody hurrying", "everything": "a wagon of toys, a bike, a trash can, a flamingo"},
     shots=[S(0, "milo", "wide", -46, el=9, fov=62, follow=True)])
# 7 bikes, trash cans, the whole trampoline
beat("Bikes. Trash cans. The whole trampoline.",
     {"dex": [-14.0, 1.6, -90], "kai": [-21.0, -0.4, -90], "dad": [10.0, 1.6, -90], "gary": [35.0, 10.0, -90], "jax": [39.0, 10.0, -90]},
     [D("dex", "walk", 0, to=[-8, 1.6]), D("kai", "walk", 0, to=[-15, -0.4]), D("dad", "walk", 0, to=[22, 1.6]), D("gary", "walk", 0, to=[45, 10.0]), D("jax", "walk", 0, to=[49, 10.0]),
       F("dex", 0, "worried"), F("dad", 0, "worried"), F("gary", 0, "worried"), F("jax", 0, "worried")],
     set=OUT, look=DUSK,
     props=[W("bike", "dex", [1.0, 0.3, 0.16], 0, 0.9, "bikes"), W("bike", "kai", [1.0, 0.3, 0.16], 0, 0.9, "bikes"), W("lo_trashcan", "dad", [0, 2.6, 0.16], 0, 1.0, "trash cans"),
            W("lo_trampoline", "gary", [0, 2.0, 3.55], 0, 1.0, "trampoline", bob=0.1)],
     sfx=[["metal", 0.1, 0.4], ["metal_heavy", "w1", 0.6], ["boing", "w4", 0.5]],
     frames=[box("tramp", 36.5, 10, 0, 11, 5, 9)],
     shots=[S(0, "dex", "wide", -48, el=5, fov=56, follow=True), S("w1", "dad", "wide", -42, el=4, fov=56, follow=True),
            S("w3", ["gary", "jax"], "wide", 32, el=0, fov=56, follow=True)])
# 8 the neighbour's gnomes
beat("My neighbor even brings in his garden gnomes", {"gp": [33.0, 1.6, -90]},
     [D("gp", "walk", 0, to=[42.0, 1.6]), D("gp", "pose", 0.02, pose="hold_forward", keep=True), F("gp", 0, "happy")],
     set=OUT, look=DUSK,
     props=[W("lo_gnome_a", "gp", [-0.95, 1.9, 2.2], 0, 0.72, "gnomes"), W("lo_gnome_b", "gp", [0.0, 2.1, 2.2], 0, 0.72, "gnomes"), W("lo_gnome_c", "gp", [0.95, 1.9, 2.2], 0, 0.72, "gnomes")],
     not_shown={"neighbor": "the old man next door", "garden": "his front yard with flowers"},
     shots=[S(0, "gp", "wide", -36, el=5, fov=54, follow=True)])
beat("and tucks them into bed.", {"gp": [77.2, -1.9, 55]},
     [D("gp", "pose", 0.05, pose="hold_forward", keep=True), D("gp", "look", 0, nod=16), F("gp", 0, "happy")],
     set=IN, look=RNIGHT, sfx=[["cloth", 0.2, 0.6]], not_shown={"bed": "five tiny beds with gnomes in them"},
     frames=[box("beds", 75.2, -3.6, 0.6, 10.4, 3, 6.0)],
     shots=[S(0, "prop:beds", "medium", 6, el=24, fov=54, move="push", amount=0.14)])
# 9-11 the notice board
beat("There's only one way to get something back.", {"milo": [-14.6, 0.9, 55]},
     [D("milo", "pose", 0.1, pose="point", keep=True), F("milo", 0, "neutral")],
     set=OUT, look=DUSK, sfx=[["paper", "w4", 0.5]],
     frames=[box("board", -18.2, -0.6, 0, 10.4, 2.5, 8.6), box("poster", -20.0, -1.3, 2.4, 4.6, 0.4, 5.2)],
     not_shown={"only": "one big poster: LOST IT? CALL ITS NAME!", "back": "the poster says how"},
     shots=[S(0, "prop:board", "medium", 6, el=2, fov=54), S("w4", "prop:poster", "medium", 0, el=0, fov=44, move="push", amount=0.12)])
beat("You have to call it by its name.", {"jax": [3.2, 0.6, 28]},
     [D("jax", "pose", 0, pose={"arms.swing": (118, 118), "arms.raise": (8, 8), "head.nod": -12}, keep=True), D("jax", "look", 0.05, turn=-10, nod=-12), F("jax", 0, "scream"), F("jax", "w5", "joy"), D("jax", "pose", "w6", pose={"rarm.swing": 165, "larm.swing": 165, "rarm.raise": 12, "larm.raise": 12}, keep=True)],
     set=OUT, look=NIGHT,
     props=[P("bike", -1.6, 1.8, 10, 90, 1.0, "bike", path=[[0, -1.6, 1.8, 60, 11], [0.95, -1.6, 1.8, 90, 0.16], [1.6, -1.6, 1.8, 90, 0.16]]),
            P("lo_hand", -1.6, 1.8, 11.6, 0, 1.0, "hand", path=[[0, -1.6, 1.8, 0, 12.6], [0.95, -1.6, 1.8, 0, 1.75], [1.15, -1.6, 1.8, 0, 1.9], [1.7, -1.6, 1.8, 0, 11]])],
     sfx=[["whoosh", 0.1, 0.5], ["metal", 0.95, 0.6], ["ui_confirm", "w6", 0.5]],
     frames=[box("yard", 0.4, 1.0, 0, 10.0, 3, 9.4)],
     not_shown={"call": "a boy shouts up at the giant hand", "name": "and his bike comes back"},
     shots=[S(0, "prop:yard", "medium", 6, el=2, fov=56, move="push", amount=0.1)])
beat("But how do you name something you forgot?", {"milo": [-16.2, 1.4, 0]},
     [D("milo", "pose", "w1", pose="shrug", keep=True), F("milo", 0, "sus"), D("milo", "look", "w4", tilt=12, nod=-4)],
     set=OUT, look=DUSK,
     not_shown={"name": "the CALL ITS NAME poster behind him", "something": "nothing in his empty hands"},
     shots=[S(0, "milo", "medium", 10, el=2, fov=50, move="push", amount=0.2)])
# 12-14 home
FAM = {"mom": [-4.2, 0.0, -8], "dad": [2.6, 0.0, 10], "milo": [-0.8, 1.4, 0]}
beat("My house is pretty normal.", FAM,
     [D("milo", "pose", "w1", pose="shrug"), D("mom", "wave", 0.1), F("milo", 0, "neutral"), F("mom", 0, "joy"), F("dad", 0, "happy"), D("dad", "look", 0.3, turn=20)],
     set=IN, look=ROOM, not_shown={"house": "Milo's living room", "normal": "his smiling family... and a trampoline, a bike and a trash can indoors"},
     shots=[S(0, "milo", "wide", 0, el=5, fov=62, move="push", amount=0.12)])
beat("Well, except for the leash by our door.", {}, [], set=IN, look=ROOM,
     not_shown={"door": "the front door beside the leash"}, sfx=[["metal", "w4", 0.4]], frames=[box("leash", 6.3, -7.2, 2.7, 3.6, 0.6, 4.4), box("wall", 7.6, -7.0, 0, 8.6, 1, 8.6)],
     shots=[S(0, "prop:wall", "medium", 0, el=3, fov=52, move="push", amount=0.12), S("w4", "prop:leash", "close", -8, el=0, fov=42, move="push", amount=0.12)])
beat("We've never had a dog.", {"milo": [4.0, -4.4, -10]},
     [D("milo", "look", 0.05, turn=-42, nod=6), D("milo", "look", "w3", turn=0, nod=0), F("milo", 0, "sus"), D("milo", "pose", "w3", pose="shrug", keep=True)],
     set=IN, look=ROOM, not_shown={"dog": "only a leash hanging behind him, no dog"},
     shots=[S(0, "milo", "medium", -8, el=3, fov=50, move="push", amount=0.12)])
# 15-18 the bowl under the couch, that night
beat("Then last night, I kicked something under the couch.", {"milo": [1.6, -2.3, 90]},
     [D("milo", "walk", 0, to=[-3.4, -2.3]), D("milo", "look", "w4", nod=8), F("milo", 0, "neutral"), F("milo", "w4", "shock")],
     set=IN, look=RNIGHT, sfx=[["metal", "w4", 0.7], ["wood_knock", "w4+0.1", 0.5]],
     props=[P("lo_bowl", -5.2, -5.2, 0.13, 0, 0.75, "bowl", path=[[0, -5.0, -4.9, 40, 0.13], ["w4", -5.0, -4.9, 40, 0.13], ["w5+0.3", -5.9, -2.4, -15, 0.13]])],
     frames=[box("floor", -4.4, -2.6, 0, 6.8, 2, 5.2)],
     not_shown={"night": "lamps on, dark window", "kicked": "a bowl skids out from under the couch", "something": "the little blue bowl"},
     shots=[S(0, "milo", "medium", 50, el=4, fov=54, follow=True), S("w4", "prop:floor", "medium", 0, el=9, fov=50, move="push", amount=0.1)])
SIT = {"milo": [-3.0, -0.6, 0]}
BOWL = P("lo_bowl", -3.0, 2.5, 0.13, 0, 0.8, "bowl")
beat("A little blue bowl, with one word on it.", SIT, [D("milo", "sit", 0, pre=True, on="floor"), D("milo", "look", 0, pre=True, nod=-22), D("milo", "look", "w3", nod=-22), F("milo", 0, "neutral")],
     set=IN, look=RNIGHT, props=[BOWL], sfx=[["ui_pop", "w2", 0.3]],
     frames=[box("both", -3.0, 1.4, 0, 4.6, 3, 4.9)], not_shown={"word": "BISCUIT on the bowl", "one": "a single word"},
     shots=[S(0, "prop:both", "medium", 0, el=12, fov=50, move="push", amount=0.25)])
beat("Biscuit.", SIT, [D("milo", "sit", 0, pre=True, on="floor"), F("milo", 0, "shock")],
     set=IN, look=RNIGHT, props=[BOWL], frames=[box("label", -3.0, 3.2, 0.1, 2.5, 0.4, 1.2)], sfx=[["ding", 0.05, 0.4]],
     shots=[S(0, "prop:bowl", "close", 0, el=12, fov=40, move="push", amount=0.1)])
beat("And I started crying, and I didn't know why.", SIT,
     [D("milo", "sit", 0, pre=True, on="floor"), F("milo", 0, "teary"), F("milo", "w2", "sob"), D("milo", "look", 0, pre=True, nod=-22), D("milo", "look", "w5", tilt=12, nod=-20)],
     set=IN, look=RNIGHT, props=[BOWL], sfx=[["hic", "w3", 0.4]],
     shots=[S(0, "milo", "medium", 12, el=6, fov=48, move="push", amount=0.22)])
# 19-24 outside, face to face with the Finder
beat("So I ran outside, in the dark.", {"milo": [0.0, -9.0, 0]},
     [D("milo", "carry", 0, to=[0.0, 3.2]), F("milo", 0, "worried"), D("milo", "look", 0.02, nod=-8)],
     set=OUT, look=NIGHT, props=[W("lo_bowl", "milo", [0, 1.75, 2.75], 0, 0.62, "bowl")],
     not_shown={"ran": "he hurries out the front door hugging the bowl"}, sfx=[["door_open", 0.0, 0.6]], shots=[S(0, "milo", "medium", 12, el=4, fov=58, follow=True)])
FIN = lambda kind, **k: P("lo_finder_" + kind, 0, 24, 0, 180, 1.0, "finder", **k)
beat("The ground shook. The Finder bent down and smiled.", {"milo": [0.0, 3.2, 0]},
     [F("milo", 0, "terror"), D("milo", "hop", 0.35), D("milo", "look", "w3", nod=-24)],
     set=OUT, look=NIGHT, held={"milo": ["lo_bowl"]},
     props=[P("lo_boot", 3.1, 15, 9, 180, 1.0, "boot", hide="w3", path=[[0, 3.1, 15, 180, 9], [0.32, 3.1, 15, 180, 0.06]]),
            P("lo_boot", -3.1, 16.5, 9, 180, 1.0, "boot", hide="w3", path=[[0, -3.1, 16.5, 180, 14], [0.35, -3.1, 16.5, 180, 9], [0.7, -3.1, 16.5, 180, 0.06]]),
            FIN("bend", show="w3")],
     sfx=[["boom", 0.32, 1.0], ["boom", 0.7, 0.9], ["cloth", "w5", 0.5], ["growl", "w7", 0.4]],
     fx=[["impact", 0.32, [3.1, 13.0, 0.3]], ["impact", 0.7, [-3.1, 14.5, 0.3]]],
     frames=[box("boots", 0, 8.0, 0.4, 9, 10, 9.5), box("meet", 0, 9.0, 0.4, 9, 12, 16)],
     not_shown={"ground": "giant boots slam down", "shook": "Milo is bounced off his feet"},
     shots=[S(0, "prop:boots", "medium", 155, el=3, fov=60), S("w3", "prop:meet", "medium", 80, el=2, fov=56, move="push", amount=0.12)])
HERO = box("hero", 1.0, 3.6, 0.0, 6.0, 2.0, 5.8)
FACE = box("face", 0, 11.0, 6.6, 8.4, 2, 10.5)
beat("\"Did you lose something?\"", {}, [], set=OUT, look=NIGHT, props=[FIN("bend")], sfx=[["growl", 0.0, 0.35]],
     not_shown={"lose": "his pockets are stuffed with lost things"}, frames=[FACE],
     shots=[S(0, "prop:face", "medium", 176, el=-6, fov=52, move="push", amount=0.18)])
beat("\"I don't remember,\" I said. \"But I know his name.\"", {"milo": [0.0, 3.2, 0]},
     [D("milo", "pose", 0, pre=True, pose={"arms.swing": (62, 62), "arms.raise": (-14, -14)}, keep=True), F("milo", 0, "teary"), D("milo", "look", 0, nod=-8), D("milo", "look", "w2", turn=12, nod=2), D("milo", "look", "w5", turn=0, nod=-12), F("milo", "w5", "angry")],
     set=OUT, look=NIGHT, props=[W("lo_bowl", "milo", [0, 1.75, 2.75], 0, 0.62, "bowl")], frames=[HERO], not_shown={"name": "the bowl that says BISCUIT"},
     shots=[S(0, "milo", "medium", -10, el=4, fov=50, move="push", amount=0.1), S("w5", "milo", "close", 8, el=2, fov=46, move="push", amount=0.12)])
beat("He stopped smiling.", {}, [], set=OUT, look=NIGHT, props=[FIN("bend", hide="w1"), FIN("bendflat", show="w1")], frames=[FACE], sfx=[["ui_scratch", "w1", 0.4]],
     shots=[S(0, "prop:face", "medium", 184, el=-6, fov=48, move="push", amount=0.12)])
beat("\"Biscuit!\"", {"milo": [0.0, 3.2, 0]}, [D("milo", "pose", 0, pre=True, pose={"arms.swing": (62, 62), "arms.raise": (-14, -14)}, keep=True), F("milo", 0, "scream"), D("milo", "look", 0, nod=-16)],
     set=OUT, look=NIGHT, props=[W("lo_bowl", "milo", [0, 1.75, 2.75], 0, 0.62, "bowl")], frames=[HERO], not_shown={"Biscuit": "Milo shouts the name on the bowl"},
     shots=[S(0, "milo", "medium", 0, el=0, fov=46, move="push", amount=0.35)])
# 25-27 the pocket
PK = box("pocket", 0, 18.4, 6.4, 6.0, 1, 6.6)
beat("One pocket started wiggling.", {}, [], set=OUT, look=NIGHT, props=[FIN("wiggle")], frames=[PK],
     sfx=[["cloth", 0.1, 0.7], ["cloth", 0.5, 0.7], ["cloth", 0.9, 0.7]], shots=[S(0, "prop:pocket", "medium", 180, el=0, fov=50, move="push", amount=0.18)])
beat("Then it started barking.", {}, [], set=OUT, look=NIGHT,
     props=[FIN("wiggle"), P("lo_dog_peek", 0, 18.9, 8.4, 180, 1.25, "dog", show=0.13, path=[[0, 0, 20.6, 180, 8.8], [0.13, 0, 20.4, 180, 9.0], [0.32, 0, 19.35, 180, 11.5], [0.42, 0, 19.35, 180, 11.1]])],
     sfx=[["ui_pop", 0.22, 0.6], ["bark_0", 0.35, 0.9], ["bark_1", 0.95, 0.8]], frames=[box("pup", 0, 18.4, 7.4, 6.0, 1, 7.2)], not_shown={"barking": "Biscuit pops out and barks"},
     shots=[S(0, "prop:pup", "medium", 180, el=0, fov=48, move="push", amount=0.12)])
beat("And the best dog in the world jumped right into my arms.", {"milo": [0.0, 3.2, 0]},
     [F("milo", 0, "joy"), D("milo", "pose", 0.1, pose={"arms.swing": (75, 75), "arms.raise": (-6, -6)}, keep=True), D("milo", "pose", "w8", pose={"arms.swing": (64, 64), "arms.raise": (-24, -24)}, keep=True), D("milo", "look", 0, nod=-16), D("milo", "look", "w8", nod=-6, tilt=10), F("milo", "w8", "love")],
     set=OUT, look=NIGHT,
     props=[FIN("flat"), P("lo_dog_run", 0, 16, 10, 180, 1.0, "dog", hide="w8", path=[[0, 0, 18.4, 180, 10.6], [0.25, 0, 17.0, 180, 12.0], [0.6, 0, 13.4, 180, 11.6], [0.95, 0, 9.6, 180, 8.6], ["w8", 0, 5.2, 180, 2.4]]),
            W("lo_dog_sit", "milo", [0.5, 1.35, 1.75], 0, 0.72, "dog", show="w8")],
     sfx=[["whoosh", 0.2, 0.5], ["bark_1", 0.5, 0.7], ["hit_soft", "w8", 0.6], ["bark_0", "w10", 0.6]],
     fx=[["sparkle", "w8", [0, 1.6, 7.6], {"n": 16, "spread": 3.0}]],
     frames=[box("leap", 0, 9.5, 1.0, 8, 10, 13)],
     not_shown={"dog": "Biscuit", "world": "Biscuit flying through the night", "arms": "Milo catches him", "jumped": "Biscuit leaps from the pocket"},
     shots=[S(0, "prop:leap", "medium", 82, el=2, fov=56), S("w8", "milo", "medium", 10, el=3, fov=50, move="push", amount=0.18)])
beat("The Finder stomped away, and we ran home.", {"milo": [21.5, 2.2, 90]},
     [D("milo", "run", "w4", to=[8.0, 1.4]), F("milo", 0, "joy")], set=OUT, look=NIGHT,
     props=[P("lo_finder_walk", 26, 16, 0, -62, 1.0, "finder", path=[[0, 22, 16, -80, 0], [2.2, 37, 16, -80, 0]]), W("lo_dog_run", "milo", [2.7, 0.3, 0.16], 0, 1.0, "dog")],
     sfx=[["thud", 0.1, 0.8], ["thud", 0.65, 0.7], ["bark_1", "w5", 0.7]],
     frames=[box("giant", 30, 16, 0, 20, 12, 36)], not_shown={"home": "Milo's street, porch lights on", "ran": "Milo and Biscuit run side by side"},
     shots=[S(0, "prop:giant", "medium", 0, el=-3, fov=60), S("w4", "milo", "medium", 50, el=4, fov=62, follow=True)])
# 29 asleep
beat("Now Biscuit sleeps on my bed every night.", {"milo": [130.0, -3.5, 0]}, [D("milo", "sleep", 0, pre=True, x=130.0, y=-3.5, z=2.75, yaw=0)],
     set=IN, look=RNIGHT, props=[P("lo_dog_sleep", 131.5, -0.3, 4.46, 22, 1.0, "Biscuit")],
     frames=[box("bed", 130.0, -2.8, 2.4, 7.2, 5, 3.2)], not_shown={"bed": "Milo's bed", "night": "moon in the window"},
     shots=[S(0, "prop:bed", "medium", 10, el=30, fov=54, move="push", amount=0.14)])
# 30-32 breakfast
SEAT = {"milo": [198.0, -4.3, 0], "mom": [193.2, -1.2, -90], "dad": [206.8, -1.2, 90]}
sit = [D("milo", "sit", 0, pre=True, on="milo"), D("mom", "sit", 0, pre=True, on="mom"), D("dad", "sit", 0, pre=True, on="dad"), D("milo", "look", 0, pre=True, nod=-22)]
TAIL = P("lo_dog_sit", 200.0, -5.0, 0.05, 0, 1.12, "Biscuit")
beat("But this morning, I sat down for breakfast.", SEAT, sit + [F("milo", 0, "joy"), F("mom", 0, "happy"), F("dad", 0, "happy"), D("mom", "look", 0, pre=True, turn=50), D("dad", "look", 0, pre=True, turn=-50)],
     set=IN, look=ROOM, props=[TAIL], sfx=[["plate", 0.3, 0.5]], frames=[box("table", 200.0, -1.6, 0, 14.0, 5, 8.0)],
     not_shown={"morning": "sunny kitchen", "breakfast": "pancakes for everybody"},
     shots=[S(0, "prop:table", "medium", 0, el=10, fov=58, move="push", amount=0.1)])
beat("Me. Mom. Dad.", SEAT, sit + [F("milo", 0, "joy"), F("mom", 0, "happy"), F("dad", 0, "happy"), D("mom", "look", 0, pre=True, turn=20, nod=-6), D("dad", "look", 0, pre=True, turn=-20, nod=-4)],
     set=IN, look=ROOM, props=[TAIL], sfx=[["ui_pop", 0.0, 0.3], ["ui_pop", "w1", 0.3], ["ui_pop", "w2", 0.3]],
     shots=[S(0, "milo", "close", 0, el=8, fov=48), S("w1", "mom", "close", -58, el=8, fov=48), S("w2", "dad", "close", 58, el=8, fov=48)])
beat("And four chairs.", SEAT, sit + [F("milo", 0, "neutral"), F("milo", "w1", "worried"), D("milo", "look", 0.1, turn=-50, nod=-20), D("mom", "look", 0.2, turn=-25), D("dad", "look", 0.2, turn=25), F("mom", 0, "sus"), F("dad", 0, "sus")],
     set=IN, look=ROOM, props=[TAIL], sfx=[["wood_knock", "w2", 0.4]], frames=[box("chair", 200.9, -4.4, 1.0, 7.6, 2, 5.2)],
     not_shown={"four": "one chair is empty, with a little purple backpack hanging on it"},
     shots=[S(0, "prop:chair", "medium", -4, el=9, fov=52, move="push", amount=0.3)])

# ---- camera direction (user, 2026-12-29, THIS VIDEO ONLY: "cinematic Roblox video production rules"): smooth moves with
# a purpose, few cuts, one side of the action, subject always fully readable. SM = a slow glide with no snap at the cut.
SM = dict(amount=0.10, drift=0.28, decay=0.96)
PUSH = dict(amount=0.22, drift=0.45, decay=0.965)
def OR(d, **k): return dict(SM, orbit=0, orbit_drift=d, **k)
CAM = {
 0: [S(0, "prop:spot", 0.5, -14, el=-1, fov=60, **OR(0.10))],                                   # the hand drops in
 1: [S(0, "prop:giant", 0.62, 88, el=-7, fov=60, **SM)],                                         # low: he fills the street
 2: [S(0, "prop:houses", 0.55, -6, el=-8, fov=62, **OR(0.10)), S("w5", "prop:coat", "close", 10, el=-4, fov=48, **OR(-0.12))],
 3: [S(0, "prop:take", 0.5, 12, el=0, fov=58, **SM), S("w4", "prop:pocket", "medium", 10, el=-4, fov=50, **SM)],
 4: [S(0, "prop:kid", 0.6, -16, el=6, fov=50, **OR(0.22))],
 5: [S(0, "milo", 0.3, -48, el=6, fov=60, follow=True, **SM)],                                   # tracking ahead of him
 6: [S(0, "dex", 0.36, -48, el=3, fov=56, follow=True, **SM), S("w1", "dad", 0.36, -44, el=3, fov=56, follow=True, **SM),
     S("w3", ["gary", "jax"], 0.32, -34, el=-3, fov=58, follow=True, **SM)],
 7: [S(0, "gp", 0.42, -38, el=3, fov=52, follow=True, **SM)],
 8: [S(0, "prop:beds", 0.5, 12, el=17, fov=54, **OR(-0.35))],
 9: [S(0, "prop:board", 0.46, 14, el=1, fov=54, amount=0.12, drift=0.2, decay=0.95)],                # one push into the poster
 10: [S(0, "prop:yard", 0.5, 14, el=-3, fov=58, **SM)],
 11: [S(0, "milo", 0.5, 14, el=1, fov=48, **PUSH)],
 12: [S(0, ["milo", "mom", "dad"], 0.5, -10, el=5, fov=60, **OR(0.25))],
 13: [S(0, "prop:leash", 0.6, -12, el=1, fov=44, amount=0.8, drift=0.4, decay=0.95)],              # door first, then the leash
 14: [S(0, "milo", 0.5, -12, el=1, fov=48, **OR(0.18))],
 15: [S(0, "milo", 0.42, 44, el=2, fov=56, follow=True, **SM), S("w4", "prop:floor", 0.55, 14, el=5, fov=50, **SM)],
 16: [S(0, "prop:both", 0.56, 14, el=7, fov=48, amount=0.12, drift=0.5, decay=0.96)],
 17: [S(0, "prop:label", 0.24, 6, el=12, fov=42, **PUSH)],
 18: [S(0, "milo", 0.66, 16, el=-4, fov=46, top_y=0.3, **PUSH)],
 19: [S(0, "milo", 0.4, -3, el=0, fov=58, follow=True, **SM)],
 20: [S(0, "prop:boots", 0.62, 166, el=-4, fov=64, **SM), S("w3", "prop:meet", 0.72, 164, el=-9, fov=66, **PUSH)],  # over Milo's shoulder
 21: [S(0, "prop:face", 0.56, 168, el=-8, fov=52, **PUSH)],
 22: [S(0, "prop:hero", 0.46, 16, el=2, fov=50, amount=0.12, drift=0.42, decay=0.96)],
 23: [S(0, "prop:face", 0.6, 170, el=-8, fov=48, **PUSH)],
 24: [S(0, "prop:hero", 0.46, 8, el=-2, fov=48, amount=0.3, drift=0.4, decay=0.9)],
 25: [S(0, "prop:pocket", 0.5, 172, el=-3, fov=50, **OR(0.14))],
 26: [S(0, "prop:pup", 0.5, 176, el=-3, fov=48, **SM)],
 27: [S(0, "prop:leap", 0.66, 164, el=-7, fov=66, **SM), S("w8", "milo", 0.56, 4, el=1, fov=48, **OR(0.25))],
 28: [S(0, "prop:giant", 0.55, 93, el=-6, fov=60, **SM), S("w4", "milo", 0.27, 94, el=3, fov=58, follow=True, **SM)],
 29: [S(0, "prop:bed", 0.5, 22, el=56, fov=52, **OR(-0.2))],
 30: [S(0, ["milo", "mom", "dad"], 0.42, 4, el=5, fov=56, **SM)],
 31: [S(0, "milo", 0.55, 6, el=-1, fov=46, **SM), S("w1", "mom", 0.62, -52, el=1, fov=46, **SM), S("w2", "dad", 0.62, 52, el=1, fov=46, **SM)],
 32: [S(0, "prop:chair", 0.42, -6, el=4, fov=50, amount=0.12, drift=0.6, decay=0.96)]}
for i, sh in CAM.items():
    B[i]["shots"] = sh

CAST = {"milo": "noob", "ben": "ben", "kai": "kai", "dex": "dex", "jax": "jax", "mom": "mom", "dad": "dad", "gary": "gary", "gp": "grandpa"}
plan = {"cast": CAST, "belly": False, "no_wear": [], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("beats", len(B))
