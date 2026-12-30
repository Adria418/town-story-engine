"""EVERY LIE COMES TRUE textures: python make_textures.py (writes assets/textures/lc_*.png)"""
import math, os, random
from PIL import Image, ImageDraw, ImageFont
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
T = os.path.join(R, "assets", "textures")
F9 = os.path.join(R, "assets", "fonts", "Montserrat-900.ttf")


def text(d, cx, y, s, t, col, w=None):
    f = ImageFont.truetype(F9, s)
    while w and d.textlength(t, font=f) > w:
        s -= 4; f = ImageFont.truetype(F9, s)
    d.text((cx, y), t, font=f, fill=col, anchor="mm")


for n, t, c, f in (("bank", "TOWN BANK", "#1f4d3a", "#ffd66b"), ("bakery", "BAKERY", "#8a3b1e", "#fff0c8"), ("bikes", "BIKES & TOYS", "#2458a8", "#ffffff"),
                   ("post", "POST OFFICE", "#23408a", "#ffffff"), ("hall", "TOWN HALL", "#e9dfc8", "#3a2f22")):
    im = Image.new("RGB", (1400, 260), c); d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 1390, 250], outline=f, width=12); text(d, 700, 128, 150, t, f, 1280); im.save(T + "/lc_sign_%s.png" % n)
im = Image.new("RGB", (1400, 260), "#ffffff"); d = ImageDraw.Draw(im); d.rectangle([0, 0, 1400, 130], fill="#2e8b47")
d.rectangle([0, 0, 1400, 260], fill="#2e8b47"); d.rectangle([12, 12, 1388, 248], outline="#ffffff", width=12)
text(d, 760, 130, 104, "BUILDER BROTHERS PIZZA", "#ffffff", 1100)
g = Image.open(T + "/bb_logo.png"); g = g.resize((280, int(280 * g.height / g.width))); im.paste(g, (20, 22), g); im.save(T + "/lc_sign_pizza.png")
im = Image.new("RGB", (900, 1100), "#fff3cf"); d = ImageDraw.Draw(im); d.rectangle([14, 14, 885, 1085], outline="#b3261e", width=26)
text(d, 450, 150, 130, "DON'T LIE!", "#b3261e", 800); text(d, 450, 290, 88, "IT COMES TRUE", "#22304a", 780)
d.rounded_rectangle([250, 470, 650, 850], 60, fill="#f2c79a")                                                       # a face with its mouth zipped shut
for x in (360, 540):
    d.ellipse([x - 26, 560, x + 26, 640], fill="#111")
d.line([310, 745, 590, 745], fill="#555", width=20)
for x in range(320, 590, 30):
    d.line([x, 722, x, 768], fill="#888", width=10)
d.ellipse([575, 715, 635, 775], fill="#e0aa3e"); text(d, 450, 960, 76, "THINK FIRST", "#22304a", 780); im.save(T + "/lc_rule.png")
im = Image.new("RGB", (800, 1050), "#e8cf9c"); d = ImageDraw.Draw(im); d.rectangle([16, 16, 783, 1033], outline="#5a3a1c", width=14)
text(d, 400, 120, 150, "WANTED", "#5a2a12", 700)
d.rectangle([140, 230, 660, 760], fill="#9fd0ea"); d.rounded_rectangle([250, 400, 550, 720], 50, fill="#f5cd30")
d.pieslice([235, 290, 565, 540], 180, 360, fill="#d9332b"); d.pieslice([330, 290, 470, 540], 180, 360, fill="#ffd23c"); d.rectangle([225, 405, 575, 435], fill="#2f9a44"); d.rectangle([260, 262, 540, 282], fill="#2f6fe0"); d.rectangle([392, 270, 408, 300], fill="#ffd23c")
d.ellipse([300, 510, 324, 534], fill="#111"); d.ellipse([478, 500, 502, 524], fill="#111"); d.line([285, 580, 520, 562], fill="#111", width=14)
text(d, 400, 840, 110, "MILO", "#5a2a12", 700); text(d, 400, 950, 70, "TOOK EVERYTHING", "#5a2a12", 680); im.save(T + "/lc_wanted.png")
im = Image.new("RGB", (900, 560), "#b3261e"); d = ImageDraw.Draw(im); d.rectangle([14, 14, 885, 545], outline="#fff", width=16); text(d, 450, 190, 200, "CLOSED", "#ffffff", 800); text(d, 450, 400, 90, "MILO TOOK IT", "#ffe08a", 780); im.save(T + "/lc_closed.png")
im = Image.new("RGB", (900, 560), "#1f4d3a"); d = ImageDraw.Draw(im); d.rectangle([14, 14, 885, 545], outline="#ffd66b", width=16); text(d, 450, 170, 100, "WE BELIEVE", "#ffffff", 800); text(d, 450, 300, 100, "EVERYTHING", "#ffd66b", 800); text(d, 450, 430, 100, "YOU SAY", "#ffffff", 800); im.save(T + "/lc_believe.png")
im = Image.new("RGB", (640, 300), "#8fcf8a"); d = ImageDraw.Draw(im); d.rectangle([14, 14, 625, 285], outline="#2f7a3f", width=14); d.ellipse([225, 55, 415, 245], fill="#c9efc4", outline="#2f7a3f", width=10); text(d, 320, 150, 150, "$", "#2f7a3f"); im.save(T + "/lc_bill.png")
im = Image.new("RGB", (900, 380), "#ffd7e6"); d = ImageDraw.Draw(im); d.rectangle([10, 10, 889, 369], outline="#ff5a8a", width=16); text(d, 450, 190, 150, "ICE CREAM", "#e0306a", 800); im.save(T + "/lc_ice.png")
im = Image.new("RGB", (500, 200), "#fffaf0"); d = ImageDraw.Draw(im); d.rectangle([6, 6, 493, 193], outline="#b3261e", width=12); text(d, 250, 100, 120, "MILO", "#22304a", 440); im.save(T + "/lc_plate.png")
# cracks in the road: see-through picture
rnd = random.Random(5); n = 1600
im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)


def crack(x, y, a, w, l):
    while l > 0 and w > 2:
        s = rnd.uniform(40, 80); nx, ny = x + math.cos(a) * s, y + math.sin(a) * s
        d.line([x, y, nx, ny], fill=(22, 20, 26, 255), width=int(w)); d.ellipse([nx - w / 2, ny - w / 2, nx + w / 2, ny + w / 2], fill=(22, 20, 26, 255))
        x, y, a, w, l = nx, ny, a + rnd.uniform(-.55, .55), w * .9, l - s
        if rnd.random() < .3:
            crack(x, y, a + rnd.choice((-1, 1)) * rnd.uniform(.5, 1.0), w * .7, l * .6)


for k in range(11):
    crack(n / 2, n / 2, k * 2 * math.pi / 11 + rnd.uniform(-.2, .2), 34, 760)
im.save(T + "/lc_crack.png")
print("ok")
for n, a, b in (("fly", "I CAN", "FLY!"), ("nofly", "OK, I", "CAN'T!")):
    im = Image.new("RGBA", (900, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.polygon([(330, 480), (520, 480), (400, 630)], fill="#111")
    d.rounded_rectangle([10, 10, 890, 510], 110, fill="#111"); d.rounded_rectangle([34, 34, 866, 486], 92, fill="#ffffff"); d.polygon([(362, 470), (486, 470), (412, 590)], fill="#ffffff")
    text(d, 450, 165, 190, a, "#22304a", 760); text(d, 450, 355, 210, b, "#e0241b", 760); im.save(T + "/lc_bub_%s.png" % n)
