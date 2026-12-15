"""Gelijkwachter (eigenaar 2 dec 2026: "dat niet teveel lijkt op de andere qua beelden ... en dat hij ook andere scenes maakt
als ze teveel op de andere lijken" + "geld voor alles tiktok en youtube" + "alle kanalen").

Vergelijkt de beelden van een NIEUWE video met de beeldbank van alle eerdere video's van HETZELFDE kanaal (CLIP ViT-L/14,
lokaal op de pc). Per scène (shot) één beeld; lijkt een scène te veel op een scène uit een eerdere video, dan staat hij in
GELIJKWACHTER.md met de video en het tijdstip waar hij op lijkt, plus een vel gelijk.jpg (links nieuw, rechts oud).

Kanalen: doodle, blackswan, how, oddtowns, sleep, history. Beeldbank: kanalen/beeldbank/<kanaal>/<naam>.npz (+ <naam>.jpg met kleine
plaatjes voor het vel). Invoer: een .mp4 of een map met beelden (Sleep: stories/<map>/afbeeldingen).

  python tools/gelijkwachter.py check  <kanaal> <mp4|beeldmap> --map <videomap> [--naam <naam>]
        -> schrijft <videomap>/GELIJKWACHTER.md ("**N fouten**", de poort leest dat) en <videomap>/gelijk.jpg;
           laatste regel GELIJK: GOED of GELIJK: TE GELIJK (exit 1). Fout = scènes die opnieuw moeten (ander decor,
           andere plek, andere camerahoek/compositie, andere kleuren), daarna opnieuw renderen en opnieuw checken.
  python tools/gelijkwachter.py bewaar <kanaal> <mp4|beeldmap> --naam <naam>     # na de upload: in de beeldbank zetten
  python tools/gelijkwachter.py lijst  [kanaal]                                  # wat zit er in de beeldbank

Draai met de venv die torch heeft: C:/Users/rane/omnivoice-venv/Scripts/python.exe (de gewone python heeft geen torch).
Drempels in DREMPELS hieronder; afgesteld op 2 dec 2026 (zie GELIJKWACHTER-IJK in kanalen/beeldbank/README.md).
"""
import argparse, json, re, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

HIER = Path(__file__).resolve().parent
BANK = HIER.parent / "kanalen" / "beeldbank"
KANALEN = ("doodle", "blackswan", "how", "oddtowns", "sleep", "history", "nightsleep")  # nightsleep = Old Night Sleep (15 dec)
# per kanaal: (scène telt als 'te gelijk' vanaf deze CLIP-gelijkenis, max. aandeel te gelijke scènes, 'kopie'-grens)
DREMPELS = json.loads((BANK / "drempels.json").read_text(encoding="utf-8")) if (BANK / "drempels.json").exists() else {}
STANDAARD = {"scene": 0.93, "max_aandeel": 0.20, "kopie": 0.975}
MAX_SCENES = 150
DUIM = 160                       # breedte van de plaatjes op het vel

_clip = None


def model():
    global _clip
    if _clip is None:
        import torch
        from transformers import CLIPModel, CLIPProcessor
        dev = "cuda" if torch.cuda.is_available() and not (Path.home() / "gpu-bezet.lock").exists() else "cpu"
        m = CLIPModel.from_pretrained("openai/clip-vit-large-patch14").eval().to(dev)
        _clip = (m, CLIPProcessor.from_pretrained("openai/clip-vit-large-patch14"), dev)
    return _clip


def inbedden(beelden):
    import torch
    m, proc, dev = model()
    uit = []
    for i in range(0, len(beelden), 16):
        with torch.no_grad():
            x = proc(images=beelden[i:i + 16], return_tensors="pt").to(dev)
            e = m.get_image_features(**x)
            if not torch.is_tensor(e):           # transformers 5 geeft een object terug
                e = getattr(e, "image_embeds", None) if getattr(e, "image_embeds", None) is not None else e.pooler_output
                if e.shape[-1] != m.config.projection_dim:
                    e = m.visual_projection(e)
            e = e / e.norm(dim=-1, keepdim=True)
        uit.append(e.float().cpu().numpy())
    return np.concatenate(uit) if uit else np.zeros((0, 768), np.float32)


def _duur(video):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                                    capture_output=True, text=True).stdout.strip())
    except Exception:
        return 0.0


def scenes(video):
    """Elke 1,5 s een beeld (scènedetectie miste bij getekende shorts met glijdende camera te veel), max MAX_SCENES."""
    d = _duur(video)
    stap = max(1.5, d / MAX_SCENES)
    return [round(0.75 + i * stap, 2) for i in range(int((d - 0.75) / stap) + 1)] or [d / 2]


def beelden_uit(bron):
    """-> (lijst PIL-beelden, lijst labels) uit een mp4 (één per scène) of een map met beelden."""
    from PIL import Image
    p = Path(bron)
    if p.is_dir():
        paden = sorted(x for x in p.iterdir() if x.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
        if len(paden) > MAX_SCENES:
            paden = [paden[round(i * (len(paden) - 1) / (MAX_SCENES - 1))] for i in range(MAX_SCENES)]
        return [Image.open(x).convert("RGB") for x in paden], [x.name for x in paden]
    tijden = scenes(p)
    uit = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, t in enumerate(tijden):
            f = Path(tmp) / f"{i:04d}.jpg"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(p), "-frames:v", "1",
                            "-vf", "scale=448:-2", "-q:v", "3", str(f)], check=False)
            if f.exists():
                uit.append((Image.open(f).convert("RGB").copy(), f"{int(t // 60)}:{t % 60:04.1f}"))
    return [u[0] for u in uit], [u[1] for u in uit]


def duimen(beelden):
    """Alle beelden even hoog/breed als één strook (voor het vel), opgeslagen als jpg."""
    from PIL import Image
    h = round(DUIM * 16 / 9) if beelden and beelden[0].height > beelden[0].width else round(DUIM * 9 / 16)
    strook = Image.new("RGB", (DUIM * max(1, len(beelden)), h), "black")
    for i, b in enumerate(beelden):
        strook.paste(b.resize((DUIM, h)), (i * DUIM, 0))
    return strook


def bewaar(kanaal, bron, naam):
    beelden, labels = beelden_uit(bron)
    e = inbedden(beelden)
    d = BANK / kanaal; d.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(d / f"{naam}.npz", emb=e.astype(np.float16), labels=np.array(labels), bron=str(bron),
                        staand=bool(beelden and beelden[0].height > beelden[0].width))
    duimen(beelden).save(d / f"{naam}.jpg", quality=70)
    print(f"BEWAARD: {kanaal}/{naam} ({len(labels)} scènes)")


def bank(kanaal, behalve=None, staand=None):
    """staand=True/False: alleen Shorts (staand) of alleen lange video's (liggend) vergelijken. Een Short over hetzelfde
    onderwerp als de lange video (bv. zaterdag bij Doodle) mag er bewust op lijken, dus die worden niet met elkaar vergeleken."""
    uit = []
    for f in sorted((BANK / kanaal).glob("*.npz")):
        if behalve and f.stem == behalve:
            continue
        z = np.load(f)
        if staand is not None and "staand" in z and bool(z["staand"]) != staand:
            continue
        uit.append((f.stem, z["emb"].astype(np.float32), list(z["labels"])))
    return uit


def check(kanaal, bron, map_, naam=None):
    dr = {**STANDAARD, **DREMPELS.get(kanaal, {})}
    beelden, labels = beelden_uit(bron)
    e = inbedden(beelden)
    oud = bank(kanaal, behalve=naam, staand=bool(beelden and beelden[0].height > beelden[0].width))
    rijen = []                                   # (i, beste_sim, video, label, j)
    for i in range(len(labels)):
        best = (0.0, "", "", -1)
        for vnaam, emb, lab in oud:
            if not len(emb):
                continue
            s = emb @ e[i]
            j = int(s.argmax())
            if s[j] > best[0]:
                best = (float(s[j]), vnaam, lab[j], j)
        rijen.append((i, *best))
    gelijk = [r for r in rijen if r[1] >= dr["scene"]]
    kopie = [r for r in rijen if r[1] >= dr["kopie"]]
    aandeel = len(gelijk) / max(1, len(rijen))
    fout = len(kopie) > 0 or aandeel > dr["max_aandeel"]
    n_fout = len(gelijk) if fout else 0          # bij fout: elke te gelijke scène moet opnieuw
    m = Path(map_); m.mkdir(parents=True, exist_ok=True)
    regels = [f"# GELIJKWACHTER {kanaal}: {Path(bron).name}", "",
              f"Vergeleken met {len(oud)} eerdere video's van dit kanaal (beeldbank kanalen/beeldbank/{kanaal}).",
              f"{len(rijen)} scènes, {len(gelijk)} te gelijk (CLIP >= {dr['scene']}), {len(kopie)} bijna-kopie (>= {dr['kopie']}); "
              f"max {dr['max_aandeel']:.0%} mag te gelijk zijn.", "",
              f"**{n_fout} fouten**", ""]
    if gelijk:
        regels += ["| scène (tijd) | lijkt op video | daar op | gelijkenis |", "|---|---|---|---|"]
        regels += [f"| {labels[i]} | {v} | {l} | {s:.3f}{' KOPIE' if s >= dr['kopie'] else ''} |" for i, s, v, l, _ in gelijk]
        regels += ["", "Wat te doen bij fouten: maak deze scènes ANDERS (ander decor of andere plek, andere camerahoek of",
                   "compositie, andere kleuren/tijd van de dag, andere actie in beeld), render opnieuw en draai deze check opnieuw",
                   "tot GELIJK: GOED. Kijk op gelijk.jpg (links nieuw, rechts de eerdere video) wat er hetzelfde is."]
    (m / "GELIJKWACHTER.md").write_text("\n".join(regels) + "\n", encoding="utf-8")
    vel(m / "gelijk.jpg", beelden, labels, gelijk or sorted(rijen, key=lambda r: -r[1])[:6], kanaal, dr)
    print("\n".join(regels))
    print("GELIJK: TE GELIJK" if fout else "GELIJK: GOED")
    return not fout


def vel(pad, beelden, labels, rijen, kanaal, dr):
    from PIL import Image, ImageDraw
    rijen = rijen[:24]
    if not rijen:
        return
    staand = beelden[0].height > beelden[0].width
    w = 200; h = round(w * 16 / 9) if staand else round(w * 9 / 16)
    doek = Image.new("RGB", (2 * w + 30, len(rijen) * (h + 24) + 10), "white"); t = ImageDraw.Draw(doek)
    strook_cache = {}
    for k, (i, s, v, l, j) in enumerate(rijen):
        y = 10 + k * (h + 24)
        doek.paste(beelden[i].resize((w, h)), (10, y + 18))
        if v and j >= 0:
            if v not in strook_cache:
                f = BANK / kanaal / f"{v}.jpg"
                strook_cache[v] = Image.open(f) if f.exists() else None
            st = strook_cache[v]
            if st is not None:
                dw = DUIM; dh = st.height
                doek.paste(st.crop((j * dw, 0, (j + 1) * dw, dh)).resize((w, h)), (w + 20, y + 18))
        kleur = "red" if s >= dr["scene"] else "black"
        t.text((10, y + 2), f"nieuw {labels[i]}  ~ {v} {l}  {s:.3f}", fill=kleur)
    doek.save(pad, quality=80)


def lijst(kanaal=None):
    for k in ([kanaal] if kanaal else KANALEN):
        b = bank(k)
        print(f"{k}: {len(b)} video's" + "".join(f"\n  {n} ({len(lab)} scènes)" for n, _, lab in b))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("actie", choices=("check", "bewaar", "lijst"))
    a.add_argument("kanaal", nargs="?")
    a.add_argument("bron", nargs="?")
    a.add_argument("--map")
    a.add_argument("--naam")
    x = a.parse_args()
    if x.actie == "lijst":
        lijst(x.kanaal); sys.exit(0)
    if x.kanaal not in KANALEN:
        sys.exit(f"kanaal moet een van {KANALEN} zijn")
    if x.actie == "bewaar":
        bewaar(x.kanaal, x.bron, x.naam or Path(x.bron).stem); sys.exit(0)
    ok = check(x.kanaal, x.bron, x.map or (Path(x.bron).parent if Path(x.bron).is_file() else x.bron), x.naam)
    sys.exit(0 if ok else 1)
