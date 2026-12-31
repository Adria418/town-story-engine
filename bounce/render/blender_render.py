"""Blender side of the bounce engine: renders a baked scene (JSON from core/anim.py Scene.bake) to PNG frames.

    blender -b --python bounce/render/blender_render.py -- <bake.json> <outdir> [--res 540x960] [--samples 16]
            [--frames a-b] [--blur 0.5] [--dof 0] [--quality auto|preview|final] [--look day|night|interior]

Uses the project's R6 avatars (assets/avatars/<name>, real Roblox meshes) through blender/rbx_import.py.
EEVEE, Standard view transform, Roblox "Future"-like look (render/sets.py LOOKS): sun with a 2 deg penumbra,
blue-violet ambient, compositor bloom + saturation/contrast grade, distance haze, auto depth of field.

--dof   0 (default) = automatic from the look: background blur by shot size (framed height at the camera
          target): wides sharp, mediums ~3 px, close-ups ~6 px by day; night 5/8.5/11 px (at 540 wide).
        >0 = fixed physical f-stop (old behaviour), <0 = off.
--quality  preview (fast, ~0.2 s/frame at 540x960) | final (more shadow rays, raytraced GI, AO). auto = final
          when the width is >= 1080 or --samples >= 32.
--look  override the set's look. bake.json may also carry "look": "<name>" or {key: value} overrides.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
BOUNCE = os.path.dirname(HERE)
ROOT = os.path.dirname(BOUNCE)
sys.path.insert(0, os.path.join(ROOT, "blender"))
sys.path.insert(0, HERE)
import rbx_import  # noqa: E402
import sets as bsets  # noqa: E402  (bounce/render/sets.py)

argv = sys.argv[sys.argv.index("--") + 1:]
bake_path, outdir = os.path.abspath(argv[0]), os.path.abspath(argv[1])


def opt(name, default):
    return argv[argv.index(name) + 1] if name in argv else default


RES = [int(v) for v in opt("--res", "540x960").split("x")]
SAMPLES = int(opt("--samples", 16))
BLUR = float(opt("--blur", 0.5))
DOF = float(opt("--dof", 0))          # 0 = auto from the look, >0 fixed f-stop, <0 off
FR = opt("--frames", None)
QUALITY = opt("--quality", "auto")
if QUALITY == "auto":
    QUALITY = "final" if (RES[0] >= 1080 or SAMPLES >= 32) else "preview"
FACES = os.path.join(ROOT, "assets", "generated", "faces")

data = json.load(open(bake_path))
frames = data["frames"]
# per-joint euler order (limbs "XZY" = Roblox CFrame.Angles(raise, twist, swing)); old bakes: all "XYZ"
JOINT_ORDER = data.get("joint_order", {})
SET_NAME = data.get("set", "baseplate")
LOOK = bsets.look_for(SET_NAME, opt("--look", None) or data.get("look"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
scene.render.fps = data["fps"]
scene.frame_start, scene.frame_end = 1, len(frames)
if FR:
    FR, _, step = FR.partition(":")                  # "a-b:step" renders every step-th frame (quick checks)
    a, b = FR.split("-")
    scene.frame_start, scene.frame_end = int(a), int(b)
    if step:
        scene.frame_step = int(step)
ee = scene.eevee
ee.taa_render_samples = SAMPLES
final = QUALITY == "final"
for attr, val in (("use_shadows", True), ("use_raytracing", final), ("shadow_ray_count", 3 if final else 1),
                  ("shadow_step_count", 12 if final else 6), ("use_fast_gi", True),
                  ("fast_gi_distance", 6.0), ("shadow_resolution_scale", 1.0),
                  ("use_shadow_jitter_viewport", False), ("clamp_surface_indirect", 2.0),
                  ("bokeh_max_size", 60.0), ("gi_diffuse_bounces", 2)):
    try:
        setattr(ee, attr, val)
    except Exception:
        pass
try:
    ee.ray_tracing_options.resolution_scale = "2"
except Exception:
    pass
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.render.use_motion_blur = BLUR > 0
if BLUR > 0:
    scene.render.motion_blur_shutter = BLUR
    try:
        ee.motion_blur_steps = 2
    except Exception:
        pass
scene.render.image_settings.file_format = "PNG"
try:
    bpy.context.preferences.system.anisotropic_filter = "FILTER_16"   # keeps the stud grid crisp to the horizon
except Exception:
    pass
scene.render.film_transparent = False

# ------------------------------------------------------------------ camera (first: billboards track it)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.sensor_fit = "VERTICAL"
cam.data.sensor_height = 24.0
cam.data.clip_start = 0.1
cam.data.clip_end = 5000
cam.rotation_mode = "QUATERNION"

# ------------------------------------------------------------------ set
import lightlab                          # lighting experiment, off unless TSE_LIGHT / "light_lab" is set
LAB = lightlab.on(LOOK)
if LAB:
    lightlab.before_set(LOOK)
SET = bsets.build(SET_NAME, scene, LOOK)
_set_obs = set(bpy.data.objects)
if LAB:
    lightlab.after_set(LOOK, SET_NAME)
for p in data.get("props", []):
    bsets.prop(p, data["fps"])
STORY_OBS = [o for o in bpy.data.objects if o not in _set_obs]
bsets.finish(LOOK)

# ------------------------------------------------------------------ actors
rigs = {}
for name, avatar in data["actors"].items():
    cdir = os.path.join(ROOT, "assets", "avatars_classic", avatar)      # real catalogue shirts/pants
    adir = cdir if os.path.isdir(cdir) and not os.environ.get("PAINTED") else os.path.join(ROOT, "assets", "avatars", avatar)
    rig = rbx_import.import_avatar(adir, name)
    rig["root"].rotation_mode = "XYZ"
    rig["draw"] = float(rig["data"].get("draw_scale", 1.0))              # really drawn that much taller or smaller (NEVER SHAKE HIS HAND)
    rig["root"].scale = (rig["draw"],) * 3
    rigs[name] = rig
    for ob in rig["collection"].objects:
        if ob.type == "MESH":
            ob.visible_shadow = True

# hand props (phone / camera) on the right hand, shown in their windows; belly shell for heavy characters
HELD = {}
BELLY = {}


def _hand_item(kind, arm):
    import bmesh  # noqa
    def bx(name, size, loc, color, emit=0.0):
        me = bpy.data.meshes.new(name)
        sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(bsets.emit_mat(name, color, emit) if emit else bsets.mat(name, color, 0.35))
        ob = bpy.data.objects.new(name, me)
        scene.collection.objects.link(ob)
        ob.parent = arm
        ob.location = loc
        return ob
    if kind not in ("phone", "camera"):           # prop library item, gripped per core/propinfo.py
        import proplib
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
        import propinfo
        loc, rot = propinfo.grip(kind)
        root = proplib.build(kind, parent=arm)
        root.location = loc
        root.rotation_euler = tuple(math.radians(a) for a in rot)
        return [root] + list(root.children_recursive)
    if kind == "phone":       # held at the hand, screen toward the face
        return [bx("phone", (0.55, 0.12, 0.95), (0, 0.18, -1.2), "#15161a"),
                bx("phone_screen", (0.45, 0.03, 0.8), (0, 0.11, -1.2), "#7dd3fc", 1.2),
                bx("phone_case", (0.58, 0.06, 0.98), (0, 0.26, -1.2), "#f472b6")]
    return [bx("camera_body", (1.0, 0.6, 0.65), (-0.3, 0.45, -1.15), "#2b2d33"),
            bx("camera_lens", (0.45, 0.45, 0.45), (-0.3, 0.9, -1.15), "#111111"),
            bx("camera_ring", (0.5, 0.06, 0.5), (-0.3, 1.12, -1.15), "#c0c4cc"),
            bx("camera_flash", (0.3, 0.1, 0.18), (-0.55, 0.78, -0.8), "#f8fafc", 0.6)]


for aname, items in (data.get("held") or {}).items():
    arm = rigs[aname]["parts"].get("Right Arm")
    if arm is None:
        continue
    for kind, t0, t1 in items:
        HELD.setdefault(aname, []).append((_hand_item(kind, arm), t0, t1))

def _to_rig(o, rig):
    if o.name not in rig["collection"].objects:
        rig["collection"].objects.link(o)
    for c in list(o.users_collection):
        if c != rig["collection"]:
            c.objects.unlink(o)


def _wear(aname, rig, items):
    """Things a character wears: "pillows" (a fat pillow strapped under each foot, the Listener town),
    "sweat" (glossy sweat drops on the forehead and cheeks)."""
    from mathutils import Vector as _V
    cols = ("#f4f1ea", "#dfe8f5", "#f2e2ea", "#e9f0dc")
    for part in ("Left Leg", "Right Leg") if "pillows" in items else ():
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        bb = [_V(c) for c in ob.bound_box]
        lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        w, d = (hi.x - lo.x), (hi.y - lo.y)
        col = cols[sum(map(ord, aname)) % len(cols)]
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=((lo.x + hi.x) / 2, (lo.y + hi.y) / 2 + d * 0.08, lo.z + 0.12))
        pw = bpy.context.active_object
        pw.name = "%s_pillow" % aname
        pw.scale = (w * 1.45, d * 1.7, 0.42)
        bv = pw.modifiers.new("b", "BEVEL"); bv.width = 0.16; bv.segments = 4
        pw.data.materials.append(bsets.mat("pillow_" + col.strip("#"), col, 0.85))
        for poly in pw.data.polygons:
            poly.use_smooth = True
        loc = pw.location.copy(); pw.parent = ob; pw.location = loc
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.45))
        st = bpy.context.active_object                                  # the strap
        st.scale = (w * 1.05, d * 1.05, 0.12)
        st.data.materials.append(bsets.mat("pillow_strap", "#8a6a4a", 0.7))
        loc = st.location.copy(); st.parent = ob; st.location = loc
        for o in (pw, st):
            _to_rig(o, rig)
    if "sweat" in items:
        head = rig["parts"].get("Head")
        if head is not None:
            bb = [_V(c) for c in head.bound_box]
            lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
            hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
            m = bsets.mat("sweat_drop", "#9fd8ff", 0.05)
            for fx, fz, r in ((0.16, 0.62, 0.07), (0.84, 0.58, 0.08), (0.9, 0.36, 0.06), (0.12, 0.38, 0.055)):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r,
                                                     location=(lo.x + (hi.x - lo.x) * fx, hi.y + 0.03,
                                                               lo.z + (hi.z - lo.z) * fz))
                dr = bpy.context.active_object
                dr.scale = (1.0, 0.55, 1.5)
                dr.data.materials.append(m)
                for poly in dr.data.polygons:
                    poly.use_smooth = True
                loc = dr.location.copy(); dr.parent = head; dr.location = loc
                _to_rig(dr, rig)


def _wear_brimhat(aname, rig):
    """LOOK UP: a hat with a giant brim, so nobody can look up. Colour picked from the name; crown, band, a flower."""
    from mathutils import Vector as _V
    head = rig["parts"].get("Head")
    if head is None:
        return
    bb = [_V(c) for c in head.bound_box]
    lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
    hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
    w = max(hi.x - lo.x, hi.y - lo.y)
    cx, cy, top = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z
    pal = (("#ffd21f", "#ff3b3b"), ("#ff7ab8", "#7c3aed"), ("#38bdf8", "#facc15"), ("#4ade80", "#ef4444"),
           ("#fb923c", "#2563eb"), ("#a78bfa", "#fde047"), ("#f472b6", "#22c55e"), ("#facc15", "#0ea5e9"))
    hat_c, band_c = pal[sum(map(ord, aname)) % len(pal)]
    hm = bsets.mat("brimhat_" + hat_c.strip("#"), hat_c, 0.7, emit=0.12)
    bm_ = bsets.mat("brimband_" + band_c.strip("#"), band_c, 0.6, emit=0.12)
    parts = []
    for (r, h, z, m, sides) in ((w * 1.35, w * 0.07, top - w * 0.05, hm, 40), (w * 0.56, w * 0.5, top + w * 0.2, hm, 28),
                                (w * 0.575, w * 0.13, top + w * 0.02, bm_, 28)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=sides, radius=r, depth=h, location=(cx, cy, z))
        o = bpy.context.active_object
        o.data.materials.append(m)
        for poly in o.data.polygons:
            poly.use_smooth = True
        bv = o.modifiers.new("b", "BEVEL"); bv.width = min(h * 0.3, 0.06); bv.segments = 2
        parts.append(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=w * 0.12,
                                         location=(cx + w * 0.42, cy + w * 0.36, top + w * 0.06))
    fl = bpy.context.active_object
    fl.data.materials.append(bsets.mat("brimflower", "#ffffff", 0.5, emit=0.2))
    parts.append(fl)
    for o in parts:
        o.name = "%s_brimhat" % aname
        loc = o.location.copy(); o.parent = head; o.location = loc
        _to_rig(o, rig)


def _wear_clown(aname, rig):
    """DON'T LAUGH flashback: a clown's rainbow wig puffs, big red nose and a ruffled collar (on any avatar)."""
    from mathutils import Vector as _V
    head = rig["parts"].get("Head")
    if head is None:
        return
    bb = [_V(c) for c in head.bound_box]
    lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
    hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
    w = hi.x - lo.x
    cx, cy, cz = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2
    cols = ("#ff3b4e", "#ff8a1f", "#ffd21f", "#36c25a", "#3aa0ff", "#b45cff")
    parts = []

    def ball(r, loc, col, emit=0.15, sc=(1, 1, 1)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=r, location=loc)
        o = bpy.context.active_object
        o.scale = sc
        o.data.materials.append(bsets.mat("clown_" + col.strip("#"), col, 0.5, emit=emit))
        for poly in o.data.polygons:
            poly.use_smooth = True
        parts.append(o)
    for i, sx in enumerate((-1, 1)):                                     # wig puffs over the ears
        for j in range(4):
            ball(w * 0.24, (cx + sx * (w * 0.55 + (j % 2) * w * 0.12), cy - w * 0.05 + (j // 2) * w * 0.18 - w * 0.1,
                            cz + w * 0.12 + (j % 2) * w * 0.18), cols[(i * 3 + j) % 6])
    for j in range(5):                                                   # puffs across the top
        ball(w * 0.2, (cx + (j - 2) * w * 0.22, cy - w * 0.05, hi.z + w * 0.06 + (0.06 if j % 2 else 0) * w), cols[j % 6])
    ball(w * 0.16, (cx, hi.y + w * 0.08, cz - w * 0.02), "#ff1f2e", emit=0.35)   # the red nose
    for k in range(14):                                                  # ruffled collar under the head
        a = 2 * math.pi * k / 14
        ball(w * 0.2, (cx + math.cos(a) * w * 0.62, cy + math.sin(a) * w * 0.5, lo.z - w * 0.02),
             "#ffffff" if k % 2 else "#ff7ab8", emit=0.1, sc=(1.0, 1.0, 0.55))
    for o in parts:
        o.name = "%s_clown" % aname
        loc = o.location.copy(); o.parent = head; o.location = loc
        _to_rig(o, rig)


def _wear_shh(aname, rig):
    """DON'T LAUGH: everyone's red SHH badge on the chest (a finger-on-lips sign: a white bar over a red disc)."""
    from mathutils import Vector as _V
    tor = rig["parts"].get("Torso")
    if tor is None:
        return
    bb = [_V(c) for c in tor.bound_box]
    lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
    hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
    w, h = hi.x - lo.x, hi.z - lo.z
    fy = SHH_FRONT * (hi.y if SHH_FRONT > 0 else -lo.y)
    cx, cz = lo.x + w * 0.72, lo.z + h * 0.7
    r = w * 0.17
    parts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=r * 1.12, depth=0.04, location=(cx, fy + SHH_FRONT * 0.02, cz),
                                        rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.data.materials.append(bsets.mat("shh_rim", "#ffffff", 0.4, emit=0.15)); parts.append(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=r, depth=0.06, location=(cx, fy + SHH_FRONT * 0.04, cz),
                                        rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.data.materials.append(bsets.mat("shh_red", "#e11d48", 0.4, emit=0.2)); parts.append(o)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, fy + SHH_FRONT * 0.08, cz))
    o = bpy.context.active_object; o.scale = (r * 0.28, 0.03, r * 1.3)
    o.data.materials.append(bsets.mat("shh_white", "#ffffff", 0.4, emit=0.3)); parts.append(o)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, fy + SHH_FRONT * 0.075, cz - r * 0.12))
    o = bpy.context.active_object; o.scale = (r * 1.2, 0.025, r * 0.2)
    o.data.materials.append(bsets.mat("shh_lips", "#7f1d1d", 0.5)); parts.append(o)
    for o in parts:
        o.name = "%s_shh" % aname
        loc = o.location.copy(); o.parent = tor; o.location = loc
        _to_rig(o, rig)


SHH_FRONT = 1


for aname, rig in rigs.items():
    items = list((data.get("wear") or {}).get(aname, []))
    if aname not in (data.get("no_wear") or []):
        items += list(data.get("wear_all") or [])
    if "brimhat" in items:
        _wear_brimhat(aname, rig)
    if "shh" in items:
        _wear_shh(aname, rig)
    if "clown" in items:
        _wear_clown(aname, rig)
    for it in items:
        if it.startswith("anim_"):
            import animatronics
            animatronics.wear_anim(aname, rig, it[5:], bsets, _to_rig)
        elif it.startswith("pk_"):
            import peek_wear
            peek_wear.wear_peek(aname, rig, it, bsets, _to_rig)
        elif it.startswith("nc_"):
            import nc_wear
            nc_wear.wear_nc(aname, rig, it, bsets, _to_rig)
    if items:
        _wear(aname, rig, items)

for aname, rig in rigs.items():
    if any("girth" in fr["actors"].get(aname, {}) for fr in frames[:: max(1, len(frames) // 40)] + frames[-1:]):
        tor = rig["parts"]["Torso"]
        shell = bpy.data.objects.new(tor.name + "_belly", tor.data)      # same mesh + shirt texture, widened
        scene.collection.objects.link(shell)
        shell.parent = rig["joints"]["Torso"]
        shell.location = tor.location
        shell.rotation_euler = tor.rotation_euler
        shell.hide_render = True
        BELLY[aname] = shell
        rig["collection"].objects.link(shell) if shell.name not in rig["collection"].objects else None

# cooties bug kit (baked "bug" 0..3): green spots climb the body (0-1), antennae pop out (2), wings flap (3)
BUGS = {}


def _bug_kit(aname, rig):
    import bmesh
    import random as _r
    from mathutils import Vector as _V
    rng = _r.Random(sum(map(ord, aname)) * 7919)
    if aname in data.get("ink", []):                                # shadow-ink marks instead of green cooties
        spot_m = bsets.mat("ink_spot", "#0b0b12", 0.3)
        dark_m = bsets.mat("ink_spot_dk", "#1d1430", 0.35)
    else:
        spot_m = bsets.mat("cootie_spot", "#5fd13f", 0.45)
        dark_m = bsets.mat("cootie_spot_dk", "#3c9a2a", 0.5)
    me = bpy.data.meshes.new("cootie_spot")                         # one shared flattened-sphere mesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(spot_m)
    spots = []
    plan = [("Left Arm", 0.00, 0.40, 8), ("Torso", 0.25, 0.70, 10), ("Right Arm", 0.40, 0.80, 7),
            ("Left Leg", 0.50, 0.85, 5), ("Right Leg", 0.55, 0.90, 5), ("Head", 0.70, 1.00, 6)]
    for part, u0, u1, n in plan:
        ob = rig["parts"].get(part)
        if ob is None:
            continue
        bb = [_V(c) for c in ob.bound_box]
        lo = _V((min(c.x for c in bb), min(c.y for c in bb), min(c.z for c in bb)))
        hi = _V((max(c.x for c in bb), max(c.y for c in bb), max(c.z for c in bb)))
        for k in range(n):
            fz = (k + rng.uniform(0.1, 0.9)) / n                    # bottom -> top, so they "climb"
            if part == "Head":
                fz = 0.25 + 0.5 * fz
            z = lo.z + (hi.z - lo.z) * (0.06 + 0.88 * fz)
            face = rng.choice(("front", "front", "left", "right", "back")) if part != "Head" else rng.choice(("left", "right", "back", "front_side"))
            fx, fy = rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.85)
            x = lo.x + (hi.x - lo.x) * fx
            y = lo.y + (hi.y - lo.y) * fy
            r = rng.uniform(0.11, 0.2) * (0.8 if part == "Head" else 1.0)
            sc = [r, r, r]
            if face in ("front", "front_side"):
                y, sc[1] = hi.y + 0.01, r * 0.3
                if face == "front_side":
                    x = lo.x + (hi.x - lo.x) * rng.choice((0.12, 0.88))
            elif face == "back":
                y, sc[1] = lo.y - 0.01, r * 0.3
            elif face == "left":
                x, sc[0] = lo.x - 0.01, r * 0.3
            else:
                x, sc[0] = hi.x + 0.01, r * 0.3
            s = bpy.data.objects.new("%s_spot" % aname, me)
            s.data = me
            scene.collection.objects.link(s)
            s.parent = ob
            s.location = (x, y, z)
            s.scale = sc
            if rng.random() < 0.3:                                  # a few darker spots (per-object material)
                s.material_slots[0].link = "OBJECT"
                s.material_slots[0].material = dark_m
            s.hide_render = True
            spots.append((s, u0 + (u1 - u0) * fz))
    head = rig["parts"].get("Head")
    ant = []
    if head is not None:
        bb = [_V(c) for c in head.bound_box]
        top = max(c.z for c in bb)
        cy = (min(c.y for c in bb) + max(c.y for c in bb)) / 2
        stem_m, tip_m = bsets.mat("cootie_ant", "#1f2937", 0.5), bsets.mat("cootie_tip", "#5fd13f", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_antpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = head
            piv.location = (sx * 0.35, cy + 0.1, top - 0.15)
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 22), 0)
            bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.07, depth=1.5, location=(0, 0, 0.75))
            st = bpy.context.active_object
            st.data.materials.append(stem_m)
            st.parent = piv
            st.location = (0, 0, 0.75)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.2, location=(0, 0, 1.55))
            tp = bpy.context.active_object
            tp.data.materials.append(tip_m)
            tp.parent = piv
            tp.location = (0, 0, 1.55)
            for o in (st, tp):
                o.hide_render = True
            ant.append((piv, [st, tp]))
    tor = rig["parts"].get("Torso")
    wings = []
    if tor is not None:
        bb = [_V(c) for c in tor.bound_box]
        back = min(c.y for c in bb)
        ztop = max(c.z for c in bb)
        wing_m = bsets.emit_mat("cootie_wing", "#d9f7ff", 0.35)
        vein_m = bsets.mat("cootie_vein", "#7dd3fc", 0.4)
        for sx in (-1, 1):
            piv = bpy.data.objects.new("%s_wingpiv" % aname, None)
            scene.collection.objects.link(piv)
            piv.parent = tor
            piv.location = (sx * 0.25, back - 0.15, ztop - 0.35)
            parts = []
            for j, (L, Wd, dz) in enumerate(((2.6, 1.3, 0.35), (1.9, 0.9, -0.75))):   # big upper + small lower wing
                bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, radius=0.5)   # oval wing
                w = bpy.context.active_object
                bpy.ops.object.shade_smooth()
                w.scale = (L, 0.05, Wd)
                w.location = (sx * (L / 2 + 0.1), 0, dz)
                w.rotation_euler = (0, math.radians(sx * (-18 if j == 0 else 15)), 0)
                w.data.materials.append(wing_m)
                w.parent = piv
                bpy.ops.mesh.primitive_cube_add(size=1.0)
                v = bpy.context.active_object
                v.scale = (L * 0.9, 0.07, 0.07)
                v.location = w.location
                v.rotation_euler = w.rotation_euler
                v.data.materials.append(vein_m)
                v.parent = piv
                parts += [w, v]
            for o in parts:
                o.hide_render = True
            wings.append((piv, parts, sx))
    BUGS[aname] = dict(spots=spots, ant=ant, wings=wings)


for aname, rig in rigs.items():
    if any(fr["actors"].get(aname, {}).get("bug", 0) > 0 for fr in frames):
        _bug_kit(aname, rig)


def _bug_update(name, st, vis, t_now):
    k = BUGS[name]
    g = st.get("bug", 0.0)
    for s, thr in k["spots"]:
        s.hide_render = (not vis) or min(g, 1.0) < thr + 1e-3 or g <= 0.0
    a = max(0.0, min(1.0, (g - 1.4) / 0.5))                          # antennae grow out (with a little overshoot)
    for piv, objs in k["ant"]:
        sc = a * (1.0 + 0.25 * math.sin(math.pi * a)) if a < 1 else 1.0
        piv.scale = (1.0, 1.0, max(0.001, sc))
        for o in objs:
            o.hide_render = (not vis) or a <= 0.02
    w = max(0.0, min(1.0, (g - 2.4) / 0.5))
    for piv, objs, sx in k["wings"]:
        flap = 28.0 * math.sin(t_now * 2 * math.pi * 7.0)              # buzz
        piv.rotation_euler = (0, math.radians(sx * flap), math.radians(sx * 35))
        piv.scale = (max(0.001, w), 1.0, max(0.001, w))
        for o in objs:
            o.hide_render = (not vis) or w <= 0.02


# holes: anyone below the floor stands in a visible pit (dark hole + cracked rim chunks) that follows them
HOLES = {}


def _make_hole(aname):
    import random as _r
    rng = _r.Random(hash(aname) & 0xffff)
    root = bpy.data.objects.new(aname + "_hole", None)
    scene.collection.objects.link(root)
    pit = bpy.data.meshes.new("pit")
    n, R = 20, 1.0
    vs = [(0.0, 0.0, 0.0)] + [(R * math.cos(2 * math.pi * k / n) * rng.uniform(0.9, 1.1),
                                R * math.sin(2 * math.pi * k / n) * rng.uniform(0.9, 1.1), 0.0) for k in range(n)]
    fs = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    pit.from_pydata(vs, [], fs)
    pit.materials.append(bsets.mat("pit", "#1b1512", 0.95))
    po = bpy.data.objects.new("pit", pit)
    scene.collection.objects.link(po)
    po.parent = root
    po.location = (0, 0, 0.03)
    objs = [po]
    rim = [bsets.mat("rim_a", "#8a7f78", 0.85), bsets.mat("rim_b", "#5c534d", 0.85)]
    for k in range(14):                                   # broken floor chunks tilted around the edge
        a = 2 * math.pi * k / 14 + rng.uniform(-0.15, 0.15)
        me = bpy.data.meshes.new("chunk")
        sx, sy, sz = rng.uniform(0.18, 0.32), rng.uniform(0.12, 0.22), rng.uniform(0.06, 0.12)
        v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        me.from_pydata(v, [], f)
        me.materials.append(rng.choice(rim))
        c = bpy.data.objects.new("chunk", me)
        scene.collection.objects.link(c)
        c.parent = root
        r = 1.05 + rng.uniform(-0.05, 0.12)
        c.location = (r * math.cos(a), r * math.sin(a), 0.07)
        c.rotation_euler = (rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5), a)
        objs.append(c)
    HOLES[aname] = (root, objs)


SHALLOW = 0.6     # dips shallower than this (run bounce, landing squash) are lifted back to the floor: no pit
for _fr in frames:
    for _st in _fr["actors"].values():
        _l = _st.get("loc")
        if _l and "rz" in _st:                              # leaning, lying, flipping: only undo a keyed dip below the floor
            if -SHALLOW < _st["rz"] < 0.0:
                _st["loc"] = (_l[0], _l[1], _l[2] - _st["rz"])
        elif _l and -SHALLOW < _l[2] < 0.0:
            _st["loc"] = (_l[0], _l[1], 0.0)


def _pit_depth(st):
    """How deep the actor has sunk into the ground (a low pose on the floor is not a pit)."""
    if "rz" in st:
        return -st["rz"] if st["rz"] <= -SHALLOW else 0.0
    return -st.get("loc", (0, 0, 0))[2]


for aname in rigs:
    if str(data.get("set", "")).startswith(("lo_", "trade_")):          # LEFT OUTSIDE: nobody sinks; sitting is not a pit
        break
    if any(_pit_depth(fr["actors"].get(aname, {})) > 0.08 for fr in frames):
        _make_hole(aname)

GROUND = {}      # (round x, round y) -> top of the floor there (sidewalks and paths sit above z = 0)


def _ground_z(x, y):
    """Height of the walkable surface around (x, y): rays straight down at the hole's rim (outside the body),
    ignoring characters; the highest floor hit below 0.6 wins. Cached per 0.25 stud."""
    key = (round(x * 4), round(y * 4))
    if key in GROUND:
        return GROUND[key]
    dg = bpy.context.evaluated_depsgraph_get()
    rig_objs = {o.name for r in rigs.values() for o in r["collection"].objects}
    best = 0.0
    for dx, dy in ((1.9, 0), (-1.9, 0), (0, 1.9), (0, -1.9)):
        ok, loc, _n, _i, ob, _m = scene.ray_cast(dg, (x + dx, y + dy, 0.6), (0, 0, -1), distance=1.2)
        if ok and ob is not None and ob.name not in rig_objs and not ob.name.startswith(("pit", "chunk")):
            best = max(best, loc[2])
    GROUND[key] = best
    return best

# statues (baked "stone" 0..1, plan_story stone/unstone): each material of the actor gets its own copy whose base
# colour mixes into carved grey stone (keeps the face and clothes as darker carving; "moss" = green-grey, old)
STONE = {}


def _lin_hex(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)


def _stone_kit(aname, rig, moss, ice=False):
    ga, gb = ("#7f8a6c", "#5d7a3c") if moss else ("#8e8b85", "#b9b5ad")
    if ice:                                          # frozen in ice: pale blue, frosty
        ga, gb = ("#9fd3f5", "#e6f6ff")
    cache, facs = {}, []
    for ob in rig["collection"].objects:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if m is None or not m.use_nodes:
                continue
            if m.name not in cache:
                mc = m.copy()
                nt = mc.node_tree
                bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
                if bsdf is None:
                    cache[m.name] = (m, None)
                    continue
                bc = bsdf.inputs["Base Color"]
                if bc.is_linked:
                    src = bc.links[0].from_socket
                else:
                    rgb = nt.nodes.new("ShaderNodeRGB")
                    rgb.outputs[0].default_value = tuple(bc.default_value)
                    src = rgb.outputs[0]
                bw = nt.nodes.new("ShaderNodeRGBToBW")
                nt.links.new(src, bw.inputs[0])
                ma = nt.nodes.new("ShaderNodeMath")
                ma.operation = "MULTIPLY_ADD"
                ma.inputs[1].default_value = 0.9
                ma.inputs[2].default_value = 0.32
                ma.use_clamp = True
                nt.links.new(bw.outputs[0], ma.inputs[0])
                noise = nt.nodes.new("ShaderNodeTexNoise")
                noise.inputs["Scale"].default_value = 3.5
                noise.inputs["Detail"].default_value = 6.0
                tone = nt.nodes.new("ShaderNodeMix")
                tone.data_type = "RGBA"
                tone.inputs[6].default_value = _lin_hex(ga)
                tone.inputs[7].default_value = _lin_hex(gb)
                nt.links.new(noise.outputs["Fac"], tone.inputs[0])
                mul = nt.nodes.new("ShaderNodeMix")
                mul.data_type = "RGBA"
                mul.blend_type = "MULTIPLY"
                mul.inputs[0].default_value = 1.0
                nt.links.new(tone.outputs[2], mul.inputs[6])
                nt.links.new(ma.outputs[0], mul.inputs[7])
                fin = nt.nodes.new("ShaderNodeMix")
                fin.data_type = "RGBA"
                fin.inputs[0].default_value = 0.0
                nt.links.new(src, fin.inputs[6])
                nt.links.new(mul.outputs[2], fin.inputs[7])
                nt.links.new(fin.outputs[2], bc)
                cache[m.name] = (mc, fin)
            mc, fin = cache[m.name]
            slot.link = "OBJECT"
            slot.material = mc
            if fin is not None and fin not in facs:
                facs.append(fin)
    STONE[aname] = facs


for aname, rig in rigs.items():
    if any(fr["actors"].get(aname, {}).get("stone", 0) > 0 for fr in frames):
        _stone_kit(aname, rig, any(fr["actors"].get(aname, {}).get("moss") for fr in frames),
                   any(fr["actors"].get(aname, {}).get("ice") for fr in frames))

# fading (baked "fade" 0..1, plan_story fade/unfade): every material of the actor gets an alpha multiplier
FADE = {}


def _fade_kit(aname, rig):
    cache, ins = {}, []
    for ob in rig["collection"].objects:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if m is None or not m.use_nodes:
                continue
            if m.name not in cache:
                mc = m if slot.link == "OBJECT" else m.copy()      # statues already made a per-actor copy
                nt = mc.node_tree
                got = []
                for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                    al = b.inputs["Alpha"]
                    mul = nt.nodes.new("ShaderNodeMath")
                    mul.operation = "MULTIPLY"
                    mul.use_clamp = True
                    if al.is_linked:
                        nt.links.new(al.links[0].from_socket, mul.inputs[0])
                    else:
                        mul.inputs[0].default_value = al.default_value
                    mul.inputs[1].default_value = 1.0
                    nt.links.new(mul.outputs[0], al)
                    got.append(mul.inputs[1])
                try:
                    mc.surface_render_method = "BLENDED"
                except Exception:
                    pass
                cache[m.name] = (mc, got)
            mc, got = cache[m.name]
            slot.link = "OBJECT"
            slot.material = mc
            ins.extend(x for x in got if x not in ins)
    FADE[aname] = ins


for aname, rig in rigs.items():
    if any(fr["actors"].get(aname, {}).get("fade", 0) > 0 for fr in frames):
        _fade_kit(aname, rig)

# living shadows (data["shadow"]): every material on the rig becomes one flat near-black silhouette material
def _shadow_kit(aname, rig):
    m = bpy.data.materials.get("living_shadow")
    if m is None:
        m = bpy.data.materials.new("living_shadow")
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.006, 0.004, 0.012, 1.0)
        em.inputs["Strength"].default_value = 1.0
        nt.links.new(em.outputs[0], out.inputs[0])
    for ob in rig["collection"].objects:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            slot.link = "OBJECT"
            slot.material = m
        ob.visible_shadow = False


for aname, rig in rigs.items():
    if aname in data.get("shadow", []):
        _shadow_kit(aname, rig)


for aname, rig in rigs.items():
    if aname in data.get("no_shadow", []):                 # the man without a shadow
        for ob in rig["collection"].all_objects:
            ob.visible_shadow = False

# legs fading away (baked "legfade" 0..1): only the leg parts get their own see-through copy of the material
LEGFADE, ARMFADE = {}, {}      # armfade: the same for the arms (plan_story fade_arms)


def _legfade_kit(aname, rig, parts=("Left Leg", "Right Leg"), store=LEGFADE):
    ins = []
    for part in parts:
        ob = rig["parts"].get(part)
        if ob is None or ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if m is None or not m.use_nodes:
                continue
            mc = m.copy()
            nt = mc.node_tree
            for bn in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
                al = bn.inputs["Alpha"]
                mul = nt.nodes.new("ShaderNodeMath")
                mul.operation = "MULTIPLY"
                mul.use_clamp = True
                if al.is_linked:
                    nt.links.new(al.links[0].from_socket, mul.inputs[0])
                else:
                    mul.inputs[0].default_value = al.default_value
                mul.inputs[1].default_value = 1.0
                nt.links.new(mul.outputs[0], al)
                ins.append(mul.inputs[1])
            try:
                mc.surface_render_method = "BLENDED"
            except Exception:
                pass
            slot.link = "OBJECT"
            slot.material = mc
    store[aname] = ins


for aname, rig in rigs.items():
    if any(fr["actors"].get(aname, {}).get("legfade", 0) > 0 for fr in frames):
        _legfade_kit(aname, rig)
    if any(fr["actors"].get(aname, {}).get("armfade", 0) > 0 for fr in frames):
        _legfade_kit(aname, rig, ("Left Arm", "Right Arm"), ARMFADE)


# colour drained (baked "grey" per actor, "world_grey" per frame; plan_story grey/color, world_grey): a Hue/Saturation
# node in front of every Base Color; saturation = 1 - grey. The world kit covers the set, props, extras and the sky.
GREY, WORLD_GREY = {}, []


def _desat_material(nt):
    got = []
    for b in [n for n in nt.nodes if n.type in ("BSDF_PRINCIPLED", "EMISSION", "BACKGROUND", "BSDF_DIFFUSE")]:
        sock = b.inputs.get("Base Color") or b.inputs.get("Color")
        if sock is None:
            continue
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        if sock.is_linked:
            nt.links.new(sock.links[0].from_socket, hs.inputs["Color"])
        else:
            hs.inputs["Color"].default_value = tuple(sock.default_value)
        nt.links.new(hs.outputs[0], sock)
        got.append(hs.inputs["Saturation"])
    return got


def _grey_kit(aname, rig):
    cache, ins = {}, []
    for ob in rig["collection"].objects:
        if ob.type != "MESH":
            continue
        for slot in ob.material_slots:
            m = slot.material
            if m is None or not m.use_nodes:
                continue
            if m.name not in cache:
                mc = m if slot.link == "OBJECT" else m.copy()
                cache[m.name] = (mc, _desat_material(mc.node_tree))
            mc, got = cache[m.name]
            slot.link = "OBJECT"
            slot.material = mc
            ins.extend(x for x in got if x not in ins)
    GREY[aname] = ins


for aname, rig in rigs.items():
    if any("grey" in fr["actors"].get(aname, {}) for fr in frames):
        _grey_kit(aname, rig)

if any(fr.get("world_grey", 0) > 0 for fr in frames):
    _extras = set(data.get("extras", []))
    _cast_objs = set()
    for _n, _r in rigs.items():
        if _n not in _extras:
            _cast_objs.update(o.name for o in _r["collection"].objects)
    for _n in list(HELD):
        for _objs, _t0, _t1 in HELD[_n]:
            _cast_objs.update(o.name for o in _objs)
    _done = set()
    _keep = tuple(data.get("keep_color", ["prop_drawings", "film_img"]))   # props that never lose their colour

    def _kept(o):
        while o is not None:
            if o.name.startswith(_keep):
                return True
            o = o.parent
        return False
    for ob in bpy.data.objects:
        if ob.type in ("MESH", "CURVE", "FONT") and _kept(ob):
            _cast_objs.add(ob.name)
            for slot in ob.material_slots:
                if slot.material is not None:
                    mk = slot.material.copy()
                    slot.link = "OBJECT"
                    slot.material = mk
    for ob in bpy.data.objects:
        if ob.name in _cast_objs or ob.type not in ("MESH", "CURVE", "FONT"):
            continue
        for slot in ob.material_slots:
            m = slot.material
            if m is None or not m.use_nodes or m.name in _done:
                continue
            _done.add(m.name)
            WORLD_GREY.extend(_desat_material(m.node_tree))
    if scene.world and scene.world.use_nodes:
        WORLD_GREY.extend(_desat_material(scene.world.node_tree))

# face swaps: one image node per head material, swapped by a frame handler
face_nodes = {}
for name, rig in rigs.items():
    head = rig["parts"]["Head"]
    for slot in head.material_slots:
        for n in slot.material.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                face_nodes[name] = (n, n.image)
face_imgs = {}


def face_image(fname, avatar=None):
    """An avatar's own faces/<expression>.png wins (the noob keeps his own style), else the shared set."""
    key = (avatar, fname)
    if key not in face_imgs:
        own = os.path.join(ROOT, "assets", "avatars_classic", avatar or "", "faces", fname + ".png")
        p = own if avatar and os.path.exists(own) else os.path.join(FACES + ("_" + data["face_set"] if data.get("face_set") else ""), fname + ".png")
        face_imgs[key] = bpy.data.images.load(p, check_existing=True) if os.path.exists(p) else None
    return face_imgs[key]


# ------------------------------------------------------------------ compositor: bloom + grade


def build_compositor(lk):
    """Exposure -> bloom (glare) -> to sRGB -> saturation, contrast, lift -> back to linear.
    Grading in display space matches Roblox ColorCorrection (contrast pivots on mid grey)."""
    ng = bpy.data.node_groups.new("bounce_comp", "CompositorNodeTree")
    try:
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    except Exception:
        pass
    N, L = ng.nodes, ng.links.new
    rl = N.new("CompositorNodeRLayers")
    cur = rl.outputs["Image"]
    if lk.get("exposure"):
        ex = N.new("CompositorNodeExposure")
        ex.inputs["Exposure"].default_value = lk["exposure"]
        L(cur, ex.inputs["Image"])
        cur = ex.outputs["Image"]
    if lk.get("bloom"):
        g = N.new("CompositorNodeGlare")
        g.inputs["Type"].default_value = "Bloom"
        try:
            g.inputs["Quality"].default_value = "High" if final else "Medium"
        except Exception:
            pass
        g.inputs["Threshold"].default_value = lk.get("bloom_threshold", 0.9)
        g.inputs["Smoothness"].default_value = 0.25
        g.inputs["Strength"].default_value = lk["bloom"]
        g.inputs["Size"].default_value = lk.get("bloom_size", 0.55)
        L(cur, g.inputs["Image"])
        cur = g.outputs["Image"]
    to = N.new("CompositorNodeConvertColorSpace")
    to.from_color_space, to.to_color_space = "Linear Rec.709", "sRGB"
    L(cur, to.inputs["Image"])
    cur = to.outputs["Image"]
    if abs(lk.get("sat", 1.0) - 1.0) > 1e-3:
        hs = N.new("CompositorNodeHueSat")
        hs.inputs["Saturation"].default_value = lk["sat"]
        L(cur, hs.inputs["Image"])
        cur = hs.outputs["Image"]
    if abs(lk.get("contrast", 0.0)) > 1e-3:
        bc = N.new("CompositorNodeBrightContrast")
        bc.inputs["Contrast"].default_value = 100.0 * lk["contrast"]
        L(cur, bc.inputs["Image"])
        cur = bc.outputs["Image"]
    lift = lk.get("lift") or (0, 0, 0)
    if any(abs(v) > 1e-4 for v in lift):
        mx = N.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.blend_type = "ADD"
        mx.inputs[0].default_value = 1.0
        L(cur, mx.inputs[6])
        mx.inputs[7].default_value = (lift[0], lift[1], lift[2], 1.0)
        cur = mx.outputs[2]
    back = N.new("CompositorNodeConvertColorSpace")
    back.from_color_space, back.to_color_space = "sRGB", "Linear Rec.709"
    L(cur, back.inputs["Image"])
    out = N.new("NodeGroupOutput")
    L(back.outputs["Image"], out.inputs[0])
    scene.compositing_node_group = ng
    try:
        scene.render.use_compositing = True
    except Exception:
        pass


build_compositor(LOOK)


# ------------------------------------------------------------------ DOF


def cam_quat(pos, target, roll):
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    q = q @ Euler((0, 0, math.radians(roll))).to_quaternion()
    return q


def _interp(table, h):
    """table: ((framed_height, px), ...) descending heights."""
    if h >= table[0][0]:
        return table[0][1]
    for (h0, p0), (h1, p1) in zip(table, table[1:]):
        if h >= h1:
            u = (h0 - h) / (h0 - h1)
            return p0 + (p1 - p0) * u
    return table[-1][1]


def auto_fstop(D, fov_deg, px540, behind=12.0):
    """f-stop that blurs a background `behind` studs past the focus plane by px540 px (at 540 wide)."""
    if px540 <= 0.05:
        return 0.0
    f = 12.0 / math.tan(math.radians(fov_deg) / 2)     # mm, 24 mm sensor height
    Dm, Db = D * 1000.0, (D + behind) * 1000.0
    coc_mm = px540 * (RES[0] / 540.0) / RES[1] * 24.0
    N = f * f * (Db - Dm) / (coc_mm * Db * max(Dm - f, 1.0))
    return max(0.02, min(64.0, N))


dof_table = LOOK.get("dof")
use_dof = DOF > 0 or (DOF == 0 and bool(dof_table))
cam.data.dof.use_dof = use_dof
if DOF > 0:
    cam.data.dof.aperture_fstop = DOF

# ------------------------------------------------------------------ keyframes (one per frame for everything)
if data.get("belt"):                                                 # the rolling road: its picture slides toward +x
    _bk, _ph = data["belt"], data.get("belt_from", 0.0)
    _bn = [n for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.label == "BELT"]
    for i in range(len(frames)):
        for n in _bn:
            n.inputs["Location"].default_value[0] = -_ph / n["tile"]
            n.inputs["Location"].keyframe_insert("default_value", index=0, frame=i + 1)
        _t = (i + 0.5) / data["fps"]
        _v = _bk[-1][1] if _t >= _bk[-1][0] else next((a[1] + (b[1] - a[1]) * (_t - a[0]) / max(1e-6, b[0] - a[0]) for a, b in zip(_bk, _bk[1:]) if a[0] <= _t <= b[0]), _bk[0][1])
        _ph += _v / data["fps"]
dof_log = []
for i, fr in enumerate(frames):
    f = i + 1
    c = fr["cam"]
    cam.location = c["pos"]
    cam.rotation_quaternion = cam_quat(c["pos"], c["target"], c["roll"])
    if LOOK.get("sun_turn") is not None and bpy.data.objects.get("sun"):
        _s, _el = bpy.data.objects["sun"], math.radians(LOOK["sun"].get("elev", 52))
        _az = math.radians(LOOK["sun_turn"] if c["pos"][1] > c["target"][1] else LOOK["sun"]["az"])
        _s.rotation_quaternion = Vector((-math.sin(_az) * math.cos(_el), math.cos(_az) * math.cos(_el), math.sin(_el))).to_track_quat("Z", "Y")
        _s.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.angle = math.radians(c["fov"])
    cam.data.shift_x, cam.data.shift_y = c["sx"], c["sy"]
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_quaternion", frame=f)
    cam.data.keyframe_insert("lens", frame=f)
    cam.data.keyframe_insert("shift_x", frame=f)
    cam.data.keyframe_insert("shift_y", frame=f)
    if use_dof:
        D = (Vector(c["pos"]) - Vector(c["target"])).length
        cam.data.dof.focus_distance = D
        cam.data.dof.keyframe_insert("focus_distance", frame=f)
        if DOF == 0:
            h = 2 * D * math.tan(math.radians(c["fov"]) / 2)
            px = _interp(dof_table, h)
            N = auto_fstop(D, c["fov"], px)
            cam.data.dof.aperture_fstop = N if N > 0 else 64.0
            cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
            dof_log.append((f, round(h, 1), round(px, 1), round(N, 2)))
    for name, st in fr["actors"].items():
        rig = rigs[name]
        r = rig["root"]
        r.location = st["loc"] if rig["draw"] == 1.0 else (st["loc"][0], st["loc"][1], st["loc"][2] * (rig["draw"] if st["loc"][2] < 0 else 1.0))
        if name in data.get("on_wall", []):                         # a shadow ON a wall: paper-thin, lifted off the floor
            r.location = (st["loc"][0], st["loc"][1], st["loc"][2] + 1.4)
            r.scale = (1.0, 0.06, 1.0)
        r.rotation_euler = (0, 0, 0.0 if name in data.get("on_wall", []) else st["yaw"])   # wall shadows stay flat
        for _sock in LEGFADE.get(name, []):                         # keyed too: handler-only changes can be missed
            _sock.default_value = max(0.0, 1.0 - 0.95 * st.get("legfade", 0.0) ** 0.7)
            _sock.keyframe_insert("default_value", frame=f)
        for _sock in ARMFADE.get(name, []):
            _sock.default_value = max(0.0, 1.0 - 0.95 * st.get("armfade", 0.0) ** 0.7)
            _sock.keyframe_insert("default_value", frame=f)
        for _sock in FADE.get(name, []):
            _sock.default_value = 1.0 - st.get("fade", 0.0)
            _sock.keyframe_insert("default_value", frame=f)
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)
        r.hide_render = not st.get("vis", True)
        r.keyframe_insert("hide_render", frame=f)
        for part, e in st["joints"].items():
            j = rig["joints"][part]
            j.rotation_mode = JOINT_ORDER.get(part, "XYZ")
            j.rotation_euler = e
            j.keyframe_insert("rotation_euler", frame=f)
if dof_log:
    print("DOF (frame, framed h, px, f-stop):", dof_log[:: max(1, len(dof_log) // 8)])


# visibility of children follows root via a handler (hide_render does not inherit)
def _apply_frame(scn, *_):
    i = max(0, min(len(frames) - 1, scn.frame_current - 1))
    fr = frames[i]
    for name, st in fr["actors"].items():
        vis = st.get("vis", True)
        for ob in rigs[name]["collection"].objects:
            ob.hide_render = not vis
        t_now = (scn.frame_current - 1) / data["fps"]
        for objs, t0, t1 in HELD.get(name, []):
            show = vis and t0 <= t_now <= t1
            for o in objs:
                o.hide_render = not show
        if name in HOLES:
            root, objs = HOLES[name]
            depth = _pit_depth(st)
            show = vis and depth > 0.08
            for o in objs:
                o.hide_render = not show
            if show:
                rad = 1.35 + 0.25 * min(1.0, depth / 2.0) + 0.25 * st.get("girth", 0.0)
                root.location = (st["loc"][0], st["loc"][1], HOLE_Z.get((name, scn.frame_current), 0.0))
                root.scale = (rad, rad, 1.0)
        if name in BUGS:
            _bug_update(name, st, vis, t_now)
        if name in STONE:
            for n in STONE[name]:
                n.inputs[0].default_value = st.get("stone", 0.0)
        if name in FADE:
            for sock in FADE[name]:
                sock.default_value = 1.0 - st.get("fade", 0.0)
        if name in LEGFADE:
            for sock in LEGFADE[name]:
                sock.default_value = max(0.0, 1.0 - 0.95 * st.get("legfade", 0.0) ** 0.7)   # only a faint ghost stays
        for sock in ARMFADE.get(name, []):
            sock.default_value = max(0.0, 1.0 - 0.95 * st.get("armfade", 0.0) ** 0.7)
        if name in GREY:
            for sock in GREY[name]:
                sock.default_value = 1.0 - st.get("grey", 0.0)
        if name in BELLY:
            g = st.get("girth", 0.0)
            BELLY[name].hide_render = (not vis) or g < 0.03
            BELLY[name].scale = (1.0 + 0.22 * g, 1.0 + 1.25 * g, 0.92 - 0.05 * g)   # x wide, y = belly out
        fn = st.get("face")
        if name in face_nodes:
            node, orig = face_nodes[name]
            node.image = (face_image(fn, data["actors"].get(name)) if fn else None) or orig   # None = the avatar's own face
    if WORLD_GREY:
        for sock in WORLD_GREY:
            sock.default_value = 1.0 - fr.get("world_grey", 0.0)
    bsets.update_effects(scn.frame_current, data, fr)
    bsets.update_cutaways(fr["cam"]["pos"], fr["cam"].get("target"))
    bsets.apply_shot_hides(fr.get("cut", 0), (scn.frame_current - 1) / data["fps"])   # per shot, never mid-shot


bsets.build_effects(data)
bsets.precompute_shot_hides(frames, data["fps"])
HOLE_Z = {}                         # (actor, frame) -> floor height under that actor's hole
for _fi, _fr in enumerate(frames):
    for _n in HOLES:
        _st = _fr["actors"].get(_n)
        if _st and _pit_depth(_st) > 0.08:
            HOLE_Z[(_n, _fi + 1)] = _ground_z(_st["loc"][0], _st["loc"][1])
bpy.app.handlers.frame_change_pre.append(_apply_frame)

# linear interpolation between the per-frame keys (motion blur samples between frames)
for ob in list(bpy.data.objects) + [cam.data]:
    ad = getattr(ob, "animation_data", None)
    if ad and ad.action:
        try:
            for fc in ad.action.fcurves:
                if fc.data_path == "hide_render":
                    continue
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        except AttributeError:  # Blender 5 layered actions
            for layer in ad.action.layers:
                for strip in layer.strips:
                    for bag in strip.channelbags:
                        for fc in bag.fcurves:
                            if fc.data_path == "hide_render":
                                for kp in fc.keyframe_points:
                                    kp.interpolation = "CONSTANT"
                                continue
                            for kp in fc.keyframe_points:
                                kp.interpolation = "LINEAR"

os.makedirs(outdir, exist_ok=True)
scene.render.filepath = os.path.join(outdir, "")
scene.render.use_file_extension = True
if LAB:
    lightlab.cast_rig(scene, LOOK, frames, STORY_OBS + [o for r in rigs.values() for o in r["collection"].objects])
_L = [o for o in bpy.data.objects if o.type == "LIGHT"]
if SET_NAME.startswith("lo_"):       # LEFT OUTSIDE: 28 lamps with shadows overflow the shadow buffer (flicker) and
    for o in _L:                     # double the render time; only the sun / moon casts them
        if o.data.type != "SUN" and not o.name.startswith("lab_window"):
            o.data.use_shadow = False
print("LIGHTS", len(_L), "shadowed", sum(1 for o in _L if o.data.use_shadow),
      "by type", {t: sum(1 for o in _L if o.data.type == t) for t in ("POINT", "SPOT", "SUN", "AREA")},
      "shadowed>=2500", sorted(set((o.name.rstrip("0123456789."), int(o.data.energy)) for o in _L if o.data.use_shadow))[:40])
print("LOOK", LOOK["name"], "quality", QUALITY, "dof", "auto" if DOF == 0 else DOF)
if os.environ.get("TSE_STATS"):                      # debug: scene weight, no render
    import collections
    _L = [o for o in bpy.data.objects if o.type == "LIGHT"]
    print("STATS lights", len(_L), "shadowed", sum(1 for o in _L if o.data.use_shadow), dict(collections.Counter(o.data.type for o in _L)),
          "objects", len(bpy.data.objects), "verts", sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH"),
          "blended mats", sum(1 for m_ in bpy.data.materials if getattr(m_, "surface_render_method", "") == "BLENDED"))
    _g = collections.Counter()
    for o in bpy.data.objects:
        if o.type == "MESH":
            _g[(o.name.rstrip("0123456789."), tuple(m_.type for m_ in o.modifiers))] += len(o.data.vertices)
    print("STATS top", _g.most_common(30), "modifiers", collections.Counter(m_.type for o in bpy.data.objects for m_ in o.modifiers))
    print("STATS drivers/handlers", len(bpy.app.handlers.frame_change_pre), len(bpy.app.handlers.frame_change_post))
    sys.exit(0)
bpy.ops.render.render(animation=True)
print("RENDERED", scene.frame_start, scene.frame_end, "->", outdir)
