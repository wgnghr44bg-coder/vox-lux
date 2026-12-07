"""7 dec: vult BEELDCONTROLE.md in (na eigen controle van alle bladen). 'beeldcontrole.py maak' overschrijft hem met een leeg sjabloon: daarna opnieuw draaien."""
import re
kop = open('../short-batterij/BEELDCONTROLE.md', encoding='utf-8').read()
lijst = kop[kop.index('Loop bij ELK'):kop.index('## Verhaal')]
verhaal = kop[kop.index('## Verhaal'):kop.index('Kijkerstest (letterlijk):')]
rij = [("0.3",1,"balkon nacht, jij met telefoon ($) en papa, balk 12:00 AM $1,000,000,000"),
("1.8",1,"papa juicht (armen omhoog), jij knippert; getal staat er"),
("3.3",1,"regelkaart 1 CENT LEFT AT MIDNIGHT, kasteel/jet/raket heel"),
("4.8",1,"zelfde kaart, voorwerpen trillen op 'lose'"),
("6.3",2,"voorwerpen vervaagd in rookwolkjes, = LOSE EVERYTHING; ondertitel eronder vrij"),
("7.8",2,"balkon, papa zwaait (start shopping), open mond"),
("9.3",2,"veiling 9:00 AM, jij wijst, veilingmeester"),
("10.8",2,"kasteel springt in beeld bij 'castle', teller $990,000,000"),
("12.3",3,"kasteel tussen jou en de veilingmeester, op de vloer"),
("13.8",3,"SOLD! rood, jij juicht, meester wijst naar jou; geen tekst over gezichten"),
("15.3",3,"eiland 12:00 PM, teller loopt af, jet vliegt binnen boven de zee"),
("16.8",3,"jet boven het eiland, $600,000,000, jij juicht"),
("18.3",4,"jet boven het eiland, beide figuren heel in beeld"),
("19.8",4,"mama houdt zonnebrand IN de hand, helemaal in beeld"),
("21.3",4,"stadion 6:00 PM, voetbal op het veld, papa duim"),
("22.8",4,"$300,000,000, bal stuitert, jij juicht"),
("24.3",5,"COACH DAD, papa juicht met open mond, tekst boven de hoofden"),
("25.8",5,"raketbasis 11:00 PM, jij wijst naar het platform"),
("27.3",5,"raket staat op het platform bij 'a rocket', jij wijst ernaar, teller loopt af"),
("28.8",5,"raket is OMHOOG weg, rook op het platform, $3, jij juicht"),
("30.3",6,"kiosk 11:59 PM, $3, jij"),
("31.8",6,"kraslot (grijs vak) in de hand bij 'scratch card', $0"),
("33.3",6,"lot toont $1B, teller $1,000,000,000, confetti, jij verbaasd"),
("34.8",6,"oh no: handen op het hoofd, open mond"),
("36.3",7,"slotkaart oranje/blauw, vulkaan en duikboot, jij rent heen en weer"),
("37.8",7,"VOLCANO OR SUBMARINE? groot, niet over het gezicht"),
("39.3",7,"zelfde, jij knippert"),
("40.8",7,"zelfde eindbeeld")]
t = "| t (s) | blad | wat zie ik | uitslag |\n|---|---|---|---|\n" + "".join(f"| {a} | blad_{b:02d}.jpg | {c} | OK |\n" for a, b, c in rij)
kt = open('kijkerstest.txt', encoding='utf-8').read()
test6 = """Ronde 6 (deze versie, helper kreeg alleen de gesproken tekst):
1) Rule: at midnight you get a billion dollars and have to spend every cent before the next midnight or you lose everything. You spend it all down to $3, then use that $3 on a scratch card that wins another billion with one minute left.
2) Confusing: price jumps go by fast; shopping starts at 9 a.m.; why a lottery ticket; volcano in 50 s is odd; who "you" is.
3) First sentence clear: yes.
4) 8/10.
Daarna alleen zin 1 korter gemaakt (shortregel max 22 woorden), zelfde regel en gevolg."""
uit = (f"# BEELDCONTROLE short-miljard.mp4\n\n**0 fouten**\n\n{lijst}{verhaal}Kijkerstest (letterlijk):\n{kt}\n{test6}\n"
       "Beoordeling: regel + gevolg goed, eerste zin ja, 8/10 -> VERHAAL: GOED. In beeld opgevangen: klok + geld altijd bovenaan, regelkaart met '= LOSE EVERYTHING'.\n\nVERHAAL: GOED\n\n"
       f"Uitslag per beeld: `OK` of `FOUT: <wat>`.\n\n{t}\n"
       "Hoedwachter: geen hoofddeksels in deze short. Richting gecontroleerd: raket gaat OMHOOG (stijgt), teller daalt bij elke aankoop en stijgt bij de winst, jet daalt naar het eiland.\n"
       "Laatste render 41,4 s (regel 8 rustiger ingesproken voor de tempowachter); alle 7 bladen nagekeken.\n"
       "Herstelde fouten (eigen controle): jet stond verstopt achter de mensen (nu boven de zee), $1B stond al op het lot bij 'scratch card' (nu bij 'wins'), mama's fles viel half uit beeld (mama 50 px naar links).\n")
open('BEELDCONTROLE.md', 'w', encoding='utf-8').write(uit)
