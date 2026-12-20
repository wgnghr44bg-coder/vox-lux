"""What If You Respawned for a Whole Year? - lange video, liggend 1920x1080 (18 dec 2026, market-doodle-automaat, account OUD), za 19 dec 17:00.
Zelfde poppetjes/stijl als de shorts (pop_short), 21 nieuwe decors + 27 voorwerpen (ComfyUI, lokaal). GEEN muziek, alleen geluiden van wat je ziet.
Begint met het gekste gevolg (Mars -> poef, terug in bed), daarna maand voor maand; elke 30-60 s een wending uit dezelfde regel.
Opbouw per regel uit tabellen (data-gedreven, anders is 20 min niet te maken):
  CAST   wie staat er in elke scène (spreker staat altijd in beeld)
  DING   woord in de zin -> voorwerp in beeld OP het moment dat het gezegd wordt (en de momentwachter eist dat)
  TEKST  woord in de zin -> tekst in beeld (hoofdstuk-kaarten, DEATHS-teller)
  DOOD / POEF  jij valt om op het doodwoord (val-gebaar), verdwijnt in een wolkje; bij "Poof" kom je terug met een wolkje en sterretjes
Controles: scènewachter, tekstwachter, momentwachter, figuurwachter, LAYOUT, GELUIDCHECK, lange-video-regels, TEKSTCONTROLE.jpg, momenten.jpg.
Gebruik: <omnivoice-venv>/python maak_lang.py [--tekst | --plaat | --proef SEC | --luid | --momenten]  -> respawnjaar.mp4"""
import difflib, json, math, os, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad
from momentwachter import Momentwachter
from figuurwachter import Figuurwachter

W, H, FPS, SS = 1920, 1080, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
NAAM_MP4 = "respawnjaar"
TITEL = "What If You Respawned for a Whole Year?"
ps.C.update({
 "general":  dict(broek=(70, 90, 60), shirt=(90, 110, 70), haar=(150, 150, 155), kapsel="grijs", pet=(70, 90, 60), groot=1.15),
 "lane":     dict(broek=(235, 235, 240), shirt=(245, 245, 250), haar=(60, 40, 30), kapsel="paard", bril=True, groot=1.05),
 "host":     dict(broek=(40, 40, 60), shirt=(60, 60, 120), haar=(40, 30, 25), kapsel="kort", das=(220, 60, 60), groot=1.12),
 "gary":     dict(broek=(70, 90, 60), shirt=(240, 140, 40), haar=(150, 150, 155), kapsel="grijs", groot=1.12),
 "viktor":   dict(broek=(30, 30, 35), shirt=(45, 45, 50), haar=(30, 25, 20), kapsel="kort", baard=True, groot=1.18),
 "director": dict(broek=(60, 60, 70), shirt=(200, 170, 60), haar=(80, 60, 40), kapsel="krul", pet=(40, 40, 40), groot=1.1),
 "steward":  dict(broek=(30, 50, 90), shirt=(40, 70, 130), haar=(90, 60, 40), kapsel="paard", groot=1.05),
 "vreemde":  dict(broek=(80, 70, 60), shirt=(230, 230, 200), haar=(110, 80, 50), kapsel="kort", baard=True, groot=1.12),
 "girl":     dict(broek=(240, 120, 160), shirt=(250, 150, 190), haar=(110, 70, 40), kapsel="staartjes", jurk=True, groot=0.8),
})
ps.C["teach"] = dict(ps.C["teach"])

# ---------- tijden ----------
Z = json.load(open(HIER / "zinnen.json", encoding="utf-8"))
WO = []
for w in json.load(open(HIER / "woorden.json", encoding="utf-8")):
    if WO and WO[-1][0] == w[0] and w[1][:1] in ".," and w[1][1:2].isalnum(): WO[-1] = [w[0], WO[-1][1] + w[1], WO[-1][2], w[3]]
    else: WO.append(list(w))
def _norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
def _script_woorden():
    uit = []
    for i, z in enumerate(Z):
        sw = z[2].replace('"', "").split(); ww = [w for w in WO if w[0] == i] or [[i, z[2], z[0], z[1]]]
        t0s, t1s = [None] * len(sw), [None] * len(sw)
        sm = difflib.SequenceMatcher(None, [_norm(w) for w in sw], [_norm(w[1]) for w in ww], autojunk=False)
        for a, b, n in sm.get_matching_blocks():
            for k in range(n): t0s[a + k], t1s[a + k] = ww[b + k][2], ww[b + k][3]
        begin, eind = ww[0][2], ww[-1][3]; k = 0
        while k < len(sw):
            if t0s[k] is not None: k += 1; continue
            j = k
            while j < len(sw) and t0s[j] is None: j += 1
            a = t1s[k - 1] if k > 0 else begin; b = t0s[j] if j < len(sw) else eind
            if b <= a: b = a + 0.25 * (j - k)
            lens = [max(1, len(_norm(w))) for w in sw[k:j]]; tot = sum(lens); t = a
            for q in range(k, j):
                d = (b - a) * lens[q - k] / tot; t0s[q], t1s[q] = t, t + d; t += d
            k = j
        uit += [[i, w, round(t0s[q], 2), round(t1s[q], 2)] for q, w in enumerate(sw)]
    return uit
SW = _script_woorden()
from lipsync import Lipsync; ps.LIPSYNC = Lipsync(SW)
EIND = Z[-1][1] + 2.0
AUD, SR = sf.read(HIER / "stem.wav", dtype="float32")
if AUD.ndim > 1: AUD = AUD.mean(axis=1)
LAYOUT = set()
def kw(zin, woord, na=0.0, n=1):
    k = 0
    for i, w, t0, t1 in SW:
        if i == zin and _norm(w).startswith(_norm(woord)):
            k += 1
            if k == n: return t0 + na
    LAYOUT.add(f"woord '{woord}' niet gevonden in zin {zin}"); return Z[zin][0] + na
LIJF = {"YOU": "you", "DAD": "dad", "MOM": "mom", "SIS": "sis", "AGENT": "general", "ZUSTER": "lane", "RADIO": "host", "BUUR": "gary",
        "PIRAAT": "viktor", "TEACH": "teach", "OBER": "director"}
def luid(t, naam):
    if not any(Z[i][0] <= t <= Z[i][1] and LIJF.get(Z[i][4]) == naam for i in range(len(Z))): return 0.0
    s = AUD[int(t * SR): int((t + 1 / FPS) * SR)]
    return float(min(1.0, np.sqrt((s ** 2).mean()) * 9)) if len(s) else 0.0
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.3), default=None)
def Zs(i): return Z[i][0] - 0.1

# ---------- achtergronden + blokken (een blok = aaneengesloten regels in dezelfde scène) ----------
WACHT = Scenewachter(HIER.parent / "achtergronden.json")
BG = {}
BED_BLAUW = {"vreemdekamer": ((760, 680, 1620, 930), "wit"), "tuinverkoop": ((1300, 560, 1820, 800), "oranje"), "halloween": ((700, 520, 1750, 900), "fel")}
def bg(n):
    if n not in BG:
        im = Image.open(HIER / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.LANCZOS)
        if n in BED_BLAUW:   # 20 dec beeldcontrole: "the bed is the same" -> jouw bed heeft overal dezelfde blauwe deken
            (x0, y0, x1, y1), soort = BED_BLAUW[n]; a_ = np.asarray(im).astype(np.float32); r_ = a_[y0:y1, x0:x1]
            R, G, B_ = r_[..., 0], r_[..., 1], r_[..., 2]
            m = (np.minimum(np.minimum(R, G), B_) > 205) & (np.max(r_, axis=2) - np.min(r_, axis=2) < 30) if soort == "wit" else ((R > 190) & (G > 120) & (G < R - 18) & (B_ < 175) & (R - B_ > 50) if soort == "oranje" else (R > 170) & (R - B_ > 120) & (G < R - 50))
            L = r_.mean(axis=2) / 255.0; nb = np.stack([L * 105, L * 165, L * 235], axis=2)
            r_[m] = nb[m]; a_[y0:y1, x0:x1] = r_; im = Image.fromarray(a_.clip(0, 255).astype(np.uint8))
        BG[n] = im
    return BG[n]
BGN = lambda sc: "feest" if sc == "slot" else sc
BLOK = []
for i, z in enumerate(Z):
    if not BLOK or BLOK[-1]["sc"] != z[3]: BLOK.append(dict(sc=z[3], a=i, b=i, t=0.0 if not BLOK else Zs(i)))
    else: BLOK[-1]["b"] = i
for k in range(len(BLOK) - 1): BLOK[k]["eind"] = BLOK[k + 1]["t"]
BLOK[-1]["eind"] = EIND
def blok(t): return next(b for b in reversed(BLOK) if b["t"] <= t)

# ---------- wie staat waar (spreker altijd in beeld) ----------
Y0, S0 = 1000, 1.55
CAST = {"mars": [("you", 760)], "slaapkamer": [("you", 1250), ("mom", 520), ("dad", 300)], "keuken": [("you", 820), ("mom", 1180), ("dad", 1450), ("sis", 1700)],
        "dokter": [("you", 900), ("mom", 520), ("lane", 1350)], "skatepark": [("you", 700), ("dad", 1200), ("sis", 1620)],
        "straat": [("you", 700), ("gary", 1150), ("mom", 1500), ("general", 1350)], "klas": [("you", 700), ("teach", 1450), ("sis", 380)],
        "lab": [("you", 700), ("general", 1150), ("lane", 1500)], "brand": [("you", 760), ("girl", 1150)], "tvstudio": [("you", 760), ("host", 1350)],
        "tuinverkoop": [("mom", 620), ("dad", 1000)], "vreemdekamer": [("you", 760), ("vreemde", 1250)], "busje": [("you", 700), ("viktor", 1250)],
        "bureau": [("you", 1250), ("general", 600)], "filmset": [("you", 760), ("director", 1250)], "halloween": [("you", 1050)],
        "vliegtuig": [("you", 760), ("steward", 1200)], "berg": [("you", 900), ("dad", 1300), ("mom", 1550)], "dak": [("you", 760), ("sis", 1300)],
        "lancering": [("you", 560), ("general", 900), ("dad", 1200), ("mom", 1430)], "feest": [("you", 700), ("mom", 1050), ("dad", 1300), ("sis", 1550)],
        "slot": [("you", 960)], "strand": [("you", 900)]}   # 19 dec: strandzin (golf) eigen decor, anders zie je je dood niet
# alleen in beeld tijdens bepaalde regels (begint met ...): bv. mama komt in de deur staan
ALLEEN = {("slaapkamer", "mom"): ("Did you just die", "This year", "For one whole year", "No scratches", "So how did", "From now on", "Deal.", "Why would you", "So the night before launch", "Sleep tight"),
          ("slaapkamer", "dad"): ("Do it again!", "So the night before launch", "Sleep tight"), ("keuken", "sis"): ("March.", "Five dollars", "Your mom puts", "If anyone moves", "And now the whole"),
          ("straat", "mom"): ("That's the third", "Technically, I died saving", "So you make a new", "Your mom calls it"),
          ("straat", "general"): ("Week three",),   # 19 dec: zwarte auto + generaal klopt aan = bij jouw huis, niet in het lab
          ("mars", "you"): ("You are standing on Mars", "The new rocket", "Then your oxygen"),   # 19 dec: robot haalt stenen op Mars, jij bent thuis
          ("straat", "gary"): ("By the end of the week", "Just one test", "It is not safe"),
          ("klas", "sis"): ("At school, everybody", "My brother died", "Your sister has never"),
          ("berg", "mom"): ("From now on", "Deal.", "Why would you", "Nobody knows it yet"), ("berg", "dad"): ("The first night", "Isn't this nice", "August."),
          ("skatepark", "dad"): ("Day three.", "You're going to make it", "No. But that's"), ("skatepark", "sis"): ("Day three.", "You're going to make it", "No. But that's"),   # 20 dec: vrij baan voor de sprong
          ("vreemdekamer", "vreemde"): (), ("brand", "girl"): ("You run up eight",)}
# 19 dec: handelingen van wie NIET praat, op het woord (tekstwachter DOEN): zin-begin -> (wie, gebaar, woord); "tilt" = jij doet de val even na
ACTIE = {"You walk into the kitchen": ("mom", ("hoek", -35, 55), "drops"), "I just saw you fall": ("you", "tilt", "fall"),
         "And that is the thing nobody tells": ("you", "tilt", "fall"), "Wait. If I fall now": ("you", "tilt", "fall"),
         "The flight attendant drops": ("steward", ("hoek", -35, 55), "drops"), "You look at the banana peel": ("dad", ("hoek", -20, 25), "picks")}
def actie(i, n, t):
    for s_, (wie, g_, w_) in ACTIE.items():
        if wie == n and Z[i][2].startswith(s_):
            t0 = kw(i, w_, -0.1)
            if t0 <= t <= t0 + 1.3: return g_, (t - t0) / 1.3
    return None, 0
def in_regel(sc, naam, i):
    if (sc, naam) not in ALLEEN: return True
    lst = ALLEEN[(sc, naam)]
    return (not lst) or any(Z[i][2].startswith(p) for p in lst)

# ---------- dood en terugkomst ----------
# 20 dec: tv-studio: lamp hangt bij "drop", valt op "fall" op je (zelfde moment als je dood)
DOODWOORD = {"You are standing on Mars": "ran", "Day one. January first.": "slip", "You fly over three buses": "fourth", "It is not safe.": "crashes",
             "Ten minutes later, in the hallway": "hits", "Then the stairs fall away": "fall", "You escape at a gas station": "fall",
             "Two days later, you're home again": "trip", "After dinner, a giant icicle": "falls", "Then your oxygen is gone": "gone",
             "Ten million people watch": "fall", "You are at the beach": "knocks"}
DOOD, POEF = [], []
for i, z in enumerate(Z):
    for s_, w_ in DOODWOORD.items():
        if z[2].startswith(s_): DOOD.append((kw(i, w_, -0.05), i))
    if "Poof" in z[2]:
        for n in range(1, z[2].count("Poof") + 1): POEF.append((kw(i, "Poof", -0.05, n), i))
def you_staat(t):
    """('weg'|'val'|'poef'|'er', g) : g = 0..1 in de animatie"""
    d = max((x for x in DOOD if x[0] <= t), default=None); p = max((x for x in POEF if x[0] <= t), default=None)
    if d and (not p or d[0] > p[0]):
        g = (t - d[0]) / 0.6
        return ("val", g) if g < 1 else ("weg", 1)
    if p and t - p[0] < 0.5: return ("poef", (t - p[0]) / 0.5)
    return ("er", 1)
def teller(t):
    """DEATHS-teller boven jouw hoofd: waarde uit de laatste regel die hem noemt"""
    NUM = {"ONE": 1, "TWO": 2, "SEVEN": 7, "FORTY ONE": 41, "FIFTY": 50, "ONE HUNDRED TWELVE": 112, "THREE HUNDRED SIXTY FIVE": 365}
    v = None
    for i, z in enumerate(Z):
        m = re.search(r"DEATHS: ([A-Z ]+)", z[2])
        if m and kw(i, "DEATHS", -0.1) <= t: v = NUM.get(m.group(1).strip(), v)
        if z[2].startswith("December thirty first") and kw(i, "sixty", -0.1) <= t: v = 365   # 20 dec: "you have died 365 times" -> teller ook 365
        if z[2].startswith("The number disappears") and kw(i, "disappears", 0.1) <= t: return None   # 20 dec: "the number disappears" -> teller weg
    return v

# ---------- voorwerpen: genoemd = in beeld, OP dat moment ----------
# woord -> (sprite, plek): "hand:<naam>", ("vloer", x), ("lucht", x, y), ("decor", box) = staat al in het decor (nagekeken in decors.jpg)
DING = [
 (r"\bcoffee\b", "koffie", ("val", 1075, 790)),   # 20 dec beeldcontrole: "your mom drops her coffee" -> je ziet de beker vallen
 (r"\bbanana", "banaan", ("vloer", 980)), (r"\bhis phone\b", "telefoon", "hand:dad"), (r"\bphone is somewhere\b", "telefoon", ("val", 1350, 250)), (r"(?<!his )(?<!no )\bphone\b(?! is somewhere)", "telefoon", "hand:you"), (r"\bcamera\b|\bfilm this\b", "camera", "hand:dad"),
 (r"\bpopcorn\b", "popcorn", "hand:sis"), (r"\bbikes?\b", "fiets", ("vloer", 430)), (r"\brocket", "raket", ("lucht", 1500, 520)),
 (r"\bflower pot\b", "bloempot", ("val", 700, 300)), (r"\bparachutes?\b", "parachute", ("lucht", 1000, 420)), (r"\bjetpack\b", "jetpack", ("lucht", 1400, 440)),
 (r"\bcars? without brakes\b", "auto", ("vloer", 360)), (r"\bcat\b", "kat", ("vloer", 1350)), (r"\bmedals\b", "medaille", ("lucht", 1000, 330)),
 (r"\bcakes?\b", "taart", ("lucht", 1650, 330)), (r"\bkey to the city\b|\bthe key\b", "sleutel", ("lucht", 1450, 330)), (r"\bdeath box\b|\blittle box\b", "doos", ("vloer", 1150)),
 (r"\btickets\b", "kaartjes", "hand:you"), (r"\bstage light\b", "podiumlamp", ("lucht", 760, 220)), (r"\bthe light\b", "podiumlamp", ("hangval", 760, 220, "fall")), (r"\bblack car\b", "auto-zwart", ("vloer", 1690)), (r"(?<!black )\bcar\b", "auto", ("rij", 300, 1700, 430)),
 (r"\bicicle\b", "ijspegel", ("val", 760, 200)), (r"\btray\b", "dienblad", ("val", 1330, 640)), (r"\bbear\b", "beer", ("vloer", 1500)),
 (r"\bmarshmallows\b", "marshmallow", ("vloer", 1150)), (r"\bflag\b", "vlag", ("vloer", 1150)), (r"\brocks\b(?! you collected)", "steen", ("vloer", 1350)), (r"\bpick them up\b", "steen", ("vloer", 1660)),
 (r"\brobot\b", "robot", ("vloer", 1400)), (r"\bmilk\b", "melk", "lhand:mom"), (r"\bclipboard\b", "medicijn", "hand:lane"), (r"\bturkey\b", "kalkoen", "lhand:mom"),
 (r"\bmedal\b", "medaille", "hand:you"), (r"\bbuses\b", "decor-bussen", ("decor", (700, 420, 1900, 800))), (r"\bbed\b", "decor-bed", ("decor", None)),
 (r"\bcouch\b", "decor-bank", ("decor", None)), (r"\bvan\b", "decor-busje", ("decor", None)), (r"\btent\b", "decor-tent", ("decor", None)),
 (r"\bspaceship\b|\bship\b", "decor-schip", ("decor", None)), (r"\bplane\b|\bseat\b", "decor-vliegtuig", ("decor", None)), (r"\bfire\b|\bburning\b|\bsmoke\b", "decor-brand", ("decor", None)),
 (r"\bbridge\b", "decor-brug", ("decor", None)), (r"\bcell\b|\bpolice station\b", "decor-cel", ("decor", None)), (r"\bstairs\b", "decor-trap", ("decor", None)),
 (r"\bmars\b", "decor-mars", ("decor", None)),
]
DECORBOX = {"slaapkamer": {"decor-bed": (1000, 600, 1900, 1000)}, "halloween": {"decor-bed": (1000, 600, 1900, 1000)}, "vreemdekamer": {"decor-bed": (600, 550, 1400, 1000)},
            "tuinverkoop": {"decor-bed": (1250, 550, 1900, 1000)}, "bureau": {"decor-cel": (1100, 200, 1900, 1000), "decor-bed": (1200, 700, 1800, 950)},
            "tvstudio": {"decor-bank": (500, 550, 1400, 900)}, "filmset": {"decor-bank": (0, 400, 500, 900), "decor-brug": (300, 150, 1700, 600)},
            "busje": {"decor-busje": (0, 0, 1920, 1080)}, "berg": {"decor-tent": (100, 450, 700, 950)}, "mars": {"decor-schip": (0, 250, 650, 900), "decor-mars": (0, 500, 1920, 1080)},
            "lancering": {"decor-schip": (1200, 0, 1900, 1000)}, "vliegtuig": {"decor-vliegtuig": (0, 0, 1920, 1080)}, "brand": {"decor-brand": (500, 0, 1500, 700)},
            "keuken": {"decor-trap": (0, 200, 500, 1000)}, "feest": {"decor-trap": (0, 200, 450, 1000)}, "lab": {"decor-bed": (0, 600, 500, 950)},
            "skatepark": {"decor-bussen": (700, 420, 1900, 800)}}
TEKST = [(r"\bDEATHS: ", None), (r"\bone million views\b", "1,000,000 VIEWS"), (r"\bRespawn Kid\b", "THE RESPAWN KID"), (r"\bDo not move the bed\b", "DO NOT MOVE THE BED"),
         (r"\bFive dollars\b", "$5"), (r"\btwenty three B\b", "SEAT 23B"), (r"\bTokyo\b", "TOKYO"), (r"\bTwenty bucks\b", "$20"), (r"\btwo hundred dollars\b", "$200"),
         (r"\bForty three dollars\b", "$43"), (r"\bone hundred thousand dollars\b", "$100,000"), (r"\bsave point\b", "SAVE POINT"), (r"\bRule number one\b", "RULE #1: NO WHEELS"),
         (r"\bthree hundred kilometers\b", "300 KM"), (r"\bTen million people\b", "10,000,000 WATCHING"), (r"\bSixty million views\b", "60,000,000 VIEWS"),
         (r"\btwo hundred million kilometers\b", "200,000,000 KM"), (r"\bfall asleep on (?:your desk|the back seat)\b", "ZZZ..."), (r"\bsleep like a baby\b", "ZZZ..."), (r"\bsleep in your own bed for fourteen\b", "ZZZ...")]   # 19 dec: YES OR NO? alleen via de eindvraag (stond er dubbel)
HOOFDSTUK = [("Day one.", "DAY 1"), ("Day two.", "DAY 2"), ("Day three.", "DAY 3"), ("By the end of the week", "WEEK 1"), ("Week two", "WEEK 2"), ("Week three.", "WEEK 3"),
             ("February.", "FEBRUARY"), ("Then the biggest TV show", "FEBRUARY"), ("March.", "MARCH"), ("April.", "APRIL"), ("May.", "MAY"), ("June.", "JUNE"),
             ("So one night in July", "JULY"), ("August.", "AUGUST"), ("So in September", "SEPTEMBER"), ("October.", "OCTOBER"), ("November.", "NOVEMBER"),
             ("December. The general", "DECEMBER"), ("December thirty first.", "DECEMBER 31"), ("You are standing on Mars", "DAY 365... ALMOST")]
REGEL_DING = {}                                        # zin -> [(sprite, plek, t_woord)]
REGEL_TEKST = {}
REGEL_KAART = {}
for i, z in enumerate(Z):
    laag = z[2].lower()
    for pat, sp_, plek in DING:
        m = re.search(pat, laag)
        if not m: continue
        if plek[0] == "decor" if isinstance(plek, tuple) else False:
            if sp_ not in DECORBOX.get(z[3], {}): continue
        eerste = m.group(0).split()[0]
        if z[2].startswith("You look at the banana peel") and sp_ == "banaan": plek = ("vloer", 1200)   # 19 dec: bij papa's voeten, hij raapt hem op
        if sp_ == "banaan" and z[3] == "slaapkamer": continue
        if sp_ == "podiumlamp" and z[3] == "filmset": plek = ("vloer", 1600)   # 20 dec: "the light was wrong" = filmlamp naast de set, niet voor je benen
        if sp_ == "raket" and z[2].startswith("It is not safe"): plek = ("vlucht",)   # 20 dec: raket gaat omhoog, draait om, crasht in de garage   # 20 dec beeldcontrole: "Downstairs, the banana peel" -> geen schil in de slaapkamer
        REGEL_DING.setdefault(i, []).append((sp_, plek, kw(i, eerste, -0.15), eerste))
    for pat, s_ in TEKST:
        m = re.search(pat, z[2])
        if m and s_: REGEL_TEKST.setdefault(i, []).append((s_, kw(i, m.group(0).split()[0], -0.15)))
    for p_, s_ in HOOFDSTUK:
        if z[2].startswith(p_): REGEL_KAART[i] = s_

# ---------- figuren ----------
HOEK = {"zwaai": (None, 150), "wijs": (None, 100), "wijslinks": (-100, None), "vast": (None, 70), "juich": (-160, 160), "duim": (None, 125),
        "hoofdhanden": (-172, 172), "armen-open": (-75, 75), "schrik": (-128, 128), "schouders": (-60, 60), "telefoon": (None, -32), "praat": (-25, 30)}
def _handen(n, x, y, s, geb):
    if geb is None or geb in ("rennen", "val"): return []
    if isinstance(geb, tuple): hk = (geb[1], geb[2]); g_ = "hoek"
    else: hk = HOEK.get(geb, (None, None)); g_ = geb
    S = s * ps.C[n].get("groot", 1.0); sch = y - 175 * S; uit = []
    for kant, h in ((-1, hk[0]), (1, hk[1])):
        if h is None: continue
        L_ = 82 * S * ps.ARMLANG.get(n, 1.0)
        uit.append((x + kant * 44 * S + math.sin(math.radians(h)) * L_, sch + math.cos(math.radians(h)) * L_, g_))
    return uit
def rhand(n, x, y, s, geb):
    h = _handen(n, x, y, s, geb); return h[-1][:2] if h else (x + 50 * s, y - 120 * s)
SPIJT = ("could've", "could have", "lose", "lost", "sold", "why", "needed", "never", "broke", "missed", "should've")
def gebaar_spreker(tekst):
    if tekst.startswith(("Just one test", "Kid, you just caught", "Son, you just saved", "Welcome back")): return "duim"
    if tekst.startswith(("Did you just die", "I just saw you", "Get off", "That's the third", "Is this a joke", "Five dollars", "Wait. Which bed",
                         "Can you taste", "Mom!", "He's... he's right")): return "armen-open"
    if tekst.startswith(("Wait, I'm back", "I'm so sorry", "Excuse me", "Hello? Mister bear")): return "schrik"
    if tekst.startswith(("Do it again", "Welcome to your new", "You're going to rob")): return "wijs"
    if tekst.startswith(("Listen. I come back", "I'm not scared", "Viktor. I'm never")): return "praat"
    if tekst.endswith("?"): return "schouders"
    return "praat"
GEZ = {}; GEB = {}; SCHERM = []; CROP = [(0, 0, W, H)]; GEZICHTEN = []; STAAT = set(); KOP = {}
FW = Figuurwachter()

def figuren(t, B, nu):
    sc = B["sc"]; uit = []
    i = nu if nu is not None and B["a"] <= nu <= B["b"] else (B["a"] if t < Z[B["a"]][0] else min(B["b"], max(B["a"], nu or B["a"])))
    sp = LIJF.get(Z[i][4]) if Z[i][4] != "N" else None
    for n, x in CAST.get(sc, []):
        if not in_regel(sc, n, i): continue
        geb = None
        if n == sp: geb = gebaar_spreker(Z[i][2])
        a_, ag = actie(i, n, t)
        if a_ == "tilt": uit.append(dict(n=n, x=x, geb=geb, tilt=ag)); continue
        if a_: geb = a_
        uit.append(dict(n=n, x=x, geb=geb))
    if sp and not any(f["n"] == sp for f in uit): LAYOUT.add(f"spreker {sp} niet in scène {sc} (zin {i})")
    return uit, sp, i

# 20 dec beeldcontrole: na het terugkomen in bed (dag 1-2, avond voor de lancering, terug van Mars) draag je je pyjama
PYJAMA = dict(broek=(150, 195, 230), shirt=(150, 195, 230), haar=(60, 45, 40), kapsel="kort", polo=True)
PYJAMA_ZINNEN = [(1, 21), (157, 158), (161, 163)]
def in_pyjama(t):
    return any(Z[a][0] - 0.6 <= t <= Z[b][1] + 0.8 for a, b in PYJAMA_ZINNEN)

def trap_shot(t):
    i = nu_i(t)
    return i is not None and Z[i][2].startswith("Poof. You're back in bed. Not a scratch") and t >= kw(i, "Downstairs", -0.1)

def op_dak(t):
    for i, z in enumerate(Z):
        if z[2].startswith("So one night in July"):
            return blok(t)["sc"] == "dak" and kw(i, "roof", -0.3) <= t <= Z[i + 3][1] + 1.0
    return False

def schreeuwt(t):   # 20 dec: "The man screams. You scream." -> open mond, geschrokken
    for i, z in enumerate(Z):
        if z[2].startswith("The man screams") and z[0] - 0.1 <= t <= kw(i, "same", -0.2): return True
    return False

def slaapt(t):   # 20 dec: "you fall asleep on your desk" -> ogen dicht (+ ZZZ in beeld via TEKST)
    for i, z in enumerate(Z):
        if z[2].startswith(("Week two, and you test it", "You fall asleep on the back seat")) and kw(i, "asleep", -0.1) <= t <= (kw(i, "wake", -0.1) if "wake" in z[2] else z[1] + 0.3): return True
        if z[2].startswith("You don't rob it") and kw(i, "lie", -0.1) <= t <= z[1] + 0.3: return True
        if z[2].startswith("It takes you two days") and kw(i, "sleep", -0.1) <= t <= z[1] + 0.3: return True
        if z[2].startswith("You fall asleep in seat") and kw(i, "asleep", -0.1) <= t <= kw(i, "land", -0.1): return True
    return False

def sprong(t):
    for i, z in enumerate(Z):
        if z[2].startswith("You fly over three buses"):
            a, b = kw(i, "fly", -0.1), kw(i, "fourth", -0.05)
            if a <= t < b:
                g = (t - a) / (b - a); return 600 + 550 * g, -400 * math.sin(math.pi * min(1.0, g * 0.85)), True
            if b <= t <= z[1] + 1.0: return 1150, 0, False
    return None

def teken_figuren(img, figs, t, sp):
    koppen = {}
    poef_nu = you_staat(t)[0] == "poef"   # 19 dec: halfdoorzichtige 'you' + wolk verwarren de figuurwachter bij anderen
    for p in figs:
        n = p["n"]; x = p["x"]; y = Y0; s = S0; geb = p["geb"]; rot = 0; dy = 0; alfa = 1.0
        if op_dak(t): y = 585; s = S0 * 0.6; x = {"you": 820, "sis": 1120}.get(n, x)   # 20 dec: "you sit on the roof with your sister" -> echt op het dak
        if n == "you":
            st, g = you_staat(t)
            if st == "weg": continue
            if st == "val": rot = -85 * ps.ease(g); dy = 40 * g; geb = "val"
            if st == "poef": alfa = min(0.999, g * 1.6)   # 19 dec: tijdens het wolkje geen figuurwachter (wolk ligt bewust over je heen)
            if st == "er" and "tilt" in p: rot = -28 * math.sin(math.pi * p["tilt"]); dy = 25 * math.sin(math.pi * p["tilt"]); geb = "val"
        sp_j = sprong(t) if n == "you" else None   # 20 dec beeldcontrole: "You fly over three buses" -> je vliegt echt over de bussen
        if sp_j:
            x, dy_j, fiets_ = sp_j; dy += dy_j
            if fiets_:   # wielen op de grond (of in de lucht), jij staat op de trappers
                fi = sprite("fiets", 300); img.paste(fi, (int(x - fi.width / 2), int(y + dy_j - fi.height + 15)), fi); dy -= fi.height * 0.45
        loopt = n == "you" and any(Z[k][2].startswith(("You walk into the kitchen", "You run up eight")) and Z[k][0] - 0.1 <= t <= Z[k][1] for k in range(len(Z)))
        if loopt: x = x - 260 + 260 * min(1, (t - Z[nu_i(t) or 0][0]) / 1.5); geb = "rennen"
        if sp is not None and sp != n: kijk = 0.9 if dict((q["n"], q["x"]) for q in figs).get(sp, x) > x else -0.9
        else: kijk = 0.5 if x < 960 else -0.5
        S = s * ps.C[n].get("groot", 1.0)
        bw, bh = int(560 * S), int(560 * S); ox, oy = int(x - bw / 2), int(y - bh + 40 * S)
        laag_k = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag_k)
        emo_schrik = n == "you" and geb == "val" or (n == sp and geb in ("schrik", "armen-open")) or (n in ("you", "vreemde") and schreeuwt(t))
        _kl_oud = ps.C["you"]
        if n == "you" and in_pyjama(t): ps.C["you"] = PYJAMA   # 20 dec beeldcontrole: "in your pajamas" moet je ook zien
        hx, hy = ps.poppetje(d, n, x - ox, y - oy, s, t, loop=(t * 2.2) if geb == "rennen" else None, kijk=kijk, mond=luid(t, n),
                             knipper=(t + hash(n) % 7 * 0.4) % 3.4 < 0.13 or (n == "you" and slaapt(t)), verbaasd=emo_schrik, gebaar=None if geb == "val" else geb)
        _kl_pj = ps.C["you"]; ps.C["you"] = _kl_oud
        laag_k = laag_k.resize((bw, bh), Image.LANCZOS)
        if rot: laag_k = laag_k.rotate(rot, center=(bw / 2, bh - 40 * S), resample=Image.BICUBIC)
        if alfa < 1: a_ = laag_k.getchannel("A").point(lambda v: int(v * alfa)); laag_k.putalpha(a_)
        laag = Image.new("RGBA", (W, H), (0, 0, 0, 0)); laag.paste(laag_k, (ox, oy + int(dy)), laag_k)
        img.paste(laag, (0, 0), laag); hx += ox; hy += oy
        if sp_j: hy += int(dy)   # teller blijft boven je hoofd tijdens de sprong
        koppen[n] = (hx, hy, S, x, y, s); GEB[n] = geb; GEZ[n] = (hx, hy + 60 * S, S)
        if not rot and not op_dak(t): WACHT.persoon(n, y, 306 * S)   # 20 dec: op het dak geldt de vloer-maat niet
        lijf = (x - 48 * S, y - 197 * S, x + 48 * S, y - 92 * S)
        if not rot and alfa >= 1 and not poef_nu: FW.figuur(n, laag, (hx, hy + 60 * S, 60 * S), lijf, _handen(n, x, y, s, geb), kleur=(_kl_pj if n == "you" else ps.C[n])["shirt"], diepte=y)
    return koppen

# ---------- tekenwerk ----------
def los(im, tol=30):
    im = im.convert("RGB"); w, h = im.size; m = im.copy()
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): ImageDraw.floodfill(m, p, (255, 0, 255), thresh=tol)
    a = Image.eval(ImageChops.difference(m, Image.new("RGB", m.size, (255, 0, 255))).convert("L"), lambda v: 255 if v > 8 else 0)
    out = im.convert("RGBA"); out.putalpha(a); return out.crop(a.getbbox())
SPR = {}
def sprite(n, breed):
    k = (n, int(breed))
    if k not in SPR:
        p = HIER / "spr" / "afbeeldingen" / f"{n}.png"
        if not p.exists(): p = HIER.parent / "short-inventaris" / "spr" / "afbeeldingen" / f"{n}.png"
        im = los(Image.open(p)); SPR[k] = im.resize((max(1, int(breed)), max(1, int(im.height * breed / im.width))), Image.LANCZOS)
    return SPR[k]
BREED = {"banaan": 120, "telefoon": 60, "camera": 90, "popcorn": 80, "fiets": 260, "raket": 170, "bloempot": 110, "parachute": 260, "jetpack": 170,
         "auto": 380, "auto-zwart": 380, "kat": 130, "medaille": 110, "taart": 150, "sleutel": 150, "doos": 150, "kaartjes": 110, "lamp": 200, "podiumlamp": 190, "ijspegel": 120, "dienblad": 110,
         "beer": 330, "marshmallow": 110, "vlag": 120, "steen": 150, "robot": 220, "melk": 60, "koffie": 70, "medicijn": 80, "kalkoen": 150}
def ding(img, n, cx, voet, op, naam=None, hoek=0, punt=None):
    s_ = sprite(n, BREED.get(n, 120))
    if hoek: s_ = s_.rotate(hoek, expand=True, resample=Image.BICUBIC)
    box = (cx - s_.width / 2, voet - s_.height, cx + s_.width / 2, voet)
    WACHT.plaats(naam or n, box, op=op, punt=punt, voor=op.startswith("hand"))
    img.paste(s_, (int(box[0]), int(box[1])), s_); STAAT.add(naam or n); return box

def kop(img, s, x, y, m, kl, sch):
    SCHERM.append(s)
    f = font(FB, max(8, int(m * sch))); d = ImageDraw.Draw(img); sw = max(4, int(m * sch) // 11)
    b = d.textbbox((0, 0), s, font=f, stroke_width=sw); w, h = b[2] - b[0], b[3] - b[1]
    if sch >= 1 and (x - w / 2 < 20 or x + w / 2 > W - 20 or y - h / 2 < 10): LAYOUT.add(f"kop '{s}' valt (deels) buiten beeld")
    if sch >= 1:
        for gn, (fx, fy, fr) in GEZICHTEN:
            ox = max(x - w / 2, min(fx, x + w / 2)); oy = max(y - h / 2, min(fy, y + h / 2))
            if (ox - fx) ** 2 + (oy - fy) ** 2 < fr ** 2: LAYOUT.add(f"kop '{s}' valt over het gezicht van {gn}")
    d.text((x - w / 2, y - h / 2 + 5), s, font=f, fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
    d.text((x - w / 2, y - h / 2), s, font=f, fill=kl, stroke_width=sw, stroke_fill=(20, 20, 30))
def ondertitel(img, t):
    zi_ = [i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25]
    if not zi_: return
    i = zi_[-1]; ws = [w for w in SW if w[0] == i]
    f = font(FS, 50); d = ImageDraw.Draw(img); stukken, cur = [], []
    for w in ws:
        if cur and sum(d.textlength(v[1].upper() + " ", font=f) for v in cur + [w]) > W - 400: stukken.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 6 or w[1][-1:] in ".?!,:": stukken.append(cur); cur = []
    if cur: stukken.append(cur)
    stuk = next((s for s in stukken if t <= s[-1][3] + 0.1), stukken[-1])
    br = sum(d.textlength(w[1].upper() + " ", font=f) for w in stuk); x = W / 2 - br / 2; y = 990
    if br > W - 60: LAYOUT.add(f"ondertitel te breed: {' '.join(w[1] for w in stuk)}")
    for w in stuk:
        d.text((x, y), w[1].upper(), font=f, fill=KL["geel"] if w[2] <= t <= w[3] + 0.05 else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(w[1].upper() + " ", font=f)
def wolk(img, cx, cy, g, r0=120):
    """POEF-wolkje + sterretjes (cartoon, geen bloed)"""
    d = ImageDraw.Draw(img); r = r0 * (0.5 + g); a = int(255 * (1 - g))
    laag = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(laag)
    for k in range(7):
        hk = k / 7 * 2 * math.pi; x = cx + math.cos(hk) * r * 0.6; y = cy + math.sin(hk) * r * 0.45
        dl.ellipse((x - r * 0.45, y - r * 0.4, x + r * 0.45, y + r * 0.4), fill=(255, 255, 255, a), outline=(40, 35, 40, a), width=4)
    for k in range(6):
        hk = k / 6 * 2 * math.pi + g * 2; x = cx + math.cos(hk) * r * 1.2; y = cy + math.sin(hk) * r * 0.9; q = 16
        dl.polygon([(x, y - q), (x + q / 3, y - q / 3), (x + q, y), (x + q / 3, y + q / 3), (x, y + q), (x - q / 3, y + q / 3), (x - q, y), (x - q / 3, y - q / 3)], fill=(255, 220, 60, a))
    img.paste(laag, (0, 0), laag)
def teller_teken(img, hx, hy, S, v):
    d = ImageDraw.Draw(img); s_ = f"DEATHS: {v}"; f = font(FB, 34); b = d.textbbox((0, 0), s_, font=f); w_ = b[2] - b[0] + 34
    y = hy - 150 * S / 1.55 - 30; box = (hx - w_ / 2, y - 28, hx + w_ / 2, y + 26)
    d.rounded_rectangle(box, 14, fill=(34, 30, 52), outline=INK, width=4); d.text((hx, y - 1), s_, font=f, fill=(255, 90, 80), anchor="mm")
    SCHERM.append(s_); STAAT.add("teller"); WACHT.plaats("teller", box, op="beeld"); return box

# ---------- momentwachter + tekstwachter (uit de tabellen) ----------
MW_REGELS = {}
for i, lst in REGEL_DING.items():
    for sp_, plek, t_, w_ in lst: MW_REGELS.setdefault(w_.lower().strip(".,!?"), set()).add(sp_)
MWR = {}
for i, z in enumerate(Z):
    for sp_, plek, t_, w_ in REGEL_DING.get(i, []):
        ws = [x for x in SW if x[0] == i]; k_ = next((q for q, x in enumerate(ws) if _norm(x[1]).startswith(_norm(w_))), 0)
        deel = " ".join(x[1] for x in ws[max(0, k_ - 2):k_ + 2])   # 19 dec: 4 woorden, anders telt "on Mars, your" ook in "die on Mars?! Your"
        MWR.setdefault(deel, []).append(sp_)
    if "Poof" in z[2]:
        ws = [x for x in SW if x[0] == i]
        for q, x in enumerate(ws):
            if x[1].startswith("Poof"): MWR.setdefault(" ".join(y[1] for y in ws[q:q + 3]), []).append("poef")   # 19 dec: rond het woord Poof, niet de eerste 3 woorden
    if "DEATHS:" in z[2]:
        ws = [x for x in SW if x[0] == i]; k_ = next(q for q, x in enumerate(ws) if x[1].startswith("DEATHS"))
        MWR.setdefault(" ".join(x[1] for x in ws[k_:k_ + 2]), []).append("teller")
    for s_, t_ in REGEL_TEKST.get(i, []):
        pass
for (t_d, i) in DOOD:
    w_ = next(w for s_, w in DOODWOORD.items() if Z[i][2].startswith(s_)); ws = [x for x in SW if x[0] == i]
    k_ = next((q for q, x in enumerate(ws) if _norm(x[1]).startswith(_norm(w_))), 0)
    MWR.setdefault(" ".join(x[1] for x in ws[max(0, k_ - 2):k_ + 1]), []).append("you:val")
MW = Momentwachter(SW, {k: sorted(set(v)) for k, v in MWR.items() if k})
ZIE = {}
for pat, sp_, plek in DING:
    if isinstance(plek, tuple) and plek[0] == "decor": continue
    w_ = re.sub(r"\\b|\?|\(|\)|s\?", "", pat.split("|")[0]).strip()
    ZIE.setdefault(w_, []).append(sp_)
TW = Tekstwachter(Z, ZIE, lijf=LIJF)

# ---------- camera: rustig, langzaam inzoomen per zin + zacht deinen ----------
CAMTRACK = []
def _maak_track():
    vorige, t_shot = None, 0.0
    for i in range(int((EIND + 1) * FPS)):
        t = i / FPS; nu = nu_i(t); k = (blok(t)["a"], nu)
        if k != vorige: t_shot = t
        vorige = k; zm = 1.06 + min(0.04, (t - t_shot) * 0.02)
        CAMTRACK.append((W / 2 + math.sin(t * 0.9) * 40, H / 2 + math.sin(t * 0.7) * 16, zm))
_maak_track()
def crop_bij(t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); return (x0, y0, x0 + bw, y0 + bh)

# ---------- frame ----------
TEKST_AAN = True
def frame(t):
    B = blok(t); sc = B["sc"]; nu = nu_i(t); bgn = BGN(sc)
    img = bg(bgn).copy(); WACHT.begin("l-" + bgn, t); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    if sc == "slot": img = Image.blend(img, Image.new("RGB", img.size, (10, 14, 50)), 0.5)
    if sc == "tvstudio" and any(Z[k][2].startswith("Ten million people") and kw(k, "white", -0.1) <= t <= Z[k][1] + 0.3 for k in range(len(Z))):
        img = Image.new("RGB", img.size, (255, 255, 255))
    figs, sp, ri = figuren(t, B, nu)
    if trap_shot(t):   # 20 dec: "Downstairs, the banana peel is still on the step" -> kort shot van de keukentrap met de schil
        img = bg("keuken").copy(); WACHT.begin("l-keuken", t); figs = []; bgn = "keuken"
        ding(img, "banaan", 560, 835, "vloer")
    for nm_, box in DECORBOX.get(bgn, {}).items():
        if any(x[0] == nm_ for x in REGEL_DING.get(ri, [])): WACHT.plaats(nm_, box, op="beeld"); STAAT.add(nm_)
    # 19 dec: wie iets in de hand heeft, houdt de arm ook echt in de 'vast'-stand (anders zweeft het ding naast de hand)
    for sp_, plek, t_, w_ in REGEL_DING.get(ri, []):
        if isinstance(plek, str) and t_ <= t <= Z[ri][1] + 0.5 and figs:
            nms = [f["n"] for f in figs]; n_ = plek.split(":")[1]
            if n_ not in nms: n_ = "you" if "you" in nms else nms[0]
            for f in figs:
                if f["n"] == n_ and plek.startswith("lhand") and "tilt" not in f: f["geb"] = "wijslinks"   # naar links aanbieden (melk naar jou)
                elif f["n"] == n_ and f.get("geb") in (None, "praat") and "tilt" not in f: f["geb"] = "vast"
    koppen = teken_figuren(img, figs, t, sp)
    # voorwerpen van deze regel, vanaf het woord tot het eind van de regel (+0.5 s)
    for sp_, plek, t_, w_ in REGEL_DING.get(ri, []):
        if not (t_ <= t <= Z[ri][1] + 0.5) or (isinstance(plek, tuple) and plek[0] == "decor"): continue
        if sp_ == "sleutel" and "lose the key" in Z[ri][2] and t >= kw(ri, "next"):   # 20 dec beeldcontrole: "You lose the key the next day" -> sleutel weg (poef)
            tv = kw(ri, "next")
            if t - tv < 0.5: wolk(img, 1450, 330, (t - tv) / 0.5, 70)
            continue
        g = (t - t_) / 0.5
        if isinstance(plek, str):
            n_ = plek.split(":")[1]
            if n_ not in koppen: n_ = "you" if "you" in koppen else (next(iter(koppen)) if koppen else None)
            if n_ is None: continue
            c = koppen[n_]; GEB[n_] = GEB.get(n_) or "vast"; hx, hy = rhand(n_, c[3], c[4], c[5], "vast" if GEB[n_] in (None, "praat") else GEB[n_])
            if plek.startswith("lhand"): hx, hy = _handen(n_, c[3], c[4], c[5], "wijslinks")[0][:2]
            box = ding(img, sp_, hx, hy + 30, "hand:" + n_, punt=(hx, hy)); FW.vast(n_, sp_, box, [(hx, hy)])
        elif plek[0] == "vloer": ding(img, sp_, plek[1], 985 - 12 * (1 - min(1, g)) * math.sin(min(1, g) * math.pi), "vloer")
        elif plek[0] == "vlucht":
            tt, tc = kw(ri, "turns"), kw(ri, "crashes", 0.3)
            if t < tt: f = min(1, (t - t_) / max(0.1, tt - t_)); xv, yv, hk = 1500, 950 - 620 * ps.ease(f), 0
            elif t < tc: f = (t - tt) / max(0.1, tc - tt); xv, yv, hk = 1500 + (420 - 1500) * f, 330 + 350 * f ** 4, 135 * min(1, f * 2.5)   # hoog over de hoofden, dan duiken
            else:
                if t - tc < 0.5: wolk(img, 420, 600, (t - tc) / 0.5, 110)
                continue
            ding(img, sp_, xv, yv, "beeld", hoek=hk)
        elif plek[0] == "lucht": ding(img, sp_, plek[1], plek[2] + 10 * math.sin(t * 2.5) + 160 * (1 - ps.ease(g)) * 0, "beeld")
        elif plek[0] == "val":
            yv = plek[2] + (900 - plek[2]) * min(1, g * g); ding(img, sp_, plek[1], yv, "beeld" if g < 1 else "vloer", hoek=-120 * min(1, g))
        elif plek[0] == "hangval":   # 19 dec: hangt boven je tot het woord (bv. "drop"), valt dan pas
            td = kw(ri, plek[3], -0.05)
            if t < td: ding(img, sp_, plek[1], plek[2] + 6 * math.sin(t * 2.5), "beeld")
            else:
                g2 = (t - td) / 0.35; ding(img, sp_, plek[1], plek[2] + (985 - plek[2]) * min(1, g2 * g2), "beeld" if g2 < 1 else "vloer")
        elif plek[0] == "rij":
            x_ = plek[1] + (plek[2] - plek[1]) * min(1, g / 2.4); y_ = plek[3] if len(plek) > 3 else 760   # 19 dec: filmset-auto rijdt over de brug, niet door de mensen
            ding(img, sp_, x_, y_ + 120 * max(0, g / 2.4 - 0.8) ** 2 * 6, "beeld")
    # wolkjes
    for tp, i in POEF:
        if 0 <= t - tp < 0.5 and "you" in dict((p["n"], 1) for p in figs):
            x = dict((p["n"], p["x"]) for p in figs)["you"]; wolk(img, x, Y0 - 230, (t - tp) / 0.5); STAAT.add("poef")
    for td, i in DOOD:
        if 0.45 <= t - td < 0.95 and "you" in dict((p["n"], 1) for p in figs):
            x = dict((p["n"], p["x"]) for p in figs)["you"]; sj = sprong(t); x = sj[0] if sj else x; wolk(img, x + 120, Y0 - 120, (t - td - 0.45) / 0.5, 90)
    if "you" in koppen and teller(t) is not None and sc not in ("slot",) and not (sprong(t) or (0, 0, False))[2] and not op_dak(t):   # 20 dec: tijdens de sprong geen teller (viel boven uit beeld)
        c = koppen["you"]; teller_teken(img, c[0], c[1], c[2], teller(t))
    voor_camera = img
    CROP[0] = crop_bij(t); x0, y0, x1, y1 = CROP[0]; zm = W / (x1 - x0)
    FW.einde(voor_camera, CROP[0], bg(bgn))
    img = img.crop((int(x0), int(y0), int(x1), int(y1))).resize((W, H), Image.BICUBIC)
    GEZICHTEN[:] = [(k_, ((v[0] - x0) * zm, (v[1] - y0) * zm, 62 * v[2] * zm)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        ka = REGEL_KAART.get(ri)
        if ka and Zs(ri) <= t < Zs(ri) + 3.2: kop(img, ka, W / 2, 110, 84, (255, 205, 60), ps.pop((t - Zs(ri)) / 0.3))
        rij = 0
        for s_, t_ in REGEL_TEKST.get(ri, []):
            if t_ <= t <= Z[ri][1] + 0.6:
                y_ = 230 + 95 * rij if ka and t < Zs(ri) + 3.2 else 110 + 95 * rij
                kop(img, s_, W / 2, y_, 70, (255, 255, 255), ps.pop((t - t_) / 0.3)); rij += 1
        if sc == "slot":
            t_v = kw(len(Z) - 2, "Yes", -0.2)
            if t >= t_v: kop(img, "YES OR NO?", W / 2, 140, 110, (255, 205, 60), ps.pop((t - t_v) / 0.3))
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    WACHT.einde({n_: v for n_, v in GEZ.items()})
    TW.zie(t, nu, voorwerpen=WACHT.dit_frame, teksten=list(SCHERM), koppen={k_: (v[0], v[1]) for k_, v in GEZ.items()},
           gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

# ---------- geluid: echte opnames (CC0, ../geluiden); alleen wat je ziet; geen water, geen zoemer ----------
GSR = 48000
def _laad(n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HIER.parent / "geluiden" / f"{n}.mp3"), "-ac", "1", "-ar", str(GSR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy(); return x / (np.abs(x).max() + 1e-6)
def _drukste(x, dur):
    n = min(len(x) - 1, int(dur * GSR)); e = np.convolve(x ** 2, np.ones(GSR // 10), "same")
    best = max(range(0, max(1, len(x) - n), GSR // 20), key=lambda i: e[i:i + n].sum()); return x[best:best + n]
def _fade(x, f=0.04):
    k = min(len(x) // 3, int(f * GSR)); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x
GELUIDEN = []
def geluid():
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    ting = _fade(_drukste(_laad("ting"), 0.5)); plof = _fade(_drukste(_laad("plof"), 0.4))
    for tp, i in POEF: zet_(tp + 0.05, "ting", ting, 0.35, "poef")
    for td, i in DOOD:
        if blok(td + 0.3)["sc"] == Z[i][3] and any(c[0] == "you" for c in CAST.get(Z[i][3], [])): zet_(td + 0.4, "plof", plof, 0.35, "you")
    uit /= max(1, np.abs(uit).max() / 0.9); sf.write(HIER / "sfx.wav", uit, GSR)
def geluidcheck():
    fout = []
    for t, n, zie in GELUIDEN:
        frame(t + 0.1); gezien = {x[0] for x in WACHT.dit_frame} | set(GEZ) | STAAT
        if zie not in gezien: fout.append(f"{t:.1f} s: geluid '{n}' maar '{zie}' is niet in beeld")
    return fout

def langregels():
    fout = []; z0 = Z[0][2].lower()
    if any(w in z0 for w in ("wake up", "7 a.m.", "it's monday morning", "alarm")): fout.append("BEGIN: opening is een ochtendritueel (les 3)")
    if "?" not in Z[-1][2] and "?" not in Z[-2][2]: fout.append("SLOT: laatste zinnen hebben geen keuzevraag (les 7)")
    if EIND < 18 * 60: fout.append(f"LENGTE: {EIND / 60:.1f} min (doel 20-30 min, minimaal 18)")
    return fout

def luidheid(mp4):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return float(I[-1]), float(P[-1])
def luidheid_herstel(mp4):
    li, pk = luidheid(mp4); print(f"LUIDHEID voor: {li:.1f} LUFS, piek {pk:.1f} dB")
    if -15.5 <= li <= -12.5 and pk <= -0.9: return
    tmp = mp4.with_name(mp4.stem + "-tmp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.75:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(tmp)], check=True)
    os.replace(tmp, mp4); li, pk = luidheid(mp4); print(f"LUIDHEID na: {li:.1f} LUFS, piek {pk:.1f} dB")
    if li < -15.5 or pk > -0.9:
        tmp = mp4.with_name(mp4.stem + "-tmp.mp4"); g = -14.0 - li
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.7:level=false",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(tmp)], check=True)
        os.replace(tmp, mp4); li, pk = luidheid(mp4); print(f"LUIDHEID na versterken: {li:.1f} LUFS, piek {pk:.1f} dB")
def momenten(mp4):
    rs = sorted((r for r in MW.ramen if r["a"] is not None and not all(e.startswith("!") for e in r["eisen"])), key=lambda r: r["a"])
    tegels = []
    for r in rs:
        t = min(EIND - 0.1, r["a"] + 0.15 + min(0.5, (r["b"] - r["a"]) * 0.4))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=480:270", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        im = Image.frombytes("RGB", (480, 270), raw); d = ImageDraw.Draw(im); f = font(FS, 18)
        d.rectangle((0, 0, 480, 26), fill=(0, 0, 0)); d.text((4, 3), f"{t:.1f}s {r['deel'][:44]}", font=f, fill=(255, 255, 0)); tegels.append(im)
    k = 4
    for v in range(0, len(tegels), 24):
        dl = tegels[v:v + 24]; rij = math.ceil(len(dl) / k); pl = Image.new("RGB", (480 * k, 270 * rij))
        for i, im in enumerate(dl): pl.paste(im, (480 * (i % k), 270 * (i // k)))
        pl.save(HIER / ("momenten.jpg" if v == 0 else f"momenten-{v // 24}.jpg"), quality=85)
    print("momenten.jpg:", len(tegels), "beelden")

if __name__ == "__main__":
    if "--tekst" in sys.argv:
        for i in range(int(EIND * 3)): frame(i / 3)
        print("TEKSTWACHTER:", TW.schrijf(HIER / "TEKSTWACHTER.md"), "fouten"); print("MOMENTWACHTER:", MW.schrijf(HIER / "MOMENTWACHTER.md"), "fouten")
        print("FIGUURWACHTER:", FW.schrijf(HIER / "FIGUURWACHTER.md"), "fouten"); print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten")
        print("LANGREGELS:", langregels() or "goed"); print("LAYOUT:", sorted(LAYOUT) or "alles past"); sys.exit()
    if "--plaat" in sys.argv:
        ims = [frame(min(EIND - 0.3, z[0] + 0.75 * (z[1] - z[0]))).resize((400, 225)) for z in Z]
        for v in range(0, len(ims), 24):
            pl = Image.new("RGB", (400 * 6, 225 * 4))
            for i, im in enumerate(ims[v:v + 24]): pl.paste(im, (400 * (i % 6), 225 * (i // 6)))
            pl.save(HIER / f"plaat-{v // 24}.jpg", quality=80)
        print("platen", (len(ims) + 23) // 24); print("LAYOUT:", sorted(LAYOUT) or "alles past"); sys.exit()
    if "--luid" in sys.argv: luidheid_herstel(HIER / f"{NAAM_MP4}.mp4"); sys.exit()
    if "--momenten" in sys.argv: momenten(HIER / f"{NAAM_MP4}.mp4"); sys.exit()
    # 18 dec: parallel renderen (één proces = ±20 uur). --deel i n: beeld-stuk i van n (zonder geluid) -> delen/deel_i.mp4.
    # --samen n: stukken aan elkaar + stem/geluid, daarna alle wachters (3 beelden/s, zoals --tekst) en dezelfde nacontroles.
    if "--deel" in sys.argv:
        i_, n_ = int(sys.argv[sys.argv.index("--deel") + 1]), int(sys.argv[sys.argv.index("--deel") + 2])
        N_ = int(EIND * FPS); a_, b_ = N_ * i_ // n_, N_ * (i_ + 1) // n_
        (HIER / "delen").mkdir(exist_ok=True)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(HIER / "delen" / f"deel_{i_:02d}.mp4")], stdin=subprocess.PIPE)
        for i in range(a_, b_):
            p.stdin.write(frame(i / FPS).tobytes())
            if (i - a_) % (FPS * 20) == 0: print(f"deel {i_}: {(i - a_) / FPS:.0f} / {(b_ - a_) / FPS:.0f} s", flush=True)
        p.stdin.close(); p.wait(); print("DEEL KLAAR", i_, flush=True); sys.exit()
    if "--samen" in sys.argv:
        n_ = int(sys.argv[sys.argv.index("--samen") + 1]); naam = f"{NAAM_MP4}.mp4"
        lr = langregels(); print("SHORTREGELS:", "alles goed (lange-video-regels: begin = gekste gevolg, eindvraag in beeld en stem)" if not lr else lr)
        geluid(); gf = geluidcheck(); print("GELUIDCHECK:", gf or "elk geluid hoort bij iets in beeld")
        lijst = HIER / "delen" / "lijst.txt"
        lijst.write_text("".join(f"file 'deel_{i:02d}.mp4'\n" for i in range(n_)), encoding="utf-8")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lijst), "-i", str(HIER / "stem.wav"), "-i", str(HIER / "sfx.wav"),
                        "-filter_complex", "[1:a]apad[v];[2:a]volume=0.45[k];[v][k]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", f"{EIND:.2f}", str(HIER / naam)], check=True)
        for i in range(int(EIND * 3)): frame(i / 3)
        print("LAYOUT:", sorted(LAYOUT) or "alles past")
        print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten (zie SCENEWACHTER.md)")
        print("TEKSTWACHTER:", TW.schrijf(HIER / "TEKSTWACHTER.md"), "fouten (zie TEKSTWACHTER.md)")
        print("MOMENTWACHTER:", MW.schrijf(HIER / "MOMENTWACHTER.md"), "fouten (zie MOMENTWACHTER.md)")
        print("FIGUURWACHTER:", FW.schrijf(HIER / "FIGUURWACHTER.md"), "fouten (zie FIGUURWACHTER.md)")
        blad(HIER / naam, Z, HIER / "TEKSTCONTROLE.jpg", breed=400, hoog=225); print("TEKSTCONTROLE.jpg: per zin begin/midden/eind (zelf nakijken)")
        momenten(HIER / naam); luidheid_herstel(HIER / naam)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HIER / naam), "-vf", "scale=1280:720", "-c:v", "libx264", "-b:v", "1600k",
                        "-c:a", "aac", "-b:a", "128k", str(HIER / f"{NAAM_MP4}-720.mp4")])
        print("KLAAR", naam, round(EIND, 1), "s"); sys.exit()
    tot = EIND; naam = f"{NAAM_MP4}.mp4"
    if "--proef" in sys.argv: tot = min(EIND, float(sys.argv[sys.argv.index("--proef") + 1])); naam = "proef.mp4"
    lr = langregels(); print("SHORTREGELS:", "alles goed (lange-video-regels: begin = gekste gevolg, eindvraag in beeld en stem)" if not lr else lr)
    geluid(); gf = geluidcheck(); print("GELUIDCHECK:", gf or "elk geluid hoort bij iets in beeld")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(HIER / "stem.wav"), "-i", str(HIER / "sfx.wav"), "-filter_complex",
                          "[1:a]apad[v];[2:a]volume=0.45[k];[v][k]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                          "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                          "-t", f"{tot:.2f}", str(HIER / naam)], stdin=subprocess.PIPE)
    for i in range(int(tot * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % (FPS * 20) == 0: print(f"{i / FPS:.0f} / {tot:.0f} s", flush=True)
    p.stdin.close(); p.wait(); print("LAYOUT:", sorted(LAYOUT) or "alles past")
    print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten (zie SCENEWACHTER.md)")
    print("TEKSTWACHTER:", TW.schrijf(HIER / "TEKSTWACHTER.md"), "fouten (zie TEKSTWACHTER.md)")
    print("MOMENTWACHTER:", MW.schrijf(HIER / "MOMENTWACHTER.md"), "fouten (zie MOMENTWACHTER.md)")
    print("FIGUURWACHTER:", FW.schrijf(HIER / "FIGUURWACHTER.md"), "fouten (zie FIGUURWACHTER.md)")
    if naam == f"{NAAM_MP4}.mp4":
        blad(HIER / naam, Z, HIER / "TEKSTCONTROLE.jpg", breed=400, hoog=225); print("TEKSTCONTROLE.jpg: per zin begin/midden/eind (zelf nakijken)")
        momenten(HIER / naam); luidheid_herstel(HIER / naam)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HIER / naam), "-vf", "scale=1280:720", "-c:v", "libx264", "-b:v", "1600k",
                        "-c:a", "aac", "-b:a", "128k", str(HIER / f"{NAAM_MP4}-720.mp4")])
        print("KLAAR", naam, round(EIND, 1), "s")
