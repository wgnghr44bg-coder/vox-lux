"""Luister-tool: laat Claude 'horen' wat er op de pc klinkt (of wat in een bestand zit).

Claude kan zelf niet luisteren. Dit script zet geluid om in iets wat Claude wél kan lezen:
  - een opname van het pc-geluid (alles wat uit de luidsprekers komt, ook een TikTok/YouTube in de browser)
  - een verslag: hardheid per stukje, stiltes, ritme (tikken per minuut), de noten die gespeeld worden
    (met namen als C5, F#4), herhalingen in de melodie, bas/midden/hoog, stereo
  - een geluidsbeeld (spectrogram) als PNG, dat Claude kan bekijken

Gebruik:
  python tools/luister.py opnemen --sec 62 --naam tiktok-ballen   # neemt pc-geluid op en analyseert
  python tools/luister.py bestand pad/naar/geluid.mp4                # analyseert een bestaand bestand (ook video)
Uitvoer staat in luister/<naam>/ : opname.wav, verslag.txt, noten.csv, spectrum.png
Gratis: alleen pyaudiowpatch (pip), numpy, soundfile en ffmpeg.
"""
import argparse, subprocess, sys, wave
sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
NOTEN = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def opnemen(sec, pad):
    import pyaudiowpatch as pa
    p = pa.PyAudio()
    d = p.get_default_wasapi_loopback()
    sr, ch = int(d["defaultSampleRate"]), d["maxInputChannels"]
    s = p.open(format=pa.paInt16, channels=ch, rate=sr, input=True, input_device_index=d["index"], frames_per_buffer=1024)
    print(f"Neem {sec} s op van: {d['name']} ...", flush=True)
    frames = [s.read(1024, exception_on_overflow=False) for _ in range(int(sr / 1024 * sec))]
    s.stop_stream(); s.close(); p.terminate()
    with wave.open(str(pad), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(sr); w.writeframes(b"".join(frames))


def naar_wav(bron, pad):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(bron), "-vn", "-ac", "2", "-ar", "44100", str(pad)], check=True)


def nootnaam(f):
    if f <= 0: return "-"
    m = int(round(69 + 12 * np.log2(f / 440.0)))
    return f"{NOTEN[m % 12]}{m // 12 - 1}"


def toonhoogte(x, sr):
    """Grondtoon via harmonisch product-spectrum (robuuster dan de hoogste piek)."""
    n = len(x)
    if n < 1024: return 0.0
    X = np.abs(np.fft.rfft(x * np.hanning(n), n=8192 * 2))
    hps = X.copy()
    for k in (2, 3):
        d = X[::k]; hps[:len(d)] *= d
    lo, hi = int(70 * len(X) * 2 / sr), int(2000 * len(X) * 2 / sr)
    i = lo + int(np.argmax(hps[lo:hi]))
    return i * sr / (2 * (len(X) - 1))


def analyse(wav, uit):
    y, sr = sf.read(str(wav), always_2d=True)
    links, rechts = y[:, 0], y[:, -1]
    m = y.mean(axis=1)
    duur = len(m) / sr
    hop = int(sr * 0.01); win = int(sr * 0.046)
    frames = np.lib.stride_tricks.sliding_window_view(m, win)[::hop]
    rms = np.sqrt((frames ** 2).mean(axis=1)) + 1e-9
    db = 20 * np.log10(rms)
    # spectrale flux voor aanslagen (onsets)
    spec = np.abs(np.fft.rfft(frames * np.hanning(win), axis=1))
    flux = np.r_[0, np.maximum(spec[1:] - spec[:-1], 0).sum(axis=1)]
    drempel = np.convolve(flux, np.ones(30) / 30, "same") * 1.6 + flux.mean() * 0.3
    pieken = [i for i in range(1, len(flux) - 1) if flux[i] > drempel[i] and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1] and db[i] > -50]
    ons = []
    for i in pieken:
        if not ons or i - ons[-1] >= 5: ons.append(i)  # min 50 ms tussen aanslagen
    t_ons = np.array(ons) * hop / sr

    regels = [f"Bestand: {wav}", f"Duur: {duur:.1f} s, {sr} Hz"]
    stil = db < -45
    regels.append(f"Gemiddelde hardheid: {db[~stil].mean():.1f} dB (stil {100*stil.mean():.0f}% van de tijd)" if (~stil).any() else "Alles stil: niets opgenomen?")
    # stiltes > 0,3 s
    gaten, start = [], None
    for i, s_ in enumerate(stil):
        if s_ and start is None: start = i
        if not s_ and start is not None:
            if (i - start) * hop / sr >= 0.3: gaten.append((start * hop / sr, (i - start) * hop / sr))
            start = None
    regels.append("Stiltes (>0,3 s): " + (", ".join(f"{a:.1f}s ({l:.1f}s)" for a, l in gaten) if gaten else "geen"))
    # ritme
    if len(t_ons) > 3:
        iv = np.diff(t_ons)
        regels.append(f"Aanslagen: {len(t_ons)} ({len(t_ons)/duur:.1f} per seconde), mediane afstand {np.median(iv)*1000:.0f} ms = {60/np.median(iv):.0f} per minuut")
        regels.append(f"Ritme {'strak (vaste maat, muziek)' if np.std(iv)/np.mean(iv) < 0.35 else 'onregelmatig (aanslagen volgen het beeld/botsingen)'} (spreiding {np.std(iv)/np.mean(iv):.2f})")
    # noten per aanslag
    noten = []
    for k, t in enumerate(t_ons):
        a = int(t * sr) + int(0.01 * sr); b = int(min(t_ons[k + 1] if k + 1 < len(t_ons) else t + 0.3, t + 0.3) * sr)
        f = toonhoogte(m[a:b], sr) if b - a > 1024 else 0
        lvl = 20 * np.log10(np.sqrt((m[a:b] ** 2).mean()) + 1e-9) if b > a else -99
        noten.append((t, f, nootnaam(f), lvl))
    (uit / "noten.csv").write_text("tijd_s,hz,noot,db\n" + "\n".join(f"{t:.2f},{f:.0f},{n},{l:.1f}" for t, f, n, l in noten), encoding="utf-8")
    if noten:
        namen = [n for _, _, n, _ in noten]
        tel = {}
        for n in namen: tel[n.rstrip("0123456789-")] = tel.get(n.rstrip("0123456789-"), 0) + 1
        top = sorted(tel.items(), key=lambda x: -x[1])
        regels.append("Meest gespeelde tonen: " + ", ".join(f"{n} {c}x" for n, c in top[:8]) + f"  ({len(top)} verschillende)")
        regels.append(f"Toonladder: {len(top)} tonen -> " + ("past in één toonladder (melodie)" if len(top) <= 7 else "veel tonen (akkoorden/ruis of meerdere stemmen)"))
        regels.append("Eerste 40 noten: " + " ".join(namen[:40]))
        # herhaling: zoek de langste reeks van 6+ noten die terugkomt
        seq = [n.rstrip("0123456789-") for n in namen]
        best = ""
        for L in (12, 10, 8, 6):
            for i in range(len(seq) - L):
                stuk = seq[i:i + L]
                if any(seq[j:j + L] == stuk for j in range(i + L, len(seq) - L + 1)):
                    best = f"stuk van {L} noten komt terug: {' '.join(stuk)} (eerst bij {noten[i][0]:.1f}s)"; break
            if best: break
        regels.append("Herhaling: " + (best or "geen terugkerend stuk gevonden"))
    # bas/midden/hoog en stereo
    S = np.abs(np.fft.rfft(m[: sr * min(int(duur), 60)])); fr = np.fft.rfftfreq(len(m[: sr * min(int(duur), 60)]), 1 / sr)
    tot = S.sum() + 1e-9
    regels.append("Klankkleur: bas (<250 Hz) {:.0f}%, midden {:.0f}%, hoog (>4 kHz) {:.0f}%".format(
        100 * S[fr < 250].sum() / tot, 100 * S[(fr >= 250) & (fr <= 4000)].sum() / tot, 100 * S[fr > 4000].sum() / tot))
    cor = np.corrcoef(links, rechts)[0, 1] if np.std(links) > 0 and np.std(rechts) > 0 else 1
    regels.append(f"Stereo: {'mono (links = rechts)' if cor > 0.98 else 'echt stereo, geluid beweegt links/rechts'} (samenhang {cor:.2f})")
    # hardheid per 5 s
    regels.append("Hardheid per 5 s: " + " ".join(f"{int(s)}s:{db[int(s*sr/hop):int((s+5)*sr/hop)].mean():.0f}" for s in np.arange(0, duur, 5)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-lavfi",
                    "showspectrumpic=s=1600x600:legend=1:scale=log:fscale=log:stop=8000", str(uit / "spectrum.png")], check=False)
    tekst = "\n".join(regels)
    (uit / "verslag.txt").write_text(tekst, encoding="utf-8")
    print(tekst)
    print(f"\nKlaar: {uit}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("opnemen"); o.add_argument("--sec", type=float, default=30); o.add_argument("--naam", default="opname")
    b = sub.add_parser("bestand"); b.add_argument("pad"); b.add_argument("--naam")
    a = ap.parse_args()
    naam = a.naam or Path(getattr(a, "pad", "opname")).stem
    uit = ROOT / "luister" / naam; uit.mkdir(parents=True, exist_ok=True)
    wav = uit / "opname.wav"
    if a.cmd == "opnemen": opnemen(a.sec, wav)
    else: naar_wav(a.pad, wav)
    analyse(wav, uit)


if __name__ == "__main__":
    sys.exit(main())
