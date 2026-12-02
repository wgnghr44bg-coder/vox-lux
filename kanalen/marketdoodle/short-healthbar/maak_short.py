"""Real Life Had a Health Bar-short (2 dec 2026, market-doodle-automaat, gemaakt door het overnemende account), staand 1080x1920.
Gebouwd op short-saldo/maak_short.py (alle wachters). Opbouw = Black Friday: haak (jouw HP-balk loopt al leeg bij de koffie, +5 HP),
ladder buurman (100 HP door zijn auto) -> papa kookt (zusje zakt naar 12 HP) -> baas = BOSS FIGHT, omslag (zusje 999 HP door een koekje),
clou (papa wil ook een koekje) en loop + eindvraag ("FULL HEALTH OR $1 MILLION?"). Het zwevende saldo-ballonnetje is nu een HP-balk.
Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]  -> short-healthbar.mp4"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If Real Life Had a Health Bar? 🎮"
NAAM_MP4 = "short-healthbar"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["buur"] = dict(ps.C["fdad"], shirt=(40, 140, 140))          # buurman: eigen shirtkleur (bruin botste met het decor)
ps.C["boss"] = dict(ps.C["boss"], shirt=(28, 38, 88))             # 1 dec: pak van de baas leek op de broek van "you" (figuurwachter)
ps.C["kassa"] = dict(broek=(50, 55, 70), shirt=(200, 40, 50), haar=(60, 40, 30), kapsel="paard", groot=1.0)   # kassamedewerker (zoals Black Friday)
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
def kw(zin, woord, na=0.0, n=1):
    k = 0
    for i, w, t0, t1 in SW:
        if i == zin and _norm(w).startswith(_norm(woord)):
            k += 1
            if k == n: return t0 + na
    print("LET OP: niet gevonden", zin, woord); LAYOUT.add(f"woord '{woord}' niet gevonden in zin {zin}"); return Z[zin][0] + na
LIJF = {"YOU": "you", "DAD": "dad", "SIS": "sis", "KASSA": "kassa", "BUUR": "buur", "BOSS": "boss"}
NAAM = {"you": ("YOU", (255, 215, 60)), "dad": ("DAD", (120, 220, 140)), "sis": ("SISTER", (255, 150, 200)),
        "kassa": ("CASHIER", (255, 120, 110)), "buur": ("NEIGHBOR", (90, 220, 220)), "boss": ("BOSS", (170, 190, 255))}
def luid(t, naam):
    if not any(Z[i][0] <= t <= Z[i][1] and LIJF.get(Z[i][4]) == naam for i in range(len(Z))): return 0.0
    s = AUD[int(t * SR): int((t + 1 / FPS) * SR)]
    return float(min(1.0, np.sqrt((s ** 2).mean()) * 9)) if len(s) else 0.0

# ---------- plaatjes ----------
def los(im, tol=30):
    im = im.convert("RGB"); w, h = im.size; m = im.copy()
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): ImageDraw.floodfill(m, p, (255, 0, 255), thresh=tol)
    a = Image.eval(ImageChops.difference(m, Image.new("RGB", m.size, (255, 0, 255))).convert("L"), lambda v: 255 if v > 8 else 0)
    out = im.convert("RGBA"); out.putalpha(a); return out.crop(a.getbbox())
SPR = {}
def sprite(n, breed, spiegel=False):
    k = (n, int(breed), spiegel)
    if k not in SPR:
        im = los(Image.open(HIER / "afbeeldingen" / f"{n}.png"))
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
def schaal(bgn, naam, y, f=0.92):
    m = MAAT["v-" + bgn]["maat"]; return f * m["k"] * (y - m["horizon"]) / (306 * ps.C[naam].get("groot", 1.0))

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_KASSA, I_BUURN, I_BUUR, I_DINER = zi("You order"), zi("One coffee"), zi("Next door"), zi("The car heals"), zi("At dinner")
I_SISRIJK, I_LIEFDE, I_WERK, I_LUNCH, I_ZUS = zi("Dad! I'm at"), zi("That's called"), zi("At work"), zi("Where's my"), zi("Then your sister")
I_SLIJM, I_LENEN, I_SLOT = zi("Cookies are"), zi("Can I have"), zi("Full health")
def Zs(i): return Z[i][0] - 0.1
T_YOU = -0.6                                              # frame 1: de balk hangt er al en loopt leeg (dagplan)
T_DROP = kw(I_OPEN, "dropping", 0.0); T_PLUS = kw(I_KASSA, "Plus", -0.05)
T_BUUR = kw(I_BUURN, "Full", -0.1); T_BITE = kw(I_DINER, "bite", 0.0)
T_BOSS = kw(I_WERK, "His", -0.1); T_SIS = kw(I_ZUS, "Nine", -0.1); T_KOEK = kw(I_ZUS, "eats", 0.0)
T_VRAAG = kw(I_SLOT, "Full", -0.1); T_AGAIN = kw(I_SLOT, "health", -0.15, n=2)
SC = [dict(t=0, naam="winkeltje"), dict(t=Zs(I_BUURN), naam="oprit"), dict(t=Zs(I_DINER), naam="eetkamer"), dict(t=Zs(I_WERK), naam="beurs"),
      dict(t=Zs(I_ZUS), naam="woonkamer"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"winkeltje": "winkeltje", "oprit": "oprit", "eetkamer": "eetkamer", "beurs": "beurs", "woonkamer": "woonkamer", "slot": "winkeltje"}
PLAATS = {"winkeltje": "COFFEE SHOP", "oprit": "NEXT DOOR", "eetkamer": "DINNER", "beurs": "WORK", "woonkamer": "LIVING ROOM"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BOOS = ("Dad! I'm at",)
BLIJ = ("Cookies are", "The car heals")
def emotie(t, nu):
    if nu is None: return None
    tekst = Z[nu][2]
    if any(tekst.startswith(f_) for f_ in BOOS): return "verdriet"
    if any(tekst.startswith(f_) for f_ in BLIJ): return "blij"
    return None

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
    vervang = {"forty": "40", "five": "5", "twelve": "12"}
    uit = []
    for w in ws:
        s = w[1]; kern = s.strip(".,!?:").lower()
        if kern in vervang: s = s.replace(s.strip(".,!?:"), vervang[kern])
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
        "armen-open": (-75, 75), "schrik": (-128, 128), "schouders": (-60, 60)}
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
def teken(img, figs, t, nu):                                # figs: (naam, x, y, s, gebaar, kijk, loop)
    koppen = {}
    sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
    for naam, x, y, s, geb, kijk, loop in figs:
        emo = emotie(t, nu) if (sp is None or naam == sp) else None
        laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        hx, hy = ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=luid(t, naam), knipper=(t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                             verbaasd=VERBAASD(naam, t), boos=emo == "verdriet" and naam == sp, gebaar=geb if loop is None else "rennen")
        laag = laag.resize((W, H), Image.LANCZOS); img.paste(laag, (0, 0), laag)
        koppen[naam] = (hx, hy); S = s * ps.C[naam].get("groot", 1)
        GEZ[naam] = (*hoofd(naam, x, y, s), S); GEB[naam] = "rennen" if loop is not None else geb
        WACHT.persoon(naam, y, 306 * S)
        kx, ky = hoofd(naam, x, y, s); lijf = (x - 48 * S, y - 197 * S, x + 48 * S, y - 92 * S)
        FW.figuur(naam, laag, (kx, ky, 60 * S), lijf, _handen(naam, x, y, s, GEB[naam]), kleur=ps.C[naam]["shirt"], diepte=y)
    return koppen
def VERBAASD(naam, t):
    """wie het saldo van een ander net ziet, kijkt verbaasd"""
    return (naam == "you" and (T_BUUR <= t < T_BUUR + 1.6 or T_BOSS <= t < T_BOSS + 1.6)) or (naam == "dad" and T_SIS <= t < Z[I_SLIJM][1])
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- voorwerpen ----------
STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def saldo(img, naam, hx, top, waarde, frac, t, t0, sch=1.0):
    """de zwevende HP-balk boven iemands hoofd (game-HUD): HEALTH + balk + getal; springt op en deint zacht (beweegt altijd)"""
    p = ps.ease((t - t0) / 0.25) * ps.pop((t - t0 - 0.25) / 0.35)
    if p <= 0.2: return
    d = ImageDraw.Draw(img); bob = math.sin((t - t0) * 3.2) * 10 * sch
    goud = waarde == "999 HP"; baas = waarde == "BOSS FIGHT"
    kl = (235, 180, 30) if goud else (225, 60, 60) if (baas or frac < 0.2) else (240, 150, 40) if frac < 0.5 else (60, 185, 95)
    fb = font(FB, max(8, int(58 * sch * p))); fs = font(FB, max(8, int(28 * sch * p)))
    bw = max(d.textlength(waarde, font=fb) + 70 * sch * p, 330 * sch * p); bh = 170 * sch * p
    cx, cy = min(max(hx, bw / 2 + 15), W - bw / 2 - 15), top - 160 * sch + bob
    k0, k1, k2, k3 = crop_bij(NU_T[0])
    cx = min(max(cx, k0 + bw / 2 + 12), k2 - bw / 2 - 12); cy = max(cy, k1 + bh / 2 + 12)
    box = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
    WACHT.plaats("saldo-" + naam, box, op="beeld"); STAAT.add("saldo-" + naam); SCHERM.append(waarde); SCHERM.append("HEALTH")
    gloed(img, cx, cy, bw * 0.75, kl=kl, sterk=0.35); d = ImageDraw.Draw(img)
    d.rounded_rectangle((box[0] + 6, box[1] + 9, box[2] + 6, box[3] + 9), int(26 * sch), fill=(0, 0, 0))
    d.rounded_rectangle(box, int(26 * sch * p), fill=(255, 255, 255), outline=INK, width=max(3, int(6 * sch)))
    d.rounded_rectangle((box[0] + 6 * sch, box[1] + 6 * sch, box[2] - 6 * sch, box[1] + 46 * sch * p), int(20 * sch), fill=kl)
    d.text((cx, box[1] + 26 * sch * p), "HEALTH", font=fs, fill=(255, 255, 255), anchor="mm")
    b0, b1, b2, b3 = box[0] + 22 * sch, box[1] + 58 * sch * p, box[2] - 22 * sch, box[1] + 86 * sch * p        # de balk zelf
    d.rounded_rectangle((b0, b1, b2, b3), int(8 * sch), fill=(60, 60, 70), outline=INK, width=max(2, int(3 * sch)))
    f_ = max(0.0, min(1.0, frac))
    if f_ > 0.01: d.rounded_rectangle((b0 + 3, b1 + 3, b0 + 3 + (b2 - b0 - 6) * f_, b3 - 3), int(6 * sch), fill=kl)
    d.text((cx, box[1] + 126 * sch * p), waarde, font=fb, fill=(200, 40, 40) if kl == (225, 60, 60) else (160, 110, 0) if goud else (30, 120, 60) if kl == (60, 185, 95) else (190, 100, 20), anchor="mm")
    tx = min(max(hx, box[0] + 40 * sch), box[2] - 40 * sch)
    tip = [(tx - 18 * sch, box[3] - 2), (tx + 18 * sch, box[3] - 2), (tx, box[3] + 26 * sch)]
    d.polygon(tip, fill=(255, 255, 255)); d.line([tip[0], tip[2], tip[1]], fill=INK, width=max(3, int(5 * sch)))
def koffie(img, naam, hx, hy, S):
    """koffiebeker in de hand"""
    w, h = 26 * S, 36 * S; box = (hx - w / 2, hy - h * 0.9, hx + w / 2, hy + h * 0.1)
    WACHT.plaats("koffie", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "koffie", box, [(hx, hy)])
    d = ImageDraw.Draw(img)
    d.polygon([(box[0], box[1] + 6 * S), (box[2], box[1] + 6 * S), (box[2] - 4 * S, box[3]), (box[0] + 4 * S, box[3])], fill=(250, 250, 245), outline=INK)
    d.rounded_rectangle((box[0] - 2 * S, box[1], box[2] + 2 * S, box[1] + 7 * S), int(2 * S), fill=(90, 60, 40), outline=INK)
    d.rectangle((box[0] + 2 * S, box[1] + 15 * S, box[2] - 2 * S, box[1] + 25 * S), fill=(170, 120, 80))
    STAAT.add("koffie-" + naam)
def koekje(img, naam, hx, hy, S, t):
    """chocoladekoekje in de hand (met een hap eruit zodra ze het eet)"""
    r = 19 * S; box = (hx - r, hy - r * 1.6, hx + r, hy + r * 0.4)
    WACHT.plaats("koekje", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "koekje", box, [(hx, hy)])
    d = ImageDraw.Draw(img); cx, cy = hx, hy - r * 0.6
    if t >= T_KOEK + 0.25:                                   # 2 dec: na "eats" zit er een hap uit (je ziet dat ze echt eet)
        d.pieslice((cx - r, cy - r, cx + r, cy + r), 35, 325, fill=(215, 160, 90), outline=INK, width=max(2, int(2 * S)))
    else: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(215, 160, 90), outline=INK, width=max(2, int(2 * S)))
    for ax, ay in ((-0.4, -0.3), (0.3, -0.45), (0.1, 0.25), (-0.35, 0.4), (0.5, 0.2)):
        d.ellipse((cx + ax * r - 3 * S, cy + ay * r - 3 * S, cx + ax * r + 3 * S, cy + ay * r + 3 * S), fill=(80, 45, 25))
    STAAT.add("koekje")
def bordje(img):
    """krijtbordje op de toonbank: COFFEE $4"""
    d = ImageDraw.Draw(img); box = (690, 740, 855, 880); WACHT.plaats("bordje", box, op="toonbank")
    d.polygon([(box[0] + 20, box[3]), (box[0] + 40, box[1] + 30), (box[2] - 40, box[1] + 30), (box[2] - 20, box[3])], fill=(150, 110, 70))
    d.rounded_rectangle((box[0], box[1], box[2], box[3] - 22), 10, fill=(45, 55, 50), outline=(150, 110, 70), width=7)
    d.text(((box[0] + box[2]) / 2, box[1] + 36), "COFFEE", font=font(FB, 34), fill=(255, 255, 255), anchor="mm")
    d.text(((box[0] + box[2]) / 2, box[1] + 82), "$4", font=font(FB, 46), fill=(255, 225, 90), anchor="mm"); SCHERM.append("COFFEE $4")
def borden(img):
    """twee borden met eten op de eettafel"""
    d = ImageDraw.Draw(img)
    for x in (560, 720):
        box = (x - 75, 760, x + 75, 798); WACHT.plaats("bord", box, op="tafel")
        d.ellipse(box, fill=(250, 250, 250), outline=INK, width=4); d.ellipse((x - 40, 766, x + 40, 790), fill=(230, 180, 90))
        d.ellipse((x - 20, 768, x + 12, 784), fill=(200, 70, 50))
    STAAT.add("diner")
def auto(img, breed, x, voet, op):
    s_ = sprite("supercar", breed); dx, dy = WACHT.plaats("supercar", (x - s_.width / 2, voet - s_.height, x + s_.width / 2, voet), op=op)
    left, top = int(x + dx - s_.width / 2), int(voet + dy - s_.height); img.paste(s_, (left, top), s_)
    if left < 0 or left + s_.width > W: pass
    return left, top, s_.width, s_.height

# ---------- scènes: wie staat waar ----------
def figuren(n, t):
    nu = nu_i(t)
    if n in ("winkeltje", "slot"):
        yg = ("hoek", -16, 60)                                                                # koffie in de hand
        kg = "wijs" if nu == I_KASSA else None
        f = [("kassa", 560, 1190, schaal("winkeltje", "kassa", 1190), kg, -0.7, None)]
        if n == "slot":
            yg = None if t < T_AGAIN else ("hoek", -16, 60)
            f = []
        return f + [("you", 290, 1540, schaal("winkeltje", "you", 1540), yg, 0.5 if n == "winkeltje" else 0.0, None)]
    if n == "oprit":
        bg_ = "juich" if nu == I_BUUR else "wijslinks"                                   # buurman wijst trots naar de auto, daarna 'wat?!'
        return [("you", 200, 1720, schaal("oprit", "you", 1720), "wijs" if T_BUUR <= t < Z[I_BUUR][0] else None, 0.6, None),
                ("buur", 780, 1660, schaal("oprit", "buur", 1660), bg_, -0.5 if nu == I_BUUR else 0.3, None)]
    if n == "eetkamer":
        dg = "schouders" if nu == I_LIEFDE and t <= Z[I_LIEFDE][1] else None
        sg = "heupen" if nu == I_SISRIJK else None
        return [("dad", 360, 1260, schaal("eetkamer", "dad", 1260), dg, 0.5, None),
                ("sis", 880, 1290, schaal("eetkamer", "sis", 1290, 0.8), sg, -0.6, None)]
    if n == "beurs":
        bg_ = "wijslinks" if nu == I_LUNCH else None
        t_in = kw(I_WERK, "walks", -0.4); a_ = ps.ease(min(1, max(0, (t - t_in) / 1.0)))      # 2 dec: de baas loopt echt binnen ("walks in")
        bx = 1200 + (770 - 1200) * a_; bl = (t - t_in) * 2.2 if 0 < a_ < 1 else None
        return [("you", 230, 1380, schaal("beurs", "you", 1380), None, 0.6, None),
                ("boss", bx, 1340, schaal("beurs", "boss", 1340), bg_, -0.5, bl)]
    if n == "woonkamer":
        dg = ("hoek", -16, 105) if nu == I_LENEN else None                                     # papa houdt zijn hand op: lenen
        return [("dad", 300, 1820, schaal("woonkamer", "dad", 1820), dg, 0.6, None),
                ("sis", 740, 1780, schaal("woonkamer", "sis", 1780, 0.8), ("hoek", -16, 150) if T_KOEK - 0.15 <= t < T_KOEK + 0.55 else ("hoek", -16, 60), -0.5, None)]
    return []

# ---------- camera: wijd + langzaam inzoomen; harde wissel naar wie praat (zoals Black Friday) ----------
WIJD = {"winkeltje": (470, 1080, 1.0), "oprit": (540, 1120, 1.0), "eetkamer": (540, 900, 1.0), "beurs": (540, 1000, 1.0),
        "woonkamer": (540, 1350, 1.15), "slot": (420, 1000, 1.08)}
def shot(t):
    """(sleutel, cx, cy, zm) van het shot op tijd t"""
    sc = scene(t); n = sc["naam"]; nu = nu_i(t)
    if nu is not None and Z[nu][4] == "KASSA": return (n, nu), 420, 1000, 1.2   # jij + ballon blijven in beeld
    if nu is not None and Z[nu][4] in LIJF and n == "eetkamer":                # beide + papa's ballon heel in beeld
        naam = LIJF[Z[nu][4]]; return (n, nu), (440 if naam == "dad" else 610), 980, 1.14
    if nu is not None and Z[nu][4] in LIJF and n == "woonkamer": return (n, nu), 590, 1450, 1.24   # beide in beeld (ballon zusje)
    if nu is not None and Z[nu][4] in LIJF and n != "slot":
        naam = LIJF[Z[nu][4]]
        for f in figuren(n, t):
            if f[0] == naam:
                hx, hy = hoofd(*f[:4]); return (n, nu), hx, hy + 250, 1.28
    cx, cy, zm = WIJD[n]; return (n, "wijd", nu if n != "slot" else 0), cx, cy, zm
CAMTRACK = []
def _maak_track():
    vorige, t_shot = None, 0.0
    for i in range(int((EIND + 1) * FPS)):
        t = i / FPS; k, cx, cy, zm = shot(t)
        if k[:2] != (vorige or (None, None))[:2]: t_shot = t
        vorige = k; zm = zm + min(0.16, (t - t_shot) * 0.045)                       # langzaam inzoomen binnen elk shot
        CAMTRACK.append((cx + math.sin(t * 0.7) * 12, cy, zm))
_maak_track()
NU_T = [0.0]
def crop_bij(t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); return (x0, y0, x0 + bw, y0 + bh)
def camera(img, t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    CROP[0] = crop_bij(t); x0, y0 = CROP[0][:2]
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.LANCZOS)

ZIE = {"coffee": ["koffie"], "health bar": ["tekst:HEALTH"], "forty": ["tekst:40 HP"], "supercar": ["supercar"],
       "one hundred": ["tekst:100 HP"], "dinner": ["bord"], "twelve": ["tekst:12 HP"], "boss fight": ["tekst:BOSS FIGHT"],
       "cookie": ["koekje"], "nine hundred": ["tekst:999 HP"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you order a coffee": ["koffie-you", "kassa"], "a health bar pops up over your head": ["saldo-you"],
                        "forty hp": ["saldo-you"], "one coffee plus five hp": ["kassa:wijs", "koffie-you"],
                        "the neighbor polishes his supercar": ["buur", "supercar"], "full health one hundred": ["saldo-buur", "tekst:100 HP"],
                        "the car heals me": ["buur:juich", "supercar"], "dad cooks": ["dad", "bord"],
                        "your sister drops to twelve": ["saldo-sis", "sis"], "i'm at twelve hp": ["sis:heupen", "tekst:12 HP"],
                        "that's called flavor": ["dad:schouders"], "your boss walks in": ["boss"],
                        "his bar just says boss fight": ["saldo-boss", "tekst:BOSS FIGHT"], "where's my report": ["boss:wijslinks"],
                        "your sister eats one cookie": ["koekje", "sis"], "nine hundred ninety-nine hp": ["tekst:999 HP"],
                        "cookies are a power-up": ["koekje", "saldo-sis"], "can i have a cookie": ["leen", "koekje"],
                        "full health or a million dollars": ["tekst:OR $1 MILLION?"], "your health bar pops up again": ["saldo-you"],
                        "that's called flavor.": ["!dad:juich"]})
EIND_VRAAG = "FULL HEALTH OR $1 MILLION?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("FULL HEALTH", W / 2, 1320, 100, (90, 230, 110), p_), ("OR $1 MILLION?", W / 2, 1435, 100, KL["geel"], p_)]
    return k

def hp(n, naam, t):
    """(tekst, vulling) van iemands balk, of None (geen balk in deze scène)"""
    if naam == "you" and n == "winkeltje":
        v = max(40, 44 - 1.5 * t) if t < T_DROP else max(36, 40 - 1.5 * (t - T_DROP))
        if t >= T_PLUS: v = min(41, 36 + (t - T_PLUS) * 12)
        return f"{math.ceil(v)} HP", v / 100
    if naam == "you" and n == "slot" and t >= T_AGAIN: return "40 HP", 0.4
    if naam == "buur" and t >= T_BUUR: return "100 HP", 1.0
    if naam == "sis" and n == "eetkamer":
        v = 100 if t < T_BITE else max(12, 100 - (t - T_BITE) * 150); return f"{math.ceil(v)} HP", v / 100
    if naam == "boss" and t >= T_BOSS: return "BOSS FIGHT", 1.0
    if naam == "sis" and n == "woonkamer": return ("999 HP", 1.0) if t >= T_SIS else ("12 HP", 0.12)
    return None
def saldo_tijd(n, naam, t):
    if hp(n, naam, t) is None: return None
    return {"you": T_YOU if n == "winkeltje" else T_AGAIN, "buur": T_BUUR, "boss": T_BOSS}.get(naam, Zs(I_DINER) if n == "eetkamer" else Zs(I_ZUS))

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2); NU_T[0] = t
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("v-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    if bgn == "winkeltje": bordje(img)
    if n == "oprit": auto(img, 860, 470, 1290, "oprit")
    if n == "eetkamer": borden(img)
    figs = figuren(n, t_b); koppen = teken(img, figs, t_b, nu)
    for naam, x, y, s, g, *_ in figs:
        S = s * ps.C[naam].get("groot", 1.0)
        if naam == "you" and isinstance(g, tuple): koffie(img, "you", *rhand("you", x, y, s, g), S)
        if naam == "sis" and n == "woonkamer" and t_b >= T_KOEK - 0.3: koekje(img, "sis", *rhand("sis", x, y, s, g), S, t_b)
        if naam == "dad" and isinstance(g, tuple) and n == "woonkamer": STAAT.add("leen")
    for naam, x, y, s, *_ in figs:
        t0 = saldo_tijd(n, naam, t_b)
        if t0 is not None and t_b >= t0:
            S = s * ps.C[naam].get("groot", 1.0); waarde, frac = hp(n, naam, t_b)
            saldo(img, naam, koppen[naam][0], koppen[naam][1], waarde, frac, t_b, t0, sch=max(0.75, min(1.15, S * 0.62)))
    voor_camera = img
    img = camera(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    c0, c1, c2, c3 = CROP[0]                               # 1 dec (eigen controle): saldo-ballon half buiten beeld -> nieuwe LAYOUT-controle
    for nm, (b0, b1, b2, b3) in WACHT.dit_frame:
        if nm.startswith("saldo-") and (b0 < c0 - 2 or b2 > c2 + 2 or b1 < c1 - 2):
            LAYOUT.add(f"{t:.1f} s: ballon {nm} valt (deels) buiten beeld")
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        kk = koppen_nu(t_b)
        for naam, (hx_, top_) in koppen.items():           # naamlabels (niet als het saldo al boven het hoofd hangt)
            t0 = saldo_tijd(n, naam, t_b)
            if t0 is not None and t_b >= t0: continue
            continue
            tekst, kl = NAAM[naam]; X = (hx_ - cx0) * zm_; Yl = (top_ - cy0) * zm_
            if Yl < 90: continue
            ps.W, ps.H = W, H; ps.label(img, tekst, X, Yl - 45, kl, 0.55)
            bw_ = 14 * len(tekst) + 40; LABELS.append((tekst, (X - bw_ / 2, Yl - 70, X + bw_ / 2, Yl - 20)))
        for s, x, y, m, kl, sch in kk: kop(img, s, x, y, m, kl, sch)
        if n in PLAATS and t_b - sc["t"] < 1.6 and n != "winkeltje":   # plaatskaartje bij elke nieuwe plek
            p_ = ps.ease((t_b - sc["t"]) / 0.25); ps.label(img, PLAATS[n], 150 + 60 * p_, 110, (255, 255, 255), 0.75)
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
    ting = _fade(_drukste(_laad("ting"), 0.5)); slok = _fade(_drukste(_laad("slok"), 0.6)); hap = _fade(_drukste(_laad("hap"), 0.5))
    stempel = _fade(_drukste(_laad("stempel"), 0.4))
    zet_(0.05, "ting", ting, 0.4, "saldo-you"); zet_(T_PLUS, "slok", slok, 0.5, "koffie"); zet_(T_BUUR, "ting", ting, 0.45, "saldo-buur")
    zet_(T_BITE, "hap", hap, 0.5, "bord"); zet_(T_BOSS, "stempel", stempel, 0.4, "saldo-boss"); zet_(T_KOEK + 0.2, "hap", hap, 0.5, "koekje")
    zet_(T_SIS, "ting", ting, 0.5, "saldo-sis"); zet_(T_AGAIN, "ting", ting, 0.45, "saldo-you")
    uit /= max(1, np.abs(uit).max() / 0.9); sf.write(HIER / "sfx.wav", uit, GSR)
def geluidcheck():
    fout = []
    for t, n, zie in GELUIDEN:
        frame(t + 0.15); gezien = {x[0] for x in WACHT.dit_frame} | set(GEZ)
        if zie not in gezien: fout.append(f"{t:.1f} s: geluid '{n}' maar '{zie}' is niet in beeld")
    return fout

def luidheid(mp4):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(mp4), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); P = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return float(I[-1]), float(P[-1])
def luidheid_herstel(mp4):
    """piek begrenzen met een limiter na loudnorm (poort: -15,5..-12,5 LUFS, piek <= -0,9 dB). Beeld wordt alleen gekopieerd."""
    li, pk = luidheid(mp4); print(f"LUIDHEID voor: {li:.1f} LUFS, piek {pk:.1f} dB")
    if -15.5 <= li <= -12.5 and pk <= -0.9: return
    tmp = mp4.with_name(mp4.stem + "-tmp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.75:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(tmp)], check=True)
    os.replace(tmp, mp4); li, pk = luidheid(mp4); print(f"LUIDHEID na: {li:.1f} LUFS, piek {pk:.1f} dB")
    if li < -15.5:                                         # 1 dec: limiter maakte het te zacht (-16,0): versterken tot -14 en opnieuw begrenzen
        tmp = mp4.with_name(mp4.stem + "-tmp.mp4"); g = -14.0 - li
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", f"volume={g:.2f}dB,alimiter=limit=0.8:level=false",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(tmp)], check=True)
        os.replace(tmp, mp4); li, pk = luidheid(mp4); print(f"LUIDHEID na versterken: {li:.1f} LUFS, piek {pk:.1f} dB")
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
