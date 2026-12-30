"""THE ANIMATION LIBRARY: 500 named animations, 100 for each body part (user, 2026-12-30: "100 animations for each part
of the body", "500"; the other 400 are in library_more.py). Any R6 actor:   library.play(a, t, "clap", face="happy")   -> end time.   In plan.json:
    {"who": "milo", "do": "move", "move": "clap", "at": "w3"}           optional: "times" (repeats), "until", "speed", "face"
Every animation keys ONLY the channels it uses and puts them back where they were, so moves of different body parts can
run together (head "shake_no" + arms "arms_airplane" + legs "foot_tap") and head / arm moves work while walking.

A = {name: (part, held pose, [steps], repeats, seconds per step, face or None)}. Poses are strings of code + degrees:
  head  hn nod (down +)   ht turn (left +)   hi tilt (own right +)
  body  tp pitch (forward +)   tr roll (own right +)   tt twist (left +; the legs stay)
  arms  as ar aw = both, ls lr lw = left, rs rr rw = right    (swing: 0 down, 90 forward, 180 up; raise: out; twist: + across
        the chest; above the shoulder a NEGATIVE raise goes out)
  legs  ks kr kw = both, ms mr mw = left, ns nr nw = right    (swing forward +, raise out)
  root  z studs up   y yaw   x studs to the own right   f studs forward
Each step = the held pose with the step's own values on top. "free" as the first word of the held pose: the legs are not
glued to the floor (lying, flips). A torso pitch / roll of +-360 and a yaw of +-360 count as a full turn."""
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "core"))
import walk as W  # noqa: E402

CODE = {"hn": ["head.nod"], "ht": ["head.turn"], "hi": ["head.tilt"],
        "tp": ["torso.pitch"], "tr": ["torso.roll"], "tt": ["torso.twist"],
        "z": ["root.z"], "y": ["root.yaw"], "x": ["_x"], "f": ["_f"]}
for _p, _g in (("a", ("larm", "rarm")), ("l", ("larm",)), ("r", ("rarm",)), ("k", ("lleg", "rleg")), ("m", ("lleg",)), ("n", ("rleg",))):
    for _q, _c in (("s", "swing"), ("r", "raise"), ("w", "twist")):
        CODE[_p + _q] = ["%s.%s" % (g, _c) for g in _g]

A = {
    # ------------------------------------------------------------------------------------------------ HEAD (20)
    "nod_big": ("head", "", ["hn24", "hn-10"], 3, .20, "happy"),
    "shake_no": ("head", "", ["ht30", "ht-30"], 3, .19, "angry"),
    "shake_fast": ("head", "", ["ht20", "ht-20"], 6, .10, "scream"),
    "confused_tilt": ("head", "", ["hi24 hn4", "hi24 hn4", "hi-24 hn4", "hi-24 hn4"], 1, .35, "sus"),
    "look_around": ("head", "", ["ht55", "ht55", "ht-55", "ht-55"], 1, .35, "worried"),
    "look_up": ("head", "", ["hn-34", "hn-34 ht18", "hn-34 ht-18"], 1, .45, "shock"),
    "look_down": ("head", "", ["hn38", "hn38 ht16", "hn38 ht-16"], 1, .45, "sad"),
    "double_take": ("head", "", ["ht42", "ht42", "ht0", "ht0", "ht50 hn-8", "ht50 hn-8", "ht50 hn-8"], 1, .19, "shock"),
    "head_bang": ("head", "", ["hn40", "hn-18"], 5, .15, "joy"),
    "head_roll": ("head", "", ["hn26", "hi26", "hn-24", "hi-26"], 2, .20, "neutral"),
    "doze_off": ("head", "", ["hn14", "hn28 hi6", "hn44 hi12", "hn-8", "hn4", "hn30 hi10"], 1, .32, "sleep"),
    "sneeze": ("head", "", ["hn-20", "hn-32", "hn-38", "hn46", "hn46", "hn10"], 1, .20, "pain"),
    "cough": ("head", "hn8", ["hn26", "hn8", "hn28", "hn6", "hn32", "hn12"], 1, .15, "pain"),
    "sniff_air": ("head", "hn-14", ["hn-22 ht20", "hn-12 ht20", "hn-22 ht-20", "hn-12 ht-20"], 2, .17, "sus"),
    "chin_up_snob": ("head", "hn-30 ht34", ["", "hi8", ""], 1, .45, "smug"),
    "ashamed": ("head", "hn38 ht-20", ["", "ht18", ""], 1, .45, "sad"),
    "giggle": ("head", "hn10", ["hn2 hi8", "hn14 hi-8"], 6, .11, "joy"),
    "peek_side": ("head", "", ["hi-32 ht-16", "hi-32 ht-16", "hi0", "hi32 ht16", "hi32 ht16"], 1, .30, "sus"),
    "dizzy_head": ("head", "", ["hn22 ht20", "hi30 ht0", "hn-18 ht-20", "hi-30 ht0"], 2, .26, "dizzy"),
    "look_behind": ("head", "", ["ht80", "ht80", "ht80", "ht-80", "ht-80", "ht-80"], 1, .24, "terror"),
    # ------------------------------------------------------------------------------------------------ ARMS (30)
    "clap": ("arms", "as84 aw30", ["aw48", "aw-8"], 5, .12, "happy"),
    "slow_clap": ("arms", "as80 aw-14", ["aw50", "aw50", "aw-14", "aw-14"], 2, .22, "smug"),
    "wave_both": ("arms", "as168 ar-30", ["ar-52", "ar-8"], 4, .15, "joy"),
    "box_punch": ("arms", "as62 aw30", ["ls98 lw12", "ls62", "rs98 rw12", "rs62"], 3, .10, "angry"),
    "jazz_hands": ("arms", "as150 ar-48", ["as158 aw14", "as142 aw-14"], 6, .10, "joy"),
    "bird_flap": ("arms", "ar50", ["ar98", "ar18"], 5, .14, "happy"),
    "arm_circles": ("arms", "ar88", ["as26 ar88", "ar112", "as-26 ar88", "ar62"], 4, .11, "neutral"),
    "fist_pump": ("arms", "ls20 lr18", ["rs172 rr-6", "rs112 rr8"], 4, .15, "joy"),
    "raise_hand": ("arms", "rs174 rr-4", ["rr-14", "rr6"], 4, .16, "happy"),
    "salute": ("arms", "rs128 rr42 rw52", ["", "", "", "rs100 rr46 rw10"], 1, .30, "neutral"),
    "stop_hand": ("arms", "rs94 rw-4", ["rs100", "rs92", "", ""], 1, .22, "angry"),
    "come_here": ("arms", "rs84", ["rs126 rw26", "rs74 rw0"], 4, .16, "happy"),
    "shoo_away": ("arms", "rs60 rw20", ["rs88 rw-34", "rs52 rw34"], 4, .14, "furious"),
    "point_up": ("arms", "rs172 rr-2", ["rs176", "rs160", "rs176", ""], 1, .22, "shock"),
    "point_self": ("arms", "rs66 rw66", ["rs72", "rs58", "rs72", "rs58", ""], 1, .15, "smug"),
    "dab": ("arms", "ls112 lr-22 lw54 rr112 rs18 hn32 ht34 tr10", ["", "", ""], 1, .30, "smug"),
    "flex_both": ("arms", "ar86 as22", ["as150 ar-52", "as150 ar-52", "as138 ar-58", "as150 ar-52"], 1, .26, "grin"),
    "arms_airplane": ("arms", "ar90", ["lr112 rr68", "lr68 rr112"], 3, .30, "joy"),
    "robot_arms": ("arms", "", ["ls90 rs0", "ls90 rs0", "ls0 rs90", "ls0 rs90"], 2, .19, "blank"),
    "swim": ("arms", "as100", ["ls172 rs60 rr10", "ls120 rs20 rr30", "ls60 lr10 rs172", "ls20 lr30 rs120"], 3, .14, "happy"),
    "climb_ladder": ("arms", "as120", ["ls162 rs104", "ls104 rs162"], 4, .18, "worried"),
    "drum": ("arms", "as62 aw14", ["ls92 rs46", "ls46 rs92"], 7, .09, "joy"),
    "typing": ("arms", "as72 aw16", ["ls78 rs66", "ls66 rs78"], 8, .08, "neutral"),
    "air_guitar": ("arms", "ls82 lw-34 rs42 rw52", ["rs58 rw58", "rs28 rw44"], 7, .10, "joy"),
    "knock_door": ("arms", "rs100", ["rs112 rw0", "rs92 rw14"], 4, .11, "neutral"),
    "pull_rope": ("arms", "as88 aw24", ["ls96 rs52", "ls52 rs96"], 4, .20, "pain"),
    "throw_ball": ("arms", "", ["rs-62 rr24 ls60", "rs-70 rr30 ls66", "rs172 ls20", "rs62 rw24 ls0", "rs40 rw20"], 1, .16, "angry"),
    "beg": ("arms", "as92 aw48", ["as104", "as84"], 5, .14, "teary"),
    "rub_hands": ("arms", "as64 aw50", ["ls74 rs54", "ls54 rs74"], 7, .10, "evil"),
    "cover_ears": ("arms", "as152 ar14 aw6", ["ar18", "ar12", "ar18", ""], 1, .28, "pain"),
    # ------------------------------------------------------------------------------------------------ BODY (15)
    "bow": ("body", "", ["tp42 hn14", "tp46 hn16", "tp46 hn16"], 1, .32, "happy"),
    "lean_back": ("body", "tp-20", ["", "tp-23", ""], 1, .35, "sus"),
    "lean_in": ("body", "tp26 hn-14", ["", "tp30 hn-18", ""], 1, .35, "sus"),
    "hip_twist": ("body", "", ["tt32 ht-32", "tt-32 ht32"], 4, .17, "happy"),
    "shimmy": ("body", "", ["tt15 tr5", "tt-15 tr-5"], 8, .08, "joy"),
    "shiver": ("body", "tp8 hn8 as40 aw56", ["tt5 hi4 as42", "tt-5 hi-4 as38"], 12, .055, "worried"),
    "belly_laugh": ("body", "tp-10 hn-22 as34 aw56", ["tp-15 hn-28", "tp-4 hn-12"], 6, .12, "joy"),
    "big_sigh": ("body", "", ["tp-10 hn-12 ar10", "tp-12 hn-14 ar13", "tp16 hn26 ar-2", "tp18 hn30 ar-2", "tp16 hn28"], 1, .30, "sad"),
    "stretch_up": ("body", "as176 ar-14 tp-8 hn-14", ["", "tr12", "tr-12", ""], 1, .34, "sleep"),
    "sway": ("body", "", ["tr12 hi-8", "tr-12 hi8"], 3, .32, "happy"),
    "hiccup": ("body", "", ["tp-9 hn-16 z0.18", "", "", "tp-9 hn-16 z0.18", "", ""], 1, .13, "shock"),
    "puff_chest": ("body", "tp-14 hn-8 ar24 as-14", ["", "tp-18 ar30", ""], 1, .32, "smug"),
    "slump": ("body", "tp26 hn34 as26", ["", "tr5", "tr-5"], 1, .36, "sad"),
    "out_of_breath": ("body", "tp32 hn8 as22 ar8", ["tp26 hn-2", "tp36 hn12"], 5, .18, "pain"),
    "dodge": ("body", "", ["tr28 hi-10", "tr28 hi-10", "tr-28 hi10", "tr-28 hi10"], 1, .22, "shock"),
    # ------------------------------------------------------------------------------------------------ LEGS (15)
    "foot_tap": ("legs", "", ["ns16", "ns0"], 6, .12, "sus"),
    "kick_front": ("legs", "", ["ns-26", "ns82 tp-10", "ns82 tp-10", "ns0"], 1, .16, "angry"),
    "kick_back": ("legs", "", ["ns18", "ns-62 tp14", "ns-62 tp14", "ns0"], 1, .16, "smug"),
    "kick_side": ("legs", "", ["nr6", "nr72 tr-14", "nr72 tr-14", "nr0"], 1, .16, "angry"),
    "stomp": ("legs", "", ["ns48", "ns0", "ms48", "ms0"], 2, .13, "furious"),
    "leg_shake": ("legs", "nr12", ["ns14", "ns-10"], 8, .08, "worried"),
    "split_stance": ("legs", "kr34", ["", "kr38", ""], 1, .32, "neutral"),
    "lunge": ("legs", "ms46 ns-44", ["", "ms50 ns-48", "ms40 ns-38", ""], 1, .28, "neutral"),
    "one_leg_balance": ("legs", "ns58", ["tr6 ar70", "tr-6 ar84", "tr5 ar70", "tr-5 ar84"], 1, .24, "worried"),
    "march_in_place": ("legs", "", ["ns56", "ms56"], 4, .19, "neutral"),
    "run_in_place": ("legs", "tp10", ["ns54 ms-34 ls40 rs-40", "ms54 ns-34 rs40 ls-40"], 6, .10, "scream"),
    "crossed_legs": ("legs", "mr-17 nr-17 ms9 ns-9", ["tr4", "tr-4", "tr4", "tr-4"], 2, .11, "pain"),
    "kick_dirt": ("legs", "hn24", ["ns-22", "ns26", "ns-16", "ns22"], 1, .22, "sad"),
    "toe_dance": ("legs", "", ["nr26 ns10", "nr0", "mr26 ms10", "mr0"], 3, .13, "joy"),
    "leg_swing": ("legs", "", ["ns44", "ns-36"], 3, .26, "neutral"),
    # ------------------------------------------------------------------------------------------- WHOLE BODY (20)
    "spin": ("full", "ar60", ["y120", "y240", "y360"], 1, .14, "joy"),
    "jump_for_joy": ("full", "free", ["tp10 as-30", "z1.7 as170 ar-40 kr22", "z0 as60 kr0", "z1.7 as170 ar-40 kr22", "z0 as30 kr0"], 1, .20, "joy"),
    "jumping_jacks": ("full", "free", ["z0.7 ar70 kr18", "z0 as172 ar-16 kr30", "z0.7 as90 ar60 kr18", "z0 as0 ar4 kr0"], 3, .12, "happy"),
    "dance_side": ("full", "", ["x0.6 tr10 ls150 lr-30 rs30 hi-10", "x-0.6 tr-10 rs150 rr-30 ls30 hi10"], 4, .24, "joy"),
    "dance_disco": ("full", "lr24", ["rs160 rr-46 tr-8 ns12 ht-24", "rs34 rw52 tr8 ns0 ht18 hn14"], 4, .22, "smug"),
    "dance_floss": ("full", "", ["ls34 lr20 rs-34 rr-8 tr12 tt12", "ls-34 lr-8 rs34 rr20 tr-12 tt-12"], 6, .13, "joy"),
    "dance_robot": ("full", "", ["ls90 rs0 ht35 tt16", "ls90 rs90 ht35 tt16", "ls0 rs90 ht-35 tt-16", "ls90 rs90 ht-35 tt-16"], 2, .24, "blank"),
    "victory": ("full", "as166 ar-38 tp-10 hn-14 kr14", ["", "z0.5", "", "z0.5", "", ""], 1, .15, "joy"),
    "superhero": ("full", "ar30 as-6 aw24 tp-9 hn-10 kr15", ["", "ht22", ""], 1, .36, "smug"),
    "front_flip": ("full", "free", ["tp16 as-40", "z2.4 tp120 as120", "z2.6 tp250 as120", "z0 tp360 as40", "tp360 as0"], 1, .17, "joy"),
    "back_flip": ("full", "free", ["tp14 as-50", "z2.4 tp-120 as150", "z2.6 tp-250 as120", "z0 tp-360 as60", "tp-360 as0"], 1, .17, "joy"),
    "cartwheel": ("full", "free as172 ar-34 kr34", ["tr0 x0", "tr90 x1.05", "tr180 x2.1", "tr270 x3.15", "tr360 x4.2", "tr360 x4.2 as60 ar10 kr6"], 1, .15, "happy"),
    "push_ups": ("full", "free tp68 as76 hn-22", ["tp68 as76", "tp80 as128"], 4, .26, "pain"),
    "tantrum": ("full", "tp14 hn14", ["ns50 ls160 rs40 tr-8", "ms50 rs160 ls40 tr8"], 6, .12, "furious"),
    "cower": ("full", "tp38 hn28 as150 ar12 kr6", ["tt5", "tt-5"], 9, .08, "terror"),
    "flinch": ("full", "", ["f-0.7 tp-18 hn-12 as104 aw18 ns22", "f-0.7 tp-14 hn-6 as110 aw18 ns0", "f-0.7 tp-10 as104 aw18", "f-0.4 as50"], 1, .18, "shock"),
    "karate": ("full", "ls86 lw14 rs44 rr12 kr12", ["", "rs92 rw22 ls40 tt18", "rs44 ls86 tt0", "ls98 lw-20 rs30 ns82 tp-10", "ns0 kr12"], 1, .20, "angry"),
    "stumble": ("full", "", ["f0.6 tp30 ls70 rs110 ms40", "f1.2 tp36 ls110 rs60 ns40 ms-20", "f1.7 tp22 ar80 tr12", "f1.9 tp-10 ar90 tr-10", "f1.9 tp4 ar40"], 1, .19, "shock"),
    "power_up": ("full", "free kr18 ar26 as14 aw10 tp6 hn8", ["tt2", "tt-2", "tt3 as18", "tt-3 as18", "tt3 as22", "tt-3 as22", "z0.9 as168 ar-46 tp-14 hn-26", "z1.0 as168 ar-46 tp-14 hn-26", "as168 ar-46 tp-12 hn-22"], 1, .12, "furious"),
    "zero_gravity": ("full", "free z1.6 ar64 kr20", ["z2.0 tr12 as30 ms20", "z1.5 tr-12 as-20 ns20", "z2.0 tr10 as20 ms-10", "z1.6 tr-8 as0"], 1, .42, "derp"),
}
import library_more  # noqa: E402

A.update(library_more.load())                       # +400 = 100 for each body part
PARTS = ("head", "arms", "body", "legs", "full")


def parse(s):
    out = {}
    for w in s.split():
        if w == "free":
            continue
        m = re.fullmatch(r"([a-z]{1,2})(-?[\d.]+)", w)
        for c in CODE[m.group(1)]:
            out[c] = float(m.group(2))
    return out


def compiled(name):
    """[(poses as {channel: value})] with every touched channel in every step."""
    part, held, steps, reps, dt, face = A[name]
    h = parse(held)
    ps = [dict(h, **parse(s)) for s in steps]
    chans = set(h).union(*ps)
    if "torso.twist" in chans:                      # the shoulders turn, the feet stay
        for p in ps:
            p["lleg.twist"] = p.get("torso.twist", 0.0) + p.get("lleg.twist", 0.0)
            p["rleg.twist"] = -p.get("torso.twist", 0.0) + p.get("rleg.twist", 0.0)
        chans |= {"lleg.twist", "rleg.twist"}
    if chans & {"_x", "_f"}:
        chans |= {"_x", "_f"}
    return [{c: p.get(c, 0.0) for c in chans} for p in ps], "free" in held.split()


def channels(name):
    return set(compiled(name)[0][0])


def length(name, times=None, speed=1.0):
    _, _, steps, reps, dt, _ = A[name]
    return (len(steps) * (times or reps) * dt + 0.22) / speed


_SWAP = {"larm": "rarm", "rarm": "larm", "lleg": "rleg", "rleg": "lleg"}
_NEG = {"head.turn", "head.tilt", "torso.roll", "torso.twist", "root.yaw", "_x"}


def mirrored(p):
    """the same pose as a mirror shows it: left and right limbs swapped, turns and leans the other way"""
    out = {}
    for c, v in p.items():
        a, _, b = c.partition(".")
        out[_SWAP[a] + "." + b if a in _SWAP else c] = -v if c in _NEG else v
    return out


def play(a, t, name, face=None, times=None, until=None, speed=1.0, scene=None, mirror=False):
    """Play animation `name` on actor a from t. times = repeats (default: its own), until = repeat up to that time,
    speed 2 = twice as fast. face: a face name, True = the animation's own, None = leave the face. Returns the end time."""
    if name not in A:
        raise ValueError("no animation %r; the library has: %s" % (name, ", ".join(sorted(A))))
    part, held, steps, reps, dt, own = A[name]
    poses, free = compiled(name)
    if mirror:
        poses = [mirrored(p) for p in poses]
    dt = dt / speed
    if until is not None:
        times = max(1, int(round((until - t - 0.22 / speed) / (dt * len(steps)))))
    n = times or reps
    if face:
        a.face(t, own if face is True else face)
    wk = getattr(a, "_wk", None)
    opened = not (wk and wk["win"] and wk["win"][-1][1] is None)
    if free:
        W.release(a, t - W.F)
    else:
        W._plant(a, t)
    base = {}
    for c in poses[0]:
        rc = {"_x": "root.x", "_f": "root.y"}.get(c, c)
        base[rc] = a.value(rc, t)
    yw = math.radians(a.value("root.yaw", t))
    turn = {c for c in ("torso.pitch", "torso.roll", "root.yaw") if any(abs(p.get(c, 0.0)) >= 360 for p in poses)}
    exact = [c for c in turn if c != "root.yaw"]

    def world(p):
        out = {}
        for c, v in p.items():
            if c in ("_x", "_f"):
                continue
            # base pose of the arms / head is replaced, not added to; the root and its yaw are relative
            out[c] = base[c] + v if c.startswith("root") else v
        if "_x" in p:
            out["root.x"] = base["root.x"] + p["_x"] * math.cos(yw) - p["_f"] * math.sin(yw)
            out["root.y"] = base["root.y"] + p["_x"] * math.sin(yw) + p["_f"] * math.cos(yw)
        return out
    tt = t
    for r in range(n):
        for p in poses:
            z1, z0 = p.get("root.z"), a.value("root.z", tt) - base.get("root.z", 0.0)
            w = world(p)
            for c in turn:                          # a repeated flip keeps turning the same way
                if c != "root.yaw":
                    w[c] += r * poses[-1][c]
            if z1 is not None:                      # up fast, slow at the top; down speeds up
                a.move(tt, dt, {"root.z": w.pop("root.z")}, ease="out" if z1 > z0 else "in")
            lin = {c: w.pop(c) for c in list(w) if c in turn}
            if lin:
                a.move(tt, dt, lin, ease="linear")
            a.move(tt, dt, w, ease="smooth")
            tt += dt
        if turn and r < n - 1:
            base = {c: (v + poses[-1][c] if c == "root.yaw" else v) for c, v in base.items()}
    back = 0.22 / speed
    end = dict(base)
    travelled = "_x" in poses[0] and free           # a cartwheel ends where it lands
    for c in ("root.x", "root.y"):
        if travelled and c in end:
            end[c] = a.value(c, tt)
    for c in turn:
        if c == "root.yaw":
            end[c] = a.value(c, tt)
        else:                                       # 360 -> 0 is the same pose: swap between two rendered frames
            sw = (math.floor(tt * 24) + 0.5) / 24
            if sw < tt:
                sw += 1 / 24
            v = a.value(c, tt)
            a.ch[c].key(sw - 1e-4, v, "linear")
            a.ch[c].key(sw + 1e-4, base[c], "linear")
            end.pop(c)
            a.nospring([c], t, sw + 0.15)
    a.move(tt, back, end, ease="smooth")
    te = tt + back
    a.on_floor = getattr(a, "on_floor", []) + [(t, te + 0.25)]
    if opened and not free:
        W.release(a, te + 0.15)
    elif free and not opened:
        W._plant(a, te + 0.02)
    return te
