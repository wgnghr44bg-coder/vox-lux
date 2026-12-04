"""Rekt hele regels (één spreker) met ffmpeg atempo (toonhoogte gelijk) en schuift de tijden in zinnen.json op.
Voor korte personage-zinnen die de stemgenerator niet trager wil inspreken (tempowachter). 4 dec 2026, lange video.
  python regel_rek.py "2:0.75,9:0.66,..."   (factor < 1 = trager)"""
import json, subprocess, sys
import numpy as np, soundfile as sf
F = dict((int(a), float(b)) for a, b in (x.split(':') for x in sys.argv[1].split(',') if x))
Z = json.load(open('zinnen.json', encoding='utf-8')); a, sr = sf.read('stem.wav', dtype='float32')
a = a.mean(axis=1) if a.ndim > 1 else a
uit = [a[:int(Z[0][0] * sr)]]; t = Z[0][0]; nZ = []
for i, z in enumerate(Z):
    seg = a[int(z[0] * sr):int(z[1] * sr)]
    if i in F:
        r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"atempo={F[i]:.3f}",
                            "-f", "f32le", "-ar", str(sr), "-ac", "1", "-"], input=seg.astype(np.float32).tobytes(), capture_output=True)
        seg = np.frombuffer(r.stdout, np.float32)
    nZ.append([round(t, 3), round(t + len(seg) / sr, 3), *z[2:]]); uit.append(seg); t += len(seg) / sr
    gat = a[int(z[1] * sr):int(Z[i + 1][0] * sr) if i + 1 < len(Z) else len(a)]; uit.append(gat); t += len(gat) / sr
sf.write('stem.wav', np.concatenate(uit), sr); json.dump(nZ, open('zinnen.json', 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
print("geregen:", sorted(F), "->", round(t, 1), "s")
