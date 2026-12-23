"""What If It Was -40° on Christmas Morning?-short (23 dec 2026, market-doodle-automaat-2, account NIEUW), staand 1080x1920,
gebouwd op short-cadeaus/maak_short.py (alle wachters). Kerst over 2 dagen + winterkou-hype (HYPE-NU A: IFclock -40° 3,4 mln).
Opbouw (ladder): veranda (heet water wordt sneeuw) -> oprit (auto start niet, ijsblok, papa) -> achtertuin (kerstboom in een ijsklont)
-> dak (Santa's slee vastgevroren, Santa vraagt een föhn) -> wending: Santa door de schoorsteen naar binnen, warmt op bij de haard,
eet alle koekjes, blijft tot de lente (zak neer) -> slot: WOULD YOU LET SANTA STAY? + loop naar "Christmas morning".
Thermometer bovenin = de regel (-40°).
Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops, ImageFont, ImageFilter
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If It Was -40° on Christmas Morning? 🥶"
NAAM_MP4 = "short-kou"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["santa"] = dict(broek=(200, 40, 50), shirt=(210, 45, 55), haar=(245, 245, 245), kapsel="grijs", baard=True, groot=1.12)   # muts: kerstmuts() tekent hem op het hoofd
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
EIND = Z[-1][1] + 0.55   # 18 dec: korter naslot (short max 42 s)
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
LIJF = {"MOM": "mom", "DAD": "dad", "SANTA": "santa", "YOU": "you"}
NAAMTEKST = {"you": "YOU", "mom": "MOM", "dad": "DAD", "santa": "SANTA"}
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
        im = los(Image.open(HIER / "spr" / "afbeeldingen" / f"{n}.png"))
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
def schaal(bgn, naam, y, f=0.85):
    m = MAAT["r-kou-" + bgn]["maat"]; return f * m["k"] * (y - m["horizon"]) / (306 * ps.C[naam].get("groot", 1.0))
POS = json.loads((HIER / "pos.json").read_text(encoding="utf-8"))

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
HOEK = {"nee": (None, None), "wijslinks": (-100, None), "zwaai": (None, 150), "wijs": (None, 100), "vast": (None, 70), "duim": (None, 125),
        "hoofdhanden": (-172, 172), "armen-open": (-75, 75), "schrik": (-128, 128), "praat": (-25, 30), "heupen": (None, None)}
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
def lhand(naam, x, y, s, geb):
    h = _handen(naam, x, y, s, geb); return h[0][:2]

GROND = {}
def teken(img, figs, t, nu):                                # figs: (naam, x, y, s, gebaar, kijk, loop)
    for naam, x, y, s, geb, kijk, loop in figs:
        laag = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
        ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=luid(t, naam), knipper=(t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                    verbaasd=VERBAASD(naam, t), boos=BOOS(naam, t), gebaar=geb if loop is None else "rennen")
        laag = laag.resize((W, H), Image.LANCZOS)
        img.paste(laag, (0, 0), laag)
        S = s * ps.C[naam].get("groot", 1)
        GEZ[naam] = (*hoofd(naam, x, y, s), S); GEB[naam] = "rennen" if loop is not None else (("hoek" if isinstance(geb, tuple) else geb))
        WACHT.persoon(naam, GROND.get(naam, y), 306 * S)
        kx, ky = hoofd(naam, x, y, s); lijf = (x - 48 * S, y - 197 * S, x + 48 * S, y - 92 * S)
        FW.figuur(naam, laag, (kx, ky, 60 * S), lijf, _handen(naam, x, y, s, geb if loop is None else "rennen"), kleur=ps.C[naam]["shirt"], diepte=y)
from figuurwachter import Figuurwachter
FW = Figuurwachter()


# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_COOL, I_AUTO, I_DAD = zi("Christmas morning"), zi("Whoa"), zi("Dad tries"), zi("Not on")
I_TUIN, I_DAK, I_FOHN, I_SCHOOR, I_MOM, I_LENTE, I_SLOT = zi("In the backyard"), zi("Up on the roof"), zi("Does anybody"), zi("So Santa"), zi("He ate"), zi("His sleigh"), zi("Would you")
def Zs(i): return Z[i][0] - 0.1
T_MIN40 = kw(I_OPEN, "minus", -0.2); T_GOOI = 0.15; T_SNEEUW = kw(I_OPEN, "snow", -0.45)   # 23 dec: beeld 1 = het water is al in de lucht
T_START = kw(I_AUTO, "start", -0.25); T_IJS = kw(I_AUTO, "frozen", -0.3)
T_BOOMIJS = kw(I_TUIN, "now", -0.2)   # 23 dec: ijs al bij "now", anders te kort in beeld
T_SLEE = kw(I_DAK, "frozen", -0.3)
T_KLIM = kw(I_SCHOOR, "climbs", -0.2); T_WARM = kw(I_SCHOOR, "warms", -0.2)
T_ATE = kw(I_MOM, "ate", -0.15)
I_IN = zi("So Santa is"); T_ZAK = kw(I_IN, "moving", -0.25)
T_VRAAG = Zs(I_SLOT) + 0.05
SC = [dict(t=0, naam="veranda"), dict(t=Zs(I_AUTO), naam="oprit"), dict(t=Zs(I_TUIN), naam="tuin"), dict(t=Zs(I_DAK), naam="dak"),
      dict(t=Zs(I_SCHOOR), naam="kamer"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"veranda": "veranda", "oprit": "oprit", "tuin": "tuin", "dak": "dak", "kamer": "kamer", "slot": "kamer"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
def VERBAASD(naam, t):
    if naam == "you" and T_SNEEUW <= t < Zs(I_AUTO): return True
    if naam == "dad" and T_IJS <= t < Zs(I_DAD): return True
    if naam == "santa" and T_SLEE <= t < Zs(I_SCHOOR): return True
    if naam == "mom" and T_ATE <= t: return True
    return False
def BOOS(naam, t):
    if naam == "dad" and Zs(I_DAD) <= t: return True
    return False

# ---------- thermometer (de regel) ----------
def graden(t):
    return -40   # 23 dec: de regel staat vanaf beeld 1 in beeld
def hud(img, t):
    d = ImageDraw.Draw(img); p = ps.ease(t / 0.35); g = graden(t)
    y0 = 40 - (1 - p) * 320; bx = (60, y0, W - 60, y0 + 190)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 28, fill=(0, 0, 0)); d.rounded_rectangle(bx, 28, fill=(30, 60, 110), outline=INK, width=6)
    # thermometer-icoon
    tx = bx[0] + 85; d.rounded_rectangle((tx - 18, bx[1] + 28, tx + 18, bx[1] + 140), 18, fill=(255, 255, 255), outline=INK, width=5)
    d.ellipse((tx - 32, bx[1] + 118, tx + 32, bx[1] + 178), fill=(90, 180, 255), outline=INK, width=5)
    d.rectangle((tx - 8, bx[1] + 108 if g is not None else bx[1] + 60, tx + 8, bx[1] + 130), fill=(90, 180, 255))
    d.text((bx[0] + 165, bx[1] + 60), "CHRISTMAS MORNING", font=font(FB, 40), fill=(255, 215, 80), anchor="lm", stroke_width=3, stroke_fill=INK)
    tekst = "-40°" if g is not None else "..."; flits_ = g is not None and t - T_MIN40 < 0.6 and int(t * 8) % 2 == 0
    d.text((bx[0] + 165, bx[1] + 128), tekst, font=font(FB, 84), fill=(150, 220, 255) if not flits_ else (255, 255, 255), anchor="lm", stroke_width=4, stroke_fill=INK)
    for k in range(3):                                                         # sneeuwvlokjes rechts
        fx, fy = bx[2] - 70 - k * 95, bx[1] + 128 + 10 * math.sin(t * 2 + k)
        for a in range(3):
            r = math.radians(a * 60); d.line((fx - 26 * math.cos(r), fy - 26 * math.sin(r), fx + 26 * math.cos(r), fy + 26 * math.sin(r)), fill=(255, 255, 255), width=6)
    SCHERM.append("CHRISTMAS MORNING"); SCHERM.append(tekst); STAAT.add("hud"); WACHT.plaats("hud", bx, op="beeld")
    if g is not None: STAAT.add("min40")
BELLEN = []; HUDBOX = []

# ---------- scènes: wie staat waar ----------
def figuren(n, t):
    GROND.clear(); uit = []
    if n == "veranda":
        x, y = POS["jij_veranda"]
        g = ("hoek", -20, 150) if t < Zs(I_COOL) else "armen-open"   # 23 dec: arm blijft omhoog zolang de mok er is, zodat de boog uit de mok komt
        uit.append(("you", x, y, schaal("veranda", "you", y), g, -0.4, None))
    if n == "oprit":
        x, y = POS["papa_oprit"]
        g_d = ("hoek", -20, 100) if t < T_IJS else ("hoofdhanden" if t < Zs(I_DAD) else "armen-open")
        uit.append(("dad", x, y, schaal("oprit", "dad", y), g_d, 0.4, None))
    if n == "dak":
        x, y = POS["santa_dak"]; uit.append(("santa", x, y, schaal("dak", "santa", y), "armen-open" if Zs(I_FOHN) <= t else ("hoek", -16, 30), 0.4, None))
    if n in ("kamer", "slot") and (n == "slot" or t >= T_KLIM):
        sx, sy = santa_kamer(t); GROND["santa"] = POS["haard_vloer"]
        g_s = ("hoek", -60, 60) if T_WARM <= t < Zs(I_MOM) else ("duim" if Zs(I_LENTE) <= t else ("hoek", -16, 30))
        if n == "kamer" and t < T_WARM: g_s = ("hoek", -30, 30)
        uit.append(("santa", sx, sy, schaal("kamer", "santa", POS["haard_vloer"]), g_s, 0.3, None))
        if n == "kamer" and t >= Zs(I_MOM) - 0.4:
            x, y = POS["mama_kamer"]; uit.append(("mom", x, y, schaal("kamer", "mom", y), "wijslinks", -0.5, None))
    return uit
def santa_kamer(t):
    """Santa valt uit de schoorsteen (van boven de haard) naar de vloer voor de haard"""
    x, vloer = POS["santa_kamer"]
    if t < T_KLIM: return x, -400
    g = min(1.0, (t - T_KLIM) / 0.7)
    return x, POS["haard_top"] + (vloer - POS["haard_top"]) * g * g

# ---------- tekeningen ----------
def ijsblok(img, box, g=1.0, naam="ijsblok", op="vloer"):
    """doorzichtig blauw ijsblok over box (x0,y0,x1,y1); g = hoe ver het is gegroeid (0..1, van onder naar boven)"""
    if g <= 0: return
    x0, y0, x1, y1 = box; top = y1 - (y1 - y0) * min(1.0, g)
    laag = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
    d.rounded_rectangle((x0, top, x1, y1), 26, fill=(170, 225, 255, 150), outline=(60, 120, 180, 255), width=7)
    d.line((x0 + 30, top + 30, x0 + 30, y1 - 40), fill=(255, 255, 255, 200), width=10)
    d.line((x0 + 55, top + 30, x0 + 55, top + (y1 - top) * 0.4), fill=(255, 255, 255, 160), width=6)
    d.polygon([(x1 - 60, top + 20), (x1 - 25, top + 20), (x1 - 80, top + 120)], fill=(255, 255, 255, 140))
    if g >= 1:
        for k in range(5):                                                  # ijspegels aan de onderkant van de bovenrand
            px = x0 + 50 + k * (x1 - x0 - 100) / 4; d.polygon([(px - 14, top + 4), (px + 14, top + 4), (px, top + 60)], fill=(225, 245, 255, 220), outline=(60, 120, 180, 255))
    img.paste(laag, (0, 0), laag)
    WACHT.plaats(naam, (x0, top, x1, y1), op=op); STAAT.add(naam)
def stoom(img, x, y, t):
    d = ImageDraw.Draw(img)
    for k in range(3):
        f = (t * 0.8 + k / 3) % 1; yy = y - f * 120; a = int(255 * (1 - f))
        d.arc((x - 30 + k * 18, yy - 40, x + 10 + k * 18, yy), 90, 270, fill=(255, 255, 255), width=6)
    STAAT.add("stoom")
def waterboog(img, hx, hy, t):
    """het hete water vliegt in een boog uit de mok en wordt in de lucht sneeuw"""
    g = (t - T_GOOI) / 0.9
    if g < 0: return
    d = ImageDraw.Draw(img); doel = POS["sneeuwwolk"]; rng = np.random.default_rng(3)
    for k in range(26):
        f = k / 25
        if f > g: break
        px = hx + (doel[0] - hx) * f + rng.uniform(-10, 10); py = hy + (doel[1] - hy) * f - math.sin(math.pi * f) * 260 + rng.uniform(-10, 10)
        sneeuw_ = t >= T_SNEEUW or f > 0.55
        if sneeuw_:
            r = 10 + 8 * f; d.ellipse((px - r, py - r, px + r, py + r), fill=(255, 255, 255), outline=(170, 200, 230), width=2)
        else:
            d.ellipse((px - 9, py - 9, px + 9, py + 9), fill=(90, 170, 240), outline=(40, 90, 160), width=2)
    STAAT.add("water-boog")
    if t >= T_SNEEUW - 0.1:
        sneeuwwolk(img, t)
def sneeuwwolk(img, t):
    """witte poederwolk + dwarrelende sneeuw op de plek waar het water was"""
    d = ImageDraw.Draw(img); cx, cy = POS["sneeuwwolk"]; g = min(1.0, (t - T_SNEEUW + 0.1) / 0.5)
    rng = np.random.default_rng(7)
    for k in range(9):
        a = k / 9 * 2 * math.pi; r = 60 + 50 * g
        bx_, by_ = cx + math.cos(a) * r * 0.9, cy + math.sin(a) * r * 0.5; rr = 50 + 30 * g
        d.ellipse((bx_ - rr, by_ - rr, bx_ + rr, by_ + rr), fill=(250, 252, 255), outline=(180, 205, 235), width=3)
    for k in range(40):
        fx = cx + rng.uniform(-260, 260); val = (t - T_SNEEUW) * rng.uniform(120, 220) + rng.uniform(0, 300)
        fy = cy + val % 650; r = rng.uniform(5, 10)
        d.ellipse((fx - r, fy - r, fx + r, fy + r), fill=(255, 255, 255), outline=(170, 200, 230), width=1)
    WACHT.plaats("sneeuw", (cx - 260, cy - 120, cx + 260, cy + 650), op="beeld"); STAAT.add("sneeuw")
def kerstboom(img, x, vloer, h=480, b=300):
    d = ImageDraw.Draw(img); d.rectangle((x - 22, vloer - 60, x + 22, vloer), fill=(120, 72, 40), outline=INK, width=5)
    for k, (yb, br) in enumerate(((vloer - 54, b), (vloer - 54 - h * 0.28, b * 0.78), (vloer - 54 - h * 0.52, b * 0.55))):
        top = yb - h * 0.42
        d.polygon([(x - br / 2, yb), (x + br / 2, yb), (x, top)], fill=(40, 110, 70), outline=INK, width=6)
        d.line((x - br / 2 + 10, yb - 4, x + br / 2 - 10, yb - 4), fill=(255, 255, 255), width=8)                # sneeuwrand
    for (dx, dy, kl) in ((-60, -110, (240, 70, 70)), (50, -180, (255, 215, 80)), (-25, -260, (90, 170, 240)), (65, -95, (255, 215, 80)), (10, -330, (240, 70, 70))):
        d.ellipse((x + dx - 14, vloer + dy - 14, x + dx + 14, vloer + dy + 14), fill=kl, outline=INK, width=3)
    st = vloer - 54 - h * 0.52 - h * 0.42; d.regular_polygon((x, st, 30), 5, fill=(255, 215, 80), outline=INK)
    WACHT.plaats("boom", (x - b / 2, st - 30, x + b / 2, vloer), op="gazon"); STAAT.add("boom")
    return (x - b / 2 - 40, st - 60, x + b / 2 + 40, vloer + 10)
def slee(img, x, vloer, breed=520, op="dak"):
    """Santa's slee (zelf getekend): rode bak op gouden glijders, zak cadeaus erin"""
    d = ImageDraw.Draw(img); s = breed / 520
    def P(a, b): return (x + a * s, vloer + b * s)
    d.line([P(-260, -10), P(220, -10)], fill=(220, 170, 40), width=int(14 * s)); d.arc([P(180, -70), P(280, 0)], 270, 90, fill=(220, 170, 40), width=int(14 * s))
    for a in (-170, 110): d.line([P(a, -10), P(a, -60)], fill=(220, 170, 40), width=int(12 * s))
    d.polygon([P(-250, -60), P(170, -60), P(210, -150), P(150, -200), P(-180, -200), P(-250, -260), P(-270, -140)], fill=(160, 30, 45), outline=INK)
    d.line([P(-250, -60), P(170, -60), P(210, -150), P(150, -200), P(-180, -200), P(-250, -260), P(-270, -140), P(-250, -60)], fill=INK, width=int(7 * s))
    d.line([P(-220, -110), P(160, -110)], fill=(255, 215, 80), width=int(10 * s))
    d.ellipse([P(-150, -330), P(60, -170)], fill=(150, 100, 60), outline=INK, width=int(7 * s))                       # zak
    for (a, b_, kl) in ((-120, -250, (70, 170, 90)), (-30, -290, (60, 140, 220))):
        d.rounded_rectangle([P(a, b_), P(a + 70, b_ + 70)], 8, fill=kl, outline=INK, width=int(5 * s))
    box = (x - 280 * s, vloer - 330 * s, x + 290 * s, vloer); WACHT.plaats("slee", box, op=op); STAAT.add("slee"); return box
def bord(img, x, vloer, vol):
    d = ImageDraw.Draw(img); d.ellipse((x - 90, vloer - 34, x + 90, vloer + 6), fill=(250, 250, 250), outline=INK, width=6)
    if vol:
        for k, dx in enumerate((-45, 0, 45, -22, 22)):
            yy = vloer - 30 - (18 if k > 2 else 0); d.ellipse((x + dx - 28, yy - 16, x + dx + 28, yy + 12), fill=(200, 140, 70), outline=INK, width=4)
            d.ellipse((x + dx - 6, yy - 6, x + dx + 2, yy + 2), fill=(70, 40, 30))
        STAAT.add("koekjes")
    else:
        for dx, dy in ((-40, -18), (10, -22), (35, -14), (-10, -12)): d.ellipse((x + dx - 6, vloer + dy - 5, x + dx + 6, vloer + dy + 5), fill=(200, 140, 70))
        STAAT.add("bord-leeg")
    WACHT.plaats("bord", (x - 90, vloer - 80, x + 90, vloer + 6), op="vloer"); STAAT.add("bord")
def zak(img, x, vloer, t):
    """Santa zet zijn grote zak neer: hij trekt in"""
    g = min(1.0, (t - T_ZAK) / 0.4)
    if g < 0: return
    y = vloer - (1 - g) ** 2 * 500; d = ImageDraw.Draw(img)
    d.ellipse((x - 120, y - 250, x + 120, y), fill=(150, 100, 60), outline=INK, width=7)
    d.polygon([(x - 40, y - 240), (x + 40, y - 240), (x + 60, y - 300), (x - 60, y - 300)], fill=(150, 100, 60), outline=INK)
    d.line((x - 45, y - 245, x + 45, y - 245), fill=(170, 20, 40), width=12)
    WACHT.plaats("zak", (x - 120, y - 300, x + 120, y), op="vloer"); STAAT.add("zak")

def vuur(img, t):
    """vlammen in de haard (bewegen)"""
    d = ImageDraw.Draw(img); cx, vl = 540, 1150
    for k, (dx, h, kl) in enumerate(((-90, 150, (255, 160, 40)), (0, 210, (255, 190, 50)), (85, 160, (255, 160, 40)), (-40, 110, (255, 230, 110)), (40, 120, (255, 230, 110)))):
        hh = h * (0.85 + 0.15 * math.sin(t * 9 + k * 1.7)); w = 60 + (h > 140) * 25
        d.polygon([(cx + dx - w, vl), (cx + dx + w, vl), (cx + dx + 10 * math.sin(t * 7 + k), vl - hh)], fill=kl, outline=(120, 40, 20))
    STAAT.add("vuur")
def sneeuwval(img, t, n=45):
    """vallende sneeuw over het hele beeld (beweging)"""
    d = ImageDraw.Draw(img); rng = np.random.default_rng(11)
    for k in range(n):
        x0 = rng.uniform(0, W); v = rng.uniform(80, 160); y = (rng.uniform(0, H) + t * v) % H; x = x0 + 20 * math.sin(t * 1.5 + k)
        r = rng.uniform(4, 9); d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
def kerstmuts(img, naam, x, y, s, t):
    """23 dec: echte kerstmuts (rode punt, witte rand, pompon) óp het hoofd van Santa (hoedwachter: rand sluit aan op de bovenkant van het hoofd)"""
    S = s * ps.C[naam].get("groot", 1.0); hx, hy = hoofd(naam, x, y, s); d = ImageDraw.Draw(img); zw = 6 * math.sin(t * 3)
    tip = (hx + 78 * S + zw, hy - 105 * S)
    d.polygon([(hx - 56 * S, hy - 36 * S), (hx + 56 * S, hy - 36 * S), (hx + 40 * S, hy - 95 * S), tip], fill=(170, 20, 40), outline=INK)
    d.line([(hx - 56 * S, hy - 36 * S), (hx - 10 * S, hy - 110 * S), (hx + 40 * S, hy - 95 * S), tip], fill=INK, width=max(3, int(5 * S)))
    d.polygon([(hx - 56 * S, hy - 36 * S), (hx - 10 * S, hy - 110 * S), (hx + 40 * S, hy - 95 * S), tip, (hx + 56 * S, hy - 36 * S)], fill=(170, 20, 40))
    d.rounded_rectangle((hx - 66 * S, hy - 52 * S, hx + 66 * S, hy - 22 * S), int(14 * S), fill=(250, 250, 250), outline=INK, width=max(3, int(5 * S)))
    r = 16 * S; d.ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r), fill=(250, 250, 250), outline=INK, width=max(2, int(4 * S)))
    STAAT.add("kerstmuts"); WACHT.plaats("kerstmuts", (hx - 66 * S, hy - 110 * S, tip[0] + r, hy - 22 * S), op=f"aan:{naam}", punt=(hx, hy - 40 * S))
def gedachte(img, t):
    """23 dec: tekstwachter 'sleigh' in de kamer: denkwolk boven Santa met de bevroren slee"""
    g = ps.ease((t - Zs(I_LENTE)) / 0.3)
    if g <= 0: return
    d = ImageDraw.Draw(img); cx, cy, r = 770, 760, 175 * g
    for (dx, dy, rr) in ((-0.55, 0.85, 0.16), (-0.75, 1.15, 0.09)):
        d.ellipse((cx + dx * 175 - rr * 175, cy + dy * 175 - rr * 175, cx + dx * 175 + rr * 175, cy + dy * 175 + rr * 175), fill=(255, 255, 255), outline=INK, width=5)
    d.ellipse((cx - r * 1.2, cy - r, cx + r * 1.2, cy + r), fill=(255, 255, 255), outline=INK, width=6)
    if g >= 0.9:
        sb = slee(img, cx, cy + 70, breed=230, op="beeld"); ijsblok(img, (sb[0] - 12, sb[1] - 18, sb[2] + 12, sb[3] + 6), 1.0, naam="slee-ijs", op="beeld")
    WACHT.plaats("denkwolk", (cx - r * 1.2, cy - r, cx + r * 1.2, cy + r), op="beeld"); STAAT.add("denkwolk")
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
        vorige = k; zm = zm + min(0.08, (t - t_shot) * 0.05)
        CAMTRACK.append((cx + math.sin(t * 1.3) * 24, cy + math.sin(t * 0.9) * 20, zm))
_maak_track()
def crop_bij(t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    x0 = min(max(0, cx - bw / 2), W - bw); y0 = min(max(0, cy - bh / 2), H - bh); return (x0, y0, x0 + bw, y0 + bh)
def cam(img, t):
    cx, cy, zm = CAMTRACK[min(len(CAMTRACK) - 1, int(t * FPS))]; bw, bh = W / zm, H / zm
    CROP[0] = crop_bij(t); x0, y0 = CROP[0][:2]
    return img.crop((int(x0), int(y0), int(x0 + bw), int(y0 + bh))).resize((W, H), Image.LANCZOS)

FLITS = [(SC[i]["t"], (255, 255, 255)) for i in range(1, len(SC) - 1)] + [(T_IJS, (200, 240, 255)), (T_BOOMIJS, (200, 240, 255)), (Zs(I_SLOT), (20, 30, 90))]
def flits(img, t):
    for t0, kl in FLITS:
        g = (t - t0) / 0.2
        if 0 <= g < 1: img = Image.blend(img, Image.new("RGB", img.size, kl), 0.6 * (1 - g))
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

ZIE = {"water": ["mok", "water-boog"], "snow": ["sneeuw"], "car": ["auto"], "ice": ["ijsblok", "boomijs", "slee-ijs"], "tree": ["boom"],
       "roof": ["dak"], "sleigh": ["slee"], "chimney": ["schoorsteen"], "fireplace": ["haard"], "cookies": ["bord"], "forty": ["hud"],
       "christmas": ["boom", "hud", "slee", "santa"], "backyard": ["tuin"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"it's minus forty": ["min40"], "the hot water you throw outside": ["water-boog", "mok"], "turns to snow": ["sneeuw"],
                        "whoa cool": ["you", "sneeuw"], "dad tries to start the car": ["auto-schud", "dad"], "frozen inside a block of ice": ["ijsblok"],
                        "not on christmas": ["dad:armen-open", "ijsblok"], "the christmas tree is now one giant ice cube": ["boomijs"],
                        "santa's sleigh is frozen solid": ["slee-ijs"], "does anybody here have a hair dryer": ["santa:armen-open"],
                        "santa climbs down the chimney": ["santa-valt"], "warms up in front of your fireplace": ["santa:hoek", "haard"],
                        "he ate all the cookies": ["bord-leeg", "mom:wijslinks"], "santa is moving in": ["zak"],
                        "would you let santa stay": ["tekst:LET SANTA STAY", "santa"], "send him back outside": ["tekst:OUTSIDE?"]})
EIND_VRAAG = "LET SANTA STAY OR SEND HIM OUTSIDE?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("LET SANTA STAY", W / 2, 360, 100, (255, 255, 255), p_), ("OR SEND HIM", W / 2, 480, 96, (255, 215, 80), p_), ("OUTSIDE?", W / 2, 590, 108, (255, 215, 80), p_)]
    if n == "kamer" and t >= T_ZAK:
        k += [("UNTIL SPRING", W / 2, 400, 84, (150, 230, 150), ps.pop((t - T_ZAK) / 0.3))]
    return k

STAAT = set()
def ding(img, n, cx, voet, breed, op, naam=None, spiegel=False, hoek=0, punt=None, voor=False):
    s_ = sprite(n, breed, spiegel)
    if hoek: s_ = s_.rotate(hoek, expand=True, resample=Image.BICUBIC)
    box = (cx - s_.width / 2, voet - s_.height, cx + s_.width / 2, voet)
    WACHT.plaats(naam or n, box, op=op, punt=punt, voor=voor)
    img.paste(s_, (int(box[0]), int(box[1])), s_); STAAT.add(naam or n); return box
def vast_in(img, n, naam, x, y, s, g, breed, links=False):
    S = s * ps.C[naam].get("groot", 1.0); hx, hy = (lhand if links else rhand)(naam, x, y, s, g); s_ = sprite(n, breed * S)
    box = (hx - s_.width / 2, hy - s_.height * 0.6, hx + s_.width / 2, hy + s_.height * 0.4)
    img.paste(s_, (int(box[0]), int(box[1])), s_)
    WACHT.plaats(n, box, op=f"hand:{naam}", punt=(hx, hy), voor=True); FW.vast(naam, n, box, [(hx, hy)]); STAAT.add(n); return box
def naamlabel(img, naam, t):
    if naam not in GEZ: return
    x, y, S = GEZ[naam]; tekst = NAAMTEKST[naam]
    cx0, cy0, cx1, cy1 = CROP[0]; zm = W / (cx1 - cx0); X = (x - cx0) * zm; Y = (y - 165 * S - cy0) * zm
    f = font(FB, 42); d = ImageDraw.Draw(img); b = d.textbbox((0, 0), tekst, font=f); w_ = b[2] - b[0] + 34
    X = min(max(X, w_ / 2 + 20), W - w_ / 2 - 20); Y = max(Y, 380)
    d.rounded_rectangle((X - w_ / 2, Y - 32, X + w_ / 2, Y + 28), 18, fill=(255, 255, 255), outline=INK, width=4)
    d.text((X, Y - 2), tekst, font=f, fill=INK, anchor="mm"); SCHERM.append(tekst); LABELS.append((naam, (X - w_ / 2, Y - 32, X + w_ / 2, Y + 28)))


# ---------- frame ----------
def frame(t):
    t_b = min(t, Z[-1][1] + 1.2)
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("r-kou-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); HUDBOX.clear(); FW.begin(t); BELLEN.clear()
    if n == "slot": img = Image.blend(img, Image.new("RGB", img.size, (10, 14, 50)), 0.5)
    if n == "tuin": STAAT.add("tuin")
    if n == "dak": STAAT.add("dak"); STAAT.add("schoorsteen")
    if n in ("kamer", "slot"): STAAT.add("haard"); STAAT.add("schoorsteen")
    if n == "oprit":
        ax, avl = POS["auto"]; schud = math.sin(t_b * 70) * 6 if T_START <= t_b < T_IJS else 0
        box = ding(img, "auto", ax + schud, avl, POS["auto_breed"], "oprit", naam="auto")
        if T_START <= t_b < T_IJS:
            STAAT.add("auto-schud"); d_ = ImageDraw.Draw(img)                                 # rookwolkje uit de uitlaat
            for k in range(3):
                f = ((t_b - T_START) * 1.5 + k / 3) % 1; rx, ry = box[0] - 20 - f * 120, box[3] - 50 - f * 60; r = 20 + 30 * f
                d_.ellipse((rx - r, ry - r, rx + r, ry + r), fill=(200, 200, 205), outline=(140, 140, 150), width=3)
        if t_b >= T_IJS: ijsblok(img, (box[0] - 30, box[1] - 60, box[2] + 30, box[3] + 10), (t_b - T_IJS) / 0.5, naam="ijsblok")
    if n == "tuin":
        x, vl = POS["boom"]; bb = kerstboom(img, x, vl)
        if t_b >= T_BOOMIJS: ijsblok(img, bb, (t_b - T_BOOMIJS) / 0.5, naam="boomijs")
        sneeuwval(img, t_b)
    if n == "dak":
        x, vl = POS["slee"]; sb = slee(img, x, vl)
        if t_b >= T_SLEE: ijsblok(img, (sb[0] - 20, sb[1] - 40, sb[2] + 20, sb[3] + 10), (t_b - T_SLEE) / 0.5, naam="slee-ijs")
    if n in ("kamer", "slot"):
        vuur(img, t_b); bx_, bvl = POS["bord"]; bord(img, bx_, bvl, vol=t_b < T_ATE)
        if n == "kamer" or t_b >= T_ZAK: zak(img, POS["zak"][0], POS["zak"][1], t_b)
        if n == "kamer" and t_b < Zs(I_SLOT): gedachte(img, t_b)
    if n in ("veranda", "oprit", "dak"): sneeuwval(img, t_b, n=55)   # 23 dec: poort BEWEGING (meer beweging in beeld)
    figs = figuren(n, t_b)
    teken(img, figs, t_b, nu)
    for naam, x, y, s, g, kijk_, loop in figs:
        if naam == "you" and n == "veranda":
            if t_b < Zs(I_COOL):   # 23 dec: mok blijft in de hand tot het eind van zin 1 (momentwachter)
                vast_in(img, "mok", "you", x, y, s, g, 70); STAAT.add("mok")
                hx, hy = rhand("you", x, y, s, g); stoom(img, hx, hy - 50, t_b)
            hx, hy = rhand("you", x, y, s, ("hoek", -20, 150))
            waterboog(img, hx, hy - 30, t_b)
        if naam == "santa": kerstmuts(img, naam, x, y, s, t_b)
        if naam == "santa" and n == "kamer" and T_KLIM <= t_b < T_KLIM + 0.75: STAAT.add("santa-valt")
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    if TEKST_AAN:
        if n != "slot": hud(img, t_b)
        sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
        if sp and sp in GEZ: naamlabel(img, sp, t_b)
        for s, x, y, m, kl, sch in koppen_nu(t_b): kop(img, s, x, y, m, kl, sch)
        if t_b >= T_VRAAG: EINDTEKSTEN.add(EIND_VRAAG); SCHERM.append(EIND_VRAAG)
        if t <= Z[-1][1] + 0.3: ondertitel(img, t)
    img = flits(img, t_b)
    WACHT.einde(gezichten={k_: (v[0], v[1] + 60 * v[2], 60 * v[2]) for k_, v in GEZ.items()})
    TW.zie(t, nu_i(t), voorwerpen=list(WACHT.dit_frame) + HUDBOX + [(x_, (0, 0, W, H)) for x_ in ("tuin", "dak", "schoorsteen", "haard", "hud", "mok", "sneeuw") if x_ in STAAT],
           teksten=list(SCHERM), koppen={k_: (v[0], v[1] + 60 * v[2]) for k_, v in GEZ.items()}, gebaren=dict(GEB), crop=CROP[0])
    MW.zie(t, STAAT | {x[0] for x in WACHT.dit_frame} | {f"{k_}:{g_}" for k_, g_ in GEB.items() if isinstance(g_, str)} | {"tekst:" + x for x in SCHERM} | set(GEZ))
    return img

GELUIDEN = []
def geluid():
    """geen zoemer, geen watergeluid: ting bij de thermometer, klik bij de sleutel, ting bij het ijs, plof bij Santa, hap bij de koekjes"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    ting = _fade(_drukste(_laad("ting"), 0.5)); klik = _fade(_drukste(_laad("klik"), 0.3)); plof = _fade(_drukste(_laad("plof"), 0.4)); hap = _fade(_drukste(_laad("hap"), 0.5))
    zet_(T_MIN40, "ting", ting, 0.35, "hud")
    zet_(T_START, "klik", klik, 0.4, "auto")
    zet_(T_IJS, "ting", ting, 0.35, "ijsblok")
    zet_(T_BOOMIJS, "ting", ting, 0.35, "boomijs")
    zet_(T_SLEE, "ting", ting, 0.35, "slee-ijs")
    zet_(T_KLIM + 0.55, "plof", plof, 0.4, "santa")
    zet_(T_ATE, "hap", hap, 0.35, "bord")
    zet_(T_ZAK + 0.3, "plof", plof, 0.35, "zak")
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
