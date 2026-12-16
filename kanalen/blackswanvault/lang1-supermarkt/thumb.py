"""Thumbnail lange supermarktvideo (RECEPT-MONEY: poppetje met grote emotie + product + 2-4 woorden).
  python thumb.py -> video/thumb.jpg (1280x720)"""
import sys
from PIL import Image, ImageDraw
import maak as M

img = M.bg("winkelgang-ver").copy().convert("RGBA")
img.alpha_composite(Image.new("RGBA", img.size, (10, 14, 30, 70)))          # iets donkerder: tekst en poppetje springen eruit
d = ImageDraw.Draw(img)
# volle winkelwagen links-onder (de 'buit')
M.kar(d, 560, 720, 1060, 860, 1, 10)
# geschrokken klant rechts, handen omhoog
x, y, s = 1450, 1240, 1050
L, R = M.armen("schrik", 0.0, -1)
M.A.poppetje(img, x, y, s, 0.0, M.A.boil(0.0), M.ROL["jij"][0], None, None, kijk=-1, armL=L, armR=R)
d = ImageDraw.Draw(img); M.haar(d, x, y, s, (92, 60, 36), -1, False)
hr = s * .16; hy = y - s * .848; lw = int(s * .02); ox = -hr * .3
for sx in (-1, 1):                                                                                     # grote geschrokken ogen + hoge wenkbrauwen
    ex, ey, r = x + ox + sx * hr * .32, hy + hr * .02, hr * .2
    d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=(255, 255, 255), outline=M.INK, width=lw)
    d.ellipse((ex - r * .42, ey - r * .42, ex + r * .42, ey + r * .42), fill=M.INK)
    d.arc((ex - r * 1.1, ey - r * 2.3, ex + r * 1.1, ey - r * .9), 200, 340, fill=M.INK, width=lw)
d.ellipse((x + ox - hr * .2, hy + hr * .38, x + ox + hr * .2, hy + hr * .85), fill=M.INK)                                               # mond wijd open (geen tanden)
# tekst: 3 woorden
def tekst(xy, t, n, kl):
    d.text(xy, t, font=M.FI(n), fill=kl, anchor="lm", stroke_width=10, stroke_fill=M.INK)
tekst((70, 170), "THEY", 200, (255, 255, 255))
tekst((70, 370), "PLANNED", 200, M.GEEL)
tekst((70, 570), "THIS", 200, (255, 255, 255))
img.convert("RGB").resize((1280, 720), Image.LANCZOS).save(M.HIER / "video" / "thumb.jpg", quality=92)
print("thumb klaar")
