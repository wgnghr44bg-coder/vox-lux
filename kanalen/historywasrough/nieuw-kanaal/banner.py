"""YouTube-banner, 3 keuzes (2560x1440; alles belangrijks in het midden 1546x423 = zichtbaar op elk scherm)."""
import math, random
from PIL import Image, ImageDraw, ImageFilter
import keuze as K
from keuze import M, A, INK, HIER, FI, FP, RED
W, H = 2560, 1440; X0, Y0, X1, Y1 = 507, 508, 2053, 931


def perkament():
    r = random.Random(3); img = Image.new("RGBA", (W, H), (236, 224, 196, 255)); d = ImageDraw.Draw(img)
    for _ in range(900):
        x, y, q = r.randint(0, W), r.randint(0, H), r.randint(20, 120); c = r.randint(-14, 8)
        d.ellipse((x - q, y - q, x + q, y + q), fill=(236 + c, 224 + c, 196 + c, 40))
    return img.filter(ImageFilter.GaussianBlur(6))


def titel(img, cx, cy, schaal=1.0, schuin=2):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); s = schaal
    f1, f2 = FI(int(150 * s)), FI(int(78 * s))
    w1 = d.textlength("HISTORY WAS ROUGH", font=f1); w2 = d.textlength("WE SHOW YOU HOW ROUGH", font=f2)
    l = cx - w1 / 2 - 50 * s; r_ = cx + w1 / 2 + 50 * s; t = cy - 120 * s; b = cy + 50 * s
    d.polygon([(l, t + 18 * s), (r_, t), (r_ + 10 * s, b - 10 * s), (l + 6 * s, b)], fill=RED + (255,), outline=INK, width=8)
    d.text((cx, (t + b) / 2 + 4 * s), "HISTORY WAS ROUGH", font=f1, fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    bl = cx - w2 / 2 - 30 * s; bt = b + 8 * s
    d.polygon([(bl, bt + 6 * s), (bl + w2 + 60 * s, bt), (bl + w2 + 66 * s, bt + 110 * s), (bl + 6 * s, bt + 116 * s)], fill=INK)
    d.text((cx + 3 * s, bt + 58 * s), "WE SHOW YOU HOW ROUGH", font=f2, fill=(255, 214, 64), anchor="mm")
    img.alpha_composite(lay.rotate(schuin, center=(cx, cy), resample=Image.BICUBIC)); return img


def figuur(img, x, y, s, kl, hoofd, gezicht="bang", kijk=0, armL=(100, 95), armR=(80, 85)):
    M.R.seed(int(x)); A.poppetje(img, x, y, s, 1.0, M.R, kl, None, None, kijk=kijk, armL=armL, armR=armR, adem=False)
    d = ImageDraw.Draw(img); hr = s * .16; hy = y - s * .848; ox = kijk * hr * .35; lw = max(4, int(s * .018))
    if hoofd == "kap": M.kap(d, x, y, s, 1)
    elif hoofd == "tudor": M.tudor_muts(d, x, y, s, 1)
    elif hoofd == "kroon": M.kroon(d, x, y, s, 0)
    elif hoofd == "helm": d.chord((x - hr * 1.08, hy - hr * 1.15, x + hr * 1.08, hy + hr * .15), 180, 360, fill=(150, 150, 158), outline=INK, width=lw); d.line((x, hy - hr * 1.1, x, hy - hr * .1), fill=INK, width=lw)
    if gezicht == "bang":
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .18, x + ox + sx * hr * .15, hy - hr * .36), fill=INK, width=lw)
        d.line([(x + ox - hr * .3 + k * hr * .075, hy + hr * .5 + (lw if k % 2 else -lw)) for k in range(9)], fill=INK, width=max(2, lw - 1))
    else: d.arc((x + ox - hr * .32, hy + hr * .15, x + ox + hr * .32, hy + hr * .62), 20, 160, fill=INK, width=lw)


def optie_1():  # perkament + lakzegel links + titel
    img = perkament(); seal = K.prof_3().resize((400, 400)); m = Image.new("L", (400, 400), 0); ImageDraw.Draw(m).ellipse((10, 10, 390, 390), fill=255)
    seal = seal.resize((320, 320)).convert('RGBA'); px = seal.load()
    for yy in range(320):
        for xx in range(320):
            r_, g_, b_, _ = px[xx, yy]
            if abs(r_ - 236) < 14 and abs(g_ - 224) < 14 and abs(b_ - 196) < 14: px[xx, yy] = (0, 0, 0, 0)
    img.alpha_composite(seal, (X0 + 30, 560)); titel(img, 1390, 700, 0.72); return img


def optie_2():  # geschilderd dorp + drie bange stokpoppetjes + titel
    img = Image.open(HIER / "liggend/afbeeldingen/dorp.png").convert("RGB").resize((W, H)).convert("RGBA")
    img.alpha_composite(Image.new("RGBA", (W, H), (20, 14, 10, 70)))
    for x, kl, h in ((640, dict(tuniek=(140, 120, 80), riem=(90, 70, 40)), "kap"), (1920, dict(tuniek=(60, 90, 140), riem=(200, 170, 60)), "helm")):
        d = ImageDraw.Draw(img); d.ellipse((x - 100, 915, x + 100, 945), fill=(40, 30, 20, 140)); figuur(img, x, 930, 380, kl, h)
    titel(img, W // 2, 700, 0.66); return img


def optie_3():  # perkament + rij tijdperken (boer, ridder, koning, Tudor) + titel erboven
    img = perkament(); d = ImageDraw.Draw(img); d.line((X0, 925, X1, 925), fill=(120, 100, 70), width=6)
    for x, kl, h, g in ((610, dict(tuniek=(140, 120, 80), riem=(90, 70, 40)), "kap", "bang"), (790, dict(tuniek=(110, 110, 120), riem=(60, 60, 60)), "helm", "bang"),
                        (1770, dict(tuniek=(170, 30, 40), riem=(232, 186, 58)), "kroon", "blij"), (1950, dict(tuniek=(60, 100, 60), riem=(90, 60, 30)), "tudor", "bang")):
        figuur(img, x, 922, 300, kl, h, g)
    titel(img, W // 2, 700, 0.6, 1); return img


if __name__ == "__main__":
    opt = [optie_1(), optie_2(), optie_3()]; o = Image.new("RGB", (1280, 3 * 420 + 40), (245, 245, 245)); d = ImageDraw.Draw(o)
    for i, b in enumerate(opt):
        b.convert("RGB").save(HIER / f"banner-{i + 1}.png")
        mid = b.crop((X0, Y0, X1, Y1)).convert("RGB").resize((1240, int(1240 * 423 / 1546)))
        d.text((20, 10 + i * 420), f"{i + 1}  (zo zie je hem op YouTube)", font=K.FB(36), fill=INK); o.paste(mid, (20, 60 + i * 420))
    o.save(HIER / "banner-keuze.jpg", quality=90); print("klaar")
