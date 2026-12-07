"""Kiest per zin uit voice/kand/z<i>_<p>.wav de variant die Whisper goed hoort en het meeste toonbereik heeft (stemwachter-eisen).
  <whisper-venv>/python kies_stem.py"""
import re, glob, shutil, numpy as np, soundfile as sf, librosa
from pathlib import Path
from faster_whisper import WhisperModel
H = Path(__file__).parent; m = WhisperModel("small.en", device="cpu", compute_type="int8")
DOEL = {8: "at 11 pm a rocket only 3 dollars left", 0: "at midnight you get a billion dollars one cent left by next midnight and you lose everything you bought", 1: "then start shopping now", 3: "sold to you young man", 7: "im the coach now", 10: "oh no", 11: "quick spend the new billion volcano or submarine or you lose it all"}
MAXLEN = {11: 5.2, 0: 6.6, 8: 4.2}
def norm(s): return re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ").replace("$", "").replace("eight", "8").replace("fifty", "50").replace("i'm", "im").replace("p.m.", "pm").replace("eleven", "11").replace("three", "3")).split()
import sys
for i, doel in DOEL.items():
    if len(sys.argv) > 1 and str(i) not in sys.argv[1:]: continue
    best = None
    for f in sorted(glob.glob(str(H / f"voice/kand/z{i}_*.wav"))):
        a, sr = sf.read(f, dtype="float32"); a16 = librosa.resample(a, orig_sr=sr, target_sr=16000)
        g = " ".join(s.text for s in m.transcribe(a16, beam_size=5)[0]); mis = [w for w in norm(doel) if w not in norm(g)]
        f0, _, _ = librosa.pyin(a16, fmin=70, fmax=600, sr=16000); f0 = f0[~np.isnan(f0)]
        b = float(np.percentile(f0, 95) - np.percentile(f0, 5)) if len(f0) >= 5 else 0; gem = float(np.median(f0)) if len(f0) >= 5 else 0
        ok = not mis and gem <= 300 and len(a) / sr < MAXLEN.get(i, 2.8) and (b >= (110 if len(norm(doel)) >= 3 else 40))
        print(i, Path(f).name, f"'{g.strip()}'", f"bereik {b:.0f} gem {gem:.0f}", "OK" if ok else "")
        if ok and (best is None or b > best[0]): best = (b, f)
    if best: shutil.copy(best[1], H / f"voice/z{i}.wav"); print("GEKOZEN", i, Path(best[1]).name)
    else: print("GEEN GOEDE VARIANT", i)
