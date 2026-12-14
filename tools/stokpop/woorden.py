"""Woordtijden voor ondertitels + STEMCONTROLE (14 dec 2026).
Gebruik:  C:/Users/rane/whisper-venv/Scripts/python.exe tools/stokpop/woorden.py <map>
Leest <map>/voice.mp3 + voice-times.tsv, schrijft <map>/woorden.json: [[regel, woord, start, eind], ...]
Optioneel <map>/weergave.txt met regels 'gesproken => getoond' (bv. 'fifteen thirty-six => 1536').
Stemcontrole: per regel moet Whisper >= 80% van de woorden horen, anders exit 2 (stem opnieuw maken)."""
import sys, json, re, subprocess, difflib
from pathlib import Path
import numpy as np
from faster_whisper import WhisperModel

M = Path(sys.argv[1])
rows = [l.split("\t") for l in (M / "voice-times.tsv").read_text(encoding="utf-8").splitlines()[1:] if l.strip()]
regels = [(int(r[0]), float(r[1]), float(r[2]), r[4].strip()) for r in rows]
weer = []
if (M / "weergave.txt").exists():
    for l in (M / "weergave.txt").read_text(encoding="utf-8").splitlines():
        if "=>" in l: a, b = l.split("=>"); weer.append((a.strip(), b.strip()))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(M / "voice.mp3"), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
model = WhisperModel("small.en", device="cpu", compute_type="int8")
segs, _ = model.transcribe(audio, word_timestamps=True, language="en")
gehoord = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
uit, fouten = [], []
for nr, a, b, tekst in regels:
    toon = tekst
    for x, y in weer: toon = toon.replace(x, y)
    sw = tekst.split(); tw = toon.split()
    hier = [g for g in gehoord if a - 0.3 <= g[1] <= b + 0.3]
    sm = difflib.SequenceMatcher(a=[norm(w) for w in sw], b=[g[0] for g in hier], autojunk=False)
    tijd = [None] * len(sw); hit = 0
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): tijd[blk.a + k] = (hier[blk.b + k][1], hier[blk.b + k][2]); hit += 1
    sm2 = difflib.SequenceMatcher(a=[norm(w) for w in tw], b=[g[0] for g in hier], autojunk=False)
    hit2 = sum(blk.size for blk in sm2.get_matching_blocks())   # whisper schrijft getallen als cijfers: 1536 = fifteen thirty-six
    if max(hit / len(sw), hit2 / len(tw)) < 0.8: fouten.append(f"regel {nr}: Whisper hoort {hit}/{len(sw)} woorden: '{tekst}' vs '{' '.join(g[0] for g in hier)}'")
    for k in range(len(sw)):   # ontbrekende tijden invullen tussen buren
        if tijd[k] is None:
            vorig = next((tijd[j][1] for j in range(k - 1, -1, -1) if tijd[j]), a); volg = next((tijd[j][0] for j in range(k + 1, len(sw)) if tijd[j]), b)
            tijd[k] = (vorig, max(vorig + 0.05, volg))
    # gesproken woorden -> getoonde woorden (aantal kan verschillen: verdeel de tijd)
    if len(tw) == len(sw): paren = [(tw[k], *tijd[k]) for k in range(len(sw))]
    else:
        t0, t1 = tijd[0][0], tijd[-1][1]; st = (t1 - t0) / len(tw); paren = [(tw[k], t0 + k * st, t0 + (k + 1) * st) for k in range(len(tw))]
    uit += [[nr, w, round(s, 2), round(e, 2)] for w, s, e in paren]
(M / "woorden.json").write_text(json.dumps(uit, ensure_ascii=False), encoding="utf-8")
if fouten: print("STEM: FOUT", *fouten, sep="\n  "); sys.exit(2)
print(f"STEM: GOED ({len(uit)} woorden, alle regels verstaanbaar)")
