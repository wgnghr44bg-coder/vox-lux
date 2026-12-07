# RIDDER-PROEF: "een dag als middeleeuwse ridder" in een eigen 2D-stijl (geschilderde decors uit ComfyUI + eigen poppetjes
# met duidelijke gezichtsemoties). Stem: voice.mp3 + voice-times.tsv (Chatterbox/george, lokaal).
#   python maak.py still 3.0 12.5 ...   -> stills/
#   python maak.py render               -> frames/ + ridder.mp4
import sys, os, math, json, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

HIER = os.path.dirname(os.path.abspath(__file__))
W, H, SS, FPS = 1920, 1080, 2, 30
LIJN = (34, 26, 30)
HUID = (246, 205, 170)
FONT = "C:/Windows/Fonts/segoeuib.ttf"

# ---------------------------------------------------------------- tijden uit de stem
RIJ = [l.rstrip("\n").split("\t") for l in open(os.path.join(HIER, "voice-times.tsv"), encoding="utf-8") if not l.startswith("#")]
ZIN = [(float(r[1]), float(r[2]), r[3], r[4]) for r in RIJ]
CUE = {}
for s, e, c, tx in ZIN:
    if c: CUE[c] = s
EIND = ZIN[-1][1] + 2.2
SHOTS = sorted(CUE.items(), key=lambda kv: kv[1])
def zin_t(i): return ZIN[i - 1][0]          # starttijd van zin i (1-based, zoals in voice-times.tsv)
def zin_e(i): return ZIN[i - 1][1]
def praat(t):
    for s, e, c, tx in ZIN:
        if s <= t < e: return True
    return False

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def uit(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def pop(x):
    x = max(0.0, min(1.0, x)); return 1 + 0.25 * math.sin(math.pi * x) * (1 - x) if x < 1 else 1.0

# ---------------------------------------------------------------- decors (2x), met variant per sfeer
_BG = {}
def decor(naam, sfeer=None):
    k = (naam, sfeer)
    if k not in _BG:
        im = Image.open(os.path.join(HIER, "afbeeldingen", naam + ".png")).convert("RGB").resize((W * SS, H * SS), Image.LANCZOS)
        if sfeer == "nacht":
            im = ImageEnhance.Brightness(im).enhance(0.42)
            blauw = Image.new("RGB", im.size, (30, 40, 90)); im = Image.blend(im, blauw, 0.28)
            # kaarslicht links
            gl = Image.new("L", im.size, 0); gd = ImageDraw.Draw(gl)
            cx, cy = int(0.06 * W * SS), int(0.66 * H * SS)
            for r in range(520, 0, -20): gd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=int(110 * (1 - r / 520) ** 1.5))
            oranje = Image.new("RGB", im.size, (255, 170, 80)); im = Image.composite(oranje, im, gl.point(lambda v: v))
        if sfeer == "regen":
            im = ImageEnhance.Brightness(im).enhance(0.8)
        _BG[k] = im
    return _BG[k]

# ---------------------------------------------------------------- tekenhulp
class Pen:
    def __init__(s, d): s.d = d
    def P(s, x, y): return (x * SS, y * SS)
    def lijn(s, pts, kl, dik, rand=True):
        pts = [s.P(*p) for p in pts]
        if rand: s.d.line(pts, fill=LIJN, width=int((dik + 10) * SS), joint="curve")
        s.d.line(pts, fill=kl, width=int(dik * SS), joint="curve")
        for (x, y) in (pts[0], pts[-1]):
            r = dik * SS / 2
            if rand: s.d.ellipse([x - r - 5 * SS, y - r - 5 * SS, x + r + 5 * SS, y + r + 5 * SS], fill=LIJN)
            s.d.ellipse([x - r, y - r, x + r, y + r], fill=kl)
    def ovaal(s, cx, cy, rx, ry, kl, rand=5):
        if rand: s.d.ellipse([(cx - rx - rand) * SS, (cy - ry - rand) * SS, (cx + rx + rand) * SS, (cy + ry + rand) * SS], fill=LIJN)
        s.d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=kl)
    def veelhoek(s, pts, kl, rand=5):
        p = [s.P(*q) for q in pts]
        s.d.polygon(p, fill=kl, outline=LIJN, width=int(rand * SS))
    def boog(s, box, a0, a1, dik=6, kl=LIJN):
        s.d.arc([v * SS for v in box], a0, a1, fill=kl, width=int(dik * SS))
    def tekst(s, x, y, txt, maat, kl=(255, 255, 255), rand=8, anker="mm"):
        f = ImageFont.truetype(FONT, max(1, int(maat * SS)))
        s.d.text(s.P(x, y), txt, font=f, fill=kl, anchor=anker, stroke_width=int(rand * SS), stroke_fill=LIJN)

# ---------------------------------------------------------------- gezicht met emoties
EMO = {   # wenkbrauw: (hoek binnenkant omhoog(+)/omlaag(-), hoogte), oog-open, pupil, mond
    "neutraal": dict(bh=0, by=0, open=1.0, pup=1.0, mond="smal"),
    "blij": dict(bh=6, by=6, open=1.0, pup=1.0, mond="lach"),
    "boos": dict(bh=-16, by=-4, open=0.8, pup=1.0, mond="frons"),
    "schreeuw": dict(bh=-18, by=-4, open=0.9, pup=0.8, mond="schreeuw"),
    "bang": dict(bh=16, by=10, open=1.25, pup=0.6, mond="o_klein", zweet=True),
    "geschrokken": dict(bh=10, by=16, open=1.35, pup=0.55, mond="o"),
    "verbaasd": dict(bh=6, by=14, open=1.2, pup=0.8, mond="o"),
    "verdrietig": dict(bh=16, by=2, open=0.8, pup=1.0, mond="frons", traan=True, kijk_omlaag=True),
    "pijn": dict(bh=14, by=0, open=0.0, pup=1.0, mond="grimas", dicht=">", traan=True),
    "moe": dict(bh=0, by=-4, open=0.42, pup=1.0, mond="plat"),
    "verveeld": dict(bh=-2, by=-2, open=0.5, pup=1.0, mond="plat", kijk_omhoog=True),
    "trots": dict(bh=4, by=6, open=0.0, pup=1.0, mond="smirk", dicht="^"),
    "nerveus": dict(bh=14, by=4, open=1.05, pup=0.7, mond="grijns", zweet=True),
    "hebzucht": dict(bh=-6, by=0, open=0.55, pup=1.0, mond="lach"),
    "slaap": dict(bh=0, by=0, open=0.0, pup=1.0, mond="smal", dicht="-"),
    "verlegen": dict(bh=12, by=2, open=0.85, pup=1.0, mond="smal", blos=True, kijk_omlaag=True),
}

def gezicht(p, cx, cy, s, emo, t, praten=False, kijk=0.0, seed=0, geen_mond=False):
    e = EMO[emo]
    knip = ((t + seed * 0.7) % 3.4) < 0.11 and e["open"] > 0
    ox = 27 * s
    ky = (5 if e.get("kijk_omlaag") else -6 if e.get("kijk_omhoog") else 0) * s
    for k in (-1, 1):
        ex, ey = cx + k * ox, cy - 4 * s
        if e.get("dicht") or knip:
            soort = "-" if knip else e["dicht"]
            if soort == "-": p.lijn([(ex - 13 * s, ey), (ex + 13 * s, ey)], LIJN, 5 * s, rand=False)
            elif soort == "^": p.boog([ex - 14 * s, ey - 8 * s, ex + 14 * s, ey + 12 * s], 200, 340, 6 * s)
            elif soort == ">":
                p.lijn([(ex - k * 12 * s, ey - 9 * s), (ex + k * 10 * s, ey), (ex - k * 12 * s, ey + 9 * s)], LIJN, 5 * s, rand=False)
        else:
            ry = 19 * s * e["open"]; rx = 16 * s * (1.08 if e["open"] > 1.1 else 1.0)
            p.ovaal(ex, ey, rx, ry, (255, 255, 255), rand=4 * s)
            pr = 8.5 * s * e["pup"]
            px = ex + (kijk * 6) * s; py = ey + ky
            if e["open"] < 0.6: py = ey + 2 * s
            p.ovaal(px, py, pr, min(pr, ry), LIJN, rand=0)
            p.ovaal(px + 2.5 * s, py - 3 * s, 2.4 * s, 2.4 * s, (255, 255, 255), rand=0)
            if e["open"] < 0.7:   # ooglid
                p.d.rectangle([(ex - rx - 4 * s) * SS, (ey - 24 * s) * SS, (ex + rx + 4 * s) * SS, (ey - ry * 0.25) * SS], fill=HUID_ACTIEF[0])
                p.lijn([(ex - rx - 2 * s, ey - ry * 0.25), (ex + rx + 2 * s, ey - ry * 0.25)], LIJN, 4 * s, rand=False)
        # wenkbrauw
        by = ey - 30 * s - e["by"] * s
        binnen = (ex - k * 15 * s, by - e["bh"] * 0.55 * s); buiten = (ex + k * 15 * s, by + e["bh"] * 0.55 * s)
        p.lijn([binnen, buiten], LIJN, 6 * s, rand=False)
    my = cy + 36 * s
    m = e["mond"] if not geen_mond else "geen"
    if praten and m not in ("schreeuw",):
        o = 0.5 + 0.5 * abs(math.sin(t * 17 + seed))
        if m in ("frons", "plat", "smal", "grijns", "smirk", "grimas", "o_klein"): m = "praat"
    if m == "smal": p.boog([cx - 13 * s, my - 10 * s, cx + 13 * s, my + 6 * s], 20, 160, 5 * s)
    elif m == "lach":
        p.d.chord([(cx - 24 * s) * SS, (my - 16 * s) * SS, (cx + 24 * s) * SS, (my + 22 * s) * SS], 0, 180, fill=(150, 40, 50), outline=LIJN, width=int(5 * s * SS))
    elif m == "frons": p.boog([cx - 16 * s, my - 2 * s, cx + 16 * s, my + 18 * s], 200, 340, 5 * s)
    elif m == "plat": p.lijn([(cx - 13 * s, my + 2 * s), (cx + 13 * s, my + 2 * s)], LIJN, 5 * s, rand=False)
    elif m == "o": p.ovaal(cx, my + 4 * s, 10 * s, 13 * s, (150, 40, 50), rand=4 * s)
    elif m == "o_klein": p.ovaal(cx, my + 4 * s, 6 * s, 7 * s, (150, 40, 50), rand=4 * s)
    elif m == "schreeuw":
        o = 0.7 + 0.3 * abs(math.sin(t * 15))
        p.ovaal(cx, my + 6 * s, 20 * s, 17 * s * o, (150, 40, 50), rand=5 * s)
        p.d.rectangle([(cx - 12 * s) * SS, (my - 9 * s * o + 6 * s) * SS, (cx + 12 * s) * SS, (my - 4 * s * o + 6 * s) * SS], fill=(255, 255, 255))
    elif m == "grimas":
        pts = [(cx - 20 * s + i * 8 * s, my + (5 if i % 2 else -2) * s) for i in range(6)]
        p.lijn(pts, LIJN, 5 * s, rand=False)
    elif m == "grijns":
        p.d.rounded_rectangle([(cx - 22 * s) * SS, (my - 6 * s) * SS, (cx + 22 * s) * SS, (my + 10 * s) * SS], radius=int(6 * s * SS), fill=(255, 255, 255), outline=LIJN, width=int(4 * s * SS))
        p.lijn([(cx - 22 * s, my + 2 * s), (cx + 22 * s, my + 2 * s)], LIJN, 3 * s, rand=False)
    elif m == "smirk": p.boog([cx - 4 * s, my - 12 * s, cx + 22 * s, my + 6 * s], 20, 150, 5 * s)
    elif m == "praat":
        o = 0.35 + 0.65 * abs(math.sin(t * 16 + seed))
        p.ovaal(cx, my + 4 * s, 13 * s, 3 * s + 9 * s * o, (150, 40, 50), rand=4 * s)
    if e.get("zweet"):
        zx, zy = cx + 52 * s, cy - 28 * s + (t * 30 % 20) * s
        p.veelhoek([(zx, zy - 12 * s), (zx - 7 * s, zy + 4 * s), (zx + 7 * s, zy + 4 * s)], (140, 200, 255), rand=3 * s)
        p.ovaal(zx, zy + 5 * s, 7 * s, 7 * s, (140, 200, 255), rand=3 * s)
    if e.get("traan"):
        ty = cy + 6 * s + (t * 60 % 40) * s
        p.ovaal(cx - 30 * s, ty, 5 * s, 7 * s, (120, 190, 255), rand=3 * s)
    if e.get("blos"):
        for k in (-1, 1): p.ovaal(cx + k * 40 * s, cy + 16 * s, 12 * s, 7 * s, (240, 140, 140), rand=0)

HUID_ACTIEF = [HUID]
GROOT = 1.35

# ---------------------------------------------------------------- poppetjes
ROLLEN = {
    "ridder_nacht": dict(romp=(235, 230, 215), been=(235, 230, 215), haar=(110, 70, 40), muts="slaapmuts"),
    "ridder_wambuis": dict(romp=(175, 145, 105), been=(110, 90, 70), haar=(110, 70, 40)),
    "ridder": dict(romp=(170, 178, 190), been=(150, 158, 170), haar=(110, 70, 40), helm=True, harnas=True),
    "knecht": dict(romp=(95, 140, 80), been=(120, 95, 70), haar=(150, 90, 50), muts="kap", kap=(95, 140, 80)),
    "heer": dict(romp=(160, 40, 50), been=(90, 40, 50), haar=(200, 200, 205), baard=(205, 205, 210), kroon=True, mantel=True),
    "boer": dict(romp=(140, 110, 80), been=(110, 90, 70), haar=(60, 45, 35)),
    "vijand": dict(romp=(60, 90, 160), been=(90, 90, 100), haar=(40, 35, 30), helm=True, harnas=False, kapje=True),
    "moeder": dict(romp=(120, 80, 130), been=(120, 80, 130), haar=(90, 60, 40), muts="hoofddoek", kap=(235, 225, 200), jurk=True),
    "kind": dict(romp=(200, 120, 80), been=(110, 90, 70), haar=(180, 120, 60)),
}

def arm(p, sx, sy, hoek, buig, lengte, kl, kant, s, hand=HUID, ding=None):
    a = math.radians(hoek); b = math.radians(hoek + buig)
    ex, ey = sx + kant * math.sin(a) * lengte * 0.52 * s, sy + math.cos(a) * lengte * 0.52 * s
    hx, hy = ex + kant * math.sin(b) * lengte * 0.48 * s, ey + math.cos(b) * lengte * 0.48 * s
    p.lijn([(sx, sy), (ex, ey), (hx, hy)], kl, 24 * s)
    p.ovaal(hx, hy, 14 * s, 14 * s, hand, rand=4 * s)
    return hx, hy

def figuur(p, rol, x, y, s, emo, t, praten=False, kijk=0.0, armen=((10, 0), (10, 0)), loop=0.0, seed=0,
           wiebel=0.0, zit=False, kant_kijk=1, sprong=0.0, bevel=None):
    R = ROLLEN[rol]; HUID_ACTIEF[0] = HUID; s = s * GROOT
    adem = math.sin(t * 2.2 + seed) * 3 * s
    y = y - sprong * s
    wb = math.sin(t * 9) * wiebel
    hip_y = y - 105 * s
    # benen
    if not zit:
        for k in (-1, 1):
            sw = math.sin(t * 9 + (0 if k < 0 else math.pi)) * 18 * loop
            p.lijn([(x + k * 22 * s, hip_y), (x + k * 24 * s + sw * s, y - 8 * s)], R["been"], 30 * s)
            p.ovaal(x + k * 26 * s + sw * s + k * 6 * s, y - 4 * s, 22 * s, 11 * s, (70, 50, 40) if not R.get("harnas") else (130, 138, 150), rand=4 * s)
    # romp
    sh_y = y - 240 * s + adem + wb * 0.3
    rx = x + wb
    if R.get("mantel"):
        p.veelhoek([(rx - 62 * s, sh_y + 6 * s), (rx + 62 * s, sh_y + 6 * s), (rx + 92 * s, y - 6 * s), (rx - 92 * s, y - 6 * s)], (120, 25, 35))
    if R.get("jurk"):
        p.veelhoek([(rx - 50 * s, sh_y), (rx + 50 * s, sh_y), (rx + 82 * s, y - 10 * s), (rx - 82 * s, y - 10 * s)], R["romp"])
    else:
        p.veelhoek([(rx - 52 * s, sh_y), (rx + 52 * s, sh_y), (rx + 64 * s, hip_y + 20 * s), (rx - 64 * s, hip_y + 20 * s)], R["romp"])
        p.lijn([(rx - 60 * s, hip_y + 4 * s), (rx + 60 * s, hip_y + 4 * s)], (90, 60, 40) if not R.get("harnas") else (110, 80, 50), 10 * s, rand=False)
    if R.get("harnas"):
        p.boog([rx - 40 * s, sh_y + 10 * s, rx + 40 * s, sh_y + 80 * s], 200, 340, 4 * s, (235, 240, 250))
        p.ovaal(rx - 50 * s, sh_y + 8 * s, 26 * s, 20 * s, (190, 198, 210), rand=4 * s); p.ovaal(rx + 50 * s, sh_y + 8 * s, 26 * s, 20 * s, (190, 198, 210), rand=4 * s)
    if rol == "vijand":
        p.veelhoek([(rx - 22 * s, sh_y + 20 * s), (rx + 22 * s, sh_y + 20 * s), (rx, sh_y + 70 * s)], (240, 210, 60), rand=3 * s)
    # armen
    akl = R["romp"] if not R.get("harnas") else (175, 183, 196)
    hand = HUID if not R.get("harnas") else (160, 168, 180)
    handen = []
    for k, (hk, bg) in zip((-1, 1), armen):
        handen.append(arm(p, rx + k * 50 * s, sh_y + 14 * s, hk, bg, 150, akl, k, s, hand))
    # hoofd
    hx, hy = rx + math.sin(t * 1.3 + seed) * 2 * s, sh_y - 74 * s + adem * 0.5
    if R.get("muts") == "kap":
        p.ovaal(hx, hy - 4 * s, 82 * s, 82 * s, R["kap"])
    if R.get("muts") == "hoofddoek":
        p.ovaal(hx, hy, 84 * s, 84 * s, R["kap"])
    p.ovaal(hx, hy, 70 * s, 72 * s, HUID)
    # haar / helm / hoofddeksels
    if R.get("helm") and rol == "ridder":
        p.d.chord([(hx - 78 * s) * SS, (hy - 92 * s) * SS, (hx + 78 * s) * SS, (hy + 30 * s) * SS], 180, 360, fill=(170, 178, 190), outline=LIJN, width=int(5 * s * SS))
        p.d.rectangle([(hx - 80 * s) * SS, (hy - 34 * s) * SS, (hx - 62 * s) * SS, (hy + 60 * s) * SS], fill=(170, 178, 190), outline=LIJN, width=int(5 * s * SS))
        p.d.rectangle([(hx + 62 * s) * SS, (hy - 34 * s) * SS, (hx + 80 * s) * SS, (hy + 60 * s) * SS], fill=(170, 178, 190), outline=LIJN, width=int(5 * s * SS))
        p.lijn([(hx - 40 * s, hy - 70 * s), (hx + 40 * s, hy - 70 * s)], (230, 236, 245), 4 * s, rand=False)
        # opgeklapt vizier
        p.veelhoek([(hx - 60 * s, hy - 88 * s), (hx + 60 * s, hy - 88 * s), (hx + 40 * s, hy - 112 * s), (hx - 40 * s, hy - 112 * s)], (150, 158, 170), rand=4 * s)
    elif R.get("kapje"):
        p.d.chord([(hx - 74 * s) * SS, (hy - 86 * s) * SS, (hx + 74 * s) * SS, (hy + 20 * s) * SS], 180, 360, fill=(130, 136, 146), outline=LIJN, width=int(5 * s * SS))
        p.lijn([(hx, hy - 86 * s), (hx, hy - 60 * s)], (100, 106, 116), 6 * s, rand=False)
    elif R.get("muts") not in ("kap", "hoofddoek"):
        p.d.chord([(hx - 72 * s) * SS, (hy - 76 * s) * SS, (hx + 72 * s) * SS, (hy + 10 * s) * SS], 180, 360, fill=R["haar"], outline=LIJN, width=int(5 * s * SS))
        for k in (-1, 1): p.ovaal(hx + k * 62 * s, hy - 12 * s, 14 * s, 24 * s, R["haar"], rand=4 * s)
    if R.get("muts") == "slaapmuts":
        p.veelhoek([(hx - 70 * s, hy - 40 * s), (hx + 70 * s, hy - 40 * s), (hx + 110 * s, hy - 120 * s)], (90, 110, 170))
        p.ovaal(hx + 112 * s, hy - 122 * s, 14 * s, 14 * s, (240, 240, 240), rand=4 * s)
    if R.get("kroon"):
        p.veelhoek([(hx - 54 * s, hy - 58 * s), (hx + 54 * s, hy - 58 * s), (hx + 54 * s, hy - 84 * s), (hx + 27 * s, hy - 70 * s),
                    (hx, hy - 92 * s), (hx - 27 * s, hy - 70 * s), (hx - 54 * s, hy - 84 * s)], (240, 195, 60), rand=4 * s)
    gezicht(p, hx, hy, s, emo, t, praten, kijk, seed, geen_mond=bool(R.get("baard")))
    if R.get("baard"):
        p.d.chord([(hx - 62 * s) * SS, (hy - 10 * s) * SS, (hx + 62 * s) * SS, (hy + 135 * s) * SS], 0, 180, fill=R["baard"], outline=LIJN, width=int(5 * s * SS))
        if praten or emo == "schreeuw":
            o = 0.5 + 0.5 * abs(math.sin(t * 15))
            p.ovaal(hx, hy + 52 * s, 20 * s, 6 * s + 13 * s * o, (150, 40, 50), rand=5 * s)
        elif emo == "boos":
            p.boog([hx - 18 * s, hy + 44 * s, hx + 18 * s, hy + 66 * s], 200, 340, 5 * s)
        else:
            p.lijn([(hx - 14 * s, hy + 50 * s), (hx + 14 * s, hy + 50 * s)], LIJN, 5 * s, rand=False)
        p.lijn([(hx - 34 * s, hy + 36 * s), (hx, hy + 28 * s), (hx + 34 * s, hy + 36 * s)], (225, 225, 230), 10 * s)
    return handen

# ---------------------------------------------------------------- dieren en spullen
def paard(p, x, y, s, t, kl=(140, 90, 55), loop=0.0, ezel=False, emo_oog=1.0):
    s = s * 1.7
    mane = (70, 45, 30) if not ezel else (90, 90, 95)
    for k, ph in ((-1, 0), (1, math.pi)):
        for vx in (-70, 70):
            sw = math.sin(t * 10 + ph + vx) * 16 * loop
            p.lijn([(x + vx * s + k * 10 * s, y - 120 * s), (x + vx * s + k * 10 * s + sw * s, y - 8 * s)], kl, 22 * s)
    p.ovaal(x, y - 150 * s, 115 * s, 58 * s, kl)
    p.lijn([(x - 112 * s, y - 165 * s), (x - 150 * s, y - 120 * s + math.sin(t * 3) * 6 * s)], mane, 16 * s)
    p.lijn([(x + 80 * s, y - 175 * s), (x + 118 * s, y - 250 * s)], kl, 44 * s)
    hx, hy = x + 140 * s, y - 262 * s
    p.ovaal(hx, hy, 52 * s, 34 * s, kl)
    p.ovaal(hx + 44 * s, hy + 10 * s, 24 * s, 22 * s, (kl[0] - 25, kl[1] - 20, kl[2] - 15))
    oor = 46 if ezel else 22
    for d in (-12, 8): p.veelhoek([(hx - 14 * s + d * s, hy - 26 * s), (hx - 2 * s + d * s, hy - 26 * s), (hx - 8 * s + d * s, hy - (26 + oor) * s)], kl, rand=4 * s)
    p.ovaal(hx + 8 * s, hy - 8 * s, 9 * s, 10 * s * emo_oog, (255, 255, 255), rand=3 * s); p.ovaal(hx + 10 * s, hy - 7 * s, 4 * s, 5 * s, LIJN, rand=0)
    if not ezel:
        p.lijn([(x + 60 * s, y - 205 * s), (x + 100 * s, y - 275 * s)], mane, 14 * s, rand=False)
    return hx, hy

def pijl(p, x, y, hoek, s=1.0):
    dx, dy = math.cos(hoek), math.sin(hoek)
    p.lijn([(x - dx * 90 * s, y - dy * 90 * s), (x, y)], (120, 85, 50), 6 * s)
    p.veelhoek([(x + dx * 16 * s, y + dy * 16 * s), (x - dy * 9 * s, y + dx * 9 * s), (x + dy * 9 * s, y - dx * 9 * s)], (150, 155, 165), rand=3 * s)
    for k in (-1, 1):
        p.veelhoek([(x - dx * 90 * s, y - dy * 90 * s), (x - dx * 70 * s, y - dy * 70 * s), (x - dx * 95 * s - k * dy * 14 * s, y - dy * 95 * s + k * dx * 14 * s)], (230, 230, 230), rand=2 * s)

def munt(p, x, y, r):
    p.ovaal(x, y, r, r, (245, 200, 60), rand=4); p.ovaal(x, y, r * 0.65, r * 0.65, (255, 220, 100), rand=0)

def knal(p, x, y, txt, maat, sch):
    pts = []
    for i in range(16):
        a = i / 16 * 2 * math.pi; r = (maat * 1.4 if i % 2 == 0 else maat * 0.9) * sch
        pts.append((x + math.cos(a) * r * 1.4, y + math.sin(a) * r))
    p.veelhoek(pts, (255, 225, 70), rand=6)
    p.tekst(x, y, txt, maat * 0.7 * sch, (230, 60, 50), rand=6)

def bordje(p, x, y, txt, maat=46, kl=(255, 245, 225), sch=1.0):
    f = ImageFont.truetype(FONT, max(1, int(maat * sch * SS))); bb = p.d.textbbox((0, 0), txt, font=f)
    w, h = (bb[2] - bb[0]) / SS + 50 * sch, (bb[3] - bb[1]) / SS + 34 * sch
    p.d.rounded_rectangle([(x - w / 2) * SS, (y - h / 2) * SS, (x + w / 2) * SS, (y + h / 2) * SS], radius=int(16 * SS), fill=kl, outline=LIJN, width=int(6 * SS))
    p.d.text((x * SS, y * SS), txt, font=f, fill=LIJN, anchor="mm")

# ---------------------------------------------------------------- shots
def shot_van(t):
    naam, t0 = SHOTS[0]
    for n, s0 in SHOTS:
        if t >= s0 - 0.05: naam, t0 = n, s0
    return naam, t0

def frame(t):
    naam, t0 = shot_van(t); u = t - t0
    nxt = [s0 for n, s0 in SHOTS if s0 > t0 + 0.01]; dur = (nxt[0] if nxt else EIND) - t0
    zoom = 1.0 + 0.05 * ease(u / dur); fx, fy = 0.5, 0.55
    bgnaam, sfeer = {"s01": ("slaapkamer", "nacht"), "s02": ("wapenkamer", None), "s03": ("wapenkamer", None), "s04": ("zaal", None),
                     "s05": ("troonzaal", None), "s06": ("regenweg", "regen"), "s07": ("stal", None), "s08": ("slagveld", None),
                     "s09": ("slagveld", None), "s10": ("slagveld", None), "s11": ("kamp", None), "s12": ("landweg", None),
                     "s13": ("troonzaal", None), "s14": ("troonzaal", None), "s15": ("landweg", None)}[naam]
    im = decor(bgnaam, sfeer).copy(); d = ImageDraw.Draw(im); p = Pen(d); pr = praat(t)
    if naam == "s01":
        # servant trapt de deur open (van rechts), ridder schrikt wakker
        tk = zin_t(1) + 0.34 * (ZIN[0][1] - ZIN[0][0]) - t0          # "kicks"
        kx = 1600 - 420 * uit((u - tk + 0.25) / 0.25) if u > tk - 0.25 else 2200
        if u > tk - 0.25:
            figuur(p, "knecht", kx, 960, 1.0, "blij" if u > zin_t(2) - t0 else "neutraal", t, armen=((40, 30), (150, 10) if u > zin_t(2) - t0 else (15, 10)), seed=2,
                   praten=False)
        if tk <= u < tk + 0.6: knal(p, 1480, 330, "BAM!", 80, pop((u - tk) / 0.3))
        emo = "slaap" if u < tk else "geschrokken" if u < zin_t(2) - t0 else "moe"
        spr = 60 * math.sin(math.pi * min(1, max(0, (u - tk) / 0.35))) if u > tk else 0
        figuur(p, "ridder_nacht", 620, 960, 1.0, emo, t, armen=((150, -20), (150, -20)) if tk <= u < tk + 0.5 else ((12, 0), (12, 0)), sprong=spr, seed=1)
        if u < tk:
            for i in range(3):
                zz = (u * 0.8 + i * 0.33) % 1
                p.tekst(720 + zz * 90 + i * 10, 640 - zz * 160, "z", 40 + 20 * zz, (230, 230, 255), rand=5)
        bordje(p, 220, 110, "4:00 AM", 54)
    elif naam == "s02":
        tr = math.sin(u * 6) * 0.5 + 0.5
        figuur(p, "ridder_wambuis", 820, 970, 1.0, "pijn" if (u % 1.2) < 0.5 else "moe", t, armen=((80, 0), (80, 0)), wiebel=6 * tr, seed=1)
        figuur(p, "knecht", 1180, 970, 0.95, "boos", t, armen=((75, -20), (60, 10)), seed=2, kant_kijk=-1)
        p.lijn([(1060, 760), (900 - 20 * tr, 800)], (120, 80, 45), 10)
        bordje(p, 1500, 200, "+30 MIN", 60, sch=pop(u / 0.4))
    elif naam == "s03":
        wb = 10
        figuur(p, "ridder", 820, 975, 1.05, "nerveus", t, armen=((25, 0), (25, 0)), wiebel=wb, seed=1)
        if u > 0.9:
            figuur(p, "kind", 1250, 975, 0.62, "blij", t, armen=((160, 0), (160, 0)), seed=4)
            p.tekst(1060, 760, "=", 140, (255, 255, 255), rand=10)
        bordje(p, 820, 210, "≈ 20 KG", 60, sch=pop(u / 0.4))
    elif naam == "s04":
        tb = zin_t(5) + 0.62 * (ZIN[4][1] - ZIN[4][0]) - t0    # "break a tooth"
        bite = tb - 0.35 <= u
        emo = "blij" if u < tb - 0.35 else "pijn"
        hnd = figuur(p, "ridder", 860, 985, 1.0, emo, t, armen=((20, 0), (140, -110) if u < tb + 0.4 else (40, 20)), seed=1)
        bx, by = hnd[1]
        if u < tb + 0.4:
            p.ovaal(bx + 10, by - 10, 46, 30, (200, 150, 80)); p.boog([bx - 25, by - 30, bx + 45, by + 5], 200, 330, 4, (240, 200, 130))
        else:
            p.ovaal(1060, 930, 46, 30, (200, 150, 80))
        if tb <= u < tb + 0.8:
            knal(p, 1150, 420, "CRACK!", 70, pop((u - tb) / 0.3))
            tx, ty = 960 + (u - tb) * 500, 560 - (u - tb) * 600 + 1200 * (u - tb) ** 2
            p.d.rounded_rectangle([(tx - 10) * SS, (ty - 13) * SS, (tx + 10) * SS, (ty + 13) * SS], radius=int(5 * SS), fill=(255, 255, 255), outline=LIJN, width=int(4 * SS))
    elif naam == "s05":
        tw, ta = zin_t(7) - t0, zin_t(8) - t0
        heer_emo = "neutraal" if u < tw else "schreeuw" if u < ta else "boos"
        figuur(p, "heer", 960, 860, 0.95, heer_emo, t, armen=((20, 0), (95, -10) if u >= tw else (20, 0)), seed=3, praten=(u < tw and pr))
        emo = "neutraal" if u < tw else "verbaasd" if u < ta else "verveeld"
        figuur(p, "ridder", 520, 990, 1.05, emo, t, armen=((15, 0), (15, 0)), seed=1)
        if tw <= u < ta: knal(p, 1320, 300, "WAR!", 70, pop((u - tw) / 0.3))
    elif naam == "s06":
        x = 380 + 300 * (u / dur)
        figuur(p, "ridder", x, 985, 1.0, "verdrietig", t, armen=((10, 0), (10, 0)), loop=1.0, seed=1)
        # wolkje boven het hoofd
        cx, cy = x, 300
        for dx, r in ((-60, 46), (0, 62), (60, 46)): p.ovaal(cx + dx, cy, r, r * 0.75, (120, 125, 135), rand=5)
        rng = random.Random(int(t * FPS))
        for i in range(120):
            rx, ry = rng.uniform(0, W), (rng.uniform(0, H) + t * 900) % H
            d.line([(rx * SS, ry * SS), ((rx - 8) * SS, (ry + 36) * SS)], fill=(200, 210, 225), width=int(3 * SS))
        wk = 1 + min(2, int(u / dur * 3))
        bordje(p, 1600, 140, f"WEEK {wk}", 58)
    elif naam == "s07":
        paard(p, 1010, 970, 1.15, t)
        figuur(p, "ridder", 520, 985, 1.0, "trots", t, armen=((40, 60), (40, 60)), seed=1)
        if u > 0.6:
            figuur(p, "boer", 1560, 985, 0.95, "verbaasd", t, armen=((10, 0), (150, 0)), seed=5)
        bordje(p, 1180, 360, "= 10 YEARS OF PAY", 46, sch=pop((u - 0.3) / 0.4) if u > 0.3 else 0.01)
    elif naam == "s08":
        ta = 0.9
        hv = 1010 - (1500 * ease((u - ta - 0.4) / 0.9) if u > ta + 0.4 else 0)
        paard(p, hv, 970, 1.15, t, loop=1.0 if u > ta + 0.4 else 0.0, emo_oog=1.4 if u > ta else 1.0)
        figuur(p, "ridder", 560, 985, 1.0, "geschrokken" if u > ta + 0.4 else "trots", t, armen=((40, 60), (40, 60)) if u < ta else ((150, 0), (150, 0)), seed=1)
        for i in range(5):
            ti = ta + i * 0.12 - 0.5
            if u > ti:
                v = min(1, (u - ti) / 0.5); x = 2000 - 900 * v; y = 560 + i * 40
                if v < 1: pijl(p, x, y, math.pi, 1.0)
    elif naam == "s09":
        tm = zin_t(13) - t0
        vx = 2000 - 520 * uit(u / 1.2)
        for i, off in enumerate((0, 240)):
            emo = "boos" if u < tm else "hebzucht"
            figuur(p, "vijand", vx + off, 985, 0.95, emo, t, armen=((20, 0), (120, -60)), seed=6 + i, loop=1.0 if u < 1.2 else 0.0)
            if u < tm: p.lijn([(vx + off + 60, 980), (vx + off - 30, 520)], (130, 95, 60), 9)
        figuur(p, "ridder", 620, 985, 1.0, "bang" if u < tm + 0.6 else "verbaasd", t, armen=((30, 40), (30, 40)), seed=1, wiebel=4 if u < tm else 0)
    elif naam == "s10":
        for i, off in enumerate((0, 240)):
            figuur(p, "vijand", 1480 + off, 985, 0.95, "hebzucht", t, armen=((140, 0), (140, 0)), seed=6 + i)
        figuur(p, "ridder", 620, 985, 1.0, "nerveus", t, armen=((10, 0), (10, 0)), seed=1)
        for i in range(9):
            ti = 0.2 + i * 0.12
            if u > ti:
                v = uit((u - ti) / 0.4); munt(p, 620 + (i % 3 - 1) * 70, 300 - (i // 3) * 60 - 30 * (1 - v), 28 * v + 0.1)
        bordje(p, 620, 90, "VALUE: A LOT", 50, sch=pop(u / 0.4))
    elif naam == "s11":
        figuur(p, "ridder", 560, 990, 1.0, "verdrietig", t, armen=((-10, 30), (-10, 30)), seed=1)
        p.lijn([(470, 770), (650, 790)], (180, 150, 90), 12); p.lijn([(470, 820), (650, 840)], (180, 150, 90), 12)
        figuur(p, "vijand", 1250, 990, 0.95, "hebzucht", t, armen=((40, 20), (60, -40 + 20 * math.sin(u * 14))), seed=6)
        if u > 1.3:
            sc_ = pop((u - 1.3) / 0.4)
            p.d.rounded_rectangle([(1450) * SS, (250) * SS, (1800) * SS, (520) * SS], radius=int(20 * SS), fill=(240, 225, 185), outline=LIJN, width=int(6 * SS))
            p.tekst(1625, 320, "THE BILL", 44 * sc_, LIJN, rand=0)
            p.tekst(1625, 420, "RANSOM", 54 * sc_, (180, 40, 40), rand=0)
    elif naam == "s12":
        tr = zin_t(17) - t0
        if u < tr:
            hm = figuur(p, "moeder", 1250, 985, 0.95, "verdrietig", t, armen=((70, -30), (10, 0)), seed=7)
            bx, by = hm[0]
            p.ovaal(bx, by + 30, 40, 44, (150, 110, 60)); p.lijn([(bx - 16, by - 8), (bx + 16, by - 8)], (110, 80, 40), 8)
            munt(p, bx - 20, by - 40 - 20 * abs(math.sin(u * 4)), 18); munt(p, bx + 22, by - 52 - 20 * abs(math.cos(u * 4)), 18)
            figuur(p, "ridder", 650, 985, 1.0, "verlegen", t, armen=((10, 0), (10, 0)), seed=1)
        else:
            x = 1500 - 900 * ((u - tr) / (dur - tr))
            bob = abs(math.sin(u * 9)) * 10
            paard(p, x, 985, 0.8, t, kl=(128, 104, 86), loop=1.0, ezel=True)
            rug = 985 - 150 * 0.8 * 1.7 - 52 * 0.8 * 1.7 + 14
            hd = figuur(p, "ridder", x - 10, rug + 105 * 0.8 * GROOT - bob, 0.8, "verlegen", t, armen=((25, -10), (70, 20)), zit=True, seed=1)
            # zadeldeken over de rug
            p.veelhoek([(x - 70, rug - 6 - bob), (x + 60, rug - 6 - bob), (x + 52, rug + 62 - bob), (x - 62, rug + 62 - bob)], (170, 40, 45), rand=4)
            # been aan de voorkant, hangt langs de flank
            p.lijn([(x - 4, rug + 8 - bob), (x + 18, rug + 112 - bob)], (175, 183, 196), 30)
            p.ovaal(x + 28, rug + 116 - bob, 24, 12, (130, 138, 150), rand=4)
            # teugel van hand naar ezelkop
            hx2, hy2 = x + 140 * 0.8 * 1.7, 985 - 262 * 0.8 * 1.7
            p.lijn([hd[1], (hx2 + 20, hy2 + 14)], (90, 60, 40), 5, rand=False)
    elif naam in ("s13", "s14"):
        ts = naam == "s14"
        if ts: zoom = 1.0 + 0.25 * uit(u / 0.5); fx, fy = 0.52, 0.42
        figuur(p, "heer", 960, 860, 0.95, "schreeuw" if ts else "boos", t, armen=((20, 0), (95, -10)) if ts else ((20, 0), (20, 0)), seed=3, praten=False)
        figuur(p, "ridder", 520, 990, 1.05 * (0.92 if ts else 1.0), "bang" if ts else "nerveus", t, armen=((15, 0), (15, 0)), seed=1, wiebel=3 if ts else 0)
        if ts: knal(p, 1330, 280, "MY HORSE?!", 64, pop(u / 0.3))
    elif naam == "s15":
        figuur(p, "ridder", 960, 990, 1.05, "nerveus", t, armen=((100, -70), (100, -70)), seed=1)
        if u > 0.3:
            sc_ = pop((u - 0.3) / 0.5)
            p.d.rounded_rectangle([340 * SS, 90 * SS, 1580 * SS, 300 * SS], radius=int(28 * SS), fill=(255, 245, 225), outline=LIJN, width=int(8 * SS))
            p.tekst(960, 195, "Still want to be a knight?", 76 * sc_, LIJN, rand=0)
    # camera-zoom
    if zoom > 1.001:
        cw, ch = im.width / zoom, im.height / zoom
        x0 = min(max(fx * im.width - cw / 2, 0), im.width - cw); y0 = min(max(fy * im.height - ch / 2, 0), im.height - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch)))
    return im.resize((W, H), Image.LANCZOS)

def maak(f):
    pad = os.path.join(HIER, "frames", f"f_{f:05d}.png")
    if not os.path.exists(pad): frame(f / FPS).save(pad)

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "still":
        os.makedirs(os.path.join(HIER, "stills"), exist_ok=True)
        for x in sys.argv[2:]: frame(float(x)).save(os.path.join(HIER, "stills", f"s_{float(x):06.2f}.png"))
    else:
        from multiprocessing import Pool
        os.makedirs(os.path.join(HIER, "frames"), exist_ok=True)
        n = int(EIND * FPS)
        with Pool(6) as pool: pool.map(maak, range(n), chunksize=8)
        print("frames", n)
