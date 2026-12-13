"""Proef 13 dec 2026: geschiedenis in geschetste stijl met bewegende stokpoppetjes (eigen ontwerp, met code getekend).
Kaart met route (code), twee decors (ComfyUI), poppetjes lopen/gebaren/schrijven, inktlijnen 'koken' licht (handgetekend gevoel).
Gebruik: python anim.py  -> video/proef-volga.mp4
"""
import math, random, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HIER = Path(__file__).parent
W, H, FPS = 1920, 1080, 30
INK = (38, 32, 30)
F = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", n)
TIJD = [l.split("\t") for l in (HIER / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:]]
T = {int(r[0]): (float(r[1]), float(r[2])) for r in TIJD}
SWI, S2, S3 = T[2][0] - 0.7, T[5][0] - 0.7, T[6][0] - 0.15
EIND = T[8][1] + 1.3
BG = {n: Image.open(HIER / "afbeeldingen" / f"{n}.png").convert("RGB") for n in ("oever", "schip", "perkament", "winter")}


def boil(t):                     # lijnen veranderen 8x per seconde een beetje: handgetekend
    return random.Random(int(t * 8))


def wob(pts, r, a=1.6):
    return [(x + r.uniform(-a, a), y + r.uniform(-a, a)) for x, y in pts]


def lijn(d, pts, w, r, kl=INK):
    p = wob(pts, r)
    d.line(p, fill=kl, width=w, joint="curve")
    for x, y in (p[0], p[-1]): d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=kl)


def camera(t, t0, t1, z0, z1, px0, px1):
    """crop-box in 1280x720-ruimte; terug: functie wereld(1920-ruimte) -> scherm, en de box."""
    u = min(1, max(0, (t - t0) / (t1 - t0))); u = u * u * (3 - 2 * u)
    z = z0 + (z1 - z0) * u; cw, ch = 1280 / z, 720 / z
    cx = (1280 - cw) * (px0 + (px1 - px0) * u); cy = (720 - ch) * 0.55
    k = W / cw
    return (lambda x, y: ((x * 1280 / W - cx) * k, (y * 720 / H - cy) * k), k * 1280 / W), (cx, cy, cx + cw, cy + ch)


# ---------------- poppetje ----------------
def poppetje(img, x, y, s, t, r, kl, hoofddeksel, baard, loop=0.0, armL=(200, 250), armR=(-20, 70), kijk=1, adem=True, boek=False, schrijf=0):
    """x,y = voeten (scherm), s = lengte in px. hoeken in graden (0 = rechts, 90 = omlaag)."""
    SS = 2; bw, bh = int(s * 1.2), int(s * 1.25)
    lay = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = bw / 2, bh - s * 0.08
    P = lambda px, py: ((ox + px) * SS, (oy + py) * SS)
    lw = max(3, int(s * 0.022)) * SS
    ad = math.sin(t * 2.2) * s * 0.006 if adem else 0
    heup = -s * 0.40; schouder = -s * 0.68 + ad; hr = s * 0.16; hy = schouder - hr * 1.05
    # benen
    for k in (1, -1):
        a = math.sin(loop * 2 * math.pi) * 22 * k
        vx = math.sin(math.radians(a)) * s * 0.40; vy = math.cos(math.radians(a)) * s * 0.40
        lift = max(0, math.sin(loop * 2 * math.pi + (0 if k == 1 else math.pi))) * s * 0.03 if loop else 0
        lijn(d, [P(k * s * 0.04, heup), P(k * s * 0.04 + vx, heup + vy - lift)], lw, r)
        fx, fy = P(k * s * 0.04 + vx, heup + vy - lift)
        d.line([(fx, fy), (fx + kijk * s * 0.06 * SS, fy)], fill=INK, width=lw)
    # tuniek
    tun = [P(-s * 0.09, schouder), P(s * 0.09, schouder), P(s * 0.16, heup + s * 0.10), P(-s * 0.16, heup + s * 0.10)]
    tun = wob(tun, r, 1.2 * SS); d.polygon(tun, fill=kl["tuniek"]); d.line(tun + [tun[0]], fill=INK, width=lw)
    if kl.get("riem"): lijn(d, [P(-s * 0.125, heup - s * 0.02), P(s * 0.125, heup - s * 0.02)], lw, r, kl["riem"])
    # armen (2 delen)
    hand = {}
    for zij, (a1, a2) in (("L", armL), ("R", armR)):
        sx = s * 0.08 * (-1 if zij == "L" else 1)
        e = (sx + math.cos(math.radians(a1)) * s * 0.17, schouder + s * 0.02 + math.sin(math.radians(a1)) * s * 0.17)
        h = (e[0] + math.cos(math.radians(a2)) * s * 0.16, e[1] + math.sin(math.radians(a2)) * s * 0.16)
        lijn(d, [P(sx, schouder + s * 0.02), P(*e), P(*h)], lw, r); hand[zij] = h
    if boek:                                   # open boek in de linkerhand, pen in de rechter
        bx, by = hand["L"]; bx += kijk * s * 0.03
        pg = [P(bx - s * 0.09, by - s * 0.03), P(bx + s * 0.09, by - s * 0.03), P(bx + s * 0.08, by + s * 0.05), P(bx - s * 0.08, by + s * 0.05)]
        d.polygon(pg, fill=(236, 226, 196)); d.line(pg + [pg[0]], fill=INK, width=lw // 2 + 1)
        d.line([P(bx, by - s * 0.03), P(bx, by + s * 0.05)], fill=INK, width=lw // 2)
        for q in range(3): d.line([P(bx + kijk * s * 0.015, by - s * 0.01 + q * s * 0.02), P(bx + kijk * s * (0.015 + 0.05 * min(1, schrijf * 3 - q)), by - s * 0.01 + q * s * 0.02)], fill=(90, 80, 70), width=max(1, lw // 3)) if schrijf * 3 > q else None
        px, py = hand["R"]; lijn(d, [P(px, py), P(px + s * 0.03, py - s * 0.07)], max(2, lw // 2), r, (110, 70, 40))
    # hoofd
    hx = 0; d.ellipse([*P(hx - hr, hy - hr), *P(hx + hr, hy + hr)], fill=(250, 248, 242), outline=INK, width=lw)
    if baard:
        b = [P(-hr * 0.62, hy + hr * 0.55), P(hr * 0.62, hy + hr * 0.55), P(hr * 0.3, hy + hr * 1.12), P(0, hy + hr * 1.25), P(-hr * 0.3, hy + hr * 1.12)]
        b = wob(b, r, 1.0 * SS); d.polygon(b, fill=baard); d.line(b + [b[0]], fill=INK, width=lw // 2 + 1)
    if hoofddeksel == "tulband":
        tb = [*P(-hr * 1.05, hy - hr * 1.25), *P(hr * 1.05, hy - hr * 0.25)]
        d.ellipse(tb, fill=(238, 234, 222), outline=INK, width=lw)
        d.arc([*P(-hr * 0.8, hy - hr * 1.05), *P(hr * 0.8, hy - hr * 0.4)], 200, 340, fill=INK, width=lw // 2)
    elif hoofddeksel == "haar":
        hp = [P(-hr * 1.04, hy - hr * 0.2), P(-hr * 0.8, hy - hr * 0.85), P(0, hy - hr * 1.1), P(hr * 0.8, hy - hr * 0.85), P(hr * 1.04, hy - hr * 0.2), P(hr * 0.55, hy - hr * 0.62), P(-hr * 0.55, hy - hr * 0.62)]
        hp = wob(hp, r, 1.0 * SS); d.polygon(hp, fill=baard); d.line(hp + [hp[0]], fill=INK, width=lw // 2 + 1)
        lijn(d, [P(-kijk * hr * 0.95, hy - hr * 0.2), P(-kijk * hr * 1.05, hy + hr * 0.7)], lw * 2, r, baard)          # lang haar achter
    # ogen (knipperen)
    knip = (t % 3.7) < 0.12
    for k in (-1, 1):
        ex, ey = P(kijk * hr * 0.35 + k * hr * 0.28, hy - hr * 0.05)
        if knip: d.line([(ex - 4 * SS, ey), (ex + 4 * SS, ey)], fill=INK, width=SS * 2)
        else: d.ellipse([ex - hr * 0.09 * SS, ey - hr * 0.12 * SS, ex + hr * 0.09 * SS, ey + hr * 0.12 * SS], fill=INK)
    lay = lay.resize((bw, bh), Image.LANCZOS)
    sch = Image.new("RGBA", (int(s * 0.5), int(s * 0.08)), (0, 0, 0, 0))
    ImageDraw.Draw(sch).ellipse((0, 0, sch.width, sch.height), fill=(40, 30, 20, 60))
    img.alpha_composite(sch.filter(ImageFilter.GaussianBlur(4)), (int(x - sch.width / 2), int(y - sch.height / 2)))
    img.alpha_composite(lay, (int(x - ox), int(y - oy)))


IBN = dict(tuniek=(118, 92, 62), riem=(180, 150, 80))
RUS = dict(tuniek=(84, 104, 126), riem=(70, 50, 35))


def label(img, tekst, x, y, a, rr, pijl=None, groot=46):
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((x, y), tekst, font=F(groot), fill=(*INK, int(255 * a)), anchor="mm")
    if pijl: d.line(wob([(x, y + 34), pijl], rr, 2), fill=(*INK, int(255 * a)), width=4)
    img.alpha_composite(lay)


# ---------------- kaart ----------------
def blob(cx, cy, rx, ry, seed, n=40):
    g = random.Random(seed)
    ruis = [g.uniform(0.85, 1.12) for _ in range(6)]
    return [(cx + rx * math.cos(a) * (1 + 0.08 * math.sin(3 * a + seed)) * ruis[int(k / n * 6)],
             cy + ry * math.sin(a) * (1 + 0.06 * math.cos(5 * a + seed))) for k, a in enumerate(np.linspace(0, 2 * math.pi, n, endpoint=False))]


ZWART, KASP = blob(520, 560, 330, 150, 3), blob(1000, 640, 120, 230, 7)
VOLGA = [(780, 60), (880, 140), (1000, 200), (1110, 280), (1180, 360), (1120, 430), (1040, 470), (1010, 430 + 0)]
ROUTE = [(860, 990), (1050, 930), (1280, 850), (1460, 770), (1440, 640), (1340, 500), (1230, 380), (1110, 290)]


def pad(pts, u):
    L = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; tot = sum(L) * u; uit = [pts[0]]
    for (a, b), l in zip(zip(pts, pts[1:]), L):
        if tot >= l: uit.append(b); tot -= l
        else: uit.append((a[0] + (b[0] - a[0]) * tot / l, a[1] + (b[1] - a[1]) * tot / l)); break
    return uit


def kaart(t):
    w2s, box = camera(t, 0, SWI, 1.0, 1.12, 0.3, 0.55)[0][0], camera(t, 0, SWI, 1.0, 1.12, 0.3, 0.55)[1]
    img = BG["perkament"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA")
    rr = boil(t); d = ImageDraw.Draw(img)
    for poly in (ZWART, KASP):
        p = wob([w2s(*q) for q in poly], rr, 1.5); d.polygon(p, fill=(176, 196, 200)); d.line(p + [p[0]], fill=INK, width=4)
    d.line(wob([w2s(*q) for q in VOLGA], rr, 1.5), fill=(110, 140, 160), width=7, joint="curve")
    d.line(wob([w2s(*q) for q in [(760, 1080), (830, 990), (900, 900)]], rr, 1.5), fill=(110, 140, 160), width=6)   # Tigris
    for naam, (x, y), gr in (("BLACK SEA", (520, 560), 40), ("CASPIAN\nSEA", (1000, 640), 34), ("Volga", (930, 80), 40)):
        sx, sy = w2s(x, y); d.multiline_text((sx, sy), naam, font=F(gr), fill=(70, 90, 100), anchor="mm", align="center")
    u = min(1, max(0, (t - 1.2) / (SWI - 1.6)))
    rp = [w2s(*q) for q in pad(ROUTE, u)]
    for k, (a, b) in enumerate(zip(rp, rp[1:])):                  # stippellijn
        L = math.dist(a, b)
        for q in np.arange(0, L, 26):
            p0 = (a[0] + (b[0] - a[0]) * q / L, a[1] + (b[1] - a[1]) * q / L); q1 = min(L, q + 14)
            d.line([p0, (a[0] + (b[0] - a[0]) * q1 / L, a[1] + (b[1] - a[1]) * q1 / L)], fill=(150, 40, 30), width=6)
    for naam, q, toon in (("Baghdad", ROUTE[0], 0.3), ("Bulgar", ROUTE[-1], SWI - 1.2)):
        a = min(1, max(0, (t - toon) / 0.4)); sx, sy = w2s(*q)
        d.ellipse((sx - 10, sy - 10, sx + 10, sy + 10), fill=(150, 40, 30), outline=INK, width=3)
        if a: label(img, naam, sx + (90 if naam == "Baghdad" else -110), sy + (20 if naam == "Baghdad" else -10), a, rr)
    kop = rp[-1]
    vorige = rp[-2] if len(rp) > 1 else (kop[0] - 1, kop[1])
    kijk = 1 if kop[0] >= vorige[0] else -1
    poppetje(img, kop[0], kop[1] - 4, 150, t, rr, IBN, "tulband", (60, 45, 35), loop=(t * 1.6) % 1 if u < 1 else 0, kijk=kijk,
             armL=(110, 100), armR=(70, 80))
    a = min(1, max(0, (t - 0.2) / 0.5))
    if a:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        dl.text((150, 120), "921 AD", font=F(84), fill=(150, 40, 30, int(230 * a)), anchor="lm"); img.alpha_composite(lay)
    return img


# ---------------- decors ----------------
def oever(t):
    (w2s, k), box = camera(t, S2, S3, 1.02, 1.12, 0.1, 0.5)
    img = BG["oever"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA"); rr = boil(t)
    lt = t - S2; stop = 2.6; wx = -150 + min(lt, stop) * 330
    loopt = lt < stop
    sx, sy = w2s(wx, 930)
    verbaasd = t > T[5][1] - 1.6
    poppetje(img, sx, sy, 430 * k, t, rr, IBN, "tulband", (60, 45, 35), loop=(lt * 1.5) % 1 if loopt else 0, kijk=1,
             armL=(100, 95) if not verbaasd else (230, 300), armR=(80, 85) if not verbaasd else (-50, -100))
    return img


def schip(t):
    (w2s, k), box = camera(t, S3, EIND, 1.06, 1.0, 0.45, 0.6)
    img = BG["schip"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA"); rr = boil(t)
    lt = t - S3
    gebaar = math.sin(lt * 3) if T[7][0] - 0.2 < t < T[7][1] + 0.6 else 0
    sx, sy = w2s(1000, 940)
    poppetje(img, sx, sy, 560 * k, t, rr, RUS, "haar", (205, 150, 70), kijk=-1, armL=(150, 120), armR=(-30 - 25 * gebaar, -80 - 30 * gebaar))
    schrijf = max(0, min(1, (t - T[8][0]) / 2.0))
    sx2, sy2 = w2s(560, 950)
    poppetje(img, sx2, sy2, 430 * k, t, rr, IBN, "tulband", (60, 45, 35), kijk=1, boek=True, schrijf=schrijf,
             armL=(120, 10), armR=(95, -10 - 15 * math.sin(t * 9) * (schrijf > 0 and schrijf < 1)))
    a = min(1, max(0, (t - T[7][0] + 0.1) / 0.4))
    label(img, "the Rus", sx - 30, sy - 560 * k * 1.22, a, rr, (sx - 10, sy - 560 * k * 1.0), groot=64)
    return img


def sneeuw(img, t, sterk, seed=5):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); g = random.Random(seed)
    for laag, (n, gr, sn) in enumerate(((140, 3, 240), (70, 6, 420))):
        for _ in range(int(n * sterk)):
            x0, y0, v = g.uniform(0, W * 1.6), g.uniform(-H, H), g.uniform(0.7, 1.3)
            x = (x0 - t * sn * v * 1.4) % (W * 1.3) - W * 0.15; y = (y0 + t * sn * v * 0.55) % H
            d.ellipse((x - gr, y - gr, x + gr, y + gr), fill=(245, 248, 255, 200 if laag else 150))
    img.alpha_composite(lay)


def winter(t):
    (w2s, k), box = camera(t, SWI, S2, 1.0, 1.16, 0.2, 0.45)
    img = BG["winter"].crop(tuple(int(v) for v in box)).resize((W, H), Image.BICUBIC).convert("RGBA"); rr = boil(t)
    lt = t - SWI; eng = t > T[4][0] - 0.2
    wx = 150 + min(lt, T[4][0] - SWI) * 70                       # sjokt langzaam tegen de wind in
    sx, sy = w2s(wx, 940)
    tril = math.sin(t * 40) * 3 * k                                  # rillen
    ijs = min(1, max(0, (t - (T[3][0] + 3.2)) / 1.2))               # baard bevriest bij "beard froze"
    baard = tuple(int(a + (b - a) * ijs) for a, b in zip((60, 45, 35), (215, 232, 245)))
    kijk = 1 if not eng else (1 if math.sin((t - T[4][0]) * 2.2) > 0 else -1)
    poppetje(img, sx + tril, sy, 420 * k, t, rr, IBN, "tulband", baard, loop=(lt * 0.9) % 1 if not eng else 0, kijk=kijk,
             armL=(60, 140), armR=(120, 200))                         # armen om zich heen geslagen
    if ijs > 0.2:
        g = random.Random(int(t * 6)); d = ImageDraw.Draw(img); hx, hy = sx + tril, sy - 420 * k * 0.72
        for _ in range(4):
            px, py = hx + g.uniform(-30, 30) * k, hy + g.uniform(-5, 40) * k
            d.line((px - 7, py, px + 7, py), fill=(255, 255, 255), width=2); d.line((px, py - 7, px, py + 7), fill=(255, 255, 255), width=2)
    sneeuw(img, t, 1.0 + (0.8 if eng else 0))
    donker = 0.18 + (0.22 * min(1, (t - T[4][0] + 0.2) / 1.5) if eng else 0)
    v = Image.new("RGBA", img.size, (0, 0, 0, 0)); dv = ImageDraw.Draw(v)
    for i in range(12):
        dv.rectangle((i * 18, i * 12, W - i * 18, H - i * 12), outline=(10, 15, 30, int(255 * donker * (1 - i / 12))), width=20)
    img.alpha_composite(v.filter(ImageFilter.GaussianBlur(30)))
    return img


def frame(t):
    scenes = [(0, kaart), (SWI, winter), (S2, oever), (S3, schip)]
    k = max(i for i, (a, _) in enumerate(scenes) if a <= t)
    img = scenes[k][1](t)
    a = scenes[k][0]; dur = 0.6 if k in (1, 2) else 0.25
    if k and a <= t < a + dur:
        img = Image.blend(scenes[k - 1][1](a - 0.01), img, (t - a) / dur)
    if t > EIND - 0.8: img = Image.blend(img, Image.new("RGBA", img.size, (20, 16, 14, 255)), (t - EIND + 0.8) / 0.8)
    if t < 0.4: img = Image.blend(Image.new("RGBA", img.size, (20, 16, 14, 255)), img, t / 0.4)
    return img.convert("RGB")


if __name__ == "__main__":
    import sys
    (HIER / "video").mkdir(exist_ok=True)
    if "--still" in sys.argv:
        for t in (4.0, 10.0, 17.5, 22.5, 28.0, 36.5): frame(t).save(HIER / f"video/still-{t}.jpg")
        raise SystemExit
    stil = HIER / "video/stil.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(stil)], stdin=subprocess.PIPE)
    for i in range(int(EIND * FPS)):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("beeld klaar", EIND)
