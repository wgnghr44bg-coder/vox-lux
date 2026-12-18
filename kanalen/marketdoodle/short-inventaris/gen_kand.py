"""18 dec: kandidaten voor één personage-regel (verschillende seeds/tempo) -> kand/k<regel>_<n>.wav"""
import sys
from pathlib import Path
ROOT = Path(r"C:/Users/rane/Documents/vox-lux-routine")
sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "audio_engine"))
import soundfile as sf, b1
from voice import omnivoice_engine as ov
from voice.batch_generator import edge_fade, trim
from voice.voice_config import VoiceConfig
H = Path(__file__).parent; inst = b1.standaard(); SR = ov.SR
src = (H / "stem.py").read_text(encoding="utf-8"); STEM = eval(src[src.index("STEM = {") + 7: src.index("}", src.index("STEM = {")) + 1])
regels = [r.split("|", 2) for r in (H / "script.txt").read_text(encoding="utf-8").splitlines() if r.strip() and not r.startswith("#")]
k = int(sys.argv[1]); sp, sc, z = regels[k]; v, spd = STEM[sp]; n = 0
for f in (0.9, 0.8):
    for sd in range(5):
        cfg = VoiceConfig(voice=v, speed=spd * f, seed=23, num_step=inst["model"]["num_step"], guidance_scale=inst["model"]["guidance_scale"], denoise=inst["model"]["denoise"])
        c = edge_fade(trim(ov.speak([z], cfg, seed=700 + 13 * sd)[0], SR), SR)
        sf.write(H / "kand" / f"k{k}_{n}.wav", c, SR); print(k, n, f, round(len(c) / SR, 2), flush=True); n += 1
