"""Staging for "DON'T LAUGH" -> plan.json.  python mkdl.py <clip folder>"""
import json, sys
clip = sys.argv[1] if len(sys.argv) > 1 else "."


def D(who, do, at, **k):
    return dict(who=who, do=do, at=at, **k)


def S(at, on, size="medium", az=0, height="chest", **k):
    k.setdefault("world_az", True)
    return dict(at=at, on=on, size=size, az=az, height=height, **k)


B = []
TOWN, OPEN, TORN = "laugh_town", "laugh_town_open", "laugh_town_torn"
DAY, GOLD_L, SEPIA, DARK, NIGHT = "toon_day", "laugh_gold", "laugh_sepia", "laugh_dark", "laugh_night"
RED, GOLD, WHITE, BLUE, PINK = "#ef4444", "#facc15", "#ffffff", "#7dd3fc", "#f472b6"


def beat(text, place, do, **k):
    k.setdefault("life", [0, 0])
    k.setdefault("look", DAY)
    k.setdefault("set", TOWN)
    B.append(dict(text=text, place=place, do=do, **k))


def box(name, x, y, z, w=6, d=3, h=6):
    return {"name": name, "pos": [x, y, z], "size": [w, d, h]}


def P(name, x, y, yaw=0, sc=1.0, z=0.0, **k):
    t = {"id": "dl_" + name.replace(":", "") + "_%d_%d" % (int(x * 10), int(y * 10)), "style": "dl:" + name,
         "at": [x, y, yaw], "scale": sc, "z": z}
    t.update(k)
    return t


def jar(pose="idle", x=60.0, y=-88.0, z=12.0, sc=2.4, yaw=0, **k):
    t = {"id": "jar_" + pose + "_%d_%d" % (int(x), int(z)), "style": "jar" + (":" + pose if pose != "idle" else ""),
         "at": [x, y, yaw], "z": z, "scale": sc}
    t.update(k)
    return t


def jar_box(name, x=60.0, y=-88.0, z=12.0, sc=2.4):
    return box(name, x, y + 5.0 * sc, z + 8.5 * sc, 13 * sc, 4, 18 * sc)


LAUGH = {"head.nod": -22, "torso.pitch": -6, "larm.swing": 30, "rarm.swing": 30}
HEADUP = {"head.nod": -30}
HEADDOWN = {"head.nod": 26}
HIDE = {"torso.pitch": 30, "head.nod": 10, "arms.swing": (40, 40)}

# ================================================================== HOOK: a kid laughs and is gone, shoes left (frame 1)
HK = (4.0, 6.0)
beat("In this town, if you laugh, you're gone, leaving only your shoes.", {"kid": [HK[0], HK[1], 10]},
     [D("kid", "pose", 0, pose=LAUGH, keep=True, face="joy"), D("kid", "hop", 0.3), D("kid", "hop", "w4"),
      D("kid", "vanish", "w7")],
     turkeys=[P("shoes", HK[0], HK[1] + 0.2, 10, 0.55, show="w7"),
              P("laughs", HK[0], HK[1], 0, 1.4, z=1.0, show="w7", z_keys=[["w7", 1], ["w11+0.5", 14]])],
     life=[3, 2], wear={"kid": []},
     signs=[{"text": "HA HA!", "over": "kid", "show": 0, "hide": "w7", "color": GOLD}],
     sfx=[["ui_pop", "w7", 0.7], ["whoosh", "w7", 0.5]],
     not_shown={"laugh": "the kid laughs, head back", "gone": "poof, gold laugh-sparks fly up",
                "shoes": "his empty sneakers left on the cobbles"},
     frames=[box("shoes", HK[0], HK[1] + 0.2, 0.4, 3, 3, 1)],
     shots=[S(0, "kid", "close", 15, "chest", fov=45),
            S("w6", "kid", "medium", 0, "chest", fov=55),
            S("w8", "prop:shoes", "close", 10, "high", el=40, fov=40)])
beat("You see, nobody here has laughed in twenty years.", {"c1": [-6, 4, 15], "c2": [6, 5, -15], "c3": [0, 9, 0]},
     [D(r, "face", 0, face="neutral") for r in ("c1", "c2", "c3")], life=[6, 3],
     signs=[{"text": "20 YEARS", "pos": [0, -4, 16], "show": "w6", "color": GOLD, "size": 3.0}],
     not_shown={"nobody": "the whole square, everyone with a straight face",
                "laughed": "nobody smiling: that's the point"},
     frames=[box("town", 0, -6, 10, 70, 30, 24)],
     shots=[S(0, "prop:town", "wide", 10, "high", el=22, fov=66, move="push", amount=0.15)])
TENT_DOOR = (60.0, -101.0)
beat("The circus tent is boarded shut.", {}, [],
     sfx=[["wood_knock", "w4", 0.6]],
     not_shown={"circus": "the striped big top", "boarded": "planks nailed over its door, chain, CLOSED sign"},
     frames=[box("tent", 60, -125, 16, 50, 50, 34), box("door", 60, -100, 4, 10, 2, 8)],
     shots=[S(0, "prop:tent", "wide", 0, "chest", el=6, fov=62), S("w4", "prop:door", "medium", 0, "chest", fov=50)])
HP = {"gma": [-10, 1, 0], "h1": [-14, -1, 0], "h2": [-6, -1, 0]}
beat("And Grandma's Hush Patrol walks every street.", HP,
     [D(r, "walk", 0.05 * i, to=[HP[r][0], HP[r][1] + 7], face="angry") for i, r in enumerate(HP)],
     wear_all=["shh"], life=[2, 0],
     signs=[{"text": "HUSH PATROL", "over": "gma", "show": "w2", "hide": "w6", "color": PINK}],
     not_shown={"Patrol": "Grandma and two patrollers with balloons and SHH badges",
                "street": "they march across the square"},
     shots=[S(0, ["gma", "h1", "h2"], "medium", 0, "chest", follow=True), S("w4", "gma", "close", 0, "chest")])
GG = {"gg": [-12, 6, 20], "gma": [-6, 7, -40]}
beat("If anyone giggles, she pops a balloon to cover the sound.", GG,
     [D("gg", "pose", "w2", pose=LAUGH, keep=True, face="joy"), D("gma", "face", 0, face="angry"),
      D("gma", "point", "w5", xy=[-10, 9]), D("gg", "shock", "w6+0.1"), D("gg", "face", "w6+0.1", face="shock")],
     turkeys=[P("balloon", -9, 10.2, 0, 1.0, z=1.0, hide="w5+0.15"), P("pop", -9, 10.2, 0, 1.0, z=1.0, show="w5+0.15",
                                                                             hide="w5+0.5")],
     wear_all=["shh"], life=[2, 1],
     signs=[{"text": "hee", "over": "gg", "show": "w2", "hide": "w5", "color": GOLD},
            {"text": "BANG!", "pos": [-9.5, 9, 6], "show": "w5+0.15", "hide": "w7", "color": RED, "size": 2.0}],
     sfx=[["boom", "w5+0.15", 0.6], ["punch", "w5+0.15", 0.8]],
     not_shown={"giggles": "a girl giggles", "balloon": "Grandma's balloon bursts (POP) right next to her",
                "sound": "the BANG drowns out the giggle"},
     frames=[box("pop", -10, 7, 3, 8, 3, 6)],
     shots=[S(0, "gg", "close", 20, "chest"), S("w4", "prop:pop", "medium", 0, "chest", fov=50)])
# ================================================================== Milo and Max (golden memory)
MM = {"milo": [-3, 6, 20], "max": [1, 6, -20]}
JUG = [P("ball%d" % i, 1.0 + (i - 1) * 0.6, 8.8, 0, 0.8, z=3.0,
         z_keys=[[0.2 * i, 3.0], [0.4 + 0.2 * i, 6.0], [0.8 + 0.2 * i, 3.0], [1.2 + 0.2 * i, 6.0], [1.6 + 0.2 * i, 3.0]])
       for i in range(3)]
beat("My big brother Max taught me to juggle.", MM,
     [D("max", "pose", 0, pose={"larm.swing": 70, "rarm.swing": 70, "head.nod": -14}, keep=True, face="grin"),
      D("milo", "face", 0, face="happy")],
     turkeys=JUG, look=GOLD_L, wear_all=[],
     signs=[{"text": "MAX", "over": "max", "show": "w2", "hide": "w5", "color": GOLD}],
     not_shown={"juggle": "Max juggles three balls, Milo watching, golden memory light"},
     frames=[box("jug", 1, 8.8, 4.5, 5, 3, 6)],
     shots=[S(0, ["milo", "max"], "medium", 0, "chest"), S("w5", "prop:jug", "medium", 15, "chest", fov=50)])
beat("He drew a silly face on my juggling ball, so I'd have something to smile at.", MM,
     [D("max", "face", 0, face="grin"), D("max", "draw", "w1"), D("milo", "face", "w11", face="joy"),
      D("milo", "hop", "w12")],
     turkeys=[P("ball", -1.0, 9.0, 0, 1.6, z=0.0)], look=GOLD_L, wear_all=[],
     not_shown={"face": "the ball with googly eyes and a tongue out", "smile": "Milo grins at it",
                "ball": "the white juggling ball with the face Max drew"},
     frames=[box("ball", -1, 9.4, 0.8, 2.5, 2, 2)],
     shots=[S(0, "max", "close", -10, "chest"), S("w4", "prop:ball", "close", 0, "high", el=50, fov=40),
            S("w10", "milo", "close", 15, "chest")])
beat("Last spring, I found his shoes outside the circus tent.", {"milo": [66, -97, -90]},
     [D("milo", "walk", 0, to=[58, -95.5]), D("milo", "pose", "w3", pose=HEADDOWN, keep=True, face="sad")],
     turkeys=[P("shoes", 60.5, -98.5, 30, 0.55)], set=TOWN,
     signs=[{"text": "LAST SPRING", "pos": [60, -96, 10], "show": 0, "hide": "w3", "color": BLUE, "size": 2.2}],
     not_shown={"shoes": "Max's red sneakers in the grass", "tent": "the boarded tent door behind them"},
     frames=[box("sh", 60, -98, 1, 6, 3, 3), box("door", 60, -100, 5, 14, 4, 10)],
     shots=[S(0, "milo", "medium", 50, "chest", follow=True), S("w4", "prop:sh", "close", 10, "high", el=35, fov=45),
            S("w7", "prop:door", "medium", 0, "chest", el=4, fov=60)])
beat("Then last week, I found his old tape recorder.", {"milo": [-2, 6, 20]},
     [D("milo", "pose", 0, pose=HEADDOWN, keep=True, face="sus"), D("milo", "shock", "w7")],
     turkeys=[P("recorder", 1.2, 8.0, -20, 1.0)], life=[2, 1],
     not_shown={"recorder": "the old cassette recorder with MAX on a tape strip"},
     frames=[box("rec", 1.2, 8, 1.0, 3, 2, 2.4)],
     shots=[S(0, "milo", "medium", 25, "chest"), S("w5", "prop:rec", "close", 10, "chest", el=20, fov=40)])
beat("On the last tape, Max was laughing.", {"milo": [-2, 6, 20]},
     [D("milo", "face", 0, face="teary")],
     turkeys=[P("recorder", 1.2, 8.0, -20, 1.0), P("laughs", 1.2, 8.0, 0, 0.6, z=1.4, show="w4")],
     signs=[{"text": "HA HA HA", "pos": [1.2, 8.5, 4], "show": "w4", "color": GOLD, "size": 1.4}],
     sfx=[["click", 0.1, 0.6]],
     not_shown={"laughing": "gold laugh-sparks float out of the speaker", "Max": "MAX on the tape"},
     frames=[box("rec", 1.2, 8, 1.6, 4, 2, 3.5)],
     shots=[S(0, "prop:rec", "close", 10, "chest", el=12, fov=42), S("w4", "milo", "close", 20, "chest")])
# ================================================================== the field: the jar comes
FX, FY = 60.0, -80.0
REC = (FX + 2.0, FY - 2.0)
HB = (45.0, -79.4)                        # hay bales Milo hides behind
beat("So I took it to the field, pressed play, and hid.", {"milo": [FX + 7, FY - 6, 20]},
     [D("milo", "walk", 0, to=[REC[0] + 3.2, REC[1] + 3.2]), D("milo", "pose", "w6", pose=HEADDOWN, face="smug"),
      D("milo", "run", "w9", to=[HB[0] + 1.5, HB[1] + 1]), D("milo", "pose", "w9+0.5", pose=HIDE, keep=True,
                                                               face="worried")],
     turkeys=[P("recorder", REC[0], REC[1], 10, 1.0, show="w6"), P("laughs", REC[0], REC[1], 0, 0.6, z=1.4, show="w7")],
     sfx=[["click", "w7", 0.6]],
     not_shown={"field": "the open circus field at sunset", "play": "the recorder on the grass, PLAY",
                "hid": "Milo ducks behind the hay"},
     frames=[box("fld", FX - 3, FY, 2, 20, 10, 5)],
     shots=[S(0, "milo", "medium", 20, "chest", follow=True), S("w6", "prop:fld", "wide", 10, "chest", el=10, fov=62)])
beat("The sky went dark.", {"milo": [HB[0] + 1.5, HB[1] + 1, 150]},
     [D("milo", "pose", 0, pose={"head.nod": -20, "torso.pitch": 20}, keep=True, face="worried")],
     look=DARK, sfx=[["whoosh", 0.2, 0.5]],
     not_shown={"dark": "the sky turns purple-black over the field"},
     frames=[box("sky", FX, FY - 10, 20, 50, 20, 40)],
     shots=[S(0, "prop:sky", "wide", 20, "ground", el=-8, fov=72)])
beat("Something came down.", {"milo": [HB[0] + 1.5, HB[1] + 1, 150]},
     [D("milo", "pose", 0, pose=HEADUP, keep=True, face="terror")],
     turkeys=[jar("idle", z_keys=[[0, 70], [0.8, 12]])], look=DARK, sfx=[["whoosh", 0.0, 0.8], ["boom", 0.75, 0.5]],
     not_shown={"came": "a giant glass jar drops from the clouds"},
     frames=[box("dn", FX, FY - 8, 34, 40, 20, 60)],
     shots=[S(0, "prop:dn", "wide", 10, "ground", el=-12, fov=75)])
beat("A giant glass jar, bigger than the school, with a grin painted on it.", {"milo": [HB[0] + 1.5, HB[1] + 1, 150]},
     [D("milo", "pose", 0, pose=HEADUP, keep=True, face="terror")],
     turkeys=[jar("idle")], look=DARK,
     signs=[{"text": "THE GRINNER", "pos": [FX, FY + 6, 46], "show": "w9", "color": PINK, "size": 3.0}],
     not_shown={"jar": "the huge glass jar with its purple screw lid", "bigger": "it towers over the circus tent",
                "grin": "the painted grin and staring painted eyes"},
     frames=[jar_box("jar"), box("face", FX, FY + 4, 26, 26, 4, 26)],
     shots=[S(0, "prop:jar", "wide", 25, "ground", el=-6, fov=70), S("w8", "prop:face", "medium", 0, "chest", fov=55)])
beat("Inside, hundreds of people floated with their eyes closed, like they were sleeping.", {},
     [], turkeys=[jar("idle")], look=DARK,
     not_shown={"people": "rows of sleeping blocky people drifting inside the glass", "closed": "their eyes shut",
                "sleeping": "the jar people are built asleep (closed eyes)"},
     frames=[box("in", FX, FY + 2, 26, 18, 4, 18), box("in2", FX + 4, FY + 2, 22, 8, 4, 8)],
     shots=[S(0, "prop:in", "medium", 10, "chest", fov=55, move="push", amount=0.25),
            S("w7", "prop:in2", "close", -10, "chest", fov=45)])
MXJ = (FX + 3.0, FY + 1.0, 20.0)                   # Max floating just behind the glass, facing out
beat("And one of them was Max.", {"max": [MXJ[0], MXJ[1], 0]},
     [D("max", "face", 0, face="sleep"), D("max", "pose", 0, pose={"arms.swing": (25, 25), "head.nod": 12}, keep=True)],
     turkeys=[jar("idle")], perch={"max": MXJ[2]}, look=DARK, wear_all=[],
     signs=[{"text": "MAX!", "pos": [MXJ[0], MXJ[1] + 4, MXJ[2] + 6], "show": "w4", "color": GOLD, "size": 1.6}],
     not_shown={"Max": "Max asleep inside the glass, his red headband"},
     shots=[S(0, "max", "close", 0, "chest", fov=48)])
beat("His fingers moved.", {"max": [MXJ[0], MXJ[1], 0]},
     [D("max", "face", 0, face="sleep"), D("max", "pose", 0, pose={"arms.swing": (25, 25), "head.nod": 12}, keep=True),
      D("max", "pose", 0.4, pose={"arms.swing": (25, 55), "rarm.raise": -20, "head.nod": 12}, keep=True)],
     turkeys=[jar("idle")], perch={"max": MXJ[2]}, look=DARK, wear_all=[],
     not_shown={"fingers": "his hand twitches against the glass"},
     shots=[S(0, "max", "xclose", 20, "chest", fov=40)])
# ================================================================== Grandma
GB = {"milo": [HB[0] + 1.5, HB[1] + 1, 20], "gma": [HB[0] + 6.5, HB[1] + 3.0, 10]}
beat("BANG! A balloon popped next to me.", GB,
     [D("milo", "shock", 0.05), D("milo", "face", 0.05, face="shock"), D("gma", "face", 0, face="angry")],
     turkeys=[P("pop", HB[0] + 3.5, HB[1] + 4.0, 0, 1.0, z=0.5, hide=0.6), jar("idle")],
     look=DARK, wear_all=["shh"],
     signs=[{"text": "BANG!", "pos": [HB[0] + 3, HB[1] + 3, 6], "show": 0, "hide": "w2", "color": RED, "size": 2.4}],
     sfx=[["boom", 0.0, 0.8], ["punch", 0.0, 1.0]],
     not_shown={"balloon": "the balloon bursts right by his head", "popped": "the burst balloon"},
     shots=[S(0, "milo", "close", -20, "chest"), S("w2", ["milo", "gma"], "medium", 35, "chest")])
beat("Grandma.", GB, [D("gma", "face", 0, face="angry"), D("milo", "face", 0, face="worried")],
     look=DARK, wear_all=["shh"], turkeys=[jar("idle")],
     shots=[S(0, "gma", "close", -20, "chest")])
BK = (-38.0, -10.5)
beat("She dragged me under the bakery roof.", {"gma": [BK[0] - 6, BK[1] + 4, 120], "milo": [BK[0] - 11, BK[1] + 7, 120]},
     [D("gma", "run", 0, to=[BK[0] + 0.4, BK[1]]), D("milo", "run", 0.1, to=[BK[0] - 3.8, BK[1] + 0.4]),
      D("milo", "face", 0, face="worried")],
     look=DARK, wear={"gma": ["shh"]},
     not_shown={"bakery": "the BAKERY with its red-and-white awning", "dragged": "Grandma pulls him in by the arm"},
     frames=[box("bk", BK[0], -14, 5, 22, 6, 10)],
     shots=[S(0, "prop:bk", "wide", 0, "chest", fov=60)])
GM = {"gma": [BK[0] + 0.4, BK[1], -15], "milo": [BK[0] - 3.8, BK[1] + 0.4, 30]}
beat('"It doesn\'t eat laughs," she said. "It keeps them. It can\'t make its own."', GM,
     [D("gma", "face", 0, face="worried"), D("milo", "face", 0, face="shock"), D("gma", "point", "w6", xy=[40, -80])],
     look=DARK, wear={"gma": ["shh"]}, not_shown={"eat": "Grandma explains, pointing at the jar"},
     signs=[{"text": "KEEPS", "pos": [BK[0] + 1, BK[1] + 2, 7], "show": "w6", "hide": "w8", "color": GOLD}],
     shots=[S(0, "gma", "close", -20, "chest"), S("w6", ["gma", "milo"], "medium", -10, "chest"),
            S("w8", "gma", "close", -25, "chest")])
beat('"Max is ALIVE?" "Why didn\'t you tell me?"', GM,
     [D("milo", "face", 0, face="shock"), D("milo", "hop", 0.1), D("milo", "face", "w3", face="angry")],
     look=DARK, wear={"gma": ["shh"]},
     signs=[{"text": "ALIVE?!", "over": "milo", "show": 0.1, "hide": "w3", "color": GOLD}],
     shots=[S(0, "milo", "close", 20, "chest"), S("w3", "milo", "close", 35, "high", el=15)])
beat('"Because you\'d laugh to find him." "How do you know all this?"', GM,
     [D("gma", "face", 0, face="sad"), D("milo", "face", "w6", face="sus")], look=DARK, wear={"gma": ["shh"]},
     not_shown={"laugh": "Grandma's sad face: he'd laugh with joy"},
     shots=[S(0, "gma", "close", -20, "chest"), S("w6", "milo", "close", 25, "chest")])
# ================================================================== Grandma's flashback (sepia)
FB = {"yg": [-3, 7, 15], "clown": [3, 5, -20], "s1": [-8, 4, 25], "s2": [8, 4, -25], "s3": [-5, 1, 15],
      "s4": [11, 1, -20]}
beat('"When I was little, a clown made my whole street laugh at once.', FB,
     [D("clown", "pose", 0, pose={"larm.swing": 150, "rarm.swing": 150, "head.nod": -10}, keep=True, face="grin"),
      D("clown", "hop", 0.3), D("clown", "hop", "w5")] +
     [D(r, "pose", "w8", pose=LAUGH, keep=True, face="joy") for r in ("yg", "s1", "s2", "s3", "s4")],
     look=SEPIA, wear_all=[], wear={"clown": ["clown"]}, life=[0, 0],
     signs=[{"text": "HONK!", "over": "clown", "show": "w5", "hide": "w8", "color": RED}],
     sfx=[["squeak", "w5", 0.7]],
     not_shown={"street": "the old street in the square, sepia", "little": "Grandma as a little girl", "clown": "the clown juggling in the street",
                "laugh": "the whole street bursts out laughing"},
     shots=[S(0, "yg", "close", 15, "chest"), S("w4", "clown", "medium", 20, "high", el=12),
            S("w8", ["s1", "yg", "clown", "s2"], "wide", 0, "chest")])
FBJ = dict(x=0.0, y=-8.0, z=12.0, sc=2.0)
beat('It swallowed so many laughs, it hiccupped, and half the street fell back out."', FB,
     [D(r, "pose", 0, pose=HEADUP, keep=True, face="shock") for r in ("yg", "s1", "s2", "s3")] +
     [D("s4", "fly", "w8", h=0.0, dur=0.8), D("s4", "face", 0, face="dizzy")], flying={"s4": 18.0},
     turkeys=[jar("idle", hide="w5", **FBJ), jar("hiccup", show="w5", **FBJ)],
     look=SEPIA, wear_all=[], wear={"s4": [], "clown": ["clown"]},
     signs=[{"text": "HIC!", "pos": [0, -4, 42], "show": "w5", "hide": "w8", "color": WHITE, "size": 3.0}],
     sfx=[["hic", "w5", 1.0], ["bodyfall", "w8+0.3", 0.8]],
     not_shown={"street": "the old street in the square, sepia", "hiccupped": "the jar hiccups, its lid pops off", "fell": "people tumble out of the top"},
     frames=[box("hic", 0, -4, 26, 34, 10, 48)],
     shots=[S(0, "prop:hic", "wide", 10, "chest", el=2, fov=66), S("w8+0.6", "s4", "medium", 0, "chest", follow=True)])
beat('"Half," I said. "Then if the whole town laughed at once..."', GM,
     [D("milo", "face", 0, face="sus"), D("milo", "face", "w3", face="smug"), D("milo", "point", "w3", xy=[40, -100])],
     look=DARK, wear={"gma": ["shh"]},
     not_shown={"laughed": "Milo gets the idea"},
     signs=[{"text": "HALF", "over": "milo", "show": 0.1, "hide": "w2", "color": GOLD}],
     shots=[S(0, "milo", "close", 20, "chest"), S("w3", "milo", "close", 30, "high", el=12)])
beat("Grandma looked at me. Then we both looked at the circus tent.", GM,
     [D("gma", "look", 0, turn=40), D("gma", "turn", "w4", yaw=190), D("milo", "turn", "w4", yaw=190)],
     look=DARK, wear={"gma": ["shh"]},
     frames=[box("tent", 60, -125, 16, 50, 50, 34)],
     shots=[S(0, "gma", "close", -25, "chest"), S("w4", "prop:tent", "wide", 10, "chest", el=8, fov=62)])
# ================================================================== the big top
DR = {"milo": [57, -97, 160], "gma": [63, -97, 200]}
beat("The next night, we tore the boards off.", DR,
     [D("milo", "pose", "w5", pose={"arms.swing": (90, 90), "torso.pitch": -15}, face="angry"),
      D("gma", "pose", "w5", pose={"arms.swing": (90, 90), "torso.pitch": -15}, face="angry")],
     look=NIGHT, set=TOWN, wear={"gma": ["shh"]},
     sfx=[["wood_knock", "w5", 0.9], ["metal", "w6", 0.6]],
     not_shown={"boards": "the planks over the tent door", "tore": "they rip them off"},
     frames=[box("door", 60, -100, 5, 14, 6, 10)],
     shots=[S(0, "prop:door", "medium", 50, "chest", el=4, fov=62)])
CROWD = {("t%d" % i): [60 + x, -100 + y, 180] for i, (x, y) in
         enumerate(((-6, 14), (-2, 16), (2, 15), (6, 13), (-8, 18), (-4, 20), (0, 19), (4, 21), (8, 18)))}
beat("The whole town came in.", dict(CROWD, milo=[58, -99, 0], gma=[62, -99, 0]),
     [D(r, "walk", 0.08 * i, to=[CROWD[r][0], CROWD[r][1] - 9]) for i, r in enumerate(CROWD)],
     turkeys=[P("planks", 66, -97, 20, 0.8)], look=NIGHT, set=OPEN, wear_all=["shh"],
     not_shown={"town": "a long line of townsfolk walks into the glowing tent"},
     frames=[box("in", 60, -92, 4, 22, 20, 8)],
     shots=[S(0, "prop:in", "medium", 15, "high", el=18, fov=72)])
# inside: people stand around the ring, Milo and Grandma at the ring's edge
RING = (60.0, -125.0)
IN = {}
for i, (a, r) in enumerate(((60, 11.5), (80, 12.0), (100, 11.5), (120, 12.0), (40, 12.0), (140, 11.5), (25, 11.0),
                            (155, 11.0), (70, 14.5), (110, 14.5))):
    import math
    IN["t%d" % i] = [RING[0] + r * math.cos(math.radians(a + 180)), RING[1] - r * math.sin(math.radians(a + 180)) * -1,
                     0]
# put the crowd on the far side (-y) facing the door camera (+y): angle a measured on the far arc
IN = {("t%d" % i): [RING[0] + r * math.cos(math.radians(a)), RING[1] - r * math.sin(math.radians(a)), 0]
      for i, (a, r) in enumerate(((58, 11.5), (82, 12.0), (104, 11.5), (128, 12.0), (36, 12.0), (150, 11.5),
                                  (16, 11.0), (168, 11.0), (70, 14.8), (116, 14.8)))}
IN2 = dict(IN, milo=[RING[0] - 2, RING[1] + 9.6, 180], gma=[RING[0] + 2, RING[1] + 9.8, 180])
for k in ("milo", "gma"):
    IN2[k][2] = 0
beat("We counted to three...", IN2,
     [D("milo", "pose", 0, pose={"rarm.swing": 120}, face="happy"), D("milo", "pose", 0.5, pose={"rarm.swing": 140},
                                                                       face="happy")],
     look=NIGHT, set=OPEN, wear_all=["shh"],
     signs=[{"text": "1...2...3", "pos": [RING[0], RING[1] + 2, 12], "show": 0.1, "color": GOLD, "size": 2.4}],
     shots=[S(0, ["milo", "gma"], "medium", 0, "chest", fov=72)])
beat("and nobody laughed.", IN2, [D(r, "face", 0, face="neutral") for r in IN],
     look=NIGHT, set=OPEN, wear_all=["shh"], sfx=[["bird", 0.2, 0.25]],
     not_shown={"laughed": "a sea of straight faces"},
     signs=[{"text": "...", "pos": [RING[0], RING[1] - 6, 9], "show": 0.2, "color": WHITE, "size": 2.0}],
     frames=[box("faces", RING[0], RING[1] - 11, 3, 11, 4, 5)],
     shots=[S(0, "prop:faces", "medium", 0, "chest", fov=78)])
beat("They forgot how.", IN2, [D(r, "face", 0, face="worried") for r in ("t0", "t1", "t2")],
     look=NIGHT, set=OPEN, wear_all=["shh"],
     shots=[S(0, ["t0", "t1", "t2"], "medium", 20, "chest", fov=74)])
beat("Fake laughs don't count.", IN2,
     [D("t1", "pose", 0, pose={"head.nod": -10}, face="grin"), D("t2", "face", 0, face="smug")],
     look=NIGHT, set=OPEN, wear_all=["shh"],
     signs=[{"text": "ha. ha.", "over": "t1", "show": 0.05, "color": WHITE},
            {"text": "NOPE", "pos": [RING[0], RING[1] - 4, 12], "show": "w2", "color": RED, "size": 2.0}],
     sfx=[["ui_error", "w2", 0.5]],
     not_shown={"Fake": "a stiff fake 'ha. ha.'", "count": "nothing happens, NOPE"},
     shots=[S(0, "t1", "close", 0, "chest")])
JX, JY = RING[0] + 3.0, RING[1] + 4.0
JUG2 = [P("ball" if i == 1 else "ball%d" % i, JX + (i - 1) * 0.7, JY + 2.0, 0, 0.8, z=3.0, show="w11",
          z_keys=[["w11", 3.0], ["w11+0.3", 6.0], ["w11+0.6", 3.0], ["w11+0.9", 6.2], ["w11+1.2", 3.0]])
        for i in range(3)]
beat("So I took out the silly ball, stepped into the ring, and juggled.", dict(IN, milo=[JX - 3, JY + 7.0, 0]),
     [D("milo", "walk", "w6", to=[JX, JY]), D("milo", "turn", "w10", yaw=0), D("milo", "face", 0, face="smug"),
      D("milo", "pose", "w11", pose={"larm.swing": 70, "rarm.swing": 70, "head.nod": -16}, keep=True, face="happy")],
     turkeys=[P("ball", JX - 1.4, JY + 9.2, 0, 1.4, z=2.0, hide="w6")] + JUG2, look=NIGHT, set=OPEN,
     wear_all=["shh"], no_wear=["milo"],
     not_shown={"ball": "the silly-face ball in his hand", "ring": "he steps over the curb into the sawdust ring",
                "juggled": "three balls going up and down"},
     frames=[box("jg", JX, JY + 1.0, 4.5, 6, 4, 8)],
     shots=[S(0, "milo", "medium", 10, "chest", fov=60), S("w6", "milo", "medium", 150, "chest", follow=True, fov=60),
            S("w11", "prop:jg", "medium", 10, "chest", fov=60)])
beat("Too high.", {"milo": [JX, JY, 0]},
     [D("milo", "pose", 0, pose={"head.nod": -30, "larm.swing": 120, "rarm.swing": 120}, keep=True, face="worried")],
     turkeys=[P("ball", JX, JY, 0, 1.4, z=8, z_keys=[[0, 8], [0.6, 16]])], look=NIGHT, set=OPEN,
     frames=[box("hi", JX, JY, 9, 6, 3, 18)],
     shots=[S(0, "prop:hi", "medium", 10, "ground", el=-20, fov=70)])
beat("It bonked me right on the head.", {"milo": [JX, JY, 0]},
     [D("milo", "face", "w1", face="dizzy"), D("milo", "shock", "w1")],
     turkeys=[P("ball", JX + 1.2, JY, 0, 1.4, z=16, z_keys=[[0, 16], ["w1", 4.4], ["w1+0.3", 6.0], ["w1+0.7", 0.0]],
                walk=[["w1", JX + 3.0, JY + 2.5]], speed=5)],
     look=NIGHT, set=OPEN, sfx=[["hit_soft", "w1", 1.0], ["squeak", "w1+0.05", 0.6]],
     signs=[{"text": "BONK!", "over": "milo", "show": "w1", "color": GOLD}],
     shots=[S(0, "milo", "close", 10, "chest")])
beat("And I laughed for real.", {"milo": [JX, JY, 0]},
     [D("milo", "pose", 0.1, pose=LAUGH, keep=True, face="joy"), D("milo", "hop", "w2")],
     turkeys=[P("laughs", JX + 3.8, JY + 1.5, 0, 1.0, z=2.5, show="w2", z_keys=[["w2", 2.5], ["w4+0.6", 12]])],
     look=NIGHT, set=OPEN,
     signs=[{"text": "HA HA HA!", "over": "milo", "show": "w2", "color": GOLD}],
     not_shown={"laughed": "Milo throws his head back laughing, gold sparks rising"},
     shots=[S(0, "milo", "close", 10, "chest"), S("w2", "milo", "medium", -10, "low", el=-10, fov=62)])
beat('"Don\'t!" Grandma yelled.', dict(IN2, milo=[JX, JY, 0]),
     [D("gma", "pose", 0, pose={"rarm.swing": 100, "larm.swing": 60}, face="scream"), D("gma", "hop", 0.1)],
     look=NIGHT, set=OPEN, wear={"gma": ["shh"]},
     signs=[{"text": "DON'T!", "over": "gma", "show": 0, "color": RED}],
     shots=[S(0, "gma", "close", 0, "chest")])
TJ = dict(x=RING[0], y=RING[1] + 1.0, z=20.0, sc=2.0)
beat("The roof ripped open.", {"milo": [JX, JY, 0]},
     [D("milo", "pose", 0, pose=HEADUP, keep=True, face="terror")],
     turkeys=[jar("open", **TJ, z_keys=[[0, 50], [0.6, 22]])], look=NIGHT, set=TORN,
     sfx=[["cloth", 0.05, 1.0], ["boom", 0.2, 0.6]],
     fx=[["dust", 0.2, [RING[0], RING[1], 30], {"n": 18, "spread": 10}]],
     not_shown={"roof": "the tent roof tears open, the jar pushes through the hole"},
     frames=[box("hole", RING[0], RING[1], 30, 30, 30, 30)],
     shots=[S(0, "prop:hole", "wide", 0, "ground", el=-55, fov=82)])
beat("The jar scooped me up.", {"milo": [JX, JY, 0]},
     [D("milo", "fly", 0.15, h=22.0, dur=0.9), D("milo", "face", 0, face="terror")],
     turkeys=[jar("scoop", **TJ)], look=NIGHT, set=TORN, sfx=[["whoosh", 0.15, 1.0]],
     not_shown={"scooped": "the tipped jar swoops down and Milo flies up into it"},
     frames=[box("sc", RING[0], RING[1] + 2, 16, 26, 20, 32)],
     shots=[S(0, "prop:sc", "wide", 20, "chest", el=-10, fov=74)])
MJ = (RING[0] + 1.0, RING[1] + 2.0, 24.0)
beat("But below me, Grandma giggled.", dict(IN2, milo=[MJ[0], MJ[1], 0]),
     [D("gma", "pose", "w3", pose=LAUGH, keep=True, face="joy"), D("milo", "face", 0, face="shock")],
     perch={"milo": MJ[2]}, look=NIGHT, set=TORN, wear={"gma": ["shh"]},
     signs=[{"text": "hee hee", "over": "gma", "show": "w3", "color": GOLD}],
     frames=[box("down", RING[0] + 2, RING[1] + 9.8, 2, 6, 3, 5)],
     shots=[S(0, "prop:down", "medium", 0, "high", el=55, fov=55), S("w3", "gma", "close", 0, "chest")])
KIDS = ("t0", "t1", "t2", "t3")
beat("Then the kids. Then everybody.", dict(IN, gma=[RING[0] + 7, RING[1] + 8, 160]),
     [D(r, "pose", 0.08 * i, pose=LAUGH, keep=True, face="joy") for i, r in enumerate(KIDS)] +
     [D(r, "pose", "w3+%.2f" % (0.06 * i), pose=LAUGH, keep=True, face="joy") for i, r in enumerate(IN) if r not in KIDS] +
     [D("gma", "pose", 0, pose=LAUGH, keep=True, face="joy")] +
     [D(r, "hop", "w3+%.2f" % (0.1 * (i % 4))) for i, r in enumerate(IN)],
     look=NIGHT, set=TORN, wear_all=["shh"],
     fx=[["sparkle", "w3", [RING[0], RING[1] - 9, 6], {"n": 20, "area": 18}]],
     signs=[{"text": "HA HA HA!", "pos": [RING[0], RING[1] - 6, 10], "show": "w3", "color": GOLD, "size": 2.6}],
     not_shown={"kids": "the kids laugh", "everybody": "the whole tent bursts out laughing"},
     frames=[box("all", RING[0], RING[1] - 9, 3, 20, 10, 6), box("kd", RING[0] + 3, RING[1] - 11, 3, 9, 4, 5)],
     shots=[S(0, "prop:kd", "medium", 0, "chest", fov=78), S("w3", "prop:all", "medium", 0, "high", el=48, fov=82)])
TJ2 = dict(x=RING[0], y=RING[1], z=26.0, sc=2.0)
beat("The jar shook. It got bigger. And bigger.", {},
     [], turkeys=[jar("idle", hide="w3", **TJ2, walk=[[0, RING[0] + 0.6, RING[1]], [0.15, RING[0] - 0.6, RING[1]],
                                                     [0.3, RING[0] + 0.6, RING[1]], [0.45, RING[0], RING[1]]], speed=30),
                  jar("swell", show="w3", **TJ2, scale_keys=[["w3", 1.0], ["w6+0.3", 1.25]])],
     look=NIGHT, set=TORN, sfx=[["metal_heavy", 0.0, 0.5], ["growl", "w3", 0.5]],
     not_shown={"shook": "the jar rattles", "bigger": "it bulges and cracks"},
     frames=[jar_box("j", **TJ2)],
     shots=[S(0, "prop:j", "medium", 0, "ground", el=-18, fov=66), S("w3", "prop:j", "wide", 15, "ground", el=-22,
                                                                     fov=74)])
beat("POP!", {}, [], turkeys=[jar("pop", **TJ2)], look=NIGHT, set=TORN,
     sfx=[["boom", 0.0, 1.0], ["ui_pop", 0.0, 0.8]],
     signs=[{"text": "POP!", "pos": [RING[0], RING[1] + 4, 40], "show": 0, "color": GOLD, "size": 4.0}],
     not_shown={"POP": "the jar bursts into glass and confetti"},
     frames=[box("pop", RING[0], RING[1], 42, 40, 10, 40)],
     shots=[S(0, "prop:pop", "wide", 0, "ground", el=-30, fov=80)])
# everyone floats down: freed townsfolk drop with confetti
FD = {("f%d" % i): [RING[0] + x, RING[1] + y, 0] for i, (x, y) in
      enumerate(((-6, 2), (5, 1), (-2, -3), (3, -5), (-8, -4), (7, -3), (0, 4)))}
beat("Everyone came floating down like confetti.", FD,
     [D(r, "pose", 0, pose={"arms.swing": (150, 150)}, keep=True, face="joy") for r in FD] +
     [D(r, "fly", 0.1 + 0.12 * i, h=0.0, dur=1.3) for i, r in enumerate(FD)],
     flying={r: 14.0 + (i % 3) * 3 for i, r in enumerate(FD)},
     turkeys=[P("confetti", RING[0], RING[1], 0, 1.6, z=14, z_keys=[[0, 14], [1.6, 0.2]])], look=NIGHT, set=TORN,
     wear_all=[],
     not_shown={"floating": "freed people drift down", "confetti": "confetti everywhere"},
     frames=[box("fd", RING[0], RING[1], 9, 14, 10, 14)],
     shots=[S(0, "prop:fd", "medium", 10, "chest", el=-10, fov=82)])
EN = {"milo": [RING[0] - 2.2, RING[1] + 3, 15], "max": [RING[0] + 2.2, RING[1] + 3, -15]}
beat("Max landed right next to me, holding my silly ball.", EN,
     [D("max", "fly", "w1", h=0.0, dur=0.7), D("max", "face", 0, face="grin"), D("milo", "face", 0, face="shock"), D("milo", "face", "w2",
                                                                                        face="joy")],
     turkeys=[P("ball", RING[0] + 3.6, RING[1] + 7.0, 0, 1.2, z=1.6, show="w1+0.1"),
              P("confetti", RING[0], RING[1] - 5, 0, 1.0, z=0.5)],
     look=NIGHT, set=TORN, wear_all=[], flying={"max": 9.0},
     signs=[{"text": "MAX!", "over": "max", "show": "w2", "hide": "w6", "color": GOLD}],
     not_shown={"Max": "Max drops down beside Milo", "ball": "the silly-face ball in Max's hand",
                "landed": "Max drops and lands"},
     frames=[box("ball", RING[0] + 3.6, RING[1] + 7.0, 2.0, 2.5, 2, 2),
             box("land", RING[0], RING[1] + 3, 3.0, 8.0, 3.0, 6.0)],
     shots=[S(0, "prop:land", "medium", 0, "chest", fov=74), S("w6", "prop:ball", "close", -10, "chest", fov=42)])
beat('"You dropped this," he said.', EN,
     [D("max", "face", 0, face="grin"), D("max", "pose", 0.2, pose={"rarm.swing": 70}, keep=True)],
     look=NIGHT, set=TORN, wear_all=[],
     turkeys=[P("ball", RING[0] + 1.4, RING[1] + 5.4, 0, 1.2, z=2.4)],
     shots=[S(0, "max", "close", -10, "chest")])
FIN = dict(IN, milo=[RING[0] - 2.4, RING[1] + 6, 0], max=[RING[0] + 2.4, RING[1] + 6, 0],
           gma=[RING[0] + 7, RING[1] + 5, -20])
beat("And the whole town laughed for the first time in twenty years.", FIN,
     [D(r, "pose", 0.05 * (i % 5), pose=LAUGH, keep=True, face="joy") for i, r in enumerate(FIN)] +
     [D(r, "hop", 0.6 + 0.1 * (i % 4)) for i, r in enumerate(FIN)],
     turkeys=[P("confetti", RING[0], RING[1], 0, 1.8, z=10, z_keys=[[0, 10], [2.5, 0.2]])], look=NIGHT, set=TORN,
     wear_all=["shh"], no_wear=["milo", "max"],
     fx=[["sparkle", 0.3, [RING[0], RING[1], 8], {"n": 24, "area": 24}]],
     signs=[{"text": "HA HA HA!", "pos": [RING[0], RING[1] - 4, 12], "show": 0.4, "color": GOLD, "size": 3.0}],
     not_shown={"laughed": "the whole tent laughing together under the open sky", "town": "everyone"},
     frames=[box("end", RING[0], RING[1] - 3, 3, 20, 14, 6)],
     shots=[S(0, ["milo", "max"], "medium", 0, "chest", fov=72),
            S("w5", "prop:end", "medium", 0, "high", el=50, fov=84, move="push", amount=0.12)])

cast = {"milo": "noob", "max": "prankster", "gma": "grandma", "kid": "newkid", "gg": "lily",
        "h1": "officer", "h2": "lady", "c1": "farmer", "c2": "chef", "c3": "teacher",
        "yg": "lily", "clown": "baker", "s1": "chef", "s2": "farmer", "s3": "lady", "s4": "dad",
        "t0": "newkid", "t1": "mia", "t2": "ben", "t3": "zoe", "t4": "dad", "t5": "mom", "t6": "baker",
        "t7": "teacher", "t8": "farmer", "t9": "chef",
        "f0": "mia", "f1": "dad", "f2": "zoe", "f3": "chef", "f4": "lady", "f5": "ben", "f6": "newkid"}
plan = {"cast": cast, "belly": False, "wear_all": ["shh"], "no_wear": ["milo", "max", "kid", "yg", "clown"], "beats": B}
json.dump(plan, open(clip + "/plan.json", "w"), indent=1)
print(len(B), "beats")
