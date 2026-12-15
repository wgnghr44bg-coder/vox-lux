"""History Was Rough - lange video wo 16 dec 2026: 'Why Life in the Middle Ages Was Worse Than You Think'.
Liggend 1920x1080, ZONDER ondertitels/titel/hoofdstukkaarten (eigenaar 14 dec). Bouwset tools/stokpop (Controle, hand).
Data (stem, decors, muziek) in C:/Users/rane/Videos/historywasrough/2026-12-16-middeleeuwen/ (stem nooit in git).
  python maak.py still <t> [<t> ...]   -> werk/still-<t>.jpg
  python maak.py blad                  -> werk/blad-NN.jpg (1 beeld per zin, met de zin eronder)
  python maak.py render [werkers]      -> werk/beeld.mp4 (parallel), stopt met exit 2 bij controle-fouten
Elke zin = eigen actie: de 'speler' van die zin (gekozen op sleutelwoorden) loopt naar voren, krijgt houding,
voorwerp in de hand (hand() + C.vast) en emotie; de anderen kijken naar hem. Camera beweegt per zin.
"""
import sys, math, random, re, subprocess, os
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = Path(r"C:/Users/rane/Documents/vox-lux-routine")
sys.path.insert(0, str(REPO / "geschiedenis" / "proef-volga2"))
import anim as A
sys.path.insert(0, str(REPO / "tools"))
from stokpop.controle import Controle, hand

M = Path(r"C:/Users/rane/Videos/historywasrough/2026-12-16-middeleeuwen")
WERK = M / "werk"; WERK.mkdir(exist_ok=True)
W, H, FPS, INK = 1920, 1080, 30, A.INK
F = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", n)

# ---------------- zinnen + scènes ----------------
ZIN = []   # (nr, start, eind, decor, tekst)
INVOEG = {18: "kerk", 19: "oogst"}   # "A church." / "Some fields." krijgen even hun eigen beeld
dec = None
for r in (M / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    if not r.strip(): continue
    p = r.split("\t"); dec = p[3].strip() or dec
    ZIN.append((int(p[0]), float(p[1]), float(p[2]), INVOEG.get(int(p[0]), dec), p[4].strip()))
EIND = ZIN[-1][2] + 3.0
SCENES = []   # (start, decor, [zin-index])
for i, z in enumerate(ZIN):
    if i == 0 or z[3] != ZIN[i - 1][3]:
        SCENES.append([0.0 if i == 0 else z[1] - 0.45, z[3], []])
    SCENES[-1][2].append(i)
OVERGANG = 0.5


def tussen(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)


# ---------------- decors ----------------
_BG = {}


def bg(n):
    if n not in _BG:
        im = Image.open(M / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.BICUBIC)
        _BG[n] = im
    return _BG[n]


def perkament():
    g = random.Random(4); im = Image.new("RGB", (W, H), (232, 216, 180)); d = ImageDraw.Draw(im)
    for _ in range(900):
        x, y, r = g.uniform(0, W), g.uniform(0, H), g.uniform(2, 30)
        c = g.randint(-14, 8); d.ellipse((x - r, y - r, x + r, y + r), fill=(232 + c, 214 + c, 176 + c))
    im = im.filter(ImageFilter.GaussianBlur(6)); d = ImageDraw.Draw(im)
    for i in range(40): d.rectangle((i * 3, i * 3, W - i * 3, H - i * 3), outline=(200 - i, 170 - i, 120 - i))
    return im.filter(ImageFilter.GaussianBlur(3))


# ---------------- kostuums ----------------
def K(t, r=(90, 70, 40)): return dict(tuniek=t, riem=r)
ROL = {   # kleding, hoofd, baard, haar, maat
    "jij":      (K((128, 98, 60)), "kap", (92, 64, 40), None, 1.0, (110, 84, 52)),
    "vrouw":    (K((150, 72, 62)), "coif", None, (120, 74, 40), 0.95, None),
    "kind":     (K((160, 140, 80)), None, None, (140, 96, 50), 0.62, None),
    "boer2":    (K((96, 110, 70)), "pet", (70, 50, 36), None, 1.0, (80, 96, 60)),
    "boer3":    (K((112, 92, 110)), "kap", None, None, 0.98, (90, 74, 92)),
    "heer":     (K((70, 58, 132), (220, 180, 70)), "muts", (60, 42, 30), None, 1.04, (150, 30, 40)),
    "priester": (K((42, 40, 46)), "kalot", None, None, 1.0, (30, 30, 34)),
    "molenaar": (K((214, 208, 190)), "pet", (120, 90, 60), None, 1.02, (230, 226, 214)),
    "barbier":  (K((84, 118, 150), (240, 240, 232)), "pet", (40, 32, 28), None, 1.0, (60, 60, 70)),
    "rechter":  (K((150, 30, 36), (230, 190, 80)), "kalot", (200, 200, 205), None, 1.02, (20, 20, 22)),
    "beul":     (K((40, 38, 40)), "kapzwart", None, None, 1.04, None),
    "koning":   (K((176, 30, 40), (232, 186, 58)), "kroon", None, (200, 150, 70), 0.9, None),
    "tyler":    (K((120, 80, 50)), "pet", (110, 60, 30), None, 1.04, (90, 60, 40)),
    "burgem":   (K((40, 70, 120), (232, 186, 58)), "muts", (90, 80, 70), None, 1.02, (30, 30, 40)),
    "soldaat":  (K((120, 124, 130)), "helm", None, None, 1.0, None),
    "oud":      (K((110, 104, 96)), "kap", (225, 225, 228), None, 0.95, (120, 110, 100)),
    "oudvrouw": (K((96, 84, 110)), "coif", None, (220, 220, 224), 0.92, None),
    "ziek":     (K((128, 98, 60)), "kap", (92, 64, 40), None, 1.0, (110, 84, 52)),
    "geesel":   (K((235, 232, 222)), "kapwit", None, None, 1.0, None),
}

# ---------------- cast per decor (x in wereld, y voeten) ----------------
CAST = {
    "galg": [("rechter", 560), ("beul", 1180), ("jij", 300), ("vrouw", 1500), ("boer2", 1700), ("kind", 1340)],
    "dorp": [("jij", 760), ("vrouw", 1060), ("heer", 1500), ("boer2", 380)],
    "hut": [("vrouw", 1250), ("jij", 1520), ("kind", 380)],
    "kerk": [("priester", 960), ("jij", 620), ("vrouw", 1260)],
    "akker": [("jij", 800), ("kind", 1150), ("boer2", 450), ("heer", 1550)],
    "landhuis": [("heer", 1250), ("jij", 700), ("boer2", 420), ("vrouw", 1560)],
    "molen": [("molenaar", 1100), ("jij", 660), ("vrouw", 1480)],
    "oogst": [("jij", 760), ("vrouw", 1100), ("kind", 1380), ("boer2", 420)],
    "winter": [("jij", 820), ("vrouw", 1120), ("kind", 1340)],
    "feestzaal": [("heer", 1250), ("jij", 700), ("vrouw", 960), ("boer2", 450), ("kind", 1500)],
    "keuken": [("vrouw", 820), ("jij", 560), ("kind", 250)],
    "regen": [("jij", 760), ("vrouw", 1060), ("kind", 1300)],
    "barbier": [("barbier", 1180), ("jij", 820), ("oudvrouw", 1560)],
    "badhuis": [("jij", 800), ("vrouw", 1150), ("boer2", 450)],
    "straat": [("jij", 760), ("vrouw", 1160), ("boer2", 1450)],
    "beerput": [("boer2", 900), ("jij", 1260)],
    "schandpaal": [("jij", 960), ("boer2", 520), ("vrouw", 1380), ("kind", 1640), ("boer3", 300)],
    "vijver": [("priester", 1300), ("jij", 800), ("rechter", 420)],
    "rechtszaal": [("rechter", 960), ("jij", 560), ("beul", 1460)],
    "bruiloft": [("jij", 820), ("vrouw", 1060), ("priester", 1330), ("heer", 470)],
    "ouderdom": [("oud", 620), ("jij", 1000), ("vrouw", 1260)],
    "haven": [("jij", 430), ("boer2", 180), ("vrouw", 660)],
    "kaart": [],
    "pestdorp": [("priester", 1000), ("jij", 640), ("vrouw", 1300)],
    "kerkhof": [("jij", 700), ("vrouw", 1000), ("priester", 1350)],
    "westminster": [("koning", 960), ("heer", 1300), ("burgem", 640)],
    "londen": [("tyler", 900), ("jij", 620), ("boer2", 1180), ("boer3", 1420)],
    "smithfield": [("koning", 1150), ("tyler", 700), ("burgem", 1450), ("jij", 380)],
    "herberg": [("jij", 760), ("vrouw", 1040), ("boer2", 1300)],
    "lente": [("jij", 820), ("vrouw", 1080), ("kind", 1340), ("boer2", 500)],
}
GRONDY = {"haven": 1040, "vijver": 1040, "beerput": 1030}   # standaard 1020
SCHAAL = 330

# ---------------- woorden -> speler, houding, voorwerp, emotie ----------------
def kies(tekst, decor, cast):
    t = " " + tekst.lower() + " "
    rollen = [c[0] for c in cast]
    spel = None
    regels = [("rechter", r"court|judge|sentenced|guilty|innocent|lawyer|trial"), ("beul", r"executioner|hanged"),
              ("heer", r"\blord|manor|lords"), ("priester", r"priest|church|baptis|god |pray"), ("molenaar", r"miller|mill"),
              ("barbier", r"barber|doctor|teeth|blood"), ("koning", r"king|richard"), ("tyler", r"wat tyler|leader|rebels|crowd"),
              ("burgem", r"mayor"), ("kind", r"child|children|baby|babies|kids"), ("vrouw", r"women|woman|mother|midwife|wife|daughter|wise woman|brewing"),
              ("oud", r"old|older|grew old")]
    for rol, pat in regels:
        if rol in rollen and re.search(pat, t): spel = rol; break
    if spel is None: spel = "jij" if "jij" in rollen else (rollen[0] if rollen else None)
    vw = None
    for v, pat in [("rol", r"receipt|record|written|wrote|law |statute|deal|advice"), ("munt", r"pay|paid|fee|tax|wage|bill|price|tithe|profit|money|fined"),
                   ("beker", r"\bale\b|drink|drank|beer"), ("kom", r"pottage|stew|ate |eat |food|meal|meat|bacon"), ("brood", r"bread"),
                   ("zak", r"grain|flour|seed|bushels"), ("schoffel", r"plough|weeding|sowing|strips|work|farm|field"), ("sikkel", r"harvest|haymaking|crops"),
                   ("bundel", r"baby|babies|born|birth|wrapped"), ("kaars", r"candle|rushlight"), ("kip", r"hens|eggs|chicken"),
                   ("hout", r"firewood|wood"), ("emmer", r"water|basin|wash|bath"), ("ijzer", r"iron"), ("tang", r"teeth|bloodletting|let some out|let your blood"),
                   ("kruid", r"herb|remed"), ("fakkel", r"burned|burning|fire"), ("vork", r"revolt|marched|rebels|enough"), ("zwaard", r"struck|fight|killed|executed"),
                   ("vaatje", r"barrel|waste|cesspit")]:
        if re.search(pat, t): vw = v; break
    emo = None
    for e, pat in [("bang", r"died|die |dying|death|sick|plague|fever|dangerous|drowned|terrible|worst|famine|hungry|weaker|panic|swelling|dark patches|murder|worse|darkest|attacked"),
                   ("vies", r"smell|waste|disgusting|toilet|gutter|flies|salty|dirty|rotten"),
                   ("boos", r"cheat|hurt|unfair|fee|tithe|blame|poll tax|no one|refus|broken|failed|had enough|said no"),
                   ("blij", r"danc|feast|party|christmas|singing|games|love|surprise|better|laughed|went home|free|yes|married")]:
        if re.search(pat, t): emo = e; break
    hou = "praat"
    if re.search(r"walk|marched|came running|chase|ran away|rode|moved|go(es)? from house", t): hou = "loop"
    if re.search(r"shout|hue and cry|blamed|struck|had enough|burned", t): hou = "roep"
    if re.search(r"danc|played|party|singing", t): hou = "dans"
    if emo == "bang" and hou == "praat": hou = "schrik"
    if re.search(r"\?|here is|remember|imagine|now,|so,|but here", t) and hou == "praat": hou = "wijs"
    return spel, hou, vw, emo


PLAN = []   # per zin: dict
for si, (s0, decor, idx) in enumerate(SCENES):
    cast = CAST.get(decor, [])
    for k, i in enumerate(idx):
        spel, hou, vw, emo = kies(ZIN[i][4], decor, cast)
        PLAN.append(dict(scene=si, k=k, spel=spel, hou=hou, vw=vw, emo=emo))
# handmatige verbeteringen (wat gezegd wordt gebeurt in beeld)
def zet(nr, **kw): PLAN[nr - 1].update(kw)
zet(1, spel="beul", hou="wijs", vw=None, emo="boos"); zet(2, spel="rechter", hou="houd", vw="munt", emo=None); zet(3, spel="rechter", vw="rol", hou="houd")
zet(4, spel="vrouw", hou="praat", emo=None)
for n in range(1, 14): PLAN[n - 1]["varken"] = True
# ---- per zin: camera-focus op wat genoemd wordt (foc = wereld x, y, zoom), extra handelingen (x), andere speler/houding ----
def Z(nrs, **kw):
    for n in (nrs if isinstance(nrs, (list, tuple, range)) else [nrs]): zet(n, **kw)
Z(1, foc=(950, 700, 1.5), x=("varkengalg",)); Z(2, x=("varkengalg",)); Z(3, x=("varkengalg",))
Z(6, emo="bang", hou="schrik"); Z(7, spel="boer2", hou="schrik", emo="bang")
Z(14, foc=(1000, 300, 1.9)); Z(17, foc=(950, 930, 1.6), emo="vies"); Z(20, foc=(1000, 300, 1.9), spel="heer", hou="wijs", emo="blij")
Z(24, spel="heer", hou="wijs", emo="blij"); Z(25, spel="jij", hou="loop", vw="zak", emo="bang"); Z(26, spel="heer", hou="wijs", emo="boos")
Z(27, spel="vrouw", vw="bundel", emo="blij"); Z(28, spel="jij", hou="schrik", vw=None, emo="bang"); Z(29, spel="vrouw", vw="bundel")
Z(30, spel="vrouw", vw="bundel", emo="bang"); Z(31, spel="vrouw", vw="bundel", emo="bang"); Z(32, spel="jij", hou="praat", emo="bang")
Z(33, foc=(805, 600, 1.7), spel="vrouw", hou="schrik", emo="bang"); Z(34, spel="vrouw", vw="bundel", emo="blij"); Z(35, spel="vrouw", vw="bundel", emo="blij"); Z(36, spel="vrouw", vw="bundel")
Z(37, spel="vrouw", vw="bundel", emo="blij", hou="loop"); Z(38, foc=(960, 420, 1.6)); Z(39, spel="priester", hou="wijs")
Z(45, foc=(960, 560, 1.25)); Z(46, foc=(250, 500, 1.8), spel="jij", hou="werk", vw=None); Z(47, foc=(250, 500, 1.8), spel="jij", hou="werk", vw=None); Z(48, foc=(800, 230, 1.7))
Z(49, foc=(805, 600, 1.8)); Z(50, foc=(800, 250, 1.6), x=("rook",)); Z(51, foc=(800, 250, 1.6), x=("rook",)); Z(52, x=("rook",), spel="vrouw", emo="vies")
Z(53, foc=(700, 900, 1.6)); Z(54, x=("koe",)); Z(55, x=("koe",)); Z(56, x=("koe",), emo="blij"); Z(57, x=("vliegen",), spel="jij", emo="vies", hou="schrik")
Z(58, x=("slapen",), foc=(1150, 760, 1.2)); Z(59, x=("slapen",), foc=(1150, 760, 1.2)); Z(60, spel="jij", emo="bang", hou="schrik")
Z(62, spel="kind", hou="dans", emo="blij", x=("vogels",)); Z(63, spel="kind", vw="hout"); Z(64, spel="jij", vw="schoffel"); Z(65, spel="jij", vw="sikkel", emo="bang")
Z(66, vw="schoffel"); Z(67, x=("ossen",), foc=(560, 760, 1.5)); Z(68, foc=(960, 700, 1.4)); Z(69, foc=(960, 700, 1.3), vw="schoffel")
Z(70, emo="boos", hou="schrik"); Z(72, foc=(1000, 560, 1.5), vw="schoffel", emo="boos"); Z(73, vw="sikkel", emo="boos"); Z(74, spel="heer", hou="wijs", emo="blij")
Z(75, spel="jij", vw="zak", emo="boos"); Z(76, spel="jij", vw="zak", emo="boos"); Z(77, spel="heer", vw="munt"); Z(78, spel="jij", hou="roep", emo="boos")
Z(79, spel="jij", vw="zak"); Z(80, foc=(450, 450, 1.7)); Z(81, spel="molenaar", vw="zak", emo="blij"); Z(82, spel="jij", hou="wijs", emo="boos"); Z(83, spel="molenaar", emo="blij", hou="dans")
Z(84, spel="heer", vw="munt", emo="blij"); Z(85, spel="jij", vw="munt", emo="boos"); Z(86, spel="vrouw", vw="munt", emo="boos"); Z(87, spel="heer", hou="wijs", x=("koe",), emo="blij")
Z(89, spel="jij", hou="schrik", emo="boos")
Z(90, vw="sikkel"); Z(92, spel="vrouw", hou="dans", emo="blij"); Z(94, hou="dans", emo="blij"); Z(96, vw="sikkel", emo="bang"); Z(97, vw="sikkel", emo="bang")
Z(100, vw="kaars", emo="bang"); Z(101, vw="kaars", foc=(820, 760, 1.5)); Z(102, foc=(1200, 600, 1.5)); Z(103, vw="kom", spel="vrouw"); Z(104, spel="jij", vw="kom", emo="vies")
Z(105, foc=(1500, 600, 1.4), emo="blij"); Z(108, spel="jij", vw="kip"); Z(109, spel="heer", vw="kom", emo="blij"); Z(110, spel="vrouw", vw="beker"); Z(111, hou="dans", emo="blij")
Z(112, spel="boer2", hou="dans", emo="blij"); Z(113, spel="boer2", hou="dans", emo="blij"); Z(114, spel="jij", vw="schoffel", emo="bang")
Z(115, spel="jij", vw="kom"); Z(116, foc=(900, 560, 1.12)); Z(117, spel="vrouw", vw="kom", emo="blij"); Z(118, spel="vrouw", vw="kruid"); Z(119, foc=(900, 560, 1.12))
Z(120, foc=(330, 600, 1.9)); Z(121, spel="jij", vw="brood"); Z(122, spel="jij", vw="brood", emo="boos"); Z(123, spel="jij", vw="brood"); Z(124, spel="jij", vw="kom", emo="bang")
Z(125, spel="vrouw", vw="kip"); Z(126, spel="jij", vw="beker"); Z(127, spel="jij", vw="beker"); Z(129, spel="jij", vw="emmer"); Z(130, foc=(560, 520, 1.25)); Z(131, vw="beker", emo="blij"); Z(132, spel="vrouw", vw="beker", emo="blij")
Z(134, emo="bang", hou="schrik"); Z(136, foc=(1330, 480, 1.4)); Z(139, foc=(800, 950, 1.5), emo="bang"); Z(140, foc=(300, 950, 1.7)); Z(142, vw="munt", emo="bang")
Z(143, vw="zak", emo="bang"); Z(144, vw="kom", emo="bang"); Z(145, spel="kind", hou="schrik", emo="bang"); Z(147, x=("zieken",)); Z(148, x=("zieken",))
Z(153, spel="barbier", vw="rol"); Z(156, spel="barbier", vw="tang"); Z(157, spel="barbier", vw="tang", emo="blij"); Z(158, spel="barbier", vw="emmer"); Z(159, spel="jij", vw="munt", emo="bang")
Z(160, spel="jij", hou="loop"); Z(161, spel="barbier", hou="dans", emo="blij"); Z(162, spel="barbier", vw="tang"); Z(164, spel="oudvrouw", vw="kruid", foc=(560, 420, 1.25))
Z(165, spel="oudvrouw", vw="kruid", emo="blij"); Z(166, spel="jij", emo="vies")
Z(171, spel="jij", vw="emmer", emo="blij"); Z(172, foc=(960, 620, 1.4)); Z(175, spel="jij", vw="emmer"); Z(176, spel="jij", vw="hout", emo="boos")
Z(180, foc=(300, 280, 1.6)); Z(181, foc=(800, 900, 1.4)); Z(182, spel="boer2", vw="emmer", emo="vies"); Z(183, foc=(975, 920, 1.6), emo="vies"); Z(184, vw="rol")
Z(187, foc=(560, 980, 1.6)); Z(188, spel="boer2", vw="vaatje"); Z(189, spel="boer2", vw="vaatje"); Z(191, spel="boer2", vw="vaatje", emo="vies"); Z(192, spel="boer2", vw="kaars")
Z(193, spel="boer2", vw="kaars"); Z(194, spel="boer2", vw="munt", emo="blij"); Z(195, foc=(335, 594, 1.6)); Z(196, foc=(560, 980, 1.6), emo="bang")
Z(199, spel="jij", hou="wijs"); Z(200, spel="boer2", hou="wijs", emo="boos"); Z(201, spel="boer3", vw="munt", emo="bang"); Z(202, spel="vrouw", hou="roep", emo="boos")
Z(203, spel="boer2", hou="loop", emo="boos"); Z(204, spel="boer3", vw="munt", emo="boos")
Z(212, spel="jij", vw="ijzer", emo="bang"); Z(213, x=("verband",), spel="jij", hou="houd", vw=None); Z(214, x=("verband",), spel="jij", hou="houd", vw=None)
Z(215, spel="priester", hou="wijs", emo="blij"); Z(216, spel="rechter", hou="wijs", emo="boos")
Z(217, x=("water_hoofd",), foc=(960, 700, 1.4)); Z(218, x=("water_hoofd",), foc=(960, 700, 1.4)); Z(219, x=("water_hoofd",), foc=(960, 700, 1.4)); Z(220, spel="priester", hou="wijs", emo="blij")
Z(221, spel="priester", vw="rol"); Z(225, spel="rechter", emo="bang"); Z(226, spel="beul", hou="wijs", emo="boos"); Z(227, spel="rechter", vw="rol")
Z(232, spel="jij", vw="rol", emo="blij"); Z(233, spel="jij", vw="rol"); Z(234, spel="jij", hou="wijs"); Z(235, spel="rechter", emo="vies")
Z(236, spel="jij", emo="blij"); Z(238, spel="vrouw", emo="blij"); Z(239, spel="jij", vw="schoffel"); Z(241, foc=(955, 600, 1.4)); Z(242, spel="heer", vw="munt", emo="blij"); Z(243, spel="vrouw", vw="bundel", emo="blij")
Z(245, spel="oud", hou="wijs"); Z(246, spel="oud", vw="rol"); Z(247, spel="jij", vw="kom"); Z(248, spel="jij", vw="rol"); Z(249, spel="jij", vw="zak")
Z(250, foc=(445, 712, 1.5)); Z(251, foc=(1590, 755, 1.5), vw=None); Z(252, spel="oud", emo="bang", hou="schrik")
Z(255, foc=(1000, 780, 1.3)); Z(256, foc=(1520, 800, 1.6)); Z(257, x=("schepen_ratten",), foc=(800, 860, 1.3)); Z(262, emo="bang")
Z(279, foc=(190, 716, 1.6), x=("kruisdeur",)); Z(280, foc=(1696, 674, 1.6)); Z(281, spel="priester", hou="loop", emo="bang"); Z(282, x=("zieken",), spel="jij", hou="schrik")
Z(283, x=("lege_akker",)); Z(285, spel="jij", hou="loop", emo="bang"); Z(286, spel="vrouw", hou="schrik", emo="bang"); Z(287, spel="priester", hou="wijs", emo="bang")
Z(288, x=("geesels",)); Z(289, x=("geesels",))
Z(293, foc=(394, 900, 1.5)); Z(295, foc=(800, 880, 1.25)); Z(296, foc=(1327, 602, 1.6)); Z(297, foc=(900, 950, 1.4))
Z(302, spel="heer", emo="bang"); Z(313, vw=None); Z(303, foc=(960, 700, 1.4)); Z(304, spel="heer", hou="schrik", emo="bang", vw=None); Z(306, spel="jij", emo="blij", hou="dans")
Z(307, spel="jij", vw="munt", emo="blij"); Z(308, spel="jij", hou="loop", emo="blij")
Z(310, spel="koning", vw="rol"); Z(311, spel="koning", vw="rol", emo="boos"); Z(313, spel="heer", hou="schrik", emo="bang")
Z(315, spel="jij", vw="munt", emo="boos"); Z(316, spel="boer2", vw="munt", emo="boos"); Z(317, x=("rebellen",)); Z(318, x=("rebellen",)); Z(319, spel="tyler", vw="vork", emo="boos")
Z(320, foc=(284, 700, 1.5), spel="tyler", vw="fakkel")
Z(322, spel="koning", hou="loop", emo="blij"); Z(324, spel="burgem", vw="zwaard", emo="boos"); Z(326, spel="koning", hou="wijs", emo="blij"); Z(327, spel="koning", hou="rust", emo="blij")
Z(328, spel="koning", vw="rol", emo="boos"); Z(325, spel="koning", vw=None, hou="schrik", emo="bang")
Z(331, spel="jij", vw="kom", emo="blij"); Z(332, spel="jij", vw="beker", emo="blij"); Z(333, spel="vrouw", vw="munt", emo="blij"); Z(334, spel="jij", hou="dans", emo="blij")
Z(338, vw="munt", emo="boos"); Z(339, vw="kom"); Z(341, emo="bang", hou="schrik"); Z(342, hou="dans", emo="blij"); Z(343, vw="munt", emo="blij")


# ---------------- tekenhulpen ----------------
def spiegel(arm, kijk):
    return arm if kijk == 1 else (180 - arm[0], 180 - arm[1])


def armen(hou, t, kijk, vw):
    w = math.sin(t * 6.0)
    if hou == "schrik": L, R = (230, 255), (-50, -78)
    elif hou == "dans": L, R = (210 + 20 * w, 240 + 20 * w), (-30 - 20 * w, -60 - 20 * w)
    elif hou == "roep": L, R = (100, 95), (-40 + 8 * w, -70 + 8 * w)
    elif hou == "wijs": L, R = (100, 95), (-12, -10)
    elif hou == "werk": L, R = (70, 20), (45 + 28 * w, 75 + 30 * w)
    elif hou == "loop": L, R = (100 + 12 * w, 95 + 12 * w), (80 - 12 * w, 85 - 12 * w)
    elif hou == "houd": L, R = (100, 95), (70, 8 + 6 * w)
    else: L, R = (100, 95), (40 + 14 * w, -5 + 22 * w)   # praat: gebaar
    if vw in ("schoffel", "sikkel"): L, R = (70, 20), (45 + 28 * w, 75 + 30 * w)
    elif vw == "bundel": L, R = (60, 0), (120, 180)
    elif vw in ("munt", "rol", "beker", "kom", "brood", "kaars", "kip", "kruid", "ijzer", "tang") and hou not in ("schrik", "dans"): R = (70, 8 + 6 * w)
    elif vw in ("fakkel", "vork", "zwaard") : R = (-40 + 6 * w, -75 + 6 * w)
    elif vw in ("zak", "hout", "vaatje", "emmer"): L, R = (80, 20), (100, 160)
    if kijk == 1: return L, R
    return spiegel(R, -1), spiegel(L, -1)   # gespiegeld: L/R wisselen


def gezicht(d, x, y, s, soort, t=0.0, kijk=0):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(2, int(s * 0.016)); ox = kijk * hr * 0.35
    if soort in ("bang", "vies"):
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .18, x + ox + sx * hr * .15, hy - hr * .36), fill=INK, width=lw)
    if soort == "boos":
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .38, x + ox + sx * hr * .12, hy - hr * .2), fill=INK, width=lw)
    my = hy + hr * .5
    if soort == "bang": d.line([(x + ox - hr * .3 + k * hr * .075, my + (lw if k % 2 else -lw)) for k in range(9)], fill=INK, width=max(2, lw - 1))
    elif soort == "vies": d.arc((x + ox - hr * .3, my - hr * .05, x + ox + hr * .3, my + hr * .3), 200, 340, fill=INK, width=lw)
    elif soort == "blij": d.arc((x + ox - hr * .32, my - hr * .35, x + ox + hr * .32, my + hr * .12), 20, 160, fill=INK, width=lw)
    elif soort == "boos": d.line((x + ox - hr * .28, my + hr * .05, x + ox + hr * .28, my), fill=INK, width=lw)
    elif soort == "praat":
        o = abs(math.sin(t * 13)) * hr * .2 + hr * .04; d.ellipse((x + ox - hr * .15, my - o, x + ox + hr * .15, my + o), fill=INK)
    else: d.arc((x + ox - hr * .2, my - hr * .15, x + ox + hr * .2, my + hr * .05), 30, 150, fill=INK, width=lw)


def haar_achter(d, x, y, s, kl, kijk):
    hr = s * 0.16; hy = y - s * 0.848
    d.polygon([(x - kijk * hr * .2, hy - hr * .9), (x - kijk * hr * 1.15, hy - hr * .2), (x - kijk * hr * 1.0, hy + hr * 1.5), (x - kijk * hr * .3, hy + hr * 1.3)], fill=kl, outline=INK)


def hoofddeksel(d, x, y, s, soort, kl, kijk):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(2, int(s * 0.016))
    if soort in ("kap", "kapwit", "kapzwart"):
        kl = (235, 232, 222) if soort == "kapwit" else ((28, 26, 28) if soort == "kapzwart" else kl)
        d.chord((x - hr * 1.12, hy - hr * 1.25, x + hr * 1.12, hy + hr * 0.6), 180, 360, fill=kl, outline=INK, width=lw)
        d.polygon([(x - kijk * hr * .6, hy - hr * 1.1), (x - kijk * hr * 1.7, hy - hr * .2), (x - kijk * hr * 1.0, hy - hr * .35)], fill=kl, outline=INK)
        for sx in (-1, 1): d.polygon([(x + sx * hr * 1.12, hy - hr * .3), (x + sx * hr * 1.2, hy + hr * .95), (x + sx * hr * .85, hy + hr * .9), (x + sx * hr * .95, hy - hr * .2)], fill=kl, outline=INK)
        if soort == "kapzwart":
            for sx in (-1, 1): d.ellipse((x + sx * hr * .35 - hr * .16, hy - hr * .2, x + sx * hr * .35 + hr * .16, hy + hr * .08), fill=(250, 248, 242)); d.ellipse((x + sx * hr * .35 - hr * .06, hy - hr * .12, x + sx * hr * .35 + hr * .06, hy + hr * .02), fill=INK)
            d.chord((x - hr * 1.12, hy - hr * 0.3, x + hr * 1.12, hy + hr * 1.2), 0, 180, fill=kl, outline=INK, width=lw)
    elif soort == "pet":
        d.chord((x - hr * 1.08, hy - hr * 1.25, x + hr * 1.08, hy + hr * 0.0), 180, 360, fill=kl, outline=INK, width=lw)
    elif soort == "muts":
        d.chord((x - hr * 1.1, hy - hr * 1.3, x + hr * 1.1, hy - hr * 0.1), 180, 360, fill=kl, outline=INK, width=lw)
        d.rectangle((x - hr * 1.2, hy - hr * .78, x + hr * 1.2, hy - hr * .55), fill=kl, outline=INK, width=lw)
        d.line((x + kijk * hr * .4, hy - hr * 1.0, x + kijk * hr * 1.3, hy - hr * 1.9), fill=(240, 236, 220), width=lw * 2)
    elif soort == "coif":
        d.chord((x - hr * 1.1, hy - hr * 1.2, x + hr * 1.1, hy + hr * .3), 180, 360, fill=(246, 244, 236), outline=INK, width=lw)
        d.line((x - hr * 1.05, hy + hr * .1, x - hr * .9, hy + hr * 1.0), fill=(246, 244, 236), width=lw * 2)
        d.line((x + hr * 1.05, hy + hr * .1, x + hr * .9, hy + hr * 1.0), fill=(246, 244, 236), width=lw * 2)
    elif soort == "kalot":
        d.chord((x - hr * .85, hy - hr * 1.08, x + hr * .85, hy - hr * .35), 180, 360, fill=kl, outline=INK, width=lw)
    elif soort == "kroon":
        pts = [(x - hr * .8, hy - hr * .7), (x - hr * .8, hy - hr * 1.5), (x - hr * .4, hy - hr * 1.05), (x, hy - hr * 1.6), (x + hr * .4, hy - hr * 1.05), (x + hr * .8, hy - hr * 1.5), (x + hr * .8, hy - hr * .7)]
        d.polygon(pts, fill=(240, 200, 70), outline=INK)
    elif soort == "helm":
        d.chord((x - hr * 1.08, hy - hr * 1.2, x + hr * 1.08, hy + hr * .1), 180, 360, fill=(170, 172, 178), outline=INK, width=lw)
        d.line((x + kijk * hr * .35, hy - hr * .5, x + kijk * hr * .35, hy + hr * .3), fill=(150, 152, 158), width=lw * 2)


def vuist(d, hx, hy, s):
    r = s * .024; d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(250, 248, 242), outline=INK, width=max(2, int(s * .01)))


def voorwerp(d, img, v, hx, hy, s, t, kijk, hl=None):
    lw = max(2, int(s * .012)); u = s / 330
    if v == "munt":
        w = s * .07; d.ellipse((hx - w, hy - w * .2, hx + w, hy + w * 1.6), fill=(150, 100, 50), outline=INK, width=lw)
        d.line((hx - w * .5, hy, hx + w * .5, hy), fill=INK, width=lw)
        for k in range(2): d.ellipse((hx - w * .9 + k * w * .9, hy - w * .7, hx - w * .3 + k * w * .9, hy - w * .1), fill=(240, 200, 70), outline=INK)
    elif v == "rol":
        w = s * .1; d.rectangle((hx - w * .2, hy - w * 1.4, hx + w * .9, hy + w * .2), fill=(236, 224, 190), outline=INK, width=lw)
        for q in range(4): d.line((hx, hy - w * 1.1 + q * w * .3, hx + w * .7, hy - w * 1.1 + q * w * .3), fill=(120, 100, 80), width=max(1, lw // 2))
        d.ellipse((hx - w * .35, hy - w * 1.55, hx + w * .05, hy - w * 1.25), fill=(220, 204, 166), outline=INK)
        d.ellipse((hx + w * .7, hy, hx + w * 1.1, hy + w * .35), fill=(220, 204, 166), outline=INK)
    elif v == "beker":
        w = s * .05; d.rectangle((hx - w * .2, hy - w * 1.6, hx + w * 1.2, hy + w * .2), fill=(150, 105, 60), outline=INK, width=lw)
        d.rectangle((hx - w * .2, hy - w * 1.6, hx + w * 1.2, hy - w * 1.3), fill=(245, 235, 200), outline=INK)
        for q in (-1.0, -.2): d.line((hx - w * .2, hy + q * w, hx + w * 1.2, hy + q * w), fill=INK, width=max(1, lw // 2))
    elif v == "kom":
        w = s * .085; d.chord((hx - w, hy - w * .6, hx + w, hy + w * .6), 0, 180, fill=(140, 100, 60), outline=INK, width=lw)
        d.ellipse((hx - w * .9, hy - w * .25, hx + w * .9, hy + w * .15), fill=(170, 150, 70), outline=INK)
        for q in range(2): d.arc((hx - w * .5 + q * w * .5, hy - w * 1.6 - math.sin(t * 3 + q) * w * .2, hx + q * w * .5, hy - w * .4), 100, 260, fill=(230, 230, 230), width=max(1, lw // 2))
    elif v == "brood":
        w = s * .09; d.ellipse((hx - w * .4, hy - w * .9, hx + w * 1.3, hy + w * .1), fill=(110, 72, 40), outline=INK, width=lw)
        for q in range(3): d.line((hx + q * w * .35, hy - w * .7, hx + q * w * .35 + w * .2, hy - w * .3), fill=(70, 46, 26), width=max(1, lw // 2))
    elif v in ("zak", "hout", "vaatje", "emmer"):
        w = s * .13
        if v == "zak":
            d.ellipse((hx - w, hy - w * 1.7, hx + w, hy + w * .1), fill=(214, 196, 150), outline=INK, width=lw)
            d.line((hx - w * .3, hy - w * 1.6, hx + w * .3, hy - w * 1.6), fill=INK, width=lw)
        elif v == "hout":
            for q in range(4): d.rounded_rectangle((hx - w * 1.1, hy - w * .3 - q * w * .32, hx + w * 1.1, hy - q * w * .32), int(w * .14), fill=(120, 84, 50), outline=INK, width=lw)
        elif v == "vaatje":
            d.rounded_rectangle((hx - w * .8, hy - w * 1.6, hx + w * .8, hy + w * .1), int(w * .3), fill=(126, 88, 52), outline=INK, width=lw)
            for q in (.25, .75): d.line((hx - w * .8, hy - w * 1.6 + q * w * 1.7, hx + w * .8, hy - w * 1.6 + q * w * 1.7), fill=(70, 70, 76), width=lw * 2)
        else:
            d.polygon([(hx - w * .8, hy - w * 1.3), (hx + w * .8, hy - w * 1.3), (hx + w * .6, hy + w * .1), (hx - w * .6, hy + w * .1)], fill=(140, 104, 62), outline=INK)
            d.ellipse((hx - w * .8, hy - w * 1.45, hx + w * .8, hy - w * 1.15), fill=(150, 190, 225), outline=INK)
    elif v == "schoffel":   # steel schuin omlaag naar voren, blad op de grond (eigenaar 15 dec: geen zwevende ploeg)
        ax, ay = hx - kijk * s * .14, hy - s * .1; ex, ey = hx + kijk * s * .36, hy + s * .34
        d.line((ax, ay, ex, ey), fill=(110, 75, 40), width=max(4, int(s * .02)))
        d.polygon([(ex - kijk * s * .02, ey - s * .02), (ex + kijk * s * .05, ey - s * .03), (ex + kijk * s * .03, ey + s * .08), (ex - kijk * s * .04, ey + s * .07)], fill=(150, 150, 156), outline=INK)
    elif v in ("sikkel", "vork", "fakkel", "zwaard"):
        L = s * (.55 if v in ("schoffel", "vork") else .32)
        ex, ey = hx, hy - L
        if v != "zwaard": d.line((hx, hy + s * .12, ex, ey), fill=(110, 75, 40), width=max(4, int(s * .02)))
        if v == "schoffel": d.polygon([(ex, ey), (ex + kijk * s * .12, ey + s * .03), (ex + kijk * s * .12, ey + s * .07), (ex, ey + s * .05)], fill=(150, 150, 156), outline=INK)
        elif v == "sikkel": d.arc((ex - s * .02, ey - s * .02, ex + kijk * s * .2 + (0 if kijk > 0 else s * .2), ey + s * .16), 180 if kijk > 0 else 270, 360 if kijk > 0 else 90, fill=(170, 172, 176), width=max(4, int(s * .02)))
        elif v == "vork":
            for q in (-1, 0, 1): d.line((ex + q * s * .03, ey, ex + q * s * .03, ey - s * .1), fill=(110, 75, 40), width=max(3, int(s * .014)))
            d.line((ex - s * .03, ey, ex + s * .03, ey), fill=(110, 75, 40), width=max(3, int(s * .014)))
        elif v == "fakkel":
            f = 1 + .15 * math.sin(t * 17)
            d.polygon([(ex - s * .04, ey), (ex + s * .04, ey), (ex + s * .01, ey - s * .14 * f), (ex - s * .02, ey - s * .09)], fill=(240, 150, 40), outline=(200, 80, 20))
        else:
            d.line((hx, hy, hx, hy - s * .4), fill=(190, 192, 198), width=max(5, int(s * .022))); d.line((hx - s * .06, hy - s * .02, hx + s * .06, hy - s * .02), fill=(120, 90, 40), width=max(4, int(s * .02)))
    elif v == "bundel":
        w = s * .1; d.ellipse((hx - w * 1.1, hy - w * .9, hx + w * 1.0, hy + w * .4), fill=(236, 232, 220), outline=INK, width=lw)
        d.ellipse((hx + kijk * w * .45 - w * .32, hy - w * .7, hx + kijk * w * .45 + w * .32, hy - w * .06), fill=(250, 240, 228), outline=INK, width=max(1, lw // 2))
        for q in range(3): d.line((hx - w * .7 + q * w * .35, hy - w * .6, hx - w * .4 + q * w * .35, hy + w * .2), fill=(190, 186, 176), width=max(1, lw // 2))
    elif v == "kaars":
        w = s * .025; d.rectangle((hx - w, hy - w * 6, hx + w, hy), fill=(235, 220, 170), outline=INK)
        f = 1 + .2 * math.sin(t * 19); d.ellipse((hx - w * 1.2, hy - w * 6 - w * 3.2 * f, hx + w * 1.2, hy - w * 6), fill=(250, 190, 60))
    elif v == "kip":
        w = s * .08; d.ellipse((hx - w, hy - w * .8, hx + w, hy + w * .5), fill=(150, 90, 50), outline=INK, width=lw)
        d.ellipse((hx + kijk * w * .7 - w * .35, hy - w * 1.3, hx + kijk * w * .7 + w * .35, hy - w * .6), fill=(150, 90, 50), outline=INK)
        d.polygon([(hx + kijk * w * 1.0, hy - w * 1.0), (hx + kijk * w * 1.35, hy - w * .9), (hx + kijk * w * 1.0, hy - w * .8)], fill=(240, 180, 40))
        d.ellipse((hx + kijk * w * .6 - w * .2, hy - w * 1.55, hx + kijk * w * .6 + w * .2, hy - w * 1.25), fill=(200, 40, 40))
    elif v == "kruid":
        for q in range(4):
            a = math.radians(-90 + (q - 1.5) * 18); d.line((hx, hy, hx + math.cos(a) * s * .12, hy + math.sin(a) * s * .12), fill=(70, 120, 50), width=max(2, lw))
            d.ellipse((hx + math.cos(a) * s * .12 - s * .015, hy + math.sin(a) * s * .12 - s * .015, hx + math.cos(a) * s * .12 + s * .015, hy + math.sin(a) * s * .12 + s * .015), fill=(90, 150, 60))
    elif v == "ijzer":
        g = .6 + .4 * math.sin(t * 9); d.line((hx, hy, hx + kijk * s * .16, hy - s * .02), fill=(int(230 * g + 20), int(90 * g), 30), width=max(6, int(s * .03)))
    elif v == "tang":
        d.line((hx, hy, hx + kijk * s * .14, hy - s * .05), fill=(150, 150, 158), width=max(3, int(s * .014)))
        d.line((hx, hy + s * .02, hx + kijk * s * .14, hy - s * .02), fill=(150, 150, 158), width=max(3, int(s * .014)))


def varken(d, x, y, s, kijk, t, loopt=0.0):
    w = s * .32; bob = abs(math.sin(loopt * 9)) * s * .01
    for q in (-.6, -.3, .3, .6): d.line((x + q * w, y - w * .35, x + q * w + math.sin(loopt * 9 + q * 5) * w * .08, y), fill=INK, width=max(3, int(s * .016)))
    d.ellipse((x - w, y - w * 1.0 - bob, x + w, y - w * .25 - bob), fill=(236, 170, 170), outline=INK, width=max(2, int(s * .012)))
    hx = x + kijk * w * .95; d.ellipse((hx - w * .32, y - w * 1.05 - bob, hx + w * .32, y - w * .45 - bob), fill=(236, 170, 170), outline=INK, width=max(2, int(s * .012)))
    d.ellipse((hx + kijk * w * .2 - w * .1, y - w * .85 - bob, hx + kijk * w * .2 + w * .1, y - w * .65 - bob), fill=(220, 140, 150), outline=INK)
    d.ellipse((hx - w * .02, y - w * .95 - bob, hx + w * .06, y - w * .87 - bob), fill=INK)
    d.polygon([(hx - kijk * w * .1, y - w * 1.0 - bob), (hx - kijk * w * .05, y - w * 1.25 - bob), (hx + kijk * w * .1, y - w * 1.02 - bob)], fill=(236, 170, 170), outline=INK)
    d.arc((x - kijk * w * 1.15 - w * .1, y - w * .9, x - kijk * w * 1.15 + w * .1, y - w * .7), 0, 300, fill=INK, width=2)


def koe(d, x, y, s, kijk, t):
    w = s * .45
    for q in (-.6, -.35, .35, .6): d.line((x + q * w, y - w * .4, x + q * w, y), fill=INK, width=max(4, int(s * .02)))
    d.rounded_rectangle((x - w, y - w * 1.05, x + w, y - w * .35), int(w * .25), fill=(236, 230, 214), outline=INK, width=3)
    for (a, b) in ((-.5, -.9), (.2, -.75)): d.ellipse((x + a * w, y + b * w, x + a * w + w * .35, y + b * w + w * .25), fill=(90, 70, 50))
    hx = x + kijk * w * 1.1; d.ellipse((hx - w * .25, y - w * 1.2, hx + w * .25, y - w * .6), fill=(236, 230, 214), outline=INK, width=3)
    d.line((hx - w * .2, y - w * 1.2, hx - w * .32, y - w * 1.35), fill=INK, width=3); d.line((hx + w * .2, y - w * 1.2, hx + w * .32, y - w * 1.35), fill=INK, width=3)
    d.ellipse((hx + kijk * w * .05 - 4, y - w * 1.0 - 4, hx + kijk * w * .05 + 4, y - w * 1.0 + 4), fill=INK)
    sw = math.sin(t * 3) * w * .15; d.line((x - kijk * w, y - w * .95, x - kijk * w * 1.15 + sw, y - w * .45), fill=INK, width=3)


def paard(d, x, y, s, kijk, t, loopt=False, deel="alles"):
    """x,y = hoeven op de grond. deel: 'alles' | 'achter' (benen+staart) | 'voor' (lijf, hals, hoofd). geeft het zadelpunt terug"""
    w = s * .6; lw = max(3, int(s * .012)); bruin = (128, 86, 52); donker = (70, 46, 28)
    top = y - w * 1.62; zad = (x - kijk * w * .1, top + w * .06)
    if deel in ("alles", "achter"):
        for k, q in enumerate((-.7, -.5, .5, .72)):
            sw = math.sin(t * 9 + k * 1.7) * w * .14 if loopt else 0
            d.line((x + q * w, y - w * 1.0, x + q * w + sw, y - w * .45), fill=bruin, width=max(9, int(s * .035)))
            d.line((x + q * w + sw, y - w * .45, x + q * w + sw * 1.3, y - 6), fill=bruin, width=max(7, int(s * .028)))
            d.rectangle((x + q * w + sw * 1.3 - 8, y - 10, x + q * w + sw * 1.3 + 8, y), fill=INK)
        tx = x - kijk * w * 1.02
        d.line((tx, top + w * .2, tx - kijk * w * .25, top + w * .55, tx - kijk * w * .2, top + w * .95), fill=donker, width=lw * 3, joint="curve")
    if deel in ("alles", "voor"):
        d.ellipse((x - w * 1.05, top, x + w * 1.05, top + w * .72), fill=bruin, outline=INK, width=lw)
        nx = x + kijk * w * .78
        hals = [(nx - kijk * w * .12, top + w * .2), (nx + kijk * w * .28, top - w * .55), (nx + kijk * w * .55, top - w * .48), (nx + kijk * w * .3, top + w * .45)]
        d.polygon(hals, fill=bruin, outline=INK)
        hx_ = nx + kijk * w * .55; hy_ = top - w * .45
        d.polygon([(hx_ - kijk * w * .12, hy_ - w * .12), (hx_ + kijk * w * .5, hy_ + w * .12), (hx_ + kijk * w * .48, hy_ + w * .3), (hx_ - kijk * w * .05, hy_ + w * .22)], fill=bruin, outline=INK)
        d.polygon([(hx_ - kijk * w * .02, hy_ - w * .12), (hx_ + kijk * w * .06, hy_ - w * .32), (hx_ + kijk * w * .12, hy_ - w * .08)], fill=bruin, outline=INK)
        d.ellipse((hx_ + kijk * w * .12 - 5, hy_ - 5, hx_ + kijk * w * .12 + 5, hy_ + 5), fill=INK)
        d.line((nx - kijk * w * .05, top + w * .15, nx + kijk * w * .35, top - w * .55), fill=donker, width=lw * 3)
        d.rectangle((zad[0] - w * .32, top - 2, zad[0] + w * .32, top + w * .3), fill=(176, 30, 40), outline=INK, width=2)
    return zad


def tafel(d, img, x0, x1, top, gy, s, t):
    """herbergtafel met vlees, brood, kroezen en een kom (eigenaar 15 dec: 'ate better' moet je zien)"""
    lw = max(3, int(s * .012))
    for lx in (x0 + 30, x1 - 30): d.rectangle((lx - 12, top, lx + 12, gy + 30), fill=(96, 64, 36), outline=INK, width=lw)
    d.rectangle((x0, top, x1, top + s * .07), fill=(140, 96, 56), outline=INK, width=lw)
    d.line((x0, top + s * .025, x1, top + s * .025), fill=(110, 74, 42), width=2)
    m = x0 + (x1 - x0) * .5   # gebraden vlees op een plank
    d.rectangle((m - s * .2, top - s * .02, m + s * .2, top), fill=(170, 130, 80), outline=INK, width=2)
    d.ellipse((m - s * .16, top - s * .15, m + s * .1, top - s * .01), fill=(150, 70, 40), outline=INK, width=lw)
    d.line((m + s * .08, top - s * .1, m + s * .2, top - s * .16), fill=(245, 240, 225), width=max(6, int(s * .03)))
    d.ellipse((m + s * .17, top - s * .2, m + s * .24, top - s * .13), fill=(245, 240, 225), outline=INK, width=2)
    for q in range(2): d.arc((m - s * .08 + q * s * .07, top - s * .32 - math.sin(t * 3 + q) * s * .02, m - s * .02 + q * s * .07, top - s * .15), 100, 260, fill=(235, 235, 235), width=2)
    voorwerp(d, img, "brood", x0 + (x1 - x0) * .2, top - 2, s, t, 1)
    voorwerp(d, img, "kom", x0 + (x1 - x0) * .78, top - s * .03, s, t, 1)
    for f in (.33, .66, .9): voorwerp(d, img, "beker", x0 + (x1 - x0) * f, top - 2, s, t, 1)


def rat(d, x, y, s, kijk):
    w = s * .08; d.ellipse((x - w, y - w * .7, x + w, y), fill=(90, 84, 80), outline=INK)
    d.ellipse((x + kijk * w * .8 - w * .35, y - w * .75, x + kijk * w * .8 + w * .35, y - w * .15), fill=(90, 84, 80), outline=INK)
    d.line((x - kijk * w, y - w * .3, x - kijk * w * 2.2, y - w * .1), fill=(150, 110, 110), width=2)


def liggend(img, x, y, s, t, rr, rol, emo, deken=(150, 130, 100)):
    """zieke op een strozak: poppetje in een eigen laag, 90 graden gedraaid. x,y = midden van de mat op de grond."""
    kl, hd, baard, haar, maat, hk = ROL[rol]; s *= maat
    lay = Image.new("RGBA", (int(s * 1.4), int(s * 1.4)), (0, 0, 0, 0)); vx, vy = lay.width // 2, lay.height - 10
    A.poppetje(lay, vx, vy, s, t, rr, kl, None, baard, armL=(100, 95), armR=(80, 85), kijk=1, adem=True)
    dl = ImageDraw.Draw(lay)
    if hd: hoofddeksel(dl, vx, vy, s, hd, hk, 1)
    gezicht(dl, vx, vy, s, emo or "bang", t, 1)
    lay = lay.rotate(90, expand=True)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x - s * .62, y - s * .1, x + s * .62, y + s * .03), int(s * .04), fill=(214, 186, 110), outline=INK, width=3)
    img.alpha_composite(lay, (int(x - lay.width / 2 + s * .05), int(y - lay.height / 2 - s * .07)))
    d.rounded_rectangle((x - s * .28, y - s * .2, x + s * .58, y - s * .02), int(s * .05), fill=deken, outline=INK, width=3)


def regen(img, t, sterk=1.0):
    d = ImageDraw.Draw(img); g = random.Random(11)
    for _ in range(int(260 * sterk)):
        x0, y0, v = g.uniform(0, W * 1.2), g.uniform(0, H), g.uniform(.8, 1.3)
        y = (y0 + t * 1500 * v) % H; x = (x0 - t * 300 * v) % (W * 1.2) - W * .1
        d.line((x, y, x - 10, y + 34), fill=(190, 200, 215), width=2)


# ---------------- kaart (Zwarte Dood 1347-1349) ----------------
KX, KY = 22.6 * 0.9, 33.75 * 0.9     # echte verhouding bij ~48 graden noord (eigenaar: kaart moet kloppen)
def LL(lon, lat): return (1000 + (lon - 12) * KX, 545 - (lat - 49.5) * KY)
def LLs(pts): return [LL(*p) for p in pts]
def _land():
    """echte kustlijnen (Natural Earth 10m land), geknipt op Europa en vereenvoudigd"""
    import json
    from shapely.geometry import shape, box
    g = json.load(open(REPO / "tools" / ".cache" / "ne_10m_land.geojson", encoding="utf-8"))
    vak = box(-45, 25, 70, 75); uit = []
    for f in g["features"]:
        geo = shape(f["geometry"]).intersection(vak)
        if geo.is_empty: continue
        for pg in (geo.geoms if hasattr(geo, "geoms") else [geo]):
            if pg.geom_type != "Polygon" or pg.area < 0.15: continue
            pg = pg.simplify(0.06)
            uit.append((LLs(pg.exterior.coords), [LLs(r.coords) for r in pg.interiors]))
    return uit
LAND = _land()
PLEK = {"Caffa": LL(35.4, 45), "Messina": LL(15.55, 38.2), "Genoa": LL(8.9, 44.4), "Marseille": LL(5.4, 43.3), "Spain": LL(-3.7, 40.4),
        "Paris": LL(2.35, 48.85), "Weymouth": LL(-2.46, 50.6), "London": LL(-0.1, 51.5), "Germany": LL(10, 50.8), "Bergen": LL(5.3, 60.4),
        "_bosporus": LL(29, 41.1), "_egeis": LL(24.5, 37.5), "_ionisch": LL(19, 38), "_tyr1": LL(12.6, 39.6), "_tyr2": LL(10.0, 42.4), "_golf": LL(-3.5, 47.5), "_kanaal": LL(-2.2, 49.6), "_noordzee": LL(5, 56)}
ROUTES = [  # (zin-nr na de kaart-cue, punten)
    (0, ["Caffa", "_bosporus", "_egeis", "_ionisch", "Messina"]), (1, ["Messina", "_tyr1", "_tyr2", "Genoa", "Marseille"]), (2, ["Marseille", "Spain"]), (2, ["Marseille", "Paris"]),
    (3, ["Paris", "_kanaal", "Weymouth"]), (4, ["Weymouth", "London"]), (4, ["Paris", "Germany", "_noordzee", "Bergen"])]
_PERK = None
def _golven():
    m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
    for pts, gaten in LAND: dm.polygon(pts, fill=255)
    m = m.filter(ImageFilter.MaxFilter(61)); g = random.Random(8); uit = []
    while len(uit) < 200:
        x, y = g.uniform(130, W - 130), g.uniform(110, H - 90)
        if m.getpixel((int(x), int(y))) == 0 and not (100 < x < 430 and 100 < y < 540): uit.append((x, y))
    return uit
GOLVEN = _golven()


def kaartbeeld(t, s0, idx):
    global _PERK
    if _PERK is None:
        _PERK = Image.blend(perkament(), Image.new('RGB', (W, H), (160, 186, 192)), 0.45); dd = ImageDraw.Draw(_PERK); rr = random.Random(3)
        for pts, gaten in LAND:
            dd.polygon(pts, fill=(214, 196, 150)); dd.line(pts, fill=INK, width=3, joint="curve")
            for q in gaten: dd.polygon(q, fill=(176, 196, 198)); dd.line(q, fill=INK, width=3, joint="curve")
    img = _PERK.copy().convert("RGBA"); d = ImageDraw.Draw(img); rr = A.boil(t)
    for (gx, gy) in GOLVEN:     # golfjes in de zee drijven langzaam (beweging op de kaart)
        x = gx + 40 * math.sin(t * 2.6 + gy * .05); y = gy + 8 * math.sin(t * 3.1 + gx * .03)
        d.arc((x - 22, y - 8, x, y + 8), 200, 340, fill=(60, 80, 92), width=4); d.arc((x, y - 8, x + 22, y + 8), 200, 340, fill=(60, 80, 92), width=4)
    starts = [ZIN[i][1] for i in idx]
    labels = set()
    for k, namen in ROUTES:
        if k >= len(starts) or t < starts[k] - 0.2: continue
        u = tussen((t - starts[k] + 0.2) / 3.5)
        pts = [PLEK[n] for n in namen]; p = A.pad(pts, u)
        L = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
        acc = 0
        for a, b in zip(p, p[1:]):
            seg = math.dist(a, b); n = int(seg / 22)
            for q in range(n):
                x0 = a[0] + (b[0] - a[0]) * q / max(1, n); y0 = a[1] + (b[1] - a[1]) * q / max(1, n)
                if q % 2 == 0: d.ellipse((x0 - 6, y0 - 6, x0 + 6, y0 + 6), fill=(178, 28, 30))
        for n in namen[:max(1, int(u * len(namen) + .01))]: labels.add(n)
    for n in [l for l in labels if not l.startswith("_")]:
        x, y = PLEK[n]; d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=INK)
        for q in range(2):   # pest-ring pulseert rond elke getroffen plek (beweging op de kaart)
            r = 14 + ((t * 30 + q * 25 + x) % 50); d.ellipse((x - r, y - r, x + r, y + r), outline=(178, 28, 30), width=3)
        ox, oy = {"Weymouth": (-215, 12), "Spain": (-50, 26), "London": (26, -58), "Paris": (28, -8), "Marseille": (-190, 14), "Genoa": (26, -50), "Messina": (30, 0)}.get(n, (28, -44)); d.text((x + ox, y + oy), n, font=F(36), fill=INK)
    # verteller-poppetje linksboven in de oceaan wijst naar de route en praat (beweging + figuur bij de route)
    zk = max([k for k, st in enumerate(starts) if t >= st - 0.25] or [0])
    kl, hd, baard, haar, maat, hk = ROL["jij"]; fx, fy, fs = 250, 470, 330
    C.staat("kaart", fx, fy, "verteller kaart", t)
    hou = "wijs" if zk % 2 == 0 else "praat"; Lr, Rr = armen(hou, t, 1, None)
    A.poppetje(img, fx, fy, fs, t, rr, kl, None, baard, armL=Lr, armR=Rr, kijk=1)
    d = ImageDraw.Draw(img); hoofddeksel(d, fx, fy, fs, hd, hk, 1)
    gezicht(d, fx, fy, fs, "bang" if zk in (5, 6, 8) else "praat", t, 1)
    # camera: langzaam naar het westen en terug
    z = 1.0 + 0.08 * tussen((t - s0) / 20)
    cw, ch = W / z, H / z; cx, cy = (W - cw) * (0.6 - 0.3 * tussen((t - s0) / 30)), (H - ch) * 0.5
    return img.crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC)


# ---------------- speciale props in decors ----------------
def schandblok(d, x, y, s):
    """pillory: paal met plank op nekhoogte (hoofd + handen erdoor). x,y = voeten van de veroordeelde."""
    lw = max(3, int(s * .014)); top = y - s * .66
    d.rectangle((x - s * .03, top, x + s * .03, y + 4), fill=(110, 76, 44), outline=INK, width=lw)
    d.rectangle((x - s * .34, top - s * .06, x + s * .34, top + s * .05), fill=(130, 90, 52), outline=INK, width=lw)
    d.line((x - s * .34, top, x + s * .34, top), fill=INK, width=max(2, lw // 2))
    for hx in (-s * .25, s * .25): vuist(d, x + hx, top - s * .005, s)


def beerput(d, x, y, s):
    d.ellipse((x - s * .55, y - s * .14, x + s * .55, y + s * .1), fill=(64, 52, 36), outline=INK, width=4)
    d.ellipse((x - s * .45, y - s * .09, x + s * .45, y + s * .06), fill=(44, 36, 24))
    for q in range(5): d.line((x - s * .5 + q * s * .25, y - s * .14, x - s * .45 + q * s * .25, y - s * .2), fill=(110, 80, 50), width=6)


# ---------------- extra handelingen per zin ----------------
def rook(d, x, y, t, n=5, s=1.0):
    for q in range(n):
        u = ((t * .25 + q / n) % 1); px = x + math.sin(u * 6 + q) * 40 * s; py = y - u * 420 * s; r = (30 + u * 90) * s
        d.ellipse((px - r, py - r * .7, px + r, py + r * .7), fill=(170, 166, 160, int(85 * (1 - u))))


def extra_achter(img, decor, X, t, z0, w2s, zoom, gy):
    d = ImageDraw.Draw(img, "RGBA"); S = SCHAAL * zoom
    if "varkengalg" in X:      # het varken staat op het schavot naast de galg, de beul ernaast (geen ophanging in beeld)
        px, py = w2s(1060, 835); varken(d, px, py, S * .8, -1, t, 0)
    if "koe" in X and decor != "hut":
        kx, ky = w2s(1650, gy - 20); koe(d, kx, ky, S, -1, t)
    if "rook" in X:
        x, y = w2s(805, 520); rook(d, x, y, t, 6, zoom)
    if "ossen" in X:
        for q in range(2):
            ox, oy = w2s(240 + ((t - z0) * 40) + q * 180, 760 + q * 25); koe(d, ox, oy, S * .55, 1, t)
        x0, y0 = w2s(240 + ((t - z0) * 40) - 120, 790); d.line((x0, y0 - 20, x0 + 140 * zoom, y0 - 35), fill=(110, 75, 40), width=6)
    if "slapen" in X:
        for q, rol in enumerate(("vrouw", "jij", "kind")):
            lx, ly = w2s(820 + q * 330, gy - 55); liggend(img, lx, ly, S * (0.62 if rol == "kind" else 1), t, A.boil(t), rol, "blij", deken=(120 + q * 20, 100, 80)); d = ImageDraw.Draw(img, "RGBA")
            for k in range(2):   # zzz
                zx, zy = lx + S * .3 + k * 26, ly - S * .35 - ((t * 30 + k * 20) % 60); d.text((zx, zy), "z", font=F(int(30 * zoom)), fill=(60, 60, 80, 200))
    if "zieken" in X:
        for q, x in enumerate((330, 1680) if decor == "regen" else (420, 1500)):
            lx, ly = w2s(x, gy - 55); liggend(img, lx, ly, S, t, A.boil(t), "ziek", "bang", deken=(110, 110, 120)); d = ImageDraw.Draw(img, "RGBA")
    if "kruisdeur" in X:
        x, y = w2s(190, 716); r = 40 * zoom * (1 + .15 * math.sin(t * 5)); d.ellipse((x - r, y - r, x + r, y + r), outline=(178, 28, 30), width=5)
    if "schepen_ratten" in X:
        for q in range(5):
            u = ((t - z0) * .35 + q * .2) % 1; rx, ry = w2s(500 + u * 600, 900 + q * 22); rat(d, rx, ry, S, 1)
    if "kist_graan" in X:
        for q in range(3):
            x, y = w2s(1350 + q * 120, gy - 8); d.ellipse((x - 55 * zoom, y - 110 * zoom, x + 55 * zoom, y), fill=(214, 196, 150), outline=INK, width=4)
    if "lege_akker" in X:
        for q in range(6):
            g = random.Random(q); x, y = w2s(200 + g.uniform(0, 1500), 760 + g.uniform(0, 120)); r = 18 * zoom
            d.line((x, y, x + math.sin(t * 2 + q) * 8, y - 50 * zoom), fill=(150, 130, 60), width=4)   # onkruid wuift


def extra_voor(img, decor, X, t, z0, w2s, zoom, gy, pos):
    d = ImageDraw.Draw(img, "RGBA"); S = SCHAAL * zoom
    if "vliegen" in X:
        for q in range(9):
            x, y = w2s(1560 + 140 * math.sin(t * 3.1 + q * 1.7), 760 + 90 * math.cos(t * 4.3 + q))
            d.ellipse((x - 5, y - 4, x + 5, y + 4), fill=INK); d.line((x - 8, y - 6, x + 8, y - 6), fill=(200, 210, 230), width=2)
    if "water_hoofd" in X:     # beschuldigde zakt in de vijver (alleen hoofd boven water), gezegend water
        u = tussen((t - z0) / 2.5); x, y = w2s(980, 690 + 30 * u + 6 * math.sin(t * 3)); r = 30 * zoom
        d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 248, 242), outline=INK, width=4)
        for k in (-1, 1): d.ellipse((x + k * r * .35 - 4, y - 6, x + k * r * .35 + 4, y + 4), fill=INK)
        d.chord((x - r * 1.6, y + r * .2, x + r * 1.6, y + r * 1.2), 180, 360, fill=(110, 130, 130))
    if "rebellen" in X:        # optocht van boeren met hooivorken en fakkels
        for q in range(5):
            x = -200 + ((t - z0) * 90 + q * 210) % 2300; sx, sy = w2s(x, gy + 25); s = S * .8
            kl = [ROL["boer2"][0], ROL["boer3"][0], ROL["jij"][0], ROL["tyler"][0], ROL["boer2"][0]][q]
            L_, R_ = armen("loop", t + q, 1, "vork" if q % 2 == 0 else "fakkel")
            A.poppetje(img, sx, sy, s, t, A.boil(t), kl, None, (90, 64, 40), loop=((t - z0) * 1.6 + q * .3) % 1, armL=L_, armR=R_, kijk=1)
            d = ImageDraw.Draw(img, "RGBA"); hoofddeksel(d, sx, sy, s, "pet" if q % 2 else "kap", (90 + q * 10, 80, 60), 1); gezicht(d, sx, sy, s, "boos", t, 1)
            hx, hy, _ = hand(sx, sy, s, t, R_, "R"); voorwerp(d, img, "vork" if q % 2 == 0 else "fakkel", hx, hy, s, t, 1); vuist(d, hx, hy, s)
    if "geesels" in X:         # flagellanten trekken door het dorp (witte kappen, koord in de hand; geen bloed)
        for q in range(4):
            x = 220 + (t - T288) * 85 + q * 250; sx, sy = w2s(x, gy + 25); s = S * .9
            L_, R_ = armen("loop", t + q, 1, None); R_ = (-40 + 50 * math.sin(t * 5 + q), -70 + 60 * math.sin(t * 5 + q))
            A.poppetje(img, sx, sy, s, t, A.boil(t), ROL["geesel"][0], None, None, loop=((t - z0) * 1.6 + q * .3) % 1, armL=L_, armR=R_, kijk=1)
            d = ImageDraw.Draw(img, "RGBA"); hoofddeksel(d, sx, sy, s, "kapwit", None, 1); gezicht(d, sx, sy, s, "bang", t, 1)
            hx, hy, _ = hand(sx, sy, s, t, R_, "R"); d.line((hx, hy, hx - s * .12, hy + s * .1), fill=(120, 90, 60), width=3); vuist(d, hx, hy, s)
    if "verband" in X and "jij" in pos:
        sx, sy = w2s(pos["jij"], gy); kj = 1 if sx < W / 2 else -1; La, Ra = armen("houd", t + 3, kj, None)
        hx, hy, _ = hand(sx, sy, S, t, Ra if kj == 1 else La, "R" if kj == 1 else "L")
        d.ellipse((hx - S * .04, hy - S * .03, hx + S * .04, hy + S * .03), fill=(250, 250, 250), outline=INK, width=3)


# ---------------- scène-tekenen ----------------
VERBORGEN = {288: ("jij", "priester", "vrouw"), 289: ("jij", "priester", "vrouw"),
             322: ("koning",), 326: ("tyler", "jij", "koning", "burgem"), 327: ("tyler", "jij", "koning", "burgem"), 328: ("tyler",), 329: ("tyler",)}
T288 = next(z[1] for z in ZIN if z[0] == 288)
ZWAAI = 2.3   # zin 324: moment (s na begin) waarop de burgemeester Wat Tyler raakt


def speciaal(nr, tz, t, pos):
    """vaste regie voor zinnen waar de handeling precies moet kloppen. geeft (overschrijf per rol, liggers, extra-boxen)"""
    o, lig, box = {}, [], []
    lerp = lambda a, b, u: a + (b - a) * tussen(u)
    if nr in (321, 322, 323, 324, 325):
        pos.update(koning=1450, burgem=1100, jij=380, tyler=700)
    if nr == 323:
        pos["tyler"] = lerp(700, 900, tz / 1.2)
        o["tyler"] = dict(kijk=1, hou="loop" if tz < 1.2 else "praat", emo=None, vw=None, loop=tz < 1.2)
        o["koning"] = dict(kijk=-1, hou="rust", emo=None); o["burgem"] = dict(kijk=-1, hou="rust", emo=None)
    if nr == 324:
        pos["tyler"] = 900; pos["burgem"] = lerp(1100, 1070, (tz - .4) / 1.2)
        if tz < ZWAAI: R = (-40, -75)
        else: u = tussen((tz - ZWAAI) / .3); R = (-40 + 60 * u, -75 + 105 * u)
        o["burgem"] = dict(kijk=-1, hou="roep", vw="zwaard", emo="boos", loop=.4 < tz < 1.6, arm=R)
        o["koning"] = dict(kijk=-1, hou="schrik" if tz > ZWAAI else "rust", emo="bang" if tz > ZWAAI else None)
        o["tyler"] = dict(kijk=1, hou="roep", emo="boos")
        if tz >= ZWAAI + .3: o["tyler"]["weg"] = True; lig.append(("tyler", 760, "bang"))
    if nr == 325:
        pos["tyler"] = 900; pos["burgem"] = 1070
        o["tyler"] = dict(weg=True); lig.append(("tyler", 760, "bang"))
        o["burgem"] = dict(kijk=-1, hou="houd", vw="zwaard", emo="boos", arm=(70, 40))
        o["koning"] = dict(kijk=-1, hou="schrik", emo="bang"); o["jij"] = dict(kijk=1, hou="schrik", emo="bang")
    if nr == 322: box += [(1500, 900)]
    if nr in (326, 327): box += [(120, 900), (1100, 900)]
    return o, lig, box


def menigte(img, d, w2s, zoom, gy, t, nr, tz):
    """boze rebellen op Smithfield (326) die daarna naar huis gaan (327); de jonge koning rijdt op hen af"""
    S = SCHAAL * zoom
    for q in range(5):
        wx = 170 + q * 120 + (q % 2) * 20; wy = gy + (q % 2) * 22
        weg = nr == 327
        if weg: wx -= tz * 260
        sx, sy = w2s(wx, wy); s = S * .9
        kl = [ROL["boer2"][0], ROL["boer3"][0], ROL["jij"][0], ROL["tyler"][0], ROL["boer2"][0]][q]
        kijk = -1 if weg else 1; ding = "vork" if q % 2 == 0 else "fakkel"
        L_, R_ = armen("loop" if weg else "roep", t + q, kijk, ding)
        A.poppetje(img, sx, sy, s, t, A.boil(t), kl, None, (90, 64, 40), loop=((tz * 1.6 + q * .3) % 1) if weg else 0.0, armL=L_, armR=R_, kijk=kijk)
        d = ImageDraw.Draw(img); hoofddeksel(d, sx, sy, s, "pet" if q % 2 else "kap", (90 + q * 10, 80, 60), kijk)
        gezicht(d, sx, sy, s, "blij" if weg else "boos", t, kijk)
        arm = R_ if kijk == 1 else L_
        hx, hy, _ = hand(sx, sy, s, t, arm, "R" if kijk == 1 else "L"); voorwerp(d, img, ding, hx, hy, s, t, kijk); vuist(d, hx, hy, s)
    wx = (1600 + (1000 - 1600) * tussen(tz / 3.0)) if nr == 326 else 1000
    return koning_paard(img, d, w2s, zoom, gy, t, wx, nr == 326 and tz < 3.0, "blij" if nr == 327 else "praat", nr == 327)


def koning_paard(img, d, w2s, zoom, gy, t, wx, rijdt, emo, zwaai=False):
    S = SCHAAL * zoom
    px, py = w2s(wx, gy); s = S * ROL["koning"][4]
    paard(d, px, py, S, -1, t, rijdt, "achter")
    zx, zy = paard(d, px, py, S, -1, t, rijdt, "voor")   # alleen voor het zadelpunt; lijf wordt hieronder opnieuw over de benen getekend
    kl, hd, baard, haar, maat, hk = ROL["koning"]
    hou = "wijs" if not rijdt else "rust"; L_, R_ = armen(hou, t, -1, None)
    if hou == "rust": L_, R_ = (100, 95), (80, 85)
    if zwaai: L_, R_ = armen("dans", t, -1, None)
    rx, ry = zx, zy + s * .43   # heupen op het zadel
    haar_achter(d, rx, ry, s, haar, -1)
    A.poppetje(img, rx, ry, s, t, A.boil(t), kl, None, baard, armL=L_, armR=R_, kijk=-1)
    d = ImageDraw.Draw(img); paard(d, px, py, S, -1, t, rijdt, "voor")
    d.line((rx, zy + s * .02, rx - s * .06, zy + s * .26), fill=INK, width=max(4, int(s * .016)))   # been over de flank
    d.line((rx - s * .06, zy + s * .26, rx - s * .13, zy + s * .27), fill=INK, width=max(4, int(s * .016)))
    hoofddeksel(d, rx, ry, s, hd, hk, -1); gezicht(d, rx, ry, s, emo, t, -1)
    return d


C = Controle(W, H)
C.grond("kaart", [(100, 380), (420, 380), (420, 520), (100, 520)])
for _, decor, _ in SCENES:
    if decor == "kaart": continue
    gy = GRONDY.get(decor, 1020)
    C.grond(decor, [(-400, gy - 70), (W + 400, gy - 70), (W + 400, gy + 50), (-400, gy + 50)])
_DONKER = {"regen", "haven", "pestdorp", "kerkhof", "londen", "beerput", "winter", "smithfield", "vijver"}


def zin_op(t):
    k = 0
    for i, z in enumerate(ZIN):
        if z[1] - 0.25 <= t: k = i
        else: break
    return k


def scene_beeld(si, t):
    s0, decor, idx = SCENES[si]
    s1 = SCENES[si + 1][0] if si + 1 < len(SCENES) else EIND
    if decor == "kaart": return kaartbeeld(t, s0, idx).convert("RGBA")
    zi = max(idx[0], min(idx[-1], zin_op(t)))
    pl = PLAN[zi]; zk = idx.index(zi); z0 = ZIN[zi][1] - 0.25
    cast = CAST[decor]; gy = GRONDY.get(decor, 1020); rr = A.boil(t)
    # posities: speler loopt per zin naar een andere plek (beweging + richting)
    pos = {}
    for n, (rol, x0) in enumerate(cast): pos[rol] = x0
    spel = pl["spel"]
    if spel in pos:
        doel = lambda k: cast[[c[0] for c in cast].index(spel)][1] + (90 if k % 2 == 0 else -90) * (1 if (k // 2) % 2 == 0 else -0.6)
        vorig = doel(zk - 1) if zk else pos[spel]; nu = doel(zk)
        u = tussen((t - z0) / 1.0); pos[spel] = vorig + (nu - vorig) * u; loopt = 0 < (t - z0) < 1.0 and abs(nu - vorig) > 5
    else: loopt = False
    nr = ZIN[zi][0]; SPEC, LIG, XBOX = speciaal(nr, t - z0, t, pos)
    if "zieken" in pl.get("x", ()):   # liggende zieken ook heel in beeld
        for x_ in ((330, 1680) if decor == "regen" else (420, 1500)): XBOX += [(x_ - 110, gy), (x_ + 110, gy)]
    # camera: per zin een andere langzame beweging, richting de speler
    fx = 0.5
    if spel in pos: fx = min(0.85, max(0.15, pos[spel] / W))
    zs = 1.04 + 0.05 * ((zk % 3) / 2)
    zoom = zs + 0.035 * tussen((t - z0) / max(2.0, ZIN[zi][2] - z0)) * (1 if zk % 2 == 0 else -1)
    cw, ch = W / zoom, H / zoom
    cx = (W - cw) * (0.5 + (fx - 0.5) * 0.7 + 0.08 * math.sin((t - s0) * 0.13)); cy = (H - ch) * 0.62
    if pl.get("foc") or (zk and PLAN[zi - 1].get("foc")):
        def fcam(f, extra=0.0):
            fx_, fy_, zf = f; zf += extra; cw_, ch_ = W / zf, H / zf
            return zf, min(max(0, fx_ - cw_ / 2), W - cw_), min(max(0, fy_ - ch_ / 2), H - ch_)
        van = fcam(PLAN[zi - 1]["foc"], 0.04) if (zk and PLAN[zi - 1].get("foc")) else (zoom, cx, cy)
        naar = fcam(pl["foc"], 0.04 * tussen((t - z0) / max(2.0, ZIN[zi][2] - z0))) if pl.get("foc") else (zoom, cx, cy)
        u = tussen((t - z0) / 1.3); zoom, cx, cy = [a + (b - a) * u for a, b in zip(van, naar)]
        cw, ch = W / zoom, H / zoom
    # CAMERA-FIT (eigenaar 15 dec: geen afgesneden figuren): alle figuren van de cast + liggende zieken altijd HEEL in beeld
    bx0, by0, bx1, by1 = 1e9, 1e9, -1e9, -1e9
    for rol, _x in cast:
        if rol in VERBORGEN.get(ZIN[zi][0], ()) or SPEC.get(rol, {}).get("weg"): continue
        sw = SCHAAL * ROL[rol][4]; wx = pos[rol]; wy = gy + (12 if rol == "kind" else 0)
        bx0, bx1 = min(bx0, wx - sw * .36), max(bx1, wx + sw * .36); by0, by1 = min(by0, wy - sw * 1.22), max(by1, wy + sw * .06)
    for (ex_, ey_) in XBOX + [(p_, gy) for _, p_, _ in LIG]:
        bx0, bx1 = min(bx0, ex_ - 120), max(bx1, ex_ + 120); by0, by1 = min(by0, ey_ - 380), max(by1, ey_ + 30)
    if bx1 > bx0:
        mx, my = 40, 30; bw, bh = bx1 - bx0 + 2 * mx, by1 - by0 + 2 * my
        zmax = max(1.0, min(W / bw, H / bh))
        zoom = max(1.0, min(zoom, zmax)); zoom = max(zoom, min(1.06, zmax))
        zoom = min(zmax, zoom * (1 + 0.025 * math.sin((t - s0) * 0.33)))   # camera 'ademt' altijd een beetje (geen stilstand)
        cw, ch = W / zoom, H / zoom; cx += 40 * math.sin((t - s0) * 0.23)
        cx = min(max(cx, bx1 + mx - cw), bx0 - mx); cy = min(max(cy, by1 + my - ch), by0 - my)
        cx = min(max(0, cx), W - cw); cy = min(max(0, cy), H - ch)
    img = bg(decor).crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
    w2s = lambda x, y: ((x - cx) * zoom, (y - cy) * zoom)
    X = pl.get("x", ())
    extra_achter(img, decor, X, t, z0, w2s, zoom, gy)
    d = ImageDraw.Draw(img)
    # vaste dingen per decor (achter de figuren)
    if decor == "beerput": bx, by = w2s(560, gy - 10); beerput(d, bx, by, SCHAAL * zoom)
    if decor == "hut" and ("cows" in ZIN[zi][4].lower() or "animals" in ZIN[zi][4].lower() or "longhouse" in ZIN[zi][4].lower()):
        kx, ky = w2s(1560, gy - 30); koe(d, kx, ky, SCHAAL * zoom, -1, t)
    if decor == "akker" and re.search(r"bird|geese|oxen|plough", ZIN[zi][4].lower()):
        g = random.Random(zi)
        for q in range(5):
            bx = (g.uniform(0, W) + (t - z0) * 120) % W; by = 200 + g.uniform(0, 160) + math.sin(t * 3 + q) * 20
            d.line((bx - 18, by, bx, by + 8 * math.sin(t * 12 + q)), fill=INK, width=3); d.line((bx, by + 8 * math.sin(t * 12 + q), bx + 18, by), fill=INK, width=3)
    if decor in ("galg", "rechtszaal") and "varkengalg" not in X and (pl.get("varken") or re.search(r"pig|sow", ZIN[zi][4].lower())):
        px, py = w2s(880 if decor == "galg" else 1250, gy); varken(d, px, py, SCHAAL * zoom, -1, t, t)
    if decor == "straat" and re.search(r"pig", ZIN[zi][4].lower()):
        px, py = w2s(300 + ((t - z0) * 60) % 500, gy + 10); varken(d, px, py, SCHAAL * zoom * .9, 1, t, t)
    if decor == "rechtszaal" and re.search(r"rats|cats|insects", ZIN[zi][4].lower()):
        for q in range(4): rx, ry = w2s(1150 + q * 90 + math.sin(t * 4 + q) * 30, gy + 30); rat(d, rx, ry, SCHAAL * zoom, -1)
    if decor in ("kaart", "pestdorp", "haven") and re.search(r"rat|flea|ships|something came", ZIN[zi][4].lower()):
        for q in range(3): rx, ry = w2s(200 + ((t - z0) * 140 + q * 160) % 900, gy + 30); rat(d, rx, ry, SCHAAL * zoom, 1)
    # zieken liggen op de grond in de pest-scènes
    if decor in ("haven", "pestdorp") and re.search(r"sick|fever|swelling|patches|died|plague|first one|house next|bury|priest is", ZIN[zi][4].lower()):
        lx, ly = w2s(880 if decor == "haven" else 1580, gy - 25 if decor == "haven" else gy + 20); liggend(img, lx, ly, SCHAAL * zoom, t, A.boil(t), "ziek", "bang"); d = ImageDraw.Draw(img)
    # figuren
    for rol, wx_, emo_ in LIG:
        lx, ly = w2s(wx_, gy - 55); liggend(img, lx, ly, SCHAAL * zoom, t, A.boil(t), rol, emo_, deken=(120, 80, 50)); d = ImageDraw.Draw(img)
    if decor == "smithfield" and nr in (326, 327): d = menigte(img, d, w2s, zoom, gy, t, nr, t - z0)
    if decor == "smithfield" and nr == 322:
        u = (t - z0) / 3.0; d = koning_paard(img, d, w2s, zoom, gy, t, 1750 + (1500 - 1750) * tussen(u), u < 1, "blij")
    for rol, _x in cast:
        if rol in VERBORGEN.get(nr, ()) or SPEC.get(rol, {}).get("weg"): continue
        kl, hd, baard, haar, maat, hk = ROL[rol]; wx = pos[rol]; wy = gy + (12 if rol in ("kind",) else 0)
        is_spel = rol == spel
        sx, sy = w2s(wx, wy); s = SCHAAL * maat * zoom
        C.staat(decor, wx, wy, rol, t); C.figuur(sx, sy, s, rol, t, mag_uit=False)
        if is_spel:
            kijk = 1 if (spel in pos and sx < W / 2) else -1
            if loopt: kijk = 1 if (doel(zk) - (doel(zk - 1) if zk else _x)) > 0 else -1
            hou = "loop" if loopt else pl["hou"]; vw = None if loopt and pl["vw"] in ("schoffel",) else pl["vw"]
            emo = pl["emo"]
        else:
            ss = w2s(pos[spel], gy)[0] if spel in pos else W / 2
            kijk = 1 if ss > sx else -1; hou = "rust"; vw = None; emo = "bang" if pl["emo"] == "bang" else (None if pl["emo"] != "blij" else "blij")
            if pl["hou"] in ("dans",): hou = "dans"
            if pl["hou"] == "schrik" and rol != "kind": hou = "schrik"
        sp = SPEC.get(rol); lp = (((t - z0) * 1.6) % 1) if (is_spel and loopt) else 0.0
        if sp:
            kijk = sp.get("kijk", kijk); hou = sp.get("hou", hou); vw = sp.get("vw", vw if is_spel else None); emo = sp.get("emo", emo)
            if "loop" in sp: lp = (((t - z0) * 1.6) % 1) if sp["loop"] else 0.0
        L, R = armen(hou, t + len(rol), kijk, vw)
        if hou == "rust": L, R = ((100, 95), (80, 85)) if kijk == 1 else ((100, 95), (80, 85))
        if sp and "arm" in sp:
            if kijk == 1: R = sp["arm"]
            else: L = spiegel(sp["arm"], -1)
        if hou == "dans": sy -= abs(math.sin(t * 7 + len(rol))) * s * .06   # huppelen bij dansen
        tril = math.sin(t * 40) * 2 if (decor == "winter" and rol != spel) else 0
        if haar: haar_achter(d, sx, sy, s, haar, kijk)
        A.poppetje(img, sx + tril, sy, s, t, rr, kl, None, baard, loop=lp, armL=L, armR=R, kijk=kijk)
        d = ImageDraw.Draw(img)
        if hd: hoofddeksel(d, sx + tril, sy, s, hd, hk, kijk)
        gezicht(d, sx + tril, sy, s, ("praat" if ((is_spel or sp) and emo is None and hou in ("praat", "wijs", "roep", "houd")) else (emo or "")), t, kijk)
        if (is_spel or sp) and vw:
            zij = "R" if kijk == 1 else "L"
            if vw in ("bundel",): zij = "L" if kijk == 1 else "R"
            arm = R if zij == "R" else L
            hx, hy, _ = hand(sx + tril, sy, s, t, arm, zij)
            voorwerp(d, img, vw, hx, hy, s, t, kijk); vuist(d, hx, hy, s)
            if 0 <= hx <= W and 0 <= hy <= H: C.vast(vw, (hx, hy), (hx, hy), t)
            if nr == 182 and vw == "emmer":   # slager gooit afval (botten, resten) in de goot
                tx, ty = w2s(1000, gy + 30)
                for q in range(6):
                    u = ((t - z0) * .9 + q / 6) % 1; ax_, ay_ = hx, hy - s * .15
                    ex_ = ax_ + (tx - ax_) * u; ey_ = ay_ + (ty - ay_) * u - math.sin(u * math.pi) * s * .45
                    if q % 2: d.line((ex_ - 24, ey_, ex_ + 24, ey_ - 10), fill=(245, 240, 225), width=11); d.ellipse((ex_ + 18, ey_ - 18, ex_ + 32, ey_ - 4), fill=(245, 240, 225), outline=INK)
                    else: d.ellipse((ex_ - 22, ey_ - 15, ex_ + 22, ey_ + 15), fill=(150, 60, 50), outline=INK, width=3)
                for q in range(4):
                    gx_, gy_ = w2s(930 + q * 45, gy + 32); d.ellipse((gx_ - 12, gy_ - 6, gx_ + 12, gy_ + 6), fill=(120, 60, 45), outline=INK, width=2)   # bij inzoomen mag de speler buiten beeld staan
        if decor == "schandpaal" and rol == "jij" and re.search(r"stocks|pillory|punishment|shame|laughed|square|small crimes", ZIN[zi][4].lower()):
            schandblok(d, sx, sy, s)
    # gegooide eieren op de schandpaal
    if decor == "schandpaal" and re.search(r"threw|laughed|shouted|shame", ZIN[zi][4].lower()):
        jx, jy = w2s(pos["jij"], gy)
        for q in range(3):
            u = ((t - z0) * 0.9 + q * .33) % 1; x0, y0 = w2s(1640, gy - 300)
            ex, ey = x0 + (jx - x0) * u, y0 + (jy - SCHAAL * zoom * .8 - y0) * u - math.sin(u * math.pi) * 160
            d.ellipse((ex - 12, ey - 15, ex + 12, ey + 15), fill=(246, 242, 228), outline=INK, width=2)
    # vijver: spetters bij de waterproef
    if decor == "vijver" and re.search(r"water|sank|floated|lowered", ZIN[zi][4].lower()):
        cx0, cy0 = w2s(1000, 700)
        for q in range(3):
            r = ((t * 60 + q * 50) % 150); d.ellipse((cx0 - r * 1.8, cy0 - r * .4, cx0 + r * 1.8, cy0 + r * .4), outline=(230, 236, 240), width=3)
    if decor == "herberg":
        tx0, ttop = w2s(640, gy - SCHAAL * .42); tx1, _ = w2s(1440, gy); _, tgy = w2s(0, gy)
        tafel(d, img, tx0, tx1, ttop, tgy, SCHAAL * zoom, t)
    extra_voor(img, decor, X, t, z0, w2s, zoom, gy, pos)
    if decor == "regen": regen(img, t, 1.2)
    if decor == "winter": A.sneeuw(img, t, 1.0)
    if decor in _DONKER:
        v = Image.new("RGBA", img.size, (0, 0, 0, 0)); dv = ImageDraw.Draw(v)
        for i in range(10): dv.rectangle((i * 16, i * 10, W - i * 16, H - i * 10), outline=(10, 15, 30, int(255 * 0.16 * (1 - i / 10))), width=18)
        img.alpha_composite(v)
    return img


def frame(t):
    si = max(i for i, s in enumerate(SCENES) if s[0] <= t)
    img = scene_beeld(si, t)
    a = SCENES[si][0]
    if si and a <= t < a + OVERGANG:
        img = Image.blend(scene_beeld(si - 1, a - 0.01), img, (t - a) / OVERGANG)
    if t > EIND - 1.5: img = Image.blend(img, Image.new("RGBA", img.size, (20, 16, 14, 255)), min(1, (t - EIND + 1.5) / 1.5))
    return img.convert("RGB")


# ---------------- render (parallel) ----------------
def stuk(args):
    n0, n1, pad = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "faster", "-crf", "20", "-pix_fmt", "yuv420p", str(pad)], stdin=subprocess.PIPE)
    vorige, stil_sinds, stil = None, n0 / FPS, []
    for n in range(n0, n1):
        t = n / FPS; im = frame(t); p.stdin.write(im.tobytes())
        klein = np.asarray(im.resize((192, 108)), dtype=np.int16)
        if vorige is not None:
            if np.abs(klein - vorige).mean() < 0.6:
                if t - stil_sinds > 6.0: stil.append(f"beeld staat > 6s bijna stil (vanaf {stil_sinds:.1f}s)")
            else: stil_sinds = t
        vorige = klein
    p.stdin.close(); p.wait()
    return sorted(C.FOUTEN | set(stil[:1]))


def blad():
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15); per = 24; kol = 4
    for b in range(0, len(ZIN), per):
        deel = ZIN[b:b + per]; rij = (len(deel) + kol - 1) // kol
        o = Image.new("RGB", (kol * 480, rij * 330), (255, 255, 255)); d = ImageDraw.Draw(o)
        for k, (nr, a, e, dec, tekst) in enumerate(deel):
            im = frame(a + min(2.2, (e - a) * .6)).resize((480, 270)); x0, y0 = (k % kol) * 480, (k // kol) * 330
            o.paste(im, (x0, y0)); d.multiline_text((x0 + 3, y0 + 272), f"{nr} " + "\n".join([tekst[i:i + 60] for i in range(0, len(tekst), 60)][:3]), font=f, fill=(0, 0, 0))
        o.save(WERK / f"blad-{b // per + 1:02d}.jpg", quality=82)
    print("blad klaar", len(ZIN), "zinnen")


if __name__ == "__main__":
    wat = sys.argv[1] if len(sys.argv) > 1 else "render"
    if wat == "still":
        for a in sys.argv[2:]: frame(float(a)).save(WERK / f"still-{a}.jpg", quality=88)
    elif wat == "blad": blad(); C.klaar()
    elif wat == "deel":       # 1 stuk opnieuw: python maak.py deel <k> <werkers>
        k, nw = int(sys.argv[2]), int(sys.argv[3]); N = int(EIND * FPS); grens = [N * j // nw for j in range(nw + 1)]
        f = stuk((grens[k], grens[k + 1], WERK / f"deel-{k:02d}.mp4"))
        lijst = [WERK / f"deel-{j:02d}.mp4" for j in range(nw)]
        (WERK / "lijst.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in lijst), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(WERK / "lijst.txt"), "-c", "copy", str(WERK / "beeld.mp4")], check=True)
        if f: print("CONTROLE FOUT (niet uploaden):", *f, sep="\n  "); sys.exit(2)
        print("controle deel", k, ": alles in orde")
    elif wat == "render":
        from multiprocessing import Pool
        nw = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        N = int(EIND * FPS); grens = [N * k // nw for k in range(nw + 1)]
        taken = [(grens[k], grens[k + 1], WERK / f"deel-{k:02d}.mp4") for k in range(nw)]
        with Pool(nw) as pool: uit = pool.map(stuk, taken)
        fouten = sorted(set(sum(uit, [])))
        (WERK / "lijst.txt").write_text("".join(f"file '{p.as_posix()}'\n" for _, _, p in taken), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(WERK / "lijst.txt"), "-c", "copy", str(WERK / "beeld.mp4")], check=True)
        if fouten:
            print("CONTROLE FOUT (niet uploaden):", *fouten[:60], sep="\n  "); sys.exit(2)
        print("controle: alles in orde (grond, figuren, voorwerpen in de hand, geen stilstand)", EIND)
