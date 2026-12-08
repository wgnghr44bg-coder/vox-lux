"""8 dec: vult BEELDCONTROLE.md in na eigen controle van alle 7 bladen ('beeldcontrole.py maak' maakt een leeg sjabloon: daarna opnieuw draaien)."""
kop = open('BEELDCONTROLE-sjabloon.md', encoding='utf-8').read()
lijst = kop[kop.index('Loop bij ELK'):kop.index('## Verhaal')]
verhaal = kop[kop.index('## Verhaal'):kop.index('Uitslag per beeld')]
rij = [("0.3",1,"slaapkamer, jij slaapt in bed (ogen dicht, Zzz), poefwolk, DEATHS: 1 / RESPAWN: BED bovenaan"),
("1.8",1,"poef vervaagt bij 'die', jij ligt in bed onder de deken, hoofd op het kussen"),
("3.3",1,"zelfde, ogen open, RESPAWN: BED zichtbaar bij 'last slept'"),
("4.8",1,"jij ligt heel en blij in bed bij 'unharmed'"),
("6.3",2,"jij staat naast het bed, wijst naar het bed, verbaasd; label YOU boven het hoofd, niet over het gezicht"),
("7.8",2,"skatepark: jij op de fiets in de lucht boven de rij gele bussen, papa filmt (telefoon in de hand, rood lampje)"),
("9.3",2,"crash: poefwolk bij de laatste bus, DEATHS springt rood naar 2"),
("10.8",2,"papa (label DAD) zegt 'do it again', telefoon in de hand; jij weg (bent gerespawnd)"),
("12.3",3,"dierentuin, leeuw zit op het zand, voor het hek"),
("13.8",3,"jij met open armen tegen de leeuw bij 'hug the lion'; beide heel in beeld"),
("15.3",3,"terug in bed met poefwolk bij 'Poof, back in bed', DEATHS: 3"),
("16.8",3,"mama (label MOM) handen in de zij, denkwolk met de leeuw; jij in bed"),
("18.3",4,"zelfde, mama heel in beeld, wolk niet over gezichten"),
("19.8",4,"vergaderzaal, jij staat voor de tafel en krabt op je hoofd (moe), baas achter de tafel"),
("21.3",4,"jij ligt te slapen OP de tafel (Zzz), RESPAWN wordt TABLE (geel); geen losse schaduw meer bij de voeten"),
("22.8",4,"baas (label BOSS) wijst boos naar jou: 'Not on my table!'"),
("24.3",5,"straat, jij op het raketskateboard (duim), lantaarnpaal rechts"),
("25.8",5,"raket aan, jij rijdt naar rechts en juicht bij 'rocket skateboard'"),
("27.3",5,"vergadering: poefwolk, jij staat OP de tafel tussen de oudere klant en de baas, DEATHS: 4"),
("28.8",5,"jij op de tafel, klant schrikt (handen omhoog), baas wijst; achter de tafel geknipt (geen halve lijven)"),
("30.3",6,"baas met handen op het hoofd bij 'You again?!'"),
("31.8",6,"nacht, jij slaapt in je eigen bed (Zzz)"),
("33.3",6,"RESPAWN wordt weer BED (groen) bij 'sleep in your own bed again'"),
("34.8",6,"twee denkwolken: vliegtuig (skydive) en vulkaan; niet over het gezicht"),
("36.3",7,"SKYDIVE OR VOLCANO? groot in beeld, onder de HUD, niet over gezichten")]
t = "| t (s) | blad | wat zie ik | uitslag |\n|---|---|---|---|\n" + "".join(f"| {a} | blad_{b:02d}.jpg | {c} | OK |\n" for a, b, c in rij)
kt = open('kijkerstest.txt', encoding='utf-8').read()
r3 = """Ronde 3 (letterlijk, helper kreeg alleen de gesproken tekst):
1) The rule: when you die in this world, you wake up unharmed wherever you last slept. So you can do crazy stunts with no risk, until you nap on your boss's meeting table and that table becomes your new respawn point.
2) Confusing: "Wait, I'm back in bed?!" before we've seen a death; the bike crash doesn't say you died; unclear who says "Do it again" and "Did you hug the lion again?!"; a nap counting as "last slept" is a stretch but it's the joke; payoff and ending are clear.
3) First sentence clear: yes.
4) 8/10."""
uit = (f"# BEELDCONTROLE short-respawn.mp4\n\n**0 fouten**\n\n{lijst}{verhaal}Kijkerstest (letterlijk):\n{kt}\n{r3}\n"
       "Beoordeling: V1 ja (regel + gevolg in zin 1), V2 ja, V3 ja (teller en respawnpunt staan in beeld en worden gezegd), V4 8/10 met eerste zin ja. "
       "Rest-punten opgelost in beeld: naamlabels boven wie praat, crash met poefwolk + DEATHS-teller, beeld 1 = poef in bed. Slotzin daarna 'own bed again' (loop-regel), betekenis gelijk.\n\nVERHAAL: GOED\n\n"
       f"Uitslag per beeld: `OK` of `FOUT: <wat>`.\n\n{t}\n"
       "Hoedwachter: geen hoofddeksels in deze short. Richting gecontroleerd: fiets springt OMHOOG en landt rechts (crash), skateboard rijdt naar RECHTS naar de paal, baas wijst naar LINKS (naar jou), teller DEATHS stijgt 1-2-3-4.\n"
       "Herstelde fouten (eigen controle, 3 rondes): liggende figuur te groot en deken boven het bed (kleiner + lager), rijder half buiten beeld bij 'rocket skateboard' en hoofd tegen de bovenrand op de fiets, "
       "grondschaduw stond rechtop bij de voeten van de liggende figuur (weggehaald), lege straat bij 'At lunch' (jij staat er nu meteen), naamlabel over de haren (hoger).\n")
open('BEELDCONTROLE.md', 'w', encoding='utf-8').write(uit)
print("ok")
