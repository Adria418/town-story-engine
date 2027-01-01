"""dr_mom: the doctor mom (classic yellow skin, messy brown bun, blue scrubs, stethoscope, badge).
   python tools/doctor_mom.py   -> assets/avatars_classic/dr_mom"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from remix_character import AV, BACK, FRONT, HatMesh, fill, paint_body, rgb, swatches, where
SKIN, BLUE, BLUED, SEAM = "#F5CD30", "#3D93E0", "#2C77C2", "#1F5C9E"
OUT = os.path.join(AV, "dr_mom")


def paint(part, pos, nrm):
    """blue hospital scrubs: V-neck top with short sleeves, chest pocket, two low pockets, drawstring trousers, white shoes"""
    n = len(pos); f, bk = FRONT(nrm), BACK(nrm); x, y = pos[:, 0], pos[:, 1]; ax = np.abs(x); C = lambda c: fill(n, c)
    soft = (1.02 - .07 * np.clip(-y, 0, 1) ** 1.5 + .012 * np.sin(x * 210) * np.sin(y * 210))[:, None]; cloth = np.clip(C(BLUE) * soft, 0, 255)   # fine cloth, a little darker low down
    if part == "Torso":
        col = cloth; w = np.clip((y - .44) * .55, 0, 1)
        col = where(f & (y > .28) & (ax < (y - .28) * .55), C(BLUED), col)                   # V-neck band
        col = where(f & (y > .28) & (np.abs(ax - (y - .28) * .55) < .010), C(SEAM), col)
        col = where(f & (y > .44) & (ax < w), C(SKIN), col); col = where(bk & (y > .86) & (ax < .40), C(BLUED), col)
        bx, by = np.abs(x + .68), np.abs(y - .16)                                          # chest pocket, her left
        col = where(f & (bx < .20) & (by < .19) & ((bx > .186) | (by > .176)), C(SEAM), col); col = where(f & (bx < .186) & (np.abs(y - .27) < .009), C(SEAM), col)
        for s in (-1, 1):                                                                   # low pockets
            px, py = np.abs(x - s * .55), np.abs(y + .58); col = where(f & (px < .29) & (py < .25) & ((px > .276) | (py > .236)), C(SEAM), col); col = where(f & (px < .276) & (np.abs(y + .41) < .009), C(SEAM), col)
        col = where(y < -.94, C(BLUED), col); col = where(np.abs(y + .94) < .010, C(SEAM), col)
        col = where(bk & (ax < .010), C(SEAM), col)
    elif "Arm" in part:
        col = where(y < .18, C(SKIN), cloth); col = where((y >= .18) & (y < .30), C(BLUED), col); col = where(np.abs(y - .30) < .012, C(SEAM), col)
    else:
        out = -x if part == "Left Leg" else x; col = cloth
        col = where(f & (np.abs(x) < .010) & (y > -.6), C(SEAM), col); col = where((y > -.72) & (y < -.60), C(BLUED), col); col = where(np.abs(y + .60) < .012, C(SEAM), col)
        col = where(y < -.72, C("#FFFFFF"), col); col = where(np.abs(y + .72) < .014, C("#B9C4D0"), col); col = where(y < -.93, C("#9FB2C4"), col)
        col = where(f & (np.abs(y + .82) < .022) & (np.abs(x) < .2), C("#F2788F"), col)
    return col


def tube(m, pts, r, s, seg=10):
    P = np.array(pts, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; up = np.array([0, 0, 1.]); R = []
    for p, t in zip(P, T):
        a = np.cross(t, up); a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-3 else np.array([1., 0, 0]); b = np.cross(t, a)
        R.append([(p + r * (math.cos(q) * a + math.sin(q) * b), math.cos(q) * a + math.sin(q) * b) for q in np.linspace(0, 2 * math.pi, seg, endpoint=False)])
    for A, B in zip(R, R[1:]):
        for i in range(seg):
            (a, na), (b, nb), (c, nc), (d, nd) = A[i], A[(i + 1) % seg], B[(i + 1) % seg], B[i]; L = lambda v: [float(k) for k in v]
            m.tri(L(a), L(b), L(c), L(na), L(nb), L(nc), s); m.tri(L(a), L(c), L(d), L(na), L(nc), L(nd), s)


def spline(k, n=14):
    k = np.array(k, float); k = np.vstack([2 * k[0] - k[1], k, 2 * k[-1] - k[-2]]); o = []
    for i in range(1, len(k) - 2):
        for u in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = k[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return o + [k[-2]]


def disc(m, c, r, h, s, seg=28):
    """flat round plate facing forward (-z)"""
    for i in range(seg):
        a, b = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg; p = lambda q, z: [c[0] + r * math.cos(q), c[1] + r * math.sin(q), c[2] + z]; n = lambda q: [math.cos(q), math.sin(q), 0]
        m.tri(p(a, 0), p(b, 0), p(b, -h), n(a), n(b), n(b), s); m.tri(p(a, 0), p(b, -h), p(a, -h), n(a), n(b), n(a), s); m.tri([c[0], c[1], c[2] - h], p(a, -h), p(b, -h), [0, 0, -1], [0, 0, -1], [0, 0, -1], s)


def stethoscope():
    cols = ["#23324A", "#D5DCE4", "#8E9BAA", "#F2788F"]; m = HatMesh(len(cols))
    tube(m, spline([(.40, .14, -.565), (.46, .5, -.565), (.50, .85, -.56), (.52, 1.03, -.44), (.50, 1.06, -.1), (.42, 1.06, .36), (0, 1.07, .56), (-.42, 1.06, .36), (-.50, 1.06, -.1), (-.52, 1.03, -.44), (-.48, .85, -.56), (-.38, .55, -.565), (-.30, .34, -.565)]), .046, 0)
    disc(m, (.40, .04, -.53), .135, .07, 2); disc(m, (.40, .04, -.60), .115, .025, 1); disc(m, (.40, .04, -.625), .075, .012, 0)
    for s in (-1, 1):
        tube(m, spline([(-.30, .35, -.565), (-.30 + s * .08, .22, -.57), (-.30 + s * .10, .04, -.57), (-.30 + s * .05, -.06, -.58)]), .022, 1); disc(m, (-.30 + s * .05, -.07, -.56), .034, .05, 0, 14)
    return m, cols


def badge():
    cols = ["#FFFFFF", "#2F7FE0", "#F5CD30", "#E5484D", "#6B7787", "#5B3A29"]; m = HatMesh(len(cols)); x, y, z = -.78, .13, -.515
    m.box([x, y, z], [.20, .27, .03], 0); m.box([x, y + .11, z - .018], [.20, .06, .012], 1); m.box([x, y + .15, z - .01], [.06, .06, .04], 4)
    m.box([x, y + .025, z - .018], [.085, .085, .012], 2); m.box([x, y + .065, z - .022], [.1, .035, .012], 5); m.box([x, y - .055, z - .018], [.14, .018, .01], 4); m.box([x, y - .09, z - .018], [.10, .018, .01], 4)
    for i, c in ((0, 1), (1, 3)): m.box([-.60 + i * .055, .37, z], [.03, .14, .03], c)      # two pens in the pocket
    return m, cols


def face(path, smile=.62, open_=1., N=512, Z=3, sad=0., gx=0., gy=0., mouth=0.):
    """classic Roblox oval eyes, soft lashes, fine brows, a warm closed smile"""
    S = N * Z; k = S / 256; im = Image.new("RGBA", (S, S), (22, 20, 24, 0)); ink = (26, 20, 24, 255); br = (92, 58, 40, 255)
    from PIL import ImageFilter
    ck = Image.new("RGBA", (S, S), (240, 120, 96, 0)); cd = ImageDraw.Draw(ck)
    for cx in (73, 183): cd.ellipse([(cx - 15) * k, 112 * k, (cx + 15) * k, 130 * k], fill=(240, 120, 96, 120))
    im = Image.alpha_composite(im, ck.filter(ImageFilter.GaussianBlur(5 * k))); d = ImageDraw.Draw(im)
    def line(p, w, c=ink):
        q = [(a * k, b * k) for a, b in p]; d.line(q, fill=c, width=int(w * k), joint="curve")
        for a, b in (q[0], q[-1]): r = w * k / 2; d.ellipse((a - r, b - r, a + r, b + r), fill=c)
    for s, ex in ((-1, 98), (1, 158)):
        ey = 92 + gy * 4; ex0 = ex; ex = ex + gx * 4
        if open_ > .2:
            d.ellipse([(ex - 8.5) * k, (ey - 14.5 * open_) * k, (ex + 8.5) * k, (ey + 14.5 * open_) * k], fill=ink)
            d.ellipse([(ex - 5.6) * k, (ey - 9.5) * k, (ex + .4) * k, (ey - 2.5) * k], fill=(255, 255, 255, 240)); d.ellipse([(ex + 1.5) * k, (ey + 4) * k, (ex + 4.5) * k, (ey + 7) * k], fill=(255, 255, 255, 150))
            line([(ex + s * 5, ey - 11), (ex + s * 10, ey - 14), (ex + s * 14.5, ey - 18)], 3.1); line([(ex + s * 7.5, ey - 6), (ex + s * 12, ey - 7.5), (ex + s * 16.5, ey - 10)], 2.7)
        else: line([(ex - 11 + i * 2.2, ey + 4 * math.sin(math.pi * i / 10)) for i in range(11)], 3.6)
        line([(ex0 + s * (-10 + 22 * u), 92 - 27 - 5.5 * math.sin(math.pi * min(1, u * .8 + .1)) + 3 * u + sad * (13 * u - 7)) for u in np.linspace(0, 1, 12)], 3.4, br)
    if mouth > .05:
        w, h = 13 + 6 * max(0, smile), 4 + 14 * mouth; d.ellipse([(128 - w) * k, (150 - h) * k, (128 + w) * k, (150 + h) * k], fill=ink)
        if mouth > .4: d.ellipse([(128 - w * .55) * k, (150 + h * .25) * k, (128 + w * .55) * k, (150 + h * .9) * k], fill=(226, 92, 96, 255))
    else:
        line([(97 + 62 * u, (140 if smile > 0 else 154) + 38 * smile * (1 - (2 * u - 1) ** 2)) for u in np.linspace(0, 1, 30)], 5.2)
        if smile > .2:
            for ex, s in ((97, -1), (159, 1)): line([(ex + s * 2.5, 137.5), (ex - s * 1, 141)], 4)
    im.resize((N, N), Image.LANCZOS).save(path)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); src = os.path.join(AV, "mom"); data = json.load(open(src + "/avatar.json"))
    data["name"], data["height"] = "dr_mom", 1.16; data["parts"]["Head"]["color"] = [float(v) for v in rgb(SKIN) / 255]
    b = Image.open(src + "/body.png").convert("RGBA"); b = b.resize((2048, 2048 * b.height // b.width), Image.LANCZOS); paint_body(data, paint, b).save(OUT + "/body.png")
    face(OUT + "/face.png"); a = data["accessories"][0]; h = np.array(Image.open(src + "/" + a["texture"]).convert("RGBA")).astype(float)
    Image.fromarray((h * [1.02, .93, .86, 1]).clip(0, 255).astype(np.uint8)).save(OUT + "/" + a["texture"])
    for i, fn in enumerate((stethoscope, badge)):
        m, cols = fn(); t = f"acc_extra{i}.png"; swatches(cols).save(OUT + "/" + t); data["accessories"].append(dict(id=i, name=fn.__name__, part="Torso", texture=t, tint=[1., 1., 1.], verts=m.v, normals=m.n, uvs=m.uv, faces=m.f))
    json.dump(data, open(OUT + "/avatar.json", "w"))
    json.dump(dict(name="dr_mom", role="doctor mom (yellow skin, blue scrubs, stethoscope, badge)", height=1.16, body_colors={k: SKIN for k in ("head", "torso", "left_arm", "right_arm", "left_leg", "right_leg")}, face="assets/avatars_classic/dr_mom/face.png", accessories=[], shirt=None, pants=None, built_by="tools/doctor_mom.py"), open(ROOT + "/avatars_classic/dr_mom.json", "w"), indent=2); print("built dr_mom")
