"""Why Paying Everyone the Same Salary Fails - lange video, liggend 1920x1080 (4 dec 2026, market-doodle-automaat-2), za 5 dec 17:00.
Zelfde poppetjes/stijl als de shorts (pop_short), 12 nieuwe decors (ComfyUI, lokaal). GEEN muziek, alleen geluiden van wat je ziet.
Begint met het gekste gevolg (chirurg met 14 honden), elke ±30 s een nieuwe wending; vaste motieven: de "$5,000"-ballon boven ieders
hoofd, de chirurg met de honden, Gary's pizzabonnen. Feitenkaarten: Sovjet-Unie 1931 (uravnilovka), kibboetsen, Gravity Payments 2015.
Controles: scènewachter, tekstwachter, momentwachter, figuurwachter, LAYOUT, GELUIDCHECK, lange-video-regels, TEKSTCONTROLE.jpg, momenten.jpg.
Snelheid: elk poppetje wordt op een eigen klein vak getekend (niet op een heel 2x-beeld), anders duurt 8 min renderen uren.
Gebruik: <omnivoice-venv>/python maak_salaris.py [--tekst | --plaat | --proef SEC | --luid | --momenten]  -> salaris.mp4"""
import difflib, json, math, os, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw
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
NAAM_MP4 = "salaris"
ps.C.update({
 "chirurg": dict(broek=(70, 160, 150), shirt=(80, 175, 160), haar=(60, 45, 35), kapsel="kort", groot=1.1),          # groen operatiepak
 "zuster":  dict(broek=(120, 190, 210), shirt=(120, 190, 210), haar=(60, 40, 30), kapsel="paard", groot=1.05),
 "kassa":   dict(broek=(60, 70, 60), shirt=(200, 40, 50), haar=(90, 60, 40), kapsel="staartjes", groot=1.05),
 "buur":    dict(broek=(70, 90, 60), shirt=(240, 140, 40), haar=(150, 150, 155), kapsel="grijs", groot=1.12),          # Gary (oranje hesje)
 "oma":     dict(broek=(230, 230, 235), shirt=(245, 245, 245), haar=(215, 215, 220), kapsel="grijs", bril=True, groot=1.0),   # dokter van 91
 "burg":    dict(broek=(40, 40, 60), shirt=(60, 60, 110), haar=(80, 60, 40), kapsel="kort", das=(200, 160, 40), groot=1.12),   # burgemeester
 "werker":  dict(broek=(60, 60, 80), shirt=(120, 110, 100), haar=(70, 50, 40), kapsel="kort", groot=1.1),
 "werker2": dict(broek=(50, 50, 60), shirt=(160, 120, 80), haar=(40, 30, 25), kapsel="krul", groot=1.08),
 "boer":    dict(broek=(90, 80, 50), shirt=(210, 190, 120), haar=(120, 80, 40), kapsel="kort", groot=1.08),
 "boerin":  dict(broek=(80, 90, 60), shirt=(230, 150, 120), haar=(60, 40, 30), kapsel="paard", groot=1.05),
 "collega": dict(broek=(60, 60, 70), shirt=(150, 160, 175), haar=(70, 50, 40), kapsel="krul", groot=1.05),
 "collega2": dict(broek=(50, 50, 60), shirt=(220, 200, 120), haar=(40, 30, 25), kapsel="paard", groot=1.0),
})
for i, kl in enumerate([(220, 90, 90), (90, 140, 220), (120, 190, 90), (230, 180, 60), (170, 110, 200), (90, 190, 190)]):
    ps.C[f"rij{i}"] = dict(broek=(60, 60, 70), shirt=kl, haar=[(60, 40, 30), (150, 150, 155), (40, 30, 25), (120, 80, 40)][i % 4],
                          kapsel=["kort", "paard", "krul", "staartjes"][i % 4], groot=1.0)
ps.C["boss"] = dict(ps.C["boss"], shirt=(28, 38, 88))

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
def zi(tekst, n=0): return [i for i, z in enumerate(Z) if z[2].startswith(tekst)][n]
def kw(zin, woord, na=0.0, n=1):
    k = 0
    for i, w, t0, t1 in SW:
        if i == zin and _norm(w).startswith(_norm(woord)):
            k += 1
            if k == n: return t0 + na
    LAYOUT.add(f"woord '{woord}' niet gevonden in zin {zin}"); return Z[zin][0] + na
LIJF = {"YOU": "you", "DAD": "dad", "MOM": "mom", "SIS": "sis", "BOSS": "boss", "KASSA": "kassa", "BUUR": "buur", "ZUSTER": "zuster",
        "CHIRURG": "chirurg", "BURG": "burg"}
def luid(t, naam):
    if not any(Z[i][0] <= t <= Z[i][1] and LIJF.get(Z[i][4]) == naam for i in range(len(Z))): return 0.0
    s = AUD[int(t * SR): int((t + 1 / FPS) * SR)]
    return float(min(1.0, np.sqrt((s ** 2).mean()) * 9)) if len(s) else 0.0
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.3), default=None)

# ---------- achtergronden ----------
WACHT = Scenewachter(HIER.parent / "achtergronden.json")
BG = {}
def bg(n):
    if n not in BG: BG[n] = Image.open(HIER / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.LANCZOS)
    return BG[n]

# ---------- blokken ----------
START = {"Everyone now gets": "open", "Day one.": "keuken", "Your dad's boss": "baas", "Day two.": "banen", "Day three.": "afval",
         "Day four.": "ziekenhuis", "And this isn't just": "sovjet", "Day five.": "donker", "Day six.": "medaille", "And that's the moment": "pizza",
         "Week two.": "kantoor", "Now, some groups": "kibboets", "There is a modern": "gravity", "Week three.": "wc", "Month two.": "ziek",
         "Month three.": "stemming", "And the surgeon?": "slot"}
KOPDAG = {"keuken": "DAY 1", "banen": "DAY 2", "afval": "DAY 3", "ziekenhuis": "DAY 4", "donker": "DAY 5", "medaille": "DAY 6", "pizza": "DAY 8",
          "kantoor": "WEEK 2", "wc": "WEEK 3", "ziek": "MONTH 2", "stemming": "MONTH 3", "sovjet": "SOVIET UNION, 1931", "kibboets": "ISRAEL: KIBBUTZ",
          "gravity": "USA, 2015"}
BLOK = []
for i, z in enumerate(Z):
    k = next((v for s_, v in START.items() if z[2].startswith(s_)), None)
    if k: BLOK.append(dict(key=k, bg=z[3], a=i, b=i))
    else:
        BLOK[-1]["b"] = i
        if z[3] != BLOK[-1]["bg"]: LAYOUT.add(f"zin {i} is scène {z[3]} maar valt in blok {BLOK[-1]['key']}")
for k, B in enumerate(BLOK): B["t"] = 0.0 if k == 0 else Z[B["a"]][0] - 0.1
for k in range(len(BLOK) - 1): BLOK[k]["eind"] = BLOK[k + 1]["t"]
BLOK[-1]["eind"] = EIND
KB = {B["key"]: B for B in BLOK}
def Zs(i): return Z[i][0] - 0.1

# ---------- figuren ----------
def F(n, x, s=1.55, y=1000, **k): return dict(n=n, x=x, s=s, y=y, **k)
def pad_x(p, t):
    if t <= p[0][0]: return p[0][1], False, 0
    for (ta, xa), (tb, xb) in zip(p, p[1:]):
        if ta <= t < tb:
            f = (t - ta) / max(0.05, tb - ta) if abs(xb - xa) > 600 else ps.ease((t - ta) / max(0.05, tb - ta))
            return xa + (xb - xa) * f, xa != xb, (1 if xb > xa else -1) if xa != xb else 0
    return p[-1][1], False, 0
HOEK = {"zwaai": (None, 150), "wijs": (None, 100), "wijslinks": (-100, None), "vast": (None, 70), "juich": (-160, 160), "duim": (None, 125),
        "hoofdhanden": (-172, 172), "armen-open": (-75, 75), "schrik": (-128, 128), "schouders": (-60, 60), "telefoon": (None, -32)}
def _handen(n, x, y, s, geb):
    if geb is None or geb == "rennen": return []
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
SCHRIK = ("Doctor! We have", "Five thousand? I can't", "You have a second", "Who's fixing", "Somebody help", "Then who's the boss", "Where did all",
          "Everyone? Even")
VERDRIET = ("Not anymore!", "It smells like", "I didn't even know", "You're nine")
BLIJ = ("I'm rich!", "Honestly? That feels", "I'm out. Good luck", "Nice weather", "This is actually", "Psst.", "I'm the new intern",
        "I fixed the lights", "And I'm the best", "Honestly? I'd keep", "Not my problem")
def emotie(t, nu):
    if nu is None: return None
    tekst = Z[nu][2]
    for soort, lijst in (("schrik", SCHRIK), ("verdriet", VERDRIET), ("blij", BLIJ)):
        if any(tekst.startswith(f_) for f_ in lijst): return soort
    return None
ACTIE = {"Doctor! We have": "wijs", "Not my problem": "zwaai", "Everyone? Even": "armen-open", "I'm rich!": "juich", "Honestly? That feels": "armen-open",
         "Five thousand? I can't": "hoofdhanden", "You have a second": "schrik", "Not anymore!": "schouders", "I'm out. Good luck": "zwaai",
         "Unexpected item": "facepalm", "It smells like": "facepalm", "Nice weather": "duim", "The wait time": "armen-open", "Where did all": "armen-open",
         "Who's fixing": "armen-open", "This is actually": "juich", "Eat your cold": "wijslinks", "All in favor": "juich", "Psst.": "armen-open",
         "I'm an accountant. I now": "schouders", "I'm the new intern": "duim", "Then who's the boss": "schouders", "I didn't even know": "facepalm",
         "Call a plumber": "wijs", "I did. The waiting": "schouders", "I fixed the lights": "duim", "You're nine": "heupen", "And I'm the best": "juich",
         "Somebody help": "hoofdhanden", "Honestly? I'd keep": "duim", "You'd keep the cold": "heupen", "No. Not the soup": "nee"}
GEZ = {}; GEB = {}; SCHERM = []; CROP = [(0, 0, W, H)]; LOOPT = set(); GEZICHTEN = []; STAAT = set()
FW = Figuurwachter()

def teken_figuren(img, figs, t, nu):
    """elk poppetje op een eigen klein vak (2x) -> snel; geeft {naam: (hoofd_x, hoofd_y, S, x, y, s)}"""
    sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
    tekst_nu = Z[nu][2] if nu is not None else ""
    xs = {p["n"]: (pad_x(p["pad"], t) if "pad" in p else (p["x"], False, 0)) for p in figs}
    koppen = {}
    for p in sorted(figs, key=lambda q: q["y"]):
        n = p["n"]; x, loopt, richt = xs[n]; y = p["y"]
        if x < -250 or x > W + 250: continue
        if "zichtbaar" in p and not (p["zichtbaar"][0] <= t < p["zichtbaar"][1]): continue
        loop = (t * 2.2 + hash(n) % 5) if loopt else None
        if sp is not None and sp != n and sp in xs: kijk = 0.9 if xs[sp][0] > x else -0.9
        else: kijk = p.get("kijk", 0.5 if x < 960 else -0.5)
        if loopt: kijk = 0.9 * richt
        geb = p.get("geb")
        for t0, t1, g in p.get("gebt", []):
            if t0 <= t < t1: geb = g
        if sp == n and nu is not None:
            g2 = next((g for s_, g in ACTIE.items() if tekst_nu.startswith(s_)), None)
            if g2 and not p.get("houd_vast"): geb = g2
        if loopt: geb = "rennen"
        emo = emotie(t, nu) if (sp == n or (sp is None and n in ("you", "dad", "mom", "sis"))) else None
        S = p["s"] * ps.C[n].get("groot", 1.0)
        bw, bh = int(560 * S), int(560 * S); ox, oy = int(x - bw / 2), int(y - bh + 40 * S)
        laag_k = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag_k)
        hx, hy = ps.poppetje(d, n, x - ox, y - oy, p["s"], t, loop=loop, kijk=kijk, mond=luid(t, n), knipper=(t + hash(n) % 7 * 0.4) % 3.4 < 0.13,
                             verbaasd=emo == "schrik", gebaar=geb, boos=emo == "verdriet")
        laag_k = laag_k.resize((bw, bh), Image.LANCZOS); laag = Image.new("RGBA", (W, H), (0, 0, 0, 0)); laag.paste(laag_k, (ox, oy), laag_k)
        img.paste(laag, (0, 0), laag); hx += ox; hy += oy
        koppen[n] = (hx, hy, S, x, y, p["s"]); GEB[n] = geb; GEZ[n] = (hx, hy + 60 * S, S)
        if loopt: LOOPT.add(n)
        WACHT.persoon(n, y, 306 * S)
        lijf = (x - 48 * S, y - 197 * S, x + 48 * S, y - 92 * S)
        FW.figuur(n, laag, (hx, hy + 60 * S, 60 * S), lijf, _handen(n, x, y, p["s"], geb), kleur=ps.C[n]["shirt"], diepte=y)
    return koppen

# ---------- tekenwerk ----------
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
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def salaris(img, naam, hx, top, waarde, t, t0, kl=(60, 170, 90), pijl=0, kop_="SALARY", sch=0.8, dx=0):
    """zwevende salaris-ballon boven iemands hoofd: kopje + bedrag; springt op en deint zacht"""
    p = ps.ease((t - t0) / 0.25) * ps.pop((t - t0 - 0.25) / 0.35)
    if p <= 0.2: return
    d = ImageDraw.Draw(img); bob = math.sin((t - t0) * 3.0 + hash(naam) % 5) * 7 * sch
    fb = font(FB, max(8, int(58 * sch * p))); fs = font(FB, max(8, int(24 * sch * p)))
    bw = max(d.textlength(waarde, font=fb) + 70 * sch * p, d.textlength(kop_, font=fs) + 50 * sch * p, 210 * sch * p); bh = 128 * sch * p
    cx, cy = min(max(hx + dx, bw / 2 + 15), W - bw / 2 - 15), top - 110 * sch + bob
    box = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
    WACHT.plaats("salaris-" + naam, box, op="beeld"); STAAT.add("salaris-" + naam); SCHERM.append(waarde)
    d.rounded_rectangle((box[0] + 5, box[1] + 8, box[2] + 5, box[3] + 8), int(22 * sch), fill=(0, 0, 0))
    d.rounded_rectangle(box, int(22 * sch * p), fill=(255, 255, 255), outline=INK, width=max(3, int(5 * sch)))
    d.rounded_rectangle((box[0] + 5 * sch, box[1] + 5 * sch, box[2] - 5 * sch, box[1] + 38 * sch * p), int(17 * sch), fill=kl)
    d.text((cx, box[1] + 21 * sch * p), kop_, font=fs, fill=(255, 255, 255), anchor="mm")
    d.text((cx, box[1] + 84 * sch * p), waarde, font=fb, fill=(30, 130, 60) if kl[1] > 150 else (200, 40, 40), anchor="mm")
    if pijl:
        ax, ay, r_ = box[2] - 4 * sch, box[1] + 8 * sch, 22 * sch
        if pijl > 0: d.polygon([(ax, ay - r_), (ax + r_, ay + r_ * 0.4), (ax - r_, ay + r_ * 0.4)], fill=(60, 185, 95), outline=INK)
        else: d.polygon([(ax, ay + r_), (ax + r_, ay - r_ * 0.4), (ax - r_, ay - r_ * 0.4)], fill=(225, 60, 60), outline=INK)
    tip = [(cx - 15 * sch, box[3] - 2), (cx + 15 * sch, box[3] - 2), (cx, box[3] + 20 * sch)]
    d.polygon(tip, fill=(255, 255, 255)); d.line([tip[0], tip[2], tip[1]], fill=INK, width=max(3, int(4 * sch)))
def hond(img, x, y, t, k, sch=1.0, ligt=False, kwispel=False):
    """klein getekend hondje (zijaanzicht, kijkt naar rechts); poten bewegen als hij loopt"""
    d = ImageDraw.Draw(img); kls = [(200, 150, 90), (90, 70, 60), (240, 230, 210), (160, 110, 70), (60, 60, 65), (230, 190, 120)]
    kl = kls[k % len(kls)]; s = sch * (0.8 + 0.25 * ((k * 37) % 5) / 4)
    if ligt:
        d.ellipse((x - 34 * s, y - 22 * s, x + 30 * s, y), fill=kl, outline=INK, width=2); d.ellipse((x + 18 * s, y - 28 * s, x + 44 * s, y - 4 * s), fill=kl, outline=INK, width=2)
        d.line((x + 26 * s, y - 16 * s, x + 34 * s, y - 16 * s), fill=INK, width=2)
        box = (x - 34 * s, y - 28 * s, x + 44 * s, y)
    else:
        st = math.sin(t * 9 + k) * 5 * s; lw = max(3, int(7 * s))
        for px, ph in ((-20, 0), (-9, 1), (12, 0), (22, 1)):                 # dikke pootjes met ronde voetjes
            dx_ = st if ph else -st
            d.line((x + px * s, y - 18 * s, x + px * s + dx_, y - 3 * s), fill=kl, width=lw + 2); d.line((x + px * s, y - 18 * s, x + px * s + dx_, y - 3 * s), fill=INK, width=2)
            d.ellipse((x + px * s + dx_ - 5 * s, y - 7 * s, x + px * s + dx_ + 5 * s, y), fill=INK)
        sw_ = math.sin(t * (22 if kwispel else 8) + k) * (12 if kwispel else 5) * s
        d.line((x - 28 * s, y - 30 * s, x - 42 * s, y - 46 * s + sw_), fill=INK, width=lw + 2); d.line((x - 28 * s, y - 30 * s, x - 42 * s, y - 46 * s + sw_), fill=kl, width=lw - 2)
        d.ellipse((x - 32 * s, y - 40 * s, x + 30 * s, y - 14 * s), fill=kl, outline=INK, width=3)          # lijf
        d.ellipse((x + 12 * s, y - 62 * s, x + 50 * s, y - 26 * s), fill=kl, outline=INK, width=3)          # kop (groot)
        d.ellipse((x + 38 * s, y - 44 * s, x + 58 * s, y - 30 * s), fill=kl, outline=INK, width=2)          # snuit
        d.ellipse((x + 52 * s, y - 42 * s, x + 59 * s, y - 36 * s), fill=INK)                                 # neus
        d.ellipse((x + 32 * s, y - 52 * s, x + 38 * s, y - 46 * s), fill=INK)                                 # oog
        d.ellipse((x + 12 * s, y - 60 * s, x + 26 * s, y - 34 * s), fill=tuple(max(0, c - 50) for c in kl), outline=INK, width=2)   # flaporig oor
        d.line((x + 14 * s, y - 30 * s, x + 30 * s, y - 27 * s), fill=(200, 40, 40), width=max(2, int(4 * s)))                     # halsband
        box = (x - 44 * s, y - 62 * s, x + 59 * s, y)
    WACHT.plaats("hond", box, op="vloer"); STAAT.add("hond")
    return (x + 22 * s, y - 29 * s)
def honden(img, hand, x0, y0, n, t, sch=0.9, ligt=False, kwispel=False, naam="chirurg"):
    """n honden aan riemen voor de baas uit (twee rijen); riemen lopen naar zijn hand"""
    d = ImageDraw.Draw(img); halsband = []
    for k in range(n):
        rij = k % 2; x = x0 + 70 * sch + (k // 2) * 62 * sch + rij * 28 * sch; y = y0 - 8 + rij * 22 * sch
        halsband.append((hond(img, x, y, t, k, sch, ligt=ligt, kwispel=kwispel), rij))
    if hand:
        for (hx_, hy_), rij in halsband:
            d.line((hand[0], hand[1], hx_, hy_), fill=(180, 40, 40), width=2)
        FW.vast(naam, "riemen", (hand[0] - 10, hand[1] - 10, hand[0] + 10, hand[1] + 10), [hand])
def zakken(img, x0, x1, voet, hoogte, t):
    """berg zwarte vuilniszakken (hoogte in px) + vliegjes"""
    d = ImageDraw.Draw(img); rng = np.random.default_rng(3); rijen = max(1, int(hoogte / 55)); top = voet
    for r in range(rijen):
        y = voet - r * 50; n = max(1, int((x1 - x0) / 80) - r)
        for j in range(n):
            x = x0 + 40 + j * 80 + r * 40 + rng.integers(-8, 8)
            d.ellipse((x - 48, y - 62, x + 48, y), fill=(45, 45, 55), outline=(15, 15, 20), width=3)
            d.polygon([(x - 8, y - 60), (x + 8, y - 60), (x, y - 74)], fill=(45, 45, 55), outline=(15, 15, 20))
            d.arc((x - 30, y - 50, x + 10, y - 20), 200, 300, fill=(110, 110, 125), width=3); top = min(top, y - 74)
    WACHT.plaats("zakken", (x0, top, x1, voet), op="vloer"); STAAT.add("zakken")
    for k in range(5):
        fx = (x0 + x1) / 2 + math.sin(t * 3 + k * 1.7) * (x1 - x0) * 0.4; fy = top - 30 + math.cos(t * 4 + k) * 25
        d.ellipse((fx - 4, fy - 4, fx + 4, fy + 4), fill=(20, 20, 20))
    return top
def bon(img, x, y, sch=1.0, hoek=0, naam="pizzabon"):
    """pizzabon: geel kaartje met een pizzapuntje"""
    w, h = 70 * sch, 40 * sch; L = Image.new("RGBA", (int(w) + 8, int(h) + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((2, 2, w + 2, h + 2), int(6 * sch), fill=(255, 215, 70), outline=INK, width=2)
    d.polygon([(10 * sch, 8 * sch), (34 * sch, 20 * sch), (10 * sch, 32 * sch)], fill=(240, 150, 60), outline=INK)
    d.ellipse((14 * sch, 16 * sch, 20 * sch, 22 * sch), fill=(200, 40, 40)); d.line((42 * sch, 14 * sch, 62 * sch, 14 * sch), fill=INK, width=2)
    d.line((42 * sch, 24 * sch, 58 * sch, 24 * sch), fill=INK, width=2)
    if hoek: L = L.rotate(hoek, expand=True, resample=Image.BICUBIC)
    img.paste(L, (int(x - L.width / 2), int(y - L.height / 2)), L)
    return (x - L.width / 2, y - L.height / 2, x + L.width / 2, y + L.height / 2)
def bonnen_hand(img, naam, hand, n=3, sch=1.0):
    for j in range(n):
        b = bon(img, hand[0] + (j - 1) * 14 * sch, hand[1] - 18 * sch - j * 4, sch, hoek=(j - 1) * 18)
    WACHT.plaats("pizzabon", b, op="hand:" + naam, punt=hand, voor=True); FW.vast(naam, "pizzabon", b, [hand]); STAAT.add("pizzabon-" + naam)
def medaille(img, cx, cy, t, sch=1.0):
    d = ImageDraw.Draw(img); r = 70 * sch; sw = math.sin(t * 2.5) * 8
    d.polygon([(cx - 40 * sch, cy - 170 * sch), (cx - 10 * sch, cy - 170 * sch), (cx + sw, cy - r), (cx - 30 * sch + sw, cy - r)], fill=(60, 90, 200), outline=INK)
    d.polygon([(cx + 10 * sch, cy - 170 * sch), (cx + 40 * sch, cy - 170 * sch), (cx + 30 * sch + sw, cy - r), (cx + sw, cy - r)], fill=(200, 50, 50), outline=INK)
    gloed(img, cx + sw, cy, r * 1.8, sterk=0.45); d = ImageDraw.Draw(img)
    d.ellipse((cx + sw - r, cy - r, cx + sw + r, cy + r), fill=(240, 195, 60), outline=INK, width=4)
    d.ellipse((cx + sw - r * 0.7, cy - r * 0.7, cx + sw + r * 0.7, cy + r * 0.7), outline=(200, 150, 30), width=4)
    pts = [(cx + sw + math.cos(a * math.pi / 5 - math.pi / 2) * r * (0.45 if a % 2 else 0.2), cy + math.sin(a * math.pi / 5 - math.pi / 2) * r * (0.45 if a % 2 else 0.2)) for a in range(10)]
    d.polygon(pts, fill=(255, 235, 140), outline=INK)
    WACHT.plaats("medaille", (cx - r, cy - 170 * sch, cx + r, cy + r), op="beeld"); STAAT.add("medaille")
def pizza(img, cx, cy, t, sch=1.0):
    d = ImageDraw.Draw(img); r = 90 * sch; a0 = math.sin(t * 2) * 6
    gloed(img, cx, cy, r * 1.9, kl=(255, 200, 90), sterk=0.4); d = ImageDraw.Draw(img)
    d.pieslice((cx - r, cy - r, cx + r, cy + r), 250 + a0, 290 + a0 + 360 - 80, fill=(245, 190, 90), outline=INK, width=4)
    for k in range(6):
        a = math.radians(300 + k * 45 + a0); d.ellipse((cx + math.cos(a) * r * 0.55 - 12 * sch, cy + math.sin(a) * r * 0.55 - 12 * sch,
                                                         cx + math.cos(a) * r * 0.55 + 12 * sch, cy + math.sin(a) * r * 0.55 + 12 * sch), fill=(200, 40, 40), outline=INK)
    WACHT.plaats("pizza", (cx - r, cy - r, cx + r, cy + r), op="beeld"); STAAT.add("pizza")
def luidspreker(img, x, y, t, aan):
    d = ImageDraw.Draw(img)
    d.rectangle((x - 6, y, x + 6, y + 330), fill=(90, 90, 100), outline=INK)
    d.polygon([(x - 10, y - 40), (x + 10, y - 40), (x + 70, y - 80), (x + 70, y + 20), (x + 10, y - 10), (x - 10, y - 10)], fill=(200, 200, 210), outline=INK)
    if aan:
        for k in range(3):
            r = 30 + ((t * 90 + k * 30) % 90); d.arc((x + 70 - r, y - 30 - r, x + 70 + r, y - 30 + r), -40, 40, fill=(255, 255, 255), width=5)
    WACHT.plaats("luidspreker", (x - 10, y - 80, x + 70, y + 330), op="vloer"); STAAT.add("luidspreker")
def kaarsgloed(img, t):
    """donkere avond: alles donkerder, warme gloed van de kaarsen flakkert"""
    a = Image.new("RGBA", (W, H), (10, 10, 40, 110)); img.paste(a, (0, 0), a)
    for cx, cy in ((1210, 520), (1525, 420), (1655, 470), (1715, 600), (330, 420)):
        gloed(img, cx, cy, 170 + 25 * math.sin(t * 7 + cx), kl=(255, 170, 70), sterk=0.38)
def soep(img, x, y):
    d = ImageDraw.Draw(img); d.ellipse((x - 40, y - 14, x + 40, y + 14), fill=(250, 250, 245), outline=INK, width=3)
    d.ellipse((x - 32, y - 9, x + 32, y + 6), fill=(220, 120, 60)); STAAT.add("soep"); WACHT.plaats("soep", (x - 40, y - 14, x + 40, y + 14), op="beeld")
def robot(img, t, t0):
    d = ImageDraw.Draw(img); x = 300 + ((t - t0) * 160) % 1300; y = 960
    d.ellipse((x - 60, y - 34, x + 60, y), fill=(220, 225, 235), outline=INK, width=4); d.ellipse((x - 14, y - 30, x + 14, y - 20), fill=(90, 200, 255))
    WACHT.plaats("robot", (x - 60, y - 34, x + 60, y), op="vloer"); STAAT.add("robot")
def rietjes(img, naam, hand, kort=True):
    d = ImageDraw.Draw(img); x, y = hand
    for j, l in enumerate((90, 90, 34 if kort else 90)):
        d.rectangle((x - 18 + j * 14, y - l, x - 10 + j * 14, y), fill=(250, 250, 250), outline=INK)
        d.line((x - 14 + j * 14, y - l, x - 14 + j * 14, y), fill=(230, 60, 60), width=2)
    WACHT.plaats("rietjes", (x - 20, y - 90, x + 22, y), op="hand:" + naam, punt=hand, voor=True); FW.vast(naam, "rietjes", (x - 20, y - 90, x + 22, y), [hand]); STAAT.add("rietjes")
def tape(img, x, y):
    d = ImageDraw.Draw(img)
    for k in range(3): d.polygon([(x - 60, y - 20 + k * 22), (x + 60, y - 34 + k * 22), (x + 62, y - 22 + k * 22), (x - 58, y - 8 + k * 22)], fill=(190, 190, 200), outline=INK)
    WACHT.plaats("tape", (x - 60, y - 34, x + 62, y + 40), op="vloer"); STAAT.add("tape")
def verband(img, x, y, S):
    d = ImageDraw.Draw(img); d.rounded_rectangle((x - 30 * S, y - 40 * S, x - 2 * S, y - 4 * S), int(6 * S), fill=(250, 250, 250), outline=INK, width=2); STAAT.add("verband")
def doos(img, naam, hand, S):
    x, y = hand; w = 70 * S; d = ImageDraw.Draw(img); box = (x - w / 2, y - 50 * S, x + w / 2, y + 10 * S)
    d.rectangle(box, fill=(200, 160, 110), outline=INK, width=3); d.line((box[0], box[1] + 14 * S, box[2], box[1] + 14 * S), fill=INK, width=2)
    WACHT.plaats("doos", box, op="hand:" + naam, punt=hand, voor=True); FW.vast(naam, "doos", box, [hand]); STAAT.add("doos")

# ---------- per blok: figuren, koppen, salaris ----------
def K(t, s, x=960, y=110, m=70, kl="wit", eind=None): return (t, s, x, y, m, kl, eind)
for B in BLOK:
    k, a = B["key"], B["a"]; B["figs"], B["kop"], B["sal"] = [], [], []
    if k in KOPDAG: B["kop"].append(K(B["t"] + 0.1, KOPDAG[k], 250 if len(KOPDAG[k]) <= 8 else 480, 80, 62, "geel", B["t"] + 3.5))
    if k == "open":
        tz = Z[1][0]; ty = Z[6][0]
        B["figs"] = [F("chirurg", 420, pad=[(0, 160), (Z[2][1], 420)], houd_vast=True, geb=("hoek", -10, 40)),
                     F("zuster", 300, pad=[(tz - 0.6, -200), (tz + 0.4, 220)], zichtbaar=(tz - 0.6, Z[3][0] - 0.1), s=1.5),
                     F("you", 1500, pad=[(ty - 1.2, 2150), (ty - 0.1, 1500)], zichtbaar=(Z[5][0] - 0.2, 99999), s=1.5)]
        B["honden"] = 14
        B["kop"] += [K(kw(0, "Fourteen"), "14 DOGS", 1480, 300, 90, "geel", Z[1][0]), K(0.0, "EVERY JOB = SAME PAYCHECK", 960, 110, 66, "wit", Z[1][0]),
                     K(kw(3, "power"), "POWER GRID EXPERT", 1350, 260, 64, "wit", Z[4][0]), K(kw(3, "lifeguard"), "= NOW A LIFEGUARD", 1350, 360, 64, "geel", Z[4][0]),
                     K(kw(4, "Everybody"), "NEW RULE:", 1350, 240, 64, "wit", Z[5][0]), K(kw(4, "same"), "EVERYONE GETS THE SAME PAY", 1250, 340, 60, "geel", Z[5][0]),
                     K(kw(7, "Day", 0, 1), "DAY 1: PARTY", 1350, 130, 70, "groen"), K(kw(7, "thirty"), "DAY 30: ...?", 1350, 230, 70, "rood")]
        B["sal"] = [("chirurg", kw(5, "Five"), "$5,000"), ("zuster", kw(5, "Five"), "$5,000"), ("you", Z[6][0] - 0.2, "$5,000")]
    elif k == "keuken":
        B["figs"] = [F("dad", 760), F("mom", 1120), F("sis", 1420, s=1.5), F("you", 420, s=1.5)]
        B["sal"] = [("dad", kw(8, "raise", -0.2), "$5,000", 1, kw(8, "little", -0.2), "$4,800"), ("mom", kw(10, "Same"), "$5,000")]
        B["kop"] += [K(kw(10, "director"), "HOSPITAL DIRECTOR = $5,000", 960, 100, 60, "wit", Z[11][0]),
                     K(kw(12, "kid"), "ICE CREAM KID: BIG RAISE", 960, 95, 64, "geel"), K(kw(12, "jet"), "BUYS A JET SKI. DAY ONE.", 960, 180, 60, "wit")]
    elif k == "baas":
        B["figs"] = [F("boss", 1150, s=1.6), F("dad", 620)]
        B["sal"] = [("boss", kw(13, "fifty", -0.1), "$50,000", 0, None, None, kw(14, "Five", -0.1), "$5,000"), ("dad", Z[13][0] + 0.3, "$5,000")]
    elif k == "banen":
        B["figs"] = [F("kassa", 780, geb="vast" if False else None), F("you", 1520, zichtbaar=(Z[21][0] - 0.2, 99999))]
        for j in range(6): B["figs"].append(F(f"rij{j}", 70 + j * 78, s=1.05, y=860, zichtbaar=(kw(20, "four", -0.2), 99999)))
        B["kop"] += [K(kw(17, "why"), "WHY DO THE HARD ONE?", 960, 200, 70, "geel", Z[18][0]),
                     K(kw(18, "mattress"), "MATTRESS TESTER: $5,000", 1220, 180, 56, "wit", Z[19][0]),
                     K(kw(18, "cat"), "CAT CUDDLER: $5,000", 1220, 270, 56, "wit", Z[19][0]),
                     K(kw(20, "four"), "MATTRESS TESTER: 400 APPLY", 1250, 180, 56, "groen", Z[21][0]), K(kw(20, "zero"), "SEWER CLEANER: 0", 1250, 270, 56, "rood", Z[21][0]),
                     K(kw(21, "line"), "SELF-CHECKOUT: NOBODY TO FIX IT", 960, 200, 58, "wit")]
        B["sal"] = [("kassa", Z[17][0] + 0.3, "$5,000")]
    elif k == "afval":
        B["figs"] = [F("sis", 1250, s=1.5), F("buur", 1560, zichtbaar=(Z[27][0] - 0.3, 99999))]
        B["kop"] += [K(kw(24, "librarians"), "GARBAGE COLLECTORS = LIBRARIANS", 960, 200, 60, "wit", Z[25][0]),
                     K(kw(25, "taller"), "TALLER THAN YOUR CAR", 960, 200, 64, "rood")]
        B["zakken"] = (Z[23][0], kw(25, "taller"))
    elif k == "ziekenhuis":
        tl = kw(32, "strolls", -0.3)
        B["figs"] = [F("you", 520, s=1.5), F("mom", 330), F("zuster", 1560, y=980), F("oma", 980, s=1.4, zichtbaar=(kw(29, "one", -0.2), 99999)),
                     F("chirurg", 1300, s=0.62, y=760, pad=[(tl, 1190), (tl + 1.8, 1120)], zichtbaar=(tl, Z[33][0] + 1.5), gebt=[(tl + 1.8, 99999, "zwaai")])]
        B["kop"] += [K(kw(29, "ninety"), "AGE 91", 1150, 470, 56, "wit", Z[30][0]), K(kw(30, "eleven"), "WAIT: 11 HOURS", 960, 200, 70, "rood", Z[31][0]),
                     K(kw(33, "fifteen"), "SURGEON: ±15 YEARS OF TRAINING", 960, 190, 56, "wit"), K(kw(33, "dog"), "SAME PAY AS A DOG WALKER", 960, 280, 56, "geel")]
        B["hondjes_zh"] = tl - 0.8
    elif k == "sovjet":
        B["figs"] = [F("werker", 760, pad=[(kw(35, "leaving", 0.3), 760), (kw(35, "leaving", 3.5), 2150), (kw(36, "machines", -1.8), 2150), (kw(36, "machines", 0.2), 900)]),
                     F("werker2", 1080, pad=[(kw(35, "leaving", -0.4), 1080), (kw(35, "leaving", 2.2), 2200)])]
        B["kop"] += [K(kw(34, "Real"), "REAL COUNTRIES TRIED IT", 960, 200, 64, "wit", Z[35][0]),
                     K(kw(35, "1931"), "1931: EVEN STALIN SPOKE AGAINST IT", 960, 200, 60, "geel", Z[36][0]),
                     K(kw(35, "uravnilovka", -0.1), "\"URAVNILOVKA\" = WAGE-LEVELING", 960, 300, 56, "wit", Z[36][0]),
                     K(kw(36, "paying"), "HARD JOBS PAID MORE AGAIN", 960, 200, 64, "groen")]
        B["bron"] = (Z[35][0], "Source: Stalin's speech of June 1931 against wage-leveling (\"uravnilovka\")")
    elif k == "donker":
        B["figs"] = [F("dad", 520, y=1010), F("mom", 840, y=1010), F("sis", 1400, s=1.6, y=1010), F("you", 1630, s=1.5, y=1010)]
        B["kop"] += [K(kw(37, "power"), "POWER: OFF", 960, 200, 80, "rood", Z[38][0]), K(kw(39, "pole"), "POWER LINE WORKERS: QUIT", 960, 200, 60, "wit", Z[40][0]),
                     K(kw(40, "cold"), "COLD SOUP. EVERY NIGHT.", 960, 200, 64, "geel")]
        B["donker"] = kw(37, "power", 0.2); B["soep"] = Z[40][0]
    elif k == "medaille":
        B["figs"] = [F("burg", 960, s=1.45, y=1000)]
        B["medaille"] = (kw(44, "medals", -0.2), Z[46][1]); B["radio"] = (Z[45][0], Z[45][1] + 0.2); B["pizza"] = (kw(47, "pizza", -0.1), 99999)
        for j, xe in enumerate((180, 400, 620, 1300, 1520, 1740)):
            xs_ = xe - 1300 if xe < 960 else xe + 1300
            B["figs"].append(F(f"rij{j}", xe, s=1.5, y=1040, pad=[(kw(48, "line", -0.3), xs_), (kw(48, "line", 2.2), xe)], zichtbaar=(kw(48, "line", -0.3), 99999)))
        B["kop"] += [K(kw(43, "panics"), "THE GOVERNMENT PANICS", 960, 190, 64, "rood", Z[44][0]), K(kw(46, "rent"), "YOU CAN'T PAY RENT WITH A HANDSHAKE", 960, 190, 56, "wit", Z[47][0]),
                     K(kw(47, "Free"), "FREE PIZZA!", 1500, 240, 80, "geel", Z[48][0]), K(kw(48, "around"), "GARBAGE TRUCK JOBS: FULL", 960, 190, 60, "groen")]
    elif k == "pizza":
        tb = kw(52, "pay", -0.2)
        B["figs"] = [F("buur", 650, geb=("hoek", -10, 70), houd_vast=True, zichtbaar=(Z[50][0] - 0.2, 99999)), F("dad", 1250)]
        B["kop"] += [K(kw(49, "other"), "PAY IN OTHER STUFF", 960, 190, 64, "geel", Z[50][0]), K(kw(50, "ten"), "10 PIZZA VOUCHERS A DAY", 960, 190, 60, "wit", Z[51][0]),
                     K(kw(51, "Three"), "3 VOUCHERS = 1 LAWN MOWER", 960, 190, 56, "wit", Z[52][0]), K(kw(52, "secret"), "PIZZA = SECRET MONEY", 960, 190, 64, "geel", Z[53][0]),
                     K(kw(54, "four"), "HAIRCUT: 4 VOUCHERS", 960, 190, 60, "wit"), K(kw(54, "six"), "HAIRCUT: 6 VOUCHERS", 960, 190, 60, "geel"),
                     K(kw(54, "nine"), "HAIRCUT: 9 VOUCHERS", 960, 190, 60, "rood"), K(kw(54, "inflation"), "PIZZA INFLATION", 960, 300, 70, "rood")]
        B["vlieg"] = tb; B["zakken"] = (-1, -1)
    elif k == "kantoor":
        tl = kw(56, "three", -0.2); tr = kw(57, "quits", -0.2)
        B["figs"] = [F("dad", 760, houd_vast=True, gebt=[(kw(60, "straws", -0.2), 99999, "vast")]), F("boss", 1260, s=1.6, zichtbaar=(tr, 99999)),
                     F("collega", 1150, pad=[(tl + 0.3, 1150), (tl + 2.9, 2200)]), F("collega2", 1450, pad=[(tl, 1450), (tl + 2.0, 2250)])]
        B["kop"] += [K(kw(55, "Extra"), "EXTRA WORK = SAME MONEY", 960, 190, 62, "wit", Z[56][0]), K(tl, "3:00 PM", 960, 190, 80, "geel", kw(56, "oh", -0.1)),
                     K(kw(56, "oh", -0.1), "3:01 PM", 960, 190, 80, "geel", Z[57][0]), K(kw(57, "meetings"), "MORE STRESS = SAME MONEY", 960, 190, 60, "wit", Z[58][0]),
                     K(Z[58][0], "INTERN", 1260, 300, 56, "groen", Z[60][0]), K(kw(60, "loses"), "NEW BOSS: DAD", 960, 190, 70, "geel")]
        B["robot"] = kw(56, "robot", -0.4); B["riet"] = kw(60, "straws", -0.2)
    elif k == "kibboets":
        B["figs"] = [F("boer", 700, pad=[(Z[62][0], 600), (Z[62][0] + 3.0, 820)]), F("boerin", 1250)]
        B["sal"] = [("boer", kw(62, "farmer"), "SAME"), ("boerin", kw(62, "manager"), "SAME")]
        B["kop"] += [K(kw(62, "decades"), "SHARED EVERYTHING, FOR DECADES", 960, 190, 58, "wit", Z[63][0]),
                     K(kw(63, "nineties"), "1990s ON: MOST SWITCHED TO DIFFERENT PAY", 960, 190, 54, "geel")]
        B["bron"] = (Z[63][0], "Kibbutz movement: from the 1990s most kibbutzim moved to differential salaries")
    elif k == "gravity":
        tq = kw(65, "quit", -0.3)
        B["figs"] = [F("collega", 1230, pad=[(tq, 1230), (tq + 2.6, 2250)], houd_vast=True, gebt=[(tq, 99999, ("hoek", -10, 60))]), F("collega2", 690)]
        B["sal"] = [("collega", kw(64, "seventy", -0.1), "$70,000", 0, None, None, None, None, "MINIMUM"), ("collega2", kw(64, "seventy", -0.1), "$70,000", 0, None, None, None, None, "MINIMUM")]
        B["kop"] += [K(kw(64, "Gravity"), "GRAVITY PAYMENTS", 960, 190, 66, "wit", Z[65][0]), K(kw(65, "couple"), "2 EXPERIENCED EMPLOYEES QUIT", 960, 190, 58, "rood", Z[66][0]),
                     K(kw(66, "compared"), "PEOPLE COMPARE", 960, 190, 80, "geel")]
        B["doos"] = tq; B["bron"] = (Z[64][0], "Source: Gravity Payments announcement, April 2015; New York Times, July 2015")
    elif k == "wc":
        B["figs"] = [F("mom", 1200), F("dad", 1500), F("sis", 880, s=1.5), F("you", 640, s=1.5, zichtbaar=(Z[70][0] - 0.2, 99999))]
        B["kop"] += [K(kw(67, "toilet"), "BROKEN", 210, 500, 56, "rood", Z[70][0]), K(kw(69, "nine"), "PLUMBER: 9 MONTHS", 960, 190, 62, "wit", Z[70][0]),
                     K(kw(70, "six"), "6 HOURS LATER", 960, 190, 66, "geel", Z[71][0]), K(kw(70, "works"), "IT WORKS!", 210, 500, 56, "groen", Z[71][0]),
                     K(kw(71, "electrician"), "FAMILY ELECTRICIAN", 960, 190, 62, "geel")]
        B["tape"] = kw(70, "fix", -0.2)
    elif k == "ziek":
        B["figs"] = [F("chirurg", 760, houd_vast=True, geb=("hoek", -10, 40))]; B["vlieg_bon"] = None
        B["zakken"] = (-1, -1); B["ziek"] = Z[75][0]
        B["kop"] += [K(kw(74, "garbage"), "NO GARBAGE PICKUP", 960, 170, 54, "wit", Z[75][0]), K(kw(74, "power"), "NO POWER AFTER 8", 960, 250, 54, "wit", Z[75][0]),
                     K(kw(74, "tape"), "TOILET: TAPE", 960, 330, 54, "wit", Z[75][0]), K(kw(77, "vet"), "NO VET", 960, 190, 80, "rood")]
    elif k == "stemming":
        tv = kw(81, "hand", -0.2)
        B["figs"] = [F("burg", 870, s=1.45, y=1000, gebt=[(Z[78][0] - 0.1, Z[78][1] + 0.3, "vast")]), F("chirurg", 360, y=1030), F("buur", 600, y=1040),
                     F("sis", 1250, s=1.65, y=1040), F("dad", 1420, y=1030), F("mom", 1580, y=1040)]
        B["stembus"] = (Z[78][0] - 0.1, Z[78][1] + 0.3)
        for f_ in B["figs"][1:]: f_["gebt"] = [(tv, kw(81, "Including", 0, 3) + 2.5, "juich")]
        B["kop"] += [K(kw(79, "minimum"), "A MINIMUM FOR EVERYONE", 960, 170, 56, "groen", Z[80][0]), K(kw(79, "hard"), "+ MORE PAY FOR HARD JOBS", 960, 260, 56, "geel", Z[80][0]),
                     K(kw(82, "garbage"), "TRASH: GONE", 960, 170, 56, "groen"), K(kw(82, "lights"), "LIGHTS: ON", 960, 250, 56, "groen"),
                     K(kw(82, "retire"), "DOCTOR (91): RETIRED", 960, 330, 56, "groen")]
        B["sal"] = [("chirurg", kw(82, "One", -0.1), "MORE"), ("buur", kw(82, "One", -0.1), "MORE")]
    elif k == "slot":
        B["figs"] = [F("chirurg", 520, s=1.5, zichtbaar=(-1, Z[84][0] - 0.1)), F("dad", 1120), F("mom", 1380), F("you", 1610, s=1.45),
                     F("sis", 900, s=1.5, pad=[(kw(85, "walks", -0.3), 900), (kw(85, "walks", 2.0), 480)], zichtbaar=(Z[84][0], 99999))]
        B["kop"] += [K(kw(84, "signal"), "PAY = A SIGNAL", 960, 190, 80, "geel", Z[85][0]), K(kw(85, "easy"), "EVERYONE -> THE EASY JOBS", 960, 190, 60, "wit", Z[86][0]),
                     K(kw(89, "genius", -0.1), "GENIUS OR DISASTER?", 960, 170, 90, "geel"), K(kw(89, "which", -0.1), "WHAT JOB WOULD YOU PICK?", 960, 290, 64, "wit")]
        B["eenhond"] = True

ZIE = {"fourteen dogs": ["hond"], "jet ski": ["tekst:JET SKI"], "fifty thousand": ["tekst:$50,000"], "four hundred people": ["tekst:400"],
       "taller than your car": ["zakken"], "eleven hours": ["tekst:11 HOURS"], "1931": ["tekst:1931"], "candlelight": ["soep"], "medals": ["medaille"],
       "pizza voucher": ["pizzabon"], "free pizza": ["pizza"], "seventy thousand": ["tekst:$70,000"], "cleaning robot": ["robot"], "straws": ["rietjes"],
       "tape": ["tape", "tekst:TAPE"], "dogs get sick": ["hond"], "one dog": ["hond"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
MW = Momentwachter(SW, {"walk dogs": ["hond", "chirurg"], "we have a patient on the table": ["zuster"], "floats right above your head": ["salaris-chirurg"],
                        "he just got a raise": ["salaris-dad"], "he used to make fifty thousand dollars a month": ["tekst:$50,000"],
                        "four hundred people": ["tekst:MATTRESS TESTER: 400 APPLY"], "taller than your car": ["zakken"],
                        "he strolls right past the hospital and waves": ["chirurg"], "the power goes out": ["tekst:POWER: OFF"],
                        "shiny gold medals": ["medaille"], "free pizza": ["pizza"], "want a pizza voucher": ["pizzabon-buur"],
                        "the cleaning robot": ["robot"], "they draw straws": ["rietjes"], "fix it yourself": ["tape"], "almost every hand goes up": ["buur:juich", "dad:juich"],
                        "he keeps one dog": ["hond"], "genius idea or a disaster": ["tekst:GENIUS OR DISASTER?"]})

# ---------- camera: langzaam inzoomen per zin + zacht deinen (beweging) ----------
CAMTRACK = []
def _maak_track():
    vorige, t_shot = None, 0.0
    for i in range(int((EIND + 1) * FPS)):
        t = i / FPS; nu = nu_i(t); B = next(b for b in reversed(BLOK) if b["t"] <= t); k = (B["key"], nu)
        if k != vorige: t_shot = t
        vorige = k; zm = 1.06 + min(0.05, (t - t_shot) * 0.03)  # 4 dec: poort vond beweging 1,3 -> basiszoom 1,06 zodat het deinen ruimte heeft
        CAMTRACK.append((W / 2 + math.sin(t * 1.3) * 50, H / 2 + math.sin(t * 1.0) * 20, zm))
_maak_track()
def crop_bij(t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); return (x0, y0, x0 + bw, y0 + bh)

# ---------- frame ----------
TEKST_AAN = True
def frame(t):
    B = next(b for b in reversed(BLOK) if b["t"] <= t); k = B["key"]; nu = nu_i(t)
    img = bg(B["bg"]).copy(); WACHT.begin("l-" + B["bg"], t); GEZ.clear(); GEB.clear(); SCHERM.clear(); LOOPT.clear(); STAAT.clear(); FW.begin(t)
    figs = [dict(p) for p in B["figs"]]
    if k == "donker" and t >= B["donker"]: kaarsgloed(img, t)
    if B.get("zakken") is not None:
        z0, z1 = B["zakken"]
        h_ = 360 if z0 < 0 else 60 + 300 * min(1, max(0, (t - z0) / max(0.5, z1 - z0)))
        zakken(img, 60, 640, 1000, h_, t)
    if k == "medaille":
        r0, r1 = B["radio"]; luidspreker(img, 260, 520, t, r0 <= t < r1)
    koppen = teken_figuren(img, figs, t, nu)
    def kp(n): return koppen.get(n)
    if k == "open":
        c = kp("chirurg")
        if c: honden(img, rhand("chirurg", c[3], c[4], c[5], ("hoek", -10, 40)), c[3] + 20, c[4], B["honden"], t, sch=1.9)
    if k == "ziekenhuis":
        c = kp("chirurg")
        if c: honden(img, rhand("chirurg", c[3], c[4], c[5], GEB.get("chirurg") if isinstance(GEB.get("chirurg"), tuple) else ("hoek", -10, 40)) if GEB.get("chirurg") != "rennen" else None,
                     c[3] + 10, c[4], 14, t, sch=0.55, kwispel=t >= B["hondjes_zh"] + 2.6)
        y_ = kp("you")
        if y_: verband(img, y_[3] - 8 * y_[2], y_[4], y_[2])
    if k == "ziek":
        c = kp("chirurg")
        if c: honden(img, rhand("chirurg", c[3], c[4], c[5], ("hoek", -10, 40)), c[3] + 20, c[4], 14, t, sch=1.6, ligt=t >= B["ziek"])
    if k == "slot":
        c = kp("chirurg")
        if c: hond(img, c[3] + 150, c[4], t, 2, 1.5, kwispel=True)
    if k == "donker" and t >= B["soep"]:
        for x_ in (1090, 1220): soep(img, x_, 712)  # 4 dec: op tafel, niet op de vloer
    if k == "medaille":
        m0, m1 = B["medaille"]
        if m0 <= t < m1: medaille(img, 1450, 420, t)
        if t >= B["pizza"][0]: pizza(img, 1500, 470, t)
    if k == "pizza" and kp("buur"):
        b_ = kp("buur"); bonnen_hand(img, "buur", rhand("buur", b_[3], b_[4], b_[5], ("hoek", -10, 70)), 3, b_[2] * 0.7)
        if t >= B["vlieg"] and kp("dad"):
            f = ((t - B["vlieg"]) * 0.7) % 1.0; d_ = kp("dad"); x = b_[3] + (d_[3] - b_[3]) * f; y = b_[4] - 260 - 120 * math.sin(math.pi * f)
            bx = bon(img, x, y, 1.1, hoek=f * 360); WACHT.plaats("pizzabon-vlieg", bx, op="beeld"); STAAT.add("pizzabon")
    if k == "kantoor":
        if t >= B["robot"]: robot(img, t, B["robot"])
        if B["riet"] <= t and kp("dad"): d_ = kp("dad"); GEB["dad"] = GEB.get("dad"); rietjes(img, "dad", rhand("dad", d_[3], d_[4], d_[5], "vast"))
    if k == "gravity" and kp("collega") and t >= B["doos"]:
        c = kp("collega"); doos(img, "collega", rhand("collega", c[3], c[4], c[5], ("hoek", -10, 60)), c[2])
    if k == "wc" and t >= B["tape"]: tape(img, 170, 790)
    if k == "stemming" and B["stembus"][0] <= t < B["stembus"][1] and kp("burg"):
        b_ = kp("burg"); h_ = rhand("burg", b_[3], b_[4], b_[5], "vast"); doos(img, "burg", h_, b_[2]); WACHT.plaats("stembus", (h_[0] - 40, h_[1] - 60, h_[0] + 40, h_[1] + 10), op="hand:burg", punt=h_)
    for li in (69, 86):                                        # "twelve pizza vouchers" / "I'd keep the pizza vouchers": bonnen zweven bij papa
        if Z[li][0] - 0.1 <= t <= Z[li][1] + 0.3 and kp("dad"):
            d_ = kp("dad"); bx = bon(img, d_[0] + 150, d_[1] + 20 + math.sin(t * 3) * 8, 1.3, hoek=math.sin(t * 2) * 12); WACHT.plaats("pizzabon", bx, op="beeld"); STAAT.add("pizzabon")
    for item in B["sal"]:
        n = item[0]
        if not kp(n): continue
        t0, w0 = item[1], item[2]; pijl = item[3] if len(item) > 3 else 0
        if len(item) > 5 and item[4] is not None and t < t0: t0, w0, pijl = item[4], item[5], 0
        if len(item) > 7 and item[6] is not None and t >= item[6]: w0, pijl = item[7], -1
        kop_ = item[8] if len(item) > 8 else "SALARY"
        if t >= t0 and n not in LOOPT:
            c = kp(n); kl = (225, 60, 60) if pijl < 0 else (60, 170, 90)
            salaris(img, n, c[0], c[1], w0, t, t0, kl=kl, pijl=pijl, kop_=kop_, sch=max(0.65, min(0.95, c[2] * 0.5)))
    voor_camera = img
    CROP[0] = crop_bij(t); x0, y0, x1, y1 = CROP[0]; zm = W / (x1 - x0)
    FW.einde(voor_camera, CROP[0], bg(B["bg"]))
    img = img.crop((int(x0), int(y0), int(x1), int(y1))).resize((W, H), Image.BICUBIC)
    GEZICHTEN[:] = [(k_, ((v[0] - x0) * zm, (v[1] - y0) * zm, 62 * v[2] * zm)) for k_, v in GEZ.items()]
    for nm, (b0, b1, b2, b3) in WACHT.dit_frame:
        if nm.startswith("salaris-") and (b0 < x0 - 2 or b2 > x1 + 2 or b1 < y0 - 2): LAYOUT.add(f"{t:.1f} s: ballon {nm} valt (deels) buiten beeld")
    if TEKST_AAN:
        for st, s, x, y, m, kl, eind_ in B["kop"]:
            later = [q[0] for q in B["kop"] if (q[2], q[3]) == (x, y) and q[0] > st]
            if eind_ is not None and t >= eind_: continue
            if t >= st and not (later and t >= min(later)): kop(img, s, x, y, m, KL[kl], ps.pop((t - st) / 0.3) if st >= 0 else 1.0)
        if B.get("bron") is not None and t >= B["bron"][0]:
            d2 = ImageDraw.Draw(img); s_ = B["bron"][1]; d2.text((30, 930), s_, font=font(FS, 26), fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0)); SCHERM.append(s_)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    WACHT.einde({n_: v for n_, v in GEZ.items()})
    TW.zie(t, nu, voorwerpen=WACHT.dit_frame, teksten=list(SCHERM), koppen={k_: (v[0], v[1]) for k_, v in GEZ.items()},
           gebaren={n_: ("rennen" if n_ in LOOPT else g_) for n_, g_ in GEB.items()}, crop=CROP[0])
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
    ting = _fade(_drukste(_laad("ting"), 0.5)); kassa = _fade(_drukste(_laad("kassa"), 0.7)); papier = _fade(_drukste(_laad("papier-ritsel"), 0.5))
    stroom = _fade(_drukste(_laad("stroom-uit"), 1.0)); stappen = _fade(_drukste(_laad("stappen"), 1.2)); lucifer = _fade(_drukste(_laad("lucifer"), 0.8))
    for n, it in (("chirurg", "salaris-chirurg"),): zet_(kw(5, "Five"), "ting", ting, 0.35, it)
    zet_(kw(8, "raise", -0.2), "kassa", kassa, 0.4, "salaris-dad"); zet_(kw(14, "Five", -0.1), "kassa", kassa, 0.4, "salaris-boss")
    zet_(KB["donker"]["donker"], "stroom-uit", stroom, 0.5, "soep" if False else "dad"); zet_(KB["donker"]["donker"] + 1.2, "lucifer", lucifer, 0.35, "dad")
    zet_(kw(51, "Psst", 0.2), "papier", papier, 0.4, "pizzabon"); zet_(kw(56, "three", 0), "stappen", stappen, 0.4, "collega")
    zet_(KB["gravity"]["doos"] + 0.3, "stappen", stappen, 0.35, "collega")
    zet_(kw(81, "hand", -0.1), "ting", ting, 0.4, "buur"); zet_(kw(82, "lights"), "ting", ting, 0.35, "burg")
    uit /= max(1, np.abs(uit).max() / 0.9); sf.write(HIER / "sfx.wav", uit, GSR)
def geluidcheck():
    fout = []
    for t, n, zie in GELUIDEN:
        frame(t + 0.15); gezien = {x[0] for x in WACHT.dit_frame} | set(GEZ) | STAAT
        if zie not in gezien: fout.append(f"{t:.1f} s: geluid '{n}' maar '{zie}' is niet in beeld")
    return fout

def langregels():
    """lange-video-regels (Studio 30 nov, Vaste lessen 3/4/7/10): begin met het gekste gevolg (geen ochtendritueel), eindvraag in beeld en stem"""
    fout = []; z0 = Z[0][2].lower()
    if any(w in z0 for w in ("wake up", "7 a.m.", "it's monday morning", "alarm")): fout.append("BEGIN: opening is een ochtendritueel (les 3)")
    if "?" not in Z[-1][2]: fout.append("SLOT: laatste zin heeft geen keuzevraag (les 7)")
    if not any("?" in q[1] for q in KB["slot"]["kop"]): fout.append("SLOT: geen vraag in beeld (les 7)")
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
    k = 4; rij = math.ceil(len(tegels) / k); pl = Image.new("RGB", (480 * k, 270 * rij))
    for i, im in enumerate(tegels): pl.paste(im, (480 * (i % k), 270 * (i // k)))
    pl.save(HIER / "momenten.jpg", quality=85); print("momenten.jpg:", len(tegels), "beelden")

if __name__ == "__main__":
    if "--tekst" in sys.argv:
        for i in range(int(EIND * 3)): frame(i / 3)
        print("TEKSTWACHTER:", TW.schrijf(HIER / "TEKSTWACHTER.md"), "fouten"); print("MOMENTWACHTER:", MW.schrijf(HIER / "MOMENTWACHTER.md"), "fouten")
        print("FIGUURWACHTER:", FW.schrijf(HIER / "FIGUURWACHTER.md"), "fouten"); print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten")
        print("LAYOUT:", sorted(LAYOUT) or "alles past"); sys.exit()
    if "--plaat" in sys.argv:
        ims = [frame(min(EIND - 0.3, z[0] + 0.75 * (z[1] - z[0]))).resize((400, 225)) for z in Z]
        for v in range(0, len(ims), 24):
            pl = Image.new("RGB", (400 * 6, 225 * 4))
            for i, im in enumerate(ims[v:v + 24]): pl.paste(im, (400 * (i % 6), 225 * (i // 6)))
            pl.save(HIER / f"plaat-{v // 24}.jpg", quality=80)
        print("platen", (len(ims) + 23) // 24); print("LAYOUT:", sorted(LAYOUT) or "alles past"); sys.exit()
    if "--luid" in sys.argv: luidheid_herstel(HIER / f"{NAAM_MP4}.mp4"); sys.exit()
    if "--momenten" in sys.argv: momenten(HIER / f"{NAAM_MP4}.mp4"); sys.exit()
    if "--deel" in sys.argv:
        # 4 dec: alleen genoemde scenes opnieuw tekenen en over het bestaande beeld leggen (geluid blijft gelijk)
        keys = sys.argv[sys.argv.index("--deel") + 1].split(","); delen = []
        for k_ in keys:
            Bk = KB[k_]; a_ = Bk["t"]; b_ = Bk["eind"]; delen.append((a_, b_))
        oud = HIER / f"{NAAM_MP4}.mp4"; bron = HIER / f"{NAAM_MP4}-oud.mp4"; oud.replace(bron); ins = []; flt = "[0:v]"; inp = ["-i", str(bron)]
        for j, (a_, b_) in enumerate(delen):
            f0, f1 = int(round(a_ * FPS)), int(round(b_ * FPS)); stuk = HIER / f"deel{j}.mp4"
            q = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                  "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(stuk)], stdin=subprocess.PIPE)
            for i in range(f0, f1): q.stdin.write(frame(i / FPS).tobytes())
            q.stdin.close(); q.wait(); print("deel", k_ if False else keys[j], f"{a_:.1f}-{b_:.1f} s", flush=True)
            inp += ["-itsoffset", f"{f0 / FPS:.4f}", "-i", str(stuk)]
            flt += f"[{j + 1}:v]overlay=eof_action=pass:enable='between(t,{f0 / FPS:.4f},{(f1 - 0.5) / FPS:.4f})'" + ("[o%d];[o%d]" % (j, j) if j < len(delen) - 1 else "[v]")
        subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", flt, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", str(oud)], check=True)
        print("FIGUURWACHTER:", FW.schrijf(HIER / "FIGUURWACHTER.md"), "fouten (alleen nieuwe delen)")
        print("SCENEWACHTER:", WACHT.schrijf(HIER / "SCENEWACHTER.md"), "fouten (alleen nieuwe delen)")
        print("TEKSTWACHTER:", TW.schrijf(HIER / "TEKSTWACHTER.md"), "fouten"); print("MOMENTWACHTER:", MW.schrijf(HIER / "MOMENTWACHTER.md"), "fouten")
        print("LAYOUT:", sorted(LAYOUT) or "alles past")
        blad(oud, Z, HIER / "TEKSTCONTROLE.jpg", breed=400, hoog=225); momenten(oud)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(oud), "-vf", "scale=1280:720", "-c:v", "libx264", "-b:v", "1600k",
                        "-c:a", "aac", "-b:a", "128k", str(HIER / f"{NAAM_MP4}-720.mp4")])
        print("KLAAR deel"); sys.exit()
    tot = EIND; naam = f"{NAAM_MP4}.mp4"
    if "--proef" in sys.argv: tot = min(EIND, float(sys.argv[sys.argv.index("--proef") + 1])); naam = "proef.mp4"
    lr = langregels(); print("SHORTREGELS:", "alles goed (lange-video-regels: begin = gekste gevolg, eindvraag in beeld en stem)" if not lr else lr)
    geluid(); gf = geluidcheck(); print("GELUIDCHECK:", gf or "elk geluid hoort bij iets in beeld")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", str(HIER / "stem.wav"), "-i", str(HIER / "sfx.wav"), "-filter_complex",
                          "[1:a]apad[v];[2:a]volume=0.45[k];[v][k]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                          "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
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
    print("KLAAR", naam, round(tot, 1), "s")
