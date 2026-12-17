"""Bewegende code-tekeningen (Ink-stijl) voor shorts, 1080x1920 (eigenaar 17 dec 2026: "ja doe maar" na de lijst bewegingen).
Poppetjes knipperen, ademen, lopen, wisselen van houding met een klein 'plopje'; sneeuw valt, wolken drijven, vlag wappert;
tekst en lijnen tekenen zich; camera zoomt rustig of schokt bij een klap. Wordt gebruikt door een anim.py in de map
(stilbeeld_short.py met "anim": true in short.json)."""
import functools, json, math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import inkcode
inkcode.W, inkcode.H = 1080, 1920
from inkcode import Scene, kathedraal, huisje, kasteel, boom, steen  # noqa: F401  (voor anim.py)
from stokkop import teken

W, H = 1080, 1920
Z, ROOD, WIT = (35, 35, 35), (215, 45, 45), (255, 255, 255)
HAND = "C:/Windows/Fonts/segoeprb.ttf"
KNIP = {"blij", "neutraal", "sluw", "vastberaden", "verbaasd", "verdrietig", "ongemakkelijk", "bang", "woedend"}


@functools.lru_cache(maxsize=None)
def F(n): return ImageFont.truetype(HAND, n)


DIA = False   # diashow (eigenaar 17 dec 2026: "laat zien en dan praat je erover"): alles meteen af, geen knipperen


def ease(u):
    if DIA and u >= 0: return 1.0
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)


class Woorden:
    def __init__(self, map_):
        self.wo = json.load(open(Path(map_) / "woorden.json", encoding="utf-8"))

    def __call__(self, zin, stuk):
        for w in self.wo:
            if w[0] == zin and w[1].strip(".,?!").lower().startswith(stuk.lower()): return w[2]
        raise SystemExit(f"woord {stuk!r} niet in zin {zin}")


def achtergrond(lucht, seed, tekenaar):
    s = Scene(lucht, seed); tekenaar(s)
    return s.im.resize((W, H), Image.LANCZOS)


@functools.lru_cache(maxsize=400)
def _pop(hoogte, spiegel, knipper, kw):
    p = teken(knipper=knipper, **dict(kw))
    if spiegel: p = p.transpose(Image.FLIP_LEFT_RIGHT)
    return p.resize((round(p.width * hoogte / p.height), hoogte), Image.LANCZOS)


def plop(t, tw, duur=.2, sterk=.18):
    """schaal voor een 'plopje' als iets verschijnt of van houding wisselt op tijd tw"""
    return 1 + sterk * (1 - ease((t - tw) / duur)) if 0 <= t - tw < duur else 1.0


def pop(img, x, voet, hoogte, t, schaal=1.0, spiegel=False, fase=0.0, adem=True, schaduw=True, **kw):
    kw.setdefault("seed", 3)
    dicht = not DIA and (t + fase * 1.7) % 3.4 < .13 and kw.get("emotie", "bang") in KNIP and not kw.get("knipper")
    p = _pop(hoogte, spiegel, dicht, tuple(sorted(kw.items())))
    if adem: schaal *= 1 + .012 * math.sin(t * 2 * math.pi / 2.8 + fase)
    if schaal != 1: p = p.resize((max(1, round(p.width * schaal)), max(1, round(p.height * schaal))), Image.BILINEAR)
    if schaduw:
        sw = hoogte * .2; ImageDraw.Draw(img, "RGBA").ellipse([x - sw, voet - sw * .14, x + sw, voet + sw * .14], fill=(0, 0, 0, 30))
    img.paste(p, (round(x - p.width / 2), round(voet - p.height + p.height * .045)), p)


def loop_stap(t):
    """loopcyclus: (pose, spiegel)"""
    return [("rennen", False), ("staan", False), ("rennen", True), ("staan", False)][int(t / .15) % 4]


_SN = [(random.Random(i).uniform(0, W), random.Random(i + 99).uniform(0, H), random.Random(i + 7).uniform(40, 110),
        random.Random(i + 3).uniform(2.5, 6), random.Random(i + 5).uniform(0, 6)) for i in range(140)]


def sneeuw(img, t, tot=H):
    d = ImageDraw.Draw(img, "RGBA")
    for x0, y0, v, g, f in _SN:
        y = (y0 + v * t) % tot; x = (x0 + 14 * math.sin(t * .8 + f)) % W
        d.ellipse([x - g, y - g, x + g, y + g], fill=(255, 255, 255, 225))


@functools.lru_cache(maxsize=4)
def _wolk(b):
    s = 2; im = Image.new("RGBA", (int(220 * b * s), int(120 * b * s))); d = ImageDraw.Draw(im)
    for dx, dy, rr in ((110, 70, 40), (65, 82, 30), (155, 82, 32), (128, 50, 28)):
        d.ellipse([(dx - rr) * b * s, (dy - rr) * b * s, (dx + rr) * b * s, (dy + rr) * b * s], fill=(250, 250, 252))
    return im.resize((int(220 * b), int(120 * b)), Image.LANCZOS)


def wolken(img, t, lijst):
    for x, y, b, v in lijst:
        w = _wolk(b); xx = (x + v * t) % (W + w.width) - w.width
        img.paste(w, (round(xx), round(y)), w)


@functools.lru_cache(maxsize=64)
def tekst_sprite(tekst, grootte, kleur=Z):
    f = F(grootte); bb = f.getbbox(tekst)
    im = Image.new("RGBA", (bb[2] + 12, bb[3] + 12)); ImageDraw.Draw(im).text((6, 6), tekst, font=f, fill=kleur)
    return im


def schrijf(img, tekst, x, y, t, tw, grootte=60, kleur=Z, duur=.45):
    """tekst verschijnt van links naar rechts alsof hij geschreven wordt; (x,y) = midden"""
    if t < tw: return
    sp = tekst_sprite(tekst, grootte, kleur); u = ease((t - tw) / duur)
    if u <= 0: return
    deel = sp.crop((0, 0, max(1, int(sp.width * u)), sp.height))
    img.paste(deel, (round(x - sp.width / 2), round(y - sp.height / 2)), deel)


def lijn(img, a, b, t, tw, duur=.3, breed=5, kleur=Z):
    """lijn die zich tekent van a naar b"""
    if t < tw: return
    u = ease((t - tw) / duur); e = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    d = ImageDraw.Draw(img, "RGBA"); d.line([a, e], fill=kleur, width=breed)
    for p in (a, e): d.ellipse([p[0] - breed / 2, p[1] - breed / 2, p[0] + breed / 2, p[1] + breed / 2], fill=kleur)


def pijl(img, a, b, t, tw, duur=.3):
    lijn(img, a, b, t, tw, duur, 4)
    if t >= tw + duur:
        ang = math.atan2(b[1] - a[1], b[0] - a[0]); d = ImageDraw.Draw(img)
        for s in (2.6, -2.6):
            d.line([b, (b[0] + 26 * math.cos(ang + s), b[1] + 26 * math.sin(ang + s))], fill=Z, width=4)


def kruis(img, t, tw):
    lijn(img, (110, 520), (970, 1450), t, tw, .22, 20, ROOD)
    lijn(img, (970, 520), (110, 1450), t, tw + .3, .22, 20, ROOD)


def vlag(img, x, y, t, b=1.0):
    pts = [(x, y)]
    for k in range(1, 9):
        pts.append((x + k * 8 * b, y + 15 * b - 15 * b * k / 8 + 5 * b * math.sin(t * 7 - k * .8)))
    pts += [(x + k * 8 * b, y + 15 * b + 15 * b * k / 8 + 5 * b * math.sin(t * 7 - k * .8)) for k in range(8, 0, -1)] + [(x, y + 30 * b)]
    ImageDraw.Draw(img).polygon(pts, fill=(200, 60, 60), outline=Z)


def stoom(img, x, y, t):
    d = ImageDraw.Draw(img, "RGBA")
    for k in range(6):
        u = (t * .9 + k / 6) % 1; sx = -1 if k % 2 else 1
        cx, cy, r = x + sx * (110 + 70 * u), y - 150 * u, 16 + 30 * u
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, int(230 * (1 - u))), outline=(60, 60, 60, int(160 * (1 - u))), width=3)


def camera(img, z=1.0, fx=W / 2, fy=H / 2, schok=0.0, t=0.0):
    if z == 1 and not schok: return img
    cw, ch = W / z, H / z
    x0 = min(max(fx - cw / 2, 0), W - cw) + schok * 14 * math.sin(t * 90); y0 = min(max(fy - ch / 2, 0), H - ch) + schok * 10 * math.cos(t * 77)
    return img.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((W, H), Image.BILINEAR)
