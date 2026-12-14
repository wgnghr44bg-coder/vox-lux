import sys, numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
for f in sys.argv[1:]:
    a, sr = librosa.load(f, sr=16000)
    f0, v, _ = librosa.pyin(a, fmin=60, fmax=400, sr=sr); f0 = f0[~np.isnan(f0)]
    txt = " ".join(s.text for s in m.transcribe(a)[0])
    print(f"{f:28s} {len(a)/sr:5.1f}s  toon {np.median(f0):4.0f} Hz  variatie {np.std(f0):4.0f} Hz | {txt.strip()[:90]}")
