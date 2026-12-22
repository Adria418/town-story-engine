"""The Stranger's faces (the shadow story): narrow glowing yellow eyes that never blink, a jagged scar over his left
eye, stubble, and a crooked smirk as his resting face.

    python tools/stranger_faces.py  -> assets/avatars_classic/stranger/faces/<expression>.png (+ face.png = neutral)

Same drawing kit as tools/noob_faces.py.

One image per expression name the engine uses (assets/generated/faces/*.png). The renderer looks in the
avatar's own faces/ folder first, so the noob never gets the regular cast's faces.
Layout: the face the user sent (2026-12-21), on a 256 px classic decal.
"""
import math
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "avatars_classic", "stranger", "faces")
K = 4                    # draw at 4x, then shrink (smooth edges)
INK, BLUE, PINK, RED = (21, 21, 21, 255), (79, 195, 255, 255), (255, 123, 147, 255), (232, 57, 43, 255)
BLUSH = (255, 120, 120, 90)
# The user's face (2026-12-21): two tiny dots far apart (right one a bit higher), a long thick flat mouth just
# under them, running almost the whole face width and tilted up to the right.
L, R, Y, M = 92, 168, 104, 146          # eye x left/right, eye y (middle), mouth y (middle)
TILT = 0
X0, X1 = 100, 160                       # mouth ends
B = Y - 22                              # eyebrow y


def P(x, y):
    return (x * K, y * K)


def ty(x, y):
    """Apply the face's tilt: y at x (left lower, right higher)."""
    return y + TILT - 2 * TILT * (x - L) / (R - L)


def draw(kind):
    im = Image.new("RGBA", (256 * K, 256 * K), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def line(pts, w=7, c=INK):
        pts = [P(x, ty(x, y)) for x, y in pts]
        d.line(pts, fill=c, width=w * K, joint="curve")
        for p in (pts[0], pts[-1]):
            r = w * K / 2
            d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=c)

    def oval(cx, cy, rx, ry, c=INK):
        cy = ty(cx, cy)
        d.ellipse([*P(cx - rx, cy - ry), *P(cx + rx, cy + ry)], fill=c)

    def dot(x, y, rx=4.5, ry=4.5):
        oval(x, y, rx, ry)

    def curve(x1, y1, cx, cy, x2, y2, w=7, c=INK):
        line([((1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t * t * x2,
               (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t * t * y2) for t in [i / 24 for i in range(25)]], w, c)

    def poly(pts, c=INK):
        return [P(x, ty(x, y)) for x, y in pts]

    def drop(x, y, s, c=BLUE):
        pts = []
        for i in range(25):
            t = i / 24
            pts.append(((1 - t) ** 2 * x + 2 * (1 - t) * t * (x + s * 1.1) + t * t * x,
                        (1 - t) ** 2 * (y - s * 1.7) + 2 * (1 - t) * t * y + t * t * (y + s)))
        for i in range(25):
            t = i / 24
            pts.append(((1 - t) ** 2 * x + 2 * (1 - t) * t * (x - s * 1.1) + t * t * x,
                        (1 - t) ** 2 * (y + s) + 2 * (1 - t) * t * y + t * t * (y - s * 1.7)))
        d.polygon(poly(pts), fill=c)

    def eyes(dy=0, r=4.5):
        for x in (L, R):                                   # narrow glowing slits, dark rim, never blinking
            oval(x, Y + dy, 17, 7.5)
            oval(x, Y + dy, 14, 4.8, (255, 224, 90, 255))
            oval(x, Y + dy, 3, 4.2, (40, 30, 0, 255))
        line([(L - 18, B + 8), (L + 14, B + 12)], 6); line([(R - 14, B + 12), (R + 18, B + 8)], 6)   # heavy brows

    def blush():
        for x in (L - 8, R + 8):
            oval(x, Y + 14, 13, 7, BLUSH)

    def worried_brows():
        line([(L - 12, B + 6), (L + 10, B)], 5)
        line([(R - 10, B), (R + 12, B + 6)], 5)

    def angry_brows(w=6):
        line([(L - 14, B), (L + 12, B + 11)], w)
        line([(R - 12, B + 11), (R + 14, B)], w)

    def wobble(y, w=6):
        xs = [X0 + 10 + i * (X1 - X0 - 20) / 10 for i in range(11)]
        line([(x, y + (3 if i % 2 == 0 else -4)) for i, x in enumerate(xs)], w)

    def open_d(y, depth, tongue=True):  # big wide open "D" mouth
        a, b = X0 + 8, X1 - 8
        pts = [(a, y - 6), (b, y - 6)] + [((1 - t) ** 2 * b + 2 * (1 - t) * t * (a + b) / 2 + t * t * a,
                                            (1 - t) ** 2 * (y - 6) + 2 * (1 - t) * t * (y + depth) + t * t * (y - 6))
                                           for t in [i / 24 for i in range(25)]]
        d.polygon(poly(pts), fill=INK)
        if tongue:
            mask = Image.new("L", im.size, 0)
            ImageDraw.Draw(mask).polygon(poly(pts), fill=255)
            tg = Image.new("RGBA", im.size, (0, 0, 0, 0))
            cx = (a + b) / 2
            cy = ty(cx, y + depth * .3)
            ImageDraw.Draw(tg).ellipse([*P(cx - 24, cy), *P(cx + 24, cy + 20)], fill=PINK)
            im.paste(tg, (0, 0), Image.composite(tg, Image.new("RGBA", im.size), mask).split()[3])

    k = kind
    if k in ("neutral", "blank"):
        eyes()
        if k == "neutral":
            curve(X0, M + 4, 140, M + 4, X1 + 6, M - 8, 6)       # crooked smirk
    elif k == "talk":
        eyes(); oval(133, M + 4, 16, 10)
    elif k == "happy":
        eyes(); curve(X0 + 6, M - 6, 133, M + 22, X1 - 6, M - 6, 8)
    elif k == "blushing":
        eyes(); blush(); curve(X0 + 24, M - 2, 133, M + 12, X1 - 24, M - 2, 7)
    elif k in ("grin", "joy"):
        if k == "joy":
            curve(L - 8, Y + 3, L, Y - 8, L + 8, Y + 3, 5); curve(R - 8, Y + 3, R, Y - 8, R + 8, Y + 3, 5)
        else:
            eyes(-1, 5)
        open_d(M, 40)
    elif k == "love":
        for x in (L, R):  # tiny red hearts for eyes
            oval(x - 4, Y - 3, 5, 5, RED); oval(x + 4, Y - 3, 5, 5, RED)
            d.polygon(poly([(x - 9, Y - 1), (x + 9, Y - 1), (x, Y + 9)]), fill=RED)
        blush(); curve(X0 + 6, M - 6, 133, M + 22, X1 - 6, M - 6, 8)
    elif k == "shock":
        eyes(-2, 6); oval(133, M + 6, 9, 12)
    elif k in ("scream", "terror"):
        eyes(-2, 6.5); worried_brows()
        oval(133, M + 10, 18, 22)
        if k == "terror":
            drop(226, B + 4, 9)
    elif k == "worried":
        eyes(0, 5); worried_brows(); wobble(M); drop(228, B + 2, 9)
    elif k == "sad":
        eyes(2)
        line([(L - 12, B + 8), (L + 10, B + 2)], 5); line([(R - 10, B + 2), (R + 12, B + 8)], 5)
        curve(X0 + 20, M + 10, 133, M - 10, X1 - 20, M + 10, 8)
    elif k in ("teary", "cry", "sob"):
        eyes(2)
        line([(L - 12, B + 8), (L + 10, B + 2)], 5); line([(R - 10, B + 2), (R + 12, B + 8)], 5)
        if k == "sob":
            open_d(M + 4, 24, tongue=False)
        else:
            curve(X0 + 20, M + 10, 133, M - 10, X1 - 20, M + 10, 8)
        drop(L + 2, Y + 16, 6)
        if k != "teary":
            drop(R - 2, Y + 18, 6)
    elif k in ("angry", "furious"):
        eyes(2, 5); angry_brows(7 if k == "furious" else 6)
        if k == "furious":
            wobble(M + 4, 7)
        else:
            line([(X0 + 16, M + 4), (X1 - 16, M + 4)], 8)
    elif k in ("smug", "evil"):
        for x in (L, R):
            line([(x - 8, Y), (x + 8, Y)], 5)
        if k == "evil":
            angry_brows(5)
        curve(X0 + 10, M + 2, 150, M + 10, X1, M - 14, 8)
    elif k == "sus":
        line([(L - 8, Y), (L + 8, Y)], 5); dot(R, Y - 1, 5.5, 5.5); line([(R - 12, B - 2), (R + 14, B - 8)], 5)
        line([(X0 + 30, M + 3), (X1 - 20, M - 3)], 8)
    elif k == "sleep":
        curve(L - 8, Y, L, Y + 6, L + 8, Y, 5); curve(R - 8, Y, R, Y + 6, R + 8, Y, 5)
        oval(133, M + 2, 7, 5)
    elif k == "pain":
        line([(L - 8, Y - 6), (L + 6, Y), (L - 8, Y + 6)], 5); line([(R + 8, Y - 6), (R - 6, Y), (R + 8, Y + 6)], 5)
        wobble(M)
    elif k == "dizzy":
        for x in (L, R):
            pts = [(x + math.cos(a) * a * 1.4, Y + math.sin(a) * a * 1.4) for a in [i * .25 for i in range(30)]]
            line(pts, 3)
        line([(X0 + 10, M - 4), (X1 - 10, M + 6)], 8)
        oval(160, M + 12, 10, 11, PINK)
    elif k == "derp":
        dot(L, Y + 5, 3.5, 3.5); dot(R, Y - 4, 6, 6); line([(X0, M), (X1, M)], 8)
        cx = 168
        d.pieslice([*P(cx - 10, ty(cx, M) - 9), *P(cx + 10, ty(cx, M) + 15)], 0, 180, fill=PINK)
    else:
        raise SystemExit("no stranger face for " + k)
    SCAR = (196, 92, 92, 255)
    line([(L - 6, B - 22), (L - 2, B), (L + 4, Y + 4), (L + 8, Y + 34)], 5, SCAR)      # the scar, forehead to cheek
    for i in range(5):
        yy = B - 16 + i * 13
        xx = L - 4 + i * 3
        line([(xx - 6, yy - 2), (xx + 6, yy + 2)], 3, SCAR)                            # stitch marks
    import random
    rnd = random.Random(7)
    for _ in range(70):                                                                 # stubble
        x = rnd.uniform(90, 170); y = rnd.uniform(M + 12, 188)
        if abs(x - 130) / 40 + (y - (M + 12)) / 80 < 1.05:
            oval(x, y, 1.4, 1.4, (60, 60, 66, 170))
    return im.resize((256, 256), Image.LANCZOS)


NAMES = sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(ROOT, "assets", "generated", "faces"))
               if f.endswith(".png")) + ["derp"]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in NAMES:
        draw(n).save(os.path.join(OUT, n + ".png"))
    draw("neutral").save(os.path.join(os.path.dirname(OUT), "face.png"))
    sheet = Image.new("RGBA", (128 * len(NAMES), 150), (156, 163, 175, 255))
    sd = ImageDraw.Draw(sheet)
    for i, n in enumerate(NAMES):
        sheet.alpha_composite(draw(n).resize((128, 128)), (i * 128, 0))
        sd.text((i * 128 + 6, 132), n, fill=(0, 0, 0, 255))
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    sheet.convert("RGB").save(os.path.join(ROOT, "out", "stranger_faces.jpg"))
    print("stranger faces:", len(NAMES))
