"""SUSPECT: makes every picture used in the sets/props (photos, yearbook page, posters, clippings) from a lineup
render of the cast.  python make_textures.py <lineup.png>  ->  assets/textures/sus_*.png"""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT = os.path.join(ROOT, "assets", "textures")
FONT = os.path.join(ROOT, "assets", "fonts", "Montserrat-900.ttf")
FONT8 = os.path.join(ROOT, "assets", "fonts", "Montserrat-800.ttf")
LINE = Image.open(sys.argv[1]).convert("RGB")
R = random.Random(7)
# lineup centres (x) of each character, row 1 / row 2 (see the lineup picture)
ROW1 = ["desmond", "coach", "mayor", "lunchlady", "teacher", "detective", "dad", "principal", "noob"]
ROW2 = ["farmer", "doctor", "chef"]
POS = {n: (185 + 254 * i, 60) for i, n in enumerate(ROW1)}
POS.update({n: (1708 + 254 * i, 610) for i, n in enumerate(ROW2)})


def f(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT8, size)


def head(name, w=240, h=300):
    """head + shoulders of a character, on a dark night backdrop."""
    cx, top = POS[name]
    asp = h / w
    cw = 250
    im = LINE.crop((cx - cw // 2, top, cx + cw // 2, top + int(cw * asp)))
    bg = Image.new("RGB", im.size, (40, 46, 58))
    ref = LINE.getpixel((5, 5))
    px = im.load()
    mask = Image.new("L", im.size, 255)
    mp = mask.load()
    for y in range(im.size[1]):
        for x in range(im.size[0]):
            r, g, b = px[x, y]
            if abs(r - ref[0]) + abs(g - ref[1]) + abs(b - ref[2]) < 14:
                mp[x, y] = 0
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    bg.paste(im, (0, 0), mask)
    return bg.resize((w, h))


def grade(im, kind="night"):
    im = im.convert("RGB")
    if kind == "night":
        im = ImageEnhance.Color(im).enhance(0.55)
        im = Image.blend(im, Image.new("RGB", im.size, (40, 60, 90)), 0.25)
    elif kind == "sepia":
        g = ImageOps.grayscale(im)
        im = ImageOps.colorize(g, (40, 26, 14), (236, 214, 170))
    im = ImageEnhance.Contrast(im).enhance(1.15)
    px = im.load()
    for k in range(im.size[0] * im.size[1] // 9):                        # film grain
        x, y = R.randrange(im.size[0]), R.randrange(im.size[1])
        r, g, b = px[x, y]
        d = R.randint(-26, 26)
        px[x, y] = (max(0, min(255, r + d)), max(0, min(255, g + d)), max(0, min(255, b + d)))
    vig = Image.new("L", im.size, 0)
    ImageDraw.Draw(vig).ellipse((-im.size[0] * 0.25, -im.size[1] * 0.2, im.size[0] * 1.25, im.size[1] * 1.2), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(im.size[0] // 6))
    return Image.composite(im, Image.new("RGB", im.size, (8, 8, 12)), vig)


def save(im, name):
    im.save(os.path.join(OUT, name))


def photo(name, out, kind="night", stamp=None):
    im = grade(head(name, 480, 600), kind)
    d = ImageDraw.Draw(im)
    if stamp:
        d.text((18, 560), stamp, font=f(22, False), fill=(255, 140, 60))
    for k in range(14):                                                    # rain spots on the print
        x, y, r = R.randrange(480), R.randrange(600), R.randint(3, 9)
        d.ellipse((x - r, y - r, x + r, y + r), outline=(200, 210, 225), width=1)
    save(im, out)


def scribble(d, box, rng):
    x0, y0, x1, y1 = box
    pts = []
    for k in range(40):
        pts.append((rng.uniform(x0, x1), rng.uniform(y0, y1)))
    d.line(pts, fill=(10, 10, 12), width=9, joint="curve")
    d.line([(x0, y0), (x1, y1)], fill=(10, 10, 12), width=12)
    d.line([(x1, y0), (x0, y1)], fill=(10, 10, 12), width=12)


def main():
    photo("noob", "sus_photo_me.png", stamp="FRI 11:52 PM")
    for i, n in enumerate(["principal", "teacher", "lunchlady", "mayor", "coach"]):
        photo(n, "sus_photo_v%d.png" % (i + 1), stamp="FRIDAY")
    photo("principal", "sus_photo_principal.png", stamp="FRIDAY")
    # the back of Milo's photo
    im = Image.new("RGB", (480, 600), (226, 220, 204))
    d = ImageDraw.Draw(im)
    for k in range(3000):
        x, y = R.randrange(480), R.randrange(600)
        d.point((x, y), fill=(200, 192, 174))
    for i, line in enumerate(("YOU HAVE", "3 DAYS.")):
        tw = d.textlength(line, font=f(86))
        for j in range(3):
            d.text(((480 - tw) / 2 + R.uniform(-2, 2), 150 + i * 120 + R.uniform(-2, 2)), line, font=f(86),
                   fill=(150 + j * 15, 12, 18))
    for k in range(6):                                                     # drips
        x = R.randrange(80, 400)
        d.line([(x, 250 + R.randrange(120)), (x, 330 + R.randrange(160))], fill=(140, 10, 16), width=4)
    save(im, "sus_photo_back.png")
    # the yearbook page: CLASS OF 1996, 4 x 3 grid; the five victims scratched out; dad clean; the detective
    # half-hidden at the end of the back row
    W, H = 1600, 1040
    pg = Image.new("RGB", (W, H), (232, 222, 196))
    d = ImageDraw.Draw(pg)
    for k in range(9000):
        d.point((R.randrange(W), R.randrange(H)), fill=(214, 202, 172))
    d.text((W / 2 - d.textlength("CLASS OF 1996", font=f(64)) / 2, 30), "CLASS OF 1996", font=f(64), fill=(60, 40, 26))
    order = [["farmer", "desmond", "chef", "detective"],                    # back row
             ["principal", "dad", "teacher", "doctor"],
             ["lunchlady", "coach", "mayor", None]]
    victims = {"principal", "teacher", "lunchlady", "mayor", "coach"}
    rng = random.Random(3)
    for r, row in enumerate(order):
        for c, n in enumerate(row):
            x, y = 110 + c * 360, 130 + r * 300
            if n is None:
                d.rectangle((x, y, x + 230, y + 230), fill=(40, 30, 22))
                d.text((x + 115 - d.textlength("NO PHOTO", font=f(30)) / 2, y + 98), "NO PHOTO", font=f(30), fill=(200, 180, 150))
                d.text((x + 115 - d.textlength("?. ?????", font=f(26, False)) / 2, y + 242), "?. ?????", font=f(26, False), fill=(70, 50, 34))
                continue
            ph = grade(head(n, 230, 230), "sepia")
            pg.paste(ph, (x, y))
            d.rectangle((x - 3, y - 3, x + 233, y + 233), outline=(90, 70, 50), width=3)
            lab = {"noob": "M.", "dad": "R. WEST", "detective": "J. CROW"}.get(n, n[:1].upper() + ". " + "SMITH JONES LEE "
                                                                              "PARK HILL".split()[(r * 4 + c) % 5])
            d.text((x + 115 - d.textlength(lab, font=f(26, False)) / 2, y + 242), lab, font=f(26, False), fill=(70, 50, 34))
            if n in victims:
                scribble(d, (x + 20, y + 20, x + 210, y + 210), rng)
    save(pg, "sus_yearbook.png")
    # MISSING poster, rules sign, banner, notice
    im = Image.new("RGB", (480, 600), (236, 232, 220))
    d = ImageDraw.Draw(im)
    d.text((240 - d.textlength("MISSING", font=f(92)) / 2, 20), "MISSING", font=f(92), fill=(180, 20, 20))
    im.paste(grade(head("principal", 300, 300), "night"), (90, 140))
    for i, t in enumerate(("PRINCIPAL HARRIS", "LAST SEEN FRIDAY NIGHT", "CALL THE POLICE")):
        d.text((240 - d.textlength(t, font=f(30, False)) / 2, 460 + i * 44), t, font=f(30, False), fill=(30, 30, 34))
    save(im.filter(ImageFilter.GaussianBlur(0.6)), "sus_missing.png")
    for name, size, lines, bg, fg in (
            ("sus_rules.png", (600, 440), ["NO SMOKING", "ALL ROOMS", "ARE RECORDED"], (40, 44, 52), (230, 230, 230)),
            ("sus_banner.png", (1800, 320), ["GO WOLVES!"], (30, 50, 110), (240, 200, 60)),
            ("sus_notice.png", (480, 600), ["NOTICE", "SCHOOL CLOSES", "EARLY ON", "FRIDAYS"], (236, 230, 210), (40, 40, 40)),
            ("sus_oldstuff.png", (660, 240), ["OLD STUFF"], (150, 112, 70), (40, 26, 16)),
            ("sus_note_friday.png", (360, 300), ["EVERY", "FRIDAY?"], (250, 230, 120), (40, 30, 20)),
            ("sus_note_10y.png", (420, 270), ["10 YEARS", "SAME CLASS?"], (250, 230, 120), (160, 20, 20)),
            ("sus_poster1.png", (480, 640), ["SPACE", "HERO", "III"], (20, 30, 70), (250, 200, 60)),
            ("sus_poster2.png", (440, 560), ["BLOCK", "BUILDERS"], (130, 30, 30), (250, 240, 220)),
            ("sus_calendar.png", (360, 440), ["OCTOBER", "FRI 13"], (240, 236, 226), (150, 20, 20))):
        im = Image.new("RGB", size, bg)
        d = ImageDraw.Draw(im)
        fs = int(min(size[1] / (len(lines) + 0.8), size[0] / max(len(t) for t in lines) * 1.4))
        for i, t in enumerate(lines):
            tw = d.textlength(t, font=f(fs))
            d.text(((size[0] - tw) / 2, size[1] * 0.08 + i * fs * 1.1), t, font=f(fs), fill=fg)
        save(im, name)
    # newspaper clippings
    for k, (head_t, who) in enumerate((("5TH FRIDAY VANISHING", "teacher"), ("POLICE: 'NO LEADS'", "mayor"))):
        im = Image.new("RGB", (520, 620), (224, 218, 200))
        d = ImageDraw.Draw(im)
        d.text((20, 18), "THE GREY TOWN TIMES", font=f(30, False), fill=(40, 40, 40))
        d.line([(20, 58), (500, 58)], fill=(40, 40, 40), width=3)
        d.text((20, 70), head_t, font=f(40), fill=(20, 20, 20))
        im.paste(grade(head(who, 220, 220), "sepia"), (20, 130))
        for j in range(16):
            ww = R.randint(150, 260) if j < 6 else R.randint(300, 480)
            yy = 140 + j * 28 if j < 6 else 370 + (j - 6) * 24
            xx = 260 if j < 6 else 20
            d.rectangle((xx, yy, xx + min(ww, 500 - xx), yy + 10), fill=(120, 116, 106))
        save(im, "sus_news%d.png" % (k + 1))
    # town map with red circles, an old school photo, family photo, frames
    im = Image.new("RGB", (840, 640), (214, 206, 180))
    d = ImageDraw.Draw(im)
    for k in range(14):
        y = R.randrange(640); d.line([(0, y), (840, y + R.randint(-80, 80))], fill=(250, 248, 240), width=R.randint(8, 18))
        x = R.randrange(840); d.line([(x, 0), (x + R.randint(-80, 80), 640)], fill=(250, 248, 240), width=R.randint(8, 18))
    for k in range(30):
        x, y = R.randrange(20, 800), R.randrange(20, 600)
        d.rectangle((x, y, x + 30, y + 22), fill=(170, 160, 140))
    for k in range(5):
        x, y = R.randrange(80, 760), R.randrange(80, 560)
        d.ellipse((x - 34, y - 34, x + 34, y + 34), outline=(200, 20, 20), width=7)
        d.text((x - 10, y - 18), "X", font=f(30), fill=(200, 20, 20))
    d.text((300, 590), "GREY TOWN", font=f(36), fill=(60, 50, 40))
    save(im, "sus_map.png")
    sp = Image.new("RGB", (720, 520), (60, 46, 30))
    for i, n in enumerate(["principal", "dad", "teacher", "coach", "lunchlady", "mayor"]):
        sp.paste(grade(head(n, 220, 220), "sepia"), (14 + (i % 3) * 236, 20 + (i // 3) * 250))
    save(sp, "sus_photo_school.png")
    fam = Image.new("RGB", (560, 440), (50, 40, 30))
    fam.paste(grade(head("dad", 260, 400), "night"), (10, 20)); fam.paste(grade(head("noob", 260, 400), "night"), (290, 20))
    save(fam, "sus_family.png")
    save(grade(head("dad", 440, 340), "sepia"), "sus_frame0.png")
    save(grade(head("noob", 440, 340), "night"), "sus_frame1.png")
    print("textures done")


main()
