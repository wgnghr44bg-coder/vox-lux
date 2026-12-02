"""BlackswanVault Short Huang/Congres (2 dec 2026): staand 1080x1920, 30 fps, uit stem.wav + zinnen.json + woorden.json.
Per @scene een foto (langzame zoom/pan) of een getekende grafiek (rente vs winst, koers, omzet). Ondertiteling = Whisper-woordtijden,
hele zinsdelen in hoofdletters, huidig woord geel. Eind: dilemma in beeld. Gebruik: python render.py [uit.mp4]"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).parent; E = H / "echt"
W_, H_, FPS = 1080, 1920, 30
UIT = sys.argv[1] if len(sys.argv) > 1 else str(H / "huang-congres-short.mp4")
Z = json.load(open(H / "zinnen.json", encoding="utf-8"))
WO = []
for w in json.load(open(H / "woorden.json", encoding="utf-8")):
    if WO and WO[-1]["w"] == "U" and w["w"].startswith(".S"): WO[-1]["w"] = "US" + w["w"][2:].lstrip("."); WO[-1]["e"] = w["e"]; continue            # Whisper-spelling netjes maken
    w["w"] = w["w"].replace("NVIDIA", "Nvidia").replace("Wang", "Huang")
    if WO and (w["w"].startswith("-") or w["w"][:1] in ".%"): WO[-1]["w"] += w["w"]; WO[-1]["e"] = w["e"]; continue
    WO.append(w)
DUUR = Z[-1][1] + 1.4
F = lambda n, s: ImageFont.truetype(f"C:/Windows/Fonts/{n}", s)
BLACK, BOLD = "seguibl.ttf", "segoeuib.ttf"

# ---- scènes: (soort, bron, focus-x 0..1, zoom-start, zoom-eind)
SC = {"s1": ("foto", "capitol-nacht2.jpg", 0.5, 1.32, 1.0), "s2": ("foto", "huang1.jpg", 0.62, 1.0, 1.22),
      "s3": ("foto", "chips.jpg", 0.42, 1.0, 1.3), "s4": ("foto", "zaal.jpg", 0.4, 1.0, 1.2), "s5": ("foto", "zaal.jpg", 0.47, 1.15, 1.28),
      "s6": ("koers", None, 0, 0, 0), "s7": ("foto", "capitol-nacht.jpg", 0.5, 1.0, 1.25), "s8": ("foto", "h100.jpg", 0.74, 1.0, 1.2)}
CRED = {}
for r in open(E / "bronnen.tsv", encoding="utf-8"):
    n, t, a, l, u = r.rstrip("\n").split("\t")
    a = a.split("\n")[0].replace("极客湾", "").strip() or "Wikimedia Commons"
    CRED[n + ".jpg"] = f"Photo: {a[:40]} / Wikimedia Commons, {l}"
FOTO = {}
def foto(naam):
    if naam not in FOTO:
        im = Image.open(E / naam).convert("RGB")
        k = max(W_ / im.width, H_ / im.height) * 1.25          # ruimte voor zoom/pan
        FOTO[naam] = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    return FOTO[naam]
def foto_frame(naam, fx, z0, z1, p):
    im = foto(naam); z = z0 + (z1 - z0) * (0.5 - 0.5 * math.cos(math.pi * p))
    cw, ch = W_ * 1.25 / z, H_ * 1.25 / z
    cw, ch = min(cw, im.width), min(ch, im.height)
    fx = fx + 0.08 * (p - 0.5)                                       # zachte pan
    cx = min(max(fx * im.width, cw / 2), im.width - cw / 2); cy = im.height / 2
    return im.crop((round(cx - cw / 2), round(cy - ch / 2), round(cx + cw / 2), round(cy + ch / 2))).resize((W_, H_), Image.BILINEAR)

def achtergrond():
    y = np.linspace(0, 1, H_)[:, None, None]
    a = np.array([10, 14, 26])[None, None] * (1 - y) + np.array([30, 10, 16])[None, None] * y
    return Image.fromarray(np.broadcast_to(a, (H_, W_, 3)).astype(np.uint8))
BG = achtergrond()
def kop(d, tekst, y=230, maat=78, kleur=(255, 255, 255)):
    f = F(BLACK, maat); w = d.textlength(tekst, font=f)
    d.text(((W_ - w) / 2, y), tekst, font=f, fill=kleur, stroke_width=4, stroke_fill=(0, 0, 0))
ease = lambda p: 1 - (1 - min(max(p, 0), 1)) ** 3

def balken(p, titel, a_lab, a_val, a_txt, b_lab, b_val, b_txt, kleur_a, kleur_b, bron):
    im = BG.copy(); d = ImageDraw.Draw(im); kop(d, titel, 300, 70)
    basis, hoog = 1180, 640; mx = max(a_val, b_val)
    for i, (lab, val, txt, kl) in enumerate([(a_lab, a_val, a_txt, kleur_a), (b_lab, b_val, b_txt, kleur_b)]):
        x0 = 190 + i * 400; h = hoog * val / mx * ease(p * 1.6 - i * 0.35)
        d.rounded_rectangle((x0, basis - h, x0 + 300, basis), 18, fill=kl)
        f = F(BLACK, 64); w = d.textlength(txt, font=f)
        if h > 5: d.text((x0 + 150 - w / 2, basis - h - 90), txt, font=f, fill=(255, 255, 255))
        f2 = F(BOLD, 44)
        for k, r in enumerate(lab.split("\n")):
            w = d.textlength(r, font=f2); d.text((x0 + 150 - w / 2, basis + 25 + k * 52), r, font=f2, fill=(220, 220, 230))
    f3 = F(BOLD, 28); d.text((60, 1820), bron, font=f3, fill=(150, 150, 165))
    return im

import datetime as _d
_r = json.load(open(H / "nvda.json"))["chart"]["result"][0]
K = [(str(_d.datetime.fromtimestamp(t, _d.UTC).date()), c) for t, c in zip(_r["timestamp"], _r["indicators"]["quote"][0]["close"]) if c and str(_d.datetime.fromtimestamp(t, _d.UTC).date()) >= "2026-01-01"]
def koers(p):
    im = BG.copy(); d = ImageDraw.Draw(im); kop(d, "NVIDIA STOCK (2026)", 260, 76)
    x0, x1, y0, y1 = 90, 990, 520, 1180; v = [k[1] for k in K]; lo, hi = 100, 250
    pts = [(x0 + (x1 - x0) * i / (len(v) - 1), y1 - (y1 - y0) * (c - lo) / (hi - lo)) for i, c in enumerate(v)]
    for g in (100, 150, 200, 250):
        y = y1 - (y1 - y0) * (g - lo) / (hi - lo); d.line((x0, y, x1, y), fill=(60, 64, 80), width=2)
        d.text((x0 - 5, y - 40), f"${g}", font=F(BOLD, 30), fill=(140, 140, 160))
    n = max(2, int(len(pts) * ease(p * 4.0)))
    d.line(pts[:n], fill=(235, 60, 60), width=9, joint="curve")
    top = max(range(len(v)), key=lambda i: v[i])
    if n > top:
        tx, ty = pts[top]; d.ellipse((tx - 14, ty - 14, tx + 14, ty + 14), fill=(255, 255, 255))
        d.text((tx - 200, ty - 75), f"${v[top]:.0f} (Oct)", font=F(BOLD, 40), fill=(255, 255, 255))
    lo_i = min(range(top, len(v)), key=lambda i: v[i])
    if n > lo_i and lo_i < len(v) - 1:
        lx, ly = pts[lo_i]; d.ellipse((lx - 11, ly - 11, lx + 11, ly + 11), fill=(255, 255, 255))
        d.text((lx - 150, ly + 10), f"${v[lo_i]:.0f}", font=F(BOLD, 38), fill=(255, 255, 255))
    if n >= len(pts):
        ex, ey = pts[-1]; d.ellipse((ex - 14, ey - 14, ex + 14, ey + 14), fill=(255, 210, 0))
        d.text((ex - 190, ey + 25), f"${v[-1]:.0f}", font=F(BLACK, 56), fill=(255, 210, 0))
        d.text((ex - 330, ey - 150), "+2.7% Dec 1", font=F(BOLD, 40), fill=(90, 220, 120))
        if p > 0.5: kop(d, "-34% FROM PEAK", 1230, 100, (235, 60, 60))
    d.text((60, 1820), "Close prices, Jan 2 - Dec 1 2026. Source: Yahoo Finance", font=F(BOLD, 28), fill=(150, 150, 165))
    return im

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
    s10 = [z for z in Z if z[3] == "s8"][0]
    if t < s10[0]: return
    p = ease((t - s10[0]) / 0.5)
    d.rounded_rectangle((70, 330, 1010, 330 + 300 * p), 30, fill=(12, 12, 20))
    if p > 0.9:
        kop(d, "REAL THREAT", 365, 86, (235, 60, 60)); kop(d, "OR", 460, 60); kop(d, "JUST NOISE?", 530, 80, (90, 220, 120))

def frame(t):
    z = scene_op(t); sc = z[3]; soort, naam, fx, z0, z1 = SC[sc]; a, b = scene_bereik(sc); p = (t - a) / max(0.1, b - a)
    if soort == "foto":
        im = foto_frame(naam, fx, z0, z1, p)
        sch = np.linspace(0, 1, H_)[:, None]; m = np.clip((sch - 0.55) / 0.35, 0, 1) * 0.75
        arr = np.asarray(im).astype(np.float32) * (1 - m[..., None]); im = Image.fromarray(arr.astype(np.uint8))
        ImageDraw.Draw(im).text((40, 1860), CRED.get(naam, ""), font=F(BOLD, 24), fill=(170, 170, 180))
    elif soort == "rente":
        im = balken(p, "LAST QUARTER", "Interest\nbill", 846, "$846M", "Operating\nprofit", 207, "$207M",
                    (235, 60, 60), (90, 180, 255), "Q3 2026, company report via Yahoo Finance / 24/7 Wall St")
    elif soort == "omzet":
        im = balken(p, "REVENUE (Q3)", "2025", 1.37, "$1.37B", "2026", 3.66, "$3.66B",
                    (110, 110, 130), (90, 220, 120), "Q3 2026 vs Q3 2025, company report via TokenPost")
    else:
        im = koers(p)
    if t < 0.35:                                                   # korte flits bij seconde 0: beweging
        im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.35 * (1 - t / 0.35))
    d = ImageDraw.Draw(im); eindtekst(d, t); ondertitel(d, t)
    return im

if __name__ == "__main__":
    if "--plaat" in sys.argv:                                      # controleplaat: één frame per zin (midden)
        tijden = [(z[0] + z[1]) / 2 for z in Z]
        tn = [frame(t).resize((270, 480)) for t in tijden]
        pl = Image.new("RGB", (270 * 5, 480 * 2), (0, 0, 0))
        for i, x in enumerate(tn): pl.paste(x, ((i % 5) * 270, (i // 5) * 480))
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
