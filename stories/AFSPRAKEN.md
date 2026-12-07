# Vaste afspraken voor elke video (eigenaar, bijgewerkt 14 nov 2026)

Elke sessie, elk account en de keten op de pc houden zich hieraan. `tools/afspraken_check.py stories/<map>` controleert
dit; `tools/routine_lokaal.py` draait die controle vóór elke video en begint niet als er iets niet klopt.

## Geluid
- **Stem:** de eigen stem van de eigenaar ('Yesss', OmniVoice), snelheid 0.9, instellingen uit `audio_engine/B1.json`.
  Geen klonen van andermans stem. `stories/<map>/stem.json` mag alleen afwijken met `eigenaar_afwijking`.
- **Achtergrond:** open haard + B-effect (432 Hz), 10 LUFS onder de stem (`B1.json` → `achtergrond`, geluiden in
  `~/vox-lux-geluiden`, alleen op de pc). Geen oude W3-muziek. Ook proeven (`tools/b1_proef.py`) gebruiken deze achtergrond.

## Script (opbouw Sleepy History)
- Kalme gids, verleden tijd, IMG/HEAD/BODY-blokken (feit, uitleg, bewijs, nuance, slotgedachte), geen BRIDGE.
- Geen jij-vorm, geen vragen, geen "I", geen verzonnen hoofdpersonen, alleen kloppende feiten. Makkelijk Engels.
- **Begin (15 nov, eigenaar: "veel korter, rest your shoulders blah blah duurt te lang"):** 25-70 woorden, 2-3 zinnen die
  meteen het verhaal neerzetten (plaats + tijd + het beeld van de thumbnail). Geen "Let's begin" (15 nov). GEEN ontspanningszinnen
  (rest your shoulders, breathe, let your …), geen "In this story we will …".
- **Eerste onderwerp = de kern van de titel (15 nov, YouTube Studio):** bij Titanic haakten kijkers af toen het verhaal
  na het begin naar de scheepswerf in Belfast ging, terwijl ze kwamen voor het leven aan boord. Dus het eerste TOPIC gaat
  over wat de titel belooft (aan boord, kerstavond in de loopgraven, het oogstfeest); achtergrond komt daarna.
- **Abonneerzin:** niet in het begin maar in `src-feiten/abonneer.txt`; klinkt na feitje 2 (rond minuut 3). Elke video
  anders verwoord, maar even lang: 15-22 woorden (eigenaar 15 nov, zoals Gettysburg: 18 woorden).
- **Slot:** terugblik, "another … story … on the screen", kort abonneren, als laatste "Sleep well, and good night."
- Controles: `script_leesbaar` (GOED + TOON GOED), `check_afwisseling`, `script_check` (SCRIPT GOED).

## Beelden
- **Elk beeld een eigen plek en eigen licht (17 nov 2026, Dallas: "vaak dezelfde afbeelding"):** `src-feiten/stijl.txt`
  noemt alleen plaats + tijd en de filmlook. Nooit een vaste buitenscène (straat, gebouwen, lucht, avondlicht) in de
  stijlzin: die overstemt de beschrijving en dan wordt een diner, kantoor of woonkamer steeds dezelfde straat.
  `tools/bouw_feiten.py` kort de stijlzin daarom zelf in. Beschrijf binnen-scènes als binnen, en wissel af in plek,
  afstand (wijd, half, dichtbij) en licht (ochtend, middag, avond, lamplicht).
- **Echte archieffoto's waar ze bestaan (7 dec 2026, eigenaar: "probeer er rekening mee te houden"; kijker bij Pearl Harbor:
  "where are you getting all of these GOOFY pictures?", "I wouldn't post a video until you have the real pics"):** bij
  onderwerpen vanaf ±1850 (fotografie) eerst echte publiek-domeinfoto's zoeken: Library of Congress, National Archives (NARA),
  US Navy / NHHC, Wikimedia Commons (alleen "public domain" of CC0, licentie per foto noteren in `src-feiten/bronnen.txt`).
  Echte foto's voor bekende plekken, schepen, gebouwen en gebeurtenissen; AI-beelden alleen voor wat er niet op foto staat
  (sfeer, binnen-scènes, overgangen), in dezelfde look (zachte zwart-wit/sepia-toon) zodat het één geheel blijft. Langzame
  Ken Burns-beweging over de foto's. Geen foto's met watermerk of onduidelijke rechten.

## Titel
- Concreet met plaats en/of jaartal, **geen vraag**, altijd `| History for Sleep` erachter, geen uren.
- Vormen: "Life in <plaats>, <jaar>", "Life Aboard <schip>, <jaar>", "How <mensen> Survived <iets>", "<Gebeurtenis>, <jaar>".
  (CTR 14 nov: Titanic/Mayflower 4,8%, Vikings 7,4%; vraagtitels WW2 0,7%, Babylon 2,5%.)

## Thumbnail
- Stijl zoals Babylon: maanlogo "SLEEP ARCHIVES", groot wit onderwerp, geel jaartal, links.
- Rechts alleen het kenmerkende beeld, groot en van dichtbij (de mammoet, de oogsttafel, het boerenhuisje), GEEN mensen;
  links een rustige lege achtergrond (eigenaar 18 nov 2026: "hele duidelijke manier ... meteen ziet waar de video over
  gaat"; vervangt de regel van 14 nov met mensen erbij). Niets moderns of uit een andere tijd (bv. geen schoorsteen of
  glas rond 1300), geen zwevende voorwerpen.
- De letters raken het onderwerp nooit (eigenaar 18 nov): `opmaak()` schuift het beeld 130 px naar rechts; altijd zelf nakijken.
- In `planning.txt` een regel `thumbnail kenmerk: …`; de keten maakt hem met `tools/thumbnail_v3.py`.

## Afspeellijsten
- De keten zet elke nieuwe video automatisch in "History for Sleep – Full Documentaries" en in de lijst van zijn soort
  (`soort` in planning.txt): ramp, oudheid, middeleeuwen, mysterie, oorlog, verlaten, reis. Geen nieuwe lijsten
  (eigenaar 28 okt). Afspeellijsten laten YouTube na een video automatisch de volgende spelen: meer kijktijd 's nachts.

## Planning
- Ma, wo en za 21:00 (NL). Zo dat het beste is voor het kanaal en mee met de hype: hype-wachter (elke dag 08:30),
  jaardagen, en onderwerpen waar kijkers op zoeken (YouTube Studio). Datums alleen veranderen met de eigenaar.

## Altijd eerst vragen
- Alles wat geld kost, en alles wat iets verwijdert (ook video's op YouTube). Video's niet opnieuw uploaden of
  verwijderen: titel en thumbnail kunnen in YouTube Studio worden aangepast zonder views te verliezen.

## Tweede kanaal: Noir Traces (was Altena; vast sinds 17 nov 2026)
- Kanaal **Noir Traces** (naam op YouTube NOIRTRACES, eerst Altena; UC_6p9gp5aBf-eHY5VmJEw4w): bodycam, verhoren, arrestaties (kanalen/bodycam/PLAN.md). Beschrijving + trefwoorden gezet 17 nov. Sleutelnaam blijft "altena". staat op een **ander e-mailadres** dan Sleep Archives. Gekoppeld met
  alle rechten (uploaden, aanpassen, statistieken) via `python tools/youtube_koppel.py altena --schrijf`
  (zelfde Google-app "Vox Lux Uploader"; redirect `http://127.0.0.1:8765` staat in de Cloud Console).
- Sleutel staat op de pc in `~/.yt-altena.json` (**buiten git**, nooit committen).
- Kiezen: zet `YT_KANAAL=altena`, dan gebruikt `tools/youtube_upload.access_token()` (en alles wat die gebruikt)
  Altena. Zonder `YT_KANAAL` blijft alles op Sleep Archives. Controle: `python tools/youtube_koppel.py altena --test`.
- Stand 17 nov: 4 abonnees, 0 video's, beschrijving "Njoy Life". **Niche en naam kiest de eigenaar nog**; advies: een
  andere slaapniche dan geschiedenis (mythologie, natuur/heelal) zodat de kanalen niet met elkaar concurreren.
- **Let op vóór de eerste Altena-upload:** `tools/vervang_video.py` controleert dat een upload op "Sleep Archives"
  staat en verwijdert hem anders meteen. Die controle eerst kanaal-afhankelijk maken (naam uit `YT_KANAAL`).
- Kanaalnaam en profielfoto kan alleen de eigenaar in Studio veranderen; Claude maakt de afbeeldingen.

## Studio-regels (Ask Studio 28 nov 2026 nacht; zie STUDIO-ADVIES.md)
- **Begin:** de eerste 15-30 s zonder harde muziekaccenten of plotselinge stem; meteen zacht en traag, en één kalme zin over wat de luisteraar vannacht hoort (45-55% vertrekt nu in de eerste minuut).
- **Onderwerp:** voorkeur voor koud, afgezonderd, nachtelijk (poolreizen, vuurtorens, schepen, kloosters, sterrenwachten); de lijst staat in STUDIO-ADVIES.md onder "Volgende onderwerpen (Studio)".
- **Thumbnail:** donker en dromerig, één warm lichtpunt, een mens bij vuur of in een warme schuilplaats in plaats van een stilleven; tekst = een sfeerzin ("THE FROZEN NIGHT"), het jaartal klein in een goudkleurig kader.
- **Titel:** zet de luisteraar in de plek: "A Quiet Winter in Plymouth, 1621 | History for Sleep" in plaats van "The First Thanksgiving, Plymouth 1621".
- **Tijd en ritme:** 1 per week, **zo 21:00 NL** (eigenaar 29 nov "weekelijks"; `tools/routine_lokaal.py` plant al alleen zondag). Ask Studio 30 nov: zondagavond is in de slaapniche het sterkst, lange video's 20:00-22:00.
- **Ask Studio 30 nov (aanvulling):**
  - **Titel:** vaste formule "Life in / A Year in [plaats], [jaartal] | History for Sleep". Geen "How People Survived ..." (Ice Age 1,11% CTR) en geen "... Facts to Fall Asleep To" (0,50%). Great Depression 1933: 3,81%.
  - **Thumbnail:** altijd mensen in beeld (gezin, mensen rond een vuur), schemer of nacht met warm licht als brandpunt; geen los dier/object op een lichte, koude vlakte. Max 2-3 woorden.
  - **Eerste 60-90 s:** heel zacht, geen abrupte geluidswissel, geen lange inleiding.
  - **Uitspraak:** historische namen en termen goed uitspreken (Whisper-controle op namen).

- **Tekstregels alle kanalen (eigenaar 29 nov):** titel zonder #, beschrijving en TikTok-tekst kort (max 300 tekens) met 3-5 hashtags. Zie `kanalen/TEKST-REGELS.md`; `tools/youtube_upload.py` bewaakt het.
