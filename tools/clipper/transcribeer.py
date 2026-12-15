"""Woorden met tijden uit een audio/video-bestand (draait in whisper-venv).

C:/Users/rane/whisper-venv/Scripts/python.exe tools/clipper/transcribeer.py <bestand> <uit.json> [--model small]
"""
import json
import os
import sys

# whisper-venv heeft zelf geen CUDA-bibliotheken: die van torch in omnivoice-venv lenen
for d in ("C:/Users/rane/omnivoice-venv/Lib/site-packages/torch/lib",):
    if os.path.isdir(d):
        os.add_dll_directory(d)
        os.environ["PATH"] = d + os.pathsep + os.environ["PATH"]

import librosa
from faster_whisper import WhisperModel

bron, uit = sys.argv[1], sys.argv[2]
naam = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "small"
audio, _ = librosa.load(bron, sr=16000, mono=True)  # array i.p.v. pad: av-fout omzeilen


def draai(device, ct):
    model = WhisperModel(naam, device=device, compute_type=ct)
    segs, inf = model.transcribe(audio, word_timestamps=True, vad_filter=True)
    return list(segs), inf


try:
    segs, inf = draai("cuda", "float16")
except Exception as e:  # GPU lukt niet: dan op de cpu (trager)
    print(f"GPU lukt niet ({e}); cpu")
    segs, inf = draai("cpu", "int8")
woorden, zinnen = [], []
for s in segs:
    zinnen.append({"van": round(s.start, 2), "tot": round(s.end, 2), "tekst": s.text.strip()})
    for w in s.words or []:
        woorden.append({"van": round(w.start, 2), "tot": round(w.end, 2), "w": w.word.strip()})
json.dump({"taal": inf.language, "zinnen": zinnen, "woorden": woorden},
          open(uit, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(woorden)} woorden, taal {inf.language}")
