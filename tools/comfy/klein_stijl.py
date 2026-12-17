"""Vaste stijl History Was Rough + Money Is Sneaky (eigenaar 17 dec 2026): gedetailleerde stokpoppetjes, nooit een echt
mensengezicht. Zie kanalen/historywasrough/BEELDSTIJL.md (onderste blok).

<map>/prompts.txt regels:  naam|scène            (scène begint met "GEEN:" = alleen plek/voorwerpen, geen mensen)
  python tools/comfy/klein_stijl.py <map> [--breed] [--seed 100]       (standaard staand 9:16 voor shorts)
"""
import argparse, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
a = argparse.ArgumentParser()
a.add_argument("map"); a.add_argument("--breed", action="store_true"); a.add_argument("--seed", type=int, default=100)
a.add_argument("--ref", default=str(ROOT / "kanalen/historywasrough/stijl-gedetailleerd.png")); a.add_argument("--max-tijd", type=int, default=540)
A = a.parse_args()
M = Path(A.map); uit = M / "afbeeldingen"; uit.mkdir(exist_ok=True)
w, h = (1600, 896) if A.breed else (896, 1600)
STIJL = ("Use exactly the drawing style of the reference image (not its scene, not its character): detailed clothing with folds, buttons "
         "and soft shading, thin black stick arms and thin black stick legs, small white cartoon hands; a detailed painted background with "
         "texture, depth and warm light. ")
MENS = ("EVERY person in the image is a stick figure with a perfectly round plain white ball head exactly like the reference, with NO hair, "
        "NO nose, NO skin color, NO human face, and EVERY head has a clear expressive cartoon face: two black eyes, eyebrows and a mouth "
        "that clearly show the emotion. EVERY stick figure has EXACTLY two arms and EXACTLY two legs, each leg ending in one shoe, clearly drawn and easy to count; figures stand apart from each other and never overlap. ")
GEEN = "Still life of the place and objects only: absolutely NO people, no figures, no faces, no portraits. "
t0 = time.time()
for i, r in enumerate(l for l in (M / "prompts.txt").read_text(encoding="utf-8").splitlines() if "|" in l):
    naam, sc = [x.strip() for x in r.split("|", 1)]
    if (uit / f"{naam}.png").exists(): continue
    if time.time() - t0 > A.max_tijd: print("TIJD OP, opnieuw starten voor de rest"); sys.exit(2)
    geen = sc.startswith("GEEN:")
    sc = sc[5:].strip() if geen else sc
    comp = "" if A.breed else "Vertical 9:16 composition, the main subject large in the middle of the frame, nothing important in the bottom fifth. "
    p = f"{STIJL}{GEEN if geen else MENS}{comp}No text, no letters, no numbers, no logos. Scene: {sc}"
    subprocess.run([sys.executable, str(Path(__file__).with_name("klein.py")), "--uit", str(uit / f"{naam}.png"), "--ref", A.ref,
                    "--w", str(w), "--h", str(h), "--seed", str(A.seed + i), "--prompt", p], check=True)
print("ALLES KLAAR")
