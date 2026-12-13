"""History Was Rough, nieuwe stijl (13 dec 2026): profielfoto + banner met onze eigen stokpoppetjes (anim.py van de Volga-proef).
Gebruik: python maak_branding.py -> avatar.png (800x800), banner.png (2560x1440)
"""
import sys, random, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HIER = Path(__file__).parent
sys.path.insert(0, str(HIER.parents[2] / "geschiedenis" / "proef-volga"))
import anim as A

INK = A.INK
F = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", n)
R = random.Random(3)


def hoed(img, x, y, s, soort, kijk=1):
    d = ImageDraw.Draw(img); hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.022))
    if soort == "helm":            # vikinghelm, rond met neusstuk (geen hoorns: die droegen ze niet)
        d.chord((x - hr * 1.08, hy - hr * 1.15, x + hr * 1.08, hy + hr * 0.6), 180, 360, fill=(150, 150, 140), outline=INK, width=lw)
        d.line((x - hr * 1.08, hy - hr * 0.28, x + hr * 1.08, hy - hr * 0.28), fill=INK, width=lw)
        d.rectangle((x + kijk * hr * 0.35 - hr * 0.07, hy - hr * 0.3, x + kijk * hr * 0.35 + hr * 0.07, hy + hr * 0.12), fill=(150, 150, 140), outline=INK, width=max(2, lw // 2))
    elif soort == "ridder":        # topfhelm met kijkspleet
        d.rounded_rectangle((x - hr * 1.05, hy - hr * 1.1, x + hr * 1.05, hy + hr * 1.0), radius=hr * 0.35, fill=(170, 172, 168), outline=INK, width=lw)
        d.rectangle((x - hr * 0.75, hy - hr * 0.15, x + hr * 0.75, hy + hr * 0.02), fill=INK)
        d.line((x, hy + hr * 0.15, x, hy + hr * 0.9), fill=INK, width=max(2, lw // 2))
    elif soort == "kap":           # boer met kap
        d.chord((x - hr * 1.12, hy - hr * 1.15, x + hr * 1.12, hy + hr * 0.9), 180, 360, fill=(120, 110, 70), outline=INK, width=lw)
        d.polygon([(x - kijk * hr * 0.9, hy - hr * 0.5), (x - kijk * hr * 1.6, hy - hr * 0.1), (x - kijk * hr * 1.0, hy + hr * 0.1)], fill=(120, 110, 70), outline=INK)
    elif soort == "kroon":
        p = [(x - hr * 0.8, hy - hr * 0.75), (x - hr * 0.8, hy - hr * 1.35), (x - hr * 0.4, hy - hr * 1.0), (x, hy - hr * 1.45), (x + hr * 0.4, hy - hr * 1.0), (x + hr * 0.8, hy - hr * 1.35), (x + hr * 0.8, hy - hr * 0.75)]
        d.polygon(p, fill=(222, 180, 60), outline=INK, width=lw)


def figuur(img, x, y, s, kl, hd, baard=None, kijk=1, armL=(100, 95), armR=(80, 85), t=1.0, boek=False):
    base = "tulband" if hd == "tulband" else ("haar" if hd == "haar" else None)
    A.poppetje(img, x, y, s, t, R, kl, base, baard, kijk=kijk, armL=armL, armR=armR, adem=False, boek=boek, schrijf=0.6 if boek else 0)
    if hd not in ("tulband", "haar", None): hoed(img, x, y, s, hd, kijk)


VIKING = dict(tuniek=(84, 104, 126), riem=(70, 50, 35))
RIDDER = dict(tuniek=(150, 40, 40), riem=(200, 170, 70))
BOER = dict(tuniek=(140, 120, 80), riem=(90, 70, 40))
KONING = dict(tuniek=(90, 50, 120), riem=(222, 180, 60))


def avatar():
    S = 800; img = Image.new("RGBA", (S, S), (236, 224, 196, 255))
    pap = A.BG["perkament"].crop((240, 0, 960, 720)).resize((S, S)).convert("RGBA")
    img.alpha_composite(pap)
    d = ImageDraw.Draw(img)
    # vikinghoofd groot in beeld, bezorgd kijkend; zweetdruppel = 'rough'
    figuur(img, 400, 1180, 900, VIKING, "helm", baard=(205, 150, 70), kijk=1, armL=(120, 100), armR=(60, 80))
    d = ImageDraw.Draw(img)
    hr = 900 * 0.16; hy = 1180 - 900 * 0.848
    dx, dy = 400 + hr * 1.05, hy - hr * 0.1
    d.polygon([(dx, dy - 26), (dx - 14, dy + 6), (dx + 14, dy + 6)], fill=(150, 200, 235), outline=INK)
    d.ellipse((dx - 14, dy - 8, dx + 14, dy + 20), fill=(150, 200, 235), outline=INK, width=3)
    d.line((dx - 12, dy + 4, dx + 10, dy + 4), fill=(150, 200, 235), width=6)
    return img.convert("RGB")


def banner():
    W, H = 2560, 1440
    bg = Image.open(HIER / "afbeeldingen" / "banner.png").convert("RGB").resize((W, int(W * 720 / 1280)), Image.BICUBIC)
    img = bg.crop((0, (bg.height - H) // 2, W, (bg.height - H) // 2 + H)).convert("RGBA")
    # veilige zone (alle apparaten): 1546x423 in het midden -> y 508..931
    v = Image.new("RGBA", img.size, (0, 0, 0, 0)); dv = ImageDraw.Draw(v)
    dv.rounded_rectangle((680, 515, 1880, 705), radius=40, fill=(245, 236, 214, 185)); img.alpha_composite(v.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.text((1280, 585), "History Was Rough", font=F(120), fill=INK, anchor="mm")
    d.text((1280, 668), "Real history, drawn simply.", font=F(44), fill=(90, 60, 40), anchor="mm")
    y = 925; s = 210
    figuur(img, 570, y - 30, s, BOER, "kap", baard=None, kijk=1, armL=(150, 120), armR=(-60, -110))           # zwaait
    figuur(img, 700, y - 34, s, VIKING, "helm", baard=(205, 150, 70), kijk=1)
    figuur(img, 1680, y - 30, s, A.IBN, "tulband", baard=(60, 45, 35), kijk=-1, boek=True, armL=(120, 10), armR=(95, -10))
    figuur(img, 1815, y - 40, s, RIDDER, "ridder", kijk=-1, armL=(100, 95), armR=(30, -60))
    figuur(img, 1945, y - 32, s * 1.05, KONING, "kroon", baard=(120, 110, 100), kijk=-1)
    return img.convert("RGB")


if __name__ == "__main__":
    avatar().save(HIER / "avatar.png"); banner().save(HIER / "banner.png")
    print("klaar")
