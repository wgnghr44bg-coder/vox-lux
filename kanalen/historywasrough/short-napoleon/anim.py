"""History Was Rough short (staand 1080x1920, beeldvullend, veel actie): Napoleon en de konijnenjacht (1807)."""
import sys, math, random, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
HIER = Path(__file__).parent
sys.path.insert(0, str(HIER.parents[2] / "geschiedenis" / "proef-volga2"))
import anim as A
W, H, FPS, INK = 1080, 1920, 30, A.INK
boil, wob, poppetje = A.boil, A.wob, A.poppetje
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (HIER / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:]}
S = [0, T[2][0] - 0.3, T[4][0] - 0.3, T[13][0] - 0.3]
EIND = T[18][1] + 1.5
BG = {n: Image.open(HIER / "staand" / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.BICUBIC) for n in ("veld", "vlot", "koets")}
NAP = dict(tuniek=(42, 52, 98), riem=(235, 225, 200)); BER = dict(tuniek=(110, 38, 40), riem=(230, 200, 90))
JAG = dict(tuniek=(78, 98, 62), riem=(80, 60, 40)); ALEX = dict(tuniek=(225, 225, 215), riem=(60, 90, 150))


def label(img, tekst, x, y, a, rr, pijl=None, groot=46):
    return                                   # eigenaar 13 dec: geen losse teksten in beeld (alleen titel begin + ondertitels)
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if pijl:
        q = wob([(x, y + groot * 0.6), pijl], rr, 2)
        d.line(q, fill=(20, 18, 18, int(255 * a)), width=12); d.line(q, fill=(255, 255, 255, int(255 * a)), width=5)
    d.text((x, y), tekst, font=A.F(groot), fill=(255, 255, 255, int(255 * a)), anchor="mm", stroke_width=max(4, groot // 12), stroke_fill=(20, 18, 18, int(255 * a)))
    img.alpha_composite(lay)


def cam(naam, t, t0, t1, z0, z1, fy=0.6, fx=0.5):
    u = min(1, max(0, (t - t0) / (t1 - t0))); u = u * u * (3 - 2 * u); z = z0 + (z1 - z0) * u
    cw, ch = W / z, H / z; cx, cy = (W - cw) * fx, (H - ch) * fy
    img = BG[naam].crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC).convert("RGBA")
    return img, (lambda x, y: ((x - cx) * z, (y - cy) * z)), z


# ---- CONTROLE: staat iedereen op de grond / het dek? (eigenaar 13 dec: "op het raft staat hij ook op het water") ----
GROND = {"veld": [(-300, 1150), (1400, 1150), (1400, 2100), (-300, 2100)],
         "koets": [(-300, 1380), (1400, 1380), (1400, 2100), (-300, 2100)],
         "vlot": [(205, 1195), (345, 1250), (530, 1305), (800, 1290), (950, 1322), (640, 1350)]}
FOUTEN = set()


def binnen(p, poly):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1: c = not c
    return c


def staat(scene, wx, wy, wie, t):
    if not binnen((wx, wy), GROND[scene]): FOUTEN.add(f"{wie} staat niet op de grond in '{scene}' (wereld {wx:.0f},{wy:.0f}) rond t={t:.1f}s")


def steek(img, x, y, s, kijk=1, kl=(25, 25, 30)):      # bicorne (steek) van Napoleon
    d = ImageDraw.Draw(img); hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.02))
    d.chord((x - hr * 1.7, hy - hr * 1.75, x + hr * 1.7, hy - hr * 0.15), 180, 360, fill=kl, outline=INK, width=lw)
    d.rectangle((x - hr * 1.7, hy - hr * 1.0, x + hr * 1.7, hy - hr * 0.8), fill=kl)
    d.ellipse((x + kijk * hr * 0.3 - hr * 0.22, hy - hr * 1.35, x + kijk * hr * 0.3 + hr * 0.22, hy - hr * 0.95), fill=(40, 60, 150), outline=(200, 40, 40), width=max(2, lw // 2))


def pet(img, x, y, s, kijk=1):
    d = ImageDraw.Draw(img); hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.02))
    d.chord((x - hr * 1.0, hy - hr * 1.25, x + hr * 1.0, hy + hr * 0.1), 180, 360, fill=(60, 75, 45), outline=INK, width=lw)
    d.line((x, hy - hr * 0.55, x + kijk * hr * 1.5, hy - hr * 0.5), fill=INK, width=lw * 2)


def fig(img, x, y, s, t, rr, kl, hoed, baard=None, kijk=1, **kw):
    poppetje(img, x, y, s, t, rr, kl, "geen", baard, kijk=kijk, **kw)
    if hoed == "steek": steek(img, x, y, s, kijk)
    elif hoed == "pet": pet(img, x, y, s, kijk)


def hand(x, y, s, t, arm, zij="R"):
    """precies dezelfde rekensom als poppetje(): waar zit de hand (scherm)"""
    a1, a2 = arm; ad = math.sin(t * 2.2) * s * 0.006; schouder = -s * 0.68 + ad
    sx = s * 0.08 * (-1 if zij == "L" else 1)
    ex, ey = sx + math.cos(math.radians(a1)) * s * 0.17, schouder + s * 0.02 + math.sin(math.radians(a1)) * s * 0.17
    return x + ex + math.cos(math.radians(a2)) * s * 0.16, y + ey + math.sin(math.radians(a2)) * s * 0.16, a2


def zwaai(t):                                  # arm die de zweep zwaait
    w = math.sin(t * 7)
    return (-45 + 30 * w, -80 + 45 * w)


def zweep(d, x, y, s, t, rr, arm):
    hx, hy, a2 = hand(x, y, s, t, arm)
    d.line((hx, hy, hx + math.cos(math.radians(a2)) * s * 0.07, hy + math.sin(math.radians(a2)) * s * 0.07), fill=(60, 40, 20), width=9)   # handvat
    bx, by = hx + math.cos(math.radians(a2)) * s * 0.07, hy + math.sin(math.radians(a2)) * s * 0.07
    pts = [(bx, by)]
    for k in range(1, 8):                      # koord volgt met vertraging: slingert achter de hand aan
        hoek = math.radians(a2 + 25 * k * math.sin(t * 7 - k * 0.5))
        bx += math.cos(hoek) * s * 0.06; by += math.sin(hoek) * s * 0.06 + k * 1.5; pts.append((bx, by))
    d.line(wob(pts, rr, 1.2), fill=(70, 45, 25), width=7, joint="curve")


def konijn(d, x, y, r, kijk, kl, t, ph):
    hop = abs(math.sin(t * 9 + ph)) * r * 0.9; y -= hop
    d.ellipse((x - r * 1.1, y - r * 0.8, x + r * 1.1, y + r * 0.6), fill=kl, outline=INK, width=3)
    hx = x + kijk * r * 0.95; hy = y - r * 0.75
    for e in (-0.25, 0.25):
        d.ellipse((hx + e * r - r * 0.16, hy - r * 1.5, hx + e * r + r * 0.16, hy - r * 0.3), fill=kl, outline=INK, width=3)
    d.ellipse((hx - r * 0.55, hy - r * 0.5, hx + r * 0.55, hy + r * 0.45), fill=kl, outline=INK, width=3)
    d.ellipse((hx + kijk * r * 0.2 - 4, hy - 7, hx + kijk * r * 0.2 + 4, hy + 1), fill=INK)
    d.ellipse((x - kijk * r * 1.15 - r * 0.3, y - r * 0.5, x - kijk * r * 1.15 + r * 0.3, y + r * 0.05), fill=(250, 250, 245), outline=INK, width=2)


KL = [(150, 130, 110), (120, 100, 85), (190, 180, 165), (95, 85, 75), (230, 225, 215)]
R = random.Random(4)
KON = []
for n in range(140):
    hok = n % 3
    KON.append(dict(start=(720 + hok * 130 + R.uniform(-40, 40), 1520 + R.uniform(-20, 30)), doel=(R.uniform(20, 620), R.uniform(1360, 1720)),
                    v=R.uniform(0.6, 1.6), ph=R.uniform(0, 6), kl=KL[n % 5], r=R.uniform(20, 30), wacht=R.uniform(0, 2.2), zichtbaar=n < 25))


def konijnen(img, w2s, z, t, rr):
    """t relatief: <0 in hok; 0..: rennen naar de mannen; 'zichtbaar' = alleen de eersten zie je bij het openen"""
    d = ImageDraw.Draw(img); lijst = []
    for k in KON:
        if t < 0:
            if not k["zichtbaar"] or t < -2.6: continue
            x, y = k["start"][0] + math.sin(k["ph"]) * 30, k["start"][1] + 40; kijk = -1; tt = 0
        else:
            u = max(0, t - k["wacht"]) * k["v"] / 2.2
            if u <= 0: x, y = k["start"]; kijk = -1
            elif u < 1:
                x = k["start"][0] + (k["doel"][0] - k["start"][0]) * u; y = k["start"][1] + (k["doel"][1] - k["start"][1]) * u; kijk = -1
            else:
                x = k["doel"][0] + math.sin(t * 3 + k["ph"]) * 25; y = k["doel"][1] + math.cos(t * 2.3 + k["ph"]) * 12; kijk = 1 if math.sin(t * 2 + k["ph"]) > 0 else -1
            tt = t
        lijst.append((y, x, k, kijk, tt))
    for y, x, k, kijk, tt in sorted(lijst, key=lambda q: q[0]):
        sx, sy = w2s(x, y); konijn(d, sx, sy, k["r"] * z, kijk, k["kl"], tt, k["ph"])


def hokken(img, w2s, z, open_):
    d = ImageDraw.Draw(img)
    for h in range(3):
        x, y = w2s(720 + h * 130, 1560)
        d.rectangle((x - 55 * z, y - 80 * z, x + 55 * z, y), fill=(150, 110, 60), outline=INK, width=4)
        for k in (-25, 0, 25): d.line((x + k * z, y - 80 * z, x + k * z, y), fill=INK, width=3)
        if open_: d.polygon([(x - 55 * z, y), (x + 55 * z, y), (x + 70 * z, y + 30 * z), (x - 70 * z, y + 30 * z)], fill=(150, 110, 60), outline=INK)


def veld(t):
    rr = boil(t)
    if t < S[1]:                                   # haak: Napoleon rent, golf konijnen erachter
        img, w2s, z = cam("veld", t, 0, S[1], 1.15, 1.05, 0.75)
        x, y = w2s(380, 1500); staat("veld", 380, 1500, "Napoleon", t)
        fig(img, x, y, 520 * z, t, rr, NAP, "steek", kijk=-1, loop=(t * 2.2) % 1, armL=(230, 280), armR=(-50, -100))
        konijnen(img, w2s, z, 2.0 + t * 0.15, rr)
        a = min(1, max(0, (t - 0.5) / 0.4))
        if a: label(img, "1807", 820, 620, a, rr, groot=110)
        return img
    img, w2s, z = cam("veld", t, S[2], S[3], 1.0, 1.1, 0.75)
    open_ = t > T[5][0] + 0.3; ren = t - T[7][0] + 0.3
    hokken(img, w2s, z, open_)
    sw = ren > 1.5
    jx, jy = w2s(110, 1420); staat("veld", 110, 1420, "jager", t); staat("veld", 300, 1490, "Napoleon", t); staat("veld", 590, 1510, "Berthier", t)
    zw = t > T[11][0] - 0.2
    fig(img, jx, jy, 430 * z, t, rr, JAG, "pet", kijk=1, armL=(100, 95), armR=zwaai(t) if zw else ((-40, -60) if sw else (80, 85)))
    if zw: zweep(ImageDraw.Draw(img), jx, jy, 430 * z, t, rr, zwaai(t))
    nx, ny = w2s(300, 1490); schrik = ren > 0
    fig(img, nx + (math.sin(t * 30) * 4 if sw else 0), ny, 520 * z, t, rr, NAP, "steek", kijk=1,
        armL=(230, 290) if schrik else (100, 95), armR=(-50, -100) if schrik else (80, 85))
    bx, by = w2s(590, 1510); wijs = T[4][0] < t < T[5][1] + 0.5
    fig(img, bx, by, 480 * z, t, rr, BER, "steek", kijk=1 if not schrik else -1, armL=(100, 95) if not sw else (230, 280), armR=zwaai(t + 0.4) if zw else ((-10, -20) if wijs else ((-50, -100) if sw else (80, 85))))
    if zw: zweep(ImageDraw.Draw(img), bx, by, 480 * z, t + 0.4, rr, zwaai(t + 0.4))
    konijnen(img, w2s, z, ren if open_ else -3, rr) if ren > 0 else konijnen(img, w2s, z, -1 if open_ else -3, rr)
    if T[9][0] - 0.2 < t < T[11][0]:                     # zin 9: springen tegen zijn benen op
        dd = ImageDraw.Draw(img)
        for k in range(7):
            ph = k * 0.9; h = abs(math.sin(t * 6 + ph)) * 230 * z
            sx, sy = w2s(220 + k * 28, 1500)
            konijn(dd, sx, sy - h, 27 * z, 1 if k < 4 else -1, KL[k % 5], 0, 0)
    a = min(1, max(0, (t - T[4][0] - 1.2) / 0.4)) * (1 - min(1, max(0, (t - T[5][0]) / 0.4)))
    if a: label(img, "Berthier", bx + 120, by - 480 * z * 1.25, a, rr, (bx + 20, by - 480 * z * 1.05), groot=64)
    a = min(1, max(0, (t - T[8][0]) / 0.3))
    if a: label(img, "HUNDREDS", 540, 600, a, rr, groot=110)
    if T[12][0] < t: label(img, "nothing worked", 540, 760, min(1, (t - T[12][0]) / 0.3), rr, groot=72)
    return img


def vlot(t):
    img, w2s, z = cam("vlot", t, S[1], S[2], 1.55, 1.7, 0.9, 0.62); rr = boil(t)
    staat("vlot", 610, 1325, "Napoleon", t); staat("vlot", 830, 1314, "tsaar", t)
    nx, ny = w2s(610, 1325); ax, ay = w2s(830, 1314)
    hand = T[2][0] < t < T[3][0]
    fig(img, nx, ny, 330 * z, t, rr, NAP, "steek", kijk=1, armL=(100, 95), armR=(10, 0) if hand else (80, 85))
    fig(img, ax, ay, 340 * z, t, rr, ALEX, None, (200, 160, 90), kijk=-1, armL=(170, 180) if hand else (100, 95), armR=(80, 85))
    a = min(1, max(0, (t - T[2][0] - 1.0) / 0.4))
    if a: label(img, "peace treaty, Tilsit", 540, 560, a * (1 - min(1, max(0, (t - T[3][0]) / 0.3))), rr, groot=70)
    if t > T[3][0]:                                  # denkwolk met konijn
        a = min(1, (t - T[3][0]) / 0.4); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        hx, hy = nx, ny - 330 * z * 0.95
        for k, (dx, dy, rr2) in enumerate(((60, -90, 14), (110, -170, 22))): d.ellipse((hx + dx - rr2, hy + dy - rr2, hx + dx + rr2, hy + dy + rr2), fill=(255, 255, 255, int(240 * a)), outline=INK + (int(255 * a),), width=4)
        cx, cy = hx + 230, hy - 330; d.ellipse((cx - 170, cy - 120, cx + 170, cy + 120), fill=(255, 255, 255, int(240 * a)), outline=INK + (int(255 * a),), width=5)
        img.alpha_composite(lay)
        if a > 0.5: konijn(ImageDraw.Draw(img), cx, cy + 40, 42, 1, KL[0], t, 0)
    return img


def binnen_raam(img, box, teken):
    """teken iets op een laag en laat alleen het deel binnen het raam (box) zien: zo zit het IN de koets"""
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); teken(lay)
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).rectangle(box, fill=255)
    img.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", img.size, 0), m))


def koets(t):
    img, w2s, z = cam("koets", t, S[3] + 2.0, S[3] + 3.6, 1.0, 1.55, 0.78); rr = boil(t)
    lt = t - S[3]; d = ImageDraw.Draw(img)
    DEUR = (420, 980, 545, 1295); GROND_Y = 1440
    deur_open = lt > 1.9
    if deur_open:                                            # deur open: donker interieur + opengeslagen deur
        a0, a1 = w2s(DEUR[0], DEUR[1]), w2s(DEUR[2], DEUR[3])
        d.rectangle((a0[0], a0[1], a1[0], a1[1]), fill=(40, 22, 22), outline=INK, width=4)
        d.rectangle((a0[0] + 8, a0[1] + 120 * z, a1[0] - 8, a0[1] + 190 * z), fill=(140, 50, 50))   # rode bank
        q = [w2s(DEUR[0], DEUR[1]), w2s(DEUR[0] - 95, DEUR[1] + 25), w2s(DEUR[0] - 95, DEUR[3] - 10), w2s(DEUR[0], DEUR[3])]
        d.polygon(wob(q, rr, 1.5), fill=(28, 28, 32), outline=(200, 160, 60))
    # Napoleon: rent naar de deur, stapt in, zit daarna achter het linkerraam
    if lt < 2.0:
        u = lt / 2.0; x = 60 + (480 - 60) * u; nx, ny = w2s(x, GROND_Y); staat("koets", x, GROND_Y, "Napoleon", t)
        fig(img, nx, ny, 470 * z, t, rr, NAP, "steek", kijk=1, loop=(lt * 2.4) % 1, armL=(230, 290), armR=(-50, -100))
    elif lt < 2.7:
        u = (lt - 2.0) / 0.7; nx, ny = w2s(482, GROND_Y - 160 * u)
        s_ = 470 * z * (1 - 0.25 * u)
        binnen_raam(img, (0, 0, W, w2s(0, DEUR[3])[1] + (1 - u) * 400), lambda L: fig(L, nx, ny, s_, t, rr, NAP, "steek", kijk=1, armL=(200, 230), armR=(-60, -110)))
    else:
        r0, r1 = w2s(325, 998), w2s(390, 1112); hx = (r0[0] + r1[0]) / 2
        schrik = math.sin(t * 7) > 0
        binnen_raam(img, (r0[0], r0[1], r1[0], r1[1]),
                    lambda L: fig(L, hx + math.sin(t * 5) * 6, r0[1] + 50 * z + 0.848 * 190 * z, 190 * z, t, rr, NAP, "steek", kijk=1 if schrik else -1, armL=(230, 280), armR=(-50, -100)))
    # konijnen: rennen achter hem aan; een deel springt door de open deur naar binnen
    g = random.Random(9); lijst = []
    for n in range(45):
        v = g.uniform(0.8, 1.5); w = g.uniform(0.2, 1.6); ph = g.uniform(0, 6); kl = KL[n % 5]; ex = g.uniform(0, 420); ey = g.uniform(-30, 200)
        uu = max(0, lt - w) * v / 2.2
        if n < 12 and deur_open and uu > 1:
            q = min(1, (uu - 1) / 0.35 - n * 0.04)
            if q >= 1: continue
            if q < 0: q = 0
            bx = 380 + (482 - 380) * q; by = GROND_Y - math.sin(q * math.pi) * 260 - q * 230
        else:
            uu = min(1, uu); bx = -80 + (400 - ex + 80) * uu; by = GROND_Y + ey
        lijst.append((by, bx, kl, ph))
    for by, bx, kl, ph in sorted(lijst):
        sx, sy = w2s(bx, by); konijn(d, sx, sy, 26 * z, 1, kl, lt, ph)
    if t > T[14][0] + 1.2:                                   # konijnen zitten nu ook IN de koets (rechterraam)
        r0, r1 = w2s(558, 995), w2s(645, 1130)
        binnen_raam(img, (r0[0], r0[1], r1[0], r1[1]),
                    lambda L: [konijn(ImageDraw.Draw(L), r0[0] + 28 + k * 34, r1[1] - 18, 24 * z, -1, KL[k], t, k) for k in range(3)])
    a = min(1, max(0, (t - T[16][0]) / 0.4)) * (1 - min(1, max(0, (t - T[17][0] - 0.5) / 0.3)))
    if a:                                                    # zin 16: de konijnen denken aan eten (wortel), zonder tekst
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); A_ = int(255 * a)
        for (cx, cy, rb) in ((190, 1440, 14), (240, 1370, 22)): dl.ellipse((cx - rb, cy - rb, cx + rb, cy + rb), fill=(255, 255, 255, A_), outline=INK + (A_,), width=4)
        bx, by = 340, 1230; dl.ellipse((bx - 120, by - 85, bx + 120, by + 85), fill=(255, 255, 255, A_), outline=INK + (A_,), width=5)
        dl.polygon([(bx - 70, by - 20), (bx + 60, by - 2), (bx - 70, by + 22)], fill=(240, 130, 40, A_), outline=INK + (A_,))
        for k in (-14, 0, 14): dl.line((bx - 70, by, bx - 105, by + k * 2 - 4), fill=(70, 150, 60, A_), width=8)
        img.alpha_composite(lay)
    for n, dx in enumerate((-260, 0, 260)):
        a = min(1, max(0, (t - T[18][0] - n * 0.3) / 0.3))
        if a: label(img, "?", 540 + dx, 700 + 12 * math.sin(t * 3 + n), a, rr, groot=150)
    return img


# ---- ondertitels zoals Market Doodle (eigenaar 13 dec): HOOFDLETTERS, max 4 woorden, woord dat klinkt = geel ----
import json
from PIL import ImageFont
FB, FS = "C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/segoeuib.ttf"
GEEL = (255, 214, 64)
SW = json.load(open(HIER / "woorden.json", encoding="utf-8"))
ZIN = {}
for w in SW: ZIN.setdefault(w[0], []).append(w)
FSUB = ImageFont.truetype(FS, 58)


def ondertitel(img, t):
    zi = [z for z in ZIN if T[z][0] - 0.05 <= t <= T[z][1] + 0.25]
    if not zi: return
    ws = ZIN[zi[-1]]; d = ImageDraw.Draw(img); stukken, cur = [], []
    for w in ws:
        if cur and sum(d.textlength(v[1].upper() + " ", font=FSUB) for v in cur + [w]) > W - 60: stukken.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 4 or w[1][-1:] in ".?!,:": stukken.append(cur); cur = []
    if cur: stukken.append(cur)
    stuk = next((q for q in stukken if t <= q[-1][3] + 0.1), stukken[-1])
    br = sum(d.textlength(w[1].upper() + " ", font=FSUB) for w in stuk); x = W / 2 - br / 2
    for w in stuk:
        d.text((x, 1600), w[1].upper(), font=FSUB, fill=GEEL if w[2] <= t <= w[3] + 0.05 else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(w[1].upper() + " ", font=FSUB)


def titel(img, t):                              # alleen de eerste seconden in beeld
    a = 1 if t < 2.8 else max(0, 1 - (t - 2.8) / 0.5)
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for tekst, y, gr, kl in (("NAPOLEON WAS DEFEATED", 300, 78, (255, 255, 255)), ("BY RABBITS", 400, 104, GEEL)):
        d.text((W / 2, y), tekst, font=ImageFont.truetype(FB, gr), fill=kl + (int(255 * a),), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0, int(255 * a)))
    img.alpha_composite(lay)


SC = [veld, vlot, veld, koets]


def frame(t):
    i = max(j for j, a in enumerate(S) if a <= t)
    img = SC[i](t)
    if i and S[i] <= t < S[i] + 0.4: img = Image.blend(SC[i - 1](S[i] - 0.01), img, (t - S[i]) / 0.4)
    titel(img, t); ondertitel(img, t)
    if t > EIND - 0.8: img = Image.blend(img, Image.new("RGBA", img.size, (14, 12, 12, 255)), (t - EIND + 0.8) / 0.8)
    return img.convert("RGB")


if __name__ == "__main__":
    (HIER / "video").mkdir(exist_ok=True)
    if "--blad" in sys.argv:                  # CONTROLEBLAD: per zin een beeld + de zin, om te checken dat het gebeurt
        from PIL import ImageFont
        f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15); n = len(T); kol = 6; rij = (n + kol - 1) // kol
        o = Image.new("RGB", (kol * 216, rij * 430), (255, 255, 255)); d = ImageDraw.Draw(o)
        for k, z in enumerate(sorted(T)):
            tt = (T[z][0] + T[z][1]) / 2; im = frame(tt).resize((216, 384)); x0, y0 = (k % kol) * 216, (k // kol) * 430
            o.paste(im, (x0, y0)); tekst = " ".join(w[1] for w in ZIN.get(z, []))
            d.multiline_text((x0 + 3, y0 + 386), "\n".join([tekst[i:i + 30] for i in range(0, len(tekst), 30)][:3]), font=f, fill=(0, 0, 0))
        o.save(HIER / "video/controleblad.jpg"); print("FOUTEN:", sorted(FOUTEN) or "geen"); raise SystemExit
    if "--still" in sys.argv:
        ts = [2.0, 10.0, 36.0, 36.3, 36.6, 37.0, 38.5, 44.0, 49.0, 57.0]
        ims = [frame(t).resize((216, 384)) for t in ts]; o = Image.new("RGB", (1080, 768))
        for n, im in enumerate(ims): o.paste(im, ((n % 5) * 216, (n // 5) * 384))
        o.save(HIER / "video/stills.jpg"); raise SystemExit
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(HIER / "video/stil.mp4")], stdin=subprocess.PIPE)
    for n in range(int(EIND * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print("beeld klaar", EIND)
    if FOUTEN: print("CONTROLE FOUT:", *sorted(FOUTEN), sep="\n  "); raise SystemExit(2)
    print("controle: iedereen staat op de grond")
