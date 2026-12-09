"""What If Everyone Could See Your Screen Time?-short (9 dec 2026, market-doodle-automaat, account oud), staand 1080x1920, gebouwd op short-respawn/maak_short.py (alle wachters).
Opbouw (toppers + rustige doorlopende lijn, les 7 dec): schoolbus (jouw getal 3H boven je hoofd, chauffeur) -> schoolplein (5H, juf wijst) -> kantine (crush met 0H, "Ew")
-> wending: jij gooit je telefoon in de prullenbak -> voetbalveld (getal stopt) -> veranda (papa's preek, zijn getal 15H springt op) -> jij gooit papa's telefoon ook weg
-> slot: middernacht, alle getallen naar 0, SCREEN TIME OR SEARCH HISTORY? + loop.
5 nieuwe decors + 4 voorwerpen (ComfyUI, lokaal). Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If Everyone Could See Your Screen Time? 📱"
NAAM_MP4 = "short-schermtijd"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["boss"] = dict(ps.C["boss"], shirt=(28, 38, 88))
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
EIND = Z[-1][1] + 1.3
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
LIJF = {"YOU": "you", "DAD": "dad", "TEACH": "teach", "SIS": "sis", "DRIVER": "driver"}
NAAMTEKST = {"you": "YOU", "dad": "DAD", "teach": "TEACHER", "sis": "CRUSH", "driver": "BUS DRIVER"}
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
    m = MAAT["r-" + bgn]["maat"]; return f * m["k"] * (y - m["horizon"]) / (306 * ps.C[naam].get("groot", 1.0))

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
HOEK = {"telefoon": (None, -32), "nee": (None, None), "wijslinks": (-100, None), "zwaai": (None, 150), "wijs": (None, 100), "vast": (None, 70), "juich": (-160, 160), "duim": (None, 125), "hoofdhanden": (-172, 172),
        "armen-open": (-75, 75), "schrik": (-128, 128), "schouders": (-60, 60), "praat": (-25, 30), "heupen": (None, None), "gooi": (None, 160)}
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

GROND = {}; KNIP = {}
def teken(img, figs, t, nu):                                # figs: (naam, x, y, s, gebaar, kijk, loop)
    koppen = {}
    for naam, x, y, s, geb, kijk, loop in figs:
        laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        g_teken = "zwaai" if geb == "gooi" else geb
        hx, hy = ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=luid(t, naam),
                             knipper=(t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                             verbaasd=VERBAASD(naam, t), boos=BOOS(naam, t), gebaar=g_teken if loop is None else "rennen")
        laag = laag.resize((W, H), Image.LANCZOS)
        if naam in KNIP:
            a_ = np.asarray(laag).copy(); a_[int(KNIP[naam]):, :, 3] = 0; laag = Image.fromarray(a_)
        img.paste(laag, (0, 0), laag)
        koppen[naam] = (hx, hy); S = s * ps.C[naam].get("groot", 1)
        GEZ[naam] = (*hoofd(naam, x, y, s), S); GEB[naam] = "rennen" if loop is not None else geb
        WACHT.persoon(naam, GROND.get(naam, y), 306 * S)
        kx, ky = hoofd(naam, x, y, s); lijf = (x - 48 * S, y - 197 * S, x + 48 * S, min(y - 92 * S, KNIP.get(naam, 9999)))
        FW.figuur(naam, laag, (kx, ky, 60 * S), lijf, _handen(naam, x, y, s, GEB[naam]), kleur=ps.C[naam]["shirt"], diepte=y)
    return koppen
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_DRV, I_BELL, I_TEACH, I_LUNCH, I_EW = zi("In this world"), zi("Three hours"), zi("By the first"), zi("Five hours? Put"), zi("At lunch"), zi("Five hours? Gross")
I_TRASH, I_SOCCER, I_DAD, I_WORK, I_DADTRASH, I_SLOT = zi("So you throw your"), zi("All afternoon"), zi("That night"), zi("Those were"), zi("So you throw Dad"), zi("At midnight")
def Zs(i): return Z[i][0] - 0.1
T_FIVE = kw(I_BELL, "five", 0.1); T_ZERO = kw(I_LUNCH, "zero", -0.15)
T_GOOI = kw(I_TRASH, "throw", -0.05); T_IN = kw(I_TRASH, "trash", 0.1)
T_STOP = kw(I_SOCCER, "stops", -0.1); T_POP = kw(I_DAD, "pops", -0.1)
T_GOOI2 = kw(I_DADTRASH, "throw", -0.05); T_IN2 = kw(I_DADTRASH, "trash", 0.1)
T_NACHT = kw(I_SLOT, "midnight", -0.2); T_NUL = kw(I_SLOT, "zero", -0.6); T_VRAAG = kw(I_SLOT, "would", -0.1)
SC = [dict(t=0, naam="bus"), dict(t=Zs(I_BELL), naam="plein"), dict(t=Zs(I_LUNCH), naam="kantine"), dict(t=Zs(I_SOCCER), naam="veld"),
      dict(t=Zs(I_DAD), naam="veranda"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"bus": "bus", "plein": "plein", "kantine": "kantine", "veld": "veld", "veranda": "veranda", "slot": "veranda"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
def VERBAASD(naam, t):
    if naam == "you" and T_POP <= t < Z[I_WORK][1]: return True
    if naam == "driver" and Zs(I_DRV) <= t: return True
    if naam == "dad" and Zs(I_DADTRASH) <= t < Zs(I_SLOT): return True
    return False
def BOOS(naam, t):
    return (naam == "teach" and Zs(I_TEACH) <= t) or (naam == "sis" and Zs(I_EW) <= t) or (naam == "dad" and Zs(I_DAD) <= t < T_POP)

# ---------- het idee: het schermtijd-getal ----------
def mins_you(t):
    if t >= Zs(I_SLOT): m0 = mins_you(Zs(I_SLOT) - 0.01); return int(m0 * (1 - ps.ease((t - T_NUL) / 0.6))) if t >= T_NUL else m0
    if t >= T_IN: return mins_you(T_IN - 0.01)                               # telefoon weg: getal stopt
    a = Zs(I_BELL)
    if t < a: return int(178 + t * 1.0)
    m_a = int(178 + a)
    if t < T_FIVE: return int(m_a + (300 - m_a) * ps.ease((t - a) / max(0.3, T_FIVE - a)))
    return int(300 + (t - T_FIVE) * 1.0)
ANDER = {"driver": 65, "teach": 35, "sis": 0, "dad": 900}
def mins(naam, t):
    if naam == "you": return mins_you(t)
    m0 = ANDER[naam]
    if t >= T_NUL: return int(m0 * (1 - ps.ease((t - T_NUL) / 0.6)))
    return m0
def fmt(m): return f"{m // 60}H {m % 60:02d}M"
def kleur(m): return (120, 230, 140) if m < 60 else ((255, 214, 64) if m < 270 else (255, 95, 85))
def getal(img, naam, t):
    """het getal boven het hoofd (in de wereld, zoomt mee met de camera)"""
    if naam not in GEZ: return
    if naam == "dad" and t < T_POP: return
    x, y, S = GEZ[naam]; m = mins(naam, t); s_ = fmt(m)
    p = ps.pop((t - T_POP) / 0.35) if naam == "dad" and t < T_POP + 0.4 else 1.0
    f = font(FB, int(38 * S * p)); d = ImageDraw.Draw(img); b = d.textbbox((0, 0), s_, font=f); w_ = b[2] - b[0] + 30 * S; h_ = 58 * S * p
    cy = y - 78 * S; kl = kleur(m)
    if naam == "dad" and T_POP <= t < T_POP + 1.6 and int(t * 6) % 2 == 0: kl = (255, 255, 255)
    gloed(img, x, cy, w_ * 0.75, kl=kl, sterk=0.35)
    box = (x - w_ / 2, cy - h_ / 2, x + w_ / 2, cy + h_ / 2)
    d.rounded_rectangle(box, int(20 * S), fill=(30, 28, 44), outline=kl, width=max(3, int(6 * S)))
    d.text((x, cy), s_, font=f, fill=kl, anchor="mm")
    SCHERM.append(s_); STAAT.add(f"getal-{naam}"); STAAT.add(f"getal-{naam}-{m // 60}")
    if m == 0: STAAT.add("getal-nul" if naam == "you" else f"getal-{naam}-0")
    if naam == "you" and T_IN <= t < Zs(I_SLOT):                              # pauzeteken: het getal staat stil
        px = box[0] - 46 * S; d.rounded_rectangle((px, cy - 20 * S, px + 13 * S, cy + 20 * S), int(4 * S), fill=(255, 255, 255), outline=INK, width=3)
        d.rounded_rectangle((px + 21 * S, cy - 20 * S, px + 34 * S, cy + 20 * S), int(4 * S), fill=(255, 255, 255), outline=INK, width=3)
        STAAT.add("getal-stop")
    WACHT.plaats(f"getal-{naam}", box, op="beeld")

STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    r = max(2, r); yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def ding(img, n, cx, voet, breed, op, naam=None, spiegel=False, alpha=1.0, hoek=0):
    s_ = sprite(n, breed, spiegel)
    if hoek: s_ = s_.rotate(hoek, expand=True, resample=Image.BICUBIC)
    box = (cx - s_.width / 2, voet - s_.height, cx + s_.width / 2, voet)
    WACHT.plaats(naam or n, box, op=op)
    if alpha < 1.0:
        s_ = s_.copy(); s_.putalpha(s_.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(s_, (int(box[0]), int(box[1])), s_); STAAT.add(naam or n); return box
def telefoon(img, naam, hx, hy, S, t):
    w, h = 40 * S, 70 * S; box = (hx - w / 2, hy - h * 0.75, hx + w / 2, hy + h * 0.25)
    WACHT.plaats("telefoon", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "telefoon", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(6 * S), fill=(30, 30, 38), outline=INK, width=max(2, int(3 * S)))
    d.rectangle((box[0] + 4 * S, box[1] + 6 * S, box[2] - 4 * S, box[3] - 6 * S), fill=(120, 190, 240))
    STAAT.add("telefoon"); STAAT.add(f"{naam}:telefoon")
def vlucht(img, t, t0, t1, a, b, boog=260):
    """telefoon vliegt in een boog van a naar b (draaiend)"""
    g = (t - t0) / max(0.2, t1 - t0)
    if not (0 <= g < 1): return
    x = a[0] + (b[0] - a[0]) * g; y = a[1] + (b[1] - a[1]) * g - boog * math.sin(math.pi * g)
    s_ = sprite("telefoon", 70).rotate(-540 * g, expand=True, resample=Image.BICUBIC)
    img.paste(s_, (int(x - s_.width / 2), int(y - s_.height / 2)), s_)
    WACHT.plaats("telefoon-vlucht", (x - 40, y - 60, x + 40, y + 60), op="beeld"); STAAT.add("telefoon-vlucht")
def naamlabel(img, naam, t):
    if naam not in GEZ: return
    x, y, S = GEZ[naam]; tekst = NAAMTEKST[naam]
    cx0, cy0, cx1, cy1 = CROP[0]; zm = W / (cx1 - cx0); X = (x - cx0) * zm; Y = (y - 165 * S - cy0) * zm
    f = font(FB, 42); d = ImageDraw.Draw(img); b = d.textbbox((0, 0), tekst, font=f); w_ = b[2] - b[0] + 34
    X = min(max(X, w_ / 2 + 20), W - w_ / 2 - 20); Y = max(Y, 330)
    d.rounded_rectangle((X - w_ / 2, Y - 32, X + w_ / 2, Y + 28), 18, fill=(255, 255, 255), outline=INK, width=4)
    d.text((X, Y - 2), tekst, font=f, fill=INK, anchor="mm"); SCHERM.append(tekst); LABELS.append((naam, (X - w_ / 2, Y - 32, X + w_ / 2, Y + 28)))

# ---------- HUD bovenaan: jouw schermtijd ----------
def hud(img, t):
    d = ImageDraw.Draw(img); p = ps.ease(t / 0.3)
    bx = (60, 50 - (1 - p) * 300, W - 60, 220 - (1 - p) * 300)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 28, fill=(0, 0, 0)); d.rounded_rectangle(bx, 28, fill=(34, 30, 52), outline=INK, width=6)
    m = mins_you(t); kl = kleur(m)
    tx, ty = bx[0] + 70, bx[1] + 85                                        # telefoontje (zelf getekend)
    d.rounded_rectangle((tx - 24, ty - 42, tx + 24, ty + 42), 8, fill=(30, 30, 38), outline=(255, 255, 255), width=4)
    d.rectangle((tx - 16, ty - 32, tx + 16, ty + 30), fill=kl)
    d.text((tx + 60, ty - 36), "YOUR SCREEN TIME", font=font(FB, 40), fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=INK)
    d.text((tx + 60, ty + 26), fmt(m), font=font(FB, 66), fill=kl, anchor="lm", stroke_width=4, stroke_fill=INK)
    SCHERM.extend(["YOUR SCREEN TIME", fmt(m)])

# ---------- scènes: wie staat waar ----------
POS = {}                                                                     # ingevuld na het bekijken van de decors (plaat.jpg)
def figuren(n, t):
    GROND.clear(); KNIP.clear(); uit = []
    if n == "bus":
        uit.append(("driver", 320, 1450, schaal("bus", "driver", 1450, 0.85), "wijs" if t >= Zs(I_DRV) else None, 0.5, None))
        uit.append(("you", 730, 1600, schaal("bus", "you", 1600, 0.85), "telefoon", -0.3, None))
    if n == "plein":
        g = ps.ease((t - Zs(I_BELL)) / 2.2); x = 150 + 330 * g
        uit.append(("you", x, 1560, schaal("plein", "you", 1560, 0.85), "telefoon", 0.4, t * 2.4 if g < 1 else None))
        uit.append(("teach", 820, 1500, schaal("plein", "teach", 1500, 0.85), "wijslinks" if t >= Zs(I_TEACH) else "heupen", -0.5, None))
    if n == "kantine":
        T_ = POS.get("tafel", 1150); GROND.update(you=1375, sis=1375); KNIP.update(you=T_, sis=T_)
        g_you = "telefoon" if t < T_GOOI else ("gooi" if t < T_IN + 0.3 else "schouders")
        uit.append(("you", 440, 1375, schaal("kantine", "you", 1375, 0.85), g_you, 0.4, None))
        g = ps.ease((t - Zs(I_LUNCH)) / 1.2); xs = 1250 - 530 * g
        uit.append(("sis", xs, 1375, schaal("kantine", "sis", 1375, 0.85), "armen-open" if t >= Zs(I_EW) and t < T_GOOI else None, -0.5, t * 2.4 if g < 1 else None))
    if n == "veld":
        g = (t - Zs(I_SOCCER)) / max(1.0, Z[I_SOCCER][1] + 0.3 - Zs(I_SOCCER)); x = 900 - 520 * g
        uit.append(("you", x, 1650, schaal("veld", "you", 1650, 0.85), None, -0.6, t * 2.6))
    if n in ("veranda", "slot"):
        geb_d = "praat" if t < T_POP else ("telefoon" if t < T_GOOI2 - 0.2 else "schrik")
        if n == "slot": geb_d = None
        geb_y = None
        if n == "veranda":
            geb_y = "wijs" if T_POP <= t < Zs(I_WORK) else ("telefoon" if T_GOOI2 - 0.2 <= t < T_GOOI2 else ("gooi" if T_GOOI2 <= t < T_IN2 + 0.3 else None))
        uit.append(("dad", 790, 1690, schaal("veranda", "dad", 1690, 0.85), geb_d, -0.5, None))
        uit.append(("you", 300, 1700, schaal("veranda", "you", 1700, 0.85), geb_y, 0.5, None))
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
        vorige = k; zm = zm + min(0.12, (t - t_shot) * 0.07)
        CAMTRACK.append((cx + math.sin(t * 1.1) * 24, cy + math.sin(t * 0.8) * 14, zm))
_maak_track()
def crop_bij(t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); return (x0, y0, x0 + bw, y0 + bh)
def cam(img, t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    CROP[0] = crop_bij(t); x0, y0 = CROP[0][:2]
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.LANCZOS)

# ---------- flitsen bij plekwissels en het grote moment ----------
FLITS = [(SC[i]["t"], (255, 255, 255)) for i in range(1, len(SC) - 1)] + [(T_POP, (255, 70, 60)), (T_IN, (255, 255, 255)), (T_IN2, (255, 255, 255)), (T_NACHT, (20, 30, 90))]
def flits(img, t):
    for t0, kl in FLITS:
        g = (t - t0) / 0.2
        if 0 <= g < 1:
            img = Image.blend(img, Image.new("RGB", img.size, kl), 0.8 * (1 - g))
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

ZIE = {"phone": ["telefoon", "telefoon-vlucht"], "trash": ["prullenbak"], "soccer": ["bal"], "number": ["getal-you", "getal-sis", "getal-dad"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"your screen time floats right above your head": ["getal-you", "you"], "everyone can see it": ["getal-you", "getal-driver"],
                        "three hours": ["getal-you-3", "driver"], "you just woke up": ["driver"],
                        "you've scrolled all the way to five hours": ["you:telefoon", "getal-you-5"], "put it away": ["teach:wijslinks", "you:telefoon"],
                        "your crush sits next to you": ["sis", "you"], "her number is zero": ["getal-sis-0"], "gross": ["sis", "getal-you-5"],
                        "you throw your phone straight into the trash": ["telefoon-vlucht", "prullenbak"], "you play soccer": ["bal", "you:rennen"],
                        "your number finally stops": ["getal-stop"], "dad lectures you about screens": ["dad:praat"],
                        "his own number pops up": ["getal-dad-15"], "those were work emails": ["dad:telefoon", "getal-dad-15"],
                        "you throw dad's phone in the trash too": ["telefoon-vlucht", "prullenbak"], "every number resets to zero": ["getal-nul", "maan"],
                        "would you rather show screen time, or search history": ["tekst:SCREEN TIME OR SEARCH HISTORY?", "zoekbalk", "telefoon-denk"]})
EIND_VRAAG = "SCREEN TIME OR SEARCH HISTORY?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("SCREEN TIME", W / 2, 330, 96, (120, 200, 255), p_), ("OR SEARCH HISTORY?", W / 2, 430, 80, (255, 140, 60), p_)]
    return k

def zoekbalk(img, cx, cy, s):
    d = ImageDraw.Draw(img); w_, h_ = 210 * s, 56 * s
    d.rounded_rectangle((cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), int(28 * s), fill=(255, 255, 255), outline=INK, width=5)
    mx, my, r = cx - w_ / 2 + 36 * s, cy - 4 * s, 14 * s
    d.ellipse((mx - r, my - r, mx + r, my + r), outline=INK, width=5); d.line((mx + r * 0.7, my + r * 0.7, mx + r * 1.6, my + r * 1.6), fill=INK, width=6)
    for k in range(3): d.rounded_rectangle((mx + 34 * s + k * 42 * s, cy - 6 * s, mx + 64 * s + k * 42 * s, cy + 6 * s), 5, fill=(170, 170, 190))
    STAAT.add("zoekbalk"); WACHT.plaats("zoekbalk", (cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), op="beeld")

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2)
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("r-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    if n == "slot":                                                           # middernacht: donkerder + maan
        img = Image.blend(img, Image.new("RGB", img.size, (10, 14, 50)), 0.35)
        d = ImageDraw.Draw(img); d.ellipse((70, 450, 190, 570), fill=(250, 245, 210), outline=INK, width=4); d.ellipse((112, 440, 220, 548), fill=(40, 46, 90))
        STAAT.add("maan")
    figs = figuren(n, t_b)
    if n == "kantine":
        WACHT.plaats("tafel", POS.get("tafelbox", (150, 1120, 930, 1560)), op="beeld")
        ding(img, "prullenbak", 190, 1770, 200, "vloer")
    if n == "veranda" and t_b >= T_GOOI2 - 0.5: ding(img, "prullenbak", 545, 1770, 190, "vloer")
    if n == "veld":
        g = (t_b - Zs(I_SOCCER)) / max(1.0, Z[I_SOCCER][1] + 0.3 - Zs(I_SOCCER)); xb = 900 - 520 * g - 120
        bal_ = sprite("bal", 90).rotate(g * 900, resample=Image.BICUBIC); img.paste(bal_, (int(xb - 45), int(1650 - 92)), bal_)
        WACHT.plaats("bal", (xb - 45, 1650 - 92, xb + 45, 1650), op="vloer"); STAAT.add("bal")
    koppen = teken(img, figs, t_b, nu)
    hand = {}
    for naam, x, y, s, g, kijk_, loop in figs:
        S = s * ps.C[naam].get("groot", 1.0)
        if g == "telefoon" and loop is None or (g == "telefoon" and naam == "you"): telefoon(img, naam, *rhand(naam, x, y, s, g), S, t_b)
        if g in ("telefoon", "gooi"): hand[naam] = rhand(naam, x, y, s, "telefoon")
    if n == "kantine": vlucht(img, t_b, T_GOOI, T_IN, POS.get("hand_you", hand.get("you", (520, 1300))), (190, 1640))
    if n == "veranda": vlucht(img, t_b, T_GOOI2, T_IN2, POS.get("hand_you2", hand.get("you", (380, 1450))), (545, 1650), boog=120)
    for naam in GEZ: getal(img, naam, t_b)
    if n == "slot" and t_b >= T_VRAAG - 0.5:
        p_ = ps.ease((t_b - T_VRAAG + 0.5) / 0.4); d = ImageDraw.Draw(img)
        for bx_, by_ in ((290, 760), (790, 760)):
            r_ = 175 * p_; yb = by_ + 10 * math.sin(t_b * 3 + bx_)
            d.ellipse((bx_ - r_, yb - r_ * 0.75, bx_ + r_, yb + r_ * 0.75), fill=(255, 255, 255), outline=INK, width=6)
        if p_ > 0.6:
            ding(img, "telefoon", 290, 760 + 80 + 10 * math.sin(t_b * 3 + 290), 110, "beeld", naam="telefoon-denk")
            zoekbalk(img, 790, 760 + 10 * math.sin(t_b * 3 + 790), 1.3)
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        hud(img, t_b)
        sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
        if sp and sp in GEZ: naamlabel(img, sp, t_b)
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG); SCHERM.append(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    img = flits(img, t_b)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=WACHT.dit_frame, teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()},
           gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

GELUIDEN = []
def geluid():
    """geen zoemer, geen watergeluid: ting als een getal opspringt, plof als een telefoon in de prullenbak valt, klok bij middernacht"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    plof = _fade(_drukste(_laad("plof"), 0.4)); ting = _fade(_drukste(_laad("ting"), 0.5)); klok = _fade(_drukste(_laad("klok"), 0.8))
    zet_(0.1, "ting", ting, 0.35, "getal-you"); zet_(T_ZERO, "ting", ting, 0.35, "getal-sis"); zet_(T_IN, "plof", plof, 0.45, "prullenbak")
    zet_(T_POP, "ting", ting, 0.45, "getal-dad"); zet_(T_IN2, "plof", plof, 0.45, "prullenbak"); zet_(T_NACHT, "klok", klok, 0.3, "maan")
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
