"""What If You Respawned Every Time You Died?-short (8 dec 2026, market-doodle-automaat, account oud), staand 1080x1920, gebouwd op short-miljard/maak_short.py (alle wachters).
Opbouw = Black Friday-ladder als keten: haak slaapkamer (poef, terug in bed, DEATHS-teller + RESPAWN: BED) -> skatepark (fiets over 10 bussen, crash, papa filmt)
-> dierentuin (leeuw knuffelen, poef) -> slaapkamer (mama in de deur) -> vergaderzaal (dutje op de tafel: RESPAWN: TABLE, baas boos) -> straat (raketskateboard, crash)
-> vergaderzaal (poef: jij staat op de tafel in de vergadering) -> slot: in je eigen bed, SKYDIVE OR VOLCANO? + loop.
6 nieuwe decors + 6 voorwerpen (ComfyUI, lokaal). Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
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

TITEL = "What If You Respawned Every Time You Died? 🎮"
NAAM_MP4 = "short-respawn"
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

# ---------- tijden ----------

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

# ---------- poppetjes ----------
GROND = {}                                                    # 8 dec: wie in de lucht/op de tafel staat: maat op deze voet-y (scènewachter MAAT)
KNIP = {}                                                     # 8 dec: wie achter de tafel staat: eigen laag onder deze y wegknippen (figuurwachter-regel 28 nov)
def teken(img, figs, t, nu):                                # figs: (naam, x, y, s, gebaar, kijk, loop)
    koppen = {}
    sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
    for naam, x, y, s, geb, kijk, loop in figs:
        emo = emotie(t, nu) if (sp is None or naam == sp) else None
        laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        hx, hy = ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=luid(t, naam),
                             knipper=(t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                             verbaasd=VERBAASD(naam, t), boos=BOOS(naam, t), gebaar=geb if loop is None else "rennen")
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
def liggend(img, naam, hx, hy, s, t, dicht, deken=None):
    """8 dec: poppetje dat LIGT (in bed / op de tafel): eigen laag rechtop tekenen, 90 graden draaien (hoofd links op het kussen).
    Met deken: het lijf zit onder de deken (bewust half verborgen, figuurwachter verborgen=True). Ogen dicht = slaapt."""
    laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
    S = s * ps.C[naam].get("groot", 1.0)
    kx0, ky0 = ps.poppetje(d, naam, 540, 1500, s, t, kijk=0.0, mond=0.0, knipper=dicht, verbaasd=VERBAASD(naam, t))
    laag = laag.resize((W, H), Image.LANCZOS)
    A_ = np.asarray(laag).copy(); y0_ = int(1500 - 10 * S); zw = A_[y0_:, :, 3] <= 75; A_[y0_:, :, 3][zw] = 0   # 8 dec (eigen beeldcontrole): grondschaduw weg, anders staat hij rechtop naast de voeten
    laag = Image.fromarray(A_); bb = laag.getbbox(); st = laag.crop(bb)
    cx, cy = 540 - bb[0], 1500 - 186 * S - bb[1]                 # gezichtsmidden in het uitsnede
    rot = st.rotate(90, expand=True); nx, ny = cy, st.width - cx
    img.paste(rot, (int(hx - nx), int(hy - ny)), rot)
    if deken:
        d2 = ImageDraw.Draw(img); x0_ = hx + 62 * S; box = (x0_, hy - 70 * S, deken, hy + 64 * S)
        d2.rounded_rectangle(box, int(26 * S), fill=(96, 140, 214), outline=INK, width=5)
        d2.line((x0_ + 30 * S, hy - 40 * S, deken - 30, hy - 40 * S), fill=(130, 170, 235), width=int(8 * S))
        WACHT.plaats("deken", box, op="beeld")
    GEZ[naam] = (hx, hy - 60 * S, S); GEB[naam] = "ligt"
    FW.figuur(naam, Image.new("RGBA", (W, H), (0, 0, 0, 0)), (hx, hy, 60 * S), (hx, hy, hx + 1, hy + 1), verborgen=True)
    if dicht:
        for k in range(3):                                         # Zzz boven het hoofd
            p_ = ((t * 0.8 + k / 3) % 1.0)
            d3 = ImageDraw.Draw(img); d3.text((hx + 40 * S + p_ * 90 * S, hy - 120 * S - p_ * 160 * S), "z", font=font(FB, int((26 + 22 * p_) * S)),
                                                fill=(255, 255, 255), stroke_width=3, stroke_fill=INK)
        STAAT.add("zzz")
def VERBAASD(naam, t):
    if naam == "you" and Z[I_BACK][0] - 0.1 <= t <= Z[I_BACK][1] + 0.3: return True
    if naam == "you" and T_TAFEL - 0.05 <= t <= Z[I_AGAIN][1]: return True
    if naam == "teach" and T_TAFEL <= t: return True
    return False
def BOOS(naam, t):
    return naam == "boss" and (Z[I_NOT][0] - 0.1 <= t <= Z[I_NOT][1] + 0.2 or Z[I_AGAIN][0] - 0.1 <= t)
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_BACK, I_BIKE, I_DO, I_ZOO, I_MOM = zi("In this world"), zi("Wait"), zi("First"), zi("Do it"), zi("At the zoo"), zi("Did you")
I_MON, I_NOT, I_LUNCH, I_POOF, I_AGAIN, I_SLOT = zi("But on Monday"), zi("Not on"), zi("At lunch"), zi("Poof, you"), zi("You again"), zi("So tonight")
def Zs(i): return Z[i][0] - 0.1
T_DIE = kw(I_OPEN, "die", 0.0); T_RESP = kw(I_OPEN, "respawn", -0.1)
T_JUMP = kw(I_BIKE, "jump", -0.2); T_CRASH = kw(I_BIKE, "crash", -0.05)
T_CLIMB = kw(I_ZOO, "climb", -0.15); T_HUG = kw(I_ZOO, "hug", -0.1); T_LPOEF = kw(I_ZOO, "Poof", -0.1); T_TERUG = kw(I_ZOO, "back", -0.2)
T_SLAAP = kw(I_MON, "fall", -0.1); T_RTAFEL = kw(I_MON, "asleep", 0.25)
T_RAKET = kw(I_LUNCH, "rocket", -0.15); T_CRASH2 = kw(I_LUNCH, "crash", -0.05)
T_TAFEL = Z[I_POOF][0] - 0.05; T_BED = kw(I_SLOT, "sleep", -0.1); T_VRAAG = kw(I_SLOT, "skydive", -0.15)
SC = [dict(t=0, naam="kamer"), dict(t=Zs(I_BACK), naam="kamer-op"), dict(t=Zs(I_BIKE), naam="skatepark"), dict(t=Zs(I_ZOO), naam="zoo"),
      dict(t=T_TERUG, naam="kamer2"), dict(t=Zs(I_MON), naam="vergadering"), dict(t=Zs(I_LUNCH), naam="straat"),
      dict(t=Zs(I_POOF), naam="vergadering2"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"kamer": "kamer", "kamer-op": "kamer", "skatepark": "skatepark", "zoo": "dierentuin", "kamer2": "kamer", "vergadering": "vergadering",
       "straat": "straat", "vergadering2": "vergadering", "slot": "kamernacht"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
BLIJ = ("Do it again",)
def emotie(t, nu):
    if nu is None: return None
    return "blij" if any(Z[nu][2].startswith(f_) for f_ in BLIJ) else None

# ---------- het idee van de short: teller en respawnpunt ----------
def doden(t): return 1 + (t >= T_CRASH) + (t >= T_LPOEF) + (t >= T_CRASH2)
def respawnpunt(t): return "TABLE" if T_RTAFEL <= t < T_BED else "BED"

# ---------- voorwerpen ----------
STAAT = set()
def gloed(img, cx, cy, r, kl=(255, 230, 90), sterk=0.55):
    yy, xx = np.mgrid[0:int(r * 2), 0:int(r * 2)]; a = (np.clip(1 - np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r, 0, 1) ** 2 * 255 * sterk).astype(np.uint8)
    L = Image.merge("RGBA", [Image.new("L", (int(r * 2), int(r * 2)), c) for c in kl] + [Image.fromarray(a)]); img.paste(L, (int(cx - r), int(cy - r)), L)
def ding(img, n, cx, voet, breed, op, naam=None, spiegel=False, alpha=1.0, hoek=0):
    """ComfyUI-voorwerp met de onderkant op 'voet'"""
    s_ = sprite(n, breed, spiegel)
    if hoek: s_ = s_.rotate(hoek, expand=True, resample=Image.BICUBIC)
    box = (cx - s_.width / 2, voet - s_.height, cx + s_.width / 2, voet)
    WACHT.plaats(naam or n, box, op=op)
    if alpha < 1.0:
        s_ = s_.copy(); s_.putalpha(s_.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(s_, (int(box[0]), int(box[1])), s_); STAAT.add(naam or n); return box
def poef(img, cx, cy, t, t0, r=170, duur=0.75):
    """rookwolk 'poef' bij doodgaan/respawnen (wit, groeit en vervaagt)"""
    g = (t - t0) / duur
    if not (0 <= g <= 1): return
    laag = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(laag); a = int(255 * (1 - g ** 2))
    for k in range(9):
        hk = k * 2 * math.pi / 9 + 0.4; rr = r * (0.45 + 0.75 * g) * (0.75 + 0.25 * math.sin(k * 1.7))
        x_, y_ = cx + math.cos(hk) * r * 0.55 * (0.6 + g), cy + math.sin(hk) * r * 0.4 * (0.6 + g)
        d.ellipse((x_ - rr * 0.6, y_ - rr * 0.5, x_ + rr * 0.6, y_ + rr * 0.5), fill=(250, 250, 255, a), outline=(170, 170, 190, a), width=5)
    d.ellipse((cx - r * 0.5, cy - r * 0.4, cx + r * 0.5, cy + r * 0.4), fill=(255, 255, 255, a))
    img.paste(laag, (0, 0), laag); STAAT.add("poef")
    WACHT.plaats("poef", (cx - r * 1.3, cy - r, cx + r * 1.3, cy + r), op="beeld")
def telefoon(img, naam, hx, hy, S, t):
    w, h = 40 * S, 70 * S; box = (hx - w / 2, hy - h * 0.75, hx + w / 2, hy + h * 0.25)
    WACHT.plaats("telefoon", box, op="hand:" + naam, punt=(hx, hy), voor=True); FW.vast(naam, "telefoon", box, [(hx, hy)])
    d = ImageDraw.Draw(img); d.rounded_rectangle(box, int(6 * S), fill=(30, 30, 38), outline=INK, width=max(2, int(3 * S)))
    d.rectangle((box[0] + 4 * S, box[1] + 6 * S, box[2] - 4 * S, box[3] - 6 * S), fill=(120, 190, 240))
    d.ellipse((box[0] + 12 * S, box[1] + 16 * S, box[0] + 22 * S, box[1] + 26 * S), fill=(230, 50, 50))     # rood opname-lampje: papa filmt
    STAAT.add("telefoon")
def naamlabel(img, naam, t):
    """naam boven wie praat (kijkerstest 8 dec: 'wie zegt dit?')"""
    if naam not in GEZ: return
    x, y, S = GEZ[naam]; tekst = {"you": "YOU", "dad": "DAD", "mom": "MOM", "boss": "BOSS"}[naam]
    cx0, cy0, cx1, cy1 = CROP[0]; zm = W / (cx1 - cx0); X = (x - cx0) * zm; Y = (y - 75 * S - cy0) * zm
    f = font(FB, 44); d = ImageDraw.Draw(img); b = d.textbbox((0, 0), tekst, font=f); w_ = b[2] - b[0] + 34
    X = min(max(X, w_ / 2 + 20), W - w_ / 2 - 20); Y = max(Y, 300)
    d.rounded_rectangle((X - w_ / 2, Y - 34, X + w_ / 2, Y + 30), 18, fill=(255, 255, 255), outline=INK, width=4)
    d.text((X, Y - 2), tekst, font=f, fill=INK, anchor="mm"); SCHERM.append(tekst)

# ---------- HUD: DEATHS + RESPAWN (schermlaag) ----------
def hud(img, t):
    d = ImageDraw.Draw(img); p = ps.ease(t / 0.3)
    bx = (60, 50 - (1 - p) * 300, W - 60, 230 - (1 - p) * 300)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 28, fill=(0, 0, 0)); d.rounded_rectangle(bx, 28, fill=(34, 30, 52), outline=INK, width=6)
    n = doden(t); s1 = f"DEATHS: {n}"; rp = respawnpunt(t); s2 = f"RESPAWN: {rp}"
    # schedeltje (zelf getekend, geen lettertype-teken)
    sx, sy = bx[0] + 70, bx[1] + 62
    d.ellipse((sx - 30, sy - 30, sx + 30, sy + 22), fill=(245, 245, 245), outline=INK, width=4)
    d.rectangle((sx - 16, sy + 14, sx + 16, sy + 32), fill=(245, 245, 245), outline=INK, width=4)
    d.ellipse((sx - 19, sy - 10, sx - 5, sy + 4), fill=INK); d.ellipse((sx + 5, sy - 10, sx + 19, sy + 4), fill=INK)
    flits = any(0 <= t - tx < 0.4 for tx in (T_CRASH, T_LPOEF, T_CRASH2))
    d.text((sx + 55, sy), s1, font=font(FB, 58 if not flits else 64), fill=(255, 110, 100) if flits else (255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=INK)
    flits2 = any(0 <= t - tx < 0.6 for tx in (T_RTAFEL, T_BED))
    kl = (255, 214, 64) if rp == "TABLE" else (120, 230, 140)
    d.text((W / 2, bx[1] + 140), s2, font=font(FB, 66 if not flits2 else 74), fill=kl, anchor="mm", stroke_width=5, stroke_fill=INK)
    SCHERM.extend([s1, s2]); STAAT.add("doden-" + str(n))

# ---------- scènes: wie staat waar ----------
def bed_kamer(img, t, dicht):
    """jij ligt in bed in de ochtendkamer (hoofd op het kussen links)"""
    s = 1.45                                                     # 8 dec: liggend kleiner dan staand vooraan (bed staat achteraan)
    liggend(img, "you", 290, 905, s, t, dicht, deken=985); STAAT.add("you:bed")
    WACHT.plaats("bed", (60, 660, 1010, 1250), op="beeld")
def fiets_pad(t):
    """fiets: vanaf de schans links over de rij bussen, crash rechts"""
    g = max(0.0, min(1.0, (t - T_JUMP) / max(0.5, T_CRASH - T_JUMP)))
    x = 180 + 720 * g; y = 1200 - 400 * math.sin(math.pi * min(1.0, g * 1.05)) + 260 * max(0, g - 0.8) / 0.2 * (g > 0.8)
    return x, y, g
def figuren(n, t):
    GROND.clear(); KNIP.clear()
    if n == "kamer-op":
        return [("you", 640, 1660, schaal("kamer", "you", 1660, 0.85), "wijslinks", -0.4, None)]
    if n == "skatepark":
        uit = [("dad", 250, 1830, schaal("skatepark", "dad", 1830, 0.85), "telefoon", 0.5, None)]
        if T_JUMP - 0.3 <= t < T_CRASH:
            x, y, g = fiets_pad(t); GROND["you"] = 1450
            uit.append(("you", x, y - 70, schaal("skatepark", "you", 1450, 0.85), "juich", 0.5, None))
        return uit
    if n == "zoo":
        if t < T_CLIMB: return []
        if t >= T_LPOEF + 0.15: return []
        x = -120 + 500 * ps.ease((t - T_CLIMB) / 0.9) + (60 * ps.ease((t - T_HUG) / 0.4) if t >= T_HUG else 0)
        return [("you", x, 1650, schaal("dierentuin", "you", 1650, 0.85), "armen-open" if t >= T_HUG else None, 0.5, None if t >= T_CLIMB + 0.9 else t * 2.4)]
    if n == "kamer2":
        if t < Zs(I_MOM) - 0.5: return []
        x = 1250 - 400 * ps.ease((t - Zs(I_MOM) + 0.5) / 0.6)
        return [("mom", x, 1700, schaal("kamer", "mom", 1700, 0.85), "heupen" if t >= Zs(I_MOM) else None, -0.5, None if t >= Zs(I_MOM) + 0.1 else t * 2.4)]
    if n == "vergadering":
        GROND["boss"] = 1480; KNIP["boss"] = 1312
        uit = [("boss", 840, 1480, schaal("vergadering", "boss", 1480, 0.85), "wijslinks" if t >= Z[I_NOT][0] - 0.1 else "praat", -0.5, None)]
        if t < T_SLAAP: uit.append(("you", 260, 1860, schaal("vergadering", "you", 1860, 0.85), "haar", 0.4, None))
        return uit
    if n == "straat":
        if t >= T_CRASH2 + 0.1: return []
        g = max(0.0, t - T_RAKET) / max(0.4, T_CRASH2 - T_RAKET); x = 170 + 560 * g ** 1.3; GROND["you"] = 1560   # 8 dec: eigen beeldcontrole: rijder meteen in beeld
        return [("you", x, 1560 - 105, schaal("straat", "you", 1560, 0.85), "juich" if t >= T_RAKET else "duim", 0.5, None)]
    if n == "vergadering2":
        GROND.update(boss=1480, teach=1480, you=1480); KNIP.update(boss=1312, teach=1312)
        uit = [("teach", 265, 1480, schaal("vergadering", "teach", 1480, 0.85), "schrik" if t >= T_TAFEL + 0.3 else "praat", 0.5, None),
               ("boss", 870, 1480, schaal("vergadering", "boss", 1480, 0.85), "hoofdhanden" if t >= Z[I_AGAIN][0] - 0.1 else "wijslinks", -0.5, None)]
        if t >= T_TAFEL + 0.1:
            uit.append(("you", 540, 1372, schaal("vergadering", "you", 1480, 0.85), "armen-open", 0.0, None)); STAAT.add("you:tafel")
        return uit
    return []

# ---------- camera: wijd + langzaam inzoomen ----------
def shot(t):
    sc = scene(t); n = sc["naam"]; nu = nu_i(t)
    return (n, nu if n not in ("slot",) else 0), 540, 1000, 1.0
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


ZIE = {"bed": ["bed"], "bike": ["fiets"], "buses": ["bus"], "zoo": ["leeuw"], "lion": ["leeuw"], "meeting table": ["tafel"], "table": ["tafel"],
       "rocket skateboard": ["skateboard"], "boss's meeting": ["boss"], "skydive": ["vliegtuig"], "volcano": ["vulkaan"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"when you die": ["poef", "doden-1"], "you respawn wherever you last slept": ["you:bed", "tekst:RESPAWN: BED"],
                        "totally unharmed": ["you:bed"], "wait, i'm back in bed": ["you:wijslinks", "bed"],
                        "you jump your bike over ten buses": ["fiets", "bussen-10", "you:juich"], "and crash": ["poef"],
                        "do it again, i missed it": ["dad:telefoon", "!you:juich"], "at the zoo": ["leeuw"], "you climb in": ["you", "leeuw"],
                        "to hug the lion": ["you:armen-open", "leeuw"], "poof, back in bed": ["poef", "you:bed", "doden-3"],
                        "did you hug the lion again": ["mom:heupen", "you:bed", "leeuw"], "you fall asleep on the meeting table": ["you:tafel-slaap", "zzz"],
                        "not on my table": ["boss:wijslinks", "you:tafel-slaap"], "you try a rocket skateboard": ["skateboard", "you:juich"],
                        "poof, you respawn on the table": ["poef", "you:tafel", "tekst:RESPAWN: TABLE"], "right in your boss's meeting": ["boss", "teach", "you:tafel"],
                        "you again": ["boss:hoofdhanden", "you:tafel"], "you sleep in your own bed": ["you:bed", "zzz", "tekst:RESPAWN: BED"],
                        "skydive or volcano": ["vliegtuig", "vulkaan", "tekst:SKYDIVE OR VOLCANO?"]})
EIND_VRAAG = "SKYDIVE OR VOLCANO?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("SKYDIVE", W / 2, 320, 104, (120, 200, 255), p_), ("OR VOLCANO?", W / 2, 425, 92, (255, 140, 60), p_)]
    return k

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2); NU_T[0] = t
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("r-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t)
    figs = figuren(n, t_b)
    if bgn == "vergadering": WACHT.plaats("tafel", (0, 1305, 1080, 1755), op="beeld")
    # ---- voorwerpen achter / onder de mensen ----
    if n == "kamer":
        bed_kamer(img, t_b, dicht=t_b < 0.6); poef(img, 560, 900, t_b, 0.0, r=230, duur=1.9)
    if n == "kamer-op": WACHT.plaats("bed", (60, 660, 1010, 1250), op="beeld")
    if n == "skatepark":
        for k in range(10): ding(img, "bus", 370 + k * 60, 1380 + (k % 2) * 6, 380, "vloer", naam="bus")
        STAAT.add("bussen-10")
        if T_JUMP - 0.3 <= t_b < T_CRASH:
            x, y, g = fiets_pad(t_b); ding(img, "fiets", x, y + 40, 250, "beeld", hoek=-18 + 30 * g)
        if t_b >= T_CRASH - 0.05: poef(img, 880, 1300, t_b, T_CRASH - 0.05, r=190)
    if n == "zoo":
        ding(img, "leeuw", 760, 1640, 430, "vloer", spiegel=False)
        if t_b >= T_LPOEF - 0.05: poef(img, 560, 1400, t_b, T_LPOEF - 0.05, r=230)
    if n == "kamer2":
        bed_kamer(img, t_b, dicht=False); poef(img, 560, 900, t_b, T_TERUG, r=230, duur=0.9)
        if t_b >= Zs(I_MOM) - 0.05:                                # 8 dec (tekstwachter): mama denkt aan de leeuw -> denkwolkje met de leeuw
            p_ = ps.ease((t_b - Zs(I_MOM) + 0.05) / 0.35); d = ImageDraw.Draw(img); cx_, cy_ = 800, 470 + 8 * math.sin(t_b * 3); r_ = 170 * p_
            d.ellipse((cx_ - r_, cy_ - r_ * 0.85, cx_ + r_, cy_ + r_ * 0.85), fill=(255, 255, 255), outline=INK, width=6)
            for k, (px_, py_) in enumerate(((835, 700), (850, 745))):
                rr = 18 - 6 * k; d.ellipse((px_ - rr, py_ - rr, px_ + rr, py_ + rr), fill=(255, 255, 255), outline=INK, width=4)
            if p_ > 0.6: ding(img, "leeuw", cx_, cy_ + 115, 190, "beeld")
    if n == "vergadering" and t_b >= T_SLAAP:
        s = schaal("vergadering", "you", 1480, 0.85); liggend(img, "you", 250, 1352, s * 1.1, t_b, dicht=True); STAAT.add("you:tafel-slaap")
    if n == "straat" and T_RAKET <= t_b < T_CRASH2 + 0.1:              # vlam pas als de raket aangaat
        g = (t_b - T_RAKET) / max(0.4, T_CRASH2 - T_RAKET); x = 170 + 560 * g ** 1.3
        gloed(img, x - 150, 1520, 90, kl=(255, 170, 60), sterk=0.8)
    if n == "straat" and t_b >= T_CRASH2 - 0.05: poef(img, 790, 1350, t_b, T_CRASH2 - 0.05, r=200)
    if n == "vergadering2" and T_TAFEL <= t_b: poef(img, 540, 1180, t_b, T_TAFEL, r=220, duur=0.8)
    if n == "slot":
        liggend(img, "you", 270, 940, 1.45, t_b, dicht=True, deken=985)
        WACHT.plaats("bed", (50, 780, 1010, 1270), op="beeld"); STAAT.add("you:bed")
        if t_b >= T_VRAAG - 0.6:
            p_ = ps.ease((t_b - T_VRAAG + 0.6) / 0.4); d = ImageDraw.Draw(img)
            for (bx_, by_), dx_ in (((300, 680), -1), ((790, 680), 1)):
                r_ = 175 * p_; yb = by_ + 10 * math.sin(t_b * 3 + bx_)
                d.ellipse((bx_ - r_, yb - r_ * 0.8, bx_ + r_, yb + r_ * 0.8), fill=(255, 255, 255), outline=INK, width=6)
            for k, (px_, py_) in enumerate(((330, 810), (350, 845))):
                rr = 16 - 5 * k; d.ellipse((px_ - rr, py_ - rr, px_ + rr, py_ + rr), fill=(255, 255, 255), outline=INK, width=4)
            if p_ > 0.6:
                ding(img, "vliegtuig", 300, 690 + 10 * math.sin(t_b * 3 + 300), 250, "beeld")
                ding(img, "vulkaan", 790, 780 + 10 * math.sin(t_b * 3 + 790), 230, "beeld")
    koppen = teken(img, figs, t_b, nu)
    # ---- voorwerpen in de hand / onder de voeten (vóór de mensen) ----
    for naam, x, y, s, g, kijk_, loop in figs:
        S = s * ps.C[naam].get("groot", 1.0)
        if naam == "dad" and g == "telefoon": telefoon(img, naam, *rhand(naam, x, y, s, g), S, t_b)
        if n == "straat" and naam == "you": ding(img, "skateboard", x, y + 105 + (4 * math.sin(t_b * 30) if t_b >= T_RAKET else 0), 300, "beeld")
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        hud(img, t_b)
        sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
        if sp and sp in GEZ and GEB.get(sp) != "ligt": naamlabel(img, sp, t_b)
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
    """geen zoemer, geen watergeluid: plof bij elke poef, vonken bij het raketskateboard, ting als het respawnpunt verandert"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    plof = _fade(_drukste(_laad("plof"), 0.4)); vonk = _fade(_drukste(_laad("vonken"), 1.0)); ting = _fade(_drukste(_laad("ting"), 0.5))
    zet_(0.05, "plof", plof, 0.4, "poef"); zet_(T_CRASH, "plof", plof, 0.45, "poef"); zet_(T_LPOEF, "plof", plof, 0.45, "poef")
    zet_(T_TERUG + 0.05, "plof", plof, 0.35, "poef"); zet_(T_RAKET + 0.1, "vonken", vonk, 0.3, "skateboard"); zet_(T_CRASH2, "plof", plof, 0.45, "poef")
    zet_(T_TAFEL + 0.05, "plof", plof, 0.4, "poef"); zet_(T_RTAFEL, "ting", ting, 0.4, "you")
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
