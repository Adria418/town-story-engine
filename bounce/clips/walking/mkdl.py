"""NEVER STOP WALKING plan generator: python mkdl.py bounce/clips/walking"""
import json
import os
import sys


def D(who, do, at, **k):
    return dict(who=who, do=do, at=at, **k)


def M(who, move, at, **k):
    return dict(who=who, do="move", move=move, at=at, **k)


def S(at, on, size="medium", az=0, height="chest", **k):
    k.setdefault("world_az", True); k.setdefault("lock", True); k.setdefault("amount", 0.10); k.setdefault("drift", 0.30); k.setdefault("decay", 0.96)
    return dict(at=at, on=on, size=size, az=az, height=height, **k)


B = []
SET, DAY, NIGHT, DUSK = "walk_town", "wk_day", "wk_night", "wk_dusk"
F = lambda a, t, f: D(a, "face", t, face=f)
V = 7.0                                                       # how fast the road rolls on a normal day


def beat(text, place, do, held=None, **k):
    k.setdefault("life", [0, 0]); k.setdefault("props", []); k.setdefault("sfx", []); k.setdefault("set", SET); k.setdefault("belt", V)
    do = [D(r, "hold", 0, item=i) for r, i in (held or {}).items()] + list(do)
    B.append(dict(text=text, place=place, do=do, **k))


def box(name, x, y, z, w=6, d=3, h=6):
    return {"name": name, "pos": [x, y, z], "size": [w, d, h]}


def P(prop, x=0, y=0, z=0.0, yaw=0, sc=1.0, name=None, **k):
    d = {"prop": prop, "pos": [x, y, z], "yaw": yaw, "scale": sc}
    if name:
        d["name"] = name
    d.update(k)
    return d


def plus(t, d):
    return round(t + d, 3) if isinstance(t, (int, float)) else ("%s+%.2f" % (t, d) if "+" not in t and "-" not in t else "%s%+.2f" % (t.split("+")[0].split("-")[0], float(t[len(t.split("+")[0].split("-")[0]):]) + d))


HX = {"pink": 58, "blue": 24, "yellow": -10, "green": -44}; HY = -6.0
RL = 9.0
hook = lambda h: HX[h] - 8.7
spot = lambda h: [hook(h) - RL, -1.5, 90]
PH = dict(milo=.0, grandma=.35, dad=.6, mayor=.8, zoe=.2, remy=.7, alien=.45, cowboy=.1, fire=.9, pizza=.3, officer=.65)


def houses(**kw):
    """the four houses on their sleds; kw: house -> extra prop keys (or None to leave one out)"""
    out = []
    for h, x in HX.items():
        k = kw.get(h, {})
        if k is None:
            continue
        out.append(P("wk_house_" + h, x, HY, 0, 90 if h == "pink" else 0, 1.0, "h_" + h, **k))
    return out


def crew(who, style=None, front=None, ropes=True, v=V, t=0, until=None, stop=False, kw=None):
    """who: {house: role}; front: {role: (x, y)} more walkers in the front lane. -> place, do, props"""
    style = style or {}; place, do, props = {}, [], houses(**(kw or {}))
    for h, r in who.items():
        place[r] = spot(h)
        if ropes:
            props.append(P("wk_rope", hook(h), -1.5, 0, 0, 1.0, "rope_" + h))
    for r, (x, y) in (front or {}).items():
        place[r] = [x, y, 90]
    for r in place:
        k = dict(yaw=90, v=v, style=style.get(r, "walk"), phase=PH.get(r, .5))
        if k["style"] == "tired":
            k["amp"] = 25
        if k["style"] == "sad":
            k["amp"] = 24
        if until is not None:
            k["until"] = until
        if stop:
            k["stop"] = True
        do.append(D(r, "tread", t, **k))
    return place, do, props


WHO = {"pink": "grandma", "blue": "dad", "yellow": "milo", "green": "mayor"}
FRONT = {"remy": (-22, 8.5), "zoe": (-14, 5.5), "cowboy": (14, 11), "alien": (26, 7.5), "fire": (36, 14)}
LAMP = [-79, 0, 56.2]; TOP = 56.2
bulb = lambda on=True, **k: P("wk_bulb_on" if on else "wk_bulb_off", *LAMP, 0, 1.0, "bulb" if on else "deadbulb", **k)
GX = -116.0
CON = lambda: P("wk_console", -160, 0, 0, -90, 1.0, "console")
BOOK = lambda **k: P("wk_book", GX - 25.5, 0, 33.0, 90, 1.35, "redvol", **k)
HOLDB = {"arms.swing": (74, 74), "arms.raise": (-15, -15), "head.nod": 13}

# 1 HOOK: the town on the very edge, and the picture pulls out: the cliff hangs in the air over the ocean
p, d, pr = crew(WHO, dict(milo="walk", grandma="happy"), FRONT)
beat("In this town, you can never stop walking.", p, d + [F("milo", 0, "neutral"), F("grandma", 0, "neutral")], look=DAY, props=pr + [bulb(), P("wk_armchair", 60, 9, 0, 0, 1.25, "armchair", path=[[-.5, 60.5, 9, 0, 0, 0, 1.25], [.55, 67.8, 9, 6, 0, 0, 1.25], [.8, 71, 9, 14, -1.6, 34, 1.25], [1.1, 74, 9, 26, -12, 95, 1.25], [1.45, 76.5, 9, 40, -36, 190, 1.25], [1.75, 78, 9, 52, -70, 280, 1.25]])],
     not_shown={"town": "four houses on a rolling road", "stop": "everybody walks"},
     frames=[box("cliff", 60, 0, -74, 66, 60, 96)], sfx=[["wind", 0.0, .5], ["footsteps", 0.0, .4], ["whoosh", .6, .8]],
     shots=[S(0, "prop:cliff", .84, -30, el=9, fov=50, move="pull", amount=.62, drift=.12, decay=.93)])
# 2
beat("Because our road rolls backwards, straight toward a cliff.", p, d + [F("milo", 0, "neutral")], look=DAY, props=pr + [bulb()], sfx=[["wind", "w5", .5]],
     not_shown={"road": "the rolling road", "rolls": "it slides under their feet"},
     frames=[box("feet", -27.7, 2, -.2, 9, 8, 6.6), box("edge", 60, 1, -7, 20, 22, 25)],
     shots=[S(0, "milo", "medium", 38, el=5, fov=48), S("w5", "prop:edge", .72, -38, el=10, fov=50)])
# 3
beat("So we tie ropes to our houses, and we walk.", p, d + [F("milo", 0, "neutral"), F("milo", "w8", "happy")], look=DAY, props=pr + [bulb()],
     frames=[box("tie", -14.5, -3, 0, 31, 10, 17), box("row", -24, 3, 0, 14, 14, 9)], sfx=[["cloth", "w2", .5], ["footsteps", "w7", .5]],
     shots=[S(0, "prop:tie", .44, 24, el=9, fov=48), S("w7", ["milo", "remy"], .56, 50, el=6, fov=50)])
# 4 day shift, night shift
q, e, pq = crew({"yellow": "milo", "green": "remy"}, dict(milo="walk"), {"zoe": (-24, 5), "alien": (-21, 10)})
beat("After school, you walk.", q, e + [F("milo", 0, "neutral"), F("zoe", 0, "neutral"), F("remy", 0, "neutral"), F("alien", 0, "neutral")], held={"zoe": "sh_book_hand"}, look=DAY, props=pq + [bulb()],
     not_shown={"school": "kids with a school book", "walk": "walking"}, sfx=[["footsteps", 0, .5]],
     frames=[box("kids", -28, 3, 0, 14, 12, 8.4)], shots=[S(0, ["milo", "zoe", "alien"], .56, 48, el=5, fov=50)])
q, e, pq = crew({"blue": "dad", "yellow": "officer"}, dict(dad="walk"), {"pizza": (13, 5), "cowboy": (1, 9), "fire": (20, 11)})
beat("After work, you walk.", q, e + [F("dad", 0, "neutral"), F("pizza", 0, "neutral"), F("cowboy", 0, "neutral")], look=DAY, props=pq + [bulb()], not_shown={"work": "the pizza worker, the cowboy, dad", "walk": "walking"}, sfx=[["footsteps", 0, .5]],
     frames=[box("wk", 4, 3, 0, 14, 12, 8.4)], shots=[S(0, ["dad", "pizza", "cowboy"], .56, 46, el=6, fov=50)])
q, e, pq = crew(WHO, dict(milo="walk", mayor="proud"), FRONT)
beat("Day shift.", q, e, look=DAY, props=pq + [bulb()], not_shown={"day": "bright sun", "shift": "everybody walks"}, frames=[box("day", -14, 0, 0, 44, 20, 18)], shots=[S(0, "prop:day", .42, 40, el=13, fov=52)])
beat("Night shift.", q, e, look=NIGHT, props=pq + [bulb()], not_shown={"night": "stars, lamps, lit windows", "shift": "still walking"}, frames=[box("day", -14, 0, 0, 44, 20, 18)], shots=[S(0, "prop:day", .42, 40, el=13, fov=52)], sfx=[["click", 0, .5]])
q, e, pq = crew(WHO, dict(grandma="tired"), None)
beat("Even Grandma has a shift.", q, e + [F("grandma", 0, "worried"), F("grandma", "w3", "angry"), D("grandma", "look", 0, turn=0, nod=-24)], look=NIGHT, props=pq + [bulb()], not_shown={"shift": "she pulls her house along"},
     frames=[box("gm", 48, -3, 0, 26, 12, 18)], shots=[S(0, "grandma", .5, 64, el=-1, fov=50)], sfx=[["footsteps", 0, .5]])
# 5 why does the road move
q, e, pq = crew(WHO, dict(), {"zoe": (-23.5, 4.5)})
beat("Why does the road move?", q, e + [F("milo", 0, "sus"), D("milo", "look", .2, turn=0, nod=12)], look=DAY, props=pq + [bulb()], not_shown={"road": "it rolls under his feet", "move": "it rolls"},
     frames=[box("why", -27.7, 0, 0, 9, 8, 8)], shots=[S(0, "milo", .6, 46, el=3, fov=50)])
beat("Nobody knows.", q, e + [F("milo", 0, "derp"), F("zoe", 0, "worried"), D("milo", "pose", 0, pose={"arms.swing": (40, 40), "arms.raise": (48, 48)}, keep=True), D("zoe", "pose", 0, pose={"arms.swing": (40, 40), "arms.raise": (48, 48)}, keep=True)],
     look=DAY, props=pq + [bulb()], not_shown={"nobody": "they shrug", "knows": "they shrug"}, frames=[box("shrug", -31, 2, 0, 11, 9, 8)], shots=[S(0, ["milo", "zoe"], .58, 44, el=3, fov=50)], sfx=[["ui_question", 0, .5]])
q, e, pq = crew({"yellow": "milo", "green": "mayor"}, dict(), None)
beat("It comes out from under a giant wall,", q, e, look="wk_day_wall", props=pq + [bulb()], not_shown={"comes": "the road slides out of the gap", "under": "the dark gap", "giant": "it fills the picture"},
     frames=[box("gap", -76, 4, -1, 6, 34, 17), box("wal", -78, 0, 0, 8, 62, 66)], shots=[S(0, "prop:gap", .2, -58, el=13, fov=56), S("w5", "prop:wal", .78, -42, el=7, fov=56)], sfx=[["rumble", 0, .5]])
q = {"milo": [-58, 6, 90], "remy": [-60, 11.5, 90]}
beat("and nobody's ever seen the other side.", q, [D("milo", "tread", 0, yaw=90, v=V, phase=0), D("remy", "tread", 0, yaw=90, v=V, phase=.7), F("milo", 0, "neutral"), F("milo", "w3", "sus"), D("milo", "look", 0, turn=0, nod=-26), D("remy", "look", 0, turn=0, nod=-26)],
     look=DAY, props=houses() + [bulb()], not_shown={"nobody's": "they only look up", "seen": "they look up", "other": "behind the wall", "side": "behind the wall"},
     frames=[box("look", -59, 8.5, 0, 9, 8, 8)], shots=[S(0, ["milo", "remy"], .58, 48, el=3, fov=52)])
# 6 the other town
q = {"remy": [-28, 8, 90], "milo": [-23, 11.3, 90], "alien": [-23, 4.7, 90]}
beat("But everyone says there's another town back there, walking just like us.", q,
     [D(r, "tread", 0, yaw=y, v=V, phase=PH[r]) for r, y in (("remy", 90), ("milo", 90), ("alien", 90))] + [F("remy", 0, "neutral"), F("milo", 0, "neutral"), F("milo", "w6", "grin"), F("alien", 0, "talk"), D("remy", "pose", 0, pose={"arms.swing": (78, 78), "arms.raise": (-2, -2)}, keep=True)],
     look=DAY, props=houses() + [bulb(), P("wk_drawing", -30.2, 8, 1.35, 90, .86, "drawing")], not_shown={"everyone": "the kids", "another": "the crayon drawing", "town": "the drawing", "walking": "the drawing"},
     frames=[box("trio", -52, 9, 0, 14, 9, 8.6)], shots=[S(0, ["remy", "milo", "alien"], .56, 95, el=5, fov=50), S("w5", ["remy", "milo", "alien"], .8, 88, el=6, fov=46)], sfx=[["paper", "w4", .6]])
# 7 thumps at night
TH = {"milo": [-31, 9.5, 90], "zoe": [-25, 13, 90], "dad": [-21, 7, 90], "fire": [-28, 4, 90]}
beat("We hear them every night.", TH, [D(r, "tread", 0, yaw=90, v=V, phase=PH.get(r, .5)) for r in TH] + [F("milo", 0, "sus"), F("zoe", 0, "worried"), F("dad", 0, "worried"), F("fire", 0, "worried"), D("milo", "pose", .1, pose={"rarm.swing": 150, "rarm.raise": 26, "rarm.twist": 0}, keep=True), D("milo", "look", .2, turn=-20, nod=0)],
     look=NIGHT, props=houses() + [bulb()], not_shown={"hear": "hand to his ear", "them": "behind the wall"}, frames=[box("hear", -51, 9, 0, 13, 9, 8.6)], shots=[S(0, ["milo", "zoe", "fire"], .54, 56, el=3, fov=50)])
hop = lambda t: [D(r, "fly", plus(t, .02 * i), h=1.3 if i % 2 else 1.7, dur=.09) for i, r in enumerate(TH)] + [D(r, "fly", plus(t, .13 + .02 * i), h=0.0, dur=.12) for i, r in enumerate(TH)]
beat("THUMP. THUMP.", TH, [D(r, "tread", 0, yaw=90, v=V, phase=PH.get(r, .5)) for r in TH] + [F(r, 0, "shock") for r in TH] + hop(0.02) + hop("w1"),
     look=NIGHT, perch={r: 0 for r in TH}, props=houses() + [bulb()], not_shown={"thump": "everybody bounces"}, frames=[box("thp", -52, 9, 0, 16, 9, 10), box("wal", -78, 0, 0, 8, 62, 66)],
     shots=[S(0, "prop:wal", .74, -34, el=6, fov=56, punch=0.02, punch_amount=.10), S("w1", ["milo", "zoe", "fire"], .5, 58, el=2, fov=50, punch="w1", punch_amount=.10)], sfx=[["boom", 0, 1.0], ["boom", "w1", 1.0]])
beat("And sometimes, a big grunt.", {k: TH[k] for k in ("milo", "zoe", "dad")}, [D(r, "tread", 0, yaw=90, v=V, phase=PH.get(r, .5)) for r in ("milo", "zoe", "dad")] + [F("milo", 0, "worried"), F("milo", "w3", "terror"), F("zoe", 0, "worried"), F("zoe", "w3", "shock"), F("dad", 0, "worried"), F("dad", "w3", "shock")],
     look=NIGHT, props=houses() + [bulb()], not_shown={"grunt": "scared faces", "big": "scared faces"}, frames=[box("gr", -49.5, 9, 0, 11, 9, 8.6)], shots=[S(0, ["milo", "zoe", "dad"], .56, 60, el=3, fov=48)], sfx=[["growl", "w4", .8]])
# 8 dad
DM = {"dad": [-21, 8, 90], "milo": [-26.5, 4, 90]}
beat("\"They never get tired,\" my dad said. \"So we can't either.\"", DM, [D("dad", "tread", 0, yaw=90, v=V, style="tired", amp=25, phase=.2), D("milo", "tread", 0, yaw=90, v=V, phase=.7), F("dad", 0, "talk"), F("dad", "w4", "worried"), F("dad", "w7", "talk"), F("milo", 0, "neutral"), F("milo", "w7", "sad"), D("dad", "look", 0, turn=22, nod=6), D("milo", "look", .1, turn=-14, nod=-14)],
     look=NIGHT, props=houses() + [bulb()], not_shown={"never": "tired steps", "get": "tired steps", "tired": "tired steps", "said": "he talks"}, frames=[box("dm", -23.5, 6, 0, 9.5, 8, 8.2)], shots=[S(0, ["dad", "milo"], .6, 52, el=3, fov=48), S("w7", "milo", "close", 74, el=2, fov=44)], sfx=[["footsteps", 0, .4]])
# 9 the light goes out
beat("Then one night, the light on top of the wall went out.", {"milo": [-52, 7, 90], "zoe": [-46, 12, 90]}, [D("milo", "tread", 0, yaw=90, v=V), D("zoe", "tread", 0, yaw=90, v=V, phase=.4), F("milo", 0, "neutral"), F("zoe", 0, "neutral")],
     look=NIGHT, props=houses() + [bulb(hide="w9"), bulb(False, show="w9")], not_shown={"night": "stars", "top": "up there", "wall": "the giant wall", "went": "it goes dark"},
     frames=[box("lt", -79, 0, 47, 14, 22, 18)], shots=[S(0, "prop:lt", .56, -52, el=1, fov=46)], sfx=[["click", "w9", .9], ["ui_glitch", "w8", .6]])
beat("And it was my turn to fix it.", {"milo": [-46, 11, 60], "mayor": [-42, 15.5, 60]}, [D("milo", "tread", 0, yaw=58, v=V, amp=24), D("mayor", "tread", 0, yaw=90, v=V, phase=.5), F("milo", 0, "worried"), F("milo", "w5", "terror"), F("mayor", 0, "neutral")],
     held={"milo": "wk_bulb_hand"}, look=NIGHT, props=houses() + [bulb(False)], not_shown={"turn": "he gets the new bulb", "fix": "the new bulb in his hand"}, frames=[box("ft", -67, 11.5, 0, 9, 8, 8.4)], shots=[S(0, ["milo", "mayor"], .6, 45, el=3, fov=50)], sfx=[["uhoh", "w4", .4]])
# 10 the mayor
MM = {"mayor": [-59, 7, 90], "milo": [-54, 9.5, 60]}
beat("\"Change the bulb,\" said the mayor.", MM, [D("mayor", "tread", 0, yaw=30, v=V, phase=.5, amp=22), D("milo", "tread", 0, yaw=20, v=V, amp=20), F("mayor", 0, "talk"), F("milo", 0, "neutral"), D("mayor", "pose", 0.0, pose={"rarm.swing": 150, "rarm.raise": 6}, keep=True)],
     held={"milo": "wk_bulb_hand"}, look=NIGHT, props=houses() + [bulb(False)], not_shown={"change": "he points up"}, frames=[box("mm", -66.5, 9, 0, 11, 9, 9.4)], shots=[S(0, ["mayor", "milo"], .6, 14, el=3, fov=50)])
beat("\"But never look over the other side.\"", MM, [D("mayor", "tread", 0, yaw=30, v=V, phase=.5, amp=22), D("milo", "tread", 0, yaw=20, v=V, amp=20), F("mayor", 0, "angry"), F("milo", 0, "worried"), D("mayor", "pose", 0, pose={"rarm.swing": 112, "rarm.raise": 4}, keep=True), D("mayor", "look", 0, turn=0, nod=8)],
     look=NIGHT, props=houses() + [bulb(False)], not_shown={"over": "the wall behind them", "other": "behind the wall", "side": "behind the wall", "look": "a stern finger"}, shots=[S(0, "mayor", "close", 36, el=2, fov=46), S("w4", "milo", "close", 12, el=4, fov=46)], sfx=[["uhoh", "w1", .4]])
# 11 the climb
CL = [-73.1, 11, 90]
climb = lambda n, s=.17: [D("milo", "pose", round(i * s, 2), pose={"larm.swing": 168 if i % 2 else 112, "rarm.swing": 112 if i % 2 else 168, "arms.raise": (-4, -4), "lleg.swing": 48 if i % 2 else 12, "rleg.swing": 12 if i % 2 else 48}, keep=True) for i in range(n)]
beat("So I climbed.", {"milo": CL}, climb(7) + [D("milo", "fly", 0.02, h=44, dur=1.3), F("milo", 0, "worried"), D("milo", "look", 0, turn=0, nod=-16)], perch={"milo": 34}, look=NIGHT, props=houses() + [bulb(False)],
     frames=[box("cl", -75, 11, 33, 8, 8, 19)], shots=[S(0, "prop:cl", .95, -46, el=-7, fov=52)], sfx=[["step_wood", 0, .7], ["step_wood", .3, .7], ["step_wood", .6, .7]])
beat("I changed the bulb.", {"milo": [-79, -4.4, -14]}, [F("milo", 0, "neutral"), F("milo", "w3", "joy"), D("milo", "pose", 0, pose={"arms.swing": (128, 128), "arms.raise": (-12, -12)}, keep=True), D("milo", "pose", "w3+0.10", pose={"arms.swing": (60, 60), "arms.raise": (30, 30)}, keep=True)],
     perch={"milo": TOP}, look=NIGHT, props=houses() + [bulb(False, hide="w3"), bulb(show="w3")], frames=[box("cb", -79, -2.4, TOP, 9, 10, 9)], shots=[S(0, "prop:cb", .6, -66, el=1, fov=50)], sfx=[["squeak", 0, .5], ["ding", "w3", .8], ["shimmer", "w3", .5]])
UP = {"milo": [-79.5, 5.5, 90]}
top = lambda *do, yaw=90: ({"milo": [-79.5, 5.5, yaw]}, list(do))
beat("And I looked.", {"milo": [-79.5, 5.5, 0]}, [D("milo", "turn", 0.05, yaw=90), F("milo", 0, "neutral"), F("milo", "w2", "shock")], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb()], not_shown={"looked": "he turns to the other side"},
     frames=[box("lk", -79.5, 5, TOP, 6, 6, 8)], shots=[S(0, "milo", "medium", 66, el=-4, fov=48)], sfx=[["whoosh", 0, .4]])
# 12
GI = {"giant": [GX, 0, 90]}
gw = lambda **k: D("giant", "tread", 0, yaw=90, v=V, amp=10, phase=.2, **k)
reading = [gw(), D("giant", "pose", 0, pose=HOLDB, keep=True), F("giant", 0, "smug")]
beat("There was no other town.", UP, [F("milo", 0, "shock"), D("milo", "look", 0, turn=6, nod=-4), D("milo", "look", "w3", turn=-14, nod=-2)], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb()], not_shown={"town": "nothing there", "other": "nothing there"},
     shots=[S(0, "milo", "close", 74, el=-5, fov=46)], sfx=[["heartbeat", 0, .6]])
# 13 the giant
beat("There was just one giant, reading a book.", dict(GI, **UP), reading + [F("milo", 0, "shock")], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb(), BOOK()],
     frames=[box("gi", -122, 0, 0, 50, 40, 72)], shots=[S(0, "prop:gi", .72, 50, el=3, fov=52)], sfx=[["boom", 0, 1.0], ["boom", "w5", .7]])
beat("And she was walking.", dict(GI, **UP), reading, perch={"milo": TOP}, look=DUSK, props=houses() + [bulb(), BOOK()], frames=[box("ft", -115, 4, -6, 34, 34, 28)], shots=[S(0, "prop:ft", .50, 40, el=9, fov=50)], sfx=[["boom", 0.0, .8], ["boom", "w3", .8]])
# 14 the buttons
beat("Then I saw the buttons.", UP, [F("milo", 0, "sus"), D("milo", "look", 0.2, turn=0, nod=8)], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb(), CON()], frames=[box("cn", -158, 0, 30, 6, 34, 36)], not_shown={"saw": "his view"}, shots=[S(0, "milo", "medium", 70, el=3, fov=46), S("w3", "prop:cn", .7, -72, el=0, fov=48)])
beat("SLOW. FAST. FASTER.", UP, [], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb(), CON()], frames=[box("b1", -156, 0, 51.2, 4, 26, 8), box("b2", -156, 0, 42.6, 4, 26, 8), box("b3", -156, 0, 34, 4, 26, 8)],
     shots=[S(0, "prop:b1", .165, -88, el=0, fov=42), S("w1", "prop:b2", .165, -88, el=0, fov=42), S("w2", "prop:b3", .165, -88, el=0, fov=42, punch="w2", punch_amount=.12)], sfx=[["ui_pop", 0, .8], ["ui_pop", "w1", .8], ["ui_error", "w2", .8]])
# 15 it is a treadmill
beat("That's when I got it.", UP, [F("milo", 0, "shock"), F("milo", "w3", "terror"), M("milo", "head_bang", 0) if 0 else D("milo", "pose", 0.3, pose={"arms.swing": (158, 158), "arms.raise": (-20, -20)}, keep=True)], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb()], shots=[S(0, "milo", "close", 66, el=2, fov=46)], sfx=[["ding", "w3", .6]])
ppl, dd, ph = crew(WHO, dict(grandma="tired"), FRONT)
allp = dict({k: v for k, v in ppl.items() if k != "milo"}, **UP, **GI); alld = [x for x in dd if x["who"] != "milo"] + reading
beat("Our road wasn't a road.", {k: v for k, v in ppl.items()}, dd, look=DUSK, props=ph + [bulb()], not_shown={"wasn't": "the belt with its end roller", "road": "the rolling belt"}, frames=[box("rl", 62, 6, -8, 20, 30, 26)], shots=[S(0, "prop:rl", .66, -34, el=8, fov=50)], sfx=[["rumble", 0, .5]])
beat("Our whole town was living on her treadmill.", allp, alld, perch={"milo": TOP}, look=DUSK, props=[x for x in ph if x.get("name") != "rope_yellow"] + [bulb(), CON(), BOOK()], not_shown={"treadmill": "the whole machine", "living": "the tiny houses", "town": "the tiny houses"},
     frames=[box("all", -50, 0, -26, 180, 50, 96)], shots=[S(0, "prop:all", .46, -48, el=18, fov=52, move="pull", amount=.45, drift=.15, decay=.94)], sfx=[["boom", 0, 1.0], ["whoosh", 0, .7]])
# 16
yell = {"arms.swing": (138, 138), "arms.raise": (-26, -26)}
beat("I yelled down, \"It's just one giant!", {"milo": [-77.5, 5.5, -90]}, [F("milo", 0, "scream"), D("milo", "pose", 0, pose=yell, keep=True), D("milo", "look", 0, turn=0, nod=14)], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb()], not_shown={"giant": "behind him", "yelled": "hands at his mouth"},
     shots=[S(0, "milo", "medium", -66, el=-3, fov=48)])
cr = {"dad": [-24, 3.5, 90], "zoe": [-32, 7, 90], "mayor": [-20, 12.5, 90], "remy": [-28, 13, 90], "pizza": [-14, 15.5, 90], "officer": [-15.5, 8.5, 90]}
crt = lambda **k: [D(r, "tread", 0, yaw=90, v=V, phase=PH.get(r, .5), **k) for r in cr]
beat("She doesn't even know we're here!\"", cr, crt() + [F(r, 0, "shock") for r in cr] + [D(r, "look", 0, turn=0, nod=-30) for r in cr] + [F("zoe", "w4", "happy"), F("remy", "w4", "happy")], look=DUSK, props=houses() + [bulb()], not_shown={"know": "they look up", "here": "tiny town"},
     frames=[box("cu", -47, 7.5, 0, 17, 11, 9)], shots=[S(0, ["dad", "zoe", "mayor", "remy"], .5, 52, el=15, fov=50)])
# 17
beat("Everybody cheered.", cr, crt() + [F(r, 0, "grin") for r in cr] + [D(r, "pose", 0, pose={"arms.swing": (172, 172), "arms.raise": (-14 - 5 * (i % 2), -14 - 5 * (i % 2))}, keep=True) for i, r in enumerate(cr)] + [D(r, "fly", round(.1 + .11 * (i % 3) + j * .5, 2), h=1.5 if j % 1 == 0 else 0, dur=.16) for i, r in enumerate(cr) for j in (0, 1)] + [D(r, "fly", round(.28 + .11 * (i % 3) + j * .5, 2), h=0, dur=.16) for i, r in enumerate(cr) for j in (0, 1)],
     perch={r: 0 for r in cr}, look=DUSK, props=houses() + [bulb()], frames=[box("ch", -47, 7.5, 0, 17, 11, 9.5)], shots=[S(0, ["dad", "zoe", "mayor", "remy"], .5, 52, el=4, fov=50)], sfx=[["sparkle", 0, .6]])
beat("And I had the best idea ever.", {"milo": [-79.5, 5.5, 20]}, [F("milo", 0, "neutral"), F("milo", "w4", "grin"), D("milo", "pose", "w4", pose={"rarm.swing": 172, "rarm.raise": 6}, keep=True)], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb()], shots=[S(0, "milo", "medium", 24, el=2, fov=46)], sfx=[["ding", "w5", .7]])
beat("I'd just ask her nicely.", dict(GI, milo=[-79.5, 5.5, 90]), reading + [F("milo", 0, "smug")], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb(), CON(), BOOK()], not_shown={"nicely": "a sweet smile", "ask": "next line", "her": "the smiling giant"}, frames=[box("fg", -118, 1, 38, 22, 28, 28)], shots=[S(0, "prop:fg", .44, 58, el=2, fov=46)])
# 18
beat("\"Excuse me, miss!", dict(GI, milo=[-81, 5.5, 90]), reading + [F("milo", 0, "talk"), D("milo", "wave", 0.0, side="r", face="happy")], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb(), CON(), BOOK()], not_shown={"excuse": "he waves", "miss": "the giant"},
     frames=[box("ex", -110, 2, 28, 70, 30, 48)], shots=[S(0, "prop:ex", .44, 14, el=4, fov=50)])
beat("Could you please stop walking?\"", {"milo": [-81, 5.5, 90]}, [F("milo", 0, "talk"), F("milo", "w3", "happy"), D("milo", "pose", 0, pose={"arms.swing": (96, 96), "arms.raise": (-30, -30)}, keep=True)], perch={"milo": TOP}, look=DUSK, props=houses() + [bulb()], not_shown={"stop": "hands together", "walking": "hands together", "please": "hands together"}, shots=[S(0, "milo", "close", 74, el=2, fov=46)])
# 19 everything stops
gs = [D("giant", "tread", 0, yaw=90, v=V, amp=10, phase=.2, until=.5, stop=True), D("giant", "pose", 0, pose=HOLDB, keep=True), F("giant", 0, "smug")]
beat("The thumps stopped.", GI, gs, look=DUSK, belt=[[0, V], [.45, V], [.62, 0]], props=houses() + [bulb(), CON(), BOOK()], not_shown={"thumps": "her giant shoes stand still"}, frames=[box("ft", -115, 4, -6, 34, 34, 28)], shots=[S(0, "prop:ft", .50, 40, el=9, fov=50)], sfx=[["boom", 0, .9]])
q, e, pq = crew(WHO, dict(), FRONT, until=.5, stop=True)
beat("The road stopped.", q, e + [F("milo", 0, "neutral"), F("milo", "w2", "shock"), F("mayor", 0, "neutral")], look=DUSK, belt=[[0, V], [.45, V], [.62, 0]], props=pq + [bulb()], frames=[box("rs", -26, 4, 0, 16, 14, 8.6)], shots=[S(0, ["milo", "remy"], .5, 46, el=8, fov=50)], sfx=[["squeak", .4, .7]])
q, e, pq = crew(WHO, dict(), FRONT, ropes=False); q = {"milo": [-24, 9, 14], "alien": [-16.6, 7, 8], "officer": [-30, 7, 20], "grandma": [-20.2, 2.6, 0], "fire": [-25.5, 1.2, 14]}
beat("For the first time ever, nobody had to walk.", q, [F("milo", 0, "shock"), F("milo", "w2", "joy"), F("alien", 0, "grin"), F("officer", 0, "grin"), F("grandma", 0, "neutral"), F("fire", 0, "grin"), M("officer", "jump_for_joy", .1, face="grin"), D("grandma", "sit", "w4", on="floor") if 0 else M("grandma", "big_sigh", .2, face="happy"), M("fire", "dance_floss", .2, face="grin", times=3), M("alien", "stretch_up", .1, face="grin"), M("milo", "fist_pump", "w4", face="joy")],
     look=DUSK, belt=0, props=houses() + [bulb()], not_shown={"walk": "they dance and rest", "time": "they dance and rest"}, frames=[box("fr", -24, 8, 0, 28, 8, 9), box("fm", -24, 8, 0, 13, 7, 8.4)], shots=[S(0, ["milo", "alien", "officer"], .46, 14, el=5, fov=50), S("w5", "milo", "medium", 18, el=3, fov=48)], sfx=[["sparkle", "w3", .6]])
# 20 she turns
HOLD2 = {"arms.swing": (74, 74), "arms.raise": (-15, -15), "head.nod": 4}
BK2 = lambda **k: P("wk_book", GX + 25.5, 0, 26.0, -90, 1.35, "redvol", **k)
wt = lambda *do, **k: ({"giant": [GX, 0, k.get("yaw", -90)], "milo": [-77.5, 5.5, k.get("my", 90)]}, list(do))
q = {"giant": [GX, 0, 90], "milo": [-77.5, 8.5, 70]}
beat("She turned around.", q, [D("giant", "turn", 0.08, yaw=-62), F("giant", 0, "smug"), F("milo", 0, "grin"), F("milo", "w2", "worried"), D("giant", "pose", 0, pose={"larm.swing": 60, "larm.raise": 6}, keep=True)], perch={"milo": TOP}, look=DUSK, belt=0, props=houses() + [bulb(), CON()], not_shown={"around": "she turns"},
     frames=[box("tu", -114, 0, 26, 30, 36, 44)], shots=[S(0, "prop:tu", .60, -62, el=9, fov=50)], sfx=[["whoosh", .1, .8], ["rumble", .2, .5]])
G2 = {"giant": [GX, 0, -72]}
beat("She looked at our tiny town.", dict(G2, milo=[-77.5, 8.5, 90]), [F("giant", 0, "smug"), D("giant", "look", 0, turn=0, nod=24), F("milo", 0, "worried")], perch={"milo": TOP}, look=DUSK, belt=0, props=houses() + [bulb(), CON()], not_shown={"tiny": "the little houses", "town": "the little houses", "looked": "her giant face"},
     frames=[box("tv", -14, 0, 0, 90, 40, 18), box("fc", -112, 1, 44, 20, 26, 24)], shots=[S(0, "prop:fc", .5, -64, el=8, fov=48), S("w3", "prop:tv", .92, 74, el=30, fov=62)])
beat("And she didn't say a word.", dict(G2, milo=[-77.5, 9.5, 90]), [F("giant", 0, "blank"), D("giant", "look", 0, turn=0, nod=14), F("milo", 0, "worried")], perch={"milo": TOP}, look=DUSK, belt=0, props=houses() + [bulb(), CON()], not_shown={"say": "her mouth stays shut", "word": "her mouth stays shut"},
     frames=[box("fc", -112, 2, 46, 20, 30, 22)], shots=[S(0, "prop:fc", .52, -58, el=0, fov=46)], sfx=[["heartbeat", 0, .7]])
# 21 the book
RB = {"arms.swing": (62, 62), "arms.raise": (-13, -13), "head.nod": 8}
GF = {"giant": [GX, 0, 30]}; import math
def front(d, up, yaw=30, side=0.0):
    r = math.radians(yaw); return [round(GX - math.sin(r) * d + math.cos(r) * side, 2), round(math.cos(r) * d + math.sin(r) * side, 2), up]
bk = front(25, 28)
beat("She just closed her book.", dict(GF, milo=[-79.5, 8, 60]), [D("giant", "pose", 0, pose=RB, keep=True), F("giant", 0, "blank"), F("giant", "w4", "worried"), F("milo", 0, "worried")], perch={"milo": TOP}, look=DUSK, belt=0, props=houses() + [bulb(), CON(), P("wk_book", *bk, 30, 1.35, "redvol", hide="w4"), P("wk_book_shut", *bk, 30, 1.35, "redvol2", show="w4")],
     not_shown={"closed": "it snaps shut", "book": "the red book"}, frames=[box("bo", bk[0] + 3, bk[1] - 8, 26, 26, 24, 38)], shots=[S(0, "prop:bo", .72, 22, el=2, fov=48)], sfx=[["paper", "w2", .6]])
beat("BOOM.", {"milo": [-79.5, 5.5, 90]}, [F("milo", 0, "terror"), D("milo", "fly", .03, h=TOP + 1.8, dur=.1), D("milo", "fly", .2, h=TOP, dur=.13), D("milo", "pose", 0, pose={"arms.swing": (150, 150), "arms.raise": (30, 30)}, keep=True)], perch={"milo": TOP}, look=DUSK, belt=0, props=houses() + [bulb()], not_shown={"boom": "it blows him off his feet"},
     fx=[["dust", 0.02, [-80, 5.5, TOP], {"n": 14, "spread": 4}]], frames=[box("bm", -79.5, 5.5, TOP, 6, 6, 8.4)], shots=[S(0, "milo", "medium", 62, el=0, fov=50, punch=0.02, punch_amount=.16)], sfx=[["boom", 0, 1.0], ["thunder", 0, .6]])
# 22 the grunt
beat("Then she let out one big, angry grunt.", {"giant": [GX, 0, -60]}, [F("giant", 0, "worried"), F("giant", "w4", "angry"), D("giant", "pose", "w4", pose={"torso.pitch": 7, "arms.raise": (24, 24), "head.nod": 10}, keep=True), D("giant", "look", 0, turn=0, nod=10)], look=DUSK, belt=0, props=houses() + [bulb(), CON()], not_shown={"grunt": "her angry face", "let": "her angry face"},
     frames=[box("an", -114, 2, 44, 20, 28, 26)], shots=[S(0, "prop:an", .50, -52, el=7, fov=46, punch="w5", punch_amount=.10)], sfx=[["growl", "w5", 1.0], ["rumble", "w5", .6]])
RC = lambda s: {"rarm.swing": s, "rarm.raise": -4, "torso.pitch": 10}
beat("And she reached for the buttons.", dict(milo=[-81, 5.5, 90], giant=[-128, 0, 90]), [F("giant", 0, "angry"), D("giant", "pose", 0.15, pose=RC(84), keep=True), F("milo", 0, "terror")], perch={"milo": TOP}, look=DUSK, belt=0, props=houses() + [bulb(), CON()], not_shown={"reached": "her giant arm"},
     frames=[box("re", -143, 0, 26, 40, 34, 44)], shots=[S(0, "prop:re", .62, 24, el=4, fov=50)], sfx=[["whoosh", .2, .8]])
# 23
beat("She didn't press SLOW.", {"giant": [-134, -27, 90]}, [F("giant", 0, "angry"), D("giant", "pose", 0, pose=RC(70), keep=True), D("giant", "pose", "w3", pose=RC(82), keep=True)], look=DUSK, belt=0, props=houses() + [bulb(), CON(), P("wk_press", -160, 0, 0, -90, 1.0, "lit", show="w3+0.12")], not_shown={"press": "her hand", "didn't": "her hand is on FASTER"},
     frames=[box("pb", -156, 2, 34, 6, 30, 30)], shots=[S(0, "prop:pb", .74, -70, el=7, fov=74, punch="w3+0.12", punch_amount=.12)], sfx=[["ui_error", "w3+0.12", 1.0], ["boom", "w3+0.12", .8]])
# 24
beat("I looked back.", {"milo": [-77.5, 5.5, -5]}, [D("milo", "turn", 0.1, yaw=-60), F("milo", 0, "worried"), F("milo", "w2", "terror")], perch={"milo": TOP}, look=DUSK, belt=18, props=houses() + [bulb()], shots=[S(0, "milo", "medium", -58, el=2, fov=48)], sfx=[["whoosh", .1, .6]])
FV = 20.0
run = lambda r, x, y, st="run": ([x, y, 90], D(r, "tread", 0, yaw=90, v=FV, style=st, phase=PH.get(r, .5)))
hang = [[-.5, 66, HY, 90, 0, 14, 1], ["w4", 71, HY, 90, -1.4, 30, 1], ["w9", 74, HY, 90, -3.6, 44, 1], ["w9+1.0", 75, HY, 90, -5.0, 52, 1]]
gr = {}; gd = []
for r, x, y in (("grandma", 45, -1.5), ("dad", 36, 6), ("alien", 40, 12)):
    gr[r], a = run(r, x, y); gd.append(a)
beat("Grandma's house was already hanging off the cliff.", gr, gd + [F(r, 0, "shock") for r in gr], look=DUSK, belt=FV, props=houses(pink=dict(path=hang), blue=dict(path=[[-.5, 26, HY, 0, 0, 0, 1], ["w7+1.2", 32, HY, 0, 0, 0, 1]])) + [bulb(), P("wk_streaks", 40, 4, .3, 0, 1, "streaks")], not_shown={"already": "it tips over the edge", "hanging": "it tips over the edge", "cliff": "the ocean below"},
     frames=[box("hg", 76, 0, -34, 42, 30, 58)], shots=[S(0, "prop:hg", .74, -28, el=5, fov=50)], sfx=[["rumble", 0, .7], ["wood_break", "w5", .9], ["squeak", "w7", .7]])
# 25
q = {}; e = []
for r, x, y, st in (("milo", -52, 8.5, "run"), ("officer", -46, 4, "run"), ("zoe", -42, 11, "panic"), ("remy", -39, 7.5, "panic"), ("grandma", -35, 2.8, "run"), ("mayor", -34, 11.5, "panic"), ("cowboy", -28, 7, "run"), ("alien", -29, 13.5, "panic"), ("pizza", -25, 3, "panic"), ("fire", -22, 10.5, "run"), ("dad", -18, 6, "run")):
    q[r], a = run(r, x, y, st); e.append(a)
beat("\"EVERYBODY RUN!\"", q, e + [F(r, 0, "shock") for r in q if r != "milo"] + [F("milo", 0, "scream")], look=DUSK, belt=FV, props=houses(pink=None, blue=dict(path=[[-.5, 36, HY, 0, 0, 0, 1], [1.5, 46, HY, 0, 0, 0, 1]]), yellow=dict(path=[[-.5, 2, HY, 0, 0, 0, 1], [1.5, 12, HY, 0, 0, 0, 1]])) + [bulb(), P("wk_streaks", -30, 18, .3, 0, .8, "streaks")], not_shown={"everybody": "the whole town", "run": "running"},
     frames=[box("rn", -44, 9, 0, 16, 12, 9)], shots=[S(0, "milo", .46, 74, el=1, fov=56, amount=.2)], sfx=[["footsteps_run", 0, .8], ["rumble", 0, .8]])

if "We all started running." in open(os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", "script.txt"), encoding="utf8").read():      # 26, new last line (user 2027-01-01)
    beat("We all started running.", dict(q), e + [F(r, 0, "scream" if r == "milo" else "shock") for r in q], look=DUSK, belt=FV, props=houses(pink=None, blue=None, yellow=dict(path=[[-.5, 8, HY, 0, 0, 0, 1], [2.5, 40, HY, 0, 0, 0, 1]])) + [bulb(), P("wk_streaks", -30, 18, .3, 0, .8, "streaks")],
         not_shown={"started": "running"}, shots=[S(0, "milo", .36, 72, el=9, fov=50, amount=.14)], sfx=[["footsteps_run", 0, .8], ["footsteps_run", .9, .8], ["rumble", 0, .8]])

CAST = {"milo": "noob", "grandma": "grandma", "dad": "dad", "mayor": "mayor", "zoe": "zoe", "remy": "remy", "alien": "alien", "cowboy": "cowboy", "fire": "firefighter", "pizza": "pizza_worker", "officer": "officer", "giant": "nora_giant"}
SND = {"car_pass": "bus_pass", "footsteps": "step_concrete", "footsteps_run": "step_concrete", "shimmer": "sparkle"}
for b in B:                                                              # real sound file names; walking and running get several steps
    out = []
    for n, t, g in b.get("sfx", []):
        m = SND.get(n, n)
        out += [[m, plus(t, k * .22), round(g * (1 - .15 * k), 2)] for k in range(4 if n.startswith("footsteps") else 1)]
    b["sfx"] = out
for b in B:                                                              # the first face is already on in the very first frame
    seen = set()
    for d in list(b["do"]):
        f = d.get("face")
        if f and d["who"] not in seen:
            seen.add(d["who"])
            if isinstance(d.get("at", 0), (int, float)) and -0.3 <= d.get("at", 0) <= 0.35:
                b["do"].insert(0, F(d["who"], -0.4, f))
for b in B:                                                              # starting poses are already held in the first frame
    for d in b["do"]:
        if d.get("do") == "pose" and d.get("at") in (0, -0.4) and d.get("keep"):
            d["at"], d["pre"] = 0, True
        if d.get("do") == "hold" and d.get("at") == 0:
            d["pre"] = True
plan = {"cast": CAST, "face_set": "classic", "belly": False, "no_wear": [], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
t = " ".join(b["text"] for b in B).split(); s = open(os.path.join(out, "script.txt"), encoding="utf8").read().split()
assert t == s, [(i, a, c) for i, (a, c) in enumerate(zip(t, s)) if a != c][:3]
print("beats", len(B))
for i, b in enumerate(B):
    print(i, b["text"][:44], end=" | ")
