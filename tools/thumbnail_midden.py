"""Opmaak B 'gezicht in het midden' (voorbeeld eigenaar 10 dec 2026: Human Evolution / Sleepy History).
Titel groot bovenaan in het midden (lichtgrijs-wit, donkere rand), jaartal onderaan in goud, klein maanlogo linksboven.
Gebruik: opmaak_midden.py beeld.png uit.jpg REGEL1 REGEL2"""
import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\rane\Documents\vox-lux-routine\tools")
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import thumbnail_v3 as tv
from make_thumbnail import moon_logo

W, H = tv.W, tv.H
LICHT = (232, 232, 228)


def tekst(im, woord, kleur, y, maxmaat, maxbreed):
    d = ImageDraw.Draw(im)
    maat = maxmaat
    f = ImageFont.truetype(tv.F + "impact.ttf", maat)
    while d.textlength(woord, font=f) > maxbreed and maat > 50:
        maat -= 4
        f = ImageFont.truetype(tv.F + "impact.ttf", maat)
    x = (W - d.textlength(woord, font=f)) / 2
    sch = Image.new("L", im.size, 0)
    ImageDraw.Draw(sch).text((x + 4, y + 8), woord, font=f, fill=220)
    im.paste((0, 0, 0), mask=sch.filter(ImageFilter.GaussianBlur(12)))
    d.text((x, y), woord, font=f, fill=kleur, stroke_width=6, stroke_fill=(12, 10, 8))
    return maat


def opmaak_midden(png, uit, regel1, regel2=""):
    im = Image.open(png).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H))
    # beeld kleiner en omlaag, zodat de titel BOVEN het hoofd staat (zoals het voorbeeld van de eigenaar);
    # de vrije ruimte bovenaan = dezelfde foto groot en wazig
    k = 0.80
    klein = im.resize((int(W * k), int(H * k)), Image.LANCZOS)
    achter = im.resize((int(W * 1.1), int(H * 1.1))).crop((int(W * .05), 0, int(W * .05) + W, H)).filter(ImageFilter.GaussianBlur(18))
    rand = Image.new("L", klein.size, 0)
    ImageDraw.Draw(rand).rectangle((40, 40, klein.width - 40, klein.height), fill=255)
    achter.paste(klein, ((W - klein.width) // 2, H - klein.height), rand.filter(ImageFilter.GaussianBlur(30)))
    im = achter
    # boven en onder iets donkerder, zodat de tekst leesbaar is (vignet)
    g = Image.linear_gradient("L").resize((W, H))
    boven = g.point(lambda v: int(max(0, 255 - v * 3.2) * 0.55))
    onder = g.rotate(180).point(lambda v: int(max(0, 255 - v * 3.5) * 0.55))
    zwart = Image.new("RGB", (W, H), (0, 0, 0))
    im = Image.composite(zwart, im, boven)
    im = Image.composite(zwart, im, onder)
    tekst(im, regel1, LICHT, 62, 136, W * 0.80)
    if regel2:
        tekst(im, regel2, tv.GOUD, H - 128, 100, W * 0.62)
    from make_thumbnail import LABEL_FONT
    lw = 2 * 19 + 16 + ImageDraw.Draw(im).textlength("S L E E P   A R C H I V E S", font=ImageFont.truetype(str(LABEL_FONT), 34))
    moon_logo(im, int((W - lw) / 2), 14)                 # eigenaar 10 dec: logo in het midden
    Path(uit).parent.mkdir(parents=True, exist_ok=True)
    im.save(uit, quality=92)
    return Path(uit)


if __name__ == "__main__":
    print(opmaak_midden(*sys.argv[1:5]))
