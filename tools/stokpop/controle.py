"""Vaste controles voor ALLE stokpop-video's van History Was Rough (eigenaar 13 dec 2026:
"zorg dat niet meer gebeurt dat er controles komen" -> de eigenaar mag geen fouten meer hoeven vinden).

Gebruik in elke anim.py:
    import sys; sys.path.insert(0, r"C:/Users/rane/Documents/vox-lux-routine/tools")
    from stokpop.controle import Controle, hand
    C = Controle(W, H)
    C.grond("veld", [(x, y), ...])                 # waar mensen mogen staan (wereld-coördinaten, opmeten met C.raster())
    C.staat("veld", wx, wy, "Napoleon", t)         # bij ELK geplaatst poppetje
    C.tekst(d, (x, y), tekst, font, anchor, t)     # tekst tekenen MET controle dat hij binnen beeld valt
    C.figuur(x, y, s, "Napoleon", t, mag_uit=False) # poppetje moet helemaal in beeld (behalve bij in/uit lopen)
    x, y, hoek = hand(x, y, s, t, arm)             # voorwerpen ALTIJD vanaf de hand tekenen
    C.render(frame, eind, fps, uit_mp4, tijden)    # rendert + stilstand-check + controleblad; stopt met exit 2 bij fouten
"""
import math, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

MARGE = 24              # tekst moet minstens zoveel px van de rand blijven
STIL_MAX = 6.0          # langer dan dit (s) vrijwel hetzelfde beeld = te saai/vast


def hand(x, y, s, t, arm, zij="R"):
    """zelfde rekensom als poppetje() in geschiedenis/proef-volga2/anim.py: plek van de hand op het scherm (+ hoek onderarm)"""
    a1, a2 = arm; ad = math.sin(t * 2.2) * s * 0.006; schouder = -s * 0.68 + ad
    sx = s * 0.08 * (-1 if zij == "L" else 1)
    ex, ey = sx + math.cos(math.radians(a1)) * s * 0.17, schouder + s * 0.02 + math.sin(math.radians(a1)) * s * 0.17
    return x + ex + math.cos(math.radians(a2)) * s * 0.16, y + ey + math.sin(math.radians(a2)) * s * 0.16, a2


def binnen_poly(p, poly):
    x, y = p; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1: c = not c
    return c


class Controle:
    def __init__(self, W, H):
        self.W, self.H = W, H; self.GROND = {}; self.FOUTEN = set()

    def fout(self, tekst): self.FOUTEN.add(tekst)

    # 1. staat iedereen op de grond / het dek?
    def grond(self, scene, poly): self.GROND[scene] = poly

    def staat(self, scene, wx, wy, wie, t):
        if scene not in self.GROND: self.fout(f"geen grond-polygoon voor scene '{scene}'")
        elif not binnen_poly((wx, wy), self.GROND[scene]):
            self.fout(f"{wie} staat niet op de grond in '{scene}' ({wx:.0f},{wy:.0f}) rond t={t:.1f}s")

    # 2. tekst binnen beeld (titels, ondertitels)
    def tekst(self, d, xy, tekst, font, anchor="mm", t=0.0, **kw):
        b = d.textbbox(xy, tekst, font=font, anchor=anchor, stroke_width=kw.get("stroke_width", 0))
        if b[0] < MARGE or b[2] > self.W - MARGE or b[1] < MARGE or b[3] > self.H - MARGE:
            self.fout(f"tekst valt (bijna) buiten beeld: '{tekst[:40]}' bbox={tuple(int(v) for v in b)} t={t:.1f}s")
        d.text(xy, tekst, font=font, anchor=anchor, **kw)

    # 3. poppetje helemaal in beeld
    def figuur(self, x, y, s, wie, t, mag_uit=False):
        if mag_uit: return
        L, R, T_, B = x - s * 0.3, x + s * 0.3, y - s * 1.15, y + s * 0.02
        if L < 0 or R > self.W or T_ < 0 or B > self.H:
            self.fout(f"{wie} staat (deels) buiten beeld rond t={t:.1f}s")

    # 5. voorwerp zit VAST in de hand (eigenaar 14 dec: "objecten vast in op of om") en de hand is zichtbaar in beeld
    def vast(self, wat, obj_xy, hand_xy, t, max_px=6):
        dx, dy = obj_xy[0] - hand_xy[0], obj_xy[1] - hand_xy[1]
        if (dx * dx + dy * dy) ** .5 > max_px: self.fout(f"{wat} zit niet in de hand rond t={t:.1f}s (afstand {int((dx*dx+dy*dy)**.5)} px)")
        if not (0 <= hand_xy[0] <= self.W and 0 <= hand_xy[1] <= self.H): self.fout(f"hand met {wat} valt buiten beeld rond t={t:.1f}s")

    # hulp: raster over een achtergrond om grond/deuren/ramen op te meten
    @staticmethod
    def raster(pad_in, pad_uit, box, stap=50):
        im = Image.open(pad_in).convert("RGB").resize((1080, 1920)).crop(box); d = ImageDraw.Draw(im)
        for x in range(0, im.width, stap): d.line((x, 0, x, 10), fill=(255, 0, 0)); d.text((x + 2, 12), str(x + box[0]), fill=(255, 0, 0))
        for y in range(0, im.height, stap): d.line((0, y, 10, y), fill=(255, 0, 0)); d.text((12, y), str(y + box[1]), fill=(255, 0, 0))
        im.save(pad_uit)

    # 4. renderen + stilstand + controleblad; faalt met exit 2
    def render(self, frame, eind, fps, uit_mp4, zinnen=None, blad=None):
        W, H = self.W, self.H; uit_mp4 = Path(uit_mp4)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                              "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", str(uit_mp4)], stdin=subprocess.PIPE)
        vorige, stil_sinds = None, 0.0
        for n in range(int(eind * fps)):
            t = n / fps; im = frame(t); p.stdin.write(im.tobytes())
            klein = np.asarray(im.resize((108, 192)), dtype=np.int16)
            if vorige is not None:
                if np.abs(klein - vorige).mean() < 0.6:
                    if t - stil_sinds > STIL_MAX: self.fout(f"beeld staat > {STIL_MAX:.0f}s bijna stil (vanaf {stil_sinds:.1f}s): voeg beweging/actie toe")
                else: stil_sinds = t
            vorige = klein
        p.stdin.close(); p.wait()
        if zinnen and blad: self.controleblad(frame, zinnen, blad)
        return self.klaar()

    def controleblad(self, frame, zinnen, pad):
        """zinnen: lijst (start, eind, tekst). Eén beeld per zin met de zin eronder, om na te lopen."""
        f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 15); kol = 6; rij = (len(zinnen) + kol - 1) // kol
        o = Image.new("RGB", (kol * 216, rij * 430), (255, 255, 255)); d = ImageDraw.Draw(o)
        for k, (a, b, tekst) in enumerate(zinnen):
            im = frame((a + b) / 2).resize((216, 384)); x0, y0 = (k % kol) * 216, (k // kol) * 430
            o.paste(im, (x0, y0)); d.multiline_text((x0 + 3, y0 + 386), "\n".join([tekst[i:i + 30] for i in range(0, len(tekst), 30)][:3]), font=f, fill=(0, 0, 0))
        o.save(pad)

    def klaar(self):
        if self.FOUTEN:
            print("CONTROLE FOUT (niet naar de eigenaar sturen voordat dit is opgelost):", *sorted(self.FOUTEN), sep="\n  "); sys.exit(2)
        print("controle: alles in orde (grond, tekst binnen beeld, figuren in beeld, geen stilstand)")
        return True


NA_TE_LOPEN = """HANDMATIG NALOPEN (op telefoonformaat, ingezoomd) - pas sturen als JIJ niets meer ziet:
- elk zelfgetekend voorwerp lijkt op wat het moet zijn (kist = houten kist met deksel/spijlen, geen plat blok)
- achtergrondobjecten blijven heel (geen platte kleurvlakken over koets/huis/schip)
- wat de stem zegt GEBEURT in beeld (instappen, springen, drinken, de reden)
- voorwerpen zitten IN de hand (hand() + C.vast + vuistje zichtbaar), hand niet verstopt achter iets (scherm, kap), geen los zwevend voorwerp
- houding past bij de handeling: iets aangeven = arm naar de ander toe, gezicht naar de ander, zitten = echt op de zitting
- geen losse/zwevende tekst; titel alleen eerste ~3 s; ondertitels zoals Doodle
- beeldvullend 1080x1920 (shorts), geen randen/blur-balken
- eerdere opmerkingen eigenaar: water, zwevende zweep, losse tekst, halve koets, platte kisten, niet instappen, rand, titel te lang, titel te breed"""
