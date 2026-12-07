# Account OUD via de terminal laten meewerken (eigenaar 4 dec 2026: "kun jij met dit account en de andere afstemmen",
# "kan ik dat nu niet doen"). De Claude-app draait alleen de taken van het account waarmee hij ingelogd is (nu: NIEUW).
# Daarom start Windows-Taakplanner dezelfde taken voor account OUD in de terminal (Claude Code, eigen map .claude-oud).
#
#   powershell -File tools\oud_account.ps1 <taaknaam>      bv. market-doodle-automaat, verbruik-wachter
#
# Het werk wordt afgestemd via tools/accounts.py (claim, hartslag, overdragen), net als bij de app-taken.
# Toestemming: de eigenaar zet zelf in C:\Users\rane\.claude-oud\settings.json dat dit account zonder vragen mag werken.
# Staat dat niet aan, dan stopt dit script meteen (anders blijft een run 's nachts hangen op een vraag).
param([Parameter(Mandatory = $true)][string]$taak)

$env:CLAUDE_CONFIG_DIR = "$env:USERPROFILE\.claude-oud"
$env:PYTHONIOENCODING = "utf-8"
$repo = "C:\Users\rane\Documents\vox-lux-routine"
$logs = "$env:USERPROFILE\.vox-accounts\oud-logs"
New-Item -ItemType Directory -Force $logs | Out-Null
$log = "$logs\$(Get-Date -Format 'yyyy-MM-dd_HHmm')_$taak.log"

$instelling = Get-Content "$env:CLAUDE_CONFIG_DIR\settings.json" -Raw -ErrorAction SilentlyContinue
if ($instelling -notmatch '"defaultMode"\s*:\s*"bypassPermissions"') {
    "$(Get-Date) niet gestart: toestemming voor account OUD staat nog niet aan (settings.json)." | Add-Content $log
    exit 0
}

if ($taak -eq "verbruik-wachter") { $skill = "$env:USERPROFILE\.claude\scheduled-tasks\verbruik-wachter\SKILL.md" }
else { $skill = "$env:USERPROFILE\.claude\scheduled-tasks\$taak\SKILL.md" }
if (-not (Test-Path $skill)) { "$(Get-Date) onbekende taak $taak" | Add-Content $log; exit 1 }

$opdracht = @"
Je bent account OUD (ACC = oud). Je draait in de terminal (Claude Code), niet in de Claude-app. Lees het bestand $skill en voer die instructies volledig en precies uit, alsof het jouw eigen opdracht is. Begin met het blok TWEE ACCOUNTS: krijg je bij de claim NIET DOEN, stop dan meteen. Werk zelfstandig, stel geen vragen.

Verschillen omdat je in de terminal draait:
- mcp__ccd_session_mgmt__get_usage, list_sessions en mcp__scheduled-tasks__* heb je hier NIET. Sla 'stand' over (je eigen verbruik kun je niet lezen); 'python tools/accounts.py advies oud <prio>' geeft dan START: ja. Raakt je verbruik op, dan stopt de terminal vanzelf; door je hartslag ('bezig'/'hart') ziet account NIEUW dat en neemt het over. Commit daarom na elke stap (gitveilig) en schrijf in het log waar je bent.
- Is dit de verbruik-wachter: claim de wachter ZELF nooit en zet hem nooit op klaar (geen 'claim/klaar verbruik-wachter-oud'): hij moet ELK half uur opnieuw kijken of er iets open of uitgesteld is (eigenaar 7 dec 2026: account OUD doet nu alle planning). Een taak starten kan hier niet met run_scheduled_task. Start in plaats daarvan: powershell -NoProfile -File C:\Users\rane\Documents\vox-lux-routine\tools\oud_account.ps1 <taaknaam zonder -2> (in de achtergrond, één tegelijk).
- Chrome (TikTok, Ask Studio, toppers bekijken): probeer de Claude in Chrome-tools. Lukt Chrome niet, doe dan al het andere (YouTube gaat via de API en lukt wel). Voor TikTok: 'python tools/accounts.py overdragen oud tiktok-<kanaal> "<pad naar de mp4>, titel, tekst, hashtags, tijd"' - account NIEUW plaatst hem dan. Toppers zonder Chrome: WebSearch/WebFetch of de YouTube API.
"@
Set-Location $repo
"$(Get-Date) start $taak (account OUD)" | Add-Content $log
$opdracht | & claude -p --chrome 2>&1 | Add-Content $log
"$(Get-Date) einde $taak (exit $LASTEXITCODE)" | Add-Content $log
