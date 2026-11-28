"""Sleep Archives-keten overdag even pauzeren (eigenaar 28 nov 2026: alle drie de kanalen automatisch; pc kan één zware taak tegelijk).

De Market Doodle- en BlackswanVault-automaat roepen dit aan als de Sleep-keten (tools/routine_lokaal.py) nog draait
wanneer zij beginnen, en hervatten hem als ze klaar zijn. Pauzeren = processen bevriezen (niet stoppen), zoals de
eigenaar op 26 nov met de Pearl Harbor-montage deed. Bevroren ketens worden in ~/.keten-pauze.json bijgehouden.

  python tools/keten_pauze.py status
  python tools/keten_pauze.py pauze
  python tools/keten_pauze.py hervat
  python tools/keten_pauze.py pauze --eigenaar    # eigenaar zet Sleep stil; hervat dan alleen met --eigenaar
"""
import json, sys
from pathlib import Path
import psutil

STAAT = Path.home() / ".keten-pauze.json"
STIL = Path.home() / ".sleep-stil"   # eigenaar zette Sleep op pauze: automaten mogen NIET hervatten (alleen "hervat --eigenaar")


def ketens():
    uit = []
    for p in psutil.process_iter(["pid", "cmdline"]):
        try:
            if any("routine_lokaal.py" in (c or "") for c in (p.info["cmdline"] or [])): uit.append(p)
        except (psutil.NoSuchProcess, psutil.AccessDenied): pass
    return uit


def boom(p):
    try: return [p] + p.children(recursive=True)
    except psutil.NoSuchProcess: return []


def pauze():
    pids = []
    for k in ketens():
        for p in boom(k):
            try: p.suspend(); pids.append(p.pid)
            except (psutil.NoSuchProcess, psutil.AccessDenied): pass
    oud = json.loads(STAAT.read_text()) if STAAT.exists() else []
    STAAT.write_text(json.dumps(sorted(set(oud + pids))))
    if "--eigenaar" in sys.argv: STIL.write_text("eigenaar")
    print("gepauzeerd:", pids or "niets (geen Sleep-keten actief)")


def hervat():
    if STIL.exists() and "--eigenaar" not in sys.argv:
        print("Sleep staat op pauze door de eigenaar: niet hervat"); return
    STIL.unlink(missing_ok=True)
    pids = json.loads(STAAT.read_text()) if STAAT.exists() else []
    for k in ketens(): pids += [p.pid for p in boom(k)]
    klaar = []
    for pid in set(pids):
        try:
            pr = psutil.Process(pid)
            for _ in range(5): pr.resume()      # Windows telt pauzes op; vaker hervatten kan geen kwaad
            klaar.append(pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied): pass
    STAAT.unlink(missing_ok=True)
    print("hervat:", klaar or "niets")


def status():
    for k in ketens():
        print(k.pid, k.status(), " ".join(k.cmdline()[-2:]), [(c.pid, c.name(), c.status()) for c in k.children(recursive=True)])
    if not ketens(): print("geen Sleep-keten actief")


if __name__ == "__main__":
    {"pauze": pauze, "hervat": hervat, "status": status}.get(sys.argv[1] if len(sys.argv) > 1 else "status", status)()
