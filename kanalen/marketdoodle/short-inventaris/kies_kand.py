import sys, glob, re, soundfile as sf, librosa
from faster_whisper import WhisperModel
m = WhisperModel("turbo", device="cpu", compute_type="int8")
for p in sorted(glob.glob("kand/*.wav")):
    a, sr = sf.read(p, dtype="float32"); a = librosa.resample(a, orig_sr=sr, target_sr=16000)
    ws = [w for s in m.transcribe(a, word_timestamps=True, beam_size=5, language="en")[0] for w in s.words]
    if not ws: print(p, "niets"); continue
    d = ws[-1].end - ws[0].start; t = " ".join(w.word.strip() for w in ws)
    print(p, round(len(a) / 16000, 2), f"{len(ws) / (d / 60):.0f} wpm", t)
