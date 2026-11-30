"""Thumbnail CoreWeave-Short: dalende koerslijn (rood) + 3 woorden, één accentkleur, verloop i.p.v. vlak zwart."""
import json, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).parent; W_, H_ = 1080, 1920
y = np.linspace(0, 1, H_)[:, None, None]
bg = Image.fromarray(np.broadcast_to(np.array([12, 16, 30]) * (1 - y) + np.array([60, 8, 14]) * y, (H_, W_, 3)).astype(np.uint8))
foto = Image.open(H / "echt/lehman-2008.jpg").convert("RGB"); k = H_ / foto.height
foto = foto.resize((round(foto.width * k), H_)); foto = foto.crop(((foto.width - W_) // 2, 0, (foto.width - W_) // 2 + W_, H_))
im = Image.blend(bg, foto, 0.45); d = ImageDraw.Draw(im)
K = [c for _, c in json.load(open(H / "crwv.json"))]; i0 = max(range(len(K)), key=lambda i: K[i]); v = K[i0:]
pts = [(80 + 920 * i / (len(v) - 1), 760 + 760 * (1 - (c - 35) / (140 - 35))) for i, c in enumerate(v)]
gl = Image.new("RGBA", im.size); gd = ImageDraw.Draw(gl); gd.line(pts, fill=(255, 40, 40, 255), width=34, joint="curve")
im.paste(gl.filter(ImageFilter.GaussianBlur(18)), (0, 0), gl.filter(ImageFilter.GaussianBlur(18)))
d.line(pts, fill=(255, 60, 60), width=16, joint="curve")
f = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 150)
for j, (t, kl) in enumerate([("WORSE", (255, 255, 255)), ("THAN", (255, 255, 255)), ("LEHMAN?", (255, 60, 60))]):
    w = d.textlength(t, font=f); d.text(((W_ - w) / 2, 180 + j * 165), t, font=f, fill=kl, stroke_width=10, stroke_fill=(0, 0, 0))
im.save(H / "thumb.jpg", quality=92); print("ok")
