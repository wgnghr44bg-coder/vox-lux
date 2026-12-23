ZIE = {"water": ["mok", "water-boog"], "snow": ["sneeuw"], "car": ["auto"], "ice": ["ijsblok", "boomijs", "slee-ijs"], "tree": ["boom"],
       "roof": ["dak"], "sleigh": ["slee"], "chimney": ["schoorsteen"], "fireplace": ["haard"], "cookies": ["bord"], "forty": ["hud"],
       "christmas": ["boom", "hud", "slee", "santa"], "backyard": ["tuin"]}
TW = Tekstwachter(Z, ZIE, lijf=LIJF)
from momentwachter import Momentwachter
MW = Momentwachter(SW, {"it's minus forty": ["min40"], "the hot water you throw outside": ["water-boog", "mok"], "turns to snow": ["sneeuw"],
                        "whoa cool": ["you", "sneeuw"], "dad tries to start the car": ["auto-schud", "dad"], "frozen inside a block of ice": ["ijsblok"],
                        "not on christmas": ["dad:armen-open", "ijsblok"], "the christmas tree is now one giant ice cube": ["boomijs"],
                        "santa's sleigh is frozen solid": ["slee-ijs"], "does anybody here have a hair dryer": ["santa:armen-open"],
                        "santa climbs down the chimney": ["santa-valt"], "warms up in front of your fireplace": ["santa:hoek", "haard"],
                        "he ate all the cookies": ["bord-leeg", "mom:wijslinks"], "santa is moving in": ["zak"],
                        "would you let santa stay": ["tekst:LET SANTA STAY", "santa"], "send him back outside": ["tekst:OUTSIDE?"]})
EIND_VRAAG = "LET SANTA STAY OR SEND HIM OUTSIDE?"; EINDTEKSTEN = set()

def koppen_nu(t):
    n = scene(t)["naam"]; k = []
    if n == "slot" and t >= T_VRAAG:
        p_ = ps.pop((t - T_VRAAG) / 0.3); k += [("LET SANTA STAY", W / 2, 360, 100, (255, 255, 255), p_), ("OR SEND HIM", W / 2, 480, 96, (255, 215, 80), p_), ("OUTSIDE?", W / 2, 590, 108, (255, 215, 80), p_)]
    if n == "kamer" and t >= T_ZAK:
        k += [("UNTIL SPRING", W / 2, 400, 84, (150, 230, 150), ps.pop((t - T_ZAK) / 0.3))]
    return k

