"""What If You Opened One Present Every Hour Until Christmas?-short (21 dec 2026, market-doodle-automaat-2, account NIEUW), staand 1080x1920,
gebouwd op short-inventaris/maak_short.py (alle wachters). Kerst over 4 dagen (HYPE-NU C, Ask Studio 21 dec).
Opbouw (ladder): slaapkamer (96 cadeaus regenen neer, 1/96, sokken, 3 uur 's nachts wekker, mama in de deur) -> keuken (papierberg over de koelkast, papa)
-> voortuin (toren lege dozen hoger dan het huis, buurman in de schaduw) -> straat (oud-papierwagen kijkt en rijdt weg) -> wending: kerstochtend,
mama geeft er nog één (97?!) -> NO MORE PRESENTS! -> slot: WOULD YOU LAST ALL 96? + loop naar "Starting now".
Teller bovenin = de regel (cadeaus x/96).
Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops, ImageFont
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If You Opened One Present Every Hour? 🎁"
NAAM_MP4 = "short-cadeaus"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["buur"] = dict(ps.C["fdad"], shirt=(90, 150, 90), broek=(60, 50, 40))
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
EIND = Z[-1][1] + 0.55   # 18 dec: korter naslot (short max 42 s)
AUD, SR = sf.read(HIER / "stem.wav", dtype="float32")
if AUD.ndim > 1: AUD = AUD.mean(axis=1)
LAYOUT = set()
def kw(zin, woord, na=0.0, n=1):
    k = 0
    for i, w, t0, t1 in SW:
        if i == zin and _norm(w).startswith(_norm(woord)):
            k += 1
            if k == n: return t0 + na
    print("LET OP: niet gevonden", zin, woord); LAYOUT.add(f"woord '{woord}' niet gevonden in zin {zin}"); return Z[zin][0] + na
LIJF = {"MOM": "mom", "DAD": "dad", "BUUR": "buur", "YOU": "you"}
NAAMTEKST = {"you": "YOU", "mom": "MOM", "dad": "DAD", "buur": "NEIGHBOR"}
def luid(t, naam):
    if not any(Z[i][0] <= t <= Z[i][1] and LIJF.get(Z[i][4]) == naam for i in range(len(Z))): return 0.0
    s = AUD[int(t * SR): int((t + 1 / FPS) * SR)]
    return float(min(1.0, np.sqrt((s ** 2).mean()) * 9)) if len(s) else 0.0

def los(im, tol=30):
    im = im.convert("RGB"); w, h = im.size; m = im.copy()
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): ImageDraw.floodfill(m, p, (255, 0, 255), thresh=tol)
    a = Image.eval(ImageChops.difference(m, Image.new("RGB", m.size, (255, 0, 255))).convert("L"), lambda v: 255 if v > 8 else 0)
    out = im.convert("RGBA"); out.putalpha(a); return out.crop(a.getbbox())
SPR = {}
def sprite(n, breed, spiegel=False):
    k = (n, int(breed), spiegel)
    if k not in SPR:
        im = los(Image.open(HIER / "spr" / "afbeeldingen" / f"{n}.png"))
        im = im.resize((max(1, int(breed)), max(1, int(im.height * breed / im.width))), Image.LANCZOS)
        SPR[k] = im.transpose(Image.FLIP_LEFT_RIGHT) if spiegel else im
    return SPR[k]


# ---------- achtergronden ----------
WACHT = Scenewachter(HIER.parent / "achtergronden.json")
MAAT = json.load(open(HIER.parent / "achtergronden.json", encoding="utf-8"))
BG = {}
def bg(n):
    if n not in BG: BG[n] = Image.open(HIER / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H))
    return BG[n]
def schaal(bgn, naam, y, f=0.85):
    m = MAAT["r-cad-" + bgn]["maat"]; return f * m["k"] * (y - m["horizon"]) / (306 * ps.C[naam].get("groot", 1.0))
POS = json.loads((HIER / "pos.json").read_text(encoding="utf-8"))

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
def ondertitel(img, t):
    zi_ = [i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25]
    if not zi_: return
    i = zi_[-1]; ws = [w for w in SW if w[0] == i]
    f = font(FS, 58); d = ImageDraw.Draw(img); stukken, cur = [], []
    for w in ws:
        if cur and sum(d.textlength(v[1].upper() + " ", font=f) for v in cur + [w]) > W - 60: stukken.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 4 or w[1][-1:] in ".?!,:": stukken.append(cur); cur = []
    if cur: stukken.append(cur)
    stuk = next((s for s in stukken if t <= s[-1][3] + 0.1), stukken[-1])
    br = sum(d.textlength(w[1].upper() + " ", font=f) for w in stuk); x = W / 2 - br / 2; y = 1600
    if br > W - 40: LAYOUT.add(f"ondertitel te breed: {' '.join(w[1] for w in stuk)}")
    for w in stuk:
        d.text((x, y), w[1].upper(), font=f, fill=KL["geel"] if w[2] <= t <= w[3] + 0.05 else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(w[1].upper() + " ", font=f)

# ---------- poppetjes ----------
def hoofd(naam, x, y, s, *_):
    S = s * ps.C[naam].get("groot", 1.0); return x, y - 246 * S
HOEK = {"nee": (None, None), "wijslinks": (-100, None), "zwaai": (None, 150), "wijs": (None, 100), "vast": (None, 70), "duim": (None, 125),
        "hoofdhanden": (-172, 172), "armen-open": (-75, 75), "schrik": (-128, 128), "praat": (-25, 30), "heupen": (None, None)}
def _handen(naam, x, y, s, geb):
    if geb is None or geb == "rennen": return []
    if isinstance(geb, tuple): hk = (geb[1], geb[2]); g_ = "hoek"
    else: hk = HOEK.get(geb, (None, None)); g_ = geb
    S = s * ps.C[naam].get("groot", 1.0); sch = y - 175 * S; uit = []
    for kant, h in ((-1, hk[0]), (1, hk[1])):
        if h is None: continue
        L_ = 82 * S * ps.ARMLANG.get(naam, 1.0)
        uit.append((x + kant * 44 * S + math.sin(math.radians(h)) * L_, sch + math.cos(math.radians(h)) * L_, g_))
    return uit
def rhand(naam, x, y, s, geb):
    h = _handen(naam, x, y, s, geb); return h[-1][:2]
def lhand(naam, x, y, s, geb):
    h = _handen(naam, x, y, s, geb); return h[0][:2]

GROND = {}
def teken(img, figs, t, nu):                                # figs: (naam, x, y, s, gebaar, kijk, loop)
    for naam, x, y, s, geb, kijk, loop in figs:
        laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=luid(t, naam), knipper=(t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                    verbaasd=VERBAASD(naam, t), boos=BOOS(naam, t), gebaar=geb if loop is None else "rennen")
        laag = laag.resize((W, H), Image.LANCZOS)
        img.paste(laag, (0, 0), laag)
        S = s * ps.C[naam].get("groot", 1)
        GEZ[naam] = (*hoofd(naam, x, y, s), S); GEB[naam] = "rennen" if loop is not None else (("hoek" if isinstance(geb, tuple) else geb))
        WACHT.persoon(naam, GROND.get(naam, y), 306 * S)
        kx, ky = hoofd(naam, x, y, s); lijf = (x - 48 * S, y - 197 * S, x + 48 * S, y - 92 * S)
        FW.figuur(naam, laag, (kx, ky, 60 * S), lijf, _handen(naam, x, y, s, geb if loop is None else "rennen"), kleur=ps.C[naam]["shirt"], diepte=y)
from figuurwachter import Figuurwachter
FW = Figuurwachter()


# ---------- dozen (zelf getekend, als sprite op wit) ----------
DOOSKL = [((220, 60, 60), (255, 215, 80)), ((60, 140, 220), (240, 70, 70)), ((70, 170, 90), (255, 255, 255)), ((240, 170, 40), (60, 120, 210)),
          ((170, 90, 200), (255, 215, 80)), ((255, 255, 255), (220, 50, 60))]
def _maak_dozen():
    """cadeaudozen (dicht, met lint en strik) en lege dozen (open bovenkant, karton) als png op wit, voor sprite()"""
    uit = HIER / "spr" / "afbeeldingen"
    for k, (kl, lint) in enumerate(DOOSKL):
        p = uit / f"doos{k}.png"
        if not p.exists():
            im = Image.new("RGB", (300, 300), (255, 255, 255)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((40, 110, 260, 280), 10, fill=kl, outline=INK, width=8)
            d.rectangle((136, 110, 164, 280), fill=lint, outline=INK, width=4); d.rectangle((40, 182, 260, 208), fill=lint, outline=INK, width=4)
            d.rounded_rectangle((28, 86, 272, 124), 8, fill=kl, outline=INK, width=8); d.rectangle((136, 86, 164, 124), fill=lint, outline=INK, width=4)
            d.ellipse((92, 40, 152, 92), fill=lint, outline=INK, width=6); d.ellipse((148, 40, 208, 92), fill=lint, outline=INK, width=6)
            im.save(p)
        p = uit / f"leeg{k}.png"
        if not p.exists():
            im = Image.new("RGB", (300, 260), (255, 255, 255)); d = ImageDraw.Draw(im)
            d.polygon([(40, 70), (260, 70), (240, 40), (60, 40)], fill=(150, 100, 60), outline=INK, width=6)        # binnenkant (open)
            d.rounded_rectangle((40, 70, 260, 240), 8, fill=(205, 160, 105), outline=INK, width=8)                 # karton
            d.line((40, 70, 10, 30), fill=INK, width=8); d.line((260, 70, 290, 30), fill=INK, width=8)               # flappen
            d.polygon([(40, 70), (10, 30), (60, 40)], fill=(225, 185, 130), outline=INK); d.polygon([(260, 70), (290, 30), (240, 40)], fill=(225, 185, 130), outline=INK)
            d.rectangle((40, 120, 260, 136), fill=kl, outline=INK, width=3)                                         # restje lint
            im.save(p)
_maak_dozen()

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_SOK, I_WEK, I_MOM, I_KEUK, I_DAD = zi("Starting now"), zi("Hour one"), zi("At three"), zi("Can you"), zi("By hour twenty"), zi("Has anyone")
I_TUIN, I_BUUR, I_STR, I_KERST, I_MERRY, I_NEE, I_SLOT = zi("By hour fifty"), zi("Kid"), zi("By hour eighty"), zi("Then it"), zi("Merry"), zi("No more"), zi("Would you")
def Zs(i): return Z[i][0] - 0.1
T_OPEN1 = kw(I_OPEN, "open", -0.1); T_96 = kw(I_OPEN, "ninety", -0.2)
T_SOK1 = kw(I_SOK, "socks", -0.25); T_TWEE = kw(I_SOK, "two", -0.1); T_SOK2 = kw(I_SOK, "socks", -0.25, n=2)
T_ALARM = kw(I_WEK, "alarm", -0.2); T_UNWRAP = kw(I_WEK, "unwrap", -0.15); T_UNWRAP2 = kw(I_MOM, "unwrap", -0.15)   # 21 dec: je pakt nog uit terwijl mama klaagt
T_PAPIER = kw(I_KEUK, "paper", -0.2); T_FRIDGE = kw(I_DAD, "fridge", -0.3)
T_TALLER = kw(I_TUIN, "taller", -0.3); T_SUN = kw(I_BUUR, "sun", -0.4)
T_TRUCK = kw(I_STR, "truck", -0.3); T_LOOK = kw(I_STR, "look", -0.2); T_LEAVES = kw(I_STR, "leaves", -0.25)
T_HANDS = kw(I_KERST, "hands", -0.2); T_MEER = kw(I_KERST, "more", -0.1)
T_VRAAG = kw(I_SLOT, "last", -0.4)
SC = [dict(t=0, naam="slaap"), dict(t=Zs(I_KEUK), naam="keuken"), dict(t=Zs(I_TUIN), naam="tuin"), dict(t=Zs(I_STR), naam="straat"),
      dict(t=Zs(I_KERST), naam="kamer"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"slaap": "slaap", "keuken": "keuken", "tuin": "tuin", "straat": "straat", "kamer": "kamer", "slot": "kamer"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
def VERBAASD(naam, t):
    if naam == "you" and (T_ALARM <= t < Zs(I_MOM) or T_MEER <= t < Zs(I_NEE) or T_LOOK <= t < Zs(I_KERST)): return True
    if naam == "dad" and Zs(I_DAD) <= t: return True
    return False
def BOOS(naam, t):
    if naam == "mom" and Zs(I_MOM) <= t < Zs(I_KEUK): return True
    if naam == "buur" and Zs(I_BUUR) <= t: return True
    if naam == "you" and Zs(I_NEE) <= t < Zs(I_SLOT): return True
    return False

# ---------- teller (de regel) ----------
def _lerp(t, t0, a, b, d=0.9): return int(round(a + (b - a) * ps.ease((t - t0) / d)))
def teller(t):
    if t < T_OPEN1: return 0
    if t < T_TWEE: return 1
    if t < T_ALARM: return 2
    if t < Zs(I_KEUK): return 3
    if t < Zs(I_TUIN): return _lerp(t, Zs(I_KEUK), 3, 20)
    if t < Zs(I_STR): return _lerp(t, Zs(I_TUIN), 20, 50)
    if t < Zs(I_KERST): return _lerp(t, Zs(I_STR), 50, 80)
    if t < T_MEER: return _lerp(t, Zs(I_KERST), 80, 96, 0.7)
    return 97
def hud(img, t):
    d = ImageDraw.Draw(img); p = ps.ease(t / 0.35); n = teller(t); te_veel = n > 96
    y0 = 40 - (1 - p) * 320; bx = (60, y0, W - 60, y0 + 200)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 28, fill=(0, 0, 0)); d.rounded_rectangle(bx, 28, fill=(34, 30, 52), outline=INK, width=6)
    s_ = sprite("doos0", 110); img.paste(s_, (int(bx[0] + 30), int(bx[1] + 100 - s_.height / 2)), s_)
    titel = f"{n}/96" + ("?!" if te_veel else ""); flits_ = te_veel and int(t * 6) % 2 == 0
    d.text((bx[0] + 165, bx[1] + 62), "PRESENTS", font=font(FB, 40), fill=(255, 215, 80), anchor="lm", stroke_width=3, stroke_fill=INK)
    d.text((bx[0] + 165, bx[1] + 128), titel, font=font(FB, 76), fill=(255, 80, 70) if te_veel else (255, 255, 255), anchor="lm", stroke_width=4, stroke_fill=INK)
    bb = (bx[0] + 520, bx[1] + 108, bx[2] - 36, bx[1] + 148)                                  # voortgangsbalk
    d.rounded_rectangle(bb, 16, fill=(70, 64, 96), outline=(255, 255, 255), width=3)
    f_ = min(1.0, n / 96); 
    if f_ > 0: d.rounded_rectangle((bb[0], bb[1], bb[0] + (bb[2] - bb[0]) * f_, bb[3]), 16, fill=(255, 80, 70) if te_veel or flits_ else (90, 200, 110))
    SCHERM.append(titel); SCHERM.append("PRESENTS"); STAAT.add("hud"); WACHT.plaats("hud", bx, op="beeld")
    if te_veel: STAAT.add("teller-97")
BELLEN = []; HUDBOX = []

# ---------- scènes: wie staat waar ----------
YY = 1700
LAAG = ("hoek", -16, 40)
def jouw_gebaar(n, t):
    if n == "slaap":
        if T_ALARM <= t < T_UNWRAP: return "schrik"
        return ("hoek", -20, 70)
    if n == "keuken": return ("hoek", -20, 100 + 40 * math.sin(t * 7))                     # gooit papier naar de berg
    if n == "tuin": return ("hoek", -20, 60)
    if n == "straat": return LAAG   # 21 dec: schrik/armen-open vielen buiten beeld
    if n == "kamer":
        if Zs(I_NEE) <= t: return "hoofdhanden"
        return LAAG
    return ("hoek", -16, 30)
def in_hand(n, t):
    """wat jij nu in je rechterhand hebt"""
    if n == "slaap":
        if t < T_SOK1: return "cadeau"
        if t < T_TWEE: return "sokken"
        if t < T_SOK2: return "cadeau"
        if t < T_UNWRAP: return "sokken"
        return "cadeau"
    if n == "keuken": return "papier"
    if n == "tuin": return "leeg2"
    return None
def figuren(n, t):
    GROND.clear(); uit = []
    if n == "slaap" and t >= Zs(I_MOM) - 0.4:                                                # mama in de deuropening
        x, y = POS["mama_slaap"]; uit.append(("mom", x, y, schaal("slaap", "mom", y), "wijslinks", -0.5, None))
    if n == "keuken":
        g_d = "armen-open" if T_FRIDGE <= t else ("hoek", -20, 20)
        uit.append(("dad", 700, 1690, schaal("keuken", "dad", 1690), g_d, 0.4, None))
    if n == "tuin":
        x, y = POS["buur"]; uit.append(("buur", x, y, schaal("tuin", "buur", y), "wijslinks" if Zs(I_BUUR) <= t else None, -0.5, None))
    if n == "kamer":
        g_m = ("hoek", -50, 16) if T_HANDS <= t else ("hoek", -16, 16)
        uit.append(("mom", 800, 1700, schaal("kamer", "mom", 1700), g_m, -0.5, None))
    xy = {"slaap": 300, "keuken": 230, "tuin": 230, "straat": 800, "kamer": 290, "slot": 300}[n]
    uit.append(("you", xy, YY, schaal(BGN[n], "you", YY), jouw_gebaar(n, t), 0.4, None))
    return uit

# ---------- camera: wijd + langzaam inzoomen ----------
def shot(t):
    sc = scene(t); n = sc["naam"]; nu = nu_i(t)
    return (n, nu if n not in ("slot",) else 0), 540, 1000, 1.0
CAMTRACK = []
def _maak_track():
    vorige, t_shot = None, 0.0
    for i in range(int((EIND + 1) * FPS)):
        t = i / FPS; k, cx, cy, zm = shot(t)
        if k != vorige: t_shot = t
        vorige = k; zm = zm + min(0.08, (t - t_shot) * 0.05)
        CAMTRACK.append((cx + math.sin(t * 1.3) * 24, cy + math.sin(t * 0.9) * 20, zm))
_maak_track()
def crop_bij(t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); return (x0, y0, x0 + bw, y0 + bh)
def cam(img, t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    CROP[0] = crop_bij(t); x0, y0 = CROP[0][:2]
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.LANCZOS)

FLITS = [(SC[i]["t"], (255, 255, 255)) for i in range(1, len(SC) - 1)] + [(T_ALARM, (255, 230, 120)), (T_MEER, (255, 70, 60)), (Zs(I_SLOT), (20, 30, 90))]
def flits(img, t):
    for t0, kl in FLITS:
        g = (t - t0) / 0.2
        if 0 <= g < 1: img = Image.blend(img, Image.new("RGB", img.size, kl), 0.6 * (1 - g))
    return img
# ---------- geluid ----------
GSR = 48000
def _laad(n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HIER.parent / "geluiden" / f"{n}.mp3"), "-ac", "1", "-ar", str(GSR), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy(); return x / (np.abs(x).max() + 1e-6)
def _drukste(x, dur):
    n = min(len(x) - 1, int(dur * GSR)); e = np.convolve(x ** 2, np.ones(GSR // 10), "same")
    best = max(range(0, max(1, len(x) - n), GSR // 20), key=lambda i: e[i:i + n].sum()); return x[best:best + n]
def _fade(x, f=0.04):
    k = min(len(x) // 3, int(f * GSR)); x = x.copy(); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); return x

ZIE = {"present": ["cadeau", "stapel", "mom-geeft", "hud"], "presents": ["cadeau", "stapel", "mom-geeft", "hud"], "socks": ["sokken"], "alarm": ["wekker"],
       "paper": ["papierberg", "papier"], "kitchen": ["keuken"], "boxes": ["toren"], "house": ["huis"], "sun": ["schaduw"], "truck": ["wagen"],
       "christmas": ["boom", "mom-geeft"], "hour": ["hud"], "ninetysix": ["hud", "stapel"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you open one present every hour": ["cadeau", "hud"], "four days ninety-six presents": ["stapel"], "hour one socks": ["sokken"], "more socks": ["sokken"],
                        "your alarm rings": ["wekker-rinkel"], "unwrap": ["papier-vlieg"], "can you unwrap quieter": ["mom:wijslinks"],
                        "wrapping paper fills the whole kitchen": ["papierberg"], "has anyone seen the fridge": ["dad:armen-open", "papierberg"],
                        "the empty boxes are taller than the house": ["toren-hoog"], "you're blocking the sun": ["schaduw", "buur:wijslinks"],
                        "the recycling truck": ["wagen"], "takes one look": ["wagen-stop"], "and leaves": ["wagen-weg"],
                        "mom hands you one more present": ["mom-geeft"], "merry christmas sweetie": ["mom-geeft"], "no more presents": ["you:hoofdhanden", "teller-97"],
                        "would you last all ninety-six": ["tekst:WOULD YOU", "stapel"]})
EIND_VRAAG = "WOULD YOU LAST ALL 96?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("WOULD YOU", W / 2, 360, 104, (255, 255, 255), p_), ("LAST ALL 96?", W / 2, 480, 104, (255, 215, 80), p_)]
    if n == "slaap" and T_ALARM <= t < Zs(I_MOM):
        k += [("3:00 AM", W / 2, 400, 92, (120, 200, 255), ps.pop((t - T_ALARM) / 0.3))]
    return k

STAAT = set()
def ding(img, n, cx, voet, breed, op, naam=None, spiegel=False, hoek=0, punt=None, voor=False):
    s_ = sprite(n, breed, spiegel)
    if hoek: s_ = s_.rotate(hoek, expand=True, resample=Image.BICUBIC)
    box = (cx - s_.width / 2, voet - s_.height, cx + s_.width / 2, voet)
    WACHT.plaats(naam or n, box, op=op, punt=punt, voor=voor)
    img.paste(s_, (int(box[0]), int(box[1])), s_); STAAT.add(naam or n); return box
def vast_in(img, n, naam, x, y, s, g, breed, links=False):
    S = s * ps.C[naam].get("groot", 1.0); hx, hy = (lhand if links else rhand)(naam, x, y, s, g); s_ = sprite(n, breed * S)
    box = (hx - s_.width / 2, hy - s_.height * 0.6, hx + s_.width / 2, hy + s_.height * 0.4)
    img.paste(s_, (int(box[0]), int(box[1])), s_)
    WACHT.plaats(n, box, op=f"hand:{naam}", punt=(hx, hy), voor=True); FW.vast(naam, n, box, [(hx, hy)]); STAAT.add(n); return box
def naamlabel(img, naam, t):
    if naam not in GEZ: return
    x, y, S = GEZ[naam]; tekst = NAAMTEKST[naam]
    cx0, cy0, cx1, cy1 = CROP[0]; zm = W / (cx1 - cx0); X = (x - cx0) * zm; Y = (y - 165 * S - cy0) * zm
    f = font(FB, 42); d = ImageDraw.Draw(img); b = d.textbbox((0, 0), tekst, font=f); w_ = b[2] - b[0] + 34
    X = min(max(X, w_ / 2 + 20), W - w_ / 2 - 20); Y = max(Y, 380)
    d.rounded_rectangle((X - w_ / 2, Y - 32, X + w_ / 2, Y + 28), 18, fill=(255, 255, 255), outline=INK, width=4)
    d.text((X, Y - 2), tekst, font=f, fill=INK, anchor="mm"); SCHERM.append(tekst); LABELS.append((naam, (X - w_ / 2, Y - 32, X + w_ / 2, Y + 28)))


# ---------- scène-tekeningen ----------
def stapel(img, cx, vloer, t, t0, rijen=4, breed=150, op="vloer", naam="stapel", kl=None):
    """berg dichte cadeaus (piramide); bij t0 regenen ze één voor één naar beneden"""
    rng = np.random.default_rng(int(cx)); k = 0; alle = []
    for r in range(rijen):
        n_ = rijen - r
        for q in range(n_):
            x = cx + (q - (n_ - 1) / 2) * breed * 0.92 + rng.uniform(-12, 12); y = vloer - r * breed * 0.78
            alle.append((x, y, (kl[k % len(kl)] if kl else k % len(DOOSKL)), rng.uniform(-8, 8))); k += 1
    box_tot = None
    for i, (x, y, kk, hoek) in enumerate(alle):
        ts = t0 + i * 0.09; g = (t - ts) / 0.35
        if g < 0: continue
        yy = y - (1 - min(1.0, g)) ** 2 * 900
        s_ = sprite(f"doos{kk}", breed).rotate(hoek, expand=True, resample=Image.BICUBIC)
        b = (x - s_.width / 2, yy - s_.height, x + s_.width / 2, yy); img.paste(s_, (int(b[0]), int(b[1])), s_)
        box_tot = b if box_tot is None else (min(box_tot[0], b[0]), min(box_tot[1], b[1]), max(box_tot[2], b[2]), max(box_tot[3], b[3]))
    if box_tot: WACHT.plaats(naam, box_tot, op=op); STAAT.add(naam)
def burst(img, x, y, t, t0, n=7, naam="papier-vlieg"):
    """papierproppen vliegen uit je handen (uitpakken)"""
    g = (t - t0) / 0.8
    if not 0 <= g < 1: return
    rng = np.random.default_rng(int(t0 * 100))
    for k in range(n):
        a = rng.uniform(-2.6, -0.5); v = rng.uniform(380, 620)
        px = x + math.cos(a) * v * g; py = y + math.sin(a) * v * g + 900 * g * g
        s_ = sprite("papier", 70).rotate(400 * g + k * 50, expand=True); img.paste(s_, (int(px - s_.width / 2), int(py - s_.height / 2)), s_)
    STAAT.add(naam); STAAT.add("papier")
def kerstboompje(img, x, vloer, h=300, b=150):
    """21 dec: klein kerstboompje in de slaapkamer (tekstwachter: 'Christmas' moet je zien)"""
    d = ImageDraw.Draw(img); d.rectangle((x - 16, vloer - 46, x + 16, vloer), fill=(120, 72, 40), outline=INK, width=5)
    for k, (yb, br) in enumerate(((vloer - 40, b), (vloer - 40 - h * 0.28, b * 0.78), (vloer - 40 - h * 0.52, b * 0.55))):
        top = yb - h * 0.42
        d.polygon([(x - br / 2, yb), (x + br / 2, yb), (x, top)], fill=(40, 110, 70), outline=INK, width=5)
    for (dx, dy, kl) in ((-30, -70, (240, 70, 70)), (25, -120, (255, 215, 80)), (-12, -175, (90, 170, 240)), (35, -60, (255, 215, 80))):
        d.ellipse((x + dx - 9, vloer + dy - 9, x + dx + 9, vloer + dy + 9), fill=kl, outline=INK, width=3)
    st = vloer - 40 - h * 0.52 - h * 0.42; d.regular_polygon((x, st, 22), 5, fill=(255, 215, 80), outline=INK)
    WACHT.plaats("boom", (x - b / 2, st - 22, x + b / 2, vloer), op="vloer"); STAAT.add("boom")
def wekker(img, t):
    x, y = POS["wekker"]; rinkel = T_ALARM <= t < Zs(I_MOM) + 0.5
    hoek = math.sin(t * 60) * 12 if rinkel else 0
    s_ = sprite("wekker", 110).rotate(hoek, expand=True, resample=Image.BICUBIC)
    b = (x - s_.width / 2, y - s_.height, x + s_.width / 2, y); WACHT.plaats("wekker", b, op="nachtkastje"); img.paste(s_, (int(b[0]), int(b[1])), s_); STAAT.add("wekker")
    if rinkel:
        d = ImageDraw.Draw(img); STAAT.add("wekker-rinkel")
        for k in range(3):
            r_ = 70 + k * 28 + (t * 120) % 28
            d.arc((x - r_, y - 60 - r_, x + r_, y - 60 + r_), 200, 340, fill=(255, 230, 90), width=7)
PAPIER = []
def _papierplek():
    fx0, fy0, fx1, fy1 = POS["koelkast"]; rng = np.random.default_rng(5); y = fy1 + 10
    while y > fy0 - 120:
        x = fx0 - 90
        while x < fx1 + 90: PAPIER.append((x + rng.uniform(-25, 25), y + rng.uniform(-15, 15), rng.uniform(0, 360), int(rng.uniform(110, 160)))); x += 85
        y -= 70
_papierplek()
def papierberg(img, t):
    fx0, fy0, fx1, fy1 = POS["koelkast"]; g = ps.ease((t - Zs(I_KEUK) - 0.1) / max(0.5, T_FRIDGE - Zs(I_KEUK) - 0.4))
    grens = fy1 + 10 - g * (fy1 + 10 - (fy0 - 120))
    box = None
    for x, y, a, br in PAPIER:
        if y < grens: continue
        s_ = sprite("papier", br).rotate(a, expand=True); b = (x - s_.width / 2, y - s_.height / 2, x + s_.width / 2, y + s_.height / 2)
        img.paste(s_, (int(b[0]), int(b[1])), s_); box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    if box: WACHT.plaats("papierberg", (box[0], box[1], box[2], POS["keuken_vloer"]), op="vloer"); STAAT.add("papierberg"); STAAT.add("papier")
    if g >= 0.97: STAAT.add("koelkast-weg")
def gooi(img, hx, hy, t):
    """jij gooit elke 0,45 s een prop naar de berg"""
    fx0, fy0, fx1, fy1 = POS["koelkast"]; doel = ((fx0 + fx1) / 2, (fy0 + fy1) / 2)
    for k in range(12):
        t0 = Zs(I_KEUK) + 0.2 + k * 0.45; g = (t - t0) / 0.6
        if not 0 <= g < 1: continue
        px = hx + (doel[0] - hx) * g; py = hy + (doel[1] - hy) * g - math.sin(math.pi * g) * 260
        s_ = sprite("papier", 80).rotate(500 * g, expand=True); img.paste(s_, (int(px - s_.width / 2), int(py - s_.height / 2)), s_); STAAT.add("papier")
def toren(img, t):
    tx, vloer = POS["toren"]; dak = POS["dak_y"]; stap = 128
    N = int(math.ceil((vloer - dak + 260) / stap)); k = int(ps.ease((t - Zs(I_TUIN)) / max(0.6, T_TALLER - Zs(I_TUIN) + 0.2)) * N)
    box = None
    for i in range(k):
        x = tx + math.sin(t * 2.4) * i * 2.2 + (12 if i % 2 else -12); y = vloer - i * stap
        s_ = sprite(f"leeg{(0, 2, 4, 5)[i % 4]}", 190); b = (x - s_.width / 2, y - s_.height, x + s_.width / 2, y)
        img.paste(s_, (int(b[0]), int(b[1])), s_); box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    if box:
        WACHT.plaats("toren", box, op="gazon"); STAAT.add("toren")
        if box[1] < dak - 30: STAAT.add("toren-hoog")
    return box
def schaduw(img, tbox):
    """de toren houdt de zon tegen: schaduw over de buurman"""
    if tbox is None or tbox[1] > POS["dak_y"] - 30: return img
    m = Image.new("L", img.size, 0); d = ImageDraw.Draw(m); x0 = tbox[2] - 30; vloer = POS["toren"][1]
    d.polygon([(x0, vloer - 40), (W, vloer - 520), (W, H), (x0 - 40, H)], fill=70)
    from PIL import ImageFilter
    m = m.filter(ImageFilter.GaussianBlur(18)); STAAT.add("schaduw"); WACHT.plaats("schaduw", (x0, vloer - 520, W, H), op="beeld")
    return Image.composite(Image.new("RGB", img.size, (30, 40, 80)), img, m)
def stoephoop(img):
    x, y = POS["stoep"]; rng = np.random.default_rng(9); box = None
    for r, n_ in enumerate((4, 3, 2, 1)):
        for q in range(n_):
            xx = x + (q - (n_ - 1) / 2) * 150 + rng.uniform(-10, 10); yy = y - r * 118
            s_ = sprite(f"leeg{(r + q) % len(DOOSKL)}", 165).rotate(rng.uniform(-6, 6), expand=True)
            b = (xx - s_.width / 2, yy - s_.height, xx + s_.width / 2, yy); img.paste(s_, (int(b[0]), int(b[1])), s_)
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    WACHT.plaats("dozenhoop", box, op="stoep"); STAAT.add("dozenhoop"); STAAT.add("toren")
def wagen(img, t):
    stop = POS["wagen_stop"]; vy = POS["weg_y"]
    if t < T_LOOK - 0.1: x = W + 420 + (stop - W - 420) * ps.ease((t - Zs(I_STR)) / max(0.5, T_LOOK - 0.1 - Zs(I_STR)))
    elif t < T_LEAVES: x = stop
    else: x = stop + (W + 600 - stop) * ps.ease((t - T_LEAVES) / 1.3)
    hupje = 10 * abs(math.sin((t - T_LOOK) * 9)) if T_LOOK <= t < T_LOOK + 0.35 else 0
    s_ = sprite("wagen", 620); b = (x - s_.width / 2, vy - s_.height - hupje, x + s_.width / 2, vy - hupje)
    WACHT.plaats("wagen", (b[0], b[1], b[2], vy), op="weg"); img.paste(s_, (int(b[0]), int(b[1])), s_); STAAT.add("wagen")
    if T_LOOK - 0.3 <= t < T_LEAVES: STAAT.add("wagen-stop")
    if t >= T_LEAVES: STAAT.add("wagen-weg")

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2)
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("r-cad-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); HUDBOX.clear(); FW.begin(t); BELLEN.clear()
    if n == "slot": img = Image.blend(img, Image.new("RGB", img.size, (10, 14, 50)), 0.5)
    if n == "slaap" and T_ALARM <= t_b < Zs(I_KEUK): img = Image.blend(img, Image.new("RGB", img.size, (10, 14, 50)), 0.35)
    if n == "keuken": STAAT.add("keuken")
    if n == "tuin": STAAT.add("huis")
    if n in ("kamer", "slot"): STAAT.add("boom")
    tbox = None
    if n == "slaap":
        kerstboompje(img, 975, 1185, h=330); sx, sy = POS["stapel_slaap"]; stapel(img, sx, sy, t_b, 0.15, rijen=4, breed=120, kl=(0, 2, 4, 5)); wekker(img, t_b)
        if t_b >= T_TWEE: ding(img, "sokken", POS["sokken_vloer"][0], POS["sokken_vloer"][1], 120, "vloer", naam="sokken-vloer"); STAAT.add("sokken")
    if n == "keuken": papierberg(img, t_b)
    if n == "tuin": tbox = toren(img, t_b); img = schaduw(img, tbox)   # 21 dec: schaduw op de grond, buurman blijft zichtbaar
    if n == "straat": stoephoop(img); wagen(img, t_b)   # 21 dec: hoop staat verder weg, wagen ervoor
    if n == "slot": stapel(img, 790, 1560, t_b, Zs(I_SLOT), rijen=4, breed=150, naam="stapel", kl=(0, 2, 4, 5))
    figs = figuren(n, t_b)
    teken(img, figs, t_b, nu)
    for naam, x, y, s, g, kijk_, loop in figs:
        if naam == "you":
            ih = in_hand(n, t_b)
            if ih: vast_in(img, ih, "you", x, y, s, g, {"cadeau": 85, "sokken": 85, "papier": 60, "leeg2": 110}.get(ih, 70))
            if ih == "cadeau": STAAT.add("cadeau")
            if ih == "sokken": STAAT.add("sokken")
            hx, hy = rhand("you", x, y, s, g) if g not in ("schrik", "hoofdhanden") else (x, y - 250 * s)
            if n == "slaap":
                for t0 in (T_SOK1, T_SOK2, T_UNWRAP, T_UNWRAP2): burst(img, hx, hy, t_b, t0)
            if n == "keuken": gooi(img, hx, hy, t_b)
        if naam == "mom" and n == "kamer":
            vast_in(img, "cadeau", "mom", x, y, s, g, 85, links=True)
            if t_b >= T_HANDS: STAAT.add("mom-geeft")
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        if n != "slot": hud(img, t_b)
        sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
        if sp and sp in GEZ: naamlabel(img, sp, t_b)
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG); SCHERM.append(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    img = flits(img, t_b)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=list(WACHT.dit_frame) + HUDBOX + [(x_, (0, 0, W, H)) for x_ in ("keuken", "huis", "boom", "sokken", "cadeau", "papier") if x_ in STAAT],
           teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()}, gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

GELUIDEN = []
def geluid():
    """geen zoemer, geen watergeluid: ting bij de teller, papier bij uitpakken, klok bij de wekker, plof bij de toren, motor bij de wagen"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    ting = _fade(_drukste(_laad("ting"), 0.5)); pap = _fade(_drukste(_laad("papier"), 0.6)); klok = _fade(_drukste(_laad("klok"), 1.0))
    plof = _fade(_drukste(_laad("plof"), 0.4)); auto = _fade(_drukste(_laad("auto"), 1.5), 0.3)
    zet_(0.1, "ting", ting, 0.35, "hud")
    for t0 in (T_SOK1, T_SOK2, T_UNWRAP, T_UNWRAP2): zet_(t0, "papier", pap, 0.4, "papier-vlieg")
    zet_(T_ALARM, "klok", klok, 0.35, "wekker")
    zet_(Zs(I_KEUK) + 0.5, "papier", pap, 0.3, "papierberg")
    zet_(T_TALLER, "plof", plof, 0.35, "toren")
    zet_(T_TRUCK, "auto", auto, 0.3, "wagen")
    zet_(T_MEER, "ting", ting, 0.4, "teller-97")
    uit /= max(1, np.abs(uit).max() / 0.9); sf.write(HIER / "sfx.wav", uit, GSR)
def geluidcheck():
    fout = []
    for t, n, zie in GELUIDEN:
        frame(t + 0.15); gezien = {x[0] for x in WACHT.dit_frame} | set(GEZ) | STAAT
        if zie not in gezien: fout.append(f"{t:.1f} s: geluid '{n}' maar '{zie}' is niet in beeld")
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
    if li < -15.5:
        tmp = mp4.with_name(mp4.stem + "-tmp.mp4"); g = -14.0 - li
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.8:level=false",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(tmp)], check=True)
        os.replace(tmp, mp4); li, pk = luidheid(mp4); print(f"LUIDHEID na versterken: {li:.1f} LUFS, piek {pk:.1f} dB")
    if pk > -0.9:
        tmp = mp4.with_name(mp4.stem + "-tmp.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", "alimiter=limit=0.7:level=false",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(tmp)], check=True)
        os.replace(tmp, mp4); li, pk = luidheid(mp4); print(f"LUIDHEID na tweede limiter: {li:.1f} LUFS, piek {pk:.1f} dB")
def momenten(mp4):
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
        ims = [frame(min(EIND - 0.3, z[0] + 0.7 * (z[1] - z[0]))).resize((270, 480)) for z in Z] + [frame(0.3).resize((270, 480)), frame(EIND - 0.5).resize((270, 480))]
        pl = Image.new("RGB", (270 * 5, 480 * 3)); [pl.paste(im, (270 * (i % 5), 480 * (i // 5))) for i, im in enumerate(ims)]
        pl.save(HIER / "plaat.jpg", quality=85); print("plaat.jpg"); print("LAYOUT:", sorted(LAYOUT) or "alles past")
        print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten"); sys.exit()
    if "--luid" in sys.argv:
        luidheid_herstel(HIER / f"{NAAM_MP4}.mp4"); sys.exit()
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
    luidheid_herstel(HIER / f"{NAAM_MP4}.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HIER / f"{NAAM_MP4}.mp4"), "-vf", "scale=720:1280", "-c:v", "libx264", "-b:v", "1100k",
                    "-c:a", "aac", "-b:a", "128k", str(HIER / f"{NAAM_MP4}-720.mp4")])
    print("KLAAR", f"{NAAM_MP4}.mp4", round(EIND, 1), "s")
