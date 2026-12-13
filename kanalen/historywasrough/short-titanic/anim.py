"""History Was Rough short (staand 1080x1920, beeldvullend): Charles Joughin, de bakker van de Titanic."""
import sys, math, random, subprocess
from pathlib import Path
from PIL import Image, ImageDraw
HIER = Path(__file__).parent
sys.path.insert(0, str(HIER.parents[2] / "geschiedenis" / "proef-volga2"))
import anim as A
W, H, FPS, INK = 1080, 1920, 30, A.INK
boil, wob, poppetje = A.boil, A.wob, A.poppetje


def label(img, tekst, x, y, a, rr, pijl=None, groot=46):
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if pijl:
        q = wob([(x, y + groot * 0.6), pijl], rr, 2)
        d.line(q, fill=(20, 18, 18, int(255 * a)), width=12); d.line(q, fill=(255, 255, 255, int(255 * a)), width=5)
    d.text((x, y), tekst, font=A.F(groot), fill=(255, 255, 255, int(255 * a)), anchor="mm", stroke_width=max(4, groot // 12), stroke_fill=(20, 18, 18, int(255 * a)))
    img.alpha_composite(lay)
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (HIER / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:]}
S = [0, T[2][0] - 0.3, T[4][0] - 0.3, T[5][0] - 0.3, T[6][0] - 0.3, T[9][0] - 0.3]
EIND = T[13][1] + 1.5
BG = {n: Image.open(HIER / "staand" / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.BICUBIC) for n in ("dek", "keuken", "water", "sloep")}
JOU = dict(tuniek=(235, 232, 222), riem=(60, 50, 40))       # wit bakkersjasje


def cam(naam, t, t0, t1, z0, z1, fy=0.6):
    u = min(1, max(0, (t - t0) / (t1 - t0))); u = u * u * (3 - 2 * u); z = z0 + (z1 - z0) * u
    cw, ch = W / z, H / z; cx, cy = (W - cw) / 2, (H - ch) * fy
    img = BG[naam].crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC).convert("RGBA")
    return img, (lambda x, y: ((x - cx) * z, (y - cy) * z)), z


def koksmuts(img, x, y, s):
    d = ImageDraw.Draw(img); hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.02))
    d.rectangle((x - hr * 0.75, hy - hr * 1.35, x + hr * 0.75, hy - hr * 0.7), fill=(250, 250, 248), outline=INK, width=lw)
    for dx in (-0.55, 0, 0.55):
        d.ellipse((x + hr * dx - hr * 0.6, hy - hr * 2.15, x + hr * dx + hr * 0.6, hy - hr * 1.1), fill=(250, 250, 248), outline=INK, width=lw)
    d.rectangle((x - hr * 0.73, hy - hr * 1.3, x + hr * 0.73, hy - hr * 1.05), fill=(250, 250, 248))


def joughin(img, x, y, s, t, rr, **kw):
    poppetje(img, x, y, s, t, rr, JOU, "geen", (120, 90, 60), **kw); koksmuts(img, x, y, s)


def dek(t):
    img, w2s, z = cam("dek", t, 0, S[1], 1.0, 1.1, 0.7); rr = boil(t)
    x, y = w2s(540, 1640); s = 700 * z
    werp = T[4][0] - 0.2 < t < T[5][0] and t > S[2]
    fase = (t * 1.4) % 1 if werp else 0
    joughin(img, x, y, s, t, rr, kijk=1, armL=(100, 95) if not werp else (300 - 120 * fase, 300 - 120 * fase), armR=(80, 85) if not werp else (-60 + 80 * fase, -80 + 80 * fase))
    if werp:                                   # dekstoelen vliegen over de reling
        d = ImageDraw.Draw(img)
        for n in range(4):
            u = (t - T[4][0] - n * 0.9)
            if 0 < u < 1.6:
                cx, cy = x + 60 + u * 520, y - s * 0.9 - math.sin(u / 1.6 * math.pi) * 380 + u * 120; a = u * 4
                p = [(cx + math.cos(a + q) * 70, cy + math.sin(a + q) * 40) for q in (0, 1.6, 3.14, 4.7)]
                d.polygon(wob(p, rr, 2), fill=(150, 105, 60), outline=INK)
    a = min(1, max(0, (t - 3.0) / 0.4)) if t < S[1] else 0
    if a: label(img, "chief baker", x + 230, y - s * 1.25, a, rr, (x + 90, y - s * 1.05), groot=60)
    return img


def keuken(t):
    img, w2s, z = cam("keuken", t, S[1], S[2], 1.18, 1.3, 0.55); rr = boil(t)
    x, y = w2s(700, 1680); s = 640 * z
    drink = t > T[3][1] - 2.2
    joughin(img, x, y, s, t, rr, kijk=-1, armL=(100, 95), armR=(-100, -150) if drink else (80, 85))
    if drink:
        d = ImageDraw.Draw(img); bx, by = x - s * 0.1, y - s * 0.93
        d.rounded_rectangle((bx - 16, by - 10, bx + 16, by + 70), radius=8, fill=(90, 60, 30), outline=INK, width=4)
        d.rectangle((bx - 7, by - 34, bx + 7, by - 10), fill=(90, 60, 30), outline=INK, width=3)
    a = min(1, max(0, (t - T[3][1] + 0.4) / 0.3))
    if a: label(img, "*hic*", x + 220, y - s * 1.2 + 10 * math.sin(t * 6), a, rr, groot=80)
    a2 = min(1, max(0, (t - T[2][0]) / 0.4))
    if a2: label(img, "Charles Joughin", 540, 520, a2, rr, groot=70)
    return img


def kantel(t):
    img, w2s, z = cam("dek", t, S[3], S[4], 1.0, 1.05, 0.7); rr = boil(t)
    x, y = w2s(540, 1500); s = 500 * z
    joughin(img, x, y, s, t, rr, kijk=1, armL=(220, 250), armR=(-40, -70))
    hoek = min(15, (t - S[3]) * 4)
    img = img.rotate(hoek, resample=Image.BICUBIC, center=(540, 1150), fillcolor=(12, 18, 34, 255))
    cw, ch = W / 1.48, H / 1.48
    img = img.crop((int(540 - cw / 2), int(1150 - ch * 0.62), int(540 + cw / 2), int(1150 + ch * 0.38))).resize((W, H), Image.BICUBIC)
    a = min(1, max(0, (t - T[5][0] - 2.5) / 0.4))
    return img


def water(t):
    img, w2s, z = cam("water", t, S[4], S[5], 1.0, 1.12, 0.6); rr = boil(t)
    bob = math.sin(t * 1.7) * 14
    x, y = w2s(540, 1720); s = 700 * z
    joughin(img, x, y + bob, s, t, rr, kijk=1 if math.sin(t * 0.7) > 0 else -1, armL=(170, 200), armR=(10, -20))
    wl = w2s(0, 1260)[1]
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    pts = [(xx, wl + math.sin(xx / 70 + t * 2.5) * 10) for xx in range(0, W + 30, 30)]
    d.polygon(pts + [(W, H), (0, H)], fill=(18, 32, 54, 250)); d.line(pts, fill=(200, 220, 240, 200), width=5)
    img.alpha_composite(lay)
    a = min(1, max(0, (t - T[6][0]) / 0.4))
    if a: label(img, "-2 °C", 820, 520, a, rr, groot=90)
    if t > T[8][0] - 0.2:                       # klok telt op tot 2 uur
        u = min(1, (t - T[8][0] + 0.2) / 2.6); m = int(u * 120)
        label(img, f"{m // 60}:{m % 60:02d} hours", 300, 520, 1, rr, groot=80)
    return img


def sloep(t):
    img, w2s, z = cam("sloep", t, S[5], EIND, 1.04, 1.12, 0.6); rr = boil(t)
    x, y = w2s(540, 1700); s = 660 * z
    vraag = t > T[12][0] - 0.2
    joughin(img, x, y, s, t, rr, kijk=1, armL=(100, 95) if not vraag else (200, 150), armR=(80, 85) if not vraag else (-20, 30))
    a = min(1, max(0, (t - T[11][0]) / 0.3)) * (1 - min(1, max(0, (t - T[12][0]) / 0.3)))
    if a: label(img, "swollen feet", x + 250, y - 120, a, rr, (x + 60, y - 10), groot=64)
    for n, (dx, dy) in enumerate(((-260, -1.25), (0, -1.38), (260, -1.25))):
        a = min(1, max(0, (t - T[12][0] - n * 0.35) / 0.3))
        if a: label(img, "?", x + dx, y + s * dy + 10 * math.sin(t * 3 + n), a, rr, groot=140)
    return img


SC = [dek, keuken, dek, kantel, water, sloep]


def frame(t):
    i = max(j for j, a in enumerate(S) if a <= t)
    img = SC[i](t)
    if i and S[i] <= t < S[i] + 0.45: img = Image.blend(SC[i - 1](S[i] - 0.01), img, (t - S[i]) / 0.45)
    if t > EIND - 0.8: img = Image.blend(img, Image.new("RGBA", img.size, (14, 12, 12, 255)), (t - EIND + 0.8) / 0.8)
    return img.convert("RGB")


if __name__ == "__main__":
    (HIER / "video").mkdir(exist_ok=True)
    if "--still" in sys.argv:
        ts = [4.0, 14.5, 18.5, 25.0, 35.5, 42.0]
        ims = [frame(t).resize((270, 480)) for t in ts]; o = Image.new("RGB", (1620, 480))
        for n, im in enumerate(ims): o.paste(im, (n * 270, 0))
        o.save(HIER / "video/stills.jpg"); raise SystemExit
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(HIER / "video/stil.mp4")], stdin=subprocess.PIPE)
    for n in range(int(EIND * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait(); print("beeld klaar", EIND)
