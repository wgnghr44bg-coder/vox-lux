"""BlackswanVault Short Buffett (3 dec 2026): staand 1080x1920, 30 fps. Shots wisselen ±2 s (Vaste les 3 dec). Gebruik: python render.py [uit.mp4] | --plaat"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).parent; E = H / "echt"
W_, H_, FPS = 1080, 1920, 30
UIT = sys.argv[1] if len(sys.argv) > 1 else str(H / "buffett-short.mp4")
Z = json.load(open(H / "zinnen.json", encoding="utf-8"))
WO = []
for w in json.load(open(H / "woorden.json", encoding="utf-8")):
    if WO and WO[-1]["w"] == "U" and w["w"].startswith(".S"): WO[-1]["w"] = "US" + w["w"][2:].lstrip("."); WO[-1]["e"] = w["e"]; continue            # Whisper-spelling netjes maken
    pass
    if WO and (w["w"].startswith("-") or w["w"][:1] in ".%"): WO[-1]["w"] += w["w"]; WO[-1]["e"] = w["e"]; continue
    WO.append(w)
DUUR = Z[-1][1] + 1.4
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}", s)
BLACK, BOLD = "seguibl.ttf", "segoeuib.ttf"

# ---- scènes: lijst van shots per scene (scene-duur gelijk verdeeld); foto = (naam, focus-x, zoom-start, zoom-eind)
SC = {"s1": [("foto", "selectusa.jpg", 0.5, 1.0, 1.3), ("foto", "premiere.jpg", 0.5, 1.25, 1.05)],
      "s2": [("foto", "kuvisit.jpg", 0.45, 1.05, 1.35)],
      "s3": [("foto", "certificaat.jpg", 0.35, 1.0, 1.25), ("stichtingen",)],
      "s4": [("kinderen",)],
      "s5": [("jaar",)],
      "s6": [("foto", "gates.jpg", 0.55, 1.0, 1.22), ("kaart", "gatesbuffett.jpg", 0.3, 1.0, 1.15)],
      "s7": [("aandelen",)],
      "s8": [("foto", "omaha.jpg", 0.5, 1.3, 1.0)],
      "s9": [("foto", "premiere.jpg", 0.5, 1.0, 1.2), ("foto", "selectusa.jpg", 0.5, 1.3, 1.1)]}
CRED = {}
for r in open(E / "bronnen.tsv", encoding="utf-8"):
    n, t, a, l, u = r.rstrip("\n").split("\t")
    a = a.split("\n")[0].strip() or "Wikimedia Commons"
    CRED[n + ".jpg"] = f"Photo: {a[:40]} / Wikimedia Commons, {l}"
FOTO = {}
def foto(naam):
    if naam not in FOTO:
        im = Image.open(E / naam).convert("RGB")
        k = max(W_ / im.width, H_ / im.height) * 1.25
        FOTO[naam] = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return FOTO[naam]
def foto_frame(naam, fx, z0, z1, p):
    im = foto(naam); z = z0 + (z1 - z0) * (0.5 - 0.5 * math.cos(math.pi * p))
    cw, ch = W_ * 1.25 / z, H_ * 1.25 / z
    cw, ch = min(cw, im.width), min(ch, im.height)
    fx = fx + 0.06 * (p - 0.5)
    cx = min(max(fx * im.width, cw / 2), im.width - cw / 2); cy = im.height * 0.45
    cy = min(max(cy, ch / 2), im.height - ch / 2)
    return im.crop((round(cx - cw / 2), round(cy - ch / 2), round(cx + cw / 2), round(cy + ch / 2))).resize((W_, H_), Image.BILINEAR)

def achtergrond():
    y = np.linspace(0, 1, H_)[:, None, None]
    a = np.array([10, 16, 34])[None, None] * (1 - y) + np.array([26, 22, 44])[None, None] * y
    return Image.fromarray(np.broadcast_to(a, (H_, W_, 3)).astype(np.uint8))
BG = achtergrond()
def kop(d, tekst, y=230, maat=78, kleur=(255, 255, 255)):
    f = F(BLACK, maat); w = d.textlength(tekst, font=f)
    d.text(((W_ - w) / 2, y), tekst, font=f, fill=kleur, stroke_width=5, stroke_fill=(0, 0, 0))
ease = lambda p: 1 - (1 - min(max(p, 0), 1)) ** 3
GOUD, ROOD, GROEN = (255, 205, 60), (235, 60, 60), (90, 220, 120)
def woordtijd(deel, na=0):
    for x in WO:
        if deel.lower() in x["w"].lower() and x["s"] >= na: return x["s"]
    raise SystemExit("woord niet gevonden: " + deel)
OMAHA_WAAS = None
def waas():
    global OMAHA_WAAS
    if OMAHA_WAAS is None:
        im = foto_frame("omaha.jpg", 0.5, 1.0, 1.0, 0.5).filter(ImageFilter.GaussianBlur(18))
        OMAHA_WAAS = Image.blend(im, Image.new("RGB", im.size, (8, 12, 28)), 0.62)
    return OMAHA_WAAS.copy()

def stichtingen(t, a):
    im = BG.copy(); d = ImageDraw.Draw(im); kop(d, "4 FAMILY", 250, 96, GOUD); kop(d, "FOUNDATIONS", 360, 96)
    namen = ["Susan Thompson\nBuffett Fdn.", "Sherwood\nFoundation", "Howard G.\nBuffett Fdn.", "NoVo\nFoundation"]
    for i, n in enumerate(namen):
        p = ease((t - a - 0.15 * i) / 0.35); x0 = 90 + (i % 2) * 470; y0 = 560 + (i // 2) * 330 + (1 - p) * 80
        if p <= 0: continue
        d.rounded_rectangle((x0, y0, x0 + 430, y0 + 290), 26, fill=(28, 36, 66), outline=GOUD, width=5)
        for k, r in enumerate(n.split("\n")):
            f = F(BOLD, 46); w = d.textlength(r, font=f); d.text((x0 + 215 - w / 2, y0 + 80 + k * 64), r, font=f, fill=(240, 240, 250))
    d.text((60, 1820), "Source: Buffett letter, July 2026, via Yahoo Finance / CNBC", font=F(BOLD, 28), fill=(150, 150, 165))
    return im

def kinderen(t, a):
    im = waas(); d = ImageDraw.Draw(im); kop(d, "WHO RUNS THEM", 330, 92, GOUD)
    for i, (n, w_) in enumerate([("SUSAN", "Susan"), ("HOWARD", "Howard"), ("PETER", "Peter")]):
        t0 = woordtijd(w_, 11.5) - 0.1; p = ease((t - t0) / 0.3)
        if p <= 0: continue
        y = 560 + i * 230; x = 140 - (1 - p) * 300
        d.rounded_rectangle((x, y, x + 800, y + 190), 30, fill=(18, 24, 48), outline=(255, 255, 255), width=4)
        kop_f = F(BLACK, 100); ww = d.textlength(n, font=kop_f); d.text((x + 400 - ww / 2, y + 35), n, font=kop_f, fill=(255, 255, 255))
    d.text((40, 1860), "Background: " + CRED["omaha.jpg"][7:], font=F(BOLD, 24), fill=(170, 170, 180))
    return im

def jaar(t, a, b):
    im = BG.copy(); d = ImageDraw.Draw(im); kop(d, "EVERY SHARE", 300, 96); kop(d, "GIVEN AWAY BY", 410, 96)
    p = ease((t - a) / max(0.5, (b - a) * 0.75)); j = 2026 + round(8 * p)
    kop(d, str(j), 620, 300, GOUD if j == 2034 else (255, 255, 255))
    x0, x1, y = 110, 970, 1080
    d.rounded_rectangle((x0, y, x1, y + 36), 18, fill=(50, 56, 84)); d.rounded_rectangle((x0, y, x0 + (x1 - x0) * max(p, 0.04), y + 36), 18, fill=GOUD)
    d.text((x0, y + 50), "2026", font=F(BOLD, 40), fill=(180, 180, 195)); d.text((x1 - 100, y + 50), "2034", font=F(BOLD, 40), fill=(180, 180, 195))
    d.text((60, 1820), "Source: Buffett letter, July 14 2026 (\"by December 31, 2034\")", font=F(BOLD, 28), fill=(150, 150, 165))
    return im

CERT = None
def aandelen(t, a):
    global CERT
    if CERT is None:
        c = Image.open(E / "certificaat.jpg").convert("RGB"); c.thumbnail((620, 420)); CERT = c
    im = BG.copy(); d = ImageDraw.Draw(im)
    kop(d, "AGE 11", 260, round(60 + 90 * ease((t - a) / 0.4)), GOUD)
    t3 = woordtijd("three", 26.5)
    for i in range(3):
        p = ease((t - t3 - 0.25 * i) / 0.35)
        if p <= 0: continue
        r = CERT.rotate((i - 1) * 7, expand=True, fillcolor=(0, 0, 0))
        m = CERT.convert("L").point(lambda v: 255).rotate((i - 1) * 7, expand=True)
        x = 110 + i * 130 - (1 - p) * 500; y = 520 + i * 120
        im.paste(r, (round(x), round(y)), m)
    t38 = woordtijd("38", 27.5)
    if t >= t38: kop(d, "3 x $38", 1150, 150, GROEN)
    d.text((60, 1820), "Illustration: old stock certificate, public domain (not his)", font=F(BOLD, 28), fill=(150, 150, 165))
    return im

def teller(d, t, t0, doel, fmt, y=250, maat=170, kleur=GOUD):
    if t < t0: return
    p = ease((t - t0) / 0.8); kop(d, fmt(doel * p), y, maat, kleur)

def scene_op(t):
    s = None
    for z in Z:
        if t >= z[0] - 0.3: s = z
    return s or Z[0]
def scene_bereik(sc):
    r = [z for z in Z if z[3] == sc]; i = Z.index(r[-1])
    eind = Z[i + 1][0] - 0.3 if i + 1 < len(Z) else DUUR
    return r[0][0] - 0.3 if Z.index(r[0]) else 0, eind

# ---- ondertitels: zinsdelen tot komma/punt, max 3 regels van 20 tekens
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
    s9 = [z for z in Z if z[3] == "s9"][0]
    if t < s9[0]: return
    p = ease((t - s9[0]) / 0.5)
    d.rounded_rectangle((70, 150, 1010, 150 + 330 * p), 30, fill=(12, 12, 20))
    if p > 0.9:
        kop(d, "RIGHT CALL", 185, 92, GROEN); kop(d, "OR", 295, 60); kop(d, "FAMILY FIRST?", 365, 88, ROOD)

T160 = woordtijd("160"); T47 = woordtijd("47"); T12 = woordtijd("1.2")
def frame(t):
    z = scene_op(t); sc = z[3]; shots = SC[sc]; a, b = scene_bereik(sc)
    k = min(len(shots) - 1, int((t - a) / max(0.1, b - a) * len(shots))); sa = a + (b - a) * k / len(shots); sb = a + (b - a) * (k + 1) / len(shots)
    sh = shots[k]; p = (t - sa) / max(0.1, sb - sa)
    if sh[0] == "foto":
        naam = sh[1]; im = foto_frame(naam, sh[2], sh[3], sh[4], p)
        sch = np.linspace(0, 1, H_)[:, None]; m = np.clip((sch - 0.55) / 0.35, 0, 1) * 0.75 + np.clip((0.22 - sch) / 0.22, 0, 1) * 0.45
        arr = np.asarray(im).astype(np.float32) * (1 - m[..., None]); im = Image.fromarray(arr.astype(np.uint8))
        cr = "Illustration: old stock certificate, public domain (not Berkshire)" if naam == "certificaat.jpg" else CRED.get(naam, "")
        ImageDraw.Draw(im).text((40, 1860), cr, font=F(BOLD, 24), fill=(170, 170, 180))
    elif sh[0] == "kaart":                                          # liggende foto heel in beeld, op vervaagde kopie
        naam = sh[1]; src = Image.open(E / naam).convert("RGB"); z = sh[3] + (sh[4] - sh[3]) * p
        bg = src.resize((round(src.width * H_ / src.height), H_)).filter(ImageFilter.GaussianBlur(25))
        bg = Image.blend(bg.crop(((bg.width - W_) // 2, 0, (bg.width - W_) // 2 + W_, H_)), Image.new("RGB", (W_, H_), (8, 12, 28)), 0.55)
        kw = round(W_ * z); kh = round(src.height * kw / src.width); kaart = src.resize((kw, kh), Image.LANCZOS)
        bg.paste(kaart, ((W_ - kw) // 2, 560 - kh // 2 + 120)); im = bg
        ImageDraw.Draw(im).text((40, 1860), CRED.get(naam, ""), font=F(BOLD, 24), fill=(170, 170, 180))
    elif sh[0] == "stichtingen": im = stichtingen(t, sa)
    elif sh[0] == "kinderen": im = kinderen(t, sa)
    elif sh[0] == "jaar": im = jaar(t, sa, sb)
    else: im = aandelen(t, sa)
    if t - sa < 0.25 and t > 0.3:                                  # zachte overgang: korte flits van het vorige niet nodig, kleine zoomschok
        pass
    if t < 0.35:
        im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.35 * (1 - t / 0.35))
    d = ImageDraw.Draw(im)
    if sc == "s1": teller(d, t, T160 - 0.1, 160, lambda v: f"${v:.0f}B")
    if sc == "s6" and k == 0: teller(d, t, T47 - 0.1, 47, lambda v: f"${v:.0f}B+", maat=150)
    if sc == "s8": teller(d, t, T12 - 0.1, 1.2, lambda v: f"${v:.1f} TRILLION", maat=120)
    eindtekst(d, t); ondertitel(d, t)
    return im

if __name__ == "__main__":
    if "--plaat" in sys.argv:                                      # controleplaat: één frame per zin (midden)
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
