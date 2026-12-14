"""Nieuwe huisstijl voor het finance-kanaal (14 dec 2026): 3 naamkeuzes, elk met profielfoto (800x800) en banner (2560x1440;
alles belangrijks in het midden 1546x423). Zelfde stokpop-stijl als de proef-short (kanalen/blackswanvault/proef-costco-short)."""
import sys, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HIER = Path(__file__).parent
import importlib.util
_spec = importlib.util.spec_from_file_location("proefanim", HIER.parent / "proef-costco-short" / "anim.py")
P = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(P)
A, INK, hand, hotdog, kaart, vuist, haar, gezicht = P.A, P.INK, P.hand, P.hotdog, P.kaart, P.vuist, P.haar, P.gezicht
W, H = 2560, 1440; X0, Y0, X1, Y1 = 507, 508, 2053, 931
NAVY, GROEN, GEEL = (24, 44, 92), (40, 170, 90), (255, 214, 64)
FI = lambda n: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", int(n))
NAMEN = [("MONEY IS SNEAKY", "WE SHOW YOU THE CATCH"), ("SNEAKY MONEY", "WE SHOW YOU THE CATCH"), ("THE HIDDEN CATCH", "WHERE THE MONEY REALLY COMES FROM")]


def achtergrond(w, h):
    img = Image.new("RGBA", (w, h), NAVY + (255,)); d = ImageDraw.Draw(img); f = FI(h * .09)
    for j, y in enumerate(range(-40, h + 80, int(h * .13))):
        for x in range(-60 + (j % 2) * 90, w + 100, 180): d.text((x, y), "$", font=f, fill=(34, 58, 112))
    return img


def logo(n=800):
    """dollarteken met boevenmasker en loerende ogen = 'sneaky money'"""
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.ellipse((0, 0, n - 1, n - 1), fill=GROEN, outline=INK, width=int(n * .03))
    d.text((n / 2, n * .53), "$", font=FI(n * .82), fill=(255, 255, 255), anchor="mm", stroke_width=int(n * .02), stroke_fill=INK)
    my = n * .43; d.rounded_rectangle((n * .16, my - n * .08, n * .84, my + n * .08), radius=int(n * .07), fill=INK)
    for sx in (-1, 1):
        cx = n / 2 + sx * n * .16
        d.ellipse((cx - n * .065, my - n * .05, cx + n * .065, my + n * .05), fill=(255, 255, 255))
        d.ellipse((cx - n * .065, my - n * .025, cx - n * .005, my + n * .035), fill=INK)          # ogen loeren opzij
    return img


def titel(img, cx, cy, naam, slogan, s=1.0):
    d = ImageDraw.Draw(img); f1, f2 = FI(150 * s), FI(66 * s)
    w1 = d.textlength(naam, font=f1); w2 = d.textlength(slogan, font=f2)
    d.rectangle((cx - w1 / 2 - 50 * s, cy - 125 * s, cx + w1 / 2 + 50 * s, cy + 55 * s), fill=(255, 255, 255), outline=INK, width=8)
    d.text((cx, cy - 35 * s), naam, font=f1, fill=INK, anchor="mm")
    d.rectangle((cx - w2 / 2 - 34 * s, cy + 55 * s, cx + w2 / 2 + 34 * s, cy + 160 * s), fill=GROEN, outline=INK, width=8)
    d.text((cx, cy + 108 * s), slogan, font=f2, fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=INK)


def banner(naam, slogan):
    img = achtergrond(W, H)
    lg = logo(330); img.alpha_composite(lg, (X0 + 10, int((Y0 + Y1) / 2 - 165)))
    titel(img, (X0 + 360 + X1) / 2, (Y0 + Y1) / 2 - 10, naam, slogan, .82 if len(naam) > 13 else .9)
    # zijkanten (alleen op tv/pc zichtbaar): klant met kaart links, hotdog aan een haak rechts
    s = 560; x, y = 190, 1260; armR = (-10, -60)
    A.poppetje(img, x, y, s, 1.0, A.boil(1.0), P.KLANT, None, None, kijk=1, armL=(100, 95), armR=armR, adem=False)
    d = ImageDraw.Draw(img); haar(d, x, y, s, (92, 60, 36), 1); gezicht(d, x, y, s, "blij", 1.0, 1)
    hx, hy, _ = hand(x, y, s, 1.0, armR, "R"); kaart(d, hx, hy, s, 1.0); vuist(d, hx, hy, s)
    d.line((2290, 0, 2290, 640), fill=(230, 230, 236), width=5)
    d.arc((2264, 630, 2316, 690), 0, 180, fill=(190, 190, 200), width=9); d.line((2316, 660, 2316, 632), fill=(190, 190, 200), width=9)
    hotdog(d, 2290, 712, 900, 6)
    return img


def banner_tekst(naam, slogan):
    """eigenaar 14 dec: 'banner alleen de tekst met achtergrond'"""
    img = achtergrond(W, H); titel(img, W / 2, (Y0 + Y1) / 2 - 10, naam, slogan, 1.0); return img


if __name__ == "__main__" and "--gekozen" in sys.argv:
    banner_tekst(*NAMEN[0]).convert("RGB").save(HIER / "banner-gekozen.jpg", quality=92)
    b = Image.open(HIER / "banner-gekozen.jpg"); b.crop((X0, Y0, X1, Y1)).save(HIER / "banner-gekozen-midden.jpg", quality=90); print("klaar"); raise SystemExit

if __name__ == "__main__":
    lg = logo(); lg.save(HIER / "profiel.png")
    for k, (n, s) in enumerate(NAMEN, 1): banner(n, s).convert("RGB").save(HIER / f"banner-{k}.jpg", quality=92)
    # keuzeblad: per optie de banner zoals op een telefoon (alleen het midden) + rond profielfotootje
    rij = []
    for k in range(1, 4):
        b = Image.open(HIER / f"banner-{k}.jpg").resize((1280, 720)).convert("RGBA")
        o = Image.new("RGBA", (1280, 820), (250, 250, 250, 255)); o.alpha_composite(b, (0, 0))
        d = ImageDraw.Draw(o); o.alpha_composite(lg.resize((80, 80)), (20, 730))
        d.text((120, 770), f"{k}. {NAMEN[k - 1][0].title()}", font=FI(48), fill=INK, anchor="lm")
        d.rectangle((X0 / 2, Y0 / 2, X1 / 2, Y1 / 2), outline=(255, 60, 60), width=3)       # rood kader = wat een telefoon toont
        rij.append(o)
    vel = Image.new("RGB", (1280, 820 * 3), "white")
    for k, o in enumerate(rij): vel.paste(o.convert("RGB"), (0, 820 * k))
    vel.save(HIER / "keuze.jpg", quality=85); print("klaar")
