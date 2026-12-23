src = open("../short-cadeaus/maak_short.py", encoding="utf-8").read()
def vervang(s, begin, eind, nieuw):
    a = s.index(begin); b = s.index(eind, a)
    return s[:a] + nieuw + s[b:]
KOP = '''"""What If It Was -40° on Christmas Morning?-short (23 dec 2026, market-doodle-automaat-2, account NIEUW), staand 1080x1920,
gebouwd op short-cadeaus/maak_short.py (alle wachters). Kerst over 2 dagen + winterkou-hype (HYPE-NU A: IFclock -40° 3,4 mln).
Opbouw (ladder): veranda (heet water wordt sneeuw) -> oprit (auto start niet, ijsblok, papa) -> achtertuin (kerstboom in een ijsklont)
-> dak (Santa's slee vastgevroren, Santa vraagt een föhn) -> wending: Santa door de schoorsteen naar binnen, warmt op bij de haard,
eet alle koekjes, blijft tot de lente (zak neer) -> slot: WOULD YOU LET SANTA STAY? + loop naar "Christmas morning".
Thermometer bovenin = de regel (-40°).
Gebruik: <omnivoice-venv>/python maak_short.py [--tekst | --plaat | --momenten | --luid]
"""
import json, math, os, re, subprocess, sys, difflib
from pathlib import Path
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageChops, ImageFont, ImageFilter
HIER = Path(__file__).parent
_c = os.getcwd(); os.chdir(HIER.parent / "proef-pop-short"); sys.path.insert(0, os.getcwd()); import pop_short as ps; os.chdir(_c)
sys.path.insert(0, str(HIER.parents[2] / "tools"))
from scenewachter import Scenewachter
from tekstwachter import Tekstwachter, blad

TITEL = "What If It Was -40° on Christmas Morning? 🥶"
NAAM_MP4 = "short-kou"
W, H, FPS, SS = 1080, 1920, 30, ps.SS
FB, FS, KL, font = ps.FB, ps.FS, ps.KL, ps.font
INK = (40, 35, 40)
ps.C["santa"] = dict(broek=(200, 40, 50), shirt=(210, 45, 55), haar=(245, 245, 245), kapsel="grijs", baard=True, groot=1.12)   # muts: kerstmuts() tekent hem op het hoofd
'''
src = vervang(src, '"""What If You Opened', "Z = json.load(", KOP)
src = src.replace('LIJF = {"MOM": "mom", "DAD": "dad", "BUUR": "buur", "YOU": "you"}', 'LIJF = {"MOM": "mom", "DAD": "dad", "SANTA": "santa", "YOU": "you"}')
src = src.replace('NAAMTEKST = {"you": "YOU", "mom": "MOM", "dad": "DAD", "buur": "NEIGHBOR"}', 'NAAMTEKST = {"you": "YOU", "mom": "MOM", "dad": "DAD", "santa": "SANTA"}')
src = src.replace('MAAT["r-cad-" + bgn]', 'MAAT["r-kou-" + bgn]').replace('WACHT.begin("r-cad-" + bgn', 'WACHT.begin("r-kou-" + bgn')
src = vervang(src, "# ---------- dozen", "# ---------- camera", open("_mid.py", encoding="utf-8").read())
src = vervang(src, "FLITS = [", "def flits(img, t):", 'FLITS = [(SC[i]["t"], (255, 255, 255)) for i in range(1, len(SC) - 1)] + [(T_IJS, (200, 240, 255)), (T_BOOMIJS, (200, 240, 255)), (Zs(I_SLOT), (20, 30, 90))]\n')
src = vervang(src, "ZIE = {", "STAAT = set()", open("_zie.py", encoding="utf-8").read())
src = vervang(src, "# ---------- scène-tekeningen", "GELUIDEN = []", open("_scene.py", encoding="utf-8").read())
src = vervang(src, "def geluid():", "def geluidcheck():", open("_geluid.py", encoding="utf-8").read())
open("maak_short.py", "w", encoding="utf-8").write(src)
print("ok", len(src))
