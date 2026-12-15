"""Mag deze video geclipt worden? En welke credits horen in de beschrijving?

Gebruik:  python tools/clipper/toestemming.py <link>

Kijkt naar (zonder iets te downloaden):
  1. de licentie van de video (Creative Commons = mag, met naamsvermelding)
  2. de beschrijving van de video en van het kanaal (zinnen als "feel free to clip")
  3. tools/clipper/makers.json: makers waarvan we met bron weten dat clippen mag

Uitslag:
  GROEN  = mag, met de credits die erbij staan
  ORANJE = misschien, eerst zelf nalezen (bv. alleen via hun clip-programma)
  ROOD   = geen toestemming gevonden: niet gebruiken
Exitcode: 0 groen, 1 oranje, 2 rood, 3 fout.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yt_dlp

sys.stdout.reconfigure(encoding="utf-8")

HIER = Path(__file__).resolve().parent

# Zinnen waarmee een maker zelf zegt dat clippen mag.
JA = [
    r"feel free to (clip|use|repost|share clips)",
    r"(you|anyone) (can|may|are allowed to) (clip|use (this|my|our) (content|videos?|footage))",
    r"clip(s|ping)? (is|are) (allowed|welcome|encouraged|fine|ok|okay)",
    r"(free|allowed) to clip",
    r"clip (this|my|our) (stream|video|content|podcast)",
    r"clippers? (welcome|wanted|allowed)",
    r"(no copyright|copyright[- ]free|royalty[- ]free)",
    r"(free to use|free for (commercial|any) use)",
    r"mag (je|jij|iedereen) (clippen|knippen|gebruiken)",
    r"clippen mag",
]
# Zinnen die op een clip-programma wijzen: mag vaak alleen na aanmelden.
PROGRAMMA = [
    r"clip(ping)? (program|campaign|contest|bounty)",
    r"(whop|clipping\.?(gg|io)|vyro|clipfarm)",
    r"get paid (to|for) clip",
    r"(join|apply).{0,30}clip",
]
# Zinnen die juist zeggen dat het NIET mag.
NEE = [
    r"(do not|don'?t|never) (re-?upload|reupload|repost|clip|use (this|my|our))",
    r"all rights reserved",
    r"(unauthori[sz]ed|without (my|our) permission)",
    r"(no|not for) re-?uploads?",
    r"niet (her)?uploaden",
]
# Wie "fair use" roept, is meestal zelf een herupload: dat geeft GEEN toestemming.
HERUPLOAD = [r"fair use", r"i do not own", r"no copyright infringement intended", r"credit(s)? (goes|go) to"]
CREDIT = re.compile(r"[^.\n]*\b(credits?|attribution|naamsvermelding|tag (us|me))\b[^.\n]*", re.I)


def zoek(patronen: list[str], tekst: str) -> list[str]:
    gevonden = []
    for p in patronen:
        m = re.search(p, tekst, re.I)
        if m:
            begin = max(0, m.start() - 60)
            gevonden.append(tekst[begin:m.end() + 60].replace("\n", " ").strip())
    return gevonden


def info(link: str, plat: bool = False) -> dict:
    opties = {"quiet": True, "no_warnings": True, "skip_download": True}
    if plat:
        opties.update({"extract_flat": True, "playlistend": 1})
    with yt_dlp.YoutubeDL(opties) as ydl:
        return ydl.extract_info(link, download=False) or {}


def kanaal_tekst(v: dict) -> str:
    url = v.get("channel_url") or v.get("uploader_url")
    if not url:
        return ""
    try:
        k = info(url.rstrip("/") + ("/videos" if "youtube.com" in url else ""), plat=True)
        return k.get("description") or ""
    except Exception:
        return ""


def makers() -> list[dict]:
    p = HIER / "makers.json"
    return json.loads(p.read_text(encoding="utf-8")).get("makers", []) if p.exists() else []


def controleer(link: str) -> dict:
    v = info(link)
    kanaal = v.get("channel") or v.get("uploader") or "?"
    kanaal_id = v.get("channel_id") or v.get("uploader_id") or ""
    titel = v.get("title") or "?"
    url = v.get("webpage_url") or link
    licentie = (v.get("license") or "").strip()
    beschr = v.get("description") or ""
    kbeschr = kanaal_tekst(v)
    alles = beschr + "\n" + kbeschr

    redenen: list[str] = []
    credits = f'Clip from "{titel}" by {kanaal}: {url}'
    eisen = [m.group(0).strip() for m in CREDIT.finditer(alles)][:3]

    lijst = next((m for m in makers() if (kanaal_id and m.get("kanaal_id") == kanaal_id)
                  or m.get("naam", "").lower() == kanaal.lower()), None)
    ja, nee, prog, her = zoek(JA, alles), zoek(NEE, alles), zoek(PROGRAMMA, alles), zoek(HERUPLOAD, beschr)

    if "creative commons" in licentie.lower():
        uitslag = "GROEN"
        redenen.append(f"Licentie van de video: {licentie}. Hergebruik mag, met naamsvermelding.")
        credits = (f'Original video: "{titel}" by {kanaal} ({url}). '
                   f"Licensed under Creative Commons Attribution (CC BY). Clipped and subtitled.")
    elif lijst:
        uitslag = lijst.get("uitslag", "GROEN")
        redenen.append(f"Staat in makers.json: {lijst.get('regel', '')} (bron: {lijst.get('bron', '?')})")
        credits = lijst.get("credits", credits).format(titel=titel, kanaal=kanaal, url=url)
    elif ja and not nee:
        uitslag = "GROEN"
        redenen += [f'Maker schrijft zelf: "…{z}…"' for z in ja[:2]]
    elif prog and not nee:
        uitslag = "ORANJE"
        redenen += [f'Clip-programma genoemd: "…{z}…"' for z in prog[:2]]
        redenen.append("Mag meestal alleen als je je bij dat programma aanmeldt. Lees hun regels eerst.")
    else:
        uitslag = "ROOD"
        if nee:
            redenen += [f'Maker verbiedt het: "…{z}…"' for z in nee[:2]]
        else:
            redenen.append(f"Gewone YouTube-licentie ({licentie or 'standaard'}) en nergens toestemming gevonden.")
    if her and uitslag != "ROOD":
        uitslag = "ORANJE"
        redenen.append('Dit kanaal lijkt zelf een herupload ("fair use"/"I do not own"): toestemming van deze '
                       "uploader telt niet. Zoek de echte maker.")
    if uitslag == "GROEN" and eisen:
        redenen.append("Maker vraagt iets over credits: " + " | ".join(eisen))

    return {"id": v.get("id", ""), "uitslag": uitslag, "titel": titel, "kanaal": kanaal, "kanaal_id": kanaal_id, "url": url,
            "licentie": licentie or "standaard", "duur": v.get("duration"), "redenen": redenen,
            "credits": credits if uitslag != "ROOD" else "", "credit_eisen": eisen}


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    try:
        r = controleer(sys.argv[1])
    except Exception as e:  # noqa: BLE001
        print(f"FOUT: kon de video niet lezen ({e})")
        sys.exit(3)
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"{r['uitslag']}: {r['titel']} — {r['kanaal']}")
        print(f"Licentie: {r['licentie']}")
        for z in r["redenen"]:
            print(f"- {z}")
        if r["credits"]:
            print("\nCredits voor de beschrijving:\n" + r["credits"])
        else:
            print("\nNiet gebruiken.")
    sys.exit({"GROEN": 0, "ORANJE": 1, "ROOD": 2}[r["uitslag"]])


if __name__ == "__main__":
    main()
