"""Potloodfiguren (14 dec 2026, eigenaar: "kun je andere soort potlood figuren maken") voor Money Is Sneaky.
Zelfde maten en armhoeken als poppetje() in geschiedenis/proef-volga2/anim.py, zodat controle.hand() en de
gezichtjes blijven kloppen. Drie stijlen:
  schets       grafiet: dubbele schetslijnen, arcering in het shirt
  kleurpotlood potloodlijn + korrelige kleurpotlood-vulling, huidkleurig hoofd
  dik          zacht dik potlood: armen en benen als dikke gekleurde mouwen/broekspijpen, ronde handjes
Gebruik:  from stokpop.potlood import poppetje;  poppetje(img, x, y, s, t, r, kl, None, None, kijk=1, armL=.., armR=.., stijl="schets")
kl: dict(tuniek=(r,g,b), haar=(r,g,b) of None, broek=(r,g,b) optioneel)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

GRAFIET = (52, 52, 58)
HUID = (246, 222, 200)


def _korrel(lay, seed, sterk=0.45):
    """potloodkorrel: alpha willekeurig wat lager (papierstructuur), vast per figuur zodat het niet flikkert"""
    a = np.asarray(lay).copy(); rng = np.random.default_rng(seed)
    ruis = rng.random(a.shape[:2]) * sterk + (1 - sterk)
    a[..., 3] = (a[..., 3] * ruis).astype(np.uint8)
    return Image.fromarray(a)


def _textuur(lay, seed, sterk=0.16):
    """kleurpotlood-structuur: kleur iets lichter/donkerder per pixel, maar ONdoorzichtig"""
    a = np.asarray(lay).astype(np.float32); rng = np.random.default_rng(seed)
    ruis = 1 - rng.random(a.shape[:2]) * sterk
    a[..., :3] = a[..., :3] * ruis[..., None] + 255 * (1 - ruis[..., None]) * 0.35
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def _streep(d, p, q, w, kl, r, a=190, passes=2):
    """één potloodstreep: een paar licht verschoven halen"""
    for k in range(passes):
        j = w * 0.35
        p1 = (p[0] + r.uniform(-j, j), p[1] + r.uniform(-j, j)); q1 = (q[0] + r.uniform(-j, j), q[1] + r.uniform(-j, j))
        d.line([p1, q1], fill=kl + (a if k == 0 else a // 2,), width=max(1, int(w * (1.0 if k == 0 else 0.55))))


def _lijn(d, pts, w, kl, r, a=190, passes=2):
    for p, q in zip(pts, pts[1:]): _streep(d, p, q, w, kl, r, a, passes)


def _cirkel(d, cx, cy, rad, w, kl, r, passes=2, vul=None):
    if vul: d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=vul)
    for k in range(passes):
        o = rad * 0.04; n = 28; start = r.uniform(0, 2 * math.pi); pts = []
        for i in range(n + 3):                                  # iets voorbij de start: zoals met de hand rondgetrokken
            a = start + i / n * 2 * math.pi; rr = rad + r.uniform(-o, o)
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        d.line(pts, fill=kl + (200 if k == 0 else 110,), width=max(1, int(w * (1 if k == 0 else .6))), joint="curve")


def _arcering(lay, poly, kl, stap, w, hoek=55, a=150):
    """schuine potloodarcering binnen een veelhoek"""
    m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    h = Image.new("RGBA", lay.size, (0, 0, 0, 0)); d = ImageDraw.Draw(h)
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    dx = (y1 - y0) / math.tan(math.radians(hoek)); x = x0 - dx
    while x < x1:
        d.line([(x, y1), (x + dx, y0)], fill=kl + (a,), width=max(1, int(w))); x += stap
    lay.alpha_composite(Image.composite(h, Image.new("RGBA", lay.size, (0, 0, 0, 0)), m))


def poppetje(img, x, y, s, t, r, kl, hoofddeksel=None, baard=None, loop=0.0, armL=(200, 250), armR=(-20, 70), kijk=1,
             adem=True, stijl="schets", **_):
    SS = 2; bw, bh = int(s * 1.2), int(s * 1.25)
    lay = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    V = Image.new("RGBA", lay.size, (0, 0, 0, 0)); dv = ImageDraw.Draw(V)          # vullingen (ondoorzichtig)
    ox, oy = bw / 2, bh - s * 0.08
    P = lambda px, py: ((ox + px) * SS, (oy + py) * SS)
    r = random.Random(int(t * 6) * 7919 + int(x))             # lijnen 6x per seconde iets anders: getekend
    lw = max(3, int(s * 0.02)) * SS
    ad = math.sin(t * 2.2) * s * 0.006 if adem else 0
    heup = -s * 0.40; schouder = -s * 0.68 + ad; hr = s * 0.16; hy = schouder - hr * 1.05
    shirt = kl.get("tuniek", (90, 120, 180)); broek = kl.get("broek", (70, 74, 90)); haar = kl.get("haar")
    dik = stijl == "dik"
    # benen
    voeten = []
    for k in (1, -1):
        a = math.sin(loop * 2 * math.pi) * 22 * k
        vx = math.sin(math.radians(a)) * s * 0.40; vy = math.cos(math.radians(a)) * s * 0.40
        lift = max(0, math.sin(loop * 2 * math.pi + (0 if k == 1 else math.pi))) * s * 0.03 if loop else 0
        h0, v = P(k * s * 0.045, heup), P(k * s * 0.045 + vx, heup + vy - lift)
        if dik: dv.line([h0, v], fill=broek + (255,), width=int(s * .075 * SS)); _lijn(d, [h0, v], lw * .45, GRAFIET, r, 120, 1)
        else: _lijn(d, [h0, v], lw, GRAFIET, r)
        voeten.append(v)
        sch = [v, (v[0] + kijk * s * 0.07 * SS, v[1])]
        if dik: dv.ellipse((min(sch[0][0], sch[1][0]) - s * .02 * SS, v[1] - s * .03 * SS, max(sch[0][0], sch[1][0]) + s * .02 * SS, v[1] + s * .015 * SS), fill=(60, 50, 46, 255))
        else: _lijn(d, sch, lw, GRAFIET, r)
    # romp (shirt)
    romp = [P(-s * 0.10, schouder), P(s * 0.10, schouder), P(s * 0.15, heup + s * 0.09), P(-s * 0.15, heup + s * 0.09)]
    romp = [(px + r.uniform(-SS, SS), py + r.uniform(-SS, SS)) for px, py in romp]
    if stijl == "schets":
        dv.polygon(romp, fill=(250, 248, 244, 255))
        _arcering(V, romp, (shirt[0] // 2 + 20, shirt[1] // 2 + 20, shirt[2] // 2 + 20), s * .028 * SS, lw * .45, 55, 230); dv = ImageDraw.Draw(V)
    else:
        dv.polygon(romp, fill=shirt + (255,))
        _arcering(V, romp, tuple(max(0, c - 50) for c in shirt), s * .035 * SS, lw * .3, 60, 140); dv = ImageDraw.Draw(V)
    _lijn(d, romp + [romp[0]], lw * .9, GRAFIET, r)
    # armen
    for zij, (a1, a2) in (("L", armL), ("R", armR)):
        sx = s * 0.08 * (-1 if zij == "L" else 1)
        e = (sx + math.cos(math.radians(a1)) * s * 0.17, schouder + s * 0.02 + math.sin(math.radians(a1)) * s * 0.17)
        h = (e[0] + math.cos(math.radians(a2)) * s * 0.16, e[1] + math.sin(math.radians(a2)) * s * 0.16)
        pts = [P(sx, schouder + s * 0.02), P(*e), P(*h)]
        if dik:
            dv.line(pts[:2], fill=shirt + (255,), width=int(s * .06 * SS), joint="curve")
            dv.line(pts[1:], fill=shirt + (255,), width=int(s * .055 * SS))
            hp = P(*h); rr = s * .028 * SS; dv.ellipse((hp[0] - rr, hp[1] - rr, hp[0] + rr, hp[1] + rr), fill=HUID + (255,))
            _cirkel(d, hp[0], hp[1], rr, lw * .5, GRAFIET, r, 1)
        else:
            _lijn(d, pts, lw, GRAFIET, r)
    # hoofd
    hc = P(0, hy)
    vul = (252, 250, 246, 255) if stijl == "schets" else HUID + (255,)
    dv.ellipse((hc[0] - hr * SS, hc[1] - hr * SS, hc[0] + hr * SS, hc[1] + hr * SS), fill=vul)
    _cirkel(d, hc[0], hc[1], hr * SS, lw, GRAFIET, r, 2 if stijl != "dik" else 1)
    if stijl != "schets":                                         # blosjes
        for k in (-1, 1):
            bx, by = P(kijk * hr * .35 + k * hr * .55, hy + hr * .28)
            dv.ellipse((bx - hr * .16 * SS, by - hr * .08 * SS, bx + hr * .16 * SS, by + hr * .08 * SS), fill=(238, 172, 160, 255))
    if haar:
        bx = -kijk * hr * .12 * SS
        box = (hc[0] - hr * 1.04 * SS + bx, hc[1] - hr * 1.1 * SS, hc[0] + hr * 1.04 * SS + bx, hc[1] + hr * .25 * SS)
        dv.chord(box, 190, 350, fill=haar + (255,))
        for i in range(6):
            a = math.radians(200 + i * 26); cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2; rx, ry = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
            p = (cx + math.cos(a) * rx * .97, cy + math.sin(a) * ry * .97); q = (cx + math.cos(a + .22) * rx * .97, cy + math.sin(a + .22) * ry * .97)
            _streep(d, p, q, lw * .7, tuple(max(0, c - 40) for c in haar), r, 200, 1)
        d.arc(box, 190, 350, fill=GRAFIET + (190,), width=int(lw * .7))
    # ogen: grotere potloodogen met glimpje
    knip = (t % 3.7) < 0.12
    for k in (-1, 1):
        ex, ey = P(kijk * hr * 0.35 + k * hr * 0.3, hy - hr * 0.05)
        if knip: d.line([(ex - 5 * SS, ey), (ex + 5 * SS, ey)], fill=GRAFIET + (230,), width=SS * 2)
        else:
            d.ellipse([ex - hr * .12 * SS, ey - hr * .15 * SS, ex + hr * .12 * SS, ey + hr * .15 * SS], fill=GRAFIET + (240,))
            d.ellipse([ex - hr * .02 * SS + kijk * hr * .03 * SS, ey - hr * .09 * SS, ex + hr * .05 * SS + kijk * hr * .03 * SS, ey - hr * .02 * SS], fill=(255, 255, 255, 230))
    V = _textuur(V, int(x) % 991 + 1); V.alpha_composite(_korrel(lay, int(x) % 989 + 2, .3)); lay = V.resize((bw, bh), Image.LANCZOS)
    sch = Image.new("RGBA", (int(s * 0.5), int(s * 0.08)), (0, 0, 0, 0))
    ImageDraw.Draw(sch).ellipse((0, 0, sch.width, sch.height), fill=(40, 30, 20, 55))
    img.alpha_composite(sch.filter(ImageFilter.GaussianBlur(4)), (int(x - sch.width / 2), int(y - sch.height / 2)))
    img.alpha_composite(lay, (int(x - ox), int(y - oy)))
