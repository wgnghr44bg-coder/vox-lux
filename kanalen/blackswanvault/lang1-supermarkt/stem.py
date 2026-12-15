"""Lange video supermarkt-trucs (15 dec 2026): script.txt ({img:..}-regels = cues) inspreken met de eigen stem van de eigenaar (OmniVoice, lokaal).
Schrijft voice.wav/voice.mp3 + voice-times.tsv (#, start, end, image, text) voor tools/stokpop/woorden.py.
  python stem.py [--opnieuw 3,5] [--seed N]"""
import sys, subprocess
from pathlib import Path
ROOT = Path(r"C:/Users/rane/Documents/vox-lux-routine")
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "audio_engine"))
import numpy as np, soundfile as sf
import b1
from voice import omnivoice_engine as ov
from voice.batch_generator import edge_fade, trim
from voice.voice_config import VoiceConfig
H = Path(__file__).parent; SR = ov.SR
inst = b1.standaard()
STEM = sys.argv[sys.argv.index("--stem") + 1] if "--stem" in sys.argv else "eigen-stem-money"   # eigenaar 14 dec: eigen stem
cfg = VoiceConfig(voice=STEM, speed=1.0, seed=23, num_step=inst["model"]["num_step"],
                  guidance_scale=inst["model"]["guidance_scale"], denoise=inst["model"]["denoise"])
RUW = [r.strip() for r in (H / "script.txt").read_text(encoding="utf-8").splitlines() if r.strip()]
zinnen, CUES, _c = [], [], ""
for r in RUW:
    if r.startswith("{img:"): _c = r[5:-1]; continue
    zinnen.append(r); CUES.append(_c); _c = ""
HFD, _h = [], ""
for c in CUES:
    if c: _h = c.split("-")[0]
    HFD.append(_h)   # hoofdstuk per zin: nieuw hoofdstuk = 1,2 s stilte (muziekwissel)
extra = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 0
opnieuw = {int(x) for x in sys.argv[sys.argv.index("--opnieuw") + 1].split(",")} if "--opnieuw" in sys.argv else None
KL = H / f"stem-{STEM}"; KL.mkdir(exist_ok=True)
clips = []
for i, z in enumerate(zinnen, 1):
    f = KL / f"{i:02d}.wav"
    if f.exists() and not (opnieuw and i in opnieuw):
        clips.append(sf.read(f, dtype="float32")[0]); continue
    for p in range(6):
        c = edge_fade(trim(ov.speak([z], cfg, seed=23 + i + 100 * p + extra)[0], SR), SR)
        d = len(c) / SR
        if d >= 0.3 and len(z.split()) / (d / 60) <= 210: break
    sf.write(f, c, SR); clips.append(c); print(f"{i}/{len(zinnen)}", flush=True)
t = 0.6; delen = [np.zeros(int(t * SR), np.float32)]; rij = ["#\tstart\tend\timage\ttext"]
for k, (z, c) in enumerate(zip(zinnen, clips), 1):
    rij.append(f"{k}\t{t:.2f}\t{t + len(c) / SR:.2f}\t{CUES[k - 1]}\t{z}")
    p = 1.2 if k == len(zinnen) else (1.2 if HFD[k] != HFD[k - 1] else (0.55 if z.endswith("?") else 0.3))
    delen += [c, np.zeros(int(p * SR), np.float32)]; t += len(c) / SR + p
sf.write(H / "voice.wav", np.concatenate(delen), SR)
(H / "voice-times.tsv").write_text("\n".join(rij) + "\n", encoding="utf-8")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(H / "voice.wav"), "-b:a", "128k", str(H / "voice.mp3")], check=True)
print(f"KLAAR {t:.1f} s, {sum(len(z.split()) for z in zinnen) / (t / 60):.0f} woorden/min")
