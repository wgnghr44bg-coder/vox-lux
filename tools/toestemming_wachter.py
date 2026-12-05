"""Toestemmingswachter (eigenaar 5 dec 2026: "hoe kan hij dan nog vastlopen, want dan stopt alles").
Leest elke 10 min het logboek van de Claude-app. Wacht een GEPLANDE taak langer dan 10 minuten op een toestemmingsklik,
dan komt er één ntfy-melding (per vraag één keer). Geen Claude-verbruik: gewoon Python via Windows-Taakplanner.

  python tools/toestemming_wachter.py          controleren (en zo nodig melden)
  python tools/toestemming_wachter.py --droog  alleen laten zien wat hij zou melden
"""
import json, re, sys
from datetime import datetime, timedelta
from pathlib import Path

LOG = Path.home() / "AppData/Local/Claude/logs/main.log"
STAAT = Path.home() / ".vox-accounts" / "toestemming-gemeld.json"
GRENS = timedelta(minutes=10)


def tijd(regel):
    try:
        return datetime.strptime(regel[:19], "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None


def main():
    droog = "--droog" in sys.argv
    if not LOG.exists():
        print("geen logboek"); return
    regels = LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-20000:]
    taak_van = {}; laatste_taak = None
    open_vragen = {}   # requestId -> (tijd, sessie, tool)
    for r in regels:
        m = re.search(r"Spawning new session for scheduled task (\S+)", r)
        if m: laatste_taak = m.group(1); continue
        m = re.search(r"\[permissionMode\] spawn (local_[\w-]+)", r)
        if m and laatste_taak: taak_van[m.group(1)] = laatste_taak; laatste_taak = None; continue
        m = re.search(r"Emitted tool permission request ([\w-]+) for (\S+) in session (local_[\w-]+)", r)
        if m: open_vragen[m.group(1)] = (tijd(r), m.group(3), m.group(2)); continue
        m = re.search(r"respondToToolPermission: requestId=([\w-]+)", r) or re.search(r"Received permission response for ([\w-]+)", r)
        if m: open_vragen.pop(m.group(1), None); continue
        m = re.search(r"Session (local_[\w-]+): denied \d+ permission prompt", r)
        if m:
            for k in [k for k, v in open_vragen.items() if v[1] == m.group(1)]: open_vragen.pop(k)
    gemeld = set(json.loads(STAAT.read_text())) if STAAT.exists() else set()
    nu = datetime.now(); nieuw = []
    for rid, (t, sessie, tool) in open_vragen.items():
        if sessie not in taak_van or t is None or nu - t < GRENS or rid in gemeld:
            continue   # alleen geplande taken, alleen als het > 10 min wacht, één melding per vraag
        nieuw.append((rid, taak_van[sessie], tool, int((nu - t).total_seconds() // 60)))
    for rid, taak, tool, minuten in nieuw:
        tekst = f"De geplande taak '{taak}' wacht al {minuten} min op een klik ({tool}). Open de Claude-app (of via je iPhone: Chrome Extern bureaublad) en klik op Toestaan, anders staat de planning stil."
        print("MELDING:", tekst)
        if not droog:
            sys.path.insert(0, str(Path(__file__).parent))
            import online_melder as o
            o.stuur("Claude-taak wacht op jou", tekst, "https://claude.ai")
            gemeld.add(rid)
    if not droog:
        STAAT.parent.mkdir(parents=True, exist_ok=True); STAAT.write_text(json.dumps(sorted(gemeld)[-500:]))
    if not nieuw:
        print("niets wacht langer dan 10 min")


if __name__ == "__main__":
    main()
