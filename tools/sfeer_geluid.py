"""Geluid voor het slaapgeluid-kanaal (15 dec 2026): lagen echte opnames over elkaar, naadloos.

Recept (JSON):
{
  "duur": 180,                         # seconden uit
  "doel_lufs": -16,
  "lagen": [
    {"bestand": "regen.wav", "van": 140, "tot": 320, "db": 0, "loop": true},
    {"bestand": "onweer.wav", "start": 25, "db": 2},                         # eenmalig, vanaf 25 s
    {"bestand": "~/vox-lux-geluiden/open-haard.mp3", "db": -14, "loop": true, "kruis": 1.5}
  ]
}
loop=true: het stuk wordt herhaald met een overvloeiing (kruis, standaard 8 s), zodat je geen naad hoort.
Het geheel krijgt 3 s infaden en 5 s uitfaden (--geen-fade voor een loop-blok van de lange versie).
Gebruik: python tools/sfeer_geluid.py recept.json uit.wav [--geen-fade]
"""
import json, os, subprocess, sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000


def lees(pad):
    pad = os.path.expanduser(pad)
    if not pad.lower().endswith(".wav") or sf.info(pad).samplerate != SR:
        tmp = Path(os.environ.get("TEMP", ".")) / ("sfeer_" + Path(pad).stem + ".wav")
        subprocess.run([FF, "-v", "error", "-y", "-i", pad, "-ar", str(SR), "-ac", "2", str(tmp)], check=True)
        pad = str(tmp)
    x, _ = sf.read(pad, always_2d=True)
    return x[:, :2] if x.shape[1] >= 2 else np.repeat(x, 2, 1)


def herhaal(stuk, n, kruis):
    k = int(kruis * SR)
    if len(stuk) >= n: return stuk[:n]
    up = np.linspace(0, 1, k)[:, None] ** 0.5; down = np.linspace(1, 0, k)[:, None] ** 0.5   # gelijke kracht
    uit = stuk.copy()
    while len(uit) < n:
        uit[-k:] = uit[-k:] * down + stuk[:k] * up
        uit = np.concatenate([uit, stuk[k:]])
    return uit[:n]


def filter_laag(x, laag):
    """ASMR-zacht (eigenaar 15 dec: regen "niet rustgevend"): scherpe hoge tonen weg, warm maken."""
    from scipy.signal import butter, sosfiltfilt
    if laag.get("hoog_weg"): x = sosfiltfilt(butter(2, laag["hoog_weg"], "low", fs=SR, output="sos"), x, axis=0)
    if laag.get("laag_weg"): x = sosfiltfilt(butter(2, laag["laag_weg"], "high", fs=SR, output="sos"), x, axis=0)
    return x


def korrels(bronnen, n, dichtheid, seed, lengte=(0.4, 1.6)):
    """Geluid dat nooit herhaalt: knipt de opnames in korrels (vuur 0,4-1,6 s; regen 6-14 s) en legt ze willekeurig over elkaar."""
    rng = np.random.default_rng(seed); uit = np.zeros((n, 2)); t = 0
    while t < n:
        b = bronnen[rng.integers(len(bronnen))]; L = min(len(b) - 1, int(rng.uniform(*lengte) * SR))
        s = rng.integers(0, len(b) - L); k = b[s:s + L] * np.hanning(L)[:, None] * rng.uniform(*((0.9, 1.0) if lengte[0] > 2 else (0.6, 1.0)))  # regen: gelijkmatig
        if rng.random() < 0.5: k = k[:, ::-1]                            # links/rechts wisselen
        e = min(n, t + L); uit[t:e] += k[: e - t]
        t += int(L / dichtheid * rng.uniform(0.6, 1.4))
    return uit


def donder_clips(laag, basis):
    """Knipt uit elke donderopname een stuk van 14 s rond de luidste klap (piek op 4 s). Elke flits krijgt zo een andere donder."""
    clips = []
    for p in laag["bestanden"]:
        p = p if p.startswith("~") or os.path.isabs(p) else str(basis / p)
        x = filter_laag(lees(p), laag); e = (x ** 2).mean(1); w = SR // 4
        e = e[: len(e) // w * w].reshape(-1, w).mean(1)
        orde = np.argsort(e)[::-1]; gekozen = []
        for i in orde:                                   # tot 3 klappen per bestand, minstens 20 s uit elkaar
            if len(gekozen) >= 3 or e[i] < e[orde[0]] * 0.15: break
            if all(abs(i - j) * 0.25 > 20 for j in gekozen): gekozen.append(i)
        for i in gekozen:
            s0 = max(0, i * w - 4 * SR); c = x[s0:s0 + 14 * SR].copy()
            if len(c) < 6 * SR: continue
            f = int(0.5 * SR); c[:f] *= np.linspace(0, 1, f)[:, None]; c[-3 * SR:] *= np.linspace(1, 0, 3 * SR)[:, None]
            clips.append(c / (np.sqrt((c ** 2).mean()) + 1e-9))
    return clips


def maak(recept, basis, uit, fade=True, seed_extra=0, donder_tijden=None, eq=None):
    """Maakt één stuk geluid. donder_tijden: momenten (s) waar een donderklap moet pieken (past bij de bliksem in beeld).
    eq: vaste klankcorrectie (lijst dB per terts) zodat alle blokken van een lange video precies gelijk klinken.
    Geeft de gebruikte eq terug."""
    n = int(recept["duur"] * SR); mix = np.zeros((n, 2)); na = np.zeros((n, 2))
    for laag in recept["lagen"]:
        if laag.get("na_gelijkmatig"):
            # donder (eigenaar 15 dec: "de donder heel zacht"): pas NA compressor/loudnorm erbij, anders wordt hij platgedrukt
            x = filter_laag(lees(laag["bestand"] if os.path.isabs(os.path.expanduser(laag["bestand"])) or laag["bestand"].startswith("~")
                                 else str(basis / laag["bestand"])), laag)
            x = x[int(laag.get("van", 0) * SR): int(laag["tot"] * SR) if "tot" in laag else None]
            s = int(laag.get("start", 0) * SR); x = x[: n - s]; na[s:s + len(x)] += x
            continue
        if laag.get("donders"):
            clips = donder_clips(laag, basis); rng = np.random.default_rng(77 + seed_extra)
            for t in (donder_tijden or []):
                c = clips[rng.integers(len(clips))] * rng.uniform(0.7, 1.0); s = int((t - 4) * SR)
                if s < 0 or s >= n: continue
                c = c[: n - s]; na[s:s + len(c)] += c
            continue
        paden = laag["bestand"] if isinstance(laag["bestand"], list) else [laag["bestand"]]
        paden = [p if p.startswith("~") or os.path.isabs(p) else str(basis / p) for p in paden]
        g = 10 ** (laag.get("db", 0) / 20)
        if laag.get("korrels"):
            bronnen = [filter_laag(lees(p), laag) for p in paden]
            bronnen = [b / (np.sqrt((b ** 2).mean()) + 1e-9) * 0.1 for b in bronnen]   # gelijk volume per bron
            mix += korrels(bronnen, n, laag.get("dichtheid", 2.5), laag.get("seed", 1) + seed_extra, laag.get("korrel_s", (0.4, 1.6))) * g
            continue
        x = filter_laag(lees(paden[0]), laag)
        x = x[int(laag.get("van", 0) * SR): int(laag["tot"] * SR) if "tot" in laag else None]
        if laag.get("loop"):
            if seed_extra:                                  # elk blok begint op een andere plek in de opname
                k = int(np.random.default_rng(seed_extra).uniform(0, len(x))); x = np.concatenate([x[k:], x[:k]])
            mix += herhaal(x, n, laag.get("kruis", 8)) * g
        else:
            s = int(laag.get("start", 0) * SR); x = x[: n - s]; mix[s:s + len(x)] += x * g
    if fade:
        a, b = int(3 * SR), int(5 * SR)
        mix[:a] *= np.linspace(0, 1, a)[:, None]; mix[-b:] *= np.linspace(1, 0, b)[:, None]
    tmp = uit + ".ruw.wav"; sf.write(tmp, (mix / max(1, np.abs(mix).max())).astype(np.float32), SR, subtype="FLOAT")
    del mix
    lufs = recept.get("doel_lufs", -16); af = []
    sys.path.insert(0, str(Path(__file__).parent)); import geluid_meten as gm
    if eq is None and recept.get("profiel"):
        # klank afstemmen op een groot kanaal (tools/geluid_meten.py --profiel): verschil per terts, afgevlakt, max +-10 dB
        doel = json.load(open(basis / recept["profiel"], encoding="utf-8"))
        if recept.get("profiel_bron"): doel_db = next(m for m in doel["metingen"] if recept["profiel_bron"] in m["bestand"])["terts"]
        else: doel_db = doel["db"]
        wij = gm.meet(tmp)["terts"]; vers = np.convolve(np.array(doel_db) - np.array(wij), [0.25, 0.5, 0.25], "same")
        eq = np.clip(vers - np.median(vers), -10, 10).round(1).tolist()
    if eq:
        af.append("firequalizer=gain_entry='" + ";".join(f"entry({f:.0f},{g:.1f})" for f, g in zip(gm.TERTS, eq)) + "'")
    if recept.get("gelijkmatig", True):
        # grote kanalen: LRA 0,4-3 LU, geen uitschieters (geen harde donder, geen scherpe knallen)
        af.append("acompressor=threshold=-40dB:ratio=4:attack=15:release=600:makeup=1")
    af.append(f"loudnorm=I={lufs}:TP=-3:LRA=3")
    subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-af", ",".join(af), "-ar", str(SR), uit], check=True)
    if np.abs(na).max() > 0:
        # donderlaag: zijn luidste momenten (piek-RMS over 1 s) komen "donder_db" boven het gemiddelde van de rest
        bed, _ = sf.read(uit, always_2d=True); bed = bed[:n]; na = na[:len(bed)]; w = SR
        def rms_piek(y): e = (y ** 2).mean(1); e = e[: len(e) // w * w].reshape(-1, w).mean(1); return np.sqrt(e.max())
        doel_piek = np.sqrt((bed[SR * 5:-SR * 5] ** 2).mean()) * 10 ** (recept.get("donder_db", 8) / 20)
        bed = bed + na * (doel_piek / rms_piek(na))
        sf.write(tmp, bed.astype(np.float32), SR, subtype="FLOAT"); del bed
        subprocess.run([FF, "-v", "error", "-y", "-i", tmp, "-af", "alimiter=limit=0.5:attack=20:release=300:level=false",
                        "-ar", str(SR), uit], check=True)
    os.remove(tmp)
    return eq


def main():
    recept = json.load(open(sys.argv[1], encoding="utf-8")); basis = Path(sys.argv[1]).parent
    maak(recept, basis, sys.argv[2], fade="--geen-fade" not in sys.argv, donder_tijden=recept.get("donder_tijden"))
    print("klaar:", sys.argv[2], f"({recept['duur']} s, {recept.get('doel_lufs', -16)} LUFS)")


if __name__ == "__main__":
    main()
