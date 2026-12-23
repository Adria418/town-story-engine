"""vane_room: Milo's little medieval cottage room at night (saved set; metadata in vane_room.json).

A big plain plaster back wall (y -8) for shadows to play on, a heavy plank door with an iron bolt on the left of it,
a small moonlit window on the left wall, a straw bed and a chest on screen-right, a stool and a little table.
Lit only by moonlight and whatever lantern someone carries. Indoor: every wall and the ceiling are cutaways.
"""
import math

import sets_school as K
from sets import Batch, mat, emit_mat, _noise_mat, plane, cutaway


def build(rng, lk):
    X0, X1, Y0, Y1, H = -15.0, 15.0, -8.0, 14.0, 16.0
    planks = _noise_mat("vr_planks", "#5a3a22", "#4a2f1b", scale=6.0, rough=0.8, bump=0.15, detail=2)
    plane("vr_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, planks)
    stone = _noise_mat("vr_stone", "#7d756b", "#958c80", scale=5.0, rough=0.9, bump=0.3)
    plaster = mat("vr_plaster", "#e9dcc2", 0.95)
    beam = mat("vr_beam", "#3a2617", 0.75)
    iron = mat("vr_iron", "#1d1d22", 0.5)
    door_wood = mat("vr_door", "#6b4426", 0.8)
    moon = emit_mat("vr_moon", "#9fb8ff", 1.8)

    def wall_group(name, center, size, p, n, extra=None, beams=True):
        B = Batch(name)
        cx, cy = center
        B.box((cx, cy, 1.25), (size[0], size[1], 2.5), stone)                         # stone footing
        B.box((cx, cy, 2.5 + (H - 2.5) / 2), (size[0], size[1], H - 2.5), plaster)
        if extra:
            extra(B)
        cutaway(B.build(), p, n)

    def back(B):
        fy = Y0 + 0.3
        for x in (-14.0, 14.0):                                                          # beams at the corners only:
            B.box((x, fy, H / 2), (0.6, 0.3, H), beam)                                   # the middle stays plain
        B.box((0, fy, H - 0.4), (X1 - X0, 0.3, 0.6), beam)
        # the door (left part of the back wall), with its iron bands and the bolt
        dx = -10.0
        B.box((dx, Y0 + 0.2, 3.4), (4.4, 0.4, 6.8), beam)                               # frame
        B.box((dx, Y0 + 0.5, 3.2), (3.6, 0.3, 6.4), door_wood)
        for z in (1.3, 3.2, 5.2):
            B.box((dx, Y0 + 0.7, z), (3.6, 0.1, 0.3), iron)
        B.box((dx + 1.2, Y0 + 0.75, 3.4), (0.3, 0.2, 0.3), iron)                        # handle ring
        B.box((dx + 2.1, Y0 + 0.75, 3.9), (2.4, 0.25, 0.3), iron)                       # the bolt across the frame
        B.box((dx + 3.0, Y0 + 0.75, 3.9), (0.35, 0.35, 0.6), iron)                      # bolt keeper

    def left(B):                                                                         # small moonlit window
        fx = X0 + 0.3
        B.box((fx, -1.0, 6.8), (0.3, 3.4, 3.4), beam)
        B.box((fx + 0.12, -1.0, 6.8), (0.1, 2.8, 2.8), moon)
        B.box((fx + 0.25, -1.0, 6.8), (0.1, 0.2, 2.8), iron)
        B.box((fx + 0.25, -1.0, 6.8), (0.1, 2.8, 0.2), iron)
        for y in (-6.0, 4.0, 10.0):
            B.box((fx, y, H / 2), (0.3, 0.6, H), beam)

    wall_group("vr_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("vr_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("vr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0, 0, 0), (1, 0, 0), left)
    wall_group("vr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))

    F = Batch("vr_furniture")
    straw = _noise_mat("vr_straw", "#d9b45a", "#c79c3e", scale=12.0, rough=0.95, bump=0.2)
    blanket = mat("vr_blanket", "#7a2e2e", 0.85)
    # straw bed on screen-right, along the right wall (head toward the back)
    F.box((12.0, -1.5, 0.6), (4.6, 8.4, 1.2), beam)                                     # frame
    for x in (10.0, 14.0):
        for y in (-5.5, 2.5):
            F.box((x, y, 0.35), (0.5, 0.5, 0.7), beam)
    F.box((12.0, -1.5, 1.45), (4.2, 8.0, 0.5), straw)
    F.box((12.0, 0.4, 1.78), (4.3, 4.2, 0.2), blanket)
    F.box((12.0, -4.6, 1.9), (2.6, 1.4, 0.45), mat("vr_pillow", "#efe4cf", 0.9))
    F.box((12.0, -5.9, 2.4), (4.6, 0.4, 3.2), beam)                                     # headboard
    # wooden chest at the foot of the bed
    F.box((12.0, 4.6, 1.0), (3.4, 1.8, 2.0), door_wood)
    F.box((12.0, 4.6, 2.05), (3.5, 1.9, 0.15), iron)
    # little table with a jug and a bowl, and a stool, by the back wall on the right
    F.box((6.5, -5.8, 2.4), (4.0, 2.4, 0.3), beam)
    for x in (4.8, 8.2):
        for y in (-6.7, -4.9):
            F.box((x, y, 1.12), (0.3, 0.3, 2.25), beam)
    F.cone((5.6, -5.8, 2.55), 0.5, 0.35, 1.0, mat("vr_jug", "#9a5b34", 0.6), sides=10)
    F.cone((7.4, -5.8, 2.55), 0.6, 0.7, 0.35, mat("vr_bowl", "#b08d57", 0.6), sides=12)
    F.box((6.5, -3.2, 0.9), (1.4, 1.4, 0.25), beam)
    for lx in (-0.5, 0.5):
        for ly in (-0.5, 0.5):
            F.box((6.5 + lx, -3.2 + ly, 0.4), (0.2, 0.2, 0.8), beam)
    # a rug and a hook with a cloak by the door
    F.box((-1.0, 2.0, 0.03), (8.0, 5.0, 0.04), mat("vr_rug", "#3e5a7a", 0.95))
    F.box((-13.0, -7.3, 6.0), (0.4, 0.6, 0.3), iron)
    F.box((-13.0, -7.1, 4.6), (1.4, 0.3, 2.6), mat("vr_cloak", "#4b3a5e", 0.9))
    F.build()

    C = Batch("vr_ceiling")
    C.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), emit_mat("vr_ceil", "#4a3628", 0.5))
    for y in (-4.0, 2.0, 8.0):
        C.box((0, y, H - 0.4), (X1 - X0, 0.6, 0.6), beam)
    cutaway(C.build(shadows=False), (0, 0, H), (0, 0, -1))
    # moonlight from the window, and a faint cool fill so the room reads at night
    K.area_light((X0 + 1.0, -1.0, 6.8), (3.0, 3.0), 260.0, "#9fb8ff", shadow=True, rot=(0, math.radians(90), 0))
    K.area_light((0, 2.0, H - 0.5), (16.0, 12.0), 420.0, "#7f8fd0", shadow=False, square=True)
    K.area_light((0, 6.0, 7.0), (14.0, 6.0), 380.0, "#ffcf9a", shadow=False, rot=(math.radians(-90), 0, 0))  # warm wash on the wall
