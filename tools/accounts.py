"""Twee Claude-accounts op één pc laten samenwerken (eigenaar 4 dec 2026: "kun jij met dit account en de andere afstemmen?",
"ik wil dat het gelijk opgaat ... zodra een account meer over heeft dan de andere dat die het afmaakt en als de ene geen
usage meer heeft dat hij overschakelt op het ander account").

Elk account ziet alleen zijn EIGEN verbruik. Daarom schrijft elke run zijn verbruik hier op (stand), pakt hij een taak pas
na een claim, geeft hij tijdens het werk een hartslag, en draagt hij de taak over zodra zijn verbruik bijna op is.
De verbruik-wachter van het andere account ziet dat (open) en maakt de taak af. Gegevens buiten git: C:\\Users\\rane\\.vox-accounts.

  python tools/accounts.py stand <oud|nieuw> <5u%> <week%> [<week-reset ISO>]   verbruik opschrijven
  python tools/accounts.py claim <oud|nieuw> <taak>    exit 0 = jij doet hem; exit 3 = niet doen
  python tools/accounts.py bezig <taak>                hartslag (bij elke stap); zonder hartslag 40 min = vastgelopen
  python tools/accounts.py hart <taak> -- <commando>   lang commando (render) draaien met hartslag elke minuut
  python tools/accounts.py overdragen <oud|nieuw> <taak> "<waar gebleven>"   verbruik bijna op: het andere account maakt af
  python tools/accounts.py vrij <taak>                 = overdragen zonder notitie (uitstellen)
  python tools/accounts.py klaar <taak>                taak van vandaag is af
  python tools/accounts.py advies <oud|nieuw> <prio 1-6> [loopt]   mag ik nu starten? (exit 0 ja / 3 nee) - mikt op precies 100% bij de reset
  python tools/accounts.py open                        taken die iemand moet afmaken (overgedragen, vastgelopen, blijven liggen)
  python tools/accounts.py overzicht                   beide accounts + claims van vandaag
  python tools/accounts.py voorrang-taak <taaknaam-begin> <oud|nieuw|uit>   eigen voorrang voor één taak (bv. odd-little-towns)
  python tools/accounts.py voorrang <oud|nieuw|uit>    één account doet ALLE planning; het andere is RESERVE (neemt over bij geen verbruik)

<taak> = de naam zonder '-2', eventueel met een dagdeel erachter (bv. tiktok-cijfers-studio-avond). De datum komt er zelf bij.

Eerlijk verdelen: account OUD draait ±10 min vóór NIEUW. OUD laat een taak liggen voor NIEUW als NIEUW meer weekruimte heeft
(of OUD zijn 5-uurslimiet vol is en die van NIEUW niet). NIEUW pakt wat er ligt. Zo gaan de twee gelijk op.
"""
import json
import os
import subprocess
import sys
import threading
from datetime import datetime, timedelta
from pathlib import Path

D = Path.home() / ".vox-accounts"
CLAIMS = D / "claims"
STAND = D / "stand.json"
VOORRANG = D / "voorrang.json"         # eigenaar 7 dec 2026: "dat het andere account doorgaat met de planning", zodat hij dit account zelf kan gebruiken
ACCOUNTS = ("oud", "nieuw")
GEEN_HARTSLAG = timedelta(minutes=40)   # actief, maar 40 min geen hartslag = de run is gestopt (bv. limiet midden in het werk)
LIGT_TE_LANG = timedelta(minutes=30)    # laten liggen voor het andere account, maar na 30 min nog niet gepakt = open voor iedereen
VERS = timedelta(hours=3)               # stand ouder dan 3 uur telt niet mee bij het verdelen
VIJFUUR_VOL = 65                        # boven dit % van de 5-uurslimiet geen nieuwe zware taak beginnen
MARGE = 3                               # zoveel procentpunt meer weekruimte = het andere account is aan de beurt


def nu():
    return datetime.now().astimezone()


def t(s):
    return datetime.fromisoformat(s)


def ander(acc):
    return "nieuw" if acc == "oud" else "oud"


def lees(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except Exception:
        return None


def schrijf(p, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def lees_stand():
    return lees(STAND) or {}


def vers(info):
    try:
        return nu() - t(info["tijd"]) < VERS
    except Exception:
        return False


def claimpad(taak):
    return CLAIMS / f"{nu():%Y-%m-%d}_{taak}.json"


def toestand(i):
    """'klaar', 'actief', 'vastgelopen', 'overgedragen', 'ligt' (voor het andere account, nog vers) of 'ligt-te-lang'."""
    if not i:
        return None
    if i.get("klaar"):
        return "klaar"
    st = i.get("status", "actief")
    if st == "overgedragen":
        return "overgedragen"
    if st == "ligt":
        return "ligt" if nu() - t(i["tijd"]) < LIGT_TE_LANG else "ligt-te-lang"
    hart = t(i.get("hart", i["tijd"]))
    return "actief" if nu() - hart < GEEN_HARTSLAG else "vastgelopen"


def voorrang():
    """account dat nu ALLE planning doet (of None = eerlijk verdelen)"""
    i = lees(VOORRANG) if VOORRANG.exists() else None
    return i.get("account") if i and i.get("account") in ACCOUNTS else None


def voorrang_voor(taak):
    """Eigenaar 20 dec 2026: "Jij doet de rest, ik laat Odd Towns door het andere account doen". Per taak (begin van de
    naam) kan een eigen voorrang gelden; anders de algemene voorrang."""
    i = lees(VOORRANG) if VOORRANG.exists() else None
    for begin, acc in ((i or {}).get("per_taak") or {}).items():
        if taak.startswith(begin) and acc in ACCOUNTS:
            return acc
    return voorrang()


def vol(acc):
    """Reden als account acc nu geen verbruik meer heeft (week bijna op tot de reset, of 5-uurslimiet bijna op), anders ''."""
    i = lees_stand().get(acc)
    if not i:
        return ""
    try:
        oud = nu() - t(i["tijd"])
        reset = t(i["reset"]) if i.get("reset") else None
        if reset is not None and reset.tzinfo is None:
            reset = reset.astimezone()
    except Exception:
        return ""
    if i["week"] >= OVERDRAGEN_WEEK and (reset is None and oud < VERS or reset is not None and reset > nu()):
        return f"week {i['week']}%"
    if i["vijfuur"] >= OVERDRAGEN_5U and oud < timedelta(hours=5):
        return f"5 uur {i['vijfuur']}%"
    return ""


def beter_bij_ander(acc):
    """Heeft het andere account duidelijk meer ruimte? Alleen OUD (draait eerst) laat dan liggen."""
    if acc != "oud" or voorrang() == acc:
        return None
    s = lees_stand()
    mij, hij = s.get(acc), s.get(ander(acc))
    if not (mij and hij and vers(mij) and vers(hij)):
        return None
    if hij["week"] >= 98 or hij["vijfuur"] >= VIJFUUR_VOL:
        return None   # de ander kan het niet
    if mij["vijfuur"] >= VIJFUUR_VOL:
        return f"5-uurslimiet {acc} {mij['vijfuur']}%, {ander(acc)} {hij['vijfuur']}%"
    # Eigenaar 4 dec: "beide accounts elke week mooi op 100%". De accounts vernieuwen op verschillende momenten, dus niet het
    # laagste weekpercentage telt, maar wie het verst ACHTER loopt op zijn eigen schema naar 100% (dat verbruik gaat anders verloren).
    a_mij, a_hij = achterstand(mij), achterstand(hij)
    if a_mij is not None and a_hij is not None:
        if a_hij >= a_mij + MARGE:
            return f"{ander(acc)} loopt {a_hij} punten achter op zijn schema naar 100%, {acc} {a_mij}"
        return None
    if hij["week"] + MARGE <= mij["week"]:
        return f"weeklimiet {acc} {mij['week']}%, {ander(acc)} {hij['week']}%"
    return None


def schema_van(info):
    """Waar het weekverbruik nu zou moeten staan om precies bij de reset op 100% uit te komen (None zonder reset)."""
    try:
        reset = t(info["reset"])
        if reset.tzinfo is None:
            reset = reset.astimezone()
        rest = min(WEEK, max(timedelta(0), reset - nu()))
        return round(100 * (1 - rest / WEEK)), rest.total_seconds() / 3600
    except Exception:
        return None, None


def achterstand(info):
    s, _ = schema_van(info)
    return None if s is None else s - info["week"]


def nieuwe_claim(p, data):
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)   # atomair: maar één account kan winnen
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f)
    return True


def claim(acc, taak):
    CLAIMS.mkdir(parents=True, exist_ok=True)
    vr = voorrang_voor(taak)
    p = claimpad(taak)
    i = lees(p) if p.exists() else None
    st = toestand(i)
    if vr and vr != acc:
        # Eigenaar 14 dec 2026: "alles staat vast ook voor het andere account dat hij het over kan nemen mocht ik hier geen
        # usage meer hebben". Voorrang = account vr doet de planning, maar dit account is de RESERVE: het neemt over wat vr
        # overdroeg, liet vastlopen of niet oppakte (vr zonder verbruik start niet eens), en begint zelf als vr vol is.
        if st in ("overgedragen", "vastgelopen", "ligt-te-lang"):
            pass   # hieronder: overnemen
        elif st is None and vol(vr):
            print(f"Reserve: account {vr} heeft geen verbruik meer ({vol(vr)}).")
        elif st is None:
            stamp = nu().isoformat(timespec="seconds")
            if nieuwe_claim(p, {"status": "ligt", "voor": vr, "waarom": f"voorrang {vr}", "tijd": stamp}):
                print(f"NIET DOEN: voorrang voor account {vr}; die maakt {taak}. Pakt {vr} hem niet binnen "
                      f"{int(LIGT_TE_LANG.total_seconds() // 60)} min op (bv. geen verbruik), dan neemt de verbruik-wachter "
                      f"van account {acc} hem over."); return 3
            print(f"NIET DOEN: account {vr} pakte {taak} net."); return 3
        else:
            print(f"NIET DOEN: voorrang voor account {vr} ({taak}: {st}). Stop meteen."); return 3
    if st == "klaar":
        print(f"NIET DOEN: {taak} is vandaag al klaar (account {i.get('account')}, {i['klaar']})."); return 3
    if st == "actief":
        if i["account"] == acc:
            print(f"DOEN: {taak} stond al op jouw naam (account {acc})."); bezig(taak, stil=True); return 0
        print(f"NIET DOEN: account {i['account']} is bezig met {taak} (hartslag {i.get('hart', i['tijd'])[11:16]})."); return 3
    if st == "ligt" and i.get("voor") == acc and str(i.get("waarom", "")).startswith("voorrang"):
        stamp = nu().isoformat(timespec="seconds")
        schrijf(p, {"account": acc, "tijd": stamp, "hart": stamp})
        print(f"DOEN: {taak} staat op naam van account {acc}."); return 0
    if st == "ligt" and i.get("voor") != acc:
        print(f"NIET DOEN: {taak} ligt klaar voor account {i.get('voor')} ({i.get('waarom', '')})."); return 3
    stamp = nu().isoformat(timespec="seconds")
    if st is None:
        reden = beter_bij_ander(acc)
        if reden:
            if not nieuwe_claim(p, {"status": "ligt", "voor": ander(acc), "waarom": reden, "tijd": stamp}):
                print(f"NIET DOEN: het andere account pakte {taak} net."); return 3
            print(f"NIET DOEN: {reden}: account {ander(acc)} heeft meer ruimte en maakt {taak} (draait ±10 min later)."); return 3
        if not nieuwe_claim(p, {"account": acc, "tijd": stamp, "hart": stamp}):
            print(f"NIET DOEN: het andere account pakte {taak} net."); return 3
        print(f"DOEN: {taak} staat op naam van account {acc}."); return 0
    # overnemen: overgedragen, vastgelopen, ligt voor mij, of ligt te lang
    vorig = i.get("van") or i.get("account") or i.get("voor")
    notitie = i.get("notitie", "")
    schrijf(p, {"account": acc, "tijd": stamp, "hart": stamp, "overgenomen_van": vorig, "notitie": notitie})
    extra = f" Waar het was gebleven: {notitie}" if notitie else ""
    print(f"DOEN: {taak} overgenomen ({st}, was {vorig}). Kijk in het log/op YouTube wat al klaar is en maak de rest af.{extra}")
    return 0


def bezig(taak, stil=False):
    p = claimpad(taak)
    i = lees(p)
    if i and not i.get("klaar") and i.get("account"):
        i["hart"] = nu().isoformat(timespec="seconds"); schrijf(p, i)
        if not stil: print(f"hartslag {taak}")
    return 0


def hart(taak, cmd):
    """Draait een lang commando en geeft elke minuut een hartslag, zodat het andere account niet denkt dat het vastliep."""
    stop = threading.Event()

    def klop():
        while not stop.wait(60):
            bezig(taak, stil=True)
    threading.Thread(target=klop, daemon=True).start()
    try:
        return subprocess.call(cmd)
    finally:
        stop.set(); bezig(taak, stil=True)


def overdragen(acc, taak, notitie=""):
    p = claimpad(taak)
    i = lees(p) or {}
    if i.get("klaar"):
        print(f"{taak} is al klaar."); return 0
    schrijf(p, {"status": "overgedragen", "van": acc if acc != "?" else i.get("account", "?"),
                "tijd": nu().isoformat(timespec="seconds"), "notitie": notitie})
    print(f"{taak} overgedragen. De verbruik-wachter van het account met ruimte maakt hem af.")
    return 0


def klaar(taak):
    p = claimpad(taak)
    i = lees(p) or {"account": "?", "tijd": nu().isoformat(timespec="seconds")}
    i["klaar"] = nu().isoformat(timespec="minutes")[11:16]
    schrijf(p, i)
    print(f"{taak}: klaar."); return 0


def open_taken():
    n = 0
    for p in sorted(CLAIMS.glob(f"{nu():%Y-%m-%d}_*.json")) if CLAIMS.exists() else []:
        i = lees(p) or {}
        st = toestand(i)
        if st in ("overgedragen", "vastgelopen", "ligt-te-lang"):
            wie = i.get("van") or i.get("account") or i.get("voor") or "?"
            print(f"OPEN: {p.stem[11:]} ({st}, account {wie}){' - ' + i['notitie'] if i.get('notitie') else ''}"); n += 1
    if not n:
        print("niets open")
    return 0


WEEK = timedelta(days=7)
RUN_KOST = 30          # één video-run kost ±25-30% van het 5-uurslimiet
OVERDRAGEN_5U = 92     # vanaf hier: netjes stoppen en overdragen (de rest maakt een ander account of dit account na de reset af)
OVERDRAGEN_WEEK = 99  # eigenaar 16 dec: mag tot 100% opmaken; 99 zodat het nog kan overdragen


def advies(acc, prio, loopt=False):
    """Eigenaar 14 dec 2026: "Als de usage niet haalt dan schuiven naar het andere account": zegt dit account NEE door
    verbruik en zou het andere account (verse stand) JA zeggen, dan exit 4 = OVERDRAGEN in plaats van uitstellen."""
    code = _advies(acc, prio, loopt)
    if code != 3 or loopt:
        return code
    import contextlib, io
    b = ander(acc); j = lees_stand().get(b)
    if j and not vers(j):                       # oude stand: alleen 'vol' als de week toen al vol was en nog niet vernieuwd is
        reset_voorbij = bool(j.get("reset")) and t(j["reset"]) <= datetime.now(t(j["reset"]).tzinfo)
        ok = reset_voorbij or j["week"] < OVERDRAGEN_WEEK
    elif j:
        with contextlib.redirect_stdout(io.StringIO()):
            ok = _advies(b, prio) == 0
    else:
        ok = True                               # nooit gemeten: het andere account kijkt zelf bij de overname
    j = j or {"vijfuur": "?", "week": "?", "tijd": "nooit"}
    if not ok:
        print(f"(ander account {b} heeft ook geen ruimte: uitstellen)"); return 3
    st = f"5 uur {j['vijfuur']}%, week {j['week']}%" if vers(j) else f"oude meting {str(j.get('tijd', '?'))[:10]}, week sindsdien vernieuwd of niet vol"
    print(f"OVERDRAGEN: account {b} heeft wel ruimte ({st}). Niet uitstellen maar "
          f"`python tools/accounts.py overdragen {acc} <TAAK> \"verbruik {acc} te krap, {b} neemt over: <wat klaar is>\"` en stoppen; "
          f"de verbruik-wachter van {b} pakt hem binnen een half uur op.")
    return 4


def _advies(acc, prio, loopt=False):
    """Eigenaar 4 dec 2026: "als je helemaal kan uitkomen op 100% en daarna weer verder kan gaan is dat perfect".
    Zegt of een run NU mag starten (exit 0) of moet wachten (exit 3), en of er ruimte is om vooruit te werken.
    prio: 1 lange video, 2 Market Doodle, 3 Odd Little Towns, 4 BlackswanVault, 4 History Was Rough, 5 How Is That Possible?, 6 extra/vooruit."""
    i = lees_stand().get(acc)
    if not i or not vers(i):
        print("START: ja (geen verse stand; schrijf eerst 'stand')"); return 0
    v5, wk = i["vijfuur"], i["week"]
    # tempo: waar zou het weekverbruik nu moeten staan om precies bij de reset op 100% uit te komen?
    schema, rest_uur = schema_van(i)
    tempo = "" if schema is None else f", schema {schema}% (reset over {rest_uur:.0f} u)"
    print(f"STAND {acc}: 5 uur {v5}%, week {wk}%{tempo}")
    if wk >= 99:
        print("START: nee - weeklimiet op. Andere account (TWEE ACCOUNTS) of na de reset verder."); return 3
    if v5 + RUN_KOST > 100 and v5 >= 70:
        print(f"START: nee - 5-uurslimiet {v5}%: een run (±{RUN_KOST}%) past er niet meer in. Na de 5-uursreset verder."); return 3
    if loopt and v5 >= 40:
        print(f"START: nee - er loopt al een run en 5 uur staat op {v5}% (samen past het niet). Over een half uur opnieuw."); return 3
    if schema is not None and wk > schema + 15 and prio >= 4 and rest_uur > 24:
        print(f"START: nee - week {wk}% loopt ver voor op schema {schema}%: eerst de hogere prioriteiten, deze later."); return 3
    if prio >= 6 and not (schema is not None and (wk < schema - 15 or (rest_uur <= 36 and wk < 75))):
        print("START: nee - geen ruimte over om vooruit te werken."); return 3
    vooruit = schema is not None and (wk < schema - 15 or (rest_uur <= 36 and wk < 75))
    print(f"START: ja{' - en er is ruimte om VOORUIT te werken (regisseur punt 8)' if vooruit else ''}."
          f" Netjes overdragen vanaf 5 uur {OVERDRAGEN_5U}% of week {OVERDRAGEN_WEEK}%.")
    return 0


def overzicht():
    s = lees_stand()
    print("ACCOUNTS (elk account schrijft zijn eigen verbruik bij elke run):")
    for a in ACCOUNTS:
        i = s.get(a)
        if not i:
            print(f"  {a:5}: nog geen stand"); continue
        leeftijd = "" if vers(i) else "  (ouder dan 3 uur)"
        r = f", week vernieuwt {i['reset'][:16].replace('T', ' ')}" if i.get("reset") else ""
        sv, _ = schema_van(i)
        sch = "" if sv is None else f", schema {sv}% ({'achter' if sv >= i['week'] else 'voor'} {abs(sv - i['week'])})"
        print(f"  {a:5}: 5 uur {i['vijfuur']}%, week {i['week']}%{sch}{r}  (gemeten {i['tijd'][:16].replace('T', ' ')}){leeftijd}")
    vr = voorrang()
    print(f"VOORRANG: account {vr} doet alle planning; account {ander(vr)} is reserve (neemt over als {vr} geen verbruik heeft)" if vr else "VOORRANG: uit (eerlijk verdelen)")
    pt = ((lees(VOORRANG) if VOORRANG.exists() else None) or {}).get("per_taak") or {}
    for begin, acc in pt.items(): print(f"  uitzondering: {begin}* -> account {acc}")
    print(f"TAKEN {nu():%Y-%m-%d}:")
    for p in sorted(CLAIMS.glob(f"{nu():%Y-%m-%d}_*.json")) if CLAIMS.exists() else []:
        i = lees(p) or {}
        wie = i.get("account") or i.get("van") or i.get("voor") or "?"
        print(f"  {p.stem[11:]:32} {toestand(i):13} account {wie}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    c = a[0] if a else "overzicht"
    if c == "stand" and len(a) >= 4 and a[1] in ACCOUNTS:
        s = lees_stand()
        s[a[1]] = {"vijfuur": int(float(a[2])), "week": int(float(a[3])), "tijd": nu().isoformat(timespec="seconds")}
        if len(a) > 4: s[a[1]]["reset"] = a[4]
        schrijf(STAND, s); print(f"stand {a[1]}: 5 uur {a[2]}%, week {a[3]}%"); sys.exit(0)
    if c == "claim" and len(a) == 3 and a[1] in ACCOUNTS: sys.exit(claim(a[1], a[2]))
    if c == "bezig" and len(a) == 2: sys.exit(bezig(a[1]))
    if c == "hart" and len(a) >= 4 and a[2] == "--": sys.exit(hart(a[1], a[3:]))
    if c == "overdragen" and len(a) >= 3 and a[1] in ACCOUNTS: sys.exit(overdragen(a[1], a[2], " ".join(a[3:])))
    if c == "vrij" and len(a) == 2: sys.exit(overdragen("?", a[1], "uitgesteld"))
    if c == "klaar" and len(a) == 2: sys.exit(klaar(a[1]))
    if c == "open": sys.exit(open_taken())
    if c == "advies" and len(a) >= 3 and a[1] in ACCOUNTS: sys.exit(advies(a[1], int(a[2]), "loopt" in a[3:]))
    if c == "voorrang" and len(a) == 2 and a[1] in ACCOUNTS + ("uit",):
        if a[1] == "uit":
            VOORRANG.unlink(missing_ok=True); print("voorrang uit: de accounts verdelen weer eerlijk"); sys.exit(0)
        oud_pt = ((lees(VOORRANG) if VOORRANG.exists() else None) or {}).get("per_taak") or {}
        schrijf(VOORRANG, {"account": a[1], "sinds": nu().isoformat(timespec="seconds"), "per_taak": oud_pt})
        print(f"voorrang: account {a[1]} doet alle planning, account {ander(a[1])} pakt niets meer"); sys.exit(0)
    if c == "voorrang-taak" and len(a) == 3 and a[2] in ACCOUNTS + ("uit",):
        i = (lees(VOORRANG) if VOORRANG.exists() else None) or {"sinds": nu().isoformat(timespec="seconds")}
        pt = i.get("per_taak") or {}
        if a[2] == "uit": pt.pop(a[1], None)
        else: pt[a[1]] = a[2]
        i["per_taak"] = pt; schrijf(VOORRANG, i); print(f"voorrang per taak: {pt or 'geen'}"); sys.exit(0)
    if c == "overzicht": sys.exit(overzicht())
    sys.exit(__doc__)
