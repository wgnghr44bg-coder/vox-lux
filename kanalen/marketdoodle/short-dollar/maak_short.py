"""$1 Every Second-short (29 nov 2026, market-doodle-automaat), staand 1080x1920, 2D pop_short-stijl.
Gebouwd op short-gta/maak_short.py: koude opening (telefoon zoemt, saldo +$1 per seconde), wending rond 15 s (hij stopt nooit met
zoemen), eindvraag in beeld en stem, loop terug naar "your phone buzzes". Alle wachters: tekst, moment, figuur, scène, layout,
geluid, shortregels (met titel), TEKSTCONTROLE.jpg en momenten.jpg.
Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten]  -> short-dollar.mp4"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If You Earned $1 Every Second? 💸"
NAAM_MP4 = "short-dollar"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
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
from lipsync import Lipsync; ps.LIPSYNC = Lipsync(SW)                  # lip sync vast in elke nieuwe video
EIND = Z[-1][1] + 1.4
AUD, SR = sf.read(HIER / "stem.wav", dtype="float32")
if AUD.ndim > 1: AUD = AUD.mean(axis=1)
LAYOUT = set()
def kw(zin, woord, na=0.0):
    for i, w, t0, t1 in SW:
        if i == zin and _norm(w).startswith(_norm(woord)): return t0 + na
    print("LET OP: niet gevonden", zin, woord); LAYOUT.add(f"woord '{woord}' niet gevonden in zin {zin}"); return Z[zin][0] + na
LIJF = {"YOU": "you", "DAD": "dad", "MOM": "mom"}
NAAM = {"you": ("YOU", (255, 215, 60)), "dad": ("DAD", (120, 220, 140)), "mom": ("MOM", (200, 160, 255))}
def luid(t, naam):
    if not any(Z[i][0] <= t <= Z[i][1] and LIJF.get(Z[i][4]) == naam for i in range(len(Z))): return 0.0
    s = AUD[int(t * SR): int((t + 1 / FPS) * SR)]
    return float(min(1.0, np.sqrt((s ** 2).mean()) * 9)) if len(s) else 0.0

# ---------- achtergronden ----------
WACHT = Scenewachter(HIER.parent / "achtergronden.json")
MAAT = json.load(open(HIER.parent / "achtergronden.json", encoding="utf-8"))
BG = {}
def bg(n):
    if n not in BG: BG[n] = Image.open(HIER / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H))
    return BG[n]
def schaal(bgn, naam, y, f=0.92):
    m = MAAT["v-" + bgn]["maat"]; return f * m["k"] * (y - m["horizon"]) / (306 * ps.C[naam].get("groot", 1.0))

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_RICH, I_MIN, I_DADZ, I_STOP = zi("Your phone"), zi("I'm rich"), zi("One minute"), zi("This is the best"), zi("But the phone")
I_MOMZ, I_CANT, I_86, I_SLOT = zi("Turn that"), zi("You can't"), zi("Eighty-six"), zi("So after")
def Zs(i): return Z[i][0] - 0.1
T_60 = kw(I_MIN, "sixty", -0.1); T_BUY = kw(I_MIN, "buy", -0.1)
T_NEVER = kw(I_STOP, "never", -0.1); T_SHAKE = kw(I_STOP, "Even", -0.1)
T_CANT = kw(I_CANT, "can't", -0.15); T_86X = kw(I_CANT, "eighty-six", -0.1)
T_86D = kw(I_86, "Eighty-six", -0.1); T_DAG = kw(I_SLOT, "one", -0.1); T_VRAAG = kw(I_SLOT, "what's", -0.1)
T_AGAIN = kw(I_SLOT, "buzzes", -0.2)
SC = [dict(t=0, naam="woonkamer"), dict(t=Zs(I_MIN), naam="keuken"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"woonkamer": "woonkamer", "keuken": "keuken", "slot": "keuken"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BLIJ = ("I'm rich", "This is the best", "Eighty-six")
BOOS = ("Turn that",)
def emotie(t, nu):
    if nu is None: return None
    tekst = Z[nu][2]
    if any(tekst.startswith(f_) for f_ in BOOS): return "verdriet"
    if any(tekst.startswith(f_) for f_ in BLIJ): return "blij"
    return None
ACTIE = {I_DADZ: "juich", I_MOMZ: "hoofdhanden"}             # papa: eerst juichen, dan handen op de oren

def saldo(t):
    """bank balance: +$1 per seconde. Woonkamer vanaf $1; keuken = één minuut later ($60); slot = één dag later ($86,400)."""
    n = scene(t)["naam"]
    if n == "woonkamer": return 1 + int(t)
    if n == "slot" and t >= T_DAG: return 86400 + int(t - T_DAG)
    return 60 + int(max(0.0, t - T_60))

# ---------- tekst ----------
TEKST_AAN = True; SCHERM = []; GEB = {}; CROP = [None]; LABELS = []; GEZ = {}; GEZICHTEN = []
def kop(img, s, x, y, m, kl, sch):
    SCHERM.append(s)
    f = font(FB, max(8, int(m * sch))); d = ImageDraw.Draw(img); sw = max(4, int(m * sch) // 11)
    b = d.textbbox((0, 0), s, font=f, stroke_width=sw); w, h = b[2] - b[0], b[3] - b[1]
    if x is None: x = 50 + w / 2
    if sch >= 1 and (x - w / 2 < 20 or x + w / 2 > W - 20 or y - h / 2 < 10): LAYOUT.add(f"kop '{s}' valt (deels) buiten beeld")
    if sch >= 1:
        for ln, (a0, b0, a1, b1) in LABELS:
            if x - w / 2 < a1 and x + w / 2 > a0 and y - h / 2 < b1 and y + h / 2 > b0: LAYOUT.add(f"kop '{s}' valt over naamlabel {ln}")
        for gn, (fx, fy, fr) in GEZICHTEN:
            ox = max(x - w / 2, min(fx, x + w / 2)); oy = max(y - h / 2, min(fy, y + h / 2))
            if (ox - fx) ** 2 + (oy - fy) ** 2 < fr ** 2: LAYOUT.add(f"kop '{s}' valt over het gezicht van {gn}")
    d.text((x - w / 2, y - h / 2 + 5), s, font=f, fill=(0, 0, 0), stroke_width=sw, stroke_fill=(0, 0, 0))
    d.text((x - w / 2, y - h / 2), s, font=f, fill=kl, stroke_width=sw, stroke_fill=(20, 20, 30))
def _toon(ws):                                            # getallen op het scherm als cijfers (ondertitel)
    vervang = {"sixty": "60", "ten": "10"}
    uit = []
    for w in ws:
        s = w[1]; kern = s.strip(".,!?").lower()
        if kern in vervang: s = s.replace(s.strip(".,!?"), vervang[kern])
        uit.append([w[0], s, w[2], w[3]])
    return uit
def ondertitel(img, t):
    zi_ = [i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25]
    if not zi_: return
    i = zi_[-1]; ws = _toon([w for w in SW if w[0] == i])
    f = font(FS, 58); d = ImageDraw.Draw(img); stukken, cur = [], []
    for w in ws:
        if cur and sum(d.textlength(v[1].upper() + " ", font=f) for v in cur + [w]) > W - 60: stukken.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 4 or w[1][-1:] in ".?!,:": stukken.append(cur); cur = []
    if cur: stukken.append(cur)
    stuk = next((s for s in stukken if t <= s[-1][3] + 0.1), stukken[-1])
    br = sum(d.textlength(w[1].upper() + " ", font=f) for w in stuk); x = W / 2 - br / 2; y = 1560
    if br > W - 40: LAYOUT.add(f"ondertitel te breed: {' '.join(w[1] for w in stuk)}")
    for w in stuk:
        d.text((x, y), w[1].upper(), font=f, fill=KL["geel"] if w[2] <= t <= w[3] + 0.05 else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(w[1].upper() + " ", font=f)

# ---------- poppetjes ----------
def hoofd(naam, x, y, s, *_):
    S = s * ps.C[naam].get("groot", 1.0); return x, y - 246 * S
HOEK = {"zwaai": (None, 150), "wijs": (None, 100), "vast": (None, 70), "juich": (-160, 160), "duim": (None, 125), "hoofdhanden": (-172, 172),
        "armen-open": (-75, 75), "schrik": (-128, 128)}
def _handen(naam, x, y, s, geb):
    """handpunten van een gebaar (figuurwachter: moeten in beeld zijn)"""
    if geb is None or geb == "rennen": return []
    if isinstance(geb, tuple): hk = (geb[1], geb[2]); g_ = "hoek"
    else: hk = HOEK.get(geb, (None, None)); g_ = geb
    S = s * ps.C[naam].get("groot", 1.0); sch = y - 175 * S; uit = []
    for kant, h in ((-1, hk[0]), (1, hk[1])):
        if h is None: continue
        L_ = 82 * S * ps.ARMLANG.get(naam, 1.0)
        uit.append((x + kant * 44 * S + math.sin(math.radians(h)) * L_, sch + math.cos(math.radians(h)) * L_, g_))
    return uit
def teken(img, figs, t, nu):                                # figs: (naam, x, y, s, gebaar, kijk, loop)
    koppen = {}
    sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
    for naam, x, y, s, geb, kijk, loop in figs:
        if sp == naam and nu in ACTIE and geb != "vast": geb = ACTIE[nu]
        emo = emotie(t, nu) if (sp is None or naam == sp) else None
        laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        hx, hy = ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=luid(t, naam), knipper=(t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                             verbaasd=False, boos=emo == "verdriet", gebaar=geb if loop is None else "rennen")
        laag = laag.resize((W, H), Image.LANCZOS); img.paste(laag, (0, 0), laag)
        koppen[naam] = (hx, hy); S = s * ps.C[naam].get("groot", 1)
        GEZ[naam] = (*hoofd(naam, x, y, s), S); GEB[naam] = "rennen" if loop is not None else geb
        WACHT.persoon(naam, y, 306 * S)
        kx, ky = hoofd(naam, x, y, s); lijf = (x - 48 * S, y - 197 * S, x + 48 * S, y - 92 * S)
        FW.figuur(naam, laag, (kx, ky, 60 * S), lijf, _handen(naam, x, y, s, GEB[naam]), kleur=ps.C[naam]["shirt"], diepte=y)
    return koppen
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- telefoon, saldo, pizza's ----------
STAAT = set(); TEL = [None]
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def zoemt(t):
    """sterkte van het zoemen: elke seconde een tik; vanaf "never stops" (en bij "buzzes again") zoemt hij onophoudelijk"""
    if T_NEVER <= t < Z[I_MOMZ][1] + 0.3 or T_AGAIN <= t: return 1.0
    return max(0.0, 1 - (t % 1.0) / 0.4)
def telefoon(img, naam, x, y, s, geb, t):
    """telefoon in de linkerhand van naam (hand = punt uit _handen), trilt en zoemt"""
    S = s * ps.C[naam].get("groot", 1.0); hx, hy = _handen(naam, x, y, s, geb)[0][:2]
    z = zoemt(t); dx = math.sin(t * 90) * 3 * S / 2.7 * (0.4 + z)
    w, h = 30 * S, 52 * S; cx, cy = hx + dx, hy - h * 0.28
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    WACHT.plaats("telefoon", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "telefoon", box, [(hx, hy)])
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, int(7 * S), fill=(35, 35, 45), outline=INK, width=max(3, int(2 * S)))
    d.rounded_rectangle((box[0] + 3 * S, box[1] + 5 * S, box[2] - 3 * S, box[3] - 5 * S), int(4 * S), fill=(110, 220, 140))
    f = font(FB, max(10, int(20 * S))); tw = d.textlength("$", font=f); d.text((cx - tw / 2, cy - 14 * S), "$", font=f, fill=(255, 255, 255))
    if z > 0.05:                                          # trillijntjes aan beide kanten
        STAAT.add("buzz")
        for k in (-1, 1):
            for r_ in (1, 2):
                a0 = cx + k * (w / 2 + 6 * S * r_); hh = h * (0.18 + 0.1 * r_) * (0.6 + 0.4 * z)
                d.arc((a0 - 6 * S * r_, cy - hh, a0 + 6 * S * r_, cy + hh), 300 if k > 0 else 120, 60 if k > 0 else 240, fill=INK, width=max(3, int(2.2 * S)))
    TEL[0] = (cx, cy, h)
def saldo_kaart(img, t):
    """bank-app bovenin (grafiek, schermruimte): BANK BALANCE + bedrag, met +$1 elke seconde"""
    x0, y0, x1, y1 = 250, 40, 830, 250                      # compact: koppen eronder blijven boven de hoofden
    c0, c1, c2, c3 = CROP[0]; z_ = W / (c2 - c0)                   # in wereld-coördinaten melden (de tekstwachter rekent met de camera-uitsnede)
    WACHT.plaats("saldo", (c0 + x0 / z_, c1 + y0 / z_, c0 + x1 / z_, c1 + y1 / z_), op="beeld"); d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0 + 6, y0 + 10, x1 + 6, y1 + 10), 34, fill=(0, 0, 0))
    d.rounded_rectangle((x0, y0, x1, y1), 34, fill=(255, 255, 255), outline=INK, width=7)
    d.rounded_rectangle((x0 + 7, y0 + 7, x1 - 7, y0 + 70), 28, fill=(46, 170, 90))
    f = font(FB, 40); s = "BANK BALANCE"; d.text((540 - d.textlength(s, font=f) / 2, y0 + 12), s, font=f, fill=(255, 255, 255))
    v = f"${saldo(t):,}"; SCHERM.append(v)
    f = font(FB, 104 if len(v) < 8 else 94); tw = d.textlength(v, font=f); d.text((540 - tw / 2, y0 + 72), v, font=f, fill=INK)
    u = t % 1.0
    if u < 0.75:                                          # +$1 stijgt op uit de kaart
        STAAT.add("plus1"); a = ps.ease(u / 0.75); f = font(FB, 62); s = "+$1"; d = ImageDraw.Draw(img)
        d.text((x1 - 40, y1 - 40 - 70 * a), s, font=f, fill=KL["groen"], stroke_width=6, stroke_fill=INK)
PIZZA_X, PIZZA_Y, PB, PH = 118, 1170, 170, 22             # 0,4 m x 5 cm op deze diepte (422 px/m)
def pizzas(img, t):
    if t < T_BUY: return
    n = min(10, 1 + int((t - T_BUY) / 0.07)); d = ImageDraw.Draw(img); schud = t >= T_SHAKE
    top = PIZZA_Y - n * PH; WACHT.plaats("pizza", (PIZZA_X - PB / 2 - 10, top - 10, PIZZA_X + PB / 2 + 10, PIZZA_Y), op="vloer")
    if schud: STAAT.add("pizza-schudt")
    f = font(FB, 17)
    for k in range(n):
        u = min(1.0, (t - T_BUY - k * 0.07) / 0.15); val = (1 - u) * 90
        dx = math.sin(t * 47 + k * 1.9) * 9 if schud else 0; dy = abs(math.sin(t * 31 + k)) * 4 if schud else 0
        yb = PIZZA_Y - k * PH - val - dy; x0 = PIZZA_X - PB / 2 + dx
        d.rectangle((x0, yb - PH, x0 + PB, yb), fill=(222, 178, 118), outline=INK, width=4)
        d.line((x0 + 6, yb - PH + 7, x0 + PB - 6, yb - PH + 7), fill=(240, 205, 150), width=3)
        s = "PIZZA"; d.text((x0 + PB / 2 - d.textlength(s, font=f) / 2, yb - PH + 5), s, font=f, fill=(200, 40, 40))
    if schud:                                             # schudlijntjes naast de stapel
        for k in (-1, 1):
            xx = PIZZA_X + k * (PB / 2 + 22)
            for j in range(3): d.line((xx, top + 40 + j * 70, xx + k * 16, top + 60 + j * 70), fill=INK, width=5)

# ---------- scènes ----------
Y, Y_W = 1180, 1680                                       # keuken iets verder weg: twee poppetjes ruim naast elkaar (camera niet te dichtbij)
def you_geb(t):
    if Z[I_RICH][0] - 0.1 <= t < Z[I_RICH][1] + 0.3: return "juich"
    if T_CANT <= t < T_CANT + 1.3: return "hoofdhanden"
    if T_86D <= t < Z[I_86][1] + 0.3: return "juich"
    return ("hoek", -30, 16)                              # telefoon in de linkerhand (rechterhand blijft in beeld)
def figuren(n, t):
    if n == "woonkamer": return [("you", 540, Y_W, schaal("woonkamer", "you", Y_W), you_geb(t), 0.25, None)]
    s = lambda naam: schaal("keuken", naam, Y)
    return [("dad", 330, Y, s("dad"), None, 0.7, None), ("you", 770, Y, s("you"), you_geb(t), -0.5, None)]

# ---------- camera ----------
def _doel(t):
    sc = scene(t); n = sc["naam"]
    if n == "woonkamer": return 540, 1390, 1.36 - 0.1 * ps.ease(min(1, t / 2.5))
    return 540, 1000, 1.0 + min(0.05, (t - sc["t"]) * 0.01)
CAMTRACK = []
def _maak_track():
    cx, cy, zm = _doel(0); vorige = None
    for i in range(int((EIND + 1) * FPS)):
        t = i / FPS; dx, dy, dz = _doel(t); n = scene(t)["naam"]
        if n != vorige or t < 2.6: cx, cy, zm = dx, dy, dz
        else: cx += (dx - cx) * 0.08; cy += (dy - cy) * 0.08; zm += (dz - zm) * 0.08
        CAMTRACK.append((cx, cy, zm)); vorige = n
_maak_track()
def camera(img, t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); CROP[0] = (x0, y0, x0 + bw, y0 + bh)
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.LANCZOS)

ZIE = {"phone": ["telefoon"], "bank balance": ["saldo"], "one dollar": ["saldo"], "sixty dollars": ["tekst:$60"], "dad": ["dad"],
       "pizzas": ["pizza"], "one minute later": ["tekst:1 MINUTE LATER"], "times a day": ["tekst:x86,400 A DAY"], "one day": ["tekst:1 DAY LATER"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"your phone buzzes every second": ["telefoon", "buzz"], "bank balance goes up by one dollar": ["saldo", "plus1"],
                        "i'm rich i'm so rich": ["you:juich"], "one minute later": ["tekst:1 MINUTE LATER"], "sixty dollars": ["tekst:$60"],
                        "buy dad ten pizzas": ["pizza", "dad"], "this is the best day of my life": ["dad:juich"],
                        "never stops buzzing": ["buzz", "tekst:BZZZ!"], "even the pizzas start shaking": ["pizza-schudt"],
                        "turn that thing off": ["dad:hoofdhanden", "buzz"], "you can't": ["you:hoofdhanden"],
                        "eighty-six thousand four hundred times a day": ["tekst:x86,400 A DAY"],
                        "eighty-six thousand dollars though": ["you:juich", "tekst:= $86,400 A DAY"], "after one day": ["tekst:1 DAY LATER"],
                        "what's the first thing you're buying": ["tekst:YOU'RE BUYING?"], "your phone buzzes again": ["buzz", "telefoon"],
                        "this is the best": ["!you:juich"], "turn that": ["!you:juich"]})
EIND_VRAAG = "WHAT'S THE FIRST THING YOU'RE BUYING?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "keuken" and t < SC[1]["t"] + 2.6: k.append(("1 MINUTE LATER", W / 2, 318, 76, KL["geel"], ps.pop((t - SC[1]["t"]) / 0.3)))
    if T_NEVER <= t < Z[I_MOMZ][1] + 0.3: k.append(("BZZZ!", W / 2 + 20 * math.sin(t * 40), 318, 92, (235, 60, 60), ps.pop((t - T_NEVER) / 0.25)))
    if n == "keuken" and T_86X <= t: k.append(("x86,400 A DAY", W / 2, 318, 84, KL["geel"], ps.pop((t - T_86X) / 0.3)))
    if n == "keuken" and T_86D <= t: k.append(("= $86,400 A DAY", W / 2, 1330, 80, KL["groen"], ps.pop((t - T_86D) / 0.3)))
    if n == "slot" and T_DAG <= t < T_VRAAG + 0.2: k.append(("1 DAY LATER", W / 2, 318, 84, KL["geel"], ps.pop((t - T_DAG) / 0.3)))
    if n == "slot" and T_AGAIN <= t: k.append(("BZZZ!", W / 2 + 20 * math.sin(t * 40), 318, 92, (235, 60, 60), ps.pop((t - T_AGAIN) / 0.25)))
    if t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3)
        k += [("WHAT'S THE FIRST THING", W / 2, 1300, 70, (255, 255, 255), p_), ("YOU'RE BUYING?", W / 2, 1400, 84, KL["geel"], p_)]
    return k

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2)
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("v-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    if n != "woonkamer": pizzas(img, t_b)
    figs = figuren(n, t_b); koppen = teken(img, figs, t_b, nu)
    y_ = [f for f in figs if f[0] == "you"][0]; telefoon(img, "you", y_[1], y_[2], y_[3], GEB["you"], t_b)
    voor_camera = img
    img = camera(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        saldo_kaart(img, t_b)
        kk = koppen_nu(t_b)
        if not [k for k in kk if k[2] < 700]:              # naamlabels alleen als er geen kop bovenin staat (LAYOUT)
            for naam, (hx_, top_) in koppen.items():
                tekst, kl = NAAM[naam]; X = (hx_ - cx0) * zm_; Yl = (top_ - cy0) * zm_
                ps.W, ps.H = W, H; ps.label(img, tekst, X, Yl - 45, kl, 0.55)
                bw_ = 14 * len(tekst) + 40; LABELS.append((tekst, (X - bw_ / 2, Yl - 70, X + bw_ / 2, Yl - 20)))
        for s, x, y, m, kl, sch in kk: kop(img, s, x, y, m, kl, sch)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=WACHT.dit_frame, teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()},
           gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

# ---------- geluid: echte opnames (CC0, ../geluiden); alleen wat je ziet ----------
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
    tril = _fade(_drukste(_laad("trillen"), 0.35)); tril_lang = _fade(_drukste(_laad("trillen"), 1.0))
    for s_ in range(int(EIND)):                                         # elke seconde zoemt de telefoon (zacht; luider als hij niet stopt)
        if T_NEVER - 0.5 <= s_ < Z[I_MOMZ][1] or s_ >= T_AGAIN - 0.5: continue
        zet_(s_ + 0.02, "zoem", tril, 0.22, "telefoon")
    for q in np.arange(T_NEVER, Z[I_MOMZ][1], 1.0): zet_(q, "zoem", tril_lang, 0.4, "telefoon")
    zet_(T_AGAIN, "zoem", tril_lang, 0.45, "telefoon")
    kas = _fade(_drukste(_laad("kassa"), 0.6))
    zet_(0.05, "kassa", kas, 0.35, "saldo"); zet_(T_86D, "kassa", kas, 0.45, "saldo"); zet_(T_DAG, "kassa", kas, 0.4, "saldo")
    plof = _fade(_drukste(_laad("plof"), 0.25))
    for k in range(0, 10, 3): zet_(T_BUY + k * 0.07 + 0.15, "plof", plof, 0.35, "pizza")
    uit /= max(1, np.abs(uit).max() / 0.9); sf.write(HIER / "sfx.wav", uit, GSR)
def geluidcheck():
    fout = []
    for t, n, zie in GELUIDEN:
        frame(t + 0.15); gezien = {x[0] for x in WACHT.dit_frame} | set(GEZ)
        if zie not in gezien: fout.append(f"{t:.1f} s: geluid '{n}' maar '{zie}' is niet in beeld")
    return fout

def momenten(mp4):
    """momenten.jpg: één beeld per gecontroleerd zinsdeel, precies op het spreekmoment (zelf nakijken)"""
    rs = sorted((r for r in MW.ramen if r["a"] is not None and not all(e.startswith("!") for e in r["eisen"])), key=lambda r: r["a"])
    tegels = []
    for r in rs:
        t = min(EIND - 0.1, r["a"] + 0.15 + min(0.5, (r["b"] - r["a"]) * 0.4))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=270:480", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        im = Image.frombytes("RGB", (270, 480), raw); d = ImageDraw.Draw(im); f = font(FS, 18)
        d.rectangle((0, 0, 270, 48), fill=(0, 0, 0)); d.text((4, 2), f"{t:.1f}s {r['deel'][:26]}", font=f, fill=(255, 255, 0)); d.text((4, 24), r["deel"][26:52], font=f, fill=(255, 255, 0))
        tegels.append(im)
    k = 6; rij = math.ceil(len(tegels) / k); pl = Image.new("RGB", (270 * k, 480 * rij))
    for i, im in enumerate(tegels): pl.paste(im, (270 * (i % k), 480 * (i // k)))
    pl.save(HIER / "momenten.jpg", quality=85); print("momenten.jpg:", len(tegels), "beelden")

if __name__ == "__main__":
    if "--tekst" in sys.argv:
        for i in range(int(EIND * 6)): frame(i / 6)
        print("TEKSTWACHTER:", TW.schrijf(HIER / "TEKSTWACHTER.md"), "fouten (zie TEKSTWACHTER.md)")
        print("MOMENTWACHTER:", MW.schrijf(HIER / "MOMENTWACHTER.md"), "fouten (zie MOMENTWACHTER.md)")
        print("FIGUURWACHTER:", FW.schrijf(HIER / "FIGUURWACHTER.md"), "fouten (zie FIGUURWACHTER.md)")
        print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten"); print("LAYOUT:", sorted(LAYOUT) or "alles past"); sys.exit()
    if "--plaat" in sys.argv:
        ims = [frame(min(EIND - 0.3, z[0] + 0.7 * (z[1] - z[0]))).resize((270, 480)) for z in Z] + [frame(0.3).resize((270, 480))]
        pl = Image.new("RGB", (270 * 5, 480 * 2)); [pl.paste(im, (270 * (i % 5), 480 * (i // 5))) for i, im in enumerate(ims)]
        pl.save(HIER / "plaat.jpg", quality=85); print("plaat.jpg"); print("LAYOUT:", sorted(LAYOUT) or "alles past")
        print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten"); sys.exit()
    if "--momenten" in sys.argv:
        momenten(HIER / f"{NAAM_MP4}.mp4"); sys.exit()
    from shortregels import controleer
    frame(0.3); start = sorted({x[0] for x in WACHT.dit_frame}); frame(EIND - 1.0)
    sr = controleer(Z, EIND, voorwerpen_bij_start=start, woorden=SW, teksten_eind=list(EINDTEKSTEN), titel=TITEL); print("SHORTREGELS:", sr or "alles goed", "| eerste beeld:", start)
    geluid(); gf = geluidcheck(); print("GELUIDCHECK:", gf or "elk geluid hoort bij iets in beeld")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(HIER / "stem.wav"), "-i", str(HIER / "sfx.wav"), "-filter_complex",
                          "[1:a]apad[v];[2:a]volume=0.45[k];[v][k]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                          "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                          "-t", f"{EIND:.2f}", str(HIER / f"{NAAM_MP4}.mp4")], stdin=subprocess.PIPE)
    for i in range(int(EIND * FPS)): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("LAYOUT:", sorted(LAYOUT) or "alles past")
    print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten (zie SCENEWACHTER.md)")
    print("TEKSTWACHTER:", TW.schrijf(HIER / "TEKSTWACHTER.md"), "fouten (zie TEKSTWACHTER.md)")
    print("MOMENTWACHTER:", MW.schrijf(HIER / "MOMENTWACHTER.md"), "fouten (zie MOMENTWACHTER.md)")
    print("FIGUURWACHTER:", FW.schrijf(HIER / "FIGUURWACHTER.md"), "fouten (zie FIGUURWACHTER.md)")
    blad(HIER / f"{NAAM_MP4}.mp4", Z, HIER / "TEKSTCONTROLE.jpg"); print("TEKSTCONTROLE.jpg: per zin begin/midden/eind (zelf nakijken)")
    momenten(HIER / f"{NAAM_MP4}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HIER / f"{NAAM_MP4}.mp4"), "-vf", "scale=720:1280", "-c:v", "libx264", "-b:v", "1100k",
                    "-c:a", "aac", "-b:a", "128k", str(HIER / f"{NAAM_MP4}-720.mp4")])
    print("KLAAR", f"{NAAM_MP4}.mp4", round(EIND, 1), "s")
