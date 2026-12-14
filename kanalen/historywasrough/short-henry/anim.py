"""History Was Rough short (staand 1080x1920, beeldvullend): Henry VIII en de Groom of the Stool.
Gebruikt de vaste bouwset tools/stokpop (Controle, hand, zittend_voor, woorden.json).
  python anim.py           -> video/stil.mp4 + video/controleblad.jpg (stopt met exit 2 bij een controle-fout)
  python anim.py --blad    -> alleen controleblad
"""
import sys, math, random, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HIER = Path(__file__).parent
sys.path.insert(0, str(HIER.parents[2] / "geschiedenis" / "proef-volga2"))
import anim as A
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from stokpop.controle import Controle, hand
from stokpop.houding import zittend_voor
sys.path.insert(0, str(HIER.parent / "nieuw-kanaal"))
import maak as M

W, H, FPS, INK = 1080, 1920, 30, A.INK
T = {int(r.split("\t")[0]): (float(r.split("\t")[1]), float(r.split("\t")[2])) for r in (HIER / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()}
EIND = T[max(T)][1] + 1.5
BG = {n: Image.open(HIER / "staand" / "afbeeldingen" / f"{n}.png").convert("RGB").resize((W, H), Image.BICUBIC) for n in ("privy", "gang", "toren")}
KONING = dict(tuniek=(170, 40, 40), riem=(232, 186, 58)); GROOM = dict(tuniek=(60, 100, 66), riem=(90, 70, 40))
NORRIS = dict(tuniek=(40, 80, 60), riem=(232, 186, 58)); EDEL = [dict(tuniek=(70, 60, 130), riem=(200, 170, 70)), dict(tuniek=(150, 110, 40), riem=(90, 60, 30)),
                                                                 dict(tuniek=(110, 50, 90), riem=(220, 200, 120)), dict(tuniek=(60, 90, 140), riem=(200, 170, 70))]
WACHT = dict(tuniek=(176, 30, 36), riem=(232, 186, 58)); BEUL = dict(tuniek=(40, 38, 40), riem=(90, 70, 40))
GEMBER = (196, 120, 60)


def zwart_fluweel(im):
    """Henry's toiletstoel was met ZWART fluweel bekleed (inventaris 1547): kussen + doos zwart maken, gouden spijkers houden."""
    import numpy as np
    a = np.asarray(im).astype(np.float32); y0, y1, x0, x1 = 1225, 1672, 355, 760
    blok = a[y0:y1, x0:x1]; r, g, b = blok[..., 0], blok[..., 1], blok[..., 2]
    goud = (r > 150) & (g > 115) & (b < 120) & (r - b > 70)
    licht = blok.mean(axis=2, keepdims=True) / 255.0
    zwart = np.concatenate([18 + licht * 70, 16 + licht * 62, 24 + licht * 78], axis=2)
    blok[~goud] = zwart[~goud]; a[y0:y1, x0:x1] = blok
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


BG["privy"] = zwart_fluweel(BG["privy"])
C = Controle(W, H)
C.grond("privy", [(-200, 1505), (1300, 1505), (1300, 2100), (-200, 2100)])
C.grond("gang", [(430, 1185), (650, 1185), (1085, 1720), (1085, 2100), (-5, 2100), (-5, 1720)])
C.grond("toren", [(-200, 1395), (1300, 1395), (1300, 2100), (-200, 2100)])
C.grond("schavot", [(140, 1262), (930, 1255), (960, 1300), (120, 1305)])

# ---- scenes: privy (1-7) | gang (8-10) | privy (11-14) | gang (15-17) | toren (18-19) | privy (20) ----
S = [0, T[8][0] - 0.3, T[11][0] - 0.3, T[15][0] - 0.3, T[18][0] - 0.3, T[20][0] - 0.3]


def tussen(t, a, b):
    u = min(1, max(0, (t - a) / (b - a))); return u * u * (3 - 2 * u)


def cam(naam, t, t0, t1, z0, z1, fy=0.6, fx=0.5, z_eind=None):
    z = z0 + (z1 - z0) * tussen(t, t0, t1)
    cw, ch = W / z, H / z; cx, cy = (W - cw) * fx, (H - ch) * fy
    img = BG[naam].crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC).convert("RGBA")
    return img, (lambda x, y: ((x - cx) * z, (y - cy) * z)), z


# ---- gezichten en spullen ----
def gezicht(d, x, y, s, soort, t=0.0, kijk=0):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.018)); ox = kijk * hr * 0.35
    if soort in ("bang", "vies"):
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .18, x + ox + sx * hr * .15, hy - hr * .36), fill=INK, width=lw)
    if soort == "boos":
        for sx in (-1, 1): d.line((x + ox + sx * hr * .55, hy - hr * .38, x + ox + sx * hr * .12, hy - hr * .2), fill=INK, width=lw)
    my = hy + hr * .5
    if soort == "bang": d.line([(x + ox - hr * .3 + k * hr * .075, my + (lw if k % 2 else -lw)) for k in range(9)], fill=INK, width=max(2, lw - 1))
    elif soort == "vies": d.arc((x + ox - hr * .3, my - hr * .05, x + ox + hr * .3, my + hr * .3), 200, 340, fill=INK, width=lw)
    elif soort == "blij": d.arc((x + ox - hr * .32, my - hr * .35, x + ox + hr * .32, my + hr * .12), 20, 160, fill=INK, width=lw)
    elif soort == "boos": d.line((x + ox - hr * .28, my + hr * .05, x + ox + hr * .28, my), fill=INK, width=lw)
    elif soort == "praat":
        o = abs(math.sin(t * 14)) * hr * .22 + hr * .04; d.ellipse((x + ox - hr * .16, my - o, x + ox + hr * .16, my + o), fill=INK)


def koningmuts(d, x, y, s, kijk=1): M.tudor_muts(d, x, y, s, kijk if kijk else 1)


def pet(d, x, y, s, kl, kijk=1):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.02))
    d.chord((x - hr * 1.05, hy - hr * 1.2, x + hr * 1.05, hy + hr * 0.05), 180, 360, fill=kl, outline=INK, width=lw)


def kap_beul(d, x, y, s):
    hr = s * 0.16; hy = y - s * 0.848; lw = max(3, int(s * 0.02))
    d.polygon([(x - hr * 1.12, hy + hr * 1.12), (x - hr * 1.05, hy - hr * .7), (x, hy - hr * 1.5), (x + hr * 1.05, hy - hr * .7), (x + hr * 1.12, hy + hr * 1.12)], fill=(28, 26, 28), outline=INK)
    for sx in (-1, 1): d.ellipse((x + sx * hr * .35 - hr * .16, hy - hr * .2, x + sx * hr * .35 + hr * .16, hy + hr * .08), fill=(250, 248, 242))
    for sx in (-1, 1): d.ellipse((x + sx * hr * .35 - hr * .06, hy - hr * .12, x + sx * hr * .35 + hr * .06, hy + hr * .02), fill=INK)


def keten(d, x, y, s):
    sch = y - s * 0.66; lw = max(3, int(s * .02))
    d.arc((x - s * .1, sch - s * .06, x + s * .1, sch + s * .1), 20, 160, fill=(240, 200, 70), width=lw * 2)
    d.ellipse((x - s * .025, sch + s * .085, x + s * .025, sch + s * .135), fill=(240, 200, 70), outline=INK, width=2)


def vuist(d, hx, hy, s):
    r = s * .022; d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=(250, 248, 242), outline=INK, width=max(2, int(s * .01)))


def handdoek(d, hx, hy, s, golf=0.0):
    w = s * .09; pts = [(hx - w * .3, hy - w * .2), (hx + w * .9, hy - w * .35 + golf * w * .2), (hx + w * 1.0, hy + w * 1.1), (hx - w * .2, hy + w * 1.2)]
    d.polygon(pts, fill=(250, 250, 244), outline=INK); d.line((pts[0][0], pts[0][1] + w * .3, pts[1][0], pts[1][1] + w * .3), fill=(150, 170, 210), width=max(2, int(s * .008)))


def kom(d, hx, hy, s):
    w = s * .1; d.chord((hx - w, hy - w * .5, hx + w, hy + w * .7), 0, 180, fill=(200, 200, 205), outline=INK, width=max(3, int(s * .012)))
    d.line((hx - w, hy + w * .1, hx + w, hy + w * .1), fill=INK, width=max(3, int(s * .012))); d.ellipse((hx - w * .7, hy - w * .05, hx + w * .7, hy + w * .25), fill=(150, 190, 230))


def kan(d, hx, hy, s):
    w = s * .06; d.polygon([(hx - w * .6, hy - w * 1.6), (hx + w * .6, hy - w * 1.6), (hx + w * .9, hy + w * .4), (hx - w * .9, hy + w * .4)], fill=(190, 150, 90), outline=INK)
    d.arc((hx + w * .5, hy - w * 1.3, hx + w * 1.4, hy - w * .1), 270, 90, fill=INK, width=max(3, int(s * .01)))


def buidel(d, hx, hy, s):
    w = s * .07; d.ellipse((hx - w, hy - w * .2, hx + w, hy + w * 1.6), fill=(150, 100, 50), outline=INK, width=max(3, int(s * .01)))
    d.line((hx - w * .5, hy, hx + w * .5, hy), fill=INK, width=max(3, int(s * .012))); d.text((hx, hy + w * .8), "£", font=A.F(int(w * 1.1)), fill=(240, 200, 70), anchor="mm")


def bijl(d, hx, hy, s, hoek):
    a = math.radians(hoek); L = s * .5; ex, ey = hx + math.cos(a) * L, hy + math.sin(a) * L
    d.line((hx - math.cos(a) * L * .15, hy - math.sin(a) * L * .15, ex, ey), fill=(110, 75, 40), width=max(5, int(s * .02)))
    nx, ny = -math.sin(a), math.cos(a); b = s * .11
    d.polygon([(ex, ey), (ex - math.cos(a) * b * .9, ey - math.sin(a) * b * .9), (ex - math.cos(a) * b * .9 + nx * b, ey - math.sin(a) * b * .9 + ny * b), (ex + nx * b * 1.1, ey + ny * b * 1.1)], fill=(170, 172, 176), outline=INK)


def hellebaard(d, hx, hy, s):
    d.line((hx, hy + s * .25, hx, hy - s * .55), fill=(95, 62, 32), width=max(6, int(s * .024)))
    d.polygon([(hx, hy - s * .55), (hx - s * .03, hy - s * .66), (hx, hy - s * .72), (hx + s * .03, hy - s * .66)], fill=(180, 182, 186), outline=INK)
    d.polygon([(hx, hy - s * .6), (hx + s * .08, hy - s * .62), (hx + s * .08, hy - s * .52), (hx, hy - s * .54)], fill=(180, 182, 186), outline=INK)


def ballon(img, x, y, w, h, punt, inhoud, a=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(x + w * .35, y + h - 6), (x + w * .55, y + h - 6), punt], fill=(255, 255, 255, 255), outline=INK)
    d.rounded_rectangle((x, y, x + w, y + h), int(h * .3), fill=(255, 255, 255, 255), outline=INK, width=6)
    d.line((x + w * .35 + 4, y + h - 3, x + w * .55 - 4, y + h - 3), fill=(255, 255, 255, 255), width=8)
    inhoud(d)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


def rol(d, cx, cy, r):
    d.rectangle((cx - r, cy - r * .6, cx + r, cy + r * .6), fill=(238, 224, 190), outline=INK, width=4)
    for k in range(3): d.line((cx - r * .7, cy - r * .3 + k * r * .3, cx + r * .7, cy - r * .3 + k * r * .3), fill=(120, 100, 80), width=3)
    d.ellipse((cx + r * .4, cy + r * .2, cx + r * .8, cy + r * .6), fill=(180, 30, 30))


def kaart(d, cx, cy, r):
    d.rectangle((cx - r, cy - r * .7, cx + r, cy + r * .7), fill=(225, 215, 175), outline=INK, width=4)
    d.line([(cx - r * .7, cy + r * .3), (cx - r * .2, cy - r * .2), (cx + r * .3, cy + r * .1), (cx + r * .6, cy - r * .35)], fill=(180, 30, 30), width=5)
    d.line((cx + r * .5, cy - r * .45, cx + r * .7, cy - r * .25), fill=(180, 30, 30), width=5); d.line((cx + r * .7, cy - r * .45, cx + r * .5, cy - r * .25), fill=(180, 30, 30), width=5)


def munten(d, cx, cy, r):
    for k, (dx, dy) in enumerate([(-.5, .3), (.1, .35), (.6, .3), (-.2, -.1), (.35, -.1), (.1, -.5)]):
        d.ellipse((cx + dx * r - r * .35, cy + dy * r - r * .22, cx + dx * r + r * .35, cy + dy * r + r * .22), fill=(240, 200, 70), outline=INK, width=3)


def anne(d, cx, cy, r):
    d.ellipse((cx - r * .45, cy - r * .9, cx + r * .45, cy), fill=(250, 248, 242), outline=INK, width=4)
    d.polygon([(cx - r * .55, cy - r * .55), (cx - r * .5, cy - r * 1.05), (cx + r * .5, cy - r * 1.05), (cx + r * .55, cy - r * .55), (cx, cy - r * .85)], fill=(30, 28, 30))
    d.polygon([(cx - r * .3, cy - r * 1.0), (cx - r * .3, cy - r * 1.25), (cx - r * .1, cy - r * 1.1), (cx, cy - r * 1.3), (cx + r * .1, cy - r * 1.1), (cx + r * .3, cy - r * 1.25), (cx + r * .3, cy - r * 1.0)], fill=(232, 186, 58), outline=INK)
    d.polygon([(cx - r * .35, cy), (cx + r * .35, cy), (cx + r * .6, cy + r * .9), (cx - r * .6, cy + r * .9)], fill=(40, 40, 70), outline=INK)
    d.text((cx, cy + r * .2), "B", font=A.F(int(r * .35)), fill=(232, 186, 58), anchor="mm")
    for sx in (-1, 1): d.ellipse((cx + sx * r * .15 - 4, cy - r * .5 - 5, cx + sx * r * .15 + 4, cy - r * .5 + 5), fill=INK)
    hx, hy = cx + r * 1.0, cy - r * .5; d.polygon([(hx, hy + r * .4), (hx - r * .35, hy), (hx - r * .2, hy - r * .2), (hx, hy - r * .05), (hx + r * .2, hy - r * .2), (hx + r * .35, hy)], fill=(220, 40, 60), outline=INK)


def ster(d, x, y, r, a):
    if a <= 0: return
    pts = [(x + math.cos(k * math.pi / 4) * (r if k % 2 == 0 else r * .35), y + math.sin(k * math.pi / 4) * (r if k % 2 == 0 else r * .35)) for k in range(8)]
    d.polygon(pts, fill=(255, 240, 150))


# ---- scene 1: privy (regels 1-7) ----
STOEL_X, ZIT_Y, VLOER = 555, 1300, 1668


def koning_zit(img, x, s, t, soort="blij", armR=(60, 85), armL=(120, 95), kijk=1, rr=None):
    _, khy = zittend_voor(img, A, x, ZIT_Y, VLOER, s, KONING, rr or random.Random(int(t * 8)), kijk=kijk, armL=armL, armR=armR, baard=GEMBER, t=t)
    d = ImageDraw.Draw(img); voet = khy + s * 0.848; koningmuts(d, x, voet, s, kijk); gezicht(d, x, voet, s, soort, t, kijk)
    return voet


def privy(t, deel=1):
    rr = A.boil(t); lt = t - (0 if deel == 1 else S[deel - 1])
    if deel == 1:
        if t < T[3][0]: img, w2s, z = cam("privy", t, 0, T[3][0], 1.25, 1.1, 0.75, 0.5)
        elif t < T[4][0]: img, w2s, z = cam("privy", t, T[3][0], T[3][0] + 1.6, 1.1, 1.9, 0.86, 0.5)        # inzoomen op de fluwelen doos
        else: img, w2s, z = cam("privy", t, T[4][0], T[4][0] + 0.8, 1.9, 1.15, 0.75, 0.5)
    elif deel == 3: img, w2s, z = cam("privy", t, S[2], T[14][1], 1.15, 1.3, 0.72, 0.5)
    else: img, w2s, z = cam("privy", t, S[5], EIND, 1.15, 1.25, 0.75, 0.5)
    d = ImageDraw.Draw(img)
    # koning op de stoel
    kx, _ = w2s(STOEL_X, 0); ks = 600 * z
    def zit(soort, armR=(60, 85), armL=(120, 95), kijk=1):
        _, khy = zittend_voor(img, A, kx, w2s(0, ZIT_Y)[1], w2s(0, VLOER)[1], ks, KONING, rr, kijk=kijk, armL=armL, armR=armR, baard=GEMBER, t=t)
        dd = ImageDraw.Draw(img); voet = khy + ks * 0.848; koningmuts(dd, kx, voet, ks, kijk); gezicht(dd, kx, voet, ks, soort, t, kijk); return voet
    # sterretjes op de 2000 gouden spijkers
    if deel == 1 and T[3][0] <= t < T[4][0]:
        zit("blij"); d = ImageDraw.Draw(img)
        for k in range(14):
            fx = 380 + (k * 53) % 360; fy = 1350 + (k * 97) % 300; px, py = w2s(fx, fy)
            ster(d, px, py, 26 * z * .5, math.sin(t * 6 + k) * .5 + .5)
        return img
    # dienaar (groom)
    gx_w, gy_w = 820, 1720
    if deel == 1:
        if t < T[2][0]:
            zit("blij"); g_soort, g_arm, items = "blij", ((120, 150), (100, 95)), ["doek"]
        elif t < T[3][0]:
            zit("blij"); g_soort, g_arm, items = "blij", ((120, 150), (-40, -80)), ["doek"]     # steekt hand op: dit is hem
        elif t < T[5][0]:                        # "one man had to be there. every time." -> dag/nacht wisselt, hij blijft staan
            zit("blij"); g_soort, g_arm, items = "bang", ((120, 150), (100, 95)), ["doek"]
            if t >= T[5][0] - 1.4 or t < T[4][0] + 0.2: pass
        elif t < T[7][0]:                        # water, kom, handdoeken komen één voor één in zijn handen
            zit("blij"); g_soort = "bang"; g_arm = ((120, 160), (115, 165)); items = ["kom"] + (["kan"] if t > T[6][0] + 1.0 else []) + (["doek_arm"] if t > T[6][0] + 2.0 else [])
        else:                                    # schoonmaken: kamerscherm schuift ervoor, alleen hoofden zichtbaar
            zit("blij"); g_soort, g_arm, items = "vies", ((120, 150), (100, 95)), []
    elif deel == 3:
        zit("praat" if (t % 1.6) < 1.1 else "blij", armR=(-10, -40)); g_soort, g_arm, items = "blij", ((100, 95), (60, 80) if t < T[14][0] else (140, 200)), (["buidel"] if t > T[14][0] else [])
    else:
        zit("blij", armR=(10, -20)); g_soort, g_arm, items = "bang", ((100, 95), (80, 85)), []
    # dag/nacht bij "every time"
    if deel == 1 and T[4][0] + 0.2 <= t < T[6][0] - 0.2:
        nacht = (math.sin((t - T[4][0]) * 3.2) * .5 + .5) * .55
        lay = Image.new("RGBA", img.size, (20, 24, 60, int(255 * nacht))); img.alpha_composite(lay)
    # groom: in deel 5 (laatste regel) een NIEUWE groom die bang binnenkomt
    if deel == 5: gx_w = 1150 - 330 * tussen(t, S[5], S[5] + 1.4)
    gx, gy = w2s(gx_w, gy_w); gs = 560 * z
    if deel == 1 and t < T[4][0] and T[2][0] - 0.3 > t: pass
    if deel == 5: C.staat("privy", min(gx_w, 1080), gy_w, "nieuwe groom", t)
    else: C.staat("privy", gx_w, gy_w, "groom", t)
    if not (deel == 1 and t >= T[7][0]):
        A.poppetje(img, gx, gy, gs, t, rr, GROOM, None, None, kijk=-1, armL=g_arm[0], armR=g_arm[1], adem=True, loop=((t * 2.2) % 1 if deel == 5 and t < S[5] + 1.4 else 0))
        d = ImageDraw.Draw(img); pet(d, gx, gy, gs, (60, 75, 45), -1); gezicht(d, gx, gy, gs, g_soort, t, -1)
        if g_soort == "bang": M.zweet(d, gx + gs * .2, gy - gs * .9, 16 * z)
        hxR, hyR, _ = hand(gx, gy, gs, t, g_arm[1], "R"); hxL, hyL, _ = hand(gx, gy, gs, t, g_arm[0], "L")
        for it in items:
            if it == "doek": handdoek(d, hxL, hyL, gs, math.sin(t * 5)); C.vast("handdoek", (hxL, hyL), (hxL, hyL), t); vuist(d, hxL, hyL, gs)
            if it == "kom": kom(d, hxL, hyL, gs); C.vast("kom", (hxL, hyL), (hxL, hyL), t)
            if it == "kan": kan(d, hxR, hyR, gs); C.vast("kan", (hxR, hyR), (hxR, hyR), t); vuist(d, hxR, hyR, gs)
            if it == "doek_arm":                  # handdoek over de onderarm (hij heeft beide handen vol)
                ex = (hxR + gx) / 2; ey = (hyR + gy - gs * .62) / 2; d.rectangle((ex - gs * .05, ey - gs * .01, ex + gs * .05, ey + gs * .09), fill=(250, 250, 244), outline=INK, width=3)
            if it == "buidel": buidel(d, hxR, hyR, gs); C.vast("geldbuidel", (hxR, hyR), (hxR, hyR), t); vuist(d, hxR, hyR, gs)
    else:                                         # regel 7: kamerscherm met de koning en groom erachter
        ux = w2s(STOEL_X, 0)[0]
        A.poppetje(img, gx - 120 * z, gy, gs, t, rr, GROOM, None, None, kijk=-1, armL=(100, 95), armR=(200, 230), adem=True)
        d = ImageDraw.Draw(img); pet(d, gx - 120 * z, gy, gs, (60, 75, 45), -1); gezicht(d, gx - 120 * z, gy, gs, "vies", t, -1)
        M.zweet(d, gx - 120 * z + gs * .2, gy - gs * .9, 16 * z)
        sl = tussen(t, T[7][0], T[7][0] + 0.6)
        x0 = -700 + (ux - 330 * z + 700) * sl; top = w2s(0, 1240)[1]
        for k in range(3):
            px = x0 + k * 230 * z; d.rectangle((px, top, px + 230 * z, w2s(0, 1690)[1]), fill=(150, 40, 40), outline=INK, width=6)
            d.rectangle((px + 22 * z, top + 22 * z, px + 208 * z, w2s(0, 1690)[1] - 22 * z), outline=(232, 186, 58), width=4)
        if sl >= 1:                               # handdoek ZICHTBAAR in de opgeheven hand boven het scherm
            hxR, hyR, _ = hand(gx - 120 * z, gy, gs, t, (-70, -100), "R")
            A.poppetje(img, gx - 120 * z, gy, gs, t, rr, GROOM, None, None, kijk=-1, armL=(100, 95), armR=(-70, -100), adem=True)
            d = ImageDraw.Draw(img); pet(d, gx - 120 * z, gy, gs, (60, 75, 45), -1); gezicht(d, gx - 120 * z, gy, gs, "vies", t, -1)
            for k in range(3):
                px = x0 + k * 230 * z; d.rectangle((px, top, px + 230 * z, w2s(0, 1690)[1]), fill=(150, 40, 40), outline=INK, width=6)
                d.rectangle((px + 22 * z, top + 22 * z, px + 208 * z, w2s(0, 1690)[1] - 22 * z), outline=(232, 186, 58), width=4)
            handdoek(d, hxR, hyR, gs, math.sin(t * 9)); vuist(d, hxR, hyR, gs); C.vast("handdoek", (hxR, hyR), (hxR, hyR), t)
    # deel 3: ballonnen met geheimen / plannen / geld
    if deel == 3:
        kh = w2s(STOEL_X, ZIT_Y)[1] - ks * 0.56
        for nr, teken in ((12, rol), (13, kaart), (14, munten)):
            if t >= T[nr][0] - 0.1:
                k = [12, 13, 14].index(nr); bx = 90 + k * 310; a = tussen(t, T[nr][0] - 0.1, T[nr][0] + 0.25)
                ballon(img, bx, 360, 270, 210, (kx - 40 + k * 40, kh - 40), lambda dd, bx=bx, teken=teken: teken(dd, bx + 135, 465, 70), a)
        if T[11][0] - 0.3 <= t < T[12][0] - 0.1:    # hij hoort alles: oor-golven bij de groom
            for k in range(3):
                r = 40 + ((t * 120 + k * 45) % 135); d = ImageDraw.Draw(img); d.arc((gx - r, gy - gs * .85 - r, gx + r, gy - gs * .85 + r), 120, 240, fill=(255, 255, 255), width=6)
    if deel == 5:                                 # de vorige groom is er niet meer: lege plek + vraagteken boven de nieuwe
        d = ImageDraw.Draw(img); d.text((gx, gy - gs * 1.18), "?", font=A.F(int(110 * z)), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=INK)
    return img


# ---- gang: regels 8-10 (edelen vechten om de baan) en 15-17 (deur bewaken, Norris machtig, koning keert zich tegen hem) ----
def gang(t, deel=2):
    rr = A.boil(t)
    img, w2s, z = cam("gang", t, S[deel - 1], S[deel - 1] + 6, 1.0, 1.12, 0.8, 0.5)
    d = ImageDraw.Draw(img)
    if deel == 2:
        if t < T[9][0]:                                 # regel 8-9: groom met doek, "worst job?" ... "wrong"
            x, y = 540, 1650; C.staat("gang", x, y, "groom", t)
            arm = ((100, 95), (40, 20)); A.poppetje(img, *w2s(x, y), 620 * z, t, rr, GROOM, None, None, kijk=0, armL=arm[0], armR=arm[1])
            d = ImageDraw.Draw(img); sx, sy = w2s(x, y); pet(d, sx, sy, 620 * z, (60, 75, 45)); gezicht(d, sx, sy, 620 * z, "vies" if t < T[9][0] - 0.2 else "blij", t)
            hx, hy, _ = hand(sx, sy, 620 * z, t, arm[1], "R"); handdoek(d, hx, hy, 620 * z, math.sin(t * 5))
            return img
        # regel 9-10: WRONG -> vier edelen duwen en trekken naar de deur, hoeden vliegen
        for k, kl in enumerate(EDEL):
            fase = t * 2.6 + k * 1.3; x = 250 + k * 190 + math.sin(fase) * 40; y = 1600 + (k % 2) * 140
            C.staat("gang", x, y, f"edele {k}", t)
            arms = ((200 + math.sin(fase) * 40, 230), (-20 + math.cos(fase * 1.3) * 50, -50))
            sx, sy = w2s(x, y); s = 520 * z
            A.poppetje(img, sx, sy, s, t, rr, kl, None, None, kijk=1 if k % 2 == 0 else -1, armL=arms[0], armR=arms[1], loop=(fase / 3) % 1)
            d = ImageDraw.Draw(img); gezicht(d, sx, sy, s, "boos", t, 1 if k % 2 == 0 else -1)
            if (int(t * 3) + k) % 4: pet(d, sx, sy, s, kl["tuniek"], 1)
            else:
                hy = sy - s * 1.15 - abs(math.sin(t * 7 + k)) * 80; d.chord((sx - s * .16, hy - s * .08, sx + s * .16, hy + s * .1), 180, 360, fill=kl["tuniek"], outline=INK, width=4)
        if t >= T[10][0]:
            for k in range(5):
                px, py = 300 + k * 130 + math.sin(t * 9 + k) * 20, 1180 + math.cos(t * 7 + k) * 25
                d.line((px - 20, py - 20, px + 20, py + 20), fill=INK, width=5); d.line((px - 20, py + 20, px + 20, py - 20), fill=INK, width=5)
        return img
    # deel 4: regel 15 deur bewaken, regel 16 Norris machtig, regel 17 koning boos
    gx, gy = 540, 1430
    if t < T[16][0]:                                    # regel 15: groom voor de deur, arm uit; edelen worden weggestuurd
        C.staat("gang", gx, gy, "groom bij deur", t)
        sx, sy = w2s(gx, gy); s = 520 * z; arm = ((200, 180), (-20, 0))
        A.poppetje(img, sx, sy, s, t, rr, GROOM, None, None, kijk=0, armL=arm[0], armR=arm[1]); d = ImageDraw.Draw(img)
        pet(d, sx, sy, s, (60, 75, 45)); gezicht(d, sx, sy, s, "boos", t)
        for k, kl in enumerate(EDEL[:3]):
            weg = tussen(t, T[15][0] + 0.4 + k * 0.5, T[15][0] + 1.2 + k * 0.5)
            x = 330 + k * 210 + (k - 1) * 260 * weg; y = 1760; C.staat("gang", x, y, f"edele {k}", t)
            ex, ey = w2s(x, y); es = 560 * z
            A.poppetje(img, ex, ey, es, t, rr, kl, None, None, kijk=0 if weg < .1 else (1 if k else -1), armL=(100, 95), armR=(80, 85), loop=((t * 2) % 1 if 0 < weg < 1 else 0))
            d = ImageDraw.Draw(img); pet(d, ex, ey, es, kl["tuniek"]); gezicht(d, ex, ey, es, "bang" if weg > 0 else "blij", t)
        return img
    if t < T[17][0]:                                    # regel 16: Norris met gouden keten, edelen buigen
        C.staat("gang", gx, 1500, "Norris", t)
        sx, sy = w2s(gx, 1500); s = 640 * z
        A.poppetje(img, sx, sy, s, t, rr, NORRIS, None, None, kijk=0, armL=(130, 110), armR=(50, 70)); d = ImageDraw.Draw(img)
        pet(d, sx, sy, s, (30, 30, 34)); gezicht(d, sx, sy, s, "blij", t); keten(d, sx, sy, s)
        for k, kl in enumerate(EDEL[:2]):
            x = 230 + k * 620; y = 1760; C.staat("gang", x, y, f"edele {k}", t)
            ex, ey = w2s(x, y); es = 540 * z; buig = tussen(t, T[16][0] + 0.3, T[16][0] + 0.9)
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            A.poppetje(lay, ex, ey, es, t, rr, kl, None, None, kijk=1 if k == 0 else -1, armL=(100, 95), armR=(80, 85))
            dd = ImageDraw.Draw(lay); pet(dd, ex, ey, es, kl["tuniek"], 1 if k == 0 else -1)
            lay = lay.rotate((-1 if k == 0 else 1) * -22 * buig, center=(ex, ey - es * .4), resample=Image.BICUBIC); img.alpha_composite(lay)
        return img
    # regel 17: de koning verschijnt boos en wijst naar Norris
    C.staat("gang", 760, 1560, "koning", t); C.staat("gang", 330, 1700, "Norris", t)
    kx, ky = w2s(760, 1560); ks = 680 * z
    A.poppetje(img, kx, ky, ks, t, rr, KONING, None, GEMBER, kijk=-1, armL=(190, 180), armR=(80, 85)); d = ImageDraw.Draw(img)
    koningmuts(d, kx, ky, ks, -1); gezicht(d, kx, ky, ks, "boos", t, -1)
    nx, ny = w2s(330, 1700); ns = 600 * z
    A.poppetje(img, nx, ny, ns, t, rr, NORRIS, None, None, kijk=1, armL=(100, 95), armR=(80, 85)); d = ImageDraw.Draw(img)
    pet(d, nx, ny, ns, (30, 30, 34), 1); gezicht(d, nx, ny, ns, "bang", t, 1); keten(d, nx, ny, ns); M.zweet(d, nx + ns * .2, ny - ns * .9, 18)
    return img


# ---- toren: regel 18 (beschuldigd: wachters + gedachte aan Anne) en 19 (beul) ----
def toren(t):
    rr = A.boil(t)
    if t < T[19][0]: img, w2s, z = cam("toren", t, S[4], T[19][0], 1.0, 1.08, 0.8, 0.5)
    else: img, w2s, z = cam("toren", t, T[19][0], T[19][0] + 1.0, 1.08, 1.5, 0.62, 0.5)
    d = ImageDraw.Draw(img)
    if t < T[19][0]:
        loop_u = tussen(t, S[4], T[18][1]); nxw = 330 + 220 * loop_u
        for k, dx in enumerate((-250, 250)):
            x, y = nxw + dx, 1640; C.staat("toren", x, y, f"wachter {k}", t)
            sx, sy = w2s(x, y); s = 560 * z
            A.poppetje(img, sx, sy, s, t, rr, WACHT, None, None, kijk=1, armL=(100, 95), armR=(30, -60), loop=(t * 1.8 + k * .5) % 1)
            d = ImageDraw.Draw(img); pet(d, sx, sy, s, (30, 30, 34), 1); hx, hy, _ = hand(sx, sy, s, t, (30, -60), "R"); hellebaard(d, hx, hy, s); vuist(d, hx, hy, s); C.vast("hellebaard", (hx, hy), (hx, hy), t)
        C.staat("toren", nxw, 1680, "Norris", t)
        sx, sy = w2s(nxw, 1680); s = 580 * z
        A.poppetje(img, sx, sy, s, t, rr, NORRIS, None, None, kijk=1, armL=(60, 120), armR=(120, 60), loop=(t * 1.8) % 1)
        d = ImageDraw.Draw(img); gezicht(d, sx, sy, s, "bang", t, 1); M.zweet(d, sx + s * .2, sy - s * .9, 18)
        if t >= T[18][0] + 0.3:
            a = tussen(t, T[18][0] + 0.3, T[18][0] + 0.7)
            ballon(img, 520, 260, 440, 380, (sx + s * .1, sy - s * 1.05), lambda dd: anne(dd, 700, 470, 150), a)
        return img
    # regel 19: Norris knielt op het schavot, beul heft de bijl; vlak voor de slag: zwart
    C.staat("schavot", 380, 1285, "Norris", t); C.staat("schavot", 640, 1280, "beul", t)
    nx, ny = w2s(380, 1285); ns = 420 * z
    _, khy = zittend_voor(img, A, nx, ny - ns * .14, ny, ns, NORRIS, rr, kijk=1, armL=(100, 95), armR=(80, 85), t=t)   # geknield
    dd = ImageDraw.Draw(img); gezicht(dd, nx, khy + ns * .848, ns, "bang", t, 1); M.zweet(dd, nx + ns * .2, khy - ns * .05, 16)
    bx, by = w2s(640, 1280); bs = 520 * z; hef = tussen(t, T[19][0], T[19][0] + 0.9)
    arm = (-45 - 20 * hef, -70 - 25 * hef)
    A.poppetje(img, bx, by, bs, t, rr, BEUL, None, None, kijk=-1, armL=(100, 95), armR=arm); d = ImageDraw.Draw(img); kap_beul(d, bx, by, bs)
    hx, hy, a2 = hand(bx, by, bs, t, arm, "R"); bijl(d, hx, hy, bs, a2 - 10); vuist(d, hx, hy, bs); C.vast("bijl", (hx, hy), (hx, hy), t)
    if t > T[19][1] - 0.5: img.alpha_composite(Image.new("RGBA", img.size, (10, 8, 8, int(255 * tussen(t, T[19][1] - 0.5, T[19][1] - 0.2)))))
    return img


# ---- titel (eerste seconden, huisstijl A: rode banier + zwart blok met gele tekst) en ondertitels zoals Doodle ----
FI = lambda n: ImageFont.truetype("C:/Windows/Fonts/impact.ttf", n)
FSUB = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 58); GEEL = (255, 214, 64)
SW = json.load(open(HIER / "woorden.json", encoding="utf-8")); ZIN = {}
for w in SW: ZIN.setdefault(w[0], []).append(w)


def titel(img, t):
    a = 1 if t < 2.8 else max(0, 1 - (t - 2.8) / 0.5)
    if a <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(70, 250), (1010, 215), (1020, 370), (80, 405)], fill=(178, 28, 30, 255), outline=INK, width=6)
    C.tekst(d, (545, 310), "HENRY VIII'S", FI(112), "mm", t, fill=(255, 255, 255), stroke_width=4, stroke_fill=INK)
    d.polygon([(150, 410), (930, 395), (940, 540), (160, 555)], fill=INK)
    C.tekst(d, (545, 475), "TOILET MAN", FI(118), "mm", t, fill=GEEL)
    lay = lay.rotate(2, center=(540, 400), resample=Image.BICUBIC)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay)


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
    if br > W - 48: C.fout(f"ondertitel te breed rond t={t:.1f}s: {' '.join(w[1] for w in stuk)}")
    for w in stuk:
        d.text((x, 1600), w[1].upper(), font=FSUB, fill=GEEL if w[2] <= t <= w[3] + 0.05 else (255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        x += d.textlength(w[1].upper() + " ", font=FSUB)


SC = [lambda t: privy(t, 1), lambda t: gang(t, 2), lambda t: privy(t, 3), lambda t: gang(t, 4), toren, lambda t: privy(t, 5)]


def frame(t):
    i = max(j for j, a in enumerate(S) if a <= t)
    img = SC[i](t)
    if i and S[i] <= t < S[i] + 0.35 and i != 5: img = Image.blend(SC[i - 1](S[i] - 0.01), img, (t - S[i]) / 0.35)
    titel(img, t); ondertitel(img, t)
    if t > EIND - 0.8: img = Image.blend(img, Image.new("RGBA", img.size, (14, 12, 12, 255)), (t - EIND + 0.8) / 0.8)
    return img.convert("RGB")


if __name__ == "__main__":
    (HIER / "video").mkdir(exist_ok=True)
    zinnen = [(T[z][0], T[z][1], " ".join(w[1] for w in ZIN.get(z, []))) for z in sorted(T)]
    if "--blad" in sys.argv:
        C.controleblad(frame, zinnen, HIER / "video/controleblad.jpg"); print("FOUTEN:", sorted(C.FOUTEN) or "geen"); raise SystemExit
    C.render(frame, EIND, FPS, HIER / "video/stil.mp4", zinnen, HIER / "video/controleblad.jpg")
