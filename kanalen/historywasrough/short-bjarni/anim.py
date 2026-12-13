"""History Was Rough short: Bjarni Herjolfsson (986). Stokpop-motor uit geschiedenis/proef-volga2/anim.py."""
import sys, math, random, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HIER = Path(__file__).parent
sys.path.insert(0, str(HIER.parents[2] / "geschiedenis" / "proef-volga2"))
import anim as A
W, H, FPS, INK, F = A.W, A.H, A.FPS, A.INK, A.F
boil, wob, camera, poppetje, label, blob, pad = A.boil, A.wob, A.camera, A.poppetje, A.label, A.blob, A.pad
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (HIER / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:]}
S1, S2, S3, S4 = T[2][0] - 0.3, T[4][0] - 0.3, T[9][0] - 0.3, T[11][0] - 0.3
EIND = T[13][1] + 1.3
BG = {n: Image.open(HIER / "afbeeldingen" / f"{n}.png").convert("RGB").resize((1280, 720)) for n in ("perkament", "mist", "kust", "haven")}
BJ = dict(tuniek=(140, 62, 50), riem=(70, 50, 35)); BEMAN = dict(tuniek=(96, 112, 80), riem=(60, 45, 30)); LEIF = dict(tuniek=(70, 92, 132), riem=(150, 120, 60))
GRIJS = (150, 150, 140)


def helm(img, x, y, s, kijk=1):
    d = ImageDraw.Draw(img); hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.022))
    d.chord((x - hr * 1.08, hy - hr * 1.15, x + hr * 1.08, hy + hr * 0.6), 180, 360, fill=GRIJS, outline=INK, width=lw)
    d.line((x - hr * 1.08, hy - hr * 0.28, x + hr * 1.08, hy - hr * 0.28), fill=INK, width=lw)


def viking(img, x, y, s, t, rr, kl, baard, kijk=1, metHelm=True, **kw):
    poppetje(img, x, y, s, t, rr, kl, "geen" if metHelm else "haar", baard, kijk=kijk, **kw)
    if metHelm: helm(img, x, y, s, kijk)


def bootje(d, x, y, kijk, rr):
    hull = wob([(x - 34, y - 6), (x + 34, y - 6), (x + 22, y + 10), (x - 22, y + 10)], rr, 1)
    d.polygon(hull, fill=(120, 80, 50), outline=INK); d.line([(x, y - 6), (x, y - 52)], fill=INK, width=4)
    d.polygon(wob([(x - 20, y - 48), (x + 20, y - 48), (x + 20, y - 16), (x - 20, y - 16)], rr, 1), fill=(235, 225, 205), outline=INK)
    for k in (-10, 0, 10): d.line([(x + k, y - 48), (x + k, y - 16)], fill=(160, 50, 40), width=4)


# ---------- kaart (Noord-Atlantische Oceaan) ----------
LAND = {"GREENLAND": blob(640, 230, 300, 230, 11), "ICELAND": blob(1240, 330, 120, 70, 4), "NORWAY": blob(1760, 470, 130, 330, 9),
        "AMERICA": [(-50, 440), (150, 470), (290, 560), (330, 700), (290, 820), (210, 900), (120, 1130), (-50, 1130)]}
PLAN = [(1180, 380), (1000, 470), (830, 500), (720, 470)]
ECHT = [(1180, 380), (1000, 560), (760, 760), (470, 800), (390, 700), (400, 560), (560, 500), (720, 470)]


def zee(img, w2s, rr, route, u, kop_t, t, labels):
    d = ImageDraw.Draw(img)
    for naam, poly in LAND.items():
        p = wob([w2s(*q) for q in poly], rr, 1.5); d.polygon(p, fill=(205, 190, 150)); d.line(p + [p[0]], fill=INK, width=4)
    for naam, (x, y), a in labels:
        if a > 0: label(img, naam, *w2s(x, y), a, rr, groot=54)
    rp = [w2s(*q) for q in pad(route, u)]
    for a, b in zip(rp, rp[1:]):
        L = math.dist(a, b)
        for q in np.arange(0, L, 26):
            q1 = min(L, q + 14); d.line([(a[0] + (b[0] - a[0]) * q / L, a[1] + (b[1] - a[1]) * q / L), (a[0] + (b[0] - a[0]) * q1 / L, a[1] + (b[1] - a[1]) * q1 / L)], fill=(150, 40, 30), width=6)
    kop = rp[-1]; vor = rp[-2] if len(rp) > 1 else (kop[0] + 1, kop[1])
    bootje(d, kop[0], kop[1] + 6 * math.sin(t * 3), 1 if kop[0] >= vor[0] else -1, rr)


def kaart(t):
    (w2s, k), box = camera(t, 0, S1, 1.0, 1.15, 0.6, 0.45)
    img = BG["perkament"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA"); rr = boil(t)
    u = min(1, max(0, (t - 1.5) / (S1 - 1.5))) * 0.62
    zee(img, w2s, rr, PLAN, u, 0, t, [("Iceland", (1240, 250), min(1, t / 0.6)), ("Greenland", (640, 150), min(1, max(0, (t - 2) / 0.5)))])
    a = min(1, max(0, (t - 0.2) / 0.5))
    if a: label(img, "986 AD", 1500, 960, a, rr, groot=96)
    return img


def kaart2(t):
    (w2s, k), box = camera(t, S4, EIND, 1.12, 1.0, 0.1, 0.35)
    img = BG["perkament"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA"); rr = boil(t)
    u = min(1, max(0, (t - S4 - 0.3) / 3.2))
    zee(img, w2s, rr, ECHT, u, 0, t, [("Iceland", (1240, 250), 1), ("Greenland", (640, 150), 1), ("America", (150, 1000), min(1, max(0, (t - T[11][0] - 1.0) / 0.5)))])
    a = min(1, max(0, (t - T[12][0]) / 0.4))
    if a:
        x, y = w2s(500, 930); label(img, "never landed", x, y, a, rr, w2s(330, 760), groot=52)
    return img


# ---------- mist ----------
def _mistlaag(seed):
    g = Image.new("L", (W * 2, H), 0); d = ImageDraw.Draw(g); r = random.Random(seed)
    for _ in range(60):
        x, y, rx, ry = r.uniform(0, W * 2), r.uniform(H * 0.2, H), r.uniform(150, 420), r.uniform(60, 160)
        d.ellipse((x - rx, y - ry, x + rx, y + ry), fill=r.randint(90, 200))
    return g.filter(ImageFilter.GaussianBlur(60))
MIST = [_mistlaag(1), _mistlaag(2)]


def mist(t):
    (w2s, k), box = camera(t, S1, S2, 1.0, 1.18, 0.5, 0.5)
    img = BG["mist"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA"); rr = boil(t)
    sterk = min(1, (t - S1) / 1.5) * (1 - max(0, (t - (S2 - 1.0)) / 1.0) * 0.8)
    for i, laag in enumerate(MIST):
        off = int((t * (40 + 30 * i)) % W)
        m = laag.crop((off, 0, off + W, H)).point(lambda v: int(v * sterk * (0.75 if i else 0.6)))
        img.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 232), Image.new("L", (W, H), 234), Image.new("L", (W, H), 236), m)))
    for n, (dx, dy) in enumerate(((-120, -330), (10, -400), (130, -340))):
        a = min(1, max(0, (t - T[3][0] - n * 0.5) / 0.4)) * (1 - max(0, (t - (S2 - 0.6)) / 0.6))
        x, y = w2s(960 + dx, 620 + dy); label(img, "?", x, y + 8 * math.sin(t * 2 + n), a, rr, groot=110)
    return img


# ---------- kust (aan dek) ----------
def kust(t):
    draai = max(0, min(1, (t - (T[8][0] + 1.6)) / 2.4))
    (w2s, k), box = camera(t, S2, T[8][0] + 1.6, 1.12, 1.05, 0.2, 0.35)
    if draai: (w2s, k), box = camera(draai, 0, 1, 1.05, 1.12, 0.35, 1.0)
    img = BG["kust"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA"); rr = boil(t)
    smeek = T[7][0] - 0.2 < t < T[8][0] + 0.4
    nee = T[8][0] < t < T[8][0] + 1.6
    hop = abs(math.sin(t * 5)) * 18 if smeek else 0
    sx, sy = w2s(820, 1020)
    viking(img, sx, sy - hop, 470 * k, t, rr, BEMAN, (90, 70, 50), kijk=-1, metHelm=False,
           armL=(215, 215) if t > T[4][1] - 0.6 and not smeek else ((240, 290) if smeek else (100, 95)),
           armR=(-60, -100) if smeek else (80, 85))
    bx, by = w2s(1450, 1030); kijk = (1 if math.sin((t - T[8][0]) * 9) > 0 else -1) if nee else -1
    viking(img, bx, by, 540 * k, t, rr, BJ, (190, 120, 60), kijk=kijk, armL=(100, 95), armR=(-10, -40) if nee else (80, 85))
    a = min(1, max(0, (t - T[5][0]) / 0.4)) * (1 - draai)
    if a:
        x, y = w2s(420, 330); label(img, "Not Greenland...", x, y - 80, a, rr, (x, y), groot=58)
    a2 = min(1, max(0, (t - T[8][0] + 0.1) / 0.3)) * (1 - draai)
    if a2: label(img, "No.", bx - 30 * k, by - 540 * k * 1.25, a2, rr, groot=80)
    return img


# ---------- haven Groenland ----------
def haven(t):
    (w2s, k), box = camera(t, S3, S4, 1.04, 1.14, 0.3, 0.6)
    img = BG["haven"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA"); rr = boil(t)
    lt = t - S3; stop = 3.0; lx = 120 + min(lt, stop) * 170
    sx, sy = w2s(lx, 990)
    viking(img, sx, sy, 440 * k, t, rr, LEIF, (225, 185, 100), loop=(lt * 1.5) % 1 if lt < stop else 0, kijk=1)
    bx, by = w2s(1180, 980)
    wijs = T[9][0] + 1.0 < t
    viking(img, bx, by, 440 * k, t, rr, BJ, (175, 165, 155), kijk=-1, metHelm=False, armL=(100, 95), armR=(-25, -25) if wijs else (80, 85))
    a = min(1, max(0, (t - T[10][0]) / 0.4))
    if a: label(img, "Leif Erikson", sx, sy - 440 * k * 1.25, a, rr, (sx, sy - 440 * k * 1.05), groot=60)
    return img


def frame(t):
    scenes = [(0, kaart), (S1, mist), (S2, kust), (S3, haven), (S4, kaart2)]
    i = max(j for j, (a, _) in enumerate(scenes) if a <= t)
    img = scenes[i][1](t); a = scenes[i][0]
    if i and a <= t < a + 0.5: img = Image.blend(scenes[i - 1][1](a - 0.01), img, (t - a) / 0.5)
    if t > EIND - 0.8: img = Image.blend(img, Image.new("RGBA", img.size, (20, 16, 14, 255)), (t - EIND + 0.8) / 0.8)
    if t < 0.4: img = Image.blend(Image.new("RGBA", img.size, (20, 16, 14, 255)), img, t / 0.4)
    return img.convert("RGB")


if __name__ == "__main__":
    (HIER / "video").mkdir(exist_ok=True)
    if "--still" in sys.argv:
        ts = [4.0, 10.5, 15.5, 21.0, 24.5, 30.0, 35.5, 39.5]
        ims = [frame(t).resize((640, 360)) for t in ts]; o = Image.new("RGB", (1280, 1440))
        for n, im in enumerate(ims): o.paste(im, ((n % 2) * 640, (n // 2) * 360))
        o.save(HIER / "video/stills.jpg"); raise SystemExit
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(HIER / "video/stil.mp4")], stdin=subprocess.PIPE)
    for n in range(int(EIND * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print("beeld klaar", EIND)
