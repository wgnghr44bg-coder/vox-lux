"""What If Your Phone Battery Was Your Life?-short (6 dec 2026, market-doodle-automaat-2), staand 1080x1920, gebouwd op short-prijzen/maak_short.py (alle wachters).
Opbouw = Black Friday: haak metro (batterij boven elk hoofd, buurman op 0% slaapt staand) -> sportschool (papa, kattenfilmpje, 50%->20%)
-> vliegveld (4 mensen, 1 laadpaal, baas dringt voor) -> bruiloft (jij 5%, te moe om te lachen, zus maakt foto) -> wending disco (mama met klaptelefoon 100%)
-> bieb (1%, rennen naar de laadpaal, verkeerde kabel, jij valt staand in slaap) -> slot metro: FLIP PHONE OR SMARTPHONE? + loop.
6 nieuwe decors (ComfyUI, lokaal). Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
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

TITEL = "What If Your Phone Battery Was Your Life? 🔋"
NAAM_MP4 = "short-batterij"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["boss"] = dict(ps.C["boss"], shirt=(28, 38, 88))             # 1 dec: pak van de baas leek op de broek van "you" (figuurwachter)
ps.C["kassa"] = dict(broek=(50, 55, 70), shirt=(40, 160, 150), haar=(60, 40, 30), kapsel="paard", groot=1.0)   # kassamedewerker (zoals Black Friday)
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
I_OPEN, I_CAT, I_WORTH, I_AIR, I_BOSS = zi("In this world"), zi("Using your"), zi("Totally worth"), zi("At the airport"), zi("I'm the boss")
I_WED, I_SMILE, I_MOM, I_NEVER = zi("At your sister"), zi("Smile for"), zi("But Mom"), zi("I never")
I_SPRINT, I_COME, I_WRONG, I_SLOT = zi("At one percent"), zi("Come on"), zi("But it's the wrong"), zi("Flip phone")
def Zs(i): return Z[i][0] - 0.1
T_20 = kw(I_CAT, "twenty", -0.1); T_WORTH = Z[I_WORTH][0] - 0.05; T_BOSS = Z[I_BOSS][0] - 0.05
T_FOTO = kw(I_SMILE, "photo", -0.1); T_FLIP = kw(I_MOM, "flip", -0.1); T_KOM = Z[I_COME][0] + 0.2
T_FOUT = kw(I_WRONG, "wrong", -0.1); T_SLAAP = kw(I_WRONG, "fall", -0.1); T_VRAAG = kw(I_SLOT, "Flip", -0.1)
SC = [dict(t=0, naam="metro"), dict(t=Zs(I_CAT), naam="sportschool"), dict(t=Zs(I_AIR), naam="vliegveld"), dict(t=Zs(I_WED), naam="bruiloft"),
      dict(t=Zs(I_MOM), naam="disco"), dict(t=Zs(I_SPRINT), naam="bieb"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"metro": "metro", "sportschool": "sportschool", "vliegveld": "vliegveld", "bruiloft": "bruiloft", "disco": "disco", "bieb": "bieb", "slot": "metro"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BOOS = ()
BLIJ = ("Totally worth", "I never", "I'm the boss")
def emotie(t, nu):
    if nu is None: return None
    tekst = Z[nu][2]
    if any(tekst.startswith(f_) for f_ in BLIJ): return "blij"
    return None

# ---------- batterij per persoon (het idee van de short: batterij = energie) ----------
def aftel(p0, p1, t, tx, dur=0.8):
    if t < tx: return p0
    return int(round(p0 + (p1 - p0) * min(1.0, (t - tx) / dur)))
def pct(n, naam, t):
    if n in ("metro", "slot"): return {"you": 50, "friend": 0}.get(naam)
    if n == "sportschool": return aftel(50, 20, t, T_20) if naam == "dad" else None
    if n == "vliegveld": return {"boss": 9, "friend": 4, "teach": 2, "kassa": 7}.get(naam)
    if n == "bruiloft": return {"you": 5, "sis": 80}.get(naam)
    if n == "disco": return {"mom": 100, "friend": 0}.get(naam)
    if n == "bieb": return (aftel(1, 0, t, T_SLAAP - 0.3, 0.3) if naam == "you" else None)
    return None
def slaapt(n, naam, t):
    return (naam == "friend" and n in ("metro", "slot", "disco")) or (naam == "you" and n == "bieb" and t >= T_SLAAP)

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
        slp = slaapt(n, naam, t)
        moe = n == "bruiloft" and naam == "you"                              # te moe om te lachen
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
        if slp: STAAT.add("slaapt-" + naam)
    return koppen
def VERBAASD(naam, t):
    """wie zijn batterij ziet zakken of de verkeerde kabel ziet, kijkt verbaasd"""
    return (naam == "dad" and T_20 + 0.2 <= t < T_WORTH) or (naam == "you" and T_FOUT + 0.2 <= t < T_SLAAP)
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- voorwerpen ----------
STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def batterij(img, naam, kx, ky, S, p):
    """batterij boven het hoofd: groen >= 50, geel >= 20, rood daaronder; percentage erin"""
    d = ImageDraw.Draw(img); w, h = 150, 66; cx, cy = kx, ky - 60 * S - 62
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    vul = (90, 200, 110) if p >= 50 else (255, 196, 50) if p >= 20 else (235, 60, 55)
    d.rounded_rectangle((box[0] + 4, box[1] + 6, box[2] + 4, box[3] + 6), 14, fill=(0, 0, 0))
    d.rounded_rectangle(box, 14, fill=(255, 255, 255), outline=INK, width=6)
    d.rounded_rectangle((box[2] - 2, cy - 14, box[2] + 12, cy + 14), 5, fill=INK)
    bi = (box[0] + 9, box[1] + 9, box[2] - 9, box[3] - 9)
    if p > 0: d.rounded_rectangle((bi[0], bi[1], bi[0] + max(10, (bi[2] - bi[0]) * p / 100), bi[3]), 8, fill=vul)
    s_ = f"{p}%"; d.text((cx, cy), s_, font=font(FB, 40), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=INK); SCHERM.append(s_)
    WACHT.plaats("batterij", box, op="beeld"); STAAT.add("batterij")
def zzz(img, kx, ky, S, t):
    """slaap-wolkjes (z) die opstijgen naast het hoofd"""
    d = ImageDraw.Draw(img)
    for k in range(3):
        g = (t * 0.7 + k / 3) % 1.0; x_ = min(W - 50, kx + 55 * S + g * 40 * S); y_ = ky - 20 * S - g * 110 * S; m = int((26 + 22 * g) * max(0.8, S))
        d.text((x_, y_), "z", font=font(FB, m), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
    STAAT.add("zzz")
def telefoon(img, naam, hx, hy, S, t, scherm=(150, 230, 255)):
    w, h = 34 * S, 60 * S; box = (hx - w / 2, hy - h * 0.75, hx + w / 2, hy + h * 0.25)
    WACHT.plaats("telefoon", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "telefoon", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(6 * S), fill=(30, 30, 38), outline=INK, width=max(2, int(3 * S)))
    sc_ = (box[0] + 4 * S, box[1] + 6 * S, box[2] - 4 * S, box[3] - 6 * S); d.rectangle(sc_, fill=scherm)
    gloed(img, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 40 * S, kl=scherm, sterk=0.35); STAAT.add("telefoon")
def klaptelefoon(img, naam, hx, hy, S, t):
    """oude klaptelefoon (open), zilver met klein oranje schermpje"""
    w, h = 30 * S, 34 * S; d = ImageDraw.Draw(img)
    onder = (hx - w / 2, hy - h * 0.3, hx + w / 2, hy + h * 0.7); boven = (hx - w / 2, hy - h * 1.35, hx + w / 2, hy - h * 0.35)
    for b_ in (boven, onder): d.rounded_rectangle(b_, int(6 * S), fill=(195, 198, 210), outline=INK, width=max(2, int(3 * S)))
    d.rectangle((boven[0] + 5 * S, boven[1] + 5 * S, boven[2] - 5 * S, boven[3] - 9 * S), fill=(255, 170, 60))
    for r in range(3):
        for c in range(3): d.ellipse((onder[0] + (6 + 8 * c) * S, onder[1] + (6 + 8 * r) * S, onder[0] + (10 + 8 * c) * S, onder[1] + (10 + 8 * r) * S), fill=INK)
    box = (boven[0], boven[1], onder[2], onder[3])
    if naam: WACHT.plaats("klaptelefoon", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "klaptelefoon", box, [(hx, hy)])
    else: WACHT.plaats("klaptelefoon", box, op="beeld")
    STAAT.add("klaptelefoon")
def camera(img, naam, hx, hy, S, t, flits=0.0):
    w, h = 70 * S, 46 * S; box = (hx - w / 2, hy - h * 0.8, hx + w / 2, hy + h * 0.2)
    WACHT.plaats("camera", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "camera", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(8 * S), fill=(45, 45, 52), outline=INK, width=max(2, int(3 * S)))
    d.rectangle((box[0] + 8 * S, box[1] - 8 * S, box[0] + 26 * S, box[1]), fill=(45, 45, 52), outline=INK)
    cx_, cy_ = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; r_ = 15 * S
    d.ellipse((cx_ - r_, cy_ - r_, cx_ + r_, cy_ + r_), fill=(120, 170, 220), outline=INK, width=max(2, int(3 * S)))
    if flits > 0: gloed(img, box[2] - 10 * S, box[1], 220 * flits, kl=(255, 255, 255), sterk=0.95)
    STAAT.add("camera")
def laadpaal(img, x, y, S, rood=False):
    """laadpaal op de vloer: witte zuil met groen bliksem-schermpje en één kabel"""
    d = ImageDraw.Draw(img); w, h = 70 * S, 250 * S; box = (x - w / 2, y - h, x + w / 2, y)
    d.rounded_rectangle((box[0] + 5, box[1] + 7, box[2] + 5, box[3] + 7), int(14 * S), fill=(0, 0, 0))
    d.rounded_rectangle(box, int(14 * S), fill=(240, 240, 245), outline=INK, width=max(3, int(5 * S)))
    sc_ = (x - 22 * S, box[1] + 20 * S, x + 22 * S, box[1] + 70 * S); d.rounded_rectangle(sc_, int(6 * S), fill=(235, 60, 55) if rood else (90, 200, 110), outline=INK, width=3)
    cx_, cy_ = x, (sc_[1] + sc_[3]) / 2
    d.polygon([(cx_ + 4 * S, cy_ - 18 * S), (cx_ - 10 * S, cy_ + 3 * S), (cx_, cy_ + 3 * S), (cx_ - 4 * S, cy_ + 18 * S), (cx_ + 10 * S, cy_ - 3 * S), (cx_, cy_ - 3 * S)], fill=(255, 255, 255))
    WACHT.plaats("laadpaal", box, op="vloer"); STAAT.add("laadpaal"); return box
def stekker(img, naam, hx, hy, S, t, paal, fout=False):
    """stekker in de hand, kabel naar de laadpaal; bij de verkeerde kabel een rood kruis"""
    d = ImageDraw.Draw(img); w, h = 26 * S, 38 * S; box = (hx - w / 2, hy - h * 0.8, hx + w / 2, hy + h * 0.2)
    pts = [((paal[0] + paal[2]) / 2 - 20 * S, paal[1] + 110 * S), ((paal[0] + hx) / 2, hy + 90 * S), (hx, box[3])]
    d.line(pts, fill=INK, width=max(4, int(7 * S)), joint="curve"); d.line(pts, fill=(250, 250, 250), width=max(2, int(4 * S)), joint="curve")
    d.rounded_rectangle(box, int(5 * S), fill=(250, 250, 250), outline=INK, width=max(2, int(3 * S)))
    d.rectangle((hx - 6 * S, box[1] - 12 * S, hx + 6 * S, box[1]), fill=(200, 170, 60), outline=INK)
    WACHT.plaats("stekker", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "stekker", box, [(hx, hy)]); STAAT.add("stekker")
    if fout:
        c_ = (hx + 70 * S, hy - 60 * S); r_ = 34 * S; lw = max(8, int(12 * S))
        d.line((c_[0] - r_, c_[1] - r_, c_[0] + r_, c_[1] + r_), fill=(235, 60, 55), width=lw); d.line((c_[0] - r_, c_[1] + r_, c_[0] + r_, c_[1] - r_), fill=(235, 60, 55), width=lw)
        STAAT.add("stekker-fout")
def loopband(img, x, y, S, t):
    """loopband onder papa: band met bewegende streepjes, handvat-paal achter hem"""
    d = ImageDraw.Draw(img); box = (x - 170 * S, y - 12 * S, x + 190 * S, y + 26 * S)
    d.rounded_rectangle((box[0] + 4, box[1] + 6, box[2] + 4, box[3] + 6), int(10 * S), fill=(0, 0, 0))
    d.rounded_rectangle(box, int(10 * S), fill=(60, 62, 72), outline=INK, width=max(3, int(4 * S)))
    for k in range(8):
        sx = box[0] + ((k * 50 * S - t * 160 * S) % (box[2] - box[0]))
        d.line((sx, box[1] + 8 * S, sx, box[3] - 8 * S), fill=(120, 124, 140), width=max(2, int(3 * S)))
    d.line((box[2] - 10 * S, box[1], box[2] - 10 * S, y - 210 * S), fill=INK, width=max(6, int(10 * S)))
    d.rounded_rectangle((box[2] - 60 * S, y - 240 * S, box[2] + 20 * S, y - 200 * S), int(8 * S), fill=(60, 62, 72), outline=INK, width=3)
    WACHT.plaats("loopband", box, op="vloer"); STAAT.add("loopband")

# ---------- HUD: regel van de wereld ----------
def hud(img, n, t, t_sc):
    d = ImageDraw.Draw(img); p = ps.ease((t - t_sc) / 0.3)
    s_ = "PHONE BATTERY = ENERGY"; f = font(FB, 52); bw = d.textlength(s_, font=f) + 60
    bx = (W / 2 - bw / 2, 70 - (1 - p) * 140, W / 2 + bw / 2, 160 - (1 - p) * 140)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 24, fill=(0, 0, 0)); d.rounded_rectangle(bx, 24, fill=(255, 214, 64), outline=INK, width=6)
    d.text((W / 2, (bx[1] + bx[3]) / 2), s_, font=f, fill=INK, anchor="mm"); SCHERM.append(s_)
    if n == "metro" and t < Z[I_OPEN][1]:
        d.text((W / 2, bx[3] + 50), "0% = ASLEEP", font=font(FB, 48), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0)); SCHERM.append("0% = ASLEEP")
    if n == "vliegveld":
        d.text((W / 2, bx[3] + 50), "50 PEOPLE, 1 CHARGER", font=font(FB, 48), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0)); SCHERM.append("50 PEOPLE, 1 CHARGER")
    if n == "disco" and t >= T_FLIP:
        d.text((W / 2, bx[3] + 50), "FULL FOR 3 WEEKS", font=font(FB, 48), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0)); SCHERM.append("FULL FOR 3 WEEKS")

# ---------- scènes: wie staat waar ----------
DANS = ("hoek", -150, 155)                                                    # mama danst met beide armen omhoog (geen juich-gebaar: tekstwachter)
def figuren(n, t):
    nu = nu_i(t)
    if n in ("metro", "slot"):
        return [("you", 330, 1490, schaal("metro", "you", 1490, 0.85), "telefoon", 0.4, None),
                ("friend", 740, 1470, schaal("metro", "friend", 1470, 0.85), None, -0.3, None)]
    if n == "sportschool":
        dg = "duim" if t >= T_WORTH else "telefoon"
        return [("dad", 470, 1500, schaal("sportschool", "dad", 1500, 0.85), dg, 0.4, None)]
    if n == "vliegveld":
        j = lambda k: 10 * math.sin(t * 7 + k)                                   # duwen en trekken
        bg_ = "wijslinks" if t >= T_BOSS else "armen-open"
        return [("friend", 230 + j(1), 1520, schaal("vliegveld", "friend", 1520, 0.85), "wijs", 0.5, None),
                ("teach", 360 + j(2), 1470, schaal("vliegveld", "teach", 1470, 0.85), "wijs", 0.5, None),
                ("kassa", 880 + j(3), 1470, schaal("vliegveld", "kassa", 1470, 0.85), "wijslinks", -0.5, None),
                ("boss", 720 + j(4), 1520, schaal("vliegveld", "boss", 1520, 0.85), bg_, -0.6, None)]
    if n == "bruiloft":
        return [("you", 330, 1500, schaal("bruiloft", "you", 1500, 0.85), None, 0.4, None),
                ("sis", 670, 1510, schaal("bruiloft", "sis", 1510, 0.85), "vast", -0.5, None)]
    if n == "disco":
        return [("mom", 450 + 30 * math.sin(t * 3), 1500, schaal("disco", "mom", 1500, 0.85), DANS, 0.3, None),
                ("friend", 810, 1470, schaal("disco", "friend", 1470, 0.85), None, -0.4, None)]
    if n == "bieb":
        t0, t1 = Zs(I_SPRINT) + 0.3, T_KOM
        if t < t1:
            x = 180 + (560 - 180) * max(0.0, min(1.0, (t - t0) / (t1 - t0)))
            return [("you", x, 1500, schaal("bieb", "you", 1500, 0.85), None, 0.5, (t - t0) * 2.6 if t >= t0 else None)]
        return [("you", 560, 1500, schaal("bieb", "you", 1500, 0.85), "vast", 0.5, None)]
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
ZIE = {"phone battery": ["batterij"], "zero percent": ["tekst:0%"], "cat video": ["telefoon"], "twenty percent": ["tekst:20%"],
       "charger": ["laadpaal"], "five percent": ["tekst:5%"], "photo": ["camera"], "flip phone": ["klaptelefoon"],
       "one percent": ["tekst:1%"], "cable": ["stekker"], "smartphone": ["telefoon"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"your phone battery is your energy": ["batterij"], "you fall asleep on the spot": ["slaapt-friend"],
                        "one cat video": ["dad:telefoon"], "drops dad to twenty percent": ["tekst:20%"], "worth it": ["dad:duim"],
                        "fifty people fight over one charger": ["laadpaal"], "i'm the boss": ["boss:wijslinks"],
                        "you're at five percent": ["tekst:5%"], "smile for the photo": ["camera"],
                        "old flip phone": ["klaptelefoon"], "she dances all night": ["dansen"], "i never get tired": ["tekst:100%"],
                        "you sprint to a charger": ["you:rennen"], "it's the wrong cable": ["stekker-fout"],
                        "wrong cable, so you fall asleep": ["slaapt-you"], "flip phone or smartphone": ["tekst:FLIP PHONE OR SMARTPHONE?"]})
EIND_VRAAG = "FLIP PHONE OR SMARTPHONE?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("FLIP PHONE", W / 2, 230, 118, KL["geel"], p_), ("OR SMARTPHONE?", W / 2, 365, 90, (255, 255, 255), p_)]
    return k

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2); NU_T[0] = t
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("v-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    figs = figuren(n, t_b); paal = None
    if n == "sportschool": loopband(img, 470, 1500, schaal("sportschool", "dad", 1500, 0.85) * ps.C["dad"]["groot"], t_b)
    if n == "vliegveld": laadpaal(img, 540, 1440, schaal("vliegveld", "you", 1440, 0.85))
    if n == "bieb": paal = laadpaal(img, 830, 1450, schaal("bieb", "you", 1450, 0.85), rood=t_b >= T_FOUT)
    koppen = teken(img, figs, t_b, nu)
    for naam, x, y, s, g, kijk_, loop in figs:
        S = s * ps.C[naam].get("groot", 1.0)
        if naam == "you" and g == "telefoon": telefoon(img, naam, *rhand(naam, x, y, s, g), S, t_b)
        if naam == "dad" and g == "telefoon": telefoon(img, naam, *rhand(naam, x, y, s, g), S, t_b, scherm=(255, 200, 120))
        if naam == "sis" and g == "vast": camera(img, naam, *rhand(naam, x, y, s, g), S, t_b, flits=max(0.0, 1 - abs(t_b - T_FOTO - 0.25) / 0.2) if t_b >= T_FOTO else 0.0)
        if naam == "mom" and g == DANS: klaptelefoon(img, naam, *rhand(naam, x, y, s, g), S, t_b); STAAT.add("dansen")
        if n == "bieb" and naam == "you" and g == "vast": stekker(img, naam, *rhand(naam, x, y, s, g), S, t_b, paal, fout=t_b >= T_FOUT)
    for naam, x, y, s, g, kijk_, loop in figs:                               # batterijen en zzz bovenop (schermlaag van de wereld)
        S = s * ps.C[naam].get("groot", 1.0); p_ = pct(n, naam, t_b); kx, ky = hoofd(naam, x, y, s)
        if loop is not None: ky -= abs(math.sin(loop * math.pi)) * 6 * S
        if p_ is not None: batterij(img, naam, kx, ky, S, p_)
        if slaapt(n, naam, t_b): zzz(img, kx, ky, S, t_b)
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        if not (n == "slot" and t_b >= T_VRAAG): hud(img, n, t_b, sc["t"])
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if n == "slot" and t_b >= T_VRAAG:                                     # 6 dec: icoontjes in de schermlaag (zoomden mee onder de tekst)
            klaptelefoon(img, None, 300, 640, 3.4, t_b)
            d = ImageDraw.Draw(img); box = (780 - 58, 480, 780 + 58, 680); d.rounded_rectangle(box, 14, fill=(30, 30, 38), outline=INK, width=6)
            d.rectangle((box[0] + 12, box[1] + 20, box[2] - 12, box[3] - 20), fill=(150, 230, 255)); WACHT.plaats("smartphone", box, op="beeld"); STAAT.add("telefoon")
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG); SCHERM.append(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=WACHT.dit_frame, teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()},
           gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

GELUIDEN = []
def geluid():
    """geen zoemer, geen watergeluid: tril bij de telefoon, stroom-uit bij leeglopen, klik bij de foto, stappen bij het rennen, ting bij de volle klaptelefoon"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    tril = _fade(_drukste(_laad("trillen"), 0.6)); uitg = _fade(_drukste(_laad("stroom-uit"), 0.8)); klik = _fade(_drukste(_laad("klik"), 0.3))
    stappen = _fade(_drukste(_laad("stappen"), 1.6)); ting = _fade(_drukste(_laad("ting"), 0.5))
    zet_(0.05, "trillen", tril, 0.35, "telefoon"); zet_(T_20, "stroom-uit", uitg, 0.35, "dad"); zet_(T_FOTO + 0.2, "klik", klik, 0.45, "camera")
    zet_(T_FLIP, "ting", ting, 0.4, "klaptelefoon"); zet_(Zs(I_SPRINT) + 0.3, "stappen", stappen, 0.4, "you"); zet_(T_SLAAP, "stroom-uit", uitg, 0.4, "you")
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
