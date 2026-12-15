# Slaapgeluid-kanaal (nieuw idee eigenaar, 15 dec 2026)

Lange slaap-/sfeervideo's (8-10 uur): één plek uit de geschiedenis per video, echt geluid, rustige beweging, geen tekst.
Los van Sleep Archives. **Nog niets online, geen account.** Eerst kiest de eigenaar naam, stijl en ritme en keurt de proef goed.

## 1. Wat de toppers doen (gekeken 15 dec 2026)
| Video | Kanaal | Views | Lengte |
|---|---|---|---|
| VICTORIAN ERA AMBIENCE: Soft Rain Sounds, Horses, Crows, Bell Sounds | Autumn Cozy | 6,8 mln | 3 u |
| VICTORIAN AMBIENCE: Victorian London Thunderstorm | Autumn Cozy | 3,5 mln | 3 u |
| Heavy Rain In Victorian London \| Rain On Window \| 8 Hours | Ambient Renders | 2,7 mln | 8 u |
| Wind Sounds For Sleeping \| Thunderstorm Over A Medieval Castle | Ambient Renders | 2,2 mln | 8 u |
| You're Reading Alone at Victorian London by the Window | Nostalgic Dark Academia | 2,2 mln | 3,7 u |
| Historic Ambience – Rain & Thunderstorm Sounds from an Old Castle | Castle Sleep Sounds | 1,4 mln | 3 u |
| Cozy Ship Cabin Thunderstorm Ambience | Calmed By Nature | 0,6 mln | 3 u |
| Viking Mead Hall - Relaxing Fireplace with Crackling | Danheim | 0,45 mln | 2 u |
| Cozy Christmas Ambience with Falling Snow & Crackling Fireplace (No Ads) | Cozy Dream Window (10k abo) | 1,7 mln | 8 u |

Wat werkt:
- **Plek + tijdperk + geluid** in de titel ("Victorian London", "Medieval Castle", "Ship Cabin") doet het beter dan alleen "Rain Sounds".
  De gewone "Rain Sounds 10 Hours" zijn verdeeld onder heel grote oude video's (160 mln); daar win je niet.
- Thumbnail = het beeld van de video zelf: donker, warm licht (vuur, kaars, lantaarn) tegen koud blauw (regen, storm). **Geen tekst.**
- Lengte: 3 uur of 8-10 uur. Lang = meer kijkuren.
- Meestal alleen geluid; muziek is een eigen tak ("Ambient Sleep Music", kerstpiano bij haard).
- Titelwoorden die veel terugkomen: Ambience, Rain on Window, Thunderstorm, Crackling Fireplace, for Sleep, Deep Sleep, No Ads, 8/10 Hours, 4K.
- Bijna allemaal kleine kanalen (geen grote spelers). Per view weinig geld, maar heel veel kijkuren.

## 2. Voorstel naam (eigenaar kiest)
Gecheckt op YouTube 15 dec: Sleep Through Time, Old World Ambience, Embers of Time, Hearth & Hours, Quiet Centuries bestaan al.
Lijken vrij:
0. **GEMAAKT (eigenaar 15 dec 2026): Old Night Sleep, @OldNightSleep, channelId UCib2f0_fuflAhnemPR1_QUQ**
1. Hushed Eras (handle bezet)
2. **Candlewick Hours** (warm, kaars; past minder bij zee/trein)
3. **Rainy Eras** (duidelijk, maar alleen regen)

## 3. Stijl
- Elke video: één plek en tijdperk, één hoofdgeluid + 1-2 bijgeluiden, beweging in vuur/kaars/regen/bliksem/sneeuw, geen tekst.
- Twee soorten om af te wisselen: **A alleen geluid** (± 2/3) en **B met rustige muziek** (± 1/3; steeds ander stuk, andere toonsoort/instrumenten).
- Lijst plekken (wisselen, nooit twee keer dezelfde combinatie): middeleeuws kasteel (onweer), vikinglanghuis (haard + sneeuwstorm),
  Titanic-kajuit (golven + scheepsromp), Victoriaans Londen (regen, paarden, klokken), Japanse berghut (regen op hout),
  Wild West-saloon (wind + geroezemoes), kloosterbibliotheek (regen + bladzijden + haard), stoomtrein in de nacht,
  zeemanskroeg, Romeinse villa (fontein + krekels), Schotse toren (wind + zee), kerstavond 1890 (sneeuw + haard).
- Titelvorm: `<Geluid> in/on <Plek> | <Tijdperk> Ambience for Deep Sleep | 10 Hours`
  bv. "Thunderstorm on a Medieval Castle | Rain & Crackling Fireplace for Deep Sleep | 10 Hours".
- Geen uren op de thumbnail (zoals Sleep Archives), alleen in de titel.

## 4. Ritme (voorstel)
3 video's per week (bv. ma, wo, vr 20:00), 10 uur elk. Bij goedkeuring loopt het als eigen automaat-taak, alleen 's nachts,
en wacht als Market Doodle of Sleep Archives rendert (zelfde regel als Sleep Archives).

## 5. Hoe we het maken (gratis, lokaal)
- **Beeld**: ComfyUI Z-Image Turbo (1280x720) → `tools/sfeer_beeld.py` maakt de beweging (vuur, kaarsen, regen op het glas, bliksem),
  periodiek met `--periode`, zodat een blok van 5 min naadloos herhaalt. Opgeschaald naar 1920x1080.
- **Geluid**: echte opnames (Sonniss gratis pakketten in `~/vox-lux-geluiden/sonniss`, vrij voor commercieel gebruik; eigen haardopname)
  → `tools/sfeer_geluid.py` legt lagen met overvloeiing. Blok van 20-30 min, onweer op willekeurige plekken.
- **10 uur**: ffmpeg `-stream_loop` op het beeldblok en het geluidsblok (geen 10 uur aan frames renderen); beeld kopiëren, niet opnieuw coderen.
- **Bliksem en donder kloppen**: het beeldblok en het geluidsblok krijgen dezelfde lengte (of het geluid een veelvoud), zodat flits en donder
  bij elke herhaling samen blijven.
- Nog nodig bij akkoord: meer echte opnames (golven en scheepsromp zijn er; sneeuwstorm, paarden, trein, taverne nog zoeken in gratis
  Sonniss-pakketten of zelf mengen), muziek voor soort B (`tools/comfy/muziek_ace.py` of `tools/ambient_432.py`).

## 6. Na akkoord (niet eerder)
1. Eigenaar maakt het kanaal zelf aan (wij maken geen accounts).
2. Eigen refresh token in een eigen bestand in de home-map (zoals `~/.yt-historyrough.json`), upload-check op channelId.
3. Eigen automaat-taak met dezelfde regels als de andere kanalen: POORT, beeldcontrole, gelijkwachter, tekstregels, `accounts.py` claim/advies.
4. YouTube "herhalende inhoud": elke video een ander beeld, andere geluidsmix, eigen beschrijving. Nooit hetzelfde beeld of geluidsblok hergebruiken.

## Geluiden (15 dec 2026 avond)
- Eigenaar: proef 1 "regen niet rustgevend", vuur en kaars mogen meer effect, "moeten echt asmr rustgevend klinken".
- Daarom: `tools/sonniss_haal.py` haalt alleen sfeergeluiden uit de gratis Sonniss GDC-bundels 2015-2020 via de officiële spiegel
  ftpmirror.your.org (downloads.sonniss.com blokkeert scripts met Cloudflare; niet omzeilen). ± 206 bestanden, 13,7 GB, naar
  `~/vox-lux-geluiden/sonniss-extra/` (niet in de repo). Log `C:\Users\rane\sonniss-haal.log`.
- Keuzeproefjes van 20 s in `kanalen/slaapgeluid/keuze/` (vuur A/B/C, regen A-D): de eigenaar kiest op gehoor.
- Freesound (CC0) vraagt een (gratis) account + API-sleutel: alleen als de eigenaar die zelf aanmaakt.
- Zelf opnemen (telefoon bij haard/raam, 10-20 min stil) blijft het beste ASMR-geluid.

## Onderwerpen (voorstel 15 dec 2026; nooit twee keer na elkaar hetzelfde hoofdgeluid)
| # | Titel (Engels) | Hoofdgeluid | Bijgeluid |
|---|---|---|---|
| 1 | Thunderstorm on a Medieval Castle | regen + donder | haardvuur (proef 4 klaar) |
| 2 | Viking Longhouse in a Winter Storm | huilende wind | groot vuur |
| 3 | Lighthouse Keeper's Room, 1890 | zee en golven | wind, kachel |
| 4 | Monastery Library on a Rainy Night | zachte regen | haard, verre kerkklok |
| 5 | Japanese Mountain Cabin in the Rain | regen op hout | beekje |
| 6 | Roman Villa on a Summer Night | krekels | fontein |
| 7 | Victorian London, Rain on the Window | regen op glas | klok, haard |
| 8 | Scottish Highland Cottage | wind en regen | turfvuur |
| 9 | Pirate Ship Cabin at Sea | golven | storm, kraken |
| 10 | Medieval Tavern on a Stormy Night | zacht geroezemoes | regen, vuur |
| 11 | Desert Island Camp, 1700s | rustige branding | kampvuur, krekels |
| 12 | Forest Hut by a Mountain Stream | beekje | regen in het bos |
| 13 | Castle Tower in a Windstorm | wind | haard |
| 14 | Old Church in the Rain | regen | galm, kerkklok |
| 15 | Winter Cabin, 1800s Christmas Eve | haardvuur | zachte wind (december) |
Vaste volgorde (eigenaar 15 dec "zet dit vast in de planning"; ma/wo/vr 20:00 NL; nooit twee regen na elkaar): 15, 3, 1, 6, 2, 12, 7, 9, 14, 13, 5, 10, 4, 11, 8. Daarna varianten van de best lopende. Hype: de regisseur kiest elke dag mee (seizoen, Ask Studio, niche-scan), zoals bij de andere kanalen.
STAND 15 dec avond: gereedschap `tools/slaapgeluid_maak.py` (beeld -> blok -> 10 u geluid -> video -> controle, vindt vuur/kaarsen/raam zelf), taak `old-night-sleep-automaat` (+ -2) in ~/.claude/scheduled-tasks (draait als Windows-taak voor account OUD, zie hieronder; de -2 is alleen voor als account NIEUW het later overneemt), regisseur + Studio-ronde + online-melder + gelijkwachter ('nightsleep') kennen het kanaal. Eerste video: kerst-winterhut (kanalen/slaapgeluid/video/2026-12-16-kerst-winterhut, wo 16 dec 20:00 NL = 19:00Z; recept staat klaar, de automaat gebruikt deze map). Automaat = Windows-taak \Claude-oud\old-night-sleep-automaat (zo/di/do 23:00, account OUD).
EERSTE VIDEO GOEDGEKEURD: ja (eigenaar 15 dec 2026 avond: "zet alles maar in gang ... ik vertrouw dat je de video's goed maakt en goed kijkt wat er hype is"). Alles automatisch na ALLE controles; zelf de thumbnail kiezen (2-3 versies maken, de beste nemen).
Nog geen goede opnames: paarden op kinderkopjes, stoomtrein.

## Klank zoals de grote kanalen (gemeten 15 dec 2026, `tools/geluid_meten.py`, map `referentie/`)
| Video | LUFS | LRA | Zwaartepunt |
|---|---|---|---|
| Cozy Castle Rain & Fireplace (Cozy Time) | -29 | 0,9 | 2096 Hz |
| Castle Sleep Sounds (regen+onweer) | -26 | 12,5 | 145 Hz |
| Thunderstorm Medieval Castle (Ambient Renders) | -26 | 5,6 | 393 Hz |
| Fireplace 4K (10 u) | -31 | 1,9 | 235 Hz |
| Heavy Rain at Night (Relaxed Guy, 44 mln) | -23 | 0,4 | 3120 Hz |
| Victorian Ambience (Autumn Cozy) | -39 | 2,3 | 5020 Hz |
| Cat Trumpet haard | -37 | 2,9 | 3362 Hz |
| Onze proef 1 | **-15** | 3,6 | 2286 Hz |
Regel: doel ± -28 LUFS, LRA < 3, klank afstemmen op een referentie (`"profiel"` in het recept), regen in lange korrels (nooit herhalen).
Proef 3 (`proef-kasteel/geluid3.json`): -28 LUFS, LRA 2,6, klank ± gelijk aan Cozy Castle.

## Proef
`kanalen/slaapgeluid/proef-kasteel/`: "Thunderstorm on a Medieval Castle", 3 min, alleen geluid (regen + onweer + zacht haardvuur).
