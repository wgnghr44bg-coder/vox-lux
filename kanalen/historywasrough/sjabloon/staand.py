"""Staande versie 1080x1920: wazige achtergrond, video in het midden, titel boven, ondertitel (huidige zin) onder."""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
FPS = 30; H = os.path.dirname(os.path.abspath(__file__))
F = "C:/Windows/Fonts/arialbd.ttf"
RIJ = [l.split("\t") for l in open(os.path.join(H, "voice-times.tsv"), encoding="utf-8").read().splitlines()[1:] if l.strip()]
Z = [(float(r[1]), float(r[2]), r[4]) for r in RIJ]
N = len([f for f in os.listdir(os.path.join(H, "frames")) if f.endswith(".png")])
def wrap(d, txt, f, w):
    regels, cur = [], ""
    for wd in txt.split():
        t = (cur + " " + wd).strip()
        if d.textlength(t, font=f) > w and cur: regels.append(cur); cur = wd
        else: cur = t
    return regels + [cur]
FT = ImageFont.truetype(F, 84); FS = ImageFont.truetype(F, 62)
def maak(i):
    uit = os.path.join(H, "staand", f"v_{i:05d}.png")
    if os.path.exists(uit): return
    t = i / FPS
    im = Image.open(os.path.join(H, "frames", f"f_{i:05d}.png")).convert("RGB")
    bg = im.resize((3413, 1920)).crop((1166, 0, 2246, 1920)).filter(ImageFilter.GaussianBlur(30))
    bg = Image.eval(bg, lambda v: int(v * 0.55))
    vid = im.resize((1080, 608), Image.LANCZOS)
    bg.paste(vid, (0, 656))
    d = ImageDraw.Draw(bg)
    for k, r in enumerate(["LIFE AS A", "MEDIEVAL KNIGHT"]):
        d.text((540, 330 + k * 100), r, font=FT, fill=(255, 215, 90) if k else "white", anchor="mm", stroke_width=7, stroke_fill="black")
    zin = next((z for z in Z if z[0] - 0.05 <= t < z[1] + 0.25), None)
    if zin:
        for k, r in enumerate(wrap(d, zin[2], FS, 960)):
            d.text((540, 1400 + k * 80), r, font=FS, fill="white", anchor="mm", stroke_width=6, stroke_fill="black")
    bg.save(uit)
if __name__ == "__main__":
    os.makedirs(os.path.join(H, "staand"), exist_ok=True)
    with Pool(6) as p: p.map(maak, range(N), chunksize=10)
    print("staand", N)
