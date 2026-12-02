"""Thumbnail Huang/Congres-Short (stijl v3): donkerblauw verloop + vignet, gezicht Huang (CC BY 4.0) met randlicht, 2 regels, één accentkleur."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = Path(__file__).parent; W_, H_ = 1080, 1920
yy, xx = np.mgrid[0:H_, 0:W_] / np.array([H_, W_])[:, None, None]
bg = np.array([10, 16, 34]) * (1 - yy[..., None]) + np.array([30, 40, 70]) * yy[..., None]
vig = 1 - 0.55 * np.clip(((xx - 0.5) ** 2 + (yy - 0.55) ** 2) * 2.2, 0, 1)
bg = Image.fromarray((bg * vig[..., None]).astype(np.uint8))
f = Image.open(H / "echt/huang2.jpg").convert("RGB")        # 1920x2560, gezicht boven-midden
k = 1500 / f.width; f = f.resize((1500, round(f.height * k)))
f = f.crop((150, 250, 150 + W_, 250 + 1500))                 # close-up
m = Image.new("L", f.size, 0); ImageDraw.Draw(m).ellipse((-150, 0, W_ + 150, 1700), fill=255); m = m.filter(ImageFilter.GaussianBlur(90))
f = Image.blend(f, Image.new("RGB", f.size, (20, 30, 60)), 0.12)
bg.paste(f, (0, H_ - 1500), m)
rim = Image.new("RGB", bg.size, (80, 150, 255)); rm = Image.new("L", bg.size, 0)
ImageDraw.Draw(rm).ellipse((60, H_ - 1480, W_ - 60, H_ + 200), outline=90, width=30); rm = rm.filter(ImageFilter.GaussianBlur(40))
bg.paste(rim, (0, 0), rm)
d = ImageDraw.Draw(bg); F = lambda s: ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", s)
for t, kl, y, s in [("12 HOURS", (255, 60, 60), 90, 190), ("GRILLED", (255, 255, 255), 300, 170)]:
    w = d.textlength(t, font=F(s)); d.text(((W_ - w) / 2, y), t, font=F(s), fill=kl, stroke_width=12, stroke_fill=(0, 0, 0))
bg.save(H / "thumb.jpg", quality=92); print("ok")
