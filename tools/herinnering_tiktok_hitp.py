"""Eenmalige herinnering (2 dec 2026 14:00), gevraagd door de eigenaar: TikTok voor How Is That Possible?"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import online_melder
online_melder.stuur("TikTok voor How Is That Possible?",
    "Er is nog geen vrije TikTok. Wil je er een maken? 1) Derde Chrome-profiel 2) TikTok met ander e-mailadres (wachtwoord/code/puzzel doe jij) "
    "3) Claude-extensie erin 4) Ik zet naam, lamp-logo en beschrijving. Of later, als de eerste shorts goed lopen. Én: vandaag kanaalnaam aanpassen.",
    "https://www.youtube.com/channel/UC_6p9gp5aBf-eHY5VmJEw4w")
