"""quiet_street: the Listener's town (2026-12-24, saved set; metadata in quiet_street.json). The REALISTIC texture
experiment: wood siding, shingled roofs, real lawns, leafy trees, soft light and strong background blur
(looks real_night / real_dusk / real_dawn / real_day). The clean cartoony sets are untouched.

Layout (camera from +y): a sidewalk along x at y -1..4 where people walk (actors around the origin), the street in
front (y 6..26), front lawns, picket fences and mailboxes behind the sidewalk, and a row of houses facing the
street (front walls at y -16). Milo's house is the middle one (x 0); old Mrs. Bell's porch house is at x 38.
Houses across the street (y 44) face back for reverse shots. Streetlights along the curb, leafy trees between the
houses, pines and hills beyond. At night: glowing windows, warm streetlight pools and low fog.
"""
import math

import bpy

import sets as S
from sets import Batch, mat, emit_mat, _noise_mat, plane, hexcol, point

HOUSE_Y = -16.0          # front wall of the main row
ACROSS_Y = 44.0          # front wall of the row across the street


# ------------------------------------------------------------------ realistic procedural materials

def _coords(nt):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    return tc.outputs["Object"]


def siding_mat(name, c_board, c_shadow, board=0.9):
    """Horizontal wooden lap siding: board bands (wave texture along z), a dark line under each board, paint wear."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.78
    co = _coords(nt)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    wv.bands_direction = "Z"
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = 1.0 / board * 0.16
    wv.inputs["Distortion"].default_value = 0.0
    nt.links.new(co, wv.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.0
    rp.color_ramp.elements[0].color = hexcol(c_shadow)
    rp.color_ramp.elements[1].position = 0.12
    rp.color_ramp.elements[1].color = hexcol(c_board)
    nt.links.new(wv.outputs["Fac"], rp.inputs[0])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    nz.inputs["Detail"].default_value = 8.0
    nt.links.new(co, nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.22
    nt.links.new(rp.outputs[0], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.5
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def shingle_mat(name, c1, c2, gap="#1d1b1d"):
    """Asphalt roof shingles: staggered tabs (brick texture), per-tab colour variation and grit."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.92
    co = _coords(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co, sep.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    nt.links.new(sep.outputs["Y"], add.inputs[0])
    nt.links.new(sep.outputs["Z"], add.inputs[1])
    nt.links.new(add.outputs[0], comb.inputs["Y"])
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = hexcol(c1)
    br.inputs["Color2"].default_value = hexcol(c2)
    br.inputs["Mortar"].default_value = hexcol(gap)
    br.inputs["Scale"].default_value = 0.55
    br.inputs["Mortar Size"].default_value = 0.025
    br.inputs["Brick Width"].default_value = 1.6
    br.inputs["Row Height"].default_value = 0.55
    br.offset = 0.5
    nt.links.new(comb.outputs[0], br.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 18.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(co, nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs[0].default_value = 0.35
    nt.links.new(br.outputs["Color"], mix.inputs[6])
    nt.links.new(nz.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.6
    bp.inputs["Distance"].default_value = 0.06
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def wood_mat(name, c1, c2, scale=1.4, rough=0.6):
    """Wood grain (stretched noise rings along x+y) for porches, fences, doors, trunks."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    co = _coords(nt)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * 0.25, scale * 0.25, scale * 3.0)
    nt.links.new(co, mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.inputs["Scale"].default_value = 2.0
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 4.0
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = hexcol(c1)
    rp.color_ramp.elements[1].color = hexcol(c2)
    nt.links.new(wv.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.3
    bp.inputs["Distance"].default_value = 0.03
    nt.links.new(wv.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def glass_mat(name, glow, night):
    """Window glass: dark reflective by day; warm lamplight inside at night (curtain-shaded noise)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Base Color"].default_value = hexcol("#1d2833")
    if night and glow:
        co = _coords(nt)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.2
        nt.links.new(co, nz.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].color = hexcol("#ff9a3c")
        rp.color_ramp.elements[1].color = hexcol("#ffd890")
        nt.links.new(nz.outputs["Fac"], rp.inputs[0])
        nt.links.new(rp.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 2.2
    return m


# ------------------------------------------------------------------ pieces

def house(B, M, x, y0, face, w, d, h, siding, roof, trim, porch=False, glow=True, chimney=True, door_col=None):
    """A two-storey clapboard house. Front wall at y0; face = +1 (front looks toward +y) or -1."""
    yc = y0 - face * d / 2
    B[siding].box((x, yc, h / 2), (w, d, h), siding)
    B[trim].box((x, y0 + face * 0.05, 0.45), (w + 0.3, 0.4, 0.9), M["found"])                  # foundation
    pitch = math.radians(34)
    rise = d / 2 * math.tan(pitch)
    slab = d / 2 / math.cos(pitch) + 1.2
    for side in (-1, 1):                                                                         # roof (ridge along x)
        r = S.box("roof", (x, yc + side * (d / 4 + 0.3), h + rise / 2 + 0.3), (w + 2.0, slab, 0.5), roof, bevel=0)
        r.rotation_euler[0] = -side * pitch
    for xx in (x - w / 2 - 0.01, x + w / 2 + 0.01):                                              # gable ends
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(xx, yc - d / 2, h), (xx, yc + d / 2, h), (xx, yc, h + rise)], [], [(0, 1, 2)])
        me.materials.append(siding)
        S._link(bpy.data.objects.new("gable", me))
    T = B[trim]
    fy = y0 + face * 0.2
    for cx in (x - w / 2, x + w / 2):                                                             # corner boards
        T.box((cx, fy, h / 2), (0.6, 0.45, h), trim)
    T.box((x, fy, h - 0.3), (w + 0.6, 0.5, 0.6), trim)                                           # fascia
    T.box((x, fy + face * 0.15, h + 0.05), (w + 2.0, 0.5, 0.35), M["gutter"])                    # gutter
    # windows: 2 up, 2 down (beside the door), with trim, sill, mullions and shutters
    for (wx, wz) in ((-w * 0.3, 8.6), (w * 0.3, 8.6), (-w * 0.3, 3.6), (w * 0.3, 3.6)):
        cx = x + wx
        lit = glow and ((int(abs(x)) + int(wx) + int(wz)) % 3 != 0)
        T.box((cx, fy, wz), (3.6, 0.35, 4.2), trim)
        B["glass_on" if lit else "glass_off"].box((cx, fy + face * 0.12, wz), (3.0, 0.3, 3.6),
                                                  M["glass_on"] if lit else M["glass_off"])
        T.box((cx, fy + face * 0.22, wz), (0.18, 0.2, 3.6), trim)
        T.box((cx, fy + face * 0.22, wz), (3.0, 0.2, 0.18), trim)
        T.box((cx, fy + face * 0.3, wz - 2.2), (4.2, 0.7, 0.3), trim)                             # sill
        for sx in (-1, 1):
            B["shutter"].box((cx + sx * 2.5, fy + face * 0.1, wz), (1.3, 0.25, 4.2), M["shutter"])
            for k in range(6):
                B["shutter"].box((cx + sx * 2.5, fy + face * 0.25, wz - 1.7 + k * 0.68), (1.1, 0.12, 0.14),
                                 M["shutter_dk"])
    # front door with frame, knob, step light
    T.box((x, fy, 3.4), (3.8, 0.4, 7.0), trim)
    B["door"].box((x, fy + face * 0.12, 3.2), (3.0, 0.35, 6.4), door_col or M["door"])
    for k in range(2):
        for j in range(2):
            B["door"].box((x - 0.65 + j * 1.3, fy + face * 0.32, 1.8 + k * 2.8), (1.0, 0.08, 2.2), M["door_dk"])
    B["brass"].box((x + 1.0, fy + face * 0.4, 3.0), (0.25, 0.25, 0.25), M["brass"])
    # porch (deck, posts, rail, roof) or simple stoop
    if porch:
        pd = 6.0
        py = y0 + face * pd / 2
        low = abs(x - 38.0) < 1.0                    # Mrs. Bell's porch: low, so she can stand in her doorway
        B["deck"].box((x, py, 0.15 if low else 1.0), (w * 0.8, pd, 0.3 if low else 0.4), M["deck"])
        for k in range(0 if low else 3):
            B["deck"].box((x, y0 + face * (pd + 0.6 + k * 0.9), 0.75 - k * 0.3), (5.0, 0.9, 0.3 + (2 - k) * 0.3),
                          M["deck"])
        for px in (-w * 0.38, -3.2, 3.2, w * 0.38):
            T.box((x + px, y0 + face * (pd - 0.4), 4.6), (0.6, 0.6, 7.2), trim)
        for sgn in (-1, 1):
            a0, a1 = 3.2, w * 0.38
            T.box((x + sgn * (a0 + a1) / 2, y0 + face * (pd - 0.4), 3.4), (a1 - a0, 0.3, 0.3), trim)
            for k in range(int((a1 - a0) / 0.8)):
                T.box((x + sgn * (a0 + 0.4 + k * 0.8), y0 + face * (pd - 0.4), 2.3), (0.2, 0.2, 2.2), trim)
        r = S.box("porch_roof", (x, py + face * 0.3, 8.6), (w * 0.86, pd + 1.2, 0.4), roof, bevel=0)
        r.rotation_euler[0] = face * math.radians(-12)
    else:
        for k in range(2):
            B["found"].box((x, y0 + face * (0.8 + k * 0.9), 0.6 - k * 0.3), (4.6, 0.9, 1.2 - k * 0.6), M["found"])
    if chimney:
        B["brick"].box((x + w * 0.32, yc - face * d * 0.15, h + rise * 0.7), (2.4, 2.4, rise * 1.2 + 3), M["brick"])
        B["brick"].box((x + w * 0.32, yc - face * d * 0.15, h + rise * 1.35 + 1.6), (2.8, 2.8, 0.5), M["found"])


def tree(B, M, rng, x, y, s=1.0):
    """A leafy deciduous tree: bark trunk, a few branches, a crown of overlapping leaf clumps (noise-textured)."""
    th = 9.0 * s
    B["bark"].cone((x, y, 0), 0.9 * s, 0.55 * s, th, M["bark"], sides=9)
    for k in range(4):
        a = rng.uniform(0, 2 * math.pi)
        bx, by = x + math.cos(a) * 2.4 * s, y + math.sin(a) * 2.4 * s
        B["bark"].box(((x + bx) / 2, (y + by) / 2, th * 0.8 + k * 0.6), (2.8 * s, 0.4 * s, 0.4 * s), M["bark"],
                      yaw=math.degrees(a))
    for k in range(int(30 * s)):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0, 4.6 * s)
        cz = th + rng.uniform(0.5, 7.5) * s - r * 0.35
        sz = rng.uniform(2.4, 3.8) * s
        cx, cy = x + math.cos(a) * r, y + math.sin(a) * r
        leaf = M["leaf%d" % rng.randrange(3)]
        B["leaf"].sphere((cx, cy, cz), sz * 0.7, leaf, scale=(1.0, 1.0, 0.8), jitter=rng)


def bush(B, M, rng, x, y, s=1.0):
    for k in range(5):
        dx, dy = rng.uniform(-1.4, 1.4) * s, rng.uniform(-0.8, 0.8) * s
        sz = rng.uniform(1.6, 2.4) * s
        B["leaf"].sphere((x + dx, y + dy, sz * 0.4), sz * 0.6, M["leaf%d" % rng.randrange(3)], seg=8, rings=5,
                         jitter=rng)
    if rng.random() < 0.5:
        for k in range(4):
            B["flower"].box((x + rng.uniform(-1.5, 1.5) * s, y + rng.uniform(0.3, 1.0) * s, rng.uniform(1.0, 1.8) * s),
                            (0.35, 0.35, 0.35), M[rng.choice(("fl_w", "fl_p", "fl_y"))])


def streetlight(B, M, x, y, face, night, lights):
    B["iron"].cone((x, y, 0), 0.45, 0.25, 0.8, M["iron"], sides=10)
    B["iron"].cone((x, y, 0.8), 0.2, 0.16, 12.0, M["iron"], sides=10)
    B["iron"].box((x, y + face * 1.3, 12.6), (0.28, 2.8, 0.28), M["iron"])
    B["iron"].cone((x, y + face * 2.6, 11.7), 0.95, 0.35, 0.9, M["iron"], sides=10)
    B["lamp"].box((x, y + face * 2.6, 11.55), (1.2, 1.2, 0.3), M["lamp_on"] if night else M["lamp_off"])
    if night:
        lights.append(point((x, y + face * 2.6, 10.8), "#ffc27a", 2600.0, 0.8))


def picket_fence(B, M, x0, x1, y, gap=None):
    n = int((x1 - x0) / 0.9)
    for k in range(n + 1):
        px = x0 + k * 0.9
        if gap and gap[0] < px < gap[1]:
            continue
        B["fence"].box((px, y, 1.4), (0.4, 0.22, 2.8), M["fence"])
        B["fence"].cone((px, y, 2.8), 0.28, 0.0, 0.45, M["fence"], sides=4, rot=math.pi / 4)
    for z in (0.9, 2.2):
        segs = [(x0, x1)] if not gap else [(x0, gap[0]), (gap[1], x1)]
        for a, b in segs:
            if b - a > 0.5:
                B["fence"].box(((a + b) / 2, y - 0.2, z), (b - a, 0.18, 0.3), M["fence"])


def mailbox(B, M, x, y):
    B["fence"].box((x, y, 1.6), (0.35, 0.35, 3.2), M["deck"])
    B["iron"].box((x, y + 0.2, 3.5), (0.9, 1.6, 0.9), M["mailbox"])
    B["iron"].box((x + 0.5, y + 0.4, 3.9), (0.08, 0.3, 0.7), M["flag"])


# ------------------------------------------------------------------ the set

def build(rng, lk):
    night = bool(lk.get("night")) or lk.get("name") in ("night", "real_night")
    dusk = "dusk" in str(lk.get("name", ""))
    M = dict(
        found=_noise_mat("qs_found", "#8d8a86", "#a9a6a1", scale=220, rough=0.95, bump=0.6, detail=8),
        gutter=mat("qs_gutter", "#e9e6e0", 0.5),
        glass_on=glass_mat("qs_glass_on", True, night), glass_off=glass_mat("qs_glass_off", False, night),
        shutter=mat("qs_shutter", "#2f4a5e", 0.6), shutter_dk=mat("qs_shutter_dk", "#22384a", 0.6),
        door=wood_mat("qs_door", "#5e2a1c", "#7a3a26", rough=0.45), door_dk=mat("qs_door_dk", "#4a2016", 0.5),
        door2=wood_mat("qs_door2", "#1f3d2c", "#2d5640", rough=0.45),
        brass=mat("qs_brass", "#c9a24a", 0.25), deck=wood_mat("qs_deck", "#7a5638", "#9a7048", rough=0.75),
        brick=S._brick_mat("qs_brick", "#8a4a3c", "#7a3f33", "#bdb2aa", scale=2.4),
        bark=wood_mat("qs_bark", "#3a2b22", "#5a4535", scale=3.0, rough=0.95),
        leaf0=_noise_mat("qs_leaf0", "#2c5a24", "#4f8a34", scale=260, rough=0.8, speck="#1d3a18", bump=0.9, detail=8),
        leaf1=_noise_mat("qs_leaf1", "#3a6a2a", "#6aa242", scale=260, rough=0.8, speck="#24461c", bump=0.9, detail=8),
        leaf2=_noise_mat("qs_leaf2", "#2a4f2a", "#4f7e3c", scale=260, rough=0.8, speck="#18331a", bump=0.9, detail=8),
        fl_w=mat("qs_fl_w", "#f4f1ea", 0.6), fl_p=mat("qs_fl_p", "#d77aa6", 0.6), fl_y=mat("qs_fl_y", "#f2c94c", 0.6),
        iron=mat("qs_iron", "#22252b", 0.4),
        lamp_on=emit_mat("qs_lamp_on", "#ffd79a", 12.0), lamp_off=mat("qs_lamp_off", "#e8e4d8", 0.3),
        fence=mat("qs_fence", "#ecebe6", 0.7), mailbox=mat("qs_mailbox", "#3a3f46", 0.35), flag=mat("qs_flag", "#c8352b", 0.5),
        mulch=_noise_mat("qs_mulch", "#3e2a1e", "#5e3f2a", scale=300, rough=0.98, bump=0.8, detail=8),
    )
    sid = [siding_mat("qs_sid_a", "#d9d2c3", "#8f887a"), siding_mat("qs_sid_b", "#9bb0bf", "#5f6f7c"),
           siding_mat("qs_sid_c", "#c9b48e", "#86744f"), siding_mat("qs_sid_d", "#b9c4ad", "#79846c"),
           siding_mat("qs_sid_e", "#e8e2d6", "#9a9284")]
    roofs = [shingle_mat("qs_roof_a", "#3b3a3f", "#4a484d"), shingle_mat("qs_roof_b", "#4a3530", "#5a413a"),
             shingle_mat("qs_roof_c", "#2f3538", "#3c4347")]
    trim = mat("qs_trim", "#f1efe9", 0.55)
    keys = ("found", "glass_on", "glass_off", "shutter", "door", "brass", "deck", "brick", "bark", "leaf", "flower",
            "iron", "lamp", "fence", "mulch", "ground")
    B = {k: Batch("qs_" + k) for k in keys}
    for m in sid + [trim]:
        B[m] = Batch("qs_walls")
    # ---- ground: lawns everywhere, sidewalks, curbs, the street
    lawn = S.grass_mat("qs_lawn")
    plane("qs_lawn", -700, -700, 700, 700, 0.0, lawn)
    walk = S.concrete_mat("qs_walk", "#c2bfba")
    G = Batch("qs_ground")
    G.box((0, 1.5, 0.08), (700, 5.0, 0.16), walk)                                       # sidewalk (people walk here)
    for k in range(-60, 61):
        G.box((k * 5.0, 1.5, 0.17), (0.12, 5.0, 0.02), M["found"])                         # slab joints
    G.box((0, 4.6, 0.22), (700, 0.6, 0.44), M["found"])                                  # curb
    G.box((0, 16.0, 0.03), (700, 22.0, 0.06), S.asphalt_mat("qs_asphalt"))               # street
    G.box((0, 16.0, 0.07), (700, 0.25, 0.02), mat("qs_yline", "#e6b838", 0.6))
    for k in range(-40, 41):
        G.box((k * 8.0, 16.4, 0.07), (4.0, 0.25, 0.02), mat("qs_yline", "#e6b838", 0.6))
    G.box((0, 27.4, 0.22), (700, 0.6, 0.44), M["found"])
    G.box((0, 30.5, 0.08), (700, 5.0, 0.16), walk)                                       # far sidewalk
    for k in range(-5, 6):                                                               # front walks to each door
        x = k * 38.0
        G.box((x, -8.0, 0.09), (3.4, 14.0, 0.18), walk)
        G.box((x, 38.0, 0.09), (3.4, 10.0, 0.18), walk)
    G.build()
    # ---- the row of houses behind the sidewalk (Milo x 0, Mrs. Bell x 38) and across the street
    lights = []
    for k in range(-5, 6):
        x = k * 38.0
        porch = k in (1, -2, 3)
        house(B, M, x, HOUSE_Y, 1, 26.0, 20.0, 12.5, sid[(k + 5) % 5], roofs[(k + 6) % 3], trim, porch=porch,
              glow=night, door_col=M["door2"] if k == 1 else None)
        house(B, M, x + 19.0, ACROSS_Y, -1, 26.0, 20.0, 12.5, sid[(k + 7) % 5], roofs[(k + 4) % 3], trim,
              porch=(k % 2 == 0), glow=night)
        mailbox(B, M, x + 3.4, -1.6)
        picket_fence(B, M, x - 17.5, x + 17.5, -2.4, gap=(x - 2.2, x + 2.2))
        B["mulch"].box((x - 8.5, HOUSE_Y + 1.8, 0.06), (8.0, 3.0, 0.12), M["mulch"])
        B["mulch"].box((x + 8.5, HOUSE_Y + 1.8, 0.06), (8.0, 3.0, 0.12), M["mulch"])
        for bx in (-10.0, -7.0, 7.0, 10.0):
            bush(B, M, rng, x + bx, HOUSE_Y + 1.8, 0.9)
        tree(B, M, rng, x + 19.0, -9.0, rng.uniform(1.0, 1.3))
        tree(B, M, rng, x, 36.5, rng.uniform(0.9, 1.2))
        streetlight(B, M, x + 12.0, 4.9, 1, night, lights)
        streetlight(B, M, x - 7.0, 27.2, -1, night, lights)
    # Mrs. Bell's porch: a rocking chair and a hanging plant
    B["deck"].box((38 - 6, HOUSE_Y + 3.0, 2.8), (1.6, 1.6, 0.25), M["deck"])
    B["deck"].box((38 - 6, HOUSE_Y + 2.3, 4.0), (1.6, 0.25, 2.4), M["deck"])
    B["leaf"].box((38 + 7, HOUSE_Y + 4.6, 6.2), (1.4, 1.4, 1.2), M["leaf1"])
    # ---- far: back yards, pines, hills (so the background is never empty)
    for i in range(160):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(80, 300)
        x, y = math.cos(a) * r, math.sin(a) * r * 0.8 - 20
        if -40 < y < 70 and abs(x) < 230:
            continue
        s = rng.uniform(1.6, 2.6)
        B["leaf"].cone((x, y, 0), 3.6 * s, 0.0, 15 * s, M["leaf2"], sides=8)
        B["bark"].cone((x, y, 0), 0.5 * s, 0.4 * s, 2.5 * s, M["bark"], sides=6)
    for k in range(-5, 6):
        tree(B, M, rng, k * 38.0 + 8, -52.0, rng.uniform(1.2, 1.6))
        tree(B, M, rng, k * 38.0 - 9, 80.0, rng.uniform(1.2, 1.6))
    hill = _noise_mat("qs_hill", "#2c4a2a", "#3e6236", scale=40, rough=0.95, bump=0.3)
    H = Batch("qs_hills")
    for i in range(12):                                   # soft rolling hills (squashed lumpy domes, no pyramids)
        for yy in (-340, 380):
            H.sphere((-440 + i * 80, yy + (i % 2) * 30, -10), 70 + (i % 3) * 12, hill, seg=16, rings=8,
                     scale=(1.4, 1.0, 0.45 + 0.1 * (i % 2)), jitter=rng)
    H.build(shadows=False)
    # ---- the green corner at x 240 (the last shot): a thick grove of leafy trees and hedges on a big lawn, so a
    # close-up there has nothing but soft green behind it. Stand people around (240, 4) facing +y.
    gx = 240.0
    for k in range(26):
        tree(B, M, rng, gx + rng.uniform(-30, 30), rng.uniform(-14, -40), rng.uniform(1.0, 1.6))
    for k in range(30):
        bush(B, M, rng, gx + rng.uniform(-26, 26), rng.uniform(-6, -12), rng.uniform(1.2, 1.8))
    for k in range(14):
        B["leaf"].sphere((gx - 26 + k * 4.0, -9.0, 2.0), 2.8, M["leaf%d" % (k % 3)], scale=(1.3, 1.0, 1.0), jitter=rng)
    for k, b in B.items():
        b.build(shadows=k not in ("leaf",) or True)
    # ---- light: moon fill and fog at night, soft warm bounce at dusk/dawn
    if night:
        S.ground_fog("qs_fog", lk, "#5a6b86", strength=1.3,
                     layers=((0.4, 0.28, 0.05), (1.4, 0.22, 0.04), (3.0, 0.16, 0.03), (6.0, 0.1, 0.025)))
        point((0, 14, 26), "#9fb4ff", 1800.0, 6.0)
    elif dusk:
        S.ground_fog("qs_fog", lk, "#c79aa6", strength=0.6, layers=((0.5, 0.16, 0.05), (2.0, 0.1, 0.035)))
