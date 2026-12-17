"""Levende cartoonbeelden (proef 17 dec 2026, naar de 'Viral Style Cartoon Shorts'-methode, maar goedkoop):
camera beweegt rustig, het poppetje is losgeknipt (rembg u2net) en staat voor de achtergrond (diepte),
ademt en wiegt licht, veert bij elk nieuw beeld in drie tellen in (tegenbeweging, actie, uitrusten).
Gebruikt door tools/stilbeeld_short.py als short.json "levend": true heeft.
Personage per beeld uit <map>/plan.txt (GEEN = geen poppetje, KAART = witte kaart die inploft).
"""
import math, functools
from pathlib import Path
import numpy as np, cv2
from PIL import Image


def _ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


class Levend:
    def __init__(self, M, CF, W, HH):
        self.M, self.CF, self.W, self.H = Path(M), CF, W, HH
        self.soort = {}
        p = self.M / "plan.txt"
        if p.exists():
            for r in p.read_text(encoding="utf-8").splitlines():
                x = r.lstrip("#").split("|")
                if len(x) >= 4: self.soort[x[0].strip()] = x[3].strip()
        self.map = self.M / "levend"; self.map.mkdir(exist_ok=True)
        self._sessie = None

    def _knip(self, naam, im):
        mp = self.map / f"{naam}-masker.png"
        if not mp.exists():
            from rembg import remove, new_session
            if self._sessie is None: self._sessie = new_session("u2net")
            remove(im, session=self._sessie, only_mask=True).save(mp)
        m = np.asarray(Image.open(mp).convert("L")).astype(np.float32)
        return np.clip((m - 60) / 120, 0, 1)                       # vage randjes (halo) weg

    @functools.lru_cache(maxsize=6)
    def laag(self, naam):
        im = Image.open(self.M / self.CF["beelden"] / f"{naam}.png").convert("RGB")
        s = max(self.W / im.width, self.H / im.height) * 1.14            # ruimte om te bewegen
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        soort = self.soort.get(naam, "")
        if soort in ("GEEN", "KAART"): return im, None, None, soort
        a = self._knip(naam, im)
        a = cv2.resize(a, im.size) if a.shape[::-1] != im.size else a
        if a.mean() < .02: return im, None, None, "GEEN"
        gat = cv2.dilate((a > .05).astype(np.uint8) * 255, np.ones((13, 13), np.uint8))
        klein = 0.35; bg = np.asarray(im)
        bgk = cv2.inpaint(cv2.resize(bg, None, fx=klein, fy=klein), cv2.resize(gat, None, fx=klein, fy=klein), 7, cv2.INPAINT_TELEA)
        bgk = cv2.resize(bgk, im.size); g = (gat[..., None] / 255.0)
        achter = Image.fromarray((bg * (1 - g) + bgk * g).astype(np.uint8))
        voor = im.convert("RGBA"); voor.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
        ys, xs = np.nonzero(a > .5)
        voet = (float(np.median(xs)), float(ys.max()))
        return achter, voor, voet, soort

    def beeld(self, i, naam, t, t0, t1):
        W, H = self.W, self.H
        achter, voor, voet, soort = self.laag(naam)
        u = _ease((t - t0) / max(.3, t1 - t0)); tau = t - t0
        soorten = ("in", "uit", "links", "rechts")
        k = soorten[i % 4]
        z = {"in": 1 + .07 * u, "uit": 1.07 - .07 * u}.get(k, 1.03)
        sx = {"links": .5 + .06 * (u - .5), "rechts": .5 - .06 * (u - .5)}.get(k, .5)
        BW, BH = achter.size
        def snijd(img, zz, cx, cy):
            cw, ch = BW / 1.14 / zz, BH / 1.14 / zz
            x0 = (BW - cw) * cx; y0 = (BH - ch) * cy
            return img.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        if soort == "KAART":                                          # kaart ploft in (3 tellen)
            s = 1 - .08 * math.exp(-7 * tau) * math.cos(14 * tau)
            return snijd(achter, s, .5, .5).convert("RGBA")
        out = snijd(achter, z, sx, .5).convert("RGBA")
        if voor is None: return out
        # poppetje: inveren (tegenbeweging -> actie -> uitrusten), ademen, wiegen; rond de voeten
        vering = 1 - .035 * math.exp(-6 * tau) * math.cos(13 * tau)
        adem = .009 * math.sin(2 * math.pi * t / 2.3 + i)
        hoek = math.radians(.35 * math.sin(2 * math.pi * t / 3.4 + i * 1.7))
        sy, sxp = vering * (1 + adem), (2 - vering) * (1 - adem * .4)
        fx, fy = voet
        c, s_ = math.cos(hoek), math.sin(hoek)
        # inverse affine: uit -> in, rond voet
        a_ = c / sxp; b_ = s_ / sxp; d_ = -s_ / sy; e_ = c / sy
        mat = (a_, b_, fx - a_ * fx - b_ * fy, d_, e_, fy - d_ * fx - e_ * fy)
        v = voor.transform(voor.size, Image.AFFINE, mat, Image.BILINEAR)
        zv = z; sxv = sx + (sx - .5) * .25                        # diepte: voorgrond iets groter en schuift meer
        out.alpha_composite(snijd(v, zv, sxv, .5))
        return out
