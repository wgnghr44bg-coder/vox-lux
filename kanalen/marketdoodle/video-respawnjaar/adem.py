"""19 dec (verbruik-wachter, account nieuw): +EXTRA s stilte vóór elke zin (ademruimte), zodat de lange video >= 18 min is.
Schuift zinnen.json en woorden.json mee. Originelen blijven als *.voor-adem.
  python adem.py [extra=0.12]"""
import json, shutil, sys
from pathlib import Path
import numpy as np, soundfile as sf
H = Path(__file__).parent; X = float(sys.argv[1]) if len(sys.argv) > 1 else 0.12
for n in ("stem.wav", "zinnen.json", "woorden.json"):
    b = H / (n + ".voor-adem")
    if not b.exists(): shutil.copy(H / n, b)
A, SR = sf.read(H / "stem.wav.voor-adem", dtype="float32")
Z = json.load(open(H / "zinnen.json.voor-adem", encoding="utf-8"))
W = json.load(open(H / "woorden.json.voor-adem", encoding="utf-8"))
stil = np.zeros((int(X * SR),) + A.shape[1:], np.float32)
delen, vorig = [], 0
for i, z in enumerate(Z):
    if i == 0: continue
    knip = int(z[0] * SR); delen += [A[vorig:knip], stil]; vorig = knip
delen.append(A[vorig:])
sf.write(H / "stem.wav", np.concatenate(delen), SR)
for i, z in enumerate(Z): z[0] = round(z[0] + X * i, 3); z[1] = round(z[1] + X * i, 3)
for w in W: w[2] = round(w[2] + X * w[0], 2); w[3] = round(w[3] + X * w[0], 2)
(H / "zinnen.json").write_text(json.dumps(Z, indent=0, ensure_ascii=False), encoding="utf-8")
(H / "woorden.json").write_text(json.dumps(W, indent=0, ensure_ascii=False), encoding="utf-8")
print("KLAAR laatste zin eindigt", Z[-1][1], "s; EIND", round(Z[-1][1] + 2, 1), "s =", round((Z[-1][1] + 2) / 60, 2), "min")
