"""Rekt binnen één regel twee delen apart (rond een zinsgrens uit woorden.json) en schuift alles erna op. 4 dec 2026.
  python zin_rek.py <regel> <woord-waar-deel-2-begint> <factor deel 1> <factor deel 2>"""
import json, subprocess, sys
import numpy as np, soundfile as sf
i, woord, f1, f2 = int(sys.argv[1]), sys.argv[2].lower(), float(sys.argv[3]), float(sys.argv[4])
Z = json.load(open('zinnen.json', encoding='utf-8')); W = json.load(open('woorden.json', encoding='utf-8'))
a, sr = sf.read('stem.wav', dtype='float32'); a = a.mean(axis=1) if a.ndim > 1 else a
ww = [w for w in W if w[0] == i]; k = next(j for j, w in enumerate(ww) if w[1].lower().strip('.,!?') == woord)
grens = (ww[k - 1][3] + ww[k][2]) / 2
def rek(x, f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"atempo={f:.3f}", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True)
    return np.frombuffer(r.stdout, np.float32)
z0, z1, g = int(Z[i][0] * sr), int(Z[i][1] * sr), int(grens * sr)
nieuw = np.concatenate([rek(a[z0:g], f1), rek(a[g:z1], f2)]); d = len(nieuw) / sr - (Z[i][1] - Z[i][0])
out = np.concatenate([a[:z0], nieuw, a[z1:]])
Z[i][1] = round(Z[i][1] + d, 3)
for j in range(i + 1, len(Z)): Z[j][0] = round(Z[j][0] + d, 3); Z[j][1] = round(Z[j][1] + d, 3)
sf.write('stem.wav', out, sr); json.dump(Z, open('zinnen.json', 'w', encoding='utf-8'), indent=0, ensure_ascii=False); print("regel", i, "grens", round(grens, 2), "verschil", round(d, 2), "s")
