"""Stokpoppetje met expressief hoofd, getekend met code (proef 17 dec 2026, eigenaar: "2 zwarte strepen als benen,
2 strepen als armen, romp als streep, maar het gezicht meer zoals de afbeelding").
Altijd precies 2 armen en 2 benen; elke emotie/kapsel/pose in milliseconden.

  from stokkop import teken
  im = teken(emotie="bang", haar="stekel", haarkleur=(205,120,50), pose="handen_hoofd")   # RGBA 500x900
  python tools/stokkop.py <uit.png>     -> overzichtsvel
"""
import math, random, sys
from PIL import Image, ImageDraw, ImageFilter

Z = (20, 20, 20); WIT = (255, 255, 255); S = 2           # S = supersampling
POSES = {   # (bovenarm, onderarm) per arm in graden (0 = recht omlaag, + = naar rechts), knieën (bovenbeen, onderbeen)
    "staan": (((-25, -10), (25, 10)), ((-12, -4), (12, 4))),
    "zwaaien": (((-25, -10), (100, 150)), ((-12, -4), (12, 4))),
    "handen_hoofd": (((-150, -205), (150, 205)), ((-12, -4), (12, 4))),
    "boos": (((-40, 40), (40, -40)), ((-18, -6), (18, 6))),
    "wijzen": (((-25, -10), (95, 95)), ((-12, -4), (12, 4))),
    "juichen": (((-110, -135), (110, 135)), ((-14, -4), (14, 4))),
    "rennen": (((-60, 10), (70, 120)), ((-40, 10), (35, -40))),
    "knielen": (((-35, -5), (40, 70)), ((-80, 0), (30, 80))),
    "duwen": (((60, 100), (75, 100)), ((-25, -5), (15, -5))),
    "staf": (((-25, -10), (90, 60)), ((-12, -4), (12, 4))),
    "zwaard_omhoog": (((-30, -15), (95, 120)), ((-14, -4), (14, 4))),
    "handen_zij": (((-40, 40), (40, -40)), ((-14, -4), (14, 4))),
}


def _wiebel(pts, r, amp):
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def _glad(pts, n=14):
    """Catmull-Rom: vloeiende kromme door de punten"""
    p = [pts[0]] + list(pts) + [pts[-1]]; uit = []
    for i in range(1, len(p) - 2):
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            uit.append(tuple(.5 * ((2 * p[i][j]) + (-p[i - 1][j] + p[i + 1][j]) * t + (2 * p[i - 1][j] - 5 * p[i][j] + 4 * p[i + 1][j] - p[i + 2][j]) * t2
                                   + (-p[i - 1][j] + 3 * p[i][j] - 3 * p[i + 1][j] + p[i + 2][j]) * t3) for j in (0, 1)))
    return uit + [pts[-1]]


def _streek(d, pts, w, r, taps=(True, True), kleur=Z):
    """penseelstreek: dikte golft en loopt dun uit aan de uiteinden"""
    g = _glad(pts); pts = [g[0]]
    for p in g[1:]:                                                      # dicht genoeg: geen stippellijn
        q = pts[-1]; k = max(1, int(math.hypot(p[0] - q[0], p[1] - q[1]) / (w * S * .2)))
        pts += [(q[0] + (p[0] - q[0]) * j / k, q[1] + (p[1] - q[1]) * j / k) for j in range(1, k + 1)]
    n = len(pts); fase = r.uniform(0, 6)
    for i, (x, y) in enumerate(pts):
        u = i / max(1, n - 1); dik = w * S * (.8 + .3 * math.sin(fase + u * 7))
        if taps[0]: dik *= min(1, .35 + u * 6)
        if taps[1]: dik *= min(1, .35 + (1 - u) * 6)
        d.ellipse([x - dik / 2, y - dik / 2, x + dik / 2, y + dik / 2], fill=kleur)


def _lijn(d, pts, w, r, amp=1.6):
    pts = _wiebel(pts, r, amp * S)
    _streek(d, pts, w * 1.15, r, taps=(False, True))


def _ledemaat(d, a, h1, h2, l, w, r):
    e = (a[0] + l * math.sin(math.radians(h1)), a[1] + l * math.cos(math.radians(h1)))
    h = (e[0] + l * math.sin(math.radians(h2)), e[1] + l * math.cos(math.radians(h2)))
    _lijn(d, [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2), e, ((e[0] + h[0]) / 2, (e[1] + h[1]) / 2), h], w, r)
    return h


def _ik(a, doel, l, buiten):
    """twee-delige arm van schouder a naar doel; elleboog naar buiten (-1 links, +1 rechts)"""
    dx, dy = doel[0] - a[0], doel[1] - a[1]; L = min(math.hypot(dx, dy), 2 * l * .99)
    h = math.sqrt(max(0, l * l - (L / 2) ** 2)); mx, my = a[0] + dx / 2, a[1] + dy / 2
    nx, ny = -dy / math.hypot(dx, dy), dx / math.hypot(dx, dy)
    if nx * buiten < 0: nx, ny = -nx, -ny
    return (mx + nx * h, my + ny * h)


def _ovaal(cx, cy, rx, ry, n=72):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]


def _druppel(d, x, y, g):
    d.polygon([(x, y - g * 1.6), (x - g * .7, y), (x + g * .7, y)], fill=(110, 190, 240))
    d.ellipse([x - g * .7, y - g * .7, x + g * .7, y + g * .7], fill=(110, 190, 240))
    d.ellipse([x - g * .2, y - g * .5, x + g * .1, y - g * .1], fill=WIT)


def _oog(d, x, y, g, iris=None):
    """groot glimmend oog: zwart (of wit met gekleurde iris), met lichtje"""
    if iris:
        d.ellipse([x - g, y - g * 1.15, x + g, y + g * 1.15], fill=WIT, outline=Z, width=int(3 * S))
        d.ellipse([x - g * .7, y - g * .75, x + g * .7, y + g * .75], fill=iris)
        d.ellipse([x - g * .4, y - g * .45, x + g * .4, y + g * .45], fill=Z)
    else:
        d.ellipse([x - g * .8, y - g, x + g * .8, y + g], fill=Z)
    d.ellipse([x - g * .45, y - g * .65, x - g * .05, y - g * .25], fill=WIT)


def _ster(d, x, y, r_, kleur=(250, 205, 40), rot=0):
    p = [(x + (r_ if i % 2 == 0 else r_ * .45) * math.cos(rot + math.pi * i / 5 - math.pi / 2),
          y + (r_ if i % 2 == 0 else r_ * .45) * math.sin(rot + math.pi * i / 5 - math.pi / 2)) for i in range(10)]
    d.polygon(p, fill=kleur); d.line(p + [p[0]], fill=Z, width=int(3 * S))


def _wolk(d, x, y, r_):
    for dx, dy, k in ((0, 0, 1), (-.7, .3, .75), (.7, .3, .75), (0, .45, .8)):
        d.ellipse([x + dx * r_ - r_ * k, y + dy * r_ - r_ * k, x + dx * r_ + r_ * k, y + dy * r_ + r_ * k], fill=(235, 235, 240), outline=(120, 120, 130), width=int(3 * S))


def _gezicht(im, d, cx, cy, R, emo, r):
    g = R * .2; oy = cy - R * .08; ox = R * .36
    if emo == "bang":
        for s in (-1, 1):
            _oog(d, cx + s * ox, oy, g * 1.15)
            d.line([(cx + s * ox * .4, oy - g * 2), (cx + s * ox * 1.4, oy - g * 1.3)], fill=Z, width=int(4 * S))
        m = [cx - R * .3, cy + R * .2, cx + R * .3, cy + R * .78]
        d.ellipse(m, fill=(110, 20, 25), outline=Z, width=int(4 * S))
        d.chord([cx - R * .2, cy + R * .45, cx + R * .22, cy + R * .78], 180, 360, fill=(240, 130, 150))
        for x, y in ((cx - R * .85, cy - R * .4), (cx + R * .8, cy - R * .2), (cx + R * .62, cy + R * .15)): _druppel(d, x, y, R * .07)
    elif emo == "grimas":
        for s in (-1, 1):
            _oog(d, cx + s * ox, oy, g * 1.2, iris=(235, 100, 30))
            d.line([(cx + s * ox * .5, oy - g * 1.9), (cx + s * ox * 1.3, oy - g * 1.5)], fill=Z, width=int(4 * S))
        t = [cx - R * .38, cy + R * .3, cx + R * .38, cy + R * .62]
        d.rounded_rectangle(t, int(R * .1), fill=WIT, outline=Z, width=int(4 * S))
        d.line([(t[0] + 6, (t[1] + t[3]) / 2), (t[2] - 6, (t[1] + t[3]) / 2)], fill=Z, width=int(2.5 * S))
        for k in range(1, 6): x = t[0] + (t[2] - t[0]) * k / 6; d.line([(x, t[1]), (x, t[3])], fill=Z, width=int(2.5 * S))
        for x, y in ((cx - R * .8, cy - R * .35), (cx + R * .82, cy - R * .05)): _druppel(d, x, y, R * .07)
    elif emo == "woedend":
        gl = Image.new("RGBA", im.size); gd = ImageDraw.Draw(gl)
        for s in (-1, 1): gd.ellipse([cx + s * ox - g * 1.8, oy - g * 1.5, cx + s * ox + g * 1.8, oy + g * 1.8], fill=(255, 40, 40, 170))
        im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(g * .9)))
        for s in (-1, 1):
            d.ellipse([cx + s * ox - g, oy - g * .8, cx + s * ox + g, oy + g * .9], fill=(235, 30, 30), outline=Z, width=int(3 * S))
            d.ellipse([cx + s * ox - g * .35, oy - g * .25, cx + s * ox + g * .25, oy + g * .3], fill=(255, 200, 200))
            d.line([(cx + s * ox * .2, oy - g * .9), (cx + s * ox * 1.45, oy - g * 2.1)], fill=Z, width=int(6 * S))
        d.arc([cx - R * .2, cy + R * .35, cx + R * .25, cy + R * .6], 200, 330, fill=Z, width=int(4 * S))
    elif emo == "blij":
        for s in (-1, 1): d.ellipse([cx + s * ox * .7 - g * .45, oy - g * .6, cx + s * ox * .7 + g * .45, oy + g * .6], fill=Z)
        d.chord([cx - R * .16, cy + R * .15, cx + R * .16, cy + R * .45], 0, 180, fill=Z)
    elif emo == "lachen":
        for s in (-1, 1): d.arc([cx + s * ox - g, oy - g * .6, cx + s * ox + g, oy + g * 1.2], 200, 340, fill=Z, width=int(5 * S))
        d.chord([cx - R * .42, cy + R * .05, cx + R * .42, cy + R * .75], 0, 180, fill=(110, 20, 25), outline=Z, width=int(4 * S))
        d.chord([cx - R * .22, cy + R * .45, cx + R * .22, cy + R * .78], 180, 360, fill=(240, 130, 150))
        for s in (-1, 1): d.ellipse([cx + s * R * .62 - g, cy + R * .12, cx + s * R * .62 + g, cy + R * .32], fill=(255, 170, 170))
    elif emo == "knock-out":
        for s in (-1, 1):
            x = cx + s * ox; d.line([(x - g, oy - g), (x + g, oy + g)], fill=Z, width=int(5 * S)); d.line([(x - g, oy + g), (x + g, oy - g)], fill=Z, width=int(5 * S))
        d.line(_wiebel([(cx - R * .25, cy + R * .45), (cx, cy + R * .4), (cx + R * .25, cy + R * .47)], r, 3), fill=Z, width=int(4 * S))
        bl = Image.new("RGBA", im.size); ImageDraw.Draw(bl).ellipse([cx + R * .3, cy - R * .75, cx + R * .8, cy - R * .25], fill=(150, 110, 200, 120))
        im.alpha_composite(bl.filter(ImageFilter.GaussianBlur(R * .08)))
        x, y = cx + R * .45, cy - R * .85                                   # barst
        for _ in range(5): x2, y2 = x + r.uniform(-.05, .2) * R, y + R * .15; d.line([(x, y), (x2, y2)], fill=Z, width=int(3 * S)); x, y = x2, y2
    elif emo == "vastberaden":
        for s in (-1, 1):
            _oog(d, cx + s * ox, oy, g * .85); d.line([(cx + s * ox * .3, oy - g * 1.1), (cx + s * ox * 1.35, oy - g * 1.7)], fill=Z, width=int(6 * S))
        d.arc([cx - R * .25, cy + R * .25, cx + R * .3, cy + R * .5], 10, 150, fill=Z, width=int(5 * S))
    elif emo == "sluw":
        for s in (-1, 1):
            _oog(d, cx + s * ox, oy, g * .9)
            d.chord([cx + s * ox - g * 1.1, oy - g * 1.3, cx + s * ox + g * 1.1, oy + g * .9], 180, 360, fill=WIT)
            d.line([(cx + s * ox - g * 1.05, oy - g * .15), (cx + s * ox + g * 1.05, oy - g * .2)], fill=Z, width=int(5 * S))
        d.line([(cx - ox * 1.3, oy - g * 1.2), (cx - ox * .4, oy - g * 1.0)], fill=Z, width=int(5 * S))
        d.arc([cx + ox * .4, oy - g * 2.4, cx + ox * 1.4, oy - g * .9], 200, 340, fill=Z, width=int(5 * S))
        d.arc([cx - R * .35, cy + R * .05, cx + R * .45, cy + R * .5], 20, 120, fill=Z, width=int(6 * S))
    elif emo == "verbaasd":
        for s in (-1, 1):
            d.ellipse([cx + s * ox - g * 1.1, oy - g * 1.3, cx + s * ox + g * 1.1, oy + g * 1.3], fill=WIT, outline=Z, width=int(4 * S))
            d.ellipse([cx + s * ox - g * .3, oy - g * .3, cx + s * ox + g * .3, oy + g * .3], fill=Z)
            d.arc([cx + s * ox - g * 1.1, oy - g * 3, cx + s * ox + g * 1.1, oy - g * 1.4], 200, 340, fill=Z, width=int(5 * S))
        d.ellipse([cx - R * .1, cy + R * .3, cx + R * .1, cy + R * .55], fill=(110, 20, 25), outline=Z, width=int(4 * S))
    elif emo == "verliefd":
        for s in (-1, 1):
            x, y, h = cx + s * ox, oy, g * 1.1
            d.ellipse([x - h, y - h * .9, x, y + h * .1], fill=(225, 35, 60)); d.ellipse([x, y - h * .9, x + h, y + h * .1], fill=(225, 35, 60))
            d.polygon([(x - h * .97, y - h * .25), (x + h * .97, y - h * .25), (x, y + h * 1.1)], fill=(225, 35, 60))
            d.ellipse([x - h * .7, y - h * .7, x - h * .35, y - h * .35], fill=(255, 200, 210))
            d.ellipse([cx + s * R * .62 - g, cy + R * .12, cx + s * R * .62 + g, cy + R * .32], fill=(255, 170, 170))
        d.chord([cx - R * .3, cy + R * .1, cx + R * .3, cy + R * .55], 0, 180, fill=(110, 20, 25), outline=Z, width=int(4 * S))
    elif emo == "verdrietig":
        for s in (-1, 1):
            _oog(d, cx + s * ox, oy, g)
            d.line([(cx + s * ox * .3, oy - g * 1.8), (cx + s * ox * 1.3, oy - g * 1.2)], fill=Z, width=int(5 * S))
            x = cx + s * ox; d.rounded_rectangle([x - g * .3, oy + g * .9, x + g * .3, cy + R * .85], int(g * .3), fill=(110, 190, 240))
        d.line(_wiebel([(cx - R * .25, cy + R * .52), (cx - R * .1, cy + R * .42), (cx + R * .1, cy + R * .45), (cx + R * .25, cy + R * .55)], r, 2), fill=Z, width=int(5 * S), joint="curve")
    elif emo == "schreeuw":
        hk = cy - R * .1
        for i in range(9):                                               # schoklijntjes rond het hoofd
            a = math.radians(200 + i * 18.5); d.line([(cx + R * 1.12 * math.cos(a), hk + R * 1.1 * math.sin(a)), (cx + R * 1.38 * math.cos(a), hk + R * 1.35 * math.sin(a))], fill=Z, width=int(5 * S))
        for s_ in (-1, 1):
            x = cx + s_ * ox * 1.05; d.ellipse([x - g * 1.2, oy - g * 1.5, x + g * 1.2, oy + g * .9], fill=WIT, outline=Z, width=int(4 * S))
            d.ellipse([x - g * .18, oy - g * .45, x + g * .18, oy - g * .1], fill=Z)
            d.line([(cx + s_ * ox * .3, oy - g * 2.3), (cx + s_ * ox * 1.5, oy - g * 1.6)], fill=Z, width=int(6 * S))
        m = [cx - R * .42, cy + R * .02, cx + R * .42, cy + R * .92]
        d.ellipse(m, fill=(100, 15, 20), outline=Z, width=int(5 * S))
        d.chord([m[0] + R * .08, cy - R * .02, m[2] - R * .08, cy + R * .25], 0, 180, fill=WIT)                 # bovenste tanden
        d.ellipse([cx - g * .25, cy + R * .2, cx + g * .25, cy + R * .38], fill=(220, 90, 110))                   # huig
        d.chord([cx - R * .28, cy + R * .55, cx + R * .28, cy + R * .95], 180, 360, fill=(240, 130, 150))
    elif emo == "kaak_valt":
        for s_ in (-1, 1):
            x = cx + s_ * ox * 1.1; d.ellipse([x - g * 1.6, oy - g * 2.2, x + g * 1.6, oy + g * 1.1], fill=WIT, outline=Z, width=int(5 * S))
            d.ellipse([x - g * .3, oy - g * .8, x + g * .3, oy - g * .2], fill=Z)
        p = [(cx - R * .3, cy + R * .3), (cx + R * .3, cy + R * .3), (cx + R * .34, cy + R * 1.55), (cx - R * .34, cy + R * 1.55)]
        d.polygon(p, fill=(100, 15, 20)); d.line(p + [p[0]], fill=Z, width=int(5 * S))
        d.ellipse([cx - R * .3, cy + R * 1.3, cx + R * .3, cy + R * 1.75], fill=(240, 130, 150), outline=Z, width=int(4 * S))  # tong over de rand
        d.line([(cx, cy + R * 1.4), (cx, cy + R * 1.6)], fill=(200, 80, 100), width=int(3 * S))
    elif emo == "fontein":
        for s_ in (-1, 1):
            x = cx + s_ * ox
            d.line([(x - g, oy - g * .6), (x + s_ * g * .1, oy), (x - g, oy + g * .6)] if s_ < 0 else [(x + g, oy - g * .6), (x - g * .1, oy), (x + g, oy + g * .6)], fill=Z, width=int(6 * S), joint="curve")
            for k in range(9):                                           # tranenfontein in een boog
                t = k / 8; tx = x + s_ * (g * 1.2 + t * R * 1.1); ty = oy - R * .35 * math.sin(math.pi * t * .9) + t * t * R * .5
                _druppel(d, tx, ty, R * (.09 - .03 * t))
        d.chord([cx - R * .38, cy + R * .05, cx + R * .38, cy + R * .75], 180, 360, fill=(100, 15, 20), outline=Z, width=int(5 * S))
        d.line(_wiebel([(cx - R * .38, cy + R * .4), (cx - R * .1, cy + R * .36), (cx + R * .15, cy + R * .42), (cx + R * .38, cy + R * .4)], r, 2), fill=Z, width=int(5 * S))
    elif emo == "duizelig":
        for s_ in (-1, 1):
            x = cx + s_ * ox; pts = [(x + g * 1.1 * t / 18 * math.cos(t * .7 * s_), oy + g * 1.1 * t / 18 * math.sin(t * .7 * s_)) for t in range(19)]
            d.line(pts, fill=Z, width=int(4 * S), joint="curve")
        d.arc([cx - R * .3, cy + R * .2, cx + R * .3, cy + R * .55], 20, 160, fill=Z, width=int(5 * S))
        d.chord([cx + R * .02, cy + R * .4, cx + R * .24, cy + R * .7], 0, 180, fill=(240, 130, 150), outline=Z, width=int(3 * S))
        hk = cy - R * .1
        d.arc([cx - R * .9, hk - R * 1.35, cx + R * .9, hk - R * .85], 0, 360, fill=(120, 120, 130), width=int(3 * S))
        for k in range(4): a = k * math.pi / 2 + .4; _ster(d, cx + R * .9 * math.cos(a), hk - R * 1.1 + R * .25 * math.sin(a), R * .14, rot=k)
    elif emo == "stoom":
        for s_ in (-1, 1):
            _oog(d, cx + s_ * ox, oy + g * .3, g * .75)
            d.polygon([(cx + s_ * ox * .15, oy - g * .3), (cx + s_ * ox * 1.5, oy - g * 1.9), (cx + s_ * ox * 1.5, oy - g * 1.2)], fill=Z)
            _wolk(d, cx + s_ * R * 1.25, cy - R * .5, R * .2); _wolk(d, cx + s_ * R * 1.5, cy - R * .95, R * .15)
        t = [cx - R * .4, cy + R * .3, cx + R * .4, cy + R * .6]
        d.rounded_rectangle(t, int(R * .08), fill=WIT, outline=Z, width=int(5 * S))
        for k in range(1, 7): x = t[0] + (t[2] - t[0]) * k / 7; d.line([(x, t[1]), (x, t[3])], fill=Z, width=int(3 * S))
        x, y = cx + R * .45, cy - R * .75                                 # boze ader
        for a in (0, 90, 180, 270): d.arc([x - R * .14 + R * .1 * math.cos(math.radians(a)), y - R * .14 + R * .1 * math.sin(math.radians(a)), x + R * .14 + R * .1 * math.cos(math.radians(a)), y + R * .14 + R * .1 * math.sin(math.radians(a))], a + 135, a + 225, fill=(200, 20, 30), width=int(6 * S))
    elif emo == "walging":
        for s_ in (-1, 1):
            x = cx + s_ * ox; d.line([(x - g, oy - g * .3), (x - g * .3, oy + g * .3), (x + g * .3, oy - g * .3), (x + g, oy + g * .3)], fill=Z, width=int(5 * S), joint="curve")
            d.line([(cx + s_ * ox * .3, oy - g * 1.2), (cx + s_ * ox * 1.3, oy - g * 1.7)], fill=Z, width=int(5 * S))
        d.line(_wiebel([(cx - R * .35, cy + R * .35), (cx - R * .12, cy + R * .28), (cx + R * .1, cy + R * .38), (cx + R * .35, cy + R * .3)], r, 2), fill=Z, width=int(5 * S), joint="curve")
        d.rounded_rectangle([cx - R * .05, cy + R * .32, cx + R * .25, cy + R * .85], int(R * .14), fill=(240, 130, 150), outline=Z, width=int(4 * S))
        for k in range(3):                                               # stanklijntjes
            x = cx - R * .9 + k * R * .25; d.line(_glad([(x, cy - R * 1.2), (x + R * .08, cy - R * 1.35), (x - R * .05, cy - R * 1.5), (x + R * .05, cy - R * 1.65)]), fill=(110, 150, 60), width=int(4 * S))
    elif emo == "sterren":
        for s_ in (-1, 1): _ster(d, cx + s_ * ox, oy, g * 1.5)
        d.chord([cx - R * .45, cy, cx + R * .45, cy + R * .8], 0, 180, fill=(100, 15, 20), outline=Z, width=int(5 * S))
        d.chord([cx - R * .25, cy + R * .45, cx + R * .25, cy + R * .8], 180, 360, fill=(240, 130, 150))
        for x, y, k in ((cx - R * 1.2, cy - R * .9, .1), (cx + R * 1.25, cy - R * .6, .13), (cx + R * 1.1, cy - R * 1.25, .08), (cx - R * 1.3, cy - R * .2, .07)):
            _ster(d, x, y, R * k, kleur=(255, 240, 150))
    elif emo == "ongemakkelijk":
        for s_ in (-1, 1):
            d.ellipse([cx + s_ * ox * .8 + R * .08 - g * .35, oy - g * .35, cx + s_ * ox * .8 + R * .08 + g * .35, oy + g * .35], fill=Z)
            d.line([(cx + s_ * ox * .4, oy - g * 1.6), (cx + s_ * ox * 1.2, oy - g * 1.4)], fill=Z, width=int(4 * S))
        t = [cx - R * .45, cy + R * .3, cx + R * .45, cy + R * .52]
        d.rounded_rectangle(t, int(R * .1), fill=WIT, outline=Z, width=int(4 * S))
        d.line([(t[0] + 8, (t[1] + t[3]) / 2), (t[2] - 8, (t[1] + t[3]) / 2)], fill=Z, width=int(2 * S))
        for k in range(1, 8): x = t[0] + (t[2] - t[0]) * k / 8; d.line([(x, t[1]), (x, t[3])], fill=Z, width=int(2 * S))
        _druppel(d, cx - R * .85, cy - R * .45, R * .18)
        for k in range(3): d.line([(cx + R * .45 + k * R * .1, cy + R * .1), (cx + R * .5 + k * R * .1, cy)], fill=(230, 120, 130), width=int(4 * S))
    else:  # neutraal
        for s in (-1, 1): _oog(d, cx + s * ox, oy, g * .8)
        d.line([(cx - R * .2, cy + R * .4), (cx + R * .2, cy + R * .4)], fill=Z, width=int(4 * S))


def _haar(d, cx, cy, R, soort, kleur, r):
    if soort in ("stekel", "rommel"):                                    # haarkap die de hoofdvorm volgt, met pieken
        n = 15 if soort == "stekel" else 34; buiten = 1.3 if soort == "stekel" else 1.13
        a0, a1 = math.radians(192), math.radians(348); pts = []
        for i in range(n):
            a = a0 + (a1 - a0) * i / (n - 1); rr = R * (1.02 if i % 2 else buiten * r.uniform(.93, 1.05))
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        for i in range(12, -1, -1):                                      # binnenrand: kromme haarlijn op het voorhoofd
            a = a0 + (a1 - a0) * i / 12; rr = R * (.86 - .1 * math.sin(math.pi * i / 12))
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) + R * .05))
        d.polygon(pts, fill=kleur); d.line(pts + [pts[0]], fill=Z, width=int(3 * S), joint="curve")
    elif soort == "krul":
        for i in range(22):
            a = math.pi * (1.0 + i / 21); x, y = cx + R * .98 * math.cos(a), cy + R * .98 * math.sin(a)
            d.arc([x - R * .13, y - R * .13, x + R * .13, y + R * .13], r.randint(0, 90), r.randint(270, 360), fill=Z, width=int(4 * S))
    elif soort == "ridder":
        d.chord([cx - R * 1.08, cy - R * 1.1, cx + R * 1.08, cy + R * .95], 180, 360, fill=(175, 180, 192), outline=Z, width=int(5 * S))
        d.rounded_rectangle([cx - R * 1.0, cy - R * .68, cx + R * 1.0, cy - R * .45], int(R * .08), fill=(120, 125, 138), outline=Z, width=int(5 * S))
        for k in range(-3, 4): d.ellipse([cx + k * R * .26 - 6, cy - R * .565 - 6, cx + k * R * .26 + 6, cy - R * .565 + 6], fill=Z)
        p = [(cx - R * .05, cy - R * 1.05), (cx + R * .2, cy - R * 1.7), (cx + R * .55, cy - R * 1.5), (cx + R * .2, cy - R * 1.0)]
        d.polygon(p, fill=(200, 40, 45)); d.line(p + [p[0]], fill=Z, width=int(4 * S))
    elif soort == "kroon":
        p = [(cx - R * .65, cy - R * .78), (cx - R * .75, cy - R * 1.45), (cx - R * .38, cy - R * 1.1), (cx, cy - R * 1.6),
             (cx + R * .38, cy - R * 1.1), (cx + R * .75, cy - R * 1.45), (cx + R * .65, cy - R * .78)]
        d.polygon(p, fill=(240, 195, 45)); d.line(p + [p[0]], fill=Z, width=int(5 * S), joint="curve")
        for x, k in ((cx - R * .35, (200, 30, 40)), (cx, (40, 90, 220)), (cx + R * .35, (30, 160, 70))): d.ellipse([x - R * .08, cy - R * .98, x + R * .08, cy - R * .82], fill=k, outline=Z, width=int(3 * S))
    elif soort == "romein":
        for i in range(26):
            a = math.radians(205 + i * 5.2); d.line([(cx + R * 1.05 * math.cos(a), cy + R * 1.05 * math.sin(a)), (cx + R * 1.45 * math.cos(a), cy + R * 1.45 * math.sin(a))], fill=(200, 35, 40), width=int(9 * S))
        d.chord([cx - R * 1.06, cy - R * 1.08, cx + R * 1.06, cy + R * .7], 180, 360, fill=(215, 175, 70), outline=Z, width=int(5 * S))
        for s_ in (-1, 1): d.rectangle([cx + s_ * R * .95 - R * .15, cy - R * .2, cx + s_ * R * .95 + R * .15, cy + R * .5], fill=(215, 175, 70), outline=Z, width=int(4 * S))
    elif soort == "hoge_hoed":
        d.rectangle([cx - R * .55, cy - R * 1.9, cx + R * .55, cy - R * .8], fill=(30, 30, 35), outline=Z, width=int(4 * S))
        d.rectangle([cx - R * .55, cy - R * 1.05, cx + R * .55, cy - R * .88], fill=(150, 30, 40))
        d.ellipse([cx - R * .95, cy - R * .98, cx + R * .95, cy - R * .68], fill=(30, 30, 35), outline=Z, width=int(4 * S))
    elif soort == "cowboy":
        d.chord([cx - R * .6, cy - R * 1.55, cx + R * .6, cy - R * .5], 180, 360, fill=(150, 95, 45), outline=Z, width=int(5 * S))
        d.ellipse([cx - R * 1.35, cy - R * 1.08, cx + R * 1.35, cy - R * .68], fill=(150, 95, 45), outline=Z, width=int(5 * S))
        d.rectangle([cx - R * .58, cy - R * 1.08, cx + R * .58, cy - R * .95], fill=(90, 55, 25))
    elif soort == "bandana":
        d.chord([cx - R * 1.03, cy - R * 1.05, cx + R * 1.03, cy + R * .25], 180, 360, fill=(200, 35, 40), outline=Z, width=int(5 * S))
        for k in range(5): d.ellipse([cx - R * .7 + k * R * .35 - 8, cy - R * .6 - 8, cx - R * .7 + k * R * .35 + 8, cy - R * .6 + 8], fill=WIT)
        p = [(cx + R * .95, cy - R * .4), (cx + R * 1.45, cy - R * .2), (cx + R * 1.3, cy + R * .05)]; d.polygon(p, fill=(200, 35, 40)); d.line(p + [p[0]], fill=Z, width=int(4 * S))
    elif soort == "lang_voor":
        pts = [(cx + R * 1.02 * math.cos(math.radians(a)), cy + R * 1.02 * math.sin(math.radians(a))) for a in range(185, 356, 5)]
        pts += [(cx + R * .7, cy - R * .45), (cx + R * .2, cy - R * .62), (cx - R * .4, cy - R * .5), (cx - R * .8, cy - R * .2)]
        d.polygon(pts, fill=kleur); d.line(pts + [pts[0]], fill=Z, width=int(4 * S), joint="curve")
    elif soort == "mijter":                                              # bisschopsmuts (hoog, wit, goud kruis)
        p = [(cx - R * .62, cy - R * .78), (cx - R * .5, cy - R * 1.4), (cx, cy - R * 1.76), (cx + R * .5, cy - R * 1.4), (cx + R * .62, cy - R * .78)]
        d.polygon(p, fill=(250, 248, 238)); d.line(p + [p[0]], fill=Z, width=int(5 * S), joint="curve")
        d.line([(cx, cy - R * 1.76), (cx, cy - R * 1.0)], fill=(200, 195, 180), width=int(3 * S))
        d.rectangle([cx - R * .62, cy - R * .98, cx + R * .62, cy - R * .8], fill=(230, 185, 50), outline=Z, width=int(3 * S))
        d.rectangle([cx - R * .05, cy - R * 1.5, cx + R * .05, cy - R * 1.02], fill=(230, 185, 50)); d.rectangle([cx - R * .2, cy - R * 1.32, cx + R * .2, cy - R * 1.22], fill=(230, 185, 50))
    elif soort == "farao":
        streep = [(235, 190, 60), (25, 25, 25)]
        for i in range(9):
            a0, a1 = 180 + i * 20, 200 + i * 20
            d.pieslice([cx - R * 1.2, cy - R * 1.2, cx + R * 1.2, cy + R * 1.2], a0, a1, fill=streep[i % 2], outline=Z, width=int(2 * S))
        for s in (-1, 1):
            for k in range(6):
                y = cy + k * R * .19; d.rectangle([cx + s * R * 1.0 - R * .2, y, cx + s * R * 1.0 + R * .2, y + R * .19], fill=streep[k % 2], outline=Z, width=int(2 * S))
        d.ellipse([cx - R * .86, cy - R * .8, cx + R * .86, cy + R * .95], fill=WIT)


def teken(emotie="bang", haar=None, haarkleur=(205, 120, 50), pose="staan", seed=1, zweet=None, extra=(), voorwerp=None, knipper=False):
    r = random.Random(seed); im = Image.new("RGBA", (500 * S, 900 * S)); d = ImageDraw.Draw(im)
    cx, cy, R = 250 * S, 300 * S, 165 * S
    armen, benen = POSES.get(pose, POSES["staan"])
    nek, heup = (cx, cy + R * .95), (cx, 650 * S)
    _lijn(d, [nek, ((nek[0] + heup[0]) / 2 + r.uniform(-3, 3), (nek[1] + heup[1]) / 2), heup], 8, r)           # romp
    for (b1, b2) in benen: _ledemaat(d, heup, b1, b2, 108 * S, 8, r)                                       # 2 benen
    sch = (cx, nek[1] + 45 * S)
    wang = pose == "handen_hoofd"
    if not wang:
        handen = [_ledemaat(d, sch, a1, a2, 92 * S, 7, r) for (a1, a2) in armen]                          # 2 armen
        if "das" in extra:
            p = [(cx - 14 * S, nek[1] + 8 * S), (cx + 14 * S, nek[1] + 8 * S), (cx + 18 * S, nek[1] + 110 * S), (cx, nek[1] + 135 * S), (cx - 18 * S, nek[1] + 110 * S)]
            d.polygon(p, fill=(200, 35, 45)); d.line(p + [p[0]], fill=Z, width=int(3 * S))
        if voorwerp == "geldzak":
            hx, hy = handen[1]
            d.ellipse([hx - 55 * S, hy + 15 * S, hx + 55 * S, hy + 125 * S], fill=(205, 170, 110), outline=Z, width=int(4 * S))
            d.polygon([(hx - 18 * S, hy + 20 * S), (hx + 18 * S, hy + 20 * S), (hx + 25 * S, hy - 5 * S), (hx - 25 * S, hy - 5 * S)], fill=(205, 170, 110), outline=Z)
            d.text((hx, hy + 72 * S), "$", fill=(40, 110, 50), anchor="mm", font=__import__("PIL.ImageFont", fromlist=["x"]).truetype("C:/Windows/Fonts/arialbd.ttf", int(55 * S)))
    if haar == "farao": _haar(d, cx, cy, R, haar, haarkleur, r)
    if haar == "lang":
        p = [(cx - R * 1.12, cy - R * .2), (cx - R * 1.2, cy + R * 1.35), (cx - R * .5, cy + R * 1.2), (cx + R * .5, cy + R * 1.2), (cx + R * 1.2, cy + R * 1.35), (cx + R * 1.12, cy - R * .2)]
        d.polygon(_glad(p), fill=haarkleur); d.line(_glad(p), fill=Z, width=int(4 * S))
    f1, f2 = r.uniform(0, 6), r.uniform(0, 6)
    kop = [(cx + R * (1.02 + .025 * math.sin(3 * a + f1) + .015 * math.sin(5 * a + f2)) * math.cos(a),
            cy + R * (.97 + .025 * math.sin(4 * a + f2)) * math.sin(a)) for a in [2 * math.pi * i / 90 for i in range(91)]]
    d.polygon(kop, fill={"stoom": (255, 150, 135), "walging": (195, 228, 160)}.get(emotie, WIT))
    sch_l = Image.new("L", im.size); ImageDraw.Draw(sch_l).ellipse([cx - R * .55, cy - R * 1.25, cx + R * 1.55, cy + R * 1.05], fill=0)
    m = Image.new("L", im.size); ImageDraw.Draw(m).polygon(kop, fill=255)
    rand = Image.new("L", im.size); ImageDraw.Draw(rand).polygon(kop, fill=60); ImageDraw.Draw(rand).ellipse([cx - R * 1.15, cy - R * 1.2, cx + R * .75, cy + R * .8], fill=0)
    rand = rand.filter(ImageFilter.GaussianBlur(R * .12))
    im.paste((150, 150, 160, 255), (0, 0), Image.fromarray(__import__("numpy").minimum(__import__("numpy").asarray(rand), __import__("numpy").asarray(m))))
    k0 = r.uniform(0, 6.28); kk = [kop[(i + int(k0 * 14)) % 90] for i in range(95)]   # niet-sluitende streek, overlapt een beetje
    _streek(d, kk, 6.5, r, taps=(True, True))
    if haar and haar not in ("farao", "lang"): _haar(d, cx, cy, R, haar, haarkleur, r)
    if haar == "lang": _haar(d, cx, cy, R, "lang_voor", haarkleur, r)
    _gezicht(im, d, cx, cy + R * .1, R, emotie, r)
    if knipper:                                                          # ogen dicht (voor knipperen in bewegende video's)
        oy, ox, g = cy + R * .02, R * .36, R * .2
        for sx in (-1, 1):
            ex = cx + sx * ox
            d.ellipse([ex - g * 1.25, oy - g * 1.05, ex + g * 1.25, oy + g * 1.1], fill=WIT)
            d.arc([ex - g * .9, oy - g * .5, ex + g * .9, oy + g * .5], 20, 160, fill=Z, width=int(5 * S))
    if voorwerp == "zwaard" and not wang:
        hx, hy = handen[1]
        p = [(hx - 9 * S, hy - 25 * S), (hx + 9 * S, hy - 25 * S), (hx + 9 * S, hy - 230 * S), (hx, hy - 255 * S), (hx - 9 * S, hy - 230 * S)]
        d.polygon(p, fill=(215, 220, 230)); d.line(p + [p[0]], fill=Z, width=int(4 * S))
        d.rounded_rectangle([hx - 38 * S, hy - 32 * S, hx + 38 * S, hy - 20 * S], 4 * S, fill=(235, 190, 50), outline=Z, width=int(3 * S))
    if voorwerp == "staf" and not wang:                                  # bisschopsstaf met krul, vóór het hoofd
        hx, hy = handen[1]; GD = (215, 170, 50)
        for kl, bw in ((Z, 22), (GD, 14)):
            d.line([(hx, hy + 150 * S), (hx, hy - 330 * S)], fill=kl, width=int(bw * S))
            d.arc([hx - 12 * S, hy - 450 * S, hx + 110 * S, hy - 320 * S], 150, 450, fill=kl, width=int(bw * S))
        d.ellipse([hx - 16 * S, hy - 16 * S, hx + 16 * S, hy + 16 * S], fill=WIT, outline=Z, width=int(4 * S))
    fy0 = cy + R * .1; oy, ox, g = fy0 - R * .08, R * .36, R * .2
    if "bril" in extra:
        for s_ in (-1, 1): d.ellipse([cx + s_ * ox - g * 1.5, oy - g * 1.4, cx + s_ * ox + g * 1.5, oy + g * 1.4], outline=Z, width=int(5 * S))
        d.line([(cx - ox + g * 1.5, oy), (cx + ox - g * 1.5, oy)], fill=Z, width=int(5 * S))
    if "monocle" in extra:
        d.ellipse([cx + ox - g * 1.5, oy - g * 1.5, cx + ox + g * 1.5, oy + g * 1.5], outline=(200, 160, 40), width=int(5 * S))
        d.line(_glad([(cx + ox + g * 1.3, oy + g), (cx + R * .8, cy + R * .6), (cx + R * .6, cy + R * 1.1)]), fill=(200, 160, 40), width=int(3 * S))
    if "ooglap" in extra:
        d.line([(cx - R * .98, oy - R * .45), (cx + R * .98, oy - R * .05)], fill=Z, width=int(5 * S))
        d.ellipse([cx - ox - g * 1.3, oy - g * 1.2, cx - ox + g * 1.3, oy + g * 1.2], fill=Z)
    if "snor" in extra:
        for s_ in (-1, 1): d.chord([cx + s_ * R * .2 - R * .22, fy0 + R * .12, cx + s_ * R * .2 + R * .22, fy0 + R * .4], 180, 360, fill=(70, 45, 25))
    if "baard" in extra:
        p = [(cx - R * .85, fy0 + R * .1), (cx - R * .6, fy0 + R * .85), (cx - R * .2, fy0 + R * 1.15), (cx + R * .2, fy0 + R * 1.15), (cx + R * .6, fy0 + R * .85), (cx + R * .85, fy0 + R * .1),
             (cx + R * .45, fy0 + R * .6), (cx - R * .45, fy0 + R * .6)]
        d.polygon(_glad(p + [p[0]]), fill=haarkleur); d.line(_glad(p + [p[0]]), fill=Z, width=int(4 * S))
        d.chord([cx - R * .22, fy0 + R * .3, cx + R * .22, fy0 + R * .58], 0, 180, fill=(110, 20, 25))
    if "strik" in extra:
        x, y = cx + R * .7, cy - R * .75
        for s_ in (-1, 1): d.polygon([(x, y), (x + s_ * R * .35, y - R * .2), (x + s_ * R * .35, y + R * .2)], fill=(240, 90, 150), outline=Z)
        d.ellipse([x - R * .08, y - R * .08, x + R * .08, y + R * .08], fill=(240, 90, 150), outline=Z, width=int(3 * S))
    if wang:                                                                                              # handen tegen de wangen
        for z in (-1, 1):
            doel = (cx + z * R * .78, cy + R * .45); e = _ik(sch, doel, 105 * S, z)
            _lijn(d, [sch, e, doel], 7, r)
    import numpy as np, cv2
    a = np.asarray(im); h, w = a.shape[:2]; rs = np.random.RandomState(seed)
    def veld(amp):
        v = cv2.resize(rs.uniform(-1, 1, (12, 8)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); return v * amp
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    a = cv2.remap(a, gx + veld(3.5 * S), gy + veld(3.5 * S), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    return Image.fromarray(a).resize((500, 900), Image.LANCZOS)


if __name__ == "__main__":
    import time
    t = time.time()
    V = [dict(emotie="schreeuw", haar="romein", pose="handen_hoofd"),
         dict(emotie="kaak_valt", haar="farao", pose="staan"),
         dict(emotie="fontein", haar="kroon", pose="staan"),
         dict(emotie="duizelig", haar="ridder", pose="staan"),
         dict(emotie="stoom", haar="hoge_hoed", pose="handen_zij"),
         dict(emotie="walging", haar="rommel", haarkleur=(90, 60, 30), pose="staan"),
         dict(emotie="sterren", haar="lang", haarkleur=(150, 85, 40), pose="juichen"),
         dict(emotie="ongemakkelijk", haar="cowboy", pose="staan")]
    ims = [teken(seed=i, **v) for i, v in enumerate(V)]
    print(f"{len(ims)} poppetjes in {time.time() - t:.2f} s")
    vel = Image.new("RGB", (4 * 420, 2 * 760), WIT)
    for i, p in enumerate(ims):
        p = p.resize((420, 756)); vel.paste(p, ((i % 4) * 420, (i // 4) * 760), p)
    vel.save(sys.argv[1] if len(sys.argv) > 1 else "stokkop.png")
