"""What If Prices Doubled Every Hour?-short (5 dec 2026, market-doodle-automaat-2), gebouwd op short-leugen/maak_short.py.
Oud kopje: What If Everyone Had a Lie Detector?-short (4 dec 2026, market-doodle-automaat-2), staand 1080x1920.
Gebouwd op short-buffett/maak_short.py (alle wachters). Opbouw = Black Friday: haak (slaapkamer: jij belt je baas, "stuck in traffic",
de leugendetector boven je hoofd knippert LIE vanaf frame 1) -> kapsalon (mama's kapsel, jij liegt, mama: huisarrest = TRUTH)
-> chique restaurant (papa pakt de rekening, "my treat" = LIE, zusje wijst) -> tv-studio (politicus, detector ONTPLOFT = wending)
-> park (zusje's tekening: jij zegt de waarheid, groen TRUTH = omslag) -> slot in de slaapkamer: "TRUTH OR PEACE?" + loop (weer bellen).
5 nieuwe decors (ComfyUI, lokaal). Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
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

TITEL = "What If Prices Doubled Every Hour? 💸"
NAAM_MP4 = "short-prijzen"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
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
LIJF = {"YOU": "you", "DAD": "dad", "SIS": "sis", "BOSS": "boss", "MOM": "mom", "KASSA": "kassa"}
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
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_NOON, I_NAP = zi("Every day"), zi("At noon"), zi("Eight dollars?")
I_BUS, I_CARDIO, I_PIZZA, I_BITE, I_CAR = zi("At 3"), zi("Cardio"), zi("At 6"), zi("Can I"), zi("That's a car")
I_TV, I_RICH, I_TAXI, I_COURSE, I_SLOT = zi("By 9"), zi("I'm rich"), zi("But the taxi"), zi("Of course"), zi("TV or taxi")
def Zs(i): return Z[i][0] - 0.1
T_GRAB = kw(I_OPEN, "grab", -0.1); T_8 = kw(I_NOON, "eight", -0.1); T_64 = kw(I_BUS, "sixty", -0.1); T_RUN = kw(I_BUS, "runs", -0.2)
T_512 = kw(I_PIZZA, "five", -0.1); T_4096 = kw(I_TV, "four", -0.1); T_TAXI = kw(I_TAXI, "exactly", -0.1)
T_VRAAG = kw(I_SLOT, "TV", -0.1)
SC = [dict(t=0, naam="markt"), dict(t=Zs(I_NOON), naam="foodtruck"), dict(t=Zs(I_BUS), naam="bushalte"), dict(t=Zs(I_PIZZA), naam="pizza"),
      dict(t=Zs(I_TV), naam="pandjeshuis"), dict(t=Zs(I_TAXI), naam="taxi"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"markt": "markt", "foodtruck": "foodtruck", "bushalte": "bushalte", "pizza": "pizza", "pandjeshuis": "pandjeshuis", "taxi": "taxi", "slot": "markt"}
KLOK = {"markt": "9:00 AM", "foodtruck": "12:00 PM", "bushalte": "3:00 PM", "pizza": "6:00 PM", "pandjeshuis": "9:00 PM", "taxi": "9:00 PM", "slot": "9:00 AM"}
# prijskaartje: (wat, prijs vóór, prijs na, moment van verdubbelen) -> rolt in stapjes x2 omhoog (verdubbeling klopt: 1-2-4-8 ...)
PRIJS = {"markt": ("GIANT TV", 1, 1, None), "foodtruck": ("SANDWICH", 1, 8, T_8), "bushalte": ("BUS TICKET", 8, 64, T_64),
         "pizza": ("1 PIZZA SLICE", 64, 512, T_512), "pandjeshuis": ("YOUR TV", 1, 4096, T_4096), "taxi": ("TAXI HOME", 1, 4096, T_TAXI),
         "slot": ("GIANT TV", 1, 1, None)}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BOOS = ("That's a car",)
BLIJ = ("Cardio", "I'm rich")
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
    """wie een gekke prijs ziet, kijkt verbaasd"""
    return ((naam == "dad" and T_8 + 0.2 <= t < Z[I_NAP][0]) or (naam == "sis" and T_512 + 0.2 <= t < Z[I_BITE][0])
            or (naam == "fdad" and T_4096 <= t < Z[I_RICH][0]) or (naam == "you" and T_TAXI + 0.2 <= t < Z[I_COURSE][0]))
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- voorwerpen ----------
STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
TV2 = ("hoek", -38, 38)                                                      # reuzen-tv met twee handen voor je vast
def tv_box(x, y, S): sch = y - 175 * S; return (x - 112 * S, y - 124 * S, x + 112 * S, y - 22 * S)       # 5 dec: laag voor de buik, gezicht vrij (scènewachter)
def tv(img, naam, x, y, S, t, hand=True, box=None):
    """grote flatscreen-tv (zwarte rand, blauw scherm met glans); in de handen of op de vloer"""
    if box is None: box = tv_box(x, y, S)
    d = ImageDraw.Draw(img); lw = max(3, int(4 * S))
    d.rounded_rectangle((box[0] + 5, box[1] + 8, box[2] + 5, box[3] + 8), int(8 * S), fill=(0, 0, 0))
    d.rounded_rectangle(box, int(8 * S), fill=(30, 30, 38), outline=INK, width=lw)
    sc_ = (box[0] + 9 * S, box[1] + 9 * S, box[2] - 9 * S, box[3] - 9 * S)
    d.rectangle(sc_, fill=(28, 36, 58))                                     # 5 dec: donker scherm (blauw leek op het shirt van you: figuurwachter)
    g = (t * 0.6) % 1.4 - 0.2; gx = sc_[0] + (sc_[2] - sc_[0]) * g
    gl = Image.new("RGBA", (int(sc_[2] - sc_[0]), int(sc_[3] - sc_[1])), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl); o = gx - sc_[0]; hh = gl.height
    gd.polygon([(o, 0), (o + 30 * S, 0), (o - 10 * S, hh), (o - 40 * S, hh)], fill=(120, 230, 200, 255))   # 5 dec: glans blijft binnen het scherm
    img.paste(gl, (int(sc_[0]), int(sc_[1])), gl); d = ImageDraw.Draw(img)
    if hand:
        WACHT.plaats("tv", box, op="hand:" + naam, punt=((box[0] + box[2]) / 2, box[1] + 45 * S), voor=True)
        hs = _handen(naam, x, y, S / ps.C[naam].get("groot", 1.0), TV2); FW.vast(naam, "tv", box, [h[:2] for h in hs], marge=40)
    else:
        WACHT.plaats("tv", box, op="vloer")
    STAAT.add("tv")
def servet(img, naam, hx, hy, S, t):
    w, h = 46 * S, 40 * S; box = (hx - w / 2, hy - h * 0.8, hx + w / 2, hy + h * 0.2)
    WACHT.plaats("servet", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "servet", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.polygon([(box[0], box[1]), (box[2], box[1] + 4 * S), (box[2] - 3 * S, box[3]), (box[0] + 2 * S, box[3] - 3 * S)], fill=(250, 250, 250), outline=INK)
    d.line((box[0] + 6 * S, box[1] + 12 * S, box[2] - 8 * S, box[1] + 14 * S), fill=(200, 200, 205), width=max(1, int(2 * S))); STAAT.add("servet")
def pizza(img, naam, hx, hy, S, t):
    """één punt pizza in de hand (punt naar boven), met kaas en pepperoni"""
    w, h = 58 * S, 70 * S; box = (hx - w / 2, hy - h, hx + w / 2, hy + 8 * S)
    WACHT.plaats("pizza", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "pizza", box, [(hx, hy)])
    d = ImageDraw.Draw(img); top = (hx, box[1]); l, r = (box[0], hy), (box[2], hy)
    d.polygon([top, r, l], fill=(255, 238, 185), outline=INK)                # 5 dec: lichte kaas (geel leek op de jurk van sis); d.rounded_rectangle((box[0] - 3 * S, hy - 6 * S, box[2] + 3 * S, hy + 8 * S), int(6 * S), fill=(200, 130, 60), outline=INK)
    for px, py in ((0.0, 0.45), (-0.18, 0.72), (0.18, 0.7)):
        cx_, cy_ = hx + px * w, box[1] + py * h * 0.95; r_ = 6 * S
        d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(200, 50, 45), outline=INK)
    STAAT.add("pizza")
def zweet(img, x, y, t, S):
    d = ImageDraw.Draw(img)
    for k in range(2):
        g = (t * 1.4 + k * 0.5) % 1.0; dx = (1 if k else -1) * 55 * S; yy = y - 20 * S + g * 40 * S; r = 6 * S
        d.ellipse((x + dx - r, yy - r, x + dx + r, yy + r * 1.6), fill=(140, 200, 255), outline=INK)
    STAAT.add("zweet")

# ---------- HUD: klok + prijskaartje (schermlaag) ----------
def prijs_nu(n, t):
    wat, p0, p1, tx = PRIJS[n]
    if tx is None or t < tx: return wat, p0, 0
    stappen = int(round(math.log2(p1 / p0))); dur = min(1.2, 0.16 * stappen)
    k = min(stappen, int((t - tx) / max(0.05, dur / stappen)) + 1); return wat, p0 * 2 ** k, k
def hud(img, n, t, t_sc):
    d = ImageDraw.Draw(img); p = ps.ease((t - t_sc) / 0.3)
    # klok links boven
    kl_ = KLOK[n]; f = font(FB, 64); fs = font(FB, 30)
    bx = (40, 70, 40 + 110 + d.textlength(kl_, font=f) + 30, 190); bx = (bx[0], bx[1] - (1 - p) * 140, bx[2], bx[3] - (1 - p) * 140)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 26, fill=(0, 0, 0)); d.rounded_rectangle(bx, 26, fill=(255, 255, 255), outline=INK, width=6)
    cx_, cy_, r_ = bx[0] + 62, (bx[1] + bx[3]) / 2, 38
    d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(255, 214, 64), outline=INK, width=5)
    a = t * 2.5; d.line((cx_, cy_, cx_ + math.sin(a) * 28, cy_ - math.cos(a) * 28), fill=INK, width=5); d.line((cx_, cy_, cx_, cy_ - 20), fill=INK, width=6)
    d.text((cx_ + r_ + 18, cy_), kl_, font=f, fill=INK, anchor="lm"); SCHERM.append(kl_)
    d.text((bx[0] + 10, bx[3] + 24), "PRICES x2 EVERY HOUR", font=fs, fill=(255, 255, 255), anchor="lm", stroke_width=5, stroke_fill=(0, 0, 0)); SCHERM.append("PRICES x2 EVERY HOUR")
    # prijskaartje rechts boven
    wat, prijs, k = prijs_nu(n, t); ps_ = f"${prijs:,}"
    fp = font(FB, 92); fw = font(FB, 34)
    bw = max(d.textlength(ps_, font=fp), d.textlength(wat, font=fw)) + 70; x1 = W - 40; x0 = x1 - bw; y0, y1 = 250, 420
    sx = (1 - p) * 500; x0 += sx; x1 += sx
    tik = 0 if PRIJS[n][3] is None else max(0.0, 1 - (t - PRIJS[n][3] - 0.16 * max(0, k - 1)) / 0.25) if k else 0
    sch = 1 + 0.12 * tik
    d.polygon([(x0 - 40, (y0 + y1) / 2 + 7), (x0 + 5, y0 + 7), (x1 + 5, y0 + 7), (x1 + 5, y1 + 7), (x0 + 5, y1 + 7)], fill=(0, 0, 0))
    rood = k > 0 or n in ("pandjeshuis", "taxi") and t >= (PRIJS[n][3] or 0)
    vul = (235, 60, 55) if (k > 0) else (90, 200, 110)
    d.polygon([(x0 - 40, (y0 + y1) / 2), (x0, y0), (x1, y0), (x1, y1), (x0, y1)], fill=vul, outline=INK, width=6)
    d.ellipse((x0 - 22, (y0 + y1) / 2 - 9, x0 - 4, (y0 + y1) / 2 + 9), fill=(255, 255, 255), outline=INK, width=3)
    d.text(((x0 + x1) / 2, y0 + 34), wat, font=fw, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
    fp2 = font(FB, int(92 * sch)); d.text(((x0 + x1) / 2, y0 + 108), ps_, font=fp2, fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=INK)
    SCHERM.append(wat); SCHERM.append(ps_)
    if tik > 0:
        fx = font(FB, 58); d.text((x0 - 10, y1 + 40), "x2!", font=fx, fill=(255, 214, 64), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0)); SCHERM.append("x2!")
    WACHT.plaats("prijskaart", (x0 - 40, y0, x1, y1), op="beeld"); STAAT.add("prijskaart")

# ---------- scènes: wie staat waar ----------
def figuren(n, t):
    nu = nu_i(t)
    if n in ("markt", "slot"):
        x = 360 + (14 * math.sin(t * 1.6) if n == "markt" else 0)
        kg = "zwaai" if n == "markt" and t >= T_GRAB else "praat" if n == "markt" else "duim"
        return [("you", x, 1480, schaal("markt", "you", 1480, 0.85), TV2, 0.4, None),
                ("kassa", 780, 1460, schaal("markt", "kassa", 1460, 0.85), kg, -0.5, None)]
    if n == "foodtruck":
        dg = "vast" if t >= Z[I_NAP][0] else "wijs" if t >= T_8 else None
        return [("dad", 470, 1500, schaal("foodtruck", "dad", 1500, 0.85), dg, 0.4, None)]
    if n == "bushalte":
        t0 = T_RUN - 0.6; ren = (t - t0) * 2.6; v = 110                         # 5 dec: langzamer, de baas blijft in beeld als hij praat
        return [("boss", 760 - v * (t - t0), 1500, schaal("bushalte", "boss", 1500, 0.85), None, -0.6, ren),
                ("friend", 470 - v * (t - t0), 1470, schaal("bushalte", "friend", 1470, 0.85), None, -0.6, ren + 0.5),
                ("you", 1060 - v * (t - t0), 1490, schaal("bushalte", "you", 1490, 0.85), None, -0.6, ren + 0.25)] if t >= T_RUN - 0.6 else \
               [("boss", 760, 1500, schaal("bushalte", "boss", 1500, 0.85), "schrik" if t >= T_64 else None, -0.4, None)]
    if n == "pizza":
        sg = "wijs" if nu == I_BITE else None
        mg = ("hoek", -16, 70)
        return [("sis", 330, 1520, schaal("pizza", "sis", 1520, 0.85), sg, 0.5, None),
                ("mom", 720, 1500, schaal("pizza", "mom", 1500, 0.85), mg, -0.5, None)]
    if n == "pandjeshuis":
        yg = "juich" if t >= Z[I_RICH][0] else "schrik" if t >= T_4096 + 0.3 else "wijs"
        fg = "wijslinks" if t >= T_4096 else "denk"                                # wijst naar jouw tv
        return [("you", 300, 1500, schaal("pandjeshuis", "you", 1500, 0.85), yg, 0.4, None),
                ("fdad", 850, 1470, schaal("pandjeshuis", "fdad", 1470, 0.85), fg, -0.5, None)]
    if n == "taxi":
        yg = "facepalm" if t >= Z[I_COURSE][0] else "hoofdhanden" if t >= T_TAXI + 0.3 else None
        return [("you", 330, 1510, schaal("taxi", "you", 1510, 0.85), yg, 0.4, None),
                ("driver", 780, 1490, schaal("taxi", "driver", 1490, 0.85), "wijslinks" if t < Z[I_COURSE][0] else "schouders", -0.5, None)]
    return []

# ---------- camera: wijd + langzaam inzoomen ----------
def shot(t):
    sc = scene(t); n = sc["naam"]; nu = nu_i(t)
    return (n, nu), 540, 1000, 1.0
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
def camera(img, t):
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
ZIE = {"giant tv": ["tv"], "one dollar": ["tekst:$1"], "eight dollars": ["tekst:$8"], "napkin": ["servet"], "bus ticket": ["tekst:BUS TICKET"],
       "sixty-four": ["tekst:$64"], "pizza": ["pizza"], "five hundred": ["tekst:$512"], "one-dollar tv": ["tv"], "four thousand": ["tekst:$4,096"],
       "taxi": ["tekst:TAXI HOME", "tekst:TV OR TAXI?"], "9 p.m.": ["tekst:9:00 PM"], "3 p.m.": ["tekst:3:00 PM"], "6 p.m.": ["tekst:6:00 PM"], "noon": ["tekst:12:00 PM"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you grab a giant tv": ["tv"], "every price doubles every hour": ["tekst:PRICES x2 EVERY HOUR"],
                        "already eight dollars": ["tekst:$8"], "i'll eat the napkin": ["servet"],
                        "sixty-four dollars": ["tekst:$64"], "so everyone runs": ["boss:rennen"], "cardio is free": ["boss:rennen"],
                        "one pizza slice": ["pizza"], "five hundred and twelve dollars": ["tekst:$512"], "can i have one bite": ["sis:wijs"],
                        "that's a car payment": ["pizza"], "your one-dollar tv": ["tv"], "four thousand and ninety-six dollars": ["tekst:$4,096"],
                        "i'm rich": ["you:juich"], "the taxi home costs exactly": ["tekst:TAXI HOME"], "of course it does": ["you:facepalm"],
                        "tv or taxi": ["tekst:TV OR TAXI?"]})
EIND_VRAAG = "TV OR TAXI?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("TV OR TAXI?", W / 2, 300, 128, KL["geel"], p_)]
    return k

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2); NU_T[0] = t
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("v-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    figs = figuren(n, t_b)
    if n == "pandjeshuis":                                                  # jouw tv staat op de vloer tussen jou en de opkoper
        Sy = schaal("pandjeshuis", "you", 1500, 0.85); tv(img, "you", 0, 0, Sy, t_b, hand=False, box=(430, 1500 - 105 * Sy, 430 + 160 * Sy, 1500 - 18 * Sy))
    koppen = teken(img, figs, t_b, nu)
    for naam, x, y, s, g, kijk_, loop in figs:
        S = s * ps.C[naam].get("groot", 1.0)
        if loop is not None: zweet(img, koppen[naam][0], koppen[naam][1], t_b, S); continue
        if naam == "you" and g == TV2: tv(img, naam, x, y, S, t_b)
        if n == "foodtruck" and naam == "dad" and g == "vast": servet(img, naam, *rhand(naam, x, y, s, g), S, t_b)
        if n == "pizza" and naam == "mom": pizza(img, naam, *rhand(naam, x, y, s, g), S, t_b)
    voor_camera = img
    img = camera(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        if not (n == "slot" and t_b >= T_VRAAG): hud(img, n, t_b, sc["t"])
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=WACHT.dit_frame, teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()},
           gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

GELUIDEN = []
def geluid():
    """geen zoemer, geen watergeluid: kassa bij elke verdubbeling, papier bij het servet, stappen bij het rennen"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    kassa = _fade(_drukste(_laad("kassa"), 0.6)); ting = _fade(_drukste(_laad("ting"), 0.5)); papier = _fade(_drukste(_laad("papier-ritsel"), 0.5))
    stappen = _fade(_drukste(_laad("stappen"), 1.6))
    zet_(0.05, "kassa", kassa, 0.4, "tv")
    for tx in (T_8, T_64, T_512, T_4096, T_TAXI): zet_(tx, "kassa", kassa, 0.45, "prijskaart")
    zet_(Z[I_NAP][0], "papier", papier, 0.4, "servet"); zet_(T_RUN, "stappen", stappen, 0.4, "boss"); zet_(Z[I_RICH][0], "ting", ting, 0.4, "tv")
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
