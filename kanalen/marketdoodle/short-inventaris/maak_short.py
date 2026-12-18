"""What If Real Life Had an Inventory Limit?-short (18 dec 2026, market-doodle-automaat, account OUD), staand 1080x1920,
gebouwd op short-talen/maak_short.py (alle wachters).
Opbouw (Black Friday-ladder + experiment game-regel in zin 1): gang (balk 5/5, snoepstok -> sleutels vallen, mama boos: deur op slot)
-> speelgoedwinkel (papa's cadeau -> portemonnee valt, kassiere) -> besneeuwde straat (oma's tas -> telefoon in de sneeuw)
-> woonkamer (kalkoen -> papa's cadeau valt kapot) -> wending: papa pakt de kalkoen, zijn mok valt: papa heeft de limiet ook
-> slot: PHONE OR KEYS? + loop ("which thing drops first").
Inventarisbalk bovenin = de regel (5 hokjes); wat erbij komt verschijnt in het hokje van wat valt (rode flits).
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

TITEL = "What If Real Life Had an Inventory Limit? 🎒"
NAAM_MP4 = "short-inventaris"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["cashier"] = dict(ps.C["friend"], shirt=(200, 50, 60), broek=(40, 40, 50))
ps.C["granny"] = dict(ps.C["teach"], shirt=(150, 90, 170))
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
LIJF = {"MOM": "mom", "KASSA": "cashier", "GRANNY": "granny", "DAD": "dad"}
NAAMTEKST = {"you": "YOU", "mom": "MOM", "cashier": "CASHIER", "granny": "GRANDMA", "dad": "DAD"}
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
    m = MAAT["r-inv-" + bgn]["maat"]; return f * m["k"] * (y - m["horizon"]) / (306 * ps.C[naam].get("groot", 1.0))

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

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_LIJST, I_MOM, I_WINK, I_KASSA = zi("Starting today"), zi("Phone, keys"), zi("Now how"), zi("At the toy"), zi("Finders")
I_OMA, I_GRAN, I_THUIS, I_DAD, I_TWIST, I_SLOT = zi("Outside"), zi("Thanks"), zi("Inside"), zi("Fine"), zi("He grabs"), zi("Your turn")
I_DEUR = zi("Back home")
def Zs(i): return Z[i][0] - 0.1
T_SIXTH = kw(I_OPEN, "sixth", -0.1); T_DROPS0 = kw(I_OPEN, "drops", -0.1)
T_LIJST = [kw(I_LIJST, w_, -0.05) for w_ in ("phone", "keys", "wallet", "coffee", "umbrella")]
T_SNOEP = kw(I_LIJST, "candy", -0.15); T_SLEUTEL = kw(I_LIJST, "keys", -0.1, n=2)
T_CADEAU = kw(I_WINK, "present", -0.15); T_PORTE = kw(I_WINK, "wallet", -0.1)
T_TAS = kw(I_OMA, "bag", -0.2); T_TEL = kw(I_OMA, "phone", -0.1)
T_KALK = kw(I_THUIS, "turkey", -0.15); T_KAPOT = kw(I_THUIS, "smashes", -0.15)
T_GRIJP = kw(I_TWIST, "grabs", -0.1); T_MOK = kw(I_TWIST, "mug", -0.1); T_LIMIET = kw(I_TWIST, "limit", -0.3)
T_VRAAG = kw(I_SLOT, "phone", -0.4); T_OPEN = kw(I_DEUR, "door", -0.1); T_SNEEUW = kw(I_DEUR, "snow", -0.2)
SC = [dict(t=0, naam="gang"), dict(t=Zs(I_WINK), naam="winkel"), dict(t=Zs(I_OMA), naam="straat"), dict(t=Zs(I_DEUR), naam="voordeur"), dict(t=Zs(I_THUIS), naam="kamer"),
      dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"gang": "gang", "winkel": "winkel", "straat": "straat", "voordeur": "voordeur", "kamer": "kamer", "slot": "kamer"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
def VERBAASD(naam, t):
    if naam == "you" and (T_SLEUTEL <= t < T_SLEUTEL + 1.3 or T_PORTE <= t < T_PORTE + 1.3 or T_TEL <= t < T_TEL + 1.3 or T_KAPOT <= t < T_KAPOT + 1.3): return True
    if naam == "dad" and T_MOK <= t: return True
    if naam == "mom" and t >= T_MOK: return True
    return False
def BOOS(naam, t):
    if naam == "mom" and Zs(I_MOM) <= t < Zs(I_WINK): return True
    if naam == "dad" and Zs(I_DAD) <= t < T_GRIJP: return True
    return False

# ---------- inventaris (de regel) ----------
# hokjes: wat erbij komt neemt het hokje in van wat valt
def hokjes(t):
    h = ["telefoon", "sleutels", "portemonnee", "koffie", "paraplu"]
    if t >= T_SLEUTEL: h[1] = "zuurstok"
    if t >= T_PORTE: h[2] = "cadeau"
    if t >= T_TEL: h[0] = "tas"
    if t >= T_KAPOT: h[2] = "kalkoen"
    if t >= T_GRIJP: h[2] = None
    return h
WISSEL = [(T_SLEUTEL, 1), (T_PORTE, 2), (T_TEL, 0), (T_KAPOT, 2)]
ZESDE = [(T_SIXTH, T_DROPS0 + 0.6, None), (T_SNOEP, T_SLEUTEL, "zuurstok"), (T_CADEAU, T_PORTE, "cadeau"), (T_TAS, T_TEL, "tas"), (T_KALK, T_KAPOT, "kalkoen")]
def hud(img, t):
    d = ImageDraw.Draw(img); p = ps.ease(t / 0.35)
    y0 = 40 - (1 - p) * 320; bx = (40, y0, W - 40, y0 + 250)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 28, fill=(0, 0, 0)); d.rounded_rectangle(bx, 28, fill=(34, 30, 52), outline=INK, width=6)
    h = hokjes(t); vol = sum(1 for x in h if x)
    zes = next(((a, b, n) for a, b, n in ZESDE if a <= t < b), None)
    titel = f"INVENTORY {vol + (1 if zes else 0)}/5"
    d.text((bx[0] + 34, bx[1] + 38), titel, font=font(FB, 44), fill=(255, 90, 80) if zes else (255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=INK)
    SCHERM.append(titel); STAAT.add("hud"); WACHT.plaats("hud", bx, op="beeld")
    sl = 150; gap = 22; x_ = (W - 5 * sl - 4 * gap) / 2; yy = bx[1] + 78
    for k in range(5):
        a = x_ + k * (sl + gap); box = (a, yy, a + sl, yy + sl)
        kl = (70, 64, 96)
        for tw, kk in WISSEL:
            if kk == k and 0 <= t - tw < 0.6: kl = (230, 60, 60)
        if any(abs(t - tl - 0.3) < 0.35 for tl in [T_LIJST[k]]) and Zs(I_LIJST) <= t < T_SNOEP: kl = (255, 205, 60)
        d.rounded_rectangle(box, 20, fill=kl, outline=(255, 255, 255), width=4)
        if h[k]:
            s_ = sprite(h[k], 112); g = 1.0
            if s_.height > 128: s_ = sprite(h[k], int(112 * 128 / s_.height))   # 18 dec: lange dingen (telefoon, snoepstok) passen in het hokje
            img.paste(s_, (int(a + sl / 2 - s_.width / 2), int(yy + sl / 2 - s_.height / 2)), s_); STAAT.add("hud-" + h[k]); HUDBOX.append(("hud-" + h[k], box))
        if kl == (255, 205, 60): STAAT.add("hud-licht-" + str(k))
    if zes:                                                                   # een zesde ding past niet: rood hokje knippert
        a = W - 40 - sl * 0.75; box = (a - 10, bx[3] + 14, a + sl * 0.75 - 10, bx[3] + 14 + sl * 0.75)
        if int(t * 6) % 2 == 0: d.rounded_rectangle(box, 18, fill=(230, 60, 60), outline=(255, 255, 255), width=4)
        else: d.rounded_rectangle(box, 18, fill=(120, 30, 30), outline=(255, 255, 255), width=4)
        if zes[2]:
            s_ = sprite(zes[2], 84); img.paste(s_, (int((box[0] + box[2]) / 2 - s_.width / 2), int((box[1] + box[3]) / 2 - s_.height / 2)), s_)
        else: d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), "6?", font=font(FB, 52), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=INK)
        STAAT.add("zesde"); SCHERM.append("6?")
def mini_hud(img, x, y, t):
    """papa's eigen balk 5/5 boven zijn hoofd (wending: papa heeft de limiet ook)"""
    d = ImageDraw.Draw(img); p = ps.pop((t - T_LIMIET) / 0.3); bw, bh = 300 * p, 70 * p
    box = (x - bw / 2, y - bh / 2, x + bw / 2, y + bh / 2)
    d.rounded_rectangle(box, 16, fill=(34, 30, 52), outline=INK, width=5)
    d.text((x, y), "DAD 5/5", font=font(FB, int(42 * p)), fill=(255, 90, 80), anchor="mm", stroke_width=3, stroke_fill=INK)
    SCHERM.append("DAD 5/5"); STAAT.add("dad-limiet"); WACHT.plaats("dad-limiet", box, op="beeld"); BELLEN.append(("dad-limiet", box))
BELLEN = []; HUDBOX = []

# ---------- scènes: wie staat waar ----------
YX, YY = 330, 1700                                                            # jij, vooraan links
LAAG = ("hoek", -16, 40)                                                      # 18 dec: dingen laag vasthouden, niet voor andermans gezicht
def jouw_gebaar(t):
    if t < T_SIXTH: return LAAG
    for a, b in ((T_SIXTH, T_SLEUTEL + 0.8), (T_CADEAU, T_PORTE + 0.8), (T_TAS, T_TEL + 0.8), (T_KALK, T_KAPOT + 0.8)):
        if a <= t < b: return ("hoek", -20, 80 if t < Zs(I_OMA) else 50)   # 18 dec: straat/woonkamer: niet tot bij andermans gezicht
    if T_GRIJP - 0.2 <= t < T_GRIJP + 0.6: return ("hoek", -20, 25)   # papa pakt hem van je af: jouw arm blijft laag
    if Zs(I_SLOT) <= t: return ("hoek", -30, 30)
    if Zs(I_THUIS) <= t: return ("hoek", -16, 25)                             # 18 dec: woonkamer is vol: nog lager vasthouden   # 18 dec: slot 'drops' = armen iets open (tekstwachter)
    return LAAG
def in_hand(t):
    """wat jij nu in je rechterhand hebt (het nieuwste ding)"""
    if t < T_SNOEP: return "koffie"
    if t < T_CADEAU: return "zuurstok"
    if t < T_TAS: return "cadeau" if scene(t)["naam"] == "winkel" or t >= T_CADEAU else "zuurstok"
    if t < T_KALK: return "tas"
    if t < T_GRIJP: return "kalkoen"
    if t < Zs(I_SLOT): return "tas"
    return None
VAL = [("sleutels", "gang", T_SLEUTEL, "hand"), ("portemonnee", "winkel", T_PORTE, "hand"), ("telefoon", "straat", T_TEL, "hand"),
       ("cadeau-kapot", "kamer", T_KAPOT, "hand")]
def figuren(n, t):
    GROND.clear(); uit = []
    if n == "gang":
        g_m = ("wijslinks" if Zs(I_MOM) <= t < Zs(I_WINK) else None)
        uit.append(("mom", 830, 1680, schaal("gang", "mom", 1680), g_m, -0.5, None))
    if n == "winkel":
        uit.append(("cashier", 830, 1680, schaal("winkel", "cashier", 1680), "wijslinks" if Zs(I_KASSA) <= t else "praat", -0.5, None))
    if n == "straat":
        g_o = ("hoek", -40, 16) if t < T_TAS + 0.4 else ("duim" if Zs(I_GRAN) <= t else None)
        uit.append(("granny", 780, 1680, schaal("straat", "granny", 1680), g_o, -0.5, None))
    if n == "voordeur":                                                       # 18 dec: 5e plek, mama schrikt van de open deur vol sneeuw
        uit.append(("mom", 820, 1700, schaal("voordeur", "mom", 1700), "hoofdhanden" if t >= T_OPEN + 0.3 else None, -0.5, None))
    if n in ("kamer", "slot"):
        g_m = ("hoek", -30, 16) if Zs(I_THUIS) <= t < T_KALK + 0.3 else ("schrik" if t >= T_MOK and n == "kamer" else None)
        uit.append(("mom", 620, 1640, schaal("kamer", "mom", 1640, 0.8), g_m, -0.5, None))
        # 18 dec: papa pakt de kalkoen met LINKS (naar het midden), de mok zit rechts en valt rechts (niets buiten beeld)
        if T_GRIJP <= t < T_MOK: g_d = ("hoek", -10, 10)
        elif t >= T_MOK and n == "kamer": g_d = ("hoek", -10, 25)
        elif n == "slot": g_d = ("hoek", -10, 10)
        elif Zs(I_DAD) <= t: g_d = ("hoek", -70, 10)
        else: g_d = ("hoek", -16, 10)   # 18 dec: None liet pop_short crashen
        uit.append(("dad", 890, 1660, schaal("kamer", "dad", 1660, 0.8), g_d, -0.4, None))
    uit.append(("you", YX if n not in ("kamer", "slot") else 230, YY, schaal(BGN[n], "you", YY, 0.85 if n not in ("kamer", "slot") else 0.8), jouw_gebaar(t), 0.4, None))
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
        vorige = k; zm = zm + (min(0.10, (t - t_shot) * 0.06) if k[0] not in ("kamer", "slot") else 0.035 + min(0.03, (t - t_shot) * 0.02))   # 18 dec: woonkamer wijd (iedereen heel in beeld)
        CAMTRACK.append((cx + math.sin(t * 1.3) * (8 if k[0] in ("kamer", "slot", "winkel") else 30), cy + math.sin(t * 0.9) * 22, zm))   # 18 dec: meer beweging (poort BEWEGING)
_maak_track()
def crop_bij(t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); return (x0, y0, x0 + bw, y0 + bh)
def cam(img, t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    CROP[0] = crop_bij(t); x0, y0 = CROP[0][:2]
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.LANCZOS)

FLITS = [(SC[i]["t"], (255, 255, 255)) for i in range(1, len(SC) - 1)] + [(T_SLEUTEL, (255, 70, 60)), (T_PORTE, (255, 70, 60)), (T_TEL, (255, 70, 60)),
         (T_KAPOT, (255, 70, 60)), (T_LIMIET, (255, 205, 60)), (Zs(I_SLOT), (20, 30, 90))]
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

ZIE = {"inventory": ["hud"], "keys": ["sleutels", "hud-sleutels", "sleutels-vloer", "keuze-sleutels"], "wallet": ["portemonnee", "hud-portemonnee", "portemonnee-vloer"],
       "phone": ["telefoon", "hud-telefoon", "telefoon-vloer", "keuze-telefoon"], "coffee": ["koffie", "hud-koffie", "mok"], "umbrella": ["hud-paraplu"],
       "candy": ["zuurstok"], "present": ["cadeau", "cadeau-kapot", "cadeau-kapot-vloer", "hud-cadeau"], "bag": ["tas"], "turkey": ["kalkoen"], "mug": ["mok"], "snow": ["sneeuw"],
       "door": ["deur"], "toy": ["winkel"], "limit": ["dad-limiet", "hud"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you have a five-item inventory": ["hud"], "the second you grab a sixth thing": ["zesde"], "a random one drops": ["you:hoek"],
                        "phone keys": ["hud-licht-0"], "keys wallet": ["hud-licht-1"], "wallet coffee": ["hud-licht-3"], "umbrella": ["hud-licht-4"],
                        "you grab a candy cane": ["zuurstok"], "your keys drop": ["sleutels-val"],
                        "now how do we lock the door": ["mom:wijslinks", "deur"], "you pay and grab dad's present": ["cadeau"],
                        "your wallet drops": ["portemonnee-val"], "finders keepers": ["cashier:wijslinks", "portemonnee-vloer"], "the unlocked door blew open": ["deur-open"], "snow everywhere": ["sneeuw-gang"],
                        "grandma hands you her bag": ["tas"], "your phone falls into the snow": ["telefoon-val"], "thanks sweetie": ["granny:duim"],
                        "mom passes you the turkey": ["kalkoen"], "dad's present smashes": ["cadeau-kapot-val"],
                        "fine give me the turkey": ["dad:hoek"], "he grabs it": ["dad-kalkoen"], "his mug drops": ["mok-val"],
                        "dad has the limit too": ["dad-limiet"], "phone or keys": ["tekst:PHONE OR KEYS?", "keuze-telefoon", "keuze-sleutels"]})
EIND_VRAAG = "PHONE OR KEYS?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("PHONE", W / 2, 330, 110, (120, 200, 255), p_), ("OR KEYS?", W / 2, 450, 96, (255, 205, 60), p_)]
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

def val(img, n, x0, y0, vloer, t, t0, breed, naam):
    """voorwerp valt uit de hand op de vloer en blijft liggen"""
    g = min(1.0, (t - t0) / 0.45); y_ = y0 + (vloer - y0) * g * g
    s_ = sprite(n, breed).rotate(-160 * g if n != "cadeau-kapot" else 0, expand=True, resample=Image.BICUBIC)
    box = (x0 + 25 * g - s_.width / 2, y_ - s_.height, x0 + 25 * g + s_.width / 2, y_)
    img.paste(s_, (int(box[0]), int(box[1])), s_)
    WACHT.plaats(naam, box, op="vloer" if g >= 1 else "beeld"); STAAT.add(naam); STAAT.add(n)
    STAAT.add(naam.replace("-vloer", "") + "-val" if g < 1 else naam)
    if g < 1: STAAT.add(naam.replace("-vloer", "-val")); GEB[n] = "val"   # 18 dec: het voorwerp zelf valt (tekstwachter 'falls')

DEUR = (388, 664, 644, 1192)                                                  # deuropening in voordeur.png (1080 breed)
def voordeur(img, t):
    """18 dec: de deur (niet op slot) waait open, sneeuw waait de gang in en ligt op de mat"""
    d = ImageDraw.Draw(img); x0, y0, x1, y1 = DEUR; g = ps.ease(max(0.0, min(1.0, (t - T_OPEN) / 0.5)))
    if g > 0:
        d.rectangle(DEUR, fill=(250, 214, 150), outline=INK, width=5)                       # warme gang achter de deur
        d.rectangle((x0 + 6, y0 + 300, x1 - 6, y1 - 4), fill=(196, 140, 90))                # vloer van de gang
        hoogte = 40 + 220 * ps.ease(max(0.0, min(1.0, (t - T_OPEN - 0.2) / 1.6)))          # sneeuwhoop in de gang groeit
        d.pieslice((x0 - 40, y1 - hoogte, x1 + 40, y1 + hoogte), 180, 360, fill=(250, 252, 255), outline=(150, 170, 200), width=4)
        STAAT.add("sneeuw-gang")
    bw = (x1 - x0) * (1 - 0.82 * g)                                                         # deurblad draait naar binnen (scharnier links)
    if g > 0:
        d.polygon([(x0, y0), (x0 + bw, y0 + 40 * g), (x0 + bw, y1 - 40 * g), (x0, y1)], fill=(150, 95, 55), outline=INK)
        STAAT.add("deur-open"); WACHT.plaats("deur-open", DEUR, op="beeld")
    rnd = np.random.default_rng(7)
    for k in range(70):                                                                     # sneeuw waait schuin naar de deur
        sx, sy, sp = rnd.uniform(-200, W), rnd.uniform(0, H), rnd.uniform(0.6, 1.4)
        x_ = (sx + t * 160 * sp) % (W + 200) - 100; y_ = (sy + t * 260 * sp) % H; r_ = 5 + 5 * sp
        d.ellipse((x_ - r_, y_ - r_, x_ + r_, y_ + r_), fill=(255, 255, 255))
def sneeuwval(img, t):
    d = ImageDraw.Draw(img); rnd = np.random.default_rng(3)
    for k in range(60):
        sx, sy, sp = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(0.6, 1.4)
        x_ = (sx + math.sin(t * 1.5 + k) * 30) % W; y_ = (sy + t * 220 * sp) % H; r_ = 4 + 5 * sp
        d.ellipse((x_ - r_, y_ - r_, x_ + r_, y_ + r_), fill=(255, 255, 255))
def frame(t):
    t_b = min(t, Z[-1][1] + 1.2)
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("r-inv-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); HUDBOX.clear(); FW.begin(t); BELLEN.clear()
    if n == "slot": img = Image.blend(img, Image.new("RGB", img.size, (10, 14, 50)), 0.5)
    if n == "gang": STAAT.add("deur")
    if n == "winkel": STAAT.add("winkel")
    if n == "straat": STAAT.add("sneeuw")
    if n == "voordeur": STAAT.add("deur"); STAAT.add("sneeuw"); voordeur(img, t_b)
    if n == "straat": sneeuwval(img, t_b)
    figs = figuren(n, t_b)
    if n == "gang" and t_b < T_SNOEP:                                       # snoepstok ligt op het tafeltje / in de pot
        ding(img, "zuurstok", POS_SNOEP[0], POS_SNOEP[1], 70, "tafeltje", naam="zuurstok")
    teken(img, figs, t_b, nu)
    F = {f_[0]: f_ for f_ in figs}
    # vallende voorwerpen (uit jouw linkerhand: wat in de balk vervangen wordt)
    for nm, scn, t0, _ in VAL:
        if n == scn and t_b >= t0:
            y_ = F["you"]; x0, y0 = YX if scn != "kamer" else 230, y_[2] - 175 * y_[3]
            val(img, nm, (y_[1]) - 70, y0, y_[2] + 8, t_b, t0, 120 if nm != "cadeau-kapot" else 170, nm + "-vloer")
    for naam, x, y, s, g, kijk_, loop in figs:
        if naam == "you":
            ih = in_hand(t_b)
            if ih and not (n == "slot"):
                vast_in(img, ih, "you", x, y, s, g if g not in (None,) else "vast", {"tas": 75, "kalkoen": 90, "cadeau": 80, "zuurstok": 55, "koffie": 50}.get(ih, 60))
        if naam == "granny" and t_b < T_TAS:
            vast_in(img, "tas", "granny", x, y, s, g, 70, links=True)   # 18 dec: oma geeft de tas met links (naar jou toe)
        if naam == "mom" and n == "kamer" and t_b < T_KALK:
            vast_in(img, "kalkoen", "mom", x, y, s, g, 75, links=True)
        if naam == "dad" and n in ("kamer", "slot"):
            if t_b < T_MOK: vast_in(img, "mok", "dad", x, y, s, g, 40, links=False)
            if t_b >= T_GRIJP: vast_in(img, "kalkoen", "dad", x, y, s, g, 75, links=True); STAAT.add("dad-kalkoen")
            if t_b >= T_MOK:
                hx, hy = rhand("dad", x, y, s, ("hoek", -10, 10)); val(img, "mok", hx - 70, hy, y + 8, t_b, T_MOK, 70, "mok-vloer")
            if t_b >= T_LIMIET and n == "kamer": mini_hud(img, x, y - 290 * s * ps.C["dad"].get("groot", 1.0) - 40, t_b)
    if n == "slot" and t_b >= T_VRAAG - 0.5:
        p_ = ps.ease((t_b - T_VRAAG + 0.5) / 0.4); d = ImageDraw.Draw(img)
        for bx_, by_ in ((290, 820), (790, 820)):
            r_ = 175 * p_; yb = by_ + 10 * math.sin(t_b * 3 + bx_)
            d.ellipse((bx_ - r_, yb - r_ * 0.75, bx_ + r_, yb + r_ * 0.75), fill=(255, 255, 255), outline=INK, width=6)
        if p_ > 0.6:
            ding(img, "telefoon", 290, 820 + 95 + 10 * math.sin(t_b * 3 + 290), 120, "beeld", naam="keuze-telefoon")
            ding(img, "sleutels", 790, 820 + 80 + 10 * math.sin(t_b * 3 + 790), 170, "beeld", naam="keuze-sleutels")
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    for bn, (a0, b0, a1, b1) in BELLEN:
        for gn, (fx, fy, fr) in [(k_, (v[0], v[1] + 60 * v[2], 62 * v[2])) for k_, v in GEZ.items()]:
            ox = max(a0, min(fx, a1)); oy = max(b0, min(fy, b1))
            if (ox - fx) ** 2 + (oy - fy) ** 2 < fr ** 2: LAYOUT.add(f"{bn} valt over het gezicht van {gn}")
    if TEKST_AAN:
        if n != "slot": hud(img, t_b)
        sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
        if sp and sp in GEZ: naamlabel(img, sp, t_b)
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG); SCHERM.append(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    img = flits(img, t_b)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=list(WACHT.dit_frame) + HUDBOX + [(x_, (0, 0, W, H)) for x_ in ("deur", "winkel", "sneeuw") if x_ in STAAT], teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()},
           gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img
POS_SNOEP = json.loads((HIER / "pos.json").read_text(encoding="utf-8"))["snoep"] if (HIER / "pos.json").exists() else (560, 1330)

GELUIDEN = []
def geluid():
    """geen zoemer, geen watergeluid: ting bij de balk en papa's limiet, plof als iets op de vloer valt"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    plof = _fade(_drukste(_laad("plof"), 0.4)); ting = _fade(_drukste(_laad("ting"), 0.5))
    zet_(0.1, "ting", ting, 0.35, "hud")
    for nm, scn, t0, _ in VAL: zet_(t0 + 0.42, "plof", plof, 0.45 if nm != "telefoon" else 0.25, nm + "-vloer")
    zet_(T_MOK + 0.42, "plof", plof, 0.4, "mok-vloer"); zet_(T_LIMIET, "ting", ting, 0.4, "dad-limiet")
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
