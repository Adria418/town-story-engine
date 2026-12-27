"""nc_castle: NO COUNTDOWN's abandoned castle (2026-12-27; metadata in nc_castle.json). Look: nc_castle (dark, cold
blue, red glow). Everything is one connected place, laid out along +y:

  OUTSIDE  y -70..0   snowy slope up to the gate: dead trees, rocks, broken fence, crows on posts, the red trail
                      (props) running up the path to the gate at (0, 0). Castle front wall across y 0..4, x +-34,
                      30 tall, round towers at x +-34, a tall keep behind.
  HALL     y 4..30    cracked flagstone floor, two rows of pillars, torn red banners (swaying), a fallen chandelier,
                      rubble, cobwebs, cold torches, hanging chains; moonlight from broken windows.
  STAIRS   y 30..46   a grand stone staircase rising 12 up between two walls.
  TOP      x 80, y 0..20 (ground level, so people can stand there): the room at the very top of the tower: round
                      stone walls, arrow windows of moonlight and stars, cold candles, THE RED DOOR (a prop,
                      "nc:door") at (80, 20) facing -y.
  DARK     x 80, y 22..140: the dark room behind the door: black floor, faint red haze, endless rows of
                      silhouette Milos far back (VARIANT "base": backs turned; "eyes": all facing, red eyes).
"""
import importlib.util
import math
import os

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, point

_d = os.path.dirname(__file__)
_spec = importlib.util.spec_from_file_location("lt_kit_nc", os.path.join(_d, "laugh_town.py"))
LT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LT)

VARIANT = "base"
TOP = 0.0
TX = 80.0                                             # the tower-top room and the dark room


def post(B, m, x, y, z0, z1, r):
    B.cone((x, y, z0), r, r, z1 - z0, m, sides=8)


def noob(B, M, x, y, z, yaw, eyes):
    """a far-away silhouette Milo (classic noob shape, dark), red eyes when facing."""
    c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    P = lambda u, v: (x + u * c - v * s_, y + u * s_ + v * c)
    for (u, v, w, d, zz, h, m) in ((0, 0, 2.0, 1.0, 2.0, 2.0, "shade"), (-0.5, 0, 0.95, 1.0, 0, 2.0, "shade2"),
                                   (0.5, 0, 0.95, 1.0, 0, 2.0, "shade2"), (-1.5, 0, 0.95, 1.0, 2.0, 2.0, "shade"),
                                   (1.5, 0, 0.95, 1.0, 2.0, 2.0, "shade"), (0, 0, 1.2, 1.2, 4.0, 1.2, "shade")):
        px, py = P(u, v)
        B.box((px, py, z + zz + h / 2), (w, d, h), M[m], yaw=yaw)
    if eyes:
        for su in (-0.28, 0.28):
            px, py = P(su, -0.62)
            B.sphere((px, py, z + 4.7), 0.11, M["redeye"], seg=6, rings=4)


def build(rng, lk):
    M = dict(
        snow=_noise_mat("nc_snow", "#c8d2e0", "#e8eef6", scale=120, rough=0.8, speck="#a8b4c6", bump=0.5, detail=6),
        stone=_noise_mat("nc_stone", "#34343c", "#4a4a54", scale=60, rough=0.95, speck="#1e1e24", bump=1.0, detail=8),
        stone2=_noise_mat("nc_stone2", "#2c2c34", "#40404a", scale=60, rough=0.95, speck="#18181e", bump=1.0, detail=8),
        flag=_noise_mat("nc_flag", "#3a3a40", "#55555c", scale=24, rough=0.9, speck="#222226", bump=1.2, detail=8),
        dark=mat("nc_dark", "#030304", 1.0), floor_dk=_noise_mat("nc_floor_dk", "#08080a", "#121216", scale=40, rough=0.6, bump=0.4),
        wood=_noise_mat("nc_wood", "#3a2a20", "#4e3a2c", scale=200, rough=0.9, bump=0.6),
        bark=_noise_mat("nc_bark", "#1e1a18", "#2e2824", scale=200, rough=0.95, bump=0.8),
        iron=_noise_mat("nc_iron", "#18181c", "#2a2a30", scale=400, rough=0.5, speck="#4a2a1a", bump=0.3),
        banner=LT.fabric_mat("nc_banner", "#6a0e16"), gold=mat("nc_gold", "#8a6a2a", 0.4),
        web=emit_mat("nc_web", "#c8ccd8", 0.15, alpha=0.35), candle=mat("nc_candle", "#d8ccb0", 0.8),
        crow=mat("nc_crow", "#0c0c10", 0.6), red=emit_mat("nc_red", "#ff2a2a", 6.0),
        redeye=emit_mat("nc_redeye", "#ff1a1a", 30.0), moonwin=emit_mat("nc_moonwin", "#9ab8e8", 3.0),
        shade=mat("nc_shade", "#141418", 0.9), shade2=mat("nc_shade2", "#0e0e12", 0.9),
        haze=emit_mat("nc_haze", "#5a0a10", 0.6, alpha=0.06),
        flame=emit_mat("nc_flame", "#ff9a2a", 12.0), flame2=emit_mat("nc_flame2", "#ffd84a", 18.0),
        mortar=mat("nc_mortar", "#1a1a20", 0.95), ivy=mat("nc_ivy", "#14281a", 0.9),
        rune=emit_mat("nc_rune", "#ff3a2a", 8.0), carpet=LT.fabric_mat("nc_carpet", "#4a0a12"),
        lantern_r=emit_mat("nc_lantern_r", "#ff2a1a", 6.0), bone=mat("nc_bone", "#b8b0a0", 0.8),
    )
    B = Batch("nc_main")
    Bf = Batch("nc_far")
    # ---------------- OUTSIDE: the snowy slope up to the gate
    plane("nc_ground", -400, -400, 400, 0.5, 0.0, M["snow"])
    for k in range(60):
        x, y = rng.uniform(-60, 60), rng.uniform(-70, -6)
        if abs(x) < 5:
            continue
        B.sphere((x, y, 0.2), rng.uniform(0.8, 2.6), M["stone" if k % 2 else "snow"], seg=8, rings=5,
                 scale=(1.3, 1.0, 0.6), jitter=rng)
    for k in range(26):                                                       # dead trees, bare and twisted
        x, y = rng.choice((-1, 1)) * rng.uniform(8, 50), rng.uniform(-80, -8)
        h = rng.uniform(8, 16)
        B.cone((x, y, 0), 0.6, 0.15, h, M["bark"], sides=7)
        for j in range(5):
            a = rng.uniform(0, 2 * math.pi)
            z = h * rng.uniform(0.4, 0.9)
            B.cone((x, y, z), 0.18, 0.02, rng.uniform(2, 4), M["bark"], sides=5)
            B.box((x + math.cos(a) * 1.4, y + math.sin(a) * 1.4, z + 1.0), (2.8, 0.14, 0.14), M["bark"],
                  yaw=math.degrees(a))
    for k in range(14):                                                       # broken fence along the path
        for sx in (-1, 1):
            y = -66 + k * 4.6
            if rng.random() < 0.2:
                continue
            post(B, M["wood"], sx * 5.5, y, 0, rng.uniform(1.4, 2.2), 0.14)
            if k % 2:
                B.box((sx * 5.5, y + 2.3, 1.2), (0.12, 4.6, 0.16), M["wood"], yaw=rng.uniform(-6, 6))
            if k % 5 == 2:                                                    # a crow on the post
                B.box((sx * 5.5, y, 2.5), (0.3, 0.6, 0.35), M["crow"])
                B.box((sx * 5.5, y - 0.4, 2.75), (0.25, 0.3, 0.25), M["crow"])
    # the front wall, gate, towers and the keep
    for sx in (-1, 1):
        B.box((sx * 19, 2.0, 15), (30, 4, 30), M["stone"])
        for k in range(8):
            B.box((sx * (6 + k * 3.8), 0.0, 31), (1.8, 1.0, 2.2), M["stone2"])
        B.cone((sx * 34, 2, 0), 7, 6.5, 42, M["stone2"], sides=16)
        B.cone((sx * 34, 2, 42), 8, 0, 16, M["iron"], sides=16)
        for j in range(4):
            B.box((sx * 34, -5.0, 10 + j * 8), (0.8, 0.6, 2.6), M["dark"])
    B.box((0, 2.0, 22), (8, 4, 16), M["stone"])                               # over the gate
    for j in range(9):                                                         # gate arch
        a = math.pi * j / 8
        B.box((-math.cos(a) * 4.0, -0.2, 10 + math.sin(a) * 3), (1.3, 1.4, 1.3), M["stone2"], yaw=0)
    for k in range(7):                                                        # the portcullis, half broken
        B.box((-3 + k, -0.3, 10.5 - (k % 3) * 1.5), (0.18, 0.18, 3.0 + (k % 3)), M["iron"])
    B.box((0, 20, 40), (30, 30, 80), M["stone2"])                             # the keep behind
    B.cone((6, 24, 80), 7, 6, 30, M["stone"], sides=16)
    B.cone((6, 24, 110), 8, 0, 18, M["iron"], sides=16)
    B.box((6, 17.2, 100), (2.4, 0.4, 5), M["red"])                            # the red window, high up
    for (x, z) in ((-8, 50), (0, 50), (8, 50), (-8, 64), (8, 64)):
        B.box((x, 4.8, z), (2.2, 0.4, 4), M["dark"])
    # outside details: mortar lines on the walls, lit torches by the gate, flags, ivy, snow on the battlements,
    # lanterns along the path, gargoyles, a raven-topped sign, lit windows in the keep
    for sx in (-1, 1):
        for j in range(12):
            B.box((sx * 19, -0.05, 2.0 + j * 2.4), (30, 0.1, 0.12), M["mortar"])
        for j in range(14):
            for r_ in range(0, 12, 2):
                B.box((sx * (5 + j * 2.1 + (r_ % 4) * 0.5), -0.06, 1.0 + r_ * 2.4 + 1.2), (0.12, 0.1, 2.4), M["mortar"])
        for k in range(8):                                                        # snow on the battlements
            B.box((sx * (6 + k * 3.8), 0.0, 32.25), (1.9, 1.1, 0.3), M["snow"])
        tx = sx * 5.6                                                             # torches either side of the gate
        B.box((tx, -0.7, 9.0), (0.25, 1.2, 0.25), M["iron"])
        B.cone((tx, -1.3, 9.2), 0.35, 0.5, 0.6, M["iron"], sides=8)
        B.cone((tx, -1.3, 9.8), 0.4, 0.0, 1.2, M["flame"], sides=8)
        B.cone((tx, -1.3, 9.9), 0.22, 0.0, 0.8, M["flame2"], sides=8)
        point((tx, -2.4, 10.2), "#ff8a2a", 900.0, 0.5)
        B.cone((sx * 34, 2, 58), 0.15, 0.15, 7, M["iron"], sides=5)              # flags on the towers
        Bfl = Batch("nc_flag_%d" % sx)
        Bfl.box((sx * 34 + sx * 1.8, 2, 63.5), (3.4, 0.08, 2.0), M["banner"])
        LT.sway("nc_flag_p_%d" % sx, Bfl, (sx * 34, 2, 64), deg=6.0, period=50 + sx * 6, axis=2)
        for k in range(10):                                                       # ivy creeping up the towers
            a2 = rng.uniform(-1.2, 1.2)
            B.sphere((sx * 34 + math.sin(a2) * 7.1, 2 - math.cos(a2) * 7.1, rng.uniform(1, 22)), rng.uniform(0.6, 1.4),
                     M["ivy"], seg=6, rings=4, scale=(1, 0.4, 1.6))
        B.box((sx * 9.0, -0.8, 30.0), (1.4, 1.6, 1.4), M["stone2"])                # gargoyles on the wall top
        B.box((sx * 9.0, -1.8, 30.4), (0.9, 1.0, 0.9), M["stone2"])
        for sz in (-1, 1):
            B.sphere((sx * 9.0 + sz * 0.25, -2.32, 30.55), 0.12, M["red"], seg=5, rings=3)
    for k in range(8):                                                            # lanterns along the path
        for sx in (-1, 1):
            y = -60 + k * 7.5
            post(B, M["iron"], sx * 4.2, y, 0, 3.0, 0.08)
            B.box((sx * 4.2, y, 3.25), (0.45, 0.45, 0.55), M["lantern_r"])
            B.cone((sx * 4.2, y, 3.5), 0.35, 0.0, 0.35, M["iron"], sides=4)
    for (x, z) in ((-8, 50), (0, 50), (8, 50), (-8, 64), (8, 64)):
        B.box((x, 4.7, z - 0.6), (1.6, 0.3, 1.4), M["lantern_r"])                  # faint red light in the keep windows
    for k in range(6):
        B.box((-15 + k * 6, 4.9, 34), (0.8, 0.5, 2.0), M["dark"])                 # arrow slits on the keep
    # inside the hall: lit torches and a long red carpet
    for k in range(28):
        B.box((0, 6 + k * 0.9, 0.04), (3.2, 0.92, 0.04), M["carpet"])
    # ---------------- HALL
    plane("nc_hall_floor", -14, 4, 14, 46, 0.02, M["flag"])
    for sx in (-1, 1):
        B.box((sx * 15, 25, 15), (2, 42, 30), M["stone2"])                    # side walls
        for k in range(4):
            B.box((sx * 13.9, 8 + k * 6, 14), (0.3, 2.4, 5.0), M["moonwin"])  # tall broken windows (moonlight)
        for k in range(5):                                                    # pillars
            y = 8 + k * 5
            B.cone((sx * 8, y, 0), 1.3, 1.1, 18, M["stone"], sides=12)
            B.box((sx * 8, y, 0.5), (3.2, 3.2, 1.0), M["stone2"])
            B.box((sx * 8, y, 17.6), (3.0, 3.0, 0.8), M["stone2"])
            if k % 2 == 0:                                                    # torn banners
                Bb = Batch("nc_banner_%d_%d" % (sx, k))
                Bb.box((sx * 6.6, y, 11), (0.08, 2.2, 7.0), M["banner"])
                Bb.box((sx * 6.6, y, 7.3), (0.09, 1.4, 0.6), M["banner"])
                Bb.box((sx * 6.58, y, 12.5), (0.1, 1.2, 1.2), M["gold"])
                LT.sway("nc_banner_p_%d_%d" % (sx, k), Bb, (sx * 6.6, y, 14.6), deg=3.0, period=90 + k * 7, axis=1)
            post(B, M["iron"], sx * 7.1, y - 0.5, 8.0, 9.6, 0.08)             # cold torch
            B.cone((sx * 7.1, y - 0.5, 9.6), 0.25, 0.4, 0.4, M["iron"], sides=8)
            B.cone((sx * 7.1, y - 0.5, 10.0), 0.28, 0.0, 0.8, M["flame"], sides=7)
        for k in range(10):                                                   # cobwebs in the corners
            B.box((sx * 13.7, 5 + k * 4, 26 + (k % 3)), (0.05, 2.5, 2.5), M["web"])
    B.box((0, 25, 30.5), (30, 44, 1.0), M["stone2"])                           # ceiling
    for k in range(5):                                                        # hanging chains
        x, y = rng.uniform(-5, 5), rng.uniform(8, 28)
        for j in range(12):
            B.box((x, y, 29.6 - j * 0.5), (0.12, 0.3 if j % 2 else 0.12, 0.45), M["iron"])
    cx, cy = 2.0, 16.0                                                        # the fallen chandelier
    B.cone((cx, cy, 0.0), 3.0, 2.6, 0.5, M["iron"], sides=16)
    for j in range(10):
        a = 2 * math.pi * j / 10
        B.cone((cx + math.cos(a) * 2.8, cy + math.sin(a) * 2.8, 0.5), 0.12, 0.12, 0.8, M["candle"], sides=6)
    for k in range(50):                                                       # rubble
        x, y = rng.uniform(-12, 12), rng.uniform(5, 30)
        if abs(x) < 2.5:
            continue
        B.box((x, y, 0.2), (rng.uniform(0.4, 1.4),) * 3, M["stone2" if k % 2 else "stone"], yaw=rng.uniform(0, 90))
    # ---------------- STAIRS up to the landing
    n = 24
    for i in range(n):
        y = 30 + i * (16 / n)
        z = (i + 1) * 12.0 / n
        B.box((0, y + 16 / n / 2, z / 2), (12, 16 / n, z), M["stone" if i % 2 else "stone2"])
    for sx in (-1, 1):
        B.box((sx * 6.6, 38, 12.0 / 2 + 1), (1.2, 16, 12.0 + 2), M["stone2"])  # stair rails
        B.box((sx * 6.6, 49, 12.0 + 4), (1.2, 6, 8), M["stone2"])
    B.box((0, 49, 11.5), (14, 6, 1.0), M["flag"])                              # landing at the top of the stairs
    B.box((0, 52.6, 22), (14, 1.2, 20), M["stone2"])
    for k in range(10):                                                        # the stairwell keeps climbing
        B.box((0, 50 + k * 0.6, 12 + k * 0.6), (6, 0.6, 0.6), M["stone"])
    # ---------------- TOP: the room at the very top of the tower (ground level, x = TX)
    plane("nc_top_floor", TX - 17, -16, TX + 17, 21, 0.02, M["flag"])
    for k in range(40):                                                        # round tower wall
        a = math.pi * (k / 39)
        x, y = TX + math.cos(a) * 16.5, 4 + math.sin(a) * -16.5
        B.box((x, y, 10), (2.8, 2.0, 20), M["stone" if k % 2 else "stone2"], yaw=math.degrees(a) + 90)
        if k % 6 == 3:                                                        # arrow windows of moonlight
            B.box((TX + math.cos(a) * 15.4, 4 + math.sin(a) * -15.4, 8), (0.6, 0.4, 3.0), M["moonwin"],
                  yaw=math.degrees(a) + 90)
    for sx in (-1, 1):
        B.box((TX + sx * 17.5, 12, 10), (2, 18, 20), M["stone2"])
        B.box((TX + sx * 10.5, 20.6, 10), (13, 1.2, 20), M["stone2"])          # the wall round the door
        post(B, M["iron"], TX + sx * 5.4, 18.6, 0, 2.4, 0.1)                  # cold candle stands
        B.cone((TX + sx * 5.4, 18.6, 2.4), 0.2, 0.2, 0.6, M["candle"], sides=6)
        for k in range(6):                                                    # cobwebs, skulls of old crows, rubble
            B.box((TX + sx * 7.4, 4 + k * 2.6, 0.25), (rng.uniform(0.4, 1.2),) * 3, M["stone"], yaw=rng.uniform(0, 90))
            B.box((TX + sx * 7.3, 3 + k * 3, 12 + k), (0.05, 2.4, 2.4), M["web"])
    B.box((TX, 20.6, 17), (10, 1.2, 6), M["stone2"])
    B.box((TX, 2, 20.5), (36, 40, 1.0), M["stone2"])                           # ceiling
    for k in range(4):                                                        # hanging chains
        x, y = TX + rng.uniform(-5, 5), rng.uniform(2, 15)
        for j in range(14):
            B.box((x, y, 20 - j * 0.5), (0.12, 0.3 if j % 2 else 0.12, 0.45), M["iron"])
    for sx in (-1, 1):                                                         # braziers burning by the door
        bx = TX + sx * 7.5
        B.cone((bx, 16.5, 0), 0.5, 0.3, 2.6, M["iron"], sides=10)
        B.cone((bx, 16.5, 2.6), 0.6, 1.2, 0.8, M["iron"], sides=10)
        B.cone((bx, 16.5, 3.3), 0.9, 0.0, 2.0, M["flame"], sides=9)
        B.cone((bx, 16.5, 3.4), 0.5, 0.0, 1.3, M["flame2"], sides=9)
        point((bx, 15.5, 4.5), "#ff7a2a", 600.0, 0.6)
        B.cone((TX + sx * 5.4, 18.6, 3.0), 0.12, 0.0, 0.35, M["flame2"], sides=6)  # the candle stands now lit
        for j in range(5):                                                    # glowing runes up the wall by the door
            B.box((TX + sx * 4.9, 20.0, 1.5 + j * 1.9), (0.7, 0.1, 0.7), M["rune"], yaw=45)
            B.box((TX + sx * 4.9, 20.0, 1.5 + j * 1.9), (0.12, 0.12, 1.1), M["rune"])
        for j in range(10):                                                   # big chains hanging beside the door
            B.box((TX + sx * 9.0, 19.9, 13.0 - j * 0.7), (0.2, 0.35 if j % 2 else 0.15, 0.6), M["iron"])
        for j in range(4):                                                    # old bones and skull-like stones
            B.box((TX + sx * rng.uniform(9, 13), rng.uniform(6, 16), 0.15), (rng.uniform(0.8, 1.4), 0.16, 0.16),
                  M["bone"], yaw=rng.uniform(0, 180))
    for k in range(18):                                                       # carpet up to the red door
        B.box((TX, 2 + k * 1.0, 0.04), (2.6, 1.02, 0.04), M["carpet"])
    for k in range(14):                                                       # candles on the floor in a ring
        a = 2 * math.pi * k / 14
        x, y = TX + math.cos(a) * 9.0, 7 + math.sin(a) * 6.0
        B.cone((x, y, 0), 0.14, 0.14, 0.5 + (k % 3) * 0.2, M["candle"], sides=6)
        B.cone((x, y, 0.5 + (k % 3) * 0.2), 0.08, 0.0, 0.22, M["flame2"], sides=5)
    # ---------------- DARK room behind the door
    plane("nc_dark_floor", TX - 60, 21.2, TX + 60, 180, 0.01, M["floor_dk"])
    for sx in (-1, 1):
        B.box((TX + sx * 62, 100, 20), (2, 160, 40), M["dark"])
    B.box((TX, 100, 40.5), (126, 160, 1), M["dark"])
    eyes = VARIANT == "eyes"
    for r_ in range(12):                                                      # endless rows of silhouette Milos
        for c in range(-9 + (r_ % 2), 10, 2):
            x, y = TX + c * 2.6 + rng.uniform(-0.4, 0.4), 52 + r_ * 4.0 + rng.uniform(-0.6, 0.6)
            noob(Bf, M, x, y, TOP, 180.0 if eyes else 0.0, eyes)
    for k in range(5):
        B.box((TX, 34 + k * 18, 8), (120, 0.2, 16), M["haze"])
    for k in range(16):                                                       # red lanterns hanging in the dark
        x, y = TX + rng.uniform(-40, 40), rng.uniform(30, 120)
        B.box((x, y, 30 - (k % 4) * 3), (0.03, 0.03, 20), M["iron"])
        B.box((x, y, 18 - (k % 4) * 3), (0.7, 0.7, 1.0), M["lantern_r"])
    for k in range(10):                                                       # huge pillars fading back
        for sx in (-1, 1):
            B.cone((TX + sx * 30, 40 + k * 13, 0), 2.2, 2.0, 40, M["shade"], sides=10)
    B.build()
    Bf.build(shadows=False)
    S.ground_fog("nc_fog", lk, "#2a3448", strength=1.3, layers=((0.4, 0.24, 0.05), (1.6, 0.16, 0.04), (3.5, 0.1, 0.03)))
    for (x, y, z, c, e) in ((0, -2, 6, "#ff3a2a", 500), (TX, 17, 4, "#ff3a2a", 700), (TX, 6, 14, "#6a8ac8", 700), (0, 20, 12, "#6a8ac8", 900),
                            (-10, 14, 14, "#5a7ab8", 600), (10, 22, 14, "#5a7ab8", 600), (TX, 70, 10, "#ff2a2a", 2500), (TX, 40, 6, "#ff2a2a", 800)):
        point((x, y, z), c, e, 1.0)
    for ob in bpy.data.objects:
        if ob.type == "LIGHT" and ob.data.type == "POINT":
            ob.data.use_shadow = False
