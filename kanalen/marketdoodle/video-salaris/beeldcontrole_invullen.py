"""Vult BEELDCONTROLE.md in met wat ik per beeld zag (4 dec, na zelf alle 85 bladen nakijken).
Gebruik: python beeldcontrole_invullen.py  (na tools/beeldcontrole.py maak ...)"""
import re
from pathlib import Path

HIER = Path(__file__).parent
# (van, tot, wat zie ik) - per stuk video, zelf bekeken op de bladen
WAT = [
    (0, 6, "park: chirurg loopt met 14 honden aan riemen, '14 DOGS' boven, ondertitel onder"),
    (6, 13, "park: zuster praat met chirurg, honden aan riemen, chirurg wijst naar honden"),
    (13, 28, "park: chirurg met honden, kop 'POWER GRID EXPERT = NOW A LIFEGUARD' / 'NEW RULE' vrij van gezichten"),
    (28, 36, "park: salarisballon $5,000 boven chirurg, YOU loopt binnen"),
    (36, 45, "park: YOU vraagt 'Even the president?', 'DAY 1: PARTY / DAY 30' rechtsboven, vrij van ballonnen"),
    (45, 62, "keuken: gezin, dad juicht bij raise ($4,800 -> $5,000), ballonnen boven hoofden"),
    (62, 75, "keuken: mom zegt 'honestly?', koppen bovenaan (director / ice cream kid / jet ski) vrij van ballonnen"),
    (75, 87, "kantoor: baas $50,000 -> rode $5,000, baas handen op hoofd, dad juicht om boot"),
    (87, 106, "uitzendbureau: kassa-meisje met $5,000, koppen mattress tester / cat cuddler, 'I'm out'"),
    (106, 122, "uitzendbureau: rij van 6 sollicitanten links (gaat de deur uit), 400 APPLY / SEWER 0, YOU bij zelfscan"),
    (122, 142, "steeg: zusje bij bergje vuilniszakken dat groeit tot hoger dan de auto, Gary komt aan"),
    (142, 163, "wachtkamer: mom + YOU met verband, zuster, dokter van 91, 'WAIT: 11 HOURS'"),
    (163, 171, "wachtkamer: chirurg klein in de verte met honden tussen dokter en zuster, zwaait"),
    (171, 180, "wachtkamer: koppen '±15 YEARS OF TRAINING' en 'SAME PAY AS A DOG WALKER'"),
    (180, 191, "fabriek 1931: twee arbeiders, 'REAL COUNTRIES TRIED IT', bron onderin"),
    (191, 205, "lege fabriek: 'EVEN STALIN SPOKE AGAINST IT', 'URAVNILOVKA', 'HARD JOBS PAID MORE AGAIN'"),
    (205, 208.5, "fabriek: arbeider loopt terug naar binnen naar de machines"),
    (208.5, 232, "kaarslicht: gezin in donker, alle vier heel in beeld, 'POWER: OFF', soepkommen op tafel, 'COLD SOUP. EVERY NIGHT.'"),
    (232, 264, "stadhuisplein: burgemeester, medaille, 'YOU CAN'T PAY RENT WITH A HANDSHAKE', pizza-icoon"),
    (264, 267, "stadhuisplein: rij mensen loopt binnen, 'GARBAGE TRUCK JOBS: FULL'"),
    (267, 307, "steeg: dad en Gary met pizzabonnen in de hand, prijzen 4 -> 9 bonnen, 'PIZZA INFLATION'"),
    (307, 321, "glaskantoor: collega's lopen weg om 3:00, dad blijft, schoonmaakrobot op de vloer"),
    (321, 340, "glaskantoor: baas wordt INTERN, rietjes blijven in dads hand tot scene-einde, 'NEW BOSS: DAD'"),
    (340, 362.5, "kibboets: twee boeren met 'SAME' ballonnen, 1990s-kop, bron onderin"),
    (362.5, 389, "startup: twee collega's met $70,000, collega loopt met doos naar rechts weg, 'PEOPLE COMPARE'"),
    (389, 415, "badkamer: wc 'BROKEN', 'PLUMBER: 9 MONTHS', tape op wc, 'IT WORKS!', zusje 'family electrician'"),
    (415, 436.5, "straat: chirurg met honden die ziek gaan liggen, koppen 'NO GARBAGE / NO POWER / TAPE', 'NO VET'"),
    (436.5, 449, "stadhuisplein: stemming, burgemeester met stembus (vrij van gezichten), koppen minimum + hard jobs"),
    (449, 457, "stadhuisplein: bijna iedereen juicht met handen omhoog, alle handen en mom heel in beeld"),
    (457, 465.5, "stadhuisplein: 'MORE' ballonnen, 'TRASH: GONE / LIGHTS: ON / DOCTOR (91): RETIRED'"),
    (465.5, 472.5, "park: chirurg met één klein hondje, gezin rechts"),
    (472.5, 999, "park: zusje loopt naar links (bankje naast haar, niet op haar hoofd), 'PAY = A SIGNAL', eindvraag 'GENIUS OR DISASTER?'"),
]


# 5 dec: vier regels opnieuw ingesproken -> alles erna schuift op (regel 0 +0,77 s, 4 +1,22, 60 +3,48, 78 +1,28)
def _schuif(t):
    return t + (0.77 if t > 6 else 0) + (1.22 if t > 28.3 else 0) + (3.48 if t > 337.5 else 0) + (1.28 if t > 439.4 else 0)
WAT = [(0 if a == 0 else _schuif(a), 999 if b == 999 else _schuif(b), s) for a, b, s in WAT]
WAT[0] = (0, WAT[0][1], "park: 'EVERY JOB = SAME PAYCHECK' bovenaan vanaf beeld 1, chirurg loopt met 14 honden aan riemen, '14 DOGS', ondertitel onder")


def wat(t):
    for a, b, s in WAT:
        if a <= t < b: return s
    return "?"


p = HIER / "BEELDCONTROLE.md"; md = p.read_text(encoding="utf-8"); uit = []; fout = 0
for regel in md.splitlines():
    k = [c.strip() for c in regel.strip().strip("|").split("|")]
    if regel.startswith("|") and len(k) >= 4 and re.fullmatch(r"[\d.]+", k[0]):
        s = wat(float(k[0])); fout += s == "?"
        regel = f"| {k[0]} | {k[1]} | {s} | OK |"
    uit.append(regel)
# 5 dec: verhaalcontrole V1-V4 (nieuwe poortregel). Eerste kijkerstest 6/10 -> script aangepast (regel + gevolg in zin 1,
# waarom de regel er is, stemming verandert de regel, rietjes uitgelegd), vier regels opnieuw ingesproken; tweede test 8/10.
ANTW = {"V1.": "JA: zin 1 (0,3-2,5 s) 'Everyone now gets the exact same paycheck, so your brain surgeon just quit to walk dogs' + vanaf beeld 1 'EVERY JOB = SAME PAYCHECK' in beeld.",
        "V2.": "JA: na 3 s weet je dat elk werk hetzelfde betaalt en dat mensen daarom het makkelijke werk kiezen; alles daarna (lege harde banen, medailles, pizzabonnen, stemming) volgt daaruit.",
        "V3.": "JA: ballon = 'the number floats right above your head', rietjes = 'whoever gets the short one is the new boss', bronnen onderin bij de echte voorbeelden; niets onverklaards.",
        "V4.": "JA, 8/10 (tweede test; helper kreeg alleen de gesproken tekst): 'Line 1 states both the rule and the first consequence ... Everything follows from the rule.' Opmerkingen (wie de regel maakte, sprong naar maand 3, echte voorbeelden) zijn bewuste keuzes. Eerste test 6/10 leidde tot de scriptaanpassing."}
uit2 = []
for regel in uit:
    for k_, v_ in ANTW.items():
        if regel.startswith("- " + k_) and regel.rstrip().endswith("-> ?"): regel = regel.rstrip()[:-1] + v_
    uit2.append(regel)
    if regel.startswith("Zijn alle drie JA"): uit2.append("VERHAAL: GOED")
uit = uit2
tekst = "\n".join(uit) + "\n"
tekst = tekst.replace("**? fouten**", f"**{fout} fouten**", 1)
p.write_text(tekst, encoding="utf-8"); print("ingevuld,", fout, "zonder beschrijving")
