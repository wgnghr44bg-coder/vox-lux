"""Eenmalige herinnering (1 dec 2026 14:00), gevraagd door de eigenaar: TikTok voor How Is That Possible?"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import online_melder
online_melder.stuur("TikTok voor How Is That Possible?",
    "Open op de pc het Chrome-profiel 'Rene' en ga naar tiktok.com: daar is TikTok gebruikt, misschien een leeg account dat we kunnen gebruiken. "
    "Zet dan de Claude-extensie in dat profiel, dan doe ik naam, lamp-logo en beschrijving. Geen account? Dan maken we een nieuwe (wachtwoord/code/puzzel doe jij). "
    "Morgen (2 dec): zeg 'naam aanpassen' voor de kanaalnaam How Is That Possible?",
    "https://www.youtube.com/channel/UC_6p9gp5aBf-eHY5VmJEw4w")
