"""Keuzeblad 14 dec: 3 titelstijlen + 3 algemene profielfoto's."""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import maak as M
from maak import A, INK, HIER
R = random.Random(11)
FB = lambda n: ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", n)
FI = lambda n: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", n)
FP = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", n)
RED = (178, 28, 30)


def basis():  # thumbnail zonder titel
    src = open(HIER / "maak.py", encoding="utf-8").read()
    img = Image.open(HIER / "liggend/afbeeldingen/dorp.png").convert("RGB").resize((1280, 720)).convert("RGBA")
    return img


def boer(img):
    M.R.seed(5); d = ImageDraw.Draw(img); d.ellipse((780, 660, 1160, 735), fill=(70, 55, 35, 200))
    px, py, ps = 960, 712, 560
    A.poppetje(img, px, py, ps, 1.0, M.R, dict(tuniek=(140, 120, 80), riem=(90, 70, 40)), None, None, kijk=0, armL=(150, 120), armR=(30, 60), adem=False)
    d = ImageDraw.Draw(img); M.kap(d, px, py, ps, 1); hr = ps * .16; hy = py - ps * .848
    d.line((px - hr * .55, hy - hr * .12, px - hr * .15, hy - hr * .3), fill=INK, width=9); d.line((px + hr * .15, hy - hr * .3, px + hr * .55, hy - hr * .12), fill=INK, width=9)
    d.line([(px - hr * .35 + k * hr * .09, hy + hr * .5 + (6 if k % 2 else -6)) for k in range(9)], fill=INK, width=8)
    M.zweet(d, px + hr * 1.15, hy - hr * .2, 22); M.rat(d, 760, 700, 34, 1)
    return img, (px, hy, hr)


def stijl_a():  # rode schuine banier met zwarte Impact-letters
    img, _ = boer(basis()); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(0, 60), (820, 20), (840, 190), (0, 230)], fill=RED + (255,), outline=INK, width=6)
    d.text((40, 125), "YOU WOULDN'T LAST", font=FI(96), fill=(255, 255, 255), anchor="lm", stroke_width=4, stroke_fill=INK)
    d.polygon([(30, 235), (430, 220), (440, 340), (40, 355)], fill=INK)
    d.text((60, 290), "ONE DAY", font=FI(104), fill=(255, 214, 64), anchor="lm")
    img.alpha_composite(lay.rotate(2, resample=Image.BICUBIC)); return img


def stijl_b():  # tekstballon uit de mond van de boer
    img, (px, hy, hr) = boer(basis()); d = ImageDraw.Draw(img)
    bx0, by0, bx1, by1 = 40, 40, 760, 330
    d.rounded_rectangle((bx0 + 8, by0 + 10, bx1 + 8, by1 + 10), 60, fill=(0, 0, 0, 110))
    d.rounded_rectangle((bx0, by0, bx1, by1), 60, fill=(255, 255, 255), outline=INK, width=8)
    d.polygon([(640, by1 - 6), (720, by1 - 6), (px - hr * 1.1, hy + hr * .2)], fill=(255, 255, 255), outline=INK)
    d.line((640, by1 - 2, 720, by1 - 2), fill=(255, 255, 255), width=10)
    d.text((400, 130), "I WOULDN'T LAST", font=FB(66), fill=INK, anchor="mm")
    d.text((400, 240), "ONE DAY HERE", font=FB(84), fill=RED, anchor="mm"); return img


def stijl_c():  # stempel: grote rode 'ROUGH'-stempel + kleine zwarte regel
    img, _ = boer(basis()); lay = Image.new("RGBA", (760, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((10, 10, 750, 290), 22, fill=(245, 236, 215, 225), outline=RED + (255,), width=16)
    d.text((380, 95), "1 DAY HERE =", font=FB(76), fill=RED + (255,), anchor="mm")
    d.text((380, 210), "YOU'RE DONE", font=FB(88), fill=RED + (255,), anchor="mm")
    for k in range(70):  # stempel-slijtage
        x, y = R.randint(0, 760), R.randint(0, 300); r = R.randint(2, 7); d.ellipse((x - r, y - r, x + r, y + r), fill=(0, 0, 0, 0))
    lay = lay.rotate(-8, resample=Image.BICUBIC, expand=True)
    w = Image.new("RGBA", lay.size, (255, 255, 255, 0)); img.alpha_composite(lay, (30, 30)); return img


def rond(im, S=420):
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S, S), fill=255); o = Image.new("RGBA", (S, S), (0, 0, 0, 0)); o.paste(im.resize((S, S)), (0, 0), m); return o


def prof_1():  # zandloper in inkt op rood
    S = 800; img = Image.new("RGBA", (S, S), (126, 22, 26, 255)); d = ImageDraw.Draw(img); c = S // 2
    d.rectangle((210, 150, 590, 200), fill=(120, 80, 45), outline=INK, width=12); d.rectangle((210, 600, 590, 650), fill=(120, 80, 45), outline=INK, width=12)
    for x in (240, 560): d.line((x, 200, x, 600), fill=INK, width=14)
    d.polygon([(260, 200), (540, 200), (c + 18, c), (c + 18, c + 4), (540, 600), (260, 600), (c - 18, c + 4), (c - 18, c)], fill=(248, 244, 232), outline=INK, width=12)
    d.polygon([(330, 260), (470, 260), (c + 10, c - 10), (c - 10, c - 10)], fill=(214, 172, 90))
    d.polygon([(c, 470), (520, 588), (280, 588)], fill=(214, 172, 90)); d.line((c, c, c, 580), fill=(214, 172, 90), width=6)
    M.zweet(d, 620, 300, 34); return img


def prof_2():  # stokpoppetje met verband om het hoofd (geen koning)
    S = 800; img = Image.new("RGBA", (S, S), (126, 22, 26, 255)); s = 1000; x, y = 400, 430 + s * .848
    A.poppetje(img, x, y, s, 1.0, random.Random(2), dict(tuniek=(140, 120, 80), riem=(90, 70, 40)), None, None, kijk=0, armL=(115, 100), armR=(65, 80), adem=False)
    d = ImageDraw.Draw(img); hr = s * .16; hy = y - s * .848
    d.chord((x - hr * 1.02, hy - hr * 1.02, x + hr * 1.02, hy + hr * 1.02), 200, 340, fill=(250, 250, 245), outline=INK, width=10)
    d.line((x - hr * .9, hy - hr * .45, x + hr * .9, hy - hr * .45), fill=INK, width=6)
    d.rectangle((x + hr * .35, hy - hr * .95, x + hr * .6, hy - hr * .55), fill=(205, 60, 60))
    for sx in (-1, 1): d.line((x + sx * hr * .55, hy - hr * .14, x + sx * hr * .15, hy - hr * .3), fill=INK, width=14)
    d.line([(x - hr * .4 + k * hr * .1, hy + hr * .5 + (8 if k % 2 else -8)) for k in range(9)], fill=INK, width=12)
    return img


def prof_3():  # rood lakzegel met HWR in handschrift
    S = 800; img = Image.new("RGBA", (S, S), (236, 224, 196, 255)); d = ImageDraw.Draw(img); rr = random.Random(4)
    pts = [(400 + math.cos(a) * (330 + rr.randint(-22, 22)), 400 + math.sin(a) * (330 + rr.randint(-22, 22))) for a in [k * math.pi / 18 for k in range(36)]]
    d.polygon(pts, fill=(160, 26, 30), outline=INK, width=10); d.ellipse((130, 130, 670, 670), outline=(120, 16, 20), width=14)
    d.text((400, 400), "HWR", font=FP(210), fill=(240, 205, 120), anchor="mm", stroke_width=4, stroke_fill=(90, 10, 14)); return img


if __name__ == "__main__":
    th = [stijl_a(), stijl_b(), stijl_c()]; pr = [prof_1(), prof_2(), prof_3()]
    W = 640 * 3 + 80; o = Image.new("RGB", (W, 360 + 80 + 420 + 120), (245, 245, 245)); d = ImageDraw.Draw(o); f = FB(46)
    for i, t in enumerate(th):
        t.convert("RGB").save(HIER / f"thumb-{'ABC'[i]}.png"); o.paste(t.convert("RGB").resize((640, 360)), (20 + i * 660, 70)); d.text((20 + i * 660, 10), "ABC"[i], font=f, fill=INK)
    for i, p in enumerate(pr):
        p.convert("RGB").save(HIER / f"profiel-{i + 1}.png"); r = rond(p); o.paste(r, (130 + i * 660, 520), r); d.text((20 + i * 660, 460), str(i + 1), font=f, fill=INK)
    o.save(HIER / "keuze.jpg", quality=90); print("klaar")
