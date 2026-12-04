"""What If Everyone Had a Lie Detector?-short (4 dec 2026, market-doodle-automaat-2), staand 1080x1920.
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

TITEL = "What If Everyone Had a Lie Detector? 🤥"
NAAM_MP4 = "short-leugen"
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
LIJF = {"YOU": "you", "DAD": "dad", "SIS": "sis", "BOSS": "boss", "MOM": "mom"}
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
I_OPEN, I_BED, I_SALON, I_WOW, I_GROUND = zi("You tell"), zi("I mean"), zi("At the salon"), zi("Wow"), zi("You're grounded")
I_DIN, I_TREAT, I_HEAD, I_TV, I_NOQ = zi("At dinner"), zi("My treat"), zi("Dad, your"), zi("Then a politician"), zi("No more")
I_PARK, I_BEST, I_SLOT = zi("In the park"), zi("It's the best"), zi("Truth")
def Zs(i): return Z[i][0] - 0.1
T_LIE1 = kw(I_OPEN, "flashes", -0.1); T_BILL = kw(I_DIN, "grabs", -0.1); T_TREAT = kw(I_TREAT, "treat", -0.15)
T_HAIR = kw(I_SALON, "shows", -0.1); T_WOW = Z[I_WOW][0]; T_GROUND = Z[I_GROUND][0]
T_LIVE = kw(I_TV, "live", -0.1); T_BOOM = kw(I_TV, "explodes", -0.05); T_DRAW = kw(I_PARK, "shows", -0.1); T_BEST = kw(I_BEST, "best", -0.15)
T_VRAAG = kw(I_SLOT, "Truth", -0.1); T_AGAIN = kw(I_SLOT, "tell", -0.3)
SC = [dict(t=0, naam="slaapkamer"), dict(t=Zs(I_SALON), naam="kapsalon"), dict(t=Zs(I_DIN), naam="chique"), dict(t=Zs(I_TV), naam="tvstudio"),
      dict(t=Zs(I_PARK), naam="picknick"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"slaapkamer": "slaapkamer", "kapsalon": "kapsalon", "chique": "chique", "tvstudio": "tvstudio", "picknick": "picknick", "slot": "slaapkamer"}
PLAATS = {"kapsalon": "SALON", "chique": "DINNER", "tvstudio": "LIVE TV", "picknick": "PARK"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BOOS = ("You're grounded",)
BLIJ = ("Wow", "My treat", "It's the best")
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
    """wie betrapt wordt of iets geks ziet, kijkt verbaasd"""
    return ((naam == "dad" and T_TREAT + 0.4 <= t < Z[I_HEAD][1] + 0.3) or (naam == "boss" and T_BOOM <= t < Z[I_NOQ][0])
            or (naam == "you" and Z[I_BED][0] <= t < Z[I_BED][1]))
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- voorwerpen ----------
STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
ROOD, GROEN, GRIJS = (225, 45, 45), (50, 175, 85), (150, 150, 160)
def meter(img, naam, hx, top, stand, t, t0, sch=1.0, dx=0, schud=0.0):
    """leugendetector boven iemands hoofd: kopje LIE DETECTOR + groot woord (LIE knippert rood, TRUTH groen, ... grijs); deint altijd zacht"""
    p = ps.ease((t - t0) / 0.25) * ps.pop((t - t0 - 0.25) / 0.35)
    if p <= 0.2: return
    d = ImageDraw.Draw(img); bob = math.sin((t - t0) * 3.2) * 10 * sch
    if stand == "LIE": aan = int((t - t0) * 5) % 2 == 0; vul, tk, waarde = (ROOD if aan else (150, 20, 25)), (255, 255, 255), "LIE"
    elif stand == "TRUTH": vul, tk, waarde = GROEN, (255, 255, 255), "TRUTH"
    else: vul, tk, waarde = (235, 235, 240), (120, 120, 130), "· " * (1 + int((t - t0) * 3) % 3)
    kop_ = "LIE DETECTOR"
    fb = font(FB, max(8, int(74 * sch * p))); fs = font(FB, max(8, int(26 * sch * p)))
    bw = max(d.textlength("TRUTH", font=fb) + 70 * sch * p, d.textlength(kop_, font=fs) + 50 * sch * p); bh = 150 * sch * p
    sx = math.sin(t * 55) * 9 * schud * sch
    cx, cy = min(max(hx + dx + sx, bw / 2 + 15), W - bw / 2 - 15), top - 150 * sch + bob
    k0, k1, k2, k3 = crop_bij(NU_T[0])
    cx = min(max(cx, k0 + bw / 2 + 12), k2 - bw / 2 - 12); cy = max(cy, k1 + bh / 2 + 12)
    box = (cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2)
    WACHT.plaats("meter-" + naam, box, op="beeld"); STAAT.add("meter-" + naam); SCHERM.append(kop_)
    if stand in ("LIE", "TRUTH"): SCHERM.append(waarde)
    if stand == "LIE": gloed(img, cx, cy, bw * 0.8, kl=(255, 60, 60), sterk=0.45 if int((t - t0) * 5) % 2 == 0 else 0.15)
    if stand == "TRUTH": gloed(img, cx, cy, bw * 0.8, kl=(90, 230, 120), sterk=0.4)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((box[0] + 6, box[1] + 9, box[2] + 6, box[3] + 9), int(26 * sch), fill=(0, 0, 0))
    d.rounded_rectangle(box, int(26 * sch * p), fill=vul, outline=INK, width=max(3, int(6 * sch)))
    d.rounded_rectangle((box[0] + 6 * sch, box[1] + 6 * sch, box[2] - 6 * sch, box[1] + 42 * sch * p), int(20 * sch), fill=(40, 40, 55))
    d.text((cx, box[1] + 24 * sch * p), kop_, font=fs, fill=(255, 255, 255), anchor="mm")
    d.text((cx, box[1] + 98 * sch * p), waarde.strip(), font=fb, fill=tk, anchor="mm", stroke_width=max(2, int(3 * sch)), stroke_fill=INK if stand else tk)
    tx = min(max(hx, box[0] + 40 * sch), box[2] - 40 * sch)
    tip = [(tx - 18 * sch, box[3] - 2), (tx + 18 * sch, box[3] - 2), (tx, box[3] + 26 * sch)]
    d.polygon(tip, fill=vul); d.line([tip[0], tip[2], tip[1]], fill=INK, width=max(3, int(5 * sch)))
def boem(img, cx, cy, t, t0, S):
    """de detector ontploft: gele/oranje ster, BOOM!, rondvliegende stukjes; daarna rookwolkjes"""
    d = ImageDraw.Draw(img); f = (t - t0)
    if f < 1.1:
        r = (60 + 120 * ps.ease(f / 0.3)) * S * 0.5
        for kl, rr in (((255, 140, 30), 1.0), ((255, 220, 60), 0.68)):
            pts = [(cx + math.cos(a / 36 * math.pi * 2) * r * rr * (1 if a % 2 else 0.55), cy + math.sin(a / 36 * math.pi * 2) * r * rr * (1 if a % 2 else 0.55)) for a in range(36)]
            d.polygon(pts, fill=kl, outline=INK)
        for k in range(8):
            a = k / 8 * math.pi * 2 + 0.3; rr = r * (0.9 + f * 1.6)
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr + 300 * f * f
            d.rectangle((x - 16 * S * 0.4, y - 10 * S * 0.4, x + 16 * S * 0.4, y + 10 * S * 0.4), fill=ROOD if k % 2 else (40, 40, 55), outline=INK)
        box = (cx - r, cy - r, cx + r, cy + r); WACHT.plaats("boem", box, op="beeld"); STAAT.add("boem")
        fb = font(FB, max(8, int(110 * min(1, f / 0.2) * S * 0.45)))
        d.text((cx, cy), "BOOM!", font=fb, fill=(200, 30, 30), anchor="mm", stroke_width=6, stroke_fill=(255, 255, 255)); SCHERM.append("BOOM!")
    else:
        for k in range(3):
            g = (f - 1.1 + k * 0.4) % 1.6; x = cx + (k - 1) * 70 * S * 0.4 + math.sin(g * 3 + k) * 12; y = cy + 60 - g * 160
            rr = (30 + g * 35) * S * 0.4
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(170, 170, 175), outline=(110, 110, 115), width=3)
        STAAT.add("rook")
def telefoon(img, naam, hx, hy, S):
    w, h = 26 * S, 46 * S; box = (hx - w / 2, hy - h * 0.75, hx + w / 2, hy + h * 0.25)
    WACHT.plaats("telefoon", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "telefoon", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(6 * S), fill=(40, 40, 50), outline=INK, width=max(2, int(2 * S)))
    d.rounded_rectangle((box[0] + 3 * S, box[1] + 4 * S, box[2] - 3 * S, box[3] - 6 * S), int(4 * S), fill=(120, 200, 255)); STAAT.add("telefoon-" + naam)
def rekening(img, naam, hx, hy, S):
    w, h = 40 * S, 56 * S; box = (hx - w / 2, hy - h * 0.85, hx + w / 2, hy + h * 0.15)
    WACHT.plaats("rekening", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "rekening", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rectangle((box[0], box[1], box[2], box[3]), fill=(40, 30, 30), outline=INK, width=max(2, int(2 * S)))   # leren mapje
    d.rectangle((box[0] + 5 * S, box[1] + 5 * S, box[2] - 5 * S, box[1] + 30 * S), fill=(250, 250, 240))
    for k in range(3): d.line((box[0] + 9 * S, box[1] + (11 + 7 * k) * S, box[2] - 9 * S, box[1] + (11 + 7 * k) * S), fill=(120, 120, 120), width=max(1, int(2 * S)))
    STAAT.add("rekening")
def tekening(img, naam, hx, hy, S):
    """vel papier met een kindertekening (zon + poppetje met hartje), naar de kijker gedraaid"""
    w, h = 80 * S, 62 * S; box = (hx - w / 2, hy - h * 0.9, hx + w / 2, hy + h * 0.1)
    WACHT.plaats("tekening", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "tekening", box, [(hx, hy)])
    d = ImageDraw.Draw(img); lw = max(2, int(2 * S)); d.rectangle(box, fill=(255, 255, 250), outline=INK, width=lw)
    x0, y0 = box[0], box[1]
    d.ellipse((x0 + 8 * S, y0 + 6 * S, x0 + 22 * S, y0 + 20 * S), fill=(255, 210, 40))
    mx = x0 + w * 0.6; d.ellipse((mx - 7 * S, y0 + 14 * S, mx + 7 * S, y0 + 28 * S), outline=(40, 90, 220), width=lw)
    d.line((mx, y0 + 28 * S, mx, y0 + 44 * S), fill=(40, 90, 220), width=lw); d.line((mx - 10 * S, y0 + 34 * S, mx + 10 * S, y0 + 34 * S), fill=(40, 90, 220), width=lw)
    d.line((mx, y0 + 44 * S, mx - 8 * S, y0 + 55 * S), fill=(40, 90, 220), width=lw); d.line((mx, y0 + 44 * S, mx + 8 * S, y0 + 55 * S), fill=(40, 90, 220), width=lw)
    d.line((x0 + 4 * S, box[3] - 5 * S, box[2] - 4 * S, box[3] - 5 * S), fill=(60, 170, 70), width=lw * 2)
    STAAT.add("tekening")
def podium(img, x, y, S):
    w, h = 150 * S * 0.45 * 2, 120 * S * 0.45 * 2; box = (x - w / 2, y - h, x + w / 2, y + 8)
    WACHT.vlak("podium", [box[0], box[2], y - 10, y + 10], staat_op="vloer", voet=(box[0], box[2], y + 8))
    WACHT.plaats("podium", box, op="vloer")
    d = ImageDraw.Draw(img); d.polygon([(box[0] + 12, box[1]), (box[2] - 12, box[1]), (box[2], box[3]), (box[0], box[3])], fill=(150, 90, 50), outline=INK)
    d.rectangle((box[0] - 6, box[1] - 12, box[2] + 6, box[1] + 6), fill=(110, 65, 35), outline=INK, width=4)
    d.ellipse((x - 20, box[1] + h * 0.3, x + 20, box[1] + h * 0.3 + 40), fill=(240, 200, 80), outline=INK, width=3)
    STAAT.add("podium")
def glans(img, cx, cy, t, S):
    d = ImageDraw.Draw(img)
    for k in range(4):
        a = t * 2 + k * 1.57; x, y = cx + math.cos(a) * 110 * S * 0.45, cy + math.sin(a) * 40 * S * 0.45 - 20; r = (14 + 6 * math.sin(t * 9 + k)) * S * 0.4
        d.polygon([(x, y - r * 2), (x + r * 0.5, y - r * 0.5), (x + r * 2, y), (x + r * 0.5, y + r * 0.5), (x, y + r * 2), (x - r * 0.5, y + r * 0.5), (x - r * 2, y), (x - r * 0.5, y - r * 0.5)], fill=(255, 235, 120), outline=INK)
    STAAT.add("glans")
def hartjes(img, cx, cy, t, t0, S):
    d = ImageDraw.Draw(img)
    for k in range(3):
        g = ((t - t0) * 0.8 + k * 0.33) % 1.0; x = cx + (k - 1) * 90 * S * 0.4; y = cy - g * 200; r = 16 * S * 0.4
        d.ellipse((x - r, y - r, x, y), fill=(240, 70, 110)); d.ellipse((x, y - r, x + r, y), fill=(240, 70, 110)); d.polygon([(x - r, y - r / 2), (x + r, y - r / 2), (x, y + r)], fill=(240, 70, 110))
    STAAT.add("hartjes")

# ---------- scènes: wie staat waar ----------
def figuren(n, t):
    nu = nu_i(t)
    if n == "slaapkamer":
        yg = "schouders" if nu == I_BED else "telefoon"
        x = 560 + 30 * math.sin(t * 1.3)                                                        # ijsbeert zacht heen en weer
        return [("you", x, 1470, schaal("slaapkamer", "you", 1470, 0.9), yg, 0.2, None)]
    if n == "slot":
        yg = "telefoon" if t >= T_AGAIN else "armen-open"
        return [("you", 540, 1470, schaal("slaapkamer", "you", 1470, 0.9), yg, 0.1, None)]
    if n == "kapsalon":
        mg = "wijslinks" if nu == I_GROUND or t >= Z[I_GROUND][0] else "armen-open" if t >= T_HAIR else None
        yg = "duim" if nu == I_WOW else "schrik" if t >= Z[I_GROUND][0] else None
        t0 = SC[1]["t"]; mx = 800 - 70 * ps.ease((t - t0) / 1.0)                                # mama draait binnen naar voren
        return [("mom", mx, 1500, schaal("kapsalon", "mom", 1500, 0.85), mg, -0.6, None),
                ("you", 300, 1480, schaal("kapsalon", "you", 1480, 0.85), yg, 0.5, None)]
    if n == "chique":
        dg = ("hoek", -16, 130) if T_BILL <= t < Z[I_TREAT][1] + 0.2 else "facepalm" if t >= Z[I_HEAD][0] + 0.6 else ("hoek", -16, 60)
        sg = "wijs" if nu == I_HEAD else None
        return [("sis", 320, 1520, schaal("chique", "sis", 1520, 0.85), sg, 0.5, None),
                ("dad", 730, 1500, schaal("chique", "dad", 1500, 0.85), dg, -0.5, None)]
    if n == "tvstudio":
        bg_ = "nee" if nu == I_NOQ else "schrik" if t >= T_BOOM else "praat"
        return [("boss", 540, 1430, schaal("tvstudio", "boss", 1430, 0.85), bg_, 0.0, None)]
    if n == "picknick":
        sg = ("hoek", -16, 92) if t >= T_DRAW else ("hoek", -16, 50)
        if t >= Z[I_BEST][1]: sg = "juich"
        yg = "knik" if t >= T_BEST else None                                    # 4 dec eigen controle: "klap" leek gekruiste armen (afwerend) bij een lief, eerlijk antwoord
        t0 = SC[4]["t"]; sx = 120 + 120 * ps.ease((t - t0) / 1.2)                               # zusje rent van links naar je toe (tekening in haar rechterhand, naar jou)
        return [("you", 830, 1490, schaal("picknick", "you", 1490, 0.85), yg, -0.5, None),
                ("sis", sx, 1520, schaal("picknick", "sis", 1520, 0.85), sg, 0.5, (t - t0) * 2.4 if t - t0 < 1.2 else None)]
    return []

# ---------- camera: wijd + langzaam inzoomen; harde wissel naar wie praat (zoals Black Friday) ----------
WIJD = {"slaapkamer": (540, 1000, 1.0), "kapsalon": (540, 1000, 1.0), "chique": (540, 1000, 1.0), "tvstudio": (540, 1000, 1.0),
        "picknick": (540, 1000, 1.0), "slot": (540, 1000, 1.0)}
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
        vorige = k; zm = zm + min(0.12, (t - t_shot) * 0.07)                        # inzoomen binnen elk shot (4 dec: poort BEWEGING 1,7 -> sneller, max 1,14 = niet te dichtbij)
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
ZIE = {"lie detector": ["tekst:LIE DETECTOR"], "flashes lie": ["tekst:LIE"], "haircut": ["mom"], "the bill": ["rekening"],
       "says lie": ["tekst:LIE"], "politician": ["boss"], "explodes": ["boem"], "drawing": ["tekening"], "truth": ["tekst:TRUTH"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you tell your boss you're stuck in traffic": ["you:telefoon", "telefoon-you"], "flashes lie": ["tekst:LIE", "meter-you"],
                        "my bed is in traffic": ["you:schouders", "tekst:LIE"], "mom shows off her brand new haircut": ["mom:armen-open", "glans"],
                        "wow it's amazing": ["you:duim", "tekst:LIE"], "you're grounded": ["mom:wijslinks", "tekst:TRUTH"],
                        "dad grabs the bill": ["rekening"], "my treat kids": ["meter-dad", "tekst:LIE"], "your head says lie": ["sis:wijs", "tekst:LIE"],
                        "goes live on tv": ["boss", "podium"], "his lie detector explodes": ["boem"], "no more questions": ["boss:nee", "rook"],
                        "shows you her drawing": ["tekening"], "it's the best drawing ever": ["tekst:TRUTH", "hartjes"],
                        "truth or peace": ["tekst:OR PEACE?"]})
EIND_VRAAG = "TRUTH OR PEACE?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("TRUTH", W / 2, 190, 120, (90, 230, 110), p_), ("OR PEACE?", W / 2, 320, 120, KL["geel"], p_)]
    return k

def stand(n, naam, t):
    """(stand, t0, schud) van de leugendetector boven iemand, of None"""
    if n == "slaapkamer" and naam == "you": return "LIE", -0.6, 0.0                       # frame 1: het rode LIE knippert al
    if n == "slot" and naam == "you": return ("LIE", T_AGAIN + 0.3, 0.0) if t >= T_AGAIN + 0.3 else ("TRUTH", SC[5]["t"], 0.0)
    if n == "kapsalon":
        if naam == "you": return ("LIE", T_WOW + 0.2, 0.0) if t >= T_WOW + 0.2 else ("", SC[1]["t"] + 0.2, 0.0)
        if naam == "mom" and t >= T_GROUND: return "TRUTH", T_GROUND, 0.0
    if n == "chique" and naam == "dad": return ("LIE", T_TREAT, 0.0) if t >= T_TREAT else ("", SC[2]["t"] + 0.2, 0.0)
    if n == "tvstudio" and naam == "boss" and t < T_BOOM: return "LIE", SC[3]["t"] + 0.2, min(1.0, max(0.0, (t - T_LIVE) / (T_BOOM - T_LIVE)))
    if n == "picknick" and naam == "you": return ("TRUTH", T_BEST, 0.0) if t >= T_BEST else ("", SC[4]["t"] + 0.2, 0.0)
    return None

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2); NU_T[0] = t
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("v-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    figs = figuren(n, t_b)
    if n == "tvstudio":                                                    # politicus achter een spreekgestoelte
        koppen = teken(img, figs, t_b, nu); f0 = figs[0]; S0 = f0[3] * ps.C["boss"].get("groot", 1.0); podium(img, f0[1], f0[2] + 10, S0)
    else: koppen = teken(img, figs, t_b, nu)
    for naam, x, y, s, g, kijk_, loop in figs:
        S = s * ps.C[naam].get("groot", 1.0)
        if loop is not None: continue
        if naam == "you" and g == "telefoon": telefoon(img, naam, *rhand(naam, x, y, s, g), S)
        if n == "chique" and naam == "dad" and isinstance(g, tuple): rekening(img, naam, *rhand(naam, x, y, s, g), S)
        if n == "picknick" and naam == "sis" and isinstance(g, tuple): tekening(img, naam, *rhand(naam, x, y, s, g), S)
        if n == "kapsalon" and naam == "mom" and T_HAIR <= t_b < Z[I_WOW][1]: glans(img, koppen[naam][0], koppen[naam][1] + 40, t_b, S)
    for naam, x, y, s, *_ in figs:
        st = stand(n, naam, t_b); S = s * ps.C[naam].get("groot", 1.0)
        if st is not None and t_b >= st[1]:
            dx = {"you": -40, "mom": 60}.get(naam, 0) if n == "kapsalon" else 0
            meter(img, naam, koppen[naam][0], koppen[naam][1], st[0], t_b, st[1], sch=max(0.75, min(1.1, S * 0.5)), dx=dx, schud=st[2])
        if n == "tvstudio" and naam == "boss" and t_b >= T_BOOM: boem(img, koppen[naam][0], koppen[naam][1] - 60 - 150 * max(0.75, min(1.1, S * 0.5)), t_b, T_BOOM, S)
        if n == "picknick" and naam == "you" and t_b >= T_BEST: hartjes(img, koppen[naam][0] + 160, koppen[naam][1] + 40, t_b, T_BEST, S)
    voor_camera = img
    img = camera(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    c0, c1, c2, c3 = CROP[0]
    for nm, (b0, b1, b2, b3) in WACHT.dit_frame:
        if nm.startswith("meter-") and (b0 < c0 - 2 or b2 > c2 + 2 or b1 < c1 - 2):
            LAYOUT.add(f"{t:.1f} s: detector {nm} valt (deels) buiten beeld")
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if n in PLAATS and t_b - sc["t"] < 1.6:
            p_ = ps.ease((t_b - sc["t"]) / 0.25); ps.label(img, PLAATS[n], 150 + 60 * p_, 110, (255, 255, 255), 0.75)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=WACHT.dit_frame, teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()},
           gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

GELUIDEN = []
def geluid():
    """geen zoemer (les 11) en geen watergeluid: alleen tik/ting/stempel/plof/vonken/papier"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    ting = _fade(_drukste(_laad("ting"), 0.5)); stempel = _fade(_drukste(_laad("stempel"), 0.4)); plof = _fade(_drukste(_laad("plof"), 0.5))
    vonken = _fade(_drukste(_laad("vonken"), 0.8)); papier = _fade(_drukste(_laad("papier-ritsel"), 0.5))
    zet_(0.05, "stempel", stempel, 0.4, "meter-you"); zet_(T_WOW + 0.2, "stempel", stempel, 0.4, "meter-you"); zet_(T_GROUND, "ting", ting, 0.35, "meter-mom")
    zet_(T_BILL, "papier", papier, 0.4, "rekening"); zet_(T_TREAT, "stempel", stempel, 0.45, "meter-dad")
    zet_(T_BOOM, "plof", plof, 0.6, "boem"); zet_(T_BOOM + 0.05, "vonken", vonken, 0.35, "boem")
    zet_(T_DRAW, "papier", papier, 0.4, "tekening"); zet_(T_BEST, "ting", ting, 0.45, "meter-you"); zet_(T_AGAIN + 0.3, "stempel", stempel, 0.4, "meter-you")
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
