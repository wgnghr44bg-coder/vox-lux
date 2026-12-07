# History Was Rough – vast recept (eigenaar 7 dec 2026)

YouTube **History Was Rough** (@historywasroughtv, kanaal-ID UCJEbD33W5d_599WUlYeb00g, token `~/.yt-glowtunnel.json`,
upload met `YT_KANAAL=glowtunnel`). TikTok **@glowtunnelasmr** (weergavenaam "Glow Tunnel ASMR" tot 14 dec, dan "History Was Rough";
@-naam pas vanaf 6 jan 2027). Was eerst Glow Tunnel ASMR (gestopt).

Voorbeeld/goedgekeurd: `C:/Users/rane/Videos/historywasrough/2026-12-07-knight/ridder.mp4` (liggend) en `ridder-staand.mp4` (staand),
YouTube Short ayDReCVQnck "Life as a medieval knight was rough".

## Format
- **Toon:** grappig, droge humor, maar de feiten kloppen ("why it sucks to be a … in history"-opbouw). Tweede persoon: "It's four in the
  morning, and someone kicks your door open." Elke zin = één beeld/gebeurtenis. Escaleren naar een pointe; slot = vraag aan de kijker
  ("So… would you still want to be a …?").
- **Short:** 45-60 s, 15-20 zinnen, ±15 shots. Staand 1080x1920: liggend beeld in het midden, titel boven ("LIFE AS A / <ROL>"),
  ondertitel (huidige zin) onder (`staand.py`).
- **Lang (zaterdag):** 8-12 min, liggend 1920x1080, hoofdstukken (bv. "Morning", "Work", "War", "Food", "Getting sick", "Getting old"),
  per hoofdstuk 8-15 shots, zelfde figuren. Thumbnail: figuur met grote emotie + 2-4 woorden.
- **Onderwerpen:** een rol/beroep/situatie in een tijdperk (ridder, boer, Romeinse soldaat, Viking, Egyptische bouwvakker, piratenmatroos,
  kind in de Victoriaanse fabriek, middeleeuwse tandarts …), liefst gekoppeld aan de hype van het dagplan (film, game, feestdag,
  verjaardag van een gebeurtenis). Nooit twee keer hetzelfde.

## Beeld (2D, eigen stijl)
- Decors: ComfyUI z-image, `prompts.txt` (`naam|prompt`), `python tools/comfy/comfy_batch.py tools/comfy/zimage_api.json <map>` (vanuit
  vox-lux-mayflower of -routine). Geschilderde storybook-decors, GEEN mensen erin, ruim/leeg midden (figuren komen ervoor).
  Historisch juist (bouwwerken, kleding, wapens): zie geheugen "beelden historisch juist".
- Figuren: `sjabloon/maak.py` (PIL, 1920x1080, SS=2, 30 fps). Alles boven `# ---- shots` is de motor: `Pen`, `EMO` (16 emoties),
  `gezicht`, `ROLLEN`, `figuur(...)`, `paard(... ezel=)`, `pijl`, `munt`, `knal`, `bordje`. Nieuwe rol = nieuwe entry in `ROLLEN`
  (kleuren, helm/kap/kroon/baard/jurk/mantel). Per video herschrijf je alleen het SHOTS/decor-overzicht en het shotblok in `frame(t)`.
- Elke shot: één duidelijke actie die precies op het gezegde woord gebeurt (zin_t / fracties van de zinsduur), emoties wisselen, kleine
  zoom. Labels/bordjes kort ("+30 MIN", "≈ 20 KG"). Figuren groot genoeg (GROOT 1.35), niets zweeft, hoofddeksels óp het hoofd.
- Stills eerst: `python maak.py still 3 12.5 ...` → bekijken → dan `python maak.py render` (Pool 6, ±4 min per minuut video).

## Geluid
- **Stem = eigen stem van de eigenaar ("yesss")**, Chatterbox, NOOIT naar GitHub:
  `C:/Users/rane/chatterbox-venv/Scripts/python.exe <mayflower>/tools/comfy/make_voice_local.py <map> --ref C:/Users/rane/vox-lux-stemmen/eigen-stem-yesss/ref.wav --exaggeration 0.7 --cfg 0.4 --speed 1.0 --pause-ms 500 --sentence-pause-ms 350`
  (`script-cues.txt` met `{img:sNN}`). Daarna Whisper per zin (faster-whisper op cpu, int8); verkeerd/dubbel gezegd = alleen die zin
  opnieuw maken en inplakken (tijden in voice-times.tsv verschuiven).
- `sjabloon/klank.py`: zelf gesynthetiseerde effecten (deur, pop bij bordjes, krak, trom+hoorn, pijlen, munten, treurtrombone, orkestklap,
  ding) + vrolijke luit-muziek met ducking. Pas de effectmomenten aan op de nieuwe shots. GEEN water/regen/plons-geluid.
- Luidheid -14 LUFS (±1), true peak ≤ -1 dB (`alimiter` na de mix als het nodig is).

## Controles (vóór elke upload)
Kijkerstest (helper leest alleen de tekst), stem per zin (Whisper), stills + beeldcontrole per shot, gelijkwachter (`history`),
luidheid, tekstregels (`tools/tekstregels.py`). Zie de automaat-SKILL voor de volgorde.

## Upload
- YouTube: `cd vox-lux-routine && YT_KANAAL=glowtunnel python tools/youtube_upload.py <mp4> --title ... --description-file ... --tags ... --privacy private --category 24 --publish-at <UTC>`
  en daarna via de API controleren: `snippet.channelId == UCJEbD33W5d_599WUlYeb00g`. NOOIT het youtube_upload.py uit vox-lux-mayflower
  (kent YT_KANAAL niet → kwam op Sleep Archives).
- TikTok @glowtunnelasmr (Chrome: zoek de browser met `fetch('/passport/web/account/info/')` → `glowtunnelasmr`; 7 dec = Browser 4),
  bestand < 10 MB, AI-label AAN, 1 korte zin + 3-5 hashtags.
