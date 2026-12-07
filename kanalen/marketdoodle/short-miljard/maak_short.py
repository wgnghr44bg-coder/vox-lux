"""What If You Had to Spend $1 Billion in 24 Hours?-short (7 dec 2026, market-doodle-automaat, account oud), staand 1080x1920, gebouwd op short-batterij/maak_short.py (alle wachters).
Opbouw = Black Friday: haak balkon (middernacht, $1.000.000.000 op de telefoon, papa schrikt) -> regelkaart (1 cent over = alles weg, kasteel/jet/raket vervagen)
-> balkon (papa: start shopping) -> veiling 9:00 (kasteel, SOLD!) -> landingsbaan 12:00 (jet landt, mama met zonnebrand) -> stadion 18:00 (voetbal, COACH DAD)
-> raketbasis 23:00 (raket stijgt op, $3 over) -> kiosk 23:59 (kraslot wint weer $1.000.000.000, confetti, oh no) -> slot: VOLCANO OR SUBMARINE? + loop.
6 nieuwe decors (ComfyUI, lokaal) + 2 zelf getekende kaarten. Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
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

TITEL = "What If You Had to Spend $1 Billion in 24 Hours? 💸"
NAAM_MP4 = "short-miljard"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["boss"] = dict(ps.C["boss"], shirt=(28, 38, 88))             # 1 dec: pak van de baas leek op de broek van "you" (figuurwachter)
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
LIJF = {"YOU": "you", "DAD": "dad", "BOSS": "boss", "MOM": "mom"}
NAAM = {"you": ("YOU", (255, 215, 60)), "dad": ("DAD", (120, 220, 140)), "sis": ("SISTER", (255, 150, 200)),
        "boss": ("BOSS", (170, 190, 255)), "mom": ("MOM", (200, 160, 255))}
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
    vervang = {}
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
HOEK = {"telefoon": (None, -32), "nee": (None, None), "wijslinks": (-100, None), "zwaai": (None, 150), "wijs": (None, 100), "vast": (None, 70), "juich": (-160, 160), "duim": (None, 125), "hoofdhanden": (-172, 172),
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
    koppen = {}; n = scene(t)["naam"]
    sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
    for naam, x, y, s, geb, kijk, loop in figs:
        emo = emotie(t, nu) if (sp is None or naam == sp) else None
        slp = False
        moe = False
        laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        hx, hy = ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=0.0 if slp else luid(t, naam),
                             knipper=slp or (t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                             verbaasd=VERBAASD(naam, t), boos=moe or (emo == "verdriet" and naam == sp), gebaar=geb if loop is None else "rennen")
        laag = laag.resize((W, H), Image.LANCZOS); img.paste(laag, (0, 0), laag)
        koppen[naam] = (hx, hy); S = s * ps.C[naam].get("groot", 1)
        GEZ[naam] = (*hoofd(naam, x, y, s), S); GEB[naam] = "rennen" if loop is not None else geb
        WACHT.persoon(naam, y, 306 * S)
        kx, ky = hoofd(naam, x, y, s); lijf = (x - 48 * S, y - 197 * S, x + 48 * S, y - 92 * S)
        FW.figuur(naam, laag, (kx, ky, 60 * S), lijf, _handen(naam, x, y, s, GEB[naam]), kleur=ps.C[naam]["shirt"], diepte=y)
    return koppen
def VERBAASD(naam, t):
    """wie het nieuwe miljard ziet, schrikt"""
    return naam == "you" and T_WIN + 0.1 <= t < Z[I_OHNO][0]
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_SHOP, I_CASTLE, I_SOLD, I_NOON, I_SUN = zi("At midnight"), zi("Then start"), zi("At nine"), zi("Sold"), zi("At noon"), zi("Did you")
I_SIX, I_COACH, I_ELEVEN, I_KRAS, I_OHNO, I_SLOT = zi("At six"), zi("I'm the coach"), zi("At eleven"), zi("With one minute"), zi("Oh no"), zi("Quick")
def Zs(i): return Z[i][0] - 0.1
T_MILJARD = kw(I_OPEN, "billion", -0.1); T_REGEL = kw(I_OPEN, "One", -0.15); T_KWIJT = kw(I_OPEN, "lose", -0.1)
T_CASTLE = kw(I_CASTLE, "castle", -0.15); T_SOLD = Z[I_SOLD][0] - 0.05; T_JET = kw(I_NOON, "island", -0.15)
T_CLUB = kw(I_SIX, "football", -0.15); T_ROCKET = kw(I_ELEVEN, "rocket", -0.15); T_LANCEER = kw(I_ELEVEN, "Only", 0.0)
T_KRAS = kw(I_KRAS, "scratch", -0.15); T_WIN = kw(I_KRAS, "wins", 0.15); T_VRAAG = kw(I_SLOT, "volcano", -0.15)
SC = [dict(t=0, naam="balkon"), dict(t=T_REGEL, naam="regel"), dict(t=Zs(I_SHOP), naam="balkon2"), dict(t=Zs(I_CASTLE), naam="veiling"),
      dict(t=Zs(I_NOON), naam="landingsbaan"), dict(t=Zs(I_SIX), naam="stadion"), dict(t=Zs(I_ELEVEN), naam="raket"), dict(t=Zs(I_KRAS), naam="kiosk"),
      dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"balkon": "balkon", "regel": "regel", "balkon2": "balkon", "veiling": "veiling", "landingsbaan": "landingsbaan", "stadion": "stadion",
       "raket": "raket", "kiosk": "kiosk", "slot": "slot"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BLIJ = ("Then start", "Sold", "I'm the coach", "Did you")
def emotie(t, nu):
    if nu is None: return None
    return "blij" if any(Z[nu][2].startswith(f_) for f_ in BLIJ) else None

# ---------- het geld en de klok (het idee van de short) ----------
def aftel(v0, v1, t, tx, dur=0.8):
    if t < tx: return v0
    p = ps.ease((t - tx) / dur); return int(round(v0 + (v1 - v0) * p))
def geld(t):
    if t < T_CASTLE: return 1_000_000_000                         # vanaf beeld 1 in beeld (haak: het getal meteen zien)
    if t < T_JET: return aftel(1_000_000_000, 990_000_000, t, T_CASTLE)
    if t < T_CLUB: return aftel(990_000_000, 600_000_000, t, T_JET)
    if t < T_ROCKET: return aftel(600_000_000, 300_000_000, t, T_CLUB)
    if t < T_KRAS: return aftel(300_000_000, 3, t, T_ROCKET)
    if t < T_WIN: return aftel(3, 0, t, T_KRAS, 0.3)
    return aftel(0, 1_000_000_000, t, T_WIN, 0.5)
KLOK = {"balkon": "12:00 AM", "regel": "12:00 AM", "balkon2": "12:00 AM", "veiling": "9:00 AM", "landingsbaan": "12:00 PM", "stadion": "6:00 PM",
        "raket": "11:00 PM", "kiosk": "11:59 PM", "slot": "11:59 PM"}

# ---------- voorwerpen ----------
STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def ding(img, n, cx, voet, breed, op, naam=None, spiegel=False, alpha=1.0):
    """ComfyUI-voorwerp (kasteel, jet, raket, vulkaan, duikboot) met de onderkant op 'voet'"""
    s_ = sprite(n, breed, spiegel); box = (cx - s_.width / 2, voet - s_.height, cx + s_.width / 2, voet)
    WACHT.plaats(naam or n, box, op=op)
    if alpha < 1.0:
        s_ = s_.copy(); s_.putalpha(s_.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(s_, (int(box[0]), int(box[1])), s_); STAAT.add(naam or n); return box
def telefoon(img, naam, hx, hy, S, t):
    w, h = 40 * S, 70 * S; box = (hx - w / 2, hy - h * 0.75, hx + w / 2, hy + h * 0.25)
    WACHT.plaats("telefoon", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "telefoon", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(6 * S), fill=(30, 30, 38), outline=INK, width=max(2, int(3 * S)))
    d.rectangle((box[0] + 4 * S, box[1] + 6 * S, box[2] - 4 * S, box[3] - 6 * S), fill=(120, 230, 140))
    d.text(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), "$", font=font(FB, int(34 * S)), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=INK)
    gloed(img, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 50 * S, kl=(150, 255, 160), sterk=0.4); STAAT.add("telefoon")
def zonnebrand(img, naam, hx, hy, S):
    w, h = 34 * S, 70 * S; box = (hx - w / 2, hy - h * 0.8, hx + w / 2, hy + h * 0.2)
    WACHT.plaats("zonnebrand", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "zonnebrand", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(9 * S), fill=(255, 140, 60), outline=INK, width=max(2, int(3 * S)))
    d.rectangle((hx - 9 * S, box[1] - 14 * S, hx + 9 * S, box[1]), fill=(255, 255, 255), outline=INK, width=max(2, int(3 * S)))
    d.ellipse((hx - 11 * S, box[1] + 18 * S, hx + 11 * S, box[1] + 40 * S), fill=(255, 220, 60), outline=INK, width=2); STAAT.add("zonnebrand")
def kraslot(img, naam, hx, hy, S, t):
    """kraslot in de hand; na het krassen staat er $1,000,000,000 op"""
    w, h = 120 * S, 80 * S; box = (hx - w * 0.2, hy - h * 0.9, hx + w * 0.8, hy + h * 0.1)
    WACHT.plaats("kraslot", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "kraslot", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(8 * S), fill=(255, 230, 120), outline=INK, width=max(2, int(4 * S)))
    vak = (box[0] + 10 * S, box[1] + 14 * S, box[2] - 10 * S, box[3] - 14 * S)
    if t < T_WIN: d.rectangle(vak, fill=(170, 170, 185))
    else:
        d.rectangle(vak, fill=(255, 255, 255)); d.text(((vak[0] + vak[2]) / 2, (vak[1] + vak[3]) / 2), "$1B", font=font(FB, int(30 * S)), fill=(40, 150, 60), anchor="mm")
    if t >= T_WIN: gloed(img, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 160 * S, kl=(255, 225, 90), sterk=0.6)
    STAAT.add("kraslot")
def voetbal(img, x, y, r, t):
    d = ImageDraw.Draw(img); box = (x - r, y - r, x + r, y + r)
    d.ellipse(box, fill=(255, 255, 255), outline=INK, width=5)
    for k in range(5):
        a = t * 4 + k * 2 * math.pi / 5; cx_, cy_ = x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55
        d.regular_polygon((cx_, cy_, r * 0.22), 5, fill=INK)
    d.regular_polygon((x, y, r * 0.25), 5, rotation=math.degrees(t * 4), fill=INK)
    WACHT.plaats("voetbal", box, op="beeld"); STAAT.add("voetbal")
def rook(img, cx, cy, s, t):
    d = ImageDraw.Draw(img)
    for k in range(7):
        a = k * 0.9 + t; r_ = s * (0.6 + 0.4 * math.sin(t * 3 + k))
        x_, y_ = cx + math.cos(a) * s * 0.9 * (k % 3), cy + math.sin(a * 0.5) * s * 0.25
        d.ellipse((x_ - r_, y_ - r_ * 0.75, x_ + r_, y_ + r_ * 0.75), fill=(235, 230, 225), outline=(180, 175, 170), width=3)
    STAAT.add("rook")
def confetti(img, t, t0):
    d = ImageDraw.Draw(img); g = t - t0
    for k in range(60):
        x_ = (k * 137) % W + math.sin(g * 3 + k) * 30; y_ = -40 + ((k * 71) % 600) * 0.4 + g * (380 + (k % 5) * 60)
        if y_ < H: d.rectangle((x_, y_, x_ + 18, y_ + 10), fill=[(255, 215, 60), (90, 200, 110), (255, 120, 150), (120, 190, 255)][k % 4])
    STAAT.add("confetti")

# ---------- HUD: klok + geld (schermlaag) ----------
def hud(img, n, t, t_sc):
    d = ImageDraw.Draw(img); p = ps.ease((t - t_sc) / 0.3) if n == "balkon" else 1.0
    g_ = geld(t); s_geld = f"${g_:,}"; s_klok = KLOK[n]
    bx = (90, 60 - (1 - p) * 300, W - 90, 250 - (1 - p) * 300)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 28, fill=(0, 0, 0)); d.rounded_rectangle(bx, 28, fill=(30, 40, 60), outline=INK, width=6)
    # klokje
    cx_, cy_, r_ = bx[0] + 70, bx[1] + 62, 34
    d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(255, 255, 255), outline=INK, width=5)
    hh, mm = s_klok.split(" ")[0].split(":"); a_u = math.radians((int(hh) % 12) * 30 + int(mm) * 0.5 - 90); a_m = math.radians(int(mm) * 6 - 90)
    d.line((cx_, cy_, cx_ + math.cos(a_u) * r_ * 0.5, cy_ + math.sin(a_u) * r_ * 0.5), fill=INK, width=6)
    d.line((cx_, cy_, cx_ + math.cos(a_m) * r_ * 0.8, cy_ + math.sin(a_m) * r_ * 0.8), fill=(220, 60, 60), width=4)
    d.text((cx_ + 60, cy_), s_klok, font=font(FB, 50), fill=(255, 255, 255), anchor="lm"); SCHERM.append(s_klok)
    kl = (120, 230, 140) if g_ > 3 else (255, 214, 64)
    d.text((W / 2, bx[1] + 145), s_geld, font=font(FB, 76), fill=kl, anchor="mm", stroke_width=5, stroke_fill=INK); SCHERM.append(s_geld)
    if g_ in (1_000_000_000, 990_000_000, 600_000_000, 300_000_000, 3, 0): STAAT.add("geld-" + str(g_))

def regelkaart(img, t):
    """de regel als kaart: om middernacht ALLES weg (kasteel, jet, raket vervagen)"""
    d = ImageDraw.Draw(img); p_ = ps.pop((t - T_REGEL) / 0.3)
    kop(img, "1 CENT LEFT", W / 2, 470, 120, (255, 255, 255), p_); kop(img, "AT MIDNIGHT", W / 2, 600, 84, KL["geel"], p_)
    STAAT.add("cent")
    if t >= T_KWIJT:
        kop(img, "= LOSE EVERYTHING", W / 2, 1420, 78, (255, 255, 255), ps.pop((t - T_KWIJT) / 0.3)); STAAT.add("alles-weg")
    a = 1.0 if t < T_KWIJT + 0.3 else max(0.15, 1 - (t - T_KWIJT - 0.3) / 0.9)
    for n_, x_, b_ in (("kasteel", 230, 300), ("jet", 560, 330), ("raketje", 880, 150)):
        ding(img, n_, x_ + (math.sin(t * 9 + x_) * 6 if t >= T_KWIJT else 0), 1150, b_, "vloer", alpha=a)
    if t >= T_KWIJT + 0.3:
        for x_ in (230, 560, 880): rook(img, x_, 1080, 50 + 40 * min(1, (t - T_KWIJT - 0.3) / 0.6), t)

# ---------- scènes: wie staat waar ----------
def figuren(n, t):
    if n == "balkon":
        return [("you", 380, 1500, schaal("balkon", "you", 1500, 0.85), "telefoon", 0.4, None),
                ("dad", 760, 1480, schaal("balkon", "dad", 1480, 0.85), "schrik" if t >= T_MILJARD + 0.3 else None, -0.4, None)]
    if n == "balkon2":
        return [("you", 380, 1500, schaal("balkon", "you", 1500, 0.85), "telefoon", 0.4, None),
                ("dad", 760, 1480, schaal("balkon", "dad", 1480, 0.85), "zwaai", -0.4, None)]
    if n == "veiling":
        yg = "wijs" if t < T_SOLD else "juich"
        return [("you", 290, 1520, schaal("veiling", "you", 1520, 0.85), yg, 0.4, None),
                ("boss", 860, 1480, schaal("veiling", "boss", 1480, 0.85), "wijslinks" if t >= T_SOLD else "praat", -0.5, None)]
    if n == "landingsbaan":
        return [("you", 280, 1560, schaal("landingsbaan", "you", 1560, 0.85), "juich" if t >= T_JET + 1.2 else None, 0.4, None),
                ("mom", 690, 1550, schaal("landingsbaan", "mom", 1530, 0.85), "vast" if t >= Zs(I_SUN) else None, -0.4, None)]
    if n == "stadion":
        return [("you", 330, 1540, schaal("stadion", "you", 1540, 0.85), "juich" if t >= T_CLUB + 0.4 else None, 0.4, None),
                ("dad", 740, 1530, schaal("stadion", "dad", 1530, 0.85), "juich" if t >= Z[I_COACH][0] - 0.05 else "duim", -0.4, None)]
    if n == "raket":
        return [("you", 820, 1560, schaal("raket", "you", 1560, 0.85), "juich" if t >= T_LANCEER else "wijslinks", -0.5, None)]
    if n == "kiosk":
        if t < Z[I_OHNO][0] - 0.05:
            return [("you", 520, 1540, schaal("kiosk", "you", 1540, 0.85), "vast", 0.3, None)]
        return [("you", 520, 1540, schaal("kiosk", "you", 1540, 0.85), "hoofdhanden", 0.3, None)]
    if n == "slot":
        k_ = math.sin(t * 5)
        return [("you", 540 + 90 * k_, 1580, schaal("slot", "you", 1560, 0.8), None, 0.5 if k_ < 0 else -0.5, t * 2.6)]
    return []

# ---------- camera: wijd + langzaam inzoomen; aparte shots per spreker ----------
def shot(t):
    sc = scene(t); n = sc["naam"]; nu = nu_i(t)
    if n == "veiling" and t >= T_SOLD: return (n, "sold"), 600, 1060, 1.06
    return (n, nu if n not in ("slot", "regel") else 0), 540, 1000, 1.0

# ---------- camera: wijd + langzaam inzoomen ----------
CAMTRACK = []
def _maak_track():
    vorige, t_shot = None, 0.0
    for i in range(int((EIND + 1) * FPS)):
        t = i / FPS; k, cx, cy, zm = shot(t)
        if k != vorige: t_shot = t
        vorige = k; zm = zm + min(0.12, (t - t_shot) * 0.07)
        CAMTRACK.append((cx + math.sin(t * 1.1) * 24, cy + math.sin(t * 0.8) * 14, zm))
_maak_track()
NU_T = [0.0]
def crop_bij(t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); return (x0, y0, x0 + bw, y0 + bh)
def cam(img, t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    CROP[0] = crop_bij(t); x0, y0 = CROP[0][:2]
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.LANCZOS)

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

ZIE = {"billion dollars": ["telefoon", "kraslot"], "castle": ["kasteel"], "island": ["jet"], "jet": ["jet"], "sunscreen": ["zonnebrand"],
       "football club": ["voetbal"], "coach": ["dad"], "rocket": ["raketje"], "scratch card": ["kraslot"], "volcano": ["vulkaan"], "submarine": ["duikboot"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you get a billion dollars": ["geld-1000000000"], "one cent left": ["cent"],
                        "you lose everything you bought": ["alles-weg"], "start shopping": ["dad:zwaai"],
                        "you buy a castle": ["kasteel"], "nine hundred ninety million left": ["geld-990000000"], "sold, to you": ["tekst:SOLD!"],
                        "an island and a jet": ["jet"], "six hundred million left": ["geld-600000000"], "did you pack sunscreen": ["zonnebrand"],
                        "a football club": ["voetbal"], "three hundred million left": ["geld-300000000"], "i'm the coach now": ["dad:juich"],
                        "a rocket": ["raketje"], "only three dollars left": ["geld-3"], "a three-dollar scratch card": ["kraslot"],
                        "wins you one billion dollars": ["geld-1000000000"], "oh no": ["you:hoofdhanden"],
                        "volcano or submarine": ["vulkaan", "duikboot", "tekst:VOLCANO OR SUBMARINE?"]})
EIND_VRAAG = "VOLCANO OR SUBMARINE?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "veiling" and t >= T_SOLD: k.append(("SOLD!", 330, 640, 130, (235, 60, 55), ps.pop((t - T_SOLD) / 0.3)))
    if n == "stadion" and t >= Z[I_COACH][0] - 0.05: k.append(("COACH DAD", W / 2, 400, 80, KL["geel"], ps.pop((t - Z[I_COACH][0]) / 0.3)))
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("VOLCANO", W / 2, 360, 110, (255, 140, 60), p_), ("OR SUBMARINE?", W / 2, 480, 90, (255, 255, 255), p_)]
    return k

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2); NU_T[0] = t
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("v-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    figs = figuren(n, t_b)
    # voorwerpen achter de mensen
    if n == "veiling" and t_b >= T_CASTLE:
        b_ = 380 * ps.ease((t_b - T_CASTLE) / 0.35); ding(img, "kasteel", 560, 1330, max(10, b_), "vloer")
        if t_b >= T_SOLD: STAAT.add("tekst:SOLD!")
    if n == "landingsbaan":
        g_ = ps.ease((t_b - T_JET) / 2.0) if t_b >= T_JET else 0.0           # 7 dec: jet vliegt boven de zee binnen (stond eerst verstopt achter de mensen)
        x_ = 1450 - 900 * g_ + (t_b - T_JET - 2.0) * -40 * (t_b > T_JET + 2.0); y_ = 520 + 230 * g_ + 8 * math.sin(t_b * 3)
        if t_b >= T_JET: ding(img, "jet", x_, y_, 460, "beeld")
    if n == "stadion" and t_b >= T_CLUB:
        g_ = t_b - T_CLUB; voetbal(img, 540 + 60 * math.sin(g_ * 2), 1480 - abs(math.sin(g_ * 4.5)) * 260, 46, t_b)
    if n == "raket":
        if t_b >= T_ROCKET:
            op_ = max(0.0, t_b - T_LANCEER); y_ = 1180 - 900 * op_ ** 2
            b_ = 150 * ps.ease((t_b - T_ROCKET) / 0.3)
            if op_ > 0:
                gloed(img, 510, y_ + 30, 90, kl=(255, 170, 60), sterk=0.9); rook(img, 510, 1160, 70 + 50 * min(1, op_), t_b)
            if y_ > -400: ding(img, "raketje", 510, y_, max(10, b_), "vloer" if op_ == 0 else "beeld")
    if n == "slot":
        ding(img, "vulkaan", 290, 1010 + 6 * math.sin(t_b * 6), 400, "beeld"); ding(img, "duikboot", 800, 960 + 14 * math.sin(t_b * 3), 380, "beeld")
    if n == "regel": regelkaart(img, t_b)
    koppen = teken(img, figs, t_b, nu)
    for naam, x, y, s, g, kijk_, loop in figs:
        S = s * ps.C[naam].get("groot", 1.0)
        if naam == "you" and g == "telefoon": telefoon(img, naam, *rhand(naam, x, y, s, g), S, t_b)
        if naam == "mom" and g == "vast": zonnebrand(img, naam, *rhand(naam, x, y, s, g), S)
        if naam == "you" and n == "kiosk" and g == "vast" and t_b >= T_KRAS - 0.3: kraslot(img, naam, *rhand(naam, x, y, s, g), S, t_b)
    if n == "kiosk" and t_b >= T_WIN: confetti(img, t_b, T_WIN)
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        hud(img, n, t_b, sc["t"])
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG); SCHERM.append(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=WACHT.dit_frame, teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()},
           gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

GELUIDEN = []
def geluid():
    """geen zoemer, geen watergeluid: ting bij het miljard, klok bij de regel, stempel bij SOLD, vonken bij de raket, ritsel bij het kraslot"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    ting = _fade(_drukste(_laad("ting"), 0.5)); klok = _fade(_drukste(_laad("klok"), 1.2)); stempel = _fade(_drukste(_laad("stempel"), 0.4))
    vonk = _fade(_drukste(_laad("vonken"), 1.2)); ritsel = _fade(_drukste(_laad("papier-ritsel"), 0.6)); plof = _fade(_drukste(_laad("plof"), 0.4))
    zet_(T_MILJARD, "ting", ting, 0.4, "telefoon"); zet_(T_REGEL + 0.1, "klok", klok, 0.35, "kasteel"); zet_(T_KWIJT + 0.3, "plof", plof, 0.35, "kasteel")
    zet_(T_SOLD + 0.05, "stempel", stempel, 0.45, "kasteel"); zet_(T_LANCEER, "vonken", vonk, 0.35, "raketje")
    zet_(T_KRAS, "papier-ritsel", ritsel, 0.4, "kraslot"); zet_(T_WIN, "ting", ting, 0.45, "kraslot")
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
    if pk > -0.9:                                          # 5 dec: AAC liet de piek na versterken weer stijgen (-0,3 dB): nog een keer strenger begrenzen
        tmp = mp4.with_name(mp4.stem + "-tmp.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", "alimiter=limit=0.7:level=false",
                        "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(tmp)], check=True)
        os.replace(tmp, mp4); li, pk = luidheid(mp4); print(f"LUIDHEID na tweede limiter: {li:.1f} LUFS, piek {pk:.1f} dB")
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
