"""Twee Claude-accounts op één pc laten samenwerken (eigenaar 4 dec 2026: "kun jij met dit account en de andere afstemmen?
... makkelijkste is natuurlijk dat je inzicht hebt in beide account").

Elk account ziet alleen zijn EIGEN verbruik. Daarom schrijft elke run zijn verbruik hier op, en pakt hij een taak pas
na een claim. Zo zie je altijd beide accounts, en wordt niets dubbel gemaakt.
De gegevens staan buiten git (C:\\Users\\rane\\.vox-accounts), zodat de dashboard-job ze niet terugzet.

  python tools/accounts.py stand <oud|nieuw> <5u%> <week%> [<week-reset ISO>]   verbruik opschrijven
  python tools/accounts.py claim <oud|nieuw> <taak>    exit 0 = jij doet hem; exit 3 = niet doen (ander bezig/klaar of beter bij het andere account)
  python tools/accounts.py vrij <taak>                 claim teruggeven (bij uitstellen), zodat de ander of de inhaalrun hem kan pakken
  python tools/accounts.py klaar <taak>                taak van vandaag is af
  python tools/accounts.py overzicht                   beide accounts + claims van vandaag
  python tools/accounts.py vastgelopen                 claims van vandaag zonder 'klaar' die ouder zijn dan 2,5 uur (run gestopt, bv. limiet)

<taak> = de naam zonder '-2', eventueel met een dagdeel erachter (bv. tiktok-cijfers-studio-avond). De datum komt er zelf bij.
"""
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

D = Path.home() / ".vox-accounts"
CLAIMS = D / "claims"
STAND = D / "stand.json"
ACCOUNTS = ("oud", "nieuw")
OVERNEEM_NA = timedelta(hours=2, minutes=30)   # claim zonder 'klaar' na 2,5 uur = run is vastgelopen (bv. limiet) -> ander mag
VERS = timedelta(hours=6)          # stand ouder dan 6 uur telt niet mee bij de voorrang
OVERLAAT_BOVEN = 70                # eigen weeklimiet ≥ 70% en de ander zit ≥ 15 punten lager -> laat het aan de ander
VERSCHIL = 15


def nu():
    return datetime.now().astimezone()


def lees_stand():
    try:
        return json.loads(STAND.read_text(encoding="utf-8"))
    except Exception:
        return {}


def schrijf_stand(s):
    D.mkdir(parents=True, exist_ok=True)
    tmp = STAND.with_suffix(".tmp")
    tmp.write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, STAND)


def vers(info):
    try:
        return nu() - datetime.fromisoformat(info["tijd"]) < VERS
    except Exception:
        return False


def claimpad(taak):
    return CLAIMS / f"{nu():%Y-%m-%d}_{taak}.json"


def lees(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None


def claim(acc, taak):
    CLAIMS.mkdir(parents=True, exist_ok=True)
    p = claimpad(taak)
    oud = lees(p) if p.exists() else None
    if oud:
        if oud.get("klaar"):
            print(f"NIET DOEN: {taak} is vandaag al klaar (account {oud['account']}, {oud.get('klaar')})."); return 3
        sinds = nu() - datetime.fromisoformat(oud["tijd"])
        if oud["account"] != acc and sinds < OVERNEEM_NA:
            print(f"NIET DOEN: account {oud['account']} is sinds {oud['tijd'][11:16]} bezig met {taak}."); return 3
        if oud["account"] == acc and sinds < OVERNEEM_NA:
            print(f"DOEN: {taak} stond al op jouw naam (account {acc})."); return 0
        p.unlink(missing_ok=True)   # vastgelopen claim: overnemen
    # voorrang (alleen voor 'oud', dat ±10 min EERDER draait): is oud bijna op en heeft nieuw duidelijk meer ruimte?
    # dan laten liggen; nieuw komt 10 min later en pakt hem altijd (anders zou niemand hem doen).
    s = lees_stand()
    mij, ander = s.get(acc), s.get("nieuw" if acc == "oud" else "oud")
    if acc == "oud" and mij and ander and vers(mij) and vers(ander) and mij["week"] >= OVERLAAT_BOVEN \
            and ander["week"] <= mij["week"] - VERSCHIL and ander["vijfuur"] < 65 and not oud:
        print(f"NIET DOEN: weeklimiet {acc} {mij['week']}%, account {'nieuw' if acc == 'oud' else 'oud'} "
              f"{ander['week']}%: het andere account pakt {taak} (draait ±10 min later)."); return 3
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)   # atomair: maar één account kan winnen
    except FileExistsError:
        print(f"NIET DOEN: het andere account pakte {taak} net."); return 3
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"account": acc, "tijd": nu().isoformat(timespec="seconds")}, f)
    print(f"DOEN: {taak} staat op naam van account {acc}."); return 0


def vrij(taak):
    p = claimpad(taak)
    i = lees(p) if p.exists() else None
    if i and not i.get("klaar"):
        p.unlink(missing_ok=True); print(f"{taak} is weer vrij.")
    else:
        print(f"{taak}: niets vrij te geven.")
    return 0


def klaar(taak):
    p = claimpad(taak)
    i = lees(p) or {"account": "?", "tijd": nu().isoformat(timespec="seconds")}
    i["klaar"] = nu().isoformat(timespec="minutes")[11:16]
    CLAIMS.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(i), encoding="utf-8")
    print(f"{taak}: klaar."); return 0


def vastgelopen():
    """Taken waarvan de run halverwege stopte (geen 'klaar' na 2,5 uur): de verbruik-wachter start ze opnieuw."""
    n = 0
    for p in sorted(CLAIMS.glob(f"{nu():%Y-%m-%d}_*.json")) if CLAIMS.exists() else []:
        i = lees(p) or {}
        if not i.get("klaar") and nu() - datetime.fromisoformat(i.get("tijd", nu().isoformat())) >= OVERNEEM_NA:
            print(f"VASTGELOPEN: {p.stem[11:]} (account {i.get('account', '?')}, sinds {i.get('tijd', '?')[11:16]})"); n += 1
    if not n:
        print("niets vastgelopen")
    return 0


def overzicht():
    s = lees_stand()
    print("ACCOUNTS (elk account schrijft zijn eigen verbruik bij elke run):")
    for a in ACCOUNTS:
        i = s.get(a)
        if not i:
            print(f"  {a:5}: nog geen stand"); continue
        leeftijd = "" if vers(i) else "  (OUD, ouder dan 6 uur)"
        r = f", week vernieuwt {i['reset'][:16].replace('T', ' ')}" if i.get("reset") else ""
        print(f"  {a:5}: 5 uur {i['vijfuur']}%, week {i['week']}%{r}  (gemeten {i['tijd'][:16].replace('T', ' ')}){leeftijd}")
    print(f"CLAIMS {nu():%Y-%m-%d}:")
    for p in sorted(CLAIMS.glob(f"{nu():%Y-%m-%d}_*.json")) if CLAIMS.exists() else []:
        i = lees(p) or {}
        st = f"klaar {i['klaar']}" if i.get("klaar") else f"bezig sinds {i.get('tijd', '?')[11:16]}"
        print(f"  {p.stem[11:]:32} account {i.get('account', '?'):5} {st}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(overzicht())
    c = a[0]
    if c == "stand" and len(a) >= 4 and a[1] in ACCOUNTS:
        s = lees_stand()
        s[a[1]] = {"vijfuur": int(float(a[2])), "week": int(float(a[3])), "tijd": nu().isoformat(timespec="seconds")}
        if len(a) > 4: s[a[1]]["reset"] = a[4]
        schrijf_stand(s); print(f"stand {a[1]}: 5 uur {a[2]}%, week {a[3]}%"); sys.exit(0)
    if c == "claim" and len(a) == 3 and a[1] in ACCOUNTS:
        sys.exit(claim(a[1], a[2]))
    if c == "vrij" and len(a) == 2:
        sys.exit(vrij(a[1]))
    if c == "klaar" and len(a) == 2:
        sys.exit(klaar(a[1]))
    if c == "overzicht":
        sys.exit(overzicht())
    if c == "vastgelopen":
        sys.exit(vastgelopen())
    sys.exit(__doc__)
