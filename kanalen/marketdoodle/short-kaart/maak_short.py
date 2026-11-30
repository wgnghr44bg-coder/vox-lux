"""Card Never Declined-short (30 nov 2026, market-doodle-automaat), staand 1080x1920, 2D pop_short-stijl.
Gebouwd op short-dollar/maak_short.py (en short-gta): koude opening (lege bankpas op een betaalpaal voor een gele sportwagen,
het scherm zegt APPROVED), papa koopt het huis ernaast, wending rond 15 s (de bank belt: $1,2 miljoen), eindvraag in 2 woorden
in beeld en stem ("HOUSE OR SUPERCAR?"), loop terug naar "the screen says approved".
Alle wachters: tekst, moment, figuur, scène, layout, geluid, shortregels (met titel), TEKSTCONTROLE.jpg en momenten.jpg.
Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten]  -> short-kaart.mp4"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If Your Card Never Declined for 24 Hours? 💳"
NAAM_MP4 = "short-kaart"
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
def kw(zin, woord, na=0.0, n=1):
    k = 0
    for i, w, t0, t1 in SW:
        if i == zin and _norm(w).startswith(_norm(woord)):
            k += 1
            if k == n: return t0 + na
    print("LET OP: niet gevonden", zin, woord); LAYOUT.add(f"woord '{woord}' niet gevonden in zin {zin}"); return Z[zin][0] + na
LIJF = {"YOU": "you", "DAD": "dad"}
NAAM = {"you": ("YOU", (255, 215, 60)), "dad": ("DAD", (120, 220, 140))}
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
def pxm(bgn, y):
    m = MAAT["v-" + bgn]["maat"]; return m["k"] * (y - m["horizon"]) / 1.75

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_ZERO, I_HUIS, I_DADZ, I_BEL = zi("You tap"), zi("I have zero"), zi("So Dad"), zi("I'm a home"), zi("Then your")
I_BANK, I_MAAR, I_NOG, I_SLOT = zi("Hi!"), zi("But it said"), zi("And the card"), zi("So, one card")
def Zs(i): return Z[i][0] - 0.1
T_OK1 = kw(I_OPEN, "approved", -0.1)                      # scherm van de betaalpaal springt op APPROVED
T_DADTAP = kw(I_HUIS, "taps", -0.15); T_OK2 = kw(I_HUIS, "Approved", -0.1); T_OWNS = kw(I_HUIS, "owns", -0.1)
T_RING = kw(I_BEL, "phone", -0.15); T_BANK = kw(I_BEL, "bank", -0.1)
T_OWE = kw(I_BANK, "owe", -0.1); T_23 = kw(I_NOG, "twenty-three", -0.1)
T_VRAAG = kw(I_SLOT, "House", -0.1); T_OK3 = kw(I_SLOT, "approved", -0.1)
SC = [dict(t=0, naam="straat"), dict(t=Zs(I_HUIS), naam="oprit"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"straat": "straat", "oprit": "oprit", "slot": "oprit"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BLIJ = ("I have zero", "I'm a home")
BOOS = ("But it said",)
def emotie(t, nu):
    if nu is None: return None
    tekst = Z[nu][2]
    if any(tekst.startswith(f_) for f_ in BOOS): return "verdriet"
    if any(tekst.startswith(f_) for f_ in BLIJ): return "blij"
    return None
ACTIE = {I_ZERO: "juich", I_DADZ: "juich", I_MAAR: "hoofdhanden"}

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
    vervang = {"zero": "0", "twenty-three": "23"}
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
        "armen-open": (-75, 75), "schrik": (-128, 128), "telefoon": (None, -32)}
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
def rhand(naam, x, y, s, geb):
    """rechterhand (kant +1) van een gebaar: daar zit de bankpas of de telefoon"""
    h = _handen(naam, x, y, s, geb); return h[-1][:2]
def teken(img, figs, t, nu):                                # figs: (naam, x, y, s, gebaar, kijk, loop)
    koppen = {}
    sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
    for naam, x, y, s, geb, kijk, loop in figs:
        if sp == naam and nu in ACTIE and geb not in ("vast", "telefoon"): geb = ACTIE[nu]
        emo = emotie(t, nu) if (sp is None or naam == sp) else None
        laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        hx, hy = ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=luid(t, naam), knipper=(t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                             verbaasd=naam == "you" and Z[I_BANK][0] - 0.2 <= t <= Z[I_BANK][1] + 0.3, boos=emo == "verdriet",
                             gebaar=geb if loop is None else "rennen")
        laag = laag.resize((W, H), Image.LANCZOS); img.paste(laag, (0, 0), laag)
        koppen[naam] = (hx, hy); S = s * ps.C[naam].get("groot", 1)
        GEZ[naam] = (*hoofd(naam, x, y, s), S); GEB[naam] = "rennen" if loop is not None else geb
        WACHT.persoon(naam, y, 306 * S)
        kx, ky = hoofd(naam, x, y, s); lijf = (x - 48 * S, y - 197 * S, x + 48 * S, y - 92 * S)
        FW.figuur(naam, laag, (kx, ky, 60 * S), lijf, _handen(naam, x, y, s, GEB[naam]), kleur=ps.C[naam]["shirt"], diepte=y)
    return koppen
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- voorwerpen ----------
STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def ok_nu(t):
    """staat er APPROVED op het betaalscherm? (na elke "approved" ± 2 s, en aan het eind bij "approved again")"""
    return T_OK1 <= t < Z[I_ZERO][1] + 0.6 or T_OK2 <= t < Z[I_DADZ][1] + 0.4 or Z[I_MAAR][0] - 0.1 <= t < Z[I_MAAR][1] + 0.3 or T_OK3 <= t
def betaalpaal(img, x, voet, hoog, schermy, t, op, naam="betaalpaal"):
    """betaalpaal (paal + kastje met scherm); het scherm zegt APPROVED (groen) of het bedrag (grijs)"""
    d = ImageDraw.Draw(img); bw, bh = hoog * 0.36, hoog * 0.30; x0, y0 = x - bw / 2, schermy - bh * 0.45
    WACHT.plaats(naam, (x0, y0, x0 + bw, voet), op=op)
    d.rectangle((x - bw * 0.09, y0 + bh, x + bw * 0.09, voet), fill=(90, 95, 105), outline=INK, width=4)
    d.ellipse((x - bw * 0.3, voet - bw * 0.07, x + bw * 0.3, voet + bw * 0.07), fill=(70, 72, 80), outline=INK, width=3)
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), int(bw * 0.12), fill=(55, 58, 68), outline=INK, width=5)
    sx0, sy0, sx1, sy1 = x0 + bw * 0.1, y0 + bh * 0.1, x0 + bw * 0.9, y0 + bh * 0.62
    ok = ok_nu(t)
    if ok: gloed(img, (sx0 + sx1) / 2, (sy0 + sy1) / 2, bw * 0.95, kl=(120, 255, 140), sterk=0.5); d = ImageDraw.Draw(img); STAAT.add("approved")
    d.rounded_rectangle((sx0, sy0, sx1, sy1), int(bw * 0.06), fill=(60, 200, 90) if ok else (205, 215, 210), outline=INK, width=3)
    s = "APPROVED" if ok else "TAP CARD"; f = font(FB, max(10, int(bw * 0.15))); tw = d.textlength(s, font=f)
    d.text(((sx0 + sx1) / 2 - tw / 2, (sy0 + sy1) / 2 - bw * 0.09), s, font=f, fill=(255, 255, 255) if ok else INK)
    for k in range(3):                                    # toetsjes onder het scherm
        d.rounded_rectangle((x0 + bw * (0.14 + k * 0.26), y0 + bh * 0.72, x0 + bw * (0.34 + k * 0.26), y0 + bh * 0.88), 4, fill=(200, 200, 205), outline=INK, width=2)
    if ok: SCHERM.append("APPROVED")
    return (sx0, sy0, sx1, sy1)
def badge(img, x, y, t, sch):
    """grote groene APPROVED-badge boven de betaalpaal (het kleine scherm is op een telefoon niet te lezen)"""
    t0 = max(a for a in (T_OK1, T_OK2, Z[I_MAAR][0] - 0.1, T_OK3) if a <= t); p = ps.pop((t - t0) / 0.3)
    d = ImageDraw.Draw(img); f = font(FB, int(62 * sch * p)); s = "APPROVED"; tw = d.textlength(s, font=f); w, h = tw + 90 * sch * p, 92 * sch * p
    box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2); WACHT.plaats("badge", box, op="beeld"); SCHERM.append(s)
    d.rounded_rectangle((box[0] + 5, box[1] + 8, box[2] + 5, box[3] + 8), int(30 * sch), fill=(0, 0, 0))
    d.rounded_rectangle(box, int(30 * sch), fill=(60, 190, 90), outline=INK, width=6)
    d.text((box[0] + 22 * sch * p, y - h * 0.36), s, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(30, 90, 45))
    cx, cy, r = box[2] - 34 * sch * p, y, 22 * sch * p                     # vinkje
    d.line([(cx - r * 0.7, cy), (cx - r * 0.15, cy + r * 0.6), (cx + r * 0.8, cy - r * 0.7)], fill=(255, 255, 255), width=max(4, int(9 * sch)))
def kaart(img, naam, hx, hy, S):
    """zwarte bankpas met gouden chip in de rechterhand van naam"""
    w, h = 34 * S, 22 * S; box = (hx - w * 0.15, hy - h * 0.85, hx + w * 0.85, hy + h * 0.15)
    WACHT.plaats("kaart", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "kaart", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(3 * S), fill=(28, 28, 34), outline=(200, 170, 70), width=max(2, int(1.5 * S)))
    d.rounded_rectangle((box[0] + w * 0.12, box[1] + h * 0.3, box[0] + w * 0.32, box[1] + h * 0.6), 2, fill=(230, 190, 80))
    STAAT.add("kaart-" + naam)
def belt(t): return T_RING <= t < Z[I_BANK][1] + 0.2
def telefoon(img, naam, hx, hy, S, t):
    """telefoon in de rechterhand (gebaar 'telefoon': voor de borst); trilt en rinkelt als de bank belt"""
    r = belt(t); dx = math.sin(t * 80) * 3 * S if r and t < Z[I_BANK][0] else 0
    w, h = 30 * S, 52 * S; cx, cy = hx + dx, hy - h * 0.3; box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    WACHT.plaats("telefoon", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "telefoon", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(7 * S), fill=(35, 35, 45), outline=INK, width=max(3, int(2 * S)))
    d.rounded_rectangle((box[0] + 3 * S, box[1] + 5 * S, box[2] - 3 * S, box[3] - 5 * S), int(4 * S), fill=(235, 80, 80) if r else (120, 170, 230))
    f = font(FB, max(10, int(11 * S))); s = "BANK"; tw = d.textlength(s, font=f); d.text((cx - tw / 2, cy - 8 * S), s, font=f, fill=(255, 255, 255))
    if r:
        STAAT.add("rinkel")
        for k in (-1, 1):
            for r_ in (1, 2):
                a0 = cx + k * (w / 2 + 6 * S * r_); hh = h * (0.18 + 0.1 * r_)
                d.arc((a0 - 6 * S * r_, cy - hh, a0 + 6 * S * r_, cy + hh), 300 if k > 0 else 120, 60 if k > 0 else 240, fill=INK, width=max(3, int(2.2 * S)))
def auto(img, breed, x, voet, op):
    s_ = sprite("supercar", breed); dx, dy = WACHT.plaats("supercar", (x - s_.width / 2, voet - s_.height, x + s_.width / 2, voet), op=op)
    left, top = int(x + dx - s_.width / 2), int(voet + dy - s_.height); img.paste(s_, (left, top), s_)
    return left, top, s_.width, s_.height
def prijskaartje(img, x, y, tekst, sch, naam):
    """prijskaartje met touwtje (vast aan de auto of het bord)"""
    d = ImageDraw.Draw(img); f = font(FB, int(34 * sch)); tw = d.textlength(tekst, font=f); w, h = tw + 30 * sch, 52 * sch
    box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
    WACHT.plaats(naam, box, op="aan:" + naam.split("-")[-1], punt=(x, y)); SCHERM.append(tekst)
    d.polygon([(box[0], box[1] + h / 2), (box[0] + 16 * sch, box[1]), (box[2], box[1]), (box[2], box[3]), (box[0] + 16 * sch, box[3])], fill=(255, 250, 225), outline=INK)
    d.line([(box[0], box[1] + h / 2), (box[0] + 16 * sch, box[1]), (box[2], box[1]), (box[2], box[3]), (box[0] + 16 * sch, box[3]), (box[0], box[1] + h / 2)], fill=INK, width=4)
    d.text((x - tw / 2 + 6 * sch, y - h / 2 + 7 * sch), tekst, font=f, fill=(30, 120, 60))
def bord(img, x, voet, t):
    """FOR SALE-bord op het gazon naast papa; na "Approved" staat er SOLD! overheen. De betaalpaal zit op hetzelfde paaltje."""
    d = ImageDraw.Draw(img); bw, bh = 200, 150; y0 = voet - 760
    WACHT.plaats("bord", (x - bw / 2, y0, x + bw / 2, voet), op="oprit")
    d.rectangle((x - 9, y0 + bh - 4, x + 9, voet), fill=(150, 110, 70), outline=INK, width=4)
    d.rectangle((x - bw / 2, y0, x + bw / 2, y0 + bh), fill=(255, 255, 255), outline=(200, 40, 40), width=9)
    f = font(FB, 40); s = "FOR SALE"; d.text((x - d.textlength(s, font=f) / 2, y0 + 16), s, font=f, fill=(200, 40, 40)); SCHERM.append(s)
    f = font(FB, 40); s = "$800,000"; d.text((x - d.textlength(s, font=f) / 2, y0 + 78), s, font=f, fill=INK); SCHERM.append(s)
    if t >= T_OK2:                                        # SOLD-sticker schuin erover
        p = ps.pop((t - T_OK2) / 0.3); L = Image.new("RGBA", (300, 110), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.rounded_rectangle((10, 10, 290, 100), 18, fill=(220, 40, 40), outline=INK, width=6)
        f = font(FB, 64); s = "SOLD!"; dl.text((150 - dl.textlength(s, font=f) / 2, 18), s, font=f, fill=(255, 255, 255))
        L = L.rotate(14, expand=True, resample=Image.BICUBIC); L = L.resize((int(L.width * 0.62 * p), int(L.height * 0.62 * p)))
        img.paste(L, (int(x - L.width / 2), int(y0 + bh / 2 - L.height / 2)), L); STAAT.add("sold"); SCHERM.append(s)
    return y0
def saldo_kaart(img, t):
    """bank-app bovenin: CARD BALANCE $0.00 (de pas is leeg). Na "owe us" staat er YOU OWE $1,200,000."""
    x0, y0, x1, y1 = 250, 40, 830, 250
    c0, c1, c2, c3 = CROP[0]; z_ = W / (c2 - c0)
    WACHT.plaats("saldo", (c0 + x0 / z_, c1 + y0 / z_, c0 + x1 / z_, c1 + y1 / z_), op="beeld"); d = ImageDraw.Draw(img)
    schuld = T_OWE <= t < T_23 + 0.2
    d.rounded_rectangle((x0 + 6, y0 + 10, x1 + 6, y1 + 10), 34, fill=(0, 0, 0))
    d.rounded_rectangle((x0, y0, x1, y1), 34, fill=(255, 255, 255), outline=INK, width=7)
    d.rounded_rectangle((x0 + 7, y0 + 7, x1 - 7, y0 + 70), 28, fill=(200, 50, 50) if schuld else (46, 110, 200))
    f = font(FB, 40); s = "YOU OWE" if schuld else "CARD BALANCE"; d.text((540 - d.textlength(s, font=f) / 2, y0 + 12), s, font=f, fill=(255, 255, 255))
    v = "$1,200,000" if schuld else "$0.00"; SCHERM.append(v); SCHERM.append(s)
    f = font(FB, 100 if len(v) < 8 else 88); tw = d.textlength(v, font=f); d.text((540 - tw / 2, y0 + 76), v, font=f, fill=(200, 40, 40) if schuld else INK)
    STAAT.add("schuld" if schuld else "leeg")

# ---------- scènes ----------
Y_S, Y_O = 1330, 1700                                     # straat: jij vóór de auto; oprit: jij en papa vooraan, auto op de oprit
PAAL_S = (685, 1345)                                      # betaalpaal op de stoep (x, voet)
BORD_X = 900
def you_geb(n, t):
    if n == "straat":
        if Z[I_ZERO][0] - 0.1 <= t < Z[I_ZERO][1] + 0.3: return "juich"
        return "wijs"                                     # pas tegen de betaalpaal
    if T_RING - 0.1 <= t < Z[I_BANK][1] + 0.3: return "telefoon"
    if Z[I_MAAR][0] - 0.1 <= t < Z[I_MAAR][1] + 0.3: return "hoofdhanden"
    return ("hoek", -16, 24)                              # pas in de rechterhand, arm omlaag
def dad_geb(n, t):
    if Z[I_DADZ][0] - 0.1 <= t < Z[I_DADZ][1] + 0.3: return "juich"
    if T_DADTAP <= t < T_OWNS + 0.6: return ("hoek", -16, 120)   # tikt met de pas op de betaalpaal onder het bord
    return None
def figuren(n, t):
    if n == "straat": return [("you", 300, Y_S, schaal("straat", "you", Y_S), you_geb(n, t), 0.5, None)]
    s = lambda naam: schaal("oprit", naam, Y_O)
    return [("you", 230, Y_O, s("you"), you_geb(n, t), 0.5, None), ("dad", 640, Y_O, s("dad"), dad_geb(n, t), 0.6, None)]

# ---------- camera ----------
def _doel(t):
    sc = scene(t); n = sc["naam"]
    if n == "straat": return 560, 1060, 1.22 - 0.16 * ps.ease(min(1, t / 3.0))        # zoomt uit: auto + paal + jij in beeld
    if n == "slot": return 540, 1100, 1.0
    return 540, 1100, 1.0                                  # oprit: heel beeld (bord rechts niet afsnijden)
CAMTRACK = []
def _maak_track():
    cx, cy, zm = _doel(0); vorige = None
    for i in range(int((EIND + 1) * FPS)):
        t = i / FPS; dx, dy, dz = _doel(t); n = scene(t)["naam"]
        if n != vorige or t < 3.1: cx, cy, zm = dx, dy, dz
        else: cx += (dx - cx) * 0.08; cy += (dy - cy) * 0.08; zm += (dz - zm) * 0.08
        CAMTRACK.append((cx, cy, zm)); vorige = n
_maak_track()
def camera(img, t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); CROP[0] = (x0, y0, x0 + bw, y0 + bh)
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.LANCZOS)

ZIE = {"bank card": ["kaart"], "supercar": ["supercar"], "approved": ["tekst:APPROVED"], "zero dollars": ["tekst:$0.00"], "dad": ["dad"],
       "house": ["bord"], "phone": ["telefoon"], "the bank": ["telefoon"], "million": ["tekst:$1,200,000"], "twenty-three": ["tekst:23 HOURS LEFT"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you tap your empty bank card": ["kaart-you", "betaalpaal", "leeg"], "brand-new supercar": ["supercar"],
                        "the screen says approved": ["approved"], "i have zero dollars": ["tekst:$0.00", "you:juich"], "it still works": ["approved"],
                        "dad taps it on the house next door": ["kaart-dad", "betaalpaal", "bord"], "approved now he owns a house": ["approved", "sold"],
                        "i'm a homeowner": ["dad:juich", "sold"], "your phone rings": ["rinkel", "telefoon"], "it's the bank": ["tekst:BANK CALLING..."],
                        "you owe us one point two million dollars": ["schuld", "tekst:$1,200,000"], "but it said approved": ["you:hoofdhanden"],
                        "still works for twenty-three more hours": ["tekst:23 HOURS LEFT", "kaart-you"], "house or supercar": ["tekst:SUPERCAR?", "supercar", "bord"],
                        "the screen says approved again": ["approved"],
                        "i'm a homeowner!": ["!you:hoofdhanden"], "you owe us": ["!dad:juich", "!you:juich"]})
EIND_VRAAG = "HOUSE OR SUPERCAR?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if T_BANK <= t < Z[I_BANK][1] + 0.3: k.append(("BANK CALLING...", W / 2, 330, 80, (255, 255, 255), ps.pop((t - T_BANK) / 0.3)))
    if T_23 <= t < Z[I_NOG][1] + 0.5: k.append(("23 HOURS LEFT", W / 2, 330, 84, KL["geel"], ps.pop((t - T_23) / 0.3)))
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("HOUSE OR", W / 2, 330, 96, (255, 255, 255), p_), ("SUPERCAR?", W / 2, 440, 104, KL["geel"], p_)]
    return k

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2)
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("v-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    if n == "straat":
        l, tp, w_, h_ = auto(img, 1000, 560, 1060, "stoep")
        prijskaartje(img, l + w_ * 0.62, tp + h_ * 0.13, "$400,000", 1.25, "prijs-supercar")
        betaalpaal(img, PAAL_S[0], PAAL_S[1], 470, 930, t_b, "stoep")
    else:
        l, tp, w_, h_ = auto(img, 860, 470, 1290, "oprit")
        bord(img, BORD_X, Y_O - 10, t_b)
        betaalpaal(img, BORD_X - 20, Y_O - 12, 300, 1160, t_b, "oprit", naam="betaalpaal")
    figs = figuren(n, t_b); koppen = teken(img, figs, t_b, nu)
    if ok_nu(t_b): badge(img, 690 if n == "straat" else 870, 700 if n == "straat" else 860, t_b, 1.0 if n == "straat" else 0.8)
    for naam, x, y, s, *_ in figs:
        S = s * ps.C[naam].get("groot", 1.0); g = GEB[naam]
        if naam == "you" and g == "telefoon": telefoon(img, "you", *rhand("you", x, y, s, g), S, t_b)
        elif naam == "you" and g not in (None, "hoofdhanden") and not isinstance(dad_geb(n, t_b), tuple): kaart(img, "you", *rhand("you", x, y, s, g), S)   # papa heeft de pas
        elif naam == "dad" and isinstance(g, tuple): kaart(img, "dad", *rhand("dad", x, y, s, g), S)
    if sum(1 for x in WACHT.dit_frame if x[0] == "kaart") > 1: LAYOUT.add(f"{t_b:.1f} s: twee bankpassen tegelijk in beeld (er is maar één pas)")   # 30 nov: nieuwe controle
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
    ting = _fade(_drukste(_laad("ting"), 0.5)); kas = _fade(_drukste(_laad("kassa"), 0.6))
    zet_(T_OK1, "ting", ting, 0.5, "betaalpaal"); zet_(T_OK2, "ting", ting, 0.5, "betaalpaal"); zet_(T_OK3, "ting", ting, 0.5, "betaalpaal")
    zet_(T_OK2 + 0.35, "kassa", kas, 0.35, "bord")
    tril = _fade(_drukste(_laad("trillen"), 0.6))
    for q in np.arange(T_RING, Z[I_BANK][0] - 0.1, 0.7): zet_(q, "trillen", tril, 0.4, "telefoon")
    stempel = _fade(_drukste(_laad("stempel"), 0.4)); zet_(T_OWE + 0.1, "stempel", stempel, 0.35, "saldo")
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
    """30 nov 2026 (poort DICHT: true peak -0,2 dB na loudnorm in één stap): piek begrenzen met een limiter na loudnorm,
    zodat de poort (-15,5..-12,5 LUFS, piek <= -0,9 dB) altijd haalbaar is. Beeld wordt alleen gekopieerd."""
    li, pk = luidheid(mp4); print(f"LUIDHEID voor: {li:.1f} LUFS, piek {pk:.1f} dB")
    if -15.5 <= li <= -12.5 and pk <= -0.9: return
    tmp = mp4.with_name(mp4.stem + "-tmp.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.75:level=false",
                    "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(tmp)], check=True)
    os.replace(tmp, mp4); li, pk = luidheid(mp4); print(f"LUIDHEID na: {li:.1f} LUFS, piek {pk:.1f} dB")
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
