"""Vervangt hele regels in stem.wav door nieuw ingesproken regels (nieuw/stem.wav + nieuw/zinnen.json) en schuift de tijden
in zinnen.json op. 5 dec 2026 (verhaalcontrole V1-V4: regel + gevolg in de eerste zin). Daarna woordtijden.py opnieuw.
  python regel_vervang.py 0,4,60,78   (in dezelfde volgorde als de regels in nieuw/script.txt)"""
import json, sys
import numpy as np, soundfile as sf
idx = [int(x) for x in sys.argv[1].split(",")]
A, SR = sf.read("stem.wav", dtype="float32"); Z = json.load(open("zinnen.json", encoding="utf-8"))
N, SR2 = sf.read("nieuw/stem.wav", dtype="float32"); ZN = json.load(open("nieuw/zinnen.json", encoding="utf-8")); assert SR == SR2
for k, zn in sorted(zip(idx, ZN), key=lambda x: -x[0]):          # van achter naar voren, dan kloppen de oude tijden nog
    a, b = int(Z[k][0] * SR), int(Z[k][1] * SR); c = N[int(zn[0] * SR):int(zn[1] * SR)]
    A = np.concatenate([A[:a], c, A[b:]]); d = len(c) / SR - (Z[k][1] - Z[k][0])
    Z[k] = [Z[k][0], round(Z[k][0] + len(c) / SR, 3), zn[2], Z[k][3], Z[k][4]]
    for j in range(k + 1, len(Z)): Z[j][0] = round(Z[j][0] + d, 3); Z[j][1] = round(Z[j][1] + d, 3)
    print(k, f"{d:+.2f} s")
sf.write("stem.wav", A, SR); open("zinnen.json", "w", encoding="utf-8").write(json.dumps(Z, indent=0, ensure_ascii=False))
print("KLAAR", round(len(A) / SR, 1), "s")
