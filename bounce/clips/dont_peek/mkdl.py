"""DON'T PEEK 🙈 plan generator: python mkdl.py bounce/clips/dont_peek"""
import json
import os
import sys


def D(who, do, at, **k):
    return dict(who=who, do=do, at=at, **k)


def S(at, on, size="medium", az=0, height="chest", **k):
    k.setdefault("world_az", True)
    return dict(at=at, on=on, size=size, az=az, height=height, **k)


B = []
WOODS, SNOW, MIRRORS, DOWN = "peek_woods", "peek_woods_snow", "peek_woods_mirrors", "peek_woods_down"
CUT = "peek_woods_cut"                   # Milo's cabin with its side wall taken away (the camera's way in)
MIST, NIGHT, SEPIA, SUN = "peek_mist", "peek_night", "peek_sepia", "peek_sunset"
RED, GOLD, WHITE, BLUE, GREEN = "#ef4444", "#facc15", "#ffffff", "#7dd3fc", "#a3e635"
BLIND, NECK = "pk_blind", "pk_neck"
IVY_W = ["pk_scarf", "pk_whistle"]


def beat(text, place, do, **k):
    k.setdefault("life", [0, 0])
    k.setdefault("look", MIST)
    k.setdefault("set", WOODS)
    do = list(do)
    for role, items in (k.pop("held", None) or {}).items():
        for it in items:
            it = [it, 0, None] if isinstance(it, str) else it
            h = D(role, "hold", it[1], item=it[0])
            if it[2] is not None:
                h["until"] = it[2]
            if it[0] == "water_bucket":
                h["arm"] = "down"
            do.insert(0, h)
    B.append(dict(text=text, place=place, do=do, **k))


def box(name, x, y, z, w=6, d=3, h=6):
    return {"name": name, "pos": [x, y, z], "size": [w, d, h]}


def cbox(name, x, y, z, w=3, d=3, h=3):
    """a box for a CLOSE shot: the framing puts a box's top third at eye level, so sink it by a third."""
    return box(name, x, y, z - h * 0.35, w, d, h)


def T(what, x, y, yaw=0, sc=1.0, z=0.0, tag="", **k):
    t = {"id": "pk_" + what.replace(":", "_") + tag + "_%d_%d" % (int(x * 10), int(y * 10)), "style": "pk:" + what,
         "at": [x, y, yaw], "scale": sc, "z": z}
    t.update(k)
    return t


def wear(roles, outside=True, ivy=None, milo_neck=False):
    """everyone outside wears a blindfold over the eyes; inside it hangs round the neck."""
    w = {}
    for r in roles:
        it = [BLIND if outside else NECK]
        if r == "milo" and milo_neck:
            it = [NECK]
        if r == "ivy":
            it = it + IVY_W
        if r == "milo":
            it = it + ["pk_whistle"]
        w[r] = it
    return w


# places
MDOOR = (-11.0, 2.0)                     # Milo's front door (cabin faces +x)
ROPE_Y = 1.1                             # walk beside Milo's rope (rope runs y ~0.2 from x -8.4 to the well)
IN = (-14.9, 3.0)                        # inside Milo's cabin (CUT set: the camera looks in from +y)
PEEP = (-12.9, 5.3)                      # at the peephole window, looking out (+x)
TREE = (7.0, 5.0)                        # Ivy's tree by the well
WSTOP = (7.0, -1.8)                      # where the Watcher stops, facing her tree (+y)
WS = 0.8                                 # Watcher scale (about 19 studs tall: taller than the cabins)
FACE_X = -90                             # yaw: facing +x
HOLD = {"rarm.swing": 70, "larm.swing": 20}
UP = {"head.nod": -28}
DOWNH = {"head.nod": 24}
GRAB = {"rarm.swing": 80, "head.nod": 6}
HEADHANDS = {"larm.swing": 150, "rarm.swing": 150, "head.nod": -6}
RAISE = {"rarm.swing": 120, "head.nod": -10}


def watcher(pose="idle", x=WSTOP[0], y=WSTOP[1], yaw=0, tag="", **k):
    return T("watcher" + (":" + pose if pose != "idle" else ""), x, y, yaw, WS, tag=tag, **k)


def wbox(name, x=WSTOP[0], y=WSTOP[1], zc=10.0, w=18, h=22):
    return box(name, x, y + 2.0, zc, w, 6, h)


def head_box(name, x=WSTOP[0], y=WSTOP[1]):
    return box(name, x, y + 2.3 * WS, 20.6 * WS - 3.6, 7, 3, 7)


# ================================================================== HOOK: a kid peeks and turns into a tree (frame 1)
HK = (4.0, 8.0)
beat("In these woods, if you open your eyes outside, you turn into a tree.",
     {"kid": [HK[0] - 6.0, HK[1] - 1.0, -70], "v1": [-6.5, ROPE_Y, FACE_X], "v2": [-4.5, ROPE_Y + 0.2, FACE_X]},
     [D("kid", "run", 0, to=[HK[0], HK[1]]), D("kid", "turn", "w6", yaw=15), D("kid", "face", 0, face="shock"),
      D("kid", "pose", 0, pose={"head.nod": -18, "arms.swing": (30, 30)}, keep=True),
      D("kid", "shock", "w7"), D("kid", "turkey", "w12", id="hooktree"),
      D("v1", "pose", 0, pose=HOLD, keep=True), D("v2", "pose", 0, pose=HOLD, keep=True)],
     wear={"kid": [NECK], "v1": [BLIND], "v2": [BLIND]},
     turkeys=[T("bark:1", HK[0], HK[1], 0, 0.75, show="w9", hide="w11"),
              T("bark:3", HK[0], HK[1], 0, 0.75, show="w11", hide="w12"),
              T("ptree:cap", HK[0], HK[1], 15, 0.55, tag="hook", show="w12")],
     signs=[{"text": "EYES OPEN!", "over": "kid", "show": 0, "hide": "w9", "color": RED}],
     sfx=[["wood_knock", "w9", 0.7], ["wood_knock", "w11", 0.8], ["whoosh", "w12", 0.6]],
     not_shown={"open": "the kid's blindfold is pulled down round his neck, eyes wide",
                "eyes": "his open eyes", "outside": "outside in the misty village",
                "tree": "bark climbs his legs, then he IS a tree with his cap in the branches"},
     frames=[box("kidtree", HK[0], HK[1], 4.5, 6, 3, 9)],
     shots=[S(0, "kid", "medium", -30, "chest", fov=62, follow=True), S("w6", "kid", "close", 15, "chest", fov=45),
            S("w12", "prop:kidtree", "medium", 10, "chest", fov=58)])
beat("You see, every tree in these woods used to be a person.", {}, [],
     signs=[{"text": "PEOPLE", "pos": [-27, 7, 14], "show": "w10", "color": GOLD, "size": 2.2}],
     not_shown={"tree": "the trees around the village have legs, arms up and faces",
                "person": "each has a person's shape, one with glasses, one with a scarf"},
     frames=[box("pt1", -27, 4, 7, 8, 6, 14), box("pt2", 21, -27, 7, 8, 6, 14), box("pt3", 31, -9, 7, 8, 6, 14)],
     shots=[S(0, "prop:pt2", "medium", 30, "chest", fov=55), S("w4", "prop:pt3", "medium", -60, "chest", fov=55),
            S("w8", "prop:pt1", "medium", 60, "chest", fov=55, move="push", amount=0.2)])
beat("Our cabins have black-painted windows.", {}, [],
     sfx=[["wood_knock", "w3", 0.4]],
     not_shown={"cabins": "the log cabins round the well",
                "black-painted": "every window painted solid black", "windows": "the windows"},
     frames=[box("cabD", 8.1, -15.5, 3.4, 11, 3, 8), cbox("winD", 10.9, -14.0, 2.7, 2.4, 1.5, 2.4)],
     shots=[S(0, "prop:cabD", "medium", 28, "chest", fov=55, move="push", amount=0.25)])
RP = {"v1": [-8.6, ROPE_Y, FACE_X], "v2": [-6.4, -0.8, FACE_X], "v3": [7.6, -9.6, 150]}
beat("Outside, everyone wears a blindfold and holds a rope from door to door.", RP,
     [D("v1", "walk", 0, to=[-6.6, ROPE_Y]), D("v2", "walk", 0, to=[-4.4, -0.8]),
      D("v3", "walk", 0, to=[5.0, -6.2]),
      D("v1", "pose", 0, pose=HOLD, keep=True), D("v2", "pose", 0, pose=HOLD, keep=True),
      D("v3", "pose", 0, pose=HOLD, keep=True)],
     wear=wear(RP),
     not_shown={"everyone": "the villagers outside", "blindfold": "a cloth tied over every villager's eyes",
                "rope": "hands on the knotted guide rope on posts", "door": "the rope runs from the cabin door to the well"},
     frames=[box("rope", -6.0, 0.6, 3.0, 7, 3, 5)],
     shots=[S(0, ["v1", "v2"], "medium", -45, "chest", fov=72, follow=True), S("w5", "v1", "close", -30, "chest", fov=60),
            S("w9", "prop:rope", "medium", -30, "chest", fov=60)])
# ================================================================== Ivy teaches Milo
IM = {"ivy": [-6.0, 1.6, -70], "milo": [-3.6, -2.0, -70]}
beat("My big sister Ivy taught me the ropes.", IM,
     [D("ivy", "pose", 0, pose=HOLD, keep=True, face="happy"), D("milo", "pose", 0, pose=HOLD, keep=True, face="happy"),
      D("ivy", "nod", "w5")],
     wear=wear(IM),
     signs=[{"text": "IVY", "over": "ivy", "show": "w3", "hide": "w6", "color": RED}],
     not_shown={"sister": "Ivy, red scarf, green jacket, braids", "ropes": "both with a hand on the rope"},
     shots=[S(0, ["ivy", "milo"], "medium", -55, "chest"), S("w3", "ivy", "close", -60, "chest")])
beat("\"Count the knots,\" she said.", IM,
     [D("ivy", "pose", 0, pose=HOLD, keep=True, face="happy"), D("milo", "pose", 0, pose=HOLD, keep=True, face="happy")],
     wear=wear(IM),
     signs=[{"text": "1, 2, 3...", "pos": [-5.6, 0.6, 4.4], "show": 0.2, "color": GOLD, "size": 1.2}],
     not_shown={"knots": "big knots tied along the rope", "Count": "her hand on a knot"},
     frames=[box("knots", -3.5, 0.5, 3.5, 12, 4, 7)],
     shots=[S(0, "prop:knots", "medium", 25, "chest", fov=58), S("w3", "ivy", "close", -60, "chest")])
beat("\"Ten knots to the well.\"", IM,
     [D("ivy", "point", 0.1, xy=[0, 0]), D("ivy", "face", 0, face="happy")],
     wear=wear(IM),
     signs=[{"text": "10 KNOTS", "pos": [-3, 1, 7], "show": 0, "color": GOLD, "size": 1.8}],
     not_shown={"Ten": "the rope's ten knots run to the well", "well": "the stone well with its little roof"},
     frames=[box("tw", -3.5, 0.5, 3.5, 12, 4, 7)],
     shots=[S(0, "prop:tw", "medium", 25, "chest", fov=58)])
IN2 = {"ivy": [IN[0] - 2.6, IN[1], 0], "milo": [IN[0] + 1.6, IN[1], 0]}
beat("She carved us bird whistles.", IN2,
     [D("ivy", "face", 0, face="grin"), D("ivy", "pose", 0, pose=HOLD, keep=True), D("milo", "face", 0, face="joy"),
      D("milo", "hop", "w3")],
     wear=wear(IN2, outside=False), set=CUT,
     turkeys=[T("whistle", IN[0] - 0.9, IN[1] + 1.9, 0, 0.8, z=3.0)],
     not_shown={"carved": "a carved wooden bird whistle", "whistles": "each of them wears one on a string",
                "bird": "the whistle is shaped like a little bird"},
     frames=[cbox("wh", IN[0] - 0.9, IN[1] + 1.9, 3.0, 1.8, 1.5, 1.4)],
     shots=[S(0, ["ivy", "milo"], "medium", 0, "chest", fov=66), S("w2", "ivy", "close", 10, "chest", fov=55)])
beat("Two whistles means \"I'm safe.\"", IN2,
     [D("ivy", "pose", 0, pose={"rarm.swing": 120, "head.nod": -4}, keep=True, face="happy"),
      D("ivy", "hop", "w1"), D("ivy", "hop", "w3")],
     wear=wear(IN2, outside=False), set=CUT,
     signs=[{"text": "TWEET!", "over": "ivy", "show": 0.1, "hide": 0.7, "color": GOLD},
            {"text": "TWEET!", "over": "ivy", "show": 0.75, "color": GOLD},
            {"text": "SAFE", "pos": [IN[0] - 2.3, IN[1] + 1.0, 6.6], "show": "w3", "color": GREEN, "size": 1.4}],
     sfx=[["whistle", 0.1, 0.5], ["whistle", 0.75, 0.5]],
     not_shown={"Two": "two TWEETs", "safe": "SAFE"},
     shots=[S(0, "ivy", "close", 0, "chest", fov=55)])
# ================================================================== Ivy goes for water and is gone
beat("One morning, Ivy went for water.", {"ivy": [-7.6, ROPE_Y, FACE_X], "milo": [MDOOR[0] + 0.6, MDOOR[1] + 0.6, FACE_X]},
     [D("ivy", "walk", 0, to=[-3.6, ROPE_Y]), D("ivy", "pose", 0, pose=HOLD, keep=True),
      D("milo", "face", 0, face="happy")],
     wear={"ivy": [BLIND] + IVY_W, "milo": [NECK, "pk_whistle"]},
     held={"ivy": ["water_bucket"]},
     not_shown={"morning": "morning mist", "water": "she carries the wooden water bucket along the rope"},
     shots=[S(0, "ivy", "medium", -60, "chest", follow=True), S("w4", "milo", "close", -70, "chest")])
beat("I heard one whistle.", {"milo": [MDOOR[0] + 0.6, MDOOR[1] + 0.6, FACE_X]},
     [D("milo", "face", 0, face="worried"), D("milo", "look", "w2", turn=-20)],
     wear={"milo": [NECK, "pk_whistle"]},
     signs=[{"text": "tweet...", "pos": [0, 0, 7], "show": "w2", "color": GOLD, "size": 1.4}],
     sfx=[["whistle", "w2", 0.35]],
     not_shown={"one": "a single faint tweet from the fog", "whistle": "tweet...", "heard": "Milo listens"},
     frames=[box("fogw", 0, 0, 4, 10, 6, 8)],
     shots=[S(0, "milo", "close", -70, "chest"), S("w2", "prop:fogw", "medium", 0, "chest", fov=55)])
beat("Then nothing.", {}, [],
     turkeys=[T("bucket", 1.5, 3.4, 20, 1.0)],
     not_shown={"nothing": "the empty well in the fog, her bucket left on the ground"},
     frames=[box("emp", 0.5, 1.5, 3, 10, 6, 7)],
     shots=[S(0, "prop:emp", "medium", 15, "chest", fov=55, move="push", amount=0.2)])
beat("Next day, there was a new tree by the well, with her red scarf in its branches.", {},
     [], turkeys=[T("ptree:scarf", TREE[0], TREE[1], -20, 0.9)],
     signs=[{"text": "NEXT DAY", "pos": [2, 4, 12], "show": 0, "hide": "w2", "color": BLUE, "size": 2.0}],
     not_shown={"tree": "a new person-shaped tree beside the well", "well": "the well beside it",
                "scarf": "Ivy's red striped scarf round the trunk", "branches": "a scarf tail caught in a branch"},
     frames=[box("nt", 4.0, 3.0, 6, 12, 6, 12), cbox("scarf", TREE[0], TREE[1] + 0.8, 6.8, 3.0, 2, 3.4)],
     shots=[S(0, "prop:nt", "medium", 10, "chest", fov=58), S("w9", "prop:scarf", "close", 0, "chest", fov=42)])
GV = {"gp": [3.6, 9.4, 10], "v1": [10.2, 9.2, -10], "v2": [6.9, 10.2, 0]}
beat("Everyone said she was gone.", GV,
     [D(r, "pose", 0, pose=DOWNH, keep=True, face="sad") for r in GV],
     wear=wear(GV), turkeys=[T("ptree:scarf", TREE[0], TREE[1], -20, 0.9)],
     not_shown={"Everyone": "Grandpa and the neighbours, heads bowed by her tree", "gone": "sad faces"},
     shots=[S(0, list(GV), "medium", 0, "chest"), S("w3", "gp", "close", 0, "chest")])
beat("But I had to see what did it.", {"milo": [-13.8, 4.2, -40]},
     [D("milo", "face", 0, face="sus"), D("milo", "nod", "w3")],
     wear={"milo": [NECK, "pk_whistle"]}, set=CUT,
     not_shown={"see": "Milo, determined, by the painted-black window"},
     shots=[S(0, "milo", "close", -15, "chest", fov=55)])
BK = (-5.6, 2.8)
beat("So I put a bucket of water outside, and watched its reflection from the window.",
     {"milo": [-8.6, 4.4, FACE_X]},
     [D("milo", "walk", 0, to=[-7.6, 4.6]), D("milo", "pose", "w3", pose={"torso.pitch": 20, "rarm.swing": 50}),
      D("milo", "face", 0, face="worried")],
     wear={"milo": [BLIND, "pk_whistle"]}, held={"milo": [["water_bucket", 0, "w4"]]},
     turkeys=[T("bucket", BK[0], BK[1], 0, 1.0, show="w4")],
     sfx=[["wood_knock", "w4", 0.5]],
     not_shown={"bucket": "the wooden bucket set down on the porch step", "water": "water in it",
                "reflection": "the water mirrors the sky", "window": "the black window with a little scraped hole",
                "watched": "Milo's eye at the peephole"},
     frames=[box("bk", BK[0], BK[1], 1.0, 2.5, 2.5, 2.2), cbox("peep", -11.9, 5.3, 3.5, 2, 3, 2.4)],
     shots=[S(0, "milo", "medium", -70, "chest", follow=True), S("w4", "prop:bk", "close", -20, "high", el=55, fov=45),
            S("w11", "prop:bk", "close", -60, "high", el=60, fov=40)])
# ================================================================== the Watcher
beat("The birds went quiet.", {}, [],
     sfx=[["bird", 0.0, 0.5], ["bird", 0.35, 0.35]],
     not_shown={"birds": "birds over the treetops fly off", "quiet": "the forest goes still in the fog"},
     frames=[box("tops", 0, -30, 16, 40, 10, 18)],
     shots=[S(0, "prop:tops", "wide", 0, "chest", el=8, fov=62)])
WIN = [["w0", 3.0, -30.0], ["w5", 4.5, -20.0]]
beat("Something stepped out of the fog.", {},
     [], turkeys=[watcher("idle", 3.0, -32.0, 0, tag="in", walk=WIN, speed=4.0)],
     sfx=[["growl", 0.1, 0.4], ["step_grass", "w2", 0.9]],
     not_shown={"Something": "a huge shape with glowing eyes", "fog": "it walks out of the thick mist"},
     frames=[box("in", 3.5, -24, 10, 16, 8, 22)],
     shots=[S(0, "prop:in", "wide", 0, "chest", el=6, fov=60, move="push", amount=0.2)])
beat("Taller than the cabins.", {},
     [], turkeys=[watcher("idle", 4.5, -20.0, 0, tag="tall")],
     not_shown={"Taller": "it towers over cabin D", "cabins": "the cabin roofs below it"},
     frames=[box("tall", 7, -18, 10, 20, 8, 22)],
     shots=[S(0, "prop:tall", "wide", -20, "ground", el=-8, fov=66)])
beat("Made of branches.", {},
     [], turkeys=[watcher("idle", 4.5, -18.0, 0, tag="br")],
     not_shown={"branches": "legs, arms and twig fingers made of branches"},
     frames=[box("legs", 4.5, -15.5, 7, 9, 4, 9)],
     shots=[S(0, "prop:legs", "medium", 20, "chest", fov=52)])
BLINKS = [(0.0, 0.35), (0.35, 0.5), (0.5, 0.9), (0.9, 1.05), (1.05, 9.0)]
beat("Covered in eyes, all blinking.", {},
     [], turkeys=[watcher("idle", 4.5, -17.0, 0, tag="eyes")] +
                 [T("bigeye" + (":shut" if k % 2 else ""), 4.5, -6.0, 0, 0.7, z=12.0, tag="b%d" % k,
                    show=a, hide=b) for k, (a, b) in enumerate(BLINKS)],
     sfx=[["squeak", "w3", 0.3]],
     not_shown={"eyes": "dozens of glowing yellow eyes all over it", "blinking": "a huge eye blinks shut and open"},
     frames=[box("eyes", 4.5, -14.5, 13, 6, 4, 9), box("big", 4.5, -5.6, 12, 4, 3, 4)],
     shots=[S(0, "prop:eyes", "medium", 0, "chest", fov=50), S("w3", "prop:big", "close", 0, "chest", fov=45)])
WALK2 = [["w0", 5.5, -12.0], ["w4", WSTOP[0], WSTOP[1]]]
beat("It walked to Ivy's tree...", {},
     [], turkeys=[watcher("idle", 5.5, -12.0, 0, tag="walk", walk=WALK2, speed=4.0),
                  T("ptree:scarf", TREE[0], TREE[1], -20, 0.9)],
     sfx=[["step_grass", 0.2, 0.9], ["step_grass", 0.7, 0.9]],
     not_shown={"walked": "it stalks across the clearing past the well", "tree": "to the tree with the red scarf"},
     frames=[box("wk", 6, -3, 9, 18, 10, 20)],
     shots=[S(0, "prop:wk", "wide", -30, "chest", fov=62)])
beat("and watered it.", {},
     [], turkeys=[watcher("water", tag="wat"), T("ptree:scarf", TREE[0], TREE[1], -20, 0.9)],
     sfx=[["cloth", 0.1, 0.4]],
     not_shown={"watered": "it tips a tin watering can over her tree"},
     frames=[box("wat", 8.5, 3.5, 8, 9, 5, 9)],
     shots=[S(0, "prop:wat", "medium", -40, "chest", fov=55)])
beat("Then I heard two whistles.", {"milo": [-13.6, 4.6, -50]},
     [D("milo", "face", 0, face="shock"), D("milo", "shock", "w3")],
     wear={"milo": [NECK, "pk_whistle"]}, set=CUT,
     frames=[cbox("peep2", -11.9, 5.3, 3.5, 2, 3, 2.4)],
     signs=[{"text": "TWEET!", "over": "milo", "show": "w3", "hide": "w3+0.35", "color": GOLD},
            {"text": "TWEET!", "over": "milo", "show": "w3+0.4", "color": GOLD}],
     sfx=[["whistle", "w3", 0.35], ["whistle", "w3+0.4", 0.35]],
     not_shown={"two": "two TWEETs", "heard": "Milo hears them, shocked", "whistles": "TWEET! TWEET!"},
     shots=[S(0, "milo", "close", 10, "chest", fov=55)])
beat("From inside the tree.", {},
     [], turkeys=[T("ptree:scarf", TREE[0], TREE[1], -20, 0.9)],
     signs=[{"text": "TWEET TWEET", "pos": [TREE[0], TREE[1] + 1.5, 6.5], "show": 0.1, "color": GOLD, "size": 1.2}],
     not_shown={"inside": "the sound comes from the trunk", "tree": "Ivy's tree with the scarf"},
     frames=[cbox("tr", TREE[0], TREE[1] + 0.8, 6.2, 3.5, 2, 5)],
     shots=[S(0, "prop:tr", "close", -10, "chest", fov=45, move="push", amount=0.25)])
beat("Ivy was alive.", {"milo": [-14.0, 4.0, -20]},
     [D("milo", "face", 0, face="teary"), D("milo", "hop", "w2")],
     wear={"milo": [NECK, "pk_whistle"]}, set=CUT,
     signs=[{"text": "ALIVE", "over": "milo", "show": "w2", "color": GREEN}],
     not_shown={"alive": "ALIVE: Milo's teary joy"},
     shots=[S(0, "milo", "close", -10, "chest", fov=55)])
# ================================================================== Grandpa
GP = {"milo": [IN[0] + 1.6, IN[1] + 1.2, -10], "gp": [IN[0] - 2.4, IN[1] + 1.2, -50]}
beat("I grabbed my blindfold.", GP,
     [D("milo", "pose", 0, pose=HEADHANDS, keep=True, face="angry"), D("gp", "face", 0, face="worried")],
     wear=wear(GP, outside=False), set=CUT,
     not_shown={"blindfold": "Milo pulls the cloth up from his neck, ready to go"},
     shots=[S(0, "milo", "close", -5, "chest", fov=55)])
beat("Grandpa grabbed my arm.", GP,
     [D("gp", "pose", 0.1, pose=GRAB, keep=True, face="worried"), D("milo", "face", 0, face="shock"),
      D("milo", "pose", 0, pose=HEADHANDS, keep=True)],
     wear=wear(GP, outside=False), set=CUT, sfx=[["cloth", "w2", 0.6]],
     not_shown={"Grandpa": "Grandpa, white beard", "arm": "his hand shoots out to Milo's arm"},
     shots=[S(0, ["gp", "milo"], "medium", -10, "chest", fov=80)])
beat("\"Don't. It wants you to look.\"", GP,
     [D("gp", "pose", 0, pose=GRAB, keep=True, face="angry"), D("gp", "nod", "w1")],
     wear=wear(GP, outside=False), set=CUT,
     not_shown={"look": "Grandpa warns him, stern"},
     shots=[S(0, "gp", "close", -20, "chest", fov=55)])
beat("\"You knew she was alive?\"", GP,
     [D("milo", "face", 0, face="shock"), D("milo", "shock", "w1"), D("gp", "face", 0, face="sad")],
     wear=wear(GP, outside=False), set=CUT,
     not_shown={"alive": "Milo, shocked, turns on him"},
     shots=[S(0, "milo", "close", -5, "chest", fov=55)])
beat("\"They're all alive.\"", GP,
     [D("gp", "pose", 0, pose=DOWNH, keep=True, face="sad")],
     wear=wear(GP, outside=False), set=CUT,
     not_shown={"alive": "all the people-trees out in the woods", "all": "every person-shaped tree"},
     frames=[box("pts", 31, -9, 8, 10, 6, 14)],
     shots=[S(0, "gp", "close", -20, "chest", fov=55), S("w2", "prop:pts", "medium", -70, "chest", fov=60)])
# ================================================================== flashback (sepia, snow)
YG = (2.0, 9.0)
beat("\"When I was your age, my mirror fell in the snow.", {"yg": [YG[0], YG[1], 20]},
     [D("yg", "face", 0, face="terror"), D("yg", "fall", "w5", direction=-1)],
     wear={"yg": [BLIND]}, set=SNOW, look=SEPIA, life=[0, 0],
     held={"yg": [["peek_mirror", 0, "w6"]]}, turkeys=[T("mirror", YG[0] + 1.6, YG[1] + 1.0, 180, 1.0, show="w6")],
     signs=[{"text": "LONG AGO", "pos": [YG[0], YG[1] + 1, 8], "show": 0, "hide": "w4", "color": GOLD, "size": 1.6}],
     sfx=[["bodyfall", "w6", 0.6]],
     not_shown={"age": "young Grandpa, a kid, blindfolded in the snow, old-photo colours",
                "mirror": "a framed mirror slips from his hands", "snow": "snowy village, snow on the roofs",
                "fell": "he slips and falls"},
     frames=[box("ym", YG[0] + 1.6, YG[1] + 1.0, 1.0, 3.0, 2.5, 2.2)],
     shots=[S(0, "yg", "medium", 15, "chest"), S("w7", "prop:ym", "close", 10, "high", el=35, fov=45)])
FB = (YG[0] + 1.6, YG[1] - 9.0)
beat("The Watcher saw its own eyes, screamed, and ran.", {"yg": [YG[0], YG[1], 20, 0]},
     [D("yg", "face", 0, face="terror")],
     wear={"yg": [BLIND]}, set=SNOW, look=SEPIA,
     turkeys=[T("mirror", YG[0] + 3.4, YG[1] - 0.6, 180, 1.6),
              T("bigeye", YG[0] + 3.4, YG[1] - 0.85, 180, 0.28, z=1.4, tag="refl", hide="w5"),
              watcher("idle", FB[0], FB[1], 0, tag="fbsee", hide="w5"),
              watcher("scream", FB[0], FB[1], 0, tag="fbscr", show="w5", hide="w8"),
              watcher("shut", FB[0], FB[1], 180, tag="fbrun", show="w8",
                      walk=[["w8", FB[0], FB[1]], ["w8+1.2", FB[0] + 2, FB[1] - 16]], speed=12.0)],
     sfx=[["growl", "w5", 0.8], ["whoosh", "w8", 0.6]],
     not_shown={"Watcher": "the eye-covered tree monster in the snow", "eyes": "its eye reflected in the fallen mirror",
                "own": "its own eye in the glass", "screamed": "mouth wide, every eye shut",
                "ran": "it turns and runs off into the trees"},
     frames=[cbox("fbm", YG[0] + 3.4, YG[1] - 0.6, 1.4, 2.6, 2, 2.8), box("fbw", FB[0], FB[1] + 2, 11, 16, 6, 22)],
     shots=[S(0, "prop:fbm", "medium", 200, "chest", el=10, fov=50), S("w4", "prop:fbw", "wide", 0, "chest", fov=62)])
TB = [(-8.0, 12.0), (0.0, 14.5), (8.0, 12.0)]
beat("And three trees turned back into people.\"", {"p1": [TB[0][0], TB[0][1] + 2.4, 10], "p2": [TB[1][0], TB[1][1] + 2.4, 0],
                                                     "p3": [TB[2][0], TB[2][1] + 2.4, -10]},
     [D(r, "hide", 0) for r in ("p1", "p2", "p3")] + [D(r, "show", "w4+0.15") for r in ("p1", "p2", "p3")] +
     [D(r, "hop", "w5") for r in ("p1", "p2", "p3")] + [D(r, "face", 0, face="joy") for r in ("p1", "p2", "p3")],
     set=SNOW, look=SEPIA, wear={"p1": [NECK], "p2": [NECK], "p3": [NECK]},
     turkeys=[T("ptree", x, y, 0, 0.6, tag="c%d" % i, hide="w4") for i, (x, y) in enumerate(TB)] +
             [T("ptree:open", x, y, 0, 0.6, tag="o%d" % i, show="w4") for i, (x, y) in enumerate(TB)],
     sfx=[["wood_knock", "w4", 0.9], ["ui_pop", "w4+0.15", 0.6]],
     signs=[{"text": "x3", "pos": [0, 13, 9], "show": "w1", "color": GOLD, "size": 1.8}],
     not_shown={"three": "three people-trees", "trees": "people-trees", "people": "people step out of the split trunks",
                "turned": "the trunks crack open with light inside"},
     frames=[box("tb", 0, 13.0, 4.0, 22, 5, 8)],
     shots=[S(0, "prop:tb", "medium", 0, "chest", fov=60)])
beat("\"So it's scared of itself,\" I said.", {"milo": [IN[0], IN[1], 0]},
     [D("milo", "face", 0, face="smug"), D("milo", "nod", "w3")],
     wear={"milo": [NECK, "pk_whistle"]}, set=CUT,
     signs=[{"text": "SCARED OF ITSELF", "over": "milo", "show": "w2", "color": GOLD}],
     not_shown={"scared": "Milo works it out: SCARED OF ITSELF", "itself": "the idea in big letters"},
     shots=[S(0, "milo", "close", 0, "chest", fov=55)])
# ================================================================== the mirror plan (night)
VG = {"milo": [-8.5, 2.0, -60], "v1": [-10.9, 6.0, -60], "v2": [-6.7, -1.1, -60], "v3": [-4.9, -4.2, -60]}
beat("That night, the whole village gave me their mirrors.", VG,
     [D("milo", "face", 0, face="happy")] + [D(r, "face", 0, face="happy") for r in ("v1", "v2", "v3")],
     wear=dict(wear(["v1", "v2", "v3"]), milo=[NECK, "pk_whistle"]), look=NIGHT,
     held={"v1": ["peek_mirror"], "v2": ["peek_mirror"], "v3": ["peek_mirror"], "milo": ["peek_mirror"]},
     signs=[{"text": "THAT NIGHT", "pos": [-7, 2, 9], "show": 0, "hide": "w3", "color": BLUE, "size": 1.8}],
     not_shown={"night": "night, lanterns lit", "village": "the neighbours at Milo's porch, blindfolded",
                "mirrors": "each hands Milo a framed mirror", "gave": "holding their mirrors out to him"},
     shots=[S(0, ["milo", "v1", "v2"], "medium", -60, "chest", fov=76), S("w6", "milo", "close", -60, "chest")])
HG = {"milo": [-4.2, ROPE_Y + 0.4, FACE_X], "v1": [5.0, 5.0, 135], "v2": [-2.0, -5.5, -30]}
beat("We hung them around the well, counting knots, and waited.", HG,
     [D("milo", "walk", 0, to=[-3.0, ROPE_Y + 0.4]), D("milo", "pose", 0, pose=HOLD, keep=True)] +
     [D(r, "pose", 0, pose=HOLD, keep=True) for r in ("v1", "v2")] +
     [D(r, "face", "w9", face="worried") for r in HG],
     wear=wear(HG), set=MIRRORS, look=NIGHT,
     signs=[{"text": "8, 9, 10...", "over": "milo", "show": "w5", "hide": "w8", "color": GOLD}],
     not_shown={"hung": "mirrors on posts all round the well", "well": "the well in the middle",
                "counting": "Milo's hand on the rope knots", "knots": "the knots on the rope", "waited": "they wait, tense"},
     frames=[box("ring", 0, 0, 3.5, 16, 14, 7)],
     shots=[S(0, "prop:ring", "wide", 15, "high", el=25, fov=60), S("w5", "milo", "medium", -40, "chest", follow=True)])
beat("The Watcher came.", {},
     [], set=MIRRORS, look=NIGHT,
     turkeys=[watcher("idle", 0.0, -24.0, 0, tag="came", walk=[["w0", 0.0, -24.0], ["w3+0.6", 0.0, -13.0]], speed=6.0)],
     sfx=[["growl", 0.1, 0.7], ["step_grass", 0.5, 1.0]],
     not_shown={"Watcher": "the eye-tree strides out of the night fog toward the well"},
     frames=[box("came", 0, -14, 10, 18, 8, 22)],
     shots=[S(0, "prop:came", "medium", 15, "chest", el=4, fov=55)])
beat("It pulled down every mirror, one by one, with its eyes shut.", {},
     [], set=MIRRORS, look=NIGHT,
     turkeys=[watcher("reach", 0.0, -11.0, 0, tag="pull", hide="w8"), watcher("shut", 0.0, -11.0, 0, tag="pshut", show="w8")],
     sfx=[["wood_knock", "w2", 0.6], ["wood_knock", "w4", 0.6], ["wood_knock", "w6", 0.6], ["metal", "w3", 0.3]],
     not_shown={"pulled": "branch hands reach down to the mirrors on their posts", "mirror": "the hung mirrors",
                "one": "one after another", "shut": "every one of its eyes shut tight", "eyes": "shut eyes"},
     frames=[box("pull", 0, -5, 6, 16, 8, 12), head_box("hshut", 0.0, -11.0)],
     shots=[S(0, "prop:pull", "medium", 15, "chest", fov=60), S("w8", "prop:hshut", "close", 0, "chest", fov=45)])
beat("It was too smart.", {},
     [], set=DOWN, look=NIGHT, turkeys=[watcher("shut", 0.0, -9.0, 0, tag="smart")],
     not_shown={"smart": "mirrors lie face-down in the dirt, the monster's eyes still shut"},
     frames=[box("dn", 0, -4, 6, 10, 8, 12)],
     shots=[S(0, "prop:dn", "medium", 15, "chest", el=15, fov=64)])
beat("I had one mirror left.", {"milo": [IN[0], IN[1], 0]},
     [D("milo", "face", 0, face="worried"), D("milo", "pose", 0, pose={"rarm.swing": 95}, keep=True)],
     wear={"milo": [NECK, "pk_whistle"]}, look=NIGHT, set=CUT, held={"milo": ["pocket_mirror"]},
     signs=[{"text": "ONE LEFT", "over": "milo", "show": "w2", "color": GOLD}],
     not_shown={"one": "ONE LEFT", "mirror": "a little mirror in his hand"},
     shots=[S(0, "milo", "close", 0, "chest", fov=55)])
beat("My little pocket one.", {"milo": [IN[0], IN[1], 0]},
     [D("milo", "face", 0, face="worried"), D("milo", "pose", 0, pose={"rarm.swing": 95}, keep=True)],
     wear={"milo": [NECK, "pk_whistle"]}, look=NIGHT, set=CUT, held={"milo": ["pocket_mirror"]},
     not_shown={"pocket": "the small round brass pocket mirror held up by his face", "little": "small, in his hand"},
     shots=[S(0, "milo", "close", 25, "chest", fov=50)])
beat("So I did the one thing you never do.", {"milo": [-9.6, 2.4, FACE_X]},
     [D("milo", "walk", 0, to=[-4.0, 3.5]), D("milo", "face", 0, face="angry")],
     wear={"milo": [BLIND, "pk_whistle"]}, look=NIGHT, set=DOWN, held={"milo": ["pocket_mirror"]},
     turkeys=[watcher("shut", 0.0, -9.0, 0, tag="never")],
     not_shown={"never": "Milo walks out toward the monster", "thing": "he steps out into the night alone"},
     shots=[S(0, "milo", "close", -60, "chest", fov=55), S("w4", "milo", "medium", -70, "chest", fov=70, follow=True)])
MS = (-4.0, 3.5)
beat("I took off my blindfold.", {"milo": [MS[0], MS[1], -120]},
     [D("milo", "pose", 0, pose=HEADHANDS), D("milo", "pose", "w3", pose={"rarm.swing": 30}, keep=True),
      D("milo", "face", 0, face="terror")],
     wear={"milo": [NECK, "pk_whistle"]}, look=NIGHT, set=DOWN, held={"milo": ["pocket_mirror"]},
     sfx=[["cloth", "w2", 0.8]],
     not_shown={"blindfold": "the cloth pulled down off his eyes", "took": "eyes open, outside"},
     shots=[S(0, "milo", "close", -100, "chest", fov=48)])
beat("It turned, and opened every eye.", {},
     [], look=NIGHT, set=DOWN,
     turkeys=[watcher("shut", 0.0, -9.0, 0, tag="turn", hide="w3"), watcher("idle", 0.0, -9.0, 0, tag="open", show="w3")],
     sfx=[["growl", "w3", 0.9]],
     not_shown={"turned": "the giant head turns toward Milo", "opened": "every eye snaps open, glowing",
                "eye": "dozens of glowing eyes"},
     frames=[head_box("hopen", 0.0, -9.0), box("body", 0, -7, 12, 12, 5, 16)],
     shots=[S(0, "prop:hopen", "close", 0, "chest", fov=46), S("w3", "prop:body", "medium", 0, "chest", fov=55)])
beat("My feet turned to bark.", {"milo": [MS[0], MS[1], -120]},
     [D("milo", "face", 0, face="terror"), D("milo", "pose", 0, pose=DOWNH, keep=True)],
     wear={"milo": [NECK, "pk_whistle"]}, look=NIGHT, set=DOWN, held={"milo": ["pocket_mirror"]},
     turkeys=[T("bark:1", MS[0], MS[1], 0, 0.6, show="w2")],
     sfx=[["wood_knock", "w2", 0.9]],
     not_shown={"feet": "his feet", "bark": "rough bark grows over his shoes, roots grip the ground"},
     shots=[S(0, "milo", "medium", -60, "ground", fov=60)])
beat("Then my knees.", {"milo": [MS[0], MS[1], -120]},
     [D("milo", "face", 0, face="terror")],
     wear={"milo": [NECK, "pk_whistle"]}, look=NIGHT, set=DOWN, held={"milo": ["pocket_mirror"]},
     turkeys=[T("bark:2", MS[0], MS[1], 0, 0.6)],
     sfx=[["wood_knock", 0.2, 0.9]],
     not_shown={"knees": "the bark climbs past his knees"},
     shots=[S(0, "milo", "medium", -60, "chest")])
beat("\"Hey!\"", {"milo": [MS[0], MS[1], -120]},
     [D("milo", "face", 0, face="angry"), D("milo", "pose", 0, pose=RAISE, keep=True)],
     wear={"milo": [NECK, "pk_whistle"]}, look=NIGHT, set=DOWN, held={"milo": ["pocket_mirror"]},
     turkeys=[T("bark:2", MS[0], MS[1], 0, 0.6)],
     not_shown={"Hey": "Milo yells"},
     shots=[S(0, "milo", "close", -110, "chest", fov=48)])
beat("I yelled, holding up the mirror.", {"milo": [MS[0], MS[1], -120]},
     [D("milo", "face", 0, face="angry"), D("milo", "pose", 0, pose=RAISE, keep=True)],
     wear={"milo": [NECK, "pk_whistle"]}, look=NIGHT, set=DOWN, held={"milo": ["pocket_mirror"]},
     turkeys=[T("bark:2", MS[0], MS[1], 0, 0.6)],
     not_shown={"yelled": "mouth wide", "mirror": "the pocket mirror held high toward the monster",
                "holding": "arm up"},
     shots=[S(0, "milo", "medium", -70, "chest")])
beat("\"Look at YOU!\"", {"milo": [MS[0], MS[1], -120]},
     [D("milo", "face", 0, face="angry"), D("milo", "pose", 0, pose=RAISE, keep=True)],
     wear={"milo": [NECK, "pk_whistle"]}, look=NIGHT, set=DOWN, held={"milo": ["pocket_mirror"]},
     turkeys=[T("bark:2", MS[0], MS[1], 0, 0.6), watcher("idle", 0.0, -9.0, 0, tag="look")],
     signs=[{"text": "LOOK!", "over": "milo", "show": 0, "color": RED}],
     not_shown={"YOU": "the monster towering over him, all eyes on the mirror"},
     shots=[S(0, "milo", "close", -100, "chest", fov=55)])
beat("It saw a hundred eyes staring back.", {},
     [], look=NIGHT, set=DOWN,
     turkeys=[T("mirroreyes", 4.5, 9.0, 180, 0.9, z=3.0)],
     sfx=[["ui_glitch", "w3", 0.5]],
     not_shown={"hundred": "the mirror full of glowing eyes", "eyes": "its own eyes reflected", "staring": "all staring back"},
     frames=[cbox("mir", 4.5, 8.9, 3.0, 6, 2, 6)],
     shots=[S(0, "prop:mir", "close", 180, "chest", fov=45, move="push", amount=0.3)])
beat("It screamed.", {},
     [], look=NIGHT, set=DOWN, turkeys=[watcher("scream", 0.0, -9.0, 0, tag="scr")],
     sfx=[["growl", 0.0, 1.0], ["boom", 0.1, 0.5]],
     not_shown={"screamed": "jaws wide, splinter teeth, arms flung up"},
     frames=[head_box("scr", 0.0, -9.0)],
     shots=[S(0, "prop:scr", "close", 0, "chest", fov=52)])
beat("Every eye slammed shut.", {},
     [], look=NIGHT, set=DOWN,
     turkeys=[T("bigeye", 4.5, 9.0, 0, 0.7, z=4.0, tag="slam", hide="w2"),
              T("bigeye:shut", 4.5, 9.0, 0, 0.7, z=4.0, tag="slamS", show="w2"),
              watcher("shut", 0.0, -9.0, 0, tag="slam2", show="w2")],
     sfx=[["punch", "w2", 0.8]],
     not_shown={"eye": "a giant eye", "slammed": "it SLAMS shut", "shut": "bark lids clamped closed",
                "Every": "every eye on its body shut"},
     frames=[cbox("slam", 4.5, 9.3, 4, 4.5, 3, 4.5), box("shutb", 0, -6.5, 12, 12, 5, 16)],
     shots=[S(0, "prop:slam", "close", 0, "chest", fov=45), S("w3", "prop:shutb", "medium", 0, "chest", fov=55)])
beat("And it shrank, and shrank, into a tiny seed.", {},
     [], look=NIGHT, set=DOWN,
     turkeys=[watcher("shut", 0.0, -9.0, 0, tag="shrink", hide="w7", scale_keys=[[0, 1.0], ["w2", 0.55], ["w4", 0.2],
                                                                                  ["w6+0.3", 0.02]]),
              T("seed", 0.0, -9.0, 0, 1.4, show="w6+0.2")],
     sfx=[["whoosh", "w1", 0.6], ["whoosh", "w3", 0.6], ["ui_pop", "w7", 0.7]],
     not_shown={"shrank": "it shrinks smaller and smaller", "tiny": "down to a tiny seed", "seed": "a little acorn-seed"},
     frames=[box("shr", 0, -7, 6, 14, 6, 14), cbox("sd", 0, -8.6, 0.8, 2.4, 2, 1.8)],
     shots=[S(0, "prop:shr", "medium", 20, "high", el=12, fov=58), S("w6", "prop:sd", "close", 0, "high", el=25, fov=40)])
# ================================================================== everyone comes back (sunrise)
beat("The bark fell off my legs.", {"milo": [MS[0], MS[1], -60]},
     [D("milo", "face", 0, face="joy"), D("milo", "hop", "w4")],
     wear={"milo": [NECK, "pk_whistle"]}, look=SUN, set=DOWN, held={"milo": ["pocket_mirror"]},
     turkeys=[T("bark:2", MS[0], MS[1], 0, 0.6, hide="w2")],
     sfx=[["wood_knock", "w2", 0.9]],
     not_shown={"bark": "the bark cracks and drops away", "legs": "his legs free again", "fell": "falls off"},
     shots=[S(0, "milo", "medium", -40, "chest")])
OPEN = [(-27.0, 4.0), (-25.0, -18.0), (-14.0, -30.0), (2.0, -32.0), (21.0, -27.0), (31.0, -9.0), (32.0, 4.0),
        (-31.0, 22.0), (-18.0, 26.0), (30.0, 26.0)]
STEP = [(-12.0, 12.0, 20), (12.0, 10.0, -20), (-14.0, -8.0, 40), (14.0, -10.0, -40), (0.0, 14.0, 0)]
beat("Then the whole forest cracked open, and people stepped out of every trunk.",
     {"s%d" % i: [x, y, yw] for i, (x, y, yw) in enumerate(STEP)},
     [D("s%d" % i, "hide", 0) for i in range(len(STEP))] + [D("s%d" % i, "show", "w8+0.1") for i in range(len(STEP))] +
     [D("s%d" % i, "hop", "w9") for i in range(len(STEP))] + [D("s%d" % i, "face", 0, face="joy") for i in range(len(STEP))],
     look=SUN, set=DOWN, wear={"s%d" % i: [NECK] for i in range(len(STEP))},
     turkeys=[T("ptree", x, y - 2.6, yw, 0.6, tag="sc%d" % i, hide="w5") for i, (x, y, yw) in enumerate(STEP)] +
             [T("ptree:open", x, y - 2.6, yw, 0.6, tag="so%d" % i, show="w5") for i, (x, y, yw) in enumerate(STEP)],
     sfx=[["wood_knock", "w5", 1.0], ["wood_knock", "w5+0.2", 0.8], ["ui_pop", "w8+0.1", 0.6]],
     not_shown={"forest": "the people-trees all round the village", "cracked": "trunks split open with warm light",
                "people": "villagers step out of the trunks, cheering", "trunk": "split trunks",
                "every": "everywhere you look"},
     frames=[box("open", 0, 2, 5, 34, 26, 10)],
     shots=[S(0, "prop:open", "wide", 10, "high", el=22, fov=64), S("w8", "s4", "medium", 0, "chest")])
beat("From the tree by the well came two whistles.", {},
     [], look=SUN, set=DOWN, turkeys=[T("ptree:scarf", TREE[0], TREE[1], -20, 0.9, hide="w8+0.2"),
                                      T("ptree:open", TREE[0], TREE[1], -20, 0.9, show="w8+0.2")],
     signs=[{"text": "TWEET!", "pos": [TREE[0], TREE[1] + 1.5, 7], "show": "w8", "hide": "w8+0.3", "color": GOLD, "size": 1.3},
            {"text": "TWEET!", "pos": [TREE[0], TREE[1] + 1.5, 7], "show": "w8+0.35", "color": GOLD, "size": 1.3}],
     sfx=[["whistle", "w8", 0.5], ["whistle", "w8+0.35", 0.5]],
     not_shown={"tree": "Ivy's tree with the red scarf", "well": "beside the well", "whistles": "TWEET! TWEET!",
                "two": "two whistles"},
     frames=[box("wt", TREE[0] - 1.5, TREE[1], 6, 10, 5, 12)],
     shots=[S(0, "prop:wt", "medium", -15, "chest", fov=58)])
beat("Ivy.", {"ivy": [TREE[0], TREE[1] + 2.0, 20], "milo": [TREE[0] - 4.0, TREE[1] + 2.5, -50]},
     [D("ivy", "face", 0, face="joy"), D("milo", "face", 0, face="joy"), D("milo", "run", 0, to=[TREE[0] - 3.6, TREE[1] + 2.4]),
      D("ivy", "hop", 0.15)],
     wear={"ivy": [NECK] + IVY_W, "milo": [NECK, "pk_whistle"]}, look=SUN, set=DOWN,
     turkeys=[T("ptree:open", TREE[0], TREE[1], -20, 0.9)],
     not_shown={"Ivy": "Ivy steps out of her tree, Milo runs to her"},
     shots=[S(0, ["ivy", "milo"], "medium", -35, "chest")])
END = {"ivy": [-2.2, 8.0, 10], "milo": [2.0, 8.0, -10], "gp": [-6.4, 9.0, 20]}
beat("Now every tree in these woods is just a tree.", END,
     [D(r, "face", 0, face="joy") for r in END] + [D("milo", "hop", "w3"), D("ivy", "hop", "w5")],
     wear=dict({r: [NECK] for r in END}, ivy=[NECK] + IVY_W, milo=[NECK, "pk_whistle"]), look=SUN, set=DOWN, life=[2, 1],
     not_shown={"tree": "ordinary trees, people free, everyone's eyes open", "woods": "the village in the woods at sunset",
                "just": "nobody blindfolded any more"},
     frames=[box("end", 0, 6, 6, 24, 10, 12)],
     shots=[S(0, list(END), "medium", 0, "chest", fov=66), S("w5", "prop:end", "wide", 10, "high", el=18, fov=62)])
beat("Well... almost every tree.", {},
     [], look=SUN, set=DOWN, turkeys=[T("seed", 0.0, -9.0, 0, 1.4, tag="end", hide="w2"),
                                      T("seed:open", 0.0, -9.0, 0, 1.4, tag="endo", show="w2")],
     sfx=[["ui_question", "w2", 0.6]],
     not_shown={"almost": "the tiny seed in the dirt", "tree": "...its one eye OPENS"},
     frames=[cbox("sdend", 0, -8.5, 0.8, 2.4, 2, 1.8)],
     shots=[S(0, "prop:sdend", "close", 160, "chest", el=8, fov=40, move="push", amount=0.3)])

# extras only appear where asked (life); cast
CAST = {"milo": "noob", "ivy": "dp_ivy", "gp": "grandpa", "kid": "newkid", "yg": "bandkid",
        "v1": "farmer", "v2": "lady", "v3": "blacksmith", "p1": "oldwoman", "p2": "dad", "p3": "mom",
        "s0": "farmer", "s1": "lady", "s2": "oldwoman", "s3": "dad", "s4": "mom"}
plan = {"cast": CAST, "belly": False, "no_wear": [], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("beats", len(B))
