"""PROEF finance-short (14 dec 2026, eigenaar: "ben wel benieuwd naar een proef video van 1 min").
Nieuw format: een alledaags geld-raadsel met een 'schurk'/twist, stokpoppetjes (tools/stokpop) op platte vector-decors.
Staand 1080x1920, beeldvullend, Doodle-ondertitels, titel alleen de eerste seconden.
  python anim.py           -> video/stil.mp4 + video/controleblad.jpg (exit 2 bij een controle-fout)
  python anim.py --blad    -> alleen controleblad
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
import os, functools
STIJL = os.environ.get("POTLOOD")              # eigenaar 14 dec: potloodfiguren (schets | kleurpotlood | dik); leeg = oude stokpop
G = 1.0                                         # hoofdgrootte t.o.v. de oude stokpop
if STIJL == "strak":                            # eigenaar 14 dec: voorbeeld met dikke zwarte lijnen en groot wit hoofd
    from stokpop import strak
    A.poppetje = strak.poppetje; G = strak.HOOFD
elif STIJL:
    from stokpop import potlood
    A.poppetje = functools.partial(potlood.poppetje, stijl=STIJL)

W, H, FPS, INK = 1080, 1920, 30, A.INK
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (HIER / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()}
EIND = T[max(T)][1] + 1.5
BG = {n: Image.open(HIER / "staand" / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.BICUBIC) for n in ("eten", "kantoor", "hal")}
KLANT = dict(tuniek=(46, 120, 196), riem=None, haar=(92, 60, 36), broek=(60, 66, 84))          # klant: blauw shirt
BAAS = dict(tuniek=(52, 58, 74), riem=None, haar=(40, 32, 28), broek=(44, 48, 62), das=(200, 40, 50))             # Costco-baas: donker pak
OPR = dict(tuniek=(120, 124, 132), riem=None, haar=(205, 205, 208), broek=(90, 84, 76))           # oprichter Sinegal: grijs vest
SW = json.load(open(HIER / "woorden.json", encoding="utf-8")); ZIN = {}
for w in SW: ZIN.setdefault(w[0], []).append(w)


def woord(regel, stuk):
    """starttijd van het eerste gesproken woord in regel dat 'stuk' bevat (voor beeld precies op het woord)"""
    for w in ZIN.get(regel, []):
        if stuk.lower() in w[1].lower(): return w[2]
    return T[regel][0]


C = Controle(W, H)
C.grond("eten", [(-200, 1400), (1300, 1400), (1300, 2100), (-200, 2100)])
C.grond("kantoor", [(-200, 1400), (1300, 1400), (1300, 2100), (-200, 2100)])
C.grond("hal", [(240, 1300), (840, 1300), (1000, 2100), (80, 2100)])

# scènes: eten (1-2) | kantoor (3-5) | hal (6-8) | whiteboard (9-11) | eten (12-14)
S = [0, T[3][0] - 0.3, T[6][0] - 0.3, T[9][0] - 0.3, T[12][0] - 0.3]


def tussen(t, a, b):
    u = min(1, max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def cam(naam, t, t0, t1, z0, z1, fy=0.6, fx=0.5):
    z = z0 + (z1 - z0) * tussen(t, t0, t1)
    cw, ch = W / z, H / z; cx, cy = (W - cw) * fx, (H - ch) * fy
    img = BG[naam].crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC).convert("RGBA")
    return img, (lambda x, y: ((x - cx) * z, (y - cy) * z)), z


FB = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", int(n))
FI = lambda n: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", int(n))
GROEN, ROOD, GEEL = (40, 170, 90), (214, 44, 40), (255, 214, 64)


# ---- gezicht, haar en spullen ----
def gezicht(d, x, y, s, soort, t=0.0, kijk=0):
    hr = s * 0.16 * G; hy = y - s * 0.848; lw = max(3, int(s * 0.018 * (1.5 if G > 1 else 1))); ox = kijk * hr * 0.3
    if G > 1 and soort in ("blij", "praat", "denk"):     # strakke stijl: altijd dikke wenkbrauwen (blij = zelfverzekerd scheef)
        for sx in (-1, 1):                               # vriendelijk: binnenkant iets hoger; blij: één wenkbrauw omhoog (sluw)
            op = hr * (.16 if soort == "blij" and sx == kijk else 0)
            d.line((x + ox + sx * hr * .5, hy - hr * .3 - op, x + ox + sx * hr * .14, hy - hr * .36 - op), fill=INK, width=lw)
    if soort == "bang":
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .18, x + ox + sx * hr * .15, hy - hr * .36), fill=INK, width=lw)
    if soort == "boos":
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .38, x + ox + sx * hr * .12, hy - hr * .2), fill=INK, width=lw)
    my = hy + hr * .5
    if soort == "bang":                                  # eigenaar 14 dec: geen 'tanden' (zigzag) meer: klein ongerust mondje
        d.arc((x + ox - hr * .26, my - hr * .02, x + ox + hr * .26, my + hr * .3), 200, 340, fill=INK, width=lw)
    elif soort == "blij": d.arc((x + ox - hr * .32, my - hr * .35, x + ox + hr * .32, my + hr * .12), 20, 160, fill=INK, width=lw)
    elif soort == "boos":
        o = abs(math.sin(t * 16)) * hr * .2 + hr * .08; d.ellipse((x + ox - hr * .22, my - o, x + ox + hr * .22, my + o), fill=INK)   # schreeuwt
    elif soort == "praat":
        o = abs(math.sin(t * 14)) * hr * .22 + hr * .04; d.ellipse((x + ox - hr * .16, my - o, x + ox + hr * .16, my + o), fill=INK)
    elif soort == "denk": d.line((x + ox - hr * .2, my + hr * .02, x + ox + hr * .22, my - hr * .06), fill=INK, width=lw)


def haar(d, x, y, s, kl, kijk=1):
    """kort haar: kapje bovenop het hoofd, iets naar achteren"""
    if STIJL: return                                   # potloodfiguren tekenen hun eigen haar
    hr = s * 0.16; hy = y - s * 0.848 + math.sin(0) * 0; lw = max(2, int(s * 0.012)); ox = -kijk * hr * .12
    d.chord((x + ox - hr * 1.02, hy - hr * 1.08, x + ox + hr * 1.02, hy + hr * .35), 185, 355, fill=kl, outline=INK, width=lw)


def bril(d, x, y, s, kijk=1):
    hr = s * 0.16 * G; hy = y - s * 0.848; ox = kijk * hr * 0.3; lw = max(2, int(s * .012)); r = hr * .2
    if G == 1: ox = kijk * hr * .35                    # eigenaar 14 dec: ogen zaten onder de glazen
    oy_ = hy - hr * (.05 if G == 1 else .02); sp = .28 if G == 1 else .3; r = hr * (.2 if G == 1 else .17)
    for sx in (-1, 1): d.ellipse((x + ox + sx * hr * sp - r, oy_ - r, x + ox + sx * hr * sp + r, oy_ + r), outline=INK, width=lw)
    d.line((x + ox - hr * (sp - r / hr), oy_, x + ox + hr * (sp - r / hr), oy_), fill=INK, width=lw)


def das(d, x, y, s):
    if STIJL == "strak": return                        # zit in het figuur zelf
    sch = y - s * 0.68; w = s * .025
    d.polygon([(x - w, sch + s * .01), (x + w, sch + s * .01), (x + w * .7, sch + s * .2), (x, sch + s * .25), (x - w * .7, sch + s * .2)], fill=(200, 40, 50), outline=INK)


def vuist(d, hx, hy, s):
    if G > 1: r = s * .026; d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=INK); return     # strak: zwart handje
    r = s * .022; d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(250, 248, 242), outline=INK, width=max(2, int(s * .01)))


def hotdog(d, cx, cy, s, hoek=0.0):
    """hotdog dwars in de hand (cx,cy = midden)"""
    s = s * (1.35 if G > 1 else 1); L = s * .14; lw = max(2, int(s * .008)); c, si = math.cos(math.radians(hoek)), math.sin(math.radians(hoek))
    R = lambda px, py: (cx + px * c - py * si, cy + px * si + py * c)
    def ovaal(w, h, dy, kl):
        pts = [R(math.cos(a / 20 * 2 * math.pi) * w, dy + math.sin(a / 20 * 2 * math.pi) * h) for a in range(20)]
        d.polygon(pts, fill=kl, outline=INK, width=lw)
    ovaal(L * .62, L * .2, L * .06, (226, 170, 96))          # broodje
    ovaal(L * .74, L * .11, -L * .04, (178, 70, 52))         # worst
    d.line([R(-L * .5 + k * L * .1, -L * .06 + (L * .035 if k % 2 else -L * .035)) for k in range(11)], fill=(250, 206, 40), width=max(3, int(s * .012)))


def beker(d, hx, hy, s):
    s = s * (1.3 if G > 1 else 1); w = s * .045; h = s * .12; lw = max(2, int(s * .008))
    d.polygon([(hx - w, hy - h * .55), (hx + w, hy - h * .55), (hx + w * .78, hy + h * .45), (hx - w * .78, hy + h * .45)], fill=(250, 250, 250), outline=INK, width=lw)
    d.rectangle((hx - w * .9, hy - h * .2, hx + w * .9, hy + h * .05), fill=ROOD)
    d.line((hx + w * .2, hy - h * .55, hx + w * .5, hy - h * .95), fill=INK, width=max(3, int(s * .01)))


def kaart(d, hx, hy, s, glim=0.0):
    """lidmaatschapskaart in de hand (geen echt logo: alleen 'MEMBER')"""
    s = s * (1.3 if G > 1 else 1); w, h = s * .17, s * .105; lw = max(2, int(s * .008))
    d.rounded_rectangle((hx - w * .2, hy - h, hx + w * .8, hy + h * .1), radius=int(s * .015), fill=(30, 60, 120), outline=INK, width=lw)
    d.rectangle((hx - w * .2 + lw, hy - h * .78, hx + w * .8 - lw, hy - h * .6), fill=(240, 200, 70))
    d.text((hx + w * .3, hy - h * .32), "MEMBER", font=FB(s * .032), fill=(255, 255, 255), anchor="mm")
    if glim > 0: ster(d, hx + w * .72, hy - h * 1.05, s * .04 * glim)


def ster(d, x, y, r):
    pts = [(x + math.cos(math.radians(a * 45 - 90)) * (r if a % 2 == 0 else r * .38), y + math.sin(math.radians(a * 45 - 90)) * (r if a % 2 == 0 else r * .38)) for a in range(8)]
    d.polygon(pts, fill=(255, 230, 90), outline=INK)


def tekstvak(img, xy, tekst, font, kl, hoek=0.0, a=1.0, t=0.0, achter=None):
    """tekst die IN de wereld staat (menubord, sticker, whiteboard), eventueel schuin"""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if achter:
        b = d.textbbox(xy, tekst, font=font, anchor="mm"); p = font.size * .18
        d.rounded_rectangle((b[0] - p, b[1] - p, b[2] + p, b[3] + p), radius=int(p), fill=achter, outline=INK, width=4)
    C.tekst(d, xy, tekst, font, "mm", t, fill=kl)
    if hoek: lay = lay.rotate(hoek, center=xy, resample=Image.BICUBIC)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


BORD = [(145, 592), (815, 668), (815, 835), (145, 810)]   # witte vlak van het menubord (wereld), linksboven rechtsom


def menubord(img, w2s, z, t, prijs="$1.50"):
    """eigenaar 14 dec: tekst stond recht en half over de rand; nu gecentreerd en schuin mee met het bord"""
    W0, H0 = 670, 220
    flat = Image.new("RGBA", (W0 * 2, H0 * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(flat)
    d.text((W0, H0 * .44), "HOT DOG + SODA", font=FB(48 * 2), fill=INK, anchor="mm")
    d.text((W0, H0 * 1.3), prijs, font=FI(104 * 2), fill=ROOD, anchor="mm")
    q = [w2s(*p) for p in BORD]
    import numpy as np
    src = [(0, 0), (W0 * 2, 0), (W0 * 2, H0 * 2), (0, H0 * 2)]
    M = []; B = []
    for (X, Y), (u, v) in zip(q, src):
        M += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]; B += [u, v]
    co = np.linalg.solve(np.array(M, float), np.array(B, float))
    lay = flat.transform(img.size, Image.PERSPECTIVE, tuple(co), Image.BICUBIC)
    img.alpha_composite(lay)
    C.tekst(ImageDraw.Draw(Image.new("RGBA", img.size)), ((q[0][0] + q[2][0]) / 2, (q[0][1] + q[2][1]) / 2), prijs, FI(60 * z), "mm", t, fill=ROOD)


def klant(img, w2s, z, wx, wy, t, scene, soort, armL, armR, kijk=-1, loop=0.0, s0=600):
    C.staat(scene, wx, wy, "klant", t)
    sx, sy = w2s(wx, wy); s = s0 * z; C.figuur(sx, sy, s, "klant", t)
    A.poppetje(img, sx, sy, s, t, A.boil(t), KLANT, None, None, kijk=kijk, armL=armL, armR=armR, loop=loop)
    d = ImageDraw.Draw(img); haar(d, sx, sy, s, (92, 60, 36), kijk); gezicht(d, sx, sy, s, soort, t, kijk)
    return d, sx, sy, s


# ---- scène 1: eten (regel 1-2) ----
def eten1(t):
    img, w2s, z = cam("eten", t, 0, S[1], 1.0, 1.06, 0.55, 0.5)
    # menubord (in de wereld): HOT DOG + SODA $1.50, 'SINCE 1985' zodra het jaartal klinkt
    menubord(img, w2s, z, t)
    if t >= woord(1, "1985"): bx, by = w2s(700, 610); tekstvak(img, (bx, by), "SINCE 1985", FB(30 * z), (255, 255, 255), -8, tussen(t, woord(1, "1985"), woord(1, "1985") + .25), t, achter=(40, 40, 46))
    # klant voor de toonbank, hotdog in de rechterhand omhoog, beker in de linker
    armR, armL = (-10, -60), (100, 85)
    d, sx, sy, s = klant(img, w2s, z, 700, 1560, t, "eten", "blij" if t < T[2][0] else "bang", armL, armR, kijk=1)
    hx, hy, _ = hand(sx, sy, s, t, armR, "R"); hotdog(d, hx, hy - s * .02, s); vuist(d, hx, hy, s); C.vast("hotdog", (hx, hy), (hx, hy), t)
    lx, ly, _ = hand(sx, sy, s, t, armL, "L"); beker(d, lx, ly - s * .02, s); vuist(d, lx, ly, s); C.vast("beker", (lx, ly), (lx, ly), t)
    # regel 2: inflatie-sticker op het bord, '$4.40' precies op het woord
    t4 = woord(2, "inflation")
    if t >= t4:
        a = tussen(t, t4, t4 + .2); bx, by = w2s(478, 900)
        tekstvak(img, (bx, by), "WITH INFLATION: $4.40", FB(48 * z), (255, 255, 255), 3, a, t, achter=ROOD)
    return img


# ---- scène 2: kantoor (regel 3-5): baas met hotdog, oprichter Sinegal ontploft ----
def kantoor(t):
    img, w2s, z = cam("kantoor", t, S[1], S[2], 1.0, 1.05, 0.6, 0.5)
    rr = A.boil(t)
    # whiteboard: grafiek 'HOT DOG' met rode pijl omlaag zodra de baas 'losing money' zegt
    if t >= woord(4, "losing"):
        a = tussen(t, woord(4, "losing"), woord(4, "losing") + .3); lay = Image.new("RGBA", img.size); dd = ImageDraw.Draw(lay)
        p = [w2s(660, 600), w2s(760, 640), w2s(850, 720), w2s(960, 830)]
        dd.line(p, fill=ROOD, width=int(10 * z)); ex, ey = p[-1]; dd.polygon([(ex + 18 * z, ey + 18 * z), (ex - 30 * z, ey + 6 * z), (ex + 6 * z, ey - 30 * z)], fill=ROOD)
        bx, by = w2s(800, 560); C.tekst(dd, (bx, by), "HOT DOG PROFIT", FB(34 * z), "mm", t, fill=INK)
        if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(lay)
    boos = t >= T[5][0]
    tril = math.sin(t * 40) * 5 * z if boos and t < woord(5, "kill") + .8 else 0
    # baas links, kijkt naar rechts, houdt de hotdog omhoog bij 'this hot dog'
    C.staat("kantoor", 300, 1600, "baas", t)
    bsx, bsy = w2s(300, 1600); s = 600 * z
    armR = (-20, -50) if t >= woord(4, "hot") - .3 else (60, 80)
    A.poppetje(img, bsx, bsy, s, t, rr, BAAS, None, None, kijk=1, armL=(100, 95), armR=armR, loop=(t * 1.6) % 1 if t < T[3][0] + 1.4 else 0.0)
    d = ImageDraw.Draw(img); das(d, bsx, bsy, s); haar(d, bsx, bsy, s, (40, 32, 28), 1)
    gezicht(d, bsx, bsy, s, "bang" if boos else ("praat" if T[4][0] <= t <= T[4][1] else "blij"), t, 1)
    hx, hy, _ = hand(bsx, bsy, s, t, armR, "R"); hotdog(d, hx, hy - s * .02, s); vuist(d, hx, hy, s); C.vast("hotdog", (hx, hy), (hx, hy), t)
    # oprichter rechts: grijs haar + bril; bij regel 5 wijst hij boos naar de baas
    C.staat("kantoor", 790, 1600, "Sinegal", t)
    osx, osy = w2s(790, 1600); osx += tril
    armL = (-160, -175) if boos else (100, 95)
    A.poppetje(img, osx, osy, s, t, rr, OPR, None, None, kijk=-1, armL=armL, armR=(80, 95))
    d = ImageDraw.Draw(img); haar(d, osx, osy, s, (205, 205, 208), -1); bril(d, osx, osy, s, -1)
    gezicht(d, osx, osy, s, "boos" if boos else "denk", t, -1)
    if boos: hx, hy, _ = hand(osx, osy, s, t, armL, "L"); vuist(d, hx, hy, s)
    if t < T[5][0]:                                   # naambordje op het bureau: wie is de oprichter
        bx, by = w2s(790, 925); tekstvak(img, (bx, by), "JIM SINEGAL - FOUNDER", FB(42 * z), INK, a=tussen(t, woord(3, "Jim") - .2, woord(3, "Jim") + .1) if t >= woord(3, "Jim") - .2 else 0.0, t=t, achter=(250, 246, 236))
    return img


# ---- scène 3: hal (regel 6-8): klant loopt met hotdog, haalt de kaart tevoorschijn ----
def hal(t):
    img, w2s, z = cam("hal", t, S[2], S[3], 1.0, 1.05, 0.6, 0.5)
    stop = T[8][0] - 0.2; wx = 340 + 300 * tussen(t, S[2], stop)
    loopt = t < stop
    kaart_uit = t >= woord(8, "card") - .45
    armR = (-40, -80) if kaart_uit else (40, 70)
    armL = (150, -40) if not kaart_uit else (120, 95)
    soort = "bang" if t < T[7][0] else ("praat" if t < T[8][0] else "blij")
    d, sx, sy, s = klant(img, w2s, z, wx, 1640, t, "hal", soort, armL, armR, kijk=1 if loopt else -1, loop=(t * 1.5) % 1 if loopt else 0.0)
    if kaart_uit:
        hx, hy, _ = hand(sx, sy, s, t, armR, "R"); kaart(d, hx, hy, s, tussen(t, woord(8, "card") - .45, woord(8, "card"))); vuist(d, hx, hy, s); C.vast("kaart", (hx, hy), (hx, hy), t)
    else:
        hx, hy, _ = hand(sx, sy, s, t, armL, "L"); hotdog(d, hx, hy - s * .02, s); vuist(d, hx, hy, s); C.vast("hotdog", (hx, hy), (hx, hy), t)
    return img


# ---- scène 4: whiteboard (regel 9-11): lidgeld vs winst, 9 van 10 verlengen ----
def bord(t):
    img, w2s, z = cam("kantoor", t, S[3], S[3] + 1.0, 1.0, 1.9, 0.21, 1.0)
    if t < S[3] + 0.9: return img
    lay = Image.new("RGBA", img.size); d = ImageDraw.Draw(lay)
    X0, X1, Y0, Y1 = 225, 915, 640, 1280          # binnen het whiteboard (scherm, bij zoom 1.9)
    if t < T[11][0] - 0.1:
        basis = Y1 - 40; d.line((X0 + 30, basis, X1 - 30, basis), fill=INK, width=6)
        hoog = 430
        for k, (naam, waarde, kl, t0) in enumerate((("FEES", 5.9, GROEN, woord(9, "billion") - .6), ("PROFIT", 9.2, (60, 90, 160), woord(10, "$9") - .2))):
            if t < t0: continue
            u = tussen(t, t0, t0 + .7); bh = hoog * waarde / 9.2 * u; bx = X0 + 150 + k * 300
            d.rectangle((bx - 85, basis - bh, bx + 85, basis), fill=kl, outline=INK, width=5)
            C.tekst(d, (bx, basis - bh - 40), f"${waarde:.1f}B", FB(52), "mm", t, fill=INK)
            d.text((bx, basis - 30), naam, font=FB(40), fill=(255, 255, 255), anchor="mm")
        C.tekst(d, ((X0 + X1) / 2, Y0 + 40), "COSTCO, LAST YEAR", FB(44), "mm", t, fill=INK)
    else:                                          # 10 kaartjes, 9 krijgen een groen vinkje (92%)
        C.tekst(d, ((X0 + X1) / 2, Y0 + 40), "MEMBERS WHO RENEW", FB(44), "mm", t, fill=INK)
        t0, t1 = woord(11, "nine"), woord(11, "every")
        for k in range(10):
            cx = X0 + 85 + (k % 5) * 130; cy = Y0 + 220 + (k // 5) * 230
            d.rounded_rectangle((cx - 52, cy - 34, cx + 52, cy + 34), radius=10, fill=(30, 60, 120), outline=INK, width=4)
            d.rectangle((cx - 48, cy - 22, cx + 48, cy - 12), fill=(240, 200, 70))
            if k < 9 and t >= t0 + k * (t1 - t0) / 9:
                d.line([(cx - 26, cy + 58), (cx - 6, cy + 80), (cx + 30, cy + 42)], fill=GROEN, width=12)
            if k == 9 and t >= t1: d.line([(cx - 22, cy + 44), (cx + 22, cy + 84)], fill=ROOD, width=10); d.line([(cx + 22, cy + 44), (cx - 22, cy + 84)], fill=ROOD, width=10)
    img.alpha_composite(lay)
    return img


# ---- scène 5: eten (regel 12-14): hotdog aan een vishaak = het lokaas; klant met kaart ----
def eten2(t):
    img, w2s, z = cam("eten", t, S[4], EIND, 1.0, 1.06, 0.55, 0.5)
    menubord(img, w2s, z, t, "$1.50" if t < T[14][0] else "$4.00?")
    # vishaak met hotdog zakt uit het plafond bij 'bait'
    tb = woord(13, "bait") - .6
    if T[12][0] <= t:
        val = tussen(t, T[12][0], T[12][0] + 1.0); zw = math.sin(t * 2.4) * 18
        hx, hy = 400 + zw, -60 + 1080 * val
        d = ImageDraw.Draw(img); d.line((400, 0, hx, hy), fill=INK, width=4)
        d.arc((hx - 26, hy - 10, hx + 26, hy + 50), 0, 180, fill=(120, 120, 130), width=8)
        d.line((hx + 26, hy + 20, hx + 26, hy - 8), fill=(120, 120, 130), width=8)
        hotdog(d, hx, hy + 62, 640, 8 * math.sin(t * 2.4))
        if t >= tb: tekstvak(img, (hx - 200, hy + 60), "BAIT", FB(54), (255, 255, 255), -6, tussen(t, tb, tb + .25), t, achter=ROOD)
    # klant: houdt de kaart vast; bij 'bait' reikt hij naar de hotdog; bij de vraag twijfelt hij
    reik = T[12][0] + 1.0 <= t < T[14][0]
    armL = (-160, -172) if reik else (100, 95)
    armR = (-10, -60)
    d, sx, sy, s = klant(img, w2s, z, 700, 1560, t, "eten", "denk" if t >= T[14][0] else "blij", armL, armR, kijk=-1)
    hx, hy, _ = hand(sx, sy, s, t, armR, "R"); kaart(d, hx, hy, s); vuist(d, hx, hy, s); C.vast("kaart", (hx, hy), (hx, hy), t)
    if reik: lx, ly, _ = hand(sx, sy, s, t, armL, "L"); vuist(d, lx, ly, s)
    return img


# ---- titel (eerste seconden) en ondertitels zoals Doodle ----
FSUB = FB(58)


def titel(img, t):
    a = 1 if t < 2.8 else max(0, 1 - (t - 2.8) / 0.5)
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle((70, 190, 1010, 330), fill=INK)
    C.tekst(d, (540, 260), "WHY IS THIS HOT DOG", FI(96), "mm", t, fill=(255, 255, 255))
    d.rectangle((210, 330, 870, 470), fill=GROEN, outline=INK, width=6)
    C.tekst(d, (540, 400), "STILL $1.50?", FI(108), "mm", t, fill=(255, 255, 255), stroke_width=4, stroke_fill=INK)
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


SC = [eten1, kantoor, hal, bord, eten2]


def frame(t):
    i = max(j for j, a in enumerate(S) if a <= t)
    img = SC[i](t)
    if i and S[i] <= t < S[i] + 0.3 and i != 3:          # schuif-overgang (geen doorschijnende mengbeelden); naar het bord = inzoomen
        u = (t - S[i]) / 0.3; u = 1 - (1 - u) ** 3; dx = int(img.width * (1 - u))
        oud = SC[i - 1](S[i] - 0.01); doek = Image.new("RGBA", img.size); doek.paste(oud, (dx - img.width, 0)); doek.paste(img, (dx, 0)); img = doek
    titel(img, t); ondertitel(img, t)
    if t > EIND - 0.8: img = Image.blend(img, Image.new("RGBA", img.size, (14, 12, 12, 255)), (t - EIND + 0.8) / 0.8)
    return img.convert("RGB")


if __name__ == "__main__" and "--tijden" in sys.argv:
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
