"""Simpele 'van afstand'-scènes helemaal met code getekend (proef 17 dec 2026, eigenaar: "zie je hoe simpel en op afstand
de video is gemaakt ... kun je dat getekend met code maken"). Lichte vlakke kleuren, dunne handgetekende lijnen, veel ruimte,
klein poppetje (tools/stokkop.py) dat iets doet. Geen videokaart nodig.

  python tools/inkcode.py <uitmap>     -> proefbeelden 1600x900
"""
import math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
import stokkop
from stokkop import teken, _streek

S = stokkop.S; W, H = 1600, 900
Z = (35, 35, 35)


class Scene:
    def __init__(self, lucht=(214, 230, 240), seed=1):
        self.im = Image.new("RGBA", (W * S, H * S), lucht + (255,)); self.d = ImageDraw.Draw(self.im); self.r = random.Random(seed)

    def P(self, pts): return [(x * S, y * S) for x, y in pts]

    def lijn(self, pts, w=2.2, dicht=False):
        pts = pts + ([pts[0]] if dicht else []); dicht_pts = [pts[0]]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):                       # recht tussen de hoeken: geen bolle lijnen
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 6))
            dicht_pts += [(x0 + (x1 - x0) * k / n + self.r.uniform(-.6, .6), y0 + (y1 - y0) * k / n + self.r.uniform(-.6, .6)) for k in range(1, n + 1)]
        _streek(self.d, self.P(dicht_pts), w, self.r, taps=(not dicht, not dicht), kleur=Z)

    def vorm(self, pts, kleur, w=2.2):
        self.d.polygon(self.P(pts), fill=kleur); self.lijn(pts, w, dicht=True)

    def rechthoek(self, x0, y0, x1, y1, kleur, w=2.2):
        self.vorm([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], kleur, w)

    def grond(self, y, kleur, golf=6):
        pts = [(x, y + golf * math.sin(x / 140 + self.r.random())) for x in range(0, W + 41, 40)]
        self.d.polygon(self.P(pts + [(W, H), (0, H)]), fill=kleur); self.lijn(pts, 2)

    def graspol(self, x, y, k=(120, 160, 90)):
        for dx in (-6, 0, 6): self.lijn([(x, y), (x + dx * 1.6, y - 14 - abs(dx))], 1.4)

    def sneeuw(self, n=70, y1=H):
        for _ in range(n):
            x, y = self.r.uniform(0, W), self.r.uniform(0, y1); g = self.r.uniform(2, 4.5)
            self.d.ellipse([(x - g) * S, (y - g) * S, (x + g) * S, (y + g) * S], fill=(255, 255, 255, 230))

    def wolk(self, x, y, b=1.0):
        for dx, dy, rr in ((0, 0, 34), (-38, 10, 24), (38, 10, 26), (16, -16, 22)):
            self.d.ellipse([(x + dx * b - rr * b) * S, (y + dy * b - rr * b) * S, (x + dx * b + rr * b) * S, (y + dy * b + rr * b) * S], fill=(250, 250, 252))

    def pop(self, x, voet, hoogte, **kw):
        sw = hoogte * .2; laag = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        ImageDraw.Draw(laag).ellipse([(x - sw) * S, (voet - sw * .14) * S, (x + sw) * S, (voet + sw * .14) * S], fill=(0, 0, 0, 30)); self.im.alpha_composite(laag)
        p = teken(seed=int(x), **kw); p = p.resize((round(p.width * hoogte / p.height * S), round(hoogte * S)), Image.LANCZOS)
        self.im.alpha_composite(p, (round(x * S - p.width / 2), round(voet * S - p.height + hoogte * .045 * S)))

    def kruis(self):
        for a, b in (((70, 60), (W - 70, H - 60)), ((W - 70, 60), (70, H - 60))): self.d.line(self.P([a, b]), fill=(215, 40, 40), width=9 * S)

    def bewaar(self, pad): self.im.resize((W, H), Image.LANCZOS).convert("RGB").save(pad)


def kathedraal(s, x, y, b=1.0):
    """simpele kathedraal: schip, toren, spitse ramen; (x,y) = midden onderkant"""
    k, dk = (222, 214, 200), (200, 190, 175)
    s.rechthoek(x - 170 * b, y - 170 * b, x + 120 * b, y, k)
    s.vorm([(x - 185 * b, y - 170 * b), (x - 25 * b, y - 260 * b), (x + 135 * b, y - 170 * b)], dk)
    s.rechthoek(x + 120 * b, y - 330 * b, x + 210 * b, y, k)
    s.vorm([(x + 110 * b, y - 330 * b), (x + 165 * b, y - 430 * b), (x + 220 * b, y - 330 * b)], dk)
    s.vorm([(x - 40 * b, y), (x - 40 * b, y - 70 * b), (x - 20 * b, y - 95 * b), (x, y - 70 * b), (x, y)], (140, 95, 60))
    for rx in (x - 130 * b, x - 90 * b, x + 40 * b, x + 80 * b):
        s.vorm([(rx, y - 70 * b), (rx, y - 120 * b), (rx + 12 * b, y - 138 * b), (rx + 24 * b, y - 120 * b), (rx + 24 * b, y - 70 * b)], (150, 185, 215), 1.6)
    s.vorm([(x + 150 * b, y - 210 * b), (x + 150 * b, y - 260 * b), (x + 165 * b, y - 280 * b), (x + 180 * b, y - 260 * b), (x + 180 * b, y - 210 * b)], (150, 185, 215), 1.6)
    s.lijn([(x + 165 * b, y - 430 * b), (x + 165 * b, y - 470 * b)], 2); s.lijn([(x + 150 * b, y - 455 * b), (x + 180 * b, y - 455 * b)], 2)


def huisje(s, x, y, b=1.0, kleur=(236, 222, 196)):
    s.rechthoek(x - 70 * b, y - 110 * b, x + 70 * b, y, kleur)
    s.vorm([(x - 85 * b, y - 110 * b), (x, y - 180 * b), (x + 85 * b, y - 110 * b)], (170, 110, 80))
    s.vorm([(x - 85 * b, y - 110 * b), (x, y - 180 * b), (x + 85 * b, y - 110 * b), (x + 70 * b, y - 100 * b), (x, y - 160 * b), (x - 70 * b, y - 100 * b)], (250, 250, 252), 1.4)
    s.rechthoek(x - 20 * b, y - 62 * b, x + 20 * b, y, (140, 95, 60))
    s.rechthoek(x + 32 * b, y - 85 * b, x + 58 * b, y - 58 * b, (250, 215, 120), 1.6)


def kaart_tijdlijn(pad):
    s = Scene((250, 248, 243)); f = ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", 64 * S); fk = ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", 40 * S)
    s.d.text((W / 2 * S, 170 * S), "BISHOP FOR 3 WEEKS", font=f, fill=Z, anchor="mm")
    s.lijn([(220, 470), (1380, 470)], 2.6); s.lijn([(1360, 455), (1385, 470), (1360, 485)], 2.6)
    for i in range(23):
        x = 260 + i * 48; aan = i in (0, 22)
        g = 13 if aan else 8; s.d.ellipse([(x - g) * S, (470 - g) * S, (x + g) * S, (470 + g) * S], fill=(215, 45, 45) if aan else (255, 255, 255), outline=Z, width=2 * S)
    s.d.text((260 * S, 545 * S), "DEC 6", font=fk, fill=Z, anchor="mm"); s.d.text((1316 * S, 545 * S), "DEC 28", font=fk, fill=Z, anchor="mm")
    s.pop(260, 425, 230, emotie="blij", haar="mijter", pose="staan")                     # klein poppetje boven de start
    s.lijn([(230, 720), (1370, 712)], 2.2)
    s.bewaar(pad)


def proef(uit):
    uit = Path(uit); uit.mkdir(parents=True, exist_ok=True)
    # 1 kathedraal in de sneeuw, jongen loopt erheen (wijd)
    s = Scene((206, 222, 236), 1); s.wolk(260, 140); s.wolk(1150, 110, .8); s.grond(640, (248, 249, 252))
    kathedraal(s, 1050, 660, 1.05); s.sneeuw(); s.pop(470, 790, 360, emotie="blij", haar="mijter", pose="rennen"); s.bewaar(uit / "1-kathedraal.png")
    # 2 tijdlijnkaart
    kaart_tijdlijn(uit / "2-kaart.png")
    # 3 in de kerk: jongen op de preekstoel, twee priesters op een bank
    s = Scene((236, 230, 218), 3); s.grond(610, (205, 195, 180), 0)
    for x in (230, 800, 1370): s.vorm([(x - 45, 610), (x - 45, 250), (x, 190), (x + 45, 250), (x + 45, 610)], (170, 200, 222), 1.8)
    s.rechthoek(330, 430, 560, 700, (160, 110, 70)); s.rechthoek(310, 415, 580, 445, (140, 95, 60))
    s.pop(445, 470, 330, emotie="vastberaden", haar="mijter", pose="wijzen")
    s.rechthoek(870, 690, 1330, 720, (160, 110, 70)); s.rechthoek(890, 720, 910, 790, (140, 95, 60)); s.rechthoek(1290, 720, 1310, 790, (140, 95, 60))
    s.pop(1010, 800, 330, emotie="ongemakkelijk", pose="handen_zij"); s.pop(1200, 800, 330, emotie="sluw", pose="staan")
    s.rechthoek(870, 690, 1330, 712, (160, 110, 70))
    s.bewaar(uit / "3-preek.png")
    # 4 dorpsstraat: jongen klopt aan met een geldzak
    s = Scene((206, 222, 236), 4); s.wolk(1300, 130); s.grond(650, (248, 249, 252))
    huisje(s, 300, 680, 1.1); huisje(s, 760, 670, 1.5, (240, 226, 200)); huisje(s, 1250, 690, 1.0, (232, 218, 190))
    s.sneeuw(); s.pop(930, 830, 360, emotie="lachen", haar="mijter", pose="staan", voorwerp="geldzak"); s.bewaar(uit / "4-aankloppen.png")
    # 5 'not a joke': zelfde jongen als grapje, rood doorgestreept
    s = Scene((240, 236, 228), 5); s.grond(640, (225, 215, 200), 3)
    s.pop(800, 800, 420, emotie="lachen", haar="mijter", pose="juichen"); s.kruis(); s.bewaar(uit / "5-geen-grap.png")


def steen(s, x, y, b=1.0, k=(200, 198, 192)):
    s.vorm([(x - 22 * b, y), (x - 16 * b, y - 14 * b), (x + 4 * b, y - 18 * b), (x + 20 * b, y - 8 * b), (x + 24 * b, y)], k, 1.6)


def boom(s, x, y, b=1.0, sneeuw=True):
    s.rechthoek(x - 8 * b, y - 60 * b, x + 8 * b, y, (140, 100, 70), 1.6)
    for i, (w, h) in enumerate(((70, 70), (55, 60), (38, 50))):
        yy = y - 50 * b - i * 42 * b
        s.vorm([(x - w * b, yy), (x, yy - h * b - 20 * b), (x + w * b, yy)], (120, 160, 120), 1.6)
        if sneeuw: s.vorm([(x - w * .45 * b, yy - h * .55 * b), (x, yy - h * b - 20 * b), (x + w * .45 * b, yy - h * .55 * b)], (250, 250, 252), 1.2)


def kasteel(s, x, y, b=1.0, vlag=True):
    k = (214, 208, 196)
    s.rechthoek(x - 200 * b, y - 170 * b, x + 200 * b, y, k)
    for tx in (-200, 200):
        s.rechthoek(x + (tx - 45) * b, y - 260 * b, x + (tx + 45) * b, y, k)
        for i in range(3): s.rechthoek(x + (tx - 45 + i * 34) * b, y - 285 * b, x + (tx - 25 + i * 34) * b, y - 260 * b, k, 1.4)
    for i in range(7): s.rechthoek(x + (-155 + i * 48) * b, y - 192 * b, x + (-130 + i * 48) * b, y - 170 * b, k, 1.4)
    s.vorm([(x - 45 * b, y), (x - 45 * b, y - 80 * b), (x, y - 120 * b), (x + 45 * b, y - 80 * b), (x + 45 * b, y)], (120, 85, 55))
    s.lijn([(x + 200 * b, y - 285 * b), (x + 200 * b, y - 360 * b)], 2)
    if vlag: s.vorm([(x + 200 * b, y - 360 * b), (x + 260 * b, y - 345 * b), (x + 200 * b, y - 330 * b)], (200, 60, 60), 1.4)


def proef2(uit):
    uit = Path(uit); uit.mkdir(parents=True, exist_ok=True)
    F = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", n * S)
    # 6 de keuze: koorjongens wijzen naar één jongen
    s = Scene((236, 230, 218), 6); s.grond(620, (205, 195, 180), 0)
    for x in (300, 1300): s.vorm([(x - 45, 620), (x - 45, 260), (x, 200), (x + 45, 260), (x + 45, 620)], (170, 200, 222), 1.8)
    s.pop(520, 800, 300, emotie="lachen", haar="rommel", haarkleur=(110, 70, 35), pose="wijzen")
    s.pop(1100, 800, 300, emotie="sluw", haar="stekel", haarkleur=(225, 185, 70), pose="wijzen")
    s.pop(810, 800, 300, emotie="ongemakkelijk", haar="krul", pose="staan", zweet=True)
    s.d.text((810 * S, 395 * S), "?!", font=F(60), fill=(215, 45, 45), anchor="mm"); s.bewaar(uit / "06-de-keuze.png")
    # 7 voorwerp-kaart: de mijter met labels
    s = Scene((250, 248, 243), 7)
    s.vorm([(640, 640), (640, 380), (800, 240), (960, 380), (960, 640)], (250, 250, 250), 2.6)
    s.rechthoek(640, 600, 960, 645, (225, 185, 70), 2.4); s.rechthoek(785, 330, 815, 520, (225, 185, 70), 1.8); s.rechthoek(730, 395, 870, 425, (225, 185, 70), 1.8)
    s.lijn([(990, 380), (1130, 330)], 1.8); s.d.text((1250 * S, 320 * S), "real bishop's hat", font=F(38), fill=Z, anchor="mm")
    s.lijn([(610, 620), (470, 680)], 1.8); s.d.text((360 * S, 700 * S), "kid size", font=F(38), fill=Z, anchor="mm")
    s.lijn([(560, 780), (1040, 774)], 2.2); s.bewaar(uit / "07-mijter.png")
    # 8 Henry VIII in zijn kasteel, wijd
    s = Scene((200, 214, 230), 8); s.wolk(300, 130); s.wolk(1250, 170, .9); s.grond(660, (176, 200, 150))
    kasteel(s, 800, 670, 1.15); boom(s, 180, 700, 1.1, False); boom(s, 1430, 690, .9, False)
    for x in (420, 610, 1050, 1230): s.graspol(x, 760)
    steen(s, 1300, 800); s.pop(800, 830, 330, emotie="stoom", haar="kroon", haarkleur=(200, 105, 40), extra=("baard",), pose="wijzen")
    s.bewaar(uit / "08-henry.png")
    # 9 het verbod: Henry met grote rol papier
    s = Scene((250, 248, 243), 9)
    s.pop(470, 800, 470, emotie="stoom", haar="kroon", haarkleur=(200, 105, 40), extra=("baard",), pose="wijzen")
    s.rechthoek(820, 200, 1320, 700, (246, 236, 210), 2.4); s.rechthoek(800, 180, 1340, 215, (230, 215, 185), 2); s.rechthoek(800, 685, 1340, 720, (230, 215, 185), 2)
    s.d.text((1070 * S, 300 * S), "BANNED", font=F(78), fill=(200, 40, 40), anchor="mm")
    s.d.text((1070 * S, 420 * S), "no boy bishops", font=F(40), fill=Z, anchor="mm"); s.d.text((1070 * S, 485 * S), "– Henry VIII, 1541", font=F(34), fill=Z, anchor="mm")
    s.bewaar(uit / "09-verbod.png")
    # 10 jongen kijkt teleurgesteld naar de lege kerk, wijd en eenzaam
    s = Scene((200, 210, 222), 10); s.grond(640, (248, 249, 252)); kathedraal(s, 1000, 660, 1.1); boom(s, 230, 690, 1.2); boom(s, 1450, 680, .9)
    s.sneeuw(110); s.pop(520, 800, 300, emotie="verdrietig", haar="mijter", pose="staan"); s.bewaar(uit / "10-alleen.png")
    # 11 kaart: Engeland met een stip (cijfer-kaart zoals 430 MILLION YEARS)
    s = Scene((250, 248, 243), 11)
    s.d.text((800 * S, 200 * S), "OVER 200 YEARS", font=F(72), fill=Z, anchor="mm")
    for i in range(10):
        x = 380 + i * 95; s.pop(x + .1 * i, 640, 230, emotie=("blij", "lachen", "sluw", "verbaasd")[i % 4], haar="mijter", pose="staan")
    s.lijn([(330, 680), (1270, 674)], 2.2); s.bewaar(uit / "11-200-jaar.png")
    # 12 pas na Henry: in sommige kerken weer terug (vandaag), jongen juicht in groen landschap
    s = Scene((206, 226, 240), 12); s.wolk(400, 120); s.wolk(1200, 150, .8); s.grond(620, (176, 205, 150))
    kathedraal(s, 1100, 640, .9); boom(s, 160, 690, 1.1, False)
    for x in (300, 480, 690, 1380, 1500): s.graspol(x, 740)
    steen(s, 820, 790, 1.2); steen(s, 400, 820, .8)
    s.pop(600, 820, 330, emotie="lachen", haar="mijter", pose="juichen"); s.d.text((600 * S, 380 * S), "TODAY", font=F(54), fill=Z, anchor="mm")
    s.bewaar(uit / "12-vandaag.png")


if __name__ == "__main__":
    import time
    t = time.time(); u = sys.argv[1] if len(sys.argv) > 1 else "inkcode-proef"; proef(u); proef2(u); print(f"12 beelden in {time.time() - t:.1f} s")
