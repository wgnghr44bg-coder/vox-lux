"""What If You Could Understand Every Language?-short (14 dec 2026, market-doodle-automaat-2, account nieuw), staand 1080x1920,
gebouwd op short-schermtijd/maak_short.py (alle wachters).
Opbouw (toppers + rustige doorlopende lijn, les 7 dec): kapper (Italiaans: 'alles eraf', tondeuse valt) -> restaurant (Spaans: oude vis, ober rent weg)
-> park (Koreaans: shirt binnenstebuiten, oma schrikt) -> taxi (Russisch: omweg, chauffeur draait om) -> tuin-diner (Japans: lasagne = karton,
papa antwoordt in het Japans) -> wending: papa verstaat ook alle talen -> slot: LANGUAGES OR ANIMALS? + loop.
Vreemde talen: de stem is wat JIJ hoort (Engels); in beeld een tekstballon in de echte taal + taalnaam.
5 nieuwe decors + 5 voorwerpen (ComfyUI, lokaal). Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops, ImageFont
from functools import lru_cache
_TT = lru_cache(maxsize=64)(lambda p, m: ImageFont.truetype(p, max(8, int(m))))
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If You Could Understand Every Language? 🗣️"
NAAM_MP4 = "short-talen"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["barber"] = dict(ps.C["fdad"], shirt=(60, 135, 160), broek=(40, 40, 50))
ps.C["waiter"] = dict(ps.C["friend"], shirt=(40, 95, 65), broek=(30, 30, 35))
ps.C["granny"] = dict(ps.C["teach"], shirt=(150, 90, 170))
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
EIND = Z[-1][1] + 1.0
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
LIJF = {"YOU": "you", "DAD": "dad", "BARBER": "barber", "WAITER": "waiter", "GRANNY": "granny", "DRIVER": "driver"}
NAAMTEKST = {"you": "YOU", "dad": "DAD", "barber": "BARBER", "waiter": "WAITER", "granny": "GRANNY", "driver": "TAXI DRIVER"}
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
def schaal(bgn, naam, y, f=0.92):
    m = MAAT["r-talen-" + bgn]["maat"]; return f * m["k"] * (y - m["horizon"]) / (306 * ps.C[naam].get("groot", 1.0))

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
        "armen-open": (-75, 75), "schrik": (-128, 128), "schouders": (-60, 60), "praat": (-25, 30), "heupen": (None, None), "denk": (None, -116)}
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
        hx, hy = ps.poppetje(d, naam, x, y, s, t, loop=loop, kijk=kijk, mond=luid(t, naam),
                             knipper=(t + hash(naam) % 7 * 0.4) % 3.4 < 0.13,
                             verbaasd=VERBAASD(naam, t), boos=BOOS(naam, t), gebaar=geb if loop is None else "rennen")
        laag = laag.resize((W, H), Image.LANCZOS)
        if naam in KNIP:
            a_ = np.asarray(laag).copy(); a_[int(KNIP[naam]):, :, 3] = 0; laag = Image.fromarray(a_)
        img.paste(laag, (0, 0), laag)
        koppen[naam] = (hx, hy); S = s * ps.C[naam].get("groot", 1)
        GEZ[naam] = (*hoofd(naam, x, y, s), S); GEB[naam] = "rennen" if loop is not None else (("hoek" if isinstance(geb, tuple) else geb))
        WACHT.persoon(naam, GROND.get(naam, y), 306 * S)
        kx, ky = hoofd(naam, x, y, s); lijf = (x - 48 * S, y - 197 * S, x + 48 * S, min(y - 92 * S, KNIP.get(naam, 9999)))
        FW.figuur(naam, laag, (kx, ky, 60 * S), lijf, _handen(naam, x, y, s, geb if loop is None else "rennen"), kleur=ps.C[naam]["shirt"], diepte=y)
        if naam == "you":                                                    # shirt binnenstebuiten: wit labeltje steekt uit bij de nek (hele dag)
            dd = ImageDraw.Draw(img); lx, ly = x + 6 * S, y - 130 * S
            dd.rectangle((lx, ly, lx + 13 * S, ly + 17 * S), fill=(255, 255, 255), outline=INK, width=max(2, int(3 * S)))
            STAAT.add("label-shirt"); WACHT.plaats("label-shirt", (lx, ly, lx + 13 * S, ly + 17 * S), op="hand:you", punt=(lx, ly), voor=True)
    return koppen
from figuurwachter import Figuurwachter
FW = Figuurwachter()

# ---------- tijden ----------
def zi(tekst): return next(i for i, z in enumerate(Z) if z[2].startswith(tekst))
I_OPEN, I_BARB, I_IT, I_WAIT, I_ES = zi("Starting today"), zi("He won't"), zi("You answer"), zi("Give him"), zi("You reply")
I_GRAN, I_KO, I_DRV, I_RU = zi("His shirt"), zi("You thank"), zi("Tourist?"), zi("You answer in Russian")
I_DIN, I_DAD, I_TWIST, I_SLOT = zi("At dinner"), zi("Then cook"), zi("Turns out"), zi("Would you")
def Zs(i): return Z[i][0] - 0.1
T_VAL = kw(I_IT, "drops", -0.05); T_REN = kw(I_ES, "sprints", -0.1); T_GASP = kw(I_KO, "gasps", -0.1)
T_OM = kw(I_RU, "turns", -0.05); T_TALEN = kw(I_TWIST, "understand", -0.2); T_VRAAG = kw(I_SLOT, "would", -0.1)
SC = [dict(t=0, naam="kapper"), dict(t=Zs(I_WAIT), naam="restaurant"), dict(t=Zs(I_GRAN), naam="park"), dict(t=Zs(I_DRV), naam="taxi"),
      dict(t=Zs(I_DIN), naam="tuin"), dict(t=Zs(I_SLOT), naam="slot")]
BGN = {"kapper": "kapper", "restaurant": "restaurant", "park": "park", "taxi": "taxi", "tuin": "tuin", "slot": "tuin"}
def scene(t): return SC[max(i for i in range(len(SC)) if SC[i]["t"] <= t)]
def nu_i(t): return max((i for i, z in enumerate(Z) if z[0] - 0.05 <= t <= z[1] + 0.25), default=None)
def VERBAASD(naam, t):
    if naam == "barber" and Zs(I_IT) <= t: return True
    if naam == "waiter" and Zs(I_ES) <= t: return True
    if naam == "granny" and T_GASP <= t: return True
    if naam == "driver" and Zs(I_RU) <= t: return True
    if naam == "you" and Zs(I_DAD) <= t < Zs(I_SLOT): return True
    return False
def BOOS(naam, t):
    return naam == "dad" and Zs(I_DAD) <= t < Zs(I_TWIST)

# ---------- tekstballonnen in de echte taal ----------
FONT_TAAL = {"ITALIAN": FB, "SPANISH": FB, "RUSSIAN": "C:/Windows/Fonts/arialbd.ttf", "KOREAN": "C:/Windows/Fonts/malgunbd.ttf", "JAPANESE": "C:/Windows/Fonts/YuGothB.ttc"}
BEL = [  # (naam, zin-van, zin-tot, taal, tekst)
    ("barber", I_BARB, I_BARB, "ITALIAN", "Tanto non capisce.\nGli rado tutto!"),
    ("you", I_IT, I_IT, "ITALIAN", "Non ci provare!"),
    ("waiter", I_WAIT, I_WAIT, "SPANISH", "¡Dale el pescado\ndel martes pasado!"),
    ("you", I_ES, I_ES, "SPANISH", "¡Pescado fresco,\npor favor!"),
    ("granny", I_GRAN, I_GRAN, "KOREAN", "셔츠를 뒤집어\n입었어!"),
    ("you", I_KO, I_KO, "KOREAN", "감사합니다!"),
    ("driver", I_DRV, I_DRV, "RUSSIAN", "Турист?\nДлинной дорогой!"),
    ("you", I_RU, I_RU, "RUSSIAN", "Налево, потом\nпрямо!"),
    ("you", I_DIN, I_DIN, "JAPANESE", "パパのラザニア、\n段ボールの味。"),
    ("dad", I_DAD, I_DAD, "JAPANESE", "じゃあ自分で\n作れ!"),
]
def bel_tekenen(img, naam, taal, tekst, t0, t):
    if naam not in GEZ: return
    taal_ = taal; taal = f"{NAAMTEKST[naam]} · {taal}" if naam != "you" else f"YOU · {taal}"
    x, y, S = GEZ[naam]; p = ps.pop((t - t0) / 0.3)
    f = _TT(FONT_TAAL[taal_], int(44 * p)); d = ImageDraw.Draw(img)
    b = d.multiline_textbbox((0, 0), tekst, font=f, spacing=8, align="center"); w_, h_ = b[2] - b[0] + 50, b[3] - b[1] + 44
    cx = min(max(x, w_ / 2 + RAND), W - w_ / 2 - RAND); by = y - 75 * S - 40 - h_       # boven het hoofd
    box = (cx - w_ / 2, by, cx + w_ / 2, by + h_)
    d.polygon([(x - 18, box[3] - 4), (x + 18, box[3] - 4), (x + 4 * (1 if cx < x else -1), box[3] + 34)], fill=(255, 255, 255), outline=INK)
    d.rounded_rectangle(box, 26, fill=(255, 255, 255), outline=INK, width=5)
    d.polygon([(x - 15, box[3] - 6), (x + 15, box[3] - 6), (x + 4 * (1 if cx < x else -1), box[3] + 28)], fill=(255, 255, 255))
    d.multiline_text((cx, by + h_ / 2), tekst, font=f, fill=INK, anchor="mm", spacing=8, align="center")
    ft = font(FB, 30); tb = d.textbbox((0, 0), taal, font=ft); tw = tb[2] - tb[0] + 28                                 # taalnaam
    d.rounded_rectangle((box[0] + 12, box[1] - 26, box[0] + 12 + tw, box[1] + 18), 14, fill=(255, 205, 60), outline=INK, width=4)
    d.text((box[0] + 12 + tw / 2, box[1] - 4), taal, font=ft, fill=INK, anchor="mm")
    WACHT.plaats(f"bel-{naam}", box, op="beeld"); STAAT.add(f"bel-{naam}"); STAAT.add(f"taal-{taal_.lower()}"); SCHERM.append(taal); WACHT.plaats(f"taal-{taal_.lower()}", box, op="beeld")
    BELLEN.append((naam, box))
BELLEN = []

# ---------- scènes: wie staat waar ----------
POS = {}
def figuren(n, t):
    GROND.clear(); KNIP.clear(); uit = []
    if n == "kapper":
        g_b = ("hoek", -16, 75) if t < T_VAL else ("schrik" if t < T_VAL + 1.2 else "hoofdhanden")
        uit.append(("barber", 700, 1640, schaal("kapper", "barber", 1640, 0.85), g_b, -0.5, None))
        g_y = "armen-open" if Zs(I_IT) <= t < T_VAL else None
        uit.append(("you", 330, 1700, schaal("kapper", "you", 1700, 0.85), g_y, 0.4, None))
    if n == "restaurant":
        if t < T_REN:
            uit.append(("waiter", 740, 1680, schaal("restaurant", "waiter", 1680, 0.85), "praat" if t < Zs(I_ES) else "schrik", -0.5 if t < Zs(I_ES) else -0.3, None))
        else:
            g = (t - T_REN) / 1.7; x = 740 + 530 * ps.ease(g)
            if x < W + 150: uit.append(("waiter", x, 1680, schaal("restaurant", "waiter", 1680, 0.85), None, 0.6, t * 3.0))
        uit.append(("you", 250, 1720, schaal("restaurant", "you", 1720, 0.85), "wijs" if Zs(I_ES) <= t < T_REN else None, 0.4, None))
    if n == "park":
        g_g = "wijslinks" if t < Zs(I_KO) else ("schrik" if t >= T_GASP else None)
        uit.append(("granny", 740, 1650, schaal("park", "granny", 1650, 0.85), g_g, -0.5, None))
        uit.append(("you", 300, 1700, schaal("park", "you", 1700, 0.85), "zwaai" if Zs(I_KO) <= t < T_GASP + 0.4 else None, 0.4, None))
    if n == "taxi":
        k_d = 0.5 if t < T_OM else -0.6                                     # kijkt naar jou, draait dan helemaal om (naar zijn taxi)
        uit.append(("driver", 580, 1720, schaal("taxi", "driver", 1720, 0.85), "duim" if t < Zs(I_RU) else (None if t >= T_OM else "schrik"), k_d, None))
        uit.append(("you", 930, 1720, schaal("taxi", "you", 1720, 0.85), "wijslinks" if Zs(I_RU) <= t < T_OM + 0.6 else None, -0.4, None))
    if n in ("tuin", "slot"):
        T_ = POS.get("tafel", 1335); GROND.update(you=1450, dad=1450); KNIP.update(you=T_, dad=T_)
        g_d = None
        if n == "tuin": g_d = "wijs" if Zs(I_DAD) <= t < Zs(I_TWIST) else ("armen-open" if t >= T_TALEN else None)
        uit.append(("dad", 740, 1450, schaal("tuin", "dad", 1450, 0.85), g_d, -0.5, None))
        g_y = "schrik" if n == "tuin" and Zs(I_DAD) <= t < Zs(I_TWIST) + 0.6 else None
        uit.append(("you", 330, 1450, schaal("tuin", "you", 1450, 0.85), g_y, 0.4, None))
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

FLITS = [(SC[i]["t"], (255, 255, 255)) for i in range(1, len(SC) - 1)] + [(T_VAL, (255, 255, 255)), (T_REN, (255, 255, 255)), (T_GASP, (255, 255, 255)),
         (T_OM, (255, 255, 255)), (Zs(I_DAD), (255, 70, 60)), (T_TALEN, (255, 205, 60)), (Zs(I_SLOT), (20, 30, 90))]
def flits(img, t):
    for t0, kl in FLITS:
        g = (t - t0) / 0.2
        if 0 <= g < 1: img = Image.blend(img, Image.new("RGB", img.size, kl), 0.8 * (1 - g))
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

ZIE = {"clippers": ["tondeuse", "tondeuse-val"], "fish": ["vis"], "kitchen": ["waiter"], "shirt": ["label-shirt"], "italian": ["taal-italian"],
       "spanish": ["taal-spanish"], "korean": ["taal-korean"], "russian": ["taal-russian"], "japanese": ["taal-japanese"], "lasagna": ["lasagne"],
       "animal": ["hond"], "language": ["groeten", "wereld", "dad-talen"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"you understand and speak every language": ["groeten", "hud"], "nobody can secretly talk about you": ["barber"],
                        "he won't understand": ["bel-barber"], "i'll shave it all off": ["barber:hoek", "tondeuse"],
                        "you answer in perfect italian": ["bel-you", "taal-italian"], "he drops the clippers": ["tondeuse-val"],
                        "give him the fish from last tuesday": ["bel-waiter", "vis"], "you reply in spanish": ["bel-you", "taal-spanish"],
                        "he sprints back to the kitchen": ["waiter:rennen"], "his shirt is inside out": ["bel-granny", "label-shirt", "granny:wijslinks"],
                        "you thank her in korean": ["bel-you", "taal-korean"], "she gasps": ["granny:schrik"],
                        "tourist": ["bel-driver"], "long way": ["bel-driver", "taxi-auto"],
                        "you answer in russian": ["bel-you", "you:wijslinks", "taal-russian"], "he turns right around": ["driver-om"],
                        "you mutter in japanese": ["bel-you", "taal-japanese"], "dad's lasagna tastes like cardboard": ["lasagne"],
                        "then cook it yourself": ["bel-dad", "dad:wijs"], "dad understands every language too": ["dad-talen"],
                        "would you rather understand every language or every animal": ["tekst:LANGUAGES OR ANIMALS?", "wereld", "hond"]})
EIND_VRAAG = "LANGUAGES OR ANIMALS?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("LANGUAGES", W / 2, 330, 104, (120, 200, 255), p_), ("OR ANIMALS?", W / 2, 440, 92, (255, 160, 60), p_)]
    return k

GROET = [("Ciao!", FB), ("Hola!", FB), ("안녕!", "C:/Windows/Fonts/malgunbd.ttf"), ("Привет!", "C:/Windows/Fonts/arialbd.ttf"), ("こんにちは", "C:/Windows/Fonts/YuGothB.ttc"),
         ("Bonjour!", FB), ("Hallo!", FB), ("Olá!", FB)]
RAND = 115                                                              # veilige rand: camera zoomt tot 1.12x en schommelt 24 px
ROOSTER = [(-230, -185), (0, -185), (230, -185), (-115, -285), (115, -285), (0, -385)]
def groeten(img, cx, cy, t, t0, r0=260, n_=6, sterk=1.0):
    """'every language': groeten in veel talen in een wolk BOVEN het hoofd (14 dec: nooit over gezicht, nooit over elkaar, nooit buiten beeld)"""
    d = ImageDraw.Draw(img); cx = min(max(cx, RAND + 230 + 80), W - RAND - 230 - 80); doos = [9e9, 9e9, -9e9, -9e9]
    for k in range(min(n_, len(ROOSTER))):
        s_, fp = GROET[k % len(GROET)]; ox, oy = ROOSTER[k]
        x = cx + ox + math.sin(t * 1.3 + k) * 8; y = cy + oy + math.sin(t * 2.1 + k * 1.7) * 8
        f = _TT(fp, int(40 * sterk)); b = d.textbbox((0, 0), s_, font=f); w_ = b[2] - b[0] + 30
        d.rounded_rectangle((x - w_ / 2, y - 30, x + w_ / 2, y + 30), 20, fill=(255, 255, 255), outline=INK, width=4)
        d.text((x, y), s_, font=f, fill=INK, anchor="mm")
        doos = [min(doos[0], x - w_ / 2), min(doos[1], y - 30), max(doos[2], x + w_ / 2), max(doos[3], y + 30)]
        BELLEN.append(("groet", (x - w_ / 2, y - 30, x + w_ / 2, y + 30)))
    STAAT.add("groeten"); WACHT.plaats("groeten", tuple(doos), op="beeld")

def hud(img, t):
    d = ImageDraw.Draw(img); p = ps.ease(t / 0.3)
    bx = (60, 50 - (1 - p) * 300, W - 60, 220 - (1 - p) * 300)
    d.rounded_rectangle((bx[0] + 5, bx[1] + 7, bx[2] + 5, bx[3] + 7), 28, fill=(0, 0, 0)); d.rounded_rectangle(bx, 28, fill=(34, 30, 52), outline=INK, width=6)
    n_ = int(7164 * ps.ease(t / 2.0)); tx, ty = bx[0] + 75, bx[1] + 85
    g = sprite("wereld", 110); img.paste(g, (int(tx - g.width / 2), int(ty - g.height / 2)), g)
    d.text((tx + 75, ty - 36), "LANGUAGES YOU SPEAK", font=font(FB, 38), fill=(255, 255, 255), anchor="lm", stroke_width=3, stroke_fill=INK)
    d.text((tx + 75, ty + 26), f"{n_:,}", font=font(FB, 66), fill=(255, 205, 60), anchor="lm", stroke_width=4, stroke_fill=INK)
    SCHERM.extend(["LANGUAGES YOU SPEAK", f"{n_:,}"]); STAAT.add("hud")

STAAT = set()
def ding(img, n, cx, voet, breed, op, naam=None, spiegel=False, hoek=0):
    s_ = sprite(n, breed, spiegel)
    if hoek: s_ = s_.rotate(hoek, expand=True, resample=Image.BICUBIC)
    box = (cx - s_.width / 2, voet - s_.height, cx + s_.width / 2, voet)
    WACHT.plaats(naam or n, box, op=op)
    img.paste(s_, (int(box[0]), int(box[1])), s_); STAAT.add(naam or n); return box
def naamlabel(img, naam, t):
    if naam not in GEZ: return
    x, y, S = GEZ[naam]; tekst = NAAMTEKST[naam]
    cx0, cy0, cx1, cy1 = CROP[0]; zm = W / (cx1 - cx0); X = (x - cx0) * zm; Y = (y - 165 * S - cy0) * zm
    f = font(FB, 42); d = ImageDraw.Draw(img); b = d.textbbox((0, 0), tekst, font=f); w_ = b[2] - b[0] + 34
    X = min(max(X, w_ / 2 + 20), W - w_ / 2 - 20); Y = max(Y, 330)
    d.rounded_rectangle((X - w_ / 2, Y - 32, X + w_ / 2, Y + 28), 18, fill=(255, 255, 255), outline=INK, width=4)
    d.text((X, Y - 2), tekst, font=f, fill=INK, anchor="mm"); SCHERM.append(tekst); LABELS.append((naam, (X - w_ / 2, Y - 32, X + w_ / 2, Y + 28)))

def frame(t):
    t_b = min(t, Z[-1][1] + 1.2)
    sc = scene(t_b); n = sc["naam"]; nu = nu_i(t_b); bgn = BGN[n]
    img = bg(bgn).copy(); WACHT.begin("r-talen-" + bgn, t_b); GEZ.clear(); GEB.clear(); SCHERM.clear(); STAAT.clear(); FW.begin(t); BELLEN.clear()
    if n == "slot": img = Image.blend(img, Image.new("RGB", img.size, (10, 14, 50)), 0.45)
    if n == "taxi": STAAT.add("taxi-auto")
    figs = figuren(n, t_b)
    if n == "restaurant": ding(img, "vis", POS.get("vis_x", 480), POS.get("tafel_r", 1205), 170, "tafel")
    if n in ("tuin", "slot"):
        WACHT.plaats("tafel", POS.get("tafelbox", (100, 1280, 980, 1560)), op="beeld")
    koppen = teken(img, figs, t_b, nu)
    if n in ("tuin", "slot"): ding(img, "lasagne", 420, POS.get("tafel_t", 1365), 190, "tafel")
    for naam, x, y, s, g, kijk_, loop in figs:
        if naam == "barber" and t_b < T_VAL:                                 # tondeuse in de hand
            S = s * ps.C[naam].get("groot", 1.0); hx, hy = rhand(naam, x, y, s, g); s_ = sprite("tondeuse", 42 * S)
            box = (hx - s_.width / 2, hy - s_.height * 0.7, hx + s_.width / 2, hy + s_.height * 0.3)
            img.paste(s_, (int(box[0]), int(box[1])), s_)
            WACHT.plaats("tondeuse", box, op="hand:barber", punt=(hx, hy), voor=True); FW.vast("barber", "tondeuse", box, [(hx, hy)]); STAAT.add("tondeuse")
    if n == "kapper" and t_b >= T_VAL:                                        # tondeuse valt omlaag op de vloer
        bf = next(f_ for f_ in figs if f_[0] == "barber"); x0, y0 = rhand("barber", bf[1], bf[2], bf[3], ("hoek", -16, 75))
        g = min(1.0, (t_b - T_VAL) / 0.45); y_ = y0 + (1700 - y0) * g * g
        s_ = sprite("tondeuse", 90).rotate(-200 * g, expand=True, resample=Image.BICUBIC)
        box = (x0 + 30 * g - s_.width / 2, y_ - s_.height, x0 + 30 * g + s_.width / 2, y_)
        img.paste(s_, (int(box[0]), int(box[1])), s_)
        WACHT.plaats("tondeuse-val", box, op="vloer" if g >= 1 else "beeld"); STAAT.add("tondeuse-val")
    if n == "taxi" and t_b >= T_OM: STAAT.add("driver-om")
    for naam, z0, z1, taal, tekst in BEL:
        if Z[z0][0] - 0.1 <= t_b < (Z[z1 + 1][0] - 0.1 if z1 + 1 < len(Z) else Z[z1][1] + 0.2) and scene(Z[z0][0])["naam"] == n: bel_tekenen(img, naam, taal, tekst, Z[z0][0] - 0.1, t_b)
    if n == "kapper" and t_b < Zs(I_BARB) and "you" in GEZ: groeten(img, GEZ["you"][0], GEZ["you"][1] - 30, t_b, 0.0, sterk=0.8)
    if n == "tuin" and t_b >= T_TALEN and "dad" in GEZ:
        groeten(img, GEZ["dad"][0], GEZ["dad"][1] - 20, t_b, T_TALEN, sterk=0.85); STAAT.discard("groeten"); STAAT.add("dad-talen"); WACHT.plaats("dad-talen", (GEZ["dad"][0] - 300, GEZ["dad"][1] - 160, GEZ["dad"][0] + 300, GEZ["dad"][1] + 120), op="beeld")
    if n == "slot" and t_b >= T_VRAAG - 0.5:
        p_ = ps.ease((t_b - T_VRAAG + 0.5) / 0.4); d = ImageDraw.Draw(img)
        for bx_, by_ in ((290, 760), (790, 760)):
            r_ = 175 * p_; yb = by_ + 10 * math.sin(t_b * 3 + bx_)
            d.ellipse((bx_ - r_, yb - r_ * 0.75, bx_ + r_, yb + r_ * 0.75), fill=(255, 255, 255), outline=INK, width=6)
        if p_ > 0.6:
            ding(img, "wereld", 290, 760 + 95 + 10 * math.sin(t_b * 3 + 290), 180, "beeld", naam="wereld")
            ding(img, "hond", 790, 760 + 100 + 10 * math.sin(t_b * 3 + 790), 170, "beeld", naam="hond")
    voor_camera = img
    img = cam(img, t); FW.einde(voor_camera, CROP[0], bg(bgn))
    LABELS.clear(); cx0, cy0, cx1, cy1 = CROP[0]; zm_ = W / (cx1 - cx0)
    GEZICHTEN[:] = [(k_, ((v[0] - cx0) * zm_, (v[1] + 60 * v[2] - cy0) * zm_, 66 * v[2] * zm_)) for k_, v in GEZ.items()]
    for bn, (a0, b0, a1, b1) in BELLEN:                                       # ballon mag geen gezicht bedekken
        for gn, (fx, fy, fr) in [(k_, (v[0], v[1], 62 * v[2])) for k_, v in GEZ.items()]:
            ox = max(a0, min(fx, a1)); oy = max(b0, min(fy, b1))
            if (ox - fx) ** 2 + (oy - fy) ** 2 < fr ** 2: LAYOUT.add(f"ballon van {bn} valt over het gezicht van {gn}")
    if TEKST_AAN:
        hud(img, t_b)
        sp = LIJF.get(Z[nu][4]) if nu is not None and Z[nu][4] != "N" else None
        if sp and sp in GEZ and not any(b_[0] == sp for b_ in BELLEN): naamlabel(img, sp, t_b)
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
    """geen zoemer, geen watergeluid: ting bij de taalteller en papa's talen, plof als de tondeuse valt, stappen als de ober wegrent"""
    uit = np.zeros(int((EIND + 1) * GSR), np.float32); GELUIDEN.clear()
    def zet_(t, n, x, g, zie):
        i = int(t * GSR); j = min(len(uit), i + len(x))
        if j > i >= 0: uit[i:j] += x[:j - i] * g; GELUIDEN.append((t, n, zie))
    plof = _fade(_drukste(_laad("plof"), 0.4)); ting = _fade(_drukste(_laad("ting"), 0.5)); stap = _fade(_drukste(_laad("stappen"), 1.0))
    zet_(0.1, "ting", ting, 0.35, "hud"); zet_(T_VAL + 0.4, "plof", plof, 0.45, "tondeuse-val"); zet_(T_REN, "stappen", stap, 0.35, "waiter")
    zet_(T_TALEN, "ting", ting, 0.4, "dad-talen")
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
