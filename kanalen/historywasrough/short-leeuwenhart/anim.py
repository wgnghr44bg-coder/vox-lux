"""History Was Rough short (staand 1080x1920, beeldvullend): Richard Leeuwenhart - de koning die bijna nooit in Engeland was.
Bouwset tools/stokpop (Controle, hand) + tekenhulpen uit lang-middeleeuwen/maak.py. Data in C:/Users/rane/Videos/historywasrough/2026-12-15-leeuwenhart/.
  python anim.py still <t> ...   python anim.py blad   python anim.py render
"""
import sys, math, json, random, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HIER = Path(__file__).parent
REPO = HIER.parents[2]
_arg = sys.argv; sys.argv = [sys.argv[0]]
sys.path.insert(0, str(HIER.parent / "lang-middeleeuwen"))
import maak as L                     # tekenhulpen (rollen, hoeden, gezicht, voorwerpen)
sys.argv = _arg
A = L.A
from stokpop.controle import Controle, hand

M = Path(r"C:/Users/rane/Videos/historywasrough/2026-12-15-leeuwenhart")
VID = M / "video"; VID.mkdir(exist_ok=True)
W, H, FPS, INK = 1080, 1920, 30, A.INK
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (M / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()}
EIND = T[max(T)][1] + 1.3
WOORD = {}
for nr, w, s, e in json.loads((M / "woorden.json").read_text(encoding="utf-8")): WOORD.setdefault(nr, []).append([nr, w, s, e])
FSUB = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 58); FI = lambda n: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", n)
GEEL = (255, 214, 64)
BG = {}
def bg(n):
    if n not in BG: BG[n] = Image.open(M / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.BICUBIC)
    return BG[n]

GY = 1500          # voeten
S0 = 520           # lengte poppetje
C = Controle(W, H)
for n in ("troon", "acre", "storm", "sneeuw", "kerker", "belasting", "kust"):
    C.grond(n, [(-700, GY - 90), (W + 700, GY - 90), (W + 700, GY + 60), (-700, GY + 60)])

# rollen (extra): Richard met kroon, Richard vermomd, hertog van Oostenrijk, keizer
L.ROL["richard"] = (L.K((176, 30, 40), (232, 186, 58)), "kroon", (196, 120, 60), None, 1.05, None)
L.ROL["vermomd"] = (L.K((112, 92, 70)), "kap", (196, 120, 60), None, 1.05, (96, 80, 60))
L.ROL["hertog"] = (L.K((200, 40, 40), (245, 245, 245)), "muts", (90, 70, 50), None, 1.0, (240, 240, 240))
L.ROL["keizer"] = (L.K((40, 40, 44), (232, 186, 58)), "kroon", (150, 140, 120), None, 1.02, None)
L.ROL["kanselier"] = L.ROL["heer"]

# scènes: (decor, eerste zin, laatste zin)
SC = [("troon", 1, 3), ("acre", 4, 4), ("storm", 5, 5), ("sneeuw", 6, 8), ("kerker", 9, 10), ("belasting", 11, 13), ("kust", 14, 16)]
START = [0.0] + [T[a][0] - 0.35 for _, a, _ in SC[1:]]


def tussen(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def zin_op(t):
    k = 1
    for n in sorted(T):
        if T[n][0] - 0.25 <= t: k = n
    return k


def fig(img, scene, rol, wx, t, hou="rust", vw=None, emo=None, kijk=1, loop=0.0, mag_uit=False, cam=None, zij=None):
    z, cx, cy = cam
    sx, sy = (wx - cx) * z, (GY - cy) * z
    kl, hd, baard, haar, maat, hk = L.ROL[rol]; s = S0 * maat * z
    C.staat(scene, wx, GY, rol, t); C.figuur(sx, sy, s, rol, t, mag_uit=mag_uit)
    d = ImageDraw.Draw(img)
    Larm, Rarm = L.armen(hou, t + len(rol), kijk, vw)
    if hou == "rust": Larm, Rarm = (100, 95), (80, 85)
    if hou == "gooi": Larm, Rarm = ((100, 95), (-60 + 90 * tussen(loop), -80 + 110 * tussen(loop))) if kijk == 1 else (L.spiegel((-60 + 90 * tussen(loop), -80 + 110 * tussen(loop)), -1), (80, 85))
    if haar: L.haar_achter(d, sx, sy, s, haar, kijk)
    A.poppetje(img, sx, sy, s, t, A.boil(t), kl, None, baard, loop=(loop if hou == "loop" else 0.0), armL=Larm, armR=Rarm, kijk=kijk)
    d = ImageDraw.Draw(img)
    if hd: L.hoofddeksel(d, sx, sy, s, hd, hk, kijk)
    L.gezicht(d, sx, sy, s, emo if emo else ("praat" if hou in ("praat", "wijs") else ""), t, kijk)
    if vw:
        zij = zij or ("R" if kijk == 1 else "L"); arm = Rarm if zij == "R" else Larm
        hx, hy, _ = hand(sx, sy, s, t, arm, zij)
        L.voorwerp(d, img, vw, hx, hy, s, t, kijk); L.vuist(d, hx, hy, s); C.vast(vw, (hx, hy), (hx, hy), t)
        return (sx, sy, s, hx, hy)
    return (sx, sy, s, None, None)


def camera(naam, t, t0, z0=1.0, z1=1.08, fx=0.5, fy=0.7):
    z = z0 + (z1 - z0) * tussen((t - t0) / 6)
    cw, ch = W / z, H / z; cx, cy = (W - cw) * fx, (H - ch) * fy
    img = bg(naam).crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BILINEAR).convert("RGBA")
    return img, (z, cx, cy)


def vaandel(d, x, y, s, hoek, t):
    """Oostenrijkse banier (rood-wit-rood) aan een stok; x,y = onderkant stok, hoek in graden (0 = rechtop)."""
    a = math.radians(hoek); L_ = s * .75
    tx, ty = x + math.sin(a) * L_, y - math.cos(a) * L_
    d.line((x, y, tx, ty), fill=(110, 75, 40), width=max(5, int(s * .018)))
    nx, ny = math.cos(a), math.sin(a); b = s * .3; hgt = s * .22; g = math.sin(t * 5) * s * .015
    for k, kl in enumerate(((200, 30, 36), (245, 245, 240), (200, 30, 36))):
        p0 = (tx - math.sin(a) * hgt * k / 3, ty + math.cos(a) * hgt * k / 3); p1 = (tx - math.sin(a) * hgt * (k + 1) / 3, ty + math.cos(a) * hgt * (k + 1) / 3)
        d.polygon([p0, (p0[0] + nx * b, p0[1] + ny * b + g), (p1[0] + nx * b, p1[1] + ny * b + g), p1], fill=kl, outline=INK)


def munten_kist(d, x, y, s, vol):
    w = s * .32; h = s * .2
    d.rectangle((x - w, y - h, x + w, y), fill=(120, 82, 46), outline=INK, width=4)
    for q in range(int(14 * vol)):
        g = random.Random(q); mx, my = x + g.uniform(-w * .85, w * .85), y - h - g.uniform(0, s * .07 * vol)
        d.ellipse((mx - s * .025, my - s * .012, mx + s * .025, my + s * .012), fill=(214, 216, 222), outline=INK)
    d.line((x - w, y - h * .5, x + w, y - h * .5), fill=(70, 70, 76), width=5)


def regen(img, t):
    d = ImageDraw.Draw(img); g = random.Random(3)
    for _ in range(220):
        x0, y0, v = g.uniform(0, W * 1.3), g.uniform(0, H), g.uniform(.8, 1.3)
        y = (y0 + t * 1700 * v) % H; x = (x0 - t * 420 * v) % (W * 1.3) - W * .15
        d.line((x, y, x - 12, y + 40), fill=(200, 208, 220), width=2)


def scene(i, t):
    naam, a, b = SC[i]; t0 = START[i]; zn = zin_op(t); zs = T[zn][0] - 0.25
    if naam == "troon":
        img, cam = camera(naam, t, t0, 1.0, 1.1, 0.5, 0.75); d = ImageDraw.Draw(img)
        if zn == 1:     # boeren betalen voor de lege troon
            fig(img, naam, "jij", 300, t, "houd", "munt", "boos", 1, cam=cam)
            fig(img, naam, "vrouw", 780, t, "houd", "munt", "boos", -1, cam=cam)
        elif zn == 2:   # Richard loopt weg uit Engeland (beeld uit)
            x = 520 - 900 * tussen((t - zs) / 4.5)
            fig(img, naam, "richard", x, t, "loop", None, "blij", -1, loop=((t - zs) * 1.6) % 1, mag_uit=True, cam=cam)
            fig(img, naam, "jij", 850, t, "wijs", None, "boos", -1, cam=cam)
        else:           # verkoopt kastelen, steden en ambten / zelfs Londen
            fig(img, naam, "richard", 330, t, "houd", "rol", "blij", 1, cam=cam)
            fig(img, naam, "heer", 760, t, "houd", "munt", "bang", -1, cam=cam)
        return img
    if naam == "acre":
        img, cam = camera(naam, t, t0, 1.0, 1.08, 0.5, 0.75); d = ImageDraw.Draw(img)
        u = tussen((t - zs - 1.0) / 1.2)
        sx, sy, s, hx, hy = fig(img, naam, "richard", 380, t, "gooi", None, "boos", 1, loop=u, cam=cam)
        d = ImageDraw.Draw(img)
        if u < 0.95:
            # banier in de hand, draait mee naar beneden
            hx, hy, _ = hand(sx, sy, s, t, (-60 + 90 * u, -80 + 110 * u), "R"); A_ = -10 + 100 * u
            vaandel(d, hx, hy + s * .1, s, A_, t); L.vuist(d, hx, hy, s); C.vast("banier", (hx, hy), (hx, hy), t)
        else:
            x0 = sx + s * .22; L_ = s * .6; y0 = sy + 6   # ligt plat in het stof
            d.line((x0, y0, x0 + L_, y0 - s * .02), fill=(110, 75, 40), width=max(5, int(s * .018)))
            for k, kl in enumerate(((200, 30, 36), (245, 245, 240), (200, 30, 36))):
                a0 = x0 + L_ - s * .3 + k * s * .1; d.polygon([(a0, y0 - s * .02), (a0 + s * .1, y0 - s * .025), (a0 + s * .1 + s * .03, y0 + s * .05), (a0 + s * .03, y0 + s * .055)], fill=kl, outline=INK)
            for q in range(6):
                g = random.Random(q); px = sx + s * (.2 + g.uniform(0, .6)); py = sy - g.uniform(0, s * .15) - (t - zs) * 20
                d.ellipse((px - 14, py - 8, px + 14, py + 8), fill=(200, 180, 140, 120))
        fig(img, naam, "hertog", 860, t, "schrik" if u > .9 else "rust", None, "boos" if u > .9 else None, -1, cam=cam)
        return img
    if naam == "storm":
        img, cam = camera(naam, t, t0, 1.0, 1.1, 0.5, 0.8)
        tr = math.sin(t * 30) * 4
        fig(img, naam, "richard", 540 + tr, t, "schrik", None, "bang", 1, cam=cam)
        regen(img, t); return img
    if naam == "sneeuw":
        img, cam = camera(naam, t, t0, 1.0, 1.1, 0.5, 0.75)
        if zn <= 6:
            x = 40 + 370 * tussen((t - zs) / 3.0)
            fig(img, naam, "vermomd", x, t, "loop", None, "bang", 1, loop=((t - zs) * 1.6) % 1, mag_uit=True, cam=cam)
        else:
            fig(img, naam, "vermomd", 410, t, "schrik", None, "bang", 1, cam=cam)
            for k, x0 in enumerate((1000, 1250)):
                zs7 = T[7][0] - 0.25; x = x0 - 330 * tussen((t - zs7) / 3.0)
                fig(img, naam, "soldaat", x, t, "loop" if t - zs7 < 3.0 else "wijs", "zwaard" if k == 0 else None, "boos", -1, loop=((t - zs7) * 1.6) % 1, mag_uit=True, cam=cam)
        A.sneeuw(img, t, 0.8); return img
    if naam == "kerker":
        img, cam = camera(naam, t, t0, 1.0, 1.08, 0.5, 0.75); d = ImageDraw.Draw(img)
        fig(img, naam, "richard", 330, t, "rust", None, "bang", 1, cam=cam)
        if zn == 9: fig(img, naam, "keizer", 780, t, "houd", "rol", "blij", -1, cam=cam)
        else:
            fig(img, naam, "keizer", 780, t, "houd", "munt", "blij", -1, cam=cam)
        return img
    if naam == "belasting":
        img, cam = camera(naam, t, t0, 1.0, 1.08, 0.5, 0.75)
        if zn in (11, 12):
            fig(img, naam, "jij", 540, t, "schrik", None, "bang", 1 if math.sin(t * 2) > 0 else -1, cam=cam)
        else:
            fig(img, naam, "jij", 260, t, "houd", "munt", "boos", 1, cam=cam)
            fig(img, naam, "vrouw", 520, t, "houd", "kip", "boos", 1, cam=cam)
            fig(img, naam, "priester", 820, t, "houd", "beker", "bang", -1, cam=cam)
        return img
    # kust
    img, cam = camera(naam, t, t0, 1.0, 1.08, 0.5, 0.75)
    if zn == 14:
        x = 900 - 400 * tussen((t - zs) / 2.2)
        fig(img, naam, "richard", x, t, "loop" if t - zs < 2.2 else "dans", None, "blij", -1, loop=((t - zs) * 1.6) % 1, cam=cam)
        fig(img, naam, "jij", 200, t, "wijs", None, "blij", 1, cam=cam)
    elif zn == 15:
        x = 500 - 800 * tussen((t - zs) / 4.5)   # naar de steiger en het schip (links)
        fig(img, naam, "richard", x, t, "loop", None, "blij", -1, loop=((t - zs) * 1.6) % 1, mag_uit=True, cam=cam)
        fig(img, naam, "jij", 860, t, "schrik", None, "boos", -1, cam=cam)
    else:
        fig(img, naam, "jij", 340, t, "praat", "munt", "boos", 1, cam=cam)
        fig(img, naam, "vrouw", 700, t, "wijs", None, None, -1, cam=cam)
    return img


def titel(img, t):
    a = 1 if t < 2.8 else max(0, 1 - (t - 2.8) / 0.5)
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(70, 250), (1010, 215), (1020, 370), (80, 405)], fill=(178, 28, 30, 255), outline=INK, width=6)
    C.tekst(d, (545, 310), "THE LIONHEART", FI(104), "mm", t, fill=(255, 255, 255), stroke_width=4, stroke_fill=INK)
    d.polygon([(150, 410), (930, 395), (940, 540), (160, 555)], fill=INK)
    C.tekst(d, (545, 475), "NEVER HOME", FI(112), "mm", t, fill=GEEL)
    lay = lay.rotate(2, center=(540, 400), resample=Image.BICUBIC)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


def ondertitel(img, t):
    zi = [z for z in WOORD if T[z][0] - 0.05 <= t <= T[z][1] + 0.25]
    if not zi: return
    ws = WOORD[zi[-1]]; d = ImageDraw.Draw(img); stukken, cur = [], []
    for w in ws:
        if cur and sum(d.textlength(v[1].upper() + " ", font=FSUB) for v in cur + [w]) > W - 80: stukken.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 4 or w[1][-1:] in ".?!,:": stukken.append(cur); cur = []
    if cur: stukken.append(cur)
    stuk = next((q for q in stukken if t <= q[-1][3] + 0.1), stukken[-1])
    br = sum(d.textlength(w[1].upper() + " ", font=FSUB) for w in stuk) - d.textlength(" ", font=FSUB); x = W / 2 - br / 2
    if br > W - 48: C.fout(f"ondertitel te breed rond t={t:.1f}s: {' '.join(w[1] for w in stuk)}")
    for w in stuk:
        d.text((x, 1600), w[1].upper(), font=FSUB, fill=GEEL if w[2] <= t <= w[3] + 0.05 else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(w[1].upper() + " ", font=FSUB)


def frame(t):
    i = max(j for j, a in enumerate(START) if a <= t)
    img = scene(i, t)
    if i and START[i] <= t < START[i] + 0.3:
        u = (t - START[i]) / 0.3; u = 1 - (1 - u) ** 3; dx = int(W * (1 - u))
        oud = scene(i - 1, START[i] - 0.01); doek = Image.new("RGBA", img.size); doek.paste(oud, (dx - W, 0)); doek.paste(img, (dx, 0)); img = doek
    titel(img, t); ondertitel(img, t)
    if t > EIND - 0.8: img = Image.blend(img, Image.new("RGBA", img.size, (14, 12, 12, 255)), min(1, (t - EIND + 0.8) / 0.8))
    return img.convert("RGB")


if __name__ == "__main__":
    wat = sys.argv[1] if len(sys.argv) > 1 else "render"
    zinnen = [(T[z][0], T[z][1], " ".join(w[1] for w in WOORD.get(z, []))) for z in sorted(T)]
    if wat == "still":
        for a in sys.argv[2:]: frame(float(a)).save(VID / f"still-{a}.jpg", quality=88)
        print("fouten:", sorted(C.FOUTEN) or "geen")
    elif wat == "blad":
        C.controleblad(frame, zinnen, VID / "controleblad.jpg"); print("FOUTEN:", sorted(C.FOUTEN) or "geen")
    else:
        C.render(frame, EIND, FPS, VID / "stil.mp4", zinnen, VID / "controleblad.jpg")
