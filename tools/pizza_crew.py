"""Builder Brothers Pizza (the user's brand for every pizza in every video, 2026-12-30).

    python tools/pizza_crew.py logo <picture>    cut the logo out of the user's picture -> assets/textures/bb_*.png
    python tools/pizza_crew.py                   build the only two employees: pizza_worker (him), rosa_pizza (her)

Uniform for everyone: red collared shirt, black neck, button line, black waistband, black pants, red ROBLOX visor.
The scooter and the boxes are props: bounce/render/creatures_pizza.py (bb_scooter, bb_box, bb_box_closed)."""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from remix_character import AV, FRONT, fill, paint_body, rgb, where  # noqa: E402

TEX = os.path.join(ROOT, "assets", "textures")
RED, RED_D, RED_L, INK, PANTS, YEL = "#E0160C", "#A80D07", "#F0281A", "#111111", "#24272B", "#F5CD30"


# ---------------------------------------------------------------- pictures
def logo(src):
    im = Image.open(src).convert("RGB")
    a = np.array(im).astype(int)
    solid = Image.fromarray(((a.min(2) < 225) * 255).astype(np.uint8))
    box = solid.filter(ImageFilter.MedianFilter(5)).getbbox()
    im = im.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6))
    m = im.copy()
    for xy in ((0, 0), (m.width - 1, 0), (0, m.height - 1), (m.width - 1, m.height - 1), (m.width // 2, m.height - 1)):
        ImageDraw.floodfill(m, xy, (255, 0, 255), thresh=70)
    al = Image.fromarray((~(np.array(m) == (255, 0, 255)).all(2) * 255).astype(np.uint8))
    al = al.filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    im.putalpha(al)
    im.save(os.path.join(TEX, "bb_logo.png"))

    def put(base, w, cx, cy):
        g = im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)
        base.paste(g, (int(cx - g.width / 2), int(cy - g.height / 2)), g)
    s = Image.new("RGB", (1024, 1024), "#EDEDE8")                                  # a side of the scooter's box
    d = ImageDraw.Draw(s)
    d.rounded_rectangle((90, 70, 934, 954), 40, fill="#F26A1B")
    d.rounded_rectangle((112, 92, 912, 932), 30, outline="#FFC08A", width=6)
    put(s, 740, 512, 500)
    s.save(os.path.join(TEX, "bb_side.png"))
    c = Image.new("RGB", (1024, 1024), "#F4EFE4")                                  # lid of the pizza box
    d = ImageDraw.Draw(c)
    d.rectangle((26, 26, 998, 998), outline="#E0241B", width=26)
    d.rectangle((64, 64, 960, 960), outline="#2E8B47", width=12)
    put(c, 800, 512, 480)
    f = ImageFont.truetype(font(), 62)
    d.text((512, 880), "HOT & FRESH!", font=f, fill="#E0241B", anchor="mm")
    c.save(os.path.join(TEX, "bb_lid.png"))
    pizza()
    print("logo", im.size)


def font():
    import glob
    fs = sorted(glob.glob(os.path.join(ROOT, "assets", "fonts", "**", "*.ttf"), recursive=True))
    return next((f for f in fs if "Montserrat-900" in f), fs[0])


def pizza():
    rng = np.random.default_rng(7)
    n = 1024
    y, x = np.mgrid[0:n, 0:n] / n * 2 - 1
    r, t = np.hypot(x, y), np.arctan2(y, x)
    wob = r + .012 * np.sin(t * 9) + .008 * np.sin(t * 23 + 1)
    img = np.zeros((n, n, 3)); img[:] = rgb("#D9963E")
    img[wob < .9] = rgb("#B9301A")
    img[wob < .865] = rgb("#F6C244")
    noise = np.array(Image.fromarray((rng.random((90, 90)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)) / 255
    img += ((noise - .5) * 38)[..., None]
    img[(noise > .74) & (wob < .84)] = rgb("#FFE08A")
    img[(noise < .2) & (wob < .82)] = rgb("#E2902A")
    pim = Image.fromarray(img.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(pim)
    for R, k, o in ((.0, 1, 0), (.36, 6, .3), (.68, 12, .1)):
        for i in range(k):
            a = 2 * math.pi * i / k + o + rng.uniform(-.1, .1)
            cx, cy, q = (R * math.cos(a) + 1) * n / 2, (R * math.sin(a) + 1) * n / 2, 66
            d.ellipse((cx - q, cy - q + 6, cx + q, cy + q + 6), fill="#8E2314")
            d.ellipse((cx - q, cy - q, cx + q, cy + q), fill="#C8321E")
            d.ellipse((cx - q + 9, cy - q + 9, cx + q - 9, cy + q - 9), fill="#DB4A2C")
            for _ in range(5):
                u, v = rng.uniform(-34, 34, 2)
                d.ellipse((cx + u - 7, cy + v - 7, cx + u + 7, cy + v + 7), fill="#B82A18")
    for i in range(4):
        a = math.pi * i / 4 + .2
        d.line((n / 2 - 480 * math.cos(a), n / 2 - 480 * math.sin(a), n / 2 + 480 * math.cos(a), n / 2 + 480 * math.sin(a)), fill="#A8641E", width=7)
    pim.save(os.path.join(TEX, "bb_pizza.png"))


# ---------------------------------------------------------------- the uniform
def zig(u, k, amp, seed=0.0):
    """jagged cloth-fold edge"""
    return amp * (np.abs(((u * k + seed) % 1) - .5) * 2) * (.55 + .45 * np.sin(u * 7 + seed * 5))


def uniform(skin):
    def paint(part, pos, nrm):
        n = len(pos)
        x, y, z = pos[:, 0], pos[:, 1], pos[:, 2]
        f = FRONT(nrm)
        if part == "Torso":
            col = fill(n, RED)
            face = np.abs(nrm[:, 2]) > .6
            col = where(face & (1 - np.abs(x) < .1 + zig(y, 2.6, .42, .2)) & (y < .45), fill(n, "#C2110A"), col)       # side folds
            col = where(face & (1 - np.abs(x) < .02 + zig(y, 2.6, .3, .35)) & (y < .3), fill(n, RED_D), col)
            col = where(np.abs(nrm[:, 0]) > .6, fill(n, "#C2110A"), col)
            ax = np.abs(x)
            neck = f & (y > .5 + ax * 1.5)
            low_ = np.where(ax < .36, .5 + ax * .62, .7232 - (ax - .36) * 2.1)              # the collar's lower edge: up, then down to a point
            flap = lambda g: f & (ax < .5 + g) & (y > low_ - g * 1.5) & (y <= .5 + ax * 1.5 + .03)   # noqa: E731
            col = where(flap(.03), fill(n, "#7A0804"), col)
            col = where(flap(0), fill(n, RED_L), col)
            col = where(neck, fill(n, INK), col)
            col = where((nrm[:, 1] > .6) & (np.hypot(x, z * 1.2) < .5), fill(n, INK), col)
            col = where(f & (ax < .018) & (y < .5), fill(n, "#5E0502"), col)                         # button line
            col = where(y < -.82, fill(n, INK), col)                                                  # waistband
        elif "Arm" in part:
            col = fill(n, RED)
            u = x + z
            col = where((y > .72 - zig(u, 2.2, .3, .1)), fill(n, "#C2110A"), col)
            col = where((y < -.16 + zig(u, 2.6, .34, .4)), fill(n, "#C2110A"), col)
            col = where((y < -.2 + zig(u, 2.6, .2, .4)), fill(n, RED_D), col)
            col = where(y < -.2, fill(n, INK), col)
            col = where(y < -.245, fill(n, skin), col)
        else:
            col = fill(n, PANTS)
            col = where((np.abs(nrm[:, 0]) > .6) & (np.abs(z) < .02), fill(n, "#15171A"), col)
            col = where(f & (np.abs(y + .1) < .014 + zig(x, 2, .03)), fill(n, "#17191C"), col)          # knee crease
            col = where(y < -.8, fill(n, "#0E0F11"), col)                                              # shoes
            col = where(y < -.93, fill(n, "#3A3E44"), col)
        return col
    return paint


def visor(rad=.665, low=.30, lift=0.0):
    """the red ROBLOX visor: a band that is taller at the front, a closed top, a short brim with a black underside.
    Texture bb_visor.png: left 3/4 = the band all the way round (front in the middle), right side = swatches."""
    V, N, U, F = [], [], [], []

    def quad(p, nr, uv):
        i = len(V); V.extend(p); N.extend(nr); U.extend(uv); F.extend([[i, i + 1, i + 2], [i, i + 2, i + 3]])
    sw = lambda i: (.80 + .1 * (i % 2), .25 if i < 2 else .75)      # 0 red, 1 black, 2 dark red, 3 light red
    seg = 56
    top = lambda a: low + .30 + .11 * math.cos(a) + lift
    bot = lambda a: low - .02 * math.cos(a) + lift
    P = lambda a, r, y: [r * math.sin(a), y, -r * math.cos(a)]
    for i in range(seg):
        a0, a1 = -math.pi + 2 * math.pi * i / seg, -math.pi + 2 * math.pi * (i + 1) / seg
        u0, u1 = .75 * (1 - i / seg), .75 * (1 - (i + 1) / seg)
        n0, n1 = [math.sin(a0), .1, -math.cos(a0)], [math.sin(a1), .1, -math.cos(a1)]
        quad([P(a0, rad, bot(a0)), P(a1, rad, bot(a1)), P(a1, rad * .97, top(a1)), P(a0, rad * .97, top(a0))], [n0, n1, n1, n0],
             [(u0, 1.0), (u1, 1.0), (u1, 0.0), (u0, 0.0)])
        i0 = len(V)                                                                   # top
        V.extend([[0, low + .36 + lift, 0], P(a0, rad * .97, top(a0)), P(a1, rad * .97, top(a1))]); N.extend([[0, 1, 0]] * 3); U.extend([sw(0)] * 3)
        F.append([i0, i0 + 1, i0 + 2])
    k = 18                                                                           # brim
    for i in range(k):
        a0, a1 = -1.15 + 2.3 * i / k, -1.15 + 2.3 * (i + 1) / k
        out = lambda a: rad + .34 * max(0, math.cos(a * 1.366)) ** .6
        dy = lambda a: -.07 * max(0, math.cos(a * 1.366))
        A, B = P(a0, rad - .02, bot(a0) + .06), P(a1, rad - .02, bot(a1) + .06)
        C, D = P(a1, out(a1), bot(a1) + .03 + dy(a1)), P(a0, out(a0), bot(a0) + .03 + dy(a0))
        quad([A, B, C, D], [[0, .95, -.3]] * 4, [sw(3)] * 4)
        lo = lambda p: [p[0], p[1] - .06, p[2]]
        quad([lo(D), lo(C), lo(B), lo(A)], [[0, -1, 0]] * 4, [sw(1)] * 4)
        quad([D, C, lo(C), lo(D)], [[math.sin(a0), 0, -math.cos(a0)]] * 4, [sw(1)] * 4)
    # wind every face along its normal
    v, nn = np.array(V, float), np.array(N, float)
    for f in F:
        g = np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[0]])
        if g @ nn[f].sum(0) < 0:
            f[1], f[2] = f[2], f[1]
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    return dict(verts=v.tolist(), normals=nn.tolist(), uvs=[list(q) for q in U], faces=F)


def visor_tex(path):
    im = Image.new("RGBA", (2048, 256), RED)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 226, 1536, 256), fill=INK)                                       # black edge under the band
    d.rectangle((0, 208, 1536, 226), fill="#B8100A")
    f = ImageFont.truetype(font(), 150)
    t = Image.new("RGBA", (900, 200), (0, 0, 0, 0)); ImageDraw.Draw(t).text((450, 100), "ROBLOX", font=f, fill=INK, anchor="mm")
    t = t.resize((560, 200), Image.LANCZOS)
    im.paste(t, (768 - 280, 12), t)
    for i, c in enumerate((RED, INK, "#B8100A", RED_L)):
        x0, y0 = 1536 + (i % 2) * 205, 0 if i < 2 else 128
        d.rectangle((x0, y0, x0 + 205, y0 + 128), fill=c)
    im.save(path)


CREW = {
    "pizza_worker": dict(hair=None, height=1.12, role="Builder Brothers Pizza worker: the uniform", rad=.665, lift=.12),
    "rosa_pizza": dict(hair="rosa", height=1.08, role="Rosa, the only girl employee of Builder Brothers Pizza: her own hair, classic yellow skin, the uniform", rad=.74, lift=.17),
}


def build(name, sp):
    src, dst = os.path.join(AV, "noob"), os.path.join(AV, name)
    os.makedirs(dst, exist_ok=True)
    data = json.load(open(os.path.join(src, "avatar.json")))
    data["name"], data["height"] = name, sp["height"]
    skin = "#%02X%02X%02X" % tuple(int(round(c * 255)) for c in data["parts"]["Head"]["color"][:3])
    big = Image.open(os.path.join(src, "body.png")).resize((2048, 1024))
    paint_body(data, uniform(skin), big).save(os.path.join(dst, "body.png"))
    shutil.copy(os.path.join(AV, "ben", "face.png"), dst)          # the classic smile; Milo's own faces are only for Milo
    shutil.rmtree(os.path.join(dst, "faces"), ignore_errors=True)
    accs = []
    if sp["hair"]:
        h = json.load(open(os.path.join(AV, sp["hair"], "avatar.json")))
        for a in h["accessories"]:
            shutil.copy(os.path.join(AV, sp["hair"], a["texture"]), dst)
            accs.append(a)
    visor_tex(os.path.join(dst, "acc_visor.png"))
    accs.append(dict(id=0, name=name + " visor", part="Head", texture="acc_visor.png", tint=[1.0, 1.0, 1.0],
                     **visor(sp["rad"], lift=sp.get("lift", 0.0))))
    data["accessories"] = accs
    json.dump(data, open(os.path.join(dst, "avatar.json"), "w"))
    json.dump(dict(name=name, role=sp["role"], height=sp["height"],
                   body_colors={k: skin for k in ("head", "torso", "left_arm", "right_arm", "left_leg", "right_leg")},
                   face="assets/generated/faces_classic/neutral.png", accessories=[], shirt=None, pants=None,
                   built_by="tools/pizza_crew.py"), open(os.path.join(ROOT, "avatars_classic", name + ".json"), "w"), indent=2)
    print("built", name, "skin", skin)


if __name__ == "__main__":
    if sys.argv[1:2] == ["logo"]:
        logo(sys.argv[2])
    else:
        for n_, sp_ in CREW.items():
            build(n_, sp_)
