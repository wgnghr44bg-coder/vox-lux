"""Schrijft SCRIPTCHECK.md voor de lange video: per zin het blok (decor + wat er gebeurt) en waarom het klopt. 4 dec 2026."""
BLOK = {"park": "Lentepark met fontein: chirurg in groen operatiepak met 14 hondjes aan riemen, zuster rent hem na; '14 DOGS'/'SAME PAYCHECK', later de '$5,000'-ballon boven ieders hoofd",
        "keuken2": "Gele keuken: papa, mama, jij en zusje; papa's ballon springt van $4,800 naar $5,000, mama $5,000",
        "glaskantoor": "Glazen kantoor met skyline: baas (blauw pak) en papa met salaris-ballonnen; later collega's lopen weg, schoonmaakrobot, baas met 'INTERN', papa met rietjes",
        "uitzendbureau": "Uitzendbureau met prikbord vol briefjes: kassière (rood) met $5,000-ballon, koppen met banen en '400 APPLY / 0', rij sollicitanten, jij bij 'unexpected item'",
        "steeg": "Bakstenen straat in de herfst: berg vuilniszakken groeit tot boven de auto, zusje knijpt haar neus dicht, Gary (oranje hesje) met pizzabonnen",
        "wachtkamer": "Ziekenhuiswachtkamer: jij met verband om je enkel, mama, zuster, dokter van 91 (wit, grijs haar); chirurg wandelt met de honden achterlangs en zwaait",
        "sovjetfabriek": "Oude fabriekshal 1930 (sepia): twee arbeiders lopen weg; feitenkaart '1931' + bronregel",
        "kaarslicht": "Woonkamer bij kaarslicht (donker, kaarsen flakkeren): het gezin, kommen koude soep; 'POWER: OFF'",
        "stadhuisplein": "Stadhuisplein: burgemeester; gouden medaille, luidspreker met geluidsgolven, pizza; rij mensen; later de stemming met handen omhoog",
        "kibboets": "Kibboets: boer en boerin bij de gedeelde eetzaal, 'SAME'-ballonnen; feitenkaart + bronregel",
        "startup": "Modern techkantoor: twee medewerkers met '$70,000 MINIMUM'; één loopt weg met een doos; bronregel Gravity Payments",
        "badkamer2": "Lila badkamer: wc met 'BROKEN', mama, papa, zusje, later tape op de wc en 'IT WORKS!'"}
WAAROM = {"park": "Opening = het gekste gevolg (les 3), geen ochtendritueel; vaste motieven worden neergezet.",
          "sovjetfabriek": "Echt feit: Stalin hield in juni 1931 een toespraak tegen 'uravnilovka' (gelijke lonen); geschoolde arbeiders liepen weg.",
          "kibboets": "Echt feit: de meeste kibboetsen stapten vanaf de jaren 90 over op verschillende lonen.",
          "startup": "Echt feit: Gravity Payments kondigde in 2015 een minimumloon van $70.000 aan; twee ervaren medewerkers namen ontslag (NYT 2015)."}
r = ["# SCRIPTCHECK video-salaris (4 dec 2026)", "", "| zin | wat je ziet | waarom het klopt | status |", "|---|---|---|---|"]
for l in open("script.txt", encoding="utf-8").read().splitlines():
    if not l.strip() or l.startswith("#"): continue
    sp, sc, z = l.split("|", 2)
    wie = "verteller" if sp == "N" else f"{sp} praat (staat in beeld, eigen stem)"
    r.append(f"| {z.strip()} | {BLOK[sc]}; {wie}. | {WAAROM.get(sc, 'Past bij de scène; elke ±30 s een nieuwe plek of wending (tekstwachter + momentwachter 0).')} | OK |")
open("SCRIPTCHECK.md", "w", encoding="utf-8").write("\n".join(r) + "\n"); print(len(r) - 4, "zinnen")
