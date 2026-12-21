"""18 dec: regels opnieuw inspreken met een eigen tempo PER ZIN (tempowachter: lijst-zin te traag, uitroepen te snel).
  <omnivoice-venv>/python gen_zinnen.py <regel>:<f_zin1>[,<f_zin2>...][:<seed-extra>] ..."""
import sys, re, os
from pathlib import Path
ROOT = Path(r"C:/Users/rane/Documents/vox-lux-routine")
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "audio_engine"))
import numpy as np, soundfile as sf, b1
from voice import omnivoice_engine as ov
from voice.batch_generator import edge_fade, trim
from voice.voice_config import VoiceConfig
H = Path(__file__).parent; inst = b1.standaard(); SR = ov.SR
src = (H / "stem.py").read_text(encoding="utf-8"); STEM = eval(src[src.index("STEM = {") + 7: src.index("}", src.index("STEM = {")) + 1])
regels = [r.split("|", 2) for r in (H / "script.txt").read_text(encoding="utf-8").splitlines() if r.strip() and not r.startswith("#")]
for arg in sys.argv[1:]:
    d = arg.split(":"); k = int(d[0]); fs = [float(x) for x in d[1].split(",")]; ex = int(d[2]) if len(d) > 2 else 0
    sp, sc, z = regels[k]; v, spd = STEM[sp]
    zinnen_ = [z] if sp != "N" and not os.environ.get("SPLIT") else [x for x in re.split(r'(?<=[.!?])\s+(?=["A-Z0-9])', z) if x.strip()]
    stukken = []
    for q, zz in enumerate(zinnen_):
        f = fs[min(q, len(fs) - 1)]
        cfg = VoiceConfig(voice=v, speed=spd * f, seed=23, num_step=inst["model"]["num_step"], guidance_scale=inst["model"]["guidance_scale"], denoise=inst["model"]["denoise"])
        c = edge_fade(trim(ov.speak([zz], cfg, seed=100 * k + 10 * q + 3 + ex)[0], SR), SR); stukken.append(c)
        print(k, q, sp, round(len(c) / SR, 2), f"{len(zz.split()) / (len(c) / SR / 60):.0f} w/min", flush=True)
    c = stukken[0]
    for st in stukken[1:]: c = np.concatenate([c, np.zeros(int((0.28 if sp == "N" else 0.24) * SR), np.float32), st])
    sf.write(H / "voice" / f"z{k}.wav", c, SR)
