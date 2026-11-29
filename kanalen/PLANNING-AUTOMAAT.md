# Planning: drie kanalen, volledig automatisch

Eigenaar, 28 nov 2026 (avond): "alles combineren alle 3 kanalen en een planning maken en duidelijk praten met studio ai om zo
het beste met de hype mee te gaan ... alles automatisch zonder bericht, ik vertrouw dat jij alles goed gaat en dat je alles controleert".

- **Alleen bericht bij online:** in `~/.swan-ntfy.json` staat `"stil": true`, dus alle andere ntfy-berichten staan uit. Het enige bericht is van de Online-melder: "staat online" (eigenaar 28 nov).
- **Geen OK meer nodig:** de video's gaan op de geplande tijd vanzelf online.
- **Wat blijft:** alle controles, en de regels voor geld, claims, bronnen en geheugen.

## Dagritme (pc: één zware taak tegelijk)

| Tijd (NL) | Taak | Wat |
|---|---|---|
| 07:30 dagelijks | `kanalen-regisseur` (Claude) | 1. Hype zoeken. 2. Ask Studio per kanaal één hype-vraag stellen. 3. **Dagplan** hieronder invullen (onderwerp, soort, tijd per kanaal). 4. Gisteren nalopen (zie "Controles na publicatie"). |
| 08:30 dagelijks | `market-doodle-automaat` (Claude) | De short uit het dagplan maken, de poort, upload (17:30), TikTok. Op vrijdag ook de lange video (za 17:00). |
| 12:15 dagelijks | `blackswan-automaat` (Claude) | Ask Studio-ritme: 1-2 lang/week (do/zo 17:00), 3-4 shorts/week (di/vr/za 18:00), nooit na 20:00. |
| 22:00-08:00 | `Sleep Archives bewaker` (pc) | Sleep-video's, 1x per week: **zondag 21:00** (eigenaar 29 nov: "weekelijks"). Weer aan sinds 28 nov ± 23:50. |
| elke 15 min | `Online-melder` (pc) | Het ENIGE ntfy-bericht: "<kanaal>: Video/Short staat online" met titel en link, voor alle drie de kanalen (`tools/online_melder.py`). |
| 13:00 dagelijks | `odd-little-towns-automaat` (Claude) | Odd Little Towns-short in de vaste blokstijl (hype-verhaal, eigen stem, beat), alle controles, YouTube + TikTok om **20:00** (ma-vr) / **17:00** (za-zo); za ook een lange video (eigen verzonnen verhaal, 4-6 min) om 18:00. |
| ma 07:00 | `youtube-studio-ronde` (Claude) | Uitgebreide Ask Studio-ronde voor alle vier: analyse, trending, tijden en frequentie, thumbnails. Past de regels en deze planning aan. |
| — | `Market Doodle nee-wachter` (pc) | Uitgezet: er gaan geen berichten met een Nee-knop meer uit. |

**Volgorde bij botsing:** BlackswanVault-hype gaat voor, dan Market Doodle, dan Odd Little Towns, dan Sleep.
- Overdag pauzeren de automaten de Sleep-keten met `tools/keten_pauze.py` (bevriezen, nooit stoppen).
- Heeft de eigenaar Sleep op pauze gezet (`~/.sleep-stil`), dan blijft Sleep stil.

## Vaste plekken per week

| Kanaal | Ma | Di | Wo | Do | Vr | Za | Zo |
|---|---|---|---|---|---|---|---|
| Market Doodle | short 17:30 | short 17:30 | short 17:30 | short 17:30 | short 17:30 | **lang 17:00** + short 17:30 | short 17:30 |
| BlackswanVault | — | short 18:00 | — | **lang 17:00** (+ short) | short 18:00 | short 18:00 | **lang 17:00** (+ short) |
| Sleep Archives | | | | | | | **slaapvideo 21:00** |
| Odd Little Towns | short 20:00 | short 20:00 | short 20:00 | short 20:00 | short 20:00 | short 17:00 + **lang 18:00** | short 17:00 |

Studio of de regisseur passen dit aan als de cijfers iets anders zeggen, en schrijven dan hieronder waarom.

## Dagplan
De regisseur vult dit elke ochtend in, met de nieuwste dag bovenaan. De automaten lezen hun regel en volgen die.

| Datum | Kanaal | Soort | Onderwerp | Tijd | Waarom (hype/Studio) | Status |
|---|---|---|---|---|---|---|
| 2026-11-29 | Market Doodle | short | **What If You Earned $1 Every Second** (titel: "What If You Earned $1 Every Second? 💸"). Eerste zin (koud, bedrag meteen op een scherm): "Your phone buzzes, and your bank balance just went up by one dollar. Then again. And again." Teller loopt zichtbaar op (per minuut $60, per dag $86,400); twist rond 15 s; eind-vraag in beeld én stem: "What's the very first thing you're buying after 24 hours?" | 17:30 | Ask Studio 07:50 koos dit boven Infinite IQ: geld-What If's zijn de best bekeken shorts (NVIDIA 1.636 / 66% bleef kijken, $1M 1.476); niche-uitschieter "What If Your Card Could Never Be Declined?" 13,8x. Infinite IQ (regisseur gisteravond) gaat naar reserve; Cyber Monday te dicht op Black Friday. Nog niet op het kanaal. | ingepland aAyN2icMqqk (YouTube + TikTok 17:30, poort OPEN; automaat 09:40) |
| 2026-11-29 | BlackswanVault | lang + short | **CoreWeave: kredietmarkt prijst ~70% kans op wanbetaling** (CDS kort boven Lehman-piek 2008). Lang: "Wall Street Is Pricing a 70% Chance This AI Giant Fails" (Ask Studio 07:55, "most engaging"; reserve: "Is CoreWeave the AI Bubble's Lehman Moment?") Eerste zin: "While everyone watches Nvidia, the credit market is pricing a seventy percent chance that CoreWeave, the company renting Nvidia chips to Big Tech, can't pay its debt." Short: "CoreWeave's Default Risk Just Passed Lehman's 2008 Peak", frame 1 = het getal 70% + de Lehman-vergelijking. Bronnen: Bloomberg/CDS-data via TradingView, 24/7 Wall St (25-27 nov); noemen dat CoreWeave zegt aan zijn leenvoorwaarden te voldoen. | lang 17:00, short 18:30 | Groot vers nieuws, past bij Studio-trend "AI-bubbel / scheurtjes in AI-uitgaven"; Ask Studio koos dit boven Binance-hack, Nvidia-China en S&P-correctie. Ma 30 nov staan al AI-uitgaven ($700B) en Harvard ingepland: samen een AI-bubbel-reeks; eindscherm/links naar elkaar. | mislukt: lang vervalt (week vol, al 3 lang); Short half af (gebruikslimiet), niets geüpload (automaat 12:50) |
| 2026-11-29 | Sleep Archives | niets | — (volgende: zo 6 dec 21:00 Pearl Harbor 7v6ibNyBaRw, ingepland; do 10 dec Scott wordt nu gemaakt) | — | Sleep staat AAN (geen `~/.sleep-stil`); do+zo-ritme begint 6 dec. Ask Studio: trenches 1914 grootste kans, Pearl Harbor goede tweede; Troje past minder (mythe) maar mag als contrast. | niets |
| 2026-11-28 | Market Doodle | lang + short | GTA 6 echt leven | lang 17:00, short ±18:15 | GTA 6-hype (eigenaar zette ze zelf online) | online: lang fqN3ZBbJ_tM, short e9bXZ2wQiS0 (automaat 23:20: niets extra, max 1 short per dag) |
| 2026-11-28 | BlackswanVault | lang + short | Bitcoin (al ingepland) | lang 17:00, short 19:00 | stond al klaar | online: lang _dJmQs0VNt0, short gtqCj_lhfm4 (automaat 23:30: run te laat, niets extra) |

## Wijzigingen in de planning
- 2026-11-29 (eigenaar: "weekelijks"): Sleep Archives 1x per week, zondag 21:00. Volgorde: 6 dec Pearl Harbor, 13 dec Londen kerst 1843, 20 dec kerstbestand 1914, 27 dec Scott, 3 jan Troje, 10 jan dansplaag; Bethlehem reserve (kerst 2027).
- 2026-11-29 (eigenaar): de lange Odd Little Towns-video op zaterdag is een eigen verzonnen verhaal zoals de Shorts, maar 4-6 min (geen compilatie meer; compilatie alleen als noodoplossing). Vandaag (zo 29 nov) de kerstvideo om 17:00.
- 2026-11-29 (eigenaar: "elke dag een short ... en een lange video, bepaal dit met YouTube AI"; Ask Studio): Odd Little Towns elke dag een Short, ma-vr 20:00 en za-zo 17:00; za 18:00 een lange compilatie van 4-8 Shorts (3-5 min). Automaat dagelijks 13:00. Uitzondering: de kerstvideo ma 30 nov 19:00 (al ingepland).
- 2026-11-29 (eigenaar: "video is goed ... we kunnen dit nu automatisch maken met hype en alle controles"): 4e kanaal **Odd Little Towns** erbij. Short ma/wo/vr 19:00 (gemaakt om 14:00, na BlackswanVault 12:15 en voor de Doodle-upload). Eerste video: de kerstvideo op ma 30 nov 19:00. Zit in de regisseur, de Studio-ronde (authuser=4), de Online-melder en het groeibericht.
- 2026-11-29 07:55 (regisseur): Market Doodle-short vandaag gewisseld naar "$1 Every Second" (Ask Studio). BlackswanVault ma 30 nov en ma 7 dec blijven op maandag (Ask Studio: maandagavond 17-22 u hoog, AI-reeks versterkt elkaar). Sleep: Pearl Harbor stond op YouTube op za 5 dec, gezet op zo 6 dec 21:00 zoals de planning. Studio-regels toegepast op Londen (13 dec), Troje (17 dec) en loopgraven (20 dec): nieuwe titel, donkere thumbnail met één warm lichtpunt, kalme "Tonight, we will..."-zin in het begin. Geen tijdwijziging.
- 2026-11-29: eigenaar "doe gewoon wat studio zegt". BlackswanVault 1-2 lang (do/zo 17:00) + 3-4 shorts (di/vr/za 18:00). Market Doodle blijft 1 short/dag 17:30 + 1 lang za 17:00 (proef 3-4 min). Sleep do+zo 21:00: zo 6 dec Pearl Harbor, do 10 Scott, zo 13 Londen 1843, do 17 Troje, zo 20 kerstbestand, do 24 Bethlehem, zo 27 dansplaag.
- 2026-11-28 23:30 (regisseur): statusregel BlackswanVault 28 nov stond per ongeluk in de tabel "Vaste plekken per week"; verplaatst naar het Dagplan. Verder niets veranderd.
- 2026-11-29 (regisseur): geen tijdwijziging. Ask Studio BlackswanVault: zondag piek 19:00-20:00, lang 16:30-17:00 en short 18:30-19:00 is goed. Market Doodle: 17:30 houden.
- 2026-11-28 laat: Sleep weer aan, 2x per week wo+za 21:00. Volgorde op hype: wo 9 dec Scott/Amundsen, za 12 Londen kerst 1843, wo 16 Troje, za 19 kerstbestand 1914, wo 23 Bethlehem, za 26 dansplaag 1518. Za 5 dec Pearl Harbor.
- 2026-11-28: eerste versie. Market Doodle short 17:30 (Ask Studio), BlackswanVault 17:00/18:30 (Ask Studio), Sleep za 21:00 (op pauze).
