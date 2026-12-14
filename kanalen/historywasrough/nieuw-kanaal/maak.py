"""Nieuw History Was Rough-kanaal (14 dec 2026): profielfoto + thumbnails met onze eigen stokpoppetjes."""
import sys, random, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HIER = Path(__file__).parent
sys.path.insert(0, str(HIER.parents[2] / "geschiedenis" / "proef-volga2"))
import anim as A
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from stokpop.houding import zittend_voor
INK = A.INK; R = random.Random(5)
FB = lambda n: ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", n)


def kroon(d, x, y, s, scheef=-12):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.02)); a = math.radians(scheef)
    def rot(px, py): dx, dy = px - x, py - hy; return (x + dx * math.cos(a) - dy * math.sin(a), hy + dx * math.sin(a) + dy * math.cos(a))
    p = [(x - hr * .8, hy - hr * .7), (x - hr * .8, hy - hr * 1.4), (x - hr * .4, hy - hr * 1.0), (x, hy - hr * 1.5), (x + hr * .4, hy - hr * 1.0), (x + hr * .8, hy - hr * 1.4), (x + hr * .8, hy - hr * .7)]
    d.polygon([rot(*q) for q in p], fill=(232, 186, 58), outline=INK, width=lw)
    for q in [(x - hr * .45, hy - hr * .85), (x, hy - hr * .85), (x + hr * .45, hy - hr * .85)]:
        cx, cy = rot(*q); g = hr * .09; d.ellipse((cx - g, cy - g, cx + g, cy + g), fill=(200, 40, 40), outline=INK, width=max(2, lw // 2))


def zweet(d, x, y, r):
    d.polygon([(x, y - r * 1.9), (x - r * .85, y), (x + r * .85, y)], fill=(150, 205, 240)); d.ellipse((x - r, y - r * .6, x + r, y + r * 1.2), fill=(150, 205, 240), outline=INK, width=3)
    d.line((x - r * .3, y - r * 1.5, x - r, y), fill=INK, width=3); d.line((x + r * .3, y - r * 1.5, x + r, y), fill=INK, width=3)


def avatar():
    S = 800; img = Image.new("RGBA", (S, S), (126, 22, 26, 255)); d = ImageDraw.Draw(img)
    for k in range(14):  # zachte vlekken = perkament-gevoel
        r = R.randint(120, 300); x, y = R.randint(0, S), R.randint(0, S); d.ellipse((x - r, y - r, x + r, y + r), fill=(140 + R.randint(-8, 8), 28, 30, 40))
    img = img.filter(ImageFilter.GaussianBlur(30)).convert("RGBA")
    s = 1000; x, y = 400, 430 + s * 0.848
    A.poppetje(img, x, y, s, 1.0, R, dict(tuniek=(96, 52, 128), riem=(232, 186, 58)), None, None, kijk=0, armL=(115, 100), armR=(65, 80), adem=False)
    d = ImageDraw.Draw(img); kroon(d, x, y, s, -8); hr = s * 0.16; hy = y - s * 0.848
    for sx in (-1, 1):  # bezorgde wenkbrauwen + bibberende mond
        d.line((x + sx * hr * .55, hy - hr * .24, x + sx * hr * .18, hy - hr * .42), fill=INK, width=14)
    pts = [(x - hr * .4 + k * hr * .1, hy + hr * .5 + (8 if k % 2 else -8)) for k in range(9)]
    d.line(pts, fill=INK, width=12, joint="curve")
    zweet(d, x + hr * 1.12, hy - hr * .25, 34)
    img.convert("RGB").save(HIER / "avatar.png")
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((0, 0, S, S), fill=255)
    rond = Image.new("RGB", (S, S), (255, 255, 255)); rond.paste(img.convert("RGB"), (0, 0), m); rond.resize((200, 200)).save(HIER / "avatar-klein.jpg")




def tudor_muts(d, x, y, s, kijk=1):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.02))
    d.ellipse((x - hr * 1.25, hy - hr * 1.25, x + hr * 1.15, hy - hr * .55), fill=(30, 28, 32), outline=INK, width=lw)
    d.line([(x + kijk * hr * .5, hy - hr * 1.05), (x + kijk * hr * .95, hy - hr * 1.5), (x + kijk * hr * 1.45, hy - hr * 1.65)], fill=(245, 245, 240), width=int(lw * 1.6), joint='curve')


def tekst_rand(d, xy, t, f, kl, anchor="mm", rand=10):
    d.text(xy, t, font=f, fill=kl, anchor=anchor, stroke_width=rand, stroke_fill=(0, 0, 0))


def thumb_short():
    W, H = 1080, 1920
    img = Image.open(HIER / "staand/afbeeldingen/privy.png").convert("RGB").resize((W, H), Image.BICUBIC).convert("RGBA")
    # koning Henry VIII: breed, rood-goud, baard, Tudor-muts; zit op de toiletstoel (midden-onder)
    kx, ks = 560, 600
    _, khy = zittend_voor(img, A, kx, 1300, 1668, ks, dict(tuniek=(170, 40, 40), riem=(232, 186, 58)), R, kijk=1, armL=(120, 95), armR=(60, 85), baard=(196, 120, 60))
    d = ImageDraw.Draw(img); tudor_muts(d, kx, khy + ks * 0.848, ks)
    # dienaar met doek, schuin achter de koning, kijkt vies
    sx, sy, ss = 815, 1700, 560
    A.poppetje(img, sx, sy, ss, 1.0, R, dict(tuniek=(60, 90, 60), riem=(90, 70, 40)), None, None, kijk=-1, armL=(160, 200), armR=(200, 220), adem=False)
    d = ImageDraw.Draw(img); hx, hy2 = sx - ss * .32, sy - ss * .62
    d.polygon([(hx - 40, hy2 - 30), (hx + 30, hy2 - 40), (hx + 40, hy2 + 30), (hx - 30, hy2 + 40)], fill=(250, 250, 245), outline=INK, width=5)
    hr = ss * .16; hhy = sy - ss * .848
    d.line((sx - hr * .55, hhy - hr * .25, sx - hr * .15, hhy - hr * .42), fill=INK, width=10); d.line((sx + hr * .15, hhy - hr * .42, sx + hr * .55, hhy - hr * .25), fill=INK, width=10)
    d.line([(sx - hr * .35 + k * hr * .09, hhy + hr * .5 + (6 if k % 2 else -6)) for k in range(9)], fill=INK, width=9)
    zweet(d, sx + hr * 1.1, hhy - hr * .2, 26)
    img = img.crop((140, 420, 940, 1842)).resize((W, H), Image.BICUBIC); d = ImageDraw.Draw(img)
    tekst_rand(d, (W / 2, 250), "HIS JOB:", FB(120), (255, 255, 255))
    tekst_rand(d, (W / 2, 400), "WIPE THE KING", FB(124), (255, 214, 64))
    img.convert("RGB").save(HIER / "thumb-short.png")



def kap(d, x, y, s, kijk=1):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.02))
    d.chord((x - hr * 1.12, hy - hr * 1.15, x + hr * 1.12, hy + hr * 0.25), 180, 360, fill=(120, 104, 70), outline=INK, width=lw)
    d.polygon([(x - kijk * hr * .95, hy - hr * .75), (x - kijk * hr * 1.7, hy - hr * .35), (x - kijk * hr * 1.08, hy - hr * .45)], fill=(120, 104, 70), outline=INK)


def rat(d, x, y, r, kijk=1):
    d.ellipse((x - r * 1.4, y - r, x + r * 1.0, y + r * .2), fill=(95, 85, 80), outline=INK, width=4)
    d.ellipse((x + kijk * r * .6, y - r * .9, x + kijk * r * 1.6, y - r * .1) if kijk > 0 else (x - r * 1.6, y - r * .9, x - r * .6, y - r * .1), fill=(95, 85, 80), outline=INK, width=4)
    d.ellipse((x + kijk * r * .7 - r * .2, y - r * 1.25, x + kijk * r * .7 + r * .25, y - r * .75), fill=(200, 150, 150), outline=INK, width=3)
    d.ellipse((x + kijk * r * 1.15 - 5, y - r * .6 - 5, x + kijk * r * 1.15 + 5, y - r * .6 + 5), fill=INK)
    d.line([(x - kijk * r * 1.3, y - r * .2), (x - kijk * r * 2.2, y - r * .7), (x - kijk * r * 2.9, y - r * .3)], fill=INK, width=5, joint="curve")


FH = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", n)


def papier_titel(img, regels, pos, hoek):
    """HUISSTIJL History Was Rough (14 dec): handgeschreven inkt op een gescheurd stuk perkament, schuin. Anders dan Sleep (wit/geel blok)."""
    f = FH(96); pad = 34; rr = random.Random(9)
    br = max(ImageDraw.Draw(img).textlength(t, font=f) for t, _ in regels); w, h = int(br + pad * 2), int(len(regels) * 112 + pad * 2.4)
    vel = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); dv = ImageDraw.Draw(vel)
    rand = []
    for k in range(0, w, 18): rand.append((20 + k, 20 + rr.randint(-7, 7)))
    for k in range(0, h, 18): rand.append((20 + w + rr.randint(-7, 7), 20 + k))
    for k in range(w, 0, -18): rand.append((20 + k, 20 + h + rr.randint(-7, 7)))
    for k in range(h, 0, -18): rand.append((20 + rr.randint(-7, 7), 20 + k))
    sch = Image.new("RGBA", vel.size, (0, 0, 0, 0)); ImageDraw.Draw(sch).polygon([(x + 8, y + 10) for x, y in rand], fill=(0, 0, 0, 120))
    vel.alpha_composite(sch.filter(ImageFilter.GaussianBlur(8)))
    dv = ImageDraw.Draw(vel); dv.polygon(rand, fill=(238, 224, 190), outline=INK, width=5)
    for k in range(40):  # vlekjes
        x, y, r = rr.randint(30, w), rr.randint(30, h), rr.randint(6, 26); dv.ellipse((x - r, y - r, x + r, y + r), fill=(226, 208, 168))
    for i, (t, kl) in enumerate(regels): dv.text((20 + pad, 20 + pad * .5 + i * 112), t, font=f, fill=kl)
    y = 20 + pad * .5 + len(regels) * 112 + 22; dv.line((20 + pad, y, 20 + pad + dv.textlength(regels[-1][0], font=f), y + 6), fill=(178, 28, 30), width=8)
    vel = vel.rotate(hoek, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(vel, pos); return img


def thumb_lang():
    W, H = 1280, 720
    img = Image.open(HIER / "liggend/afbeeldingen/dorp.png").convert("RGB").resize((W, H)).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.ellipse((780, 660, 1160, 735), fill=(70, 55, 35, 200))           # modderplas onder de boer
    px, py, ps = 960, 712, 560
    A.poppetje(img, px, py, ps, 1.0, R, dict(tuniek=(140, 120, 80), riem=(90, 70, 40)), None, None, kijk=0, armL=(150, 120), armR=(30, 60), adem=False)
    d = ImageDraw.Draw(img); kap(d, px, py, ps, 1); hr = ps * .16; hy = py - ps * .848
    d.line((px - hr * .55, hy - hr * .12, px - hr * .15, hy - hr * .3), fill=INK, width=9); d.line((px + hr * .15, hy - hr * .3, px + hr * .55, hy - hr * .12), fill=INK, width=9)
    d.line([(px - hr * .35 + k * hr * .09, hy + hr * .5 + (6 if k % 2 else -6)) for k in range(9)], fill=INK, width=8)
    zweet(d, px + hr * 1.15, hy - hr * .2, 22)
    for k in range(7): d.ellipse((px - 75 + k * 24, py - 70 - (k % 3) * 18, px - 61 + k * 24, py - 56 - (k % 3) * 18), fill=(70, 52, 32), outline=INK, width=2)  # modderspatten
    rat(d, 760, 700, 34, 1)
    img = papier_titel(img, [("You wouldn't", INK), ("last 1 day", (178, 28, 30))], (36, 40), -4)
    img.convert("RGB").save(HIER / "thumb-lang.png")

if __name__ == "__main__":
    avatar(); thumb_short(); thumb_lang(); print("klaar")
