"""Vaste handgetekende cartoonstijl voor History Was Rough + Money Is Sneaky (eigenaar 17 dec 2026: "In deze style maken",
opdracht + regels in kanalen/cartoon/STIJL.md). Gemaakt met FLUX.2 Klein (± 30 s per beeld) en 2 voorbeeldbeelden:
kanalen/cartoon/stijl-ref.png (tekenstijl + achtergrond) en kanalen/cartoon/held-ref.png (het personage).

<map>/prompts.txt, één regel per beeld:
    naam|personage|shot|emotie|scène
  personage: sleutel uit kanalen/cartoon/personages.json, of GEEN (alleen plek/voorwerpen)
  shot:      wijd | half | close
  emotie:    vrij, bv. "shocked: eyes wide, mouth open"
  scène:     plek + wat hij doet (Engels)
    python tools/comfy/cartoon.py <map> [--staand] [--seed 100]       standaard 16:9 (1600x896); --staand = 9:16 short
Daarna ALTIJD: python tools/stokpop/beeldkeur.py vel/ok/fout <map>/afbeeldingen (video start anders niet).
"""
import argparse, json, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / "kanalen/cartoon"
a = argparse.ArgumentParser()
a.add_argument("map"); a.add_argument("--staand", action="store_true"); a.add_argument("--seed", type=int, default=100)
a.add_argument("--max-tijd", type=int, default=540)
A = a.parse_args()
PERS = json.loads((C / "personages.json").read_text(encoding="utf-8"))
M = Path(A.map); uit = M / "afbeeldingen"; uit.mkdir(exist_ok=True)
w, h = (896, 1600) if A.staand else (1600, 896)

STIJL = ("Hand-drawn 2D cartoon illustration in exactly the drawing style of the first reference image: clear black outlines that are "
         "slightly irregular and hand-drawn, simple shapes with recognizable details, flat colors with subtle simple shadows, natural "
         "colors and soft pastel tones where fitting, clear color areas, no glossy or complex lighting, no 3D rendering, no photorealism, "
         "no anime, no Pixar style. Educational YouTube cartoon look. The background is drawn in the same hand-drawn style, it may be "
         "detailed but stays a calm cartoon. ")
FIGUUR = ("The character is drawn exactly like the man in the second reference image: a simple perfectly round plain white head with a "
          "thin black outline and NO hair, NO nose, a minimal face with small black eyes, eyebrows and a mouth; a single thin black line "
          "neck; thin black line arms with small white hands; simple adult body proportions with long legs; EXACTLY two arms and two "
          "legs. He wears {kleren}. His expression: {emotie}. He is the only person in the image. ")
SHOT = {"wijd": "Wide shot: the whole character small to medium in the frame with lots of environment around him, full body visible from head to shoes.",
        "half": "Medium shot: the character from head to knees, large in the frame, background visible behind him.",
        "close": "CLOSE-UP framing: the camera is very close, only his head and shoulders are visible, the image is cut off at his chest, the big round head fills about half of the image height, the face and emotion very clear, simple background behind."}
GEEN = "No people, no figures, no faces: only the place and the objects. "
VRIJ = (" Leave some calm empty space at the top for text. " if not A.staand else
        " Vertical 9:16 composition, the main subject in the middle, nothing important in the bottom fifth. ")
t0 = time.time()
for i, r in enumerate(l for l in (M / "prompts.txt").read_text(encoding="utf-8").splitlines() if l.count("|") >= 4):
    naam, pers, shot, emo, sc = [x.strip() for x in r.split("|", 4)]
    if (uit / f"{naam}.png").exists(): continue
    if time.time() - t0 > A.max_tijd: print("TIJD OP, opnieuw starten voor de rest"); sys.exit(2)
    if pers.upper() == "GEEN":
        p = STIJL + GEEN + VRIJ + "No text, no letters, no numbers, no logos; cards and labels are blank or show only a simple symbol. Scene: " + sc; refs = ["--ref", str(C / "stijl-ref-leeg.png")]   # zonder poppetje, anders tekent hij er een in
    else:
        if pers not in PERS: sys.exit(f"onbekend personage {pers!r}; zet het in kanalen/cartoon/personages.json")
        p = (STIJL + FIGUUR.format(kleren=PERS[pers], emotie=emo) + SHOT.get(shot, SHOT["half"]) + VRIJ +
             "No text, no letters, no numbers, no logos, no watermark, no user interface; signs, labels, cards and price tags are blank or show only a simple symbol. Scene: " + sc)
        refs = ["--ref", str(C / "stijl-ref.png"), "--ref", str(C / "held-ref.png")]
    subprocess.run([sys.executable, str(Path(__file__).with_name("klein.py")), "--uit", str(uit / f"{naam}.png"), *refs,
                    "--w", str(w), "--h", str(h), "--seed", str(A.seed + i), "--prompt", p], check=True)
print("ALLES KLAAR")
