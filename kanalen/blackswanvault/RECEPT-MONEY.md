# Money Is Sneaky — recipe (owner, 14 Dec 2026: "zorg dat deze ook in de planning komen te staan met dezelfde regels als history ook voor lang en short met dezelfde regels hype alles")

## Channel
- YouTube **Money Is Sneaky** (@moneyissneaky), id **UCoBUmdiaIVCfXzgrxGRxlzg**, token env `YT_WHATIF_REFRESH_TOKEN`
  (was BlackswanVault; all old videos deleted 14 Dec). Studio: Chrome Browser 4, authuser=1.
- Format: **evergreen money stories with a villain/twist**: how a company or everyday product really makes money,
  sneaky tricks behind things people buy (Costco hot dog = proof short, approved 14 Dec). Real, checked facts only.
- Topics: `ONDERWERPEN.md` (6 themes; each week = 1 theme). **Short and long have their OWN topic, same theme of the
  week** (owner 14 Dec: "short en lange graag aparte onderwerpen maar mogen wel matchen").
- Hype first: pick the topic in the theme that is in the news / trending now (kanalen/HYPE-NU.md, price rises,
  earnings, Black Friday, Christmas, a viral company story). Never a topic already in AUTOMAAT-LOG.md.

## Rhythm (owner 14 Dec: own niche, NOT the History build-up; 1 long + 4 shorts)
- **Long: 1 per week, Thursday 17:00 NL** (16:00Z), 15-25 min (aim 20), landscape 1920x1080.
- **Shorts: 4 per week, Monday, Wednesday, Friday and Sunday 19:00 NL** (18:00Z), vertical 1080x1920, 40-55 s.
- Task runs: **Tue** (long day 1: topic, script, facts, voice, backgrounds, music), **Wed** (long day 2: render,
  checks, upload for Thu 17:00 + the Wednesday short), **Mon, Fri, Sun** (that day's short).
- Scale-up rule (same as all channels): long videos 3 weeks in a row avg >= 1,000 views -> 2 long per week.
- First week: Wed 16 Dec 19:00 = Costco short (approved by the owner, already scheduled). Thu 17 Dec first long
  (made Tue 15 + Wed 16); if it is not good in time: Thu 24 Dec, write it in the log, never upload half a video.
- Channel is verified (longUploadsStatus allowed, checked 14 Dec): custom thumbnails, links and related video work.

## Style (owner approved 14 Dec — do not change without the owner)
- **Figures:** the ORIGINAL stick figures (`geschiedenis/proef-volga2/anim.py` A.poppetje, NO `POTLOOD` env).
  Owner tried pencil (`tools/stokpop/potlood.py`) and clean cartoon (`strak.py`) and chose the original.
  **No zigzag "teeth" mouth**: worried = small frown (see gezicht() in proef-costco-short/anim.py).
- **Template:** `kanalen/blackswanvault/proef-costco-short/` (anim.py, stem.py, mix.py, weergave.txt). Copy it for
  every new video and rewrite the scenes; keep helpers (hotdog/kaart/bril/menubord/tekstvak/woord()).
- **Backgrounds:** ComfyUI flat-vector (`tools/comfy/comfy_batch.py zimage_api.json <map> --short`, landscape for long),
  no people, no real logos, quiet centre. Text in the world (signs, boards) in perspective like menubord().
- **Voice:** the OWNER'S OWN voice: OmniVoice voice `eigen-stem-money` (ref only on the pc,
  `C:/Users/rane/vox-lux-stemmen/eigen-stem-money/ref.wav`). `stem.py` uses it by default. Run with
  `C:/Users/rane/omnivoice-venv/Scripts/python.exe`. NEVER commit voice/video files (.gitignore in each folder).
- **Music:** own synth, minor key, low, sneaky pizzicato (mix.py; owner 14 Dec: major-key plucks were "too cheerful").
  Music stops for a moment at the big villain line; ~16 dB under the voice; final -14 LUFS, peak <= -1 dB.
- **Shorts:** full screen 1080x1920, title only in the first ~3 s (2 lines, white/green box), Doodle-style word
  subtitles at y=1700, objects in the hand, what is said happens on screen at that moment (woord()).
- **Long videos:** NO subtitles, no title in the picture, no chapter titles in the picture (chapters only as times in
  the description; new chapter = new scene + music change). Same figures, voice and music style.

## Build-up: money niche, NOT History (owner 14 Dec: "dit is natuurlijk een hele andere niche")
Before every video look at 2 niche toppers (search "how <company> makes money", "why is <product> so cheap",
"the dark truth about <brand>"; channels like Economy Media, Company Man, Modern MBA) and take only the BUILD-UP.
- **Short (12-16 sentences, ~45 s):** the number you SEE + the question ("Costco has sold this hot dog for $1.50
  since 1985.") -> why that is strange (inflation/cost) -> the villain/boss moment -> the real trick -> the big number
  -> end question on screen ("Would you pay $4?"). One trick per short.
- **Long ("company secret" documentary, 15-25 min):**
  1. Cold open: the mystery + the number + the promise ("by the end you'll never shop here the same way").
  2. How it looks from the outside (what the customer sees).
  3. The real money machine, explained step by step with boards, charts and simple maths.
  4. The people behind it (founder/CEO decisions that are documented), and who pays for it.
  5. The biggest reveal at about 2/3.
  6. What it means for you (how to spot/avoid the trick; no investment advice) + twist + comment question.
  Something new on screen every 30-60 s (chart, board, new place, new character); music changes between parts.
- **Facts:** every number checked with WebSearch (company reports, reliable news). Sources in the long description.
  No investment advice, no "buy/sell" talk. Never mock real private persons; quotes only if documented.

## Checks (all must pass, otherwise NOT uploaded — same as History)
1. Render through tools/stokpop Controle: exit 0 ("controle: alles in orde").
2. `C:/Users/rane/whisper-venv/Scripts/python.exe tools/stokpop/woorden.py <map>` = STEM: GOED.
3. Loudness -15.5..-12.5 LUFS, peak <= -0.9 dB.
4. Stills sheet (`anim.py --tijden ...`) + zoomed crops at phone size checked by yourself: faces (glasses on the eyes,
   no teeth), text inside boards, objects in hands, nothing through anything, subtitles readable.
5. Hype topic with reason, hook in sentence 1, build-up, end question.
6. `python tools/poort.py --beeld <map> <mp4>` = OPEN, tekstregels OK.
7. After upload: API check `snippet.channelId == UCoBUmdiaIVCfXzgrxGRxlzg`, AI label on.

## Upload
- `YT_REFRESH_TOKEN="$YT_WHATIF_REFRESH_TOKEN" python tools/youtube_upload.py <mp4> --title ... --description-file ...
  --tags ... --privacy private --category 27 --publish-at <UTC>`.
- Title: short, curious, known brand first, no # ("Why Costco's Hot Dog Is Still $1.50").
- Short description: 1-2 sentences + 3-5 hashtags (#money #business #shorts ...). Long: 2-3 sentences, chapters,
  sources. Every short gets the long video of that theme as related video + "Full video: <link>".
- Thumbnail (long): stick figure with a big emotion + the product + 2-4 words, own style.
- TikTok (shorts only): account @blackswanvault in Chrome Browser 2 (check uniqueId on the upload page), AI label on.
