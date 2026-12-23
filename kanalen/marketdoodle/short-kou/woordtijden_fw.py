"""14 dec: woordtijden.py (transformers) crashte met een segfault; zelfde uitvoer (woorden.json) met faster-whisper. <whisper-venv>/python woordtijden_fw.py"""
import json, librosa, soundfile as sf
from faster_whisper import WhisperModel
m = WhisperModel("turbo", device="cpu", compute_type="int8")
a, sr = sf.read("stem.wav", dtype="float32")
if a.ndim > 1: a = a.mean(axis=1)
uit = []
for i, (s, e, z, sc, *_) in enumerate(json.load(open("zinnen.json", encoding="utf-8"))):
    stuk = librosa.resample(a[int(s * sr):int(e * sr)], orig_sr=sr, target_sr=16000)
    for seg in m.transcribe(stuk, word_timestamps=True, beam_size=5, initial_prompt=z, language="en")[0]:
        for w in seg.words: uit.append([i, w.word.strip(), round(s + w.start, 2), round(s + w.end, 2)])
json.dump(uit, open("woorden.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("woorden:", len(uit))
