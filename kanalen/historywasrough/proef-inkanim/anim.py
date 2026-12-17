"""Proef bewegende Ink-stijl short (17 dec 2026): de jongensbisschop. Alles met code getekend (tools/inkanim.py)."""
import functools, sys
from pathlib import Path
from PIL import Image, ImageDraw
H_ = Path(__file__).parent; sys.path.insert(0, str(H_.parents[2] / "tools"))
from inkanim import (W, H, Z, ROOD, achtergrond, kathedraal, huisje, kasteel, boom, steen, pop, plop, loop_stap, sneeuw, wolken,
                     schrijf, lijn, pijl, kruis, vlag, stoom, camera, ease, Woorden, tekst_sprite)

w = Woorden(H_)
VOET = 1440
LUCHT, PAPIER, KERK = (206, 222, 236), (250, 248, 243), (236, 230, 218)
WOLK = [(80, 330, 1.2, 14), (640, 470, 1.0, 10), (900, 250, .8, 18)]
JONGEN = dict(haar="mijter", seed=11)


def _buiten(s):
    s.grond(1180, (248, 249, 252)); kathedraal(s, 690, 1200, 1.15); boom(s, 120, 1240, 1.3); boom(s, 1000, 1220, .9)


def _binnen(ramen=(150, 540, 930)):
    def f(s):
        s.grond(1250, (205, 195, 180), 0)
        for x in ramen: s.vorm([(x - 55, 1250), (x - 55, 640), (x, 560), (x + 55, 640), (x + 55, 1250)], (170, 200, 222), 1.8)
    return f


def _preek(s):
    _binnen((540, 930))(s); s.rechthoek(150, 980, 430, 1330, (160, 110, 70)); s.rechthoek(125, 960, 455, 1000, (140, 95, 60))


def _bank(s):
    _binnen((150, 930))(s)


def _dorp(s):
    s.grond(1200, (248, 249, 252)); huisje(s, 190, 1225, 1.1); huisje(s, 560, 1215, 1.55, (240, 226, 200)); huisje(s, 920, 1235, 1.0, (232, 218, 190))


def _kasteel(s):
    s.grond(1200, (176, 200, 150)); kasteel(s, 540, 1210, 1.1, vlag=False); boom(s, 90, 1250, 1.2, False); boom(s, 1000, 1240, 1.0, False)
    for x in (230, 400, 700, 860): s.graspol(x, 1330)
    steen(s, 880, 1400, 1.3); steen(s, 160, 1430)


def _leeg(s): s.grond(1250, (225, 215, 200), 3)


BG = {"buiten": (LUCHT, 1, _buiten), "geengrap": ((240, 236, 228), 2, _leeg), "keuze": (KERK, 3, _binnen()), "preek": (KERK, 5, _preek),
      "bank": (KERK, 6, _bank), "dorp": (LUCHT, 7, _dorp), "henry": ((200, 214, 230), 9, _kasteel), "slot": ((200, 210, 222), 11, _buiten)}


@functools.lru_cache(maxsize=None)
def bg(naam):
    if naam in BG: return achtergrond(*BG[naam]).convert("RGB")
    return Image.new("RGB", (W, H), PAPIER)


def beeld(i, naam, t, t0, t1):
    img = bg(naam).copy(); u = (t - t0) / max(.1, t1 - t0)

    if naam == "buiten":                                              # loopt naar de kerk, juicht bij "bishop"
        wolken(img, t, WOLK); tb = w(1, "bishop")
        if t < 2.9:
            x = -150 + 530 * ease((t - .2) / 2.7); ps, sp = loop_stap(t) if .2 < t < 2.85 else ("staan", False)
            pop(img, x, VOET, 520, t, emotie="blij", pose=ps, spiegel=sp, adem=False, **JONGEN)
        elif t < tb: pop(img, 380, VOET, 520, t, emotie="blij", pose="staan", **JONGEN)
        else: pop(img, 380, VOET, 520, t, plop(t, tb), emotie="lachen", pose="juichen", **JONGEN)
        sneeuw(img, t); return camera(img, 1 + .05 * u)

    if naam == "geengrap":                                            # "Not as a joke": rood kruis
        pop(img, 540, VOET, 640, t, emotie="lachen", pose="juichen", **JONGEN); kruis(img, t, w(2, "Not")); return img

    if naam == "keuze":                                               # koorjongens wijzen één jongen aan
        tk, te = w(3, "picked"), w(3, "one")
        wijs = t >= tk
        pop(img, 220, VOET, 440, t, plop(t, tk), emotie="lachen", haar="rommel", haarkleur=(110, 70, 35), pose="wijzen" if wijs else "staan", seed=21)
        pop(img, 860, VOET, 440, t, plop(t, tk), spiegel=True, fase=1, emotie="sluw", haar="stekel", haarkleur=(225, 185, 70), pose="wijzen" if wijs else "staan", seed=22)
        pop(img, 540, VOET, 440, t, plop(t, te), fase=2, emotie="ongemakkelijk" if t >= te else "neutraal", haar="krul", pose="staan", seed=23)
        if t >= te:
            sp = tekst_sprite("?!", 110, ROOD); s = plop(t, te, .25, .5); sp = sp.resize((round(sp.width * s), round(sp.height * s)))
            img.paste(sp, (540 - sp.width // 2, 900 - sp.height // 2), sp)
        return img

    if naam == "spullen":                                             # robes, hoge hoed, staf met labels
        th, ts, tr = w(4, "tall"), w(4, "staff"), w(4, "robes")
        kw = dict(emotie="blij" if t < ts else "sluw", pose="staf" if t >= ts else "staan", seed=11)
        if t >= th: kw["haar"] = "mijter"
        if t >= ts: kw["voorwerp"] = "staf"
        pop(img, 480, 1400, 720, t, plop(t, th) * plop(t, ts), **kw)
        schrijf(img, "robes", 175, 1150, t, tr); pijl(img, (250, 1150), (450, 1150), t, tr + .2)
        schrijf(img, "tall hat", 830, 600, t, th); pijl(img, (760, 640), (590, 730), t, th + .2)
        schrijf(img, "staff", 880, 1240, t, ts); pijl(img, (830, 1200), (680, 1080), t, ts + .2)
        img = camera(img, 1 + .03 * u); return img

    if naam == "preek":                                               # preekt vanaf de preekstoel
        tp = w(5, "sermon")
        pop(img, 290, 1000, 470, t, plop(t, tp), emotie="vastberaden" if t >= tp else "blij", pose="wijzen" if t >= tp else "staan", **JONGEN)
        ImageDraw.Draw(img).rectangle([150, 980, 430, 1330], fill=(160, 110, 70), outline=Z, width=3)   # preekstoel vóór de benen
        ImageDraw.Draw(img).rectangle([125, 960, 455, 1000], fill=(140, 95, 60), outline=Z, width=3)
        if t >= tp:
            for k, y in enumerate((700, 745, 790)): lijn(img, (470, y), (560 + 25 * (k % 2), y - 20 + 20 * k), t, tp + .1 * k, .15, 5)
        return camera(img, 1 + .04 * u, 300, 900)

    if naam == "bank":                                                # echte priesters op de jongensbank
        tz = w(6, "sit")
        for x, emo, ext, f in ((330, "stoom", ("bril",), 0), (730, "verdrietig", ("snor",), 1.3)):
            emo = emo if t >= tz else "verbaasd"
            if emo == "verdrietig": emo = "fontein"
            pop(img, x, 1450, 560, t, plop(t, tz), fase=f, schaduw=False, emotie=emo, extra=ext, pose="handen_zij", seed=30 + int(f * 10))
            if t >= tz and x == 330: stoom(img, x, 1080, t)
        d = ImageDraw.Draw(img); d.rectangle([120, 1310, 960, 1600], fill=(160, 110, 70), outline=Z, width=4)   # kerkbank vóór de benen: ze zitten
        d.rectangle([100, 1285, 980, 1320], fill=(140, 95, 60), outline=Z, width=4)
        for x in (330, 730): d.rectangle([x - 150, 1370, x + 150, 1540], outline=(120, 80, 50), width=4)
        return img

    if naam == "dorp":                                                # van huis naar huis, geldzak bij "money"
        tc, tm = w(7, "collecting"), w(7, "money")
        sneeuw(img, t)
        if t < tc:
            x = 60 + 620 * ease((t - t0) / (tc - t0)); ps, sp = loop_stap(t)
            pop(img, x, VOET, 460, t, emotie="blij", pose=ps, spiegel=sp, adem=False, **JONGEN)
        else:
            kw = dict(emotie="lachen", voorwerp="geldzak") if t >= tm else dict(emotie="blij")
            pop(img, 680, VOET, 460, t, plop(t, tm), pose="staan", **kw, **JONGEN)
        return img

    if naam == "tijdlijn":                                            # tijdlijn tekent zich, jongen loopt mee
        te = w(8, "28"); schrijf(img, "BISHOP FOR 3 WEEKS", 540, 560, t, t0 + .05, 74, duur=.6)
        lijn(img, (90, 1180), (1000, 1180), t, t0 + .2, .4, 5)
        v = ease((t - t0 - .4) / max(.3, te - t0 - .3)); d = ImageDraw.Draw(img); n = 23
        for k in range(n):
            if k / (n - 1) <= v + 1e-6:
                x = 120 + k * 38.6; g = 15 if k in (0, n - 1) else 9
                d.ellipse([x - g, 1180 - g, x + g, 1180 + g], fill=ROOD if k in (0, n - 1) else (255, 255, 255), outline=Z, width=3)
        bx = 120 + v * 22 * 38.6; ps, sp = loop_stap(t) if 0 < v < 1 else ("juichen" if v >= 1 else "staan", False)
        pop(img, bx, 1140, 330, t, emotie="lachen" if v >= 1 else "blij", pose=ps, spiegel=sp, adem=v >= 1, **JONGEN)
        schrijf(img, "DEC 6", 125, 1260, t, t0 + .3, 46); schrijf(img, "DEC 28", 960, 1260, t, te, 46)
        return img

    if naam == "henry":                                               # Henry VIII voor zijn kasteel
        wolken(img, t, WOLK); vlag(img, 782, 815, t, 1.4)
        pop(img, 540, VOET, 600, t, emotie="stoom", haar="kroon", haarkleur=(200, 105, 40), extra=("baard",), pose="handen_zij", seed=40)
        stoom(img, 540, 1000, t); return camera(img, 1 + .06 * u, 540, 1100)

    if naam == "verbod":                                              # BANNED klapt erin
        d = ImageDraw.Draw(img)
        d.rectangle([200, 470, 880, 1010], fill=(246, 236, 210), outline=Z, width=4)
        for y in (445, 990): d.rectangle([175, y, 905, y + 40], fill=(230, 215, 185), outline=Z, width=4)
        sp = tekst_sprite("BANNED", 130, ROOD); s = plop(t, t0, .22, 1.2); sp = sp.resize((round(sp.width * s), round(sp.height * s)))
        img.paste(sp, (540 - sp.width // 2, 620 - sp.height // 2), sp)
        schrijf(img, "no boy bishops", 540, 800, t, t0 + .35, 58); schrijf(img, "- Henry VIII, 1541", 540, 900, t, t0 + .7, 46)
        pop(img, 540, VOET, 420, t, emotie="stoom", haar="kroon", haarkleur=(200, 105, 40), extra=("baard",), pose="wijzen", seed=40)
        stoom(img, 540, 1110, t)
        sch = max(0, 1 - (t - t0) / .3); return camera(img, 1.06, schok=sch, t=t)

    if naam == "slot":                                                # afsluitende vraag, langzaam inzoomen
        wolken(img, t, WOLK)
        pop(img, 400, VOET, 680, t, emotie="sluw", pose="handen_zij", **JONGEN); sneeuw(img, t)
        return camera(img, 1 + .1 * ease(u), 400, 1050)
    raise SystemExit(f"onbekende scène {naam}")
