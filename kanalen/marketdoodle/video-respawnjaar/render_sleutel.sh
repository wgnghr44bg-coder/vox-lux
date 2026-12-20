#!/bin/bash
# 20 dec laat: stuk 3 opnieuw (sleutel-fix), daarna --samen
cd "$(dirname "$0")"
C:/Users/rane/omnivoice-venv/Scripts/python maak_lang.py --deel 3 10 > delen/log_3.txt 2>&1
grep -c "DEEL KLAAR" delen/log_3.txt
C:/Users/rane/omnivoice-venv/Scripts/python maak_lang.py --samen 10 > render.log 2>&1; tail -14 render.log
