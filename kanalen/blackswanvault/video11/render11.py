"""BlackSwanVault video 11 (Berkshire na Buffett). Zelfde stijl als video 7. Gebruik: python render8.py [--van s --tot s | --plaat uit.jpg]"""
import json, sys, datetime as DT
import render as R
from render import *   # noqa: F401,F403

Z = R.Z
def ZR(i, f=0.0):
    k = int(i); f += i - k                                 # 20 nov: 49.5 = halverwege zin 49
    return Z[k][0] + f * (Z[k][1] - Z[k][0])
def na(i, T0, t): return T0 + t >= ZR(i) - 0.1           # is zin i al begonnen?
def sinds(i, T0, t): return T0 + t - ZR(i)

def groot(img, t, s, kleur=WIT, y=HH // 2, size=150, sub=None, start=0.0):
    d = ImageDraw.Draw(img, "RGBA"); a = ease((t - start) / 0.35); sc = 1.25 - 0.25 * a
    if s:                                                   # 19 nov: donkere balk achter grote tekst (leesbaar op drukke beelden)
        bw = max(d.textlength(s, font=font(BLACK, size)), d.textlength(sub or "", font=font(REG, 40))) + 120
        y0, y1 = y - size * 0.75, y + (size * 0.75 + 70 if sub else size * 0.7)
        d.rounded_rectangle([W // 2 - bw / 2, y0, W // 2 + bw / 2, y1], 18, fill=(0, 0, 0, int(165 * a)))
    txt(d, (W // 2, y), s, font(BLACK, int(size * sc)), kleur, a, "mm")
    if sub: txt(d, (W // 2, y + size * 0.75), sub, font(REG, 40), GRIJS, ease((t - start - 0.3) / 0.4), "mm")
    return img
def regels(img, t, rr, start=0.0, y=None, size=64, stap=0.5):
    d = ImageDraw.Draw(img, "RGBA"); y = y or HH // 2 - (len(rr) - 1) * size * 0.7
    for k, r in enumerate(rr):
        a = ease((t - start - k * stap) / 0.4)
        txt(d, (W // 2, y + k * size * 1.4 + 20 * (1 - a)), r, font(BOLD if k == 0 else REG, size if k == 0 else size * 0.7), WIT if k == 0 else GRIJS, a, "mm")
    return img

ORANJE = (245, 158, 11)                                    # accentkleur (amber)
_logo = None
def logo_wit(img, a, y=420, breed=900):
    global _logo
    if _logo is None:
        l = Image.open(H / "echt/logo.png").convert("RGBA"); al = l.split()[3]
        w = Image.new("RGBA", l.size, (242, 242, 242, 255)); w.putalpha(al); _logo = w
    l = _logo.resize((breed, int(breed * _logo.height / _logo.width)), Image.LANCZOS)
    m = l.split()[3].point(lambda v: int(v * max(0, min(1, a))))
    img.paste(l, (W // 2 - breed // 2, y - l.height // 2), m)

def fot(naam, cap=None, stamp=None, kleur=DONKER, zoom=(1.0, 1.08), pan=(0.5, 0.5, 0.5, 0.5), donker=0.7, grijs=False, naamkaart=None):
    def f(t, d, T0):
        img = foto(naam, t, d, zoom, pan, grijs=grijs, donker=donker)
        if stamp: stempel(img, t - 0.2, stamp, kleur)
        if naamkaart: lower_third(img, t - 0.2, *naamkaart, kleur=ORANJE)
        elif cap: onder(img, t, cap, 0.3)
        return img
    return f

def portret(naam, donker=0.75):
    """Staande foto: scherp in het midden-links op volle hoogte, wazige versie als achtergrond."""
    def a(t, d):
        if naam not in _portret:
            im = Image.open(H / f"echt/{naam}.jpg").convert("RGB"); _portret[naam] = im
        im = _portret[naam]; z = 1.0 + 0.05 * eio(t / d)
        bg = im.resize((W, int(W * im.height / im.width))).crop((0, 0, W, HH)).filter(ImageFilter.GaussianBlur(30))
        bg = ImageEnhance.Brightness(bg).enhance(0.35)
        h = int(HH * z); fg = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        fg = ImageEnhance.Brightness(fg).enhance(donker); bg.paste(fg, (W // 2 - fg.width // 2, (HH - h) // 2)); credit(bg, naam); return bg
    return a
_portret = {}

def fasen(achter, stappen):
    """Eén achtergrond, tekst wisselt per zin: stappen = [(zin, overlay(img, t_sinds_zin))...]"""
    def f(t, d, T0):
        img = achter(t, d); act = None
        for i, ov in stappen:
            if na(i, T0, t): act = (i, ov)
        if act: act[1](img, sinds(act[0], T0, t) + 0.1)
        return img
    return f
def F(naam, zoom=(1.0, 1.08), donker=0.7, grijs=False, pan=(0.5, 0.5, 0.5, 0.5), blur=0):
    def a(t, d):
        im = foto(naam, t, d, zoom, pan, grijs=grijs, donker=donker)
        return im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
    return a
def ON(s): return lambda img, t: onder(img, t, s, 0.1)
def ST(s, k=ORANJE): return lambda img, t: stempel(img, t, s, k)
def GR(s, sub=None, kleur=WIT, size=140): return lambda img, t: groot(img, t, s, kleur, size=size, sub=sub)
def LT(a_, b_): return lambda img, t: lower_third(img, t, a_, b_, kleur=ORANJE)
def EN(*fs):
    def g(img, t):
        for f_ in fs: f_(img, t)
    return g

def doc(bron_s, titel, regels_, mark=None, achter="nasdaq-a", mark_na=None):
    def f(t, d, T0):
        img = foto(achter, t, d, (1.0, 1.04), donker=0.25).filter(ImageFilter.GaussianBlur(6))
        dr = ImageDraw.Draw(img, "RGBA"); z = 1.0 + 0.03 * eio(t / d)
        x0, y0, x1, y1 = W // 2 - 560 * z, 200 - 10 * z, W // 2 + 560 * z, 880 + 10 * z; a = ease(t / 0.4)
        dr.rectangle([x0, y0 + 30 * (1 - a), x1, y1 + 30 * (1 - a)], fill=(246, 246, 242, int(255 * a)))
        dr.rectangle([x0, y0 + 30 * (1 - a), x1, y0 + 8 + 30 * (1 - a)], fill=ORANJE + (int(255 * a),))
        txt(dr, (x0 + 60, y0 + 50), bron_s.upper(), font(BOLD, 26), (110, 110, 110), a)
        yy = y0 + 110
        import textwrap
        for r in textwrap.wrap(titel, 38):
            txt(dr, (x0 + 60, yy), r, font(BOLD, 50), (20, 20, 20), a); yy += 64
        yy += 40
        for k, r in enumerate(regels_):
            if k == mark and (mark_na is None or na(mark_na, T0, t)):
                t0 = 0.8 if mark_na is None else sinds(mark_na, T0, t) + 0.3
                p = ease((t0 - 0.0) / 0.7) if mark_na is not None else ease((t - 0.8) / 0.7)
                w = dr.textlength(r, font=font(REG, 38))
                dr.rectangle([x0 + 50, yy - 6, x0 + 70 + w * p, yy + 50], fill=(255, 226, 60, int(220 * a)))
            txt(dr, (x0 + 60, yy), r, font(BOLD if k == mark else REG, 38), (30, 30, 30), a); yy += 76
        return img
    return f

# ---------- grafieken ----------
def balken(items, titel, sub, bron_s, fmt, tijden, hl=None, kleur=ORANJE, schaal=None, extra=None):
    """items = [(label, waarde)], tijden = per balk de zin waarop hij verschijnt."""
    def f(t, d, T0):
        img = raster(leeg()); dr = ImageDraw.Draw(img, "RGBA")
        txt(dr, (200, 110), titel, font(BOLD, 50), a=ease(t / 0.4)); txt(dr, (200, 175), sub, font(REG, 30), GRIJS, ease(t / 0.4))
        n = len(items); X0, X1, Y0, Yt = 260, 1680, 900, 330; bw = (X1 - X0) / n * 0.62; mx = schaal or max(v for _, v in items)
        for i, (lab, v) in enumerate(items):
            p = ease(sinds(tijden[i], T0, t) / 0.8) if na(tijden[i], T0, t) else 0
            x = X0 + (X1 - X0) * (i + 0.19) / n; h = (Y0 - Yt) * v / mx * p
            k = kleur if hl is None or i == hl else (95, 97, 104)
            if p > 0:
                dr.rectangle([x, Y0 - max(h, 6), x + bw, Y0], fill=k + (255,))   # 20 nov: negatieve waarde = dun streepje
                txt(dr, (x + bw / 2, Y0 - max(h, 6) - 14), fmt(v * p), font(BOLD, 40), WIT, min(1, p * 2), "ms")
                txt(dr, (x + bw / 2, Y0 + 24), lab, font(REG, 30), GRIJS, min(1, p * 2), "ma")
        if extra: extra(img, t, T0)
        bron(img, bron_s); return img
    return f


def lijst(achter, titel, items):                           # items = [(zin, tekst)]
    def f(t, d, T0):
        img = foto(achter, t, d, (1.0, 1.06), donker=0.28).filter(ImageFilter.GaussianBlur(3)); dr = ImageDraw.Draw(img, "RGBA")
        txt(dr, (240, 210), titel, font(BLACK, 76), WIT, ease(t / 0.4))
        for k, (z, s) in enumerate(items):
            if not na(z, T0, t): continue
            a = ease(sinds(z, T0, t) / 0.45); y = 360 + k * 120
            dr.rectangle([240, y + 4, 254, y + 66], fill=ORANJE + (int(255 * a),))
            txt(dr, (290 + 30 * (1 - a), y), s, font(BOLD, 52), WIT, a)
        return img
    return f

def slot_fade(naam, cap):
    def f(t, d, T0):
        img = foto(naam, t, d, (1.0, 1.1), grijs=True, donker=0.5); onder(img, t, cap, 0.3)
        if t > d - 1.8: img = Image.blend(img, Image.new("RGB", (W, HH)), min(1, (t - (d - 1.8)) / 1.8))
        return img
    return f

def logo_kaart(achter, kop=None, sub=None, stamp=None):
    def f(t, d, T0):
        img = foto(achter, t, d, (1.0, 1.06), donker=0.22).filter(ImageFilter.GaussianBlur(5)); a = ease(t / 0.5)
        logo_wit(img, a, 400 if kop else 520, 760); dr = ImageDraw.Draw(img, "RGBA")
        if kop: txt(dr, (W // 2, 590), kop, font(BLACK, 96), ORANJE, ease((t - 0.35) / 0.4), "mm")
        if sub: txt(dr, (W // 2, 685), sub, font(REG, 42), GRIJS, ease((t - 0.6) / 0.4), "mm")
        if stamp: stempel(img, t - 0.2, stamp, ORANJE)
        return img
    return f



# ---------- koersen (Yahoo, data/*.json) ----------
import datetime as _D
def reeks(naam):
    k = json.load(open(H / f"data/{naam}.json"))["chart"]["result"][0]
    return [(_D.datetime.fromtimestamp(a, _D.UTC).date(), v) for a, v in zip(k["timestamp"], k["indicators"]["quote"][0]["close"]) if v]
_REEKS = {}
def koersgrafiek(naam, van, tot, titel, sub, bron_s, markers=(), labels=(), teken=0.75, kleur=ROOD, eind_label=True, eenheid="", log=False):
    """labels = [(datum, x, y, tekst, kleur)]: verschijnt pas als de lijn bij die datum is (vaste regel eigenaar 20 nov)."""
    assert all(isinstance(l[0], str) for l in labels), "koerslabel moet een datum zijn, geen zinnummer"
    if naam not in _REEKS: _REEKS[naam] = reeks(naam)
    def f(t, d, T0):
        R.KOERS[:] = _REEKS[naam]
        img, _ = lijn(t, d, van, tot, titel, sub, markers=markers, kleur=kleur, teken=teken, eind_label=eind_label, eenheid=eenheid, log=log)
        dr = ImageDraw.Draw(img, "RGBA"); pts = R.koers(van, tot)
        n = max(2, int(len(pts) * eio(t / (d * teken))))
        for z, x, y, s, k in labels:
            i = next((q for q, (dd, _) in enumerate(pts) if str(dd) >= z), len(pts) - 1)
            if n > i: txt(dr, (x, y), s, font(BLACK, 120), k, ease((n - i) / 6), "rm")
        bron(img, bron_s); return img
    return f
YB = "Source: Yahoo Finance, daily closing prices"

# ---------- video 11: Berkshire na Buffett (zinnummers = script.txt, zie bronnen.md) ----------
def KAP(nr, titel):                                     # hoofdstuktitel linksboven (geen apart scherm: geen stilstand)
    def g(img, t):
        d = ImageDraw.Draw(img, "RGBA"); a = ease(t / 0.5) * (1 - ease((t - 3.2) / 0.6))
        if a <= 0: return
        d.rectangle([90, 150, 104, 250], fill=ORANJE + (int(255 * a),))
        txt(d, (130, 150), f"CHAPTER {nr}", font(BOLD, 34), ORANJE, a)
        txt(d, (130, 190), titel.upper(), font(BLACK, 60), WIT, a)
    return g
def LAAG(s_, sub=None, kleur=WIT, size=110): return lambda img, t: groot(img, t, s_, kleur, y=860, size=size, sub=sub)
BN = lambda v: f"${v:,.0f}B"
YB = "Source: Yahoo Finance, daily closing prices"
SHOTS = [
 # --- opening ---
 (0.0, fasen(portret("premiere", 0.6), [(0, GR("$350 BILLION+", "in cash. Who decides now?", ORANJE, 160))])),
 (ZR(1) - 0.15, fasen(F("geld", (1.0, 1.1), 0.5, pan=(0.4, 0.5, 0.6, 0.5)), [(1, ON("Berkshire Hathaway's cash pile")), (2, GR("60 YEARS", "Buffett decided", WIT, 160))])),
 (ZR(3) - 0.15, fasen(portret("abel"), [(3, LT("GREG ABEL", "CEO, Berkshire Hathaway")), (4, ON("What does Berkshire become without Buffett?"))])),
 (ZR(5) - 0.15, lijst("meeting2025", "Three questions", [(5, "What will he do with the cash?"), (6, "Where does Buffett's fortune go?"), (7, "Will Berkshire change?")])),
 (ZR(8) - 0.15, fasen(F("omaha", (1.08, 1.0), 0.5), [(8, ON("What Abel controls, and 3 signs to watch"))])),
 # --- h1 ---
 (ZR(9) - 0.15, fasen(F("omaha2", (1.0, 1.1), 0.5), [(9, KAP(1, "What happened")), (10, ON("Berkshire: Buffett died peacefully, Tuesday Dec. 1")), (11, GR("96", "years old", WIT, 220))])),
 (ZR(12) - 0.15, fasen(F("omaha4", (1.0, 1.1), 0.6), [(12, LT("OMAHA, NEBRASKA", "Berkshire's home town"))])),
 (ZR(13) - 0.15, fasen(F("kiewit", (1.0, 1.1), 0.6, pan=(0.5, 0.6, 0.5, 0.4)), [(13, ON("Kiewit Plaza: Berkshire's small head office")), (14, GR("~$1.2 TRILLION", "Berkshire's market value", ORANJE, 150))])),
 (ZR(15) - 0.15, fasen(F("nyse", (1.0, 1.1), 0.5, grijs=True), [(15, ON("Many expected a crash")), (16, GR("IT DID NOT", None, WIT, 170)), (17, GR("-0.9%", "class B, after hours on the day of the news", ROOD, 180))])),
 (ZR(18) - 0.15, koersgrafiek("brkb", "2026-11-02", "2026-12-04", "BERKSHIRE (CLASS B)", "Daily close in US dollars, Nov. 2 to Dec. 4, 2026", YB,
                              markers=[("2026-12-01", "Buffett dies")], labels=[("2026-12-04", 1700, 330, "$581.95", GROEN)], teken=0.85, kleur=GROEN, eind_label=False)),
 (ZR(19) - 0.15, fasen(F("meeting2025", (1.0, 1.1), 0.5), [(19, GR("WHY SO CALM?", None, ORANJE, 150)), (20, ON("Buffett had already handed over the job"))])),
 (ZR(21) - 0.15, fasen(F("omaha4", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(21, GR("JAN. 1, 2026", "Greg Abel becomes CEO", WIT, 150)), (22, GR("11 MONTHS", "to watch him", ORANJE, 170))])),
 # --- h2 ---
 (ZR(23) - 0.15, fasen(F("looms", (1.0, 1.12), 0.6, grijs=True), [(23, KAP(2, "The dumbest stock")), (24, ON("Early 1960s: a struggling textile company in New England"))])),
 (ZR(25) - 0.15, fasen(F("mill", (1.0, 1.1), 0.55), [(25, ON("Losing the fight against cheaper rivals (illustration: an old New Bedford mill)"))])),
 (ZR(26) - 0.15, fasen(F("certificaat", (1.0, 1.12), 0.55), [(26, EN(GR("UNDER $8", "per share", ORANJE, 190), ST("ILLUSTRATION: AN OLD STOCK CERTIFICATE", DONKER))), (27, GR("1965", "Buffett takes control", WIT, 200)), (28, ON('Later: "the dumbest stock I ever bought"'))])),
 (ZR(29) - 0.15, fasen(F("geico", (1.0, 1.1), 0.55), [(29, ON("He turned it into something else")), (30, LT("INSURANCE", "premiums come in long before claims are paid"))])),
 (ZR(31) - 0.15, fasen(F("bnsf", (1.0, 1.12), 0.55), [(31, ON("Whole businesses, and big pieces of famous ones")), (32, LT("RAILROADS", "BNSF"))])),
 (ZR(32) + 1.0, fasen(F("sees", (1.0, 1.1), 0.55), [(32, LT("CANDY", "See's Candies"))])),
 (ZR(32) + 2.2, fasen(F("nfm", (1.0, 1.1), 0.55), [(32, LT("FURNITURE", "Nebraska Furniture Mart"))])),
 (ZR(33) - 0.15, fasen(F("nyse2", (1.0, 1.1), 0.5), [(33, ON("Two kinds of shares: class A was never split")), (34, GR("~$870,000", "one class A share", ORANJE, 170)), (35, ON("That is what Greg Abel now runs"))])),
 # --- h3 ---
 (ZR(36) - 0.15, fasen(portret("abel"), [(36, KAP(3, "Who is Greg Abel?")), (37, LAAG("64 YEARS OLD", None, WIT, 120))])),
 (ZR(38) - 0.15, fasen(F("edmonton", (1.0, 1.1), 0.6), [(38, LT("EDMONTON, CANADA", "where Abel grew up")), (39, ON("He started as an accountant"))])),
 (ZR(40) - 0.15, fasen(F("omaha3", (1.08, 1.0), 0.55, pan=(0.6, 0.5, 0.4, 0.5)), [(40, LT("BERKSHIRE HATHAWAY ENERGY", "power plants and power lines")), (41, ON("Buffett picked him as successor years ago"))])),
 (ZR(42) - 0.15, koersgrafiek("brkb", "2025-12-31", "2026-12-04", "BERKSHIRE (CLASS B) IN 2026", "Daily close in US dollars, Dec. 31, 2025 to Dec. 4, 2026", YB,
                              markers=[("2026-01-02", "Abel CEO")], labels=[("2026-12-04", 1700, 800, "+15.8%", GROEN)], teken=0.85, kleur=GROEN, eind_label=False)),
 (ZR(43) + 2.5, balken([("Berkshire B", 15.8), ("S&P 500", 6.6)], "2026 SO FAR", "Change from Dec. 31, 2025 to Dec. 4, 2026, percent", YB,
                       lambda v: f"+{v:.1f}%", [43.6, 44], hl=0, kleur=GROEN, schaal=18)),
 (ZR(45) - 0.15, fasen(portret("kuvisit", 0.7), [(45, ON("One difference nobody can change")), (46, ON("60 years of trust in one man"))])),
 (ZR(47) - 0.15, fasen(F("omaha2", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(47, ON("Now they have to trust another one"))])),
 # --- h4 ---
 (ZR(48) - 0.15, fasen(F("geld2", (1.0, 1.1), 0.5), [(48, KAP(4, "The cash pile")), (49, GR("$350 BILLION+", "cash and short-term investments, Sept. 30", ORANJE, 150))])),
 (ZR(50) - 0.15, fasen(F("treasury", (1.0, 1.1), 0.55), [(50, LT("US TREASURY BILLS", "where most of it sits")), (51, ON("More than the whole market value of most S&P 500 companies"))])),
 (ZR(52) - 0.15, lijst("treasury2", "Abel's three choices", [(53, "Buy a giant company"), (54, "Buy back Berkshire's own shares"), (56, "Pay a dividend")])),
 (ZR(57) - 0.15, fasen(F("oval", (1.0, 1.08), 0.55), [(57, ON("Buffett: waiting for the right moment")), (58, ON("For years: prices too high"))])),
 (ZR(59) - 0.15, fasen(F("treasury2", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(59, GR("THE PILE GREW", None, ORANJE, 150)), (60, ON("So far: no giant deal from Abel either"))])),
 # --- h5 ---
 (ZR(61) - 0.15, fasen(F("huis", (1.0, 1.1), 0.6), [(61, KAP(5, "Buffett's fortune")), (61.4, ON("Buffett's house in Omaha")), (62, GR("~$156 BILLION", "his Berkshire stock", ORANJE, 150))])),
 (ZR(63) - 0.15, fasen(F("westomaha", (1.0, 1.1), 0.5, pan=(0.5, 0.4, 0.5, 0.6)), [(63, GR("GIVEN AWAY", "almost all of it", WIT, 160)), (64, ON("July letter: to four family foundations")), (65, GR("BY END OF 2034", None, ORANJE, 150))])),
 (ZR(66) - 0.15, fasen(F("omaha5", (1.0, 1.1), 0.55), [(66, ON("Foundations run by Susan, Howard and Peter")), (67, ON("They steer the money, they don't keep it"))])),
 (ZR(68) - 0.15, fasen(F("geld2", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(68, ON("He started giving before he died")), (69, GR("~$5.5 BILLION", "in shares, mid-November", ORANJE, 150))])),
 (ZR(70) - 0.15, fasen(F("nyse2", (1.08, 1.0), 0.45, pan=(0.6, 0.5, 0.4, 0.5)), [(70, GR("VOTING POWER", None, WIT, 150)), (71, ON("Slowly spreads out as shares are given away"))])),
 # --- h6 ---
 (ZR(72) - 0.15, fasen(F("certificaat", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(72, KAP(6, "The dividend question")), (73, GR("10 CENTS", "the dividend of 1967", ORANJE, 180)), (74, GR("NEVER AGAIN", None, ROOD, 160))])),
 (ZR(75) - 0.15, fasen(F("selectusa", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(75, ON("His reason was simple")), (76, ON("He could do more with each dollar than shareholders"))])),
 (ZR(77) - 0.15, doc("24/7 Wall St. · Dec. 5, 2026", "Analyst sees an opening for Berkshire to pay dividends",
                     ["Buffett's voting bloc is being given away", "Less of a barrier for investors", "to ask for cash dividends", "Nothing announced by Berkshire"], mark=2, achter="geico", mark_na=78)),
 # --- h7 ---
 (ZR(80) - 0.15, fasen(F("applepark", (1.0, 1.1), 0.55), [(80, KAP(7, "The famous stocks")), (81, ON("Abel's first shareholder letter: four names")), (82, LT("APPLE", "holding"))])),
 (ZR(82) + 0.9, fasen(F("coke", (1.0, 1.1), 0.55), [(82, LT("AMERICAN EXPRESS · COCA-COLA · MOODY'S", "holdings"))])),
 (ZR(83) - 0.15, fasen(F("nyse", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5), grijs=True), [(83, LAAG("FOR DECADES", "little trading, Abel said", WIT, 120)), (84, ON("For now: Buffett's portfolio"))])),
 # --- h8 ---
 (ZR(85) - 0.15, lijst("westomaha", "What to watch", [(85.2, "1. Annual report, end of February"), (85.45, "2. A big deal"), (85.7, "3. A dividend")])),
 (ZR(87) - 0.15, fasen(F("kiewit", (1.08, 1.0), 0.5, pan=(0.5, 0.4, 0.5, 0.6)), [(87, ON("Buybacks? How much cash is still waiting?"))])),
 (ZR(89) - 0.15, fasen(F("bnsf", (1.08, 1.0), 0.5, pan=(0.6, 0.5, 0.4, 0.5)), [(89, ON("Spending the cash: the clearest sign of who he is"))])),
 (ZR(91) - 0.15, fasen(F("omaha3", (1.0, 1.08), 0.5, grijs=True), [(91, GR("END OF AN ERA?", "if Berkshire ever pays a dividend again", WIT, 140))])),
 (ZR(92) - 0.15, fasen(F("geld", (1.0, 1.1), 0.45, pan=(0.5, 0.4, 0.5, 0.6)), [(92, GR("NOT FINANCIAL ADVICE", None, WIT, 110)), (94, GR("TRUST ABEL, OR SELL?", "$350 billion. Your call.", ORANJE, 130))])),
 (Z[-1][1] + 0.4, slot_fade("omaha", "Trust Abel with $350 billion, or sell before his first big move?")),
]
SHOTS.sort(key=lambda x: x[0])

def shot_op(t):
    k = max(i for i, (s0, _) in enumerate(SHOTS) if s0 <= t) if t >= SHOTS[0][0] else 0
    s0, fn = SHOTS[k]; e = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else R.EIND
    return (lambda tt, dd: fn(tt, dd, s0)), t - s0, e - s0, k

def main():
    van = float(sys.argv[sys.argv.index("--van") + 1]) if "--van" in sys.argv else 0.0
    tot = float(sys.argv[sys.argv.index("--tot") + 1]) if "--tot" in sys.argv else R.EIND
    if "--plaat" in sys.argv:                              # controleplaat: één frame per shot (midden)
        uit = sys.argv[sys.argv.index("--plaat") + 1]; ims = []
        for k, (s0, fn) in enumerate(SHOTS):
            e = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else R.EIND; tm = s0 + (e - s0) * 0.8
            ims.append(fn(tm - s0, max(e - s0, 0.5), s0).resize((480, 270)))
        cols = 6; rows = (len(ims) + cols - 1) // cols; pl = Image.new("RGB", (cols * 480, rows * 270))
        for k, im in enumerate(ims): pl.paste(im, ((k % cols) * 480, (k // cols) * 270))
        pl.save(uit, quality=82); print("plaat", uit, len(ims)); return
    uit = R.H / (f"v-{van:.0f}-{tot:.0f}.mp4" if "--van" in sys.argv else "video.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(uit)], stdin=subprocess.PIPE)
    vorige, wissel, oud = None, -99, None
    for i in range(int(van * FPS), int(tot * FPS)):
        t = i / FPS; fn, tt, dd, k = shot_op(t)
        img = fn(tt, max(dd, 0.5))
        z = 1.0 + 0.03 * eio(tt / max(dd, 0.5))          # 19 nov: altijd rustige beweging, ook op grafieken (geen stilstand)
        cw, ch = W / z, HH / z; img = img.resize((W, HH), Image.BICUBIC, box=((W - cw) / 2, (HH - ch) / 2, (W + cw) / 2, (HH + ch) / 2))
        if k != vorige and vorige is not None: wissel = i
        if 0 <= i - wissel < 18 and oud is not None: img = Image.blend(oud, img, eio((i - wissel + 1) / 19))   # 20 nov: rustiger overgang (eigenaar: niet te snel, te druk)
        else: oud = img
        vorige = k; p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait(); print("KLAAR", uit.name)

if __name__ == "__main__":
    main()
