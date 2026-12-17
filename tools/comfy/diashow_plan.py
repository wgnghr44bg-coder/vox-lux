"""Snelle diashow-short plannen (eigenaar 17 dec 2026: zoals Ink Explainer, ± elke 2 s een harde wissel, stil beeld, wissel op het woord).

<map>/plan.txt, één regel per beeld (in volgorde):
    naam|zin|woord|personage|shot|emotie|scène        -> beeld via tools/comfy/cartoon.py
    naam|zin|woord|KAART|REGEL 1;REGEL 2              -> witte uitlegkaart met handschrift (zelf getekend, geen nep-letters)
  zin = regelnummer uit script.txt, woord = woord waarop het beeld begint ("" = begin van de zin)
    python tools/comfy/diashow_plan.py <map> [--staand]
Schrijft <map>/prompts.txt, kaarten in <map>/afbeeldingen/, en zet "scenes" + "beelden" + "zoom": 0 in <map>/short.json.
Daarna: cartoon.py <map> [--staand]  ->  beeldkeur.py  ->  tools/stilbeeld_short.py <map>
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

M = Path(sys.argv[1]); staand = "--staand" in sys.argv
W, H = (896, 1600) if staand else (1600, 896)
(M / "afbeeldingen").mkdir(exist_ok=True)
prompts, scenes = [], []
for r in (M / "plan.txt").read_text(encoding="utf-8").splitlines():
    if not r.strip() or r.startswith("#"): continue
    d = [x.strip() for x in r.split("|")]
    naam, zin, woord = d[0], int(d[1]), d[2]
    scenes.append([zin, woord, naam])
    if d[3] == "KAART":
        regels = d[4].split(";")
        im = Image.new("RGB", (W, H), (250, 248, 242)); dr = ImageDraw.Draw(im)
        grootte = int(W * (0.16 if max(len(x) for x in regels) <= 8 else 0.11))
        f = ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf", grootte)
        hoogte = len(regels) * grootte * 1.35; y = H * 0.42 - hoogte / 2
        for k, x in enumerate(regels):
            dr.text((W / 2, y + k * grootte * 1.35 + grootte / 2), x, font=f, fill=(30, 30, 30), anchor="mm")
        bw = max(dr.textlength(x, font=f) for x in regels)          # handgetekende onderstreep
        yy = y + hoogte + grootte * 0.15
        dr.line([(W / 2 - bw / 2, yy), (W / 2 + bw / 2, yy + 6)], fill=(220, 50, 40), width=max(6, W // 120))
        im.save(M / "afbeeldingen" / f"{naam}.png")
    else:
        prompts.append("|".join([naam] + d[3:7]))
(M / "prompts.txt").write_text("\n".join(prompts) + "\n", encoding="utf-8")
sj = M / "short.json"; cf = json.loads(sj.read_text(encoding="utf-8")) if sj.exists() else {}
cf.update({"beelden": "afbeeldingen", "scenes": scenes, "zoom": 0})
sj.write_text(json.dumps(cf, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"{len(scenes)} beelden ({len(scenes) - len(prompts)} kaarten), short.json bijgewerkt")
