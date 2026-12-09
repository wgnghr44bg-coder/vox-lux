"""9 dec: vult BEELDCONTROLE.md in na eigen controle van alle 7 bladen (tweede render, na herstel: telefoon zonder hand op het plein en in de kantine, maan achter de eindtekst)."""
kop = open('BEELDCONTROLE-sjabloon.md', encoding='utf-8').read()
lijst = kop[kop.index('Loop bij ELK'):kop.index('## Verhaal')]
verhaal_kop = "## Verhaal (lees het script als een kijker die NIETS weet)\n"
rij = [("0.3", 1, "schoolbus, jij met telefoon in de hand, 2H 58M boven jou, 1H 05M boven de chauffeur (pet op het hoofd), balk YOUR SCREEN TIME"),
("1.8", 1, "zelfde, getal loopt op naar 2H 59M bij 'screen time floats'"),
("3.3", 1, "3H 01M boven je hoofd bij 'right above your head'"),
("4.8", 1, "beide getallen zichtbaar bij 'everyone can see it'"),
("6.3", 2, "chauffeur (label BUS DRIVER) wijst verbaasd naar jou, jouw getal 3H 04M"),
("7.8", 2, "schoolplein, jij loopt binnen (geen telefoon bij zwaaiende armen), juf met 0H 35M"),
("9.3", 2, "jij staat stil en scrollt (telefoon in de hand), getal 4H 56M rood"),
("10.8", 2, "5H 00M bij 'five hours'"),
("12.3", 3, "juf (label TEACHER) wijst boos naar jou bij 'Put it away!'"),
("13.8", 3, "kantine, jij en crush achter de tafel, telefoon in jouw hand boven het tafelblad, crush 0H 00M"),
("15.3", 3, "zelfde, 'her number is' met 0H 00M boven haar"),
("16.8", 3, "'zero', getallen niet over gezichten; prullenbak op de vloer"),
("18.3", 4, "crush (label CRUSH) kijkt vies en spreidt de armen bij 'Gross.'"),
("19.8", 4, "jij gooit: telefoon vliegt uit je hand (expres in de lucht)"),
("21.3", 4, "telefoon valt in de prullenbak, jouw getal stopt op 5H 11M"),
("22.8", 4, "voetbalveld, jij rent met de bal, pauzeteken naast 5H 11M"),
("24.3", 5, "getal blijft 5H 11M met pauzeteken bij 'finally stops'"),
("25.8", 5, "veranda 's nachts, papa (boos) en jij, papa nog zonder getal"),
("27.3", 5, "papa praat met handen bij 'lectures you about screens'"),
("28.8", 5, "15H 00M springt op boven papa, jij wijst ernaar, papa met telefoon in de hand"),
("30.3", 6, "15H 00M rood boven papa bij 'fifteen hours', jij verbaasd"),
("31.8", 6, "papa (label DAD) met telefoon in de hand bij 'Those were work emails!'; prullenbak op de vloer"),
("33.3", 6, "jij gooit papa's telefoon (in de lucht, expres), papa schrikt met armen omhoog"),
("34.8", 6, "nacht met maan, getallen nog 5H / 15H vlak voor middernacht"),
("36.3", 7, "getallen tellen terug (0H 17M / 0H 50M) bij 'resets to', maan linksboven"),
("37.8", 7, "alles 0H 00M, maan weg, denkwolken telefoon en zoekbalk, SCREEN TIME OR SEARCH HISTORY? groot, niet over gezichten"),
("39.3", 7, "zelfde bij 'or search history?'"),
("40.8", 7, "slotbeeld met eindvraag, iedereen heel in beeld")]
t = "| t (s) | blad | wat zie ik | uitslag |\n|---|---|---|---|\n" + "".join(f"| {a} | blad_{b:02d}.jpg | {c} | OK |\n" for a, b, c in rij)
kt = open('kijkerstest.txt', encoding='utf-8').read()
uit = (f"# BEELDCONTROLE short-schermtijd.mp4\n\n**0 fouten**\n\n{lijst}{verhaal_kop}"
       "- V1. Regel EN gevolg in zin 1: je schermtijd zweeft boven je hoofd en iedereen ziet het (getal al in beeld 1). -> JA\n"
       "- V2. Waarom iedereen reageert volgt uit de regel (chauffeur, juf, crush zien jouw getal; papa's getal verraadt hem). -> JA\n"
       "- V3. Elk ding in beeld heeft een reden: getallen = de regel, pauzeteken = getal stopt (gezegd), maan = middernacht (gezegd), denkwolken = de eindvraag. -> JA\n"
       "- V4. Kijkerstest (letterlijk hieronder): regel + gevolg goed, eerste zin ja, 8/10. -> JA\n\n"
       f"Kijkerstest:\n{kt}\nVERHAAL: GOED\n\n"
       "Hoedwachter: alleen de chauffeur heeft een pet; zit in elk beeld op het hoofd.\n"
       "Richting gecontroleerd: getallen stijgen (3H -> 5H) en dalen bij middernacht (-> 0H); telefoon vliegt omlaag IN de prullenbak; jij rent naar links naar het doel.\n\n"
       f"Uitslag per beeld: `OK` of `FOUT: <wat>`.\n\n{t}\n"
       "Gevonden en hersteld in de eerste render: telefoon getekend op de borst terwijl de armen zwaaiden (plein), telefoon los op de tafelrand omdat de hand achter de tafel zat (kantine), maan achter de eindtekst. Nieuwe controle in maak_short.py: 'TELEFOON zonder hand'.\n")
open('BEELDCONTROLE.md', 'w', encoding='utf-8').write(uit); print("ok")
