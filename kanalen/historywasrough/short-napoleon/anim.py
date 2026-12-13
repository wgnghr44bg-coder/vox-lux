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
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if pijl:
        q = wob([(x, y + groot * 0.6), pijl], rr, 2)
        d.line(q, fill=(20, 18, 18, int(255 * a)), width=12); d.line(q, fill=(255, 255, 255, int(255 * a)), width=5)
    d.text((x, y), tekst, font=A.F(groot), fill=(255, 255, 255, int(255 * a)), anchor="mm", stroke_width=max(4, groot // 12), stroke_fill=(20, 18, 18, int(255 * a)))
    img.alpha_composite(lay)


def cam(naam, t, t0, t1, z0, z1, fy=0.6):
    u = min(1, max(0, (t - t0) / (t1 - t0))); u = u * u * (3 - 2 * u); z = z0 + (z1 - z0) * u
    cw, ch = W / z, H / z; cx, cy = (W - cw) / 2, (H - ch) * fy
    img = BG[naam].crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC).convert("RGBA")
    return img, (lambda x, y: ((x - cx) * z, (y - cy) * z)), z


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


def zweep(d, x, y, s, t, rr):
    a = math.sin(t * 9) * 1.1; hx, hy = x + s * 0.22, y - s * 0.78
    pts = [(hx + math.cos(a - 0.9 + k * 0.12) * s * 0.11 * k, hy - math.sin(a - 0.9 + k * 0.12) * s * 0.11 * k + math.sin(t * 20 + k) * 6) for k in range(7)]
    d.line(wob(pts, rr, 1.5), fill=(70, 45, 25), width=6, joint="curve")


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
        x, y = w2s(380, 1500)
        fig(img, x, y, 520 * z, t, rr, NAP, "steek", kijk=-1, loop=(t * 2.2) % 1, armL=(230, 280), armR=(-50, -100))
        konijnen(img, w2s, z, 2.0 + t * 0.15, rr)
        a = min(1, max(0, (t - 0.5) / 0.4))
        if a: label(img, "1807", 820, 620, a, rr, groot=110)
        return img
    img, w2s, z = cam("veld", t, S[2], S[3], 1.0, 1.1, 0.75)
    open_ = t > T[5][0] + 0.3; ren = t - T[7][0] + 0.3
    hokken(img, w2s, z, open_)
    sw = ren > 1.5
    jx, jy = w2s(110, 1420)
    fig(img, jx, jy, 430 * z, t, rr, JAG, "pet", kijk=1, armL=(100, 95), armR=(-40, -60) if sw else (80, 85))
    if t > T[11][0] - 0.2: zweep(ImageDraw.Draw(img), jx, jy, 430 * z, t, rr)
    nx, ny = w2s(300, 1490); schrik = ren > 0
    fig(img, nx + (math.sin(t * 30) * 4 if sw else 0), ny, 520 * z, t, rr, NAP, "steek", kijk=1,
        armL=(230, 290) if schrik else (100, 95), armR=(-50, -100) if schrik else (80, 85))
    bx, by = w2s(590, 1510); wijs = T[4][0] < t < T[5][1] + 0.5
    fig(img, bx, by, 480 * z, t, rr, BER, "steek", kijk=1 if not schrik else -1, armL=(100, 95) if not sw else (230, 280), armR=(-10, -20) if wijs else ((-50, -100) if sw else (80, 85)))
    if t > T[11][0] - 0.2: zweep(ImageDraw.Draw(img), bx, by, 480 * z, t + 0.4, rr)
    konijnen(img, w2s, z, ren if open_ else -3, rr) if ren > 0 else konijnen(img, w2s, z, -1 if open_ else -3, rr)
    a = min(1, max(0, (t - T[4][0] - 1.2) / 0.4)) * (1 - min(1, max(0, (t - T[5][0]) / 0.4)))
    if a: label(img, "Berthier", bx + 120, by - 480 * z * 1.25, a, rr, (bx + 20, by - 480 * z * 1.05), groot=64)
    a = min(1, max(0, (t - T[8][0]) / 0.3))
    if a: label(img, "HUNDREDS", 540, 600, a, rr, groot=110)
    if T[12][0] < t: label(img, "nothing worked", 540, 760, min(1, (t - T[12][0]) / 0.3), rr, groot=72)
    return img


def vlot(t):
    img, w2s, z = cam("vlot", t, S[1], S[2], 1.55, 1.7, 0.92); rr = boil(t)
    nx, ny = w2s(430, 1345); ax, ay = w2s(690, 1345)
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


def koets(t):
    img, w2s, z = cam("koets", t, S[3], EIND, 1.0, 1.08, 0.7); rr = boil(t)
    lt = t - S[3]; deur = (790, 1460)
    u = min(1, lt / 2.0); x = 120 + (deur[0] - 120) * u
    nx, ny = w2s(x, deur[1])
    binnen = lt > 2.0
    fig(img, nx, ny, 470 * z, t, rr, NAP, "steek", kijk=1 if not binnen else -1, loop=(lt * 2.2) % 1 if not binnen else 0,
        armL=(230, 290) if not binnen else (100, 95), armR=(-50, -100) if not binnen else ((-30, -60) if t > T[17][0] else (80, 85)))
    d = ImageDraw.Draw(img); g = random.Random(9); lijst = []
    for n in range(45):
        v = g.uniform(0.8, 1.5); w = g.uniform(0, 1.5); ph = g.uniform(0, 6); kl = KL[n % 5]
        uu = max(0, lt - w) * v / 2.4
        if n < 12 and uu > 1:                        # springen de koets in
            if uu > 1.4: continue
            q = (uu - 1) / 0.4; bx = deur[0] - 60 + q * 60; by = deur[1] - math.sin(q * math.pi) * 200 - q * 120
        else:
            uu = min(1, uu); bx = -80 + (deur[0] - 160 - g.uniform(0, 520) + 80) * uu; by = deur[1] + g.uniform(-40, 230)
        lijst.append((by, bx, kl, ph, n))
    for by, bx, kl, ph, n in sorted(lijst):
        sx, sy = w2s(bx, by); konijn(d, sx, sy, 26 * z, 1, kl, lt, ph)
    a = min(1, max(0, (t - T[16][0]) / 0.4)) * (1 - min(1, max(0, (t - T[17][0]) / 0.3)))
    if a: label(img, "tame farm rabbits", 540, 620, a, rr, groot=74); label(img, "food?", 330, 1250, a, rr, groot=70)
    for n, dx in enumerate((-260, 0, 260)):
        a = min(1, max(0, (t - T[18][0] - n * 0.3) / 0.3))
        if a: label(img, "?", 540 + dx, 640 + 12 * math.sin(t * 3 + n), a, rr, groot=150)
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
    if "--still" in sys.argv:
        ts = [3.5, 9.5, 14.0, 17.5, 21.5, 26.5, 31.0, 37.0, 41.0, 48.0]
        ims = [frame(t).resize((216, 384)) for t in ts]; o = Image.new("RGB", (1080, 768))
        for n, im in enumerate(ims): o.paste(im, ((n % 5) * 216, (n // 5) * 384))
        o.save(HIER / "video/stills.jpg"); raise SystemExit
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(HIER / "video/stil.mp4")], stdin=subprocess.PIPE)
    for n in range(int(EIND * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print("beeld klaar", EIND)
