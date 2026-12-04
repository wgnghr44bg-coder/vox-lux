"""Thumbnail lange video (les 6: één grote scène, geen raster, titel niet herhalen, max 1-3 woorden). 4 dec 2026.
Straat vol vuilniszakken (gevolg), chirurg met 14 honden, papa geschrokken; boven iedereen dezelfde '$5,000'-ballon."""
import sys
sys.argv = ["thumbnail.py"]
import maak_salaris as m
from PIL import Image
t = 1.3
img = m.bg("steeg").copy(); m.WACHT.begin("l-steeg", t)
m.zakken(img, 40, 760, 1040, 470, t)
figs = [m.F("chirurg", 820, s=1.75, y=1040, geb=("hoek", -10, 40)), m.F("dad", 1560, s=1.75, y=1050, geb="hoofdhanden"),
        m.F("boss", 1240, s=1.5, y=1060, geb="schrik")]
k = m.teken_figuren(img, figs, t, None)
c = k["chirurg"]; m.honden(img, m.rhand("chirurg", c[3], c[4], c[5], ("hoek", -10, 40)), c[3] + 10, c[4] + 10, 8, t, sch=2.1)
for n, w, kl, p in (("chirurg", "$5,000", (60, 170, 90), 0), ("dad", "$5,000", (60, 170, 90), 0), ("boss", "$5,000", (225, 60, 60), -1)):
    h = k[n]; m.salaris(img, n, h[0], h[1], w, 5.0, 0.0, kl=kl, pijl=p, sch=1.0)
m.kop(img, "EVERYONE: $5,000", 960, 95, 130, m.KL["geel"], 1.0)
img.save("thumbnail.jpg", quality=92); img.resize((480, 270)).save("thumbnail-klein.jpg", quality=90); print("thumbnail.jpg")
