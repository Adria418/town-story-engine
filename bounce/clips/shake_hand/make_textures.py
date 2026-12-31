"""NEVER SHAKE HIS HAND pictures: python make_textures.py (writes assets/textures/sh_*.png)"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets", "textures")
FD = os.path.join(T, "..", "fonts")
F9 = os.path.join(FD, "Montserrat-900.ttf")


def font(s, kid=False):
    return ImageFont.truetype(os.path.join(FD, "Fredoka-var.ttf") if kid else F9, s)


def text(d, cx, y, s, t, col, w=None, kid=False):
    while w and d.textlength(t, font=font(s, kid)) > w:
        s -= 4
    d.text((cx, y), t, font=font(s, kid), fill=col, anchor="mm")


def new(w, h, c):
    im = Image.new("RGB", (w, h), c); return im, ImageDraw.Draw(im)


def save(im, n):
    im.save(os.path.join(T, "sh_%s.png" % n))


def hands(d, cx, cy, k=1.0, a="#f5cd30", b="#e8a27a"):
    """two blocky hands shaking"""
    for s, c, sl in ((-1, a, "#d9332b"), (1, b, "#2f6fe0")):
        x0, x1 = sorted((cx + s * 260 * k, cx + s * 120 * k)); d.rectangle([x0, cy - 62 * k, x1, cy + 62 * k], fill=sl, outline="#1b1b22", width=int(9 * k))
        x0, x1 = sorted((cx + s * 130 * k, cx - s * 55 * k)); d.rounded_rectangle([x0, cy - 48 * k, x1, cy + 48 * k], int(26 * k), fill=c, outline="#1b1b22", width=int(9 * k))
    for i in range(3):
        d.rounded_rectangle([cx - (52 - i * 36) * k, cy - 34 * k, cx - (24 - i * 36) * k, cy + 34 * k], int(12 * k), fill=a, outline="#1b1b22", width=int(7 * k))


# the town rule
im, d = new(900, 1100, "#fff3cf"); d.rectangle([14, 14, 885, 1085], outline="#1f6b5a", width=26)
text(d, 450, 140, 130, "TOWN RULE", "#1f6b5a", 780); hands(d, 450, 440, 1.25)
text(d, 450, 700, 130, "SHAKE HANDS", "#22304a", 800); text(d, 450, 850, 170, "= TRADE!", "#d9332b", 800); text(d, 450, 990, 68, "NO TAKE-BACKS", "#22304a", 780); save(im, "rule")
# town notices in place of the last story's signs
im, d = new(900, 560, "#1f6b5a"); d.rectangle([14, 14, 885, 545], outline="#ffd66b", width=16); text(d, 450, 170, 110, "WE TRADE", "#ffffff", 800); text(d, 450, 310, 120, "ANYTHING", "#ffd66b", 800); text(d, 450, 440, 70, "JUST SHAKE!", "#ffffff", 760); save(im, "believe")
im, d = new(900, 420, "#fff3cf"); d.rectangle([10, 10, 889, 409], outline="#d9332b", width=16); text(d, 450, 140, 110, "FLOWERS", "#22304a", 780); text(d, 450, 280, 100, "FOR A SMILE", "#d9332b", 780); save(im, "flowers")
im, d = new(1400, 260, "#6a3fb0"); d.rectangle([10, 10, 1390, 250], outline="#ffd66b", width=12); text(d, 700, 128, 150, "MILO'S CASTLE", "#ffd66b", 1260); save(im, "castle")
im, d = new(1000, 620, "#d9332b"); d.rectangle([16, 16, 983, 603], outline="#ffffff", width=20); text(d, 500, 210, 230, "MILO'S", "#ffffff", 860); text(d, 500, 440, 150, "TRADED!", "#ffd66b", 800); save(im, "milos")
for n, a, b, c in (("trade", "TRADE", "ME!", "#d9332b"), ("socks", "1 SOCK FOR", "A BIKE?", "#2458a8"), ("cat", "MY HAT FOR", "YOUR CAT", "#2e8b47")):
    im, d = new(900, 620, "#fffaf0"); d.rectangle([12, 12, 887, 607], outline=c, width=20); text(d, 450, 200, 170, a, "#222222", 780); text(d, 450, 420, 200, b, c, 780); save(im, "sign_" + n)
# speech bubbles (see-through)
for n, L, c in (("quack", ("QUACK!",), "#f08a00"), ("quack2", ("QUACK", "QUACK!"), "#f08a00"), ("duck", ("HELLO,", "CITIZENS!"), "#2458a8"), ("catch", ("PLAY", "CATCH?"), "#2e8b47")):
    im = Image.new("RGBA", (900, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(330, 480), (520, 480), (400, 630)], fill="#111")
    d.rounded_rectangle([10, 10, 890, 510], 110, fill="#111"); d.rounded_rectangle([34, 34, 866, 486], 92, fill="#ffffff"); d.polygon([(362, 470), (486, 470), (412, 590)], fill="#ffffff")
    if len(L) == 1:
        text(d, 450, 260, 230, L[0], c, 760)
    else:
        text(d, 450, 165, 190, L[0], "#22304a", 760); text(d, 450, 355, 200, L[1], c, 760)
    save(im, "bub_" + n)


# messy little-kid writing: every letter its own size, tilt and height
def messy(im, x, y, s, t, col, seed, maxw):
    r = random.Random(seed); X = x
    for ch in t:
        if ch == " ":
            X += s * .42; continue
        k = int(s * r.uniform(.86, 1.16)); f = font(k, True); w = int(f.getlength(ch)) + 1
        g = Image.new("RGBA", (k * 2, k * 2), (0, 0, 0, 0)); ImageDraw.Draw(g).text((k, k), ch, font=f, fill=col, anchor="mm", stroke_width=max(1, k // 26), stroke_fill=col)
        g = g.rotate(r.uniform(-11, 11), Image.BICUBIC); im.paste(g, (int(X + w / 2 - k), int(y + r.uniform(-.09, .09) * s - k)), g); X += w * .98
    return X


def paper(w, h, c="#f7ecd2", old=26):
    im, d = new(w, h, c); r = random.Random(3)
    for k in range(old):
        x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(20, 90); d.ellipse([x - q, y - q * .7, x + q, y + q * .7], fill="#f1e3c3")
    for y in range(170, h - 40, 92):
        d.line([40, y, w - 40, y], fill="#b9cbe0", width=4)
    d.line([110, 0, 110, h], fill="#e8a0a0", width=4); return im, d


def candle(d, x, y, c):
    d.rectangle([x - 13, y, x + 13, y + 84], fill=c, outline="#22304a", width=4); d.ellipse([x - 14, y - 50, x + 14, y - 2], fill="#ffb01f")


im, d = paper(1000, 1250)
L = (("I TRADE", 118, "#2a4fb0"), ("ALL MY", 118, "#2a4fb0"), ("BIRTHDAYS", 122, "#d9332b"), ("SO MILO CAN", 104, "#2a4fb0"), ("GET BETTER", 116, "#2a4fb0"))
y = 160
for i, (t, s, c) in enumerate(L):
    messy(im, 135, y, s, t, c, i + 5, 820); y += 158
# his drawing: two brothers holding hands, a crossed-out cake
for x, h, c, hat in ((250, 200, "#d9332b", "#2f6fe0"), (430, 140, "#3ba55c", "#d33a2c")):
    b = 1190; d.rectangle([x - h * .17, b - h * .62, x + h * .17, b - h * .25], fill=c, outline="#22304a", width=5); d.rectangle([x - h * .15, b - h * .25, x + h * .15, b], fill="#3b5a9a", outline="#22304a", width=5)
    d.rounded_rectangle([x - h * .17, b - h * .98, x + h * .17, b - h * .62], 12, fill="#f5cd30", outline="#22304a", width=5); d.rectangle([x - h * .19, b - h * 1.05, x + h * .19, b - h * .93], fill=hat)
    for q in (-.07, .07):
        d.ellipse([x + h * q - 5, b - h * .84, x + h * q + 5, b - h * .84 + 10], fill="#111")
    d.arc([x - h * .08, b - h * .82, x + h * .08, b - h * .7], 10, 170, fill="#111", width=5)
d.line([286, 1090, 404, 1112], fill="#22304a", width=16)
d.rectangle([640, 1090, 880, 1190], fill="#ff9fc8", outline="#22304a", width=6); d.rectangle([640, 1080, 880, 1112], fill="#ffffff", outline="#22304a", width=5)
for i, c in enumerate(("#2f6fe0", "#3ba55c", "#ffd23c")):
    candle(d, 690 + i * 70, 1000, c)
d.line([600, 980, 920, 1215], fill="#d9332b", width=22); d.line([920, 980, 600, 1215], fill="#d9332b", width=22)
save(im, "page")
im, d = paper(1000, 1250)
for i, (t, c) in enumerate((("PAID", "#6b5a44"), ("1 LAUGH", "#6b5a44"), ("2 DREAMS", "#6b5a44"), ("A SUMMER", "#6b5a44"), ("MY NAME", "#6b5a44"), ("ONE SONG", "#6b5a44"))):
    messy(im, 150, 170 + i * 180, 104, t, c, i + 40, 800); d.line([140, 180 + i * 180, 640, 172 + i * 180], fill="#8a2a22", width=9) if i else None
save(im, "page_l")
# the calendar where his birthday is always crossed out
im, d = new(900, 1000, "#fffaf0"); d.rectangle([0, 0, 900, 230], fill="#d9332b"); text(d, 450, 115, 130, "BIRTHDAYS", "#ffffff", 820)
for j in range(5):
    for i in range(5):
        x, y = 40 + i * 166, 262 + j * 144; d.rectangle([x, y, x + 150, y + 128], outline="#9fb0c4", width=5); text(d, x + 30, y + 26, 34, str(j * 5 + i + 1), "#6b7a90")
        if (i, j) in ((1, 0), (3, 1), (0, 2), (4, 2), (1, 3), (3, 4)):
            d.rectangle([x + 40, y + 74, x + 112, y + 112], fill="#ff9fc8", outline="#22304a", width=4); d.rectangle([x + 70, y + 48, x + 80, y + 74], fill="#2f6fe0"); d.ellipse([x + 67, y + 32, x + 83, y + 50], fill="#ffb01f")
x, y = 40 + 2 * 166, 262 + 2 * 144
d.rectangle([x - 6, y - 6, x + 156, y + 134], fill="#ffe9a8", outline="#d9332b", width=10); text(d, x + 75, y + 68, 62, "BRO", "#22304a")
d.line([x - 4, y - 4, x + 154, y + 132], fill="#d9332b", width=16); d.line([x + 154, y - 4, x - 4, y + 132], fill="#d9332b", width=16); save(im, "calendar")
im, d = new(2200, 360, "#6a3fb0"); d.rectangle([12, 12, 2187, 347], outline="#ffd66b", width=14)
for i, ch in enumerate("HAPPY BIRTHDAY!"):
    text(d, 150 + i * 137, 180 + (14 if i % 2 else -14), 190, ch, ("#ffffff", "#ffd66b", "#ff9fc8", "#9adcff", "#a6e88a")[i % 5])
save(im, "banner")
# bakery label, sack of potatoes
im, d = new(700, 400, "#e8cf9c"); d.rectangle([12, 12, 687, 387], outline="#6b4527", width=14); text(d, 350, 200, 120, "POTATOES", "#6b4527", 620); save(im, "potato")
# stained glass for the castle hall
for n, bg, shape in (("glass_a", ("#3f7be0", "#5aa0f0", "#2a56b8"), "sun"), ("glass_b", ("#b03a8f", "#d65aa8", "#7f2a78"), "heart")):
    im, d = new(500, 1000, "#1b1b22"); r = random.Random(8)
    for j in range(10):
        for i in range(5):
            d.polygon([(i * 100 + 5, j * 100 + 5), (i * 100 + 95, j * 100 + 5), (i * 100 + 95, j * 100 + 95), (i * 100 + 5, j * 100 + 95)], fill=r.choice(bg)); d.line([i * 100, j * 100, i * 100 + 100, j * 100 + 100], fill="#1b1b22", width=8)
    if shape == "sun":
        for k in range(12):
            a = k * math.pi / 6; d.polygon([(250 + 130 * math.cos(a - .13), 420 + 130 * math.sin(a - .13)), (250 + 225 * math.cos(a), 420 + 225 * math.sin(a)), (250 + 130 * math.cos(a + .13), 420 + 130 * math.sin(a + .13))], fill="#ffd23c", outline="#1b1b22")
        d.ellipse([130, 300, 370, 540], fill="#ffb01f", outline="#1b1b22", width=10)
    else:
        for x in (150, 350):
            d.ellipse([x - 105, 300, x + 105, 510], fill="#ff5a6a", outline="#1b1b22", width=8)
        d.polygon([(62, 455), (438, 455), (250, 690)], fill="#ff5a6a"); d.rectangle([150, 330, 350, 480], fill="#ff5a6a")
    d.rectangle([0, 0, 499, 999], outline="#1b1b22", width=14); save(im, n)
print("ok")
