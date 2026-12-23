"""6 dec: (1) 'knip': stem.wav per regel naar voice/z<i>.wav; (2) 'bouw': stem.wav + zinnen.json opnieuw uit voice/z<i>.wav (zelfde pauzes als stem.py).
  python bouw_stem.py knip | bouw"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
H = Path(__file__).parent; V = H / "voice"; V.mkdir(exist_ok=True)
regels = [r.split("|", 2) for r in (H / "script.txt").read_text(encoding="utf-8").splitlines() if r.strip() and not r.startswith("#")]
if sys.argv[1] == "knip":
    A, SR = sf.read(H / "stem.wav", dtype="float32"); Z = json.load(open(H / "zinnen.json", encoding="utf-8"))
    for i, z in enumerate(Z): sf.write(V / f"z{i}.wav", A[int(z[0] * SR):int(z[1] * SR)], SR)
    print("geknipt", len(Z)); sys.exit()
SR = sf.info(V / "z0.wav").samplerate
clips = []
for i in range(len(regels)):
    c, sr = sf.read(V / f"z{i}.wav", dtype="float32"); assert sr == SR
    if c.ndim > 1: c = c.mean(axis=1)
    # 18 dec: stiltes binnen een regel (tussen zinnen) max 0.2 s, zodat de short onder 42 s blijft
    st = np.abs(c) < 0.004; uit = []; k = 0
    while k < len(c):
        if st[k]:
            j = k
            while j < len(c) and st[j]: j += 1
            uit.append(c[k:k + int(0.2 * SR)] if 0 < k and j < len(c) and j - k >= int(0.27 * SR) and regels[i][0] == "N" else c[k:j]); k = j
        else:
            j = k
            while j < len(c) and not st[j]: j += 1
            uit.append(c[k:j]); k = j
    clips.append(np.concatenate(uit))
t = 0.15; delen = [np.zeros(int(t * SR), np.float32)]; tijden = []
for k, ((sp, sc, z), c) in enumerate(zip(regels, clips)):
    tijden.append([round(t, 3), round(t + len(c) / SR, 3), z, sc, sp])
    p = 0.15 if k + 1 < len(regels) and regels[k + 1][0] != sp else 0.18   # 7 dec: korter (short onder 42 s)
    if z.endswith("?") and sp == "N": p = 0.6
    if k + 1 == len(regels): p = 1.2
    delen += [c, np.zeros(int(p * SR), np.float32)]; t += len(c) / SR + p
sf.write(H / "stem.wav", np.concatenate(delen), SR)
(H / "zinnen.json").write_text(json.dumps(tijden, indent=0, ensure_ascii=False), encoding="utf-8")
print("KLAAR", round(t, 1), "s")
