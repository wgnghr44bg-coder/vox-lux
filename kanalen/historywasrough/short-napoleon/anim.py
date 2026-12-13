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
    KON.append(dict(start=(680 + hok * 125 + R.uniform(-35, 35), 1600 + R.uniform(0, 40)), doel=(R.uniform(20, 620), R.uniform(1360, 1720)),
                    v=R.uniform(0.6, 1.6), ph=R.uniform(0, 6), kl=KL[n % 5], r=R.uniform(20, 30), wacht=R.uniform(0, 2.2), zichtbaar=n < 25))


def konijnen(img, w2s, z, t, rr):
    """t relatief: <0 in hok; 0..: rennen naar de mannen; 'zichtbaar' = alleen de eersten zie je bij het openen"""
    d = ImageDraw.Draw(img); lijst = []
    for k in KON:
        if t < 0:
            continue                                  # dicht: de konijnen zitten IN de kisten (getekend door hokken)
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


HOUT, HOUT_D, HOUT_L, BINNEN = (168, 122, 70), (118, 82, 45), (196, 152, 98), (46, 32, 24)


def hokken(img, w2s, z, open_t, t, rr):
    """drie houten konijnenkisten: deksel, zijkant, spijlen met konijnen erachter; voorklep valt open (open_t = sec sinds openen, <0 = dicht)"""
    d = ImageDraw.Draw(img)
    for h in range(3):
        x, y = w2s(680 + h * 125, 1575); bw, bh, dp = 118 * z, 100 * z, 34 * z
        L, R, T_, B = x - bw / 2, x + bw / 2, y - bh, y
        d.ellipse((L - 10 * z, B - 10 * z, R + dp + 14 * z, B + 14 * z), fill=(70, 90, 50))                       # schaduw
        d.polygon([(L, T_), (R, T_), (R + dp, T_ - dp * 0.7), (L + dp, T_ - dp * 0.7)], fill=HOUT_L, outline=INK)   # deksel
        d.polygon([(R, T_), (R + dp, T_ - dp * 0.7), (R + dp, B - dp * 0.7), (R, B)], fill=HOUT_D, outline=INK)     # zijkant
        for k in (1, 2): d.line((R + dp * k / 3, T_ - dp * 0.7 * k / 3, R + dp * k / 3, B - dp * 0.7 * k / 3), fill=INK, width=2)
        d.rectangle((L, T_, R, B), fill=BINNEN, outline=INK, width=4)                                             # donker binnen
        hop = open_t >= 0
        for k in range(2):                                                                                         # konijnen binnen
            kx = L + bw * (0.3 + 0.4 * k) + (math.sin(t * 2 + h + k) * 6 * z)
            konijn(d, kx, B - 16 * z, 23 * z, -1 if k == 0 else 1, KL[(h + k) % 5], t if hop else 0, h + k)
        u = 0 if open_t < 0 else min(1, open_t / 0.5)                                                              # voorklep
        if u < 1:
            top = T_ + (B - T_) * u * 0.98
            for q in range(6):                                                                                     # spijlen
                xx = L + 8 * z + q * (bw - 16 * z) / 5; d.line((xx, top, xx, B), fill=HOUT, width=max(4, int(7 * z)))
            d.rectangle((L, top - 6 * z, R, top + 6 * z), fill=HOUT, outline=INK, width=2)
            d.rectangle((L, B - 10 * z, R, B), fill=HOUT, outline=INK, width=2)
        else:                                                                                                      # klep ligt plat als plankje
            d.polygon([(L, B), (R, B), (R - 10 * z, B + 28 * z), (L - 14 * z, B + 28 * z)], fill=HOUT, outline=INK)
            for q in range(1, 5): d.line((L + q * bw / 5, B, L + q * bw / 5 - 3 * z, B + 28 * z), fill=HOUT_D, width=3)
        d.rectangle((L, T_, R, B), outline=INK, width=4)
        for cx in (L, R): d.line((cx, T_, cx, B), fill=HOUT_D, width=max(5, int(9 * z)))                          # hoekstijlen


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
    img, w2s, z = cam("veld", t, S[2], S[3], 1.0, 1.04, 0.75)
    open_ = t > T[5][0] + 0.3; ren = t - T[7][0] + 0.3
    hokken(img, w2s, z, (t - T[5][0] - 0.3) if open_ else -1, t, rr)
    sw = ren > 1.5
    jx, jy = w2s(110, 1420); staat("veld", 110, 1420, "jager", t); staat("veld", 300, 1490, "Napoleon", t); staat("veld", 555, 1510, "Berthier", t)
    zw = t > T[11][0] - 0.2
    fig(img, jx, jy, 430 * z, t, rr, JAG, "pet", kijk=1, armL=(100, 95), armR=zwaai(t) if zw else ((-40, -60) if sw else (80, 85)))
    if zw: zweep(ImageDraw.Draw(img), jx, jy, 430 * z, t, rr, zwaai(t))
    nx, ny = w2s(300, 1490); schrik = ren > 0
    fig(img, nx + (math.sin(t * 30) * 4 if sw else 0), ny, 520 * z, t, rr, NAP, "steek", kijk=1,
        armL=(230, 290) if schrik else (100, 95), armR=(-50, -100) if schrik else (80, 85))
    bx, by = w2s(555, 1510); wijs = T[4][0] < t < T[5][1] + 0.5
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


DEUR_POLY = [(424, 992), (541, 992), (541, 1258), (522, 1286), (482, 1296), (442, 1286), (424, 1258)]
RAAM_L, RAAM_R = (325, 998, 390, 1112), (558, 995, 645, 1130)


def _masker(poly_of_box):
    m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
    (dm.polygon if isinstance(poly_of_box, list) else dm.rectangle)(poly_of_box, fill=255); return m


M_DEUR, M_RAAM_L, M_RAAM_R = _masker(DEUR_POLY), _masker(RAAM_L), _masker(RAAM_R)
DEURPANEEL = BG["koets"].crop((420, 985, 546, 1300)).convert("RGBA")


def in_masker(base, m, teken):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); teken(lay)
    base.paste(lay, (0, 0), Image.composite(lay.getchannel("A"), Image.new("L", (W, H), 0), m))


def koets(t):
    """koets blijft heel: de deur zwaait open (scharnier links), binnen zie je Napoleon en de konijnen, daarna gaat hij weer dicht"""
    lt = t - S[3]; rr = boil(t); GROND_Y = 1440
    base = BG["koets"].convert("RGBA").copy()
    OPEN0, DICHT = 1.9, T[15][0] - S[3]
    deur = 0 if lt < OPEN0 else (min(1, (lt - OPEN0) / 0.35) if lt < DICHT else max(0, 1 - (lt - DICHT) / 0.35))
    zit = lt > 2.7
    def napoleon_zit(L, x, voet, s_):
        schrik = math.sin(t * 7) > 0
        fig(L, x + math.sin(t * 5) * 4, voet, s_, t, rr, NAP, "steek", kijk=1 if schrik else -1, armL=(230, 280), armR=(-50, -100))
    if deur > 0:                                                      # deuropening: donker interieur met rode bank
        def binnenkant(L):
            dl = ImageDraw.Draw(L); dl.polygon(DEUR_POLY, fill=(52, 30, 28)); dl.rectangle((424, 1150, 541, 1200), fill=(150, 52, 48), outline=INK)
            dl.rectangle((424, 1200, 541, 1300), fill=(70, 36, 32))
            if zit: napoleon_zit(L, 482, 1062 + 0.848 * 230, 230)
            n_in = 0 if lt < T[14][0] - S[3] + 0.6 else min(3, int((lt - (T[14][0] - S[3] + 0.6)) / 0.4) + 1)
            for k in range(n_in): konijn(dl, 445 + k * 38, 1190, 20, 1, KL[k], t, k)
        in_masker(base, M_DEUR, binnenkant)
        w = int(126 * (1 - 0.62 * deur)) or 1                         # deurpaneel zwaait naar links open (perspectief: smaller)
        paneel = DEURPANEEL.resize((w, 315), Image.BICUBIC); sch = int(18 * deur)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lay.paste(paneel, (424 - w, 985 + sch // 2))
        ImageDraw.Draw(lay).rectangle((424 - w, 985 + sch // 2, 424, 1300 + sch // 2), outline=(200, 160, 60), width=3)
        base.alpha_composite(lay)
    if lt >= DICHT and zit:                                           # deur weer dicht: Napoleon achter het linkerraam, konijnen achter het rechterraam
        in_masker(base, M_RAAM_L, lambda L: napoleon_zit(L, 357, 1050 + 0.848 * 190 - 0.16 * 190 * 0.2, 190))
        in_masker(base, M_RAAM_R, lambda L: [konijn(ImageDraw.Draw(L), 580 + k * 30, 1112, 22, -1, KL[k], t, k) for k in range(3)])
    # camera
    u = min(1, max(0, (lt - 2.0) / 1.6)); u = u * u * (3 - 2 * u); z = 1.0 + 0.55 * u
    cw, ch = W / z, H / z; cx, cy = (W - cw) * 0.5, (H - ch) * 0.78
    img = base.crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC)
    w2s = lambda x, y: ((x - cx) * z, (y - cy) * z)
    if lt < 2.0:                                                      # rent naar de deur
        uu = lt / 2.0; x = 60 + (482 - 60) * uu; nx, ny = w2s(x, GROND_Y); staat("koets", x, GROND_Y, "Napoleon", t)
        fig(img, nx, ny, 470 * z, t, rr, NAP, "steek", kijk=1, loop=(lt * 2.4) % 1, armL=(230, 290), armR=(-50, -100))
    elif lt < 2.7:                                                    # stapt in: verdwijnt door de deuropening
        uu = (lt - 2.0) / 0.7; nx, ny = w2s(482, GROND_Y - 150 * uu); s_ = 470 * z * (1 - 0.35 * uu)
        o0 = w2s(424, 992); o1 = w2s(541, 1300)
        m = Image.new("L", (W, H), 255); ImageDraw.Draw(m).rectangle((0, 0, W, o1[1] - (o1[1] - o0[1]) * uu * 0.9), fill=255)
        ImageDraw.Draw(m).rectangle((0, o1[1] - (o1[1] - o0[1]) * uu * 0.9, W, H), fill=255)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fig(lay, nx, ny, s_, t, rr, NAP, "steek", kijk=1, armL=(200, 230), armR=(-60, -110))
        lay.putalpha(Image.eval(lay.getchannel("A"), lambda v: int(v * (1 - max(0, uu - 0.6) / 0.4))))
        img.alpha_composite(lay)
    d = ImageDraw.Draw(img); g = random.Random(9); lijst = []
    for n in range(45):                                               # konijnen rennen erachteraan; 12 springen door de open deur
        v = g.uniform(0.8, 1.5); w0 = g.uniform(0.2, 1.6); ph = g.uniform(0, 6); kl = KL[n % 5]; ex = g.uniform(0, 420); ey = g.uniform(-30, 200)
        uu = max(0, lt - w0) * v / 2.2
        if n < 12 and deur > 0.5 and uu > 1:
            q = (uu - 1) / 0.35 - n * 0.04
            if q >= 1: continue
            q = max(0, q); bx = 380 + (482 - 380) * q; by = GROND_Y - math.sin(q * math.pi) * 260 - q * 230
        else:
            uu = min(1, uu); bx = -80 + (400 - ex + 80) * uu; by = GROND_Y + ey
        lijst.append((by, bx, kl, ph))
    for by, bx, kl, ph in sorted(lijst):
        sx, sy = w2s(bx, by); konijn(d, sx, sy, 26 * z, 1, kl, lt, ph)
    a = min(1, max(0, (t - T[16][0]) / 0.4)) * (1 - min(1, max(0, (t - T[17][0] - 0.5) / 0.3)))
    if a:                                                             # zin 16: konijnen denken aan eten (wortel), zonder tekst
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); A_ = int(255 * a)
        for (qx, qy, rb) in ((190, 1440, 14), (240, 1370, 22)): dl.ellipse((qx - rb, qy - rb, qx + rb, qy + rb), fill=(255, 255, 255, A_), outline=INK + (A_,), width=4)
        bx, by = 340, 1230; dl.ellipse((bx - 120, by - 85, bx + 120, by + 85), fill=(255, 255, 255, A_), outline=INK + (A_,), width=5)
        dl.polygon([(bx - 70, by - 20), (bx + 60, by - 2), (bx - 70, by + 22)], fill=(240, 130, 40, A_), outline=INK + (A_,))
        for k in (-14, 0, 14): dl.line((bx - 70, by, bx - 105, by + k * 2 - 4), fill=(70, 150, 60, A_), width=8)
        img.alpha_composite(lay)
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
