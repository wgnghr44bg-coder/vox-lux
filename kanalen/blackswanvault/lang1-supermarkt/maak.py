"""Money Is Sneaky - lange video do 17 dec 2026: supermarkt-trucs (rondgang van deur tot kassa).
Liggend 1920x1080, ZONDER ondertitels/titel/hoofdstuktitels (RECEPT-MONEY.md). Originele stokpoppetjes (proef-volga2/anim.py),
gezicht zonder 'tanden' (eigenaar 14 dec), getallen alleen IN de wereld (borden, schermen, etiketten).
  python maak.py still <t> [<t> ...]   -> werk/still-<t>.jpg
  python maak.py blad                  -> werk/blad-NN.jpg (1 beeld per zin, met de zin eronder)
  python maak.py render [werkers]      -> werk/beeld.mp4 (parallel), exit 2 bij controle-fouten
"""
import sys, math, random, subprocess, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HIER = Path(__file__).resolve().parent
REPO = HIER.parents[2]
sys.path.insert(0, str(REPO / "geschiedenis" / "proef-volga2"))
import anim as A
sys.path.insert(0, str(REPO / "tools"))
from stokpop.controle import Controle, hand

WERK = HIER / "werk"; WERK.mkdir(exist_ok=True)
W, H, FPS, INK = 1920, 1080, 30, A.INK
FB = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", max(8, int(n)))
FI = lambda n: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", max(8, int(n)))
GROEN, ROOD, GEEL, BLAUW, WIT = (40, 170, 90), (214, 44, 40), (255, 214, 64), (46, 110, 196), (255, 255, 255)

# ---------------- zinnen, woorden, scènes ----------------
ZIN = []   # (nr, start, eind, cue, tekst)
cue = None
for r in (HIER / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    if not r.strip(): continue
    p = r.split("\t"); cue = p[3].strip() or cue
    ZIN.append((int(p[0]), float(p[1]), float(p[2]), cue, p[4].strip()))
NR = {z[0]: i for i, z in enumerate(ZIN)}
EIND = ZIN[-1][2] + 3.0
WOORD = {}
for w in json.load(open(HIER / "woorden.json", encoding="utf-8")): WOORD.setdefault(w[0], []).append(w)


def woord(nr, stuk=None):
    """starttijd van het eerste woord in zin nr dat 'stuk' bevat (beeld precies op het woord)"""
    if stuk:
        for w in WOORD.get(nr, []):
            if stuk.lower() in w[1].lower(): return w[2]
    return ZIN[NR[nr]][1]


SCENES = []   # [start, cue, [zin-index]]
for i, z in enumerate(ZIN):
    if i == 0 or z[3] != ZIN[i - 1][3]: SCENES.append([0.0 if i == 0 else z[1] - 0.45, z[3], []])
    SCENES[-1][2].append(i)
OVERGANG = 0.5


def tussen(u):
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)


# ---------------- decors ----------------
_BG = {}


def bg(n):
    if n not in _BG: _BG[n] = Image.open(HIER / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.BICUBIC)
    return _BG[n]


GY = {"bloemen": 1035, "brievenbus": 1045, "ingang": 1025, "kantoor-fabrikant": 1050, "kassa-pas": 1055, "kassa-rij": 1045,
      "kerstmaal": 1020, "keuken-thuis": 1045, "kiphoek": 1062, "klein-bedrijf": 1030, "koeling-drank": 1062, "londen-zaal": 1045,
      "schap-oogniveau": 1050, "washington": 1045, "parkeerplaats": 1030, "winkelgang-ver": 1035}
SCHAAL = 330
C = Controle(W, H)
for dn in [p.stem for p in (HIER / "afbeeldingen").glob("*.png")]:
    g0 = 0 if dn == "doolhof" else 760
    C.grond(dn, [(-50, g0), (W + 50, g0), (W + 50, H + 60), (-50, H + 60)])

# ---------------- rollen: kleding, haar, lang haar, bril, das, maat ----------------
def K(t): return dict(tuniek=t, riem=None)
ROL = {
    "jij":        (K((46, 120, 196)), (92, 60, 36), False, False, None, 1.0),
    "vrouw":      (K((168, 70, 120)), (60, 40, 30), True, False, None, 0.96),
    "manager":    (K((52, 140, 92)), (40, 32, 28), False, False, None, 1.0),
    "merk":       (K((52, 58, 74)), (30, 26, 24), False, False, (200, 40, 50), 1.02),
    "exec":       (K((96, 100, 112)), (200, 200, 204), False, True, (40, 80, 160), 1.02),
    "onderzoeker": (K((210, 150, 60)), (110, 80, 50), False, True, None, 1.0),
    "milliman":   (K((126, 86, 52)), (205, 205, 208), False, True, (90, 40, 40), 1.0),
    "gruen":      (K((44, 44, 54)), (215, 215, 218), False, True, (150, 30, 40), 0.98),
    "ftc":        (K((40, 62, 112)), (34, 30, 28), False, False, (170, 170, 176), 1.02),
    "pole":       (K((96, 128, 96)), (120, 84, 50), False, True, None, 1.0),
    "familie":    (K((214, 110, 60)), (130, 70, 40), True, False, None, 0.96),
    "kassier":    (K((210, 60, 60)), (50, 36, 28), True, False, None, 0.96),
}

# ---------------- scènes: decor, cast (rol, wereld-x), speler, voorwerp ----------------
S = lambda decor, cast, spel=None, vw=None, **kw: dict(decor=decor, cast=cast, spel=spel or (cast[0][0] if cast else None), vw=vw, **kw)
CUE = {
    "k01-lijst": S("ingang", [("jij", 900)], vw="lijst"),
    "k02-kar-vol": S("parkeerplaats", [("jij", 820)], kar=23),
    "k03-bonnetje": S("kassa-pas", [("jij", 1250), ("kassier", 640)], vw="bonnetje", bord=("ezel", 1640)),
    "k04-kerst": S("bloemen", [("jij", 760), ("vrouw", 1060)], vw="tas", bord=("hang", 960)),
    "k05-plattegrond": S("doolhof", []),
    "h1-gevel": S("parkeerplaats", [("jij", 960)]),
    "h1-munten": S("kantoor-fabrikant", [("manager", 330)], bord=("scherm",)),
    "h1-vergelijk": S("kantoor-fabrikant", [("manager", 1620)], bord=("scherm",)),
    "h1-kar": S("gangpad-cereal", [("jij", 880)], kar=0, bord=("hang", 960)),
    "h2-deur": S("ingang", [("jij", 700)], vw="telefoon"),
    "h2-onderzoeker": S("winkelgang-ver", [("onderzoeker", 1240), ("jij", 760)], spel="onderzoeker", vw="camera", bord=("hang", 960)),
    "h2-bloemen": S("bloemen", [("jij", 900)]),
    "h2-gevoel": S("groente", [("jij", 960)]),
    "h2-reden": S("ingang", [("jij", 960)]),
    "h2b-lokker": S("groente", [("manager", 1300), ("jij", 700)], spel="manager", bord=("hang", 960)),
    "h2b-kip": S("kiphoek", [("jij", 760), ("exec", 1250)], vw="kip", bord=("hang", 960)),
    "h2b-kalkoen": S("kerstmaal", [("jij", 1050), ("exec", 1500)], vw="kalkoen", bord=("hang", 1200)),
    "h2b-pakket": S("kerstmaal", [("jij", 940)], bord=("ezel", 1480)),
    "h2b-waarom": S("kerstmaal", [("jij", 1100)], kar=0, bord=("hang", 1200)),
    "h2b-rekensom": S("kantoor-fabrikant", [("manager", 300)], bord=("scherm",)),
    "h2b-trage-voet": S("gangpad-cereal", [("jij", 820)], kar=4, bord=("hang", 960)),
    "h3-speaker": S("plafond-speaker", []),
    "h3-milliman": S("lab-1982", [("milliman", 960)], vw="klembord", bord=("hang", 960)),
    "h3-voeten": S("winkelgang-ver", [("jij", 860), ("vrouw", 1100)], bord=("hang", 960)),
    "h3-niemand": S("gangpad-cereal", [("jij", 820), ("vrouw", 1120)]),
    "h3-mineur": S("plafond-speaker", []),
    "h4-doolhof": S("doolhof", []),
    "h4-gruen": S("wenen-straat", [("gruen", 700)], vw="koffer", bord=("ezel", 1250)),
    "h4-mall": S("mall-1956", [("gruen", 960)]),
    "h4-verdwaald": S("mall-verdwaald", [("jij", 960)]),
    "h4-effect": S("mall-verdwaald", [("jij", 720)], vw="tassen", bord=("hang", 1100)),
    "h4-spijt": S("londen-zaal", [("gruen", 660)], bord=("scherm",)),
    "h5-schap": S("schap-oogniveau", [("jij", 960)]),
    "h5-huur": S("kantoor-fabrikant", [("merk", 300), ("manager", 1640)], spel="merk", vw="geldzak", bord=("scherm",)),
    "h5-ftc": S("washington", [("ftc", 560)], vw="klembord", bord=("ezel", 1300)),
    "h5-bedrag": S("washington", [("ftc", 520)], bord=("ezel", 1250)),
    "h5-groot": S("kantoor-fabrikant", [("merk", 1640)], bord=("scherm",)),
    "h5-klein": S("klein-bedrijf", [("familie", 1150), ("merk", 1600)], spel="familie", vw="pot"),
    "h5-wie-betaalt": S("schap-oogniveau", [("jij", 700), ("manager", 1350)]),
    "h6-eindschap": S("eindschap", [("jij", 960)], bord=("hang", 960)),
    "h6-geen-korting": S("eindschap", [("jij", 820)], bord=("hang", 1060)),
    "h6-popai": S("eindschap", [("jij", 700)], bord=("ezel", 1220)),
    "h6-kleiner": S("koeling-drank", [("jij", 960)], vw="fles32"),
    "h6-gatorade": S("koeling-drank", [("jij", 900)], vw="fles32", bord=("hang", 1250)),
    "h6-prijs": S("prijskaartje", [], bord=("etiket",)),
    "h6-naam": S("prijskaartje", [], bord=("etiket",)),
    "h6-tip": S("prijskaartje", [], bord=("etiket",)),
    "h7-kassa-pas": S("kassa-pas", [("jij", 1100), ("kassier", 560)]),
    "h7-pas": S("kassa-pas", [("jij", 1150), ("kassier", 560)], vw="kaart", bord=("ezel", 1560)),
    "h7-ruil": S("kassa-pas", [("jij", 1000), ("kassier", 520)], bord=("ezel", 1550)),
    "h7-target": S("target-hq", [("pole", 1000)], vw="laptop", bord=("ezel", 1450)),
    "h7-producten": S("babyafdeling", [("pole", 700)], vw="klembord", bord=("ezel", 1240)),
    "h7-coupons": S("brievenbus", [("vrouw", 960)], vw="envelop"),
    "h7-griezelig": S("brievenbus", [("vrouw", 1000), ("jij", 700)], vw="envelop"),
    "h7-kroger": S("cincinnati", [("manager", 700)], bord=("ezel", 1250)),
    "h7-huishoudens": S("datacenter", [("manager", 700)], bord=("hang", 1100)),
    "h7-onthulling": S("kantoor-fabrikant", [("manager", 1640), ("merk", 280)], spel="manager", bord=("scherm",)),
    "h7-product": S("kassa-pas", [("jij", 1100), ("merk", 1650)], bord=("hang", 900)),
    "h8-kassa": S("kassa-rij", [("jij", 1050)], kar=9),
    "h8-snoep": S("kassa-rij", [("jij", 1000)], kar=9, vw="snoep"),
    "h8-meer": S("kassa-rij", [("jij", 1000)], kar=10, bord=("hang", 960)),
    "h8-ronde": S("doolhof", []),
    "h8-geen-schurk": S("groente", [("manager", 960)], bord=("hang", 960)),
    "h8-test": S("keuken-thuis", [("jij", 900)], vw="lijst"),
    "h8-tips": S("ingang", [("jij", 900)]),
    "h8-gruen-eind": S("stadsplein", [("gruen", 960), ("vrouw", 1300), ("jij", 620)]),
    "h8-vraag": S("kassa-rij", [("jij", 1000)], bord=("ezel", 1500)),
}
# ---------------- per zin: speler, houding, voorwerp, emotie, bord, extra (x), focus ----------------
PLAN = []
for si, (s0, cu, idx) in enumerate(SCENES):
    sc = CUE[cu]
    for k, i in enumerate(idx):
        PLAN.append(dict(scene=si, k=k, spel=sc["spel"], hou="wijs" if k % 3 == 1 else "praat", vw=sc["vw"], emo=None,
                         kar=sc.get("kar"), bord=sc.get("bord") and cu, x=()))


def Z(nrs, **kw):
    for n in (nrs if isinstance(nrs, (list, tuple, range)) else [nrs]): PLAN[NR[n]].update(kw)


R_ = lambda a, b: range(a, b + 1)
# koude opening
Z(1, hou="houd", emo="blij"); Z(2, emo="bang", hou="loop"); Z(3, emo="denk", hou="schouder")
Z(4, hou="houd", emo="bang"); Z(5, vw="lijst", emo="denk", hou="houd"); Z(6, emo="blij", hou="wijs"); Z(7, spel="vrouw", vw="tas", emo="blij", hou="houd")
Z(R_(8, 10), x=("route",))
# h1
Z(11, hou="wijs", emo="denk"); Z(12, emo="blij", hou="dans", x=("glans",)); Z(13, hou="wijs"); Z(14, hou="wijs", emo="bang")
Z(15, hou="wijs"); Z(16, emo="bang", hou="wijs"); Z(17, hou="schouder", emo="bang"); Z(18, hou="schouder", emo="denk"); Z(19, hou="wijs", emo="blij")
Z(20, hou="duw", kar=0, emo="denk", vw=None); Z(21, hou="duw", kar=3, vw=None, x=("pak3",)); Z(22, hou="duw", kar=3, x=("munten",), emo="blij"); Z(23, hou="duw", kar=3, emo="blij"); Z(24, hou="duw", kar=3)
# h2 deur / onderzoeker
Z(25, hou="loop", emo="blij"); Z(26, hou="loop"); Z(27, hou="telefoon", emo="denk")
Z(28, x=("film",), hou="houd"); Z(29, x=("film",), hou="houd"); Z(30, x=("film",), hou="houd", emo="blij")
Z(31, hou="loop", emo="blij"); Z(32, hou="wijs", emo="blij", vw="bloemen"); Z(33, vw="bloemen", hou="houd", emo="blij")
Z(34, vw="wcrol", hou="houd", emo="denk"); Z(35, vw="appel", hou="houd", emo="blij"); Z(36, vw="appel", hou="dans", emo="blij")
Z(37, hou="schouder", emo="denk"); Z(38, hou="wijs")
# h2b lokker
Z(39, x=("haak",), hou="wijs", emo="blij"); Z(40, x=("haak",), spel="jij", emo="blij", hou="wijs"); Z(41, x=("haak",), hou="wijs", emo="blij")
Z(42, x=("haak",), vw="munt", hou="houd", emo="bang")
Z(43, hou="houd", emo="blij"); Z(44, spel="exec", vw="munt", hou="houd", emo="bang"); Z(45, vw="hotdog", hou="houd", emo="blij")
Z(46, hou="houd", emo="blij"); Z(47, spel="exec", hou="wijs", vw=None)
Z(48, hou="wijs", emo="blij"); Z(49, hou="wijs", emo="denk")
Z(50, hou="schouder", emo="denk", kar=1, vw=None); Z(51, hou="duw", kar=1); Z(52, hou="duw", kar=1, emo="blij"); Z(53, hou="duw", kar=1, x=("vul8",), emo="bang")
Z(54, hou="wijs"); Z(55, hou="wijs", emo="blij"); Z(56, hou="wijs", emo="blij")
Z(57, hou="duw", x=("traag",)); Z(58, hou="duw", x=("traag",), emo="denk"); Z(59, hou="duw", x=("traag",))
# h3 muziek
Z(R_(60, 62), x=("noten",)); Z(R_(71, 74), x=("noten-mineur",))
Z(63, hou="houd"); Z(64, hou="houd", x=("radio",)); Z(65, hou="wijs", x=("radio",))
Z(66, spel="jij", hou="loop", x=("noten", "traag2"), emo="blij"); Z(67, spel="jij", hou="loop", x=("noten", "traag2"), emo="blij")
Z(68, spel="jij", hou="schouder", emo="denk"); Z(69, spel="vrouw", hou="schouder", emo="denk", x=("vraag",)); Z(70, spel="jij", hou="schouder", emo="denk", x=("vraag",))
# h4 doolhof / Gruen
Z(R_(75, 79), x=("plattegrond",))
Z(80, hou="loop", emo="blij"); Z(81, hou="loop", vw="koffer"); Z(82, vw=None, hou="wijs", emo="blij")
Z(83, hou="dans", emo="blij"); Z(84, hou="wijs", emo="blij", x=("plein",))
Z(85, hou="loop", emo="denk"); Z(86, hou="schouder", emo="denk", x=("vraag",)); Z(87, hou="loop", emo="denk"); Z(88, hou="houd", vw="tassen", emo="blij")
Z(89, hou="houd", emo="blij"); Z(90, hou="houd", emo="blij")
Z(91, hou="wijs"); Z(92, emo="boos", hou="roep"); Z(93, emo="boos", hou="roep"); Z(94, hou="loop", emo="bang"); Z(95, hou="wijs", emo="denk"); Z(96, hou="wijs", emo="denk")
# h5 schap
Z(97, hou="wijs"); Z(98, hou="wijs", x=("oogniveau",)); Z(99, hou="schouder", emo="denk"); Z(100, spel="merk", vw="geldzak", hou="houd")
Z(101, hou="houd", emo="blij"); Z(102, hou="wijs", emo="blij", vw=None)
Z(103, hou="houd"); Z(104, hou="wijs", vw=None); Z(105, hou="wijs"); Z(106, hou="wijs", emo="denk")
Z(107, hou="wijs"); Z(108, hou="schouder", emo="bang", vw="geldzak")
Z(109, hou="houd"); Z(110, spel="merk", hou="wijs", emo="blij", vw="geldzak"); Z(111, emo="bang", hou="schouder")
Z(112, spel="jij", hou="wijs"); Z(113, spel="jij", hou="wijs", emo="denk", x=("betaald",)); Z(114, spel="manager", vw="munt", hou="houd", emo="blij", x=("betaald",))
Z(115, spel="manager", vw="geldzak", hou="houd", emo="blij", x=("betaald",)); Z(116, spel="manager", vw="geldzak", hou="dans", emo="blij", x=("betaald",))
# h6 eindschap + krimp
Z(117, hou="wijs"); Z(118, hou="wijs"); Z(119, hou="wijs", emo="blij"); Z(120, hou="dans", emo="blij")
Z(121, hou="wijs", emo="denk"); Z(122, hou="wijs", emo="bang"); Z(123, hou="schouder", emo="denk")
Z(124, hou="wijs"); Z(125, hou="wijs", emo="blij")
Z(126, hou="houd", emo="denk"); Z(127, hou="houd", emo="bang", x=("krimp",))
Z(128, hou="houd"); Z(129, hou="houd"); Z(130, vw="fles28", hou="houd"); Z(131, vw="fles28", hou="houd", emo="denk")
# h7 kaart
Z(140, hou="wijs", emo="denk"); Z(141, hou="schouder"); Z(142, vw="portemonnee", hou="houd", emo="bang")
Z(143, hou="houd", emo="blij"); Z(144, hou="houd", emo="blij", x=("piep",)); Z(145, hou="houd", emo="denk")
Z(146, vw="munt", hou="houd", emo="blij"); Z(147, vw="munt", hou="houd", emo="denk"); Z(148, vw="bonnetje", hou="houd", emo="bang")
Z(149, hou="wijs"); Z(150, hou="houd")
Z(151, hou="houd"); Z(152, hou="wijs", emo="denk"); Z(153, hou="houd", emo="bang"); Z(154, hou="houd", emo="blij", x=("post",))
Z(155, spel="vrouw", hou="houd", emo="denk"); Z(156, spel="jij", hou="schouder", emo="bang", vw=None); Z(157, spel="vrouw", hou="houd", emo="denk")
Z(158, hou="wijs"); Z(159, hou="wijs"); Z(160, hou="wijs", emo="blij"); Z(161, hou="wijs", x=("data",))
Z(162, hou="wijs", emo="denk", x=("data",)); Z(163, spel="merk", vw="geldzak", hou="houd", emo="blij", x=("data",)); Z(164, hou="wijs", emo="blij", x=("data",))
Z(165, hou="wijs"); Z(166, hou="wijs"); Z(167, vw="bonnetje", hou="houd", emo="denk"); Z(168, spel="merk", vw="munt", hou="houd", emo="blij")
Z(169, spel="merk", vw="munt", hou="houd", emo="blij"); Z(170, spel="merk", vw="munt", hou="wijs", emo="blij"); Z(171, hou="schouder", emo="denk")
Z(172, hou="houd", emo="bang", x=("barcode",))
# h8 kassa
Z(173, hou="duw", emo="denk"); Z(174, hou="duw", emo="bang"); Z(175, hou="wijs", x=("snoeprek",)); Z(176, hou="houd", emo="blij", x=("snoeprek",))
Z(177, hou="houd", emo="bang", vw="bonnetje")
Z(R_(178, 187), x=("ronde",))
Z(188, hou="wijs", emo="blij"); Z(189, hou="schouder", emo="blij"); Z(190, hou="wijs", emo="denk"); Z(191, hou="dans", emo="blij")
Z(192, hou="houd", emo="blij"); Z(193, hou="schrijf", vw=None, emo="denk"); Z(194, vw="bonnetje", hou="houd", emo="denk"); Z(195, vw="bonnetje", hou="houd", emo="bang"); Z(196, vw="bonnetje", hou="houd", emo="denk")
Z(197, hou="wijs", emo="blij"); Z(198, vw="broodje", hou="houd", emo="blij"); Z(199, vw="lijst", hou="houd", emo="blij")
Z(200, vw="mandje", hou="houd", emo="blij", x=("lege-kar",)); Z(201, vw="etiket", hou="houd", emo="denk"); Z(202, hou="wijs", emo="blij", x=("schapje",))
Z(203, hou="dans", emo="blij"); Z(204, hou="wijs", emo="blij"); Z(205, spel="vrouw", hou="loop", emo="blij"); Z(206, spel="jij", hou="schouder", emo="denk")
Z(207, hou="wijs", emo="blij"); Z(208, hou="wijs", emo="denk"); Z(209, hou="wijs", emo="blij")

# ---------------- gezicht, haar, bril, das ----------------
def gezicht(d, x, y, s, soort, t=0.0, kijk=0):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.018)); ox = kijk * hr * 0.3
    if soort == "bang":
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .18, x + ox + sx * hr * .15, hy - hr * .36), fill=INK, width=lw)
    if soort == "boos":
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .38, x + ox + sx * hr * .12, hy - hr * .2), fill=INK, width=lw)
    my = hy + hr * .5
    if soort == "bang": d.arc((x + ox - hr * .26, my - hr * .02, x + ox + hr * .26, my + hr * .3), 200, 340, fill=INK, width=lw)   # geen tanden
    elif soort == "blij": d.arc((x + ox - hr * .32, my - hr * .35, x + ox + hr * .32, my + hr * .12), 20, 160, fill=INK, width=lw)
    elif soort == "boos":
        o = abs(math.sin(t * 16)) * hr * .16 + hr * .06; d.ellipse((x + ox - hr * .2, my - o, x + ox + hr * .2, my + o), fill=INK)
    elif soort == "praat":
        o = abs(math.sin(t * 14)) * hr * .22 + hr * .04; d.ellipse((x + ox - hr * .16, my - o, x + ox + hr * .16, my + o), fill=INK)
    elif soort == "denk": d.line((x + ox - hr * .2, my + hr * .02, x + ox + hr * .22, my - hr * .06), fill=INK, width=lw)
    else: d.arc((x + ox - hr * .2, my - hr * .15, x + ox + hr * .2, my + hr * .05), 30, 150, fill=INK, width=lw)


def haar(d, x, y, s, kl, kijk, lang):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(2, int(s * 0.012)); ox = -kijk * hr * .12
    d.chord((x + ox - hr * 1.02, hy - hr * 1.08, x + ox + hr * 1.02, hy + hr * .35), 185, 355, fill=kl, outline=INK, width=lw)


def haar_achter(d, x, y, s, kl, kijk):
    hr = s * 0.16; hy = y - s * 0.848
    d.polygon([(x - kijk * hr * .1, hy - hr * .95), (x - kijk * hr * 1.15, hy - hr * .3), (x - kijk * hr * 1.05, hy + hr * 1.55), (x - kijk * hr * .2, hy + hr * 1.35)], fill=kl, outline=INK)


def bril(d, x, y, s, kijk=1):
    hr = s * 0.16; hy = y - s * 0.848; ox = kijk * hr * .35; lw = max(2, int(s * .012)); r = hr * .2; oy_ = hy - hr * .05; sp = .28
    for sx in (-1, 1): d.ellipse((x + ox + sx * hr * sp - r, oy_ - r, x + ox + sx * hr * sp + r, oy_ + r), outline=INK, width=lw)
    d.line((x + ox - hr * (sp - .2), oy_, x + ox + hr * (sp - .2), oy_), fill=INK, width=lw)


def das(d, x, y, s, kl):
    sch = y - s * 0.68; w = s * .025
    d.polygon([(x - w, sch + s * .01), (x + w, sch + s * .01), (x + w * .7, sch + s * .2), (x, sch + s * .25), (x - w * .7, sch + s * .2)], fill=kl, outline=INK)


def vuist(d, hx, hy, s):
    r = s * .024; d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(250, 248, 242), outline=INK, width=max(2, int(s * .01)))


def spiegel(arm): return (180 - arm[0], 180 - arm[1])


def armen(hou, t, kijk):
    """(L, R) voor kijk = 1 (naar rechts); bij kijk -1 gespiegeld. Voorwerp zit altijd in de VOORSTE hand."""
    w = math.sin(t * 6.0)
    if hou == "schrik": L, R = (230, 255), (-50, -78)
    elif hou == "dans": L, R = (210 + 20 * w, 240 + 20 * w), (-30 - 20 * w, -60 - 20 * w)
    elif hou == "roep": L, R = (100, 95), (-40 + 8 * w, -70 + 8 * w)
    elif hou == "wijs": L, R = (100, 95), (-12, -10)
    elif hou == "loop": L, R = (100 + 12 * w, 95 + 12 * w), (80 - 12 * w, 85 - 12 * w)
    elif hou == "houd": L, R = (100, 95), (70, 8 + 4 * w)
    elif hou == "duw": L, R = (60, 20), (40, 5)
    elif hou == "schouder": L, R = (160, 230), (20, -50)
    elif hou == "telefoon": L, R = (100, 95), (75, -95)
    elif hou == "schrijf": L, R = (70, 10), (60, -5 + 10 * w)
    elif hou == "rust": L, R = (100, 95), (80, 85)
    else: L, R = (100, 95), (40 + 14 * w, -5 + 22 * w)   # praat: gebaar
    if kijk == 1: return L, R
    return spiegel(R), spiegel(L)


# ---------------- voorwerpen ----------------
def doosje(d, x, y, w, h, kl, lw):
    d.rectangle((x - w / 2, y - h, x + w / 2, y), fill=kl, outline=INK, width=lw)
    d.rectangle((x - w * .3, y - h * .7, x + w * .3, y - h * .45), fill=(250, 248, 240))


def voorwerp(d, v, hx, hy, s, t, kijk):
    s = s * 1.7; lw = max(2, int(s * .008)); u = s / 330
    if v == "lijst":
        w = s * .1; d.rectangle((hx - w * .3, hy - w * 1.5, hx + w * .8, hy + w * .1), fill=(250, 250, 244), outline=INK, width=lw)
        for q in range(3):
            d.line((hx - w * .1, hy - w * 1.2 + q * w * .4, hx + w * .6, hy - w * 1.2 + q * w * .4), fill=BLAUW, width=lw)
    elif v == "bonnetje":
        w = s * .07; L = s * .3
        d.rectangle((hx - w * .5, hy - w * .3, hx + w * .5, hy + L), fill=(252, 252, 248), outline=INK, width=lw)
        for q in range(9): d.line((hx - w * .3, hy + q * L / 9.5, hx + w * (.1 + .2 * (q % 3)), hy + q * L / 9.5), fill=(120, 120, 130), width=max(1, lw // 2))
    elif v == "telefoon":
        w = s * .04; d.rounded_rectangle((hx - w, hy - w * 2.2, hx + w, hy + w * .2), radius=int(w * .3), fill=(30, 30, 36), outline=INK, width=lw)
        d.rectangle((hx - w * .7, hy - w * 1.9, hx + w * .7, hy - w * .1), fill=(120, 190, 240))
    elif v == "kaart":
        w, h = s * .12, s * .075
        d.rounded_rectangle((hx - w * .2, hy - h, hx + w * .8, hy + h * .1), radius=int(s * .012), fill=(30, 60, 120), outline=INK, width=lw)
        d.rectangle((hx - w * .2 + lw, hy - h * .78, hx + w * .8 - lw, hy - h * .6), fill=(240, 200, 70))
    elif v == "munt":
        r = s * .055; d.ellipse((hx - r, hy - r * 1.6, hx + r, hy + r * .4), fill=(240, 196, 60), outline=INK, width=lw)
        d.text((hx, hy - r * .6), "$", font=FB(r * 1.3), fill=(150, 100, 20), anchor="mm")
    elif v == "geldzak":
        r = s * .1; d.ellipse((hx - r, hy - r * .2, hx + r, hy + r * 1.7), fill=(150, 190, 110), outline=INK, width=lw)
        d.polygon([(hx - r * .3, hy - r * .1), (hx + r * .3, hy - r * .1), (hx + r * .45, hy - r * .5), (hx - r * .45, hy - r * .5)], fill=(150, 190, 110), outline=INK)
        d.text((hx, hy + r * .85), "$", font=FB(r * 1.1), fill=(40, 90, 40), anchor="mm")
    elif v == "hotdog":
        L = s * .14; d.ellipse((hx - L * .6, hy - L * .25, hx + L * .6, hy + L * .2), fill=(226, 170, 96), outline=INK, width=lw)
        d.ellipse((hx - L * .72, hy - L * .2, hx + L * .72, hy + L * .02), fill=(178, 70, 52), outline=INK, width=lw)
    elif v == "kip":
        r = s * .1; d.rectangle((hx - r * 1.1, hy - r * .1, hx + r * 1.1, hy + r * .15), fill=(30, 30, 30), outline=INK, width=lw)
        d.ellipse((hx - r * .9, hy - r * .9, hx + r * .9, hy + r * .05), fill=(214, 140, 50), outline=INK, width=lw)
        d.chord((hx - r * 1.05, hy - r * 1.35, hx + r * 1.05, hy + r * .3), 180, 360, outline=(150, 190, 220), width=lw)
    elif v == "kalkoen":
        r = s * .12; d.ellipse((hx - r * 1.2, hy - r * .1, hx + r * 1.2, hy + r * .3), fill=(240, 240, 236), outline=INK, width=lw)
        d.ellipse((hx - r, hy - r * .9, hx + r, hy + r * .15), fill=(200, 120, 50), outline=INK, width=lw)
        for sx in (-1, 1): d.line((hx + sx * r * .7, hy - r * .6, hx + sx * r * 1.15, hy - r * 1.0), fill=(200, 120, 50), width=lw * 3)
    elif v in ("fles32", "fles28"):
        smal = v == "fles28"; w = s * .045; h = s * .2 * (0.9 if smal else 1.0)
        pts = [(hx - w, hy - h), (hx + w, hy - h)]
        if smal: pts += [(hx + w, hy - h * .6), (hx + w * .55, hy - h * .45), (hx + w, hy - h * .3)]
        pts += [(hx + w, hy + s * .02), (hx - w, hy + s * .02)]
        if smal: pts += [(hx - w, hy - h * .3), (hx - w * .55, hy - h * .45), (hx - w, hy - h * .6)]
        d.polygon(pts, fill=(250, 150, 40), outline=INK, width=lw)
        d.rectangle((hx - w * .5, hy - h - s * .035, hx + w * .5, hy - h), fill=(40, 120, 60), outline=INK, width=lw)
        d.rectangle((hx - w, hy - h * .25, hx + w, hy - h * .05), fill=(250, 250, 240))
    elif v == "klembord":
        w = s * .09; d.rectangle((hx - w * .2, hy - w * 1.6, hx + w * 1.0, hy + w * .1), fill=(170, 120, 70), outline=INK, width=lw)
        d.rectangle((hx - w * .05, hy - w * 1.4, hx + w * .85, hy - w * .05), fill=(252, 252, 246))
        for q in range(3): d.line((hx + w * .05, hy - w * 1.1 + q * w * .32, hx + w * .7, hy - w * 1.1 + q * w * .32), fill=(120, 120, 130), width=max(1, lw // 2))
    elif v == "camera":
        w = s * .07; d.rectangle((hx - w * .6, hy - w * 1.3, hx + w * 1.2, hy - w * .2), fill=(50, 50, 58), outline=INK, width=lw)
        d.ellipse((hx + kijk * w * 1.0 - w * .4, hy - w * 1.15, hx + kijk * w * 1.0 + w * .4, hy - w * .35), fill=(120, 170, 220), outline=INK, width=lw)
        if int(t * 2) % 2: d.ellipse((hx - w * .45, hy - w * 1.2, hx - w * .2, hy - w * .95), fill=ROOD)
    elif v == "wcrol":
        r = s * .06; d.rectangle((hx - r, hy - r * 1.8, hx + r, hy + r * .2), fill=(250, 250, 250), outline=INK, width=lw)
        d.ellipse((hx - r * .35, hy - r * 1.95, hx + r * .35, hy - r * 1.65), fill=(200, 190, 170), outline=INK)
    elif v == "appel":
        r = s * .05; d.ellipse((hx - r, hy - r * 1.8, hx + r, hy + r * .1), fill=(220, 40, 40), outline=INK, width=lw)
        d.line((hx, hy - r * 1.8, hx + r * .3, hy - r * 2.3), fill=(90, 60, 30), width=lw)
    elif v == "bloemen":
        for q, kl in enumerate(((230, 60, 90), (250, 200, 60), (240, 120, 40))):
            fx = hx + (q - 1) * s * .045; fy = hy - s * .16 - (q % 2) * s * .03
            d.line((hx, hy, fx, fy), fill=(60, 140, 60), width=lw); d.ellipse((fx - s * .03, fy - s * .03, fx + s * .03, fy + s * .03), fill=kl, outline=INK, width=lw)
    elif v in ("tas", "tassen"):
        for q in range(1 if v == "tas" else 2):
            bx = hx + q * kijk * s * .08; w = s * .07
            d.rectangle((bx - w, hy + s * .02, bx + w, hy + s * .2), fill=((200, 60, 60) if q else (230, 190, 120)), outline=INK, width=lw)
            d.arc((bx - w * .5, hy - s * .02, bx + w * .5, hy + s * .08), 180, 360, fill=INK, width=lw)
    elif v == "koffer":
        w = s * .1; d.rectangle((hx - w, hy + s * .03, hx + w, hy + s * .16), fill=(130, 80, 40), outline=INK, width=lw)
        d.line((hx - w * .3, hy + s * .03, hx - w * .3, hy), fill=INK, width=lw); d.line((hx + w * .3, hy + s * .03, hx + w * .3, hy), fill=INK, width=lw); d.line((hx - w * .3, hy, hx + w * .3, hy), fill=INK, width=lw)
    elif v == "pot":
        w = s * .05; d.rectangle((hx - w, hy - w * 2, hx + w, hy + w * .2), fill=(200, 50, 40), outline=INK, width=lw)
        d.rectangle((hx - w * 1.1, hy - w * 2.4, hx + w * 1.1, hy - w * 2), fill=(240, 220, 120), outline=INK, width=lw)
    elif v == "snoep":
        w = s * .07; d.rectangle((hx - w, hy - w * .5, hx + w, hy + w * .2), fill=(140, 60, 160), outline=INK, width=lw)
        d.text((hx, hy - w * .15), "~", font=FB(w), fill=GEEL, anchor="mm")
    elif v == "portemonnee":
        w = s * .08; d.rounded_rectangle((hx - w * .3, hy - w * .8, hx + w * 1.0, hy + w * .1), radius=int(w * .2), fill=(110, 70, 40), outline=INK, width=lw)
        d.rectangle((hx - w * .1, hy - w * 1.0, hx + w * .7, hy - w * .7), fill=(30, 60, 120), outline=INK)
    elif v == "envelop":
        w = s * .08; d.rectangle((hx - w * .3, hy - w, hx + w, hy), fill=(250, 230, 200), outline=INK, width=lw)
        d.line((hx - w * .3, hy - w, hx + w * .35, hy - w * .4, hx + w, hy - w), fill=INK, width=lw)
    elif v == "laptop":
        w = s * .1; d.rectangle((hx - w, hy - w * .1, hx + w, hy + w * .05), fill=(160, 160, 170), outline=INK, width=lw)
        d.rectangle((hx - w * .9, hy - w * .9, hx + w * .9, hy - w * .1), fill=(50, 60, 80), outline=INK, width=lw)
        for q in range(4): d.rectangle((hx - w * .6 + q * w * .32, hy - w * .25 - (q + 1) * w * .12, hx - w * .4 + q * w * .32, hy - w * .25), fill=GROEN)
    elif v == "broodje":
        w = s * .07; d.ellipse((hx - w, hy - w * .5, hx + w, hy + w * .25), fill=(226, 180, 110), outline=INK, width=lw)
        d.line((hx - w * .9, hy - w * .1, hx + w * .9, hy - w * .1), fill=(90, 170, 60), width=lw * 2)
    elif v == "mandje":
        w = s * .1; d.polygon([(hx - w, hy + s * .02), (hx + w, hy + s * .02), (hx + w * .8, hy + s * .16), (hx - w * .8, hy + s * .16)], fill=(220, 50, 50), outline=INK, width=lw)
        d.arc((hx - w * .6, hy - s * .04, hx + w * .6, hy + s * .1), 180, 360, fill=INK, width=lw)
    elif v == "etiket":
        w = s * .1; d.rectangle((hx - w * .2, hy - w * .7, hx + w * 1.2, hy + w * .1), fill=WIT, outline=INK, width=lw)
        d.text((hx + w * .5, hy - w * .4), "$/oz", font=FB(w * .45), fill=ROOD, anchor="mm")


def kar(d, hx, hy, gy, s, kijk, n, t=0.0, nieuw=None):
    """winkelwagen: handvat in de hand (hx,hy), wieltjes op de grond gy; n spullen erin"""
    lw = max(3, int(s * .012)); L = s * .5; x0 = hx + kijk * s * .04; x1 = x0 + kijk * L
    top = hy + s * .02; bod = gy - s * .14
    xa, xb = min(x0, x1), max(x0, x1)
    g = random.Random(7)
    kleuren = [(220, 60, 60), (250, 190, 50), (60, 140, 220), (90, 180, 90), (240, 130, 40), (170, 90, 170), (250, 250, 240)]
    vak = (xb - xa) / 5.0
    for q in range(n):
        if nieuw is not None and q >= n - nieuw[0] and t < nieuw[1][q - (n - nieuw[0])]: continue
        kx = xa + vak * (q % 5) + vak * .5; ky = top + (bod - top) * .5 - (q // 5) * s * .06 - s * .02
        kw, kh = vak * g.uniform(.7, .95), s * g.uniform(.07, .12)
        d.rectangle((kx - kw / 2, ky - kh, kx + kw / 2, ky + s * .02), fill=kleuren[q % len(kleuren)], outline=INK, width=max(2, lw - 1))
    d.line((hx, hy, x0, top), fill=(110, 110, 120), width=lw)
    d.polygon([(xa, top), (xb, top), (xb - (xb - xa) * .08, bod), (xa + (xb - xa) * .1, bod)], outline=(90, 94, 104), width=lw)
    for q in range(1, 6):
        xx = xa + (xb - xa) * q / 6; d.line((xx, top, xx - (xx - xa) * .05 + (xb - xx) * .03, bod), fill=(150, 154, 164), width=max(1, lw // 2))
    d.line((xa + (xb - xa) * .1, bod, xa + (xb - xa) * .1, gy - s * .04), fill=(90, 94, 104), width=lw)
    d.line((xb - (xb - xa) * .08, bod, xb - (xb - xa) * .08, gy - s * .04), fill=(90, 94, 104), width=lw)
    for xx in (xa + (xb - xa) * .1, xb - (xb - xa) * .08):
        r = s * .025; d.ellipse((xx - r, gy - r * 2, xx + r, gy), fill=(40, 40, 46))
    return (xa, top - s * .25, xb, gy)


# ---------------- iconen (borden, plattegrond) ----------------
def icoon(d, naam, x, y, r):
    lw = max(2, int(r * .08))
    if naam == "brood": d.rounded_rectangle((x - r, y - r * .6, x + r, y + r * .5), radius=int(r * .4), fill=(200, 140, 70), outline=INK, width=lw)
    elif naam == "ei":
        for q in (-1, 1): d.ellipse((x + q * r * .5 - r * .4, y - r * .6, x + q * r * .5 + r * .4, y + r * .5), fill=(250, 246, 236), outline=INK, width=lw)
    elif naam == "melk":
        d.rectangle((x - r * .5, y - r * .6, x + r * .5, y + r * .8), fill=WIT, outline=INK, width=lw); d.polygon([(x - r * .5, y - r * .6), (x, y - r * 1.1), (x + r * .5, y - r * .6)], fill=(120, 170, 230), outline=INK)
    elif naam == "wcrol": d.rectangle((x - r * .6, y - r * .8, x + r * .6, y + r * .8), fill=WIT, outline=INK, width=lw); d.ellipse((x - r * .25, y - r * .95, x + r * .25, y - r * .65), fill=(200, 190, 170), outline=INK)
    elif naam == "kalkoen": d.ellipse((x - r, y - r * .6, x + r, y + r * .6), fill=(200, 120, 50), outline=INK, width=lw)
    elif naam == "aardappel": [d.ellipse((x + q * r * .5 - r * .45, y - r * .35 + (q % 2) * r * .3, x + q * r * .5 + r * .45, y + r * .3 + (q % 2) * r * .3), fill=(190, 150, 90), outline=INK, width=lw) for q in (-1, 0, 1)]
    elif naam == "jus": d.rectangle((x - r * .5, y - r * .5, x + r * .5, y + r * .8), fill=(120, 70, 30), outline=INK, width=lw); d.rectangle((x - r * .55, y - r * .8, x + r * .55, y - r * .5), fill=(240, 200, 60), outline=INK)
    elif naam == "wijn": d.rectangle((x - r * .3, y - r * .2, x + r * .3, y + r), fill=(110, 20, 40), outline=INK, width=lw); d.rectangle((x - r * .12, y - r, x + r * .12, y - r * .2), fill=(110, 20, 40), outline=INK)
    elif naam == "taart": d.chord((x - r, y - r * .7, x + r, y + r * .7), 180, 360, fill=(220, 150, 60), outline=INK, width=lw); d.rectangle((x - r, y, x + r, y + r * .3), fill=(200, 120, 50), outline=INK)
    elif naam == "kaars": d.rectangle((x - r * .25, y - r * .5, x + r * .25, y + r), fill=(240, 60, 60), outline=INK, width=lw); d.ellipse((x - r * .15, y - r * .9, x + r * .15, y - r * .5), fill=GEEL)
    elif naam == "servet": d.polygon([(x - r, y + r * .6), (x + r, y + r * .6), (x, y - r * .8)], fill=(250, 250, 250), outline=INK)
    elif naam == "schaal": d.rounded_rectangle((x - r, y - r * .3, x + r, y + r * .5), radius=int(r * .2), fill=(70, 120, 200), outline=INK, width=lw)
    elif naam == "deur": d.rectangle((x - r * .6, y - r, x + r * .6, y + r), fill=(150, 200, 240), outline=INK, width=lw); d.line((x, y - r, x, y + r), fill=INK, width=lw)
    elif naam == "haak": d.arc((x - r * .5, y - r * .2, x + r * .5, y + r * .8), 0, 180, fill=(120, 120, 130), width=lw * 2); d.line((x + r * .5, y + r * .3, x + r * .5, y - r), fill=(120, 120, 130), width=lw * 2)
    elif naam == "noot":
        d.ellipse((x - r * .6, y + r * .2, x, y + r * .7), fill=INK); d.line((x, y + r * .45, x, y - r * .8), fill=INK, width=lw); d.line((x, y - r * .8, x + r * .5, y - r * .4), fill=INK, width=lw)
    elif naam == "doolhof":
        for q in range(3): d.line((x - r, y - r * .6 + q * r * .6, x + r * (.4 if q % 2 else 1), y - r * .6 + q * r * .6), fill=INK, width=lw)
    elif naam == "schap":
        d.rectangle((x - r, y - r, x + r, y + r), outline=INK, width=lw)
        for q in range(3): d.rectangle((x - r * .8 + q * r * .55, y - r * .6, x - r * .4 + q * r * .55, y - r * .1), fill=((220, 60, 60), (60, 140, 220), (250, 190, 50))[q])
        d.text((x, y + r * .5), "$", font=FB(r * .7), fill=GROEN, anchor="mm")
    elif naam == "stapel":
        for q in range(3):
            for p in range(3 - q): d.rectangle((x - r + p * r * .66 + q * r * .33, y + r * .6 - (q + 1) * r * .5, x - r * .4 + p * r * .66 + q * r * .33, y + r * .6 - q * r * .5), fill=(220, 60, 60), outline=INK)
    elif naam == "pak":
        d.rectangle((x - r * .7, y - r, x + r * .7, y + r), fill=(250, 150, 40), outline=INK, width=lw); d.line((x - r * .9, y - r * .2, x - r * .4, y - r * .2), fill=ROOD, width=lw); d.line((x + r * .9, y - r * .2, x + r * .4, y - r * .2), fill=ROOD, width=lw)
    elif naam == "kaart": d.rounded_rectangle((x - r, y - r * .6, x + r, y + r * .6), radius=int(r * .15), fill=(30, 60, 120), outline=INK, width=lw); d.rectangle((x - r * .9, y - r * .35, x + r * .9, y - r * .15), fill=(240, 200, 70))
    elif naam == "kassa": d.rectangle((x - r, y - r * .2, x + r, y + r * .8), fill=(160, 166, 180), outline=INK, width=lw); d.rectangle((x - r * .5, y - r, x + r * .5, y - r * .2), fill=(60, 70, 90), outline=INK, width=lw)
    elif naam == "huis": d.rectangle((x - r * .7, y - r * .1, x + r * .7, y + r * .8), fill=(250, 240, 220), outline=INK, width=lw); d.polygon([(x - r * .9, y - r * .1), (x, y - r * .9), (x + r * .9, y - r * .1)], fill=(200, 70, 50), outline=INK)
    elif naam == "lotion": d.rounded_rectangle((x - r * .45, y - r * .6, x + r * .45, y + r), radius=int(r * .2), fill=(240, 240, 255), outline=INK, width=lw); d.rectangle((x - r * .15, y - r, x + r * .15, y - r * .6), fill=(120, 170, 230), outline=INK)
    elif naam == "vitamine": d.rectangle((x - r * .5, y - r * .5, x + r * .5, y + r), fill=(250, 180, 60), outline=INK, width=lw); d.rectangle((x - r * .55, y - r * .8, x + r * .55, y - r * .5), fill=WIT, outline=INK)
    elif naam == "watten":
        for q in range(3): d.ellipse((x - r + q * r * .6, y - r * .3 - (q % 2) * r * .3, x - r * .3 + q * r * .6, y + r * .4 - (q % 2) * r * .3), fill=WIT, outline=INK, width=lw)
    elif naam == "hotdog": d.ellipse((x - r, y - r * .35, x + r, y + r * .35), fill=(226, 170, 96), outline=INK, width=lw); d.ellipse((x - r * 1.1, y - r * .25, x + r * 1.1, y + r * .05), fill=(178, 70, 52), outline=INK, width=lw)
    elif naam == "ijs": d.polygon([(x - r * .5, y - r * .1), (x + r * .5, y - r * .1), (x, y + r)], fill=(220, 170, 100), outline=INK); d.ellipse((x - r * .55, y - r * .9, x + r * .55, y + r * .1), fill=(250, 200, 220), outline=INK, width=lw)
    elif naam == "pasta": d.rectangle((x - r * .45, y - r, x + r * .45, y + r), fill=(250, 220, 120), outline=INK, width=lw); [d.line((x - r * .3 + q * r * .2, y - r * .8, x - r * .3 + q * r * .2, y + r * .8), fill=(200, 160, 60), width=lw) for q in range(4)]
    elif naam == "persoon": d.ellipse((x - r * .35, y - r, x + r * .35, y - r * .3), fill=(250, 248, 242), outline=INK, width=lw); d.chord((x - r * .7, y - r * .2, x + r * .7, y + r * 1.0), 180, 360, fill=BLAUW, outline=INK, width=lw)
    elif naam == "snoep": d.rectangle((x - r, y - r * .4, x + r, y + r * .4), fill=(140, 60, 160), outline=INK, width=lw)
    elif naam == "munt": d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 196, 60), outline=INK, width=lw); d.text((x, y), "$", font=FB(r * 1.2), fill=(150, 100, 20), anchor="mm")
    elif naam == "data":
        for q in range(4): d.rectangle((x - r + q * r * .5, y + r * .6 - (q + 1) * r * .35, x - r * .7 + q * r * .5, y + r * .6), fill=GROEN)
    elif naam == "bord": d.rectangle((x - r, y - r * .7, x + r, y + r * .5), fill=(250, 210, 60), outline=INK, width=lw); d.text((x, y - r * .1), "DEAL", font=FB(r * .5), fill=ROOD, anchor="mm")


# ---------------- borden: inhoud per scène (flat canvas bw x bh, t, nr van de zin) ----------------
def T_(nr, stuk=None): return woord(nr, stuk)


def regel(d, bw, y, tekst, n, kl=INK, font=None):
    f = font or FB(n)
    while d.textlength(tekst, font=f) > bw * .92 and n > 10: n *= .92; f = FB(n) if font is None else FI(n)
    d.text((bw / 2, y), tekst, font=f, fill=kl, anchor="mm")


def zichtbaar(t, t0): return t >= t0


def staaf(d, x, basis, bw_, hoogte, kl, label, waarde, f1, f2):
    d.rectangle((x - bw_ / 2, basis - hoogte, x + bw_ / 2, basis), fill=kl, outline=INK, width=4)
    d.text((x, basis - hoogte - f1 * .7), waarde, font=FB(f1), fill=INK, anchor="mm")
    d.text((x, basis + f2 * .8), label, font=FB(f2), fill=INK, anchor="mm")


def inhoud(cu, d, bw, bh, t, nr):
    m = min(bh / 200, bw / 600)
    if cu == "k03-bonnetje":
        if t >= T_(4, "seventy"):
            regel(d, bw, bh * .3, "76%", 150 * m, ROOD, FI(150 * m))
            regel(d, bw, bh * .62, "decided IN the store", 40 * m)
            if t >= T_(4, "not"): regel(d, bw, bh * .82, "not at home", 34 * m, (90, 90, 100))
        else: regel(d, bw, bh * .45, "POPAI, 2012", 46 * m)
    elif cu == "k04-kerst":
        if t >= T_(7, "trillion") - .3: regel(d, bw, bh * .42, "$1 TRILLION+", 110 * m, GROEN, FI(110 * m)); regel(d, bw, bh * .78, "holiday spending", 38 * m)
        else: regel(d, bw, bh * .5, "HOLIDAY SEASON", 60 * m, ROOD)
    elif cu == "h1-munten":
        regel(d, bw, bh * .16, "FROM EVERY $1 YOU SPEND", 40 * m)
        icoon(d, "munt", bw * .3, bh * .55, 90 * m); d.text((bw * .3, bh * .85), "$1.00", font=FB(40 * m), fill=INK, anchor="mm")
        if t >= T_(13, "two"):
            d.text((bw * .5, bh * .55), "→", font=FB(80 * m), fill=INK, anchor="mm")
            icoon(d, "munt", bw * .7, bh * .55, 30 * m); d.text((bw * .7, bh * .85), "2¢ profit", font=FB(40 * m), fill=ROOD, anchor="mm")
    elif cu == "h1-vergelijk":
        basis = bh * .82; regel(d, bw, bh * .1, "PROFIT FROM EVERY $1", 38 * m)
        if t >= T_(15, "Microsoft") - .2: staaf(d, bw * .3, basis, bw * .2, bh * .42 * tussen((t - T_(15, "Microsoft")) / .6), BLAUW, "MICROSOFT", "30¢+", 40 * m, 30 * m)
        if t >= T_(16) - .1: staaf(d, bw * .7, basis, bw * .2, bh * .04, ROOD, "SUPERMARKET", "2¢", 40 * m, 30 * m)
        if nr >= 19: d.text((bw * .7, bh * .42), "→ MORE ITEMS", font=FB(44 * m), fill=GROEN, anchor="mm")
    elif cu == "h1-kar":
        if nr >= 22 and t >= T_(22, "Multiply") - .2:
            regel(d, bw, bh * .35, "2¢ × MILLIONS", 64 * m, INK)
            if t >= T_(22, "billions") - .3: regel(d, bw, bh * .72, "= $ BILLIONS", 64 * m, GROEN)
        else: regel(d, bw, bh * .5, "+1 SNACK  +1 BOTTLE", 52 * m, BLAUW)
    elif cu == "h2-onderzoeker":
        if t >= T_(30, "decompression") - .2: regel(d, bw, bh * .5, "DECOMPRESSION ZONE", 58 * m, BLAUW)
        else: regel(d, bw, bh * .5, "FIRST FEW STEPS", 56 * m, INK)
    elif cu == "h2b-lokker":
        if t >= T_(41, "loss") - .2: regel(d, bw, bh * .5, "LOSS LEADERS", 70 * m, ROOD)
        else: regel(d, bw, bh * .5, "THE BAIT", 74 * m, ROOD)
    elif cu == "h2b-kip":
        if nr >= 44: regel(d, bw, bh * .38, "-$30-40 MILLION", 62 * m, ROOD); regel(d, bw, bh * .75, "profit a year", 38 * m)
        elif t >= T_(43, "four") - .2: regel(d, bw, bh * .38, "$4.99", 96 * m, ROOD, FI(96 * m)); regel(d, bw, bh * .78, "since 2009", 40 * m)
        else: regel(d, bw, bh * .5, "ROTISSERIE CHICKEN", 46 * m)
    elif cu == "h2b-kalkoen":
        regel(d, bw, bh * .5, "LOSS LEADER" if t >= T_(47, "loss") - .2 else "THE BIG MEAL", 66 * m, ROOD)
    elif cu == "h2b-pakket":
        regel(d, bw, bh * .14, "MEAL FOR 10", 44 * m); icoon(d, "kalkoen", bw * .2, bh * .5, 50 * m)
        d.text((bw * .2, bh * .78), "16 lb", font=FB(34 * m), fill=INK, anchor="mm")
        if t >= T_(48, "thirty") - .2: d.text((bw * .62, bh * .46), "$39", font=FI(130 * m), fill=GROEN, anchor="mm")
        if nr >= 49:
            d.text((bw * .62, bh * .82), "2 years earlier: $47", font=FB(42 * m), fill=(120, 120, 130), anchor="mm")
            if t >= T_(49, "forty") - .2: d.line((bw * .44, bh * .82, bw * .8, bh * .82), fill=ROOD, width=int(6 * m))
    elif cu == "h2b-waarom":
        regel(d, bw, bh * .35, "2¢ PROFIT", 70 * m, ROOD); regel(d, bw, bh * .72, "...and it gives money away?", 40 * m)
    elif cu == "h2b-rekensom":
        regel(d, bw, bh * .12, "ONE SHOPPING TRIP", 38 * m)
        d.text((bw * .27, bh * .45), "BAIT", font=FB(44 * m), fill=INK, anchor="mm"); d.text((bw * .27, bh * .7), "-$", font=FI(100 * m), fill=ROOD, anchor="mm")
        if t >= T_(55) - .1:
            d.text((bw * .73, bh * .45), "EVERYTHING ELSE", font=FB(36 * m), fill=INK, anchor="mm")
            d.text((bw * .73, bh * .7), "+$$$", font=FI(100 * m), fill=GROEN, anchor="mm")
    elif cu == "h2b-trage-voet":
        regel(d, bw, bh * .2, "WALKING SPEED", 44 * m)
        hoek = 200 + 120 * (1 - tussen((t - T_(57)) / max(1, ZIN[NR[59]][2] - T_(57))))
        cx, cy, r = bw / 2, bh * .85, bh * .5
        d.arc((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=INK, width=int(6 * m))
        d.arc((cx - r, cy - r, cx + r, cy + r), 180, 230, fill=GROEN, width=int(14 * m)); d.arc((cx - r, cy - r, cx + r, cy + r), 310, 360, fill=ROOD, width=int(14 * m))
        d.line((cx, cy, cx + math.cos(math.radians(hoek)) * r * .9, cy + math.sin(math.radians(hoek)) * r * .9), fill=INK, width=int(8 * m))
        d.text((cx - r * .8, cy - r * .1), "slow", font=FB(28 * m), fill=INK, anchor="mm"); d.text((cx + r * .8, cy - r * .1), "fast", font=FB(28 * m), fill=INK, anchor="mm")
    elif cu == "h3-milliman":
        if nr >= 64 or (nr == 63 and t >= T_(63, "experiment")):
            woordt = [("FAST MUSIC", T_(65, "fast")), ("SLOW MUSIC", T_(65, "slow")), ("NO MUSIC", T_(65, "no"))]
            tekst = "MUSIC TEST" if t < woordt[0][1] - .2 else [w for w, a in woordt if t >= a - .2][-1]
            regel(d, bw, bh * .5, tekst, 66 * m, BLAUW)
        else: regel(d, bw, bh * .5, "1982", 90 * m, INK, FI(90 * m))
    elif cu == "h3-voeten":
        basis = bh * .82
        if nr == 66: regel(d, bw, bh * .5, "SLOW MUSIC = SLOW FEET", 52 * m, BLAUW)
        else:
            regel(d, bw, bh * .12, "STORE SALES", 40 * m)
            u = tussen((t - T_(67, "sold")) / .8)
            staaf(d, bw * .3, basis, bw * .2, bh * .16, (160, 160, 170), "fast music", "", 30 * m, 28 * m)
            staaf(d, bw * .7, basis, bw * .2, bh * (.16 + .14 * u), GROEN, "slow music", "MORE" if u > .5 else "", 34 * m, 28 * m)
    elif cu == "h4-gruen":
        regel(d, bw, bh * .3, "VICTOR GRUEN", 56 * m); regel(d, bw, bh * .55, "architect", 36 * m, (90, 90, 100))
        if nr >= 81: regel(d, bw, bh * .75, "Vienna → America", 40 * m, BLAUW)
        if nr >= 82: d.rectangle((0, 0, bw, bh), fill=WIT); regel(d, bw, bh * .35, "1950s", 70 * m, INK, FI(70 * m)); regel(d, bw, bh * .7, "one of the first indoor malls", 36 * m)
    elif cu == "h4-effect":
        if t >= T_(90, "Gruen") - .2: regel(d, bw, bh * .5, "THE GRUEN TRANSFER", 60 * m, ROOD)
        else: regel(d, bw, bh * .5, "PLAN?  ...BROWSING", 56 * m, BLAUW)
    elif cu == "h4-spijt":
        if nr >= 93: regel(d, bw, bh * .4, "LONDON, 1978", 70 * m, INK); regel(d, bw, bh * .72, "\"bastardized\"", 54 * m, ROOD)
        else: regel(d, bw, bh * .5, "VICTOR GRUEN", 70 * m, INK)
    elif cu == "h5-huur":
        regel(d, bw, bh * .4, "SHELF SPACE FOR RENT", 54 * m, INK)
        if t >= T_(102, "slotting") - .2: regel(d, bw, bh * .72, "= SLOTTING FEES", 54 * m, ROOD)
    elif cu == "h5-ftc":
        regel(d, bw, bh * .13, "FTC STUDY, 2003", 42 * m)
        if nr >= 104:
            for q, (nm, wd) in enumerate((("brood", "bread"), ("hotdog", "hot"), ("ijs", "ice"), ("pasta", "pasta"))):
                if t >= T_(104, wd) - .2: icoon(d, nm, bw * (.17 + q * .22), bh * .5, 44 * m)
            regel(d, bw, bh * .85, "5 product types", 34 * m, (90, 90, 100))
    elif cu == "h5-bedrag":
        regel(d, bw, bh * .14, "FEE FOR 1 NEW PRODUCT", 38 * m)
        if t >= T_(105, "two") - .2: regel(d, bw, bh * .42, "$2,000 - $22,000", 66 * m, ROOD, FI(66 * m))
        if nr >= 106:
            for q, wd in enumerate(("One", "chain", "city")):
                if t >= T_(106, wd) - .1 if q else t >= T_(106) - .1:
                    d.text((bw * (.18 + q * .32), bh * .76), ("1 PRODUCT", "1 CHAIN", "1 CITY")[q], font=FB(26 * m), fill=INK, anchor="mm")
    elif cu == "h5-groot":
        g = random.Random(3); n = int(60 * tussen((t - T_(107)) / 2.5))
        regel(d, bw, bh * .12, "× EVERY CITY", 44 * m)
        for q in range(n):
            x, y = bw * g.uniform(.08, .92), bh * g.uniform(.3, .92); d.ellipse((x - 9 * m, y - 9 * m, x + 9 * m, y + 9 * m), fill=ROOD)
        if nr >= 108: d.rectangle((bw * .12, bh * .45, bw * .88, bh * .78), fill=WIT, outline=INK, width=int(4 * m)); regel(d, bw, bh * .6, "= A FORTUNE", 70 * m, GROEN)
    elif cu == "h6-eindschap":
        regel(d, bw, bh * .5, "END CAP" if t >= T_(118, "End") - .2 else ("DEAL!" if nr >= 119 else "END OF THE AISLE"), 70 * m, ROOD)
    elif cu == "h6-geen-korting":
        regel(d, bw, bh * .3, "END CAP: $3.49", 50 * m, ROOD)
        if nr >= 122: regel(d, bw, bh * .72, "NORMAL: $3.49", 50 * m, INK)
    elif cu == "h6-popai":
        regel(d, bw, bh * .15, "BRAND PURCHASES", 38 * m)
        for q in range(6):
            icoon(d, "persoon", bw * (.12 + q * .152), bh * .55, 40 * m)
        if t >= T_(124, "one") - .2: d.ellipse((bw * .12 - 50 * m, bh * .55 - 60 * m, bw * .12 + 50 * m, bh * .55 + 60 * m), outline=ROOD, width=int(7 * m))
        if t >= T_(124, "display") - .2: regel(d, bw, bh * .88, "~1 in 6 with a display", 38 * m, ROOD)
    elif cu == "h6-gatorade":
        regel(d, bw, bh * .5, "28 OZ" if t >= T_(131) - .1 else ("32 OZ" if t >= T_(129, "thirty") - .2 else "SPORTS DRINK"), 80 * m, ROOD if nr >= 131 else INK)
    elif cu == "h6-kleiner": pass
    elif cu == "h7-pas":
        regel(d, bw, bh * .5, "TRADE" if t >= T_(145, "trade") - .2 else ("GIFT?" if nr >= 145 else "DISCOUNT"), 90 * m, ROOD if nr >= 145 else GROEN, FI(90 * m))
    elif cu == "h7-ruil":
        regel(d, bw, bh * .15, "YOU GET  vs  STORE GETS", 34 * m)
        d.text((bw * .25, bh * .5), "a few ¢", font=FB(48 * m), fill=GROEN, anchor="mm")
        if nr >= 147: d.text((bw * .72, bh * .5), "EVERYTHING", font=FB(40 * m), fill=ROOD, anchor="mm")
        if nr >= 148: d.text((bw * .72, bh * .72), "you buy, for years", font=FB(30 * m), fill=INK, anchor="mm")
    elif cu == "h7-target":
        regel(d, bw, bh * .35, "NEW YORK TIMES, 2012", 44 * m); regel(d, bw, bh * .65, "Target's shopping data", 38 * m, ROOD)
        if nr >= 150: d.rectangle((0, 0, bw, bh), fill=WIT); regel(d, bw, bh * .35, "A MODEL", 70 * m, BLAUW); regel(d, bw, bh * .68, "statistician Andrew Pole", 36 * m)
    elif cu == "h7-producten":
        regel(d, bw, bh * .12, "~25 PRODUCTS", 40 * m)
        for q, (nm, wd) in enumerate((("lotion", "lotion"), ("vitamine", "vitamins"), ("watten", "cotton"))):
            if t >= T_(151, wd) - .2: icoon(d, nm, bw * (.22 + q * .28), bh * .45, 50 * m)
        if nr >= 152:
            u = tussen((t - T_(152, "score") + .3) / 1.0); regel(d, bw, bh * .76, "PREGNANCY SCORE", 38 * m, ROOD)
            d.rectangle((bw * .1, bh * .86, bw * .9, bh * .94), outline=INK, width=int(4 * m)); d.rectangle((bw * .1, bh * .86, bw * (.1 + .8 * u * .87), bh * .94), fill=ROOD)
    elif cu == "h7-kroger":
        regel(d, bw, bh * .3, "KROGER", 70 * m, BLAUW)
        if t >= T_(160, "eighty") - .2: regel(d, bw, bh * .65, "84.51°", 80 * m, INK, FI(80 * m))
        elif nr >= 159: regel(d, bw, bh * .65, "own data company", 40 * m)
    elif cu == "h7-huishoudens":
        regel(d, bw, bh * .35, "62,000,000+", 80 * m, ROOD, FI(80 * m)); regel(d, bw, bh * .75, "US households", 44 * m)
    elif cu == "h7-onthulling":
        regel(d, bw, bh * .3, "YOUR SHOPPING DATA", 52 * m, INK)
        if nr >= 163: regel(d, bw, bh * .65, "→ ADS & OFFERS", 56 * m, ROOD)
    elif cu == "h7-product":
        if nr >= 169:
            regel(d, bw, bh * .3, "BRANDS PAY TWICE", 48 * m, ROOD)
            regel(d, bw, bh * .7, "1. THE SHELF" + ("   2. YOU" if nr >= 170 else ""), 42 * m, INK)
        elif nr >= 167: regel(d, bw, bh * .5, "2¢ + YOUR DATA", 62 * m, ROOD)
        else: regel(d, bw, bh * .5, "2¢", 90 * m, ROOD, FI(90 * m))
    elif cu == "h8-meer":
        regel(d, bw, bh * .4, "57%", 120 * m, ROOD, FI(120 * m)); regel(d, bw, bh * .8, "spent more than planned", 38 * m)
    elif cu == "h8-geen-schurk":
        if nr >= 190: regel(d, bw, bh * .5, "THIN PROFITS: 2¢", 58 * m, INK)
        elif nr >= 189: regel(d, bw, bh * .5, "NOT ILLEGAL", 74 * m, GROEN)
        else: regel(d, bw, bh * .5, "THE FAIR PART", 64 * m, INK)
    elif cu == "h8-vraag":
        regel(d, bw, bh * .12, "WHICH TRICK GOT YOU?", 40 * m)
        for q, (nm, tk, wd) in enumerate((("noot", "MUSIC", "music"), ("stapel", "END CAP", "end"), ("pak", "SHRINKING", "shrinking"), ("kaart", "THE CARD", "card"))):
            x, y = bw * (.27 + (q % 2) * .46), bh * (.38 + (q // 2) * .36)
            if nr < 209 or t >= T_(209, wd) - .2:
                icoon(d, nm, x - bw * .17, y, 30 * m); d.text((x - bw * .1, y), tk, font=FB(30 * m), fill=INK, anchor="lm")


# ---------------- extra's in het decor ----------------
NOOT = [(random.Random(q).uniform(-1, 1), random.Random(q + 50).uniform(0, 1)) for q in range(9)]


def noten(img, d, t, bron, mineur=False, traag=1.0):
    bx, by = bron
    for q, (dx, f) in enumerate(NOOT):
        u = ((t * .12 * traag) + f) % 1
        x = bx + dx * 300 * u + math.sin(t * 1.3 + q) * 30; y = by + u * 520
        a = 1 - u
        kl = (60, 80, 150) if mineur else INK
        r = 46
        d.ellipse((x - r * .6, y + r * .2, x, y + r * .7), fill=kl); d.line((x, y + r * .45, x, y - r * .8), fill=kl, width=7); d.line((x, y - r * .8, x + r * .5, y - r * .4), fill=kl, width=7)


def bord_rect(plek, decor, gy):
    """wereldrechthoek van het bord (x0,y0,x1,y1)"""
    if plek[0] == "ezel": x = plek[1]; return (x - 270, gy - 640, x + 270, gy - 250)
    if plek[0] == "hang": x = plek[1]; return (x - 330, 130, x + 330, 330)
    if plek[0] == "scherm": return {"kantoor-fabrikant": (676, 208, 1284, 522), "londen-zaal": (520, 75, 1430, 365)}[decor]
    return None


def teken_bord(img, plek, rect, cu, t, nr, w2s, zoom):
    x0, y0, x1, y1 = rect; bw, bh = int((x1 - x0) * 2), int((y1 - y0) * 2)
    flat = Image.new("RGBA", (bw, bh), (255, 255, 255, 0) if plek[0] == "scherm" else (252, 252, 248, 255))
    d = ImageDraw.Draw(flat)
    if plek[0] == "scherm": d.rectangle((0, 0, bw, bh), fill=(250, 250, 252, 255))
    inhoud(cu, d, bw, bh, t, nr)
    sx0, sy0 = w2s(x0, y0); sx1, sy1 = w2s(x1, y1)
    dd = ImageDraw.Draw(img)
    if plek[0] == "ezel":
        lw = max(4, int(8 * zoom)); bx0, by1 = w2s(x0 + 60, y1); bx1, _ = w2s(x1 - 60, y1); _, gys = w2s(0, y1 + 250)
        dd.line((bx0, by1, bx0 - 30 * zoom, gys), fill=(120, 84, 50), width=lw); dd.line((bx1, by1, bx1 + 30 * zoom, gys), fill=(120, 84, 50), width=lw)
    if plek[0] == "hang":
        for xx in (x0 + 80, x1 - 80):
            a, b = w2s(xx, 0); c, e = w2s(xx, y0); dd.line((a, b, c, e), fill=(80, 80, 90), width=max(2, int(4 * zoom)))
    im = flat.resize((max(2, int(sx1 - sx0)), max(2, int(sy1 - sy0))), Image.LANCZOS)
    rand = Image.new("RGBA", (im.width + 16, im.height + 16), INK + (255,)); img.alpha_composite(rand, (int(sx0) - 8, int(sy0) - 8))
    img.alpha_composite(im, (int(sx0), int(sy0)))
    if sx0 < 10 or sy0 < 10 or sx1 > W - 10 or sy1 > H - 10: C.fout(f"bord {cu} valt (deels) buiten beeld rond t={t:.1f}s")


ETIKET = [(112, 305, 478, 452), (815, 305, 1190, 452), (1452, 305, 1826, 452)]   # witte etiketten in 'prijskaartje'
TOPBORD = [(20, 20, 690, 230), (785, 20, 1370, 230), (1440, 20, 1900, 230)]


def prijskaart_beeld(cu, t, nr, z0):
    zoom = 1.04 + 0.03 * math.sin(t * .3); cw, ch = W / zoom, H / zoom; cx = (W - cw) * (.5 + .3 * math.sin(t * .2)); cy = (H - ch) * .3
    img = bg("prijskaartje").crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
    w2s = lambda x, y: ((x - cx) * zoom, (y - cy) * zoom)
    d = ImageDraw.Draw(img)

    def op(rect, regels):
        a, b = w2s(rect[0], rect[1]); c, e = w2s(rect[2], rect[3]); h = e - b
        for k, (tk, kl, f) in enumerate(regels): d.text(((a + c) / 2, b + h * (k + .5) / len(regels)), tk, font=FB(h * f), fill=kl, anchor="mm")
    if cu == "h6-prijs":
        if nr >= 134 or t >= T_(133, "price"):
            op(ETIKET[0], [("$1.59", ROOD, .42), ("32 oz", INK, .26)])
        if nr >= 134 and t >= T_(134, "later") - .2:
            op(ETIKET[1], [("$1.59", ROOD, .42), ("28 oz", INK, .26)])
            a, b = w2s(*ETIKET[1][:2]); c, e = w2s(*ETIKET[1][2:]); d.text(((a + c) / 2, e + 70), "same price, less drink", font=FB(46), fill=INK, anchor="mm")
        if nr == 132: op(ETIKET[0], [("NEW SHAPE", INK, .3)]); op(TOPBORD[1], [("easier to hold?", INK, .22)])
        if nr == 133 and t >= T_(133, "reporters"): op(TOPBORD[1], [("SAME PRICE?", INK, .3)])
    elif cu == "h6-naam":
        op(ETIKET[0], [("$1.59", ROOD, .42), ("32 oz", INK, .26)]); op(ETIKET[1], [("$1.59", ROOD, .42), ("28 oz", INK, .26)])
        if t >= T_(135, "twelve") - .2: op(ETIKET[2], [("-12%", ROOD, .55)])
        if nr >= 136 and t >= T_(136, "Shrinkflation") - .3: op(TOPBORD[0], [("SHRINKFLATION", INK, .26)])
    elif cu == "h6-tip":
        op(ETIKET[0], [("$1.59", ROOD, .42), ("5.7¢ / oz", INK, .22)]); op(ETIKET[1], [("$1.59", ROOD, .42), ("5.0¢ / oz", INK, .22)])
        if nr >= 138 and t >= T_(138, "ounce") - .4:
            a, b = w2s(*ETIKET[0][:2]); c, e = w2s(*ETIKET[0][2:]); mx, my = (a + c) / 2, b + (e - b) * .75
            d.ellipse((mx - 120, my - 70, mx + 120, my + 70), outline=ROOD, width=8)
            d.line((mx + 90, my + 50, mx + 190, my + 160), fill=ROOD, width=12)
        if nr >= 137: op(TOPBORD[2], [("PRICE PER OUNCE", INK, .2)] if nr >= 138 else [("SAME PRICE TAG", INK, .2)])
    return img


# ---------------- plattegrond van boven (doolhof) ----------------
ROUTE = [(960, 930), (960, 860), (300, 860), (300, 230), (960, 230), (1630, 230), (1630, 860), (1250, 930)]
RONDE = [(179, "deur", 0.02), (180, "haak", 0.12), (181, "noot", 0.27), (182, "doolhof", 0.4), (183, "schap", 0.52), (184, "stapel", 0.64), (185, "pak", 0.76), (186, "kaart", 0.86), (187, "kassa", 0.98)]


def pad_punt(u):
    seg = [math.dist(a, b) for a, b in zip(ROUTE, ROUTE[1:])]; L = sum(seg) * min(1, max(0, u))
    for (a, b), l in zip(zip(ROUTE, ROUTE[1:]), seg):
        if L <= l: f = L / l; return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), (1 if b[0] >= a[0] else -1)
        L -= l
    return ROUTE[-1], 1


def doolhof_beeld(cu, t, idx):
    s0 = ZIN[idx[0]][1]; s1 = ZIN[idx[-1]][2]
    zoom = 1.03 + 0.03 * math.sin(t * .25); cw, ch = W / zoom, H / zoom; cx = (W - cw) * .5; cy = (H - ch) * .5
    img = bg("doolhof").crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
    w2s = lambda x, y: ((x - cx) * zoom, (y - cy) * zoom)
    d = ImageDraw.Draw(img)
    if cu == "k05-plattegrond": u = tussen((t - s0) / (s1 - s0))
    elif cu == "h8-ronde":
        u = 0.0
        for nr, _, f in RONDE:
            if t >= woord(nr) - .2: u = f
        prev = [f for nr, _, f in RONDE if t >= woord(nr) - .2]
        u = (prev[-2] if len(prev) > 1 else 0) + ((prev[-1] if prev else 0) - (prev[-2] if len(prev) > 1 else 0)) * tussen((t - max([woord(nr) - .2 for nr, _, f in RONDE if t >= woord(nr) - .2] or [s0])) / 1.2)
    else:   # h4-doolhof: zigzag langs alle gangen
        u = tussen((t - woord(79)) / 5.0) if t >= woord(79) else 0.0
    pts = [w2s(*p) for p in ROUTE]
    # gestippelde rode route tot u
    n = 140
    for q in range(n):
        if q / n > u: break
        if q % 2 == 0:
            (a, _), (b, _) = pad_punt(q / n), pad_punt((q + 1) / n); d.line((*w2s(*a), *w2s(*b)), fill=ROOD, width=10)
    (px, py), kijk = pad_punt(u); sx, sy = w2s(px, py)
    if cu == "h4-doolhof":
        for nm, (wx, wy), wd in (("brood", (300, 230), "Bread"), ("ei", (1630, 230), "Eggs"), ("melk", (1630, 860), "Milk"), ("wcrol", (300, 860), "Toilet")):
            if t >= woord(77, wd) - .2:
                x, y = w2s(wx, wy); d.ellipse((x - 62, y - 62, x + 62, y + 62), fill=WIT, outline=INK, width=5); icoon(d, nm, x, y, 40)
    if cu == "h8-ronde":
        for nr, nm, f in RONDE:
            if t >= woord(nr) - .2:
                (wx, wy), _ = pad_punt(f); x, y = w2s(wx, wy - 0)
                y -= 95; nu = ZIN[NR[nr]][1] - .3 <= t <= ZIN[NR[nr]][2]
                r = 62 if nu else 50
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 240, 150) if nu else WIT, outline=ROOD if nu else INK, width=6); icoon(d, nm, x, y, r * .6)
    if cu == "k05-plattegrond":
        for nm, f in (("deur", 0.0), ("kassa", 1.0)):
            (wx, wy), _ = pad_punt(f); x, y = w2s(wx, wy); y -= 95; d.ellipse((x - 50, y - 50, x + 50, y + 50), fill=WIT, outline=INK, width=5); icoon(d, nm, x, y, 30)
        if ZIN[NR[9]][1] - .2 <= t:
            for q, (_, nm, f) in enumerate(RONDE[1:-1]):
                if t >= woord(9) + q * .45:
                    (wx, wy), _ = pad_punt(f); x, y = w2s(wx, wy); y -= 95; d.ellipse((x - 44, y - 44, x + 44, y + 44), fill=(255, 240, 150), outline=ROOD, width=5); icoon(d, nm, x, y, 26)
    s = 120 * zoom; C.staat("doolhof", px, py, "jij", t)
    loopt = 0 < u < 1 and (cu != "h4-doolhof" or t >= woord(79))
    L, R = armen("loop" if loopt else "rust", t, kijk)
    A.poppetje(img, sx, sy, s, t, A.boil(t), ROL["jij"][0], None, None, loop=((t * 1.6) % 1) if loopt else 0.0, armL=L, armR=R, kijk=kijk)
    d = ImageDraw.Draw(img); haar(d, sx, sy, s, ROL["jij"][1], kijk, False); gezicht(d, sx, sy, s, "blij", t, kijk)
    return img


# ---------------- scènes tekenen ----------------
def zin_op(t):
    k = 0
    for i, z in enumerate(ZIN):
        if z[1] - 0.25 <= t: k = i
        else: break
    return k


def speaker_beeld(cu, t, zi):
    zoom = 1.05 + .04 * math.sin(t * .22); cw, ch = W / zoom, H / zoom; cx = (W - cw) * (.5 + .25 * math.sin(t * .15)); cy = (H - ch) * .2
    img = bg("plafond-speaker").crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
    w2s = lambda x, y: ((x - cx) * zoom, (y - cy) * zoom)
    d = ImageDraw.Draw(img); mineur = cu == "h3-mineur"
    noten(img, d, t, w2s(915, 150), mineur, .6)
    # geluidsgolfjes uit de speaker
    sx, sy = w2s(915, 120)
    for q in range(3):
        r = 120 + ((t * 40 + q * 60) % 180); d.arc((sx - r, sy - r * .5, sx + r, sy + r * .5), 20, 160, fill=(150, 120, 90), width=4)
    nr = ZIN[zi][0]
    if nr == 62 or nr == 74:
        x, y = w2s(1450, 620); d.text((x, y), "?", font=FB(220), fill=ROOD, anchor="mm", stroke_width=6, stroke_fill=WIT)
    if mineur:
        v = Image.new("RGBA", img.size, (30, 50, 110, 60)); img.alpha_composite(v)
    return img


def scene_beeld(si, t):
    s0, cu, idx = SCENES[si]
    sc = CUE[cu]; decor = sc["decor"]
    zi = max(idx[0], min(idx[-1], zin_op(t))); pl = PLAN[zi]; zk = idx.index(zi); z0 = ZIN[zi][1] - 0.25; nr = ZIN[zi][0]
    if decor == "doolhof": return doolhof_beeld(cu, t, idx)
    if decor == "plafond-speaker": return speaker_beeld(cu, t, zi)
    if decor == "prijskaartje": return prijskaart_beeld(cu, t, nr, z0)
    cast = sc["cast"]; gy = GY.get(decor, 1015); rr = A.boil(t)
    pos = {rol: x0 for rol, x0 in cast}; spel = pl["spel"]
    heeft_kar = pl.get("kar") is not None
    stap = 70 if heeft_kar else 90
    loopt = False; richting = 1
    if spel in pos:
        basis = pos[spel]
        doel = lambda k: basis + (stap if k % 2 == 0 else -stap) * (1 if (k // 2) % 2 == 0 else -0.6)
        vorig = doel(zk - 1) if zk else basis; nu = doel(zk)
        duur = 1.0 if "traag" not in pl["x"] else 2.6
        u = tussen((t - z0) / duur); pos[spel] = vorig + (nu - vorig) * u
        loopt = 0 < (t - z0) < duur and abs(nu - vorig) > 5; richting = 1 if nu > vorig else -1
        if pl["hou"] == "loop": loopt = True
    if "traag2" in pl["x"]:   # langzaam lopen met trage muziek: beide figuren schuiven rustig
        for rol in pos: pos[rol] += -120 + 60 * ((t - s0) * .25 % 4)
    # wat moet heel in beeld (wereld)
    XBOX = []
    bord = sc.get("bord") if pl.get("bord") else None
    brect = bord_rect(bord, decor, gy) if bord else None
    if brect: XBOX += [(brect[0], brect[1]), (brect[2], brect[3])]
    # camera (middeleeuwen-methode met fit)
    fx = min(0.85, max(0.15, pos[spel] / W)) if spel in pos else 0.5
    zs = 1.04 + 0.05 * ((zk % 3) / 2)
    zoom = zs + 0.035 * tussen((t - z0) / max(2.0, ZIN[zi][2] - z0)) * (1 if zk % 2 == 0 else -1)
    cw, ch = W / zoom, H / zoom
    cx = (W - cw) * (0.5 + (fx - 0.5) * 0.7 + 0.08 * math.sin((t - s0) * 0.13)); cy = (H - ch) * 0.62
    bx0, by0, bx1, by1 = 1e9, 1e9, -1e9, -1e9
    for rol, _x in cast:
        sw = SCHAAL * ROL[rol][5]; wx = pos[rol]
        bx0, bx1 = min(bx0, wx - sw * .36), max(bx1, wx + sw * .36); by0, by1 = min(by0, gy - sw * 1.22), max(by1, gy + sw * .06)
        if rol == spel and heeft_kar:
            kj = richting if loopt else (1 if pos[spel] < W / 2 else -1)
            bx0, bx1 = min(bx0, wx + kj * sw * .62), max(bx1, wx + kj * sw * .62)
    for (ex_, ey_) in XBOX: bx0, bx1 = min(bx0, ex_), max(bx1, ex_); by0, by1 = min(by0, ey_), max(by1, ey_)
    if bx1 > bx0:
        mx, my = 40, 30; bw, bh = bx1 - bx0 + 2 * mx, by1 - by0 + 2 * my
        zmax = max(1.0, min(W / bw, H / bh))
        zoom = max(1.0, min(zoom, zmax)); zoom = max(zoom, min(1.06, zmax))
        zoom = min(zmax, zoom * (1 + 0.025 * math.sin((t - s0) * 0.33)))
        cw, ch = W / zoom, H / zoom; cx += 40 * math.sin((t - s0) * 0.23)
        cx = min(max(cx, bx1 + mx - cw), bx0 - mx); cy = min(max(cy, by1 + my - ch), by0 - my)
        cx = min(max(0, cx), W - cw); cy = min(max(0, cy), H - ch)
    img = bg(decor).crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
    w2s = lambda x, y: ((x - cx) * zoom, (y - cy) * zoom)
    d = ImageDraw.Draw(img); X = pl["x"]
    # ---- extra's achter de figuren ----
    if "haak" in X:   # vishaak met kip als lokaas zakt uit het plafond
        val = tussen((t - SCENES[si][0]) / 1.2); hx, hy = w2s(960 + math.sin(t * 2.2) * 20, -40 + 560 * val)
        a, _ = w2s(960, 0); d.line((a, 0, hx, hy), fill=INK, width=4)
        d.arc((hx - 26, hy - 10, hx + 26, hy + 50), 0, 180, fill=(120, 120, 130), width=8); d.line((hx + 26, hy + 20, hx + 26, hy - 8), fill=(120, 120, 130), width=8)
        voorwerp(d, "kip", hx, hy + 110, 700 * zoom, t, 1)
        if nr == 42 or nr == 40:
            kx, ky = w2s(1180, 560); d.text((kx, ky), "$0.99" if nr == 40 else "-$", font=FI(80 * zoom), fill=ROOD, anchor="mm", stroke_width=4, stroke_fill=WIT)
    if "glans" in X:
        g = random.Random(int(t * 3))
        for q in range(6):
            x, y = w2s(g.uniform(300, 1600), g.uniform(250, 600)); r = 14 + 10 * math.sin(t * 6 + q)
            d.line((x - r, y, x + r, y), fill=GEEL, width=5); d.line((x, y - r, x, y + r), fill=GEEL, width=5)
    if "noten" in X: noten(img, d, t, w2s(960, 60), False, .5)
    if "noten-mineur" in X: noten(img, d, t, w2s(960, 60), True, .5)
    if "munten" in X:
        for q in range(14):
            u = ((t * .5) + q / 14) % 1; x, y = w2s(200 + q * 120, -60 + u * 900); icoon(d, "munt", x, y, 24 * zoom)
    if "plein" in X:   # Gruens droom: bankje, boompje, mensen-iconen bij een fontein
        for q, nm in enumerate(("huis", "persoon", "persoon", "huis")):
            x, y = w2s(560 + q * 260, 560); icoon(d, nm, x, y, 50 * zoom)
    if "oogniveau" in X:
        a, b = w2s(640, 420); c, e = w2s(1280, 520)
        d.rectangle((a, b, c, e), outline=(255, 200, 0), width=16)
    if "betaald" in X:
        for q, (wx, wy) in enumerate(((700, 300), (1200, 300), (920, 480))):
            if t >= ZIN[NR[113]][1] + q * .4 or nr > 113:
                x, y = w2s(wx, wy); d.rounded_rectangle((x - 70, y - 28, x + 70, y + 28), radius=8, fill=GEEL, outline=INK, width=4); d.text((x, y), "PAID", font=FB(34), fill=INK, anchor="mm")
    if "data" in X:   # gegevens stromen van de kassa/winkel naar het scherm
        for q in range(16):
            u = ((t * .35) + q / 16) % 1; x, y = w2s(200 + u * 1400, 900 - math.sin(u * math.pi) * 500 + (q % 4) * 20)
            d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=(80, 200, 255) if q % 2 else GROEN)
    if "snoeprek" in X:
        x, y = w2s(150, 330); d.rectangle((x - 10, y - 10, x + 330 * zoom, y + 340 * zoom), outline=GEEL, width=8)
    if "film" in X:   # camera-kader rond de klant
        x, y = w2s(pos["jij"], gy); s = SCHAAL * zoom
        if int(t * 2) % 2: d.ellipse((x - s * .45, y - s * 1.3, x - s * .38, y - s * 1.23), fill=ROOD)
        for sx_ in (-1, 1):
            for sy_ in (-1, 1):
                ax, ay = x + sx_ * s * .5, y - s * .6 + sy_ * s * .7
                d.line((ax, ay, ax - sx_ * s * .15, ay), fill=WIT, width=6); d.line((ax, ay, ax, ay - sy_ * s * .15), fill=WIT, width=6)
    if "radio" in X:
        x, y = w2s(1350, gy - 330); d.rectangle((x - 90, y - 55, x + 90, y + 55), fill=(140, 90, 50), outline=INK, width=4); d.ellipse((x - 70, y - 35, x - 10, y + 25), fill=(60, 50, 40)); d.rectangle((x + 10, y - 30, x + 70, y - 10), fill=(240, 220, 160))
        noten(img, d, t, (x, y - 60), False, 1.6 if t < woord(65, "slow") else .5)
    if "post" in X or nr in (153, 154):
        bx, by = w2s(470, 620)
        for q in range(3):
            u = ((t * .6) + q / 3) % 1; ex, ey = bx + (1 - u) * 500, by - math.sin(u * math.pi) * 200
            voorwerp(d, "envelop", ex, ey, 200 * zoom, t, 1)
    if bord and decor != "prijskaartje":
        teken_bord(img, bord, brect, cu, t, nr, w2s, zoom); d = ImageDraw.Draw(img)
    # ---- figuren ----
    for rol, _x in cast:
        kl, haarkl, lang, br, dask, maat = ROL[rol]; wx = pos[rol]
        is_spel = rol == spel
        sx, sy = w2s(wx, gy); s = SCHAAL * maat * zoom
        C.staat(decor, wx, gy, rol, t); C.figuur(sx, sy, s, rol, t)
        if is_spel:
            kijk = 1 if sx < W / 2 else -1
            if loopt: kijk = richting
            hou = "loop" if (loopt and pl["hou"] not in ("duw",)) else pl["hou"]; vw = pl["vw"]; emo = pl["emo"]
            if heeft_kar:
                hou = "duw"; vw = None
        else:
            ss = w2s(pos[spel], gy)[0] if spel in pos else W / 2
            kijk = 1 if ss > sx else -1; hou = "rust"; vw = None; emo = pl["emo"] if pl["emo"] in ("blij", "bang", "denk") else None
            if pl["hou"] in ("dans", "schouder"): hou = pl["hou"]
            if "traag2" in X: hou = "loop"
        L, R = armen(hou, t + len(rol), kijk)
        if hou == "dans": sy -= abs(math.sin(t * 7 + len(rol))) * s * .06
        if lang: haar_achter(d, sx, sy, s, haarkl, kijk)
        lp = ((t - z0) * (0.7 if "traag" in X or "traag2" in X else 1.6)) % 1 if (hou in ("loop",) or (heeft_kar and is_spel and loopt)) else 0.0
        A.poppetje(img, sx, sy, s, t, rr, kl, None, None, loop=lp, armL=L, armR=R, kijk=kijk)
        d = ImageDraw.Draw(img)
        haar(d, sx, sy, s, haarkl, kijk, lang)
        if dask: das(d, sx, sy, s, dask)
        if br: bril(d, sx, sy, s, kijk)
        gez = emo if emo else ("praat" if is_spel and hou in ("praat", "wijs", "houd", "roep") else "")
        gezicht(d, sx, sy, s, gez, t, kijk)
        if hou == "telefoon":
            hx, hy, _ = hand(sx, sy, s, t, R if kijk == 1 else L, "R" if kijk == 1 else "L"); voorwerp(d, "telefoon", hx, hy, s, t, kijk); vuist(d, hx, hy, s); C.vast("telefoon", (hx, hy), (hx, hy), t)
        elif is_spel and heeft_kar:
            zij = "R" if kijk == 1 else "L"; arm = R if zij == "R" else L
            hx, hy, _ = hand(sx, sy, s, t, arm, zij)
            n = pl["kar"]; nieuw = None
            if "pak3" in X: n = 3; nieuw = (3, [woord(21, "snack"), woord(21, "bigger"), woord(21, "thing")])
            if "vul8" in X:
                woorden = ("potatoes", "gravy", "wine", "dessert", "candles", "napkins", "baking")
                n = 1 + len(woorden); nieuw = (len(woorden), [woord(53, w_) for w_ in woorden])
            if nr == 2: n = 23
            if nr == 200 or (nr == 3):
                pass
            kar(d, hx, hy, sy, s, kijk, n, t, nieuw); vuist(d, hx, hy, s); C.vast("kar", (hx, hy), (hx, hy), t)
            if nr == 1: pass
        elif is_spel and vw:
            zij = "R" if kijk == 1 else "L"; arm = R if zij == "R" else L
            hx, hy, _ = hand(sx, sy, s, t, arm, zij)
            voorwerp(d, vw, hx, hy, s, t, kijk); vuist(d, hx, hy, s)
            if 0 <= hx <= W and 0 <= hy <= H: C.vast(vw, (hx, hy), (hx, hy), t)
            else: C.fout(f"hand met {vw} buiten beeld rond t={t:.1f}s")
        elif hou == "schrijf" and is_spel:
            hx, hy, _ = hand(sx, sy, s, t, R if kijk == 1 else L, "R" if kijk == 1 else "L"); voorwerp(d, "lijst", hx, hy, s, t, kijk); vuist(d, hx, hy, s)
        if is_spel and "barcode" in X:   # streepjescode boven het hoofd: jij bent het product
            bx, by = sx, sy - s * 1.25
            d.rectangle((bx - s * .2, by - s * .12, bx + s * .2, by + s * .02), fill=WIT, outline=INK, width=3)
            for q in range(14): d.line((bx - s * .17 + q * s * .025, by - s * .1, bx - s * .17 + q * s * .025, by - s * .01), fill=INK, width=max(2, int(s * .006 * (1 + q % 3))))
        if is_spel and "vraag" in X:
            d.text((sx + kijk * s * .25, sy - s * 1.25), "?", font=FB(s * .3), fill=ROOD, anchor="mm", stroke_width=4, stroke_fill=WIT)
        if is_spel and "krimp" in X:   # het pak wordt kleiner op het woord
            u = tussen((t - woord(127, "smaller")) / .8)
            px, py = w2s(wx + kijk * 230, gy - 250); r = 70 * zoom * (1 - .3 * u)
            icoon(d, "pak", px, py, r)
        if is_spel and "piep" in X and t >= woord(144, "scan") - .1 and t < woord(144, "scan") + .9:
            hx, hy, _ = hand(sx, sy, s, t, R if kijk == 1 else L, "R" if kijk == 1 else "L")
            d.text((hx, hy - s * .3), "BEEP", font=FB(s * .12), fill=GROEN, anchor="mm", stroke_width=4, stroke_fill=WIT)
        if is_spel and "lege-kar" in X:
            px, py = w2s(wx + kijk * 300, gy); kar(d, px - kijk * 40, py - s * .5, py, s, kijk, 0)
        if is_spel and "schapje" in X:
            for q in range(4):
                px, py = w2s(wx + kijk * (220 + q * 90), gy - 300); icoon(d, ("pak", "pak", "pak", "pak")[q], px, py, (55 if q == 0 else 38) * zoom)
    if "pak3" in X and False: pass
    return img


def frame(t):
    si = max(i for i, s in enumerate(SCENES) if s[0] <= t)
    img = scene_beeld(si, t)
    a = SCENES[si][0]
    if si and a <= t < a + OVERGANG: img = Image.blend(scene_beeld(si - 1, a - 0.01), img, (t - a) / OVERGANG)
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


def blad(van=0, tot=None):
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15); per = 24; kol = 4
    for b in range(van, len(ZIN) if tot is None else tot, per):
        deel = ZIN[b:b + per]; rij = (len(deel) + kol - 1) // kol
        o = Image.new("RGB", (kol * 480, rij * 330), (255, 255, 255)); d = ImageDraw.Draw(o)
        for k, (nr, a, e, cu, tekst) in enumerate(deel):
            im = frame(a + min(2.2, (e - a) * .6)).resize((480, 270)); x0, y0 = (k % kol) * 480, (k // kol) * 330
            o.paste(im, (x0, y0)); d.multiline_text((x0 + 3, y0 + 272), f"{nr} " + "\n".join([tekst[i:i + 60] for i in range(0, len(tekst), 60)][:3]), font=f, fill=(0, 0, 0))
        o.save(WERK / f"blad-{b // per + 1:02d}.jpg", quality=82)
    print("blad klaar", len(ZIN), "zinnen")


if __name__ == "__main__":
    wat = sys.argv[1] if len(sys.argv) > 1 else "render"
    if wat == "still":
        for a in sys.argv[2:]: frame(float(a)).save(WERK / f"still-{a}.jpg", quality=88)
        print("FOUTEN:", sorted(C.FOUTEN) or "geen")
    elif wat == "blad":
        blad(); print("FOUTEN:", *sorted(C.FOUTEN) or ["geen"], sep="\n  ")
    elif wat == "render":
        from multiprocessing import Pool
        nw = int(sys.argv[2]) if len(sys.argv) > 2 else 8
        N = int(EIND * FPS); grens = [N * k // nw for k in range(nw + 1)]
        taken = [(grens[k], grens[k + 1], WERK / f"deel-{k:02d}.mp4") for k in range(nw)]
        with Pool(nw) as pool: uit = pool.map(stuk, taken)
        fouten = sorted(set(sum(uit, [])))
        (WERK / "lijst.txt").write_text("".join(f"file '{p.as_posix()}'\n" for _, _, p in taken), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(WERK / "lijst.txt"), "-c", "copy", str(WERK / "beeld.mp4")], check=True)
        if fouten:
            print("CONTROLE FOUT (niet uploaden):", *fouten[:60], sep="\n  "); sys.exit(2)
        print("controle: alles in orde (grond, figuren, voorwerpen in de hand, borden in beeld, geen stilstand)", EIND)
