"""Keurvellen 16:9: 4 beelden per vel (2x2, elk 800x450) met naam + zin + plan, alleen nog niet gekeurde beelden.
  python keurvel.py            -> keur16/vel-<eerste>.jpg"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
H = Path(__file__).parent; A = H / "afbeeldingen"; U = H / "keur16"; U.mkdir(exist_ok=True)
kj = json.loads((A / "beeldkeur.json").read_text(encoding="utf-8")) if (A / "beeldkeur.json").exists() else {}
zin = [l for l in (H / "script.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
plan = {l.split("|")[0]: l.split("|") for l in (H / "plan.txt").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")}
namen = [n for n in sorted(plan) if (A / f"{n}.png").exists() and kj.get(n, {}).get("uitslag") != "ok"]
f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 17); fb = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)
for i in range(0, len(namen), 4):
    groep = namen[i:i + 4]
    if len(groep) < 4 and len(namen) % 4 and "--rest" not in __import__("sys").argv: break
    v = Image.new("RGB", (1600, 1000), (255, 255, 255)); d = ImageDraw.Draw(v)
    for k, n in enumerate(groep):
        x, y = (k % 2) * 800, (k // 2) * 500
        v.paste(Image.open(A / f"{n}.png").convert("RGB").resize((800, 448)), (x, y))
        p = plan[n]
        d.text((x + 6, y + 4), n, font=fb, fill=(255, 0, 0), stroke_width=2, stroke_fill=(255, 255, 255))
        d.text((x + 6, y + 452), f"{p[1]}: {zin[int(p[1]) - 1][:95]}", font=f, fill=(0, 0, 0))
        d.text((x + 6, y + 474), (p[3] + ' | ' + (p[-1] if len(p) > 4 else ''))[:100], font=f, fill=(90, 90, 90))
    v.save(U / f"vel-{groep[0]}.jpg", quality=90); print(U / f"vel-{groep[0]}.jpg")
