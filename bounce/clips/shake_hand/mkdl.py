"""NEVER SHAKE HIS HAND plan generator: python mkdl.py bounce/clips/shake_hand"""
import json
import math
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
TOWN, GONE, RMS = "trade_town", "trade_town_gone", "trade_rooms"
DAY, SOUTH, DUSK, HALL, ROOM = "lie_day", "sh_day_s", "sh_dusk", "sh_hall", "lo_room"
F = lambda a, t, f: D(a, "face", t, face=f)
SAD, MAD, SCARED = "sad", "angry", "worried"
at0 = lambda who, pose: D(who, "pose", 0, pose=pose, keep=True)
walk = lambda who, x, y, at=0, **k: D(who, "walk", at, to=[x, y], **k)


def beat(text, place, do, held=None, **k):
    k.setdefault("life", [0, 0]); k.setdefault("props", []); k.setdefault("sfx", [])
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


def poof(name, x, y, t, sc=1.0, z=0.0, hold=.34):
    k = lambda d, s, w: [plus(t, d), x, y, w, z + (1 - s / sc) * 2.0 * sc, 0, max(s, .02)]
    return P("sh_poof", x, y, z, 0, sc, name, show=t, hide=plus(t, hold + .34), path=[k(0, .15 * sc, 0), k(.12, sc, 20), k(hold, 1.08 * sc, 50), k(hold + .32, .06 * sc, 90)])


def shake(a, b, t, until=None, sa=84, sb=84, ra=-6, rb=-6, n=4, step=.17):
    """a handshake: both right arms out, pumping up and down"""
    out = []
    for who, s, r in ((a, sa, ra), (b, sb, rb)):
        out.append(D(who, "pose", -0.4, pose={"rarm.swing": s, "rarm.raise": r}, keep=True))
        for i in range(n):
            out.append(D(who, "pose", plus(t, i * step), pose={"rarm.swing": s + (7 if i % 2 else -7), "rarm.raise": r}, keep=True))
    return out


def clasp(cx, cy, ya, yb, sa=1.0, sb=1.0, la=1.8, lb=1.8):
    """where two people must stand so that their two right hands really meet at (cx, cy)"""
    out = []
    for yaw, sc, reach in ((ya, sa, la), (yb, sb, lb)):
        a = math.radians(yaw); fx, fy, rx, ry = -math.sin(a), math.cos(a), math.cos(a), math.sin(a)
        out.append([round(cx - 1.5 * sc * rx - reach * sc * fx, 2), round(cy - 1.5 * sc * ry - reach * sc * fy, 2), yaw])
    return out


down = lambda who, t: D(who, "pose", t, pose={"rarm.swing": 0, "rarm.raise": 0}, keep=True)
RAISE = {"arms.swing": (172, 172), "arms.raise": (-6, -6)}

# 1 HOOK: right under the town rule board a cookie turns into a pile of gold
TH, GA = clasp(49.9, 3.4, -50, 50)
beat("In this town, if you shake someone's hand, you have to trade.", {"theo": TH, "gary": GA, "milo": [54.9, -1.4, 26], "tess": [43.6, -1.8, -26]},
     shake("theo", "gary", 0.0, n=5) + [F("theo", 0, "happy"), F("gary", 0, "neutral"), down("theo", 0.85), F("theo", 0.85, "grin"), D("theo", "turn", 0.9, yaw=-10), M("theo", "jump_for_joy", 1.2, face="grin"), F("gary", 0.8, "shock"), D("gary", "turn", 1.1, yaw=12), D("gary", "hold", 0.75, item="cookie"), F("gary", "w8", "happy"),
      F("milo", 0, "neutral"), F("milo", 0.7, "shock"), F("milo", "w8", "grin"), F("tess", 0, "happy"), F("tess", 0.7, "shock"), M("tess", "clap", "w8", face="happy")],
     set=TOWN, look=DAY, life=[1, 0], props=[P("lc_goldpile", 55.2, 3.0, .15, 10, 1.05, "gold1", hide=0.75), P("lc_goldpile", 44.6, 3.6, .15, -10, 1.25, "gold2", show=0.72), poof("poof1", 49.7, 3.6, 0.42, .95, .6), P("sh_potato", 57.7, -1.2, 2.2, 0, .9, "spud") if 0 else P("sh_gifts", 40.8, -3.0, .15, 10, 1.0, "gifts")],
     fx=[["sparkle", 0.55, [50, 1.5, 4], {"n": 8, "area": 3}]], sfx=[["cloth", 0.0, .7], ["ui_pop", .42, .9], ["whoosh", .42, .7], ["sparkle", .75, .7], ["ding", "w8", .5]],
     not_shown={"town": "main street and the TOWN RULE board", "shake": "first frame", "hand": "two hands", "trade": "a cookie for a pile of gold"},
     frames=[box("bd", 50.0, 1.0, 0.0, 13.6, 3, 10.6)], shots=[S(0, "prop:bd", "medium", 4, el=4, fov=50), S("w8", "prop:bd", "medium", -8, el=7, fov=46)])
# 2
CARY = [77.0, 7.4]
beat("So I traded a potato for a race car.", {"milo": [73.0, 12.0, -30], "baker": [79.6, 11.6, 26]},
     [D("milo", "pose", 0.0, pose={"rarm.swing": 118, "rarm.raise": 16}, keep=True), D("milo", "pose", "w4", pose={"rarm.swing": 96, "rarm.raise": 4}, keep=True), F("milo", 0, "smug"), F("milo", "w4", "grin"), F("baker", 0, "happy"), M("baker", "hands_on_hips_tap", 0.1, face="happy"), F("baker", "w4", "shock")], held={"milo": "sh_potato"},
     set=TOWN, look=DAY, life=[1, 0], props=[P("lc_sports", 77.4, 6.2, .08, 62, 1.0, "race car")], sfx=[["footsteps", 0.0, .4], ["ding", "w7", .5]], not_shown={"potato": "in his hand", "race": "the shiny red car", "traded": "next line"},
     frames=[box("deal", 76.2, 10.8, 0, 14.8, 5, 8.6)], shots=[S(0, "prop:deal", "medium", -4, el=6, fov=48)])
# 3
MI, BA = clasp(77.0, 12.6, -58, 58)
beat("I shook the baker's hand, and POOF.", {"milo": MI, "baker": BA},
     shake("milo", "baker", 0.0, n=8) + [F("milo", 0, "grin"), F("baker", 0, "happy"), F("baker", "w6", "shock")],
     set=TOWN, look=DAY, life=[2, 0], props=[P("lc_sports", 77.4, 4.6, .08, 62, 1.0, "race car"), P("sh_potato", 73.2, 15.4, .1, 0, .9, "potato"), poof("poof", 77.0, 12.6, "w6", 1.45, 0.0, .5)],
     sfx=[["cloth", 0.0, .5], ["ui_pop", "w6", 1.0], ["whoosh", "w6", .8], ["sparkle", "w6", .6]], not_shown={"baker's": "chef hat and apron", "hand": "a handshake", "poof": "a big cloud"},
     frames=[box("hs", 76.3, 11.6, .2, 8.6, 4, 7.8)], shots=[S(0, "prop:hs", "medium", 6, el=2, fov=46)])
# 4
beat("I got his car. And he really loved that potato.", {"milo": [76.6, 12.4, 0], "baker": [82.6, 13.6, 14]},
     [F("milo", 0, "joy"), M("milo", "fist_pump", 0.0, face="joy"), F("baker", 0, "happy"), D("baker", "pose", 0, pose={"arms.swing": (86, 86), "arms.raise": (-24, -24), "head.nod": 12}, keep=True), M("baker", "sway_slow", "w4", face="happy") if 0 else D("baker", "look", "w5", turn=0, nod=14), D("baker", "look", "w7", turn=0, nod=2), F("milo", "w5", "neutral")],
     set=TOWN, look=DAY, perch={"milo": 3.35}, life=[2, 0], props=[P("lc_sports", 76.6, 13.2, .08, 24, 1.0, "car"), P("sh_potato", 82.25, 15.2, 2.35, 14, 1.05, "potato", path=[[0, 82.25, 15.2, 14, 2.35], ["w5", 82.25, 15.2, 14, 2.35], ["w6", 82.25, 15.2, 26, 2.5], ["w7", 82.25, 15.2, 2, 2.35], ["w8", 82.25, 15.2, 20, 2.45]])],
     fx=[["sparkle", "w5", [82.4, 15, 5], {"n": 5, "area": 1.6}]], sfx=[["engine" if 0 else "hum", 0.0, .5], ["sparkle", "w5", .5]], not_shown={"car": "he stands on it", "potato": "the baker hugs it", "loved": "his happy face"},
     frames=[box("cr", 76.6, 12.4, 0, 9.6, 5, 9.6)], shots=[S(0, "prop:cr", "medium", -8, el=3, fov=50), S("w4", "baker", "medium", -6, el=2, fov=42)])
# 5
beat("You see, people here will trade anything.", {"kai": [72.5, 3.6, -4], "nora": [76.1, 2.6, 0], "gary": [79.7, 3.6, 4], "grandma": [73.6, -1.2, -10], "tess": [79.0, -1.6, 10]},
     [F(w, 0, "happy") for w in ("kai", "nora", "gary", "grandma", "tess")] + [M("grandma", "wave_both", 0.1, face="happy"), M("tess", "clap", 0.2, face="happy"), F("nora", "w4", "grin"), F("gary", "w4", "grin")], held={"kai": "sh_sign_trade", "nora": "sh_sign_cat", "gary": "sh_sign_socks"},
     set=TOWN, look=DAY, life=[3, 0], sfx=[["ding", "w5", .4]], not_shown={"people": "five neighbours with signs and full tables", "trade": "the signs", "anything": "socks, a cat"},
     frames=[box("mk", 77.2, 3.4, .4, 17.6, 4, 10.4)], shots=[S(0, "prop:mk", "medium", 3, el=5, fov=50)])
# 6
beat("Grandpa traded his hair for a sandwich.", {"gpa": [59.8, .6, -14], "chef": [55.4, -.4, 16]},
     [F("gpa", 0, "happy"), D("gpa", "eat", "w5", until="w7") if 0 else F("gpa", "w5", "grin"), F("chef", 0, "smug"), M("chef", "hair" if 0 else "sway_slow", 0.0, face="smug"), D("chef", "pose", 0.2, pose={"larm.swing": 160, "larm.raise": -24, "head.tilt": 8}, keep=True), F("chef", "w3", "happy")], held={"gpa": "sh_sandwich"},
     set=TOWN, look=DAY, life=[2, 0], sfx=[["ui_pop", "w3", .5]], not_shown={"grandpa": "bald and happy", "hair": "it is on the sandwich man now", "sandwich": "in his hand"},
     frames=[box("gp", 59.0, .2, 0, 14.8, 4, 7.6), box("gs", 61.3, .6, .4, 6.6, 3, 6.4)], shots=[S(0, "prop:gp", "medium", 0, el=3, fov=46), S("w5", "prop:gs", "medium", 8, el=1, fov=42)])
# 7
beat("The mayor traded voices with a duck. Now he quacks every speech.", {"mayor": [76, -2.2, 0], "lily": [70.0, 6.0, 215], "dex": [84.9, 6.2, 140], "holly": [65.6, 3.0, 235], "jax": [88.8, 3.0, 125]},
     [F("mayor", 0, "talk"), M("mayor", "arms_wide_hug", 0.1, face="talk"), F("mayor", "w7", "shock"), D("mayor", "pose", "w8", pose={"rarm.swing": 160, "larm.swing": 20}, keep=True), D("mayor", "pose", "w10", pose={"rarm.swing": 100, "larm.swing": 130}, keep=True)] + [F(w, 0, "happy") for w in ("lily", "dex", "holly", "jax")] + [M("lily", "clap", 0.1, face="happy"), M("dex", "clap", 0.3, face="happy"), M("jax", "belly_laugh", "w8", face="happy")],
     set=TOWN, look=DAY, perch={"mayor": .8}, life=[0, 0], props=[P("sh_podium", 76, .4, .12, 0, 1.0, "speech"), P("sh_duck", 80.4, .6, 1.0, 14, 1.05, "duck", path=[[0, 80.4, .6, 14, .12 + .9], [.5, 80.4, .6, 22, 1.02], [.62, 80.4, .6, 22, 1.4], [.74, 80.4, .6, 10, 1.02], ["w8", 80.4, .6, 10, 1.02], ["w8+0.12", 80.4, .6, 20, 1.5], ["w8+0.25", 80.4, .6, 12, 1.02]]), P("sh_gifts" if 0 else "sh_sign", 200, 0, 0, 0, 1, "far") if 0 else P("sh_bub_duck", 81.0, 1.2, 5.1, 0, .92, "bubble d", hide="w7"), P("sh_bub_quack", 73.5, .4, 6.6, 0, .9, "bubble q", show="w7+0.1")],
     sfx=[["squeak", "w8", .6], ["ui_pop", "w7", .5], ["squeak", "w10", .5]], not_shown={"mayor": "at his podium", "voices": "the duck says HELLO, CITIZENS!", "duck": "with a top hat", "quacks": "his bubble: QUACK!", "speech": "a crowd listens"},
     frames=[box("sp", 78.6, 0, 0, 13.4, 4, 9.6), box("sp2", 75.0, 0, 1.6, 8.6, 4, 9.0)], shots=[S(0, "prop:sp", "medium", 6, el=3, fov=50), S("w7", "prop:sp2", "medium", -6, el=2, fov=46)])
# 8 / 9 Lily wants her bike back
LB = {"lily": [92.8, 2.6, -40], "dex": [97.6, 2.0, 30]}
beat("And there's only one way to get something back.", LB,
     [F("lily", 0, "sad"), M("lily", "beg", 0.1, face="sad"), F("dex", 0, "smug"), M("dex", "shake_no", 0.4, face="smug"), F("lily", "w6", "cry")],
     set=TOWN, look=DAY, life=[2, 0], props=[P("bike", 100.6, 3.2, .1, 64, 1.0, "bike"), P("teddy", 90.6, 3.8, .1, 0, 1.2, "teddy")], sfx=[["uhoh", "w3", .4]], not_shown={"back": "she wants her bike back", "one": "one way", "get": "she begs"},
     frames=[box("lb", 94.6, 2.2, 0, 18.0, 4, 7.6)], shots=[S(0, "prop:lb", "medium", -4, el=4, fov=48)])
beat("You have to give up something you love even more.", {"lily": [93.6, 3.2, -66], "dex": [97.4, 1.9, 60]},
     [F("lily", 0, "cry"), F("dex", 0, "neutral"), D("lily", "pose", "w3", pose={"rarm.swing": 86, "rarm.raise": -6}, keep=True), F("dex", "w4", "shock"), F("dex", "w8", "sad"), D("lily", "look", 0, turn=0, nod=12)], held={"lily": "teddy"},
     set=TOWN, look=DAY, life=[2, 0], props=[P("bike", 101.0, 3.4, .1, 24, 1.0, "bike")], sfx=[["cloth", "w3", .4]], not_shown={"give": "she holds out her teddy", "love": "her tears", "up": "her bear"},
     frames=[box("lt", 94.6, 3.6, 0, 8.0, 3, 7.0)], shots=[S(0, "prop:lt", "medium", -40, el=1, fov=42)])
# 10
beat("But I didn't love anything. I just wanted more.", {"milo": [76.4, 12.2, 0]},
     [F("milo", 0, "neutral"), M("milo", "shake_no", 0.1, face="neutral"), F("milo", "w5", "evil"), M("milo", "rub_hands", "w5", face="evil")],
     set=TOWN, look=DAY, life=[1, 0], perch={"milo": 3.35}, props=[P("lc_sports", 76.4, 13.0, .08, -24, 1.0, "car"), P("lc_goldpile", 83.2, 9.4, .1, 20, 1.2, "gold"), P("sh_gifts", 69.8, 9.8, .1, -10, 1.3, "gifts")], sfx=[["rise", "w5", .5]], not_shown={"anything": "his shrug", "more": "greedy hands", "love": "blank face"},
     frames=[box("on", 76.4, 12.4, 0, 10.0, 5, 10.0)], shots=[S(0, "prop:on", "medium", 8, el=4, fov=50), S("w5", "milo", "close", -6, el=0, fov=44)])
# 11 car -> pool -> castle
MC, HO = clasp(3.2, 14.6, 58, -58)
beat("I traded the race car for a pool. I traded the pool for a castle.", {"milo": MC, "holly": HO, "mayor": HO},
     shake("milo", "holly", 0.0, n=6) + [down("milo", "w4+0.1"), down("holly", "w4+0.1")] + shake("milo", "mayor", "w8-0.3", n=8)[1:] + [down("mayor", "w12+0.2"), F("milo", 0, "grin"), F("holly", 0, "happy"), F("mayor", 0, "happy"), D("mayor", "hide", 0) if 0 else D("mayor", "show", "w8"), D("holly", "hide", "w8"), F("milo", "w4", "shock"), F("milo", "w6", "joy"), M("milo", "jump_for_joy", "w6", face="joy"),
      D("milo", "turn", "w12", yaw=172), D("mayor", "turn", "w12", yaw=192), D("milo", "pose", "w13+0.15", pose=RAISE, keep=True), F("milo", "w13", "scream"), F("mayor", "w13", "shock")],
     set=TOWN, look="sh_day_turn", life=[0, 0], props=[P("lc_sports", -3.4, 9.6, .08, 24, 1.0, "race car", hide="w4+0.2"), poof("poof a", -3.4, 10.4, "w4", 1.7, 0, .4), P("sh_pool", -3.6, 8.4, .1, 20, .92, "pool", show="w4+0.2", hide="w12+0.3"), poof("poof b", 0, 26.0, "w12", 4.6, 0, .5), P("bb_scooter", 13, 24.0, .1, 20, 1.0, "scooter")],
     fx=[["sparkle", "w13+0.4", [0, 27, 9], {"n": 12, "area": 8}]], sfx=[["ui_pop", "w4", .9], ["whoosh", "w4", .7], ["thud", "w4+0.3", .6], ["ui_pop", "w12", 1.0], ["whoosh", "w12", .9], ["boom", "w13", .8], ["sparkle", "w13+0.4", .7]],
     not_shown={"race": "the red car", "pool": "it pops up", "castle": "the cloud opens and there it stands", "traded": "handshakes and clouds"},
     frames=[box("pl", -.6, 12.0, 0, 15.4, 5, 9.4), box("pl1", 1.5, 12.0, 0, 16.0, 5, 9.4), box("cs", 0, 38, -5, 32, 5, 45)], shots=[S(0, "prop:pl1", "medium", -4, el=6, fov=52), S("w8", "prop:pl", "medium", 5, el=9, fov=54), S("w12-0.1", "prop:cs", "medium", 178, el=2, fov=68)])
# 12
beat("By Friday, I owned half the town.", {"milo": [0, 33.6, 180]},
     [F("milo", 0, "smug"), M("milo", "superhero", 0.0, face="smug"), M("milo", "arms_wide_hug", "w4", face="joy"), F("milo", "w4", "joy")],
     set=TOWN, look=SOUTH, perch={"milo": .85}, life=[0, 0], props=[P("sh_sign", -6.4, 31.0, .1, 194, 1.0, "s1"), P("sh_sign", 6.4, 31.0, .1, 166, 1.0, "s2"), P("lc_goldpile", -3.8, 30.0, .1, 160, 1.0, "g1"), P("lc_goldpile", 3.9, 30.2, .1, 200, 1.0, "g2"), P("lc_car_blue", -11.6, 25.4, .08, 160, 1.0, "c1"), P("lc_car_yellow", 11.6, 25.4, .08, 200, 1.0, "c2")], sfx=[["sparkle", "w3", .5]], not_shown={"friday": "signs everywhere", "town": "castle, cars, statues", "half": "MILO'S signs"},
     frames=[box("own", 0, 32, 0, 15.6, 5, 15.6)], shots=[S(0, "prop:own", "medium", 176, el=4, fov=52)])
# 13
beat("My little brother didn't care. He just wanted to play catch.", {"bro": [-1.4, 6.4, 0], "milo": [-7.4, -4.6, 0]},
     [walk("bro", -2.6, 4.6, 0, until="w4") if 0 else F("bro", 0, "happy"), M("bro", "jump_for_joy", "w5", face="happy"), F("milo", 0, "blank"), D("milo", "sit", 0, on="throne", pre=True)], held={"bro": "sh_ball"},
     set=RMS, look=HALL, props=[P("sh_door", 4.5, -7.9, 0, 0, 1.0, "door"), P("sh_bub_catch", 1.4, 5.6, 5.0, 0, .8, "bubble", show="w8")], sfx=[["boing", "w5", .4], ["ui_pop", "w8", .5]], not_shown={"little": "he is small", "brother": "red cap, green shirt", "play": "his bubble", "catch": "PLAY CATCH?"},
     frames=[box("br", -.6, 6.0, 0, 8.0, 4, 8.6)], shots=[S(0, "bro", "medium", 10, el=0, fov=44), S("w5", "prop:br", "medium", -14, el=2, fov=46)])
# 14
beat("\"Not now,\" I said.", {"milo": [-7.4, -4.6, 0], "bro": [-3.6, 1.6, 150]},
     [D("milo", "sit", 0, on="throne", pre=True), F("milo", 0, "blank"), D("milo", "pose", 0.05, pose={"rarm.swing": 96, "rarm.raise": 26}, keep=True), D("milo", "pose", .4, pose={"rarm.swing": 70, "rarm.raise": 44}, keep=True), D("milo", "look", 0.1, turn=30), F("bro", 0, "sad")],
     set=RMS, look=HALL, props=[P("sh_ball", -5.2, 2.4, .1, 0, .9, "ball")], sfx=[["uhoh", 0.2, .4]], not_shown={"now": "he waves him away", "not": "looks away"}, frames=[box("th", -6.6, -4.6, 0, 8.4, 3, 9.8)], shots=[S(0, "prop:th", "medium", -6, el=1, fov=44)])
# 15
beat("He's a weird kid. He's never had a birthday. I never even asked why.", {"bro": [-.6, 1.6, 0], "milo": [-7.4, -4.6, 0]},
     [F("bro", 0, "neutral"), D("bro", "sit", 0, on="floor", pre=True), D("bro", "look", 0.2, turn=0, nod=14), F("bro", "w4", "sad"), D("milo", "sit", 0, on="throne", pre=True), F("milo", 0, "blank"), M("milo", "shrug" if 0 else "shake_no", "w10", face="blank")],
     set=RMS, look=HALL, props=[P("sh_ball", .9, 3.2, .1, 10, .8, "ball", path=[[0, .9, 3.2, 10, .1], [.5, 1.5, 3.4, 60, .1], [1.0, .9, 3.2, 10, .1]]), P("sh_door", 4.5, -7.9, 0, 0, 1.0, "door")], sfx=[["ding", "w6", .4]], not_shown={"birthday": "his day is crossed out", "weird": "alone with his ball", "kid": "on the floor", "asked": "Milo doesn't even look"},
     frames=[box("cal", 1.25, -7.6, 4.3, 3.5, .5, 3.8), box("th", -7.4, -4.6, 0, 7.4, 3, 9.8)], shots=[S(0, "bro", "medium", 12, el=6, fov=44), S("w4", "prop:cal", "medium", 6, el=2, fov=40), S("w9", "prop:th", "medium", 10, el=1, fov=44)])
# 16
DOOR = lambda *keys: P("sh_door", 4.5, -7.9, 0, 0, 1.0, "door", path=list(keys)) if keys else P("sh_door", 4.5, -7.9, 0, 0, 1.0, "door")
beat("Then last night, somebody knocked.", {"milo": [1.6, -1.2, 215], "bro": [-6.2, 1.8, 200]},
     [F("milo", 0, "neutral"), walk("milo", 3.4, -2.8, 0, until="w4"), F("milo", "w4", "shock"), F("bro", 0, "neutral"), F("bro", "w4", SCARED)],
     set=RMS, look=HALL, props=[DOOR([0, 4.5, -7.9, 0, 0], ["w4", 4.5, -7.9, 0, 0], ["w4+0.05", 4.5, -7.86, -2.2, 0], ["w4+0.14", 4.5, -7.9, 0, 0], ["w4+0.26", 4.5, -7.86, -2.2, 0], ["w4+0.35", 4.5, -7.9, 0, 0]), P("sh_ball", -7.8, 3.0, .1, 0, .8, "ball")],
     sfx=[["wood_knock", "w4", 1.0], ["wood_knock", "w4+0.22", 1.0], ["wood_knock", "w4+0.44", 1.0]], not_shown={"night": "torches and stained glass", "knocked": "the big door jumps", "somebody": "next line"},
     frames=[box("dr", 5.6, -6.0, 0, 9.4, 4, 10.6)], shots=[S(0, "prop:dr", "medium", -10, el=2, fov=48)])
# 17
SHD = lambda x, y, yaw=8: P("sh_shadow", x, y, .125, yaw, 1.0, "shade")      # Milo has a shadow, the man has none
OPEN = P("sh_door", 4.5, -7.9, 0, -104, 1.0, "door")
beat("A tall man in a gray suit. And he had no shadow.", {"man": [7.0, -6.2, 0], "milo": [1.9, -1.6, 235]},
     [F("man", 0, "smug"), F("milo", 0, "shock"), D("man", "look", "w3", turn=0, nod=6), F("milo", "w7", "terror")],
     set=RMS, look=HALL, props=[DOOR([0, 4.5, -7.9, -30, 0], [.7, 4.5, -7.9, -104, 0]), SHD(1.9, -1.6)], sfx=[["door_open", 0.0, .8], ["boom", "w3", .6], ["uhoh", "w10", .5]], not_shown={"tall": "he fills the doorway", "gray": "suit, tie and hat", "shadow": "Milo has one, he has none"},
     frames=[box("dw", 7.0, -7.0, 0, 7.6, 3, 10.0), box("floor", 4.8, -1.0, -1.6, 10.6, 4, 9.0)], shots=[S(0, "prop:dw", "medium", 4, el=-2, fov=46), S("w7", "prop:floor", "medium", 0, el=19, fov=48)])
# 18
MANH, MILH = [7.2, -1.8, 58], [2.6, .8, -112]
beat("\"I'll give you the whole town,\" he said. \"And all I want is the thing you never look at.\"", {"man": [7.2, -1.8, 20], "milo": [1.8, 1.0, -100], "bro": [-7.6, 5.0, -40]},
     [F("man", 0, "talk"), D("man", "pose", 0.1, pose={"arms.swing": (60, 60), "arms.raise": (46, 46)}, keep=True), F("man", "w6", "smug"), D("man", "pose", "w10", pose={"arms.swing": (0, 0), "arms.raise": (0, 0)}, keep=True), D("man", "pose", "w13", pose={"rarm.swing": 80, "rarm.raise": 10}, keep=True), F("milo", 0, "neutral"), F("milo", "w3", "evil"), F("bro", 0, "neutral")],
     set=RMS, look=HALL, props=[OPEN, SHD(1.8, 1.0), P("sh_ball", -5.4, 6.4, .1, 0, .8, "ball")], sfx=[["shimmer", "w3", .4], ["rise", "w13", .4]], not_shown={"give": "his open arms", "town": "the street outside the door", "whole": "his arms open wide", "thing": "next line", "look": "he looks past Milo"},
     frames=[box("two", 4.6, -.6, 0, 9.4, 4, 8.8)], shots=[S(0, "prop:two", "medium", 6, el=2, fov=48), S("w8", "man", "medium", -12, el=-3, fov=42)])
# 19: his little brother sits right behind the ball
beat("I looked at the old ball on the floor. \"Deal.\"", {"bro": [-6.4, 2.0, -16], "milo": [1.8, 1.0, 100], "man": [7.2, -1.8, 58]},
     [D("bro", "sit", 0, on="floor", pre=True), F("bro", 0, "happy"), D("bro", "wave", 0.4, face="happy"), F("milo", 0, "neutral"), D("milo", "turn", "w8-0.3", yaw=20), F("milo", "w8", "smug"), F("man", 0, "smug")],
     set=RMS, look=HALL, props=[OPEN, SHD(1.8, 1.0), P("sh_ball", -4.7, 4.8, .1, 0, 1.0, "ball")], sfx=[["ding", "w8", .5]], not_shown={"ball": "patched and old", "floor": "his brother sits right behind it", "looked": "Milo's look"},
     frames=[box("bl", -5.4, 3.6, 0, 5.4, 4, 4.4)], shots=[S(0, "prop:bl", "medium", -8, el=10, fov=42), S("w8-0.1", "milo", "medium", 12, el=0, fov=42)])
# 20
ICE = lambda t: [["sparkle", t, [4.9, .2, 4.0], {"n": 8, "area": 1.4}], ["mist", t, [4.9, .2, 3.6], {"n": 5, "spread": 1.6}]][:1]
beat("I shook his hand. It was freezing.", dict(zip(("milo", "man"), clasp(4.4, 1.2, -58, 58, 1.0, 1.34, 1.8, 1.7))),
     shake("milo", "man", 0.0, sa=92, sb=62, n=6) + [F("milo", 0, "smug"), F("man", 0, "smug"), F("milo", "w4", "terror"), D("milo", "ink", 99) if 0 else M("milo", "shiver", "w5", face="terror")],
     set=RMS, look=HALL, props=[OPEN, SHD(2.1, 1.6)], fx=ICE("w4"), sfx=[["cloth", 0.0, .5], ["boom", "w3", .5], ["shimmer", "w4", .7]], not_shown={"hand": "a small hand in a big gray one", "freezing": "he shivers"},
     frames=[box("hs", 4.2, .2, .8, 8.2, 3, 7.6)], shots=[S(0, "prop:hs", "medium", 6, el=2, fov=46), S("w4", "milo", "medium", -34, el=1, fov=42)])
# 21
beat("But the ball was still there. My brother wasn't.", {"milo": [1.0, 2.0, 60]},
     [F("milo", 0, "neutral"), D("milo", "turn", 0.0, yaw=62), F("milo", "w4", "shock"), F("milo", "w7", "terror"), M("milo", "look_left_right_fast", "w7", face="terror")],
     set=RMS, look=HALL, props=[P("sh_door", 4.5, -7.9, 0, -104, 1.0, "door"), P("sh_ball", -4.7, 4.8, .1, 0, 1.0, "ball")], sfx=[["boom", "w6", .8]], not_shown={"ball": "alone on the floor", "brother": "his spot is empty"},
     frames=[box("bl", -5.4, 3.6, 0, 5.4, 4, 4.4)], shots=[S(0, "prop:bl", "medium", -4, el=12, fov=42), S("w6", "milo", "medium", 10, el=0, fov=42)])

# ------------------------------------------------------------------ outside, at sunset
TREAS = [P("sh_sign", -7.6, 30.6, .1, 194, 1.0, "s1"), P("sh_sign", 7.6, 30.6, .1, 166, 1.0, "s2"), P("lc_car_blue", -11.6, 22.6, .08, 150, 1.0, "c1"), P("lc_car_yellow", 11.8, 22.6, .08, 208, 1.0, "c2")]
TREAS2 = [TREAS[0], P("sh_sign", 11.2, 29.6, .1, 162, 1.0, "s2")] + TREAS[2:3] + [P("lc_car_yellow", 16.5, 23.6, .08, 208, 1.0, "c2")]
N = dict(set=TOWN, look=DUSK)
MAN, BRO, MIL = [6.4, 7.4, 14], [2.3, 6.4, 14], [-1.4, 16.0, 168]
HANDS = [D("man", "pose", 0, pose={"larm.swing": 0, "larm.raise": 12}, keep=True), D("bro", "pose", 0, pose={"rarm.swing": 0, "rarm.raise": 64}, keep=True)]
HB = [["man", "bro", 0, "end"]]
# 22
beat("I ran outside. The man was walking away, holding his little hand.", {"milo": [0, 34.0, 180], "man": [2.2, 15.4, 180], "bro": [-2.0, 15.4, 180]},
     [D("milo", "run", 0, to=[0, 22.6], until="w3"), F("milo", 0, "terror"), D("man", "show", "w3-0.05"), D("bro", "show", "w3-0.05"), D("milo", "hide", "w3-0.05"), D("man", "stroll", "w3-0.3", to=[2.2, 5.0], step=.46, leg=24), D("bro", "stroll", "w3-0.3", to=[-2.0, 5.0], step=.33, leg=27), F("man", 0, "blank"), F("bro", 0, "sad"), D("man", "pose", 0, pose={"rarm.swing": 0, "rarm.raise": 12}, keep=True), D("bro", "pose", 0, pose={"larm.swing": 0, "larm.raise": 64}, keep=True)],
     props=TREAS, contacts=HB, sfx=[["footsteps_run", 0.0, .6], ["footsteps", "w3+0.2", .45], ["footsteps", "w3+1.1", .35]], not_shown={"outside": "sunset over the street", "walking": "from behind", "little": "small hand in the gray one", "hand": "held tight", "man": "no shadow"},
     frames=[box("wk", 0, 13.0, 0, 8.4, 6, 8.6)], shots=[S(0, "milo", "wide", 172, el=5, fov=52, follow=True), S("w3", ["man", "bro"], "medium", 8, el=9, fov=52, follow=True)], **N)
# 23
beat("\"Take the castle! Take the whole town!\" I yelled.", {"milo": [-1.4, 19.6, 184], "man": MAN, "bro": BRO},
     HANDS + [F("milo", 0, "scream"), M("milo", "point_back" if 0 else "arms_wide_hug", 0.0, face="scream"), D("milo", "pose", "w3", pose={"arms.swing": (30, 30), "arms.raise": (80, 80)}, keep=True), F("milo", "w7", "teary"), F("man", 0, "blank"), F("bro", 0, "sad")],
     props=TREAS, contacts=HB, sfx=[["whoosh", "w3", .4]], not_shown={"castle": "right behind him", "town": "signs and cars", "yelled": "his wide open mouth"}, frames=[box("yl", -1.0, 20, 0, 10.4, 4, 12.4)], shots=[S(0, "prop:yl", "medium", 168, el=2, fov=52)], **N)
# 24
beat("\"You don't love those,\" he said.", {"man": MAN, "bro": BRO, "milo": MIL},
     HANDS + [F("man", 0, "blank"), F("man", 0.2, "talk"), F("man", "w4", "blank"), M("man", "shake_no" if 0 else "x", 99) if 0 else D("man", "look", "w1", turn=0, nod=8), F("bro", 0, "sad"), F("milo", 0, "teary")],
     props=TREAS, contacts=HB, sfx=[["boom", 0.0, .4]], not_shown={"love": "he shakes his head", "those": "signs, cars, castle"}, frames=[box("mb", 4.7, 7.0, 0, 9.4, 4, 9.0)], shots=[S(0, "prop:mb", "medium", -8, el=1, fov=46)], **N)
# 25
beat("And he was right. I only had one thing left.", {"milo": MIL, "man": MAN, "bro": BRO},
     HANDS + [F("milo", 0, "sad"), D("milo", "look", 0, turn=0, nod=16), D("milo", "pose", "w5", pose={"arms.swing": (62, 62), "arms.raise": (-4, -4), "head.nod": 18}, keep=True), F("milo", "w7", "teary"), F("man", 0, "blank"), F("bro", 0, "sad")],
     props=TREAS2, contacts=HB, sfx=[], not_shown={"right": "his head drops", "one": "his own two hands", "left": "last thing"}, shots=[S(0, "milo", "medium", 158, el=1, fov=44)], **N)
# 26
MAN2, MIL2 = [2.7, 11.4, 62], [-1.6, 13.0, -108]
beat("So I held out my hand. \"Then take me.\"", {"milo": [-1.4, 14.6, 180], "man": MAN, "bro": BRO},
     HANDS + [F("milo", 0, "teary"), D("milo", "pose", "w1", pose={"rarm.swing": 92, "rarm.raise": -4, "head.nod": 0}, keep=True), F("milo", "w6", "cry"), F("man", 0, "blank"), F("bro", 0, "sad"), F("bro", "w6", "shock")],
     props=TREAS2, contacts=HB, sfx=[["cloth", "w1", .5]], not_shown={"hand": "straight out", "take": "he offers himself"}, frames=[box("off", 0, 12, 0, 8.4, 6, 8.6)], shots=[S(0, "milo", "medium", 158, el=1, fov=46), S("w6", "milo", "close", 172, el=0, fov=42)], **N)
# 27
beat("\"Milo, no!\" my brother cried.", {"bro": BRO, "man": MAN, "milo": [-1.4, 14.6, 206]},
     [HANDS[0], HANDS[1], F("bro", 0, "cry"), D("bro", "pose", 0.05, pose={"larm.swing": 100, "larm.raise": 4}, keep=True), F("man", 0, "blank"), F("milo", 0, "cry")],
     props=TREAS, contacts=HB, sfx=[["cloth", 0.0, .4]], not_shown={"brother": "he reaches out", "cried": "tears"}, frames=[box("mn", 3.9, 7.0, 0, 7.8, 4, 8.2)], shots=[S(0, "prop:mn", "medium", -6, el=1, fov=44)], **N)
# 28
beat("The man reached for me. And then he stopped.", {"man": [4.2, 9.8, 52], "milo": [-1.6, 12.6, -64], "bro": [8.9, 7.0, 24]},
     [F("man", 0, "blank"), D("man", "pose", 0.1, pose={"rarm.swing": 62, "rarm.raise": -4}, keep=True), at0("milo", {"rarm.swing": 96, "rarm.raise": -4}), F("milo", 0, "cry"), D("milo", "look", 0, turn=0, nod=8), F("man", "w8", "shock"), D("man", "pose", "w8", pose={"rarm.swing": 46, "rarm.raise": 6}, keep=True), F("milo", "w8", "teary"), F("bro", 0, "cry")],
     props=TREAS2, sfx=[["rise", 0.0, .5], ["boom", "w8", .6]], not_shown={"reached": "the gray hand comes closer", "stopped": "just before they touch"}, frames=[box("rc", 1.5, 11.0, .4, 9.4, 4, 8.6), box("mb", 6.2, 8.8, 0, 9.8, 4, 8.8)], shots=[S(0, "prop:rc", "medium", 6, el=1, fov=48), S("w5", "prop:mb", "medium", -6, el=0, fov=42)], **N)
# 29
BKH = [D("man", "hold", "w1", item="sh_book_hand"), D("man", "pose", "w1+0.05", pose={"rarm.swing": 56, "rarm.raise": -10}, keep=True)]
beat("He opened a little black book.", {"man": [3.4, 10.0, 14], "milo": [-3.2, 13.6, 230], "bro": [8.0, 7.6, 12]},
     [F("man", 0, "neutral"), D("man", "look", "w2", turn=0, nod=16), F("milo", 0, "teary"), F("bro", 0, "sad")] + BKH, props=TREAS2, sfx=[["paper", "w1", .8]], not_shown={"black": "gold corners", "book": "in his hand", "opened": "open"}, frames=[box("mb", 5.4, 9.0, 0, 9.8, 4, 8.8)], shots=[S(0, "prop:mb", "medium", 6, el=0, fov=42)], **N)
# 30
beat("\"I can't take you,\" he said. \"Somebody already paid for you.\"", {"man": [3.4, 10.0, 14], "milo": [-3.2, 13.6, 196], "bro": [8.0, 7.6, 12]},
     [F("man", 0, "talk"), D("man", "pose", 0, pose={"rarm.swing": 56, "rarm.raise": -10}, keep=True), D("man", "look", "w2", turn=0, nod=2), F("man", "w5", "sad"), F("milo", 0, "teary"), F("milo", "w6", "shock"), F("bro", 0, "sad"), D("bro", "look", "w6", turn=0, nod=16)], held={"man": "sh_book_hand"},
     props=TREAS2, sfx=[["boom", "w8", .5]], not_shown={"take": "he shakes his head", "paid": "the open book", "somebody": "his brother looks down"}, frames=[box("mb", 5.4, 9.0, 0, 9.4, 4, 8.6)], shots=[S(0, "prop:mb", "medium", 3, el=0, fov=42), S("w6", "milo", "medium", 160, el=0, fov=42)], **N)
# 31, 32 the page
PG = lambda **k: P("sh_book_flat", 1.0, 12.7, 3.7, 180, 1.0, "book page", **k)
HOLDB = {"arms.swing": (66, 66), "arms.raise": (2, 2), "head.nod": 14}
beat("I looked at the page. It was my brother's messy handwriting.", {"man": [1.0, 9.4, 0], "milo": [1.0, 17.0, 160], "bro": [6.4, 8.6, 10]},
     [at0("man", HOLDB), F("man", 0, "sad"), F("milo", 0, "neutral"), D("milo", "look", 0, turn=0, nod=18), F("milo", "w4", "shock"), F("bro", 0, "sad")],
     props=TREAS + [PG()], sfx=[["paper", 0.0, .6]], not_shown={"page": "the little black book", "handwriting": "blue crayon letters", "brother's": "his drawing"}, frames=[box("pg", -.1, 12.7, 3.7, 2.9, 3.1, .8), box("bk", 1.0, 12.7, 3.7, 7.6, 3.6, .8)],
     shots=[S(0, "milo", "medium", 124, el=1, fov=42), S("w5", "prop:bk", "medium", 0, el=62, fov=40)], **N)
beat("\"The year Milo got sick, I traded all my birthdays. So he could get better.\"", {"man": [1.0, 9.4, 0], "milo": [1.0, 17.0, 160], "bro": [6.4, 8.6, 10]},
     [at0("man", HOLDB), F("man", 0, "sad"), F("milo", 0, "shock"), D("milo", "look", 0, turn=0, nod=14), F("milo", "w12", "cry"), F("bro", 0, "sad"), D("bro", "look", 0, turn=0, nod=16), F("bro", "w6", "cry")],
     props=TREAS + [PG()], sfx=[["shimmer", "w5", .4], ["boom", "w10", .5]], not_shown={"birthdays": "the crossed out cake", "sick": "his drawing", "traded": "I TRADE ALL MY BIRTHDAYS", "milo": "his face"}, frames=[box("pg", -.1, 12.7, 3.7, 2.9, 3.1, .8)],
     shots=[S(0, "prop:pg", "medium", 0, el=64, fov=38), S("w5", "bro", "medium", -10, el=2, fov=42), S("w10", "milo", "close", 116, el=0, fov=42)], **N)
# 33
KN = {"lleg.swing": -84, "rleg.swing": -84}
beat("My knees hit the road.", {"milo": [0, 14.0, 180], "man": [6.4, 7.4, 20], "bro": [2.4, 7.4, 10]},
     [F("milo", 0, "cry"), D("milo", "pose", "w1", pose=dict(KN, **{"arms.swing": (10, 10), "head.nod": 16}), keep=True), D("milo", "fly", "w1+0.05", h=-1.5, dur=.22), F("man", 0, "sad"), F("bro", 0, "cry")],
     props=TREAS, sfx=[["thud", "w2", .9]], not_shown={"knees": "he drops down", "road": "the street"}, frames=[box("kn", 0, 14, 0, 6.6, 4, 6.4)], shots=[S(0, "prop:kn", "medium", 160, el=4, fov=46)], **N)
# 34
HUGM, HUGB = {"arms.swing": (88, 88), "arms.raise": (-26, -26), "head.tilt": 10}, {"arms.swing": (100, 100), "arms.raise": (-24, -24), "head.tilt": 8}
beat("I pulled my brother close. And I didn't let go.", {"milo": [-1.3, 13.2, -48], "bro": [.4, 13.8, 78], "man": [13.5, 8.6, 40]},
     [D("milo", "fly", 0, h=-1.5, dur=.02), at0("milo", dict(KN, **HUGM)), at0("bro", HUGB), F("milo", 0, "cry"), F("bro", 0, "cry"), D("milo", "look", "w5", turn=0, nod=8), F("man", 0, "sad")], perch={"milo": -1.5},
     props=TREAS, contacts=[["milo", "bro", 0, "end"]], sfx=[["cloth", 0.0, .7]], not_shown={"brother": "in his arms", "close": "a tight hug", "go": "he holds on"}, frames=[box("hg", -.3, 13.8, 0, 6.2, 4, 5.8)], shots=[S(0, "prop:hg", "medium", 8, el=3, fov=44), S("w5", "prop:hg", "medium", 28, el=1, fov=38)], **N)
# 35
beat("The man looked at us for a long time. Then he tore out the page.", {"milo": [-3.3, 13.2, -48], "bro": [-1.6, 13.8, 78], "man": [3.3, 9.4, 26]},
     [D("milo", "fly", 0, h=-1.5, dur=.02), at0("milo", dict(KN, **HUGM)), at0("bro", HUGB), F("milo", 0, "cry"), F("bro", 0, "cry"), F("man", 0, "sad"), D("man", "look", 0, turn=0, nod=14), D("man", "hold", 0, item="sh_book_hand", until="w11"), D("man", "pose", 0, pose={"rarm.swing": 52, "rarm.raise": 0}, keep=True), D("man", "hold", "w11", item="sh_page"), D("man", "pose", "w11", pose={"rarm.swing": 104, "rarm.raise": 24}, keep=True), F("man", "w11", "happy")], perch={"milo": -1.5},
     props=TREAS, contacts=[["milo", "bro", 0, "end"]], fx=[["sparkle", "w11", [4.9, 11.2, 4.0], {"n": 6, "area": 1.6}]], sfx=[["paper", "w10", 1.0], ["whoosh", "w11", .5], ["sparkle", "w11+0.1", .6]], not_shown={"looked": "his face goes soft", "page": "the torn page", "tore": "in his hand"},
     frames=[box("al", -.4, 11.8, 0, 17.0, 6, 9.7)], shots=[S(0, "prop:al", "medium", 4, el=4, fov=48), S("w8", "man", "medium", -4, el=-1, fov=42)], **N)
# 36 morning
beat("In the morning, the castle was gone. The cars were gone.", {"grandpa": [-5.4, 27.6, 200], "tess": [6.6, 27.0, 165]},
     [F("grandpa", 0, "shock"), F("tess", 0, "shock"), M("grandpa", "look_around", 0.1, face="shock"), M("tess", "point_up" if 0 else "gasp_head", 0.2, face="shock"), F("tess", "w7", "happy")],
     set=GONE, look="sh_morning", props=[P("sh_sign", 2.9, 30.4, .3, 176, 1.0, "s1", path=[[0, 2.9, 30.4, 176, .3, 0, 1.0], [9, 2.9, 30.4, 176, .3, 0, 1.0]]), P("bb_scooter", -13, 22.0, .1, 160, 1.0, "scooter")], sfx=[["bird", 0.0, .5], ["bird", 1.0, .4]], not_shown={"morning": "warm sun", "castle": "only flowers now", "cars": "an empty street", "gone": "a bit of red carpet is left"},
     frames=[box("lt", 0, 34, 0, 20, 5, 20), box("rd", .5, 27, 0, 21.5, 5, 13.2)], shots=[S(0, "prop:lt", "medium", 176, el=8, fov=54), S("w7", "prop:rd", "medium", 186, el=5, fov=50)])
# 37
CZ, CK = 2.95, .8
CAKE = P("sh_cake", 60, 1.4, CZ, 0, CK, "cake")
FL = lambda i: (60 + .62 * CK * math.cos(i * 2 * math.pi / 5 + math.pi / 2), 1.4 + .62 * CK * math.sin(i * 2 * math.pi / 5 + math.pi / 2), CZ + 3.13 * CK)
ORDER = [2, 1, 0, 4, 3]
flames = lambda times=None: [P("sh_flame", *FL(i), 0, 1.0, "flame%d" % i, **({"show": times[k]} if times and times[k] else {})) for k, i in enumerate(ORDER)]
K = dict(set=RMS, look=ROOM)
beat("And I didn't even look. I was busy lighting candles.", {"milo": [55.9, 1.0, -34], "bro": [64.0, 1.4, 34]},
     [F("milo", 0, "neutral"), F("milo", "w5", "happy" if 0 else "joy"), D("milo", "pose", 0, pose={"rarm.swing": 112, "rarm.raise": -4, "head.nod": 4}, keep=True), F("bro", 0, "shock"), F("bro", "w6", "happy")], held={"milo": "sh_match"},
     props=[CAKE] + flames([0, .5, 1.0, "w7", "w8+0.2"]), sfx=[["sparkle", .5, .3], ["sparkle", 1.0, .3], ["sparkle", "w7", .4], ["sparkle", "w8+0.2", .5]], not_shown={"look": "his back to the window", "candles": "one by one", "lighting": "a long match"},
     frames=[box("tb", 60.0, .6, 1.2, 10.8, 5, 8.0), box("ck", 60, 1.4, 2.7, 4.6, 3, 3.6)], shots=[S(0, "prop:tb", "medium", 6, el=7, fov=46), S("w7", "prop:ck", "medium", -10, el=9, fov=40)], **K)
# 38
beat("\"But it's not my birthday,\" he said.", {"bro": [63.4, 3.0, 18], "milo": [56.2, 1.4, -40]},
     [F("bro", 0, "worried"), M("bro", "confused_tilt", 0.1, face="worried"), F("milo", 0, "neutral")], props=[P("sh_cake", 60, 1.4, CZ, 0, CK, "cake")] + flames(), sfx=[], not_shown={"birthday": "cake and balloons", "not": "he shakes his head"}, shots=[S(0, "bro", "medium", -4, el=2, fov=44)], **K)
# 39
beat("I handed him the old ball. \"It is now.\"", {"milo": [57.3, 6.4, -46], "bro": [60.9, 5.9, 44]},
     [F("milo", 0, "neutral"), F("milo", "w4", "joy"), D("milo", "pose", 0, pose={"arms.swing": (64, 64), "arms.raise": (-12, -12)}, keep=True), F("bro", 0, "shock"), D("bro", "pose", "w3", pose={"arms.swing": (92, 92), "arms.raise": (-12, -12)}, keep=True), F("bro", "w5", "grin"), M("bro", "jump_for_joy", "w8+0.1", face="grin") if 0 else F("bro", "w7", "happy")],
     props=[P("sh_cake", 60, 1.4, CZ, 0, CK, "cake")] + flames() + [P("sh_ball", 59.1, 6.4, 2.4, 0, .95, "ball", path=[[0, 58.8, 7.3, 0, 2.1], ["w4", 59.0, 7.3, 20, 2.1], ["w5", 59.7, 7.2, 40, 2.0]])], fx=[["sparkle", "w7", [59, 5, 7.4], {"n": 10, "area": 4}]], contacts=[["milo", "bro", 0, "end"]], sfx=[["cloth", "w1", .4], ["sparkle", "w6", .8], ["ding", "w8", .5]],
     not_shown={"ball": "patched and old", "handed": "into his arms", "now": "his first birthday"}, frames=[box("end", 59.2, 5.4, .2, 8.4, 4, 8.2), box("bf", 59.0, 6.0, .6, 7.4, 4, 6.6)], shots=[S(0, "prop:end", "medium", 2, el=4, fov=46), S("w6", "prop:bf", "medium", 4, el=2, fov=44)], **K)

CAST = {"milo": "noob", "bro": "lil_bro", "man": "gray_man", "gpa": "grandpa_bald", "chef": "chef_hair"}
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
plan = {"cast": CAST, "belly": False, "no_wear": [], "no_shadow": ["man"], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("beats", len(B))
