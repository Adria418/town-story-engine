"""THE LAST KID OUT plan generator: python mkdl.py bounce/clips/last_kid"""
import json
import os
import sys


def D(who, do, at, **k):
    return dict(who=who, do=do, at=at, **k)


def S(at, on, size="medium", az=0, height="chest", **k):
    k.setdefault("world_az", True)
    return dict(at=at, on=on, size=size, az=az, height=height, **k)


B = []
SET = "lk_school"
DAY, HALL, DARK, GOLD = "lk_day", "lk_hall", "lk_dark", "lk_gold"


def beat(text, place, do, **k):
    k.setdefault("life", [0, 0])
    k.setdefault("set", SET)
    do = list(do)
    held = k.pop("held", None) or {}
    for role, items in held.items():
        for it in items:
            do.insert(0, D(role, "hold", 0, item=it))
    props = k.pop("props", [])
    k["props"] = props
    B.append(dict(text=text, place=place, do=do, **k))


def box(name, x, y, z, w=6, d=3, h=6):
    return {"name": name, "pos": [x, y, z], "size": [w, d, h]}


def P(prop, x, y, z=0.0, yaw=0, sc=1.0, name=None, **k):
    d = {"prop": prop, "pos": [x, y, z], "yaw": yaw, "scale": sc}
    if name:
        d["name"] = name
    d.update(k)
    return d


# ---- the doors (hinged props). Outside: hinges at x -3.6 / +3.6, y -14; open = both yaw 90 (swung out to +y).
FY = -14.0


def front_doors(state="open", slam=None, back_to=None, start=0.0):
    """state: open | shut. slam = the time the doors bang shut (from open). back_to: [t_close, t_bounce] = they try to
    close and bounce back open (the hall pass)."""
    if state == "shut" and slam is None:
        return [P("lk_door_front", -3.6, FY, yaw=0, name="door"), P("lk_door_front", 3.6, FY, yaw=180, name="door")]
    if slam is not None:
        L = [[start, -3.6, FY, 90], [slam + "-0.35" if isinstance(slam, str) else slam - 0.35, -3.6, FY, 90],
             [slam, -3.6, FY, 0]]
        R = [[start, 3.6, FY, 90], [slam + "-0.35" if isinstance(slam, str) else slam - 0.35, 3.6, FY, 90],
             [slam, 3.6, FY, 180]]
        return [P("lk_door_front", -3.6, FY, yaw=90, name="door", path=L),
                P("lk_door_front", 3.6, FY, yaw=90, name="door", path=R)]
    if back_to is not None:
        t0, t1 = back_to
        L = [[start, -3.6, FY, 90], [t0, -3.6, FY, 90], [t1, -3.6, FY, 38], [t1 + "+0.5", -3.6, FY, 90]]
        R = [[start, 3.6, FY, 90], [t0, 3.6, FY, 90], [t1, 3.6, FY, 142], [t1 + "+0.5", 3.6, FY, 90]]
        return [P("lk_door_front", -3.6, FY, yaw=90, name="door", path=L),
                P("lk_door_front", 3.6, FY, yaw=90, name="door", path=R)]
    return [P("lk_door_front", -3.6, FY, yaw=90, name="door"), P("lk_door_front", 3.6, FY, yaw=90, name="door")]


# Inside the hall the front doors are at y -60, hinges x 96.4 / 103.6; open = swung out (yaw -90 / 270).
HY = -60.0


def hall_doors(state="open", slam=None, fly=None):
    if slam is not None:
        L = [[0.0, 96.4, HY, -90], [slam + "-0.3", 96.4, HY, -90], [slam, 96.4, HY, 0]]
        R = [[0.0, 103.6, HY, 270], [slam + "-0.3", 103.6, HY, 270], [slam, 103.6, HY, 180]]
        return [P("lk_door_front", 96.4, HY, yaw=-90, name="door", path=L),
                P("lk_door_front", 103.6, HY, yaw=270, name="door", path=R)]
    if fly is not None:
        L = [[0.0, 96.4, HY, 0], [fly, 96.4, HY, 0], [fly + "+0.3", 96.4, HY, -95], [fly + "+0.45", 96.4, HY, -88]]
        R = [[0.0, 103.6, HY, 180], [fly, 103.6, HY, 180], [fly + "+0.3", 103.6, HY, 275],
             [fly + "+0.45", 103.6, HY, 268]]
        return [P("lk_door_front", 96.4, HY, yaw=0, name="door", path=L),
                P("lk_door_front", 103.6, HY, yaw=180, name="door", path=R)]
    if state == "shut":
        return [P("lk_door_front", 96.4, HY, yaw=0, name="door"), P("lk_door_front", 103.6, HY, yaw=180, name="door")]
    return [P("lk_door_front", 96.4, HY, yaw=-90, name="door"), P("lk_door_front", 103.6, HY, yaw=270, name="door")]


TUBE_Y = [-55.0, -45.0, -35.0, -25.0, -15.0, -5.0, 5.0]


def tubes(off_from=None, off_all=False):
    """the hall's ceiling lights. off_from = [start, step]: they go out one by one from the far end (+y) toward the
    front doors."""
    if off_all:
        return []
    L = []
    for i, y in enumerate(sorted(TUBE_Y, reverse=True)):
        d = P("lk_tube", 100.0, y, z=11.55, name="lights")
        if off_from is not None:
            d["hide"] = "%s+%.2f" % (off_from[0], i * off_from[1])
        L.append(d)
    return L


CLOCK_OUT = lambda which: P("lk_clock_%s" % which, 0.0, -13.62, z=13.5, sc=2.0, name="clock")
CLOCK_IN = lambda which: P("lk_clock_%s" % which, 94.8, -59.62, z=7.85, sc=1.0, name="clock")
OFFICE_DOOR_STAIRS = P("lk_door_office", 199.0, -20.0, name="office door")
KIDS = ["k1", "k2", "k3", "k4", "k5", "k6"]

# 1 ---------------------------------------------------------------- the hook: kids burst out, the doors slam on one
P1 = {"k1": [-1.5, -9.0, 0], "k2": [2.0, -11.0, 0], "k3": [-2.5, -13.5, 0], "k4": [1.5, -15.0, 0],
      "k5": [0.0, -19.0, 0]}
beat("In this town, the last kid out of school gets locked inside. Forever.", P1,
     [D("k1", "run", 0, to=[-7.0, 3.0]), D("k2", "run", 0, to=[7.5, 4.0]), D("k3", "run", 0.1, to=[-2.5, 6.0]),
      D("k4", "run", 0.2, to=[3.5, 8.0]), D("k5", "run", 0.6, to=[0.0, -15.6]),
      D("k5", "face", 0, face="scream"), D("k5", "fade", "w12", to=1.0, dur=0.6),
      D("k1", "face", 0, face="joy"), D("k2", "face", 0, face="joy")],
     look=DAY, props=front_doors(slam="w10") + [CLOCK_OUT("300")],
     sfx=[["bell", 0.0, 0.6], ["step_concrete", 0.1, 0.5], ["door_close", "w10", 0.9], ["boom", "w10+0.05", 0.6],
          ["ui_glitch", "w12", 0.5]],
     not_shown={"town": "the school on a sunny afternoon", "last": "one kid running behind the others",
                "kid": "the last kid", "locked": "the front doors bang shut on him", "inside": "he is stuck behind the doors",
                "Forever": "he is gone"},
     frames=[box("doors", 0.0, -14.0, 0.0, 8.0, 1.0, 8.4)],
     shots=[S(0, "prop:doors", "wide", 0, "chest", el=4, fov=62),
            S("w9", "prop:doors", "medium", 0, "chest", fov=58, move="push", amount=0.25)])
# 2 3:00, the doors slam on their own; never seen again
beat("You see, at 3:00 the doors slam shut on their own. And that kid is never seen again.",
     {"k6": [0.0, -15.8, 0]},
     [D("k6", "face", 0, face="terror"), D("k6", "pose", "w4", pose="hands_on_face"), D("k6", "fade", "w13", to=1.0, dur=0.8)],
     look=DAY, props=front_doors(slam="w6") + [CLOCK_OUT("300")],
     sfx=[["bell", "w3", 0.6], ["door_close", "w6", 0.9], ["boom", "w6+0.05", 0.6], ["whoosh", "w13", 0.4]],
     not_shown={"3:00": "the big school clock hits 3:00", "doors": "the front doors", "slam": "they swing shut by themselves",
                "own": "nobody touches them", "kid": "a kid in the doorway", "never": "he fades away", "seen": "gone"},
     frames=[box("clock", 0.0, -13.4, 11.3, 4.4, 1.0, 4.4), box("doors", 0.0, -14.0, 0.0, 8.0, 1.0, 8.4)],
     shots=[S(0, "prop:clock", "close", 0, "chest", el=-12, fov=54, move="push", amount=0.08, lock=True),
            S("w5", "prop:doors", "medium", 15, "chest", fov=56),
            S("w10", "k6", "medium", 0, "chest", fov=50, move="push", amount=0.2)])
# 3 2:59, the line-up race (inside, looking at the front doors)
LINE = {"k1": [95.8, -53.0, 180], "k2": [100.0, -53.0, 180], "k3": [104.2, -53.0, 180], "k4": [97.9, -49.0, 180],
        "k5": [102.1, -49.0, 180], "k6": [100.0, -45.5, 180]}
beat("So every day at 2:59, we line up like it's a race.", LINE,
     [D(k, "pose", "w5+%.2f" % (0.1 * j), pose="point") for j, k in enumerate(KIDS) if j >= 3] +
     [D("k2", "face", 0, face="sus"), D("k4", "face", 0, face="sus")],
     look=HALL, props=hall_doors("open") + tubes() + [CLOCK_IN("259")],
     sfx=[["amb_school_hall", 0.0, 0.4], ["ui_toggle", "w4", 0.4], ["whistle", "w9", 0.4]],
     not_shown={"2:59": "the hallway clock at 2:59", "line": "kids lined up at the front doors", "race": "ready to run",
                "day": "every afternoon"},
     frames=[box("clock", 94.8, -59.3, 6.45, 2.8, 1.0, 2.8)],
     shots=[S(0, "prop:clock", "close", -15, "chest", fov=48),
            S("w5", ["k1", "k2", "k3"], "wide", 180, "chest", el=8, fov=60)])
# 4 me, the slowest
beat("Me? I'm the slowest kid in school.", dict(LINE, milo=[100.0, -38.0, 180]),
     [D("milo", "face", 0, face="worried"), D("milo", "turn", 0, yaw=0), D("milo", "pose", "w1", pose="shrug")],
     look=HALL, props=hall_doors("open") + tubes() + [CLOCK_IN("259")],
     sfx=[["amb_school_hall", 0.0, 0.4], ["uhoh", "w2", 0.5]],
     not_shown={"slowest": "Milo stuck at the very back of the line", "school": "the hallway"},
     shots=[S(0, "milo", "medium", 0, "chest", fov=50, move="push", amount=0.25)])
# 5 one rule nobody talks about
beat("But there's one rule nobody talks about.", {"milo": [99.6, -53.4, 20], "k1": [103.4, -52.6, -40]},
     [D("milo", "pose", 0, pose="shh"), D("milo", "face", 0, face="sus"), D("k1", "face", 0, face="worried")],
     look=HALL, props=hall_doors("open") + tubes() + [CLOCK_IN("259")],
     sfx=[["amb_school_hall", 0.0, 0.3], ["ui_question", "w3", 0.5]],
     not_shown={"rule": "the SCHOOL RULES poster: NEVER BE LAST OUT", "nobody": "Milo whispers, finger to his lips"},
     frames=[box("rules", 106.6, -33.0, 2.6, 1.0, 2.0, 2.8)],
     shots=[S(0, "milo", "close", 10, "chest", fov=46), S("w3", "prop:rules", "close", 90, "chest", fov=48, lock=True)])
# 6 the hall pass stops the doors
beat("The doors can't close on anyone holding a hall pass.", {"k2": [0.0, -12.2, 0]},
     [D("k2", "face", 0, face="smug"), D("k2", "pose", "w6", pose="hold_forward")],
     held={"k2": ["lk_pass_held"]},
     look=DAY, props=front_doors(back_to=["w1", "w3"]) + [CLOCK_OUT("300")],
     fx=[["sparkle", "w7", [0.6, -11.0, 4.0], {"n": 14, "spread": 1.2}]],
     sfx=[["door_close", "w3", 0.6], ["metal", "w3+0.05", 0.5], ["ui_confirm", "w7", 0.6]],
     not_shown={"doors": "the doors swing in", "close": "and stop", "anyone": "a kid in the doorway",
                "holding": "holding up the pass", "pass": "the yellow HALL PASS card", "hall": "the pass"},
     frames=[box("passdoor", 0.0, -13.0, 0.0, 8.0, 3.0, 8.4)],
     shots=[S(0, "prop:passdoor", "medium", 0, "chest", el=4, fov=58), S("w6", "k2", "close", 10, "chest", fov=42)])
# 7 the principal locks them in his office
beat("And the principal keeps them all locked in his office.", {"pr": [299.4, -10.6, 0]},
     [D("pr", "face", 0, face="smug"), D("pr", "pose", "w6", pose="hold_forward")],
     held={"pr": ["lk_keys"]}, look=HALL,
     props=[P("lk_pass_drawer", 302.6, -10.6, z=0.5, yaw=180, name="drawer passes",
              path=[[0.0, 302.6, -10.6, 180, 0.5], ["w5", 302.6, -10.6, 180, 0.5], ["w6", 302.6, -8.9, 180, 0.5]])],
     sfx=[["cloth", 0.2, 0.3], ["metal", "w6", 0.5], ["click", "w6+0.2", 0.6]],
     not_shown={"principal": "the principal behind his big desk", "them": "the drawer stuffed with hall passes",
                "locked": "he slides the drawer shut and turns the key", "office": "his office"},
     frames=[box("drawer", 302.6, -10.8, 0.0, 4.0, 2.4, 1.6)],
     shots=[S(0, "prop:drawer", "close", 180, "high", el=42, fov=54, lock=True), S("w4", "pr", "medium", 10, "chest", el=12, fov=60, lock=True)])
# 8 Friday: the bell, little brother missing
L8 = dict(LINE, milo=[97.4, -41.0, 0])
beat("Then on Friday, the bell rang... and my little brother wasn't next to me.", L8,
     [D("milo", "turn", "w8", yaw=-30), D("milo", "face", "w8", face="shock"), D("milo", "look", "w11", turn=30)],
     look=HALL, props=hall_doors("open") + tubes() + [CLOCK_IN("300")],
     sfx=[["bell", "w4", 0.8], ["fire_alarm", "w4", 0.25], ["uhoh", "w11", 0.5]],
     not_shown={"Friday": "the line at the doors", "bell": "the bell rings", "brother": "the empty spot beside Milo",
                "next": "nobody next to him"},
     frames=[box("empty", 99.8, -41.0, 0.0, 2.0, 2.0, 5.0)],
     shots=[S(0, "milo", "medium", 0, "chest", fov=58), S("w8", "milo", "medium", -25, "chest", fov=48,
                                                                      move="push", amount=0.25)])
# 9 he went back for his teddy bear
beat("He went back for his teddy bear.", {"bro": [100.0, -26.0, 0]},
     [D("bro", "run", 0, to=[100.0, -6.0]), D("bro", "face", 0, face="worried")], held={"bro": ["teddy"]},
     look=HALL, props=hall_doors("open") + tubes(),
     sfx=[["step_tile", 0.0, 0.5]],
     not_shown={"teddy": "his teddy bear", "back": "running back down the hall"},
     shots=[S(0, "bro", "medium", 20, "chest", fov=52, follow=True)])
# 10 everyone ran past me
R10 = {"milo": [96.0, -40.0, 0], "k1": [100.5, -30.0, 180], "k2": [104.4, -28.0, 180], "k3": [100.5, -24.0, 180],
       "k4": [104.4, -22.0, 180], "k5": [100.5, -18.0, 180]}
beat("Everyone ran past me. Nobody stopped.", R10,
     [D(k, "run", 0.05 * j, to=[R10[k][0], -62.0 + 3.0 * j]) for j, k in enumerate(["k1", "k2", "k3", "k4", "k5"])] +
     [D("milo", "face", 0, face="worried"), D("milo", "pose", "w4", pose="wave")],
     look=HALL, props=hall_doors("open") + tubes(),
     sfx=[["step_tile", 0.0, 0.6], ["whoosh", 0.3, 0.4], ["whoosh", 0.8, 0.4]],
     not_shown={"Everyone": "every kid running for the doors", "Nobody": "nobody looks back"},
     shots=[S(0, "milo", "wide", 0, "chest", el=8, fov=62)])
# 11 the wrong way, back inside
beat("So I ran the wrong way. Back inside.", {"milo": [100.0, -46.0, 0]},
     [D("milo", "run", 0, to=[100.0, -16.0]), D("milo", "face", 0, face="worried")],
     look=HALL, props=hall_doors("open") + tubes(),
     sfx=[["step_tile", 0.0, 0.6]],
     not_shown={"wrong": "Milo running deeper into the school, away from the doors", "inside": "into the hallway"},
     shots=[S(0, "milo", "medium", 0, "chest", fov=56, follow=True)])
# 12 the lights go out one by one (from the far end toward Milo)
beat("The lights went out, one by one.", {"milo": [100.0, -40.0, 180]},
     [D("milo", "face", 0, face="terror"), D("milo", "look", "w1", nod=25)],
     look=DARK, props=hall_doors("open") + tubes(off_from=["w2", 0.22]),
     sfx=[["ui_toggle", "w2", 0.5], ["ui_toggle", "w2+0.44", 0.5], ["ui_toggle", "w2+0.88", 0.5],
          ["ui_toggle", "w2+1.32", 0.5]],
     not_shown={"lights": "the ceiling lights", "out": "switching off one after another down the hall"},
     shots=[S(0, "milo", "medium", 180, "chest", el=10, fov=62, lock=True)])
# 13 BOOM: the doors slam behind him
beat("BOOM. The doors slammed shut.", {"milo": [96.4, -51.0, 0]},
     [D("milo", "face", "w0", face="shock"), D("milo", "shock", "w0")],
     look=DARK, props=hall_doors(slam="w0") + [CLOCK_IN("300")],
     sfx=[["boom", "w0", 0.9], ["door_close", "w0", 0.9], ["metal_heavy", "w0+0.05", 0.6]],
     not_shown={"BOOM": "the doors bang shut", "doors": "the front doors", "shut": "closed"},
     frames=[box("doors", 100.0, -60.0, 0.0, 8.0, 1.0, 8.4)],
     shots=[S(0, "prop:doors", "medium", -15, "chest", fov=62, lock=True), S("w2", "milo", "medium", 0, "chest", fov=56, lock=True)])
# 14 keys jingling
beat("Then I heard keys jingling.", {"milo": [100.0, -44.0, 180], "jan": [100.0, 6.0, 180]},
     [D("milo", "face", 0, face="terror"), D("milo", "look", "w2", turn=40), D("jan", "pose", "w3", pose="hold_forward")],
     held={"jan": ["lk_keys"]}, look=DARK, props=hall_doors("shut"),
     sfx=[["metal", "w3", 0.6], ["metal", "w3+0.3", 0.5], ["metal", "w3+0.55", 0.5]],
     not_shown={"keys": "a big ring of keys glinting in the dark", "heard": "Milo turns toward the sound"},
     shots=[S(0, "milo", "close", 180, "chest", fov=44), S("w3", "jan", "close", 180, "chest", fov=40)])
# 15 the janitor at the end of the hall
beat("The janitor. At the end of the hall. Smiling.", {"jan": [100.0, 6.0, 180], "milo": [100.0, -40.0, 0]},
     [D("jan", "face", 0, face="smug"), D("jan", "pose", 0, pose="hold_forward")],
     held={"jan": ["lk_keys"]}, look=DARK, props=hall_doors("shut"),
     sfx=[["hum", 0.0, 0.5], ["metal", "w4", 0.4]],
     not_shown={"janitor": "the janitor in grey coveralls", "end": "far down the dark hall", "hall": "the hallway",
                "Smiling": "a big creepy smile"},
     shots=[S(0, "jan", "medium", 180, "chest", fov=54), S("w7", "jan", "close", 180, "chest", fov=40,
                                                            move="push", amount=0.3)])
# 16 "last one out stays with me"
beat("\"Last one out,\" he said, \"stays with me.\"", {"jan": [100.0, 6.0, 180], "milo": [100.0, -36.0, 0]},
     [D("jan", "walk", 0, to=[100.0, -2.0]), D("jan", "face", 0, face="smug"), D("milo", "face", "w5", face="terror")],
     held={"jan": ["lk_keys"]}, look=DARK, props=hall_doors("shut"),
     sfx=[["step_tile", 0.0, 0.4], ["metal", "w2", 0.4]],
     not_shown={"Last": "the janitor walks slowly toward Milo", "stays": "Milo frozen"},
     shots=[S(0, "jan", "medium", 180, "chest", fov=50, follow=True), S("w5", "milo", "close", 0, "chest", fov=44)])
# 17 under the stairs
ST = {"bro": [197.4, -13.5, 30], "milo": [202.5, -4.0, 140]}
beat("I found my brother under the stairs, hugging his bear.", ST,
     [D("bro", "face", 0, face="cry"), D("bro", "pose", 0, pose="carry"), D("milo", "walk", 0, to=[200.0, -10.0]),
      D("milo", "face", "w3", face="worried")],
     held={"bro": ["teddy"]}, look=DARK, props=[OFFICE_DOOR_STAIRS],
     sfx=[["step_tile", 0.0, 0.4], ["hum", "w4", 0.3]],
     not_shown={"brother": "his little brother", "stairs": "the dark space under the stairs", "bear": "his teddy bear",
                "hugging": "holding it tight"},
     shots=[S(0, "bro", "medium", 20, "chest", fov=60), S("w4", "bro", "close", 30, "chest", fov=44)])
# 18 the principal's office right behind him
beat("And right behind him... the principal's office.", {"bro": [197.2, -12.6, 30], "milo": [204.0, -10.6, 20]},
     [D("milo", "point", "w4", xy=[200.6, -20.0]), D("milo", "face", "w4", face="shock"), D("bro", "face", 0, face="worried")],
     held={"bro": ["teddy"]}, look=DARK, props=[OFFICE_DOOR_STAIRS],
     sfx=[["ui_question", "w4", 0.5]],
     not_shown={"behind": "the door behind the stairs", "office": "PRINCIPAL on the door", "principal": "the sign"},
     frames=[box("odoor", 200.6, -20.0, 0.0, 4.0, 1.0, 7.6)],
     shots=[S(0, ["bro", "milo"], "medium", 0, "chest", fov=56), S("w4", "prop:odoor", "medium", 0, "chest", fov=54,
                                                                 move="push", amount=0.12, lock=True)])
# 19 grabbed his hand and ran
beat("I grabbed his hand and ran.", {"bro": [197.0, -11.0, 180], "milo": [201.6, -10.0, 180]},
     [D("milo", "run", "w4", to=[201.7, -11.4]), D("bro", "run", "w4", to=[197.2, -12.2]),
      D("milo", "face", 0, face="worried")],
     held={"bro": ["teddy"]}, look=DARK, props=[OFFICE_DOOR_STAIRS],
     sfx=[["cloth", "w1", 0.4], ["step_tile", "w4", 0.5]],
     not_shown={"grabbed": "Milo takes his brother's hand", "ran": "they run for the office door"},
     shots=[S(0, "milo", "medium", 195, "chest", el=8, fov=70)])
# 20 the janitor ran faster
beat("The janitor ran faster.", {"jan": [100.0, -30.0, 0]},
     [D("jan", "run", 0, to=[100.0, -17.0]), D("jan", "face", 0, face="angry")],
     held={"jan": ["lk_keys"]}, look=DARK, props=hall_doors("shut"),
     sfx=[["step_tile", 0.0, 0.7], ["metal", 0.3, 0.4]],
     not_shown={"faster": "the janitor charging down the hall"},
     shots=[S(0, "jan", "wide", 0, "chest", el=-6, fov=56)])
# 21 kicked open the door; the drawer of passes
OD = [[0.0, 308.0, -2.0, 90], ["w1", 308.0, -2.0, 90], ["w2", 308.0, -2.0, 178]]
beat("I kicked open the door. A whole drawer of hall passes.", {"milo": [309.5, -0.4, 90], "bro": [312.2, 0.6, 90]},
     [D("milo", "run", "w2", to=[305.6, -10.6]), D("bro", "run", "w2+0.2", to=[305.8, -3.6]),
      D("milo", "face", "w5", face="shock"), D("bro", "face", "w5", face="shock")],
     held={"bro": ["teddy"]}, look=DARK,
     props=[P("lk_door_office", 308.0, -2.0, yaw=90, name="door", path=OD),
            P("lk_pass_drawer", 302.6, -10.6, z=0.5, yaw=180, name="drawer passes hall")],
     fx=[["sparkle", "w7", [302.6, -11.0, 2.4], {"n": 8, "spread": 2.2}]],
     sfx=[["wood_knock", "w1", 0.8], ["door_open", "w2", 0.8], ["ui_maximize", "w7", 0.6]],
     not_shown={"kicked": "the office door bursts open", "drawer": "the drawer full of yellow passes",
                "passes": "dozens of HALL PASS cards", "whole": "stuffed full", "hall": "hall passes"},
     frames=[box("drawer", 302.6, -10.8, 0.0, 3.8, 2.4, 1.6)],
     shots=[S(0, "milo", "medium", 60, "chest", fov=56), S("w4", "prop:drawer", "close", 180, "high", el=35, fov=50,
                                                         move="push", amount=0.3)])
# 22 I held one up
beat("I held one up.", {"milo": [305.4, -11.2, 0], "bro": [300.0, -2.6, -30]},
     [D("milo", "pose", 0, pose="hold_forward"), D("milo", "face", 0, face="joy"), D("bro", "face", 0, face="joy")],
     held={"milo": ["lk_pass_held"], "bro": ["teddy"]}, look=DARK,
     props=[P("lk_pass_drawer", 302.6, -10.6, z=0.5, yaw=180, name="drawer")],
     fx=[["sparkle", "w1", [305.2, -10.0, 5.0], {"n": 18, "spread": 1.4}]],
     sfx=[["ui_confirm", "w1", 0.7]],
     not_shown={"held": "Milo holds up a HALL PASS", "one": "the pass"},
     shots=[S(0, "milo", "medium", 0, "chest", fov=54, move="push", amount=0.1, lock=True)])
# 23 the front doors flew open
FO = {"milo": [98.0, -46.0, 180], "bro": [102.0, -45.0, 180], "jan": [104.6, -26.0, 180]}
beat("The front doors flew open.", FO,
     [D("milo", "pose", 0, pose="hold_forward"), D("milo", "run", "w3", to=[98.0, -58.0]),
      D("bro", "run", "w3", to=[102.0, -58.0]), D("jan", "run", 0, to=[104.0, -36.0]), D("jan", "face", 0, face="angry")],
     held={"milo": ["lk_pass_held"], "bro": ["teddy"], "jan": ["lk_keys"]}, look=DARK,
     props=hall_doors(fly="w2"),
     sfx=[["door_open", "w2", 0.9], ["whoosh", "w2+0.1", 0.6], ["bird", "w3", 0.4]],
     not_shown={"doors": "the front doors", "flew": "they swing wide open, sunlight pouring in"},
     frames=[box("doors", 100.0, -60.0, 0.0, 8.0, 1.0, 8.4)],
     shots=[S(0, "milo", "close", 180, "chest", fov=50), S("w2", "prop:doors", "medium", 0, "chest", fov=66)])
# 24 into the sunlight; the janitor can't follow
beat("We ran into the sunlight. The janitor couldn't follow.",
     {"milo": [-1.8, -15.0, 0], "bro": [1.8, -15.5, 0], "jan": [0.0, -20.0, 0]},
     [D("milo", "run", 0, to=[-2.6, 4.0]), D("bro", "run", 0.1, to=[2.4, 4.5]), D("milo", "face", 0, face="joy"),
      D("bro", "face", 0, face="joy"), D("jan", "walk", 0, to=[0.0, -16.2]), D("jan", "face", "w5", face="angry"),
      D("jan", "pose", "w6", pose="hands_on_head")],
     held={"milo": ["lk_pass_held"], "bro": ["teddy"]}, look=GOLD, props=front_doors("open") + [CLOCK_OUT("300")],
     sfx=[["step_concrete", 0.0, 0.5], ["bird", 0.3, 0.5], ["growl", "w6", 0.5]],
     not_shown={"sunlight": "golden afternoon sun outside", "ran": "Milo and his brother run out",
                "janitor": "the janitor stuck in the doorway", "follow": "he can't step outside"},
     shots=[S(0, ["milo", "bro"], "medium", 0, "chest", el=-4, fov=56, follow=True),
            S("w5", "jan", "medium", 0, "chest", fov=48, move="push", amount=0.25)])
# 25 still the slowest
R25 = {"milo": [2.5, -12.0, 0], "k1": [-1.6, -13.0, 0], "k2": [-5.6, -12.6, 0], "k3": [-1.6, -17.5, 0]}
beat("Now I'm still the slowest kid in school.", R25,
     [D("k1", "run", 0, to=[-1.6, 14.0]), D("k2", "run", 0.1, to=[-5.6, 14.0]), D("k3", "run", 0.2, to=[-1.6, 9.0]),
      D("milo", "walk", 0, to=[2.5, -7.0]), D("milo", "face", 0, face="smug")],
     look=DAY, props=front_doors("open") + [CLOCK_OUT("259")],
     sfx=[["bell", 0.0, 0.5], ["step_concrete", 0.0, 0.5]],
     not_shown={"slowest": "everyone races past, Milo strolls out last", "school": "the school front"},
     shots=[S(0, "milo", "wide", -35, "chest", el=8, fov=64, follow=True)])
# 26 the only one with a hall pass (the doors try to close and bounce off)
beat("But I'm the only one with a hall pass.", {"milo": [0.0, -12.6, 0]},
     [D("milo", "pose", "w5", pose="hold_forward"), D("milo", "face", 0, face="joy")],
     held={"milo": ["lk_pass_held"]}, look=DAY, props=front_doors(back_to=["w2", "w4"]) + [CLOCK_OUT("300")],
     fx=[["sparkle", "w6", [0.6, -11.4, 4.6], {"n": 18, "spread": 1.4}]],
     sfx=[["door_close", "w4", 0.6], ["metal", "w4+0.05", 0.5], ["ui_confirm", "w6", 0.7]],
     not_shown={"only": "Milo alone in the doorway", "pass": "the yellow HALL PASS", "hall": "the pass"},
     shots=[S(0, "milo", "medium", 0, "chest", fov=54), S("w5", "milo", "close", 0, "chest", fov=42,
                                                         move="push", amount=0.25)])

CAST = {"milo": "noob", "bro": "brother", "jan": "janitor", "pr": "principal", "k1": "ben", "k2": "jax", "k3": "kai",
        "k4": "dex", "k5": "theo", "k6": "remy"}
plan = {"cast": CAST, "belly": False, "no_wear": [], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("beats", len(B))
