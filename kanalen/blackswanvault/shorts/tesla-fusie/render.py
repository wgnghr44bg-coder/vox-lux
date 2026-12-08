"""BlackswanVault Short Tesla-SpaceX fusie weg (8 dec 2026): staand 1080x1920, 30 fps. Shots wisselen ±2 s.
Gebaseerd op buffett/render.py. Gebruik: python render.py [uit.mp4] | --plaat"""
import json, math, subprocess, sys, datetime as _d
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).parent; E = H / "echt"
W_, H_, FPS = 1080, 1920, 30
UIT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else str(H / "tesla-fusie-short.mp4")
Z = json.load(open(H / "zinnen.json", encoding="utf-8"))
WO = []
for w in json.load(open(H / "woorden.json", encoding="utf-8")):
    w = dict(w)
    if WO and (w["w"].startswith("-") or w["w"][:1] in ".%"): WO[-1]["w"] += w["w"]; WO[-1]["e"] = w["e"]; continue
    WO.append(w)
DUUR = Z[-1][1] + 1.6
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}", s)
BLACK, BOLD = "seguibl.ttf", "segoeuib.ttf"
GOUD, ROOD, GROEN = (255, 205, 60), (235, 60, 60), (90, 220, 120)
ease = lambda p: 1 - (1 - min(max(p, 0), 1)) ** 3

# shots per scène (scène-duur gelijk verdeeld); foto = (naam, focus-x, zoom-start, zoom-eind, focus-y)
SC = {"s1": [("foto", "musk3.jpg", 0.5, 1.0, 1.3, 0.35, -260), ("uit",)],
      "s2": [("foto", "starship.jpg", 0.5, 1.25, 1.0, 0.5), ("samen",)],
      "s3": [("foto", "gigatx.jpg", 0.5, 1.0, 1.25, 0.5), ("koers1",)],
      "s4": [("foto", "musk1.jpg", 0.5, 1.0, 1.2, 0.35), ("prijs",)],
      "s5": [("koers2",)],
      "s6": [("foto", "beurs.jpg", 0.5, 1.3, 1.05, 0.5), ("foto", "modely.jpg", 0.5, 1.0, 1.25, 0.6)],
      "s7": [("foto", "musk2.jpg", 0.5, 1.0, 1.15, 0.35, -330)]}
CRED = {}
for r in open(E / "bronnen.tsv", encoding="utf-8"):
    n, t, a, l, u = r.rstrip("\n").split("\t")
    CRED[n + ".jpg"] = f"Photo: {a.strip()[:40]} / Wikimedia Commons, {l}"
FOTO = {}
def foto(naam):
    if naam not in FOTO:
        im = Image.open(E / naam).convert("RGB")
        k = max(W_ / im.width, H_ / im.height) * 1.25
        FOTO[naam] = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return FOTO[naam]
def foto_frame(naam, fx, z0, z1, fy, p):
    im = foto(naam); z = z0 + (z1 - z0) * (0.5 - 0.5 * math.cos(math.pi * p))
    cw, ch = min(W_ * 1.25 / z, im.width), min(H_ * 1.25 / z, im.height)
    fx = fx + 0.05 * (p - 0.5)
    cx = min(max(fx * im.width, cw / 2), im.width - cw / 2); cy = min(max(fy * im.height, ch / 2), im.height - ch / 2)
    return im.crop((round(cx - cw / 2), round(cy - ch / 2), round(cx + cw / 2), round(cy + ch / 2))).resize((W_, H_), Image.BILINEAR)
def achtergrond():
    y = np.linspace(0, 1, H_)[:, None, None]
    a = np.array([10, 16, 34])[None, None] * (1 - y) + np.array([26, 22, 44])[None, None] * y
    return Image.fromarray(np.broadcast_to(a, (H_, W_, 3)).astype(np.uint8))
BG = achtergrond()
def kop(d, tekst, y=230, maat=78, kleur=(255, 255, 255)):
    f = F(BLACK, maat); w = d.textlength(tekst, font=f)
    d.text(((W_ - w) / 2, y), tekst, font=f, fill=kleur, stroke_width=6, stroke_fill=(0, 0, 0))
def woordtijd(deel, na=0):
    for x in WO:
        if deel.lower() in x["w"].lower() and x["s"] >= na: return x["s"]
    raise SystemExit("woord niet gevonden: " + deel)
def bron(d, tekst): d.text((40, 1860), tekst, font=F(BOLD, 24), fill=(170, 170, 180))
def kaartje(naam, b, h):
    src = Image.open(E / naam).convert("RGB"); k = max(b / src.width, h / src.height); src = src.resize((round(src.width * k), round(src.height * k)), Image.LANCZOS)
    x = (src.width - b) // 2; y = (src.height - h) // 2; return src.crop((x, y, x + b, y + h))
KAART = {}
def kaart(naam, b, h):
    if (naam, b, h) not in KAART: KAART[(naam, b, h)] = kaartje(naam, b, h)
    return KAART[(naam, b, h)]
def stempel(im, tekst, p, kleur=ROOD, y=760, maat=150):
    if p <= 0: return
    s = 1.6 - 0.6 * ease(p / 0.6)
    f = F(BLACK, maat); laag = Image.new("RGBA", (1000, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(laag)
    w = d.textlength(tekst, font=f); d.rounded_rectangle((500 - w / 2 - 40, 40, 500 + w / 2 + 40, 260), 24, outline=kleur + (255,), width=14)
    d.text((500 - w / 2, 60), tekst, font=f, fill=kleur + (255,))
    laag = laag.rotate(-8, resample=Image.BICUBIC, expand=False).resize((round(1000 * s), round(300 * s)))
    im.paste(laag, (round(540 - laag.width / 2), round(y - laag.height / 2)), laag)

def uit(t, a):                       # Tesla + SpaceX, dan stempel DEAL OFF
    im = BG.copy(); d = ImageDraw.Draw(im)
    im.paste(kaart("showroom.jpg", 500, 640), (30, 470)); im.paste(kaart("starship.jpg", 500, 640), (550, 470))
    kop(d, "TESLA  +  SPACEX", 300, 86, GOUD)
    stempel(im, "DEAL OFF", (t - a - 0.25) / 0.5)
    d = ImageDraw.Draw(im)
    if t >= T_LOST - 0.1: q = ease((t - T_LOST + 0.1) / 0.6); kop(d, f"-{10 * q:.0f}% TESLA", 1160, 130, ROOD)
    bron(d, "Photos: Phillip Pessar CC BY 2.0 / Shujianyang CC BY-SA 4.0, Wikimedia Commons")
    return im

def samen(t, a):                     # auto's en raketten schuiven samen onder één dak
    im = BG.copy(); d = ImageDraw.Draw(im); p = ease((t - a) / 0.8)
    kop(d, "ONE GIANT", 250, 110, GOUD); kop(d, "MUSK COMPANY", 380, 110)
    yy = 640
    d.rounded_rectangle((30, yy - 40, 1050, yy + 560), 30, outline=GOUD if p > 0.95 else (120, 120, 140), width=8)
    im.paste(kaart("modely.jpg", 470, 480), (round(-500 + 560 * p), yy + 20))
    im.paste(kaart("starship2.jpg", 470, 480), (round(1110 - 560 * p), yy + 20))
    d = ImageDraw.Draw(im)
    if p > 0.95: kop(d, "CARS + ROCKETS", yy + 600, 70, (255, 255, 255))
    bron(d, "Photos: Dllu CC BY-SA 4.0 / Steve Jurvetson CC BY 2.0, Wikimedia Commons")
    return im

def prijs(t, a):
    im = BG.copy(); d = ImageDraw.Draw(im)
    kop(d, "MONDAY, DEC 7", 280, 90, GOUD)
    kop(d, "TALKS OVER", 420, 130)
    stempel(im, "NO DEAL ON PRICE", (t - a - 0.2) / 0.5, ROOD, 820, 78)
    d = ImageDraw.Draw(im)
    bron(d, "Source: Tesla and SpaceX filings, via CNBC, Dec 7 2026")
    return im

_r = json.load(open(H / "tsla.json"))["chart"]["result"][0]
K = [(_d.datetime.fromtimestamp(t, _d.UTC).date(), c) for t, c in zip(_r["timestamp"], _r["indicators"]["quote"][0]["close"]) if c]
K = [k for k in K if str(k[0]) >= "2026-11-09"]
def koers(p, tot):                  # tot = aantal punten dat getekend mag worden (helemaal = len(K))
    im = BG.copy(); d = ImageDraw.Draw(im); kop(d, "TESLA STOCK", 260, 96)
    x0, x1, y0, y1 = 140, 980, 520, 1180; v = [k[1] for k in K]; lo, hi = 330, 440
    pts = [(x0 + (x1 - x0) * i / (len(v) - 1), y1 - (y1 - y0) * (c - lo) / (hi - lo)) for i, c in enumerate(v)]
    for g in (340, 380, 420):
        y = y1 - (y1 - y0) * (g - lo) / (hi - lo); d.line((x0, y, x1, y), fill=(60, 64, 80), width=2)
        d.text((x0 - 120, y - 22), f"${g}", font=F(BOLD, 34), fill=(140, 140, 160))
    return im, d, pts, v
def koers1(t, a, b):                 # stijging tot do 3 dec (boven $420)
    p = ease((t - a) / max(0.5, (b - a) * 0.7)); im, d, pts, v = koers(p, 0)
    eind = [i for i, k in enumerate(K) if str(k[0]) <= "2026-12-03"][-1]
    n = max(2, int((eind + 1) * p)); d.line(pts[:n], fill=GROEN, width=9, joint="curve")
    if p >= 1:
        ex, ey = pts[eind]; d.ellipse((ex - 14, ey - 14, ex + 14, ey + 14), fill=(255, 255, 255))
        d.text((ex - 380, ey - 95), f"${v[eind]:.2f} Dec 3", font=F(BLACK, 52), fill=GROEN)
    d.text((60, 1820), "Close prices Nov 9 - Dec 3 2026. Source: Yahoo Finance", font=F(BOLD, 28), fill=(150, 150, 165))
    return im
def koers2(t, a, b):                 # hele lijn: vr $411 -> ma $368 (daling rood)
    im, d, pts, v = koers(1, 0); n = len(pts)
    fr = n - 2
    d.line(pts[:fr + 1], fill=(200, 200, 215), width=9, joint="curve")
    ts = woordtijd("close") - 0.2; p = ease((t - ts) / 1.0)
    fx, fy = pts[fr]; d.ellipse((fx - 13, fy - 13, fx + 13, fy + 13), fill=(255, 255, 255))
    tf = woordtijd("410")
    if t >= tf - 0.1: d.text((fx - 420, fy - 140), f"${v[fr]:.2f} Fri", font=F(BLACK, 52), fill=(255, 255, 255))
    if p > 0:
        ex = fx + (pts[-1][0] - fx) * p; ey = fy + (pts[-1][1] - fy) * p
        d.line((fx, fy, ex, ey), fill=ROOD, width=11)
        if p >= 1:
            d.ellipse((ex - 15, ey - 15, ex + 15, ey + 15), fill=ROOD)
            d.text((ex - 330, ey + 25), f"${v[-1]:.2f} Mon", font=F(BLACK, 56), fill=ROOD)
            kop(d, "-10% IN ONE DAY", 1230, 96, ROOD)
    d.text((60, 1820), "Close prices Nov 9 - Dec 7 2026. Source: Yahoo Finance", font=F(BOLD, 28), fill=(150, 150, 165))
    return im

def scene_op(t):
    s = None
    for z in Z:
        if t >= z[0] - 0.3: s = z
    return s or Z[0]
def scene_bereik(sc):
    r = [z for z in Z if z[3] == sc]; i = Z.index(r[-1])
    eind = Z[i + 1][0] - 0.3 if i + 1 < len(Z) else DUUR
    return (r[0][0] - 0.3 if Z.index(r[0]) else 0), eind

groepen, g = [], []
for w in WO:
    g.append(dict(w))
    if w["w"][-1:] in ".,?!": groepen.append(g); g = []
if g: groepen.append(g)
def splits(g, mx=40):
    if len(" ".join(x["w"] for x in g)) <= mx: return [g]
    k = len(g) // 2; return splits(g[:k], mx) + splits(g[k:], mx)
groepen = [s for g in groepen for s in splits(g)]
def regels(ws, mx=20):
    r, cur = [], []
    for x in ws:
        if cur and len(" ".join(y["w"] for y in cur + [x])) > mx: r.append(cur); cur = [x]
        else: cur.append(x)
    return r + [cur]
def ondertitel(d, t):
    for k, g in enumerate(groepen):
        e = min(groepen[k + 1][0]["s"], g[-1]["e"] + 0.35) if k + 1 < len(groepen) else g[-1]["e"] + 0.4
        if g[0]["s"] - 0.05 <= t < e:
            f = F(BLACK, 76); y = 1400
            for r in regels(g):
                woorden = [x["w"].upper() for x in r]; tot = d.textlength(" ".join(woorden), font=f); x = (W_ - tot) / 2
                for wd, xw in zip(woorden, r):
                    kl = (255, 214, 0) if xw["s"] <= t < (xw["e"] or xw["s"] + 0.3) + 0.05 else (255, 255, 255)
                    d.text((x, y), wd, font=f, fill=kl, stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(wd + " ", font=f)
                y += 92
            return

def eindtekst(d, t):
    s7 = [z for z in Z if z[3] == "s7"][0]
    if t < s7[0]: return
    p = ease((t - s7[0]) / 0.5)
    d.rounded_rectangle((70, 1000, 1010, 1000 + 360 * p), 30, fill=(12, 12, 20))
    if p > 0.9:
        kop(d, "BUY THE DIP", 1030, 96, GROEN); kop(d, "OR", 1145, 60); kop(d, "STAY AWAY?", 1220, 96, ROOD)

T_LOST = woordtijd("lost")
def frame(t):
    z = scene_op(t); sc = z[3]; shots = SC[sc]; a, b = scene_bereik(sc)
    k = min(len(shots) - 1, int((t - a) / max(0.1, b - a) * len(shots))); sa = a + (b - a) * k / len(shots); sb = a + (b - a) * (k + 1) / len(shots)
    sh = shots[k]; p = (t - sa) / max(0.1, sb - sa)
    if sh[0] == "foto":
        naam = sh[1]; im = foto_frame(naam, sh[2], sh[3], sh[4], sh[5], p)
        if len(sh) > 6:                                              # foto omhoog: gezicht vrij van tekst eronder
            c = Image.new("RGB", (W_, H_), (0, 0, 0)); c.paste(im, (0, sh[6]))
            a_ = np.asarray(c).astype(np.float32); onder = H_ + sh[6]; r0 = onder - 320
            a_[r0:onder] *= np.linspace(1, 0, onder - r0)[:, None, None]; im = Image.fromarray(a_.astype(np.uint8))
        sch = np.linspace(0, 1, H_)[:, None]; m = np.clip((sch - 0.55) / 0.35, 0, 1) * 0.75 + np.clip((0.22 - sch) / 0.22, 0, 1) * 0.45
        im = Image.fromarray((np.asarray(im).astype(np.float32) * (1 - m[..., None])).astype(np.uint8))
        bron(ImageDraw.Draw(im), CRED.get(naam, ""))
    elif sh[0] == "uit": im = uit(t, sa)
    elif sh[0] == "samen": im = samen(t, sa)
    elif sh[0] == "prijs": im = prijs(t, sa)
    elif sh[0] == "koers1": im = koers1(t, sa, sb)
    else: im = koers2(t, sa, sb)
    if t < 0.35: im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.35 * (1 - t / 0.35))
    d = ImageDraw.Draw(im)
    if sc == "s1" and k == 0 and t >= T_LOST - 0.1:
        q = ease((t - T_LOST + 0.1) / 0.6); kop(d, f"-{10 * q:.0f}%", 1020, 200, ROOD)
    if sc == "s1" and k == 0 and t < T_LOST - 0.1: kop(d, "MERGER DEAD", 1080, 110, (255, 255, 255))
    eindtekst(d, t); ondertitel(d, t)
    return im

if __name__ == "__main__":
    if "--plaat" in sys.argv:
        tijden = []
        for sc in SC:
            a, b = scene_bereik(sc); n = len(SC[sc])
            for k in range(n): tijden += [a + (b - a) * (k + 0.5) / n, a + (b - a) * (k + 0.95) / n]
        tn = [frame(t).resize((270, 480)) for t in tijden]
        pl = Image.new("RGB", (270 * 8, 480 * ((len(tn) + 7) // 8)), (0, 0, 0))
        for i, x in enumerate(tn): pl.paste(x, ((i % 8) * 270, (i // 8) * 480)); ImageDraw.Draw(pl).text(((i % 8) * 270 + 5, (i // 8) * 480 + 5), f"{tijden[i]:.1f}", fill=(0, 255, 0))
        pl.save(H / "controleplaat.jpg", quality=88); print("plaat"); sys.exit()
    stem = str(H / "stem.wav"); muz = r"C:/Users/rane/Documents/vox-lux-routine/kanalen/blackswanvault/video10/muziek.wav"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W_}x{H_}", "-r", str(FPS), "-i", "-",
                           "-i", stem, "-ss", "30", "-i", muz, "-filter_complex",
                           f"[2:a]volume=0.10,afade=t=out:st={DUUR - 1.2:.2f}:d=1.2[m];[1:a]apad[s];[s][m]amix=inputs=2:duration=first:normalize=0,"
                           f"atrim=0:{DUUR:.2f},loudnorm=I=-14:TP=-1.5:LRA=11[au]",
                           "-map", "0:v", "-map", "[au]", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{DUUR:.2f}", "-movflags", "+faststart", UIT], stdin=subprocess.PIPE)
    n = int(DUUR * FPS)
    for i in range(n):
        ff.stdin.write(frame(i / FPS).tobytes())
        if i % 150 == 0: print(f"{i}/{n}", flush=True)
    ff.stdin.close(); ff.wait(); print("KLAAR", UIT, round(DUUR, 1), "s")
