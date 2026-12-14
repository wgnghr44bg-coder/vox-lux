"""Extra houdingen voor stokpoppetjes (14 dec 2026). Zelfde tekenstijl als poppetje() in geschiedenis/proef-volga2/anim.py."""
from PIL import Image, ImageDraw

ZOOM = 0.29   # onderkant tuniek ligt op voeten - 0.29*s (gemeten 14 dec)


def zittend_voor(img, A, x, zit_y, vloer_y, s, kl, r, kijk=1, armL=(115, 100), armR=(65, 80), baard=None, hoofd=None, t=1.0):
    """Poppetje dat van VOREN gezien op een stoel/bank zit: tuniek-zoom op zit_y, benen recht naar beneden tot vloer_y.
    Geeft (x, hoofd_y_midden) terug voor hoeden/gezicht."""
    H = int(s * 1.3); laag = Image.new("RGBA", (int(s * 1.2), H), (0, 0, 0, 0)); vx = laag.width // 2; vy = H - 10
    A.poppetje(laag, vx, vy, s, t, r, kl, hoofd, baard, kijk=kijk, armL=armL, armR=armR, adem=False)
    knip = int(vy - s * ZOOM + 2)
    boven = laag.crop((0, 0, laag.width, knip))
    d = ImageDraw.Draw(img); lw = max(4, int(s * 0.024))
    for zx in (-1, 1):   # benen + schoenen (eerst, tuniek valt eroverheen)
        bx = x + zx * s * 0.055; kx = x + zx * s * 0.10; ky = zit_y + s * 0.06; ex = x + zx * s * 0.09
        d.line((bx, zit_y - 4, kx, ky), fill=(38, 32, 30), width=lw); d.line((kx, ky, ex, vloer_y - lw), fill=(38, 32, 30), width=lw)
        d.ellipse((ex - s * .045 + zx * s * .02, vloer_y - s * .03, ex + s * .045 + zx * s * .02, vloer_y + s * .005), fill=(38, 32, 30))
    img.alpha_composite(boven, (int(x - vx), int(zit_y - knip)))
    return x, zit_y - (s * 0.848 - s * ZOOM)
