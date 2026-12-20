#!/bin/bash
# 20 dec: alleen de stukken met pyjama (0, 1, 8, 9) opnieuw, daarna --samen
cd "$(dirname "$0")"
for i in 0 1 8 9; do C:/Users/rane/omnivoice-venv/Scripts/python maak_lang.py --deel $i 10 > delen/log_$i.txt 2>&1 & done
wait; grep -c "DEEL KLAAR" delen/log_0.txt delen/log_1.txt delen/log_8.txt delen/log_9.txt
