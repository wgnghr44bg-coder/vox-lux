"""Strakke cartoonfiguren (14 dec 2026, eigenaar: voorbeeld met dikke zwarte lijnen, groot wit hoofd, kleding als
gekleurde romp, lange dunne benen; "zoiets als dit"). Eigen ontwerp in die stijl voor Money Is Sneaky.
Zelfde armhoeken/maten als poppetje() in geschiedenis/proef-volga2/anim.py (controle.hand() klopt), maar het hoofd is
HOOFD x zo groot; gezicht() in de video moet dan ook met HOOFD rekenen.
kl: dict(tuniek=shirt, broek=, haar=, pet=(r,g,b) optioneel, das=(r,g,b) optioneel)."""
import math
from PIL import Image, ImageDraw, ImageFilter

ZWART = (24, 22, 24)
HOOFD = 1.3          # hoofdstraal = 0.16 * s * HOOFD


def poppetje(img, x, y, s, t, r=None, kl=None, hoofddeksel=None, baard=None, loop=0.0, armL=(100, 95), armR=(80, 85),
             kijk=1, adem=True, **_):
    kl = kl or {}
    SS = 2; bw, bh = int(s * 1.3), int(s * 1.35)
    lay = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    ox, oy = bw / 2, bh - s * 0.08
    P = lambda px, py: ((ox + px) * SS, (oy + py) * SS)
    lw = max(4, int(s * 0.026)) * SS
    ad = math.sin(t * 2.2) * s * 0.006 if adem else 0
    heup = -s * 0.40; schouder = -s * 0.68 + ad; hr = s * 0.16; hy = schouder - hr * 1.05; HR = hr * HOOFD
    shirt = kl.get("tuniek", (60, 110, 200)); broek = kl.get("broek", ZWART)
    rond = lambda cx, cy, rr, **k: d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), **k)
    # benen: lange dunne zwarte lijnen + voetjes
    for k in (1, -1):
        a = math.sin(loop * 2 * math.pi) * 22 * k
        vx = math.sin(math.radians(a)) * s * 0.40; vy = math.cos(math.radians(a)) * s * 0.40
        lift = max(0, math.sin(loop * 2 * math.pi + (0 if k == 1 else math.pi))) * s * 0.03 if loop else 0
        h0, v = P(k * s * 0.05, heup + s * .05), P(k * s * 0.05 + vx, heup + vy - lift)
        d.line([h0, v], fill=ZWART, width=lw)                 # benen altijd zwart (zoals het voorbeeld)
        d.line([v, (v[0] + kijk * s * 0.06 * SS, v[1])], fill=ZWART, width=lw)
        rond(v[0] + kijk * s * .06 * SS, v[1], lw / 2, fill=ZWART)
    # romp: afgeronde 'boon' in shirtkleur, dikke zwarte rand
    rx0, rx1 = -s * 0.13, s * 0.13; ry0, ry1 = schouder - s * 0.02, heup + s * 0.10
    d.rounded_rectangle((*P(rx0, ry0), *P(rx1, ry1)), radius=int(s * 0.07 * SS), fill=shirt, outline=ZWART, width=lw)
    if kl.get("das"):                                       # stropdas
        dx, dy = P(0, schouder + s * .02)
        w = s * .028 * SS; L = s * .17 * SS
        d.polygon([(dx - w, dy), (dx + w, dy), (dx + w * .8, dy + L), (dx, dy + L + w * 1.2), (dx - w * .8, dy + L)], fill=kl["das"], outline=ZWART)
    if kl.get("kraag", True):                               # V-kraagje
        cx, cy = P(0, schouder - s * .01)
        d.line([(cx - s * .06 * SS, cy), (cx, cy + s * .06 * SS), (cx + s * .06 * SS, cy)], fill=ZWART, width=max(2, lw // 2))
    # armen: dikke zwarte lijnen met rond handje
    for zij, (a1, a2) in (("L", armL), ("R", armR)):
        sx = s * 0.09 * (-1 if zij == "L" else 1)
        e = (sx + math.cos(math.radians(a1)) * s * 0.17, schouder + s * 0.02 + math.sin(math.radians(a1)) * s * 0.17)
        h = (e[0] + math.cos(math.radians(a2)) * s * 0.16, e[1] + math.sin(math.radians(a2)) * s * 0.16)
        d.line([P(sx, schouder + s * 0.03), P(*e), P(*h)], fill=ZWART, width=lw, joint="curve")
        rond(*P(*h), lw * .75, fill=ZWART)
    # hoofd: groot, wit, dikke rand
    hc = P(0, hy)
    haar = kl.get("haar")
    if haar:                                                 # haar achter/boven, iets naar achteren
        bx = -kijk * HR * .14 * SS
        d.chord((hc[0] - HR * 1.06 * SS + bx, hc[1] - HR * 1.12 * SS, hc[0] + HR * 1.06 * SS + bx, hc[1] + HR * .5 * SS), 180, 360, fill=haar, outline=ZWART, width=lw)
    rond(*hc, HR * SS, fill=(255, 255, 255), outline=ZWART, width=lw)
    if haar:                                                 # pony/haarlok over de bovenkant
        bx = -kijk * HR * .14 * SS
        d.chord((hc[0] - HR * 1.0 * SS + bx, hc[1] - HR * 1.06 * SS, hc[0] + HR * 1.0 * SS + bx, hc[1] - HR * .1 * SS), 190, 350, fill=haar)
        d.arc((hc[0] - HR * 1.0 * SS + bx, hc[1] - HR * 1.06 * SS, hc[0] + HR * 1.0 * SS + bx, hc[1] - HR * .1 * SS), 190, 350, fill=ZWART, width=lw)
    if kl.get("pet"):                                        # pet met klep naar de kijkrichting
        pk = kl["pet"]
        d.chord((hc[0] - HR * 1.02 * SS, hc[1] - HR * 1.18 * SS, hc[0] + HR * 1.02 * SS, hc[1] - HR * .02 * SS), 180, 360, fill=pk, outline=ZWART, width=lw)
        kx = hc[0] + kijk * HR * .55 * SS
        d.ellipse((kx - HR * .7 * SS, hc[1] - HR * .72 * SS, kx + HR * .7 * SS, hc[1] - HR * .38 * SS), fill=pk, outline=ZWART, width=lw)
        rond(hc[0], hc[1] - HR * 1.18 * SS, lw * .7, fill=pk, outline=ZWART, width=max(2, lw // 2))
    # ogen: kleine zwarte boontjes (wenkbrauwen en mond tekent gezicht() van de video)
    knip = (t % 3.7) < 0.12
    for k in (-1, 1):
        ex, ey = P(kijk * HR * 0.3 + k * HR * 0.3, hy - HR * 0.02)
        if knip: d.line([(ex - HR * .1 * SS, ey), (ex + HR * .1 * SS, ey)], fill=ZWART, width=lw // 2)
        else: d.ellipse([ex - HR * .08 * SS, ey - HR * .1 * SS, ex + HR * .08 * SS, ey + HR * .1 * SS], fill=ZWART)
    lay = lay.resize((bw, bh), Image.LANCZOS)
    sch = Image.new("RGBA", (int(s * 0.5), int(s * 0.08)), (0, 0, 0, 0))
    ImageDraw.Draw(sch).ellipse((0, 0, sch.width, sch.height), fill=(30, 20, 20, 60))
    img.alpha_composite(sch.filter(ImageFilter.GaussianBlur(4)), (int(x - sch.width / 2), int(y - sch.height / 2)))
    img.alpha_composite(lay, (int(x - ox), int(y - oy)))
