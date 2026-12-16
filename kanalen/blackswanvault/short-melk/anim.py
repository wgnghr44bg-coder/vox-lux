"""Money Is Sneaky short (wo 16 dec 2026): Why Is Milk Always at the Back of the Store?
Sjabloon: proef-costco-short/anim.py (originele stokpoppetjes, geen POTLOOD; geen tandenmond).
Staand 1080x1920, titel alleen de eerste seconden, Doodle-ondertitels op y=1700.
  python anim.py                 -> video/stil.mp4 + video/controleblad.jpg (exit 2 bij een controle-fout)
  python anim.py --blad          -> alleen controleblad
  python anim.py --tijden a,b,c  -> video/stills.jpg
"""
import sys, math, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HIER = Path(__file__).parent
ROOT = HIER.parents[2]
sys.path.insert(0, str(ROOT / "geschiedenis" / "proef-volga2"))
import anim as A
sys.path.insert(0, str(ROOT / "tools"))
from stokpop.controle import Controle, hand

W, H, FPS, INK = 1080, 1920, 30, A.INK
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (HIER / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()}
EIND = T[max(T)][1] + 1.5
BG = {n: Image.open(HIER / "staand" / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.BICUBIC) for n in ("ingang", "gangpad", "achter", "zuivel", "kassa2")}
KLANT = dict(tuniek=(46, 120, 196), riem=None, haar=(92, 60, 36), broek=(60, 66, 84))
BAAS = dict(tuniek=(52, 58, 74), riem=None, haar=(40, 32, 28), broek=(44, 48, 62), das=(200, 40, 50))
WERKER = dict(tuniek=(236, 128, 40), riem=None, haar=(60, 44, 30), broek=(60, 66, 84))
SW = json.load(open(HIER / "woorden.json", encoding="utf-8")); ZIN = {}
for w in SW: ZIN.setdefault(w[0], []).append(w)


def woord(regel, stuk):
    for w in ZIN.get(regel, []):
        if stuk.lower() in w[1].lower(): return w[2]
    return T[regel][0]


C = Controle(W, H)
C.grond("ingang", [(-200, 1480), (1300, 1480), (1300, 2100), (-200, 2100)])
C.grond("gangpad", [(330, 1200), (750, 1200), (1000, 2100), (80, 2100)])
C.grond("achter", [(-200, 1250), (1300, 1250), (1300, 2100), (-200, 2100)])
C.grond("kassa2", [(-200, 1180), (1300, 1180), (1300, 2100), (-200, 2100)])

# scènes: ingang (1-2) | achter (3) | ingang (4-5) | gangpad (6-7) | zuivel (8-9) | kassa (10) | gangpad (11-12) | kassa (13)
S = [0, T[3][0] - 0.3, T[4][0] - 0.3, T[6][0] - 0.3, T[8][0] - 0.3, T[10][0] - 0.3, T[11][0] - 0.3, T[13][0] - 0.3]


def tussen(t, a, b):
    u = min(1, max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def cam(naam, t, t0, t1, z0, z1, fy=0.6, fx=0.5):
    z = z0 + (z1 - z0) * tussen(t, t0, t1)
    cw, ch = W / z, H / z; cx, cy = (W - cw) * fx, (H - ch) * fy
    img = BG[naam].crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC).convert("RGBA")
    return img, (lambda x, y: ((x - cx) * z, (y - cy) * z)), z


FB = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", int(n))
FI = lambda n: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", int(n))
GROEN, ROOD, GEEL, BLAUW = (40, 170, 90), (214, 44, 40), (255, 214, 64), (46, 110, 200)


# ---- gezicht, haar en spullen ----
def gezicht(d, x, y, s, soort, t=0.0, kijk=0):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.018)); ox = kijk * hr * 0.3
    if soort == "bang":
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .18, x + ox + sx * hr * .15, hy - hr * .36), fill=INK, width=lw)
    my = hy + hr * .5
    if soort == "bang": d.arc((x + ox - hr * .26, my - hr * .02, x + ox + hr * .26, my + hr * .3), 200, 340, fill=INK, width=lw)
    elif soort == "blij": d.arc((x + ox - hr * .32, my - hr * .35, x + ox + hr * .32, my + hr * .12), 20, 160, fill=INK, width=lw)
    elif soort == "praat":
        o = abs(math.sin(t * 14)) * hr * .22 + hr * .04; d.ellipse((x + ox - hr * .16, my - o, x + ox + hr * .16, my + o), fill=INK)
    elif soort == "denk": d.line((x + ox - hr * .2, my + hr * .02, x + ox + hr * .22, my - hr * .06), fill=INK, width=lw)


def haar(d, x, y, s, kl, kijk=1):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(2, int(s * 0.012)); ox = -kijk * hr * .12
    d.chord((x + ox - hr * 1.02, hy - hr * 1.08, x + ox + hr * 1.02, hy + hr * .35), 185, 355, fill=kl, outline=INK, width=lw)


def das(d, x, y, s):
    sch = y - s * 0.68; w = s * .025
    d.polygon([(x - w, sch + s * .01), (x + w, sch + s * .01), (x + w * .7, sch + s * .2), (x, sch + s * .25), (x - w * .7, sch + s * .2)], fill=(200, 40, 50), outline=INK)


def vuist(d, hx, hy, s):
    r = s * .022; d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(250, 248, 242), outline=INK, width=max(2, int(s * .01)))


def melk(d, hx, hy, s):
    """melkfles (gallon) met het handvat in de hand: hand zit bovenaan het handvat"""
    w, h = s * .085, s * .15; lw = max(2, int(s * .008))
    d.rounded_rectangle((hx - w * 1.2, hy - h * .05, hx + w * .5, hy + h), radius=int(w * .3), fill=(252, 252, 250), outline=INK, width=lw)
    d.rectangle((hx - w * .95, hy - h * .2, hx - w * .45, hy - h * .05), fill=(40, 90, 200), outline=INK, width=lw)   # dop
    d.rectangle((hx - w * 1.2 + lw, hy + h * .4, hx + w * .5 - lw, hy + h * .62), fill=(70, 140, 220))                 # etiket
    d.text((hx - w * .35, hy + h * .51), "MILK", font=FB(s * .03), fill=(255, 255, 255), anchor="mm")


def mandje(d, hx, hy, s, n=0):
    """rood boodschappenmandje aan de hand; n = aantal spullen erin (0..6)"""
    w, h = s * .12, s * .1; lw = max(2, int(s * .008)); top = hy + s * .05
    kl = [(240, 180, 60), (90, 170, 90), (200, 70, 60), (120, 90, 200), (240, 130, 40), (60, 160, 200)]
    for k in range(min(6, n)):                                   # spullen steken boven de rand uit
        bx = hx - w * .8 + k * w * .3; d.rectangle((bx, top - s * (.04 + .015 * (k % 2)), bx + w * .26, top + h * .4), fill=kl[k], outline=INK, width=lw)
    d.line((hx - w * .7, top, hx, hy), fill=INK, width=lw * 2); d.line((hx + w * .7, top, hx, hy), fill=INK, width=lw * 2)
    d.polygon([(hx - w, top), (hx + w, top), (hx + w * .8, top + h), (hx - w * .8, top + h)], fill=(214, 60, 50), outline=INK, width=lw)
    for k in range(1, 4): d.line((hx - w + k * w * .5, top + h * .2, hx - w + k * w * .5, top + h * .8), fill=(150, 30, 30), width=lw)


def geldzak(d, hx, hy, s):
    r = s * .07; lw = max(2, int(s * .008))
    d.ellipse((hx - r, hy - r * .3, hx + r, hy + r * 1.5), fill=(230, 200, 120), outline=INK, width=lw)
    d.polygon([(hx - r * .35, hy - r * .5), (hx + r * .35, hy - r * .5), (hx + r * .2, hy), (hx - r * .2, hy)], fill=(230, 200, 120), outline=INK)
    d.text((hx, hy + r * .65), "$", font=FB(r * 1.2), fill=(60, 120, 60), anchor="mm")


def tekstvak(img, xy, tekst, font, kl, hoek=0.0, a=1.0, t=0.0, achter=None):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if achter:
        b = d.textbbox(xy, tekst, font=font, anchor="mm"); p = font.size * .18
        d.rounded_rectangle((b[0] - p, b[1] - p, b[2] + p, b[3] + p), radius=int(p), fill=achter, outline=INK, width=4)
    C.tekst(d, xy, tekst, font, "mm", t, fill=kl)
    if hoek: lay = lay.rotate(hoek, center=xy, resample=Image.BICUBIC)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


def pop(img, w2s, z, wx, wy, t, scene, wie, kl, soort, armL, armR, kijk=-1, loop=0.0, s0=600, haarkl=(92, 60, 36)):
    C.staat(scene, wx, wy, wie, t)
    sx, sy = w2s(wx, wy); s = s0 * z; C.figuur(sx, sy, s, wie, t)
    A.poppetje(img, sx, sy, s, t, A.boil(t), kl, None, None, kijk=kijk, armL=armL, armR=armR, loop=loop)
    d = ImageDraw.Draw(img); haar(d, sx, sy, s, haarkl, kijk); gezicht(d, sx, sy, s, soort, t, kijk)
    return d, sx, sy, s


def met_mandje(img, w2s, z, wx, wy, t, scene, soort, n, kijk=1, loop=0.0, armR=(80, 95)):
    armL = (100, 85)
    d, sx, sy, s = pop(img, w2s, z, wx, wy, t, scene, "klant", KLANT, soort, armL, armR, kijk, loop)
    hx, hy, _ = hand(sx, sy, s, t, armL, "L"); mandje(d, hx, hy, s, n); vuist(d, hx, hy, s); C.vast("mandje", (hx, hy), (hx, hy), t)
    return d, sx, sy, s


# ---- 1. ingang (regel 1-2): klant komt binnen voor melk; 92% ----
def ingang1(t):
    img, w2s, z = cam("ingang", t, 0, S[1], 1.0, 1.06, 0.6, 0.5)
    stop = T[1][0] + 2.2; wx = 180 + 360 * tussen(t, 0, stop); loopt = t < stop
    wijs = t >= woord(1, "back") - .3
    d, sx, sy, s = met_mandje(img, w2s, z, wx, 1640, t, "ingang", "denk" if t < T[2][0] else "praat" if t < T[2][1] else "denk", 0,
                              kijk=1, loop=(t * 1.5) % 1 if loopt else 0.0, armR=(-30, -40) if wijs else (80, 95))
    if wijs: hx, hy, _ = hand(sx, sy, s, t, (-30, -40), "R"); vuist(d, hx, hy, s)
    t2 = woord(2, "92")
    if t >= t2:
        tekstvak(img, (540, 820), "92% OF US HOMES", FB(66), (255, 255, 255), 0, tussen(t, t2, t2 + .25), t, achter=BLAUW)
        tekstvak(img, (540, 930), "BUY MILK", FB(66), INK, 0, tussen(t, t2, t2 + .25), t, achter=(252, 252, 250))
    return img


# ---- 2. achteringang (regel 3): vrachtwagen + koelcel, medewerker met melk ----
def achter(t):
    img, w2s, z = cam("achter", t, S[1], S[2], 1.0, 1.06, 0.6, 0.5)
    tu, tc = woord(3, "unload"), woord(3, "cold")
    if t >= tu - .2: tekstvak(img, (540, 140), "TRUCKS UNLOAD HERE", FB(58), (255, 255, 255), 0, tussen(t, tu - .2, tu + .1), t, achter=INK)
    if t >= tc - .2: tekstvak(img, (540, 1380), "+ BIG COLD ROOM", FB(58), INK, 0, tussen(t, tc - .2, tc + .1), t, achter=(200, 230, 250))
    armR = (40, 70)
    d, sx, sy, s = pop(img, w2s, z, 860, 1660, t, "achter", "medewerker", WERKER, "praat" if t < T[3][1] else "denk", (100, 85), armR, kijk=-1, haarkl=(60, 44, 30))
    hx, hy, _ = hand(sx, sy, s, t, armR, "R"); melk(d, hx, hy, s); vuist(d, hx, hy, s); C.vast("melk", (hx, hy), (hx, hy), t)
    hx, hy, _ = hand(sx, sy, s, t, (100, 85), "L"); melk(d, hx, hy, s); vuist(d, hx, hy, s); C.vast("melk2", (hx, hy), (hx, hy), t)
    return img


# ---- 3. ingang (regel 4-5): klein melkkoelkastje bij de deur ... doorgestreept ----
def koelkastje(img, w2s, z, t, a):
    lay = Image.new("RGBA", img.size); d = ImageDraw.Draw(lay)
    x0, y0 = w2s(700, 1180); x1, y1 = w2s(920, 1640); lw = max(3, int(5 * z))
    d.rounded_rectangle((x0, y0, x1, y1), radius=int(14 * z), fill=(230, 240, 250), outline=INK, width=lw)
    d.rectangle((x0 + 18 * z, y0 + 60 * z, x1 - 18 * z, y1 - 30 * z), fill=(190, 225, 245), outline=INK, width=lw)
    d.rectangle((x0, y0, x1, y0 + 44 * z), fill=BLAUW, outline=INK, width=lw)
    d.text(((x0 + x1) / 2, y0 + 22 * z), "MILK", font=FB(30 * z), fill=(255, 255, 255), anchor="mm")
    for r in range(2):
        for k in range(3):
            mx = x0 + 50 * z + k * 60 * z; my = y0 + 110 * z + r * 150 * z
            d.rounded_rectangle((mx - 20 * z, my, mx + 20 * z, my + 70 * z), radius=int(8 * z), fill=(252, 252, 250), outline=INK, width=2)
            d.rectangle((mx - 12 * z, my - 10 * z, mx + 2 * z, my), fill=BLAUW)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)
    return (x0, y0, x1, y1)


def ingang2(t):
    img, w2s, z = cam("ingang", t, S[2], S[3], 1.06, 1.0, 0.6, 0.5)
    ts = woord(4, "small") - .3
    if t >= ts:
        x0, y0, x1, y1 = koelkastje(img, w2s, z, t, tussen(t, ts, ts + .3))
        C.staat("ingang", 810, 1640, "koelkastje", t)
        tx = T[5][0] + .1
        if t >= tx:
            u = tussen(t, tx, tx + .35); d = ImageDraw.Draw(img); m = 30 * z
            d.line((x0 - m, y0 - m, x0 - m + (x1 - x0 + 2 * m) * u, y0 - m + (y1 - y0 + 2 * m) * u), fill=ROOD, width=int(22 * z))
            if u > .5: d.line((x1 + m, y0 - m, x1 + m - (x1 - x0 + 2 * m) * (u - .5) * 2, y0 - m + (y1 - y0 + 2 * m) * (u - .5) * 2), fill=ROOD, width=int(22 * z))
    d, sx, sy, s = met_mandje(img, w2s, z, 330, 1640, t, "ingang", "denk" if t < T[5][0] else "bang", 0, kijk=1,
                              armR=(-20, -10) if woord(4, "small") - .3 <= t < T[5][0] else (80, 95))
    if woord(4, "small") - .3 <= t < T[5][0]: hx, hy, _ = hand(sx, sy, s, t, (-20, -10), "R"); vuist(d, hx, hy, s)
    return img


# ---- 4. gangpad (regel 6-7): langs brood, snacks en het SALE-bord; mandje loopt vol ----
def gangpad1(t):
    img, w2s, z = cam("gangpad", t, S[3], S[4], 1.0, 1.08, 0.62, 0.5)
    tb, tn, tsa = woord(6, "bread"), woord(6, "snacks"), woord(6, "sale")
    if t >= tb - .15: tekstvak(img, (250, 1000), "BREAD", FB(52), INK, -4, tussen(t, tb - .15, tb + .1), t, achter=GEEL)
    if t >= tn - .15: tekstvak(img, (850, 1080), "SNACKS", FB(52), INK, 4, tussen(t, tn - .15, tn + .1), t, achter=GEEL)
    if t >= tsa - .4:
        zw = math.sin(t * 3) * 3
        tekstvak(img, (790, 620), "SALE!", FI(120), (255, 255, 255), zw, tussen(t, tsa - .4, tsa - .1), t, achter=ROOD)
    if t >= woord(7, "building") - .2:
        tw = woord(7, "building") - .2
        tekstvak(img, (540, 260), "BUILDING A BASKET", FB(64), (255, 255, 255), 0, tussen(t, tw, tw + .25), t, achter=INK)
    if t >= woord(7, "fifty") - .2:
        tf = woord(7, "fifty") - .2
        tekstvak(img, (540, 390), "COME FOR 1, SEE 50", FB(54), INK, 0, tussen(t, tf, tf + .25), t, achter=GEEL)
    n = sum(t >= x for x in (tb, tn, tsa, woord(7, "basket"), woord(7, "one"), woord(7, "fifty")))
    stop = woord(7, "building"); wx = 400 + 220 * tussen(t, S[3], stop); loopt = t < stop
    met_mandje(img, w2s, z, wx, 1640, t, "gangpad", "blij" if n >= 3 else "denk", n, kijk=1, loop=(t * 1.5) % 1 if loopt else 0.0)
    return img


# ---- 5. zuivel (regel 8-9): kassabon met melk $89 vs zonder $46 ----
def bon(img, x, onder, hoogte, kop, bedrag, kl, a, t, regels):
    lay = Image.new("RGBA", img.size); d = ImageDraw.Draw(lay); bw = 330; top = onder - hoogte
    zig = [(x - bw / 2 + k * 30, onder + (12 if k % 2 else 0)) for k in range(12)]
    d.polygon([(x - bw / 2, top), (x + bw / 2, top)] + [(x + bw / 2, onder)] + zig[::-1], fill=(252, 252, 248), outline=INK, width=5)
    C.tekst(d, (x, top + 50), kop, FB(46), "mm", t, fill=kl)
    for k in range(regels):
        y = top + 110 + k * 46
        if y > onder - 120: break
        d.line((x - bw / 2 + 36, y, x + bw / 2 - 36 - (k * 37 % 90), y), fill=(170, 170, 176), width=10)
    if bedrag: C.tekst(d, (x, onder - 60), bedrag, FI(96), "mm", t, fill=kl)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


def zuivel(t):
    img, w2s, z = cam("zuivel", t, S[4], S[5], 1.0, 1.08, 0.5, 0.5)
    sl = Image.new("RGBA", img.size, (20, 30, 50, int(90 * tussen(t, S[4], S[4] + .4)))); img.alpha_composite(sl)
    tm = woord(8, "trips") - .2; t89, t46 = woord(8, "89"), woord(8, "46")
    onder = 1560
    if t >= tm:
        u = tussen(t, tm, woord(8, "twice") + .2)
        bon(img, 300, onder, 280 + 900 * u, "WITH MILK", "$89" if t >= t89 - .1 else "", ROOD, tussen(t, tm, tm + .2), t, 18)
        bon(img, 780, onder, 280 + 400 * u, "NO MILK", "$46" if t >= t46 - .1 else "", INK, tussen(t, tm, tm + .2), t, 8)
    if t >= woord(8, "twice") - .1:
        tw = woord(8, "twice") - .1
        tekstvak(img, (780, 560), "x2", FI(150), GROEN, -6, tussen(t, tw, tw + .25), t, achter=(252, 252, 248))
    tw = woord(9, "weekly") - .5
    if t >= tw: tekstvak(img, (780, 760), "BIG WEEKLY SHOP?", FB(46), INK, 5, tussen(t, tw, tw + .25), t, achter=GEEL)
    return img


# ---- 6. kassa (regel 10): volle mand bij de kassa, de baas wint ----
def kassa1(t):
    img, w2s, z = cam("kassa2", t, S[5], S[6], 1.0, 1.05, 0.6, 0.5)
    met_mandje(img, w2s, z, 300, 1660, t, "kassa2", "bang", 6, kijk=1)
    armR = (-30, -70)
    d, sx, sy, s = pop(img, w2s, z, 780, 1660, t, "kassa2", "winkelbaas", BAAS, "blij", (100, 85), armR, kijk=-1, haarkl=(40, 32, 28))
    das(d, sx, sy, s)
    hx, hy, _ = hand(sx, sy, s, t, armR, "R"); geldzak(d, hx, hy, s); vuist(d, hx, hy, s); C.vast("geldzak", (hx, hy), (hx, hy), t)
    tw = woord(10, "store") - .2
    if t >= tw: tekstvak(img, (540, 300), "THE STORE WINS", FB(72), (255, 255, 255), 0, tussen(t, tw, tw + .25), t, achter=GROEN)
    return img


# ---- 7. gangpad (regel 11-12): de melk staat achterin en 'loopt' je langs alles ----
def gangpad2(t):
    img, w2s, z = cam("gangpad", t, S[6], S[7], 1.0, 1.06, 0.55, 0.5)
    d = ImageDraw.Draw(img)
    tm = T[11][0]
    if t >= tm:
        u = tussen(t, tm, tm + .4); fx0, fy0 = w2s(380, 600); fx1, fy1 = w2s(660, 1170)
        d.rounded_rectangle((fx0 - 14, fy0 - 14, fx1 + 14, fy1 + 14), radius=18, outline=GEEL, width=int(4 + 10 * u))
        tekstvak(img, ((fx0 + fx1) / 2, fy0 - 70), "THE MILK", FB(60), INK, 0, u, t, achter=GEEL)
    tw = woord(12, "walking") - .2
    if t >= tw:
        u = tussen(t, tw, T[12][1]); pts = [w2s(560, 1700), w2s(470, 1450), w2s(560, 1300), w2s(515, 1180)]
        seg = []
        for k in range(len(pts) - 1):
            for q in range(12): seg.append((pts[k][0] + (pts[k + 1][0] - pts[k][0]) * q / 12, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * q / 12))
        seg = seg[:max(2, int(len(seg) * u))]
        for k in range(0, len(seg) - 1, 2): d.line((seg[k], seg[k + 1]), fill=ROOD, width=12)
        for k, (nm, x, y) in enumerate((("BREAD", 230, 1250), ("SNACKS", 880, 960), ("SALE!", 250, 1560))):
            if u > (k + 1) / 4: tekstvak(img, (x, y), nm, FB(44), INK if k < 2 else (255, 255, 255), 0, 1.0, t, achter=GEEL if k < 2 else ROOD)
    met_mandje(img, w2s, z, 760, 1660, t, "gangpad", "denk" if t < tw else "bang", 6, kijk=-1)
    return img


# ---- 8. kassa (regel 13): alleen melk, 3 regels + eindvraag ----
def kassa2(t):
    img, w2s, z = cam("kassa2", t, S[7], EIND, 1.0, 1.06, 0.6, 0.5)
    for k, (stuk, tekst) in enumerate((("milk", "1. MILK FIRST"), ("eyes", "2. EYES DOWN"), ("straight", "3. STRAIGHT TO CHECKOUT"))):
        tw = woord(13, stuk) - .2
        if t >= tw: tekstvak(img, (540, 150 + k * 110), tekst, FB(56), INK, 0, tussen(t, tw, tw + .25), t, achter=(252, 252, 248))
    tq = woord(13, "Could") - .3
    if t >= tq: tekstvak(img, (540, 520), "COULD YOU DO IT?", FI(110), (255, 255, 255), -3, tussen(t, tq, tq + .25), t, achter=ROOD)
    armR = (-10, -60)
    d, sx, sy, s = pop(img, w2s, z, 420, 1660, t, "kassa2", "klant", KLANT, "blij" if t < tq else "denk", (100, 85), armR, kijk=1)
    hx, hy, _ = hand(sx, sy, s, t, armR, "R"); melk(d, hx, hy, s); vuist(d, hx, hy, s); C.vast("melk", (hx, hy), (hx, hy), t)
    return img


# ---- titel en ondertitels ----
FSUB = FB(58)


def titel(img, t):
    a = 1 if t < 2.8 else max(0, 1 - (t - 2.8) / 0.5)
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((70, 190, 1010, 330), fill=INK)
    C.tekst(d, (540, 260), "WHY IS MILK ALWAYS", FI(96), "mm", t, fill=(255, 255, 255))
    d.rectangle((210, 330, 870, 470), fill=GROEN, outline=INK, width=6)
    C.tekst(d, (540, 400), "IN THE BACK?", FI(108), "mm", t, fill=(255, 255, 255), stroke_width=4, stroke_fill=INK)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


def ondertitel(img, t):
    zi = [z for z in ZIN if T[z][0] - 0.05 <= t <= T[z][1] + 0.25]
    if not zi: return
    ws = ZIN[zi[-1]]; d = ImageDraw.Draw(img); stukken, cur = [], []
    for w in ws:
        if cur and sum(d.textlength(v[1].upper() + " ", font=FSUB) for v in cur + [w]) > W - 60: stukken.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 4 or w[1][-1:] in ".?!,:": stukken.append(cur); cur = []
    if cur: stukken.append(cur)
    stuk = next((q for q in stukken if t <= q[-1][3] + 0.1), stukken[-1])
    br = sum(d.textlength(w[1].upper() + " ", font=FSUB) for w in stuk); x = W / 2 - br / 2
    if br > W - 48: C.fout(f"ondertitel te breed rond t={t:.1f}s: {' '.join(w[1] for w in stuk)}")
    for w in stuk:
        d.text((x, 1700), w[1].upper(), font=FSUB, fill=GEEL if w[2] <= t <= w[3] + 0.05 else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(w[1].upper() + " ", font=FSUB)


SC = [ingang1, achter, ingang2, gangpad1, zuivel, kassa1, gangpad2, kassa2]


def frame(t):
    i = max(j for j, a in enumerate(S) if a <= t)
    img = SC[i](t)
    if i and S[i] <= t < S[i] + 0.3:                       # schuif-overgang (geen doorschijnende mengbeelden)
        u = (t - S[i]) / 0.3; u = 1 - (1 - u) ** 3; dx = int(img.width * (1 - u))
        oud = SC[i - 1](S[i] - 0.01); doek = Image.new("RGBA", img.size); doek.paste(oud, (dx - img.width, 0)); doek.paste(img, (dx, 0)); img = doek
    titel(img, t); ondertitel(img, t)
    if t > EIND - 0.8: img = Image.blend(img, Image.new("RGBA", img.size, (14, 12, 12, 255)), (t - EIND + 0.8) / 0.8)
    return img.convert("RGB")


if __name__ == "__main__" and "--groot" in sys.argv:          # 6 beelden op halve grootte (zelf nakijken)
    i = sys.argv.index("--groot"); ts = [float(x) for x in sys.argv[i + 1].split(",")]
    o = Image.new("RGB", (1620, 960 * ((len(ts) + 2) // 3)))
    for k, x in enumerate(ts): o.paste(frame(x).resize((540, 960)), ((k % 3) * 540, (k // 3) * 960))
    o.save(HIER / "video" / sys.argv[i + 2], quality=85); print("FOUTEN:", sorted(C.FOUTEN) or "geen"); raise SystemExit

if __name__ == "__main__" and "--tijden" in sys.argv:
    (HIER / "video").mkdir(exist_ok=True)
    ts = [float(x) for x in sys.argv[sys.argv.index("--tijden") + 1].split(",")]
    ims = [frame(x).resize((360, 640)) for x in ts]; o = Image.new("RGB", (360 * len(ims), 640))
    for k, im in enumerate(ims): o.paste(im, (360 * k, 0))
    o.save(HIER / "video/stills.jpg", quality=88); print("FOUTEN:", sorted(C.FOUTEN) or "geen"); raise SystemExit

if __name__ == "__main__":
    (HIER / "video").mkdir(exist_ok=True)
    zinnen = [(T[z][0], T[z][1], " ".join(w[1] for w in ZIN.get(z, []))) for z in sorted(T)]
    if "--blad" in sys.argv:
        C.controleblad(frame, zinnen, HIER / "video/controleblad.jpg"); print("FOUTEN:", sorted(C.FOUTEN) or "geen"); raise SystemExit
    C.render(frame, EIND, FPS, HIER / "video/stil.mp4", zinnen, HIER / "video/controleblad.jpg")
