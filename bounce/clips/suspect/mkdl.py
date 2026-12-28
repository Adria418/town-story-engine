"""THE TOWN WHERE EVERYONE IS A SUSPECT plan generator: python mkdl.py bounce/clips/suspect"""
import json
import os
import sys


def D(who, do, at, **k):
    return dict(who=who, do=do, at=at, **k)


def S(at, on, size="medium", az=0, height="chest", **k):
    k.setdefault("world_az", True)
    return dict(at=at, on=on, size=size, az=az, height=height, **k)


B = []
TOWN, ROOMS = "sus_town", "sus_rooms"
RAIN, ROOM = "sus_rain", "sus_room"


def beat(text, place, do, **k):
    k.setdefault("life", [0, 0])
    k.setdefault("set", ROOMS)
    k.setdefault("look", RAIN if k["set"] == TOWN else ROOM)
    do = list(do)
    held = k.pop("held", None) or {}
    for role, items in held.items():
        for it in items:
            do.insert(0, D(role, "hold", 0, item=it))
    B.append(dict(text=text, place=place, do=do, **k))


def box(name, x, y, z, w=6, d=3, h=6):
    return {"name": name, "pos": [x, y, z], "size": [w, d, h]}


def T(what, x, y, yaw=0, sc=1.0, z=0.0, tag="", **k):
    t = {"id": "sus_" + what.replace(":", "_") + tag + "_%d_%d" % (int(x * 10), int(y * 10)), "style": "sus:" + what,
         "at": [x, y, yaw], "scale": sc, "z": z}
    t.update(k)
    return t


RAINSFX = ["amb_rain", 0.0, 0.45]
COPS = {"o1": "flashlight", "o2": "flashlight", "o3": "flashlight"}

# 1 --------------------------------------------------------------- the town: every Friday someone vanishes
P1 = {"o1": [-38.0, -8.0, 160], "o2": [-34.0, -6.0, -30], "o3": [-46.0, -2.0, 60], "milo": [-30.0, 8.5, 160]}
beat("In this town, every Friday night, someone vanishes.", P1,
     [D("o1", "walk", 0, to=[-39.5, -2.5]), D("o2", "look", "w3", turn=-40), D("o3", "walk", "w2", to=[-47.0, -6.0]),
      D("milo", "face", 0, face="worried")],
     set=TOWN, held={k: [v] for k, v in COPS.items()},
     sfx=[RAINSFX, ["siren", 0.0, 0.5], ["thunder", "w5", 0.7]],
     not_shown={"town": "the rainy street at night, police cars flashing red and blue", "Friday": "police tape",
                "vanishes": "police with flashlights searching a dark house behind the tape"},
     frames=[box("scene", -38, -4, 4, 22, 14, 9)],
     shots=[S(0, "prop:scene", "wide", -32, "ground", el=-4, fov=58, move="push", amount=0.35),
            S("w5", "o1", "medium", 25, "chest", fov=52)])
# 2 the photo left behind
beat("You see, the culprit always leaves a photo of the next person... the night before.", P1,
     [D("o3", "walk", 0, to=[-39.6, 2.6]), D("o3", "look", "w6", nod=-35)],
     set=TOWN, held={"o3": ["flashlight"]}, sfx=[RAINSFX, ["thunder", "w2", 0.5]],
     not_shown={"culprit": "a dark figure's photo trail", "photo": "a wet photo lying on the pavement in the rain",
                "night": "rain splashing on the photo, flashing police lights"},
     frames=[box("photo", -38.4, 1.4, 0.4, 2.2, 2.2, 0.8)],
     shots=[S(0, "prop:photo", "close", 10, "high", el=55, fov=42, move="push", amount=0.25),
            S("w8", "o3", "medium", -70, "chest", fov=54)])
# 3 the principal
beat("Last Friday, it was our principal.", {"pr": [-38.0, -6.0, 0]},
     [D("pr", "face", 0, face="worried"), D("pr", "look", 0, turn=-35), D("pr", "fade", "w4", to=1.0, dur=1.2)],
     set=TOWN, sfx=[RAINSFX, ["ui_glitch", "w4", 0.5]],
     not_shown={"principal": "the principal on his porch at night, looking over his shoulder", "Last": "he fades away"},
     shots=[S(0, "pr", "medium", 0, "chest", el=-8, fov=50, move="push", amount=0.2)])
# 4 police searched every house, checked every camera
P4 = {"o1": [-3.4, -12.4, -70], "o2": [36.5, -10.0, 180], "n1": [0.0, -14.2, 30]}
beat("Police searched every house. Checked every camera.", P4,
     [D("o1", "point", 0, xy=[0.0, -14.2]), D("o2", "walk", 0, to=[37.0, -13.0]), D("n1", "pose", "w3", pose="shrug")],
     set=TOWN, held={"o1": ["flashlight"], "o2": ["flashlight"]}, sfx=[RAINSFX, ["wood_knock", "w1", 0.6], ["ui_pop", "w4", 0.4]],
     not_shown={"Police": "officers with flashlights at the front doors", "house": "the row of houses in the rain",
                "camera": "a security camera on a pole, red light blinking"},
     frames=[box("cam", -54.0, 4.2, 9.6, 2, 2, 2)],
     shots=[S(0, ["o1", "n1"], "medium", -10, "chest", fov=58), S("w4", "prop:cam", "close", 160, "chest", el=-10, fov=44)])
# 5 nobody saw a thing
beat("Nobody saw a thing.", {"o1": [-6.0, 1.5, 30], "n1": [-2.0, 1.0, -30], "n2": [3.0, 1.5, -40]},
     [D("n1", "pose", 0, pose="shrug"), D("n2", "pose", "w1", pose="shrug"), D("o1", "look", "w2", nod=15)],
     set=TOWN, held={"o1": ["flashlight"]}, sfx=[RAINSFX, ["thunder", "w3", 0.6]],
     not_shown={"Nobody": "the neighbours shrug in the rain"},
     shots=[S(0, ["o1", "n1", "n2"], "medium", 0, "chest", fov=62, move="pull", amount=0.2)])
# 6-8 the locker
LK = (174.0, -2.0)
beat("Then on Monday, I opened my locker...", {"milo": [177.3, -2.6, 130]},
     [D("milo", "point", "w3", xy=[LK[0], LK[1]]), D("milo", "face", 0, face="neutral")],
     turkeys=[T("locker", LK[0], LK[1], -90, 1.0, hide="w5"), T("locker:open", LK[0], LK[1], -90, 1.0, tag="o", show="w5")],
     sfx=[["step_wood", 0.1, 0.3], ["door_open", "w5", 0.7]],
     not_shown={"Monday": "the empty school hallway, flickering lights", "locker": "Milo pulls his locker open"},
     shots=[S(0, "milo", "medium", 140, "chest", fov=54), S("w4", "milo", "medium", 60, "chest", fov=58)])
beat("and found a photo.", {"milo": [177.3, -2.6, 160]},
     [D("milo", "face", 0, face="shock"), D("milo", "pose", "w2", pose="hold_forward")],
     held={"milo": ["photo_me"]}, turkeys=[T("locker:open", LK[0], LK[1], -90, 1.0, tag="o")],
     sfx=[["paper", 0.2, 0.6]],
     not_shown={"photo": "Milo holds up the photo he found inside"},
     shots=[S(0, "milo", "medium", 50, "chest", fov=52, move="push", amount=0.2)])
beat("Of ME.", {"milo": [177.3, -2.6, 160]}, [D("milo", "face", 0, face="terror")],
     held={"milo": ["photo_me"]}, turkeys=[T("locker:open", LK[0], LK[1], -90, 1.0, tag="o")],
     sfx=[["boom", 0.0, 0.6]],
     not_shown={"ME": "the photo is of Milo"},
     frames=[box("mphoto", 174.6, -2.0, 4.4, 1.6, 0.5, 2.0)],
     shots=[S(0, "prop:mphoto", "close", 90, "chest", fov=40, move="push", amount=0.3)])
# 9 ran to the police station
beat("I ran straight to the police station.", {"milo": [12.0, 1.5, -90]},
     [D("milo", "run", 0, to=[-14.0, 1.5]), D("milo", "face", 0, face="worried")],
     set=TOWN, held={"milo": ["photo_me"]}, sfx=[RAINSFX, ["step_grass", 0.2, 0.5], ["siren", "w4", 0.4]],
     not_shown={"ran": "Milo running down the wet sidewalk in the rain", "station": "the police cars at the end of the street"},
     shots=[S(0, "milo", "medium", 60, "chest", fov=58, follow=True)])
# 10-16 the interrogation room (the user's reference shot)
IR = {"milo": [3.6, -2.0, 62], "det": [-3.6, -2.0, -62]}
SIT = [D("milo", "sit", 0, on="m_chair"), D("det", "sit", 0, on="d_chair")]
beat("But when the detective saw the photo, he went completely silent.", IR,
     SIT + [D("det", "face", 0, face="angry"), D("milo", "face", 0, face="worried")],
     turkeys=[T("photo_up:me", -0.4, -2.2, 90, 0.9, z=3.08)],
     sfx=[["paper", 0.3, 0.4], ["hum", "w6", 0.4]],
     not_shown={"detective": "the stern detective across the steel table", "photo": "the photo standing on the table",
                "silent": "he just stares, hard light from above"},
     shots=[S(0, ["milo", "det"], "medium", -8, "chest", el=8, fov=64),
            S("w7", "det", "close", -25, "chest", fov=44, move="push", amount=0.3)])
beat("He flipped it over.", IR, SIT + [D("det", "face", 0, face="angry"), D("det", "pose", 0, pose="hold_forward")],
     turkeys=[T("photo_up:me", -0.4, -2.2, 90, 0.9, z=3.08, hide="w2"),
              T("photo_up:back", -0.4, -2.2, 90, 0.9, z=3.08, tag="b", show="w2")],
     sfx=[["paper", "w2", 0.6]],
     not_shown={"flipped": "the photo turns over on the table"},
     frames=[box("tphoto", -0.4, -2.2, 4.0, 2.0, 1.0, 2.2)],
     shots=[S(0, "prop:tphoto", "close", 60, "chest", el=4, fov=48)])
beat("On the back, it said...", IR, SIT + [D("milo", "face", 0, face="worried")],
     turkeys=[T("photo_up:back", -0.4, -2.2, 90, 0.9, z=3.08, tag="b")],
     not_shown={"back": "the back of the photo"},
     shots=[S(0, "milo", "close", 60, "chest", fov=46)])
beat("\"YOU HAVE 3 DAYS.\"", IR, SIT,
     turkeys=[T("photo_up:back", -0.4, -2.2, 90, 0.9, z=3.08, tag="b")], sfx=[["boom", 0.0, 0.7]],
     not_shown={"DAYS": "YOU HAVE 3 DAYS scrawled in red on the back"},
     frames=[box("bphoto", -0.4, -2.2, 4.0, 1.6, 0.5, 1.9)],
     shots=[S(0, "prop:bphoto", "close", 90, "chest", fov=38, move="push", amount=0.35)])
beat("I asked how he knew about the others.", IR, SIT + [D("milo", "face", 0, face="talk"), D("det", "face", 0, face="sus")],
     sfx=[["hum", 0.0, 0.3]],
     not_shown={"asked": "Milo asks him across the table", "others": "the photo between them"},
     shots=[S(0, ["milo", "det"], "medium", 0, "chest", el=10, fov=58)])
beat("He leaned in and said...", IR, SIT + [D("det", "pose", 0, pose="hold_forward"), D("det", "face", 0, face="angry")],
     not_shown={"leaned": "the detective leans over the table"},
     shots=[S(0, "det", "close", -22, "chest", fov=46, move="push", amount=0.4)])
beat("\"Because I've been chasing this for ten years.\"", {"det": [89.0, 1.5, 180], "milo": [93.0, 3.0, 160]},
     [D("det", "face", 0, face="angry"), D("det", "point", "w4", xy=[90.0, -9.0]), D("milo", "face", 0, face="shock")],
     sfx=[["paper", "w3", 0.3]],
     not_shown={"chasing": "the detective's office: his evidence board, red string between photos",
                "years": "old newspaper clippings, maps, notes pinned up"},
     frames=[box("board", 90.0, -9.4, 6.7, 16, 1, 7)],
     shots=[S(0, "det", "close", 200, "chest", fov=46), S("w4", "prop:board", "wide", 0, "chest", fov=58, move="push", amount=0.3)])
# 17 five photos slide across the table
beat("He slid five photos across the table.", IR, SIT + [D("det", "pose", 0, pose="hold_forward")],
     turkeys=[T("photos5", 0.0, -2.2, 0, 0.75, z=3.08)], sfx=[["paper", 0.2, 0.6], ["paper", "w3", 0.5]],
     not_shown={"photos": "five photos fanned out on the steel table", "table": "the scratched steel table"},
     frames=[box("five", 0.0, -2.2, 3.4, 7.0, 2.4, 0.6)],
     shots=[S(0, "prop:five", "close", 0, "high", el=60, fov=52, move="push", amount=0.2)])
# 18-19 the evidence board: same class
beat("Every single person who vanished...", {"det": [86.0, 1.0, 160]},
     [D("det", "face", 0, face="angry")],
     not_shown={"vanished": "the five victims' photos on the evidence board, red string between them"},
     frames=[box("board_l", 85.0, -9.4, 5.6, 7.0, 1, 5.0)],
     shots=[S(0, "prop:board_l", "medium", 0, "chest", fov=52, move="push", amount=0.3)])
beat("was in the same school class.", {"det": [86.0, 1.0, 160]}, [], sfx=[["boom", "w4", 0.5]],
     not_shown={"class": "an old school class photo pinned in the middle of the board, the note SAME CLASS?"},
     frames=[box("board_c", 90.0, -9.4, 5.4, 5.0, 1, 3.0)],
     shots=[S(0, "prop:board_c", "close", 0, "chest", fov=44, move="push", amount=0.35)])
# 20-24 the yearbook
beat("That night, I dug out my dad's old yearbook.", {"milo": [264.0, -0.5, 180]},
     [D("milo", "walk", 0, to=[266.0, 0.5]), D("milo", "turn", "w4", yaw=0), D("milo", "face", "w5", face="sus")],
     held={"milo": ["yearbook_held"]}, sfx=[["cloth", 0.1, 0.4], ["paper", "w5", 0.4]],
     not_shown={"night": "Milo's dark bedroom, rain on the window", "yearbook": "the old yearbook in his hands",
                "dad's": "the OLD STUFF box spilling papers"},
     shots=[S(0, "milo", "medium", -60, "chest", fov=62)])
beat("And there they were.", {"milo": [270.0, -3.0, 180]}, [D("milo", "face", 0, face="shock")],
     turkeys=[T("yearbook:open", 270.0, -6.2, 0, 1.0, z=3.1)], sfx=[["paper", 0.1, 0.5]],
     not_shown={"there": "the yearbook lying open on the desk under the lamp"},
     frames=[box("ybook", 270.0, -6.2, 3.4, 5.0, 3.2, 0.5)],
     shots=[S(0, "prop:ybook", "close", 0, "high", el=65, fov=50, move="push", amount=0.2)])
beat("Every missing person had their face scratched out...", {"milo": [270.0, -3.0, 180]}, [],
     turkeys=[T("yearbook:open", 270.0, -6.2, 0, 1.0, z=3.1)],
     not_shown={"scratched": "faces on the class photo page scribbled out with black marker"},
     frames=[box("ypage", 269.6, -6.4, 3.4, 3.0, 2.2, 0.4)],
     shots=[S(0, "prop:ypage", "close", 0, "high", el=70, fov=44, move="push", amount=0.3)])
beat("except one.", {"milo": [270.0, -3.0, 180]}, [D("milo", "face", 0, face="shock")],
     turkeys=[T("yearbook:open", 270.0, -6.2, 0, 1.0, z=3.1)],
     not_shown={"one": "one clean face among the scratched ones"},
     frames=[box("ydad", 269.15, -6.2, 3.4, 1.2, 1.2, 0.3)],
     shots=[S(0, "prop:ydad", "close", 0, "high", el=72, fov=42, move="push", amount=0.25)])
beat("My dad.", {"milo": [270.0, -3.0, 180]}, [D("milo", "face", 0, face="terror")],
     turkeys=[T("yearbook:open", 270.0, -6.2, 0, 1.0, z=3.1)], sfx=[["boom", 0.0, 0.7]],
     not_shown={"dad": "his dad's young face in the class photo, R. WEST"},
     frames=[box("ydad2", 269.15, -6.2, 3.4, 0.8, 0.8, 0.2)],
     shots=[S(0, "prop:ydad2", "xclose", 0, "high", el=75, fov=36, move="push", amount=0.35)])
# 25-28 the kitchen
beat("I ran downstairs and showed him.", {"milo": [351.0, 3.4, 0], "dad": [366.0, -1.5, 60]},
     [D("milo", "run", 0, to=[360.0, 1.8]), D("milo", "turn", "w4", yaw=-60), D("milo", "pose", "w4", pose="hold_forward"),
      D("dad", "face", 0, face="neutral")],
     held={"milo": ["yearbook_held"], "dad": ["mug"]}, sfx=[["step_wood", 0.1, 0.5], ["step_wood", "w2", 0.5]],
     not_shown={"downstairs": "Milo runs down the stairs into the kitchen", "showed": "he holds up the yearbook to his dad"},
     shots=[S(0, "milo", "medium", -70, "chest", fov=58, follow=True), S("w4", ["milo", "dad"], "medium", 0, "chest", fov=60)])
beat("He dropped his coffee.", {"milo": [360.0, 1.8, -60], "dad": [366.0, -1.5, 60]},
     [D("dad", "hold", 0, item="mug", until="w2"), D("dad", "face", 0, face="shock"), D("dad", "shock", "w2")],
     turkeys=[T("spill", 362.8, 0.4, 0, 0.8, show="w3")], sfx=[["plate", "w3", 0.9]],
     not_shown={"coffee": "Dad's mug falls and smashes on the kitchen floor"},
     shots=[S(0, "dad", "medium", 60, "chest", fov=52), S("w3", "prop:spill", "close", 40, "high", el=40, fov=46)],
     frames=[box("spill", 362.8, 0.4, 0.3, 3.0, 3.0, 0.6)])
beat("Then he whispered...", {"milo": [360.0, 1.8, -60], "dad": [366.0, -1.5, 60]},
     [D("dad", "face", 0, face="worried")], turkeys=[T("spill", 362.8, 0.4, 0, 0.8)],
     not_shown={"whispered": "Dad's face, scared, leaning close"},
     shots=[S(0, "dad", "close", 95, "chest", fov=44, move="push", amount=0.3)])
beat("\"Milo... you were never supposed to find that.\"", {"milo": [360.0, 1.8, -60], "dad": [366.0, -1.5, 60]},
     [D("dad", "face", 0, face="sad"), D("milo", "face", "w4", face="shock")],
     held={"milo": ["yearbook_held"]}, turkeys=[T("spill", 362.8, 0.4, 0, 0.8)],
     not_shown={"find": "the yearbook in Milo's hands, Dad staring at it"},
     shots=[S(0, "dad", "close", 60, "chest", fov=44), S("w5", "milo", "close", -55, "chest", fov=46)])
# 29-34 the doorbell, the window, the reveal
beat("Before I could ask why...", {"milo": [449.0, -1.0, 20]},
     [D("milo", "turn", "w4", yaw=-90), D("milo", "face", "w4", face="shock")],
     sfx=[RAINSFX, ["doorbell", "w4+0.5", 0.9]],
     not_shown={"ask": "Milo in the dark living room; the doorbell rings and he spins to the door"},
     shots=[S(0, "milo", "medium", 25, "chest", fov=54), S("w4", "milo", "close", -45, "chest", fov=46)])
beat("I looked through the window.", {"milo": [450.0, -3.0, 180], "det": [450.0, -26.0, 0]},
     [D("milo", "walk", 0, to=[450.0, -7.5]), D("det", "face", 0, face="angry")],
     held={"det": ["yearbook_held"]}, sfx=[RAINSFX, ["step_wood", 0.2, 0.4]],
     not_shown={"window": "Milo walks up to the rainy front window, the dark yard outside"},
     shots=[S(0, "milo", "medium", 160, "chest", fov=58)])
beat("It was the detective.", {"milo": [450.0, -7.5, 180], "det": [450.0, -26.0, 0]},
     [D("det", "face", 0, face="sus")], held={"det": ["yearbook_held"]}, sfx=[RAINSFX, ["thunder", "w2", 0.8]],
     not_shown={"detective": "the detective standing in the rain under the streetlight, staring at the house"},
     shots=[S(0, "det", "medium", 0, "chest", el=-6, fov=48, move="push", amount=0.3)])
beat("Holding that same yearbook.", {"milo": [450.0, -7.5, 180], "det": [450.0, -26.0, 0]},
     [D("det", "pose", 0, pose="hold_forward"), D("det", "face", 0, face="sus")],
     held={"det": ["yearbook_held"]}, sfx=[RAINSFX],
     not_shown={"yearbook": "the yearbook held up in his hand, open"},
     shots=[S(0, "det", "medium", 10, "chest", fov=44, move="push", amount=0.25)])
beat("And in the back row, there was one face I hadn't noticed before...", {"milo": [270.0, -3.0, 180]},
     [], turkeys=[T("yearbook:open", 270.0, -6.2, 0, 1.0, z=3.1)], sfx=[["hum", 0.0, 0.4]],
     not_shown={"row": "the back row of the class photo", "face": "the last face on the back row, half in shadow"},
     frames=[box("yrow", 269.6, -5.4, 3.4, 4.0, 0.9, 0.3), box("ycrow", 271.85, -5.4, 3.4, 0.8, 0.8, 0.2)],
     shots=[S(0, "prop:yrow", "close", 0, "high", el=72, fov=44, move="push", amount=0.3),
            S("w8", "prop:ycrow", "xclose", 0, "high", el=75, fov=36, move="push", amount=0.35)])
beat("THE DETECTIVE'S.", {"milo": [450.0, -7.5, 180], "det": [450.0, -26.0, 0]},
     [D("det", "face", 0, face="smug")], held={"det": ["yearbook_held"]},
     sfx=[["boom", 0.0, 0.9], ["thunder", 0.1, 0.8]],
     not_shown={"DETECTIVE'S": "the detective's face, close, in the rain"},
     shots=[S(0, "det", "xclose", 0, "chest", fov=40, move="push", amount=0.4)])

CAST = {"milo": "noob", "det": "detective", "dad": "dad", "pr": "principal", "o1": "officer", "o2": "officer",
        "o3": "officer", "n1": "desmond", "n2": "lady"}
plan = {"cast": CAST, "belly": False, "no_wear": [], "beats": B}
out = sys.argv[1] if len(sys.argv) > 1 else "."

# ---- CINEMATIC PASS (SUSPECT only, an experiment: user 2026-12-27/28 "Make this one cinematic" + the shot list:
# close-ups, extreme close-ups, over-the-shoulder, wide establishing, low, high and dutch angles; slow moves,
# tracking and dramatic zoom-ins; framed like a live-action crime thriller; never the same camera twice in a row).
# Per beat, per shot index: updates on the staged shot. ZOOM = a dramatic slow push-in.
ZOOM = dict(move="push", amount=0.45, drift=0.25)
CREEP = dict(move="push", amount=0.12, drift=0.16)
TRACK = dict(follow=True, move="push", amount=0.08, drift=0.1)
HIGH = dict(el=38)
LOW = dict(el=-12)
CINE = {
    0: [dict(move="orbit", orbit=12, orbit_drift=0.12, amount=0.08), dict(LOW, **CREEP, dutch=-5)],
    1: [dict(size="close", el=40, move="push", amount=0.2, drift=0.15), dict(TRACK, el=-8)],
    2: [dict(HIGH, **CREEP, fov=40)],
    3: [dict(over="o1", side="right", on="n1", fov=46, **CREEP), dict(size="medium", el=-6, **CREEP)],
    4: [dict(size="wide", el=42, move="pull", amount=0.15, drift=0.12)],
    5: [dict(size="medium", el=-6, az=195, world_az=True, **CREEP), dict(size="close", az=175, world_az=True, el=12, **ZOOM)],
    6: [dict(size="close", el=18, az=190, world_az=True, **ZOOM)],
    7: [dict(on="milo", size="close", el=6, az=195, world_az=True, dutch=6, move="push", amount=0.3, drift=0.2)],
    8: [dict(TRACK, size="wide", el=10)],
    9: [dict(over="milo", side="left", on="det", fov=44, **CREEP), dict(LOW, **ZOOM, dutch=5)],
    10: [dict(el=60, **CREEP)],
    11: [dict(size="xclose", **ZOOM, el=6)],
    12: [dict(size="close", el=65, dutch=-8, move="push", amount=0.3, drift=0.2)],
    13: [dict(over="det", side="right", on="milo", fov=44, **CREEP)],
    14: [dict(size="xclose", el=-14, dutch=6, **ZOOM)],
    15: [dict(size="close", el=-4, dutch=-6, **CREEP), dict(size="medium", **CREEP)],
    16: [dict(el=72, **CREEP)],
    17: [dict(move="orbit", orbit=16, orbit_drift=0.18, amount=0.05)],
    18: [dict(size="medium", move="push", amount=0.25, drift=0.15)],
    19: [dict(el=14, **CREEP)],
    20: [dict(el=58, **CREEP)],
    21: [dict(el=50, move="orbit", orbit=10, orbit_drift=0.1, amount=0.06)],
    22: [dict(size="close", move="push", amount=0.25, drift=0.15)],
    23: [dict(size="close", dutch=8, move="push", amount=0.35, drift=0.2)],
    24: [dict(TRACK, el=4), dict(over="milo", side="right", on="dad", fov=44, **CREEP)],
    25: [dict(el=-4, **CREEP), dict(el=62, size="close", **ZOOM)],
    26: [dict(size="xclose", el=-10, dutch=-6, **ZOOM)],
    27: [dict(over="milo", side="right", on="dad", fov=42, **CREEP), dict(over="dad", side="left", on="milo", fov=42, **ZOOM)],
    28: [dict(el=14, **CREEP), dict(size="xclose", dutch=-5, **ZOOM)],
    29: [dict(over="milo", side="right", on="det", fov=38, **CREEP)],
    30: [dict(LOW, el=-16, **ZOOM, dutch=-7)],
    31: [dict(LOW, move="orbit", orbit=10, orbit_drift=0.12, amount=0.06, dutch=6)],
    32: [dict(el=45, **CREEP), dict(size="close", move="push", amount=0.25, drift=0.15)],
    33: [dict(size="xclose", el=-12, dutch=9, move="push", amount=0.6, drift=0.3)],
}
for i, b in enumerate(plan["beats"]):
    for k, sh in enumerate(b.get("shots", [])):
        if sh.get("fov"):
            sh["fov"] = max(30, round(sh["fov"] * (0.85 if sh["size"] in ("close", "xclose") else 0.92)))
        u = CINE.get(i, [])
        if k < len(u):
            sh.update(u[k])
json.dump(plan, open(os.path.join(out, "plan.json"), "w"), indent=1, ensure_ascii=False)
print("beats", len(B))
