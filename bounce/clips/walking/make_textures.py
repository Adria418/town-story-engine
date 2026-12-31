"""NEVER STOP WALKING pictures: python make_textures.py (assets/textures/wk_*.png)"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "assets")
T = os.path.join(R, "textures")
F = lambda s: ImageFont.truetype(os.path.join(R, "fonts", "Montserrat-900.ttf"), s)

# the rolling road: 48 studs long (u, repeats) x 44 wide (v); v = 0 is the near edge (y = +22)
P = 40; W, H = 48 * P, 44 * P
a = np.asarray(Image.open(T + "/asphalt_col.jpg").convert("L").resize((12 * P, 12 * P))).astype(float)
a = np.tile(a, (4, 4))[:H, :W]; a = (a - a.mean()) * .5
base = np.stack([a + c for c in (92, 96, 108)], -1)
im = Image.fromarray(np.clip(base, 0, 255).astype("uint8")); d = ImageDraw.Draw(im, "RGBA")
for x in range(0, 48, 24):                                         # belt seams: two thin lines, hardly noticed at first
    d.rectangle([x * P, 0, x * P + 7, H], fill=(52, 54, 62, 190)); d.rectangle([x * P + 8, 0, x * P + 11, H], fill=(140, 144, 156, 90))
yv = lambda y: int((22 - y) * P)
for y in (19.6, 1.6):                                              # white edge lines of the street
    d.rectangle([0, yv(y) - 9, W, yv(y) + 9], fill=(236, 236, 232, 235))
for k in range(4):                                                 # yellow dashes in the middle of the street
    d.rounded_rectangle([(k * 12 + 2.6) * P, yv(10.6) - 14, (k * 12 + 9.4) * P, yv(10.6) + 14], 5, fill=(250, 196, 40, 245))
r = random.Random(5)
def crack(x, y, n, ang):
    pts = [(x, y)]
    for i in range(n):
        ang += r.uniform(-.75, .75); s = r.uniform(12, 26); x += s * math.cos(ang); y += s * math.sin(ang); pts.append((x, y))
        if r.random() < .22 and n > 5: crack(x, y, n // 3, ang + r.choice((-1, 1)) * 1.0)
    for ox in (-W, 0, W):
        q = [(px + ox, py) for px, py in pts]
        d.line([(px + 2, py + 2) for px, py in q], fill=(150, 154, 166, 70), width=2); d.line(q, fill=(34, 35, 42, 225), width=3)
for i in range(15):
    crack(r.uniform(0, W), r.uniform(60, H - 60), r.randint(5, 11), r.uniform(0, 6.3))
im.save(T + "/wk_belt.png")

def label(name, text, bg, fg="#ffffff", w=1000, h=250, s=170, grad=True):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    f = F(s)
    while d.textlength(text, font=f) > w * .86: s -= 4; f = F(s)
    d.text((w / 2 + 5, h / 2 + 7), text, font=f, fill="#00000055" if 0 else tuple(int(c * .55) for c in im.getpixel((3, 3))), anchor="mm"); d.text((w / 2, h / 2), text, font=f, fill=fg, anchor="mm"); im.save(T + "/%s.png" % name)
label("wk_slow", "SLOW", "#35b14c"); label("wk_fast", "FAST", "#ff9f1a"); label("wk_faster", "FASTER", "#e6302e"); label("wk_faster_on", "FASTER", "#ff5a4a")
label("wk_grandma", "GRANDMA'S HOUSE", "#fff4e6", "#b8326e", 1200, 220, 150)
label("wk_milo", "MILO'S HOUSE", "#fff4e6", "#c43a26", 1200, 220, 150)
label("wk_rule", "KEEP WALKING", "#ffd23e", "#1c1c22", 1200, 260, 170)
im = Image.new("RGB", (800, 1200), "#b51f2a"); d = ImageDraw.Draw(im)
d.rounded_rectangle([50, 50, 750, 1150], 40, outline="#f2c14e", width=16)
for i, t in enumerate(("HOW TO", "GET", "MORE", "STEPS")): d.text((400, 300 + i * 180), t, font=F(150), fill="#ffe08a", anchor="mm")
im.save(T + "/wk_cover.png")
im = Image.new("RGB", (800, 1200), "#fbf3df"); d = ImageDraw.Draw(im)
for i in range(16): d.rounded_rectangle([90, 120 + i * 62, 90 + (620 if i % 4 != 3 else 380), 138 + i * 62], 8, fill="#a89c86")
im.save(T + "/wk_page.png")
# the kid's crayon drawing: a wall with a town on both sides, everybody walking
im = Image.new("RGB", (1000, 760), "#fffdf5"); d = ImageDraw.Draw(im); r = random.Random(8)
def cr(pts, c, w=12):
    for k in range(3): d.line([(x + r.uniform(-4, 4), y + r.uniform(-4, 4)) for x, y in pts], fill=c, width=w - k * 3, joint="curve")
for i in range(40): cr([(20 + i * 24, 590), (30 + i * 24, 720)], "#7a7f8c", 13)
for i in range(18): cr([(470, 110 + i * 27), (530, 118 + i * 27)], "#8d8f98", 22)
def hs(x, c, rf):
    for i in range(9): cr([(x + 6, 420 + i * 17), (x + 134, 424 + i * 17)], c, 16)
    cr([(x - 14, 414), (x + 70, 320), (x + 154, 414), (x - 14, 414)], rf, 18); cr([(x, 414), (x, 580), (x + 140, 580), (x + 140, 414)], "#3b2a22", 9)
    cr([(x + 52, 580), (x + 52, 500), (x + 92, 500), (x + 92, 580)], "#6b3a20", 12)
hs(40, "#ff8dbb", "#c2356b"); hs(800, "#7cc4f5", "#2f5fc4")
def man(x, c, s):
    d.ellipse([x - 24, 396, x + 24, 444], outline="#222222", width=8, fill="#ffd94a"); cr([(x, 446), (x, 520)], c, 16); cr([(x, 520), (x - 22, 580)], "#222222", 9); cr([(x, 520), (x + 26, 580)], "#222222", 9); cr([(x, 466), (x + 34 * s, 490)], "#222222", 9); d.arc([x - 12, 412, x + 12, 434], 10, 170, fill="#222222", width=5)
for x, c in ((250, "#e6302e"), (330, "#35b14c"), (410, "#8f5bd8")): man(x, c, 1)
for x, c in ((600, "#ff9f1a"), (680, "#e6302e"), (755, "#2f7fd1")): man(x, c, 1)
d.ellipse([60, 40, 170, 150], fill="#ffd23e"); cr([(300, 60), (360, 40), (400, 66)], "#5aa6f2", 12); cr([(640, 80), (720, 50), (770, 86)], "#5aa6f2", 12)
im.save(T + "/wk_drawing.png")
