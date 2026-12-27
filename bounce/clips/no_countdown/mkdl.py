"""THE BOY WHO WASN'T SUPPOSED TO EXIST plan generator: python mkdl.py bounce/clips/no_countdown"""
import json
import os
import sys


def D(who, do, at, **k):
    return dict(who=who, do=do, at=at, **k)


def S(at, on, size="medium", az=0, height="chest", **k):
    k.setdefault("world_az", True)
    return dict(at=at, on=on, size=size, az=az, height=height, **k)


B = []
TOWN, STILL, CUT, CASTLE, EYES = "nc_town", "nc_town_still", "nc_town_cut", "nc_castle", "nc_castle_eyes"
DAY, NIGHT = "peek_mist", "peek_night"
RED, GOLD, WHITE, BLUE = "#ef4444", "#facc15", "#ffffff", "#7dd3fc"


def beat(text, place, do, **k):
    k.setdefault("life", [0, 0])
    k.setdefault("set", STILL)
    k.setdefault("look", "nc_castle_night" if k["set"] in (CASTLE, EYES) else NIGHT)
    do = list(do)
    held = k.pop("held", None) or {}
    if "om" in (k.get("wear") or {}) and "om" not in held:
        held["om"] = ["lantern_bright"]                     # the old man always carries a glowing lantern
    for role, items in held.items():
        for it in items:
            do.insert(0, D(role, "hold", 0, item=it))
    B.append(dict(text=text, place=place, do=do, **k))


def box(name, x, y, z, w=6, d=3, h=6):
    return {"name": name, "pos": [x, y, z], "size": [w, d, h]}


def cbox(name, x, y, z, w=3, d=3, h=3):
    return box(name, x, y, z - h * 0.35, w, d, h)


def T(what, x, y, yaw=0, sc=1.0, z=0.0, tag="", **k):
    t = {"id": "nc_" + what.replace(":", "_") + tag + "_%d_%d" % (int(x * 10), int(y * 10)), "style": "nc:" + what,
         "at": [x, y, yaw], "scale": sc, "z": z}
    t.update(k)
    return t


def cd(n, red=False):
    return ("nc_cd_red:" if red else "nc_cd:") + n


# everyone's numbers (days left) - Milo has none
NUM = {"a": "312 DAYS", "b": "41 DAYS", "c": "7 DAYS", "d": "1 DAY", "e": "2,190 DAYS", "f": "88 DAYS",
       "dad": "903 DAYS", "mom": "1,204 DAYS", "om": "??????"}


def W(*roles, **extra):
    w = {r: [cd(NUM[r])] for r in roles if r in NUM}
    w.update(extra)
    return w


# ------------------------------------------------------------------ places in the town (well at the origin)
MDOOR = (-11.0, 2.0)                     # Milo's front door (cabin faces +x)
BED = (0.0, -6.6)                        # Milo's bed in his closed cabin bedroom (nc_room), camera from +y
ST = (1.2, -2.6)                         # where he stands after getting up
ROOM = "nc_room"
FACE_X = -90
SKY_EYE = (10.0, -78.0, 50.0)           # the eye in the sky, over the frozen lake (seen looking -y)
MOON = (-55.0, -200.0, 95.0)
UP = {"head.nod": -30}

# 1 ---------------------------------------------------------------- the world of countdowns
TP = {"a": [-4.5, 1.0, 0], "b": [4.5, 0.5, 0], "c": [-6.5, -2.0, 40], "d": [9.5, -0.5, 30],
      "e": [0.0, -3.5, 0], "f": [-10.0, 7.0, 60]}
beat("In my world, everyone has a countdown above their head showing exactly how many days they have left before disappearing.",
     TP, [D("a", "walk", "w4", to=[-3.5, 6.0]), D("b", "walk", 0, to=[3.5, 6.0]), D("c", "walk", 0, to=[-3.5, -7.0]),
          D("e", "walk", "w4", to=[0.0, 3.0]), D("f", "wave", "w8"), D("d", "face", 0, face="sad"),
          D("d", "fade", "w17", dur=1.0)],
     set=TOWN, look=DAY, wear=W(*TP),
     sfx=[["ui_pop", 0.2, 0.5], ["ui_pop", "w4", 0.4], ["ui_glitch", "w17", 0.6]],
     not_shown={"countdown": "a glowing number floating over every head (312 DAYS, 41 DAYS...)",
                "disappearing": "a man whose number reads 1 DAY fades away to nothing",
                "world": "the snowy village by the frozen lake, the castle on the ridge"},
     frames=[cbox("acount", -4.5, 1.2, 6.4, 3, 2, 2.4), box("town", 0, 2, 4, 26, 18, 8)],
     shots=[S(0, "a", "medium", -25, "chest", el=-10, fov=50, move="pull", amount=0.4),
            S("w6", ["a", "b", "e"], "medium", 10, "chest", fov=62),
            S("w11", "prop:town", "wide", 15, "high", el=26, fov=62),
            S("w16", "d", "medium", 35, "chest", fov=54, move="push", amount=0.2)])
# 2-4 Milo: no countdown
MP = {"milo": [0.0, -2.0, 0], "a": [-4.5, 0.0, -60], "b": [4.5, 0.0, 60], "e": [2.5, -5.0, 10]}
beat("But I was born with something nobody had ever seen before...", MP,
     [D("milo", "walk", 0, to=[0.0, 2.5]), D("a", "point", "w5", xy=[0.0, 2.5]), D("b", "shock", "w6"),
      D("e", "look", "w8", turn=-20)],
     set=TOWN, look=DAY, wear=W("a", "b", "e"),
     not_shown={"born": "Milo, the classic noob, walking through the square", "nobody": "the villagers staring at him",
                "seen": "a woman points at the empty air over Milo's head"},
     shots=[S(0, "milo", "medium", 0, "chest", follow=True), S("w5", ["a", "milo"], "medium", 10, "chest", fov=60)])
beat("No countdown.", {"milo": [0.0, 2.5, 0]}, [D("milo", "look", 0, nod=-25), D("milo", "face", 0, face="sad")],
     set=TOWN, look=DAY, sfx=[["ui_question", 0.1, 0.6]],
     not_shown={"countdown": "the empty air over Milo's head where everyone else has a number"},
     frames=[cbox("empty", 0.0, 2.5, 6.9, 3, 2, 3.6)],
     shots=[S(0, "milo", "medium", 0, "chest", el=-12, fov=50, move="push", amount=0.2)])
PP = {"milo": [0.0, 2.5, 0], "a": [-4.5, 0.5, -40], "b": [4.5, 0.5, 40], "c": [-8.0, 4.0, -60],
      "dad": [-2.0, -2.5, 20], "mom": [2.0, -2.5, -20]}
beat("People thought I was cursed, and even my own parents refused to talk about it.", PP,
     [D("a", "point", 0, xy=[0.0, 2.5]), D("c", "point", "w1", xy=[0.0, 2.5]), D("b", "shock", "w3"),
      D("milo", "face", 0, face="sad"), D("milo", "turn", "w7", yaw=180), D("dad", "turn", "w10", yaw=180),
      D("mom", "turn", "w10", yaw=180), D("dad", "walk", "w11", to=[-6.0, -8.0]), D("mom", "walk", "w11", to=[6.0, -8.0])],
     set=TOWN, look=DAY, wear=W("a", "b", "c", "dad", "mom"),
     sfx=[["ui_glitch", "w4", 0.3]],
     not_shown={"cursed": "villagers pointing at Milo", "parents": "Milo's mom and dad",
                "refused": "they turn their backs on him and walk away"},
     shots=[S(0, ["a", "b", "milo"], "medium", 0, "chest", fov=64), S("w7", ["dad", "mom"], "medium", 10, "high", el=22, fov=58),
            S("w11", "milo", "close", 180, "chest", fov=48)])
# 5-8 the countdown appears over his bed
beat("But one night, I woke up and noticed something glowing above my bed.", {"milo": [BED[0], BED[1], 0]},
     [D("milo", "sleep", 0, x=BED[0], y=BED[1], z=1.65, yaw=90, dur=0.02), D("milo", "get_up", "w5"), D("milo", "face", "w5", face="shock"),
      D("milo", "walk", "w6", to=[ST[0], ST[1]]), D("milo", "turn", "w8", yaw=0), D("milo", "look", "w9", nod=-20)],
     set=ROOM, look=NIGHT, wear={"milo": [cd("00:00:10", True)]},
     sfx=[["cloth", "w4", 0.5], ["ui_pop", "w8", 0.6]],
     not_shown={"night": "Milo's cabin at night, moonlight", "bed": "his bunk bed with its quilt",
                "glowing": "a red glowing number floating over the bed"},
     shots=[S(0, "milo", "medium", 0, "chest", el=12, fov=60), S("w8", "milo", "medium", 0, "chest", el=-6, fov=60)])
beat("It was a countdown.", {"milo": [ST[0], ST[1], 0]}, [D("milo", "look", 0, nod=-28), D("milo", "face", 0, face="shock")],
     set=ROOM, wear={"milo": [cd("00:00:10", True)]},
     not_shown={"countdown": "the red countdown plate over Milo's head"},
     frames=[cbox("mcount", ST[0], ST[1], 5.76, 4, 2, 2.6)],
     shots=[S(0, "milo", "medium", 0, "chest", el=-14, fov=50, move="push", amount=0.25)])
beat("00:00:10.", {"milo": [ST[0], ST[1], 0]}, [D("milo", "face", 0, face="shock")],
     set=ROOM, wear={"milo": [cd("00:00:10", True)]}, sfx=[["bell", 0.05, 0.4]],
     not_shown={"00:00:10.": "the plate reads 00:00:10"},
     frames=[cbox("mcount2", ST[0], ST[1], 5.5, 3, 2, 1.6)],
     shots=[S(0, "milo", "medium", 0, "chest", el=-16, fov=46, move="push", amount=0.15)])
beat("I finally had a number... but instead of counting down days, it was counting down seconds.",
     {"milo": [ST[0], ST[1], 0]},
     [D("milo", "face", 0, face="joy"), D("milo", "hop", "w2"), D("milo", "face", "w6", face="shock"), D("milo", "shock", "w13")],
     set=ROOM, wear={"milo": [cd("00:00:09", True)]},
     sfx=[["bell", "w6", 0.3], ["bell", "w13", 0.35]],
     not_shown={"number": "the red countdown over his head", "seconds": "it ticks 00:00:09... seconds, not days"},
     frames=[cbox("mcount3", ST[0], ST[1], 5.76, 4, 2, 2.6)],
     shots=[S(0, "milo", "medium", 10, "chest", fov=58), S("w6", "prop:mcount3", "close", -10, "chest", el=-8, fov=44),
            S("w12", "milo", "close", 0, "chest", fov=50)])
# 9-13 the frozen town
FZ = {"a": [-2.0, 6.0, -20, 0], "b": [4.0, 4.0, 30], "c": [-6.0, -2.0, 50], "e": [2.0, 9.5, 0], "f": [-9.0, 7.0, 60]}
FROZ = [D("a", "pose", 0, pose={"lleg.swing": 30, "rleg.swing": -30, "larm.swing": -30, "rarm.swing": 30}, keep=True),
        D("b", "pose", 0, pose={"rarm.swing": 120}, keep=True),
        D("c", "pose", 0, pose={"lleg.swing": -25, "rleg.swing": 25, "head.nod": 10}, keep=True),
        D("e", "pose", 0, pose={"larm.swing": 90, "rarm.swing": 90}, keep=True),
        D("f", "pose", 0, pose={"rarm.swing": 160}, keep=True)]
beat("I ran outside to warn everyone, but the entire town had frozen.",
     dict(FZ, milo=[MDOOR[0] + 0.8, MDOOR[1], FACE_X]),
     [D("milo", "run", 0, to=[-4.0, 2.0]), D("milo", "shock", "w9"), D("milo", "face", "w9", face="shock")] + FROZ,
     wear=W(*FZ, milo=[cd("00:00:08", True)]),
     sfx=[["step_grass", 0.2, 0.5], ["whoosh", "w9", 0.5]],
     not_shown={"outside": "Milo bursts out of his cabin door into the snowy square at night",
                "frozen": "everyone stopped dead mid-step, mid-wave, chimney smoke stuck in the air"},
     frames=[box("square", 0, 4, 4, 22, 14, 8)],
     shots=[S(0, "milo", "medium", -60, "chest", follow=True), S("w9", "prop:square", "wide", 20, "high", el=20, fov=60)])
beat("Nobody was moving.", FZ, FROZ, wear=W(*FZ),
     not_shown={"Nobody": "villagers frozen like statues, countdowns still glowing"},
     shots=[S(0, ["a", "e"], "medium", 15, "chest", fov=55, move="push", amount=0.2)])
beat("Not even the birds.", {}, [], sfx=[["bird", 0.1, 0.2]],
     not_shown={"birds": "birds stuck in mid-air over the square, wings out, not moving"},
     frames=[box("birds", 0, 1, 10, 24, 22, 6)],
     shots=[S(0, "prop:birds", "medium", 0, "chest", el=8, fov=62, move="push", amount=0.15)])
beat("Then I looked up.", {"milo": [-2.0, 1.0, 180]}, [D("milo", "look", "w1", nod=-34), D("milo", "face", 0, face="shock")],
     wear={"milo": [cd("00:00:07", True)]},
     not_shown={"looked": "Milo tilts his head right back to the sky"},
     shots=[S(0, "milo", "close", 180, "ground", el=-22, fov=55)])
beat("The moon was cracking, and something HUGE was staring at me through the sky.", {"milo": [-2.0, 1.0, 180]},
     [D("milo", "pose", 0, pose=UP, keep=True), D("milo", "face", 0, face="shock"), D("milo", "backwards", "w6", dist=1.5, dur=0.8)],
     wear={"milo": [cd("00:00:06", True)]},
     turkeys=[T("moon", MOON[0], MOON[1], 0, 1.6, z=MOON[2], hide="w1+0.4"),
              T("moon:crack", MOON[0], MOON[1], 0, 1.6, z=MOON[2], tag="c", show="w1+0.4", hide="w6"),
              T("moon:broken", MOON[0], MOON[1], 0, 1.6, z=MOON[2], tag="b", show="w6"),
              T("skyeye", SKY_EYE[0], SKY_EYE[1], 0, 0.75, z=SKY_EYE[2], show="w6")],
     sfx=[["metal", "w2", 0.5], ["boom", "w6", 0.8], ["growl", "w7", 0.7]],
     not_shown={"moon": "the huge moon over the lake", "cracking": "glowing cracks split across it",
                "HUGE": "one ENORMOUS orange eye opens in a rift in the sky", "sky": "the night sky over the frozen town"},
     frames=[box("moon", MOON[0], MOON[1], MOON[2], 34, 10, 34), box("eye", SKY_EYE[0], SKY_EYE[1], SKY_EYE[2] - 10, 32, 6, 20)],
     shots=[S(0, "prop:moon", "medium", 0, "chest", fov=40, move="push", amount=0.2),
            S("w6", "prop:eye", "wide", 0, "ground", el=-14, fov=50, move="push", amount=0.2),
            S("w9", "milo", "medium", 180, "ground", el=-30, fov=70)])
# 14-19 the old man
OM = (-4.6, 0.0)
beat("Suddenly, a strange old man appeared behind me.", {"milo": [-1.0, 2.0, 0], "om": [-4.4, -1.4, 0]},
     [D("om", "fade", 0, dur=0.01), D("om", "unfade", "w1", dur=1.0), D("milo", "turn", "w6", yaw=135),
      D("milo", "shock", "w6"), D("milo", "face", "w6", face="shock")],
     wear={"milo": [cd("00:00:05", True)], "om": ["nc_beard", "nc_cloak", cd("??????")]},
     sfx=[["whoosh", "w1", 0.5], ["ui_glitch", "w2", 0.4]],
     not_shown={"old": "an old man with a long white beard and a hooded starry cloak", "behind": "he fades in behind Milo",
                "strange": "his countdown reads ??????"},
     shots=[S(0, ["milo", "om"], "medium", 0, "chest", fov=60), S("w5", "om", "close", 0, "chest", fov=48)])
TALK = {"milo": [-0.4, 1.0, 45], "om": [-4.6, 1.0, -45]}
OMW = {"milo": [cd("00:00:04", True)], "om": ["nc_beard", "nc_cloak", cd("??????")]}
beat("He grabbed my shoulder and said...", TALK,
     [D("om", "pose", "w1", pose={"rarm.swing": 95}, keep=True), D("milo", "shock", "w1")], wear=OMW,
     sfx=[["cloth", "w1", 0.5]],
     not_shown={"shoulder": "the old man's hand on Milo's shoulder"},
     shots=[S(0, ["om", "milo"], "medium", 0, "chest", fov=55)])
beat("\"You finally came back.\"", TALK, [D("om", "pose", 0, pose={"rarm.swing": 95}, keep=True), D("om", "nod", "w2")],
     wear=OMW, not_shown={"came": "the old man speaks, his eyes warm"},
     shots=[S(0, "om", "close", -30, "chest", fov=46, move="push", amount=0.15)])
beat("I had never seen this man before, so I asked him who he was.", TALK,
     [D("milo", "face", 0, face="sad"), D("milo", "point", "w8", xy=[-4.6, 1.0]), D("milo", "look", "w4", turn=10)],
     wear=OMW, not_shown={"man": "Milo looks at the stranger, confused", "asked": "Milo points at him"},
     shots=[S(0, "milo", "close", 30, "chest", fov=50), S("w7", ["milo", "om"], "medium", 0, "chest", fov=58)])
beat("He looked at my countdown and whispered...", TALK,
     [D("om", "look", 0, nod=-20)], wear=OMW,
     not_shown={"countdown": "the old man stares at Milo's red countdown"},
     frames=[cbox("mcount4", -0.4, 1.0, 5.76, 4, 2, 2.6)],
     shots=[S(0, "om", "close", -30, "chest", fov=46), S("w3", "prop:mcount4", "close", 20, "chest", el=-8, fov=44)])
beat("\"You don't remember? You're the reason this world exists.\"", TALK,
     [D("om", "point", "w3", xy=[-0.4, 1.0])], wear=OMW, sfx=[["ui_glitch", "w6", 0.4]],
     not_shown={"remember": "the old man leans in", "world": "the whole frozen world from above: town, lake, castle"},
     frames=[box("world", 10, 10, 10, 60, 40, 20)],
     shots=[S(0, "om", "close", -30, "chest", fov=46), S("w5", "prop:world", "wide", 30, "high", el=30, fov=70)])
# 20-22 he remembers
beat("Suddenly, I remembered everything.", {"milo": [-2.0, 1.0, 0]},
     [D("milo", "shock", 0), D("milo", "face", 0, face="shock"), D("milo", "look", "w2", nod=-15)],
     wear={"milo": [cd("00:00:04", True)]},
     sfx=[["ui_glitch", 0.05, 0.7], ["whoosh", "w2", 0.5]],
     fx=[["sparkle", "w2", [-2.0, 1.0, 5], {"n": 20, "spread": 3}]],
     not_shown={"remembered": "light bursts round Milo's head, memories flooding back"},
     shots=[S(0, "milo", "close", 0, "chest", fov=46, move="push", amount=0.3)])
beat("I wasn't actually born here.", {"milo": [-2.0, 1.0, 0]}, [D("milo", "look", "w1", turn=-25)],
     wear={"milo": [cd("00:00:04", True)]},
     not_shown={"here": "Milo alone in the frozen square, the town around him"},
     shots=[S(0, "milo", "medium", 30, "high", el=16, fov=62)])
beat("I was a player from another universe, and years ago, I had created this entire world.", {"milo": [-2.0, 1.0, 0]},
     [D("milo", "face", 0, face="shock")],
     held={"milo": ["controller"]}, wear={"milo": [cd("00:00:04", True)]},
     sfx=[["ui_pop", "w3", 0.5], ["whoosh", "w13", 0.5]],
     not_shown={"player": "Milo holding a game controller", "universe": "stars glitter round him",
                "created": "the whole world below, like a map he built", "world": "the town, lake and castle from far above"},
     frames=[box("world2", 0, -10, 10, 80, 60, 20)],
     shots=[S(0, "milo", "medium", 0, "chest", fov=55), S("w9", "prop:world2", "wide", 0, "high", el=45, fov=72)])
# 23-25 the old man vanishes
beat("But before I could finish remembering, the old man started disappearing.", TALK,
     [D("om", "fade", "w8", dur=2.5), D("milo", "shock", "w9"), D("milo", "face", "w9", face="shock")], wear=OMW,
     sfx=[["ui_glitch", "w8", 0.6]],
     fx=[["sparkle", "w8", [-4.6, 1.0, 3], {"n": 24, "spread": 2}]],
     not_shown={"disappearing": "the old man fading away in sparks"},
     shots=[S(0, ["om", "milo"], "medium", 0, "chest", fov=56), S("w8", "om", "medium", -30, "chest", fov=50)])
beat("He screamed...", TALK, [D("om", "fade", 0, dur=0.01, to=0.5), D("om", "shock", 0)], wear=OMW,
     not_shown={"screamed": "the half-faded old man shouts, arms up"},
     shots=[S(0, "om", "close", -30, "chest", fov=46)])
beat("\"WHATEVER YOU DO, DON'T OPEN THE RED DOOR!\"", TALK,
     [D("om", "fade", 0, dur=0.01, to=0.4), D("om", "fade", "w5", dur=0.8), D("om", "pose", 0, pose={"rarm.swing": 150, "larm.swing": 150}, keep=True)],
     wear=OMW, sfx=[["boom", "w6", 0.6]],
     not_shown={"RED": "far away on the ridge, the castle's one red window glows", "DOOR": "the red window high in the castle tower"},
     frames=[box("castle", 74, 156, 60, 20, 10, 20)],
     shots=[S(0, "om", "close", -30, "chest", fov=46, move="push", amount=0.3),
            S("w5", "prop:castle", "medium", 200, "chest", fov=40, move="push", amount=0.2)])
# 26-31 the castle and the red door
beat("Of course, I wanted to know what was behind it.", {"milo": [-2.0, 4.0, -25]},
     [D("milo", "face", 0, face="joy"), D("milo", "walk", "w4", to=[2.0, 10.0])], wear={"milo": [cd("00:00:04", True)]},
     not_shown={"behind": "Milo stares at the far castle with the red window, then sets off"},
     shots=[S(0, "milo", "medium", -20, "chest", fov=60), S("w5", "milo", "medium", -40, "chest", fov=62, follow=True)])
beat("So I followed a glowing red trail into an abandoned castle.", {"milo": [1.0, -36.0, 180]},
     [D("milo", "walk", 0, to=[1.0, -4.0])], set=CASTLE, wear={"milo": [cd("00:00:04", True)]},
     turkeys=[T("trail", -2.2, -40.0, 0, 1.0), T("trail", -2.2, -30.0, 0, 1.0), T("trail", -2.2, -20.0, 0, 1.0),
              T("trail", -2.2, -10.0, 0, 1.0)],
     sfx=[["amb_rain", 0.0, 0.5], ["thunder", 0.45, 0.9], ["step_grass", 0.2, 0.4], ["growl", "w8", 0.3]],
     not_shown={"trail": "glowing red footprints up the snowy path", "castle": "the huge black castle, gate open",
                "abandoned": "dead trees, a broken fence, crows on the posts"},
     frames=[box("gate", 0, 0, 14, 30, 6, 28)],
     shots=[S(0, "milo", "medium", 30, "chest", fov=58, follow=True), S("w6", "prop:gate", "wide", 180, "ground", el=-10, fov=62)])
TOPD = (80.0, 20.0)
beat("At the very top, I found a giant red door.", {"milo": [80.5, 6.0, 0]},
     [D("milo", "walk", 0, to=[80.5, 13.0]), D("milo", "look", "w7", nod=-20)], set=CASTLE,
     wear={"milo": [cd("00:00:03", True)]},
     turkeys=[T("door", TOPD[0], TOPD[1], 180, 1.0), T("trail", 78.8, 3.0, 0, 1.0, tag="t")],
     sfx=[["step_grass", 0.1, 0.4], ["step_grass", "w4", 0.4]],
     not_shown={"top": "the round room at the top of the tower, moonlit arrow windows",
                "door": "a giant pointed red door with iron bands, glowing seams"},
     frames=[box("door", TOPD[0], TOPD[1], 5.5, 8, 3, 10)],
     shots=[S(0, "milo", "medium", 60, "chest", fov=58, follow=True), S("w6", "prop:door", "medium", 180, "ground", el=-12, fov=56)])
beat("But there was something strange...", {"milo": [80.5, 13.0, 0]}, [D("milo", "look", "w3", nod=-25)],
     set=CASTLE, wear={"milo": [cd("00:00:03", True)]}, turkeys=[T("door", TOPD[0], TOPD[1], 180, 1.0)],
     sfx=[["step_grass", 0.1, 0.3]],
     not_shown={"strange": "Milo stops dead in front of the door"},
     shots=[S(0, "milo", "close", 0, "chest", fov=48)])
beat("My countdown had stopped.", {"milo": [80.5, 13.0, 0]}, [D("milo", "face", 0, face="shock")],
     set=CASTLE, wear={"milo": [cd("00:00:03", True)]}, turkeys=[T("door", TOPD[0], TOPD[1], 180, 1.0)],
     not_shown={"countdown": "his red countdown, stuck at 00:00:03", "stopped": "the number does not move"},
     frames=[cbox("mcount5", 80.5, 13.0, 6.2, 3, 2, 1.6)],
     shots=[S(0, "milo", "close", 0, "chest", el=-8, fov=50, move="push", amount=0.2)])
beat("And the door was slowly opening by itself.", {"milo": [80.5, 12.0, 0]},
     [D("milo", "backwards", "w4", dist=1.2, dur=1.0)], set=CASTLE, wear={"milo": [cd("00:00:03", True)]},
     turkeys=[T("door", TOPD[0], TOPD[1], 180, 1.0, hide="w2"), T("door:half", TOPD[0], TOPD[1], 180, 1.0, tag="h", show="w2", hide="w5"),
              T("door:open", TOPD[0], TOPD[1], 180, 1.0, tag="o", show="w5")],
     sfx=[["metal", "w2", 0.6], ["metal", "w5", 0.7]],
     not_shown={"opening": "the two red door leaves creak inward on their own, red light pouring out",
                "door": "the giant red door"},
     frames=[box("door", TOPD[0], TOPD[1], 5.5, 8, 3, 10)],
     shots=[S(0, "prop:door", "medium", 180, "chest", fov=56, move="push", amount=0.25)])
# 32-36 the dark room of Milos
CL = {"milo": [80.0, 24.0, 0]}
CY = 6.0
for i, (x, y) in enumerate(((-8.0, 32.0), (-4.0, 32.0), (0.0, 32.0), (4.0, 32.0), (8.0, 32.0), (-6.0, 36.5),
                            (-2.0, 36.5), (2.0, 36.5), (6.0, 36.5), (-8.0, 41.0), (-4.0, 41.0), (0.0, 41.0), (4.0, 41.0))):
    CL["k%d" % i] = [80.0 + x, y + CY, 0]
KS = [r for r in CL if r.startswith("k")]
beat("I stepped inside and saw hundreds of people standing in a dark room.", CL,
     [D("milo", "walk", 0, to=[80.0, 31.0])], set=CASTLE, wear={"milo": [cd("00:00:03", True)]},
     turkeys=[T("door:open", TOPD[0], TOPD[1], 180, 1.0)],
     sfx=[["step_grass", 0.1, 0.4]],
     not_shown={"hundreds": "rows and rows of figures with their backs to him, fading into the dark",
                "dark": "a huge black room lit faintly red", "room": "the endless dark room behind the red door"},
     frames=[box("crowd", 80, 50, 4, 30, 30, 8)],
     shots=[S(0, "milo", "close", 0, "chest", fov=55), S("w5", "prop:crowd", "medium", 160, "chest", el=8, fov=66)])
beat("Then every single one of them turned around.", CL,
     [D(r, "turn", "w4+%.2f" % (0.05 * j), yaw=180) for j, r in enumerate(KS)] + [D("milo", "shock", "w5")],
     set=EYES, wear=dict({r: ["nc_redeyes"] for r in KS}, milo=[cd("00:00:03", True)]),
     sfx=[["whoosh", "w4", 0.7]],
     not_shown={"turned": "all of them spin round at once, red eyes glowing"},
     frames=[box("crowd2", 80, 42, 4, 16, 10, 8)],
     shots=[S(0, "prop:crowd2", "medium", 150, "chest", fov=60)])
CF = {r: [p[0], p[1], 180] for r, p in CL.items() if r != "milo"}
CF["milo"] = [80.0, 31.0, 0]
beat("They all had MY FACE.", CF, [], set=EYES, wear=dict({r: ["nc_redeyes"] for r in KS}, milo=[cd("00:00:03", True)]),
     sfx=[["boom", "w3", 0.7]],
     not_shown={"FACE": "every one of them is a noob with Milo's face, propeller hat and all, red eyes"},
     shots=[S(0, ["k1", "k2", "k3"], "medium", 180, "chest", fov=52, move="push", amount=0.25), S("w3", "k2", "close", 180, "chest", fov=44)])
beat("One of them walked toward me and whispered...", CF,
     [D("k2", "walk", 0, to=[81.6, 35.6])], set=EYES, wear=dict({r: ["nc_redeyes"] for r in KS}, milo=[cd("00:00:03", True)]),
     sfx=[["step_grass", 0.3, 0.4], ["step_grass", "w2", 0.4]],
     not_shown={"walked": "one clone steps out of the crowd toward Milo"},
     shots=[S(0, "k2", "medium", 180, "chest", fov=54, follow=True)])
beat("\"Milo... you're the only version that escaped.\"", dict(CF, k2=[81.6, 35.6, 160], milo=[80.0, 31.0, -20]),
     [D("milo", "face", 0, face="shock")], set=EYES, wear=dict({r: ["nc_redeyes"] for r in KS}, milo=[cd("00:00:03", True)]),
     sfx=[["growl", "w5", 0.4]],
     not_shown={"escaped": "the clone's red eyes, close, whispering"},
     shots=[S(0, "k2", "close", 200, "chest", fov=42, move="push", amount=0.35), S("w4", "k2", "xclose", 200, "chest", fov=40)])

CAST = {"milo": "noob", "om": "grandpa", "a": "lady", "b": "farmer", "c": "blacksmith", "d": "oldwoman", "e": "newkid",
        "f": "bandkid", "dad": "dad", "mom": "mom"}
CAST.update({r: "noob" for r in KS})
plan = {"cast": CAST, "belly": False, "no_wear": [], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("beats", len(B))
