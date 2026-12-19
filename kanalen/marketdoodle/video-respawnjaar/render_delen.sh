#!/bin/bash
# 19 dec: 10 delen parallel, daarna --samen (stem, geluid, alle wachters, luidheid, 720p)
cd "$(dirname "$0")"; rm -rf delen; mkdir -p delen
for i in $(seq 0 9); do C:/Users/rane/omnivoice-venv/Scripts/python maak_lang.py --deel $i 10 > delen/log_$i.txt 2>&1 & done
wait; grep -c "DEEL KLAAR" delen/log_*.txt
C:/Users/rane/omnivoice-venv/Scripts/python maak_lang.py --samen 10 > render.log 2>&1; tail -20 render.log
