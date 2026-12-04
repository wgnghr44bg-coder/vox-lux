"""Stijlschakelaar Odd Little Towns-Shorts (eigenaar 4 dec 2026: "zorg er ook voor als ik van gadot af wil ik ook makkelijk
kan switchen naar de oude versie van nu").

  python tools/towns_stijl.py            -> laat zien welke stijl nu aan staat
  python tools/towns_stijl.py godot      -> Shorts in de Godot-stijl (blokstad/godot/RECEPT-GODOT.md, kermis-proef)
  python tools/towns_stijl.py oud        -> terug naar de oude tussenweg-blokstijl (blokstad/RECEPT.md VASTE STIJL, Remotion)

De automaat (odd-little-towns-automaat) leest kanalen/oddlittletowns/STIJL.txt aan het begin van elke run.
De schakelaar wordt meteen gecommit (anders zet de dashboard-job hem terug).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "kanalen" / "oddlittletowns" / "STIJL.txt"
UITLEG = {"godot": "Godot-stijl (blokstad/godot/RECEPT-GODOT.md, voorbeeld out/godot-kermis-proef4.mp4)",
          "oud": "oude tussenweg-blokstijl (blokstad/RECEPT.md VASTE STIJL, Remotion, voorbeeld kerst-proef v3)"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        nu = F.read_text(encoding="utf-8").split()[0] if F.exists() else "oud"
        print(f"Odd Little Towns-Shorts: {nu} = {UITLEG.get(nu, '?')}"); sys.exit(0)
    keuze = sys.argv[1].lower()
    if keuze not in UITLEG: sys.exit("kies: godot of oud")
    F.write_text(keuze + "\n", encoding="utf-8")
    sys.path.insert(0, str(ROOT / "tools"))
    import gitveilig
    gitveilig.bewaar([str(F.relative_to(ROOT)).replace("\\", "/")], f"Odd Towns-stijl: {keuze}")
    print(f"Odd Little Towns-Shorts staan nu op: {keuze} = {UITLEG[keuze]}")
