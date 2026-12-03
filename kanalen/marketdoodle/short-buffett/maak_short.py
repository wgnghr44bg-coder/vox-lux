"""What If You Gave Warren Buffett $1,000 in 1965?-short (3 dec 2026, market-doodle-automaat-2), staand 1080x1920.
Gebouwd op short-healthbar/maak_short.py (alle wachters). Opbouw = Black Friday: haak (1965 textielfabriek: jij geeft hem een envelop
met $1.000, teller boven je hoofd, papa boos), ladder 1980 rolschaatsbaan ($34.000) -> 1988 tankstation, Coca-Cola ($300.000)
-> 1999 internetkantoor, iedereen lacht (wending) -> bubbel knapt ($0 bij de baas, jouw teller stijgt) -> 2024 jacht ($55 mln),
omslag (papa verkocht de zijne voor een dierenwebsite), loop + eindvraag ("CASH OUT OR HOLD?"). 5 nieuwe decors (ComfyUI).
Feiten: Berkshire-brief 2024 (+5.502.284% 1965-2024); koers eind 1964 ±$12,4 -> eind 1980 $425, eind 1988 ±$4.700, eind 1999 $56.100,
eind 2000 $71.000, eind 2024 ±$681.000. Respectvol: geen grap over zijn overlijden, het gaat over beleggen.
Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]  -> short-buffett.mp4"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If You Gave Warren Buffett $1,000 in 1965? 📈"
NAAM_MP4 = "short-buffett"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["dad"] = dict(ps.C["dad"], shirt=(120, 70, 160))             # 3 dec: paarse trui (groene plant op het jacht leek op zijn trui: figuurwachter)
ps.C["friend"] = dict(ps.C["friend"], shirt=(235, 235, 225), broek=(70, 70, 80))   # jonge belegger 1965: wit overhemd, geen karikatuur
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
LIJF = {"YOU": "you", "DAD": "dad", "SIS": "sis", "BOSS": "boss"}
NAAM = {"you": ("YOU", (255, 215, 60)), "dad": ("DAD", (120, 220, 140)), "sis": ("SISTER", (255, 150, 200)),
        "boss": ("BOSS", (170, 190, 255)), "friend": ("1965", (255, 255, 255))}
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
I_OPEN, I_DAD1, I_80, I_NEVER, I_88, I_SIS = zi("It's 1965"), zi("Our savings"), zi("By 1980"), zi("Never"), zi("1988"), zi("Drink faster")
I_99, I_BOSS, I_POP, I_24, I_DAD2, I_SLOT = zi("1999"), zi("Old man"), zi("Then the bubble"), zi("By 2024"), zi("Funny"), zi("Cash out")
def Zs(i): return Z[i][0] - 0.1
T_YOU = -0.6                                              # frame 1: de teller met $1,000 hangt er al (bedrag groot in beeld in seconde 0)
T_HAND = kw(I_OPEN, "hand", 0.0); T_34 = kw(I_80, "thirty", -0.1); T_COLA = kw(I_88, "Coca", -0.1); T_300 = kw(I_88, "Three", -0.1)
T_LACH = kw(I_99, "laughs", -0.1); T_POP = kw(I_POP, "pops", -0.1); T_CLIMB = kw(I_POP, "climbing", -0.2)
T_55 = kw(I_24, "fifty", -0.1); T_PET = kw(I_DAD2, "pet", 0.0)
T_VRAAG = kw(I_SLOT, "Cash", -0.1); T_AGAIN = kw(I_SLOT, "hand", 0.0)
SC = [dict(t=0, naam="fabriek"), dict(t=Zs(I_80), naam="rolschaats"), dict(t=Zs(I_88), naam="tankstation"), dict(t=Zs(I_99), naam="dotcom"),
      dict(t=Zs(I_24), naam="jacht"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"fabriek": "fabriek", "rolschaats": "rolschaats", "tankstation": "tankstation", "dotcom": "dotcom", "jacht": "jacht", "slot": "fabriek"}
PLAATS = {"fabriek": "1965", "rolschaats": "1980", "tankstation": "1988", "dotcom": "1999", "jacht": "2024"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BOOS = ("Our savings",)
BLIJ = ("Never selling", "Drink faster", "Old man")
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
    return (naam == "you" and (T_55 <= t < T_55 + 1.4 or T_PET <= t < EIND)) or (naam == "boss" and T_POP <= t < T_POP + 2.0)
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- voorwerpen ----------
STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def saldo(img, naam, hx, top, waarde, kop_, kl, t, t0, sch=1.0, pijl=None, dx=0):
    """zwevende teller boven iemands hoofd: kopje (YOUR $1,000 / DOT-COM) + groot bedrag; springt op en deint zacht (beweegt altijd)"""
    p = ps.ease((t - t0) / 0.25) * ps.pop((t - t0 - 0.25) / 0.35)
    if p <= 0.2: return
    d = ImageDraw.Draw(img); bob = math.sin((t - t0) * 3.2) * 10 * sch
    fb = font(FB, max(8, int(66 * sch * p))); fs = font(FB, max(8, int(28 * sch * p)))
    bw = max(d.textlength(waarde, font=fb) + 80 * sch * p, d.textlength(kop_, font=fs) + 60 * sch * p, 300 * sch * p); bh = 150 * sch * p
    cx, cy = min(max(hx + dx, bw / 2 + 15), W - bw / 2 - 15), top - 150 * sch + bob
    k0, k1, k2, k3 = crop_bij(NU_T[0])
    cx = min(max(cx, k0 + bw / 2 + 12), k2 - bw / 2 - 12); cy = max(cy, k1 + bh / 2 + 12)
    box = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
    WACHT.plaats("saldo-" + naam, box, op="beeld"); STAAT.add("saldo-" + naam); SCHERM.append(waarde); SCHERM.append(kop_)
    gloed(img, cx, cy, bw * 0.75, kl=kl, sterk=0.35); d = ImageDraw.Draw(img)
    d.rounded_rectangle((box[0] + 6, box[1] + 9, box[2] + 6, box[3] + 9), int(26 * sch), fill=(0, 0, 0))
    d.rounded_rectangle(box, int(26 * sch * p), fill=(255, 255, 255), outline=INK, width=max(3, int(6 * sch)))
    d.rounded_rectangle((box[0] + 6 * sch, box[1] + 6 * sch, box[2] - 6 * sch, box[1] + 46 * sch * p), int(20 * sch), fill=kl)
    d.text((cx, box[1] + 26 * sch * p), kop_, font=fs, fill=(255, 255, 255), anchor="mm")
    tk = (30, 130, 60) if kl[1] > 150 else (200, 40, 40)
    d.text((cx, box[1] + 98 * sch * p), waarde, font=fb, fill=tk, anchor="mm")
    if pijl:                                                 # groene pijl omhoog / rode pijl omlaag naast het bedrag
        ax, ay, r_ = box[2] - 4 * sch, box[1] + 10 * sch, 26 * sch
        if pijl > 0: d.polygon([(ax, ay - r_), (ax + r_, ay + r_ * 0.4), (ax - r_, ay + r_ * 0.4)], fill=(60, 185, 95), outline=INK)
        else: d.polygon([(ax, ay + r_), (ax + r_, ay - r_ * 0.4), (ax - r_, ay - r_ * 0.4)], fill=(225, 60, 60), outline=INK)
    tx = min(max(hx, box[0] + 40 * sch), box[2] - 40 * sch)
    tip = [(tx - 18 * sch, box[3] - 2), (tx + 18 * sch, box[3] - 2), (tx, box[3] + 26 * sch)]
    d.polygon(tip, fill=(255, 255, 255)); d.line([tip[0], tip[2], tip[1]], fill=INK, width=max(3, int(5 * sch)))
def envelop(img, naam, hx, hy, S):
    """envelop met geld in de hand ($1,000)"""
    w, h = 64 * S, 40 * S; box = (hx - w / 2, hy - h * 0.8, hx + w / 2, hy + h * 0.2)
    WACHT.plaats("envelop", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "envelop", box, [(hx, hy)])
    d = ImageDraw.Draw(img)
    d.rectangle((box[0] + 6 * S, box[1] - 10 * S, box[0] + 40 * S, box[1] + 6 * S), fill=(120, 190, 110), outline=INK)    # biljetten steken eruit
    d.rectangle(box, fill=(245, 235, 205), outline=INK, width=max(2, int(3 * S)))
    d.line([(box[0], box[1]), ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), (box[2], box[1])], fill=INK, width=max(2, int(2 * S)))
    STAAT.add("envelop-" + naam)
def fles(img, naam, hx, hy, S):
    """ouderwets glazen colaflesje (bruin glas, geen logo)"""
    w, h = 18 * S, 58 * S; x0, y1 = hx - w / 2, hy + 8 * S; box = (x0 - 2, y1 - h, x0 + w + 2, y1)
    WACHT.plaats("cola", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "cola", box, [(hx, hy)])
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((x0, y1 - h * 0.62, x0 + w, y1), int(6 * S), fill=(90, 40, 25), outline=INK, width=max(2, int(2 * S)))
    d.rectangle((x0 + w * 0.3, y1 - h, x0 + w * 0.7, y1 - h * 0.6), fill=(90, 40, 25), outline=INK)
    d.rectangle((x0 + w * 0.25, y1 - h - 3 * S, x0 + w * 0.75, y1 - h + 2 * S), fill=(200, 40, 40))
    STAAT.add("cola-" + naam)

# ---------- scènes: wie staat waar ----------
def figuren(n, t):
    nu = nu_i(t)
    if n == "fabriek":                                                                         # 3 dec: papa links, jij midden, belegger rechts (envelop ging over gezichten)
        yg = ("hoek", -16, 35) if t < T_HAND + 0.5 else None
        fg = "klap" if t >= T_HAND + 0.5 else None                                             # hij neemt de envelop aan en klapt (duim viel buiten beeld)
        dg = "hoofdhanden" if nu == I_DAD1 else "armen-open" if t >= Z[I_DAD1][1] else None
        return [("dad", 190, 1290, schaal("fabriek", "dad", 1290, 0.78), dg, 0.6, None),
                ("friend", 870, 1260, schaal("fabriek", "friend", 1260, 0.78), fg, -0.6, None),
                ("you", 520, 1310, schaal("fabriek", "you", 1310, 0.78), yg, 0.5, None)]
    if n == "slot":
        yg = ("hoek", -16, 95) if t >= T_AGAIN - 0.3 else "armen-open"   # 3 dec: "denk" hield de hand voor de mond                              # loop: je houdt de envelop weer klaar
        return [("you", 400, 1330, schaal("fabriek", "you", 1330, 0.8), yg, 0.3, None)]
    if n == "rolschaats":
        t0 = SC[1]["t"]; yx = 340 + 55 * math.sin((t - t0) * 1.4)                             # jij glijdt heen en weer (handen binnen beeld)
        sx = 900 - (t - t0) * 55                                                               # zusje schaatst rechts achter je (niet achter je langs)
        return [("sis", sx, 1180, schaal("rolschaats", "sis", 1180, 0.85), None, -0.6, (t - t0) * 2.4),
                ("you", yx, 1480, schaal("rolschaats", "you", 1480, 0.85), "heupen" if nu == I_NEVER else "klap", 0.3, None)]   # "Never selling!" = vastberaden
    if n == "tankstation":
        yg = ("hoek", -16, 150) if (nu == I_SIS or t >= Z[I_SIS][1]) else ("hoek", -16, 60)   # jij drinkt als zus "drink faster" zegt
        sg = ("hoek", -16, 120) if nu == I_88 and t >= T_COLA + 0.4 else ("hoek", -16, 95) if nu == I_SIS else ("hoek", -16, 25)
        return [("you", 270, 1560, schaal("tankstation", "you", 1560, 0.9), yg, 0.5, None),
                ("sis", 730, 1600, schaal("tankstation", "sis", 1600, 0.9), sg, -0.5, None)]
    if n == "dotcom":
        bg_ = "praat" if nu == I_BOSS else "hoofdhanden" if t >= T_POP else "juich" if t >= T_LACH else None   # 3 dec: praat i.p.v. wijzen (arm kwam in jouw gezicht)
        yg = "juich" if t >= T_CLIMB else "schouders" if t >= T_LACH else None
        return [("you", 370, 1160, schaal("dotcom", "you", 1160, 0.8), yg, 0.5, None),
                ("boss", 760, 1190, schaal("dotcom", "boss", 1190, 0.8), bg_, -0.5, None)]
    if n == "jacht":
        dg = "schouders" if nu == I_DAD2 else None
        yg = "hoofdhanden" if t >= T_PET else "juich"
        return [("you", 310, 1500, schaal("jacht", "you", 1500, 0.8), yg, 0.4, None),
                ("dad", 730, 1540, schaal("jacht", "dad", 1540, 0.8), dg, -0.5, None)]
    return []

# ---------- camera: wijd + langzaam inzoomen; harde wissel naar wie praat (zoals Black Friday) ----------
WIJD = {"fabriek": (540, 1000, 1.0), "rolschaats": (540, 1050, 1.0), "tankstation": (540, 1150, 1.0), "dotcom": (540, 900, 1.0),
        "jacht": (540, 1100, 1.0), "slot": (480, 1000, 1.0)}
def shot(t):
    """(sleutel, cx, cy, zm) van het shot op tijd t"""
    sc = scene(t); n = sc["naam"]; nu = nu_i(t)
    if nu is not None and Z[nu][4] in LIJF:   # 3 dec: altijd allebei in beeld (tellers overlapten / handen vielen weg bij inzoomen); camera niet te dichtbij
        cx, cy, zm = WIJD[n]; return (n, nu), cx + (20 if Z[nu][4] != "N" else 0), cy, zm
    if False:
        naam = LIJF[Z[nu][4]]
        for f in figuren(n, t):
            if f[0] == naam:
                hx, hy = hoofd(*f[:4]); return (n, nu), min(max(hx, 400), 680), hy + 300, 1.2
    cx, cy, zm = WIJD[n]; return (n, "wijd", nu if n != "slot" else 0), cx, cy, zm
CAMTRACK = []
def _maak_track():
    vorige, t_shot = None, 0.0
    for i in range(int((EIND + 1) * FPS)):
        t = i / FPS; k, cx, cy, zm = shot(t)
        if k[:2] != (vorige or (None, None))[:2]: t_shot = t
        vorige = k; zm = zm + min(0.10, (t - t_shot) * 0.035)                       # langzaam inzoomen binnen elk shot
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

ZIE = {"thousand dollars": ["envelop"], "thirty-four thousand": ["tekst:$34,000"], "coca-cola": ["cola"],
       "three hundred thousand": ["tekst:$300,000"], "internet stocks": ["tekst:DOT-COM"], "bubble pops": ["tekst:$0"],
       "fifty-five million": ["tekst:$55 MILLION"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you hand a young warren buffett one thousand dollars": ["envelop", "friend", "saldo-you"],
                        "our savings for a sock factory": ["dad:hoofdhanden"], "by 1980 thirty-four thousand": ["tekst:$34,000"],
                        "never selling": ["you:heupen", "saldo-you"], "he buys coca-cola": ["cola-sis", "cola-you"],
                        "three hundred thousand": ["tekst:$300,000"], "drink faster we own a piece": ["cola-sis", "cola-you"],
                        "everyone buys internet stocks": ["saldo-boss", "tekst:DOT-COM"], "laughs at him": ["boss:juich"],
                        "old man doesn't get the internet": ["boss:praat"], "the bubble pops": ["tekst:$0", "boss:hoofdhanden"],
                        "yours keeps climbing": ["you:juich", "saldo-you"], "fifty-five million dollars": ["tekst:$55 MILLION", "you:juich"],
                        "i sold mine for a pet website": ["dad", "!dad:juich"], "cash out or hold": ["tekst:OR HOLD?"],
                        "you hand warren buffett a thousand dollars again": ["envelop-you"]})
EIND_VRAAG = "CASH OUT OR HOLD?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("CASH OUT", W / 2, 1300, 112, (90, 230, 110), p_), ("OR HOLD?", W / 2, 1420, 112, KL["geel"], p_)]
    return k

def _rol(a, b, t, t0, d=0.8):
    """bedrag rolt op van a naar b (teller)"""
    f = ps.ease(min(1, max(0, (t - t0) / d))); return a + (b - a) * f
def _geld(v):
    return f"${v / 1e6:.0f} MILLION" if v >= 1e7 else f"${v / 1e6:.1f} MILLION" if v >= 1e6 else f"${v:,.0f}"
def teller(n, naam, t):
    """(bedrag, kopje, kleur, pijl) van de teller boven iemand, of None"""
    G = (60, 170, 90); R = (225, 60, 60)
    if naam == "you":
        if n == "fabriek": return "$1,000", "YOUR $1,000", G, None
        if n == "slot": return ("$1,000", "YOUR $1,000", G, None) if t >= T_AGAIN else None
        if n == "rolschaats": v = 1000 if t < T_34 else _rol(1000, 34000, t, T_34); return _geld(round(v, -2) if v < 34000 else 34000), "YOUR $1,000", G, 1
        if n == "tankstation": v = 34000 if t < T_300 else _rol(34000, 300000, t, T_300); return _geld(round(v, -3)), "YOUR $1,000", G, 1
        if n == "dotcom":
            if t < T_LACH: return "$4.5 MILLION", "YOUR $1,000", G, None
            if t < T_CLIMB: return "$4.5 MILLION", "YOUR $1,000", G, -1                      # 1999: Berkshire zakte (iedereen lacht)
            return _geld(_rol(4.5e6, 5.7e6, t, T_CLIMB, 1.2)), "YOUR $1,000", G, 1            # 2000: steeg terwijl internet crashte
        if n == "jacht": v = 5.7e6 if t < T_55 else _rol(5.7e6, 55e6, t, T_55, 1.0); return _geld(v if v < 55e6 else 55e6), "YOUR $1,000", G, 1
    if naam == "boss" and n == "dotcom":
        if t < T_POP: return "$$$", "DOT-COM", (90, 120, 230), 1
        return "$0", "DOT-COM", R, -1
    return None
def saldo_tijd(n, naam, t):
    if teller(n, naam, t) is None: return None
    if naam == "you": return {"fabriek": T_YOU, "slot": T_AGAIN}.get(n, SC[[s["naam"] for s in SC].index(n)]["t"])
    return Zs(I_99) + 0.3

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2); NU_T[0] = t
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("v-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    figs = figuren(n, t_b); koppen = teken(img, figs, t_b, nu)
    for naam, x, y, s, g, *_ in figs:
        S = s * ps.C[naam].get("groot", 1.0)
        if n in ("fabriek", "slot") and isinstance(g, tuple) and naam in ("you", "friend"): envelop(img, naam, *rhand(naam, x, y, s, g), S)
        if n == "tankstation" and isinstance(g, tuple): fles(img, naam, *rhand(naam, x, y, s, g), S)
    for naam, x, y, s, *_ in figs:
        t0 = saldo_tijd(n, naam, t_b)
        if t0 is not None and t_b >= t0:
            S = s * ps.C[naam].get("groot", 1.0); waarde, kop_, kl, pijl = teller(n, naam, t_b)
            saldo(img, naam, koppen[naam][0], koppen[naam][1], waarde, kop_, kl, t_b, t0, sch=max(0.75, min(1.15, S * 0.62)) * (0.85 if n == 'dotcom' else 1), pijl=pijl,
                  dx={'you': -90, 'boss': 110}.get(naam, 0) if n == 'dotcom' else 0)   # 3 dec: twee tellers naast elkaar, niet over elkaar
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
        if n in PLAATS and t_b - sc["t"] < 1.6 and n != "slot":   # plaatskaartje bij elke nieuwe plek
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
    ting = _fade(_drukste(_laad("ting"), 0.5)); kassa = _fade(_drukste(_laad("kassa"), 0.7)); slok = _fade(_drukste(_laad("slok"), 0.6))
    papier = _fade(_drukste(_laad("papier-ritsel"), 0.5)); plof = _fade(_drukste(_laad("plof"), 0.5))
    zet_(0.05, "ting", ting, 0.4, "saldo-you"); zet_(T_HAND, "papier", papier, 0.45, "envelop"); zet_(T_34, "kassa", kassa, 0.4, "saldo-you")
    zet_(T_300, "kassa", kassa, 0.4, "saldo-you"); zet_(Z[I_SIS][0] + 0.2, "slok", slok, 0.5, "cola")
    zet_(T_POP, "plof", plof, 0.5, "saldo-boss"); zet_(T_55, "kassa", kassa, 0.45, "saldo-you"); zet_(T_AGAIN, "papier", papier, 0.4, "envelop")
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
