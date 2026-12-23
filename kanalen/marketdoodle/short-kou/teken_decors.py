"""23 dec: ComfyUI liep vast (CUDA out of memory, 'sticky error'), dus het dak en de woonkamer zelf getekend in de vlakke 2D-stijl
(egale vlakken, donkere lijnen) van de andere decors. python teken_decors.py -> afbeeldingen/dak.png + kamer.png (1080x1920)"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H = Path(__file__).parent / "afbeeldingen"; W, HH = 1080, 1920; INK = (40, 45, 70); SS = 2

def verloop(boven, onder, w=W, h=HH):
    a = np.linspace(0, 1, h)[:, None, None]; b = np.array(boven)[None, None, :]; o = np.array(onder)[None, None, :]
    return Image.fromarray(np.repeat((b * (1 - a) + o * a).astype(np.uint8), w, axis=1))

def dak():
    im = verloop((70, 150, 170), (250, 170, 150)).resize((W * SS, HH * SS)); d = ImageDraw.Draw(im)
    def P(*xy): return [v * SS for v in xy]
    lw = 6 * SS
    d.ellipse(P(620, 560, 860, 800), fill=(255, 215, 160))                                                  # zon laag
    d.rectangle(P(0, 700, W, 1920), fill=(250, 180, 155))
    for k, (x, w_, h_, kl) in enumerate(((40, 200, 150, (120, 110, 160)), (230, 180, 120, (140, 120, 170)), (420, 220, 170, (110, 100, 150)),
                                        (650, 190, 130, (135, 115, 165)), (850, 230, 160, (115, 105, 155)))):
        y = 980; d.rectangle(P(x, y - h_, x + w_, y), fill=kl, outline=INK, width=lw)                      # huisjes in de verte
        d.polygon(P(x - 20, y - h_, x + w_ / 2, y - h_ - 90, x + w_ + 20, y - h_), fill=(245, 248, 255), outline=INK)
        d.line(P(x - 20, y - h_, x + w_ / 2, y - h_ - 90, x + w_ + 20, y - h_), fill=INK, width=lw)
        for q in range(2):
            wx = x + 35 + q * (w_ - 100); d.rectangle(P(wx, y - h_ + 40, wx + 40, y - h_ + 85), fill=(255, 220, 120), outline=INK, width=4 * SS)
    d.rectangle(P(0, 980, W, 1060), fill=(240, 244, 255))
    # het dak waar we op staan: schuin vlak met dakpannen, dikke sneeuwlaag
    d.polygon(P(0, 1180, W, 1100, W, 1920, 0, 1920), fill=(150, 70, 60))
    for r in range(8):
        y0 = 1240 + r * 95
        for q in range(-1, 12):
            x0 = q * 110 + (55 if r % 2 else 0); d.arc(P(x0, y0 - 40, x0 + 110, y0 + 40), 0, 180, fill=(110, 50, 45), width=5 * SS)
    d.polygon(P(0, 1150, W, 1070, W, 1420, 700, 1450, 300, 1440, 0, 1460), fill=(248, 250, 255))
    d.line(P(0, 1150, W, 1070), fill=INK, width=lw)
    for x in range(30, W, 90): d.ellipse(P(x - 30, 1430 + (x % 3) * 8, x + 40, 1475 + (x % 3) * 8), fill=(248, 250, 255))
    d.line(P(0, 1460, 300, 1440, 700, 1450, W, 1420), fill=(190, 205, 235), width=4 * SS)
    # schoorsteen rechts
    d.rectangle(P(800, 760, 960, 1120), fill=(185, 70, 55), outline=INK, width=lw)
    for r in range(9):
        y = 760 + r * 40; d.line(P(800, y, 960, y), fill=(130, 45, 40), width=3 * SS)
        for q in range(4):
            x = 800 + q * 53 + (26 if r % 2 else 0)
            if 800 < x < 960: d.line(P(x, y, x, y + 40), fill=(130, 45, 40), width=3 * SS)
    d.rectangle(P(785, 730, 975, 775), fill=(160, 60, 50), outline=INK, width=lw)
    d.ellipse(P(780, 700, 980, 760), fill=(248, 250, 255), outline=INK, width=4 * SS)
    d.ellipse(P(760, 1085, 1000, 1150), fill=(248, 250, 255))                                                 # sneeuwhoop om de voet
    for k in range(18):                                                                                       # sneeuwvlokjes
        x, y = (k * 197) % W, 120 + (k * 331) % 900; d.ellipse(P(x - 6, y - 6, x + 6, y + 6), fill=(255, 255, 255))
    im.resize((W, HH), Image.LANCZOS).save(H / "dak.png")

def kamer():
    im = verloop((235, 135, 70), (200, 95, 55)).resize((W * SS, HH * SS)); d = ImageDraw.Draw(im)
    def P(*xy): return [v * SS for v in xy]
    lw = 6 * SS
    for x in range(0, W, 120): d.line(P(x, 0, x, 1160), fill=(222, 122, 62), width=10 * SS)                  # behangstrepen
    d.rectangle(P(0, 1160, W, HH), fill=(170, 110, 65)); d.line(P(0, 1160, W, 1160), fill=INK, width=lw)
    for k in range(1, 12):
        y = 1160 + k * 70 + k * k * 1.5; d.line(P(0, y, W, y), fill=(140, 88, 50), width=3 * SS)
    d.rectangle(P(0, 1130, W, 1165), fill=(120, 70, 40), outline=INK, width=4 * SS)                          # plint
    # grote stenen haard in het midden
    d.rectangle(P(250, 560, 830, 1165), fill=(150, 145, 150), outline=INK, width=lw)
    rng = np.random.default_rng(4)
    for r in range(13):
        y = 570 + r * 46
        x = 250 + (0 if r % 2 else 40)
        while x < 830:
            w_ = rng.integers(70, 120); x1 = min(830, x + w_)
            kl = tuple(int(v) for v in rng.integers(125, 175, 3))
            if x1 - x < 20: break
            d.rounded_rectangle(P(x + 3, y + 3, x1 - 3, y + 43), 10 * SS, fill=kl, outline=(90, 88, 95), width=3 * SS); x = x1
    d.rectangle(P(380, 820, 700, 1165), fill=(40, 30, 35), outline=INK, width=lw)                            # stookruimte
    d.ellipse(P(400, 1100, 680, 1180), fill=(90, 55, 40))
    d.rectangle(P(200, 770, 880, 820), fill=(120, 70, 40), outline=INK, width=lw)                            # schoorsteenmantel
    for k, x in enumerate((270, 420, 660, 790)):                                                             # kerstsokken
        kl = (210, 40, 50) if k % 2 == 0 else (60, 140, 80)
        d.line(P(x, 820, x, 840), fill=INK, width=3 * SS)
        d.polygon(P(x - 22, 840, x + 22, 840, x + 22, 920, x + 50, 935, x + 45, 965, x - 10, 960, x - 22, 930), fill=kl, outline=INK)
        d.rectangle(P(x - 26, 832, x + 26, 858), fill=(250, 250, 250), outline=INK, width=3 * SS)
    # leunstoel links + kleed
    d.ellipse(P(300, 1440, 780, 1560), fill=(160, 40, 50), outline=INK, width=lw)
    d.rounded_rectangle(P(20, 1000, 200, 1330), 40 * SS, fill=(70, 110, 160), outline=INK, width=lw)
    d.rounded_rectangle(P(0, 1180, 230, 1360), 30 * SS, fill=(80, 125, 175), outline=INK, width=lw)
    d.rectangle(P(20, 1360, 40, 1400), fill=INK); d.rectangle(P(190, 1360, 210, 1400), fill=INK)
    # schilderij rechts
    d.rectangle(P(900, 420, 1040, 600), fill=(120, 70, 40), outline=INK, width=lw); d.rectangle(P(920, 440, 1020, 580), fill=(170, 210, 235))
    d.polygon(P(920, 580, 970, 500, 1020, 580), fill=(245, 248, 255))
    im.resize((W, HH), Image.LANCZOS).save(H / "kamer.png")

dak(); kamer(); print("dak.png + kamer.png")
