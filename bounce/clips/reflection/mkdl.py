"""THE REFLECTION MOVES FIRST plan generator: python mkdl.py bounce/clips/reflection"""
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
ST, RM, HOUSE = "mr_street", "mr_rooms", "two_story_house"
DAY, ROOM, RNIGHT = "real_day", "lo_room", "lo_room_night"
F = lambda a, t, f: D(a, "face", t, face=f)
GS = lambda y: -28.4 - y            # where a reflection stands behind the shop window ...
GB = lambda y: -16.4 - y            # ... and behind the bathroom / barber mirror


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


def both(a, ra, move, at, lag=0.0, **k):
    """the reflection does it, the person copies it `lag` seconds later (mirror image)"""
    t = at if isinstance(at, str) else float(at)
    t2 = (t + "+%.2f" % lag) if isinstance(t, str) else t + lag
    return [M(ra, move, t, **k), M(a, move, t2, mirror=True, **k)]


# 1 HOOK: Ben's reflection leaps first, Ben scrambles to copy it
beat("In this town, your reflection moves first. And you have to copy it.", {"ben": [1.5, -10.4, 180], "rben": [1.5, GS(-10.4), 0]},
     [M("rben", "jump_star", 0.0, speed=1.5, face="joy"), M("ben", "jump_star", 0.75, mirror=True, face="worried"), M("rben", "wave_both", "w5", face="evil"), M("ben", "wave_both", "w5+0.45", mirror=True, face="worried"),
      M("rben", "dance_monkey", "w8", face="evil"), M("ben", "dance_monkey", "w8+0.4", mirror=True, face="worried")],
     set=ST, look=DAY, life=[2, 1], sfx=[["whoosh", 0.0, 0.7], ["sparkle", 0.1, 0.4], ["whoosh", 0.8, 0.5], ["boing", "w8", 0.4]],
     not_shown={"town": "the shopping street", "reflection": "the boy in the shop window moves by himself", "copy": "Ben copies him half a beat later"},
     frames=[box("pair", 1.4, -13.2, 0.2, 9.4, 5, 9.6)],
     shots=[S(0, "prop:pair", "medium", 24, el=3, fov=50), S("w7", "prop:pair", "medium", 32, el=1, fov=46)])
# 2 he misses: swirl on the glass, the two swap through it
beat("You see, if you miss one move, it switches places with you. Forever.", {"ben": [1.6, -10.4, 180], "rben": [1.6, GS(-10.4), 0]},
     [M("rben", "kick_high", 0.05, face="evil"), M("ben", "stumble", "w3", face="terror"),
      D("rben", "jump", "w7", dx=-3.6, dy=9.0, height=2.4), D("ben", "jump", "w7+0.5", dx=1.2, dy=-7.0, height=2.4),
      F("ben", "w7+0.5", "scream"), F("ben", "w7+0.7", "scream"), F("rben", "w7", "evil"), D("ben", "turn", "w10", yaw=0), M("ben", "box_punch", "w11", face="terror", times=4), M("rben", "flex_both", "w12", face="evil")],
     set=ST, look=DAY, life=[2, 1],
     props=[P("mr_swirl", 0, -13.9, 0.1, 0, 0.98, "swirl", show="w6", hide="w10", path=[["w6", 0, -13.9, 0, 0.1], ["w7", 0, -13.9, 0, 0.1]])],
     sfx=[["ui_scratch", "w5", 0.5], ["whoosh", "w7", 0.8], ["sparkle", "w7", 0.6], ["punch_light", "w11", 0.5], ["punch_light", "w12", 0.5]],
     not_shown={"miss": "Ben trips over", "switches": "they fly through the glass past each other", "places": "Ben is stuck inside", "forever": "he bangs on the glass"},
     frames=[box("pair", 0.4, -12.6, 0.2, 9.0, 5, 9.2), box("swap", -0.6, -10.6, 0.1, 9.6, 4, 9.4)],
     shots=[S(0, "prop:pair", "medium", 30, el=3, fov=48), S("w7", "prop:swap", "medium", 10, el=3, fov=56), S("w12", "prop:swap", "medium", 8, el=1, fov=44, tilt="scary")])
# 3 wave / dance
MP = {"milo": [1.5, -10.4, 180], "rmilo": [1.5, GS(-10.4), 0]}
beat("If it waves, you wave. If it dances, you dance.", MP,
     [M("rmilo", "wave_big_side", "w1", face="grin"), M("milo", "wave_big_side", "w3", mirror=True, face="worried"),
      M("rmilo", "dance_twist", "w6", face="joy"), M("milo", "dance_twist", "w8", mirror=True, face="worried", until="w9+0.5")],
     set=ST, look=DAY, life=[2, 1], sfx=[["ui_pop", "w2", 0.4], ["ui_pop", "w4", 0.4], ["boing", "w7", 0.4], ["boing", "w9", 0.4]],
     not_shown={"it": "Milo's reflection", "wave": "both wave", "waves": "the reflection waves first"}, frames=[box("pair", 1.3, -13.0, 0.2, 8.4, 5, 8.8)],
     shots=[S(0, "prop:pair", "medium", 28, el=2, fov=46), S("w5", "prop:pair", "medium", 34, el=1, fov=44)])
# 4 the barber
beat("The barber does the chicken dance at work.", {"bar": [57.4, -3.0, 180], "rbar": [57.4, GB(-3.0), 0], "gp": [63.0, -2.4, 0]},
     both("bar", "rbar", "dance_chicken", 0.0, 0.25, until="w7+0.4", face="terror") + [D("gp", "sit", 0, pre=True, on="barber"), F("gp", 0, "shock"), M("gp", "look_left", 0.3, face="shock")],
     set=RM, look=ROOM, sfx=[["boing", 0.2, 0.4], ["cloth", 0.7, 0.4], ["boing", "w4", 0.4]],
     not_shown={"barber": "the barber in front of his big mirror", "chicken": "elbows flapping", "work": "a customer waits in the red chair"},
     frames=[box("shop", 60.0, -4.5, 0.0, 10.4, 3, 10.4), box("refl", 56.6, -7.0, 1.0, 7.4, 6, 8.0)],
     shots=[S(0, "prop:shop", "medium", 14, el=4, fov=56), S("w4", "prop:refl", "medium", 30, el=5, fov=46)])
# 5 the chief
beat("The police chief does ballet next to every puddle.", {"chief": [-15.0, -7.4, 0]},
     [M("chief", "ballet_leg_back", 0.0, face="worried", until="w4+0.1"), M("chief", "spin_ballet", "w4+0.3", face="worried")],
     set=ST, look=DAY, sfx=[["sparkle", "w4", 0.4], ["whoosh", "w6", 0.4]],
     not_shown={"police": "the chief in uniform", "ballet": "one leg up, then a spin", "puddle": "a big puddle at his feet"},
     frames=[box("pud", -15.0, -5.6, 0.0, 7.6, 4, 7.6)], shots=[S(0, "prop:pud", "medium", -14, el=9, fov=50), S("w5", "chief", "medium", 10, el=3, fov=48)])
# 6 covered mirrors / the spoon
beat("We covered all the mirrors.", {"milo": [119.6, -4.6, 160], "mom": [124.6, -4.8, 200]},
     [D("milo", "pose", 0, pose={"arms.swing": (120, 120), "arms.raise": (6, 6)}, keep=True), D("mom", "pose", 0, pose={"arms.swing": (128, 128), "arms.raise": (6, 6)}, keep=True), F("milo", 0, "worried"), F("mom", 0, "worried"),
      D("milo", "turn", "w2", yaw=-30), D("mom", "turn", "w2+0.1", yaw=-20), M("mom", "nod_once_firm", "w4", face="happy")],
     set=RM, look=ROOM, sfx=[["cloth", 0.05, 0.8], ["cloth", "w3", 0.4]],
     props=[P("mr_sheet", 122.4, -7.35, 2.4, 0, 0.44, "sheet", path=[[0, 122.4, -7.0, 0, 0.6], [0.5, 122.4, -7.2, 0, 5.6], [0.7, 122.4, -7.2, 0, 5.2]]),
            P("mr_sheet", 122.4, -7.3, 2.2, 0, 0.44, "sheet low", show=0.5)],
     not_shown={"covered": "a sheet goes over the last mirror", "all": "seven mirrors under sheets"}, frames=[box("hall", 121.6, -5.6, 0.2, 10.4, 3, 10.4)],
     shots=[S(0, "prop:hall", "medium", 26, el=4, fov=52)])
beat("But you can't cover every spoon.", {"milo": [126.5, -1.9, 0]},
     [D("milo", "sit", 0, pre=True, on="breakfast"), F("milo", 0, "sus"), F("milo", "w4", "shock"), D("milo", "look", 0.1, turn=-24, nod=6), M("milo", "gasp_head", "w5", face="shock")],
     set=RM, look=ROOM, props=[P("mr_spoon", 128.8, 3.9, 1.1, -6, 0.72, "spoon", path=[[0, 128.8, 3.9, -30, -2.4], [0.35, 128.8, 3.9, -6, 1.2], [0.45, 128.8, 3.9, -6, 1.1], [1.6, 128.8, 3.9, 8, 1.1]])],
     sfx=[["metal", 0.1, 0.5], ["ding", "w5", 0.5]], not_shown={"spoon": "his reflection smirks and waves from the spoon"},
     frames=[box("sp", 128.0, 2.0, 1.6, 6.0, 3, 6.6), box("bowl", 128.8, 3.9, 2.8, 3.4, 1, 4.2)], shots=[S(0, "prop:sp", "medium", 4, el=3, fov=46), S("w4", "prop:bowl", "medium", 0, el=1, fov=40)])
# 7 how to spot one
beat("And there's only one way to spot a switched person.", {"chief": [18.2, -6.2, 30]},
     [M("chief", "point_right", 0.05, face="angry"), M("chief", "finger_wag", "w5", face="angry")],
     set=ST, look=DAY, sfx=[["wood_knock", 0.3, 0.5]], frames=[box("board", 15.0, -7.4, 0.4, 9.2, 2, 9.2), box("poster", 14, -7.6, 1.6, 5.4, 0.4, 6.4)],
     not_shown={"spot": "the CHECK THE HAND poster", "switched": "two waving people on the poster", "person": "the chief points at it"},
     shots=[S(0, "prop:board", "medium", 6, el=2, fov=52), S("w5", "prop:poster", "medium", 0, el=0, fov=42)])
beat("They do everything with the wrong hand.", {"rben": [9.4, -5.6, -8], "chief": [18.6, -5.2, 60]},
     [D("rben", "pose", 0, pre=True, pose={"larm.swing": 166, "larm.raise": -30}, keep=True), F("rben", 0, "evil"), M("rben", "wave_left", 0.0, face="evil", times=9), M("chief", "step_back_scared", "w2", face="shock"), M("chief", "point_two_hands", "w5", face="terror")],
     set=ST, look=DAY, sfx=[["ui_pop", "w5", 0.5], ["uhoh", "w5", 0.4]], frames=[box("duo", 11.8, -6.4, 0.2, 9.4, 2, 9.0)],
     not_shown={"they": "the switched Ben", "everything": "he waves", "wrong": "the same arm as the RUN! picture", "hand": "his left hand"},
     shots=[S(0, "prop:duo", "medium", 4, el=2, fov=48), S("w3", "rben", "medium", 0, el=1, fov=44, tilt="scary")])
# 9 Mom waves goodbye
beat("Then one morning, Mom waved goodbye to me.", {"mom": [-0.6, -7.6, 6], "milo": [3.4, -0.9, 0]},
     [D("milo", "walk", 0, to=[3.5, 0.3], style="happy"), F("milo", 0, "happy"), M("mom", "wave_left", "w3", face="happy", times=5), D("milo", "turn", "w4+0.1", yaw=150)],
     set=HOUSE, look=DAY, sfx=[["bird", 0.1, 0.5], ["door_close", 0.0, 0.5]], frames=[box("home", 1.5, -5.0, 0.2, 9.0, 4, 9.4)],
     not_shown={"waved": "Mom waves with her left hand", "morning": "sunny front yard", "goodbye": "Milo leaves for school"},
     shots=[S(0, "prop:home", "medium", -10, el=4, fov=54), S("w5", "mom", "medium", 0, el=2, fov=48)])
beat("With the wrong hand.", {"mom": [-0.6, -7.6, 6], "milo": [3.5, 0.3, 150]},
     [D("mom", "pose", 0, pre=True, pose={"larm.swing": 166, "larm.raise": -30}, keep=True), F("mom", 0, "evil"), M("mom", "wave_left", 0.0, face="evil", times=8), D("milo", "turn", "w1", yaw=20), F("milo", 0, "terror"), M("milo", "gasp_head", "w2", face="terror")],
     set=HOUSE, look=DAY, sfx=[["uhoh", 0.1, 0.5], ["boom", "w2", 0.5]], frames=[box("wv", -1.0, -7.6, 1.8, 4.6, 2, 5.6)], not_shown={"wrong": "Mom's left arm, just like the poster", "hand": "waving"},
     shots=[S(0, "prop:wv", "medium", -4, el=0, fov=42, tilt="scary"), S("w3", "milo", "close", 10, el=0, fov=44)])
# 11 the bathroom
beat("I ran to the bathroom and ripped the sheet off the mirror.", {"milo": [1.4, -2.8, -90], "rmom": [0.4, -10.6, 0]},
     [D("milo", "run", 0, to=[-4.4, -3.6]), F("milo", 0, "terror"), D("milo", "turn", "w5", yaw=218), D("milo", "pose", "w5+0.1", pose={"arms.swing": (118, 118), "arms.raise": (-4, -4)}, keep=True), M("milo", "pull_rope", "w6", face="angry", times=1),
      M("rmom", "bang_glass", 0.2, face="terror", until="w11+0.4")],
     set=RM, look=ROOM, props=[P("mr_sheet", 0, -7.0, 0.5, 0, 1.0, "sheet", hide="w10", path=[[0, 0, -7.0, 0, 0.5], ["w6", 0, -7.0, 0, 0.5], ["w8", -2.4, -6.4, -8, -4.5, 0, 0.9], ["w10", -4.6, -5.6, -16, -11.0, 0, 0.7]])],
     sfx=[["door_open", 0.0, 0.5], ["cloth", "w6", 0.9], ["whoosh", "w7", 0.7]], frames=[box("wallm", -1.2, -5.4, 0.0, 9.6, 4, 9.6)],
     not_shown={"bathroom": "tub, sink, tiles", "ripped": "the sheet slides off", "mirror": "the big gold mirror"},
     shots=[S(0, "prop:wallm", "medium", 8, el=5, fov=50), S("w8", "prop:wallm", "medium", 14, el=4, fov=46)])
beat("There was my real mom, banging on the glass.", {"milo": [-7.6, -3.4, 230], "rmom": [0.2, -9.9, 0]},
     [M("rmom", "bang_glass", -0.4, face="terror", until="w8+0.4"), F("milo", 0, "shock"), M("milo", "gasp_head", 0.1, face="shock")],
     set=RM, look=ROOM, sfx=[["wood_knock", "w5", 0.7], ["wood_knock", "w6", 0.7], ["wood_knock", "w8", 0.7]], frames=[box("mir", -0.8, -8.4, 0.6, 7.6, 2, 8.4)],
     not_shown={"real": "Mom, trapped in the mirror", "banging": "both fists on the glass"}, shots=[S(0, "prop:mir", "medium", 10, el=2, fov=48), S("w5", "rmom", "medium", 0, el=1, fov=42)])
beat("\"Make her miss a move!\" she yelled.", {"milo": [-7.6, -3.4, 230], "rmom": [0.2, -9.9, 0]},
     [M("rmom", "bang_glass", -0.4, face="scream", until="w4"), M("rmom", "point_two_hands", "w5", face="scream")],
     set=RM, look=ROOM, sfx=[["wood_knock", 0.1, 0.6]], not_shown={"her": "she points past Milo at the fake one", "move": "she waves her fists"}, shots=[S(0, "rmom", "close", -6, el=0, fov=44)])
beat("I turned around. Fake Mom was already in the doorway. Smiling.", {"milo": [-3.6, -2.4, 200], "mom": [-10.0, -7.6, -25]},
     [D("milo", "turn", 0.05, yaw=70), D("milo", "hide", "w3"), F("milo", 0, "shock"), F("milo", "w2", "terror"), F("mom", 0, "evil"), M("mom", "tilt_creepy", "w4", face="evil"), M("mom", "wave_left", "w10", face="evil", times=3)],
     set=RM, look=ROOM, sfx=[["cloth", 0.05, 0.4], ["boom", "w3", 0.6], ["squeak", "w8", 0.4]], frames=[box("doorw", -10.0, -7.6, 0.1, 6.0, 2, 8.6)],
     not_shown={"fake": "the switched Mom", "doorway": "the open bathroom door"},
     shots=[S(0, "milo", "medium", 56, el=2, fov=48), S("w3", "prop:doorw", "medium", -22, el=2, fov=48, tilt="scary"), S("w10", "mom", "close", -24, el=0, fov=42, tilt="scary")])
# the duel
RMOM = {"rmom": [0.0, -10.2, 0]}
CH = lambda: [M("rmom", "bang_glass", -0.4, face="worried", until=2.0)]
beat("So this time, I moved first.", dict(RMOM, milo=[1.4, 1.5, 10]),
     CH() + [M("milo", "tilt_neck_crack", 0.0, face="angry"), M("milo", "karate", "w3", face="angry", times=1)], set=RM, look=ROOM, sfx=[["click", 0.2, 0.5], ["whoosh", "w4", 0.6]],
     not_shown={"first": "Milo gets into position before she does"}, shots=[S(0, "milo", "medium", 6, el=-3, fov=46)])
NS = {"she": "Fake Mom copies him", "i": "Milo"}
for text, move, w2, a, b, sf, ex in (
        ("I did a cartwheel. She did a cartwheel.", "cartwheel", "w4", [0.2, 2.0, 0], [-3.4, 2.0, 0], [["whoosh", 0.1, 0.6], ["whoosh", "w4+0.1", 0.6]], []),
        ("I did a backflip. She did a backflip.", "back_flip", "w4", [2.6, 2.0, 0], [-6.4, 2.0, 0], [["whoosh", 0.15, 0.7], ["hit_soft", 0.75, 0.5], ["whoosh", "w4+0.15", 0.7], ["hit_soft", "w4+0.75", 0.5]], []),
        ("I did the splits. That one really hurt. She did the splits.", "split_wide", "w8", [2.6, 2.0, 0], [-6.4, 2.0, 0], [["cloth", 0.1, 0.5], ["squeak", "w4", 0.5], ["ui_scratch", 0.45, 0.5], ["cloth", "w8", 0.5]],
         [F("milo", "w4", "pain"), M("milo", "shake_tiny", "w4", face="pain", times=8)])):
    cw = move == "cartwheel"
    kw = dict(speed=0.55) if move == "split_wide" else {}
    beat(text, dict(RMOM, milo=a, mom=b), CH() + [M("milo", move, 0.0, face="angry", **kw), M("mom", move, w2, mirror=True, face="evil")] + ex, set=RM, look=ROOM, sfx=sf, not_shown=NS,
         frames=[box("msp", a[0] + (2.1 if cw else 0), a[1], 0.0, 8.8 if cw else 6.4, 2, 7.6 if cw else 8.6), box("fsp", b[0] - (2.1 if cw else 0), b[1], 0.0, 8.8 if cw else 6.4, 2, 7.6 if cw else 8.6)],
         shots=[S(0, "prop:msp", "medium", 8, el=2, fov=50)] + ([S("w4", "milo", "close", 4, el=0, fov=44)] if ex else []) + [S(w2, "prop:fsp", "medium", -8, el=2, fov=50)])
# the trick
beat("But a reflection can only copy what it sees.", {"milo": [2.4, 2.0, 0], "mom": [-4.6, 2.0, 0], "rmom": [0.0, -10.2, 0]},
     [M("mom", "tilt_snap", 0.0, face="evil"), M("milo", "tilt_thinking", "w3", face="neutral"), F("milo", "w6", "smug"), M("milo", "nod_once_firm", "w7", face="smug"), F("rmom", 0, "worried")],
     set=RM, look=ROOM, sfx=[["ui_tick", 0.1, 0.4], ["ding", "w6", 0.6]], not_shown={"reflection": "Fake Mom stares at him", "copy": "her head snaps from side to side", "sees": "Milo gets an idea"},
     shots=[S(0, "mom", "close", -4, el=0, fov=42, tilt="scary"), S("w3", "milo", "close", 6, el=0, fov=44)])
beat("So I put one hand behind my back.", {"milo": [2.4, 2.0, -50], "mom": [-5.4, 0.4, -90], "rmom": [0.0, -10.2, 0]},
     [D("milo", "pose", "w2", pose={"rarm.swing": -42, "rarm.twist": 42}, keep=True), F("milo", 0, "smug")], set=RM, look=ROOM, sfx=[["cloth", "w3", 0.5]],
     not_shown={"hand": "his right hand", "back": "he hides it"}, shots=[S(0, "milo", "medium", -128, el=4, fov=48)])
beat("She put one hand behind her back.", {"milo": [2.4, 2.0, 90], "mom": [-5.0, 1.6, 10], "rmom": [0.0, -10.2, 0]},
     [D("mom", "pose", "w1", pose={"larm.swing": -42, "larm.twist": 42}, keep=True), F("mom", 0, "evil"), M("mom", "tilt_creepy", "w4", face="evil")], set=RM, look=ROOM, sfx=[["cloth", "w2", 0.5]],
     not_shown={"hand": "her left arm", "back": "goes behind her"}, shots=[S(0, "mom", "medium", 38, el=1, fov=46)])
HID = {"milo": [1.8, 4.0, 125], "mom": [-6.2, 1.8, -62], "rmom": [0.0, -10.2, 0]}
beat("And behind my back, I waved.", HID,
     [M("milo", "wave_behind_back", 0.0, face="smug", until="w5+0.6"), D("mom", "pose", 0, pre=True, pose={"larm.swing": -42, "larm.twist": 42}, keep=True), F("mom", 0, "evil")], set=RM, look=ROOM,
     sfx=[["ui_pop", "w5", 0.6]], not_shown={"back": "we see Milo from behind", "waved": "his hidden hand waves"},
     frames=[box("bk", 0.4, 3.0, 0.2, 7.2, 3, 7.4), box("bk2", 0.6, 3.4, 0.3, 6.2, 3, 6.2)], shots=[S(0, "prop:bk", "medium", -48, el=7, fov=48), S("w4", "prop:bk2", "medium", -52, el=4, fov=44)])
beat("She didn't.", HID, [D("mom", "pose", 0, pre=True, pose={"larm.swing": -42, "larm.twist": 42}, keep=True), F("mom", 0, "evil"), F("mom", 0.35, "terror"), M("milo", "wave_behind_back", 0.0, face="smug", times=5)],
     set=RM, look=ROOM, sfx=[["uhoh", 0.3, 0.6]], shots=[S(0, "mom", "close", -48, el=1, fov=42)])
beat("The mirror sucked her in, and my real mom fell out, right into my arms.", {"mom": [-0.4, -2.6, 0], "rmom": [3.0, -13.0, 0], "milo": [3.9, 0.6, 150]},
     [F("mom", 0, "scream"), M("mom", "zero_gravity", 0.0, face="scream", until="w2"), D("mom", "jump", "w2-0.2", dx=0.0, dy=-9.8, height=2.6), D("mom", "hide", "w4"),
      F("milo", 0, "shock"), D("rmom", "jump", "w6", dx=-2.2, dy=12.0, height=2.6), F("mom", "w2-0.1", "scream"), F("mom", "w2+0.1", "scream"), F("mom", "w2+0.3", "scream"), F("rmom", "w6+0.2", "shock"), D("milo", "turn", "w10", yaw=90), D("milo", "hug", "w12", to="rmom", until=3.6), F("milo", "w13", "love"), F("rmom", "w13", "love")],
     set=RM, look=ROOM, props=[P("mr_swirl", 0, -7.6, 0.2, 0, 1.05, "swirl", hide="w9", path=[[0, 0, -7.6, 0, 0.2], ["w9", 0, -7.6, 0, 0.2]])],
     sfx=[["whoosh", 0.0, 0.8], ["rise", 0.1, 0.5], ["boom", "w4", 0.6], ["sparkle", "w8", 0.7], ["whoosh", "w8", 0.6], ["hit_soft", "w12", 0.6]],
     fx=[["sparkle", "w9", [1.4, -5.0, 4.0], {"n": 16, "spread": 3.0}], ["sparkle", "w13", [2.2, 0.0, 5.6], {"n": 12, "spread": 2.5}]],
     not_shown={"mirror": "the big gold mirror", "sucked": "she flies backwards into the glass", "fell": "the real Mom tumbles out", "arms": "a big hug"},
     frames=[box("portal", 1.6, -5.4, 0.1, 9.8, 4, 10.4)],
     shots=[S(0, "prop:portal", "medium", 6, el=2, fov=54, tilt="scary"), S("w6", "prop:portal", "medium", 4, el=2, fov=52), S("w11", ["milo", "rmom"], "medium", 8, el=2, fov=48)])
# the best copier in town
beat("Now I'm the best copier in town.", {"milo": [0.8, -10.4, 180], "rmilo": [0.8, GS(-10.4), 0], "chief": [-3.7, -11.6, -35], "bar": [5.9, -11.6, 35]},
     both("milo", "rmilo", "dance_disco", 0.0, 0.0, until="w6+0.5", face="joy") + [M("chief", "clap", 0.1, face="joy", until="w6+0.4"), M("bar", "clap", 0.0, face="joy", until="w6+0.4")],
     set=ST, look=DAY, life=[2, 1], sfx=[["sparkle", 0.1, 0.5], ["boing", "w3", 0.4]], not_shown={"best": "he and his reflection move as one", "town": "the chief and the barber clap", "copier": "exactly the same dance"},
     frames=[box("show", 0.7, -11.4, 0.1, 13.2, 4, 12.6)], shots=[S(0, "prop:show", "medium", 9, el=4, fov=56)])
# the ending
NT = {"milo": [0.9, -3.4, 180], "rmilo": [0.9, GB(-3.4), 0]}
TB = {"milo": ["toothbrush"], "rmilo": ["toothbrush"]}
beat("But last night, I was brushing my teeth.", NT, both("milo", "rmilo", "brush_teeth", -0.5, 0.0, until="w7+0.6", face="neutral"), held=TB, set=RM, look=RNIGHT, sfx=[["cloth", 0.4, 0.3], ["cloth", "w5", 0.3]],
     not_shown={"night": "moon in the window behind him", "teeth": "toothbrush in his mouth", "brushing": "both brush"}, frames=[box("br", 0.3, -7.4, 0.2, 7.6, 3, 8.6)], shots=[S(0, "prop:br", "medium", 26, el=3, fov=48)])
beat("And my reflection smiled,", {"milo": [0.9, 3.0, 180], "rmilo": [0.9, GB(-3.4), 0]}, [M("milo", "brush_teeth", -0.5, face="neutral", until="w3+0.5", mirror=True), D("rmilo", "pose", 0.0, pose="neutral"), F("rmilo", 0, "neutral"), F("rmilo", "w3-0.1", "grin"), M("rmilo", "tilt_creepy", "w3", face="grin")],
     held={"milo": ["toothbrush"]}, set=RM, look=RNIGHT, sfx=[["squeak", "w3", 0.4]], not_shown={"reflection": "he has stopped brushing"}, shots=[S(0, "rmilo", "close", 0, el=0, fov=42, tilt="scary")])
beat("and put one hand behind his back.", NT, [D("rmilo", "pose", "w1", pose={"larm.swing": -42, "larm.twist": 42}, keep=True), F("rmilo", 0, "grin"), M("milo", "freeze_eyes", 0.3, face="terror"), D("milo", "pose", 0, pre=True, pose={"larm.swing": 60}, keep=True)],
     set=RM, look=RNIGHT, sfx=[["cloth", "w2", 0.5], ["boom", "w6", 0.6]], not_shown={"hand": "his left hand", "back": "it slides behind him, Milo's own trick"},
     frames=[box("end", 0.9, -8.0, 0.3, 8.4, 3, 8.6)], shots=[S(0, "prop:end", "medium", 24, el=2, fov=46, tilt="scary")])

CAST = {"milo": "noob", "rmilo": "noob", "ben": "ben", "rben": "ben", "mom": "mom", "rmom": "mom", "bar": "dad_stache", "rbar": "dad_stache", "gp": "grandpa", "chief": "officer"}
# the first face of a scene is already on in its very first frame
for b in B:
    seen = set()
    for d in list(b["do"]):
        f = d.get("face")
        if f and d["who"] not in seen:
            seen.add(d["who"])
            if isinstance(d.get("at", 0), (int, float)) and -0.1 <= d.get("at", 0) <= 0.35:
                b["do"].insert(0, F(d["who"], -0.4, f))
    if "rmom" in b["place"] and "rmom" not in seen:
        b["do"].insert(0, F("rmom", -0.4, "worried"))
plan = {"cast": CAST, "belly": False, "no_wear": [], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("beats", len(B))
