"""19 dec: thumbnail respawnjaar. Eén contrast in 2 panelen: links jij valt om op Mars, rechts POEF terug in je eigen bed.
Max 2 woorden: '365 DEATHS' (titel niet herhalen). -> thumb.jpg 1280x720"""
import sys, importlib.util
from pathlib import Path
from PIL import Image, ImageDraw
sys.argv = ["x"]; H = Path(__file__).parent
spec = importlib.util.spec_from_file_location("ml", H / "maak_lang.py"); ml = importlib.util.module_from_spec(spec); spec.loader.exec_module(ml)
ml.TEKST_AAN = False
links = ml.frame(ml.kw(0, "ran", 0.2)).crop((310, 0, 1270, 1080))          # Mars: jij valt om
rechts = ml.frame(ml.POEF[0][0] + 0.36).crop((800, 0, 1760, 1080))           # slaapkamer: poef, terug bij je bed
B = Image.new("RGB", (1920, 1080)); B.paste(links, (0, 0)); B.paste(rechts, (960, 0))
d = ImageDraw.Draw(B); d.polygon([(930, 0), (990, 0), (950, 1080), (890, 1080)], fill=(255, 255, 255)); d.line([(960, 0), (920, 1080)], fill=(40, 35, 40), width=6)
f = ml.font(ml.FB, 190); s = "365 DEATHS"; b = d.textbbox((0, 0), s, font=f, stroke_width=16); w = b[2] - b[0]
d.text((960 - w / 2, 40), s, font=f, fill=(255, 70, 60), stroke_width=16, stroke_fill=(20, 18, 30))
B.resize((1280, 720), Image.LANCZOS).save(H / "thumb.jpg", quality=92); print("thumb.jpg")
