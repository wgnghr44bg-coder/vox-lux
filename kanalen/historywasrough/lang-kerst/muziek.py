"""Muziek die meegaat met het verhaal: per hoofdstuk een stuk (rustig / spanning), crossfade 3 s, mono 48 kHz -> muziek.wav.
Ook hoofdstukken.txt (tijden voor de beschrijving).  python muziek.py"""
from pathlib import Path
import numpy as np, soundfile as sf
H = Path(__file__).parent
MZ = Path(r"C:/Users/rane/Videos/historywasrough/2026-12-16-middeleeuwen/muziek")
R1, R2, R3 = MZ / "rustig/ace-21.flac", MZ / "rustig/ace-22.flac", MZ / "rustig/ace-23.flac"
S1, S2 = MZ / "spanning/ace-41.flac", MZ / "spanning/ace-42.flac"
# (zin, titel, muziek)
HOOFD = [(1, "A hungry Christmas", R1), (20, "Advent: forty days of herring", R1), (88, "Christmas Eve and midnight mass", R2),
         (119, "Twelve days off", R2), (141, "Paying rent in chickens", R2), (173, "How kings did Christmas", R3),
         (225, "What you ate and drank", R3), (273, "The world turned upside down", R1), (320, "Fools and masked strangers", S1),
         (368, "Games, football and dancing carols", R2), (411, "Green knights, gifts and greenery", R3),
         (442, "A coronation on fire", S2), (462, "Twelfth Night and back to work", R1), (492, "The Puritans ban Christmas", S1),
         (512, "Then and now", R2)]
SR = 48000; XF = int(3 * SR)
T = {int(r.split("\t")[0]): float(r.split("\t")[1]) for r in (H / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()}
eind = max(float(r.split("\t")[2]) for r in (H / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if r.strip()) + 1.2
lees = lambda f: (lambda a: a.mean(1) if a.ndim > 1 else a)(sf.read(f, dtype="float32")[0])
grenzen = [0.0] + [T[z] - 0.8 for z, _, _ in HOOFD[1:]] + [eind]
uit = np.zeros(int(eind * SR) + XF, np.float32)
for k, (z, titel, f) in enumerate(HOOFD):
    a, b = int(grenzen[k] * SR), int(grenzen[k + 1] * SR)
    n = b - a + XF
    m = lees(f); m = m / (np.sqrt(np.mean(m ** 2)) + 1e-9)
    stuk = m.copy()
    while len(stuk) < n:                                   # herhalen met crossfade
        r = np.linspace(0, 1, XF, dtype=np.float32)
        stuk = np.concatenate([stuk[:-XF], stuk[-XF:] * (1 - r) + m[:XF] * r, m[XF:]])
    stuk = stuk[:n].copy()
    r = np.linspace(0, 1, XF, dtype=np.float32)
    if k: stuk[:XF] *= r
    stuk[-XF:] *= 1 - r
    uit[a:a + n] += stuk[:len(uit) - a]
uit = uit[:int(eind * SR)]
uit *= 0.1 / (np.sqrt(np.mean(uit ** 2)) + 1e-9)
sf.write(H / "muziek.wav", uit, SR)
mmss = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
(H / "hoofdstukken.txt").write_text("\n".join(f"{mmss(0 if k == 0 else grenzen[k] + 0.8)} {t}" for k, (_, t, _) in enumerate(HOOFD)) + "\n", encoding="utf-8")
print(f"muziek.wav {eind:.1f} s"); print((H / "hoofdstukken.txt").read_text(encoding="utf-8"))
